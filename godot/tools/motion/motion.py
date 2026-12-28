"""Fits motion clips to the game's skeletons and writes them into the .glb files, without touching the sculpt.

Everything here is in the files' own space: metres, +Y up, characters face +Z, their left hand is at +X.
Two kinds of source: the free clips in src/ (see src/README.md), and the poses written in tools/sculpt."""
import json
import math
import os
import struct

import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.ndimage import gaussian_filter1d

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30


# ---- quaternions, x y z w, any number at once ----
def qmul(a, b):
    ax, ay, az, aw = np.moveaxis(np.asarray(a, float), -1, 0)
    bx, by, bz, bw = np.moveaxis(np.asarray(b, float), -1, 0)
    return np.stack([aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
                     aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz], -1)


def qinv(q):
    return np.asarray(q, float) * np.array([-1, -1, -1, 1.0])


def qrot(q, v):
    q, v = np.asarray(q, float), np.asarray(v, float)
    t = 2 * np.cross(q[..., :3], v)
    return v + q[..., 3:] * t + np.cross(q[..., :3], t)


def axis(ax, deg):
    a = np.radians(np.asarray(deg, float)) / 2
    return np.concatenate([np.asarray(ax, float) * np.sin(a)[..., None], np.cos(a)[..., None]], -1)


def euler(x, y, z):
    """Degrees about X, then Y, then Z."""
    return qmul(axis((0, 0, 1.0), z), qmul(axis((0, 1.0, 0), y), axis((1.0, 0, 0), x)))


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def between(a, b):
    """The shortest turn from direction a to direction b."""
    a, b = np.broadcast_arrays(unit(np.asarray(a, float)), unit(np.asarray(b, float)))
    w = 1 + (a * b).sum(-1, keepdims=True)
    return unit(np.concatenate([np.cross(a, b), np.maximum(w, 1e-6)], -1))


def part(q, k):
    """A share k of a turn."""
    q = np.where(q[..., 3:] < 0, -q, q)
    return unit(np.concatenate([q[..., :3] * k, 1 - (1 - q[..., 3:]) * k], -1)) if np.isscalar(k) and k <= 1 else q


def from_axes(x, y, z):
    m = np.stack([x, y, z], -1)
    t = m[..., 0, 0] + m[..., 1, 1] + m[..., 2, 2]
    c = np.stack([1 + m[..., 0, 0] - m[..., 1, 1] - m[..., 2, 2], 1 - m[..., 0, 0] + m[..., 1, 1] - m[..., 2, 2],
                  1 - m[..., 0, 0] - m[..., 1, 1] + m[..., 2, 2], 1 + t], -1)
    i = c.argmax(-1)
    xy, xz, yz = m[..., 0, 1] + m[..., 1, 0], m[..., 0, 2] + m[..., 2, 0], m[..., 1, 2] + m[..., 2, 1]
    wx, wy, wz = m[..., 2, 1] - m[..., 1, 2], m[..., 0, 2] - m[..., 2, 0], m[..., 1, 0] - m[..., 0, 1]
    q = np.stack([np.stack([c[..., 0], xy, xz, wx], -1), np.stack([xy, c[..., 1], yz, wy], -1), np.stack([xz, yz, c[..., 2], wz], -1), np.stack([wx, wy, wz, c[..., 3]], -1)], -2)
    return unit(np.take_along_axis(q, i[..., None, None], -2)[..., 0, :])


def steady(q):
    """Keeps neighbouring samples on the same side, so blends take the short way."""
    q = q.copy()
    s = np.sign((q[1:] * q[:-1]).sum(-1))
    s[s == 0] = 1
    q[1:] *= np.cumprod(s, 0)[..., None]
    return q


# ---- skeletons ----
class Skeleton:
    def __init__(self, names, parents, t, r):
        self.names, self.parents, self.t, self.r = list(names), list(parents), np.asarray(t, float), np.asarray(r, float)
        self.at = {n: i for i, n in enumerate(self.names)}
        self.R0, self.P0 = self.fk(self.r[None], self.t[None])
        self.R0, self.P0 = self.R0[0], self.P0[0]

    def fk(self, r, t):
        R, P = np.zeros(r.shape), np.zeros(t.shape)
        for i, p in enumerate(self.parents):
            if p < 0:
                R[:, i], P[:, i] = r[:, i], t[:, i]
            else:
                R[:, i], P[:, i] = qmul(R[:, p], r[:, i]), P[:, p] + qrot(R[:, p], t[:, i])
        return R, P

    def __contains__(self, n):
        return n in self.at


class Source(Skeleton):
    """A free skeleton with its clips."""
    _all = {}

    def __init__(self, name):
        d = np.load(os.path.join(HERE, "src", name + ".npz"))
        self.d = d
        super().__init__([str(x) for x in d["names"]], d["parents"], d["t"], unit(d["r"].astype(float)))
        self.clips = [k[2:] for k in d if k.startswith("R:")]

    @classmethod
    def get(cls, name):
        if name not in cls._all:
            cls._all[name] = cls(name)
        return cls._all[name]

    def play(self, clip, a=0.0, b=1.0):
        if hasattr(self, "own"):
            return self.own.fk()
        r, p = unit(self.d["R:" + clip].astype(float)), self.d["P:" + clip].astype(float)
        n = len(r)
        i, j = int(round(a * (n - 1))), int(round(b * (n - 1))) + 1
        return self.fk(r[i:j], p[i:j])


    @classmethod
    def of(cls, c):
        """Clip c, wherever it came from, as something to copy from."""
        o = cls.__new__(cls)
        Skeleton.__init__(o, c.sk.names, c.sk.parents, c.sk.t, c.sk.r)
        o.own = c
        return o


class Glb(Skeleton):
    def __init__(self, path):
        self.path = path
        b = open(path, "rb").read()
        n = struct.unpack("<I", b[12:16])[0]
        self.j, self.bin = json.loads(b[20:20 + n]), b[28 + n:]
        js = self.j["skins"][0]["joints"]
        N = self.j["nodes"]
        par = {c: i for i, x in enumerate(N) for c in x.get("children", [])}
        order = []

        def walk(i):
            order.append(i)
            for c in N[i].get("children", []):
                if c in js:
                    walk(c)
        for i in js:
            if par.get(i) not in js:
                walk(i)
        self.nodes = order
        super().__init__([N[i]["name"] for i in order], [order.index(par[i]) if par.get(i) in order else -1 for i in order],
                         [N[i].get("translation", (0, 0, 0)) for i in order], [N[i].get("rotation", (0, 0, 0, 1)) for i in order])

    def child(self, n):
        i = self.at[n]
        for k, p in enumerate(self.parents):
            if p == i:
                return self.names[k]

    def save(self, clips, path=None):
        """clips: {name: Clip}. Every old clip is dropped."""
        j, out, views = self.j, bytearray(), []
        used = set()
        for m in j["meshes"]:
            for p in m["primitives"]:
                used |= {x for t in p.get("targets", []) for x in t.values()}
                used |= set(p["attributes"].values()) | ({p["indices"]} if "indices" in p else set())
        used |= {s["inverseBindMatrices"] for s in j["skins"]}
        acc, remap = [], {}

        def view(data):
            while len(out) % 4:
                out.append(0)
            views.append({"buffer": 0, "byteOffset": len(out), "byteLength": len(data)})
            out.extend(data)
            return len(views) - 1
        vmap = {}

        def old(v):
            if v not in vmap:
                o = j["bufferViews"][v]
                vmap[v] = view(self.bin[o.get("byteOffset", 0):o.get("byteOffset", 0) + o["byteLength"]])
                views[vmap[v]].update({k: o[k] for k in ("byteStride", "target") if k in o})
            return vmap[v]
        for i in sorted(used):
            a = dict(j["accessors"][i])
            a["bufferView"] = old(a["bufferView"])
            remap[i] = len(acc)
            acc.append(a)
        for m in j["meshes"]:
            for p in m["primitives"]:
                p["attributes"] = {k: remap[v] for k, v in p["attributes"].items()}
                if "targets" in p:
                    p["targets"] = [{k: remap[v] for k, v in t.items()} for t in p["targets"]]
                if "indices" in p:
                    p["indices"] = remap[p["indices"]]
        for s in j["skins"]:
            s["inverseBindMatrices"] = remap[s["inverseBindMatrices"]]
        for im in j.get("images", []):
            if "bufferView" in im:
                im["bufferView"] = old(im["bufferView"])

        def put(x, kind):
            x = np.asarray(x, "<f4")
            a = {"bufferView": view(x.tobytes()), "componentType": 5126, "count": len(x), "type": kind}
            if kind == "SCALAR":
                a["min"], a["max"] = [float(x.min())], [float(x.max())]
            acc.append(a)
            return len(acc) - 1
        j["animations"] = []
        for name in sorted(clips):
            c = clips[name]
            full, ends = put(np.arange(len(c.r)) / FPS, "SCALAR"), put([0, (len(c.r) - 1) / FPS], "SCALAR")
            an = {"name": name, "samplers": [], "channels": []}
            for i, nd in enumerate(self.nodes):
                for path_, x in (("rotation", steady(c.r[:, i])), ("translation", c.t[:, i])):
                    still = np.abs(x - x[:1]).max() < 1e-4
                    if path_ == "translation" and still and np.abs(x[0] - self.t[i]).max() < 1e-4:
                        continue
                    an["samplers"].append({"input": ends if still else full, "interpolation": "LINEAR", "output": put(x[[0, -1]] if still else x, "VEC4" if path_ == "rotation" else "VEC3")})
                    an["channels"].append({"sampler": len(an["samplers"]) - 1, "target": {"node": nd, "path": path_}})
            j["animations"].append(an)
        while len(out) % 4:
            out.append(0)
        j["accessors"], j["bufferViews"], j["buffers"] = acc, views, [{"byteLength": len(out)}]
        s = json.dumps(j, separators=(",", ":")).encode()
        s += b" " * (-len(s) % 4)
        with open(path or self.path, "wb") as f:
            f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(s) + len(out)) + struct.pack("<I4s", len(s), b"JSON") + s + struct.pack("<I4s", len(out), b"BIN\0") + bytes(out))


class Clip:
    """Local turns and moves of every bone, FPS times a second."""

    def __init__(self, sk, n):
        self.sk, self.r, self.t = sk, np.repeat(sk.r[None], n, 0), np.repeat(sk.t[None], n, 0)
        self.done = set()  # bones that a free clip moves; the rest may come from the hand-written one

    def fk(self):
        return self.sk.fk(self.r, self.t)

    def copy(self):
        c = Clip(self.sk, len(self.r))
        c.r, c.t, c.done = self.r.copy(), self.t.copy(), set(self.done)
        return c

    def turn(self, bone, q, after=False):
        """An extra turn of one bone, about the body's axes."""
        if bone in self.sk:
            i = self.sk.at[bone]
            self.r[:, i] = qmul(self.r[:, i], q) if after else qmul(q, self.r[:, i])
        return self

    def speed(self, k):
        n = max(2, int(round((len(self.r) - 1) / k)) + 1)
        return self.at(np.linspace(0, len(self.r) - 1, n))

    def at(self, x):
        i = np.clip(np.floor(x).astype(int), 0, len(self.r) - 2)
        k = (x - i)[:, None, None]
        c = Clip(self.sk, len(x))
        r = steady(self.r)
        c.r, c.t, c.done = unit(r[i] * (1 - k) + r[i + 1] * k), self.t[i] * (1 - k) + self.t[i + 1] * k, set(self.done)
        return c

    def closed(self, over=5):
        """Makes the end meet the beginning, for loops."""
        r, n = steady(self.r), len(self.r)
        o = min(over, n // 3)
        w = (np.arange(n) - (n - 1 - o)).clip(0) / o
        w = (w * w * (3 - 2 * w))[:, None, None]
        s = np.where((r * r[:1]).sum(-1, keepdims=True) < 0, -1, 1)
        self.r = unit(r * (1 - w) + r[:1] * s * w)
        self.t = self.t * (1 - w) + self.t[:1] * w
        return self

    def eased(self, rest, into=4, out=6):
        """Blends a clip that plays once from and back to the resting pose."""
        n, a, r = len(self.r), rest.r[:1], steady(self.r)
        w = np.minimum(np.arange(n) / max(into, 1), (n - 1 - np.arange(n)) / max(out, 1)).clip(0, 1)
        w = (w * w * (3 - 2 * w))[:, None, None]
        s = np.where((r * a).sum(-1, keepdims=True) < 0, -1, 1)
        self.r, self.t = unit(r * w + a * s * (1 - w)), self.t * w + rest.t[:1] * (1 - w)
        return self


# ---- poses written by hand in tools/sculpt ----
HANG = ("arm_", "fore_", "hand_", "leg_", "shin_", "foot_", "skirt_", "hair")


def written(sk, frames, keys, root, loop, flip=True):
    """keys: {bone: [(frame at 24 a second, degrees about X, Y, Z)]} in the sculpt's space (front is -Z).
    Limbs that hang were always written as if a positive X swung them backwards, which it does not: flip puts that right."""
    n = max(2, int(round(frames / 24 * FPS)) + 1)
    x = np.linspace(0, frames, n)
    c = Clip(sk, n)

    def curve(seq):
        d = {}
        for f, v in seq:
            d[f] = v
        f = sorted(d)
        v = np.array([d[k] for k in f], float)
        if len(f) == 1 or np.abs(v - v[0]).max() < 1e-9:
            return np.repeat(v[:1], n, 0)
        if loop and np.allclose(v[0], v[-1]) and len(f) > 3:
            v[-1] = v[0]
            return CubicSpline(f, v, bc_type="periodic")(x)
        return PchipInterpolator(f, v)(np.clip(x, f[0], f[-1]))
    for b, seq in keys.items():
        e = curve(seq)
        s = -1 if flip and b.startswith(HANG) else 1
        c.r[:, sk.at[b]] = euler(-e[:, 0] * s, e[:, 1], -e[:, 2])
    if root:
        c.t[:, 0] += curve(root) * (-1, 1, -1)
    return c


# ---- two legs ----
def _kay(role, side):
    return {"hips": "hips", "spine": "spine", "chest": "chest", "head": "head", "arm": "upperarm.", "fore": "lowerarm.", "hand": "wrist.", "grip": "hand.",
            "leg": "upperleg.", "shin": "lowerleg.", "foot": "foot.", "toe": "toes."}[role] + side


def _quat(role, side):  # the other pack's people
    return {"hips": "Hips", "spine": "Abdomen", "chest": "Torso", "neck": "Neck", "head": "Head", "clav": "Shoulder.", "arm": "UpperArm.", "fore": "LowerArm.", "hand": "Wrist.", "grip": "Middle1.",
            "leg": "UpperLeg.", "shin": "LowerLeg.", "foot": "Foot."}[role] + side.upper()


def _ours(role, side):
    return role + ("_" + side if side else "")


LIMB = {"arm": "fore", "fore": "hand", "hand": "grip", "leg": "shin", "shin": "foot"}


def two(sk, src, clip, a=0.0, b=1.0, loop=False, arms=0.0, legs=0.0, ground=True, body=1.0, hop=1.0, root=False):
    """Two-legged clip on a two-legged skeleton: each part points where the source's part points.
    arms / legs: degrees to bring them in towards the body, for sources drawn broader than the target."""
    S = Source.get(src) if isinstance(src, str) else src
    who = _ours if S is src else (_kay if src.startswith("kaykit") else _quat)
    R, P = S.play(clip, a, b)
    n = len(R)
    c = Clip(sk, n)
    G = np.zeros((n, len(sk.names), 4))
    rest0 = S.R0

    def delta(j):
        i = S.at[j]
        return qmul(R[:, i], qinv(rest0[i]))
    for i, nm in enumerate(sk.names):
        p = sk.parents[i]
        up = G[:, p] if p >= 0 else np.repeat([[0, 0, 0, 1.0]], n, 0)
        base, _, side = nm.rpartition("_")
        side = side if base else ""
        if nm in ("hips", "spine", "chest", "head") or base in ("foot", "toe", "clav") and side in ("l", "r"):
            try:
                g = delta(who(base or nm, side))
            except KeyError:
                c.r[:, i] = sk.r[i]
                G[:, i] = qmul(up, c.r[:, i])
                continue
            if nm in ("hips", "spine", "chest") and body != 1:
                g = part(g, body)
        elif nm == "neck":
            q0, q1 = delta(who("chest", "")), delta(who("head", ""))
            g = unit(q0 + q1 * np.where((q0 * q1).sum(-1, keepdims=True) < 0, -1, 1))
        elif base in LIMB and side in ("l", "r"):
            j0, j1 = who(base, side), who(LIMB[base], side)
            if j1 not in S:  # a hand without fingers turns with the forearm's frame
                j1 = who("fore", side)
            bone = "fore_" + side if base == "hand" else nm
            to = "hand_" + side if base == "hand" else LIMB[base] + "_" + side
            d_t = sk.P0[sk.at[to]] - sk.P0[sk.at[bone]]
            d_s = (S.P0[S.at[j1]] - S.P0[S.at[j0]]) * (-1 if base == "hand" and "fore" in j1 else 1)
            g = qmul(delta(j0), between(d_t, d_s))
            out = 1 if side == "l" else -1
            if base in ("arm", "fore", "hand") and arms:
                g = qmul(qmul(G[:, sk.at["chest"]], qmul(axis((0, 0, 1.0), -arms * out), qinv(G[:, sk.at["chest"]]))), g)
            if base in ("leg", "shin") and legs:
                g = qmul(axis((0, 0, 1.0), -legs * out), g)
        elif S is src and nm in S:
            c.r[:, i] = S.own.r[:, S.at[nm]]
            G[:, i] = qmul(up, c.r[:, i])
            c.done.add(nm)
            continue
        else:  # hair, wings, cloth: ride along
            c.r[:, i] = sk.r[i]
            G[:, i] = qmul(up, c.r[:, i])
            continue
        g = qmul(g, sk.R0[i])
        c.r[:, i] = qmul(qinv(up), g)
        G[:, i] = g
        c.done.add(nm)
    h = S.at[who("hips", "")]
    k = sk.P0[sk.at["leg_l"], 1] / S.P0[S.at[who("leg", "l")], 1]
    move = (P[:, h] - S.P0[h]) * k
    if not root:
        if loop:
            move -= np.linspace(0, 1, n)[:, None] * (move[-1] - move[0]) * (1, 0, 1)
        move[:, [0, 2]] -= move[:, [0, 2]].mean(0) if loop else move[:1, [0, 2]]
    c.t[:, sk.at["hips"]] += move * (1, hop, 1)
    if ground:  # the lower foot stands as high as the source's lower foot did
        _, Q = c.fk()
        f = [sk.at["foot_l"], sk.at["foot_r"]]
        sf = [S.at[who("foot", "l")], S.at[who("foot", "r")]]
        want = sk.P0[f[0], 1] + ((P[:, sf, 1] - S.P0[sf, 1]).min(1)) * k * hop
        c.t[:, sk.at["hips"], 1] += gaussian_filter1d(want - Q[:, f, 1].min(1), 1.0, mode="wrap" if loop else "nearest")
    return c.closed() if loop else c


# ---- four legs ----
ANIMAL = {"body": "Body", "hips": "Back", "chest": "Torso3", "neck": "Neck2", "head": "Head", "tail": ["Tail1", "Tail3", "Tail6", "Tail8"],
          "fl": ("FrontUpperLeg.L", "FF.L"), "fr": ("FrontUpperLeg.R", "FF.R"), "bl": ("BackLeg.L", "FFB.L"), "br": ("BackLeg.R", "FFB.R")}
DEER = {**ANIMAL, "tail": ["Tail1", "Tail2", "Tail3"]}
HEAVY = {"body": "Body", "hips": "Body", "chest": "Torso", "neck": "Neck", "head": "Head", "tail": ["Tail1", "Tail3", "Tail5"],
         "fl": ("FrontLeg.L", "FrontFoot.L"), "fr": ("FrontLeg.R", "FrontFoot.R"), "bl": ("BackLeg.L", "BackFoot.L"), "br": ("BackLeg.R", "BackFoot.R")}
BEAST = {"wolf": ANIMAL, "fox": ANIMAL, "stag": DEER, "triceratops": HEAVY}


def reach(c, sk, leg, target, foot, pole=None, parts=("leg_", "shin_", "foot_")):
    """Bends a leg of two parts so that its foot is at target. foot: how the foot itself is turned (in the body's space)."""
    a, b, f = (sk.at[p + leg] for p in parts)
    R, P = c.fk()
    up = sk.parents[a]
    A0, B0, F0 = sk.P0[a], sk.P0[b], sk.P0[f]
    l1, l2 = np.linalg.norm(B0 - A0), np.linalg.norm(F0 - B0)
    d0 = unit(F0 - A0)
    off = (B0 - A0) - d0 * ((B0 - A0) @ d0)
    if pole is None:
        pole = off if np.linalg.norm(off) > 0.07 * (l1 + l2) and len(leg) > 1 else np.array([0, 0, -1.0 if leg[0] == "b" else 1.0])
    pole0 = unit(pole - d0 * (pole @ d0))
    A = P[:, a]
    to = target - A
    L = np.linalg.norm(to, axis=1)
    cap = (l1 + l2) * 0.995
    L2 = np.where(L > cap * 0.94, cap - (cap * 0.06) * np.exp(-(L - cap * 0.94) / (cap * 0.06)), L)  # eases into a straight leg
    d = to / np.maximum(L, 1e-6)[:, None]
    x = np.clip((l1 * l1 - l2 * l2 + L2 * L2) / (2 * L2 * l1), -1, 1)
    pw = qrot(R[:, up], pole0)
    pw = unit(pw - d * (pw * d).sum(1, keepdims=True))
    B = A + (d * x[:, None] + pw * np.sqrt(1 - x * x)[:, None]) * l1
    F = A + d * L2[:, None]

    def frame(v, p):
        y = unit(v)
        z = unit(p - y * (p * y).sum(-1, keepdims=True))
        return from_axes(np.cross(y, z), y, z)

    def turn(v0, v1):
        o = np.array([1.0, 0, 0]) if abs(pole0[0]) < 0.8 else np.array([0, 0, 1.0])
        s0 = np.cross(d0, pole0)
        s1 = np.cross(d, pw)
        return qmul(frame(v1, s1), qinv(frame(v0[None], s0[None])))
    ga, gb = qmul(turn(B0 - A0, B - A), sk.R0[a]), qmul(turn(F0 - B0, F - B), sk.R0[b])
    c.r[:, a] = qmul(qinv(R[:, up]), ga)
    c.r[:, b] = qmul(qinv(ga), gb)
    c.r[:, f] = qmul(qinv(gb), qmul(foot, sk.R0[f]))


def four(sk, src, clip, a=0.0, b=1.0, loop=False, stride=1.0, lift=1.0, body=0.8, bob=1.0, head=0.8, tail=1.0, stand="Idle", low=None, wide=1.0):
    """Four-legged clip: the feet go where the source's feet go (from where ours stand), legs bend to reach them, the body follows."""
    S, M = Source.get(src), BEAST[src]
    pre = "Triceratops_" if src == "triceratops" else ""
    R, P = S.play(pre + clip, a, b)
    R1, P1 = S.play(pre + stand)
    base, ref = {j: S.at[j] for j in S.names}, {}
    for j in S.names:
        i = S.at[j]
        q = steady(R1[:, i])
        ref[j] = (unit(q.mean(0)), P1[:, i].mean(0))
    n = len(R)
    c = Clip(sk, n)

    def delta(j, k=1.0):
        return part(qmul(R[:, S.at[j]], qinv(ref[j][0])), k)
    ks = {l: sk.P0[sk.at["leg_" + l], 1] / max(ref[M[l][0]][1][1], 1e-6) for l in ("fl", "bl")}
    k = (ks["fl"] + ks["bl"]) / 2
    G = {}
    mv = (P[:, S.at[M["body"]]] - ref[M["body"]][1]) * k
    if loop:
        mv -= np.linspace(0, 1, n)[:, None] * (mv[-1] - mv[0]) * (1, 0, 1)
        mv[:, [0, 2]] -= mv[:, [0, 2]].mean(0)
    chain = [("hips", M["hips"], body), ("spine", M["hips"], body), ("chest", M["chest"], body), ("neck", M["neck"], head), ("head", M["head"], head)]
    chain += [("tail%d" % (i + 1), j, tail) for i, j in enumerate(M["tail"])]
    for t, j, w in chain:
        if t in sk:
            i = sk.at[t]
            g = qmul(delta(j, w), sk.R0[i])
            p = sk.parents[i]
            c.r[:, i] = qmul(qinv(G[p]) if p in G else sk.r[p] * 0 + np.array([0, 0, 0, 1.0]) if p >= 0 else np.array([0, 0, 0, 1.0]), g)
            G[i] = g
            c.done.add(t)
    c.t[:, 0] += mv * (0.6, bob, 0.6)
    for l in ("fl", "fr", "bl", "br"):
        foot = M[l][1]
        m = (P[:, S.at[foot]] - ref[foot][1]) * k * np.array([0.5 * wide, lift, stride])
        if low is not None:
            m[:, 1] = np.maximum(m[:, 1], low)
        tgt = sk.P0[sk.at["foot_" + l]] + m
        reach(c, sk, l, tgt, delta(foot, 0.75))
        c.done |= {"leg_" + l, "shin_" + l, "foot_" + l}
    return c.closed() if loop else c


def soles(sk, c, feet):
    """Where the feet are; a leg without a foot of its own ends at the ground below its last joint."""
    R, P = c.fk()
    out = []
    for f in feet:
        i = sk.at[f]
        out.append(P[:, i] if f.startswith("foot_") else P[:, i] + qrot(R[:, i], np.array([0, 0.03 - sk.P0[i, 1], 0])))
    return out


def pace(sk, c, feet, ax=2):
    """How fast the ground goes by under the feet that carry the weight, metres a second at size 1. Below zero the clip walks backwards."""
    v = []
    for p in soles(sk, c, feet):
        d = -(p[1:, ax] - p[:-1, ax]) * FPS
        h = (p[1:, 1] + p[:-1, 1]) / 2
        w = h < np.quantile(h, 0.3) + 0.03 * np.ptp(h)
        v += list(d[w])
    return float(np.median(v)) if v else 0.0


# ---- finishing ----
def stretch(q, k):
    """A turn made k times as large."""
    q = np.where(q[..., 3:] < 0, -q, q)
    s = np.linalg.norm(q[..., :3], axis=-1, keepdims=True)
    a = np.arctan2(s, q[..., 3:]) * k
    return np.concatenate([q[..., :3] / np.maximum(s, 1e-9) * np.sin(a), np.cos(a)], -1)


def stride(c, k, legs=("leg_l", "leg_r")):
    for b in legs:
        i = c.sk.at[b]
        q = c.r[:, i]
        c.r[:, i] = np.where(np.linalg.norm(q[..., :3], axis=-1, keepdims=True) > 1e-6, stretch(q, k), q)
    return c


def borrow(c, w, loop):
    """Hair, cloth, wings, ears and jaw keep the movement written for them, stretched to the length of the free clip."""
    n, m = len(c.r), len(w.r)
    turns = max(1, round((n - 1) / (m - 1))) if loop else 1
    x = np.linspace(0, turns, n)
    x = np.where((x % 1 < 1e-9) & (x > 0) & (np.arange(n) == n - 1), 1.0, x % 1) * (m - 1)
    v = w.at(np.minimum(x, m - 1))
    for i, nm in enumerate(c.sk.names):
        if nm not in c.done and i:
            c.r[:, i], c.t[:, i] = v.r[:, i], v.t[:, i]
    return c


def plant(c, slack=0.05):
    """For moves on the spot: feet that were not lifted stay where they stand, and none sinks into the ground."""
    sk = c.sk
    legs = [l for l in ("l", "r", "fl", "fr", "bl", "br") if "foot_" + l in sk and "shin_" + l in sk]
    R, P = c.fk()
    for l in legs:
        i = sk.at["foot_" + l]
        home, p = sk.P0[i], P[:, i]
        up = gaussian_filter1d(np.clip((p[:, 1] - home[1]) / (slack * 3) - 0.3, 0, 1), 1.2)[:, None]
        k = up * up * (3 - 2 * up)
        to = home * (1 - k) + np.maximum(p, [-9, home[1], -9]) * k
        flat = np.array([0, 0, 0, 1.0]) * (1 - k) + steady(np.where(R[:, i, 3:] < 0, -R[:, i], R[:, i])) * k
        reach(c, sk, l, to, unit(flat))
    return c


def strike(c, joints):
    """The moment a blow lands, as a share of the clip: just after the fastest forward or downward moment."""
    _, P = c.fk()
    v = np.max([np.linalg.norm(np.diff(P[:, c.sk.at[j]], axis=0) * (0.5, 1, 1), axis=1) for j in joints if j in c.sk], 0)
    v = gaussian_filter1d(v, 1.0)
    return min(1.0, (int(v.argmax()) + 1.5) / (len(c.r) - 1))


def aimed(c, joints, at, share):
    """Cuts a blow so that it lands at the share `at`, keeping `share` of its length."""
    n = len(c.r) - 1
    h, d = strike(c, joints) * n, share * n
    return c.at(np.linspace(max(0, h - at * d), min(n, h + (1 - at) * d), max(8, int(d) + 1)))


def above(c, floor):
    """Hands that would go into the ground rest on it."""
    sk = c.sk
    for l in ("l", "r"):
        R, P = c.fk()
        i = sk.at["hand_" + l]
        if P[:, i, 1].min() < floor:
            reach(c, sk, l, np.maximum(P[:, i], [-99, floor, -99]), qmul(R[:, i], qinv(sk.R0[i])), np.array([0, 0, -1.0]), ("arm_", "fore_", "hand_"))
    return c


def fingers(c, curl, grip=None):
    """Closes the hands by so many degrees at each joint. grip: the same for a right hand that holds a tool."""
    sk = c.sk
    if "fing1_l" not in sk:
        return c
    for l in ("l", "r"):
        p = {b: sk.P0[sk.at[b + "_" + l]] for b in ("hand", "fing1", "fing2", "thumb1")}
        d = unit(p["fing1"] - p["hand"])
        side = p["thumb1"] - p["hand"]
        side = unit(side - d * (side @ d)) * (1 if l == "l" else -1)  # across the palm, towards the thumb
        for b in ("fing1_", "fing2_"):
            c.r[:, sk.at[b + l]] = axis(side, np.full(len(c.r), -(curl if grip is None or l == "l" else max(curl, grip))))
    return c

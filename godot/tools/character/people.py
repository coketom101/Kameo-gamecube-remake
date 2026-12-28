"""The people of Rootholm, remade: upright animals (original designs) with sculpted heads, combed fur, eyelids that close, and clothes cut
over the free body. python3 build.py olm tansy grumble nib pearl"""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import ConvexHull, cKDTree

import shapes
from bake import fbm, noise
from clay import Clay, scatter, thin, turn, unwrap
from figure import Figure
from forge import Part, Skin, ball, frames, grid, outwards, smooth, spline, tube, unit
from person import Person, Y
from surface import bump, f32

X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
rgb = lambda *c: np.array(c, float)
EARS = lambda x, y, z: [("ear_l", "head", (x, y, z)), ("ear_r", "head", (-x, y, z))]


def blend(a, b, k):
    return np.asarray(a) * (1 - k[:, None]) + np.asarray(b) * k[:, None]


class Folk(Person):
    SIZE = {"skin": 2048, "cloth": 2048, "hair": 512, "eye": 256}
    HAIR = ([0.55, 0.54, 0.53], [0.84, 0.83, 0.82], [1.0, 1.0, 1.0])  # nearly white: every lock brings its own colour
    HEAD = rgb(0, 1.10, 0.02)
    extra = ()

    def __init__(self, name):
        self.name, self.parts, self.shapes = name, [], {k: True for k in ("blink", "smile", "open", "fierce", "wow", "sad")}
        self.rng = np.random.default_rng(len(name) * 7 + 3)
        self.F = F = Figure(shapes.FOLK[name], head=1.0, eyes=1.0, hands=1.25, tall=1.1, short=0, wide=1, extra=list(self.extra))
        hip = F.J["leg_l"][1]
        neck = F.J["neck"][1]
        leg, up, w = self.LEG, (0.945 - hip * self.LEG) / (neck - hip), self.WIDE

        def warp(p):
            y = p[..., 1]
            return np.stack([p[..., 0] * w, np.where(y < hip, y * leg, hip * leg + (y - hip) * up), p[..., 2] * w * 0.96], -1)
        own = {e[0] for e in self.extra}
        F.H.v = F.v = warp(F.v)
        F.J = {b: (j if b in own else warp(j)) for b, j in F.J.items()}
        self.B = F.bones
        body = F.H.span("body")
        self.skin = Skin(F.v[body], F.W[body])
        self.build()

    def finish(self):
        """The full size, after the painting (which works in the measures of the grown-ups)."""
        for p in self.parts:
            p.v = p.v * self.SCALE
            p.shapes = {k: v * self.SCALE for k, v in p.shapes.items()}
        self.F.J = {b: j * self.SCALE for b, j in self.F.J.items()}
    LEG, WIDE, SCALE = 0.72, 1.22, 1.0

    # ---- helpers ----
    def mat(self, p, **m):
        p.mat = m
        return p

    def add(self, p, look, m, tex="cloth", bone=None, dens=1.0, name=""):
        self.put(p, look, tex, bone=bone, dens=dens, name=name)
        p.mat = m
        return p

    def locks(self, roots, dirs, outs, long, wide, col, bone, n=6, sides=5, curl=0.0, drop=0.0, thick=0.35, jitter=0.12):
        """Tufts of fur: flat, pointed, lying along dirs. col(place) gives their colour."""
        rng = self.rng
        long, wide = np.broadcast_to(long, len(roots)), np.broadcast_to(wide, len(roots))
        t = np.linspace(0, 1, n)
        out = []
        for i, (r, d, o) in enumerate(zip(roots, dirs, outs)):
            d = unit(d + rng.normal(0, jitter, 3))
            o = unit(o - d * (o @ d))
            L = long[i] * rng.uniform(0.75, 1.25)
            c = r - o * wide[i] * 0.35 + d * (t * L)[:, None] + o * (curl * L * np.sin(np.pi * t * 0.8))[:, None] - Y * (drop * L * t * t)[:, None]
            w = wide[i] * np.sin(np.pi * (0.16 + 0.84 * t)) ** 0.8 * (1 - 0.35 * t) + 0.0004
            p = tube(c, w, w * thick, np.repeat(o[None], n, 0), sides)
            k = rng.uniform(0.86, 1.10)
            p.c = np.clip(np.asarray(col(np.repeat(r[None], len(p.v), 0))) * k, 0, 1)
            out.append(p)
            self.put(p, "hair", "hair", bone=bone, name="tuft")
        return out

    def lathe(self, prof, c, n=40, wob=None, squash=(1, 1), T=None):
        """Turns a profile [(radius, height)] round the vertical through c. q = (along the profile, round)."""
        prof = np.asarray(prof, float)
        a = np.linspace(0, 2 * np.pi, n + 1)
        P = np.stack([prof[:, :1] * np.sin(a) * squash[0], np.repeat(prof[:, 1:], n + 1, 1), prof[:, :1] * np.cos(a) * squash[1]], -1)
        if wob is not None:
            P = P + wob(prof[:, 0][:, None], a[None])
        P[:, -1] = P[:, 0]
        if T is not None:
            P = P @ np.asarray(T).T
        p = grid(P + np.asarray(c))
        q = grid(P)
        if (q.normals()[:, 1] * 1.0 + (q.v * [1, 0, 1] * q.normals()).sum(1) * 6).sum() < 0:
            p.f = p.f[:, ::-1].copy()
        return p

    def shell(self, group, bones, share, look, m, inflate, relax, clip=None, hem=0.006, dens=1.0, name="", low=None):
        """Cloth cut over the body wherever these bones hold it."""
        p = self.cut(group, lambda p: (self.w(p.W, *bones) > share) & (True if low is None else low(p)), look)
        p.relax(relax, 0.5).inflate(inflate).relax(3, 0.4)
        if clip is not None:
            p = p.clip(clip(p))
            p = tidy(p)
        raw = p.take(np.ones(len(p.f), bool))
        raw.W = p.W.copy()
        self.add(p.hem(hem) if hem else p, look, m, dens=dens, name=name)
        return raw

    def piping(self, p, r, look, m, keep=lambda c: True, points=40, dens=0.5):
        for q in p.rims():
            c = p.v[q]
            if keep(c):
                nn = self.smooth_loop(p.normals()[q], 1, points)
                self.add(tube(self.smooth_loop(c, 1, points), r, r, unit(nn), 6), look, m, dens=dens, name="piping")

    def drape(self, ring, y1, flare, look, m, pleats=11, amp=0.012, a0=-180, a1=180, off=0.0, rows=16, cols=96, hem=0.006, scallop=0.0, name="drape", leg=0.72, dens=1.1, hang=0.75, back=1.0):
        """Cloth that hangs from a closed ring round the waist down to y1, in folds. Angles from the front, positive to the left."""
        mid = np.array([0, 0, ring[:, 2].mean()])
        ang = np.degrees(np.arctan2(ring[:-1, 0], ring[:-1, 2] - mid[2]))
        o = np.argsort(ang)
        A, R, H = ang[o], np.hypot(ring[:-1, 0], ring[:-1, 2] - mid[2])[o], ring[:-1, 1][o]
        A3, R3, H3 = np.r_[A - 360, A, A + 360], np.r_[R, R, R], np.r_[H, H, H]
        a = np.linspace(a0, a1, cols + 1)
        r0, y0 = np.interp(a, A3, R3) + off, np.interp(a, A3, H3)
        t = np.linspace(0, 1, rows)
        rad = np.radians(a)
        ph = 1.4 * np.sin(rad * 2 + 1.0) if a1 - a0 >= 359 else 0
        fold = np.sin(rad * pleats + ph) + 0.35 * np.sin(rad * pleats * 2 + 1.3 + 2 * ph)
        low = y1 - scallop * np.cos(rad * pleats * 1.0) if np.isscalar(y1) else y1(a)
        r = r0[None] + (flare * (1 + (back - 1) * smooth(60, 170, np.abs(a))))[None] * t[:, None] ** hang + amp * (t[:, None] ** 0.8) * fold[None]
        y = y0[None] * (1 - t[:, None]) + low * t[:, None]
        P = np.stack([np.sin(rad) * r, y, mid[2] + np.cos(rad) * r], -1)
        if a1 - a0 >= 359:
            P[:, -1] = P[:, 0]
        p = outwards(grid(P), np.repeat(np.stack([y[:, 0] * 0, y[:, 0], y[:, 0] * 0 + mid[2]], 1), cols + 1, 0))
        p.q = np.c_[p.q[:, 0], np.tile(a / 360 + 0.5, rows)]
        self.hang(p, y0.mean(), leg)
        n = p.normals()
        li = Part(p.v - n * hem, p.f[:, ::-1].copy(), p.W.copy(), p.q.copy())
        self.add(li, "plain", dict(a=np.asarray(m["b"]) * 0.75, b=np.asarray(m["b"]) * 0.55, rough=0.8, rim=0.0), dens=0.35, name="lining")
        self.add(p.hem(hem), look, m, dens=dens, name=name)
        p.fold = fold
        return p

    def hang(self, p, top, leg=0.72):
        """Weights for hanging cloth: the hips above, the thighs below, evenly from side to side."""
        h = smooth(0.0, 0.26, top - p.v[:, 1]) * leg
        left = smooth(-0.13, 0.13, p.v[:, 0])
        side = np.clip(np.abs(p.v[:, 0]) / 0.10, 0.55, 1)
        W = np.zeros((len(p.v), len(self.B)))
        W[:, self.B.index("leg_l")], W[:, self.B.index("leg_r")] = h * left * side, h * (1 - left) * side
        W[:, self.B.index("hips")] = 1 - W.sum(1)
        p.W = W

    def boots(self, top, look, m, m_sole, m_rim, r=0.007, inflate=0.010):
        J = self.F.J
        p = self.cut("helper-tights", lambda p: (self.w(p.W, "shin_l", "shin_r", "foot_l", "foot_r", "toe_l", "toe_r") > 0.4) & (p.v[:, 1] < top + 0.1), look)
        p.relax(14, 0.5).inflate(inflate + 0.008 * (1 - smooth(0.04, 0.12, p.v[:, 1]))).relax(3, 0.4)
        p.v[:, 1] = np.maximum(p.v[:, 1], 0.012)
        for l, sx in (("l", 1), ("r", -1)):
            q = p.take((p.v[p.f][:, :, 0].mean(1) * sx) > 0)
            q = q.clip(q.v[:, 1] - top)
            rim = self.smooth_loop(q.v[max(q.rims(), key=lambda r: q.v[r, 1].mean())], 1, 28)
            nn = unit((rim - rim.mean(0)) * [1, 0, 1])
            self.add(q.hem(0.006), look, m, name="boot")
            self.add(tube(rim, r, r, nn, 8), look, m_rim, dens=0.6, name="boot rim")
            g = q.v[q.v[:, 1] < 0.05][:, [0, 2]]
            h = g[ConvexHull(g).vertices]
            t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[h, h[:1]], axis=0), axis=1))]
            e = np.linspace(0, t[-1], 33)
            h = self.smooth_loop(np.c_[np.stack([np.interp(e, t, np.r_[h[:, i], h[:1, i]]) for i in range(2)], 1), e * 0], 2)[:, :2]
            c = h[:-1].mean(0)
            d = unit(h - c)
            P = np.stack([np.stack([h[:, 0] + d[:, 0] * o, np.full(len(h), y), h[:, 1] + d[:, 1] * o], 1) if o > -0.5 else np.tile([c[0], y, c[1]], (len(h), 1)) for o, y in ((0.004, 0.024), (0.008, 0.020), (0.008, 0.003), (0.004, 0.0), (-0.9, 0.0))])
            self.add(outwards(grid(P), np.array([c[0], 0.012, c[1]])), look, m_sole, dens=0.5, name="sole")

    def paws(self, m, fore=0.45):
        """Hands (and what shows of the forearms) in fur."""
        def arm(p):
            k = np.zeros(len(p.v), bool)
            for s in "lr":
                k |= (self.w(p.W, "fore_" + s) > 0.4) & (self.along(p.v, "fore_" + s, "hand_" + s) > fore)
                k |= self.w(p.W, *[b + s for b in ("hand_", "fing1_", "fing2_", "thumb1_", "thumb2_")]) > 0.35
            return k
        p = self.cut("body", arm, "fur")
        p.relax(2, 0.3).inflate(0.003)
        self.add(p, "fur", m, "skin", dens=1.5, name="paws")
        return p

    # ---- the head ----
    def head(self, c, m, tris=9000, bone="head", step=0.0085, dens=1.6, name="head", mouth=None):
        """The whole head in one skin. mouth: (height of the lips in front, height of the corners, depth of the corners)."""
        p = unwrap(thin(c.mesh(step), tris))
        if mouth is not None:
            m = dict(m)
            p = self.lips(p, m, *mouth)
        W = np.zeros((len(p.v), len(self.B)))
        k = smooth(0.93, 1.02, p.v[:, 1])
        W[:, self.B.index(bone)], W[:, self.B.index("neck")] = k, 1 - k
        p.W = W
        self.put(p, "fur", "skin", dens=dens, name=name)
        p.mat = m
        return p

    def lips(self, p, m, yf, yc, zc):
        """Cuts the mouth into a closed head along a curved sheet. The lower side turns with the jaw; between the two hangs a bag for the inside."""
        lipz = p.v[(np.abs(p.v[:, 0]) < 0.02) & (np.abs(p.v[:, 1] - yf) < 0.012), 2].max()
        sheet = lambda z: yf + (yc - yf) * (np.clip((lipz - z) / (lipz - zc), 0, 1.0) ** 2.2)
        s = p.v[:, 1] - sheet(p.v[:, 2])
        up, low = p.clip(-s), p.clip(s)
        n = len(up.v)
        q = up.add(low)
        s = q.v[:, 1] - sheet(q.v[:, 2])
        lower = np.arange(len(q.v)) >= n
        z = q.v[:, 2] - zc
        near = lambda z: smooth(0.0, 0.028, z)
        w = np.maximum(near(z), smooth(0, 0.05, -s) * smooth(-0.075, 0.0, z)) * lower * smooth(0.15, 0.07, -s)
        # the line of the lips, from one corner round the front to the other
        rim = np.flatnonzero((np.abs(s[:n]) < 1e-5) & (z[:n] > 0))
        a = np.arctan2(q.v[rim, 0], z[rim] + 0.004)
        o = np.argsort(a)
        L = q.v[rim[o]]
        L = L[np.r_[True, np.linalg.norm(np.diff(L, axis=0), axis=1) > 1e-6]]
        self.CORNER = rgb((L[-1, 0] - L[0, 0]) / 2, yc, zc)
        k = near(L[:, 2] - zc)
        rows, ww = [], []
        for side, sign in ((0, 1), (1, -1)):
            R = []
            for f, d in ((1.0, 0.0), (0.93, 0.0015), (0.70, 0.010), (0.35, 0.013), (0.0, 0.006)):
                x, zz = L[:, 0] * (0.55 + 0.45 * f), zc + (L[:, 2] - zc) * f
                R.append(np.stack([x, sheet(zz) + sign * d * np.minimum(1, k * 1.0), zz], 1) if f < 1 else L)
            rows += R if side == 0 else R[::-1]
            ww += [k * side] * 5
        bag = grid(np.stack(rows))
        top = np.arange(len(bag.v)) < 5 * len(L)
        if (bag.normals()[top, 1]).mean() > 0:
            bag.f = bag.f[:, ::-1].copy()
        self.add(bag, "plain", dict(a=rgb(0.62, 0.17, 0.18), b=rgb(0.36, 0.08, 0.10), rough=0.4, rim=0.0), "cloth", "head", 0.5, "mouth")
        self.faces(bag, np.concatenate(ww))
        front = zc + (lipz - zc) * 0.40
        t = ball([0, 0, 0], 1.0, 8, 14, ((L[-1, 0] - L[0, 0]) * 0.19, 0.0070, (lipz - zc) * 0.36))
        t.v = t.v + np.stack([t.v[:, 0] * 0, sheet(t.v[:, 2] + front) - 0.013, t.v[:, 0] * 0 + front], 1)
        self.add(t, "plain", dict(a=rgb(0.90, 0.42, 0.42), b=rgb(0.74, 0.26, 0.28), rough=0.3), "cloth", "head", 0.5, "tongue")
        self.faces(t, True)
        m["line"] = lambda x: np.where((x[:, 2] > zc - 0.004) & (x[:, 2] > 0), x[:, 1] - sheet(x[:, 2]), 1.0)
        # lips roll in a little
        N = q.normals()
        g = np.exp(-(s / 0.006) ** 2) * near(z)
        self.faces(q, w)
        d = N * (g * 0.0028)[:, None]
        q.v = q.v - d
        q.shapes = {k: x - d for k, x in q.shapes.items()}
        return q

    # where the mouth is; every villager sets these
    CORNER, HINGE, GAPE = rgb(0.05, 1.05, 0.15), rgb(0, 1.06, 0.02), 17

    def faces(self, p, jaw=False):
        """Smile, talk and wide eyes for a piece of the face."""
        C, v = self.CORNER, p.v
        d = np.linalg.norm((np.abs(v[:, :1]) * [1, 0, 0] + v * [0, 1, 1] - C) * [1, 1, 0.8], axis=1)
        k = np.exp(-(d / 0.034) ** 2)[:, None]
        s = np.sign(v[:, :1]) * smooth(0, 0.02, np.abs(v[:, :1]))
        up = k * np.concatenate([s * 0.007, k * 0 + 0.015, k * 0 - 0.004], 1)
        p.shapes["smile"] = v + up
        p.shapes["sad"] = v - k * np.concatenate([s * 0.002, k * 0 + 0.010, k * 0], 1)
        if jaw is not False:
            k = (np.ones(len(v)) if jaw is True else jaw)[:, None]
            o = (v - self.HINGE) @ turn(x=self.GAPE).T + self.HINGE
            o = v + (o - v) * k
            p.shapes["open"] = o
            p.shapes["wow"] = v + (o - v) * 0.6
            p.shapes["smile"] = v + (o - v) * 0.10 + up
        return p

    def eyes(self, c, r, m, out=20, upper=36, lower=-46, tilt=0, lash=None, edge=rgb(0.10, 0.07, 0.07)):
        """Eyeballs that look ahead, with lids of fur that can close. upper, lower: how far the lids stand open, in degrees."""
        self.eye = {}
        for sx in (1, -1):
            C = np.asarray(c, float) * [sx, 1, 1]
            self.eye[sx] = (C, r)
            T = turn(y=out * sx) @ turn(z=tilt * sx)
            e = ball([0, 0, 0], 1.0, 14, 24)
            th, a = np.arccos(np.clip(e.v[:, 2], -1, 1)), np.arctan2(e.v[:, 1], e.v[:, 0])
            e.uv = 0.5 + 0.5 * np.stack([np.cos(a), np.sin(a)], 1) * (th / (np.pi * 0.62))[:, None].clip(0, 1)
            e.v = e.v @ turn(y=out * sx * 0.55).T * r + C
            self.put(e.take((th < np.pi * 0.62)[e.f].all(1)), "eye", "eye", bone="head")
            n = 20
            th = np.radians(np.linspace(6, 174, n + 1))
            meet = -16

            def lid(top, a_edge, a_back, R=1.075):
                # rows from the edge of the lid (thick, rounded) back into the head
                ph = np.radians(np.r_[a_edge, a_edge, np.linspace(a_edge, a_back, 9)[1:]])
                rr = np.r_[0.97, R - 0.02, np.full(8, R)] * r
                rr[2:4] = r * (R + 0.012)
                bow = np.sin(th)
                P = []
                for i, (f, q) in enumerate(zip(ph, rr)):
                    P.append(np.stack([np.cos(th) * q, bow * np.sin(f) * q, bow * np.cos(f) * q], 1))
                return np.stack(P) @ T.T + C
            for top, ea, eb in ((True, upper, 128), (False, lower, -128)):
                p = grid(lid(top, ea, eb))
                p = outwards(p, C)
                v = lambda x: lid(top, x, eb).reshape(-1, 3)
                self.put(p, "lid", "skin", bone="head", dens=2.0, name="lid")
                p.mat = dict(m, edge=edge)
                p.shapes["blink"] = v(meet + (2 if top else -2))
                p.shapes["smile"] = v(ea - 4 if top else ea + 16)
                p.shapes["fierce"] = v(ea - 14 if top else ea + 10)
                p.shapes["wow"] = v(ea + 12 if top else ea - 6)
                p.shapes["sad"] = v(ea - 12 if top else ea)
                if top and lash:
                    t = np.linspace(0, 1, n + 1)
                    for k_, f in (("", ea), ("blink", meet + 2), ("smile", ea - 4), ("fierce", ea - 14), ("wow", ea + 12), ("sad", ea - 12)):
                        E = lid(True, f, eb)[1]
                        o = unit(E - C)
                        ln = r * lash * (0.35 + 0.65 * smooth(0.45, 0.95, t[::-1])) * smooth(0, 0.10, t) * smooth(0, 0.06, t[::-1])
                        tip = E + (o + Y * 0.6) * ln[:, None]
                        P = np.stack([E - Y * 0.001, tip, E + o * 0.002 + Y * 0.003, E - Y * 0.001], 1)
                        if k_ == "":
                            q = outwards(grid(P), C)
                            self.put(q, "lash", "eye", bone="head")
                        else:
                            q.shapes[k_] = P.reshape(-1, 3)

    def brows(self, pts, col, wide=0.010, n=7, long=0.05, bone="head", lift=0.0):
        """Tufts over the eyes that carry the mood. pts: from the nose outwards, on the left side."""
        for sx in (1, -1):
            c = spline(np.asarray(pts, float) * [sx, 1, 1], n)
            d = unit(np.gradient(c, axis=0))
            t = np.linspace(0, 1, n)
            made = self.locks(c, d + Y * lift, np.repeat(unit(Z + Y * 0.4)[None], n, 0), long * (0.8 + 0.4 * np.sin(np.pi * t)), wide, lambda p: np.tile(col, (len(p), 1)), bone, n=6, jitter=0.07, thick=0.55)
            for p, k in zip(made, t):
                p.shapes["fierce"] = p.v + [0, -0.018 + 0.026 * k, 0.004]
                p.shapes["wow"] = p.v + [0, 0.016, 0]
                p.shapes["sad"] = p.v + [0, 0.012 - 0.026 * k, 0]
                p.shapes["smile"] = p.v + [0, 0.004, 0]

    def whiskers(self, c, n=3, long=0.15, col=(1, 1, 0.98), droop=0.25):
        for sx in (1, -1):
            for i in range(n):
                a = np.asarray(c, float) * [sx, 1, 1] + [0, -0.012 * i, -0.004 * i]
                d = unit([sx, 0.25 - 0.22 * i, 0.15])
                t = np.linspace(0, 1, 7)[:, None]
                p = tube(a + d * t * long - Y * droop * long * t * t, np.linspace(0.0016, 0.0004, 7), np.linspace(0.0016, 0.0004, 7), Z, 4)
                p.c = np.tile(rgb(*col), (len(p.v), 1))
                self.put(p, "hair", "hair", bone="head", name="whisker")
                self.faces(p)

    def ear(self, sx, root, d, face, long, wide, m, m_in, bone, cup=0.35, thick=0.012, round_=True, n=14, k=10, dens=1.3):
        """A thick, cupped ear: fur behind, bare skin in front."""
        d, face = unit(np.asarray(d, float) * [sx, 1, 1]), np.asarray(face, float) * [sx, 1, 1]
        face = unit(face - d * (face @ d))
        s = np.cross(d, face)
        t = np.linspace(0, 1, n)
        w = wide * (np.sin(np.pi * (0.20 + 0.80 * t)) ** 0.55 if round_ else np.sin(np.pi * (0.22 + 0.78 * t)) ** 0.8 * (1 - 0.35 * t))
        x = np.linspace(-1, 1, k)
        root = np.asarray(root, float) * [sx, 1, 1]

        def side(o, grow):
            ww = w[:, None] * grow
            b = cup * wide * (x[None] ** 2 - 0.4) * (0.4 + 0.6 * np.sin(np.pi * np.clip(t + 0.15, 0, 1)))[:, None]
            return root + d * (t * long * (1.0 if grow == 1 else 0.985))[:, None, None] + s * (ww * x)[..., None] + face * (b + o * (1 - x[None] ** 4) * np.sin(np.pi * np.clip(0.12 + 0.88 * t, 0, 1))[:, None] ** 0.5)[..., None]
        a, b = side(thick * 0.3, 0.97), side(-thick * 0.7, 1.0)
        for P, mm, look, f in ((a, m_in, "plain" if "col" not in m_in else "fur", face), (b, m, "fur", -face)):
            p = grid(P)
            if (p.normals() @ f).sum() < 0:
                p.f = p.f[:, ::-1].copy()
            self.add(p, look, mm, "skin", bone, dens, "ear")

    def bent(self, pts, r, look, m, sides=8, bone=None, dens=0.8, n=0, up=Z, name="", thick=None):
        c = spline(pts, n) if n else np.asarray(pts, float)
        r = np.broadcast_to(r, len(c)) if not np.ndim(r) or len(np.atleast_1d(r)) == len(c) else np.interp(np.linspace(0, 1, len(c)), np.linspace(0, 1, len(r)), r)
        return self.add(tube(c, r, r if thick is None else r * thick, up, sides), look, m, bone=bone, dens=dens, name=name)

    def tail(self, pts, radii, m, n=22, sides=14, bones=("tail1", "tail2", "tail3"), flat=1.0, rings=0):
        c = spline(pts, n)
        t = np.linspace(0, 1, n)
        r = np.interp(t, np.linspace(0, 1, len(radii)), radii)
        r[-1] = 0.001
        p = tube(c, r, r * flat, Y, sides)
        W = np.zeros((len(p.v), len(self.B)))
        x = np.repeat(t, sides + 1) * len(bones) - 0.5
        for i, b in enumerate(bones):
            W[:, self.B.index(b)] = np.clip(1 - np.abs(x - i), 0, 1)
        W[:, self.B.index(bones[0])] += np.clip(-x, 0, 1)
        W[:, self.B.index(bones[-1])] += np.clip(x - len(bones) + 1, 0, 1)
        p.W = W
        self.put(p, "fur", "skin", dens=1.2, name="tail")
        p.mat = m
        return p

    def grip(self, l="r"):
        """The middle of the closed hand."""
        J = self.F.J
        return (J["fing1_" + l] * 0.62 + J["thumb1_" + l] * 0.38) + rgb(0, -0.012, 0.004)

    def held(self, first, g):
        """Turns what was built upright from part number `first` on into a closed fist: along the thumb, which points ahead at rest."""
        R = turn(x=90)
        for p in self.parts[first:]:
            p.v = (p.v - g) @ R.T + g

    def claws(self, paw, long, r, col):
        """A claw on each finger tip."""
        J = self.F.J
        for l in "lr":
            H = J["hand_" + l]
            d = unit(J["fing2_" + l] - H)
            on = self.w(paw.W, "fing1_" + l, "fing2_" + l) > 0.4
            v = paw.v[on]
            side = J["thumb1_" + l] - H
            side = unit(side - d * (side @ d))
            t, s = (v - H) @ d, (v - H) @ side
            far = t > np.percentile(t, 45)
            e = np.quantile(s[far], np.linspace(0, 1, 5))
            tips = [(v[far & (s >= e[i]) & (s <= e[i + 1])][np.argmax(t[far & (s >= e[i]) & (s <= e[i + 1])])], d, "fing2_") for i in range(4)]
            th = self.w(paw.W, "thumb2_" + l) > 0.5
            if th.any():
                td = unit(J["thumb2_" + l] - J["thumb1_" + l])
                tips.append((paw.v[th][np.argmax(paw.v[th] @ td)], td, "thumb2_"))
            palm = unit(np.cross(d, side)) * (1 if l == "l" else -1)
            for q, dd, b in tips:
                self.bent([q - dd * 0.012, q + dd * long * 0.5 + palm * long * 0.04, q + dd * long + palm * long * 0.22], [r, r * 0.85, 0.0008], "plain", col, 7, b + l, n=8, up=side, name="claw", thick=0.7, dens=0.7)

    def flower(self, c, n, r, col, bone, yolk=rgb(0.98, 0.72, 0.18), petals=8):
        n = unit(np.asarray(n, float))
        a = unit(np.cross(n, Y + 0.01 * X))
        b = np.cross(n, a)
        for i in range(petals):
            w = 2 * np.pi * i / petals
            d = a * np.cos(w) + b * np.sin(w)
            p = self.petal(np.asarray(c) + d * r * 0.16, d + n * 0.28, n, r, r * 0.30, curl=-0.5, cup=0.3, n=6, m=4, stem=0.45)
            self.add(p, "plain", dict(a=np.asarray(col), b=np.asarray(col) * [0.86, 0.72, 0.70], rough=0.6), bone=bone, dens=0.8, name="petal")
        self.add(ball(np.asarray(c) + n * r * 0.08, r * 0.27, 6, 10), "plain", dict(a=yolk, b=yolk * 0.7, rough=0.7, deep=0.002), bone=bone, dens=0.8, name="yolk")

    def buckle(self, c, r, m, bone):
        t = np.linspace(0, 2 * np.pi, 21)
        s = 0.55
        P = np.asarray(c) + np.stack([np.sign(np.sin(t)) * np.abs(np.sin(t)) ** s * r, np.sign(np.cos(t)) * np.abs(np.cos(t)) ** s * r * 0.8, t * 0], 1)
        self.add(tube(P, 0.0058, 0.0058, Z, 7), "steel", m, bone=bone, dens=0.8, name="buckle")
        self.add(tube(np.asarray(c) + [[0, 0.7 * r, 0.004], [0, 0, 0.007], [0, -0.7 * r, 0.004]], 0.0036, 0.0036, Z, 6), "steel", m, bone=bone, dens=0.6, name="buckle")

    BRASS = dict(a=rgb(0.98, 0.80, 0.42), b=rgb(0.70, 0.46, 0.16))
    IRONM = dict(a=rgb(0.62, 0.64, 0.68), b=rgb(0.26, 0.28, 0.32))
    NOSE = dict(a=rgb(0.13, 0.10, 0.10), b=rgb(0.07, 0.05, 0.05), rough=0.18, deep=0.0008, rim=1.0)


def tidy(p, share=0.12):
    """Drops the scraps that a cut leaves behind."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    from forge import weld
    key = weld(p.v)
    f = key[p.f]
    n = key.max() + 1
    c = connected_components(coo_matrix((np.ones(len(f) * 2), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), shape=(n, n)), directed=False)[1][f[:, 0]]
    k = np.bincount(c)
    return p.take(k[c] > share * k.max())


def flow_face(nose, down=0.35):
    """Fur of a head runs away from the nose, back over the skull and down the neck."""
    def f(p):
        d = p - nose
        return unit(d * [1, 1, 1]) + Y * (-down - 0.7 * smooth(0.05, -0.12, p[:, 1] - nose[1]))[:, None]
    return f


WHO = ("olm", "tansy", "grumble", "nib", "pearl")


def make(name):
    import villagers
    return getattr(villagers, name.capitalize())(name)

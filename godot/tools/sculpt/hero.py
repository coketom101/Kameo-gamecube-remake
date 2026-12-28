"""One body for creatures that stand like people: a skeleton from a few measurements, and muscles, hands and feet over it.
Each creature's script brings its measurements, colours, head, clothes, plates and fins. The right side is +X; it looks to -Z."""
import importlib.util
import math
import os
from contextlib import contextmanager

import bake
import k64blend
import numpy as np
from mathutils import Matrix, Vector

from k64blend import Model, T, S, RX, RY, RZ
from quad import absolute, bez, spike, tube


def start(name, J, tris=17000, scale=1.0, tail=()):
    """J: hip, knee, ankle, shoulder, elbow, wrist of the right side, and waist, chest, neck, head, jaw."""
    m = Model(name)
    m.TRIS, m.SCALE, m.PAINT, m.RAGGED, m.SKIN = tris, scale, 0.003, 0.010, 0.030 * scale
    m.force_clay = True
    m.MELT, m.LID = 0.0065, 27
    m.J = J
    m.bone("hips", (0, J["hip"][1] + 0.04, J["hip"][2]))
    m.bone("spine", J["waist"], "hips")
    m.bone("chest", J["chest"], "spine")
    m.bone("head", J["head"], "chest")
    m.bone("jaw", J["jaw"], "head")
    for s, x in (("l", -1), ("r", 1)):
        f = lambda k: (x * J[k][0], J[k][1], J[k][2])
        m.bone("arm_" + s, f("shoulder"), "chest")
        m.bone("fore_" + s, f("elbow"), "arm_" + s)
        m.bone("hand_" + s, f("wrist"), "fore_" + s)
        m.bone("leg_" + s, f("hip"), "hips")
        m.bone("shin_" + s, f("knee"), "leg_" + s)
        m.bone("foot_" + s, f("ankle"), "shin_" + s)
    last = "hips"
    for i, p in enumerate(tail):
        m.bone("tail%d" % (i + 1), p, last)
        last = "tail%d" % (i + 1)
    return m


@contextmanager
def bigger(m, pivot, k, to=(0, 0, 0)):
    """Everything made inside comes out k times its size, seen from pivot, and moved by to."""
    G = T(*(p + t for p, t in zip(pivot, to))) @ S(k, k, k) @ T(*(-q for q in pivot))
    add, eye, n = m._add, m.eye, set(m.bm.verts)

    def big_add(kind, xf, *q):
        was = m.blend
        m.blend = was if was is None or k > 0.9 else was * k      # a shrunk head keeps its creases
        add(kind, G @ xf, *q)
        m.blend = was
    m._add = big_add

    def big_eye(xf, rx, ry, *q, **kw):
        was, m._add = m._add, add
        eye(G @ xf, rx * k, ry * k, *q, **kw)
        m._add = was
    m.eye = big_eye
    try:
        yield
    finally:
        m._add, m.eye = add, eye
        p = Vector(k64blend.G(Vector(pivot) + m.offset))
        q = Vector(k64blend.G(Vector(pivot) + Vector(to) + m.offset))
        for v in m.bm.verts:
            if v not in n:
                v.co = q + (v.co - p) * k


def script(name, use="parts"):
    """A creature's script from this folder, to borrow shapes from."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models", name + ".py")
    spec = importlib.util.spec_from_file_location("%s_%s" % (name, use), path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def based_on(leader, name, **changed):
    """A fused creature: the leader's body in other colours, to which the caller adds what the partner brings.
    changed: new values for the names at the top of the leader's script. Returns the model and that script."""
    mod = script(leader, "for_" + name)
    new = {getattr(mod, k): v for k, v in changed.items()}
    for fn in vars(mod).values():
        if getattr(fn, "__defaults__", None) and fn.__module__ == mod.__name__:
            fn.__defaults__ = tuple(new.get(d, d) if isinstance(d, tuple) else d for d in fn.__defaults__)
    for k, v in changed.items():
        setattr(mod, k, v)
    m = mod.build()
    m.name = name
    m.cur_stage = 0
    return m, mod


def follow(m, bones, first="tail1", lag=0.35, more=1.25):
    """Bones added behind first swing after it."""
    for f, keys, _ in m.actions.values():
        if first in keys:
            for i, b in enumerate(bones):
                k = more ** (i + 1)
                shift = max(1, round(f * lag * 0.08 * (i + 1)))
                keys[b] = [(0, tuple(v * k for v in keys[first][0][1]))] + [(min(t + shift, f), tuple(v * k for v in q)) for t, q in keys[first][1:-1] if t + shift < f] + [(f, tuple(v * k for v in keys[first][-1][1]))]


def wings(m, bones, fold=48.0, drop=8.0, amp=34.0):
    """Wings made spread: folded back on the ground, beating in the air. bones: (name, side, lag)."""
    from k64blend import loop, sinf
    n = 12
    for name, (f, keys, _) in m.actions.items():
        beats = {"jump": (1, amp * 1.2, 14), "fall": (1, amp * 0.6, 26), "glide": (1, amp * 0.16, 10)}.get(name)
        for b, x, lag in bones:
            if beats:
                k, d, up = beats
                keys[b] = loop(f, n, lambda a, x=x, lag=lag: (0, -x * 6, x * (up + sinf(a * k - lag) * d)))
            else:
                k, d = {"idle": (2, 4), "walk": (2, 6), "run": (2, 8), "charge": (2, 8)}.get(name, (1, 5))
                keys[b] = loop(f, n, lambda a, x=x, lag=lag: (0, -x * (fold + sinf(a * k - lag) * d), -x * drop))
    for name in ("attack", "attack2", "special", "roar"):       # open for a moment
        if name in m.actions:
            f, keys, _ = m.actions[name]
            for b, x, lag in bones:
                shut, wide = (0, -x * fold, -x * drop), (0, -x * 4, x * 22)
                keys[b] = [(0, shut), (round(f * 0.35), wide), (round(f * (0.75 if name == "roar" else 0.55)), wide), (f, shut)]


def tint(m, base, to, mask, soft=0.012, like=0.07):
    """Recolours what is painted base to another colour where mask(p, n) > 0 (metres), keeping the grain. Edges are uneven, like fur."""
    base, to = np.array(base, np.float32), np.array(to, np.float32)

    def fn(c):
        d = mask(c.p, c.n) + (bake.fbm(c.p * 60 / c.s, 3) - 0.5) * 2.2 * soft
        near = np.abs(c.col / np.maximum(c.col.sum(1, keepdims=True), 1e-3) - base / base.sum()).max(1) < like
        k = bake.smooth(-soft * 0.4, soft * 0.4, d) * near * ~np.isin(c.kind, (2, 6, 7, 8))
        lum = c.col.sum(1, keepdims=True) / base.sum()
        c.col[:] = bake.mix(c.col, to * np.clip(0.35 + 0.65 * lum, 0, 1.4), k)
    m.paint.append(fn)


def onto(m, pts, d=(0, 0, 1), lift=0.0):
    """Moves points along d to where they first meet what has been shaped so far, lift metres above it."""
    D = np.array(Vector(d).normalized(), np.float32)
    prims = m.clay.get(0, [])
    t = np.arange(0, 3.0, 0.006, np.float32)
    out = []
    for p in pts:
        a = np.array(p, np.float32) - D * 1.5
        f = m._field(prims, a + t[:, None] * D)
        i = int(np.argmax(f < 0))
        if i == 0:
            out.append(tuple(p))
            continue
        q = t[i - 1] + 0.006 * f[i - 1] / (f[i - 1] - f[i]) - lift
        out.append(tuple(float(v) for v in a + D * q))
    return out


def lerp(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def off(p, x=0.0, y=0.0, z=0.0):
    return (p[0] + x, p[1] + y, p[2] + z)


def mus(m, col, a, b, r, wide=1.0, deep=1.0, over=1.12):
    """A muscle: a long bulge from a to b."""
    a, b = Vector(a), Vector(b)
    d = b - a
    q = Vector((0, 1, 0)).rotation_difference(d)
    m.sphere(col, 1.0, Matrix.LocRotScale((a + b) / 2, q, None) @ S(r * wide, d.length / 2 * over, r * deep))


def sides(J):
    for s, x in (("l", -1), ("r", 1)):
        yield s, x, lambda k, x=x: (x * J[k][0], J[k][1], J[k][2])


def torso(m, C, front, chest_r, waist_r, depth, pecs=1.0, belly=0.0, seam=None):
    """Ribcage, waist and pelvis. chest_r, waist_r: half widths; belly: how far it bulges."""
    J = m.J
    k = m.SCALE
    hy, wy, cy, ny = J["hip"][1], J["waist"][1], J["chest"][1], J["neck"][1]
    cz, wz = J["chest"][2], J["waist"][2]
    absolute(m, "hips")
    m.blend = 0.05 * k
    m.sphere(C, 1.0, T(0, hy + 0.05 * k, J["hip"][2]) @ S(waist_r * 1.08, 0.13 * k, depth * 0.86))
    for x in (-1, 1):
        m.sphere(C, 1.0, T(x * waist_r * 0.48, hy, J["hip"][2] + depth * 0.45) @ S(waist_r * 0.55, 0.12 * k, depth * 0.55))
    absolute(m, "spine")
    m.sphere(C, 1.0, T(0, (hy + cy) / 2 + 0.02 * k, wz) @ S(waist_r, (cy - hy) * 0.62, depth * 0.80 + belly * 0.4))
    m.blend = 0.016 * k
    if belly:
        m.blend = 0.05 * k
        m.sphere(front, 1.0, T(0, wy + 0.02 * k, wz - depth * 0.42 - belly * 0.5) @ S(waist_r * 0.82, (cy - hy) * 0.55, depth * 0.5 + belly * 0.5))
    else:
        rows = 3
        for i in range(rows):
            y = hy + 0.13 * k + (cy - hy - 0.10 * k) * (i + 0.5) / rows
            for x in (-1, 1):
                m.sphere(front, 1.0, T(x * waist_r * 0.27, y, wz - depth * 0.70) @ S(waist_r * 0.27, (cy - hy) / rows * 0.50, depth * 0.17))
                mus(m, C, (x * waist_r * 0.80, y + 0.045 * k, wz - depth * 0.42), (x * waist_r * 0.62, y - 0.035 * k, wz - depth * 0.60), 0.032 * k, 1.0, 0.8)
    absolute(m, "chest")
    m.blend = 0.06 * k
    top = (cy + ny) / 2
    m.sphere(C, 1.0, T(0, top - 0.02 * k, cz + depth * 0.05) @ S(chest_r, (ny - cy) * 0.74, depth))
    for x in (-1, 1):
        sh = (x * J["shoulder"][0], J["shoulder"][1], J["shoulder"][2])
        m.blend = 0.05 * k
        mus(m, C, (x * chest_r * 0.92, sh[1] - 0.06 * k, cz + depth * 0.40), (x * waist_r * 0.70, wy + 0.06 * k, wz + depth * 0.40), 0.085 * k, 1.0, 1.1)      # lats
        mus(m, C, (x * 0.02 * k, ny + 0.03 * k, J["neck"][2] + 0.02 * k), off(sh, 0, 0.045 * k, 0.01 * k), 0.066 * k, 1.0, 1.2)                               # traps
        mus(m, C, off(sh, -x * 0.05 * k, -0.02 * k, depth * 0.45), (x * 0.05 * k, cy, cz + depth * 0.86), 0.06 * k)                                          # shoulder blade
        m.blend = 0.018 * k
        m.sphere(front if seam is None else seam, 1.0, T(x * chest_r * 0.43, top - 0.005 * k, cz - depth * 0.74) @ RZ(x * 0.28) @ RY(-x * 0.30)
                 @ S(chest_r * 0.47, (ny - cy) * 0.40, depth * 0.36 * pecs))
    m.blend = 0.05 * k
    return top


def arms(m, C, up, low, hand, fingers=4, claw=None, fist=1.0, Hc=None, Fc=None, web=None, pad=None):
    """up, low, hand: thickness of upper arm, forearm and hand. Hc: hand colour, Fc: forearm colour."""
    k = m.SCALE
    Hc, Fc = Hc or C, Fc or C
    for s, x, f in sides(m.J):
        A, B, W = f("shoulder"), f("elbow"), f("wrist")
        absolute(m, "arm_" + s)
        m.blend = 0.030 * k
        m.limb(C, A, B, up * 0.80, up * 0.66)
        m.blend = 0.012 * k
        m.sphere(C, 1.0, T(A[0] + x * up * 0.22, A[1] - 0.02 * k, A[2]) @ RZ(x * 0.35) @ S(up * 1.12, up * 1.42, up * 1.22))         # deltoid
        mus(m, C, off(lerp(A, B, 0.30), 0, 0, -up * 0.42), off(lerp(A, B, 0.88), 0, 0, -up * 0.34), up * 0.62)                      # biceps
        mus(m, C, off(lerp(A, B, 0.18), x * up * 0.12, 0, up * 0.46), off(lerp(A, B, 0.86), x * up * 0.10, 0, up * 0.42), up * 0.60)  # triceps
        absolute(m, "fore_" + s)
        m.blend = 0.024 * k
        m.sphere(C, up * 0.64, T(*B))
        m.limb(Fc, B, W, low * 0.80, low * 0.60)
        mus(m, Fc, off(B, x * low * 0.30, 0.03 * k, -low * 0.20), off(lerp(B, W, 0.72), x * low * 0.10, 0, -low * 0.12), low * 0.72)
        mus(m, Fc, off(B, -x * low * 0.25, -0.01 * k, low * 0.15), off(lerp(B, W, 0.75), 0, 0, low * 0.05), low * 0.62)
        absolute(m, "hand_" + s)
        h = hand
        m.blend = 0.016 * k
        c = off(W, 0, -h * 0.52, -h * 0.06)
        m.limb(Hc, W, off(W, 0, -h * 0.3, 0), low * 0.56, h * 0.40)
        m.sphere(Hc, 1.0, T(*c) @ RZ(-x * 0.06) @ S(h * 0.34, h * 0.62, h * 0.56))
        m.blend = 0.006 * k
        tips = []
        for i in range(fingers):
            z = c[2] + (i - (fingers - 1) / 2) * h * 1.02 / fingers
            r = h * 0.62 / fingers * (1.0 if fingers > 3 else 0.92)
            L = h * (0.98 if 0 < i < fingers - 1 else 0.86)
            p0 = (c[0] + x * h * 0.05, c[1] - h * 0.42, z)
            p1 = (c[0] + x * h * 0.10, c[1] - h * 0.42 - L * 0.46, z - (0.5 - i / max(fingers - 1, 1)) * h * -0.10)
            p2 = (c[0] - x * h * 0.16 * fist, c[1] - h * 0.42 - L * 0.86, p1[2])
            p3 = (c[0] - x * h * 0.42 * fist, c[1] - h * 0.42 - L * 1.02, p1[2])
            tube(m, Hc, [p0, p1, p2, p3], [r * 1.08, r * 1.05, r * 0.95, r * 0.74])
            m.sphere(Hc, r * 1.16, T(*p0))                                                                                      # knuckle
            tips.append((p1, p2, r))
            if pad:
                m.sphere(pad, 1.0, T(p3[0], p3[1] + r * 0.2, p3[2]) @ S(r * 1.25, r * 1.55, r * 1.70))
            if claw:
                spike(m, claw, p3, (p3[0] - x * h * 0.16, p3[1] - h * 0.30, p3[2]), r * 0.80, n=4, bend=(x * h * 0.05, 0, 0))
        if web:
            for (a1, a2, r), (b1, b2, _) in zip(tips, tips[1:]):
                for t in (0.33, 0.66):
                    m.limb(web, lerp(off(a1, 0, h * 0.3, 0), off(b1, 0, h * 0.3, 0), t), lerp(a2, b2, t), r * 0.45, r * 0.35)
        q0, q1, q2 = off(c, -x * h * 0.10, h * 0.20, -h * 0.42), off(c, -x * h * 0.22, -h * 0.20, -h * 0.78), off(c, -x * h * 0.30, -h * 0.58, -h * 0.80)
        m.blend = 0.012 * k
        tube(m, Hc, [q0, q1, q2], [h * 0.20, h * 0.165, h * 0.115])
        if pad:
            m.sphere(pad, h * 0.17, T(*q2) @ S(1, 1.2, 1))
        if claw:
            m.blend = 0.005 * k
            spike(m, claw, q2, off(q2, -x * h * 0.02, -h * 0.28, h * 0.04), h * 0.10, n=4)


def legs(m, C, thigh, calf, Lc=None, foot=None, cuff=None, loose=0.0):
    """Thighs, knees and calves; foot(m, side, x, ankle) makes the foot."""
    k = m.SCALE
    Lc = Lc or C
    for s, x, f in sides(m.J):
        A, B, W = f("hip"), f("knee"), f("ankle")
        absolute(m, "leg_" + s)
        m.blend = 0.035 * k
        m.limb(C, off(A, 0, 0.02 * k, 0), B, thigh * 0.92, calf * 0.80)
        m.blend = 0.014 * k
        mus(m, C, off(A, x * thigh * 0.28, 0, -thigh * 0.28), off(lerp(A, B, 0.86), x * thigh * 0.16, 0, -calf * 0.35), thigh * 0.72)
        mus(m, C, off(lerp(A, B, 0.45), -x * thigh * 0.30, 0, -thigh * 0.18), off(lerp(A, B, 0.96), -x * calf * 0.42, 0, -calf * 0.25), thigh * 0.44)
        mus(m, C, off(A, 0, -0.02 * k, thigh * 0.42), off(lerp(A, B, 0.90), 0, 0, calf * 0.30), thigh * 0.64)
        absolute(m, "shin_" + s)
        m.sphere(C if cuff else Lc, calf * 0.80, T(B[0], B[1], B[2] - calf * 0.18))
        m.limb(Lc, lerp(B, W, 0.28 if cuff else 0), W, calf * 0.72, calf * 0.56)
        mus(m, Lc, off(lerp(B, W, 0.22 if cuff else 0), x * calf * 0.16, -0.01 * k, calf * 0.42), off(lerp(B, W, 0.66), 0, 0, calf * 0.30), calf * 0.72)
        if cuff:                                                     # trousers end below the knee
            m.blend = 0.010 * k
            E = lerp(B, W, 0.34)
            m.limb(C, off(B, 0, 0.02 * k, 0), E, calf * 0.92 + loose, calf * 0.98 + loose)
            m.sphere(C, 1.0, T(E[0], E[1] + 0.03 * k, E[2] + 0.004) @ S(calf * 1.12 + loose, 0.050 * k, calf * 1.12 + loose))
            m.blend = 0.004 * k
            m.sphere(cuff, 1.0, T(E[0], E[1] - 0.012 * k, E[2]) @ S(calf * 0.98 + loose * 0.5, 0.020 * k, calf * 1.0 + loose * 0.5))
        absolute(m, "foot_" + s)
        m.blend = 0.02 * k
        foot(m, s, x, W)


def paw(col, claw, size, toes=3):
    """A broad paw that stands on its toes."""
    def fn(m, s, x, W):
        m.limb(col, W, (W[0], size * 0.55, W[2] - size * 0.70), size * 0.52, size * 0.56)
        m.sphere(col, 1.0, T(W[0], size * 0.46, W[2] - size * 1.05) @ S(size * 0.68, size * 0.46, size * 0.85))
        m.blend = 0.006 * m.SCALE
        for i in range(toes):
            t = i - (toes - 1) / 2
            p = (W[0] + t * size * 1.30 / toes, size * 0.30, W[2] - size * 1.72 + abs(t) * size * 0.16)
            m.sphere(col, 1.0, T(*p) @ S(size * 0.72 / toes, size * 0.30, size * 0.44))
            spike(m, claw, off(p, 0, 0, -size * 0.30), off(p, t * size * 0.04, -size * 0.24, -size * 0.72), size * 0.42 / toes, n=4, bend=(0, size * 0.10, 0))
    return fn


def flap(m, col, trim, y, low, half, z, out=0.10, n=9, back=False):
    """A hanging strip of cloth at the front (or back) of a belt."""
    sg = 1 if back else -1
    absolute(m, "hips")
    m.blend = 0.012 * m.SCALE
    for i in range(n):
        u = (i / (n - 1) - 0.5) * 2
        x0, zf = u * half, z + sg * -abs(u) ** 2 * half * 0.22
        pt = low + 0.10 * abs(u) * (y - low)
        r = half / n * 1.45
        fold = 0.010 * m.SCALE * math.sin(i * 2.3)
        p = bez((x0, y, zf), (x0 * 1.05, (y + pt) / 2, zf + sg * out * 0.8 + fold), (x0 * 1.12, pt, zf + sg * out + fold), 5)
        tube(m, col, p[:-1], [r, r, r, r, r])
        m.limb(trim, p[-2], p[-1], r * 1.10, r * 0.95)
    m.blend = 0.02


def belt(m, col, y, rx, rz, z=0.0, r=0.030, buckle=None, tilt=0.0):
    """A strap round the hips."""
    absolute(m, "hips")
    m.blend = 0.006
    n = 28
    pts = [(math.sin(i * math.tau / n) * rx, y + tilt * math.sin(i * math.tau / n), z - math.cos(i * math.tau / n) * rz) for i in range(n + 1)]
    for a, b in zip(pts, pts[1:]):
        for dy in (-0.6, 0, 0.6):
            m.limb(col, off(a, 0, dy * r, 0), off(b, 0, dy * r, 0), r * 0.62, r * 0.62)
    if buckle:
        m.sphere(buckle, 1.0, T(0, y, z - rz - r * 0.3) @ S(r * 1.9, r * 1.9, r * 0.8))


def clips(m, tail=(), stride=30, run=46, heavy=1.0, swim=False):
    """The hand-written moves; tools/motion/build.py replaces most of them with free recorded ones."""
    import moves
    from k64blend import loop, sinf
    moves.two(m, stride=stride, run=run, heavy=heavy)
    n = 12
    for name, (f, keys, _) in m.actions.items():
        k = {"idle": 1, "walk": 1.4, "run": 1.6, "charge": 1.6}.get(name)
        if k:
            for i, t in enumerate(tail):
                keys[t] = loop(f, n, lambda a, i=i: (sinf(a * 2 - i * .12) * 3 * k, sinf(a - i * .14) * 10 * k, 0))
    if swim:
        swims(m, tail)


def swims(m, tail=()):
    """Flat in the water, arms by the sides, legs and tail beat together."""
    from k64blend import loop, sinf
    n = 12
    beat = lambda p, d, o=0: loop(24, n, lambda a: (o + sinf(a - p) * d, 0, 0))
    m.action("swim", 24, {"hips": beat(0, 7, -72), "spine": beat(.1, 6), "chest": beat(.2, 6), "head": beat(.3, -4, 52), "arm_l": loop(24, n, lambda a: (14, 0, -16 - sinf(a) * 6)), "arm_r": loop(24, n, lambda a: (14, 0, 16 + sinf(a) * 6)),
                          "fore_l": loop(24, n, lambda a: (-14, 0, 0)), "fore_r": loop(24, n, lambda a: (-14, 0, 0)), "leg_l": beat(.15, 16), "leg_r": beat(.15, 16), "shin_l": beat(.3, 14, 14), "shin_r": beat(.3, 14, 14), "foot_l": beat(.4, 16, 40), "foot_r": beat(.4, 16, 40), **{t: beat(.2 + .1 * i, 16) for i, t in enumerate(tail)}}, root=[(0, (0, -0.42, 0)), (24, (0, -0.42, 0))])

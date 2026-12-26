"""Young Bramblemaw (original design): the beaten glade boss, regrown small enough to walk. A bulb on four root legs with
three heads, stone, fire and frost. Stage 1 opens its petals, stage 2 adds a crown of thorns and a burning mane."""
import math

import moves
from k64blend import Model, T, S, RX, RY, RZ, loop, sinf, cosf
from quad import absolute, clips, leg_bones, spike, tube, bez, LEGS

BARK, BARK_D, VINE = (0.36, 0.22, 0.21), (0.19, 0.11, 0.13), (0.27, 0.42, 0.15)
PETAL, PETAL_L, THORN = (0.60, 0.10, 0.30), (0.88, 0.32, 0.48), (0.90, 0.78, 0.54)
GLOW = (1.0, 0.48, 0.10)
IN, TONGUE = (0.34, 0.05, 0.12), (0.76, 0.26, 0.38)
HEADS = {  # bone: base, tip of the neck, turn, skin, dark, belly, teeth, eye
    "l": ((-0.22, 1.02, -0.28), (-0.62, 1.42, -0.66), 0.34, (0.30, 0.14, 0.12), (0.15, 0.08, 0.08), (0.78, 0.30, 0.09), (0.80, 0.66, 0.50), (1.0, 0.85, 0.25)),
    "m": ((0.0, 1.08, -0.30), (0.0, 1.78, -0.72), 0.0, (0.46, 0.42, 0.36), (0.27, 0.25, 0.23), (0.58, 0.47, 0.34), (0.82, 0.76, 0.62), (1.0, 0.70, 0.15)),
    "r": ((0.22, 1.02, -0.28), (0.62, 1.42, -0.66), -0.34, (0.40, 0.60, 0.78), (0.22, 0.36, 0.56), (0.76, 0.90, 0.98), (0.90, 0.98, 1.0), (0.45, 0.95, 1.0)),
}
K = 0.62


def head(m, s):
    a, b, yaw, SKIN, DARK, BELLY, HORN, EYE = HEADS[s]
    neck, hd, jw = ("neck", "head", "jaw") if s == "m" else ("neck_" + s, "head_" + s, "jaw_" + s)
    B = T(*b) @ RY(yaw)
    k = K * (1.12 if s == "m" else 1.0)

    def p(x, y, z):
        c, d = math.cos(yaw), math.sin(yaw)
        return (b[0] + (x * c + z * d) * k, b[1] + y * k, b[2] + (-x * d + z * c) * k)

    def ball(col, r, x, y, z, sc=(1, 1, 1), rot=None):
        m.sphere(col, r * k, T(*p(x, y, z)) @ RY(yaw) @ (rot or T(0, 0, 0)) @ S(*sc))
    absolute(m, neck)
    m.blend = 0.05
    mid = (a[0] * 0.8 + b[0] * 0.2, a[1] + (b[1] - a[1]) * 0.62, a[2] * 0.95)
    q = bez(a, mid, p(0, 0, 0.20), 9)
    tube(m, SKIN, q, [0.170, 0.162, 0.152, 0.146, 0.140, 0.136, 0.134, 0.134, 0.138, 0.145])
    m.blend = 0.015
    for i in range(1, 9):  # plates down the throat
        d = (q[i][0], q[i][1] - 0.035, q[i][2] - 0.095)
        m.sphere(BELLY, 0.098, T(*d) @ RY(yaw) @ RX(0.9) @ S(1.0, 0.34, 0.9))
    absolute(m, hd)
    m.blend = 0.06
    ball(SKIN, 0.44, 0, 0.10, -0.12, (1.05, 0.90, 1.05))
    ball(SKIN, 0.36, 0, 0.15, -0.56, (1.05, 0.62, 1.15))
    m.blend = 0.016
    ball(IN, 0.34, 0, -0.05, -0.50, (0.96, 0.34, 1.2))
    for sx in (-1, 1):
        m.blend = 0.025
        tube(m, DARK, [p(sx * 0.10, 0.36, -0.62), p(sx * 0.27, 0.46, -0.42), p(sx * 0.44, 0.40, -0.12)], [0.085 * k, 0.12 * k, 0.05 * k])
        ball(DARK, 0.055, sx * 0.12, 0.30, -0.93)
    for i in range(7):  # mane of leaves, embers or ice
        c = (i - 3) * 0.55
        u, v = math.sin(c), math.cos(c)
        m.blend = 0.010
        g = bez((u * 0.32, 0.12 + v * 0.28, 0.02), (u * 0.62, 0.14 + v * 0.58, 0.10), (u * 0.78, 0.10 + v * 0.66, 0.50), 9)
        for j, w in enumerate(g):
            t = j / 9
            r = (0.18 if i % 2 == 0 else 0.14) * math.sin(math.pi * min(0.95, 0.25 + 0.70 * t)) + 0.035
            ball(SKIN if t < 0.35 else (DARK if t < 0.6 else BELLY), r, *w, (1, 0.42, 1), RZ(-c) @ RX(0.7 - 0.9 * t))
    m.blend = 0.006
    for i in range(5):
        c = (i - 2) * 0.55
        w = (math.sin(c) * 0.33, 0.02, -0.55 - math.cos(c) * 0.36)
        spike(m, HORN, p(*w), p(w[0], w[1] - (0.28 if i in (1, 3) else 0.17), w[2] + 0.03), 0.062 * k, n=4)
    if s == "m":
        spike(m, HORN, p(0, 0.34, -0.80), p(0, 0.80, -1.04), 0.13 * k, bend=(0, 0, -0.03))
    if s == "r":
        for i in range(5):
            c = (i - 2) * 0.5
            m.cyl(HORN, 0.085 * k, 0.006, 0.62 * k - 0.05 * abs(i - 2), T(*p(math.sin(c) * 0.28, 0.20 + math.cos(c) * 0.24, -0.02)) @ RY(yaw) @ RZ(-c) @ RX(0.55), segs=5)
    m.force_clay = False
    for sx in (-1, 1):
        e = T(*p(sx * 0.325, 0.285, -0.50)) @ RY(yaw - sx * 0.75) @ RZ(-sx * 0.35)
        m.sphere(EYE, 0.115 * k, e @ S(1.1, 0.80, 0.6))
        m.sphere((0.05, 0.01, 0.02), 0.050 * k, e @ T(0, 0, -0.050 * k) @ S(0.4, 1.35, 0.6))
    if s == "l":
        absolute(m, hd, 2)
        for i in range(7):
            c = (i - 3) * 0.5
            u, v = math.sin(c), math.cos(c)
            m.tongue(GLOW, [p(*w) for w in bez((u * 0.30, 0.10 + v * 0.30, 0.0), (u * 0.60, 0.14 + v * 0.70, 0.05), (u * 0.70, 0.25 + v * 0.95, 0.45), 6)], [x * k for x in (0.08, 0.14, 0.14, 0.11, 0.07, 0.03, 0.004)])
    m.force_clay = True
    absolute(m, jw)
    m.blend = 0.035
    ball(SKIN, 0.32, 0, -0.20, -0.42, (1.0, 0.44, 1.32))
    ball(BELLY, 0.26, 0, -0.27, -0.40, (1.0, 0.42, 1.35))
    m.blend = 0.010
    ball(IN, 0.27, 0, -0.11, -0.46, (1, 0.25, 1.2))
    ball(TONGUE, 0.15, 0, -0.09, -0.50, (0.95, 0.35, 1.8))
    for i in (0, 1, 2, 3):
        c = (i - 1.5) * 0.62
        w = (math.sin(c) * 0.29, -0.12, -0.50 - math.cos(c) * 0.31)
        spike(m, HORN, p(*w), p(w[0], w[1] + (0.20 if i in (0, 3) else 0.14), w[2]), 0.052 * k, n=4)


def build():
    m = Model("bramblemaw")
    m.TRIS, m.PAINT, m.RAGGED, m.SCALE, m.SKIN = 17000, 0.006, 0.035, 1.3, 0.05
    m.surf = {THORN: "horn", PETAL: "cloth", PETAL_L: "cloth", IN: "wet", TONGUE: "wet", "*": "stone"}
    m.force_clay = True
    m.glows(GLOW, *[h[7] for h in HEADS.values()])
    m.dense = lambda p: 1 + 0.8 * ((p[:, 2] < -0.55) & (p[:, 1] > 1.1))
    m.bone("hips", (0, 0.70, 0.20))
    m.bone("chest", (0, 0.75, -0.10), "hips")
    for s, n in (("m", ""), ("l", "_l"), ("r", "_r")):
        a, b = HEADS[s][:2]
        yaw = HEADS[s][2]
        m.bone("neck" + n, a, "chest")
        m.bone("head" + n, (b[0] + 0.1 * math.sin(yaw), b[1], b[2] + 0.10), "neck" + n)
        m.bone("jaw" + n, (b[0], b[1] - 0.05, b[2]), "head" + n)
    m.bone("tail1", (0, 0.72, 0.62), "hips")
    m.bone("tail2", (0, 0.66, 0.98), "tail1")
    F, B = ((0.42, 0.62, -0.28), (0.72, 0.52, -0.42), (0.74, 0.16, -0.46)), ((0.40, 0.60, 0.36), (0.70, 0.50, 0.50), (0.72, 0.16, 0.58))
    leg_bones(m, F, B)
    absolute(m, "chest")
    m.blend = 0.12
    m.sphere(BARK, 0.52, T(0, 0.78, -0.08) @ S(1.05, 0.88, 0.95))
    absolute(m, "hips")
    m.sphere(BARK, 0.48, T(0, 0.76, 0.28) @ S(1.02, 0.86, 0.95))
    m.blend = 0.035
    for i in range(9):  # veins of root wrapping the bulb
        a = i * 2 * math.pi / 9
        absolute(m, "chest" if math.cos(a) < 0 else "hips")
        tube(m, BARK_D, [(math.sin(a) * r, y, 0.10 + math.cos(a) * r * 1.15) for r, y in ((0.36, 0.40), (0.53, 0.62), (0.53, 0.86), (0.36, 1.10))], [0.03, 0.055, 0.055, 0.03])
    m.blend = 0.014
    for i in range(9):  # petals round the three necks
        a = i * 2 * math.pi / 9 + 0.2
        s, c = math.sin(a), math.cos(a)
        absolute(m, "chest" if c < 0.2 else "hips", 0 if i % 3 else 1)
        q = bez((s * 0.26, 1.02, 0.04 + c * 0.28), (s * 0.55, 1.24, 0.04 + c * 0.58), (s * 0.76, 1.04, 0.04 + c * 0.80), 11)
        for k, p in enumerate(q):
            t = k / 11
            m.sphere(PETAL if t < 0.62 else PETAL_L, 0.17 * math.sin(math.pi * min(0.96, 0.22 + 0.74 * t)) + 0.03, T(*p) @ RY(a + math.pi) @ RX(-0.6 + 1.4 * t) @ S(1, 0.26, 0.8))
    for i in range(6):  # stage 2: thorns along the back
        absolute(m, "hips", 2)
        x, z = (-0.24, 0.24)[i % 2], 0.24 + (i // 2) * 0.18
        spike(m, THORN, (x, 1.02 - (i // 2) * 0.09, z), (x * 2.1, 1.52 - (i // 2) * 0.10, z + 0.18), 0.075, bend=(0, 0.05, 0))
    absolute(m, "tail1")
    m.blend = 0.05
    tube(m, VINE, bez((0, 0.74, 0.58), (0, 0.80, 0.84), (0, 0.66, 1.02), 5), [0.16, 0.14, 0.12, 0.10, 0.09, 0.08])
    absolute(m, "tail2")
    tube(m, VINE, bez((0, 0.66, 1.02), (0, 0.60, 1.24), (0, 0.86, 1.42), 6), [0.08, 0.075, 0.07, 0.06, 0.05, 0.05, 0.05])
    m.blend = 0.02
    m.sphere(PETAL, 0.12, T(0, 0.92, 1.46) @ S(0.9, 1.2, 0.9))
    spike(m, THORN, (0, 0.98, 1.46), (0, 1.20, 1.54), 0.05)
    for n in LEGS:
        sx = -1 if n[1] == "l" else 1
        a, b, c = [(sx * q[0], q[1], q[2]) for q in (F if n[0] == "f" else B)]
        absolute(m, "leg_" + n)
        m.blend = 0.07
        tube(m, BARK, bez(a, (sx * 0.62, 0.78, b[2] * 0.9), b, 5), [0.19, 0.175, 0.16, 0.145, 0.13, 0.125])
        m.blend = 0.015
        spike(m, THORN, (sx * 0.66, 0.64, b[2]), (sx * 0.90, 0.84, b[2] * 1.1), 0.05)
        absolute(m, "shin_" + n)
        m.blend = 0.05
        m.seg(BARK, b, c, 0.125, 0.115)
        absolute(m, "foot_" + n)
        m.sphere(BARK, 0.13, T(c[0], 0.13, c[2]) @ S(1.05, 0.8, 1.05))
        m.blend = 0.02
        for a2 in (-0.9, -0.3, 0.3, 0.9, 2.6, 3.7):
            spike(m, BARK_D, (c[0], 0.10, c[2]), (c[0] + math.sin(a2) * 0.27, 0.02, c[2] - math.cos(a2) * 0.27), 0.075, bend=(0, 0.06, 0))
    for s in HEADS:
        head(m, s)
    m.cur_stage = 0
    m.force_clay = True

    def sides(m):
        """The outer heads repeat what the middle one does, a beat apart and swinging outwards."""
        for name, (f, keys, root) in list(m.actions.items()):
            lp = name in ("idle", "walk", "run", "charge", "jump", "fall")
            for n, o, d in (("_l", 0.33, 1), ("_r", 0.66, -1)):
                if lp:
                    w = 2 if name == "idle" else 1
                    keys["neck" + n] = loop(f, 12, lambda a, o=o, d=d: (sinf(a * w + o) * 5, d * 4 + sinf(a + o) * 7, sinf(a * w + o) * 3))
                    keys["head" + n] = loop(f, 12, lambda a, o=o, d=d: (sinf(a * w + o + .15) * 7, d * 6 + sinf(a + o + .1) * 10, 0))
                    keys["jaw" + n] = loop(f, 12, lambda a, o=o: (-6 - sinf(a * w + o) * 5, 0, 0))
                    continue
                late = 1 if n == "_l" else 2
                for b in ("neck", "head", "jaw"):
                    if b in keys:
                        ks = keys[b]
                        keys[b + n] = [ks[0]] + [(min(t + late, f), (v[0], v[1] + (d * 8 if b == "neck" else 0), v[2] + d * 4)) for t, v in ks[1:-1] if t + late < f] + [ks[-1]]
            if lp:
                keys["jaw"] = loop(f, 12, lambda a: (-5 - sinf(a) * 5, 0, 0))
    clips(m, ("tail1", "tail2"), stride=22, run_stride=36, bob=0.03, run_bob=0.08, heavy=True, jaw="jaw", extra=sides)
    return m

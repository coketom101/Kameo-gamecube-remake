"""Grovehorn (original design): Stonehorn and Thornroot fused. A walking hill: boulder shoulders, a hide of moss and roots, an
ivory horn between two great branching antlers, and a grove on its back. Stage 1 leafs out the grove, stage 2 brings it into
blossom round a standing ring of old stones."""
import math

from mathutils import Vector

from coat import vane
from k64blend import Model, T, S, RX, RY, RZ
from quad import absolute, clips, leg_bones, spike, tube, bez, LEGS

HIDE = (0.34, 0.29, 0.22)
HIDE_D = (0.20, 0.17, 0.14)
MOSS = (0.28, 0.44, 0.13)
MOSS_L = (0.46, 0.62, 0.20)
SLATE = (0.36, 0.40, 0.42)
SLATE_L = (0.55, 0.58, 0.56)
BARK = (0.42, 0.29, 0.18)
BARK_L = (0.60, 0.44, 0.27)
HORN = (0.94, 0.86, 0.66)
HORN_D = (0.60, 0.46, 0.30)
LEAF = (0.32, 0.60, 0.18)
LEAF_L = (0.62, 0.82, 0.28)
BUD = (1.0, 0.55, 0.74)
BUD_L = (1.0, 0.82, 0.62)
RUNE = (0.62, 1.0, 0.42)
EYE = (0.70, 1.0, 0.30)
DARK = (0.06, 0.05, 0.04)


def leaf(m, col, p, yaw, pitch, L):
    X = T(*(Vector(p) + m.offset)) @ RY(yaw) @ RX(pitch)
    q = [tuple(X @ Vector((0, L * h, -L * z)) - m.offset) for h, z in ((0, -0.04), (0.05, 0.40), (0.0, 0.96))]
    up = X.to_3x3() @ Vector((0, 1, 0))
    vane(m, col, tuple(min(c * 1.15 + 0.04, 1) for c in col), q, L * 0.27, lambda t: up, notch=False, veins=True, n=3 if m.cur_stage == 0 else 2)


def blossom(m, p, r, up=(0, 1, 0)):
    was, m.detail = m.detail, 1.0  # small and many
    X = T(*p) @ RY(math.atan2(up[0], up[2])) @ RX(math.acos(max(-1, min(1, up[1]))))
    for i in range(5):
        m.sphere(BUD, r * 0.62, X @ RY(i * math.tau / 5) @ T(0, r * 0.25, -r * 0.62) @ RX(0.45) @ S(0.80, 0.28, 1.0), segs=3, rings=2)
    m.sphere(BUD_L, r * 0.34, X @ T(0, r * 0.30, 0), segs=3, rings=2)
    m.detail = was


def crown(m, c, r, n, L, seed=0.0):
    """A ball of leaves, a tree's worth."""
    for i in range(n):
        t = (i + 0.5) / n
        a, u = i * 2.4 + seed, math.acos(1 - 1.55 * t)
        d = (math.sin(u) * math.cos(a), math.cos(u), math.sin(u) * math.sin(a))
        leaf(m, (LEAF, LEAF_L, MOSS, LEAF)[i % 4], (c[0] + d[0] * r, c[1] + d[1] * r * 0.72, c[2] + d[2] * r), math.atan2(-d[0], -d[2]), 0.70 * (math.asin(max(-1, min(1, d[1]))) - math.pi / 2), L * 1.45)


def build():
    m = Model("grovehorn")
    m.TRIS, m.PAINT, m.RAGGED, m.SCALE, m.SKIN = 19000, 0.004, 0.03, 2.2, 0.06
    m.dense = lambda p: 1 + 0.8 * (p[:, 2] < -0.95)
    m.surf = {DARK: "eye", MOSS: "fur", MOSS_L: "fur", SLATE: "stone", SLATE_L: "stone", HORN: "horn", HORN_D: "horn", BARK: "wood", BARK_L: "wood", LEAF: "cloth", LEAF_L: "cloth", "*": "leather"}
    m.force_clay = True
    m.glows(BUD, BUD_L, RUNE)
    m.bone("hips", (0, 1.12, 0.62))
    m.bone("chest", (0, 1.32, 0.02), "hips")
    m.bone("neck", (0, 1.38, -0.66), "chest")
    m.bone("head", (0, 1.26, -1.02), "neck")
    m.bone("jaw", (0, 1.08, -1.14), "head")
    m.bone("tail1", (0, 1.12, 1.02), "hips")
    m.bone("tail2", (0, 0.84, 1.26), "tail1")
    F = ((0.50, 1.18, -0.44), (0.60, 0.66, -0.44), (0.60, 0.20, -0.50))
    B = ((0.34, 0.98, 0.66), (0.42, 0.58, 0.60), (0.42, 0.18, 0.74))
    leg_bones(m, F, B)
    absolute(m, "chest")
    m.blend = 0.16
    m.sphere(HIDE, 0.70, T(0, 1.28, -0.24) @ S(1.02, 0.94, 0.98))
    m.sphere(HIDE, 0.48, T(0, 1.72, -0.26) @ S(1.12, 0.62, 1.0))
    m.sphere(BARK, 0.46, T(0, 0.90, -0.06) @ S(0.98, 0.62, 1.28))
    absolute(m, "hips")
    m.sphere(HIDE, 0.52, T(0, 1.10, 0.56) @ S(0.98, 0.90, 1.10))
    # moss over the back, roots wound along the flanks
    for i in range(34):
        t = (i + 0.5) / 34
        z = -0.80 + 1.75 * t
        a = 1.05 * math.sin(i * 2.4)
        top = 1.30 + 0.10 * math.cos((z + 0.25) * 2.0)
        w, h = 0.68 - 0.22 * max(0, z), 0.68 - 0.30 * max(0, z + 0.1)
        absolute(m, "chest" if z < 0.32 else "hips")
        m.blend = 0.05
        m.sphere(MOSS if i % 3 else MOSS_L, 0.20, T(math.sin(a) * w, top + math.cos(a) * h * 0.86, z) @ RZ(-a) @ S(1.25, 0.36, 1.1))
    for k in range(5):
        for sx in (-1, 1):
            m.blend = 0.03
            q = [(sx * (0.62 + 0.09 * math.sin(i * 0.9 + k) - 0.20 * (i / 8) ** 2), 1.42 - k * 0.17 + 0.09 * math.sin(i * 1.1 + k * 2), -0.74 + i * 0.19) for i in range(9)]
            for i in range(8):
                absolute(m, "chest" if i < 5 else "hips")
                m.limb((BARK, BARK_L, HIDE_D)[k % 3], q[i], q[i + 1], 0.055, 0.050)
    for i in range(5):  # slate ridge
        z = -0.70 + i * 0.36
        absolute(m, "chest" if i < 3 else "hips")
        m.blend = 0.02
        w = 0.36 - 0.045 * i
        for sx in (-1, 1):
            m.sphere(SLATE_L if i % 2 else SLATE, 1.0, T(sx * (0.50 - 0.05 * i), 1.80 - 0.02 * i - 0.09 * max(0, i - 1), z) @ RZ(-sx * 0.70) @ RX(0.32) @ S(w, 0.12, 0.27))
    absolute(m, "neck")
    m.blend = 0.12
    m.sphere(HIDE, 0.44, T(0, 1.34, -0.78) @ S(1.0, 0.98, 0.9))
    m.blend = 0.012
    for r in range(3):  # beard and mane of leaves and moss
        for i in range(13):
            a = (i - 6) * 0.40
            R = 0.44 + 0.02 * r
            s, c = math.sin(a), math.cos(a)
            leaf(m, (MOSS_L, LEAF, MOSS, LEAF_L)[(i + r) % 4], (s * R, 1.30 - 0.36 * c - r * 0.02, -0.72 - r * 0.13), -a * 0.3, -1.1 + 0.2 * (i % 2) + abs(a) * 0.35, 0.34)
    absolute(m, "head")
    m.blend = 0.08
    m.sphere(HIDE, 0.34, T(0, 1.26, -1.12) @ S(0.98, 0.88, 1.05))
    m.sphere(HIDE, 0.25, T(0, 1.10, -1.42) @ S(1.02, 0.80, 1.05))
    m.blend = 0.03
    m.sphere(SLATE, 0.26, T(0, 1.52, -1.08) @ RX(0.25) @ S(1.08, 0.42, 1.1))
    m.sphere(SLATE_L, 0.15, T(0, 1.34, -1.40) @ RX(0.65) @ S(1.0, 0.45, 1.3))
    tube(m, HORN, [(0, 1.27, -1.55), (0, 1.40, -1.76), (0, 1.62, -1.93), (0, 1.90, -2.00), (0, 2.18, -1.96)], [0.175, 0.148, 0.110, 0.066, 0.012])
    m.blend = 0.012
    m.sphere(HORN_D, 0.205, T(0, 1.265, -1.54) @ RX(-0.95) @ S(1, 0.33, 1))
    m.sphere(HORN_D, 0.160, T(0, 1.395, -1.74) @ RX(-0.75) @ S(1, 0.12, 1))
    m.sphere(HORN_D, 0.124, T(0, 1.57, -1.895) @ RX(-0.5) @ S(1, 0.12, 1))
    ant = {}
    for sx in (-1, 1):
        m.blend = 0.05
        m.sphere(SLATE, 0.15, T(sx * 0.21, 1.425, -1.30) @ RZ(-sx * 0.38) @ RY(sx * 0.35) @ S(1.1, 0.38, 0.78))
        m.blend = 0.015
        m.sphere(DARK, 0.034, T(sx * 0.10, 1.150, -1.66) @ S(1, 0.7, 0.6))
        spike(m, HORN, (sx * 0.22, 1.00, -1.46), (sx * 0.40, 1.24, -1.66), 0.055, bend=(sx * 0.06, -0.06, 0))
        # antlers: thick boughs
        m.blend = 0.03
        q = bez((sx * 0.20, 1.56, -1.00), (sx * 0.62, 1.70, -0.92), (sx * 0.98, 2.42, -1.12), 9)
        tube(m, BARK_L, q, [0.090, 0.086, 0.080, 0.073, 0.066, 0.058, 0.049, 0.039, 0.027, 0.010])
        tips = [q[-1]]
        for i, d in ((3, (0.10, 0.36, -0.30)), (4, (0.34, 0.12, 0.10)), (6, (0.32, 0.22, -0.10)), (7, (-0.16, 0.32, 0.14))):
            a = q[i]
            b = (a[0] + sx * d[0], a[1] + d[1], a[2] + d[2])
            m.blend = 0.02
            tube(m, BARK_L, bez(a, ((a[0] + b[0]) / 2 + sx * 0.05, (a[1] + b[1]) / 2 - 0.05, (a[2] + b[2]) / 2), b, 4), [0.056, 0.047, 0.037, 0.024, 0.008])
            tips.append(b)
        ant[sx] = tips
        m.blend = 0.008
        for j, p in enumerate(tips):
            for k in range(4):
                leaf(m, (LEAF, LEAF_L)[k % 2], p, k * 1.6 + j, 0.5 - 0.3 * (k % 3), 0.20)
        for i, p in enumerate(bez((sx * 0.30, 1.44, -0.98), (sx * 0.52, 1.42, -0.92), (sx * 0.70, 1.28, -0.90), 7)):
            m.sphere(LEAF if i > 1 else HIDE, 0.110 * math.sin(math.pi * min(0.96, 0.30 + 0.66 * i / 7)) + 0.01, T(*p) @ RZ(-sx * 0.35) @ RX(0.35) @ S(1.0, 1.0, 0.34))
        e = T(sx * 0.245, 1.325, -1.345) @ RY(-sx * 0.75)
        m.blend = 0.01
        m.sphere(DARK, 0.086, e @ T(0, 0, 0.022) @ S(1.12, 0.95, 0.62))
        m.eye(e, 0.068, 0.062, EYE, iris_r=0.80, pupil=(0.40, 0.46), white=(0.90, 0.95, 0.70), depth=0.85, lid=0.42)
    absolute(m, "jaw")
    m.blend = 0.04
    m.sphere(HIDE_D, 0.20, T(0, 0.97, -1.40) @ S(1.02, 0.52, 1.15))
    m.blend = 0.010
    for i in range(9):  # beard
        x = (i - 4) * 0.05
        leaf(m, (MOSS, MOSS_L, LEAF)[i % 3], (x, 0.90, -1.44 + abs(x) * 0.6), x * -3, -1.35, 0.34 - abs(x) * 0.6)
    for n in LEGS:
        sx = -1 if n[1] == "l" else 1
        f = n[0] == "f"
        a, b, c = [(sx * q[0], q[1], q[2]) for q in (F if f else B)]
        absolute(m, "leg_" + n)
        m.blend = 0.10
        m.seg(HIDE, a, b, 0.32 if f else 0.29, 0.21 if f else 0.18)
        m.sphere(HIDE, 0.36 if f else 0.34, T(a[0] * 0.96, a[1] + 0.02, a[2]) @ S(0.78, 1.1, 1))
        m.blend = 0.03
        if f:
            m.sphere(SLATE, 0.32, T(sx * 0.72, 1.40, -0.44) @ RZ(-sx * 1.05) @ S(1.1, 0.40, 1.05))
            m.sphere(SLATE_L, 0.22, T(sx * 0.80, 1.10, -0.46) @ RZ(-sx * 1.3) @ S(1.0, 0.40, 1.05))
            for i in range(5):
                m.sphere(MOSS_L if i % 2 else MOSS, 0.13, T(sx * (0.62 + 0.03 * i), 1.62 - 0.05 * i, -0.62 + 0.10 * i) @ RZ(-sx * 0.9) @ S(1.2, 0.4, 1))
        for k in range(3):  # roots down the leg
            q0 = k * 2.1 + (0 if f else 1)
            m.blend = 0.03
            tube(m, BARK_L if k == 1 else BARK, [(a[0] + math.sin(q0) * 0.24, a[1] - 0.15, a[2] - math.cos(q0) * 0.24), ((a[0] + b[0]) / 2 + math.sin(q0 + .7) * 0.24, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2 - math.cos(q0 + .7) * 0.24), (b[0] + math.sin(q0 + 1.4) * 0.19, b[1], b[2] - math.cos(q0 + 1.4) * 0.19)], [0.055, 0.052, 0.045])
        absolute(m, "shin_" + n)
        m.blend = 0.05
        m.sphere(HIDE, 0.21 if f else 0.18, T(*b))
        m.seg(BARK, b, c, 0.20 if f else 0.17, 0.22 if f else 0.18)
        for k in range(4):
            q0 = k * 1.57 + 0.6
            m.blend = 0.025
            tube(m, BARK_L if k % 2 else HIDE_D, [(b[0] + math.sin(q0) * 0.18, b[1], b[2] - math.cos(q0) * 0.18), (c[0] + math.sin(q0 + .6) * 0.20, (b[1] + c[1]) / 2, c[2] - math.cos(q0 + .6) * 0.20), (c[0] + math.sin(q0 + 1) * 0.20, 0.12, c[2] - math.cos(q0 + 1) * 0.20)], [0.045, 0.045, 0.05])
        m.sphere(SLATE, 0.15, T(b[0], b[1] + 0.01, b[2] - (0.17 if f else 0.12)) @ S(0.95, 1.05, 0.5))
        absolute(m, "foot_" + n)
        m.blend = 0.05
        r = 0.27 if f else 0.22
        m.sphere(HIDE_D, r, T(c[0], 0.15, c[2] - 0.03) @ S(1.0, 0.68, 1.05))
        m.blend = 0.014
        for t in (-1, 0, 1):
            m.sphere(SLATE_L, 0.098 if f else 0.080, T(c[0] + t * r * 0.54, 0.085, c[2] - r * 0.96 + abs(t) * 0.05) @ S(0.95, 0.95, 0.9))
    absolute(m, "tail1")
    m.blend = 0.04
    m.seg(BARK, (0, 1.18, 1.02), (0, 0.84, 1.26), 0.115, 0.07)
    absolute(m, "tail2")
    m.seg(BARK_L, (0, 0.84, 1.26), (0, 0.56, 1.34), 0.07, 0.045)
    m.blend = 0.01
    for i in range(14):
        a = i * 2.4
        leaf(m, (LEAF, LEAF_L, MOSS)[i % 3], (math.sin(a) * 0.03, 0.62 - 0.010 * i, 1.33 + math.cos(a) * 0.03), a, -0.9 + 0.5 * math.sin(a * 1.3), 0.26)
    # the grove: three young trees on the shoulders
    trees = (((0, 1.96, -0.20), (0.05, 2.75, 0.02), 0.42), ((-0.36, 1.84, 0.18), (-0.55, 2.36, 0.32), 0.27), ((0.34, 1.82, 0.30), (0.50, 2.26, 0.52), 0.25))
    for j, (a, b, r) in enumerate(trees):
        absolute(m, "chest")
        m.blend = 0.04
        k = r / 0.42
        tube(m, BARK, bez((a[0], a[1] - 0.18, a[2]), ((a[0] + b[0]) / 2 + 0.10 * k, (a[1] + b[1]) / 2, a[2]), b, 5), [0.13 * k, 0.10 * k, 0.085 * k, 0.07 * k, 0.055 * k, 0.03 * k])
        for i in range(3):
            q = i * 2.1 + j
            tube(m, BARK_L, [tuple(a[u] + (b[u] - a[u]) * 0.62 for u in range(3)), (b[0] + math.sin(q) * r * 0.62, b[1] + 0.02, b[2] + math.cos(q) * r * 0.62)], [0.045 * k, 0.018 * k])
        m.blend = 0.012
        crown(m, (b[0], b[1] + 0.02, b[2]), r * 0.86, int(58 * k), 0.30 * (0.6 + 0.4 * k), j)
        absolute(m, "chest", 1)
        crown(m, (b[0], b[1] + 0.10, b[2]), r * 1.32, int(66 * k), 0.36 * (0.6 + 0.4 * k), j + 0.7)
    m.cur_stage = 0
    m.force_clay = False
    absolute(m, "chest")
    for sx in (-1, 1):  # old signs cut into the shoulder stones
        X = T(sx * 0.93, 1.42, -0.46) @ RZ(-sx * 0.42)
        q = [(X @ T(0, math.cos(i * 0.62) * (0.03 + 0.012 * i), math.sin(i * 0.62) * (0.03 + 0.012 * i))).translation for i in range(11)]
        absolute(m, "leg_f" + ("l" if sx < 0 else "r"))
        for i in range(10):
            m.seg(RUNE, tuple(q[i]), tuple(q[i + 1]), 0.013, 0.013, segs=3)
    absolute(m, "head")
    for sx in (-1, 1):
        for p in ant[sx]:
            blossom(m, p, 0.075)
    for j, (a, b, r) in enumerate(trees):
        absolute(m, "chest", 2)
        for i in range(int(30 * r / 0.42)):
            t = (i + 0.5) / int(30 * r / 0.42)
            q, u = i * 2.4 + 1 + j, math.acos(1 - 1.4 * t)
            d = (math.sin(u) * math.cos(q), math.cos(u), math.sin(u) * math.sin(q))
            blossom(m, (b[0] + d[0] * r * 1.66, b[1] + 0.12 + d[1] * r * 1.22, b[2] + d[2] * r * 1.66), 0.095 + 0.02 * (i % 3), d)
    m.force_clay = True
    for i in range(7):  # stage 2: standing stones along the back
        a = (i - 3) * 0.62
        absolute(m, "chest" if abs(i - 3) < 3 else "hips", 2)
        m.blend = 0.01
        x, z = math.sin(a) * 0.66, 0.05 + (1 - math.cos(a)) * 0.45
        spike(m, SLATE_L if i % 2 else SLATE, (x, 1.66 - 0.06 * abs(i - 3), z), (x * 1.35, 2.18 - 0.08 * abs(i - 3), z + 0.10), 0.13, n=4)
    m.cur_stage = 0
    clips(m, ("tail1", "tail2"), stride=18, run_stride=32, bob=0.03, run_bob=0.07, heavy=True, jaw="jaw")
    return m

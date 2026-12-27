"""Thornroot (original design): a young stag grown out of roots. Braided wood for muscles, a mane of leaves, and branches
for antlers that flower when it is pleased. Stage 1 fills the crown with leaves, stage 2 puts a blossoming tree on it."""
import math

from mathutils import Vector

from coat import vane
from k64blend import Model, T, S, RX, RY, RZ
from quad import absolute, clips, leg_bones, spike, tube, bez, LEGS

BARK = (0.46, 0.33, 0.21)
BARK_D = (0.29, 0.20, 0.13)
BARK_L = (0.64, 0.49, 0.31)
MOSS = (0.38, 0.56, 0.20)
LEAF = (0.36, 0.66, 0.22)
LEAF_L = (0.62, 0.84, 0.34)
HOOF = (0.18, 0.13, 0.10)
FACE = (0.80, 0.68, 0.48)
BUD = (1.0, 0.55, 0.74)
BUD_L = (1.0, 0.82, 0.62)
EYE = (0.55, 0.90, 0.30)


def leaf(m, col, p, yaw, pitch, L, stage=None):
    """One pointed leaf lying along its own -Z."""
    X = T(*(Vector(p) + m.offset)) @ RY(yaw) @ RX(pitch)
    q = [tuple(X @ Vector((0, L * h, -L * z)) - m.offset) for h, z in ((0, -0.04), (0.05, 0.40), (0.0, 0.96))]
    up = X.to_3x3() @ Vector((0, 1, 0))
    vane(m, col, tuple(min(c * 1.15 + 0.04, 1) for c in col), q, L * 0.27, lambda t: up, notch=False, veins=True, n=3 if m.cur_stage == 0 else 2)


def blossom(m, p, r, up=(0, 1, 0)):
    """Five petals and a bright middle, facing along up."""
    was, m.detail = m.detail, 1.0  # small and many
    X = T(*p) @ RY(math.atan2(up[0], up[2])) @ RX(math.acos(max(-1, min(1, up[1])))) 
    for i in range(5):
        m.sphere(BUD, r * 0.62, X @ RY(i * math.tau / 5) @ T(0, r * 0.25, -r * 0.62) @ RX(0.45) @ S(0.80, 0.28, 1.0), segs=7, rings=5)
    m.sphere(BUD_L, r * 0.34, X @ T(0, r * 0.30, 0), segs=7, rings=5)
    m.detail = was


def antler(m, sx, stage):
    q = bez((sx * 0.075, 1.52, -0.50), (sx * 0.30, 1.72, -0.40), (sx * 0.36, 2.02, -0.52), 8)
    tube(m, BARK_L, q, [0.036, 0.034, 0.032, 0.029, 0.026, 0.023, 0.019, 0.014, 0.007])
    for i, (d, l) in enumerate((((0.06, 0.12, -0.16), 1.0), ((0.17, 0.10, 0.05), 1.0), ((-0.06, 0.15, 0.05), 0.9))):
        a = q[2 + 2 * i]
        b = (a[0] + sx * d[0] * l, a[1] + d[1] * l, a[2] + d[2] * l)
        tube(m, BARK_L, bez(a, ((a[0] + b[0]) / 2 + sx * 0.02, (a[1] + b[1]) / 2 - 0.02, (a[2] + b[2]) / 2), b, 4), [0.024, 0.021, 0.017, 0.012, 0.005])
        for k in range(2):
            leaf(m, LEAF if k else LEAF_L, b, sx * (0.9 + k * 1.7) + i, 0.5 - k * 0.3, 0.13)


def build():
    m = Model("thornroot").glows(BUD, BUD_L)
    m.TRIS, m.PAINT, m.RAGGED, m.SCALE, m.SKIN = 13500, 0.005, 0.02, 1.2, 0.035
    m.dense = lambda p: 1 + 0.9 * (p[:, 2] < -0.48)
    m.surf = {HOOF: "horn", LEAF: "cloth", LEAF_L: "cloth", FACE: "skin", MOSS: "fur", "*": "wood"}
    m.force_clay = True
    m.bone("hips", (0, 0.86, 0.34))
    m.bone("chest", (0, 0.92, -0.06), "hips")
    m.bone("neck", (0, 1.02, -0.34), "chest")
    m.bone("head", (0, 1.40, -0.50), "neck")
    m.bone("jaw", (0, 1.34, -0.58), "head")
    m.bone("tail1", (0, 0.96, 0.56), "hips")
    F = ((0.16, 0.84, -0.26), (0.18, 0.48, -0.20), (0.18, 0.13, -0.24))
    B = ((0.16, 0.84, 0.36), (0.20, 0.52, 0.28), (0.19, 0.17, 0.46))
    leg_bones(m, F, B)
    # body: a core with roots wound round it
    absolute(m, "chest")
    m.blend = 0.10
    m.sphere(BARK, 0.265, T(0, 0.90, -0.17) @ S(0.86, 1.05, 1.10))
    m.sphere(BARK, 0.21, T(0, 0.86, 0.11) @ S(0.88, 0.94, 1.35))
    m.sphere(BARK_L, 0.17, T(0, 0.76, -0.22) @ S(0.85, 0.9, 1.15))
    absolute(m, "hips")
    m.sphere(BARK, 0.235, T(0, 0.88, 0.36) @ S(0.88, 0.98, 1.08))
    for k in range(5):
        for sx in (-1, 1):
            a = 0.35 + k * 0.52
            m.blend = 0.018
            pts = []
            for i in range(9):
                t = i / 8
                b = a + 0.55 * math.sin(t * 3.0 + k)
                r = 0.225 - 0.05 * math.sin(t * math.pi) + 0.010
                pts.append((sx * math.sin(b) * r * 1.0, 0.885 + math.cos(b) * r * 1.10, -0.34 + t * 0.86))
            for i in range(8):
                absolute(m, "chest" if i < 5 else "hips")
                w = 0.030 - 0.004 * (k % 3)
                m.limb((BARK_L, BARK, BARK_D)[k % 3], pts[i], pts[i + 1], w, w)
    for i in range(16):  # leaves and moss down the back
        z = -0.42 + i * 0.066
        absolute(m, "chest" if z < 0.18 else "hips")
        m.blend = 0.03
        m.sphere(MOSS, 0.105, T(0, 1.115 - 0.05 * math.sin((z + 0.42) * 3), z) @ S(1.05, 0.42, 0.9))
        m.blend = 0.008
        for sx in (-1, 1):
            leaf(m, (LEAF, LEAF_L, MOSS)[i % 3], (sx * 0.055, 1.13 - 0.05 * math.sin((z + 0.42) * 3), z), math.pi - sx * (0.75 + 0.2 * (i % 2)), 0.30, 0.20)
    absolute(m, "neck")
    m.blend = 0.06
    m.limb(BARK, (0, 0.98, -0.30), (0, 1.22, -0.43), 0.175, 0.125)
    m.limb(BARK, (0, 1.22, -0.43), (0, 1.40, -0.49), 0.125, 0.105)
    for r in range(4):  # mane
        for i in range(9):
            a = (i - 4) * 0.42
            y, z, w = 0.98 + r * 0.115, -0.30 - r * 0.052, 0.165 - r * 0.018
            m.blend = 0.008
            leaf(m, (LEAF, LEAF_L, LEAF, MOSS)[(i + r) % 4], (math.sin(a) * w, y, z - math.cos(a) * w * 0.9), -a, -1.15 + 0.15 * (i % 2), 0.215 - 0.015 * r)
    absolute(m, "head")
    m.blend = 0.05
    m.sphere(BARK, 0.150, T(0, 1.455, -0.52) @ S(0.98, 0.95, 1.05))
    m.blend = 0.06
    m.limb(FACE, (0, 1.455, -0.60), (0, 1.385, -0.80), 0.098, 0.066)
    m.blend = 0.03
    m.sphere(FACE, 0.085, T(0, 1.52, -0.60) @ S(0.85, 0.6, 1.0))
    m.sphere(HOOF, 0.040, T(0, 1.402, -0.858) @ S(1.25, 0.80, 0.7))
    m.blend = 0.006
    m.sphere(BARK_D, 0.058, T(0, 1.352, -0.80) @ S(1.05, 0.10, 1.2))
    for sx in (-1, 1):
        m.blend = 0.02
        for i, p in enumerate(bez((sx * 0.115, 1.50, -0.46), (sx * 0.26, 1.54, -0.42), (sx * 0.40, 1.47, -0.38), 7)):  # leaf ears
            m.sphere(LEAF if i % 7 else BARK, 0.066 * math.sin(math.pi * min(0.96, 0.30 + 0.66 * i / 7)) + 0.008, T(*p) @ RZ(-sx * 0.1) @ RX(0.35) @ S(1.0, 1.0, 0.34))
        for p in bez((sx * 0.17, 1.52, -0.462), (sx * 0.26, 1.535, -0.445), (sx * 0.34, 1.50, -0.415), 5):
            m.sphere(LEAF_L, 0.028, T(*p) @ S(1.3, 0.8, 0.4))
        m.sphere(BARK_D, 0.060, T(sx * 0.088, 1.535, -0.640) @ RZ(-sx * 0.30) @ S(1.1, 0.30, 0.6))
        e = T(sx * 0.098, 1.470, -0.625) @ RY(-sx * 0.75)
        m.blend = 0.004
        m.sphere(HOOF, 0.054, e @ T(0, 0, 0.008) @ S(1.10, 1.02, 0.66))
        m.eye(e, 0.048, 0.050, EYE, iris_r=0.88, pupil=(0.55, 0.60), white=(0.96, 0.97, 0.84), depth=0.80, lid=0.20)
        m.blend = 0.012
        antler(m, sx, 0)
    absolute(m, "jaw")
    m.blend = 0.02
    m.limb(FACE, (0, 1.36, -0.62), (0, 1.325, -0.79), 0.060, 0.040)
    for i in range(3):
        leaf(m, LEAF if i % 2 else MOSS, ((i - 1) * 0.028, 1.30, -0.72), (i - 1) * -0.3, -1.35, 0.17)
    for n in LEGS:
        sx = -1 if n[1] == "l" else 1
        f = n[0] == "f"
        a, b, c = [(sx * q[0], q[1], q[2]) for q in (F if f else B)]
        absolute(m, "leg_" + n)
        m.blend = 0.05
        m.limb(BARK, a, b, 0.118 if f else 0.145, 0.060)
        m.blend = 0.012
        tube(m, BARK_L, bez((a[0] + sx * 0.08, a[1] + 0.05, a[2] - 0.06), (a[0] + sx * 0.13, (a[1] + b[1]) / 2, a[2] + 0.08), (b[0] + sx * 0.03, b[1], b[2] - 0.03), 6), [0.030, 0.030, 0.028, 0.026, 0.022, 0.020, 0.016])
        absolute(m, "shin_" + n)
        m.blend = 0.03
        m.sphere(BARK, 0.066, T(*b))
        m.limb(BARK, b, c, 0.052, 0.044)
        m.blend = 0.010
        tube(m, BARK_D, bez((b[0] - sx * 0.04, b[1], b[2] - 0.03), (b[0] + sx * 0.07, (b[1] + c[1]) / 2, b[2] - 0.02), (c[0] - sx * 0.02, c[1], c[2] - 0.03), 6), [0.022] * 7)
        absolute(m, "foot_" + n)
        m.blend = 0.02
        for k in range(5):  # a cuff of leaves over the hoof
            q = k * math.tau / 5
            leaf(m, LEAF if k % 2 else LEAF_L, (c[0] + math.sin(q) * 0.035, c[1] + 0.035, c[2] - math.cos(q) * 0.035), -q, -0.9, 0.12)
        m.limb(HOOF, c, (c[0], 0.045, c[2] - 0.045), 0.050, 0.058)
        m.sphere(HOOF, 0.066, T(c[0], 0.036, c[2] - 0.06) @ S(0.95, 0.56, 1.15))
    absolute(m, "tail1")
    m.blend = 0.02
    m.limb(BARK, (0, 0.98, 0.54), (0, 1.02, 0.68), 0.045, 0.025)
    for i in range(9):
        q = i * 2.4
        leaf(m, (LEAF, LEAF_L, MOSS)[i % 3], (0, 1.0 + 0.004 * i, 0.60 + 0.010 * i), math.pi + math.sin(q) * 0.8, math.cos(q) * 0.8, 0.24)
    m.force_clay = False
    absolute(m, "head")
    for sx in (-1, 1):  # blossoms at the ends of the antlers
        q = bez((sx * 0.075, 1.52, -0.50), (sx * 0.30, 1.72, -0.40), (sx * 0.36, 2.02, -0.52), 8)
        for p in (q[8], (q[2][0] + sx * 0.06, q[2][1] + 0.12, q[2][2] - 0.16), (q[4][0] + sx * 0.17, q[4][1] + 0.10, q[4][2] + 0.05)):
            blossom(m, p, 0.055)
    m.force_clay = True
    for sx in (-1, 1):  # stage 1: the antlers leaf out and thorns grow on the shoulders
        absolute(m, "head", 1)
        m.blend = 0.008
        for i in range(16):
            a = i * 2.4
            leaf(m, LEAF if i % 3 else LEAF_L, (sx * (0.27 + 0.012 * (i % 5)), 1.70 + i * 0.021, -0.46 + 0.05 * math.sin(a)), a, 0.4 * math.cos(a * 2), 0.21)
        absolute(m, "chest", 1)
        for i in range(4):
            spike(m, BARK_L, (sx * 0.16, 1.04 - 0.05 * i, -0.28 + i * 0.11), (sx * (0.36 - 0.03 * i), 1.22 - 0.06 * i, -0.20 + i * 0.14), 0.045, n=4, bend=(sx * 0.03, 0, 0))
    absolute(m, "head", 2)  # stage 2: a whole crown in blossom
    m.blend = 0.01
    for i in range(52):
        t = (i + 0.5) / 52
        a, u = i * 2.4, math.acos(1 - 1.35 * t)
        d = (math.sin(u) * math.cos(a), math.cos(u), math.sin(u) * math.sin(a))
        leaf(m, (LEAF, LEAF_L, MOSS, LEAF)[i % 4], (d[0] * 0.46, 1.98 + d[1] * 0.26, -0.44 + d[2] * 0.40), math.atan2(-d[0], -d[2]), 0.70 * (math.asin(max(-1, min(1, d[1]))) - math.pi / 2), 0.36)
    m.force_clay = False
    for i in range(22):
        t = (i + 0.5) / 22
        a, u = i * 2.4 + 1, math.acos(1 - 1.3 * t)
        d = (math.sin(u) * math.cos(a), math.cos(u), math.sin(u) * math.sin(a))
        blossom(m, (d[0] * 0.60, 1.99 + d[1] * 0.37, -0.44 + d[2] * 0.53), 0.075 + 0.015 * (i % 3), d)
    m.force_clay = True
    m.cur_stage = 0
    clips(m, ("tail1",), stride=26, run_stride=46, bob=0.03, run_bob=0.12, jaw="jaw")
    m.actions["swim"] = m.actions["walk"]
    return m

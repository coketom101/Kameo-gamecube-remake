"""Magmaback (original design), re-sculpted: a hunched basalt ape that walks on its fists, molten light showing through the
cracks. Stage 1 adds basalt shoulder columns, stage 2 a burning ridge."""
import math

from k64blend import Model, T, S, RX, RY, RZ
from quad import absolute, clips, leg_bones, spike, tube, bez, LEGS

ROCK = (0.33, 0.28, 0.28)
ROCK_L = (0.52, 0.46, 0.43)
ROCK_D = (0.17, 0.14, 0.15)
BELLY = (0.50, 0.33, 0.24)
HOT = (1.0, 0.50, 0.10)
IVORY = (0.86, 0.74, 0.54)
EYE = (1.0, 0.70, 0.16)


def build():
    m = Model("magmaback")
    m.TRIS, m.PAINT, m.RAGGED, m.SCALE, m.SKIN = 13000, 0.006, 0.04, 2.0, 0.07
    m.dense = lambda p: 1 + 0.7 * (p[:, 2] < -0.75)
    m.surf = {BELLY: "leather", IVORY: "horn", "*": "stone"}
    m.force_clay = True
    m.glows(HOT)
    m.bone("hips", (0, 0.95, 0.42))
    m.bone("chest", (0, 1.35, -0.05), "hips")
    m.bone("neck", (0, 1.55, -0.52), "chest")
    m.bone("head", (0, 1.55, -0.72), "neck")
    m.bone("jaw", (0, 1.42, -0.80), "head")
    F = ((0.72, 1.55, -0.18), (0.92, 0.92, -0.30), (0.88, 0.34, -0.42))
    B = ((0.32, 0.82, 0.48), (0.40, 0.48, 0.36), (0.42, 0.14, 0.50))
    leg_bones(m, F, B)
    absolute(m, "chest")
    m.blend = 0.14
    m.sphere(ROCK, 0.66, T(0, 1.42, -0.05) @ S(1.12, 0.88, 0.95))
    m.sphere(BELLY, 0.46, T(0, 1.20, -0.30) @ S(1.0, 0.95, 0.75))
    absolute(m, "hips")
    m.sphere(ROCK, 0.45, T(0, 0.98, 0.40) @ S(1.0, 0.92, 0.95))
    absolute(m, "chest")
    for row in range(4):  # overlapping basalt slabs down the back
        for i in range(4 - row % 2):
            x = (i - (3 - row % 2) / 2) * 0.36
            z, y = -0.12 + row * 0.23, 1.98 - row * row * 0.075 - abs(x) * 0.35
            absolute(m, "chest" if row < 3 else "hips")
            m.blend = 0.02
            m.box((ROCK_L, ROCK, ROCK_D)[(i + row) % 3], (0.155, 0.075, 0.135), T(x, y, z) @ RZ(-x * 0.8) @ RX(0.25 + row * 0.24) @ RY(0.2 * (i % 2)))
    absolute(m, "neck")
    m.blend = 0.12
    m.sphere(ROCK, 0.34, T(0, 1.55, -0.52))
    absolute(m, "head")
    m.blend = 0.06
    m.sphere(ROCK, 0.29, T(0, 1.60, -0.80) @ S(1.0, 0.95, 0.95))
    m.sphere(ROCK_L, 0.20, T(0, 1.49, -1.00) @ S(1.12, 0.72, 0.8))
    m.blend = 0.03
    m.box(ROCK_L, (0.27, 0.055, 0.09), T(0, 1.735, -1.00) @ RX(-0.25))
    m.sphere(ROCK_D, 0.20, T(0, 1.86, -0.78) @ S(0.9, 0.55, 1.1))
    for sx in (-1, 1):
        m.blend = 0.03
        m.sphere(ROCK_D, 0.09, T(sx * 0.13, 1.64, -1.02) @ S(1.05, 0.7, 0.6))
        m.sphere(ROCK_D, 0.028, T(sx * 0.05, 1.555, -1.155))
        spike(m, ROCK_D, (sx * 0.20, 1.80, -0.80), (sx * 0.44, 2.06, -0.72), 0.085, bend=(sx * 0.06, -0.04, 0))
        m.blend = 0.01
        m.eye(T(sx * 0.13, 1.645, -1.055) @ RY(-sx * 0.25), 0.058, 0.046, EYE, iris_r=0.8, pupil=(0.35, 0.4), white=(1.0, 0.80, 0.45), depth=0.8, lid=0.45)
    absolute(m, "jaw")
    m.blend = 0.05
    m.sphere(ROCK, 0.21, T(0, 1.385, -0.95) @ S(1.18, 0.52, 0.95))
    for sx in (-1, 1):
        spike(m, IVORY, (sx * 0.16, 1.41, -1.09), (sx * 0.20, 1.58, -1.17), 0.045, n=4)
    for n in LEGS:
        sx = -1 if n[1] == "l" else 1
        f = n[0] == "f"
        a, b, c = [(sx * q[0], q[1], q[2]) for q in (F if f else B)]
        absolute(m, "leg_" + n)
        m.blend = 0.08
        m.seg(ROCK, a, b, 0.27 if f else 0.23, 0.17)
        if f:
            m.sphere(ROCK_L, 0.36, T(a[0] * 1.04, a[1] + 0.08, a[2]) @ S(0.92, 0.88, 0.95))
            m.blend = 0.02
            for k in range(3):
                m.box(ROCK_D if k % 2 else ROCK, (0.12, 0.06, 0.14), T(a[0] + sx * (0.05 + 0.11 * k), a[1] + 0.36 - 0.09 * k * k, a[2] + 0.02) @ RZ(-sx * (0.2 + 0.35 * k)))
        absolute(m, "shin_" + n)
        m.blend = 0.07
        if f:
            m.seg(ROCK, b, c, 0.19, 0.27)
            m.sphere(ROCK_L, 0.20, T(b[0] + sx * 0.05, b[1], b[2] + 0.08) @ S(0.9, 1.1, 0.8))
        else:
            m.seg(ROCK, b, c, 0.17, 0.16)
        absolute(m, "foot_" + n)
        if f:
            m.sphere(ROCK, 0.30, T(c[0], 0.29, c[2]) @ S(1.02, 0.88, 1.0))
            m.blend = 0.02
            for t in range(4):
                m.sphere(ROCK_L if t % 2 else ROCK_D, 0.092, T(c[0] + (t - 1.5) * 0.13, 0.13, c[2] - 0.24 + abs(t - 1.5) * 0.03) @ S(0.95, 1.15, 1.0))
            m.sphere(ROCK_D, 0.09, T(c[0] - sx * 0.27, 0.24, c[2] - 0.10) @ S(0.9, 1.3, 1))
        else:
            m.sphere(ROCK_D, 0.20, T(c[0], 0.10, c[2] - 0.06) @ S(1, 0.55, 1.35))
    m.force_clay = False  # molten seams

    def seam(bone, pts, r=0.03, stage=0):
        absolute(m, bone, stage)
        n = len(pts)
        m.tongue(HOT, pts, [0.003] + [r * (0.8 + 0.4 * (i % 2)) for i in range(n - 2)] + [0.003], sides=6)
    for sx in (-1, 1):
        s = "r" if sx > 0 else "l"
        seam("chest", [(sx * 0.20, 1.42, -0.605), (sx * 0.28, 1.55, -0.585), (sx * 0.36, 1.60, -0.50), (sx * 0.47, 1.74, -0.36)])
        seam("chest", [(sx * 0.06, 1.00, -0.60), (sx * 0.12, 1.14, -0.655), (sx * 0.07, 1.26, -0.665), (sx * 0.15, 1.40, -0.625)], 0.026)
        seam("shin_f" + s, [(sx * 0.94, 0.86, -0.49), (sx * 0.86, 0.74, -0.545), (sx * 0.95, 0.62, -0.60), (sx * 0.86, 0.46, -0.685)], 0.034)
        seam("shin_f" + s, [(sx * 1.10, 0.80, -0.30), (sx * 1.13, 0.68, -0.38), (sx * 1.14, 0.55, -0.34), (sx * 1.16, 0.42, -0.42)], 0.03)
        seam("leg_f" + s, [(sx * 1.02, 1.38, -0.38), (sx * 1.06, 1.24, -0.30), (sx * 1.00, 1.14, -0.40), (sx * 1.06, 1.02, -0.32)], 0.028)
        for i in range(3):  # stage 1: basalt columns on the shoulders
            absolute(m, "leg_f" + s, 1)
            m.force_clay, m.blend = True, 0.012
            m.cyl(ROCK_L if i % 2 else ROCK, 0.10, 0.075, 0.46 - 0.10 * i, T(sx * (0.62 + 0.17 * i), 1.80 - 0.06 * i, -0.10 + 0.08 * (i % 2)) @ RZ(-sx * (0.1 + 0.32 * i)), segs=6)
            m.force_clay = False
    for i in range(5):  # stage 2: a ridge of fire
        absolute(m, "chest" if i < 3 else "hips", 2)
        z, y = -0.22 + i * 0.20, 2.02 - 0.05 * i * i
        m.tongue(HOT, bez((0, y - 0.1, z), (0, y + 0.30, z), (0, y + 0.52 - 0.05 * i, z + 0.24), 6), [0.09, 0.13, 0.12, 0.09, 0.06, 0.03, 0.004])
    m.cur_stage = 0
    m.force_clay = True
    clips(m, (), stride=18, run_stride=30, bob=0.03, run_bob=0.07, heavy=True, jaw="jaw")
    return m

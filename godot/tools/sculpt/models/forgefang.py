"""Forgefang (original design): Magmaback and Burrowfang fused. The digger's body as a walking forge: a hide of dark rock with molten
seams, claws hot from the fire, curled horns, iron on the shoulders and two chimneys on its back that never go out."""
import math

import hero
from hero import off
from k64blend import T, S, RX, RY, RZ
from quad import absolute, bez, spike, tube

ROCK, ROCK_D, EMBER = (0.27, 0.21, 0.21), (0.13, 0.10, 0.11), (0.80, 0.42, 0.20)
IRON, IRON_L, IVORY = (0.30, 0.30, 0.34), (0.50, 0.49, 0.51), (0.88, 0.76, 0.56)
HOT, HOT_L, BRASS = (1.0, 0.45, 0.08), (1.0, 0.74, 0.26), (0.84, 0.56, 0.24)


def build():
    m, g = hero.based_on("burrowfang", "forgefang", FUR=ROCK, FUR_L=EMBER, SADDLE=ROCK_D, SLATE=IRON, SLATE_L=IRON_L, CLAW=(1.0, 0.55, 0.14), CLAW_D=(0.45, 0.16, 0.08), CLOTH=(0.26, 0.12, 0.09), STRAP=(0.12, 0.08, 0.08), BRASS=BRASS,
                         LAMP=HOT_L, FANG=IVORY, EYE=(1.0, 0.62, 0.10), NOSE=(0.10, 0.06, 0.07))
    m.TRIS = 21000
    m.surf.update({ROCK: "stone", ROCK_D: "stone", IRON: "metal", IRON_L: "metal", IVORY: "horn"})
    m.glows(HOT, HOT_L)
    with hero.bigger(m, (0, 1.10, -0.05), 1.12):
        absolute(m, "head")
        for x in (-1, 1):            # curled horns
            m.blend = 0.010
            q = bez((x * 0.118, 1.290, -0.060), (x * 0.360, 1.290, 0.010), (x * 0.290, 1.480, -0.150), 12)
            tube(m, ROCK_D, q[:9], [0.050 * (1 - i / 12) ** 0.8 + 0.004 for i in range(9)])
            tube(m, IVORY, q[8:], [0.050 * (1 - i / 12) ** 0.8 + 0.005 for i in range(8, 13)])
            for i in (2, 4, 6):
                m.sphere(IRON_L, 0.052 - 0.0036 * i, T(*q[i]) @ RZ(-x * (1.45 - 0.24 * i)) @ S(1, 0.16, 1))
    for s, x, f in hero.sides(g.J):
        A = f("shoulder")
        absolute(m, "arm_" + s)      # iron over the shoulders
        m.blend = 0.008
        for k in range(3):
            m.sphere(IRON_L if k % 2 else IRON, 1.0, T(A[0] + x * (0.030 + 0.048 * k), A[1] + 0.092 - 0.052 * k, A[2]) @ RZ(-x * (0.35 + 0.38 * k)) @ S(0.112 - 0.006 * k, 0.034, 0.128 - 0.006 * k))
            for z in (-0.085, 0.085):
                m.sphere(BRASS, 0.014, T(A[0] + x * (0.062 + 0.048 * k), A[1] + 0.112 - 0.056 * k, A[2] + z))
        absolute(m, "chest")         # chimneys
        c = (x * 0.150, 0.960, 0.190)
        X = T(*c) @ RZ(-x * 0.16) @ RX(0.30)
        m.blend = 0.010
        m.cyl(ROCK, 0.098, 0.078, 0.30, X, segs=8)
        for y, r in ((0.05, 0.100), (0.19, 0.090)):
            m.sphere(IRON, r, X @ T(0, y, 0) @ S(1, 0.16, 1))
        for i in range(8):
            a = i * math.tau / 8
            m.box(IRON_L if i % 2 else IRON, (0.026, 0.030, 0.018), X @ RY(a) @ T(0, 0.305, 0.076))
        m.force_clay = False
        m.sphere(HOT_L, 0.064, X @ T(0, 0.300, 0) @ S(1, 0.35, 1), segs=12, rings=6)
        for i in range(4):
            a = i * math.tau / 4 + x
            p, b, e = ((X @ T(math.sin(a) * r, y, math.cos(a) * r)).translation for r, y in ((0.026, 0.300), (0.050, 0.385), (0.012, 0.470 + 0.035 * (i % 2))))
            m.tongue(HOT if i % 2 else HOT_L, bez(p, b, e, 6), [0.018, 0.030, 0.030, 0.024, 0.016, 0.008, 0.001], sides=6)
        m.force_clay = True
    seams(m, g)
    return m


def seams(m, g):
    m.force_clay = False

    def seam(bone, pts, r=0.013, d=(0, 0, 1)):
        absolute(m, bone)
        pts = hero.onto(m, pts, d, 0.003)
        m.tongue(HOT, pts, [0.002] + [r * (0.8 + 0.4 * (i % 2)) for i in range(len(pts) - 2)] + [0.002], sides=6)
    for s, x, f in hero.sides(g.J):
        A, B, W, K = f("shoulder"), f("elbow"), f("wrist"), f("knee")
        seam("chest", [(x * 0.180, 0.900, 0), (x * 0.215, 0.865, 0), (x * 0.190, 0.830, 0), (x * 0.235, 0.790, 0)])
        seam("chest", [(x * 0.030, 0.915, 0), (x * 0.065, 0.880, 0), (x * 0.040, 0.845, 0), (x * 0.095, 0.815, 0), (x * 0.080, 0.775, 0)], 0.012)
        seam("spine", [(x * 0.155, 0.760, 0), (x * 0.195, 0.735, 0), (x * 0.165, 0.700, 0), (x * 0.200, 0.665, 0)], 0.012)
        seam("arm_" + s, [off(A, x * 0.060, -0.080, 0), off(A, x * 0.100, -0.120, 0), off(A, x * 0.070, -0.165, 0), off(A, x * 0.115, -0.215, 0)])
        seam("fore_" + s, [off(B, x * 0.000, -0.005, 0), off(B, x * 0.035, -0.045, 0), off(B, x * 0.005, -0.080, 0), off(B, x * 0.040, -0.115, 0)])
        for i in range(3):           # between the knuckles
            z = W[2] - 0.010 + (i - 1) * 0.044
            seam("hand_" + s, [(W[0] + x * 0.06, W[1] - 0.060, z), (W[0] + x * 0.06, W[1] - 0.100, z), (W[0] + x * 0.06, W[1] - 0.140, z)], 0.008, (-x, 0, 0))
        seam("chest", [(x * 0.050, 0.880, 0), (x * 0.090, 0.845, 0), (x * 0.060, 0.800, 0), (x * 0.110, 0.760, 0)], 0.015, (0, 0, -1))
        seam("shin_" + s, [off(K, x * 0.010, -0.120, 0), off(K, x * 0.030, -0.145, 0), off(K, x * 0.010, -0.170, 0)], 0.010)
    m.force_clay = True

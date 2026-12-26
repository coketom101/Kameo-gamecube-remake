"""Emberclaw (original design), re-sculpted: a lean ember fox-cat with long tufted ears, a flame mane and a burning
tail. Stage 1 lengthens the mane, stage 2 adds a blaze along the back."""
import math

from k64blend import Model, T, S, RX, RY, RZ
from quad import absolute, clips, leg_bones, spike, tube, LEGS, bez

FUR = (0.86, 0.27, 0.06)
FUR_D = (0.55, 0.12, 0.04)
CREAM = (0.98, 0.78, 0.46)
SOCK = (0.20, 0.09, 0.07)
FLAME = (1.0, 0.72, 0.18)
FLAME_D = (1.0, 0.42, 0.06)
EYE = (0.75, 0.95, 0.22)
DARK = (0.05, 0.03, 0.03)


def build():
    m = Model("emberclaw")
    m.TRIS = 13000
    m.PAINT = 0.005
    m.SKIN = 0.035
    m.force_clay = True
    m.glows(FLAME, FLAME_D)
    m.bone("hips", (0, 0.68, 0.34))
    m.bone("chest", (0, 0.72, -0.02), "hips")
    m.bone("neck", (0, 0.82, -0.32), "chest")
    m.bone("head", (0, 1.00, -0.50), "neck")
    m.bone("jaw", (0, 0.95, -0.58), "head")
    m.bone("tail1", (0, 0.74, 0.52), "hips")
    m.bone("tail2", (0, 0.86, 0.78), "tail1")
    m.bone("tail3", (0, 1.06, 0.98), "tail2")
    F = ((0.15, 0.68, -0.24), (0.165, 0.37, -0.19), (0.165, 0.10, -0.23))
    B = ((0.14, 0.66, 0.36), (0.175, 0.42, 0.30), (0.17, 0.16, 0.47))
    leg_bones(m, F, B)

    absolute(m, "chest")
    m.blend = 0.10
    m.sphere(FUR, 0.235, T(0, 0.72, -0.16) @ S(0.86, 1.02, 1.12))
    m.sphere(FUR, 0.17, T(0, 0.70, 0.12) @ S(0.86, 0.92, 1.3))
    m.sphere(CREAM, 0.15, T(0, 0.62, -0.24) @ S(0.85, 0.95, 1.0))
    absolute(m, "hips")
    m.sphere(FUR, 0.20, T(0, 0.70, 0.36) @ S(0.86, 0.95, 1.1))
    absolute(m, "neck")
    m.blend = 0.07
    m.seg(FUR, (0, 0.80, -0.27), (0, 0.99, -0.46), 0.165, 0.125)
    m.blend = 0.015
    for i in range(5):  # shaggy chest ruff
        x = (i - 2) * 0.05
        spike(m, CREAM, (x, 0.80, -0.38), (x * 1.5, 0.55 + abs(i - 2) * 0.035, -0.42), 0.052, bend=(0, 0, -0.05))
    for sx in (-1, 1):
        for i in range(3):
            spike(m, FUR if i % 2 == 0 else FUR_D, (sx * 0.12, 0.92 - i * 0.05, -0.36), (sx * (0.235 - i * 0.02), 0.80 - i * 0.075, -0.20), 0.055, bend=(sx * 0.03, 0.02, 0))

    absolute(m, "head")
    m.blend = 0.05
    m.sphere(FUR, 0.165, T(0, 1.05, -0.52) @ S(1.02, 0.92, 1.0))
    m.sphere(FUR, 0.078, T(0, 1.005, -0.665) @ S(0.92, 0.72, 1.25))
    m.blend = 0.02
    m.sphere(CREAM, 0.062, T(0, 0.982, -0.695) @ S(1.05, 0.62, 1.2))
    m.sphere(DARK, 0.026, T(0, 1.02, -0.772) @ S(1.15, 0.8, 0.7))
    for sx in (-1, 1):
        m.blend = 0.03
        m.sphere(CREAM, 0.072, T(sx * 0.098, 0.985, -0.575) @ S(0.9, 0.8, 1.0))
        spike(m, CREAM, (sx * 0.12, 0.99, -0.53), (sx * 0.235, 0.915, -0.43), 0.055)
        spike(m, FUR, (sx * 0.13, 1.03, -0.51), (sx * 0.26, 0.995, -0.40), 0.05)
        m.blend = 0.018
        # tall ears with dark tips
        pts = bez((sx * 0.085, 1.16, -0.48), (sx * 0.15, 1.30, -0.46), (sx * 0.185, 1.49, -0.39), 7)
        for i, p in enumerate(pts):
            t = i / 7
            m.sphere(SOCK if t > 0.68 else FUR, 0.072 * (1 - t) ** 0.65 * (1 + 0.5 * t) + 0.008, T(*p) @ RY(-sx * 0.35) @ S(1, 1.35, 0.42))
        for i, p in enumerate(pts[1:5]):
            m.sphere(CREAM, 0.040 * (1 - i / 7), T(p[0] - sx * 0.006, p[1], p[2] - 0.025) @ RY(-sx * 0.35) @ S(1, 1.4, 0.32))
        m.sphere(FUR_D, 0.052, T(sx * 0.066, 1.118, -0.640) @ RZ(-sx * 0.42) @ S(1.15, 0.28, 0.5))   # brow
        m.force_clay = False
        e = T(sx * 0.074, 1.064, -0.636) @ RY(-sx * 0.55)
        m.sphere(DARK, 0.041, e @ T(0, 0.001, 0.006) @ RZ(-sx * 0.25) @ S(1.12, 0.92, 0.7))
        m.sphere(EYE, 0.034, e @ S(1.02, 0.96, 0.8))
        m.sphere(DARK, 0.022, e @ T(-sx * 0.003, 0, -0.015) @ S(0.5, 1.15, 0.8))
        m.sphere((1, 1, 1), 0.007, e @ T(0.007, 0.012, -0.027))
        m.force_clay = True
    absolute(m, "jaw")
    m.blend = 0.015
    m.sphere(CREAM, 0.05, T(0, 0.945, -0.655) @ S(0.95, 0.5, 1.35))

    for n in LEGS:
        sx = -1 if n[1] == "l" else 1
        f = n[0] == "f"
        a, b, c = [(sx * q[0], q[1], q[2]) for q in (F if f else B)]
        absolute(m, "leg_" + n)
        m.blend = 0.05
        m.seg(FUR, a, b, 0.10 if f else 0.125, 0.058)
        absolute(m, "shin_" + n)
        m.blend = 0.03
        m.sphere(FUR, 0.058, T(*b))
        m.seg(SOCK, b, c, 0.052, 0.042)
        absolute(m, "foot_" + n)
        m.sphere(SOCK, 0.05, T(*c))
        if not f:
            m.seg(SOCK, c, (c[0], 0.06, c[2] - 0.05), 0.045, 0.05)
        zf = c[2] - (0.06 if f else 0.10)
        m.sphere(SOCK, 0.072, T(c[0], 0.05, zf) @ S(0.95, 0.68, 1.25))
        m.blend = 0.008
        for t in (-1, 0, 1):
            m.sphere(SOCK, 0.032, T(c[0] + t * 0.043, 0.034, zf - 0.075 + abs(t) * 0.014))
            m.force_clay = False
            m.cyl(CREAM, 0.012, 0.001, 0.045, T(c[0] + t * 0.043, 0.032, zf - 0.10 + abs(t) * 0.014) @ RX(-1.85), segs=3)
            m.force_clay = True

    tp = bez((0, 0.74, 0.50), (0, 0.66, 0.92), (0, 1.12, 1.00), 9)
    for i in range(9):
        absolute(m, ("tail1", "tail2", "tail3")[i // 3])
        m.blend = 0.05
        r = 0.05 + 0.05 * math.sin(i / 9 * math.pi)
        m.seg(FUR if i < 6 else FUR_D, tp[i], tp[i + 1], r, 0.05 + 0.05 * math.sin((i + 1) / 9 * math.pi))
        m.sphere(FUR if i < 6 else FUR_D, r, T(*tp[i]))
    # flames: crisp glowing licks
    m.force_clay = False

    def lick(p, h, r, lean=(0, 0), stage=0, bone="tail3"):
        absolute(m, bone, stage)
        q = bez(p, (p[0] + lean[0] * 0.2, p[1] + h * 0.55, p[2] + lean[1] * 0.2), (p[0] + lean[0], p[1] + h, p[2] + lean[1]), 7)
        for i in range(7):
            f0, f1 = [math.sin(min(1, (t / 7) * 1.0 + 0.22) * math.pi) ** 0.8 * r + 0.002 for t in (i, i + 1)]
            m.seg(FLAME_D if i > 3 else FLAME, q[i], q[i + 1], f0, f1 if i < 6 else 0.001, segs=5)
    e = tp[-1]
    lick((e[0], e[1] - 0.02, e[2]), 0.36, 0.085, (0, 0.10))
    lick((e[0] - 0.05, e[1] - 0.02, e[2] + 0.03), 0.23, 0.05, (-0.08, 0.10))
    lick((e[0] + 0.05, e[1] - 0.02, e[2] + 0.02), 0.25, 0.05, (0.08, 0.06))
    for i in range(4):  # mane
        z = -0.42 + i * 0.085
        y = 1.165 - i * 0.075
        lick((0, y, z), 0.19 - i * 0.012, 0.042, (0.02 * (-1) ** i, 0.13), 0, "head" if i == 0 else "neck")
        lick((0.05 * (-1) ** i, y - 0.02, z + 0.02), 0.27, 0.045, (0.08 * (-1) ** i, 0.20), 1, "neck")
    for i in range(5):
        lick((0, 0.92 - i * 0.012, -0.10 + i * 0.12), 0.24, 0.05, (0.02 * (-1) ** i, 0.14), 2, "chest" if i < 3 else "hips")
    m.force_clay = True
    clips(m, ("tail1", "tail2", "tail3"), stride=30, run_stride=50, bob=0.025, run_bob=0.10, jaw="jaw")
    return m

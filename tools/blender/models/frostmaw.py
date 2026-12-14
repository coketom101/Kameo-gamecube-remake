"""Frostmaw (original design): a low, broad snow badger with a shaggy white coat, a slate stripe
down the back and over the eyes, a short blunt snout, two icicle tusks and stubby slate legs
with pale claws. Stage 1 grows a mane of frost crystals; stage 2 tall ice spires."""
import math

from k64blend import Model, T, S, RX, RY, RZ, quad_anims

FUR = (0.92, 0.94, 0.98)
FUR_S = (0.80, 0.84, 0.92)
SLATE = (0.38, 0.42, 0.52)
ICE = (0.65, 0.85, 1.00)
ICE_B = (0.85, 0.95, 1.00)
NOSE = (0.20, 0.20, 0.28)
EYE = (0.55, 0.85, 1.00)

LEGS = ("leg_fl", "leg_fr", "leg_bl", "leg_br")


def k(c, f):
    return tuple(min(1.0, x * f) for x in c)


def build():
    m = Model("frostmaw").glows(EYE)
    m.bone("body", (0, 0.62, 0))
    m.bone("head", (0, 0.72, -0.75), "body")
    for name, x, z in (("leg_fl", -0.38, -0.4), ("leg_fr", 0.38, -0.4), ("leg_bl", -0.38, 0.4), ("leg_br", 0.38, 0.4)):
        m.bone(name, (x, 0.40, z), "body")
    m.bone("tail", (0, 0.67, 0.72), "body")

    m.part("body")
    m.sphere(FUR, 0.6, S(0.95, 0.65, 1.25), segs=14, rings=9, noise=0.1)
    m.sphere(FUR_S, 0.45, T(0, -0.16, 0) @ S(1.05, 0.5, 1.3), segs=12, rings=6, noise=0.12)
    for i in range(7):  # shaggy fur tufts along the flanks
        z = -0.55 + 0.18 * i
        for sd in (-1, 1):
            m.cyl(FUR_S, 0.09, 0.0, 0.16, T(sd * 0.52, -0.1 - 0.03 * (i % 2), z) @ RZ(sd * 2.3), segs=5, smooth=False)
    m.sphere(SLATE, 0.6, T(0, 0.05, 0) @ S(0.26, 0.67, 1.18), segs=10, rings=8, noise=0.1)  # slate back stripe
    for sd in (-1, 1):
        m.sphere(k(SLATE, 1.15), 0.6, T(sd * 0.11, 0.03, 0.02) @ S(0.12, 0.66, 1.12), segs=8, rings=7)
    m.part("body", stage=1, at=(0, 0.35, -0.2))
    for i in range(5):
        m.cyl(ICE if i % 2 else ICE_B, 0.09, 0.0, 0.35 + 0.08 * (i % 2), T(-0.3 + 0.15 * i, 0, 0) @ RZ(0.5 - 0.25 * i), segs=5,
              smooth=False, noise=0.03)
    m.part("body", stage=2, at=(0, 0.45, 0.1))
    for i in range(4):
        m.cyl(k(ICE, 1.05), 0.12, 0.0, 0.55 + 0.1 * (i % 2), T(-0.25 + 0.17 * i, 0, 0.2 * (i % 2)) @ RX(0.4) @ RZ(0.15 * (1.5 - i)),
              segs=5, smooth=False, noise=0.03)
        m.cyl(ICE_B, 0.06, 0.0, 0.3, T(-0.25 + 0.17 * i + 0.06, 0, 0.2 * (i % 2) + 0.1) @ RX(0.7), segs=4, smooth=False)

    m.part("head")
    m.sphere(FUR, 0.34, S(1.05, 0.85, 1.0), segs=12, rings=8, noise=0.1)
    for sd in (-1, 1):
        m.box(SLATE, (0.06, 0.2, 0.3), T(sd * 0.17, 0.12, -0.05) @ RZ(sd * 0.15), noise=0.1)  # face stripes
        m.sphere(FUR, 0.1, T(sd * 0.24, 0.26, 0.08) @ S(1, 0.7, 0.5), segs=7, rings=4)  # small round ears
        m.sphere(SLATE, 0.06, T(sd * 0.245, 0.27, 0.06) @ S(1, 0.7, 0.5), segs=6, rings=4)
        m.sphere(EYE, 0.045, T(sd * 0.135, 0.1, -0.3) @ S(1, 0.85, 0.6), segs=7, rings=5, noise=0)
        m.sphere(NOSE, 0.025, T(sd * 0.14, 0.1, -0.33), segs=5, rings=3, noise=0)
        m.sphere((1, 1, 1), 0.012, T(sd * 0.14 + 0.015, 0.12, -0.335), segs=4, rings=3, noise=0)
        m.sphere(FUR_S, 0.1, T(sd * 0.22, -0.1, -0.18) @ S(0.8, 0.8, 1), segs=7, rings=5, noise=0.12)  # cheek ruff
        m.cyl(ICE, 0.05, 0.0, 0.3, T(sd * 0.1, -0.15, -0.4) @ RX(math.pi - 0.25), segs=6, smooth=False)  # icicle tusks
        m.cyl(ICE_B, 0.025, 0.0, 0.18, T(sd * 0.1 + 0.01, -0.17, -0.42) @ RX(math.pi - 0.25), segs=4, smooth=False)
    m.sphere(k(FUR, 0.97), 0.17, T(0, -0.06, -0.32) @ S(1, 0.85, 1.05), segs=10, rings=6)  # snout
    m.sphere(NOSE, 0.065, T(0, -0.01, -0.48) @ S(1.2, 0.8, 0.8), segs=8, rings=5)
    m.box(NOSE, (0.08, 0.012, 0.02), T(0, -0.14, -0.43))  # mouth

    for i, name in enumerate(LEGS):
        m.part(name)
        m.sphere(SLATE, 0.15, S(1, 1, 1.05), segs=8, rings=5, noise=0.12)
        m.seg(SLATE, (0, 0, 0), (0, -0.3, -0.02), 0.13, 0.12, segs=8)
        m.sphere(k(SLATE, 0.9), 0.14, T(0, -0.34, -0.05) @ S(1, 0.5, 1.25), segs=8, rings=5)
        for t in (-1, 0, 1):  # pale claws
            m.cyl(ICE_B, 0.025, 0.0, 0.11, T(t * 0.06, -0.37, -0.18) @ RX(-math.pi / 2 - 0.4), segs=4, smooth=False)

    m.part("tail")
    m.sphere(FUR, 0.18, T(0, 0, 0.06) @ S(0.9, 0.85, 1.2), segs=8, rings=5, noise=0.14)
    m.sphere(SLATE, 0.1, T(0, 0.02, 0.22), segs=6, rings=4)

    quad_anims(m, LEGS, tail="tail", stride=28, bob=0.035, swim=True)
    return m

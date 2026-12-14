"""Magmaback (original design): a hunched, knuckle-walking basalt brute. Dark faceted rock hide
split by glowing magma seams, a heavy brow over ember eyes, a lighter belly plate and huge
fists. Stage 1 adds basalt shoulder slabs; stage 2 erupts a ridge of magma spires."""
import math

from k64blend import Model, T, S, RX, RY, RZ, biped_anims

ROCK = (0.30, 0.27, 0.28)
ROCK_L = (0.40, 0.36, 0.36)
SEAM = (1.00, 0.55, 0.12)
HOT = (1.00, 0.85, 0.35)
BELLY = (0.46, 0.37, 0.33)
EYE = (1.00, 0.85, 0.30)


def k(c, f):
    return tuple(min(1.0, x * f) for x in c)


def build():
    m = Model("magmaback").glows(SEAM, HOT)
    m.bone("body", (0, 1.25, 0))
    m.bone("head", (0, 1.60, -0.75), "body")
    m.bone("arm_l", (-0.85, 1.60, -0.35), "body")
    m.bone("arm_r", (0.85, 1.60, -0.35), "body")
    m.bone("leg_l", (-0.45, 0.80, 0.45), "body")
    m.bone("leg_r", (0.45, 0.80, 0.45), "body")

    m.part("body")
    m.sphere(ROCK, 0.85, S(1.15, 0.85, 1.1) @ RX(0.3), segs=12, rings=8, noise=0.16, grad=0.2)
    m.sphere(ROCK_L, 0.5, T(0, 0.45, -0.2) @ S(1.5, 0.6, 1.0), segs=10, rings=6, noise=0.16)  # hunched shoulders
    m.box(BELLY, (0.45, 0.38, 0.1), T(0, -0.15, -0.76) @ RX(0.3), noise=0.12)
    for i in range(3):
        m.box(k(BELLY, 0.85), (0.4 - 0.05 * i, 0.02, 0.11), T(0, 0.05 - 0.2 * i, -0.78 + 0.06 * i) @ RX(0.3))
    for i in range(3):  # glowing seams across the back
        m.box(SEAM, (0.62 - 0.1 * i, 0.04, 0.05), T(0, 0.58 - 0.12 * i, 0.25 + 0.25 * i) @ RX(0.6), noise=0.1)
        m.box(HOT, (0.4 - 0.08 * i, 0.02, 0.055), T(0, 0.59 - 0.12 * i, 0.25 + 0.25 * i) @ RX(0.6), noise=0.05)
    for sd in (-1, 1):  # side cracks
        m.box(SEAM, (0.03, 0.25, 0.04), T(sd * 0.92, 0.0, 0.1) @ RZ(sd * 0.3) @ RX(0.2))
        m.sphere(k(ROCK, 0.85), 0.2, T(sd * 0.7, -0.35, 0.45) @ S(1, 0.8, 1), segs=8, rings=5, noise=0.18)
    m.part("body", stage=1, at=(0, 0.55, 0))
    for sd in (-1, 1):
        m.box(k(ROCK, 0.7), (0.4, 0.1, 0.36), T(sd * 0.52, 0.02, -0.15) @ RZ(sd * -0.35) @ RX(0.2), noise=0.15)
        m.box(SEAM, (0.38, 0.02, 0.02), T(sd * 0.52, 0.0, 0.2) @ RZ(sd * -0.35))
    m.part("body", stage=2, at=(0, 0.75, 0.1))
    for i in range(5):
        x = -0.5 + 0.25 * i
        m.cyl(k(ROCK, 0.6) if i % 2 == 0 else SEAM, 0.15, 0.0, 0.55 + 0.15 * (i == 2), T(x, -0.05 * abs(i - 2), 0.08 * (i % 2)) @ RZ(-0.2 * (i - 2)),
              segs=6, smooth=False, noise=0.1)
        m.sphere(HOT, 0.06, T(x, 0.02, 0.08 * (i % 2)), segs=5, rings=3, noise=0)

    m.part("head")
    m.box(k(ROCK, 1.15), (0.32, 0.26, 0.3), T(0, 0, -0.15), noise=0.14)
    m.sphere(k(ROCK, 1.1), 0.3, T(0, -0.05, -0.2) @ S(1.1, 0.85, 1), segs=10, rings=6, noise=0.14)
    m.box(k(ROCK, 0.8), (0.37, 0.09, 0.13), T(0, 0.17, -0.38) @ RX(-0.2), noise=0.12)  # heavy brow
    m.box(k(ROCK, 0.9), (0.26, 0.1, 0.16), T(0, -0.2, -0.36), noise=0.12)  # jaw
    m.box(SEAM, (0.2, 0.02, 0.02), T(0, -0.11, -0.52))  # glowing mouth line
    for sd in (-1, 1):
        x = sd * 0.15
        m.sphere(SEAM, 0.075, T(x, 0.05, -0.44) @ S(1.2, 0.8, 0.6), segs=8, rings=5, noise=0)
        m.sphere(HOT, 0.04, T(x, 0.05, -0.48), segs=6, rings=4, noise=0)
        m.box(k(ROCK, 0.7), (0.04, 0.04, 0.12), T(sd * 0.22, 0.25, -0.1) @ RZ(sd * 0.5))  # brow horns
        m.cyl(k(ROCK, 0.75), 0.06, 0.0, 0.2, T(sd * 0.28, 0.24, -0.08) @ RZ(-sd * 1.0), segs=5, smooth=False)

    for sd, name in ((-1, "arm_l"), (1, "arm_r")):
        m.part(name)
        m.sphere(ROCK_L, 0.36, S(1, 0.9, 1), segs=10, rings=6, noise=0.16)  # shoulder
        m.chain(ROCK, [(0, 0, 0), (sd * 0.08, -0.5, -0.05), (sd * 0.05, -0.95, -0.02)], [0.3, 0.26, 0.3], segs=9)
        m.box(SEAM, (0.25, 0.035, 0.25), T(sd * 0.07, -0.55, -0.05) @ RY(0.4))  # elbow seam
        m.sphere(k(ROCK, 0.85), 0.4, T(sd * 0.05, -1.12, -0.04) @ S(1, 0.85, 1.05), segs=10, rings=6, noise=0.18)  # fist
        for f in range(3):
            m.box(k(ROCK, 0.7), (0.08, 0.07, 0.1), T(sd * 0.05 + (f - 1) * 0.17, -1.15, -0.38), noise=0.1)
        m.box(SEAM, (0.25, 0.025, 0.05), T(sd * 0.05, -1.0, -0.36))

    for sd, name in ((-1, "leg_l"), (1, "leg_r")):
        m.part(name)
        m.sphere(ROCK, 0.3, segs=9, rings=6, noise=0.16)
        m.seg(ROCK, (0, 0, 0), (0, -0.62, 0.02), 0.25, 0.22, segs=9)
        m.box(k(ROCK, 0.8), (0.27, 0.08, 0.32), T(0, -0.72, -0.06), noise=0.14)
        for t in (-1, 0, 1):
            m.box(k(ROCK, 0.65), (0.06, 0.06, 0.06), T(t * 0.16, -0.73, -0.38))

    biped_anims(m, ("arm_l", "arm_r"), ("leg_l", "leg_r"), stride=24, arm_swing=34, bob=0.06)
    return m

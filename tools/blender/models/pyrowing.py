"""Pyrowing (original design): a lean ember falcon with a charcoal back, a glowing orange breast,
soot-black wingtips with an ember lining, a pale hooked beak and a forked tail with hot tips.
Stage 1 lights a three-plume crest that smoulders like a wick; stage 2 a long blazing tail."""
import math

from k64blend import Model, T, S, RX, RY, RZ, bird_anims

COAL = (0.28, 0.20, 0.20)
COAL_L = (0.38, 0.28, 0.26)
EMBER = (1.00, 0.50, 0.15)
GLOW = (1.00, 0.82, 0.35)
SOOT = (0.12, 0.10, 0.10)
BEAK = (0.95, 0.85, 0.55)


def k(c, f):
    return tuple(min(1.0, x * f) for x in c)


def build():
    m = Model("pyrowing").glows(GLOW)
    m.bone("body", (0, 0.62, 0))
    m.bone("head", (0, 0.90, -0.32), "body")
    m.bone("wing_l", (-0.2, 0.74, -0.02), "body")
    m.bone("wing_r", (0.2, 0.74, -0.02), "body")
    m.bone("tail", (0, 0.64, 0.36), "body")
    m.bone("leg_l", (-0.12, 0.37, 0), "body")
    m.bone("leg_r", (0.12, 0.37, 0), "body")

    m.part("body")
    m.sphere(COAL, 0.32, S(0.8, 0.8, 1.25), segs=14, rings=9)
    m.sphere(EMBER, 0.25, T(0, -0.06, -0.13) @ S(0.85, 0.88, 1.05), segs=12, rings=7, grad=0.25)  # glowing breast
    for i in range(3):  # breast bars
        m.box(k(EMBER, 0.75), (0.13 - 0.02 * i, 0.012, 0.02), T(0, -0.02 - 0.09 * i, -0.36 + 0.02 * i))
    for i in range(3):  # back feather rows
        m.sphere(COAL_L, 0.11, T((i - 1) * 0.12, 0.2, 0.05 + 0.04 * abs(i - 1)) @ S(1, 0.35, 1.5), segs=7, rings=4)
    m.part("tail", stage=2, at=(0, 0.0, 0.08))
    for sd in (-1, 0, 1):
        m.fin(EMBER if sd else GLOW, (sd * 0.04, 0, 0), (sd * 0.3 - 0.05, 0.06, 0.75), (sd * 0.3 + 0.05, 0.06, 0.75))
    for sd in (-1, 1):
        m.sphere(GLOW, 0.05, T(sd * 0.3, 0.06, 0.78) @ S(1, 0.6, 1.4), segs=6, rings=4, noise=0)

    m.part("head")
    m.sphere(COAL, 0.2, S(0.95, 1, 1.05), segs=12, rings=8)
    m.sphere(EMBER, 0.13, T(0, -0.07, -0.07) @ S(1, 0.9, 1), segs=8, rings=5)  # throat
    m.cyl(BEAK, 0.06, 0.0, 0.17, T(0, 0.0, -0.17) @ RX(-math.pi / 2 - 0.45), segs=7)  # hooked beak
    m.cyl(k(BEAK, 0.85), 0.065, 0.06, 0.04, T(0, 0.0, -0.16) @ RX(-math.pi / 2), segs=7)  # cere
    for sd in (-1, 1):
        x = sd * 0.1
        m.box(SOOT, (0.06, 0.03, 0.02), T(sd * 0.12, 0.0, -0.13) @ RZ(sd * 0.6))  # dark "tear" stripe
        m.sphere(GLOW, 0.045, T(x, 0.05, -0.14) @ S(1, 0.85, 0.7), segs=7, rings=5, noise=0)
        m.sphere(SOOT, 0.022, T(x * 1.05, 0.05, -0.17), segs=5, rings=3, noise=0)
        m.box(COAL_L, (0.06, 0.015, 0.03), T(x, 0.1, -0.13) @ RZ(-sd * 0.3))  # fierce brow
    m.part("head", stage=1, at=(0, 0.2, 0.02))
    for i in range(3):
        m.fin(GLOW if i == 1 else EMBER, (0, 0, 0.0), ((i - 1) * 0.08, 0.32 - 0.06 * abs(i - 1), 0.12), ((i - 1) * 0.04, 0.04, 0.2))
        m.sphere(GLOW, 0.035, T((i - 1) * 0.08, 0.32 - 0.06 * abs(i - 1), 0.12), segs=5, rings=3, noise=0)

    for sd, name in ((-1, "wing_l"), (1, "wing_r")):
        m.part(name)
        m.sphere(COAL, 0.1, T(sd * 0.06, 0, 0) @ S(1.3, 0.5, 1.4), segs=8, rings=5)
        m.fin(k(COAL, 1.2), (0, 0, -0.15), (sd * 0.75, 0.05, 0.0), (sd * 0.15, 0, 0.3))
        m.fin(EMBER, (sd * 0.1, -0.012, -0.05), (sd * 0.62, -0.005, 0.05), (sd * 0.2, -0.012, 0.22))  # ember lining
        for j in range(4):  # long swept primaries with sooty tips
            x0 = sd * (0.45 + 0.1 * j)
            m.fin(COAL if j % 2 else k(COAL, 1.2), (x0, 0.02, -0.06 + 0.05 * j), (x0 + sd * 0.45, 0.05, 0.12 + 0.08 * j),
                  (x0 + sd * 0.05, 0.02, 0.12 + 0.05 * j))
            m.fin(SOOT, (x0 + sd * 0.3, 0.04, 0.06 + 0.07 * j), (x0 + sd * 0.45, 0.051, 0.12 + 0.08 * j),
                  (x0 + sd * 0.25, 0.04, 0.14 + 0.07 * j))

    m.part("tail")
    for sd in (-1, 1):  # forked tail
        m.fin(COAL, (0, 0, 0), (sd * 0.22, 0.04, 0.45), (0.0, 0.03, 0.3))
        m.fin(k(COAL, 1.2), (sd * 0.02, 0.005, 0.05), (sd * 0.16, 0.045, 0.42), (sd * 0.04, 0.035, 0.35))
        m.sphere(GLOW, 0.05, T(sd * 0.22, 0.04, 0.47) @ S(1, 0.7, 1.2), segs=6, rings=4, noise=0)

    for sd, name in ((-1, "leg_l"), (1, "leg_r")):
        m.part(name)
        m.sphere(COAL, 0.08, T(0, 0.03, 0), segs=6, rings=4)
        m.seg(BEAK, (0, 0, 0), (0, -0.3, -0.02), 0.035, 0.03, segs=6)
        for t in (-1, 0, 1):  # talons
            m.seg(k(BEAK, 0.9), (0, -0.3, -0.02), (t * 0.06, -0.33, -0.11), 0.022, 0.012, segs=4)
            m.cyl(SOOT, 0.012, 0.0, 0.04, T(t * 0.06, -0.33, -0.11) @ RX(-math.pi / 2 - 0.6), segs=4)
        m.seg(k(BEAK, 0.9), (0, -0.3, -0.02), (0, -0.33, 0.07), 0.02, 0.01, segs=4)

    bird_anims(m, ("wing_l", "wing_r"), legs=("leg_l", "leg_r"), tail="tail")
    return m

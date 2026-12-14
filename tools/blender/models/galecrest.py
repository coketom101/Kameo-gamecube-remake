"""Galecrest (original design): a round wind bird with snow-white down, a sky-blue mantle and
layered blue wings, an orange beak and dark bright eyes. Stage 1 raises a swept crest of
pale-blue plumes; stage 2 grows two long streamer tail feathers."""
import math

from k64blend import Model, T, S, RX, RY, RZ, bird_anims

DOWN = (0.90, 0.95, 1.00)
BLUE = (0.45, 0.70, 0.95)
BLUE_D = (0.30, 0.50, 0.82)
PALE = (0.62, 0.90, 1.00)
BEAK = (1.00, 0.72, 0.28)
EYE = (0.08, 0.08, 0.18)


def k(c, f):
    return tuple(min(1.0, x * f) for x in c)


def build():
    m = Model("galecrest")
    m.bone("body", (0, 0.80, 0))
    m.bone("head", (0, 1.15, -0.40), "body")
    m.bone("wing_l", (-0.25, 0.95, 0), "body")
    m.bone("wing_r", (0.25, 0.95, 0), "body")
    m.bone("tail", (0, 0.85, 0.45), "body")
    m.bone("leg_l", (-0.15, 0.50, 0), "body")
    m.bone("leg_r", (0.15, 0.50, 0), "body")

    m.part("body")
    m.sphere(DOWN, 0.42, S(0.88, 0.82, 1.12), segs=14, rings=9)
    m.sphere(BLUE, 0.33, T(0, 0.12, 0.08) @ S(0.95, 0.72, 1.2), segs=12, rings=7)  # mantle
    m.sphere(k(DOWN, 1.05), 0.26, T(0, -0.08, -0.26) @ S(1, 0.9, 0.7), segs=10, rings=6, noise=0.1)  # chest fluff
    for i in range(3):  # scalloped feather rows on the mantle
        m.sphere(BLUE_D, 0.12, T((i - 1) * 0.16, 0.3, 0.15 + 0.05 * abs(i - 1)) @ S(1, 0.35, 1.3), segs=8, rings=4)

    m.part("head")
    m.sphere(DOWN, 0.25, segs=12, rings=8)
    m.sphere(BLUE, 0.2, T(0, 0.08, 0.06) @ S(1.05, 0.7, 1), segs=10, rings=6)  # blue cap
    m.cyl(BEAK, 0.075, 0.0, 0.22, T(0, 0.0, -0.2) @ RX(-math.pi / 2 + 0.15), segs=8)
    m.cyl(k(BEAK, 0.85), 0.05, 0.0, 0.14, T(0, -0.04, -0.19) @ RX(-math.pi / 2 - 0.25), segs=6)
    for sd in (-1, 1):
        x = sd * 0.13
        m.sphere((1, 1, 1), 0.06, T(x, 0.05, -0.16) @ S(0.7, 1, 0.6), segs=8, rings=5, noise=0)
        m.sphere(EYE, 0.045, T(x * 1.05, 0.05, -0.19) @ S(0.7, 1, 0.6), segs=6, rings=4, noise=0)
        m.sphere((1, 1, 1), 0.014, T(x * 1.05 + 0.01, 0.07, -0.215), segs=4, rings=3, noise=0)
        m.sphere(PALE, 0.07, T(sd * 0.17, -0.06, -0.08) @ S(0.5, 0.8, 1), segs=6, rings=4)  # cheek swirl
    m.part("head", stage=1, at=(0, 0.2, 0))
    m.fin(PALE, (0, 0, -0.05), (0, 0.38, 0.22), (0, 0.04, 0.26))
    m.fin(k(PALE, 0.9), (-0.04, 0, 0), (-0.12, 0.28, 0.3), (-0.02, 0.02, 0.28))
    m.fin(k(PALE, 0.9), (0.04, 0, 0), (0.12, 0.28, 0.3), (0.02, 0.02, 0.28))

    for sd, name in ((-1, "wing_l"), (1, "wing_r")):
        m.part(name)
        m.sphere(BLUE, 0.12, T(sd * 0.08, 0, 0) @ S(1.3, 0.5, 1.3), segs=8, rings=5)
        m.fin(BLUE, (0, 0, -0.2), (sd * 0.62, 0.06, -0.05), (sd * 0.1, 0, 0.3))  # coverts
        m.fin(BLUE_D, (sd * 0.1, -0.01, -0.12), (sd * 0.95, 0.08, 0.1), (sd * 0.2, -0.01, 0.32))  # inner flight feathers
        for j in range(4):  # fingered primaries
            x0 = sd * (0.5 + 0.1 * j)
            m.fin(k(BLUE_D, 0.9 + 0.05 * j), (x0, 0.02, -0.04 + 0.05 * j), (x0 + sd * 0.4, 0.07, 0.05 + 0.1 * j),
                  (x0 + sd * 0.05, 0.02, 0.12 + 0.06 * j))
        m.fin(DOWN, (sd * 0.05, -0.02, -0.15), (sd * 0.5, 0.02, -0.02), (sd * 0.12, -0.02, 0.12))  # pale underside

    m.part("tail")
    for j in range(5):  # fanned tail
        a = (j - 2) * 0.22
        m.fin(BLUE_D if j % 2 else BLUE, (0, 0, 0), (math.sin(a) * 0.2 - 0.07, 0.06, 0.5), (math.sin(a) * 0.2 + 0.07, 0.06, 0.5))
    m.part("tail", stage=2, at=(0, 0.04, 0.1))
    for sd in (-1, 1):
        m.fin(PALE, (sd * 0.03, 0, 0), (sd * 0.2, 0.15, 0.95), (sd * 0.08, 0.1, 0.95))
        m.sphere(PALE, 0.05, T(sd * 0.15, 0.13, 0.98) @ S(1, 0.5, 1.6), segs=6, rings=4)

    for sd, name in ((-1, "leg_l"), (1, "leg_r")):
        m.part(name)
        m.sphere(DOWN, 0.09, T(0, 0.04, 0), segs=6, rings=4)
        m.seg(BEAK, (0, 0, 0), (0, -0.44, -0.02), 0.035, 0.03, segs=6)
        for t in (-1, 0, 1):
            m.seg(k(BEAK, 0.9), (0, -0.44, -0.02), (t * 0.07, -0.47, -0.12), 0.022, 0.01, segs=4)
        m.seg(k(BEAK, 0.9), (0, -0.44, -0.02), (0, -0.47, 0.07), 0.02, 0.01, segs=4)

    bird_anims(m, ("wing_l", "wing_r"), legs=("leg_l", "leg_r"), tail="tail")
    return m

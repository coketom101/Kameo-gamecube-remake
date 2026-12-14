"""Burrowfang (original design): a stocky, low-slung digger with dusty ochre fur and a darker
saddle, a slate shovel plate over its snout, two jutting lower fangs, small bright eyes and
huge amber digging claws on its forelegs. Stage 1 bristles a ridge of stiff dark quills;
stage 2 adds stone back plates."""
import math

from k64blend import Model, T, S, RX, RY, RZ, quad_anims, loop, sinf

FUR = (0.72, 0.56, 0.34)
FUR_L = (0.85, 0.72, 0.50)
DARK = (0.45, 0.34, 0.22)
SLATE = (0.42, 0.44, 0.48)
CLAW = (0.95, 0.70, 0.30)
FANG = (0.95, 0.92, 0.85)
EYE = (0.95, 0.85, 0.30)
NOSE = (0.15, 0.12, 0.12)

LEGS = ("leg_fl", "leg_fr", "leg_bl", "leg_br")


def k(c, f):
    return tuple(min(1.0, x * f) for x in c)


def build():
    m = Model("burrowfang").glows(EYE)
    m.bone("body", (0, 0.50, 0))
    m.bone("head", (0, 0.55, -0.72), "body")
    for name, x, z in (("leg_fl", -0.42, -0.42), ("leg_fr", 0.42, -0.42), ("leg_bl", -0.38, 0.42), ("leg_br", 0.38, 0.42)):
        m.bone(name, (x, 0.35, z), "body")
    m.bone("tail", (0, 0.5, 0.68), "body")

    m.part("body")
    m.sphere(FUR, 0.55, S(1.0, 0.7, 1.3), segs=14, rings=9, noise=0.12)
    m.sphere(DARK, 0.42, T(0, 0.17, 0.1) @ S(0.92, 0.5, 1.2), segs=12, rings=6, noise=0.12)  # darker saddle
    m.sphere(FUR_L, 0.4, T(0, -0.14, -0.1) @ S(1.05, 0.45, 1.25), segs=10, rings=5)  # pale belly
    m.sphere(FUR, 0.32, T(0, 0.08, -0.48) @ S(1.25, 0.9, 0.8), segs=10, rings=6, noise=0.12)  # big shoulders
    for i in range(5):  # dust-matted fur clumps
        a = i * 1.3
        m.sphere(k(FUR, 0.9), 0.08, T(math.sin(a) * 0.45, 0.05 + 0.05 * (i % 2), -0.3 + 0.18 * i) @ S(0.8, 0.5, 1), segs=6, rings=4)
    m.part("body", stage=1, at=(0, 0.36, -0.1))
    for i in range(5):
        z = -0.32 + 0.16 * i
        m.cyl(DARK if i % 2 else k(DARK, 0.75), 0.06, 0.0, 0.22 + 0.04 * (i % 2), T(0, 0, z) @ RX(0.35), segs=5, smooth=False)
    m.part("body", stage=2, at=(0, 0.4, 0.25))
    for i in range(3):
        m.box(SLATE, (0.17 - 0.02 * i, 0.05, 0.1), T(0, 0.02 - 0.03 * i, -0.15 + 0.17 * i) @ RX(0.25), noise=0.12)
        m.box(k(SLATE, 0.8), (0.17 - 0.02 * i, 0.012, 0.02), T(0, 0.075 - 0.03 * i, -0.06 + 0.17 * i) @ RX(0.25))

    m.part("head")
    m.sphere(FUR, 0.3, S(1.1, 0.8, 1.1), segs=12, rings=8, noise=0.1)
    m.sphere(FUR_L, 0.2, T(0, -0.1, -0.15) @ S(1.1, 0.6, 1.1), segs=10, rings=5)  # pale jowls
    m.box(SLATE, (0.24, 0.045, 0.26), T(0, 0.17, -0.12) @ RX(0.25), noise=0.12)  # shovel plate
    m.box(k(SLATE, 0.9), (0.21, 0.035, 0.07), T(0, 0.09, -0.38) @ RX(-0.4))  # plate lip
    for j in range(3):
        m.box(k(SLATE, 0.75), (0.015, 0.012, 0.22), T((j - 1) * 0.1, 0.215, -0.12) @ RX(0.25))  # plate grooves
    m.sphere(NOSE, 0.06, T(0, -0.02, -0.37) @ S(1.3, 0.9, 0.8), segs=8, rings=5)
    for sd in (-1, 1):
        x = sd * 0.15
        m.sphere(EYE, 0.045, T(x, 0.08, -0.22), segs=7, rings=5, noise=0)
        m.sphere(NOSE, 0.022, T(x * 1.03, 0.08, -0.26), segs=5, rings=3, noise=0)
        m.cyl(FANG, 0.045, 0.0, 0.2, T(sd * 0.09, -0.14, -0.3) @ RX(-0.25), segs=6)  # jutting lower fangs
        m.sphere(DARK, 0.08, T(sd * 0.25, 0.15, 0.06) @ S(0.7, 1, 0.4), segs=6, rings=4)  # small ears
    m.box(NOSE, (0.1, 0.012, 0.02), T(0, -0.13, -0.32))  # mouth

    for i, name in enumerate(LEGS):
        front = i < 2
        sd = 1 if i % 2 else -1
        m.part(name)
        if front:  # thick digging arms with three big amber claws
            m.sphere(FUR, 0.18, S(1, 1.1, 1.1), segs=8, rings=5, noise=0.12)
            m.seg(DARK, (0, 0, 0), (sd * 0.02, -0.28, -0.03), 0.16, 0.14, segs=8)
            m.sphere(DARK, 0.15, T(sd * 0.02, -0.3, -0.06) @ S(1.1, 0.6, 1.2), segs=8, rings=5)
            for c in (-1, 0, 1):
                m.cyl(CLAW, 0.05, 0.0, 0.26, T(sd * 0.02 + c * 0.075, -0.3, -0.12) @ RX(-math.pi / 2 - 0.25), segs=6)
        else:
            m.sphere(FUR, 0.17, S(1, 1, 1.15), segs=8, rings=5, noise=0.12)
            m.seg(DARK, (0, 0, 0), (0, -0.3, 0.0), 0.13, 0.12, segs=7)
            m.box(k(DARK, 0.9), (0.12, 0.04, 0.15), T(0, -0.32, -0.04))
            for c in (-1, 0, 1):
                m.cyl(k(CLAW, 0.8), 0.025, 0.0, 0.08, T(c * 0.06, -0.33, -0.18) @ RX(-math.pi / 2 - 0.3), segs=4)

    m.part("tail")
    m.cyl(DARK, 0.12, 0.03, 0.35, RX(math.pi / 2 + 0.3), segs=7)

    def dig(m):  # a frantic scrabble with the front claws (used for Burrow)
        n = 8
        m.action("special", 16, {
            "leg_fl": loop(16, n * 2, lambda a: (-60 + sinf(a * 2) * 40, 0, 0)),
            "leg_fr": loop(16, n * 2, lambda a: (-60 - sinf(a * 2) * 40, 0, 0)),
            "head": [(0, (0, 0, 0)), (4, (-25, 0, 0)), (16, (-25, 0, 0))],
            "body": [(0, (0, 0, 0)), (4, (-15, 0, 0)), (16, (-15, 0, 0))],
            "tail": loop(16, n, lambda a: (20, sinf(a * 2) * 25, 0)),
        }, root=[(0, (0, 0, 0)), (16, (0, -0.1, 0))])

    quad_anims(m, LEGS, tail="tail", stride=24, bob=0.035, extra=dig)
    return m

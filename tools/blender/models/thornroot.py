"""Thornroot (original design): a walking sapling. A tapered bark trunk with a carved knot face and
glowing amber eyes, root feet, crooked branch arms tipped with leaf clusters and a leafy crown.
Stage 1 opens a ring of pink blossoms on the crown; stage 2 grows a taller second canopy and
hanging vines."""
import math

from k64blend import Model, T, S, RX, RY, RZ, biped_anims

BARK = (0.50, 0.35, 0.22)
BARK_D = (0.32, 0.21, 0.13)
LEAF = (0.35, 0.72, 0.25)
LEAF_D = (0.22, 0.50, 0.18)
MOSS = (0.42, 0.62, 0.28)
GLOW = (1.0, 0.80, 0.30)
PETAL = (1.0, 0.58, 0.72)
POLLEN = (1.0, 0.92, 0.40)


def k(c, f):
    return tuple(min(1.0, x * f) for x in c)


def build():
    m = Model("thornroot", detail=0.88).glows(GLOW)
    m.bone("body", (0, 0.55, 0))
    m.bone("head", (0, 1.50, 0), "body")  # the crown sways like a head
    m.bone("leg_l", (-0.2, 0.60, 0), "body")
    m.bone("leg_r", (0.2, 0.60, 0), "body")
    m.bone("arm_l", (-0.36, 1.22, 0), "body")
    m.bone("arm_r", (0.36, 1.22, 0), "body")

    # trunk: tapered, ridged bark with a knot face
    m.part("body")
    m.cyl(BARK, 0.38, 0.28, 1.0, segs=12, noise=0.14)
    m.cyl(k(BARK, 0.9), 0.42, 0.38, 0.12, segs=12, noise=0.14)  # flared base
    for i in range(8):
        a = i * math.pi / 4 + 0.2
        r = 0.36
        m.box(k(BARK, 0.8), (0.025, 0.42, 0.03), T(math.sin(a) * r, 0.5, math.cos(a) * r) @ RY(a) @ RX(-0.05), noise=0.12)
    m.sphere(MOSS, 0.3, T(0, 0.98, 0) @ S(1.1, 0.35, 1.1), segs=12, rings=5, noise=0.18)  # mossy collar
    for sd in (-1, 1):
        x = sd * 0.12
        m.sphere(BARK_D, 0.085, T(x, 0.74, -0.27) @ S(1, 0.8, 0.5), segs=8, rings=5)  # carved sockets
        m.sphere(GLOW, 0.06, T(x, 0.74, -0.3) @ S(1, 0.85, 0.5), segs=8, rings=5, noise=0)
        m.sphere((1, 1, 0.85), 0.018, T(x + 0.02, 0.76, -0.33), segs=4, rings=3, noise=0)
        m.box(BARK_D, (0.07, 0.018, 0.02), T(x, 0.84, -0.29) @ RZ(sd * 0.3))  # brows
    m.box(BARK_D, (0.09, 0.02, 0.02), T(0, 0.58, -0.31) @ RZ(0.15))  # mouth crack
    m.sphere(k(BARK, 1.1), 0.06, T(0.2, 0.35, -0.27) @ S(1, 1.3, 0.6), segs=6, rings=4)  # knot
    m.sphere(MOSS, 0.08, T(-0.24, 0.2, -0.24) @ S(1, 0.6, 0.8), segs=6, rings=4, noise=0.2)

    # crown: a bushy canopy of leaf clumps
    m.part("head")
    m.sphere(LEAF, 0.42, T(0, 0.22, 0) @ S(1.15, 0.8, 1.1), segs=12, rings=7, noise=0.18)
    for i in range(7):
        a = i * 2 * math.pi / 7
        m.sphere(LEAF_D if i % 2 else k(LEAF, 1.08), 0.24, T(math.sin(a) * 0.4, 0.1 + 0.08 * (i % 3), math.cos(a) * 0.36) @ S(1, 0.8, 1),
                 segs=9, rings=6, noise=0.2)
        m.fin(k(LEAF, 1.15), (math.sin(a) * 0.45, 0.12, math.cos(a) * 0.4), (math.sin(a) * 0.74, -0.04, math.cos(a) * 0.66),
              (math.sin(a + 0.4) * 0.52, 0.02, math.cos(a + 0.4) * 0.46))
    m.sphere(k(LEAF, 1.15), 0.26, T(0.05, 0.5, 0.02), segs=10, rings=6, noise=0.18)
    m.seg(BARK_D, (0, 0.55, 0), (0.06, 0.78, 0.02), 0.04, 0.015, segs=5)  # sprig on top
    m.fin(k(LEAF, 1.2), (0.06, 0.74, 0.02), (0.24, 0.86, 0.0), (0.12, 0.92, 0.04))
    m.part("head", stage=1, at=(0, 0.62, 0))
    for i in range(5):
        a = i * 2 * math.pi / 5
        m.fin(PETAL, (0, 0, 0), (math.cos(a) * 0.32, 0.12, math.sin(a) * 0.32), (math.cos(a + 0.6) * 0.28, 0.08, math.sin(a + 0.6) * 0.28))
        m.fin(k(PETAL, 1.1), (0, 0.01, 0), (math.cos(a + 0.3) * 0.22, 0.2, math.sin(a + 0.3) * 0.22),
              (math.cos(a + 0.9) * 0.2, 0.16, math.sin(a + 0.9) * 0.2))
    m.sphere(POLLEN, 0.08, T(0, 0.06, 0), segs=8, rings=5, noise=0.1)
    for i in range(4):  # small blooms dotted round the canopy
        a = i * 1.7 + 0.5
        m.sphere(PETAL, 0.07, T(math.sin(a) * 0.5, -0.4, math.cos(a) * 0.45), segs=6, rings=4)
        m.sphere(POLLEN, 0.03, T(math.sin(a) * 0.56, -0.4, math.cos(a) * 0.5), segs=4, rings=3, noise=0)
    m.part("head", stage=2, at=(0, 0.35, 0.05))
    for i in range(6):  # a taller, wider second canopy behind and above
        a = i * 2 * math.pi / 6 + 0.25
        m.sphere(LEAF_D if i % 2 else k(LEAF, 0.9), 0.3, T(math.sin(a) * 0.55, 0.15 + 0.1 * (i % 2), math.cos(a) * 0.45 + 0.1),
                 segs=9, rings=6, noise=0.2)
    m.sphere(k(LEAF, 0.95), 0.4, T(0, 0.45, 0.1) @ S(1.1, 0.9, 1), segs=10, rings=6, noise=0.2)
    for i in range(4):  # hanging vines at the sides and back, clear of the face
        a = (i - 1.5) * 0.7 + math.pi
        x, z = math.sin(a) * 0.62, math.cos(a) * 0.5 + 0.05
        m.chain(LEAF_D, [(x, -0.1, z), (x * 1.05, -0.4, z * 1.05), (x, -0.7, z)], [0.03, 0.025, 0.02], segs=5)
        m.sphere(k(LEAF, 1.2), 0.05, T(x, -0.72, z), segs=5, rings=3)

    # root legs with toes
    for sd, name in ((-1, "leg_l"), (1, "leg_r")):
        m.part(name)
        m.chain(k(BARK, 0.85), [(0, 0, 0), (sd * 0.03, -0.3, 0.02), (sd * 0.02, -0.52, 0)], [0.13, 0.11, 0.1], segs=8)
        for t in (-1, 0, 1):
            m.seg(BARK_D, (sd * 0.02, -0.52, 0), (sd * 0.02 + t * 0.12, -0.6, -0.17 + abs(t) * 0.05), 0.06, 0.02, segs=5)
        m.seg(BARK_D, (sd * 0.02, -0.52, 0), (sd * 0.04, -0.6, 0.16), 0.05, 0.02, segs=5)

    # crooked branch arms with twig fingers and leaves
    for sd, name in ((-1, "arm_l"), (1, "arm_r")):
        m.part(name)
        pts = [(0, 0, 0), (sd * 0.22, -0.16, -0.02), (sd * 0.36, -0.38, -0.06), (sd * 0.42, -0.58, -0.04)]
        m.chain(BARK, pts, [0.09, 0.075, 0.06, 0.045], segs=7)
        tip = pts[-1]
        for f in (-1, 0, 1):
            m.seg(BARK_D, tip, (tip[0] + sd * 0.06 + f * 0.05, tip[1] - 0.14, tip[2] - 0.05 * f), 0.03, 0.008, segs=4)
        m.sphere(LEAF, 0.13, T(tip[0] + sd * 0.02, tip[1] + 0.06, tip[2] + 0.04) @ S(1, 0.8, 1), segs=8, rings=5, noise=0.2)
        m.fin(k(LEAF, 1.1), (pts[1][0], pts[1][1], 0), (pts[1][0] + sd * 0.12, pts[1][1] + 0.18, -0.04),
              (pts[1][0] + sd * 0.02, pts[1][1] + 0.12, 0.08))
        m.seg(BARK_D, pts[1], (pts[1][0] + sd * 0.08, pts[1][1] + 0.14, 0.02), 0.025, 0.005, segs=4)  # thorn

    biped_anims(m, ("arm_l", "arm_r"), ("leg_l", "leg_r"), stride=26, arm_swing=22, bob=0.04)
    # Thornroot's attack is a whipping vine lash with the right arm
    m.action("attack", 12, {
        "arm_r": [(0, (0, 0, 8)), (3, (0, -40, 70)), (6, (-30, 50, 30)), (12, (0, 0, 8))],
        "body": [(0, (0, 0, 0)), (3, (0, 25, 0)), (6, (0, -30, 0)), (12, (0, 0, 0))],
        "head": [(0, (0, 0, 0)), (6, (0, -10, 6)), (12, (0, 0, 0))],
    })
    return m

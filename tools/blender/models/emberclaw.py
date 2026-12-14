"""Emberclaw (original design): a lean ember lynx with ember-orange fur, a pale chest,
soot-tipped ears, glowing eyes and a flame-tipped tail. Its smouldering mane grows at
stage 1, and flame wings sprout at stage 2."""
from k64blend import Model, T, S, RX, RY, RZ, quad_anims

FUR = (0.92, 0.35, 0.12)
DARK = (0.45, 0.12, 0.08)
BRIGHT = (1.0, 0.82, 0.30)
SOOT = (0.18, 0.08, 0.06)
GLOW = (1.0, 0.95, 0.35)
FLAME = (1.0, 0.55, 0.15)


def k(c, f):
    return tuple(min(1.0, x * f) for x in c)


def build():
    m = Model("emberclaw").glows(GLOW, FLAME)
    m.bone("body", (0, 0.7, 0))
    m.bone("head", (0, 0.9, -0.6), "body")
    for name, x, z in (("leg_fl", -0.25, -0.4), ("leg_fr", 0.25, -0.4), ("leg_bl", -0.25, 0.4), ("leg_br", 0.25, 0.4)):
        m.bone(name, (x, 0.6, z), "body")
    m.bone("tail", (0, 0.8, 0.55), "body")

    m.part("body")
    m.sphere(FUR, 0.34, T(0, 0, -0.05) @ S(0.95, 0.85, 1.9), segs=14, rings=9, noise=0.1)
    m.sphere(BRIGHT, 0.27, T(0, -0.12, -0.2) @ S(0.85, 0.6, 1.5), segs=12, rings=6, noise=0.08)
    m.sphere(k(FUR, 0.95), 0.3, T(0, 0.04, 0.38) @ S(1, 0.9, 0.9), segs=12, rings=7, noise=0.1)
    for i in range(3):
        m.box(DARK, (0.31, 0.03, 0.03), T(0, 0.12, -0.25 + i * 0.22) @ RX(0.3))
    m.part("body", stage=1, at=(0, 0.22, -0.3))
    for i in range(5):
        m.cyl(FLAME if i % 2 else BRIGHT, 0.08, 0.0, 0.28 + 0.04 * (i % 2), T(0, 0, i * 0.14) @ RX(0.5), segs=6, noise=0.1)
    m.part("body", stage=2, at=(0, 0.25, 0.1))
    for sx in (-1, 1):
        m.fin(FLAME, (0, 0, 0), (sx * 0.7, 0.25, 0.3), (0, 0.05, 0.5))
        m.fin(GLOW, (0, 0.02, 0.05), (sx * 0.5, 0.32, 0.25), (0, 0.06, 0.4))

    m.part("head")
    m.sphere(FUR, 0.25, S(1, 0.9, 1.05), segs=12, rings=8, noise=0.1)
    m.sphere(BRIGHT, 0.14, T(0, -0.08, -0.22) @ S(1, 0.75, 1.1), segs=10, rings=6)
    m.sphere(SOOT, 0.04, T(0, -0.02, -0.36), segs=6, rings=4, noise=0)
    for sd in (-1, 1):
        x = sd * 0.11
        m.cyl(FUR, 0.09, 0.0, 0.28, T(sd * 0.14, 0.15, 0.02) @ RZ(-sd * 0.3), segs=6)
        m.cyl(SOOT, 0.035, 0.0, 0.1, T(sd * 0.21, 0.39, 0.02) @ RZ(-sd * 0.3), segs=5)
        m.sphere(GLOW, 0.055, T(x, 0.06, -0.2) @ S(1.1, 0.8, 0.6), segs=8, rings=6, noise=0)
        m.sphere(SOOT, 0.025, T(x, 0.06, -0.235) @ S(0.5, 1.2, 0.5), segs=5, rings=4, noise=0)
        m.sphere((1, 1, 1), 0.012, T(x + 0.015, 0.08, -0.24), segs=4, rings=3, noise=0)
        m.cyl(BRIGHT, 0.07, 0.0, 0.16, T(sd * 0.2, -0.06, -0.04) @ RZ(sd * 1.9), segs=5)

    for name in ("leg_fl", "leg_fr", "leg_bl", "leg_br"):
        m.part(name)
        m.sphere(FUR, 0.12, S(1, 1.2, 1.1), segs=8, rings=6, noise=0.1)
        m.cyl(k(FUR, 0.85), 0.065, 0.075, 0.45, T(0, -0.45, 0), segs=8)
        m.sphere(DARK, 0.09, T(0, -0.5, -0.04) @ S(1, 0.6, 1.35), segs=8, rings=5)
        for t in (-1, 0, 1):
            m.sphere(SOOT, 0.025, T(t * 0.045, -0.5, -0.15), segs=4, rings=3, noise=0)

    m.part("tail")
    m.cyl(FUR, 0.09, 0.05, 0.75, RX(1.3), segs=8, noise=0.1)
    m.sphere(GLOW, 0.1, T(0, 0.2, 0.72) @ S(1, 1, 1.6), segs=8, rings=5, noise=0.05)
    m.cyl(FLAME, 0.07, 0.0, 0.25, T(0, 0.24, 0.78) @ RX(0.6), segs=6)

    quad_anims(m, ("leg_fl", "leg_fr", "leg_bl", "leg_br"), tail="tail", stride=30, bob=0.05)
    return m

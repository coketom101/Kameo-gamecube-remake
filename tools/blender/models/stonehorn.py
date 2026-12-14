"""Stonehorn (original design): a stocky rock-hided grazer with one ivory horn and amber eyes.
Stage 1 grows mossy plates on its back, stage 2 a ridge of blue crystal."""
from k64blend import Model, T, S, RX, RY, RZ, quad_anims

HIDE = (0.55, 0.50, 0.45)
BELLY = (0.75, 0.68, 0.55)
HORN = (0.95, 0.90, 0.75)
MOSS = (0.35, 0.60, 0.25)
EYE = (0.95, 0.75, 0.20)
DARK = (0.12, 0.10, 0.10)


def k(c, f):
    return tuple(min(1.0, x * f) for x in c)


def build():
    m = Model("stonehorn")
    m.bone("body", (0, 0.95, 0))
    m.bone("head", (0, 1.10, -0.85), "body")
    for name, x, z in (("leg_fl", -0.45, -0.55), ("leg_fr", 0.45, -0.55), ("leg_bl", -0.45, 0.55), ("leg_br", 0.45, 0.55)):
        m.bone(name, (x, 0.75, z), "body")
    m.bone("tail", (0, 1.05, 0.85), "body")

    m.part("body")
    m.sphere(HIDE, 0.62, S(1.0, 0.78, 1.45), segs=14, rings=9, noise=0.1)
    m.sphere(BELLY, 0.5, T(0, -0.2, 0) @ S(0.95, 0.55, 1.35), segs=12, rings=6)
    for i in range(4):
        m.sphere(k(HIDE, 0.92 - i * 0.05), 0.36, T(0, 0.33, -0.55 + i * 0.38) @ S(1.3, 0.45, 0.75), segs=10, rings=5, noise=0.12)
    m.part("body", stage=1, at=(0, 0.45, 0))
    for i in range(3):
        m.box(MOSS, (0.32, 0.12, 0.2), T(0, 0, -0.5 + i * 0.5) @ RX(0.2), noise=0.15)
        m.sphere(k(MOSS, 1.2), 0.12, T(0.18, 0.08, -0.45 + i * 0.5), segs=6, rings=4, noise=0.15)
    m.part("body", stage=2, at=(0, 0.55, 0))
    for i in range(3):
        m.cyl((0.6, 0.75, 1.0), 0.16, 0.0, 0.55, T(0, 0, -0.5 + i * 0.5), segs=6, smooth=False, noise=0.03)

    m.part("head")
    m.sphere(HIDE, 0.36, T(0, 0, -0.18) @ S(1, 0.9, 1.15), segs=12, rings=8, noise=0.1)
    m.sphere(k(BELLY, 0.95), 0.22, T(0, -0.1, -0.48) @ S(1.1, 0.85, 0.9), segs=10, rings=6)
    m.sphere(k(HIDE, 0.85), 0.3, T(0, 0.17, -0.25) @ S(1.15, 0.35, 0.7), segs=10, rings=5, noise=0.1)
    m.cyl(HORN, 0.16, 0.0, 0.65, T(0, 0.1, -0.55) @ RX(-1.2), segs=12, noise=0.04)
    m.cyl(k(HORN, 0.8), 0.17, 0.16, 0.06, T(0, 0.08, -0.53) @ RX(-1.2), segs=12)
    for sd in (-1, 1):
        x = sd * 0.24
        m.sphere(EYE, 0.07, T(x, 0.1, -0.42), segs=8, rings=6, noise=0.02)
        m.sphere(DARK, 0.035, T(x * 1.02, 0.1, -0.48), segs=6, rings=4, noise=0)
        m.sphere((1, 1, 1), 0.015, T(x + 0.02, 0.13, -0.49), segs=4, rings=3, noise=0)
        m.sphere(DARK, 0.035, T(sd * 0.08, -0.08, -0.68) @ S(1, 0.6, 0.5), segs=5, rings=4, noise=0)
        m.sphere(k(HIDE, 0.9), 0.09, T(sd * 0.3, 0.2, -0.05) @ S(0.6, 1, 0.5), segs=6, rings=4)

    for name in ("leg_fl", "leg_fr", "leg_bl", "leg_br"):
        m.part(name)
        m.cyl(k(HIDE, 0.85), 0.15, 0.17, 0.55, T(0, -0.5, 0), segs=10, noise=0.1)
        m.sphere(k(HIDE, 0.85), 0.2, S(1, 0.9, 1), segs=10, rings=6, noise=0.1)
        m.sphere(k(HORN, 0.7), 0.17, T(0, -0.62, -0.03) @ S(1.1, 0.5, 1.2), segs=10, rings=5)
        for t in (-1, 1):
            m.box(DARK, (0.015, 0.05, 0.02), T(t * 0.05, -0.62, -0.2))

    m.part("tail")
    m.cyl(HIDE, 0.1, 0.03, 0.6, RX(1.9), segs=8)
    m.sphere(k(HIDE, 0.8), 0.07, T(0, -0.2, 0.57), segs=6, rings=4)

    quad_anims(m, ("leg_fl", "leg_fr", "leg_bl", "leg_br"), tail="tail", stride=24, bob=0.04)
    # Stonehorn's charge: head down, fast gallop
    from k64blend import loop, sinf
    m.action("charge", 10, {
        "head": [(0, (-25, 0, 0)), (10, (-25, 0, 0))],
        "body": [(0, (-6, 0, 0)), (10, (-6, 0, 0))],
        "leg_fl": loop(10, 8, lambda a: (-sinf(a) * 45, 0, 0)), "leg_br": loop(10, 8, lambda a: (-sinf(a) * 45, 0, 0)),
        "leg_fr": loop(10, 8, lambda a: (sinf(a) * 45, 0, 0)), "leg_bl": loop(10, 8, lambda a: (sinf(a) * 45, 0, 0)),
    }, root=loop(10, 8, lambda a: (0, abs(sinf(a)) * 0.08, 0)))
    return m

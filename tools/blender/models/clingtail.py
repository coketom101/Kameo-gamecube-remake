"""Clingtail (original design): a low, flat-bodied cave gecko with mottled moss-green hide, a
cream belly, big amber eyes, sticky amber toe pads and a tail that curls up at the tip.
Stage 1 grows a ridge of leafy frills down the back; stage 2 opens a gold neck frill."""
import math

from k64blend import Model, T, S, RX, RY, RZ, quad_anims, loop, sinf

HIDE = (0.42, 0.58, 0.36)
HIDE_D = (0.28, 0.40, 0.25)
BELLY = (0.80, 0.82, 0.58)
PAD = (1.00, 0.65, 0.20)
EYE = (0.95, 0.85, 0.20)
PUPIL = (0.08, 0.08, 0.10)
FRILL = (0.55, 0.85, 0.35)
GOLD = (0.88, 0.70, 0.30)

LEGS = ("leg_fl", "leg_fr", "leg_bl", "leg_br")


def k(c, f):
    return tuple(min(1.0, x * f) for x in c)


def build():
    m = Model("clingtail")
    m.bone("body", (0, 0.32, 0))
    m.bone("head", (0, 0.38, -0.62), "body")
    for name, x, z in (("leg_fl", -0.3, -0.3), ("leg_fr", 0.3, -0.3), ("leg_bl", -0.3, 0.3), ("leg_br", 0.3, 0.3)):
        m.bone(name, (x, 0.30, z), "body")
    m.bone("tail", (0, 0.34, 0.5), "body")

    m.part("body")
    m.sphere(HIDE, 0.42, S(0.75, 0.42, 1.3), segs=14, rings=8, noise=0.12)
    m.sphere(BELLY, 0.32, T(0, -0.07, 0) @ S(0.82, 0.3, 1.2), segs=12, rings=5)
    for i in range(6):  # darker mottling along the back
        m.sphere(HIDE_D, 0.08 + 0.02 * (i % 2), T(0.13 if i % 2 else -0.12, 0.14, -0.38 + 0.16 * i) @ S(1, 0.35, 1), segs=7, rings=4, noise=0.1)
    for i in range(5):  # little spine bumps
        m.sphere(k(HIDE, 1.15), 0.04, T(0, 0.17, -0.3 + 0.15 * i), segs=5, rings=3)
    m.sphere(HIDE, 0.18, T(0, 0.02, -0.5) @ S(1, 0.8, 1), segs=8, rings=5)  # neck
    m.part("body", stage=1, at=(0, 0.17, 0))
    for i in range(4):
        z = -0.36 + 0.24 * i
        m.fin(FRILL, (0, 0, z), (0, 0.22 - 0.03 * i, z + 0.08), (0, 0, z + 0.2))
        m.fin(k(FRILL, 0.8), (0, 0, z + 0.04), (0, 0.13, z + 0.16), (0, 0, z + 0.2))

    m.part("head")
    m.sphere(k(HIDE, 1.08), 0.26, S(1.0, 0.6, 1.15), segs=12, rings=7, noise=0.1)
    m.sphere(BELLY, 0.2, T(0, -0.07, -0.06) @ S(0.95, 0.35, 1.05), segs=10, rings=5)  # pale jaw
    m.box(HIDE_D, (0.15, 0.01, 0.02), T(0, -0.04, -0.27))  # smile line
    for sd in (-1, 1):
        x = sd * 0.17
        m.sphere(k(HIDE, 1.0), 0.11, T(x, 0.08, -0.04), segs=8, rings=5)  # eye bump
        m.sphere(EYE, 0.09, T(x * 1.05, 0.1, -0.07), segs=10, rings=6, noise=0)
        m.box(PUPIL, (0.012, 0.055, 0.01), T(x * 1.08, 0.11, -0.155))  # slit pupils
        m.sphere((1, 1, 1), 0.018, T(x * 1.08 + 0.02, 0.14, -0.15), segs=4, rings=3, noise=0)
        m.sphere(PUPIL, 0.012, T(sd * 0.05, 0.03, -0.29), segs=4, rings=3, noise=0)  # nostrils
    m.part("head", stage=2, at=(0, 0.02, 0.12))
    for sd in (-1, 1):
        m.fin(GOLD, (sd * 0.15, 0, 0), (sd * 0.48, 0.24, 0.12), (sd * 0.12, 0.08, 0.2))
        m.fin(k(GOLD, 0.8), (sd * 0.15, 0, 0), (sd * 0.45, -0.12, 0.1), (sd * 0.14, -0.04, 0.18))
        m.seg(k(GOLD, 0.7), (sd * 0.15, 0.0, 0.0), (sd * 0.46, 0.22, 0.12), 0.012, 0.006, segs=4)

    for i, name in enumerate(LEGS):
        sx = 1 if i % 2 else -1
        m.part(name)
        knee = (sx * 0.2, 0.02, 0.0)
        foot = (sx * 0.3, -0.24, -0.04)
        m.chain(HIDE, [(0, 0, 0), knee, foot], [0.075, 0.06, 0.05], segs=7)
        m.sphere(PAD, 0.07, T(foot[0], foot[1] - 0.02, foot[2]) @ S(1.2, 0.4, 1.2), segs=7, rings=4)
        for t in range(-1, 2):  # splayed toes with sticky pads
            a = t * 0.6 - (0.3 if i < 2 else -0.3)
            tip = (foot[0] + sx * 0.04 + math.sin(a) * 0.1, foot[1] - 0.03, foot[2] - math.cos(a) * 0.1)
            m.seg(HIDE, (foot[0], foot[1] - 0.02, foot[2]), tip, 0.022, 0.016, segs=4)
            m.sphere(PAD, 0.028, T(*tip), segs=5, rings=3, noise=0)

    m.part("tail")
    pts = [(0, 0, 0), (0, 0.0, 0.25), (0, 0.04, 0.5), (0, 0.16, 0.7), (0, 0.34, 0.75), (0, 0.42, 0.64)]
    m.chain(HIDE, pts, [0.16, 0.13, 0.1, 0.075, 0.055, 0.035], segs=8,
            colors=[HIDE, HIDE_D, HIDE, HIDE_D, HIDE])

    def climb(m):
        n = 8
        m.action("climb", 16, {
            "leg_fl": loop(16, n, lambda a: (-sinf(a) * 35, sinf(a) * 20, 0)),
            "leg_br": loop(16, n, lambda a: (-sinf(a) * 35, sinf(a) * 20, 0)),
            "leg_fr": loop(16, n, lambda a: (sinf(a) * 35, -sinf(a) * 20, 0)),
            "leg_bl": loop(16, n, lambda a: (sinf(a) * 35, -sinf(a) * 20, 0)),
            "body": loop(16, n, lambda a: (0, sinf(a) * 10, 0)),
            "tail": loop(16, n, lambda a: (0, -sinf(a) * 25, 0)),
            "head": loop(16, n, lambda a: (0, -sinf(a) * 8, 0)),
        })

    quad_anims(m, LEGS, tail="tail", stride=34, bob=0.02, extra=climb)
    return m

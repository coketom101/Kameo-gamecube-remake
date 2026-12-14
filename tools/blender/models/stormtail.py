"""Stormtail (original design): a sleek, long-bodied storm marten with slate-blue fur, a pale
belly and muzzle, pale-cyan eyes and a jagged zigzag tail whose joints glow like charged
wire. Stage 1 grows copper ear tufts; stage 2 a crackling spear tip on the tail."""
import math

from k64blend import Model, T, S, RX, RY, RZ, quad_anims, loop, sinf

FUR = (0.36, 0.45, 0.62)
FUR_D = (0.26, 0.33, 0.48)
BELLY = (0.82, 0.85, 0.90)
COPPER = (0.90, 0.60, 0.35)
GLOW = (0.55, 0.90, 1.00)
EYE = (0.70, 0.95, 1.00)
NOSE = (0.10, 0.10, 0.15)

LEGS = ("leg_fl", "leg_fr", "leg_bl", "leg_br")


def k(c, f):
    return tuple(min(1.0, x * f) for x in c)


def build():
    m = Model("stormtail").glows(GLOW, EYE)
    m.bone("body", (0, 0.42, 0))
    m.bone("head", (0, 0.54, -0.55), "body")
    for name, x, z in (("leg_fl", -0.18, -0.32), ("leg_fr", 0.18, -0.32), ("leg_bl", -0.18, 0.32), ("leg_br", 0.18, 0.32)):
        m.bone(name, (x, 0.30, z), "body")
    m.bone("tail", (0, 0.48, 0.45), "body")

    m.part("body")
    m.sphere(FUR, 0.3, S(0.75, 0.7, 1.7), segs=14, rings=9, noise=0.08)
    m.sphere(BELLY, 0.23, T(0, -0.08, -0.08) @ S(0.72, 0.5, 1.5), segs=12, rings=6)
    m.sphere(FUR, 0.17, T(0, 0.08, -0.42) @ S(0.9, 0.85, 1.1), segs=10, rings=6)  # neck
    for i in range(4):  # dark lightning chevrons down the back
        z = -0.3 + 0.18 * i
        for sd in (-1, 1):
            m.box(FUR_D, (0.08, 0.015, 0.025), T(sd * 0.06, 0.2, z) @ RY(sd * 0.7) @ RX(-0.1))

    m.part("head")
    m.sphere(FUR, 0.2, S(0.95, 0.85, 1.2), segs=12, rings=8, noise=0.08)
    m.sphere(BELLY, 0.11, T(0, -0.05, -0.17) @ S(1, 0.8, 1.2), segs=9, rings=6)  # muzzle
    m.sphere(NOSE, 0.035, T(0, -0.02, -0.29), segs=6, rings=4)
    m.sphere(BELLY, 0.1, T(0, -0.08, -0.05) @ S(1.2, 0.6, 1), segs=8, rings=5)  # pale throat
    for sd in (-1, 1):
        x = sd * 0.1
        m.sphere(EYE, 0.045, T(x, 0.05, -0.16) @ S(1, 0.8, 0.6), segs=7, rings=5, noise=0)
        m.sphere(NOSE, 0.022, T(x * 1.05, 0.05, -0.185), segs=5, rings=3, noise=0)
        m.box(FUR_D, (0.06, 0.012, 0.02), T(x, 0.1, -0.15) @ RZ(-sd * 0.35))  # sharp brow
        m.cyl(FUR, 0.065, 0.015, 0.17, T(sd * 0.12, 0.13, 0.02) @ RZ(-sd * 0.3), segs=6)  # ears
        m.cyl(BELLY, 0.035, 0.008, 0.11, T(sd * 0.12, 0.135, -0.005) @ RZ(-sd * 0.3), segs=5)
        m.seg(BELLY, (sd * 0.08, -0.04, -0.26), (sd * 0.22, -0.02, -0.3), 0.004, 0.002, segs=3)  # whiskers
    m.part("head", stage=1, at=(0, 0.16, 0.02))
    for sd in (-1, 1):
        m.cyl(COPPER, 0.035, 0.0, 0.2, T(sd * 0.16, -0.02, 0) @ RZ(-sd * 0.55), segs=5, smooth=False)
        m.cyl(k(COPPER, 1.1), 0.025, 0.0, 0.14, T(sd * 0.14, -0.04, 0.03) @ RZ(-sd * 0.25) @ RX(0.3), segs=4, smooth=False)

    for i, name in enumerate(LEGS):
        m.part(name)
        m.sphere(FUR, 0.09, S(1, 1.2, 1.2), segs=7, rings=5)
        m.seg(k(FUR, 0.85), (0, 0, 0), (0, -0.26, 0.0), 0.07, 0.055, segs=7)
        m.sphere(BELLY, 0.065, T(0, -0.28, -0.04) @ S(1, 0.6, 1.4), segs=7, rings=4)
        for t in (-1, 1):
            m.box(NOSE, (0.006, 0.02, 0.012), T(t * 0.025, -0.3, -0.12))

    m.part("tail")
    pts = [(0, 0, 0)]
    for i in range(5):  # zigzag segments
        p = pts[-1]
        pts.append((p[0] + (0.15 if i % 2 == 0 else -0.15) * (1 - 0.1 * i), p[1] + 0.08, p[2] + 0.18))
    m.chain(FUR, pts, [0.085, 0.075, 0.065, 0.055, 0.045, 0.035], segs=7,
            colors=[FUR, FUR_D, FUR, FUR_D, FUR])
    for i, p in enumerate(pts[1:]):  # glowing joints
        m.sphere(GLOW, 0.07 - 0.008 * i, T(*p), segs=7, rings=5, noise=0)
    m.part("tail", stage=2, at=pts[-1])
    m.cyl(GLOW, 0.07, 0.0, 0.32, RX(math.pi / 2 - 0.4), segs=6, smooth=False)
    for sd in (-1, 1):
        m.fin(GLOW, (0, 0.05, 0.08), (sd * 0.18, 0.16, 0.12), (0, 0.1, 0.22))

    def dash(m):  # Bolt Dash: stretched out flat, legs swept back
        m.action("charge", 8, {
            "leg_fl": [(0, (70, 0, 0)), (8, (70, 0, 0))], "leg_fr": [(0, (70, 0, 0)), (8, (70, 0, 0))],
            "leg_bl": [(0, (-70, 0, 0)), (8, (-70, 0, 0))], "leg_br": [(0, (-70, 0, 0)), (8, (-70, 0, 0))],
            "tail": loop(8, 8, lambda a: (0, sinf(a) * 12, 0)),
            "head": [(0, (-10, 0, 0)), (8, (-10, 0, 0))],
        })

    quad_anims(m, LEGS, tail="tail", stride=36, bob=0.05, extra=dash)
    return m

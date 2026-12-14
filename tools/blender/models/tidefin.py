"""Tidefin (original design): a round, seal-like river swimmer with a white belly, teal fins,
big glossy eyes and freckles. Its crest fins grow taller with each stage."""
import math
from k64blend import Model, T, S, RX, RY, RZ, loop, sinf

SKIN = (0.25, 0.62, 0.85)
BELLY = (0.85, 0.95, 1.0)
FIN = (0.20, 0.85, 0.75)
DARK = (0.05, 0.05, 0.10)
SPOT = (0.40, 0.78, 0.95)


def k(c, f):
    return tuple(min(1.0, x * f) for x in c)


def build():
    m = Model("tidefin")
    m.bone("body", (0, 0.5, 0))
    m.bone("head", (0, 0.65, -0.55), "body")
    m.bone("flip_l", (-0.4, 0.35, -0.15), "body")
    m.bone("flip_r", (0.4, 0.35, -0.15), "body")
    m.bone("tail", (0, 0.5, 0.6), "body")

    m.part("body")
    m.sphere(SKIN, 0.5, S(0.8, 0.75, 1.25), segs=14, rings=10, noise=0.06)
    m.sphere(BELLY, 0.4, T(0, -0.12, -0.05) @ S(0.75, 0.6, 1.1), segs=12, rings=7, noise=0.04)
    for i in range(7):
        a = i * 2.4
        m.sphere(SPOT, 0.04, T(math.sin(a) * 0.22, 0.34 - 0.02 * (i % 3), -0.3 + i * 0.1) @ S(1, 0.4, 1), segs=5, rings=3, noise=0)
    m.part("body", stage=1, at=(0, 0.4, -0.1))
    m.fin(FIN, (0, 0, -0.2), (0, 0.35, 0.15), (0, 0, 0.3))
    m.part("body", stage=2, at=(0, 0.42, 0.3))
    m.fin((0.4, 1.0, 0.9), (0, 0, -0.2), (0, 0.5, 0.3), (0, 0, 0.45))
    m.fin((0.85, 1.0, 1.0), (0, 0, -0.1), (0, 0.38, 0.32), (0, 0.36, 0.3))

    m.part("head")
    m.sphere(SKIN, 0.32, S(1, 0.9, 1.1), segs=12, rings=9, noise=0.06)
    m.sphere(BELLY, 0.15, T(0, -0.08, -0.28) @ S(1.1, 0.8, 0.9), segs=10, rings=6)
    m.sphere(DARK, 0.04, T(0, -0.02, -0.41), segs=6, rings=4, noise=0)
    for sd in (-1, 1):
        m.sphere(DARK, 0.085, T(sd * 0.16, 0.08, -0.24) @ S(1, 1.1, 0.7), segs=8, rings=6, noise=0)
        m.sphere((1, 1, 1), 0.025, T(sd * 0.16 + 0.03, 0.12, -0.3), segs=4, rings=3, noise=0)
        m.sphere((1, 1, 1), 0.012, T(sd * 0.16 - 0.02, 0.06, -0.3), segs=4, rings=3, noise=0)
        for w in range(2):
            m.box(BELLY, (0.12, 0.006, 0.006), T(sd * 0.17, -0.07 - w * 0.035, -0.34) @ RZ(sd * (0.15 - w * 0.25)), noise=0)

    def ribbed(a, b, c):
        m.fin(FIN, a, b, c)
        m.fin(k(FIN, 0.7), a, b, (b[0], b[1] + 0.02, b[2]))
        mid = tuple((b[i] + c[i]) / 2 for i in range(3))
        m.fin(k(FIN, 0.75), a, mid, (mid[0], mid[1] + 0.015, mid[2]))

    m.part("flip_l")
    ribbed((0, 0, 0), (-0.55, -0.1, 0.15), (-0.2, -0.05, 0.35))
    m.part("flip_r")
    ribbed((0, 0, 0), (0.55, -0.1, 0.15), (0.2, -0.05, 0.35))
    m.part("tail")
    m.sphere(SKIN, 0.16, T(0, 0, 0.12) @ S(0.8, 0.7, 1.4), segs=10, rings=6)
    ribbed((0, 0, 0.2), (-0.5, 0.15, 0.55), (0, 0, 0.35))
    ribbed((0, 0, 0.2), (0.5, 0.15, 0.55), (0, 0, 0.35))

    n = 8
    m.action("idle", 48, {
        "body": loop(48, n, lambda a: (sinf(a) * 2, 0, 0)),
        "head": loop(48, n, lambda a: (sinf(a + 0.3) * 5, sinf(a) * 12, 0)),
        "flip_l": loop(48, n, lambda a: (0, 0, sinf(a) * 8)), "flip_r": loop(48, n, lambda a: (0, 0, -sinf(a) * 8)),
        "tail": loop(48, n, lambda a: (sinf(a) * 10, 0, 0)),
    })
    for name, frames, amp in (("walk", 20, 1.0), ("run", 14, 1.5)):  # a bouncy belly-hop on land
        m.action(name, frames, {
            "body": loop(frames, n, lambda a, amp=amp: (sinf(a) * 8 * amp, 0, 0)),
            "flip_l": loop(frames, n, lambda a, amp=amp: (sinf(a) * 30 * amp, 0, 10)),
            "flip_r": loop(frames, n, lambda a, amp=amp: (sinf(a) * 30 * amp, 0, -10)),
            "tail": loop(frames, n, lambda a, amp=amp: (-sinf(a) * 20 * amp, 0, 0)),
            "head": loop(frames, n, lambda a: (-sinf(a) * 6, 0, 0)),
        }, root=loop(frames, n, lambda a, amp=amp: (0, abs(sinf(a)) * 0.08 * amp, 0)))
    m.action("swim", 16, {
        "body": loop(16, n, lambda a: (0, sinf(a) * 8, 0)),
        "tail": loop(16, n, lambda a: (0, sinf(a - 0.2) * 35, 0)),
        "flip_l": loop(16, n, lambda a: (sinf(a) * 25, 0, 20)), "flip_r": loop(16, n, lambda a: (-sinf(a) * 25, 0, -20)),
        "head": loop(16, n, lambda a: (0, -sinf(a) * 6, 0)),
    })
    m.action("jump", 12, {"body": [(0, (-15, 0, 0)), (12, (-15, 0, 0))], "flip_l": [(0, (0, 0, 40)), (12, (0, 0, 40))],
                          "flip_r": [(0, (0, 0, -40)), (12, (0, 0, -40))], "tail": [(0, (20, 0, 0)), (12, (20, 0, 0))]})
    m.action("fall", 12, {"body": [(0, (10, 0, 0)), (12, (10, 0, 0))], "flip_l": [(0, (0, 0, 55)), (12, (0, 0, 55))],
                          "flip_r": [(0, (0, 0, -55)), (12, (0, 0, -55))]})
    m.action("attack", 12, {  # puff up and spit a bubble
        "head": [(0, (0, 0, 0)), (4, (-25, 0, 0)), (7, (15, 0, 0)), (12, (0, 0, 0))],
        "body": [(0, (0, 0, 0)), (4, (-8, 0, 0)), (7, (5, 0, 0)), (12, (0, 0, 0))],
    })
    m.action("special", 16, {  # a diving arc
        "body": [(0, (0, 0, 0)), (6, (35, 0, 0)), (12, (35, 0, 0)), (16, (0, 0, 0))],
        "tail": [(0, (0, 0, 0)), (6, (-30, 0, 0)), (16, (0, 0, 0))],
        "flip_l": [(0, (0, 0, 0)), (6, (40, 0, 30)), (16, (0, 0, 0))],
        "flip_r": [(0, (0, 0, 0)), (6, (40, 0, -30)), (16, (0, 0, 0))],
    })
    m.action("hurt", 10, {"body": [(0, (0, 0, 0)), (3, (10, 0, 10)), (10, (0, 0, 0))],
                          "head": [(0, (0, 0, 0)), (3, (-20, 0, 0)), (10, (0, 0, 0))]})
    m.action("dodge", 10, {"body": [(0, (0, 0, 0)), (5, (0, 0, 30)), (10, (0, 0, 0))]})
    return m

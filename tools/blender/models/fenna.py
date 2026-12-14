"""Fenna, the heroine (original design): a small forest fairy with a copper bob and a leaf
sprig, a sky-blue tunic with gold trim, brown boots and two pairs of clear dragonfly wings.
Shapes are in game space: metres, +Y up, front facing -Z."""
from k64blend import Model, T, S, RX, RY, RZ, loop, sinf, cosf
import math

SKIN = (1.0, 0.82, 0.68)
TUNIC = (0.30, 0.62, 0.92)
TRIM = (0.98, 0.70, 0.25)
HAIR = (0.85, 0.38, 0.16)
BOOTS = (0.45, 0.28, 0.18)
WING = (0.75, 0.95, 0.90)
LEAF = (0.32, 0.78, 0.30)
BLUSH = (1.0, 0.62, 0.60)
DARK = (0.08, 0.10, 0.18)
WHITE = (0.97, 0.97, 1.0)
IRIS = (0.12, 0.32, 0.55)


def mul(c, k):
    return tuple(min(1.0, x * k) for x in c)


def build():
    m = Model("fenna")
    m.bone("hips", (0, 0.72, 0))
    m.bone("spine", (0, 0.80, 0), "hips")
    m.bone("head", (0, 1.32, 0), "spine")
    m.bone("arm_l", (-0.22, 1.22, 0), "spine")
    m.bone("arm_r", (0.22, 1.22, 0), "spine")
    m.bone("leg_l", (-0.1, 0.72, 0), "hips")
    m.bone("leg_r", (0.1, 0.72, 0), "hips")
    m.bone("wing_l", (-0.06, 1.16, 0.12), "spine")
    m.bone("wing_r", (0.06, 1.16, 0.12), "spine")
    m.bone("skirt", (0, 0.77, 0), "hips")

    # torso: tunic, collar, belt, lantern pouch
    m.part("spine")
    m.cyl(TUNIC, 0.17, 0.21, 0.46, segs=12)
    m.sphere(TUNIC, 0.21, T(0, 0.44, 0) @ S(1, 0.35, 0.85), segs=12, rings=5)
    m.cyl(TRIM, 0.13, 0.11, 0.05, T(0, 0.47, 0), segs=12)
    m.cyl(SKIN, 0.075, 0.07, 0.09, T(0, 0.5, 0), segs=8)
    m.cyl(mul(TRIM, 0.9), 0.215, 0.215, 0.06, segs=12)
    m.box((1.0, 0.9, 0.5), (0.045, 0.035, 0.02), T(0, 0.03, -0.21))
    m.box(BOOTS, (0.06, 0.07, 0.04), T(0.2, -0.02, 0.04))
    m.box(TRIM, (0.02, 0.15, 0.01), T(0, 0.28, -0.205))

    # head: face, hair, leaf sprig
    m.part("head")
    m.sphere(SKIN, 0.25, T(0, 0.2, 0) @ S(1, 1.04, 0.97), segs=14, rings=10, noise=0.03)
    m.sphere(mul(SKIN, 0.95), 0.032, T(0, 0.15, -0.245), segs=6, rings=4)
    for sd in (-1, 1):
        x = sd * 0.095
        m.sphere(WHITE, 0.058, T(x, 0.2, -0.205) @ S(0.85, 1.15, 0.5), segs=8, rings=6, noise=0)
        m.sphere(IRIS, 0.042, T(x, 0.195, -0.228) @ S(0.85, 1.1, 0.45), segs=8, rings=6, noise=0.02)
        m.sphere(DARK, 0.022, T(x, 0.195, -0.243) @ S(1, 1, 0.4), segs=6, rings=4, noise=0)
        m.sphere((1, 1, 1), 0.012, T(x + 0.014, 0.214, -0.25), segs=4, rings=3, noise=0)
        m.box(mul(HAIR, 0.8), (0.045, 0.01, 0.012), T(x, 0.275, -0.225) @ RZ(-sd * 0.15))
        m.sphere(BLUSH, 0.04, T(sd * 0.15, 0.13, -0.19) @ S(1, 0.6, 0.4), segs=6, rings=4, noise=0.02)
        m.sphere(SKIN, 0.06, T(sd * 0.245, 0.19, 0.01) @ S(0.5, 1, 0.8), segs=6, rings=5)
    m.box((0.6, 0.25, 0.25), (0.035, 0.008, 0.01), T(0, 0.085, -0.235))
    m.sphere(HAIR, 0.28, T(0, 0.27, 0.04) @ S(1.05, 0.85, 1.05), segs=14, rings=8, noise=0.08)
    for k in range(-2, 3):
        m.sphere(mul(HAIR, 0.94 if k % 2 else 1.0), 0.075,
                 T(k * 0.07, 0.33 - abs(k) * 0.01, -0.2) @ RZ(k * 0.25) @ S(0.8, 1.2, 0.6), segs=7, rings=5, noise=0.08)
    for sd in (-1, 1):
        m.sphere(HAIR, 0.1, T(sd * 0.23, 0.14, -0.03) @ S(0.55, 1.3, 0.9), segs=7, rings=5, noise=0.08)
        m.sphere(mul(HAIR, 0.92), 0.09, T(sd * 0.14, 0.06, 0.2) @ RZ(sd * 0.6) @ S(1.3, 0.6, 0.8), segs=7, rings=5, noise=0.08)
    m.sphere(HAIR, 0.2, T(0, 0.14, 0.15) @ S(1.15, 0.9, 0.7), segs=10, rings=6, noise=0.08)
    m.cyl(mul(LEAF, 0.7), 0.018, 0.012, 0.16, T(0.06, 0.5, 0.04) @ RZ(-0.35), segs=5)
    m.fin(LEAF, (0.1, 0.64, 0.04), (0.3, 0.78, 0.02), (0.22, 0.62, 0.06))
    m.fin(mul(LEAF, 1.1), (0.1, 0.64, 0.04), (0.04, 0.86, 0.0), (0.15, 0.76, 0.06))

    for side, sx in (("l", -1), ("r", 1)):
        m.part("arm_" + side)
        m.sphere(TUNIC, 0.095, T(0, -0.04, 0) @ S(1, 1.1, 1), segs=8, rings=6)
        m.cyl(SKIN, 0.065, 0.055, 0.34, T(0, -0.40, 0), segs=8)
        m.cyl(TRIM, 0.072, 0.07, 0.06, T(0, -0.39, 0), segs=8)
        m.sphere(SKIN, 0.07, T(0, -0.45, -0.01) @ S(0.9, 1.1, 0.8), segs=7, rings=5)
        m.sphere(SKIN, 0.03, T(-sx * 0.05, -0.42, -0.05), segs=4, rings=3)

        m.part("leg_" + side)
        m.cyl(SKIN, 0.08, 0.07, 0.5, T(0, -0.5, 0), segs=8)
        m.cyl(BOOTS, 0.085, 0.095, 0.2, T(0, -0.66, 0), segs=8)
        m.cyl(mul(BOOTS, 1.25), 0.105, 0.105, 0.05, T(0, -0.47, 0), segs=8)
        m.sphere(BOOTS, 0.1, T(0, -0.64, -0.07) @ S(0.95, 0.6, 1.45), segs=8, rings=5)
        m.box(mul(BOOTS, 0.6), (0.09, 0.015, 0.13), T(0, -0.7, -0.04))

        # dragonfly wings: a clear membrane with a darker leading edge and veins
        m.part("wing_" + side)
        edge = (0.42, 0.8, 0.86)
        for span, lift, droop in ((0.92, 0.36, 0.0), (0.72, -0.3, -0.3)):
            o = (0, droop * 0.15, 0)
            tip = (sx * span, lift, 0.05)
            lead = (sx * span * 0.55, lift * 0.85 + 0.06, 0.06)
            trail = (sx * span * 0.6, lift * 0.35 - 0.04, 0.07)
            back = (sx * span * 0.9, lift * 0.75, 0.06)
            m.fin(WING, o, lead, trail, alpha=0.55)
            m.fin(WING, lead, tip, back, alpha=0.55)
            m.fin(WING, lead, back, trail, alpha=0.55)
            m.fin(edge, o, lead, (lead[0], lead[1] - 0.02, lead[2]), alpha=0.85)
            m.fin(edge, lead, tip, (tip[0], tip[1] - 0.02, tip[2]), alpha=0.85)
            m.fin(edge, o, back, (back[0], back[1] - 0.012, back[2]), alpha=0.85)

    m.part("skirt")
    m.cyl(mul(TUNIC, 0.85), 0.32, 0.18, 0.26, T(0, -0.22, 0), segs=14)
    m.cyl(TRIM, 0.335, 0.325, 0.035, T(0, -0.235, 0), segs=14)

    animate(m)
    return m


def animate(m):
    # Rotations are degrees about game axes at each joint: X = pitch (positive tips forward/down),
    # Y = turn, Z = roll. Legs and arms hang down, so +X swings them backward.
    def flutter(speed, amp):
        return lambda a: (0, sinf(a * speed) * amp * 0.4, sinf(a * speed) * amp)

    n = 8
    m.action("idle", 48, {
        "spine": loop(48, n, lambda a: (sinf(a) * 2, 0, 0)),
        "head": loop(48, n, lambda a: (sinf(a + 0.25) * -2, sinf(a) * 4, 0)),
        "arm_l": loop(48, n, lambda a: (sinf(a) * 3, 0, -6)),
        "arm_r": loop(48, n, lambda a: (sinf(a) * 3, 0, 6)),
        "wing_l": loop(48, 16, lambda a: (0, sinf(a * 4) * 6, sinf(a * 4) * 14 - 8)),
        "wing_r": loop(48, 16, lambda a: (0, -sinf(a * 4) * 6, -sinf(a * 4) * 14 + 8)),
    }, root=loop(48, n, lambda a: (0, sinf(a) * 0.01, 0)))

    def gait(name, frames, legAmp, armAmp, bob):
        m.action(name, frames, {
            "leg_l": loop(frames, n, lambda a: (sinf(a) * legAmp, 0, 0)),
            "leg_r": loop(frames, n, lambda a: (-sinf(a) * legAmp, 0, 0)),
            "arm_l": loop(frames, n, lambda a: (-sinf(a) * armAmp, 0, -8)),
            "arm_r": loop(frames, n, lambda a: (sinf(a) * armAmp, 0, 8)),
            "spine": loop(frames, n, lambda a: (-6 - (4 if bob > 0.03 else 0), sinf(a) * 5, 0)),
            "skirt": loop(frames, n, lambda a: (sinf(a * 2) * 4, 0, 0)),
            "wing_l": loop(frames, n, lambda a: (0, 10, sinf(a * 2) * 8 - 10)),
            "wing_r": loop(frames, n, lambda a: (0, -10, -sinf(a * 2) * 8 + 10)),
        }, root=loop(frames, n, lambda a: (0, abs(sinf(a)) * bob, 0)))

    gait("walk", 16, 28, 22, 0.025)
    gait("run", 12, 42, 36, 0.05)
    m.action("jump", 12, {
        "leg_l": [(0, (-30, 0, 0)), (12, (-35, 0, 0))], "leg_r": [(0, (10, 0, 0)), (12, (15, 0, 0))],
        "arm_l": [(0, (-120, 0, -20)), (12, (-130, 0, -20))], "arm_r": [(0, (-120, 0, 20)), (12, (-130, 0, 20))],
    })
    m.action("fall", 12, {
        "leg_l": [(0, (-10, 0, -6)), (12, (-12, 0, -6))], "leg_r": [(0, (8, 0, 6)), (12, (10, 0, 6))],
        "arm_l": [(0, (0, 0, -60)), (12, (0, 0, -64))], "arm_r": [(0, (0, 0, 60)), (12, (0, 0, 64))],
    })
    m.action("glide", 12, {
        "spine": [(0, (-20, 0, 0)), (12, (-20, 0, 0))],
        "arm_l": [(0, (0, 0, -75)), (12, (0, 0, -75))], "arm_r": [(0, (0, 0, 75)), (12, (0, 0, 75))],
        "leg_l": [(0, (15, 0, 0)), (12, (15, 0, 0))], "leg_r": [(0, (25, 0, 0)), (12, (25, 0, 0))],
        "wing_l": loop(12, 6, lambda a: (0, 0, sinf(a * 2) * 25 - 5)),
        "wing_r": loop(12, 6, lambda a: (0, 0, -sinf(a * 2) * 25 + 5)),
    })
    m.action("attack", 12, {  # a forward cast with the right hand
        "arm_r": [(0, (20, 0, 10)), (4, (-100, 0, 0)), (8, (-90, 0, 0)), (12, (0, 0, 8))],
        "spine": [(0, (5, 12, 0)), (4, (-5, -15, 0)), (12, (0, 0, 0))],
        "arm_l": [(0, (0, 0, -10)), (4, (30, 0, -20)), (12, (0, 0, -8))],
    })
    m.action("special", 16, {  # both hands raise the Spirit Lantern
        "arm_l": [(0, (0, 0, -8)), (6, (-150, 0, -15)), (12, (-150, 0, -15)), (16, (0, 0, -8))],
        "arm_r": [(0, (0, 0, 8)), (6, (-150, 0, 15)), (12, (-150, 0, 15)), (16, (0, 0, 8))],
        "head": [(0, (0, 0, 0)), (6, (-15, 0, 0)), (16, (0, 0, 0))],
    })
    m.action("hurt", 10, {
        "spine": [(0, (0, 0, 0)), (3, (18, 0, 6)), (10, (0, 0, 0))],
        "head": [(0, (0, 0, 0)), (3, (20, 0, 0)), (10, (0, 0, 0))],
        "arm_l": [(0, (0, 0, -8)), (3, (-40, 0, -50)), (10, (0, 0, -8))],
        "arm_r": [(0, (0, 0, 8)), (3, (-40, 0, 50)), (10, (0, 0, 8))],
    })
    m.action("swim", 24, {
        "spine": [(0, (-60, 0, 0)), (24, (-60, 0, 0))],
        "arm_l": loop(24, n, lambda a: (-90 + sinf(a) * 50, 0, -30 + cosf(a) * 25)),
        "arm_r": loop(24, n, lambda a: (-90 + sinf(a) * 50, 0, 30 - cosf(a) * 25)),
        "leg_l": loop(24, n, lambda a: (sinf(a * 2) * 25, 0, 0)),
        "leg_r": loop(24, n, lambda a: (-sinf(a * 2) * 25, 0, 0)),
    })
    m.action("climb", 16, {
        "arm_l": loop(16, n, lambda a: (-150 + sinf(a) * 30, 0, -10)),
        "arm_r": loop(16, n, lambda a: (-150 - sinf(a) * 30, 0, 10)),
        "leg_l": loop(16, n, lambda a: (-30 - sinf(a) * 25, 0, 0)),
        "leg_r": loop(16, n, lambda a: (-30 + sinf(a) * 25, 0, 0)),
    })
    m.action("dodge", 10, {
        "spine": [(0, (0, 0, 0)), (3, (-60, 0, 0)), (7, (-60, 0, 0)), (10, (0, 0, 0))],
        "leg_l": [(0, (0, 0, 0)), (3, (-80, 0, 0)), (7, (-80, 0, 0)), (10, (0, 0, 0))],
        "leg_r": [(0, (0, 0, 0)), (3, (-80, 0, 0)), (7, (-80, 0, 0)), (10, (0, 0, 0))],
        "arm_l": [(0, (0, 0, -8)), (3, (-60, 0, -10)), (10, (0, 0, -8))],
        "arm_r": [(0, (0, 0, 8)), (3, (-60, 0, 10)), (10, (0, 0, 8))],
    })

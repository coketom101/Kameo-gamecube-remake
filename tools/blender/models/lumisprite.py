"""Lumisprite (original design): a hovering orb of warm light inside a soft glowing aura, with
four pale moth wings, feathered dusk-violet antennae, dark gentle eyes and a fading wisp tail.
Stage 1 adds a halo ring of motes; stage 2 a second, golden wing pair."""
import math

from k64blend import Model, T, S, RX, RY, RZ, loop, sinf

GLOW = (1.00, 0.95, 0.72)
CORE = (1.00, 0.85, 0.45)
WING = (0.95, 0.90, 1.00)
DUSK = (0.70, 0.60, 0.90)
EYE = (0.25, 0.20, 0.45)

WINGS = ("wing_fl", "wing_fr", "wing_bl", "wing_br")


def k(c, f):
    return tuple(min(1.0, x * f) for x in c)


def build():
    m = Model("lumisprite").glows(GLOW, CORE)
    m.bone("body", (0, 0.75, 0))
    m.bone("wing_fl", (-0.12, 0.85, -0.05), "body")
    m.bone("wing_fr", (0.12, 0.85, -0.05), "body")
    m.bone("wing_bl", (-0.10, 0.70, 0.10), "body")
    m.bone("wing_br", (0.10, 0.70, 0.10), "body")
    m.bone("tail", (0, 0.60, 0.20), "body")

    m.part("body")
    m.sphere(GLOW, 0.27, segs=14, rings=10, noise=0.03, grad=0.18)
    m.sphere(CORE, 0.36, segs=12, rings=8, alpha=0.35, noise=0.02, grad=0.0)  # soft aura
    m.sphere(k(CORE, 1.05), 0.17, T(0, -0.1, 0.05) @ S(1.1, 0.7, 1.1), segs=10, rings=6)  # warm belly
    for sd in (-1, 1):
        x = sd * 0.1
        m.sphere(EYE, 0.06, T(x, 0.05, -0.235) @ S(0.9, 1.2, 0.6), segs=8, rings=6, noise=0)
        m.sphere((1, 1, 1), 0.018, T(x + 0.015, 0.08, -0.27), segs=4, rings=3, noise=0)
        m.sphere((1.0, 0.7, 0.7), 0.035, T(sd * 0.17, -0.04, -0.2) @ S(1, 0.6, 0.5), segs=5, rings=3, noise=0)  # blush
        # feathered antennae: a stalk with little barbs
        base, mid, tip = (sd * 0.07, 0.22, -0.14), (sd * 0.17, 0.4, -0.26), (sd * 0.28, 0.52, -0.3)
        m.chain(DUSK, [base, mid, tip], [0.015, 0.012, 0.008], segs=4)
        m.fin(DUSK, mid, (sd * 0.33, 0.42, -0.24), tip)
        m.fin(k(DUSK, 1.1), mid, (sd * 0.12, 0.52, -0.3), tip)
        m.sphere(CORE, 0.025, T(*tip), segs=4, rings=3, noise=0)
    m.part("body", stage=1, at=(0, 0.42, 0))
    for i in range(8):
        a = i * math.pi / 4
        m.sphere(CORE, 0.05, T(math.cos(a) * 0.3, 0, math.sin(a) * 0.3), segs=6, rings=4, noise=0)
    for i in range(8):
        a0, a1 = i * math.pi / 4, (i + 1) * math.pi / 4
        m.seg(k(CORE, 0.95), (math.cos(a0) * 0.3, 0, math.sin(a0) * 0.3), (math.cos(a1) * 0.3, 0, math.sin(a1) * 0.3),
              0.015, 0.015, segs=4, alpha=0.6)
    m.part("body", stage=2, at=(0, 0.05, 0.05))
    for sd in (-1, 1):
        m.fin(CORE, (sd * 0.1, 0, 0), (sd * 0.95, 0.5, 0.05), (sd * 0.55, 0.3, 0.3), alpha=0.8)
        m.fin(k(CORE, 1.1), (sd * 0.1, 0, 0), (sd * 0.75, 0.55, -0.15), (sd * 0.95, 0.5, 0.05), alpha=0.8)

    for i, name in enumerate(WINGS):
        sd = 1 if i % 2 else -1
        m.part(name)
        if i < 2:  # big front wings: two lobes with a darker eye-spot
            m.fin(WING, (0, 0, 0), (sd * 0.75, 0.25, -0.25), (sd * 0.6, -0.05, 0.15), alpha=0.85)
            m.fin(k(WING, 0.95), (0, 0, 0), (sd * 0.35, 0.3, -0.25), (sd * 0.75, 0.25, -0.25), alpha=0.85)
            m.sphere(DUSK, 0.06, T(sd * 0.45, 0.15, -0.1) @ S(1, 0.3, 1), segs=6, rings=4, noise=0)
            m.sphere(CORE, 0.03, T(sd * 0.45, 0.165, -0.1) @ S(1, 0.3, 1), segs=5, rings=3, noise=0)
        else:  # small dusk hind wings with trailing tips
            m.fin(DUSK, (0, 0, 0), (sd * 0.5, -0.05, 0.35), (sd * 0.2, -0.1, 0.45), alpha=0.85)
            m.fin(k(DUSK, 0.9), (sd * 0.3, -0.07, 0.38), (sd * 0.42, -0.12, 0.62), (sd * 0.22, -0.1, 0.45), alpha=0.85)

    m.part("tail")
    for i in range(4):  # wisp tail, fading
        m.sphere(k(GLOW, 0.95 - 0.12 * i), 0.1 - 0.02 * i, T(0, -0.05 * i, 0.16 * i), segs=7, rings=5,
                 alpha=1.0 - 0.18 * i, noise=0.02)

    n = 8
    flutter = lambda frames, amp, beats, bias=0: {
        "wing_fl": loop(frames, n * beats, lambda a: (0, 0, -sinf(a * beats) * amp - bias)),
        "wing_fr": loop(frames, n * beats, lambda a: (0, 0, sinf(a * beats) * amp + bias)),
        "wing_bl": loop(frames, n * beats, lambda a: (0, 0, -sinf(a * beats + 0.15) * amp * 0.7)),
        "wing_br": loop(frames, n * beats, lambda a: (0, 0, sinf(a * beats + 0.15) * amp * 0.7)),
    }
    m.action("idle", 48, {**flutter(48, 30, 4),
                          "tail": loop(48, n, lambda a: (sinf(a) * 10, sinf(a * 2) * 15, 0)),
                          "body": loop(48, n, lambda a: (sinf(a) * 4, 0, sinf(a * 2) * 3))},
             root=loop(48, n, lambda a: (0, sinf(a) * 0.06, 0)))
    for name, frames, amp in (("walk", 24, 35), ("run", 16, 45)):
        m.action(name, frames, {**flutter(frames, amp, 3),
                                "body": loop(frames, n, lambda a: (-12, 0, sinf(a) * 5)),
                                "tail": loop(frames, n, lambda a: (25, sinf(a) * 20, 0))},
                 root=loop(frames, n, lambda a: (0, sinf(a) * 0.04, 0)))
    m.action("jump", 12, {**flutter(12, 50, 2), "tail": [(0, (30, 0, 0)), (12, (30, 0, 0))]})
    m.action("fall", 12, {**flutter(12, 25, 2), "tail": [(0, (-20, 0, 0)), (12, (-20, 0, 0))]})
    m.action("glide", 24, {**flutter(24, 15, 2), "body": [(0, (-8, 0, 0)), (24, (-8, 0, 0))]})
    m.action("attack", 12, {  # a bright flash: wings thrown wide
        **{w: [(0, (0, 0, 0)), (4, (0, 0, (40 if i % 2 else -40))), (12, (0, 0, 0))] for i, w in enumerate(WINGS)},
        "body": [(0, (0, 0, 0)), (4, (-15, 0, 0)), (12, (0, 0, 0))],
    }, root=[(0, (0, 0, 0)), (4, (0, 0.06, -0.08)), (12, (0, 0, 0))])
    m.action("special", 16, {**flutter(16, 40, 4),  # a pirouette of light
                             "body": [(0, (0, 0, 0)), (8, (0, 180, 0)), (16, (0, 360, 0))]},
             root=[(0, (0, 0, 0)), (8, (0, 0.12, 0)), (16, (0, 0, 0))])
    m.action("hurt", 10, {"body": [(0, (0, 0, 0)), (3, (20, 0, 15)), (10, (0, 0, 0))]})
    m.action("dodge", 10, {"body": [(0, (0, 0, 0)), (5, (0, 0, 45)), (10, (0, 0, 0))], **flutter(10, 40, 2)})
    return m

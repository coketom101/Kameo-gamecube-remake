"""Springhop (original design): a round slate-blue storm cricket with a pale segmented belly, a
yellow zig-zag stripe, big cyan eyes, spark-tipped feelers and huge folded hind legs.
Stage 1 adds translucent wing cases; stage 2 a lightning-bolt crest."""
import math

from k64blend import Model, T, S, RX, RY, RZ, loop, sinf, hold

SHELL = (0.42, 0.50, 0.68)
SHELL_D = (0.30, 0.36, 0.52)
BELLY = (0.76, 0.81, 0.90)
BOLT = (1.00, 0.88, 0.25)
EYE = (0.20, 0.95, 1.00)
WING = (0.62, 0.78, 0.96)


def k(c, f):
    return tuple(min(1.0, x * f) for x in c)


def build():
    m = Model("springhop")
    m.bone("body", (0, 0.60, 0))
    m.bone("head", (0, 0.78, -0.45), "body")
    m.bone("hind_l", (-0.32, 0.65, 0.15), "body")
    m.bone("hind_r", (0.32, 0.65, 0.15), "body")
    m.bone("shin_l", (-0.36, 1.00, 0.55), "hind_l")
    m.bone("shin_r", (0.36, 1.00, 0.55), "hind_r")
    m.bone("front_l", (-0.2, 0.45, -0.3), "body")
    m.bone("front_r", (0.2, 0.45, -0.3), "body")

    m.part("body")
    m.sphere(SHELL, 0.4, S(0.85, 0.75, 1.1), segs=14, rings=9)
    for i in range(4):  # belly segments
        m.sphere(BELLY if i % 2 == 0 else k(BELLY, 0.9), 0.26 - 0.03 * i, T(0, -0.14, -0.15 + 0.14 * i) @ S(1.1, 0.55, 0.6), segs=10, rings=5)
    pts = [(-0.08, 0.3, -0.28), (0.08, 0.31, -0.12), (-0.08, 0.31, 0.04), (0.08, 0.29, 0.2), (-0.06, 0.24, 0.34)]
    for a, b in zip(pts, pts[1:]):  # zig-zag stripe down the back
        m.seg(BOLT, a, b, 0.035, 0.035, segs=5, noise=0.02)
    m.sphere(SHELL_D, 0.26, T(0, 0.06, -0.36) @ S(1, 0.7, 0.5), segs=10, rings=5)  # collar plate
    m.part("body", stage=1, at=(0, 0.25, 0.1))
    for sd in (-1, 1):
        m.fin(WING, (sd * 0.05, 0, -0.25), (sd * 0.38, 0.0, 0.5), (sd * 0.02, 0.02, 0.55), alpha=0.75)
        m.fin(k(WING, 0.8), (sd * 0.05, 0.01, -0.15), (sd * 0.3, 0.01, 0.42), (sd * 0.1, 0.02, 0.45), alpha=0.75)

    m.part("head")
    m.sphere(k(SHELL, 1.1), 0.24, S(1, 0.95, 1), segs=12, rings=8)
    m.sphere(BELLY, 0.13, T(0, -0.1, -0.15) @ S(1.1, 0.6, 0.8), segs=8, rings=5)  # mouth plate
    m.box(SHELL_D, (0.06, 0.02, 0.02), T(0, -0.14, -0.25))
    for sd in (-1, 1):
        x = sd * 0.15
        m.sphere(EYE, 0.095, T(x, 0.06, -0.13) @ S(1, 1.1, 0.9), segs=10, rings=7, noise=0)
        m.sphere((0.05, 0.25, 0.35), 0.04, T(x * 1.08, 0.07, -0.21), segs=6, rings=4, noise=0)
        m.sphere((1, 1, 1), 0.02, T(x * 1.08 + 0.02, 0.1, -0.215), segs=4, rings=3, noise=0)
        base = (sd * 0.08, 0.18, -0.12)
        mid = (sd * 0.2, 0.48, -0.26)
        tip = (sd * 0.32, 0.7, -0.36)
        m.chain(SHELL_D, [base, mid, tip], [0.022, 0.016, 0.012], segs=4)
        m.sphere(BOLT, 0.05, T(*tip), segs=6, rings=4, noise=0)
    m.part("head", stage=2, at=(0, 0.2, -0.05))
    m.fin(BOLT, (0, 0, 0.05), (0, 0.18, -0.02), (0, 0.08, 0.14))
    m.fin(BOLT, (0, 0.12, 0.0), (0, 0.32, 0.12), (0, 0.1, 0.16))
    m.fin(k(BOLT, 0.85), (0, 0.06, 0.1), (0, 0.22, 0.25), (0, 0.02, 0.24))

    for sd, thigh, shin in ((-1, "hind_l", "shin_l"), (1, "hind_r", "shin_r")):
        m.part(thigh)  # a big drumstick thigh angled up and back to the knee
        knee = (sd * 0.04, 0.35, 0.4)
        m.seg(k(SHELL, 0.9), (0, 0, 0), knee, 0.16, 0.08, segs=9)
        m.sphere(k(SHELL, 0.9), 0.16, segs=9, rings=6)
        m.sphere(BOLT, 0.05, T(knee[0] + sd * 0.03, knee[1], knee[2]), segs=6, rings=4, noise=0)
        for j in range(3):  # stripes on the thigh
            t = 0.25 + 0.2 * j
            m.box(SHELL_D, (0.12 * (1 - t * 0.5), 0.015, 0.03),
                  T(knee[0] * t, knee[1] * t, knee[2] * t) @ RX(-0.85))
        m.part(shin)
        foot = (0, -0.95, -0.12)
        m.seg(k(SHELL, 0.75), (0, 0, 0), foot, 0.06, 0.045, segs=7)
        for j in range(4):  # little leg spines
            t = 0.2 + 0.18 * j
            m.seg(SHELL_D, (0, foot[1] * t, foot[2] * t + 0.03), (0, foot[1] * t + 0.03, foot[2] * t + 0.1), 0.015, 0.002, segs=4)
        m.box(BOLT, (0.08, 0.035, 0.16), T(0, -0.96, -0.2))  # springy foot

    for sd, name in ((-1, "front_l"), (1, "front_r")):
        m.part(name)
        m.chain(k(SHELL, 0.8), [(0, 0, 0), (sd * 0.08, -0.22, -0.06), (sd * 0.06, -0.43, -0.1)], [0.04, 0.035, 0.03], segs=6)
        m.sphere(BOLT, 0.035, T(sd * 0.06, -0.44, -0.12) @ S(1, 0.6, 1.4), segs=5, rings=3)

    n = 8
    rest = {"hind_l": (0, 0, 0), "hind_r": (0, 0, 0), "shin_l": (0, 0, 0), "shin_r": (0, 0, 0)}
    m.action("idle", 48, {
        "body": loop(48, n, lambda a: (sinf(a) * 2, 0, 0)),
        "head": loop(48, n, lambda a: (sinf(a * 2) * 5, sinf(a) * 14, 0)),
        "front_l": loop(48, n, lambda a: (sinf(a * 2) * 6, 0, 0)),
    }, root=loop(48, n, lambda a: (0, sinf(a * 2) * 0.01, 0)))
    for name, frames, amp in (("walk", 16, 1.0), ("run", 12, 1.4)):  # little hops
        m.action(name, frames, {
            "hind_l": loop(frames, n, lambda a, amp=amp: (-max(0, sinf(a)) * 25 * amp, 0, 0)),
            "hind_r": loop(frames, n, lambda a, amp=amp: (-max(0, sinf(a)) * 25 * amp, 0, 0)),
            "shin_l": loop(frames, n, lambda a, amp=amp: (max(0, sinf(a)) * 30 * amp, 0, 0)),
            "shin_r": loop(frames, n, lambda a, amp=amp: (max(0, sinf(a)) * 30 * amp, 0, 0)),
            "front_l": loop(frames, n, lambda a: (sinf(a) * 25, 0, 0)),
            "front_r": loop(frames, n, lambda a: (-sinf(a) * 25, 0, 0)),
            "body": loop(frames, n, lambda a: (sinf(a) * 6, 0, 0)),
            "head": loop(frames, n, lambda a: (-sinf(a) * 5, 0, 0)),
        }, root=loop(frames, n, lambda a, amp=amp: (0, max(0, sinf(a)) * 0.12 * amp, 0)))
    m.action("jump", 12, hold(12, {"hind_l": (-40, 0, 0), "hind_r": (-40, 0, 0), "shin_l": (60, 0, 0), "shin_r": (60, 0, 0),
                                   "front_l": (-30, 0, 0), "front_r": (-30, 0, 0), "body": (12, 0, 0)}))
    m.action("fall", 12, hold(12, {"hind_l": (-10, 0, 0), "hind_r": (-10, 0, 0), "shin_l": (20, 0, 0), "shin_r": (20, 0, 0),
                                   "front_l": (20, 0, 0), "front_r": (20, 0, 0), "body": (-6, 0, 0)}))
    m.action("attack", 12, {  # a quick kick with both hind legs
        "hind_l": [(0, (0, 0, 0)), (4, (15, 0, 0)), (6, (-50, 0, 0)), (12, (0, 0, 0))],
        "hind_r": [(0, (0, 0, 0)), (4, (15, 0, 0)), (6, (-50, 0, 0)), (12, (0, 0, 0))],
        "shin_l": [(0, (0, 0, 0)), (4, (-20, 0, 0)), (6, (70, 0, 0)), (12, (0, 0, 0))],
        "shin_r": [(0, (0, 0, 0)), (4, (-20, 0, 0)), (6, (70, 0, 0)), (12, (0, 0, 0))],
        "body": [(0, (0, 0, 0)), (6, (-14, 0, 0)), (12, (0, 0, 0))],
    })
    m.action("special", 16, {  # Coil Leap: crouch deep, then fling out
        "hind_l": [(0, (0, 0, 0)), (6, (20, 0, 0)), (9, (-60, 0, 0)), (16, (-30, 0, 0))],
        "hind_r": [(0, (0, 0, 0)), (6, (20, 0, 0)), (9, (-60, 0, 0)), (16, (-30, 0, 0))],
        "shin_l": [(0, (0, 0, 0)), (6, (-25, 0, 0)), (9, (85, 0, 0)), (16, (40, 0, 0))],
        "shin_r": [(0, (0, 0, 0)), (6, (-25, 0, 0)), (9, (85, 0, 0)), (16, (40, 0, 0))],
        "body": [(0, (0, 0, 0)), (6, (-10, 0, 0)), (9, (15, 0, 0)), (16, (0, 0, 0))],
    }, root=[(0, (0, 0, 0)), (6, (0, -0.12, 0)), (9, (0, 0.05, 0)), (16, (0, 0, 0))])
    m.action("hurt", 10, {"body": [(0, (0, 0, 0)), (3, (12, 0, 10)), (10, (0, 0, 0))],
                          "head": [(0, (0, 0, 0)), (3, (15, 0, 0)), (10, (0, 0, 0))]})
    m.action("dodge", 10, {"body": [(0, (0, 0, 0)), (5, (0, 0, 35)), (10, (0, 0, 0))]})
    return m

"""Abysshell (original design): a squat deep-water walker under a heavy bell-shaped dome of teal
shell, ridged like cast bronze with a bronze rim, on four stubby pillar legs, with a hooked
beak and pale glowing eyes. Stage 1 freckles the dome with glowing spots; stage 2 raises a
crown of short bronze spines."""
import math

from k64blend import Model, T, S, RX, RY, RZ, quad_anims

SHELL = (0.20, 0.42, 0.45)
SHELL_D = (0.14, 0.31, 0.34)
RIM = (0.60, 0.50, 0.32)
SKIN = (0.55, 0.60, 0.52)
SKIN_D = (0.40, 0.46, 0.40)
GLOW = (0.75, 1.00, 0.95)
BEAK = (0.35, 0.32, 0.28)

LEGS = ("leg_fl", "leg_fr", "leg_bl", "leg_br")


def k(c, f):
    return tuple(min(1.0, x * f) for x in c)


def build():
    m = Model("abysshell").glows(GLOW)
    m.bone("body", (0, 0.55, 0))
    m.bone("head", (0, 0.60, -0.85), "body")
    for name, x, z in (("leg_fl", -0.55, -0.45), ("leg_fr", 0.55, -0.45), ("leg_bl", -0.55, 0.45), ("leg_br", 0.55, 0.45)):
        m.bone(name, (x, 0.35, z), "body")

    m.part("body")
    m.sphere(SHELL, 0.85, T(0, 0.1, 0) @ S(1.0, 0.75, 1.05), segs=16, rings=9, grad=0.2)  # bell dome
    m.cyl(RIM, 0.93, 0.96, 0.18, T(0, -0.12, 0), segs=16, noise=0.1)  # bronze rim
    m.cyl(k(RIM, 0.8), 0.97, 0.97, 0.04, T(0, -0.13, 0), segs=16)
    for i in range(8):  # ridges down the dome
        a = i * math.pi / 4
        m.box(SHELL_D, (0.05, 0.3, 0.06), T(math.cos(a) * 0.72, 0.3, math.sin(a) * 0.72) @ RY(-a) @ RZ(0.6), noise=0.1)
    for i in range(8):  # rivets along the rim
        a = i * math.pi / 4 + math.pi / 8
        m.sphere(k(RIM, 1.15), 0.045, T(math.cos(a) * 0.96, -0.03, math.sin(a) * 0.96), segs=5, rings=3)
    m.sphere(SKIN, 0.6, T(0, -0.2, 0) @ S(1.1, 0.4, 1.1), segs=12, rings=6)  # underside
    m.part("body", stage=1)
    for i in range(11):  # pale glowing spots, golden-angle spread
        a = i * 2.39996
        rr = 0.2 + 0.055 * i  # spiral outwards over the dome
        y = 0.1 + 0.6375 * math.sqrt(max(0.0, 1 - (rr / 0.85) ** 2))  # on the dome surface
        tilt = math.asin(min(0.95, rr / 0.85))
        m.sphere(GLOW, 0.065, T(math.cos(a) * rr, y, math.sin(a) * rr) @ RY(-a) @ RZ(-tilt) @ S(1, 0.45, 1), segs=6, rings=4, noise=0)
    m.part("body", stage=2, at=(0, 0.75, 0))
    for i in range(3):
        m.cyl(RIM, 0.09, 0.0, 0.32, T((i - 1) * 0.22, 0, 0) @ RZ((1 - i) * 0.3), segs=6, smooth=False, noise=0.08)
        m.sphere(GLOW, 0.035, T((i - 1) * 0.22 + (1 - i) * -0.09, 0.3, 0), segs=5, rings=3, noise=0)

    m.part("head")
    m.sphere(SKIN, 0.3, S(1.0, 0.85, 1.1), segs=12, rings=8, noise=0.1)
    for j in range(3):  # wrinkled neck folds
        m.cyl(SKIN_D, 0.28 - 0.02 * j, 0.28 - 0.02 * j, 0.03, T(0, -0.05, 0.12 + 0.06 * j) @ RX(math.pi / 2), segs=10)
    m.cyl(BEAK, 0.13, 0.0, 0.22, T(0, -0.06, -0.28) @ RX(-math.pi / 2 - 0.5), segs=7)  # hooked beak
    m.cyl(k(BEAK, 0.8), 0.11, 0.0, 0.14, T(0, -0.1, -0.26) @ RX(-math.pi / 2 + 0.3), segs=6)  # lower beak
    for sd in (-1, 1):
        x = sd * 0.16
        m.sphere(SKIN_D, 0.08, T(x, 0.1, -0.18), segs=7, rings=5)  # eye ridge
        m.sphere(GLOW, 0.06, T(x, 0.1, -0.21) @ S(1, 0.9, 0.7), segs=8, rings=5, noise=0)
        m.sphere(SHELL_D, 0.025, T(x * 1.05, 0.1, -0.255), segs=5, rings=3, noise=0)
        for j in range(2):  # skin freckles
            m.sphere(SKIN_D, 0.03, T(sd * (0.12 + 0.08 * j), 0.18 - 0.05 * j, -0.05 + 0.06 * j), segs=4, rings=3)

    for i, name in enumerate(LEGS):
        m.part(name)
        m.sphere(SKIN, 0.22, S(1, 0.9, 1), segs=9, rings=6)
        m.seg(SKIN, (0, 0, 0), (0, -0.32, 0), 0.2, 0.22, segs=10)
        for j in range(2):  # scaly bands
            m.cyl(SKIN_D, 0.215 + 0.01 * j, 0.215 + 0.01 * j, 0.025, T(0, -0.1 - 0.1 * j, 0), segs=10)
        m.cyl(BEAK, 0.24, 0.24, 0.06, T(0, -0.38, 0), segs=10)  # hard foot pad
        for c in (-1, 0, 1):
            m.cyl(RIM, 0.04, 0.0, 0.09, T(c * 0.11, -0.34, -0.2) @ RX(-math.pi / 2 - 0.3), segs=4, smooth=False)

    quad_anims(m, LEGS, stride=18, bob=0.03, swim=True)
    return m

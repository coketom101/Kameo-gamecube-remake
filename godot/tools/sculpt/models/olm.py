"""Olm (original design): an old badger who looks after the Great Tree. Moss-green robe, half-moon glasses, a beard to the belt
and a staff with a living branch on it."""
from folk import *

GREY, STRIPE, COAL = (0.50, 0.50, 0.52), (0.93, 0.91, 0.86), (0.16, 0.15, 0.17)
ROBE, ROBE_D, TRIM = (0.30, 0.44, 0.24), (0.18, 0.29, 0.17), (0.84, 0.66, 0.28)
WOOD, LEAF, BLOOM, GLASS = (0.42, 0.29, 0.18), (0.46, 0.78, 0.26), (1.0, 0.72, 0.86), (0.86, 0.70, 0.30)


def build():
    m = start("olm", 13000, {ROBE: "cloth", ROBE_D: "cloth", TRIM: "metal", GLASS: "metal", WOOD: "leather", LEAF: "wet", NOSE: "wet"}, 1.0)
    body(m, GREY, STRIPE, ROBE, ROBE_D, TRIM, 1.14)
    absolute(m, "hips")
    m.blend = 0.03
    for i in range(18):  # the robe, in folds down to the feet
        a = i * math.tau / 18
        s, c = math.sin(a), -math.cos(a)
        tube(m, ROBE if i % 2 else ROBE_D, bez((s * 0.16, 0.66, c * 0.15), (s * 0.22, 0.42, c * 0.21), (s * (0.265 + 0.02 * (i % 2)), 0.12, c * 0.25), 5), [0.058, 0.062, 0.062, 0.060, 0.056, 0.048])
    m.blend = 0.008
    for i in range(26):
        a = i * math.tau / 26
        m.sphere(TRIM, 0.026, T(math.sin(a) * 0.285, 0.100, -math.cos(a) * 0.270) @ RY(-a) @ S(1.5, 0.8, 1))
        m.sphere(TRIM, 0.018, T(math.sin(a) * 0.222, 0.60, 0.0 - math.cos(a) * 0.205) @ RY(-a) @ S(1.6, 1.0, 1))
    absolute(m, "chest")  # a collar of leaves
    for r in range(2):
        for i in range(13):
            a = (i + 0.5 * r) * math.tau / 13
            s, c = math.sin(a), -math.cos(a)
            m.sphere((LEAF, (0.34, 0.62, 0.22))[(i + r) % 2], 0.070, T(s * (0.185 - 0.05 * r), 0.865 + 0.045 * r, c * (0.165 - 0.045 * r)) @ RY(-a) @ RX(0.65) @ S(0.62, 1.0, 0.22))
    absolute(m, "head")
    m.blend = 0.045
    m.sphere(STRIPE, 0.195, T(0, 1.15, 0.0) @ S(1.04, 0.95, 1.0))
    m.sphere(GREY, 0.17, T(0, 1.17, 0.06) @ S(1.08, 1.0, 0.95))
    m.sphere(STRIPE, 0.105, T(0, 1.085, -0.155) @ S(1.0, 0.78, 1.15))
    m.sphere(STRIPE, 0.060, T(0, 1.090, -0.255) @ S(1.0, 0.82, 0.9))
    m.blend = 0.020
    for sx in (-1, 1):  # the two dark stripes over the eyes
        tube(m, COAL, bez((sx * 0.050, 1.095, -0.235), (sx * 0.100, 1.23, -0.160), (sx * 0.100, 1.31, 0.05), 7), [0.018, 0.034, 0.044, 0.050, 0.050, 0.046, 0.040, 0.030])
        m.sphere(STRIPE, 0.058, T(sx * 0.110, 1.060, -0.125) @ S(1, 0.9, 1))
    m.blend = 0.008
    m.sphere(NOSE, 0.038, T(0, 1.120, -0.305) @ S(1.2, 0.85, 0.8))
    for sx in (-1, 1):  # brows like old thatch
        for i in range(4):
            spike(m, WHITE, (sx * (0.045 + 0.024 * i), 1.235, -0.180 + 0.006 * i), (sx * (0.075 + 0.050 * i), 1.265 - 0.016 * i, -0.235 + 0.02 * i), 0.016, 4)
    m.blend = 0.014
    for i in range(11):  # the beard
        x = (i - 5) / 5
        L = 0.52 - 0.22 * abs(x)
        tube(m, WHITE if i % 2 else (0.84, 0.83, 0.80), bez((x * 0.115, 1.045, -0.185 + 0.07 * abs(x)), (x * 0.150, 0.92, -0.265 + 0.05 * abs(x)), (x * 0.060, 1.02 - L, -0.315), 7), [0.028, 0.036, 0.038, 0.036, 0.032, 0.026, 0.016, 0.004])
    absolute(m, "jaw")
    m.sphere(STRIPE, 0.050, T(0, 1.040, -0.205) @ S(1.1, 0.55, 1.1))
    for s, sx in (("l", -1), ("r", 1)):
        absolute(m, "ear_" + s)
        m.blend = 0.02
        m.sphere(COAL, 0.056, T(sx * 0.150, 1.300, 0.03) @ RZ(-sx * 0.4) @ S(1, 1.05, 0.5))
        m.sphere(STRIPE, 0.034, T(sx * 0.152, 1.302, 0.006) @ RZ(-sx * 0.4) @ S(1, 1.05, 0.4))
    absolute(m, "head")
    eyes(m, (0.86, 0.56, 0.16), COAL, x=0.082, y=1.170, z=-0.186, r=0.036)
    m.blend = 0.003
    for sx in (-1, 1):  # half-moon glasses
        ring = [(sx * 0.082 + math.cos(a) * 0.050, 1.140 + math.sin(a) * 0.036, -0.222 + abs(math.cos(a) * 0.5 + sx * 0.5) * 0.012) for a in [math.pi + i * math.pi / 8 for i in range(9)]]
        tube(m, GLASS, ring + [ring[0]], [0.0065] * 10)
        tube(m, GLASS, [(sx * 0.132, 1.140, -0.215), (sx * 0.195, 1.185, -0.02)], [0.0055, 0.0055])
    tube(m, GLASS, [(-0.032, 1.140, -0.224), (0, 1.150, -0.236), (0.032, 1.140, -0.224)], [0.0065] * 3)
    absolute(m, "hand_r")  # the staff
    m.blend = 0.010
    X = 0.335
    pole = [(X + 0.012 * math.sin(i * 1.9), -0.20 + i * 0.19, -0.075 + 0.010 * math.cos(i * 1.3)) for i in range(10)]
    tube(m, WOOD, pole, [0.022, 0.024, 0.022, 0.025, 0.026, 0.024, 0.026, 0.028, 0.030, 0.026])
    top = pole[-1]
    tube(m, WOOD, bez(top, (X + 0.14, top[1] + 0.10, -0.075), (X + 0.03, top[1] + 0.23, -0.075), 7), [0.026, 0.024, 0.022, 0.020, 0.018, 0.015, 0.012, 0.006])
    tube(m, WOOD, bez(top, (X - 0.11, top[1] + 0.06, -0.075), (X - 0.07, top[1] + 0.17, -0.075), 5), [0.020, 0.018, 0.015, 0.012, 0.009, 0.005])
    m.blend = 0.004
    for i, (dx, dy) in enumerate(((0.105, 0.09), (0.085, 0.17), (0.02, 0.24), (-0.085, 0.10), (-0.07, 0.19), (0.13, 0.03))):
        m.sphere(LEAF, 0.050, T(X + dx, top[1] + dy, -0.075 + 0.02 * (i % 2)) @ RZ(0.7 * i) @ S(1.1, 0.5, 0.20))
    m.force_clay = False
    m.glows(BLOOM)
    m.sphere(BLOOM, 0.040, T(X + 0.010, top[1] + 0.11, -0.075))
    clips(m, tool=True, stoop=9, lively=0.7)
    return m

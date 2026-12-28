"""Grumble (original design): the village smith, a mole as wide as he is tall. Leather apron, brass goggles, shovel hands and a
hammer he likes better than most people."""
from folk import *

FUR, FUR_L, SKIN = (0.23, 0.21, 0.27), (0.36, 0.33, 0.40), (0.95, 0.64, 0.60)
SHIRT, TROUSERS, LEATHER, LEATHER_D = (0.66, 0.30, 0.20), (0.30, 0.31, 0.38), (0.50, 0.32, 0.18), (0.32, 0.19, 0.11)
BRASS, GLASS, IRON, WOOD, BOOT = (0.88, 0.64, 0.24), (1.0, 0.62, 0.22), (0.36, 0.38, 0.43), (0.55, 0.38, 0.22), (0.24, 0.16, 0.12)


def build():
    m = start("grumble", 13000, {SHIRT: "cloth", TROUSERS: "cloth", LEATHER: "leather", LEATHER_D: "leather", BOOT: "leather", WOOD: "leather", BRASS: "metal", IRON: "metal", SKIN: "wet"}, 1.15)
    body(m, FUR, FUR_L, SHIRT, TROUSERS, BRASS, 1.38, boots=BOOT, cuff=LEATHER_D)
    apron(m, LEATHER, LEATHER_D, 1.50, 0.22)
    absolute(m, "chest")
    m.blend = 0.006
    for sx in (-1, 1):
        tube(m, LEATHER_D, bez((sx * 0.12, 0.84, -0.165), (sx * 0.17, 0.97, -0.02), (sx * 0.05, 0.86, 0.19), 7), [0.022] * 8)
        m.sphere(BRASS, 0.026, T(sx * 0.120, 0.835, -0.195) @ S(1, 1, 0.5))
    absolute(m, "hips")
    m.sphere(BRASS, 0.050, T(0, 0.575, -0.290) @ S(1.2, 0.9, 0.4))
    for x, L in ((-0.15, 0.13), (-0.20, 0.10)):  # tongs in the belt
        tube(m, IRON, [(x, 0.58, -0.245), (x - 0.02, 0.58 - L, -0.285)], [0.012, 0.010])
    for s, sx in (("l", -1), ("r", 1)):  # digging hands
        absolute(m, "hand_" + s)
        m.blend = 0.02
        m.sphere(SKIN, 0.082, T(sx * 0.365, 0.475, -0.060) @ S(0.62, 1.05, 1.05))
        m.blend = 0.008
        for i in range(4):
            z = -0.115 + i * 0.038
            spike(m, WHITE, (sx * 0.365, 0.405, z), (sx * 0.355, 0.320 + 0.012 * abs(i - 1.5), z - 0.022), 0.019, 4)
    absolute(m, "head")
    m.blend = 0.05
    m.sphere(FUR, 0.215, T(0, 1.110, 0.02) @ S(1.10, 0.95, 1.0))
    m.sphere(FUR, 0.16, T(0, 1.00, 0.0) @ S(1.30, 0.7, 1.0))
    m.sphere(FUR_L, 0.115, T(0, 1.070, -0.150) @ S(1.12, 0.80, 1.05))
    tube(m, FUR_L, [(0, 1.095, -0.17), (0, 1.100, -0.27)], [0.075, 0.052])
    tube(m, SKIN, bez((0, 1.100, -0.25), (0, 1.110, -0.33), (0, 1.135, -0.395), 5), [0.050, 0.046, 0.041, 0.036, 0.031, 0.026])
    m.blend = 0.010
    m.sphere(SKIN, 0.030, T(0, 1.138, -0.402) @ S(1.25, 0.95, 0.8))
    for sx in (-1, 1):
        m.sphere(DARK, 0.007, T(sx * 0.013, 1.140, -0.425))
        for i in range(4):  # a moustache like a broom
            tube(m, WHITE if i % 2 else (0.72, 0.70, 0.72), bez((sx * (0.018 + 0.016 * i), 1.050, -0.292 + 0.010 * i), (sx * (0.10 + 0.02 * i), 1.055 - 0.02 * i, -0.300 + 0.02 * i), (sx * (0.185 - 0.012 * i), 0.985 - 0.018 * i, -0.215 + 0.01 * i), 5), [0.020, 0.024, 0.024, 0.020, 0.013, 0.003])
        m.blend = 0.02
        m.sphere(FUR_L, 0.060, T(sx * 0.11, 1.225, -0.135) @ RZ(-sx * 0.45) @ S(1.3, 0.42, 0.7))  # heavy brows
    absolute(m, "jaw")
    m.blend = 0.012
    m.sphere(FUR_L, 0.055, T(0, 1.005, -0.190) @ S(1.3, 0.5, 1.0))
    for s, sx in (("l", -1), ("r", 1)):
        absolute(m, "ear_" + s)
        m.blend = 0.02
        m.sphere(SKIN, 0.034, T(sx * 0.225, 1.165, 0.03) @ S(0.6, 1, 0.8))
    absolute(m, "head")
    eyes(m, (0.30, 0.20, 0.14), FUR, x=0.092, y=1.160, z=-0.186, r=0.026)
    m.blend = 0.008  # goggles pushed up on his forehead
    strap = [(math.sin(a) * 0.238, 1.225 + 0.050 * math.cos(a), 0.02 - math.cos(a) * 0.205) for a in [i * math.tau / 26 for i in range(27)]]
    tube(m, LEATHER_D, strap, [0.018] * 27)
    m.glows(GLASS)
    for sx in (-1, 1):
        X = T(sx * 0.075, 1.275, -0.165) @ RX(-0.45) @ RY(-sx * 0.25)
        ring = [tuple((X @ T(math.sin(a) * 0.056, math.cos(a) * 0.056, -0.020)).translation) for a in [i * math.tau / 14 for i in range(15)]]
        m.sphere(BRASS, 0.058, X @ S(1, 1, 0.5))
        tube(m, BRASS, ring, [0.014] * 15)
        m.force_clay = False
        m.sphere(GLASS, 0.046, X @ T(0, 0, -0.026) @ S(1, 1, 0.35))
        m.force_clay = True
    absolute(m, "hand_r")  # the hammer
    m.blend = 0.008
    tube(m, WOOD, [(0.372, 0.47, 0.10), (0.372, 0.455, -0.34)], [0.021, 0.024])
    m.box(IRON, (0.062, 0.115, 0.062), T(0.372, 0.452, -0.345))
    m.sphere(BRASS, 0.030, T(0.372, 0.47, 0.10))
    clips(m, stoop=4, lively=0.6)
    return m

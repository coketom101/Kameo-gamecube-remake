"""Stillstone (original design): one of the city's stone watchmen, woken by the blight. A hooded figure carved from one block,
with a cracked face, a broken wing and hands like hammers. Moss and dim light have got into the cracks."""
import math

import moves
from k64blend import Model, T, S, RX, RY, RZ
from quad import absolute, spike, tube, bez

STONE = (0.56, 0.58, 0.60)
STONE_L = (0.74, 0.75, 0.74)
STONE_D = (0.33, 0.35, 0.40)
MOSS = (0.36, 0.47, 0.24)
DARK = (0.05, 0.06, 0.09)
GLOW = (0.55, 0.82, 1.0)


def build():
    m = Model("stillstone").glows(GLOW)
    m.TRIS, m.PAINT, m.RAGGED, m.SCALE, m.SKIN = 13000, 0.006, 0.03, 1.5, 0.03
    m.surf = {MOSS: "fur", "*": "stone"}
    m.force_clay = True
    m.bone("hips", (0, 0.72, 0.02))
    m.bone("spine", (0, 0.84, 0.02), "hips")
    m.bone("chest", (0, 1.08, 0.0), "spine")
    m.bone("head", (0, 1.42, -0.08), "chest")
    m.bone("jaw", (0, 1.50, -0.20), "head")
    for s, x in (("l", -1), ("r", 1)):
        m.bone("arm_" + s, (x * 0.36, 1.30, 0), "chest")
        m.bone("fore_" + s, (x * 0.48, 0.96, 0.0), "arm_" + s)
        m.bone("hand_" + s, (x * 0.50, 0.64, -0.06), "fore_" + s)
        m.bone("leg_" + s, (x * 0.17, 0.70, 0.02), "hips")
        m.bone("shin_" + s, (x * 0.19, 0.40, 0), "leg_" + s)
        m.bone("foot_" + s, (x * 0.20, 0.10, 0.03), "shin_" + s)
    absolute(m, "hips")
    m.blend = 0.03
    m.box(STONE, (0.26, 0.13, 0.19), T(0, 0.76, 0.02))
    for i in range(9):  # the carved folds of a tunic
        a = (i - 4) * 0.42
        m.blend = 0.012
        m.limb(STONE_L if i % 2 else STONE, (math.sin(a) * 0.23, 0.78, -math.cos(a) * 0.17), (math.sin(a) * 0.29, 0.50 + 0.02 * (i % 3), -math.cos(a) * 0.23), 0.045, 0.056)
        m.limb(STONE_D if i % 2 else STONE, (math.sin(a) * 0.23, 0.78, 0.04 + math.cos(a) * 0.15), (math.sin(a) * 0.29, 0.48 + 0.02 * (i % 2), 0.05 + math.cos(a) * 0.21), 0.045, 0.056)
    absolute(m, "spine")
    m.blend = 0.03
    m.box(STONE, (0.24, 0.17, 0.17), T(0, 0.96, 0.01))
    m.box(STONE_L, (0.27, 0.035, 0.20), T(0, 0.845, 0.01))
    absolute(m, "chest")
    m.box(STONE, (0.33, 0.21, 0.22), T(0, 1.20, 0.0) @ RX(-0.06))
    m.sphere(STONE_L, 0.17, T(0, 1.18, -0.17) @ S(1.25, 1.0, 0.5))
    m.blend = 0.01
    m.sphere(STONE_D, 0.075, T(0, 1.20, -0.262) @ S(1, 1, 0.4))
    for i in range(8):  # a sun disc on the breast
        a = i * math.pi / 4
        m.limb(STONE_L, (math.sin(a) * 0.085, 1.20 + math.cos(a) * 0.085, -0.250), (math.sin(a) * 0.135, 1.20 + math.cos(a) * 0.135, -0.238), 0.016, 0.010)
    m.blend = 0.03
    for sx in (-1, 1):
        m.box(STONE, (0.14, 0.085, 0.17), T(sx * 0.37, 1.37, 0.0) @ RZ(sx * -0.22))
        m.sphere(MOSS, 0.12, T(sx * 0.35, 1.445, 0.02) @ S(1.2, 0.30, 1.1))
    # one whole wing and one broken stump
    for sx, n in ((-1, 6), (1, 3)):
        m.blend = 0.010
        for k in range(n):
            a = 0.25 + k * 0.23
            L = 0.80 - 0.07 * k if sx < 0 else 0.34 - 0.05 * k
            b = (sx * (0.13 + 0.03 * k), 1.38 - 0.06 * k, 0.20)
            m.box(STONE_L if k % 2 else STONE, (0.062, L * 0.5, 0.026), T(*b) @ RZ(-sx * a) @ T(0, L * 0.5, 0.05) @ RX(0.16))
        m.blend = 0.03
        m.sphere(STONE, 0.12, T(sx * 0.14, 1.30, 0.19) @ S(0.9, 1.4, 0.7))
    absolute(m, "head")
    m.blend = 0.03
    m.sphere(STONE, 0.225, T(0, 1.61, -0.04) @ S(0.98, 1.10, 1.06))          # hood
    spike(m, STONE, (0, 1.78, 0.03), (0, 1.88, 0.24), 0.12, n=5, bend=(0, 0.05, 0))
    m.sphere(STONE_D, 0.155, T(0, 1.585, -0.165) @ S(0.92, 1.15, 0.72))
    m.blend = 0.012
    m.sphere(STONE_L, 0.135, T(0, 1.575, -0.185) @ S(0.86, 1.18, 0.70))     # face
    m.box(STONE_L, (0.018, 0.050, 0.026), T(0, 1.575, -0.285) @ RX(-0.15))
    m.box(STONE_L, (0.085, 0.016, 0.022), T(0, 1.640, -0.268))
    m.sphere(STONE_D, 0.040, T(0, 1.495, -0.272) @ S(1.0, 0.16, 0.5))
    m.blend = 0.004
    for sx in (-1, 1):
        m.sphere(DARK, 0.036, T(sx * 0.050, 1.606, -0.262) @ S(1.15, 0.72, 0.6))
    m.limb(DARK, (0.085, 1.69, -0.225), (0.050, 1.60, -0.278), 0.006, 0.007)   # the crack
    m.limb(DARK, (0.050, 1.60, -0.278), (0.075, 1.52, -0.262), 0.007, 0.005)
    m.blend = 0.03
    m.sphere(MOSS, 0.13, T(-0.05, 1.835, -0.01) @ S(1.1, 0.30, 1.2))
    m.force_clay = False
    for sx in (-1, 1):
        m.sphere(GLOW, 0.021, T(sx * 0.050, 1.606, -0.282) @ S(1.2, 0.72, 0.5), segs=10, rings=6)
    absolute(m, "chest")
    m.sphere(GLOW, 0.040, T(0, 1.20, -0.288) @ S(1, 1, 0.35), segs=12, rings=6)
    m.force_clay = True
    for s, x in (("l", -1), ("r", 1)):
        absolute(m, "arm_" + s)
        m.blend = 0.025
        m.limb(STONE, (x * 0.38, 1.32, 0), (x * 0.48, 1.00, 0.0), 0.105, 0.085)
        m.box(STONE_L, (0.10, 0.035, 0.10), T(x * 0.44, 1.14, 0) @ RZ(x * 0.30))
        absolute(m, "fore_" + s)
        m.limb(STONE_D, (x * 0.48, 0.97, 0), (x * 0.49, 0.90, -0.01), 0.075, 0.08)
        m.box(STONE, (0.105, 0.14, 0.105), T(x * 0.50, 0.78, -0.03) @ RX(0.12))
        m.box(STONE_L, (0.120, 0.028, 0.120), T(x * 0.50, 0.885, -0.015) @ RX(0.12))
        absolute(m, "hand_" + s)
        m.box(STONE_L, (0.125, 0.115, 0.125), T(x * 0.50, 0.55, -0.07))
        m.blend = 0.008
        for k in range(4):
            m.box(STONE, (0.027, 0.070, 0.035), T(x * 0.50 + (k - 1.5) * 0.060, 0.500, -0.185))
        absolute(m, "leg_" + s)
        m.blend = 0.025
        m.limb(STONE_D, (x * 0.17, 0.68, 0.02), (x * 0.19, 0.42, 0), 0.105, 0.085)
        absolute(m, "shin_" + s)
        m.box(STONE, (0.095, 0.15, 0.10), T(x * 0.195, 0.26, 0.01))
        m.box(STONE_L, (0.105, 0.030, 0.115), T(x * 0.195, 0.385, 0.0))
        absolute(m, "foot_" + s)
        m.box(STONE, (0.115, 0.062, 0.175), T(x * 0.20, 0.065, -0.05))
        m.sphere(MOSS, 0.085, T(x * 0.21, 0.135, -0.09) @ S(1.1, 0.25, 1.2))
    moves.two(m, stride=22, run=32, heavy=0.9)
    # standing still, exactly as it was carved: arms raised to hold a lamp that is long gone
    m.action("stand", 12, {b: [(0, v), (12, v)] for b, v in {"arm_l": (-66, 0, -10), "arm_r": (-66, 0, 10), "fore_l": (-46, 0, 0), "fore_r": (-46, 0, 0), "head": (-14, 0, 0)}.items()})
    return m

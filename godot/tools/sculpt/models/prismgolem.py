"""Prism Golem (original design): a hill of slate held together by the crystals growing through it. It is the second boss
of the glade, and Fenna's heaviest form once it is beaten. Its crystals take the colour of its shell in the game."""
import math

import moves
from k64blend import Model, T, S, RX, RY, RZ
from quad import absolute, spike, tube, bez

SLATE, SLATE_L, SLATE_D, MOSS = (0.36, 0.38, 0.46), (0.54, 0.56, 0.63), (0.20, 0.21, 0.28), (0.32, 0.46, 0.20)
CRY = (0.80, 0.86, 1.0)
DARK = (0.06, 0.06, 0.10)


def build():
    m = Model("prismgolem")
    m.TRIS, m.PAINT, m.RAGGED, m.SCALE, m.SKIN = 17000, 0.007, 0.03, 1.8, 0.05
    m.surf = {MOSS: "cloth", "*": "stone"}
    m.force_clay = True
    m.glows(CRY)
    m.bone("hips", (0, 1.02, 0.06))
    m.bone("spine", (0, 1.18, 0.05), "hips")
    m.bone("chest", (0, 1.50, 0.02), "spine")
    m.bone("head", (0, 2.02, -0.34), "chest")
    m.bone("jaw", (0, 1.92, -0.46), "head")
    for s, x in (("l", -1), ("r", 1)):
        m.bone("arm_" + s, (x * 0.74, 1.94, -0.02), "chest")
        m.bone("fore_" + s, (x * 0.98, 1.34, -0.04), "arm_" + s)
        m.bone("hand_" + s, (x * 1.04, 0.80, -0.10), "fore_" + s)
        m.bone("leg_" + s, (x * 0.32, 0.98, 0.06), "hips")
        m.bone("shin_" + s, (x * 0.38, 0.54, 0.02), "leg_" + s)
        m.bone("foot_" + s, (x * 0.40, 0.16, 0.06), "shin_" + s)

    def slab(c, half, x, y, z, rx=0.0, ry=0.0, rz=0.0):
        m.box(c, half, T(x, y, z) @ RZ(rz) @ RY(ry) @ RX(rx))
    absolute(m, "hips")
    m.blend = 0.05
    slab(SLATE, (0.36, 0.20, 0.26), 0, 1.00, 0.06)
    slab(SLATE_D, (0.20, 0.20, 0.08), 0, 0.84, -0.20, 0.15)
    absolute(m, "spine")
    slab(SLATE_D, (0.32, 0.20, 0.24), 0, 1.26, 0.04)
    absolute(m, "chest")
    m.blend = 0.07
    m.sphere(SLATE, 0.62, T(0, 1.72, 0.04) @ S(1.22, 0.92, 0.86))
    m.blend = 0.02
    for sx in (-1, 1):  # plates that shift over one another
        slab(SLATE_L, (0.27, 0.19, 0.10), sx * 0.29, 1.78, -0.46, 0.22, sx * 0.28, sx * -0.08)
        slab(SLATE, (0.23, 0.13, 0.09), sx * 0.25, 1.46, -0.42, -0.10, sx * 0.26, sx * 0.12)
        slab(SLATE, (0.30, 0.12, 0.30), sx * 0.44, 2.10, 0.06, 0.1, 0, sx * -0.34)
        slab(SLATE_D, (0.28, 0.32, 0.10), sx * 0.28, 1.72, 0.52, -0.12, sx * -0.3, 0)
    slab(SLATE_L, (0.34, 0.09, 0.26), 0, 2.20, 0.12, 0.12)
    m.blend = 0.04
    for x, z, r in ((-0.52, 0.10, 0.20), (0.10, 0.18, 0.22), (0.50, 0.02, 0.17)):
        m.sphere(MOSS, r, T(x, 2.24 - abs(x) * 0.12, z) @ S(1.3, 0.34, 1.1))
    absolute(m, "head")
    m.blend = 0.05
    m.sphere(SLATE, 0.29, T(0, 2.06, -0.50) @ S(1.0, 0.86, 0.95))
    m.blend = 0.018
    slab(SLATE_L, (0.27, 0.085, 0.13), 0, 2.21, -0.62, -0.28)
    slab(SLATE_D, (0.24, 0.07, 0.06), 0, 2.085, -0.745)
    m.sphere(DARK, 0.21, T(0, 2.075, -0.70) @ S(1.0, 0.30, 0.6))
    for sx in (-1, 1):
        slab(SLATE, (0.08, 0.17, 0.13), sx * 0.27, 2.02, -0.54, 0, sx * 0.3, sx * 0.12)
        spike(m, SLATE_L, (sx * 0.24, 2.22, -0.46), (sx * 0.50, 2.46, -0.36), 0.10, bend=(sx * 0.05, -0.02, 0))
    absolute(m, "jaw")
    slab(SLATE_L, (0.24, 0.10, 0.16), 0, 1.86, -0.62, 0.1)
    for i in range(4):
        slab(SLATE_D, (0.04, 0.05, 0.04), (i - 1.5) * 0.11, 1.97, -0.745)
    for s, x in (("l", -1), ("r", 1)):
        absolute(m, "arm_" + s)
        m.blend = 0.05
        m.sphere(SLATE, 0.34, T(x * 0.82, 1.98, -0.02) @ S(1.0, 0.95, 1.0))
        m.seg(SLATE, (x * 0.84, 1.90, -0.02), (x * 0.98, 1.36, -0.04), 0.23, 0.19)
        m.blend = 0.015
        for k in range(3):
            slab((SLATE_L, SLATE, SLATE_D)[k], (0.20 - 0.02 * k, 0.07, 0.27 - 0.03 * k), x * (0.80 + 0.13 * k), 2.24 - 0.12 * k * k * 0.7 - 0.05 * k, -0.02, 0, 0, -x * (0.18 + 0.38 * k))
        absolute(m, "fore_" + s)
        m.blend = 0.04
        m.seg(SLATE, (x * 0.98, 1.34, -0.04), (x * 1.04, 0.84, -0.10), 0.20, 0.30)
        m.blend = 0.015
        slab(SLATE_L, (0.09, 0.25, 0.22), x * 1.29, 1.04, -0.08, 0, 0, x * 0.10)
        slab(SLATE, (0.20, 0.24, 0.08), x * 1.03, 1.04, -0.36, -0.1)
        absolute(m, "hand_" + s)
        m.blend = 0.05
        m.sphere(SLATE, 0.32, T(x * 1.04, 0.62, -0.12) @ S(0.95, 0.95, 1.05))
        m.blend = 0.015
        for k in range(4):
            slab(SLATE_L if k % 2 else SLATE, (0.075, 0.15, 0.11), x * 1.04 + (k - 1.5) * 0.155, 0.50, -0.38, 0.12, 0, 0)
        slab(SLATE_D, (0.09, 0.16, 0.10), x * 0.74, 0.58, -0.26, 0.1, 0, x * 0.3)
        absolute(m, "leg_" + s)
        m.blend = 0.05
        m.seg(SLATE, (x * 0.32, 0.98, 0.06), (x * 0.38, 0.56, 0.02), 0.25, 0.20)
        m.blend = 0.015
        slab(SLATE_L, (0.17, 0.12, 0.07), x * 0.38, 0.62, -0.18, 0.12)
        absolute(m, "shin_" + s)
        m.blend = 0.04
        m.seg(SLATE_D, (x * 0.38, 0.54, 0.02), (x * 0.40, 0.20, 0.06), 0.19, 0.24)
        absolute(m, "foot_" + s)
        m.blend = 0.03
        slab(SLATE, (0.25, 0.13, 0.31), x * 0.41, 0.135, -0.04)
        for k in range(3):
            slab(SLATE_L, (0.075, 0.09, 0.08), x * 0.41 + (k - 1) * 0.165, 0.09, -0.36)
    # crystals: faceted, never blended into the rock
    m.force_clay = False

    def shard(bone, p, d, r, h, stage=0):
        absolute(m, bone, stage)
        l = math.sqrt(sum(q * q for q in d))
        d = [q / l for q in d]
        at = lambda k: tuple(p[i] + d[i] * h * k for i in range(3))
        m.seg(CRY, at(-0.15), at(0.62), r * 0.82, r, segs=6, smooth=False)
        m.seg(CRY, at(0.62), at(1.0), r, 0.004, segs=6, smooth=False)
    for sx in (-1, 1):
        s = "l" if sx < 0 else "r"
        m.sphere(CRY, 0.052, T(sx * 0.095, 2.085, -0.80) @ RZ(sx * 0.25) @ S(1.5, 0.75, 0.6))
        shard("chest", (sx * 0.36, 2.05, 0.38), (sx * 0.5, 1.0, 0.55), 0.13, 0.62)
        shard("chest", (sx * 0.16, 2.00, 0.48), (sx * 0.1, 0.9, 0.75), 0.15, 0.80)
        shard("chest", (sx * 0.52, 1.80, 0.42), (sx * 0.9, 0.5, 0.65), 0.09, 0.46)
        shard("arm_" + s, (sx * 0.98, 2.10, 0.12), (sx * 0.8, 0.9, 0.2), 0.10, 0.46)
        shard("arm_" + s, (sx * 1.06, 1.98, -0.10), (sx * 1.0, 0.35, -0.1), 0.075, 0.34)
        shard("fore_" + s, (sx * 1.14, 1.14, 0.20), (sx * 0.35, 0.55, 0.9), 0.085, 0.42)
        shard("fore_" + s, (sx * 1.02, 0.98, 0.24), (sx * 0.05, 0.25, 1.0), 0.07, 0.34)
        shard("leg_" + s, (sx * 0.52, 0.82, 0.06), (sx * 1.0, 0.5, 0.1), 0.06, 0.26)
        for k in range(3):  # stage 1: longer back crystals
            shard("chest", (sx * (0.10 + 0.20 * k), 2.10 - 0.10 * k, 0.36), (sx * 0.35 * k, 1.0, 0.35), 0.10, 0.95 - 0.16 * k, 1)
        for k in range(3):  # stage 2: a crown and gauntlets
            shard("head", (sx * (0.05 + 0.09 * k), 2.26, -0.50 + 0.05 * k), (sx * 0.38 * k, 1.0, 0.12), 0.055, 0.44 - 0.07 * k, 2)
            shard("hand_" + s, (sx * 1.04 + (k - 1) * 0.17, 0.74, -0.36), ((k - 1) * 0.2, 0.55, -0.9), 0.065, 0.32, 2)
    for k in range(5):  # the heart in its chest
        a = k * 2 * math.pi / 5
        shard("chest", (math.sin(a) * 0.05, 1.63 + math.cos(a) * 0.05, -0.46), (math.sin(a) * 0.55, math.cos(a) * 0.55, -1.0), 0.055, 0.24)
    m.cur_stage = 0
    m.force_clay = True
    moves.two(m, stride=22, run=34, heavy=1.4)
    return m

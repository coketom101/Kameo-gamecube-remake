"""Thornguard (original design): an acorn that grew up angry. A nutshell body in bark plates, an acorn-cap helmet, a round
shield cut from a stump and a knotted root for a club. The biggest soldier of the blight."""
import math

import moves
from k64blend import Model, T, S, RX, RY, RZ
from quad import absolute, spike, tube, bez

NUT, NUT_L, CAP, CAP_D = (0.55, 0.32, 0.13), (0.76, 0.52, 0.24), (0.34, 0.22, 0.12), (0.20, 0.13, 0.08)
BARK, BARK_D, LEAF, WOOD = (0.38, 0.28, 0.20), (0.22, 0.16, 0.12), (0.36, 0.56, 0.18), (0.80, 0.62, 0.38)
THORN, SAP, DARK, IRON = (0.90, 0.80, 0.58), (1.0, 0.62, 0.16), (0.06, 0.03, 0.03), (0.30, 0.31, 0.34)


def build():
    m = Model("thornguard")
    m.TRIS, m.PAINT, m.RAGGED, m.SCALE, m.SKIN = 15000, 0.006, 0.03, 1.5, 0.045
    m.surf = {THORN: "horn", NUT: "wet", NUT_L: "wet", IRON: "metal", LEAF: "cloth", "*": "stone"}
    m.force_clay = True
    m.glows(SAP)
    m.bone("hips", (0, 0.80, 0.02))
    m.bone("spine", (0, 0.92, 0.02), "hips")
    m.bone("chest", (0, 1.20, 0), "spine")
    m.bone("head", (0, 1.62, -0.06), "chest")
    m.bone("jaw", (0, 1.58, -0.20), "head")
    for s, x in (("l", -1), ("r", 1)):
        m.bone("arm_" + s, (x * 0.52, 1.46, 0), "chest")
        m.bone("fore_" + s, (x * 0.68, 1.06, -0.02), "arm_" + s)
        m.bone("hand_" + s, (x * 0.72, 0.74, -0.08), "fore_" + s)
        m.bone("leg_" + s, (x * 0.22, 0.78, 0.02), "hips")
        m.bone("shin_" + s, (x * 0.26, 0.44, 0), "leg_" + s)
        m.bone("foot_" + s, (x * 0.27, 0.12, 0.04), "shin_" + s)
    absolute(m, "hips")
    m.blend = 0.05
    m.sphere(NUT, 0.36, T(0, 0.86, 0.02) @ S(1.05, 0.62, 0.95))
    m.blend = 0.012
    for i in range(8):  # skirt of bark plates
        a = (i + 0.5) * math.pi / 4
        m.box(BARK if i % 2 else BARK_D, (0.135, 0.15, 0.035), T(math.sin(a) * 0.35, 0.72, 0.02 - math.cos(a) * 0.33) @ RY(-a) @ RX(-0.22))
    absolute(m, "spine")
    m.blend = 0.06
    m.sphere(NUT, 0.46, T(0, 1.10, 0.0) @ S(1.0, 0.95, 0.92))
    absolute(m, "chest")
    m.sphere(NUT, 0.50, T(0, 1.32, 0.0) @ S(1.04, 0.72, 0.92))
    m.sphere(NUT_L, 0.34, T(0, 1.14, -0.20) @ S(0.95, 1.05, 0.72))
    m.blend = 0.012
    for i in range(3):
        m.box(BARK, (0.27 - 0.03 * i, 0.075, 0.05), T(0, 1.42 - 0.17 * i, -0.44 + 0.015 * i) @ RX(0.18 - 0.16 * i))
    for sx in (-1, 1):
        m.box(BARK_D, (0.12, 0.26, 0.05), T(sx * 0.27, 1.24, 0.38) @ RY(-sx * 0.5) @ RX(-0.1))
        tube(m, CAP_D, [(sx * 0.42, 1.52, -0.12), (sx * 0.26, 1.36, -0.46), (0, 1.10, -0.50)], [0.035, 0.035, 0.03])
    m.sphere(IRON, 0.075, T(0, 1.10, -0.52) @ S(1, 1, 0.5))
    absolute(m, "head")
    m.blend = 0.04
    m.sphere(NUT_L, 0.27, T(0, 1.70, -0.10) @ S(1.0, 1.0, 0.98))
    m.sphere(DARK, 0.20, T(0, 1.72, -0.25) @ S(1.02, 0.30, 0.62))
    m.blend = 0.014
    m.sphere(CAP, 0.36, T(0, 1.86, -0.06) @ S(1.08, 0.62, 1.06))
    for r in range(4):  # rows of overlapping scales on the cap
        n = 14 - r * 3
        for i in range(n):
            a = i * 2 * math.pi / n + r * 0.3
            q = 0.375 * math.cos(r * 0.36)
            m.sphere(CAP if (i + r) % 2 else CAP_D, 0.085, T(math.sin(a) * q * 1.04, 1.83 + 0.215 * math.sin(r * 0.42), -0.06 + math.cos(a) * q) @ RY(a) @ RX(0.5 + r * 0.25) @ S(0.95, 0.40, 1))
    tube(m, BARK, bez((0, 2.06, -0.06), (0, 2.22, -0.06), (0.05, 2.34, 0.08), 5), [0.07, 0.055, 0.05, 0.05, 0.055, 0.06])
    for sx in (-1, 1):
        spike(m, THORN, (sx * 0.30, 1.88, -0.10), (sx * 0.64, 2.12, -0.20), 0.085, bend=(sx * 0.07, -0.07, 0))
        spike(m, THORN, (sx * 0.33, 1.80, 0.10), (sx * 0.58, 1.88, 0.24), 0.055, bend=(sx * 0.03, -0.03, 0))
    absolute(m, "jaw")
    m.sphere(NUT, 0.20, T(0, 1.54, -0.18) @ S(1.1, 0.5, 0.95))
    for sx in (-1, 1):
        spike(m, THORN, (sx * 0.13, 1.58, -0.33), (sx * 0.16, 1.73, -0.40), 0.045, n=4)
    m.force_clay = False
    absolute(m, "head")
    for sx in (-1, 1):
        m.sphere(SAP, 0.046, T(sx * 0.095, 1.725, -0.355) @ RZ(-sx * 0.35) @ S(1.35, 0.72, 0.5))
    m.force_clay = True
    for s, x in (("l", -1), ("r", 1)):
        absolute(m, "arm_" + s)
        m.blend = 0.04
        m.seg(NUT, (x * 0.50, 1.46, 0), (x * 0.68, 1.08, -0.02), 0.155, 0.125)
        m.blend = 0.012
        m.sphere(BARK, 0.24, T(x * 0.58, 1.53, 0) @ RZ(-x * 0.35) @ S(1.05, 0.62, 1.05))
        m.sphere(BARK_D, 0.20, T(x * 0.66, 1.40, 0) @ RZ(-x * 0.6) @ S(1.0, 0.45, 1.05))
        spike(m, THORN, (x * 0.62, 1.64, 0), (x * 0.80, 1.90, 0.02), 0.07)
        absolute(m, "fore_" + s)
        m.blend = 0.03
        m.seg(NUT, (x * 0.68, 1.06, -0.02), (x * 0.72, 0.78, -0.08), 0.125, 0.135)
        m.blend = 0.012
        m.cyl(BARK, 0.165, 0.150, 0.20, T(x * 0.695, 0.83, -0.055))
        absolute(m, "hand_" + s)
        m.blend = 0.03
        m.sphere(NUT_L, 0.145, T(x * 0.72, 0.70, -0.10))
        for k in range(3):
            m.sphere(NUT_L, 0.062, T(x * 0.72 + (k - 1) * 0.085, 0.655, -0.21) @ S(1, 1.2, 1))
        absolute(m, "leg_" + s)
        m.blend = 0.04
        m.seg(NUT, (x * 0.22, 0.78, 0.02), (x * 0.26, 0.45, 0), 0.165, 0.125)
        absolute(m, "shin_" + s)
        m.seg(BARK, (x * 0.26, 0.44, 0), (x * 0.27, 0.16, 0.03), 0.135, 0.150)
        m.blend = 0.012
        m.sphere(BARK_D, 0.12, T(x * 0.26, 0.47, -0.11) @ S(1, 0.85, 0.6))
        absolute(m, "foot_" + s)
        m.blend = 0.03
        m.sphere(BARK_D, 0.17, T(x * 0.28, 0.09, -0.06) @ S(1.0, 0.62, 1.5))
        for k in (-1, 1):
            spike(m, THORN, (x * 0.28 + k * 0.07, 0.08, -0.26), (x * 0.28 + k * 0.09, 0.04, -0.40), 0.045, n=4)
    # the shield: a slice of stump with rings, a rim of bark and a boss of sap
    absolute(m, "fore_l")
    m.blend = 0.006
    C = T(-0.86, 0.98, -0.16) @ RY(0.45)
    m.cyl(BARK_D, 0.47, 0.47, 0.10, C @ RX(math.pi / 2) @ T(0, -0.05, 0), segs=20)
    m.cyl(WOOD, 0.41, 0.41, 0.05, C @ RX(math.pi / 2) @ T(0, 0.03, 0) if False else C @ RX(-math.pi / 2) @ T(0, 0.02, 0), segs=20)
    for i in range(10):
        a = i * math.pi / 5
        m.sphere(BARK, 0.10, C @ T(math.sin(a) * 0.45, math.cos(a) * 0.45, -0.02) @ S(1.1, 1.1, 0.9))
    for i in range(4):
        a = i * math.pi / 2 + 0.78
        spike(m, THORN, tuple((C @ T(math.sin(a) * 0.27, math.cos(a) * 0.27, -0.06)).translation), tuple((C @ T(math.sin(a) * 0.30, math.cos(a) * 0.30, -0.22)).translation), 0.045, n=4)
    m.sphere(IRON, 0.14, C @ T(0, 0, -0.07) @ S(1, 1, 0.6))
    m.force_clay = False
    m.sphere(SAP, 0.07, C @ T(0, 0, -0.145) @ S(1, 1, 0.6))
    m.force_clay = True
    # the club: a root with a knot of thorns at the end, held forward
    absolute(m, "hand_r")
    m.blend = 0.02
    q = bez((0.72, 0.68, 0.30), (0.72, 0.68, -0.40), (0.74, 0.92, -1.02), 9)
    tube(m, BARK_D, q, [0.045, 0.05, 0.055, 0.06, 0.065, 0.08, 0.10, 0.125, 0.15, 0.16])
    m.sphere(BARK, 0.21, T(0.74, 0.92, -1.02) @ S(1, 1, 1.15))
    for i in range(9):
        a, b = i * 2.4, math.acos(1 - 2 * (i + 0.5) / 9)
        d = (math.sin(b) * math.cos(a), math.cos(b), math.sin(b) * math.sin(a))
        spike(m, THORN, (0.74 + d[0] * 0.17, 0.92 + d[1] * 0.17, -1.02 + d[2] * 0.19), (0.74 + d[0] * 0.36, 0.92 + d[1] * 0.36, -1.02 + d[2] * 0.38), 0.05, n=4)
    m.sphere(LEAF, 0.12, T(0.70, 0.76, -0.55) @ RZ(0.6) @ S(1.3, 0.16, 0.6))
    moves.two(m, stride=26, run=38, heavy=1.1)
    return m

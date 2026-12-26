"""Dustscale (original design): a sand lizard that swims under the dust with only its saw-toothed back showing, then bursts
out with a wide, frilled mouth."""
import math

from k64blend import Model, T, S, RX, RY, RZ
from quad import absolute, clips, leg_bones, spike, tube, bez, LEGS

SAND = (0.84, 0.60, 0.34)
SAND_D = (0.58, 0.32, 0.18)
BELLY = (0.96, 0.85, 0.62)
BAND = (0.36, 0.17, 0.15)
FIN = (0.86, 0.30, 0.16)
FIN_L = (0.98, 0.62, 0.24)
MOUTH = (0.56, 0.12, 0.18)
TOOTH = (0.92, 0.88, 0.74)
EYE = (0.55, 0.95, 0.30)


def build():
    m = Model("dustscale")
    m.TRIS, m.PAINT, m.RAGGED, m.SCALE, m.SKIN = 9000, 0.004, 0.02, 1.0, 0.04
    m.dense = lambda p: 1 + 0.8 * (p[:, 2] < -0.45)
    m.surf = {FIN: "cloth", FIN_L: "cloth", MOUTH: "wet", TOOTH: "horn", "*": "leather"}
    m.force_clay = True
    m.bone("hips", (0, 0.34, 0.26))
    m.bone("chest", (0, 0.36, -0.08), "hips")
    m.bone("neck", (0, 0.42, -0.36), "chest")
    m.bone("head", (0, 0.50, -0.52), "neck")
    m.bone("jaw", (0, 0.42, -0.52), "head")
    m.bone("tail1", (0, 0.32, 0.46), "hips")
    m.bone("tail2", (0, 0.24, 0.82), "tail1")
    m.bone("tail3", (0, 0.16, 1.14), "tail2")
    F = ((0.20, 0.36, -0.22), (0.38, 0.34, -0.20), (0.42, 0.09, -0.32))
    B = ((0.18, 0.33, 0.26), (0.38, 0.34, 0.18), (0.42, 0.09, 0.32))
    leg_bones(m, F, B)
    absolute(m, "chest")
    m.blend = 0.09
    m.sphere(SAND, 0.235, T(0, 0.37, -0.14) @ S(1.08, 0.80, 1.15))
    m.sphere(SAND, 0.215, T(0, 0.35, 0.10) @ S(1.05, 0.80, 1.2))
    m.blend = 0.05
    m.sphere(BELLY, 0.19, T(0, 0.27, -0.08) @ S(1.0, 0.55, 1.9))
    absolute(m, "hips")
    m.blend = 0.09
    m.sphere(SAND, 0.19, T(0, 0.34, 0.30) @ S(1.08, 0.80, 1.15))
    m.blend = 0.012
    for i in range(6):  # dark bands
        z = -0.28 + i * 0.125
        absolute(m, "chest" if z < 0.18 else "hips")
        m.sphere(BAND if i % 2 else SAND_D, 0.235, T(0, 0.40, z) @ S(0.98 - 0.02 * i, 0.70, 0.12))
    for i in range(9):  # back fin
        z = -0.32 + i * 0.10
        h = 0.10 + 0.22 * math.sin(math.pi * (i + 1) / 10.5)
        absolute(m, "chest" if z < 0.18 else ("hips" if z < 0.42 else "tail1"))
        m.blend = 0.01
        spike(m, FIN if i % 2 else FIN_L, (0, 0.50 - 0.10 * max(0, z), z), (0, 0.52 + h - 0.10 * max(0, z), z + 0.13), 0.042, n=5)
    absolute(m, "neck")
    m.blend = 0.06
    m.limb(SAND, (0, 0.40, -0.30), (0, 0.50, -0.52), 0.175, 0.15)
    for sx in (-1, 1):  # neck frill
        for i in range(6):
            a = 0.35 + i * 0.36
            m.blend = 0.012
            d = (sx * math.sin(a), math.cos(a))
            q = bez((d[0] * 0.11, 0.49 + d[1] * 0.10, -0.44), (d[0] * 0.27, 0.50 + d[1] * 0.25, -0.44), (d[0] * 0.42, 0.50 + d[1] * 0.38, -0.32), 6)
            for k, p in enumerate(q):
                m.sphere(FIN if k < 5 else FIN_L, 0.062 * math.sin(math.pi * min(0.93, 0.32 + 0.6 * k / 6)) + 0.012, T(*p) @ RZ(-sx * a) @ S(1.15, 1, 0.26))
    absolute(m, "head")
    m.blend = 0.05
    m.sphere(SAND, 0.165, T(0, 0.55, -0.60) @ S(1.15, 0.72, 1.1))
    m.sphere(SAND, 0.125, T(0, 0.535, -0.77) @ S(1.12, 0.62, 1.15))
    m.blend = 0.012
    m.sphere(MOUTH, 0.135, T(0, 0.49, -0.72) @ S(1.12, 0.18, 1.35))
    spike(m, FIN_L, (0, 0.60, -0.80), (0, 0.72, -0.86), 0.032, n=4)
    for sx in (-1, 1):
        m.blend = 0.025
        m.sphere(SAND_D, 0.075, T(sx * 0.115, 0.635, -0.635) @ RY(sx * 0.3) @ S(1.0, 0.62, 1.3))
        m.blend = 0.008
        m.sphere(BAND, 0.014, T(sx * 0.045, 0.575, -0.90))
        m.eye(T(sx * 0.140, 0.590, -0.690) @ RY(-sx * 0.85), 0.050, 0.046, EYE, iris_r=0.86, pupil=(0.18, 0.78), white=(0.95, 0.90, 0.55), depth=0.9, lid=0.35)
        for k in range(4):
            spike(m, TOOTH, (sx * (0.115 - 0.018 * k), 0.500, -0.68 - k * 0.062), (sx * (0.122 - 0.018 * k), 0.445, -0.69 - k * 0.062), 0.014, n=3)
    absolute(m, "jaw")
    m.blend = 0.03
    m.sphere(BELLY, 0.140, T(0, 0.445, -0.68) @ S(1.08, 0.36, 1.35))
    for n in LEGS:
        sx = -1 if n[1] == "l" else 1
        a, b, c = [(sx * q[0], q[1], q[2]) for q in (F if n[0] == "f" else B)]
        absolute(m, "leg_" + n)
        m.blend = 0.05
        m.limb(SAND, a, b, 0.098, 0.066)
        absolute(m, "shin_" + n)
        m.limb(SAND_D, b, (c[0], 0.07, c[2]), 0.066, 0.050)
        absolute(m, "foot_" + n)
        m.blend = 0.02
        m.sphere(SAND_D, 0.068, T(c[0], 0.045, c[2]) @ S(1.1, 0.55, 1.1))
        for t in range(4):
            an = (t - 1.5) * 0.5 + sx * 0.2
            spike(m, BAND, (c[0], 0.045, c[2]), (c[0] + math.sin(an) * 0.17, 0.012, c[2] - math.cos(an) * 0.17), 0.030, n=4)
    pts = bez((0, 0.33, 0.44), (0, 0.26, 0.90), (0, 0.10, 1.48), 9)
    for i in range(9):
        absolute(m, "tail1" if i < 3 else ("tail2" if i < 6 else "tail3"))
        m.blend = 0.03
        m.limb(SAND, pts[i], pts[i + 1], 0.135 - 0.0135 * i, 0.135 - 0.0135 * (i + 1))
        m.blend = 0.01
        m.sphere(BAND if i % 2 else SAND_D, 0.130 - 0.0128 * i, T(*pts[i]) @ RX(-0.3) @ S(1.04, 1.02, 0.22))
        if i > 1:
            spike(m, FIN if i % 2 else FIN_L, (0, pts[i][1] + 0.08, pts[i][2]), (0, pts[i][1] + 0.24 - 0.012 * i, pts[i][2] + 0.11), 0.030, n=4)
    clips(m, ("tail1", "tail2", "tail3"), stride=32, run_stride=50, bob=0.012, run_bob=0.03, jaw="jaw")
    return m

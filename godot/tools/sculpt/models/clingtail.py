"""Clingtail (original design), re-sculpted: a wide-mouthed cliff gecko, moss green over cream, with amber toe pads and a
tail that curls like a fern. Stage 1 grows leafy frills down the back, stage 2 a gold neck frill."""
import math

from k64blend import Model, T, S, RX, RY, RZ
from quad import absolute, clips, leg_bones, spike, tube, bez, LEGS

HIDE = (0.30, 0.50, 0.16)
HIDE_D = (0.15, 0.30, 0.12)
SPOT = (0.62, 0.72, 0.22)
BELLY = (0.90, 0.84, 0.58)
PAD = (0.98, 0.58, 0.16)
FRILL = (0.50, 0.78, 0.22)
GOLD = (0.95, 0.66, 0.18)
MOUTH = (0.45, 0.14, 0.16)
EYE = (1.0, 0.72, 0.10)


def build():
    m = Model("clingtail")
    m.TRIS, m.PAINT, m.RAGGED, m.SCALE, m.SKIN = 11000, 0.004, 0.02, 0.95, 0.04
    m.dense = lambda p: 1 + 0.9 * (p[:, 2] < -0.38)
    m.surf = {FRILL: "cloth", GOLD: "cloth", PAD: "wet", MOUTH: "wet", "*": "leather"}
    m.force_clay = True
    m.bone("hips", (0, 0.30, 0.26))
    m.bone("chest", (0, 0.31, -0.06), "hips")
    m.bone("neck", (0, 0.34, -0.32), "chest")
    m.bone("head", (0, 0.38, -0.44), "neck")
    m.bone("jaw", (0, 0.32, -0.46), "head")
    m.bone("tail1", (0, 0.30, 0.44), "hips")
    m.bone("tail2", (0, 0.32, 0.78), "tail1")
    m.bone("tail3", (0, 0.50, 1.02), "tail2")
    F = ((0.17, 0.32, -0.22), (0.36, 0.36, -0.24), (0.44, 0.10, -0.32))
    B = ((0.16, 0.29, 0.26), (0.36, 0.36, 0.20), (0.43, 0.10, 0.30))
    leg_bones(m, F, B)
    absolute(m, "chest")
    m.blend = 0.10
    m.sphere(HIDE, 0.20, T(0, 0.32, -0.14) @ S(1.08, 0.74, 1.15))
    m.sphere(HIDE, 0.19, T(0, 0.31, 0.08) @ S(1.05, 0.72, 1.2))
    m.sphere(BELLY, 0.17, T(0, 0.255, -0.06) @ S(1.0, 0.55, 1.9))
    absolute(m, "hips")
    m.sphere(HIDE, 0.17, T(0, 0.30, 0.29) @ S(1.05, 0.75, 1.15))
    absolute(m, "chest")
    m.blend = 0.012
    for i in range(9):  # dapples along the back
        for sx in (-1, 1):
            z = -0.28 + i * 0.075
            absolute(m, "chest" if z < 0.16 else "hips")
            m.sphere(SPOT if i % 2 else HIDE_D, 0.042 - 0.002 * i, T(sx * (0.085 + 0.03 * (i % 3)), 0.428 - 0.002 * i * i * 0.35, z) @ S(1, 0.45, 1.1))
    for i in range(7):  # knobbed spine
        z = -0.26 + i * 0.10
        absolute(m, "chest" if z < 0.16 else "hips")
        m.sphere(HIDE_D, 0.032, T(0, 0.462 - 0.10 * max(0, z) ** 1.5, z) @ S(0.7, 1, 1.3))
    absolute(m, "neck")
    m.blend = 0.07
    m.sphere(HIDE, 0.15, T(0, 0.345, -0.34) @ S(1.05, 0.85, 1.0))
    absolute(m, "head")
    m.blend = 0.05
    m.sphere(HIDE, 0.175, T(0, 0.395, -0.52) @ S(1.22, 0.70, 1.05))
    m.sphere(HIDE, 0.14, T(0, 0.375, -0.66) @ S(1.25, 0.60, 1.0))
    m.blend = 0.012
    m.sphere(MOUTH, 0.145, T(0, 0.343, -0.62) @ S(1.27, 0.16, 1.22))
    for sx in (-1, 1):
        m.blend = 0.035
        m.sphere(HIDE, 0.092, T(sx * 0.145, 0.475, -0.555) @ S(0.95, 1.0, 1.05))
        m.blend = 0.01
        m.sphere(HIDE_D, 0.014, T(sx * 0.045, 0.43, -0.785))
        m.eye(T(sx * 0.178, 0.488, -0.595) @ RY(-sx * 0.72), 0.070, 0.070, EYE, iris_r=0.86, pupil=(0.20, 0.72), white=(0.95, 0.88, 0.60), depth=0.95, lid=0.25)
    absolute(m, "jaw")
    m.blend = 0.04
    m.sphere(BELLY, 0.155, T(0, 0.315, -0.60) @ S(1.18, 0.40, 1.15))
    for n in LEGS:
        sx = -1 if n[1] == "l" else 1
        a, b, c = [(sx * q[0], q[1], q[2]) for q in (F if n[0] == "f" else B)]
        absolute(m, "leg_" + n)
        m.blend = 0.05
        m.seg(HIDE, a, b, 0.082, 0.056)
        absolute(m, "shin_" + n)
        m.seg(HIDE, b, (c[0], 0.07, c[2]), 0.056, 0.046)
        m.blend = 0.012
        m.sphere(SPOT, 0.04, T(b[0], b[1] + 0.035, b[2]) @ S(1.1, 0.5, 1.1))
        absolute(m, "foot_" + n)
        m.blend = 0.03
        m.sphere(HIDE_D, 0.062, T(c[0], 0.045, c[2]) @ S(1.1, 0.55, 1.1))
        for t in range(4):
            an = (t - 1.5) * 0.62 + sx * 0.35
            p = (c[0] + math.sin(an) * 0.125, 0.026, c[2] - math.cos(an) * 0.125)
            m.blend = 0.015
            m.limb(HIDE_D, (c[0], 0.045, c[2]), p, 0.024, 0.018)
            m.sphere(PAD, 0.036, T(*p) @ S(1, 0.6, 1))
    pts = [(0, 0.30, 0.42), (0, 0.27, 0.60), (0, 0.30, 0.78), (0, 0.42, 0.95), (0, 0.60, 1.02), (0, 0.76, 0.95), (0, 0.80, 0.82), (0, 0.72, 0.74), (0, 0.63, 0.78)]
    r = [0.115, 0.095, 0.078, 0.066, 0.056, 0.047, 0.040, 0.033, 0.026]
    for i in range(8):
        absolute(m, "tail1" if i < 2 else ("tail2" if i < 4 else "tail3"))
        m.blend = 0.04
        m.limb(HIDE, pts[i], pts[i + 1], r[i], r[i + 1])
        m.blend = 0.01
        m.sphere(HIDE_D if i % 2 else SPOT, r[i] * 0.92, T(*[(pts[i][k] + pts[i + 1][k]) / 2 for k in range(3)]) @ RX(-0.35 * i) @ S(1.08, 1.05, 0.28))
    for i in range(8):  # stage 1: leaves down the back
        z = -0.24 + i * 0.09
        absolute(m, "chest" if z < 0.16 else "hips", 1)
        m.blend = 0.01
        for sx in (-1, 1):
            q = bez((sx * 0.02, 0.44, z), (sx * 0.08, 0.60, z + 0.02), (sx * 0.13, 0.66 - 0.01 * i, z + 0.12), 6)
            for k, p in enumerate(q):
                m.sphere(FRILL, 0.055 * math.sin(math.pi * min(0.96, 0.2 + 0.78 * k / 6)) + 0.012, T(*p) @ RZ(-sx * 0.5) @ S(0.35, 1, 1))
    for i in range(11):  # stage 2: neck frill
        a = (i - 5) * 0.38
        absolute(m, "neck", 2)
        m.blend = 0.012
        s, c = math.sin(a), math.cos(a)
        q = bez((s * 0.13, 0.37 + c * 0.10, -0.36), (s * 0.27, 0.40 + c * 0.24, -0.33), (s * 0.38, 0.42 + c * 0.33, -0.22), 8)
        for k, p in enumerate(q):
            m.sphere(GOLD if k < 6 else PAD, 0.066 * math.sin(math.pi * min(0.93, 0.3 + 0.62 * k / 8)) + 0.012, T(*p) @ RZ(-a) @ S(1, 1, 0.3))
    m.cur_stage = 0
    clips(m, ("tail1", "tail2", "tail3"), stride=34, run_stride=52, bob=0.012, run_bob=0.03, jaw="jaw")
    m.actions["climb"] = m.actions["run"]
    return m

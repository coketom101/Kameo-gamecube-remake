"""Frostmaw (original design), re-sculpted: a broad snow badger in a shaggy white coat, a slate stripe down its back and
over each eye, icicle tusks. Stage 1 grows a mane of frost, stage 2 tall spires of ice."""
import math

from k64blend import Model, T, S, RX, RY, RZ
from quad import absolute, clips, leg_bones, spike, tube, bez, LEGS

FUR = (0.88, 0.92, 0.97)
FUR_S = (0.68, 0.76, 0.86)
SLATE = (0.26, 0.31, 0.42)
SLATE_L = (0.38, 0.45, 0.58)
ICE = (0.62, 0.86, 1.00)
ICE_B = (0.80, 0.95, 1.00)
NOSE = (0.20, 0.18, 0.26)
CLAW = (0.80, 0.88, 0.92)
EYE = (0.30, 0.80, 1.00)


def build():
    m = Model("frostmaw")
    m.TRIS, m.PAINT, m.RAGGED, m.SCALE, m.SKIN = 12500, 0.005, 0.04, 1.4, 0.05
    m.dense = lambda p: 1 + 0.8 * (p[:, 2] < -0.62)
    m.surf = {CLAW: "horn", NOSE: "wet", "*": "fur"}
    m.force_clay = True
    m.bone("hips", (0, 0.62, 0.40))
    m.bone("chest", (0, 0.68, -0.10), "hips")
    m.bone("neck", (0, 0.74, -0.52), "chest")
    m.bone("head", (0, 0.76, -0.72), "neck")
    m.bone("jaw", (0, 0.64, -0.76), "head")
    m.bone("tail1", (0, 0.66, 0.74), "hips")
    F = ((0.32, 0.62, -0.36), (0.42, 0.38, -0.32), (0.42, 0.13, -0.40))
    B = ((0.29, 0.58, 0.44), (0.38, 0.36, 0.36), (0.38, 0.12, 0.48))
    leg_bones(m, F, B)
    absolute(m, "chest")
    m.blend = 0.14
    m.sphere(FUR, 0.44, T(0, 0.70, -0.24) @ S(1.04, 0.90, 1.0))
    m.sphere(FUR, 0.41, T(0, 0.68, 0.08) @ S(1.04, 0.86, 1.05))
    m.blend = 0.06
    m.sphere(FUR_S, 0.36, T(0, 0.50, -0.08) @ S(1.05, 0.60, 1.4))
    absolute(m, "hips")
    m.blend = 0.12
    m.sphere(FUR, 0.40, T(0, 0.64, 0.44) @ S(1.04, 0.88, 1.0))
    for i in range(9):  # the stripe
        z = -0.55 + i * 0.145
        absolute(m, "chest" if z < 0.2 else "hips")
        m.blend = 0.03
        m.sphere(SLATE if i % 2 else SLATE_L, 0.17, T(0, 1.045 - 0.20 * max(0, abs(z + 0.05) - 0.12) ** 1.4 - 0.02, z) @ S(1.15, 0.42, 0.80))
    for r in range(3):  # three rows of hanging fur
        for i in range(14):
            for sx in (-1, 1):
                z = -0.50 + i * 0.085 + 0.03 * r
                absolute(m, "chest" if z < 0.22 else "hips")
                m.blend = 0.025
                y, x = 0.80 - r * 0.155, 0.37 + 0.055 * r - 0.03 * (r == 2)
                spike(m, (FUR, FUR, FUR_S)[(i + r) % 3], (sx * x, y, z), (sx * (x + 0.075), y - 0.25 - 0.03 * math.sin(i * 2.1), z + 0.10), 0.06, n=4)
    absolute(m, "neck")
    m.blend = 0.10
    m.sphere(FUR, 0.35, T(0, 0.75, -0.52) @ S(1.04, 0.95, 0.9))
    for i in range(16):  # ruff
        a = i * math.tau / 16
        m.blend = 0.02
        spike(m, FUR if i % 2 else FUR_S, (math.sin(a) * 0.28, 0.75 + math.cos(a) * 0.26, -0.62), (math.sin(a) * 0.46, 0.73 + math.cos(a) * 0.42, -0.42), 0.075, n=4)
    absolute(m, "head")
    m.blend = 0.07
    m.sphere(FUR, 0.275, T(0, 0.79, -0.78) @ S(1.08, 0.88, 1.0))
    m.sphere(FUR, 0.17, T(0, 0.715, -1.00) @ S(1.02, 0.80, 1.1))
    m.blend = 0.02
    m.sphere(NOSE, 0.070, T(0, 0.765, -1.175) @ S(1.25, 0.82, 0.8))
    m.sphere(NOSE, 0.13, T(0, 0.665, -1.03) @ S(1.02, 0.10, 1.12))
    for sx in (-1, 1):
        m.blend = 0.03
        tube(m, SLATE, bez((sx * 0.075, 0.90, -1.02), (sx * 0.15, 1.02, -0.86), (sx * 0.21, 0.99, -0.62), 6), [0.035, 0.062, 0.078, 0.082, 0.078, 0.066, 0.05])   # stripe over the eye
        m.sphere(FUR_S, 0.12, T(sx * 0.20, 0.68, -0.86) @ S(0.9, 0.9, 1.1))
        m.sphere(SLATE_L, 0.095, T(sx * 0.235, 1.005, -0.62) @ RZ(-sx * 0.6) @ S(1.0, 1.0, 0.5))    # ear
        m.sphere(FUR, 0.055, T(sx * 0.24, 1.005, -0.655) @ RZ(-sx * 0.6) @ S(0.9, 0.9, 0.4))
        e = T(sx * 0.158, 0.838, -0.992) @ RY(-sx * 0.55)
        m.blend = 0.01
        m.sphere(SLATE, 0.074, e @ T(0, 0, 0.022) @ S(1.15, 1.0, 0.7))
        m.eye(e, 0.056, 0.058, EYE, iris_r=0.82, pupil=(0.44, 0.52), white=(0.93, 0.96, 0.98), depth=0.85, lid=0.25)
        m.force_clay = False
        for k, (x, z, L, r) in enumerate(((0.115, -1.10, 0.30, 0.040), (0.155, -1.03, 0.15, 0.026))):   # icicle tusks
            m.cyl(ICE_B if k else ICE, r, 0.0, L, T(sx * x, 0.69, z) @ RX(math.pi - 0.16) @ RZ(sx * 0.10), segs=6, smooth=False)
        m.force_clay = True
    absolute(m, "jaw")
    m.blend = 0.04
    m.sphere(FUR_S, 0.145, T(0, 0.625, -0.96) @ S(1.02, 0.50, 1.15))
    for n in LEGS:
        sx = -1 if n[1] == "l" else 1
        f = n[0] == "f"
        a, b, c = [(sx * q[0], q[1], q[2]) for q in (F if f else B)]
        absolute(m, "leg_" + n)
        m.blend = 0.08
        m.sphere(FUR, 0.22, T(*a) @ S(0.85, 1.05, 1.05))
        m.limb(SLATE_L, a, b, 0.17, 0.125)
        absolute(m, "shin_" + n)
        m.blend = 0.04
        m.limb(SLATE, b, c, 0.125, 0.115)
        absolute(m, "foot_" + n)
        m.blend = 0.03
        m.sphere(SLATE, 0.150, T(c[0], 0.085, c[2] - 0.04) @ S(1.05, 0.58, 1.2))
        m.blend = 0.01
        for t in (-1, 0, 1):
            q = bez((c[0] + t * 0.075, 0.085, c[2] - 0.18), (c[0] + t * 0.085, 0.10, c[2] - 0.27), (c[0] + t * 0.09, 0.012, c[2] - 0.32), 4)
            tube(m, CLAW, q, [0.036, 0.034, 0.027, 0.017, 0.005])
    absolute(m, "tail1")
    m.blend = 0.05
    m.sphere(FUR, 0.17, T(0, 0.66, 0.84) @ S(0.95, 0.9, 1.2))
    m.sphere(SLATE, 0.10, T(0, 0.66, 1.01) @ S(0.9, 0.9, 1.1))
    for i in range(13):  # stage 1: a mane of frost
        a = (i - 6) * 0.27
        absolute(m, "neck", 1)
        m.force_clay = False
        s, c = math.sin(a), math.cos(a)
        m.cyl(ICE if i % 2 else ICE_B, 0.052, 0.0, 0.30 + 0.12 * (i % 2) * c, T(s * 0.33, 0.76 + c * 0.31, -0.50) @ RZ(-a) @ RX(0.55), segs=5, smooth=False)
        m.force_clay = True
    for i in range(11):  # stage 2: spires
        z = -0.28 + (i // 2) * 0.17
        absolute(m, "chest" if z < 0.24 else "hips", 2)
        m.force_clay = False
        sx = (-1 if i % 2 else 1) if i else 0
        h = 0.62 - 0.05 * i + 0.10 * (i % 3)
        m.cyl(ICE if i % 3 else ICE_B, 0.085, 0.0, h, T(sx * 0.13, 0.98 - 0.10 * abs(z), z) @ RZ(-sx * 0.38) @ RX(0.42), segs=6, smooth=False)
        m.force_clay = True
    m.cur_stage = 0
    clips(m, ("tail1",), stride=22, run_stride=36, bob=0.028, run_bob=0.065, jaw="jaw")
    m.actions["swim"] = m.actions["walk"]
    return m

"""Stormtail (original design): a long marten the colour of a thunderhead. Bright forks run down its sides and its tail is a
cloud that keeps its own lightning. Stage 1 lengthens the cloud, stage 2 lets forks of lightning stand up along its back."""
import math

from k64blend import Model, T, S, RX, RY, RZ
from quad import absolute, clips, leg_bones, spike, tube, bez, LEGS

FUR = (0.27, 0.31, 0.52)
FUR_D = (0.15, 0.17, 0.32)
FUR_L = (0.48, 0.55, 0.78)
CREAM = (0.93, 0.92, 0.86)
CLOUD = (0.62, 0.67, 0.84)
CLOUD_D = (0.36, 0.40, 0.62)
BOLT = (1.0, 0.90, 0.30)
BOLT_B = (0.55, 0.90, 1.0)
DARK = (0.06, 0.06, 0.10)
CLAW = (0.86, 0.84, 0.72)
EYE = (1.0, 0.86, 0.20)


def fork(m, col, pts, w):
    """A flat zigzag of light."""
    for a, b in zip(pts, pts[1:]):
        m.seg(col, a, b, w, w * 0.9)


def build():
    m = Model("stormtail").glows(BOLT, BOLT_B)
    m.TRIS, m.PAINT, m.RAGGED, m.SCALE, m.SKIN = 13000, 0.003, 0.016, 0.95, 0.035
    m.dense = lambda p: 1 + 0.9 * (p[:, 2] < -0.52)
    m.surf = {DARK: "wet", CLAW: "horn", "*": "fur"}
    m.force_clay = True
    m.bone("hips", (0, 0.50, 0.42))
    m.bone("chest", (0, 0.54, -0.06), "hips")
    m.bone("neck", (0, 0.62, -0.40), "chest")
    m.bone("head", (0, 0.80, -0.58), "neck")
    m.bone("jaw", (0, 0.75, -0.65), "head")
    TP = bez((0, 0.52, 0.58), (0, 0.50, 1.10), (0, 1.12, 1.24), 12)
    m.bone("tail1", TP[0], "hips")
    m.bone("tail2", TP[4], "tail1")
    m.bone("tail3", TP[8], "tail2")
    F = ((0.14, 0.50, -0.28), (0.16, 0.28, -0.22), (0.16, 0.08, -0.27))
    B = ((0.14, 0.50, 0.42), (0.18, 0.30, 0.35), (0.17, 0.11, 0.50))
    leg_bones(m, F, B)
    absolute(m, "chest")
    m.blend = 0.10
    m.sphere(FUR, 0.195, T(0, 0.55, -0.22) @ S(0.90, 1.0, 1.15))
    m.sphere(FUR, 0.170, T(0, 0.56, 0.08) @ S(0.88, 0.95, 1.6))
    m.sphere(CREAM, 0.14, T(0, 0.47, -0.30) @ S(0.88, 0.95, 1.0))
    absolute(m, "hips")
    m.sphere(FUR, 0.180, T(0, 0.52, 0.42) @ S(0.92, 1.0, 1.15))
    for i in range(13):  # dark line of raised fur along the spine
        z = -0.40 + i * 0.078
        absolute(m, "chest" if z < 0.2 else "hips")
        m.blend = 0.02
        spike(m, FUR_D, (0, 0.70 - 0.02 * abs(math.sin(i)), z), (0, 0.80 + 0.03 * (i % 2), z + 0.12), 0.055, n=4)
    absolute(m, "neck")
    m.blend = 0.07
    m.limb(FUR, (0, 0.60, -0.36), (0, 0.80, -0.56), 0.150, 0.118)
    m.blend = 0.015
    for i in range(7):  # bib
        x = (i - 3) * 0.040
        spike(m, CREAM, (x, 0.70, -0.52 + abs(i - 3) * 0.012), (x * 1.5, 0.44 + abs(i - 3) * 0.03, -0.50), 0.050, bend=(0, 0, -0.05))
    absolute(m, "head")
    m.blend = 0.05
    m.sphere(FUR, 0.155, T(0, 0.86, -0.60) @ S(1.04, 0.90, 1.02))
    m.sphere(FUR_L, 0.075, T(0, 0.815, -0.735) @ S(1.0, 0.75, 1.2))
    m.blend = 0.02
    m.sphere(CREAM, 0.062, T(0, 0.788, -0.760) @ S(1.10, 0.60, 1.1))
    m.sphere(DARK, 0.026, T(0, 0.832, -0.832) @ S(1.2, 0.8, 0.7))
    for sx in (-1, 1):
        m.blend = 0.018
        spike(m, CREAM, (sx * 0.11, 0.80, -0.62), (sx * 0.23, 0.72, -0.52), 0.055)
        spike(m, FUR_L, (sx * 0.12, 0.84, -0.60), (sx * 0.25, 0.80, -0.48), 0.050)
        pts = bez((sx * 0.090, 0.96, -0.56), (sx * 0.17, 1.06, -0.53), (sx * 0.20, 1.24, -0.42), 7)   # ears swept back
        for i, p in enumerate(pts):
            t = i / 7
            m.sphere(FUR_D if t > 0.55 else FUR, 0.066 * (1 - t) ** 0.6 * (1 + 0.5 * t) + 0.007, T(*p) @ RY(-sx * 0.35) @ S(1, 1.3, 0.42))
        for i, p in enumerate(pts[1:5]):
            m.sphere(FUR_L, 0.036 * (1 - i / 7), T(p[0], p[1], p[2] - 0.024) @ RY(-sx * 0.35) @ S(1, 1.4, 0.32))
        m.sphere(FUR_D, 0.056, T(sx * 0.080, 0.868, -0.706) @ RZ(sx * 0.35) @ S(1.35, 0.70, 0.5))   # mask
        e = T(sx * 0.076, 0.872, -0.722) @ RY(-sx * 0.55) @ RZ(-sx * 0.12)
        m.blend = 0.004
        m.sphere(DARK, 0.047, e @ T(0, 0.001, 0.006) @ S(1.12, 1.0, 0.66))
        m.eye(e, 0.044, 0.043, EYE, iris_r=0.88, pupil=(0.46, 0.60), slit=True, white=(1.0, 0.95, 0.70), depth=0.78)
    absolute(m, "jaw")
    m.blend = 0.015
    m.sphere(CREAM, 0.048, T(0, 0.752, -0.715) @ S(1.0, 0.5, 1.3))
    for n in LEGS:
        sx = -1 if n[1] == "l" else 1
        f = n[0] == "f"
        a, b, c = [(sx * q[0], q[1], q[2]) for q in (F if f else B)]
        absolute(m, "leg_" + n)
        m.blend = 0.05
        m.limb(FUR, a, b, 0.096 if f else 0.122, 0.060)
        absolute(m, "shin_" + n)
        m.blend = 0.03
        m.limb(FUR_D, b, c, 0.058, 0.048)
        absolute(m, "foot_" + n)
        zf = c[2] - 0.05
        m.limb(FUR_D, c, (c[0], 0.050, zf), 0.048, 0.052)
        m.sphere(FUR_D, 0.072, T(c[0], 0.045, zf - 0.01) @ S(0.98, 0.62, 1.2))
        m.blend = 0.008
        for t in (-1, 0, 1):
            m.sphere(FUR_D, 0.031, T(c[0] + t * 0.042, 0.032, zf - 0.075 + abs(t) * 0.014))
            m.force_clay = False
            m.cyl(CLAW, 0.012, 0.001, 0.045, T(c[0] + t * 0.042, 0.030, zf - 0.10 + abs(t) * 0.014) @ RX(-1.85), segs=4)
            m.force_clay = True
    for i in range(12):  # the cloud: puffs round the bone of the tail
        absolute(m, ("tail1", "tail2", "tail3")[min(2, i // 4)])
        t = i / 11
        r = 0.060 + 0.135 * math.sin(min(1.0, t * 1.15) * math.pi * 0.86) ** 1.2
        m.blend = 0.05
        m.sphere(CLOUD_D if t < 0.25 else CLOUD, r, T(*TP[i]))
        m.blend = 0.02
        for k in range(5 if t > 0.2 else 0):
            a = k * math.tau / 5 + i * 0.9
            m.sphere((CLOUD, CLOUD_D, CLOUD, CREAM, CLOUD)[(k + i) % 5], r * 0.60, T(TP[i][0] + math.sin(a) * r * 0.78, TP[i][1] + math.cos(a) * r * 0.62, TP[i][2] + math.cos(a + 0.8) * r * 0.55))
    spike(m, CLOUD, TP[11], (0, 1.44, 1.14), 0.10, n=5, bend=(0, 0.02, 0.05))
    m.force_clay = False
    for sx in (-1, 1):  # lightning down the sides
        absolute(m, "chest")
        x = sx * 0.190
        fork(m, BOLT, [(x * 0.80, 0.665, -0.34), (x * 1.01, 0.575, -0.22), (x * 0.86, 0.635, -0.16), (x * 0.95, 0.535, -0.02)], 0.016)
        fork(m, BOLT, [(x * 0.80, 0.640, 0.02), (x * 0.93, 0.545, 0.12), (x * 0.82, 0.600, 0.17)], 0.014)
        absolute(m, "hips")
        fork(m, BOLT, [(x * 0.84, 0.63, 0.30), (x * 1.00, 0.53, 0.40), (x * 0.90, 0.59, 0.46), (x * 0.96, 0.49, 0.56)], 0.015)
        absolute(m, "tail3")
        q = TP[8]
        fork(m, BOLT_B, [(sx * 0.215, q[1] - 0.12, q[2] + 0.02), (sx * 0.225, q[1] + 0.02, q[2] + 0.07), (sx * 0.220, q[1] + 0.02, q[2] - 0.03), (sx * 0.195, q[1] + 0.20, q[2] + 0.04)], 0.016)
    absolute(m, "head")
    fork(m, BOLT, [(0, 0.995, -0.60), (0.028, 0.955, -0.665), (-0.022, 0.945, -0.685), (0.004, 0.900, -0.728)], 0.012)
    m.force_clay = True
    for i in range(14):  # stage 1: a bigger cloud with a mane
        absolute(m, "tail3" if i % 2 else "tail2", 1)
        a = i * 2.4
        q = TP[6 + i % 6]
        m.blend = 0.03
        m.sphere((CLOUD, CREAM, CLOUD_D)[i % 3], 0.125 - 0.01 * (i % 3), T(math.sin(a) * 0.20, q[1] + 0.06 + math.cos(a) * 0.10, q[2] + math.cos(a * 1.7) * 0.14))
    absolute(m, "neck", 1)
    for i in range(11):
        a = (i - 5) * 0.42
        spike(m, CLOUD if i % 2 else CLOUD_D, (math.sin(a) * 0.11, 0.80 + math.cos(a) * 0.10, -0.50), (math.sin(a) * 0.26, 0.76 + math.cos(a) * 0.26, -0.28), 0.055, n=4)
    m.force_clay = False  # stage 2: standing lightning
    for i in range(6):
        z = -0.32 + i * 0.16
        absolute(m, "chest" if z < 0.2 else "hips", 2)
        h, w = 0.34 + 0.12 * math.sin(i * 1.3 + 1), 0.06 if i % 2 else -0.06
        fork(m, BOLT if i % 2 else BOLT_B, [(0, 0.72, z), (w, 0.72 + h * 0.40, z + 0.04), (-w * 0.6, 0.72 + h * 0.46, z + 0.07), (w * 0.4, 0.72 + h, z + 0.14)], 0.022)
    absolute(m, "tail3", 2)
    for i in range(6):
        a = i * math.tau / 6
        q = TP[9]
        fork(m, BOLT if i % 2 else BOLT_B, [(math.sin(a) * 0.14, q[1] + math.cos(a) * 0.14, q[2]), (math.sin(a + .3) * 0.27, q[1] + math.cos(a + .3) * 0.27, q[2] + 0.05), (math.sin(a) * 0.29, q[1] + math.cos(a) * 0.29, q[2] - 0.03), (math.sin(a + .1) * 0.46, q[1] + math.cos(a + .1) * 0.46, q[2] + 0.04)], 0.020)
    m.force_clay = True
    m.cur_stage = 0
    clips(m, ("tail1", "tail2", "tail3"), stride=28, run_stride=50, bob=0.025, run_bob=0.10, jaw="jaw")
    m.actions["swim"] = m.actions["walk"]
    return m

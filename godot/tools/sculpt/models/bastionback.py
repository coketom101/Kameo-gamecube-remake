"""Bastionback (original design): Karstback and Prism Golem fused. A walking fortress: pillar legs of cut stone, a jutting ram of
a head, and a shell built like a keep, with battlements around the rim, corner towers roofed in crystal and a great prism where
the hall would be. Stage 1 lights the towers' windows and raises a second ring, stage 2 grows the prism into a spire."""
import math

from k64blend import Model, T, S, RX, RY, RZ
from quad import absolute, clips, leg_bones, spike, tube, bez, LEGS

STONE = (0.42, 0.42, 0.50)
STONE_L = (0.64, 0.62, 0.66)
STONE_D = (0.23, 0.23, 0.32)
SKIN = (0.34, 0.42, 0.48)
SKIN_L = (0.62, 0.68, 0.64)
BRONZE = (0.72, 0.52, 0.26)
MOSS = (0.26, 0.54, 0.40)
BEAK = (0.86, 0.76, 0.56)
AQUA = (0.40, 0.90, 1.0)
ROSE = (1.0, 0.56, 0.86)
VIOLET = (0.70, 0.54, 1.0)
WARM = (1.0, 0.82, 0.40)
DARK = (0.05, 0.05, 0.09)


def build():
    m = Model("bastionback").glows(AQUA, ROSE, VIOLET, WARM)
    m.TRIS, m.PAINT, m.RAGGED, m.SCALE, m.SKIN = 19000, 0.004, 0.022, 2.1, 0.06
    m.dense = lambda p: 1 + 0.9 * (p[:, 2] < -1.02)
    m.surf = {STONE: "stone", STONE_L: "stone", STONE_D: "stone", BEAK: "horn", BRONZE: "metal", MOSS: "fur", DARK: "eye", "*": "leather"}
    m.force_clay = True
    m.bone("hips", (0, 0.98, 0.52))
    m.bone("chest", (0, 1.04, -0.04), "hips")
    m.bone("neck", (0, 0.98, -0.82), "chest")
    m.bone("head", (0, 1.06, -1.16), "neck")
    m.bone("jaw", (0, 0.92, -1.20), "head")
    m.bone("tail1", (0, 0.80, 1.06), "hips")
    m.bone("tail2", (0, 0.62, 1.38), "tail1")
    F = ((0.58, 0.92, -0.52), (0.76, 0.56, -0.54), (0.76, 0.18, -0.62))
    B = ((0.54, 0.86, 0.60), (0.70, 0.52, 0.54), (0.70, 0.18, 0.66))
    leg_bones(m, F, B)
    absolute(m, "chest")
    m.blend = 0.12
    m.sphere(SKIN_L, 0.74, T(0, 0.82, 0.02) @ S(0.98, 0.42, 1.18))
    m.sphere(SKIN, 0.42, T(0, 0.92, -0.68) @ S(1.25, 0.74, 0.8))
    m.blend = 0.05
    m.sphere(STONE_D, 0.90, T(0, 1.02, 0.06) @ S(1.0, 0.72, 1.12))
    # courses of cut stone over the dome
    for r, (lat, n, size) in enumerate(((0.62, 9, 0.36), (0.98, 13, 0.33), (1.30, 16, 0.30))):
        for i in range(n):
            a = (i + 0.5 * (r % 2)) * math.tau / n
            d = (math.sin(lat) * math.sin(a), math.cos(lat), math.sin(lat) * math.cos(a))
            p = (d[0] * 0.92, 1.02 + d[1] * 0.67, 0.06 + d[2] * 1.03)
            m.blend = 0.014
            m.box((STONE, STONE_L, STONE, STONE_D)[(i * 3 + r) % 4], (size * 0.52, 0.090, size * 0.40), T(*p) @ RY(a) @ RX(lat))
            if (i * 5 + r) % 7 == 0:
                m.blend = 0.03
                m.sphere(MOSS, 0.15, T(p[0] * 1.05, p[1] + 0.07, p[2] * 1.04) @ RY(a) @ RX(lat) @ S(1.2, 0.35, 1.0))
    # the rim: a wall with battlements and a band of bronze
    for i in range(24):
        a = i * math.tau / 24
        s, c = math.sin(a), math.cos(a)
        m.blend = 0.014
        m.box(STONE_L if i % 2 else STONE, (0.145, 0.13, 0.085), T(s * 1.02, 0.90, 0.06 + c * 1.15) @ RY(a))
        m.sphere(BRONZE, 0.040, T(s * 1.10, 0.90, 0.06 + c * 1.24))
        if i % 2 == 0:
            m.box(STONE_L, (0.105, 0.115, 0.075), T(s * 1.02, 1.12, 0.06 + c * 1.15) @ RY(a))
    # corner towers
    TW = [(sx * 0.62, z) for z in (-0.46, 0.60) for sx in (-1, 1)]
    for i, (x, z) in enumerate(TW):
        lean = T(x, 1.18, z) @ RZ(-x * 0.16) @ RX((z - 0.06) * 0.12)
        for k in range(4):
            for j in range(7):
                a = j * math.tau / 7 + k * 0.45
                m.blend = 0.012
                m.box((STONE, STONE_L, STONE_D)[(j + k) % 3] if (j + k) % 3 < 2 else STONE, (0.098, 0.082, 0.050), lean @ T(math.sin(a) * 0.165, 0.07 + k * 0.150, math.cos(a) * 0.165) @ RY(a))
        m.blend = 0.03
        m.limb(STONE_D, tuple((lean @ T(0, -0.10, 0)).translation), tuple((lean @ T(0, 0.62, 0)).translation), 0.165, 0.160)
        for j in range(8):  # its battlements
            a = j * math.tau / 8
            m.blend = 0.010
            m.box(STONE_L, (0.064, 0.075, 0.046), lean @ T(math.sin(a) * 0.205, 0.68, math.cos(a) * 0.205) @ RY(a))
        for j in range(12):
            a = j * math.tau / 12
            m.sphere(BRONZE, 0.026, lean @ T(math.sin(a) * 0.205, 0.585, math.cos(a) * 0.205))
        m.force_clay = False
        col = (AQUA, ROSE, VIOLET, AQUA)[i]
        m.cyl(col, 0.150, 0.0, 0.50, lean @ T(0, 0.62, 0), segs=6, smooth=False)   # crystal roof
        for j in range(3):
            a = j * math.tau / 3 + 0.5
            m.cyl(col, 0.060, 0.0, 0.26, lean @ T(math.sin(a) * 0.10, 0.62, math.cos(a) * 0.10) @ RY(a) @ RX(0.35), segs=6, smooth=False)
        m.force_clay = True
    # the great prism on its own dais
    for i in range(12):
        a = i * math.tau / 12
        m.blend = 0.012
        m.box(STONE_L if i % 2 else STONE, (0.120, 0.105, 0.085), T(math.sin(a) * 0.36, 1.70, 0.08 + math.cos(a) * 0.38) @ RY(a))
    for i in range(10):
        a = i * math.tau / 10
        m.sphere(BRONZE, 0.042, T(math.sin(a) * 0.33, 1.83, 0.08 + math.cos(a) * 0.35))
    m.force_clay = False
    for i in range(9):
        a, o = i * 2.4, 0.082 * i ** 0.78
        x, z = math.sin(a) * o, 0.08 + math.cos(a) * o * 1.05
        m.cyl((AQUA, VIOLET, ROSE)[i % 3], 0.120 - 0.005 * i, 0.0, 0.86 - 0.060 * i + 0.08 * (i % 2), T(x, 1.66, z) @ RZ(-x * 1.5) @ RX((z - 0.08) * 1.4), segs=6, smooth=False)
    m.force_clay = True
    # neck and head: a battering ram with a beak
    absolute(m, "neck")
    m.blend = 0.08
    m.limb(SKIN, (0, 0.92, -0.80), (0, 1.02, -1.14), 0.33, 0.27)
    for i in range(3):
        m.blend = 0.014
        for j in range(7):
            a = (j - 3) * 0.46
            m.box((STONE, STONE_L)[(i + j) % 2], (0.110, 0.045, 0.062), T(math.sin(a) * 0.32, 0.95 + 0.035 * i + math.cos(a) * 0.30, -0.86 - 0.110 * i) @ RZ(-a) @ RX(0.2))
    absolute(m, "head")
    m.blend = 0.07
    m.sphere(SKIN, 0.300, T(0, 1.10, -1.30) @ S(1.05, 0.88, 1.08))
    m.sphere(SKIN, 0.225, T(0, 1.01, -1.52) @ S(1.02, 0.80, 1.0))
    m.blend = 0.014
    for i, (y, z, w, tilt) in enumerate(((1.375, -1.22, 0.235, 0.05), (1.330, -1.42, 0.220, 0.38), (1.215, -1.60, 0.190, 0.70))):   # faceted brow
        m.box(STONE_L if i == 1 else STONE, (w, 0.062, 0.125), T(0, y, z) @ RX(-tilt))
    for sx in (-1, 1):
        m.box(STONE, (0.085, 0.055, 0.170), T(sx * 0.255, 1.285, -1.36) @ RZ(-sx * 0.75) @ RX(-0.2))
        m.box(STONE_D, (0.050, 0.110, 0.150), T(sx * 0.300, 1.075, -1.24) @ RY(sx * 0.12))
        m.sphere(BRONZE, 0.040, T(sx * 0.345, 1.08, -1.24))
        m.sphere(DARK, 0.088, T(sx * 0.232, 1.165, -1.475) @ RY(-sx * 0.60) @ S(1.25, 0.72, 0.55))   # a deep socket with a light in it
    tube(m, BEAK, bez((0, 1.145, -1.58), (0, 1.12, -1.84), (0, 0.880, -1.80), 7), [0.120, 0.128, 0.122, 0.108, 0.088, 0.062, 0.034, 0.008])
    for sx in (-1, 1):
        tube(m, BEAK, bez((sx * 0.10, 1.03, -1.60), (sx * 0.16, 0.97, -1.58), (sx * 0.20, 0.96, -1.40), 5), [0.075, 0.072, 0.064, 0.052, 0.036, 0.012])
        tube(m, BEAK, bez((sx * 0.25, 0.96, -1.38), (sx * 0.44, 0.86, -1.60), (sx * 0.36, 1.08, -1.90), 8), [0.075, 0.074, 0.070, 0.064, 0.056, 0.046, 0.034, 0.020, 0.005])   # tusks
        m.sphere(BRONZE, 0.084, T(sx * 0.305, 0.915, -1.47) @ RX(0.8) @ S(1, 0.34, 1))
    absolute(m, "jaw")
    m.blend = 0.04
    m.sphere(SKIN_L, 0.190, T(0, 0.895, -1.46) @ S(1.02, 0.46, 1.25))
    for i in range(3):   # a beard of moss
        for j in range(4):
            spike(m, MOSS, ((j - 1.5) * 0.085, 0.86, -1.36 - 0.10 * i), ((j - 1.5) * 0.105, 0.66 - 0.03 * ((i + j) % 2), -1.34 - 0.08 * i), 0.046, n=4)
    m.force_clay = False
    absolute(m, "head")
    for sx in (-1, 1):
        m.sphere(WARM, 0.047, T(sx * 0.246, 1.168, -1.505) @ RY(-sx * 0.60) @ S(1.35, 0.75, 0.6), segs=12, rings=8)
    m.cyl(ROSE, 0.075, 0.0, 0.46, T(0, 1.38, -1.40) @ RX(-0.62), segs=6, smooth=False)   # a horn of crystal
    for sx in (-1, 1):
        m.cyl(AQUA, 0.048, 0.0, 0.26, T(sx * 0.11, 1.38, -1.30) @ RX(-0.40) @ RZ(-sx * 0.3), segs=6, smooth=False)
    m.force_clay = True
    for n in LEGS:
        sx = -1 if n[1] == "l" else 1
        f = n[0] == "f"
        a, b, c = [(sx * q[0], q[1], q[2]) for q in (F if f else B)]
        absolute(m, "leg_" + n)
        m.blend = 0.08
        m.limb(SKIN, a, b, 0.265, 0.200)
        m.blend = 0.014
        for i in range(3):   # slabs down the shoulder
            m.box((STONE_L, STONE, STONE_D)[i], (0.055, 0.105, 0.200 - 0.025 * i), T(a[0] + sx * (0.19 + 0.055 * i), a[1] + 0.02 - 0.155 * i, a[2]) @ RZ(sx * 0.42))
        absolute(m, "shin_" + n)
        m.blend = 0.03
        m.limb(STONE_D, b, (c[0], 0.20, c[2]), 0.185, 0.190)
        for k in range(2):   # drums of a pillar
            for j in range(8):
                q = j * math.tau / 8 + k * 0.4
                m.blend = 0.012
                m.box((STONE, STONE_L, STONE)[(j + k) % 3], (0.080, 0.080, 0.050), T(b[0] + math.sin(q) * 0.180, b[1] - 0.10 - 0.150 * k, b[2] + (c[2] - b[2]) * (0.3 + 0.4 * k) + math.cos(q) * 0.180) @ RY(q))
        absolute(m, "foot_" + n)
        m.blend = 0.03
        m.sphere(STONE_D, 0.235, T(c[0], 0.125, c[2] - 0.03) @ S(1.05, 0.55, 1.10))
        m.blend = 0.012
        for t in (-1, 0, 1):
            m.box(STONE_L, (0.070, 0.075, 0.090), T(c[0] + t * 0.155, 0.080, c[2] - 0.250 + abs(t) * 0.05) @ RY(-t * 0.35) @ RX(0.18))
    tp = bez((0, 0.80, 1.02), (0, 0.78, 1.42), (0, 0.42, 1.72), 6)
    for i in range(6):
        absolute(m, "tail1" if i < 3 else "tail2")
        r = 0.210 - 0.022 * i
        m.blend = 0.03
        m.seg(SKIN, tp[i], tp[i + 1], r, r - 0.022)
        m.blend = 0.012
        m.box(STONE_L if i % 2 else STONE, (r * 0.85, 0.050, 0.085), T(0, tp[i][1] + r * 0.88, tp[i][2] + 0.04) @ RX(0.35))
    absolute(m, "tail2")   # a mace of stone and crystal
    m.sphere(STONE_D, 0.170, T(0, 0.42, 1.76))
    for i in range(9):
        a, u = i * 2.4, math.acos(1 - 1.8 * (i + 0.5) / 9)
        d = (math.sin(u) * math.cos(a), math.cos(u), math.sin(u) * math.sin(a))
        m.box(STONE_L if i % 2 else STONE, (0.075, 0.060, 0.075), T(d[0] * 0.155, 0.42 + d[1] * 0.155, 1.76 + d[2] * 0.155) @ RY(-a + math.pi / 2) @ RX(u))
    m.force_clay = False
    for i in range(7):
        a, u = i * 2.4 + 0.8, math.acos(1 - 1.5 * (i + 0.5) / 7)
        m.cyl((AQUA, VIOLET, ROSE)[i % 3], 0.058, 0.0, 0.25, T(math.sin(u) * math.cos(a) * 0.14, 0.42 + math.cos(u) * 0.14, 1.76 + math.sin(u) * math.sin(a) * 0.14) @ RY(-a + math.pi / 2) @ RX(u), segs=6, smooth=False)
    # stage 1: lit windows and a second ring of crystal between the battlements
    for i, (x, z) in enumerate(TW):
        lean = T(x, 1.18, z) @ RZ(-x * 0.16) @ RX((z - 0.06) * 0.12)
        absolute(m, "chest", 1)
        for j in range(5):
            a = j * math.tau / 5 + 0.3
            m.sphere(WARM, 0.050, lean @ T(math.sin(a) * 0.215, 0.36, math.cos(a) * 0.215) @ RY(a) @ S(0.62, 1.45, 0.42), segs=8, rings=6)
        for j in range(5):
            a = j * math.tau / 5
            m.cyl((ROSE, VIOLET, AQUA, ROSE)[i], 0.056, 0.0, 0.44, lean @ T(math.sin(a) * 0.17, 0.66, math.cos(a) * 0.17) @ RY(a) @ RX(0.34), segs=6, smooth=False)
    for i in range(12):
        a = (i + 0.5) * math.tau / 12
        m.cyl((AQUA, VIOLET, ROSE)[i % 3], 0.082, 0.0, 0.42 + 0.10 * (i % 2), T(math.sin(a) * 1.00, 0.98, 0.06 + math.cos(a) * 1.13) @ RY(a) @ RX(0.72), segs=6, smooth=False)
    absolute(m, "chest", 2)   # stage 2: the spire
    m.cyl(AQUA, 0.215, 0.0, 1.85, T(0, 1.66, 0.08), segs=6, smooth=False)
    for i in range(10):
        a = i * math.tau / 10
        o = 0.24 + 0.05 * (i % 2)
        m.cyl((ROSE, VIOLET)[i % 2], 0.115, 0.0, 1.20 - 0.35 * (i % 2), T(math.sin(a) * o, 1.62, 0.08 + math.cos(a) * o) @ RY(a) @ RX(0.26 + 0.16 * (i % 2)), segs=6, smooth=False)
    m.force_clay = True
    m.cur_stage = 0
    clips(m, ("tail1", "tail2"), stride=16, run_stride=28, bob=0.022, run_bob=0.055, heavy=True, jaw="jaw")
    m.actions["swim"] = m.actions["walk"]
    return m

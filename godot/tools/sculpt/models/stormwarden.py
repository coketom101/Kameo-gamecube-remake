"""Stormwarden (original design): Duskwarden and Stormtail fused. The night watchman with the weather under its command: an owl
mask with a marten's ruff and ears, folded wings the colour of a thunderhead, a storm cloud where its robes should end, and a
glaive with a fork of lightning at each end. Stage 1 crowns it with forks, stage 2 hangs a wheel of thunder behind it."""
import math

from k64blend import Model, T, S, RX, RY, RZ, loop, sinf
from quad import absolute, spike, tube, bez
from models.duskwarden import feather, motions, FOLDS
from models.blazecrest import plume

ROBE = (0.16, 0.20, 0.42)
ROBE_D = (0.07, 0.09, 0.22)
ROBE_L = (0.34, 0.42, 0.76)
FUR = (0.30, 0.35, 0.58)
FUR_L = (0.62, 0.68, 0.90)
CREAM = (0.94, 0.92, 0.84)
CREAM_D = (0.66, 0.60, 0.56)
CLOUD = (0.60, 0.66, 0.86)
CLOUD_D = (0.28, 0.32, 0.54)
FEATHER = (0.10, 0.12, 0.26)
FEATHER_L = (0.38, 0.46, 0.80)
GOLD = (0.90, 0.68, 0.26)
STEEL = (0.76, 0.82, 0.94)
WOOD = (0.16, 0.14, 0.22)
BEAK = (0.24, 0.20, 0.26)
VOID = (0.03, 0.03, 0.08)
BOLT = (1.0, 0.88, 0.28)
BOLT_B = (0.58, 0.88, 1.0)


def fork(m, col, pts, w):
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        k = 1 - i / len(pts) * 0.6
        m.tongue(col, [a, tuple((a[j] + b[j]) / 2 for j in range(3)), b], [w * k, w * k * 1.1, w * k * 0.7], sides=5)


def build():
    m = Model("stormwarden").glows(BOLT, BOLT_B)
    m.TRIS, m.PAINT, m.RAGGED, m.SCALE, m.SKIN = 20000, 0.004, 0.014, 1.7, 0.05
    m.dense = lambda p: 1 + 1.2 * (p[:, 1] > 1.60) * (abs(p[:, 0]) < 0.4)
    m.surf = {CREAM: "fur", CREAM_D: "fur", FUR: "fur", FUR_L: "fur", CLOUD: "hair", CLOUD_D: "hair", BEAK: "horn", GOLD: "metal", STEEL: "metal", WOOD: "leather", FEATHER: "hair", FEATHER_L: "hair", "*": "cloth"}
    m.force_clay = True
    m.bone("hips", (0, 1.00, 0.02))
    m.bone("spine", (0, 1.14, 0.02), "hips")
    m.bone("chest", (0, 1.36, 0.0), "spine")
    m.bone("head", (0, 1.70, -0.06), "chest")
    m.bone("jaw", (0, 1.72, -0.20), "head")
    for name, k in FOLDS:
        a = k * math.pi / 2
        m.bone(name, (math.sin(a) * 0.14, 0.92, -math.cos(a) * 0.14), "hips")
    for s, x in (("l", -1), ("r", 1)):
        m.bone("arm_" + s, (x * 0.27, 1.52, 0), "chest")
        m.bone("fore_" + s, (x * 0.46, 1.24, -0.02), "arm_" + s)
        m.bone("hand_" + s, (x * 0.50, 1.02, -0.24), "fore_" + s)
        m.bone("cape_" + s, (x * 0.18, 1.56, 0.14), "chest")
    m.bone("tail1", (0, 0.86, 0.20), "hips")
    m.bone("tail2", (0, 0.72, 0.62), "tail1")
    m.bone("tail3", (0, 0.92, 1.02), "tail2")
    # short robes that turn into cloud
    n = 18
    for i in range(n):
        a = i * math.tau / n
        absolute(m, FOLDS[int(round(a / (math.pi / 2))) % 4][0])
        s, c = math.sin(a), -math.cos(a)
        m.blend = 0.03
        tube(m, (ROBE, ROBE_D, ROBE, ROBE_L)[i % 4], bez((s * 0.18, 1.02, c * 0.16), (s * 0.27, 0.78, c * 0.25), (s * 0.34, 0.50 + 0.05 * (i % 3), c * 0.32), 6), [0.078, 0.078, 0.078, 0.074, 0.064, 0.044, 0.010])
    for i in range(4):
        absolute(m, FOLDS[i][0])
        a = i * math.pi / 2
        m.blend = 0.06
        m.limb(CLOUD_D, (0, 0.92, 0.02), (math.sin(a) * 0.16, 0.42, -math.cos(a) * 0.16 + 0.03), 0.18, 0.17)
    for i in range(34):  # the cloud: billows that shrink towards the ground
        a, t = i * 2.4, (i + 0.5) / 34
        absolute(m, FOLDS[int(round((a % math.tau) / (math.pi / 2))) % 4][0])
        m.blend = 0.035
        w = 0.34 * math.sin(math.pi * (0.28 + 0.66 * t))
        r = 0.150 - 0.070 * t + 0.022 * math.sin(i * 1.7)
        m.sphere((CLOUD, CLOUD_D, CLOUD, FUR_L)[i % 4] if t < 0.7 else CLOUD_D, r, T(math.sin(a) * w, 0.62 - 0.52 * t, -math.cos(a) * w + 0.03) @ S(1.1, 0.86, 1.1))
    absolute(m, "hips")
    m.blend = 0.05
    m.sphere(ROBE, 0.225, T(0, 1.02, 0.01) @ S(1.0, 0.85, 0.88))
    m.blend = 0.008
    for i in range(22):
        a = i * math.tau / 22
        m.sphere(GOLD, 0.028, T(math.sin(a) * 0.212, 1.105, 0.01 - math.cos(a) * 0.186))
    m.sphere(GOLD, 0.080, T(0, 1.10, -0.190) @ S(1, 1, 0.5))
    absolute(m, "spine")
    m.blend = 0.05
    m.sphere(ROBE, 0.205, T(0, 1.22, 0.01) @ S(1.0, 1.05, 0.86))
    absolute(m, "chest")
    m.sphere(ROBE, 0.265, T(0, 1.42, 0.0) @ S(1.12, 0.88, 0.86))
    m.blend = 0.02
    m.sphere(CREAM, 0.17, T(0, 1.40, -0.135) @ S(0.86, 1.25, 0.55))   # the marten's bib
    for r in range(3):  # ruff of fur
        k = 18 - r * 2
        for i in range(k):
            a = (i + 0.5 * (r % 2)) * math.tau / k
            s, c = math.sin(a), math.cos(a)
            front = c < -0.55
            m.blend = 0.014
            p = (s * (0.30 - 0.075 * r), 1.545 + r * 0.055, c * (0.225 - 0.045 * r))
            spike(m, (CREAM if (i + r) % 2 else CREAM_D) if front else (FUR, FUR_L, FEATHER_L)[(i + r) % 3], p, (p[0] + s * (0.21 - 0.03 * r), p[1] - 0.20 - 0.04 * front, p[2] + c * 0.17), 0.072, n=5, bend=(s * 0.03, 0.04, c * 0.03))
    for s, sx in (("l", -1), ("r", 1)):  # wings, folded like a cloak until it flies
        absolute(m, "cape_" + s)
        m.blend = 0.03
        tube(m, FUR, bez((sx * 0.14, 1.54, 0.14), (sx * 0.38, 1.86, 0.18), (sx * 0.50, 1.50, 0.26), 6), [0.080, 0.090, 0.090, 0.085, 0.080, 0.070, 0.050])
        fl = lambda x, y, z: (sx * x, y, z)
        for r, (cnt, L0, w) in enumerate(((9, 1.22, 0.092), (8, 0.74, 0.084), (7, 0.42, 0.074))):
            for i in range(cnt):
                t = i / (cnt - 1)
                q = bez((0.12, 1.55, 0.15), (0.38, 1.86, 0.19), (0.53, 1.50, 0.27), 20)[int(3 + 16 * t)]
                L = L0 * (0.74 + 0.26 * math.sin(math.pi * (0.22 + 0.62 * t)))
                d = (0.02 + 0.34 * t, -0.95, 0.16 - 0.04 * t)
                b = tuple(q[k] + d[k] * L for k in range(3))
                mid = tuple((q[k] + b[k]) / 2 + (0.03, 0, 0.05)[k] for k in range(3))
                m.blend = 0.010
                off = -0.022 * r
                plume(m, ((FEATHER, ROBE, FEATHER_L) if r == 0 else ((ROBE, FEATHER_L, FUR_L) if r == 1 else (FUR, FUR_L, CREAM))), (fl(q[0], q[1], q[2] - off), fl(mid[0], mid[1], mid[2] - off), fl(b[0], b[1], b[2] - off)), w, (sx * 0.30, 0.10, 0.95), 0.18, 8)
        m.force_clay = False
        for i in (1, 4, 7):  # a fork down three of the long feathers
            t = i / 8
            x, z = 0.20 + 0.36 * t, 0.36
            fork(m, BOLT_B, [fl(x, 1.12, z), fl(x + 0.05, 0.98, z + 0.02), fl(x - 0.01 + 0.05 * t, 0.92, z + 0.02), fl(x + 0.07 * t + 0.03, 0.72, z + 0.02)], 0.017)
        m.force_clay = True
    absolute(m, "head")
    m.blend = 0.04
    m.sphere(FUR, 0.255, T(0, 1.86, 0.0) @ S(1.06, 1.0, 1.0))
    m.sphere(FUR, 0.15, T(0, 1.68, 0.0))
    m.blend = 0.018
    for sx in (-1, 1):  # the mask: two discs with rays
        X = T(sx * 0.105, 1.875, -0.225) @ RY(-sx * 0.42)
        m.sphere(CREAM, 0.136, X @ S(1.0, 1.10, 0.34))
        for i in range(16):
            a = i * math.tau / 16
            m.blend = 0.008
            p = (X @ T(math.sin(a) * 0.088, math.cos(a) * 0.098, -0.028)).translation
            q = (X @ T(math.sin(a) * 0.168, math.cos(a) * 0.182, 0.020)).translation
            m.limb(CREAM if i % 2 else CREAM_D, tuple(p), tuple(q), 0.019, 0.009)
        m.blend = 0.006
        m.sphere(VOID, 0.076, X @ T(0, 0, -0.034) @ S(1.0, 1.0, 0.30))
        m.blend = 0.014
        tube(m, FUR_L, bez((sx * 0.02, 1.915, -0.310), (sx * 0.16, 2.05, -0.26), (sx * 0.36, 2.16, -0.10), 8), [0.028, 0.036, 0.040, 0.041, 0.038, 0.032, 0.024, 0.015, 0.005])   # brow
        pts = bez((sx * 0.14, 2.02, -0.06), (sx * 0.22, 2.24, -0.02), (sx * 0.27, 2.50, 0.10), 8)   # tall ears with a tuft
        for i, p in enumerate(pts):
            t = i / 8
            m.sphere(FEATHER if t > 0.62 else FUR, 0.098 * (1 - t) ** 0.62 * (1 + 0.4 * t) + 0.008, T(*p) @ RY(-sx * 0.3) @ S(1, 1.3, 0.42))
        for i, p in enumerate(pts[1:6]):
            m.sphere(CREAM, 0.052 * (1 - i / 8), T(p[0] - sx * 0.005, p[1], p[2] - 0.036) @ RY(-sx * 0.3) @ S(1, 1.3, 0.32))
    m.blend = 0.012
    tube(m, BEAK, bez((0, 1.925, -0.300), (0, 1.865, -0.415), (0, 1.735, -0.350), 7), [0.026, 0.040, 0.045, 0.042, 0.035, 0.024, 0.013, 0.004])
    m.sphere(GOLD, 0.046, T(0, 1.995, -0.275) @ S(1, 1.3, 0.5))
    absolute(m, "jaw")
    m.sphere(BEAK, 0.030, T(0, 1.770, -0.295) @ S(0.8, 0.5, 1.2))
    absolute(m, "head")
    m.force_clay = False
    for sx in (-1, 1):
        m.sphere(BOLT, 0.050, T(sx * 0.116, 1.875, -0.280) @ RY(-sx * 0.42) @ S(1.0, 1.0, 0.35), segs=14, rings=8)
    m.force_clay = True
    for sx in (-1, 1):
        m.sphere(VOID, 0.020, T(sx * 0.119, 1.875, -0.300) @ RY(-sx * 0.42) @ S(0.8, 1.2, 0.4))
    for s, x in (("l", -1), ("r", 1)):
        A, E, H = (x * 0.27, 1.50, 0), (x * 0.46, 1.24, -0.02), (x * 0.50, 1.02, -0.24)
        absolute(m, "arm_" + s)
        m.blend = 0.04
        m.limb(ROBE, A, E, 0.105, 0.085)
        m.blend = 0.012
        for i in range(3):  # gold pauldron
            m.sphere(GOLD if i % 2 == 0 else ROBE_L, 1.0, T(x * (0.31 + 0.045 * i), 1.555 - 0.075 * i, -0.02) @ RZ(-x * (0.6 + 0.2 * i)) @ S(0.120 - 0.012 * i, 0.042, 0.130 - 0.012 * i))
        absolute(m, "fore_" + s)
        m.blend = 0.03
        m.limb(FUR, E, H, 0.080, 0.075)
        m.blend = 0.012
        for i in range(3):
            q = tuple(E[k] + (H[k] - E[k]) * (0.45 + 0.22 * i) for k in range(3))
            m.sphere(GOLD if i % 2 == 0 else ROBE_L, 0.092, T(*q) @ RX(0.85) @ S(1, 0.36, 1))
        absolute(m, "hand_" + s)
        m.blend = 0.02
        m.sphere(FUR, 0.066, T(H[0], H[1] - 0.045, H[2] - 0.055))
        for k in range(4):
            y = H[1] - 0.095 + 0.030 * k
            tube(m, BEAK, bez((H[0] + x * 0.045, y, H[2] - 0.06), (H[0] + x * 0.060, y, H[2] - 0.155), (H[0] - x * 0.030, y - 0.006, H[2] - 0.165), 5), [0.023, 0.023, 0.021, 0.018, 0.013, 0.004])
    # the glaive: a crescent above, a fork of lightning at each end
    absolute(m, "hand_r")
    px, pz = 0.498, -0.36
    m.blend = 0.01
    m.limb(WOOD, (px, 0.42, pz), (px, 2.10, pz), 0.030, 0.030)
    for y in (0.46, 0.70, 1.32, 1.72, 2.04):
        m.sphere(GOLD, 0.046, T(px, y, pz) @ S(1, 0.7, 1))
    R, cy = 0.36, 2.40
    for u in (-1, 1):
        for i in range(13):  # two horns of steel around the fork
            a = math.pi / 2 + u * (2.75 - 1.95 * i / 12)
            th = 0.082 * math.sin(math.pi * min(0.96, 0.18 + 0.80 * i / 12)) + 0.008
            m.sphere(STEEL, 1.0, T(px, cy + math.sin(a) * R, pz - math.cos(a) * R) @ RX(a) @ S(0.020, 0.055, th))
    m.force_clay = False
    fork(m, BOLT, [(px, 2.08, pz), (px, 2.32, pz - 0.07), (px, 2.40, pz + 0.06), (px, 2.66, pz - 0.05), (px, 2.74, pz + 0.04), (px, 3.02, pz - 0.02)], 0.046)
    fork(m, BOLT, [(px, 0.44, pz), (px, 0.32, pz + 0.05), (px, 0.26, pz - 0.05), (px, 0.10, pz + 0.01)], 0.036)
    for i in range(7):  # lightning in the cloud
        a = i * math.tau / 7 + 0.2
        absolute(m, FOLDS[int(round((a % math.tau) / (math.pi / 2))) % 4][0])
        s, c = math.sin(a), -math.cos(a)
        fork(m, BOLT_B if i % 2 else BOLT, [(s * 0.41, 0.60, c * 0.41), (s * 0.47 + c * 0.06, 0.46, c * 0.47 - s * 0.06), (s * 0.43 - c * 0.04, 0.40, c * 0.43 + s * 0.04), (s * 0.40 + c * 0.03, 0.20, c * 0.40), (s * 0.30, 0.03, c * 0.30)], 0.022)
    m.force_clay = True
    # the tail: marten fur, then a cloud of its own
    tp = bez((0, 0.86, 0.18), (0, 0.44, 0.72), (0, 1.02, 1.16), 9)
    for i in range(9):
        absolute(m, "tail1" if i < 4 else ("tail2" if i < 7 else "tail3"))
        m.blend = 0.03
        m.seg(FUR, tp[i], tp[i + 1], 0.085 + 0.012 * i, 0.097 + 0.012 * i)
        for u in range(5):
            a = u * math.tau / 5 + i
            m.blend = 0.014
            p = tp[i]
            spike(m, FUR_L if u % 2 else FUR, p, (p[0] + math.sin(a) * (0.17 + 0.012 * i), p[1] + math.cos(a) * (0.17 + 0.012 * i) + 0.03, p[2] + 0.17), 0.055, n=4)
    for i in range(15):
        a, t = i * 2.4, i / 14
        absolute(m, "tail3" if t > 0.25 else "tail2")
        m.blend = 0.03
        m.sphere((CLOUD, CLOUD_D, FUR_L)[i % 3], 0.165 - 0.060 * t, T(math.sin(a) * 0.12 * (1 - t * 0.5), 0.92 + 0.42 * t, 1.08 + 0.16 * t + math.cos(a) * 0.10))
    m.force_clay = False
    for i in range(4):
        absolute(m, "tail3")
        a = i * math.pi / 2 + 0.4
        s, c = math.sin(a), math.cos(a)
        fork(m, BOLT if i % 2 else BOLT_B, [(s * 0.20, 0.96, 1.10 + c * 0.18), (s * 0.27, 1.12, 1.13 + c * 0.22), (s * 0.21, 1.18, 1.16 + c * 0.17), (s * 0.24, 1.42, 1.24 + c * 0.16)], 0.020)
    for i in range(7):  # stage 1: a crown of forks
        a = (i - 3) * 0.34
        absolute(m, "head", 1)
        s, c = math.sin(a), math.cos(a)
        L = 0.42 + 0.14 * (i % 2)
        fork(m, BOLT_B if i % 2 else BOLT, [(s * 0.18, 2.02 + c * 0.05, 0.04), (s * (0.20 + L * 0.40) + 0.04, 2.05 + c * L * 0.45, 0.08), (s * (0.20 + L * 0.44) - 0.03, 2.05 + c * L * 0.60, 0.09), (s * (0.20 + L), 2.05 + c * L * 1.15, 0.14)], 0.026)
    absolute(m, "chest", 2)  # stage 2: the wheel of thunder
    c = lambda q, R: (math.sin(q) * R, 1.62 + math.cos(q) * R, 0.42)
    for i in range(12):
        a = i * math.tau / 12
        fork(m, BOLT_B, [c(a, 1.00), c(a + 0.17, 1.10), c(a + 0.30, 0.94), c(a + math.tau / 12, 1.00)], 0.024)
        p, k = c(a, 1.00), 0.16 if i % 2 == 0 else 0.10
        m.sphere(BOLT, 0.050 if i % 2 else 0.075, T(*p), segs=10, rings=7)
        fork(m, BOLT, [p, c(a + 0.05, 1.00 + k), c(a - 0.04, 1.00 + k * 1.3), c(a, 1.00 + k * 2.4)], 0.028)
    m.force_clay = True
    m.cur_stage = 0
    motions(m)
    n = 12
    for nm in m.actions:
        f, keys, root = m.actions[nm]
        if f >= 20 and "tail1" not in keys:
            k = 1 if f < 50 else 2
            for i in range(3):
                keys["tail%d" % (i + 1)] = loop(f, n, lambda a, i=i: (sinf(a * k - i * 0.13) * 8 - (10 if nm in ("run", "charge") else 0), sinf(a - i * 0.14) * 12, 0))
    return m

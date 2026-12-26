"""Briardrake (original design): Clingtail and Bramblemaw fused. A dragon that grew instead of hatching: a gecko's wide smile and
amber toe pads, a mane of petals, wings of living leaf, a thorned tail that curls like a fern, and two snapping buds on vines
at its shoulders. Stage 1 brings the thorns and blossoms out, stage 2 a crown of golden petals and a burning heart."""
import math

from k64blend import Model, T, S, RX, RY, RZ, loop, sinf
from quad import absolute, clips, leg_bones, spike, tube, bez, LEGS
from models.blazecrest import plume

HIDE = (0.20, 0.42, 0.16)
HIDE_D = (0.10, 0.23, 0.12)
SPOT = (0.56, 0.70, 0.22)
BELLY = (0.90, 0.80, 0.54)
PAD = (0.98, 0.56, 0.16)
LEAF = (0.36, 0.66, 0.18)
LEAF_L = (0.68, 0.86, 0.30)
BARK = (0.32, 0.20, 0.17)
PETAL = (0.72, 0.10, 0.34)
PETAL_L = (1.0, 0.42, 0.58)
GOLD = (1.0, 0.72, 0.22)
THORN = (0.92, 0.82, 0.58)
MOUTH = (0.40, 0.07, 0.14)
GLOW = (1.0, 0.52, 0.12)
EYE = (1.0, 0.76, 0.14)
DARK = (0.05, 0.05, 0.04)


def build():
    m = Model("briardrake")
    m.TRIS, m.PAINT, m.RAGGED, m.SCALE, m.SKIN = 20000, 0.004, 0.016, 1.6, 0.045
    m.dense = lambda p: 1 + 1.1 * (p[:, 2] < -0.85) * (p[:, 1] > 1.05)
    m.surf = {LEAF: "cloth", LEAF_L: "cloth", PETAL: "cloth", PETAL_L: "cloth", GOLD: "cloth", PAD: "wet", MOUTH: "wet", DARK: "eye", THORN: "horn", BARK: "horn", "*": "leather"}
    m.force_clay = True
    m.glows(GLOW)
    m.bone("hips", (0, 0.82, 0.50))
    m.bone("chest", (0, 0.88, -0.10), "hips")
    m.bone("neck", (0, 1.02, -0.46), "chest")
    m.bone("neck2", (0, 1.34, -0.66), "neck")
    m.bone("head", (0, 1.60, -0.80), "neck2")
    m.bone("jaw", (0, 1.52, -0.86), "head")
    for i, p in enumerate(((0, 0.84, 0.82), (0, 0.72, 1.18), (0, 0.80, 1.56), (0, 1.08, 1.80))):
        m.bone("tail%d" % (i + 1), p, "tail%d" % i if i else "hips")
    for s, sx in (("l", -1), ("r", 1)):
        m.bone("wing_" + s, (sx * 0.18, 1.12, -0.12), "chest")
        m.bone("bud_" + s, (sx * 0.26, 1.02, -0.34), "chest")
        m.bone("bit_" + s, (sx * 0.62, 1.22, -0.80), "bud_" + s)
    F = ((0.26, 0.82, -0.32), (0.44, 0.50, -0.26), (0.40, 0.13, -0.38))
    B = ((0.24, 0.80, 0.50), (0.42, 0.50, 0.38), (0.38, 0.14, 0.60))
    leg_bones(m, F, B)
    absolute(m, "chest")
    m.blend = 0.12
    m.sphere(HIDE, 0.36, T(0, 0.90, -0.24) @ S(0.98, 1.0, 1.05))
    m.sphere(HIDE, 0.30, T(0, 0.86, 0.12) @ S(0.96, 0.92, 1.35))
    absolute(m, "hips")
    m.sphere(HIDE, 0.32, T(0, 0.84, 0.50) @ S(0.98, 0.94, 1.08))
    m.blend = 0.02
    for i in range(12):  # belly plates
        z = -0.50 + i * 0.105
        absolute(m, "chest" if z < 0.28 else "hips")
        m.sphere(BELLY, 0.22 - 0.05 * abs(i - 4) / 8, T(0, 0.66 + 0.10 * max(0, -z - 0.28), z) @ RX(0.35) @ S(0.92, 0.42, 0.44))
    for i in range(26):  # spots
        a = 0.75 + 0.62 * ((i * 5) % 7) / 6
        sx = -1 if i % 2 else 1
        z = -0.46 + (i // 2) * 0.095
        absolute(m, "chest" if z < 0.28 else "hips")
        m.blend = 0.012
        r = 0.335 if z < 0 else 0.300
        m.sphere(SPOT if i % 3 else HIDE_D, 0.040 + 0.016 * (i % 3), T(sx * math.sin(a) * r, 0.88 + math.cos(a) * r, z) @ RZ(-sx * a) @ S(1, 0.35, 1.2))
    # neck in an S, plated in front
    nk = bez((0, 1.00, -0.40), (0, 1.40, -0.52), (0, 1.64, -0.84), 10)
    for i in range(10):
        absolute(m, "neck" if i < 5 else "neck2")
        r = 0.235 - 0.0095 * i
        m.blend = 0.05
        m.seg(HIDE, nk[i], nk[i + 1], r, r - 0.0095)
        m.blend = 0.014
        d = (nk[min(10, i + 1)][1] - nk[i][1], nk[min(10, i + 1)][2] - nk[i][2])
        L = math.hypot(*d)
        m.sphere(BELLY, r * 0.86, T(0, nk[i][1] + d[1] / L * r * 0.45, nk[i][2] - d[0] / L * r * 0.45) @ RX(0.9 + 0.05 * i) @ S(0.92, 0.36, 0.85))
    for i in range(20):  # leaves lying down the spine
        t = i / 19
        if t < 0.42:
            p = nk[int(9 - t / 0.42 * 9)]
            p = (0, p[1] + 0.12, p[2] + 0.15)
            absolute(m, "neck2" if t < 0.21 else "neck")
        else:
            z = -0.38 + (t - 0.42) / 0.58 * 1.14
            p = (0, 1.24 - 0.10 * max(0, z) - 0.05 * max(0, z - 0.4), z)
            absolute(m, "chest" if z < 0.28 else "hips")
        for sx in (-1, 1):
            m.blend = 0.010
            q = (sx * 0.17, p[1] + 0.05, p[2] + 0.24)
            plume(m, (HIDE_D, LEAF, LEAF_L), (p, (sx * 0.08, p[1] + 0.12, p[2] + 0.10), q), 0.070, (0, 1, 0.2), 0.20, 6)
    absolute(m, "head")
    m.blend = 0.055
    m.sphere(HIDE, 0.225, T(0, 1.70, -0.90) @ S(1.12, 0.84, 1.05))
    m.sphere(HIDE, 0.170, T(0, 1.665, -1.12) @ S(1.22, 0.66, 1.15))
    m.sphere(HIDE_D, 0.12, T(0, 1.800, -0.98) @ S(1.0, 0.42, 1.6))
    m.blend = 0.014
    m.sphere(MOUTH, 0.185, T(0, 1.605, -1.05) @ S(1.12, 0.30, 1.30))
    for sx in (-1, 1):
        m.blend = 0.02
        m.sphere(DARK, 0.018, T(sx * 0.075, 1.735, -1.295))   # nostril
        m.sphere(HIDE, 0.045, T(sx * 0.075, 1.725, -1.265))
        m.sphere(HIDE, 0.096, T(sx * 0.165, 1.785, -0.965))   # eye turret, as geckos have
        # brow leaves swept back as horns
        plume(m, (BARK, BARK, THORN), ((sx * 0.13, 1.86, -0.90), (sx * 0.24, 2.10, -0.80), (sx * 0.30, 2.16, -0.42)), 0.052, (0, 1, 0), 0.85, 9)
        plume(m, (BARK, BARK, THORN), ((sx * 0.20, 1.76, -0.80), (sx * 0.38, 1.86, -0.70), (sx * 0.46, 1.80, -0.42)), 0.040, (0, 1, 0), 0.85, 8)
        m.blend = 0.014
        tube(m, HIDE_D, [(sx * 0.075, 1.865, -1.090), (sx * 0.195, 1.895, -1.035), (sx * 0.285, 1.850, -0.92)], [0.022, 0.036, 0.012])
        e = T(sx * 0.222, 1.795, -1.036) @ RY(-sx * 0.72)
        m.blend = 0.004
        m.sphere(DARK, 0.078, e @ T(0, 0, 0.012) @ S(1.08, 0.98, 0.66))
        m.eye(e, 0.068, 0.066, EYE, iris_r=0.88, pupil=(0.30, 0.62), slit=True, white=(1.0, 0.94, 0.66), depth=0.80)
        for i in range(6):  # small teeth along the wide smile
            t = i / 5
            p = (sx * (0.200 - 0.02 * t - 0.09 * t * t), 1.622, -0.98 - 0.30 * t)
            spike(m, THORN, p, (p[0] * 1.02, 1.560 - 0.03 * (i == 4), p[2] - 0.01), 0.017, n=3)
    # the mane: three rings of petals behind the jaw
    for r in range(3):
        cnt = 11
        for i in range(cnt):
            a = (i + 0.5 * (r % 2)) * math.tau / cnt
            s, c = math.sin(a), math.cos(a)
            absolute(m, "neck2" if r else "head")
            o = (0, 1.635 - 0.060 * r, -0.775 + 0.055 * r)
            k = 1.0 + 0.16 * r
            p0 = (s * 0.15, o[1] + c * 0.13, o[2])
            p1 = (s * 0.32 * k, o[1] + c * 0.29 * k, o[2] - 0.02)
            p2 = (s * 0.45 * k, o[1] + c * 0.40 * k, o[2] + 0.22)
            m.blend = 0.008
            plume(m, ((PETAL, PETAL, PETAL_L), (PETAL, PETAL_L, PETAL_L), (LEAF, LEAF, LEAF_L))[r], (p0, p1, p2), 0.125, (s * 0.5, c * 0.5, -0.8), 0.13, 8)
    absolute(m, "jaw")
    m.blend = 0.03
    m.sphere(BELLY, 0.165, T(0, 1.545, -1.05) @ S(1.18, 0.36, 1.35))
    for i in range(3):
        spike(m, THORN, (0.0, 1.52, -1.20 + i * 0.09), (0, 1.41 + 0.02 * i, -1.19 + i * 0.12), 0.028, n=4)
    for n in LEGS:
        sx = -1 if n[1] == "l" else 1
        f = n[0] == "f"
        a, b, c = [(sx * q[0], q[1], q[2]) for q in (F if f else B)]
        absolute(m, "leg_" + n)
        m.blend = 0.07
        m.seg(HIDE, a, b, 0.150 if f else 0.180, 0.092)
        m.blend = 0.010
        for i in range(3):
            q = (a[0] + (b[0] - a[0]) * (0.25 + 0.28 * i) + sx * 0.10, a[1] + (b[1] - a[1]) * (0.25 + 0.28 * i) + 0.03, a[2] + 0.02)
            plume(m, (HIDE_D, LEAF, LEAF_L), (q, (q[0] + sx * 0.09, q[1] + 0.02, q[2] + 0.06), (q[0] + sx * 0.11, q[1] - 0.10, q[2] + 0.17)), 0.062, (sx, 0.4, 0), 0.22, 6)
        absolute(m, "shin_" + n)
        m.blend = 0.03
        m.sphere(HIDE, 0.094, T(*b))
        m.seg(HIDE, b, c, 0.088, 0.066)
        spike(m, THORN, (b[0], b[1], b[2] + 0.07), (b[0] + sx * 0.03, b[1] + 0.08, b[2] + 0.24), 0.034)
        absolute(m, "foot_" + n)
        zf = c[2] - 0.06
        m.sphere(HIDE_D, 0.105, T(c[0], 0.085, zf) @ S(1.1, 0.62, 1.1))
        for t in range(-2, 3):
            q = (c[0] + math.sin(t * 0.52) * 0.215, 0.050, zf - math.cos(t * 0.52) * 0.215)
            m.blend = 0.014
            m.limb(HIDE, (c[0], 0.080, zf), q, 0.042, 0.032)
            m.sphere(PAD, 0.052, T(q[0], 0.042, q[2]) @ S(1.1, 0.62, 1.1))
            m.sphere(HIDE_D, 0.040, T(q[0], 0.068, q[2]) @ S(1, 0.5, 1))
    # tail with a fern curl
    tp = bez((0, 0.84, 0.80), (0, 0.44, 1.50), (0, 1.02, 1.78), 10)
    cur = [(0, 1.30 + math.sin(-1.2 + k * 0.62) * (0.27 - 0.020 * k), 1.72 + math.cos(-1.2 + k * 0.62) * (0.27 - 0.020 * k)) for k in range(11)]
    tp = tp + cur[1:]
    for i in range(len(tp) - 1):
        r = 0.185 * (1 - i / 24) ** 1.5 * (1 if i < 10 else 0.95) + 0.012
        absolute(m, "tail1" if i < 4 else ("tail2" if i < 7 else ("tail3" if i < 11 else "tail4")))
        m.blend = 0.035 if i < 11 else 0.012
        m.seg(HIDE if i < 13 else LEAF, tp[i], tp[i + 1], r, r * 0.94)
        m.blend = 0.010
        if i < 11:
            m.sphere(BELLY, r * 0.85, T(0, tp[i][1] - r * 0.42, tp[i][2]) @ S(0.9, 0.7, 0.9))
        for sx in (-1, 1):
            if i % 2 == 0 and i < 12:
                spike(m, THORN, (sx * r * 0.55, tp[i][1] + r * 0.62, tp[i][2]), (sx * (r + 0.06), tp[i][1] + r + 0.12, tp[i][2] + 0.10), 0.034, n=4)
            elif 1 < i < 17:
                q = tp[i]
                plume(m, (HIDE_D, LEAF, LEAF_L), (q, (sx * (r + 0.05), q[1] + 0.03, q[2] + 0.03), (sx * (r + 0.17 - 0.004 * i), q[1] + 0.06, q[2] + 0.12)), 0.052, (0, 1, -0.4), 0.18, 6)
    # wings: fans of long leaves on a bark arm
    for s, sx in (("l", -1), ("r", 1)):
        absolute(m, "wing_" + s)
        fl = lambda x, y, z: (sx * x, y, z)
        m.blend = 0.02
        arm = bez((0.16, 1.10, -0.12), (0.38, 1.56, -0.22), (0.62, 1.86, 0.06), 8)
        tube(m, BARK, [fl(*q) for q in arm], [0.062, 0.058, 0.052, 0.048, 0.044, 0.040, 0.034, 0.028, 0.020])
        spike(m, THORN, fl(*arm[8]), fl(0.70, 2.02, 0.00), 0.030)
        for i in range(8):
            t = i / 7
            q = arm[8 - int(t * 7)]
            an = 1.05 - 1.35 * t
            L = 0.98 - 0.30 * t + 0.10 * math.sin(i * 1.9)
            e = (q[0] + L * 0.40 * math.cos(an * 0.7), q[1] + L * math.sin(an) * 0.52, q[2] + L * (0.62 + 0.25 * t))
            mid = tuple((q[k] + e[k]) / 2 + (0.05, 0.10, 0)[k] for k in range(3))
            m.blend = 0.008
            plume(m, (HIDE_D if i % 2 else LEAF, LEAF if i % 2 else LEAF_L, LEAF_L if i % 2 else PETAL_L), (fl(*q), fl(*mid), fl(*e)), 0.205, (sx * -0.70, 0.62, -0.28), 0.09, 10)
            tube(m, BARK, [fl(*bez(q, mid, e, 6)[k]) for k in range(6)], [0.016, 0.015, 0.013, 0.011, 0.008, 0.004])
        # the snapping bud at the shoulder
        absolute(m, "bud_" + s)
        v = bez((0.22, 1.00, -0.34), (0.66, 0.92, -0.42), (0.62, 1.24, -0.80), 8)
        m.blend = 0.02
        tube(m, HIDE, [fl(*q) for q in v], [0.078, 0.070, 0.062, 0.056, 0.052, 0.050, 0.050, 0.052, 0.058])
        for i in range(1, 7, 2):
            spike(m, THORN, fl(*v[i]), fl(v[i][0] + 0.10, v[i][1] + 0.06, v[i][2]), 0.026, n=4)
        for part, up in (("bud_" + s, 1), ("bit_" + s, -1)):
            absolute(m, part)
            for i in range(5):
                a = (i - 2) * 0.52
                p0 = (0.62, 1.24, -0.80)
                p1 = (0.62 + math.sin(a) * 0.13, 1.24 + up * 0.125 * math.cos(a) + 0.01, -0.94)
                p2 = (0.62 + math.sin(a) * 0.075, 1.245 + up * 0.045 * math.cos(a), -1.15)
                m.blend = 0.012
                plume(m, (LEAF if i % 2 else HIDE, PETAL, PETAL_L), (fl(*p0), fl(*p1), fl(*p2)), 0.086, (sx * math.sin(a), up * math.cos(a), -0.1), 0.28, 8)
                spike(m, THORN, fl(p2[0], p2[1], p2[2] + 0.02), fl(p2[0], p2[1] - up * 0.06, p2[2] - 0.04), 0.014, n=3)
            m.sphere(MOUTH, 0.080, T(*fl(0.62, 1.24 + up * 0.03, -0.92)) @ S(0.9, 0.42, 1.2))
    m.force_clay = False
    absolute(m, "head")
    m.sphere(GLOW, 0.090, T(0, 1.600, -0.98) @ S(1.1, 0.40, 1.0))   # embers in its throat
    for s, sx in (("l", -1), ("r", 1)):
        absolute(m, "bud_" + s)
        m.sphere(GLOW, 0.040, T(sx * 0.62, 1.24, -0.86))
    m.force_clay = True
    for i in range(14):  # stage 1: long thorns and blossoms
        sx = -1 if i % 2 else 1
        z = -0.34 + (i // 2) * 0.16
        absolute(m, "chest" if z < 0.28 else "hips", 1)
        m.blend = 0.010
        spike(m, THORN, (sx * 0.15, 1.14 - 0.06 * max(0, z), z), (sx * 0.34, 1.46 - 0.10 * abs(z), z + 0.16), 0.048, n=5, bend=(sx * 0.05, 0, 0))
        if i % 4 < 2:
            o = (sx * 0.28, 1.06, z + 0.07)
            for k in range(6):
                a = k * math.tau / 6
                d = (math.sin(a) * 0.70 * sx * 0.75, math.sin(a) * 0.55, math.cos(a))
                plume(m, (PETAL, PETAL_L, PETAL_L), (o, (o[0] + d[0] * 0.07 + sx * 0.05, o[1] + d[1] * 0.07 + 0.05, o[2] + d[2] * 0.07), (o[0] + d[0] * 0.17 + sx * 0.04, o[1] + d[1] * 0.17 + 0.04, o[2] + d[2] * 0.17)), 0.052, (sx * 0.7, 0.7, 0), 0.2, 5)
            m.sphere(GOLD, 0.036, T(o[0] + sx * 0.045, o[1] + 0.045, o[2]))
    for i in range(11):  # stage 2: a crown of golden petals, and an ember in each
        a = (i - 5) * 0.34
        s, c = math.sin(a), math.cos(a)
        absolute(m, "head", 2)
        m.blend = 0.008
        L = 0.46 + 0.16 * (i % 2)
        p0, p1, p2 = (s * 0.15, 1.76 + c * 0.08, -0.76), (s * (0.20 + L * 0.62), 1.76 + c * L * 0.70, -0.72), (s * (0.18 + L * 0.95), 1.76 + c * L * 1.22, -0.46)
        plume(m, (GOLD, GOLD, THORN), (p0, p1, p2), 0.090, (s * 0.4, c * 0.4, -0.85), 0.14, 8)
        m.force_clay = False
        m.tongue(GLOW, [p2, (p2[0] * 1.06, p2[1] + 0.09, p2[2] + 0.05), (p2[0] * 1.08, p2[1] + 0.22, p2[2] + 0.12)], [0.020, 0.034, 0.001], sides=6)
        m.force_clay = True
    m.cur_stage = 0
    clips(m, ("tail1", "tail2", "tail3", "tail4"), stride=26, run_stride=42, bob=0.026, run_bob=0.08, jaw="jaw")
    n = 12
    legs = {"leg_fl": (-34, 0, 0), "leg_fr": (-26, 0, 0), "shin_fl": (56, 0, 0), "shin_fr": (50, 0, 0), "leg_bl": (46, 0, 0), "leg_br": (52, 0, 0), "shin_bl": (-12, 0, 0), "shin_br": (-12, 0, 0)}
    m.action("glide", 40, {**{b: [(0, v), (40, v)] for b, v in legs.items()}, "hips": loop(40, n, lambda a: (-3, 0, sinf(a) * 3)), "neck": loop(40, n, lambda a: (-26, 0, 0)), "neck2": loop(40, n, lambda a: (-18, 0, 0)), "head": loop(40, n, lambda a: (36 + sinf(a) * 3, 0, 0)),
                          **{"tail%d" % (i + 1): loop(40, n, lambda a, i=i: (sinf(a - i * .1) * 9, 0, 0)) for i in range(3)}}, root=loop(40, n, lambda a: (0, sinf(a) * 0.05, 0)))
    for nm in m.actions:
        f, keys, root = m.actions[nm]
        base, amp, k = {"run": (18, 16, 2), "glide": (34, 13, 2)}.get(nm, (0, 4, 1))
        act = nm in ("roar", "special", "attack", "attack2", "attack3")
        for s, sx in (("l", 1), ("r", -1)):
            if act:
                keys["wing_" + s] = [(0, (0, 0, 0)), (int(f * 0.3), (0, 0, sx * -18)), (int(f * 0.55), (0, 0, sx * 38)), (f, (0, 0, 0))]
                keys["bud_" + s] = [(0, (0, 0, 0)), (int(f * 0.3), (-16, sx * -14, 0)), (int(f * 0.55), (16, sx * 18, 0)), (f, (0, 0, 0))]
                keys["bit_" + s] = [(0, (0, 0, 0)), (int(f * 0.3), (-34, 0, 0)), (int(f * 0.6), (6, 0, 0)), (f, (0, 0, 0))]
            elif f >= 11:
                ph = 0.0 if sx > 0 else 0.35
                keys["wing_" + s] = loop(f, n, lambda a: (0, sx * sinf(a * k) * amp * 0.5, sx * (base + sinf(a * k) * amp)))
                keys["bud_" + s] = loop(f, n, lambda a: (sinf(a + ph) * 7, sinf(a + ph + .2) * 10, sinf(a + ph) * 5))
                keys["bit_" + s] = loop(f, n, lambda a: (-10 + sinf(a * 2 + ph) * 10, 0, 0))
        if "neck" in keys and "neck2" not in keys:   # the long neck bends in two places
            keys["neck2"] = [(t, tuple(x * 0.4 for x in v)) for t, v in keys["neck"]]
    m.actions["swim"] = m.actions["walk"]
    m.actions["climb"] = m.actions["run"]
    return m

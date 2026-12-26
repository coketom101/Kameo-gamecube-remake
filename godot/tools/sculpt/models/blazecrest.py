"""Blazecrest (original design): Emberclaw and Galecrest fused. A fox-faced gryphon with sunset wings, golden talons and a
tail of burning plumes. Stage 1 lights the crest and the wing edges, stage 2 hangs a small sun of flame behind its shoulders."""
import math

from mathutils import Matrix, Vector

from k64blend import Model, T, S, RX, RY, RZ, loop, sinf, cosf
from quad import absolute, clips, leg_bones, spike, tube, bez, LEGS

FUR = (0.72, 0.15, 0.06)
FUR_D = (0.36, 0.06, 0.06)
CREAM = (1.0, 0.86, 0.62)
WINE = (0.42, 0.06, 0.12)
SUN = (0.96, 0.42, 0.08)
GOLD = (1.0, 0.74, 0.22)
PALE = (1.0, 0.93, 0.74)
BEAK = (0.98, 0.62, 0.14)
BEAK_D = (0.55, 0.26, 0.07)
SOCK = (0.15, 0.06, 0.07)
FLAME = (1.0, 0.72, 0.18)
FLAME_D = (1.0, 0.42, 0.06)
EYE = (0.35, 0.90, 1.0)
DARK = (0.05, 0.03, 0.03)

SHOULDER, ELBOW, WRIST = (0.13, 1.00, -0.06), (0.44, 1.40, 0.00), (0.72, 1.80, 0.16)


def plume(m, cols, pts, w, nrm=(0, 1, 0), thin=0.24, n=8):
    """A flat feather along pts, its vane facing nrm."""
    q = [Vector(p) for p in bez(*pts, n)]
    for k, p in enumerate(q):
        t = k / n
        z = (q[min(n, k + 1)] - q[max(0, k - 1)]).normalized()
        x = Vector(nrm).cross(z).normalized()
        y = z.cross(x)
        r = Matrix(((x.x, y.x, z.x, p.x), (x.y, y.y, z.y, p.y), (x.z, y.z, z.z, p.z), (0, 0, 0, 1)))
        L = (q[-1] - q[0]).length / n
        ww = w * math.sin(math.pi * min(0.93, 0.26 + 0.70 * t)) + 0.012
        m.sphere(cols[0] if t < 0.45 else (cols[1] if t < 0.8 else cols[2]), 1.0, r @ S(ww, max(0.013, ww * thin), max(ww, L * 1.1)))


def arm(t):
    a, b = (SHOULDER, ELBOW) if t < 0.5 else (ELBOW, WRIST)
    u = t * 2 if t < 0.5 else t * 2 - 1
    return tuple(a[k] + (b[k] - a[k]) * u for k in range(3))


def build():
    m = Model("blazecrest")
    m.TRIS, m.PAINT, m.RAGGED, m.SCALE, m.SKIN = 17000, 0.004, 0.014, 1.3, 0.04
    m.dense = lambda p: 1 + 1.1 * (p[:, 2] < -0.44) * (p[:, 1] > 0.8)
    m.surf = {DARK: "eye", BEAK: "horn", BEAK_D: "leather", WINE: "cloth", SUN: "cloth", GOLD: "cloth", PALE: "cloth", "*": "fur"}
    m.force_clay = True
    m.glows(FLAME, FLAME_D)
    m.bone("hips", (0, 0.78, 0.36))
    m.bone("chest", (0, 0.84, -0.04), "hips")
    m.bone("neck", (0, 0.98, -0.34), "chest")
    m.bone("head", (0, 1.26, -0.50), "neck")
    m.bone("jaw", (0, 1.22, -0.60), "head")
    m.bone("tail1", (0, 0.84, 0.56), "hips")
    m.bone("tail2", (0, 0.90, 0.86), "tail1")
    m.bone("tail3", (0, 1.08, 1.12), "tail2")
    for s, sx in (("l", -1), ("r", 1)):
        m.bone("wing_" + s, (sx * SHOULDER[0], SHOULDER[1], SHOULDER[2]), "chest")
        m.bone("tip_" + s, (sx * ELBOW[0], ELBOW[1], ELBOW[2]), "wing_" + s)
    F = ((0.17, 0.78, -0.26), (0.19, 0.42, -0.21), (0.19, 0.11, -0.26))
    B = ((0.16, 0.76, 0.38), (0.20, 0.48, 0.32), (0.19, 0.18, 0.50))
    leg_bones(m, F, B)

    absolute(m, "chest")
    m.blend = 0.10
    m.sphere(FUR, 0.275, T(0, 0.84, -0.17) @ S(0.86, 1.04, 1.10))
    m.sphere(FUR, 0.19, T(0, 0.80, 0.14) @ S(0.86, 0.94, 1.35))
    m.sphere(CREAM, 0.18, T(0, 0.74, -0.26) @ S(0.88, 1.0, 1.0))
    absolute(m, "hips")
    m.sphere(FUR, 0.225, T(0, 0.80, 0.38) @ S(0.86, 0.96, 1.1))
    absolute(m, "neck")
    m.blend = 0.07
    m.seg(FUR, (0, 0.92, -0.30), (0, 1.26, -0.47), 0.185, 0.125)
    m.blend = 0.012
    for r in range(4):  # a ruff of feathers, cream in front and wine at the back
        for i in range(11):
            a = (i - 5) * 0.52
            y, z, w = 1.20 - r * 0.095, -0.45 + r * 0.045, 0.115 + r * 0.026
            c = CREAM if abs(i - 5) < 3 else (SUN if (i + r) % 2 else WINE)
            s, k = math.sin(a), math.cos(a)
            spike(m, c, (s * w, y, z - k * w), (s * (w + 0.085), y - 0.20, z - k * (w + 0.045)), 0.050, n=5, bend=(s * 0.03, 0.02, -k * 0.03))
    absolute(m, "head")
    m.blend = 0.05
    m.sphere(FUR, 0.168, T(0, 1.31, -0.54) @ S(1.02, 0.94, 1.04))
    m.sphere(CREAM, 0.075, T(0, 1.245, -0.62) @ S(1.4, 0.7, 0.9))
    m.blend = 0.018
    tube(m, BEAK, bez((0, 1.29, -0.665), (0, 1.335, -0.83), (0, 1.165, -0.875), 8), [0.080, 0.080, 0.075, 0.066, 0.055, 0.042, 0.028, 0.015, 0.005])
    for sx in (-1, 1):
        m.blend = 0.03
        m.sphere(CREAM, 0.070, T(sx * 0.105, 1.245, -0.60) @ S(0.9, 0.8, 1.0))
        spike(m, CREAM, (sx * 0.125, 1.25, -0.55), (sx * 0.26, 1.16, -0.44), 0.055)
        spike(m, FUR, (sx * 0.135, 1.29, -0.53), (sx * 0.29, 1.245, -0.40), 0.052)
        m.blend = 0.014
        pts = bez((sx * 0.090, 1.42, -0.50), (sx * 0.17, 1.58, -0.46), (sx * 0.21, 1.82, -0.32), 8)
        for i, p in enumerate(pts):
            t = i / 8
            m.sphere(SOCK if t > 0.70 else FUR, 0.074 * (1 - t) ** 0.65 * (1 + 0.5 * t) + 0.008, T(*p) @ RY(-sx * 0.35) @ S(1, 1.4, 0.42))
        for i, p in enumerate(pts[1:6]):
            m.sphere(CREAM, 0.040 * (1 - i / 8), T(p[0] - sx * 0.006, p[1], p[2] - 0.027) @ RY(-sx * 0.35) @ S(1, 1.4, 0.32))
        m.sphere(BEAK_D, 0.012, T(sx * 0.046, 1.335, -0.745))
        tube(m, SOCK, [(sx * 0.050, 1.365, -0.690), (sx * 0.115, 1.392, -0.665), (sx * 0.170, 1.42, -0.57), (sx * 0.20, 1.46, -0.47)], [0.012, 0.018, 0.016, 0.004])   # brow line
        e = T(sx * 0.106, 1.335, -0.668) @ RY(-sx * 0.62) @ RZ(-sx * 0.14)
        m.blend = 0.004
        m.sphere(DARK, 0.057, e @ T(0, 0.001, 0.006) @ S(1.16, 0.96, 0.66))
        m.eye(e, 0.054, 0.048, EYE, iris_r=0.86, pupil=(0.50, 0.62), slit=True, white=(0.95, 0.95, 0.80), depth=0.78)
    m.blend = 0.010
    for i in range(7):  # crest
        x = (i - 3) * 0.040
        plume(m, (WINE, SUN, GOLD), ((x, 1.46, -0.56), (x * 1.9, 1.76 - abs(x), -0.50), (x * 3.0, 1.74 - abs(x) * 1.8, -0.14)), 0.040, (0, 1, 0), 0.4)
    absolute(m, "jaw")
    m.blend = 0.012
    tube(m, BEAK_D, [(0, 1.235, -0.64), (0, 1.195, -0.76), (0, 1.170, -0.835)], [0.066, 0.046, 0.012])

    # wings: coverts, secondaries and primaries fanning off a raised arm
    for s, sx in (("l", -1), ("r", 1)):
        absolute(m, "wing_" + s)
        m.blend = 0.03
        m.limb(FUR, (sx * SHOULDER[0], SHOULDER[1], SHOULDER[2]), (sx * ELBOW[0], ELBOW[1], ELBOW[2]), 0.088, 0.058)
        absolute(m, "tip_" + s)
        m.limb(WINE, (sx * ELBOW[0], ELBOW[1], ELBOW[2]), (sx * WRIST[0], WRIST[1], WRIST[2]), 0.058, 0.034)
        for row, (cnt, L0, L1, w, lift, cols) in enumerate(((14, 0.62, 1.02, 0.074, 0.0, (WINE, SUN, GOLD)), (13, 0.40, 0.62, 0.066, 0.030, (WINE, FUR, SUN)), (12, 0.20, 0.30, 0.058, 0.055, (SUN, GOLD, PALE)))):
            for i in range(cnt):
                t = (i + 0.4 * (row % 2)) / (cnt - 1)
                t = min(1.0, t)
                a = arm(t)
                absolute(m, ("wing_" if t < 0.48 else "tip_") + s)
                L = L0 + (L1 - L0) * t ** 1.3
                g = 0.05 + 1.02 * t ** 1.6   # how far the feather turns from straight back to out along the wing
                out = (math.cos(0.92) * math.sin(g), math.sin(0.92) * math.sin(g) - 0.18 * (1 - t), math.cos(g))
                nrm = (-math.sin(0.92), math.cos(0.92), 0)
                p0 = tuple(a[k] + nrm[k] * lift for k in range(3))
                p2 = tuple(p0[k] + out[k] * L for k in range(3))
                p1 = tuple((p0[k] + p2[k]) / 2 + nrm[k] * 0.05 for k in range(3))
                m.blend = 0.008
                fl = lambda p: (sx * p[0], p[1], p[2])
                plume(m, cols if i % 2 == 0 or row == 2 else (FUR_D, cols[1], cols[2]), (fl(p0), fl(p1), fl(p2)), w, fl(nrm), 0.20, 8 if row == 0 else 6)
    for n in LEGS:
        sx = -1 if n[1] == "l" else 1
        f = n[0] == "f"
        a, b, c = [(sx * q[0], q[1], q[2]) for q in (F if f else B)]
        absolute(m, "leg_" + n)
        m.blend = 0.05
        m.seg(FUR, a, b, 0.112 if f else 0.142, 0.064)
        if f:
            m.blend = 0.012
            for i in range(7):  # feathered trousers over the talons
                q = i * math.tau / 7
                spike(m, CREAM if i % 2 else SUN, (b[0] + math.sin(q) * 0.045, b[1] + 0.09, b[2] + math.cos(q) * 0.045), (b[0] + math.sin(q) * 0.085, b[1] - 0.09, b[2] + math.cos(q) * 0.085), 0.038, n=4)
        absolute(m, "shin_" + n)
        m.blend = 0.025
        m.sphere(BEAK if f else FUR, 0.052 if f else 0.066, T(*b))
        m.seg(BEAK if f else SOCK, b, c, 0.046 if f else 0.058, 0.040 if f else 0.046)
        absolute(m, "foot_" + n)
        if f:
            for q in (-0.55, 0.0, 0.55, math.pi):
                L = 0.15 if q != math.pi else 0.10
                tip = (c[0] + math.sin(q) * L, 0.030, c[2] - math.cos(q) * L)
                m.blend = 0.014
                m.limb(BEAK, (c[0], 0.085, c[2]), tip, 0.042, 0.030)
                spike(m, SOCK, tip, (tip[0] + math.sin(q) * 0.065, 0.006, tip[2] - math.cos(q) * 0.065), 0.026, n=4, bend=(0, 0.02, 0))
        else:
            m.seg(SOCK, c, (c[0], 0.065, c[2] - 0.05), 0.050, 0.055)
            zf = c[2] - 0.10
            m.sphere(SOCK, 0.080, T(c[0], 0.055, zf) @ S(0.95, 0.68, 1.25))
            m.blend = 0.008
            for t in (-1, 0, 1):
                m.sphere(SOCK, 0.036, T(c[0] + t * 0.048, 0.037, zf - 0.083 + abs(t) * 0.014))
                m.force_clay = False
                m.cyl(CREAM, 0.013, 0.001, 0.05, T(c[0] + t * 0.048, 0.034, zf - 0.112 + abs(t) * 0.014) @ RX(-1.85), segs=4)
                m.force_clay = True
    tp = bez((0, 0.84, 0.54), (0, 0.76, 1.00), (0, 1.16, 1.18), 9)
    for i in range(9):
        absolute(m, ("tail1", "tail2", "tail3")[i // 3])
        m.blend = 0.04
        r = 0.055 + 0.03 * math.sin(i / 9 * math.pi)
        m.seg(FUR if i < 6 else FUR_D, tp[i], tp[i + 1], r, r)
    absolute(m, "tail3")
    m.blend = 0.008
    for i in range(7):  # a fan of plumes at the end
        a = (i - 3) * 0.26
        plume(m, (WINE, SUN, GOLD), ((math.sin(a) * 0.04, 1.10, 1.14), (math.sin(a) * 0.30, 1.32, 1.34), (math.sin(a) * 0.62, 1.44 + 0.10 * math.cos(a * 2), 1.72 - 0.05 * abs(i - 3))), 0.070, (0, 1, 0), 0.3)
    m.force_clay = False

    def lick(p, h, r, lean=(0, 0), stage=0, bone="tail3"):
        absolute(m, bone, stage)
        q = bez(p, (p[0] + lean[0] * 0.2, p[1] + h * 0.55, p[2] + lean[1] * 0.2), (p[0] + lean[0], p[1] + h, p[2] + lean[1]), 7)
        m.tongue(FLAME, [q[0]] + q, [0.002] + [1.25 * r * (0.45 + 1.1 * t) * (1 - t) ** 0.75 + 0.001 for t in (i / 7 for i in range(8))])
    for i in range(5):
        a = (i - 2) * 0.32
        lick((math.sin(a) * 0.40, 1.35, 1.46), 0.34, 0.062, (math.sin(a) * 0.12, 0.16))
    for i in range(5):  # a burning ridge from the crown to the shoulders
        lick((0, 1.44 - i * 0.085, -0.44 + i * 0.075), 0.21, 0.045, (0.03 * (-1) ** i, 0.15), 0, "head" if i == 0 else "neck")
    for s, sx in (("l", -1), ("r", 1)):  # stage 1: the edges of the wings catch fire
        for i in range(6):
            a = arm(0.12 + i * 0.17)
            lick((sx * a[0], a[1] + 0.02, a[2] - 0.02), 0.25 + 0.03 * i, 0.048, (sx * 0.05, 0.14), 1, ("wing_" if i < 3 else "tip_") + s)
    for i in range(4):
        lick((0, 1.03 - i * 0.02, -0.04 + i * 0.14), 0.28, 0.055, (0.02 * (-1) ** i, 0.15), 1, "chest" if i < 2 else "hips")
    absolute(m, "chest", 2)  # stage 2: a ring of fire behind the shoulders
    c = lambda q, R: (math.sin(q) * R, 1.50 + math.cos(q) * R, 0.20)
    for i in range(12):
        a = i * math.tau / 12
        m.tongue(FLAME_D, [c(a + k * math.tau / 60, 0.60) for k in range(6)], [0.020] * 6, sides=5)
        k = 0.34 if i % 2 == 0 else 0.20
        m.tongue(FLAME, [c(a, 0.60), c(a + 0.03, 0.60 + k * 0.30), c(a + 0.09, 0.60 + k * 0.65), c(a + 0.20, 0.60 + k)], [0.004, 0.044, 0.028, 0.002])
    m.force_clay = True
    m.cur_stage = 0

    clips(m, ("tail1", "tail2", "tail3"), stride=28, run_stride=48, bob=0.025, run_bob=0.10, jaw="jaw")
    n = 12
    # wings on top of the four-legged clips: base 0 is raised, higher lowers them towards flat
    def wings(name, base, amp, tip, back=0, k=1):
        f, keys, root = m.actions[name]
        for s, sx in (("l", 1), ("r", -1)):
            keys["wing_" + s] = loop(f, n, lambda a: (0, sx * back, sx * (base + sinf(a * k) * amp)))
            keys["tip_" + s] = loop(f, n, lambda a: (0, sx * back * 0.7, sx * (tip + sinf(a * k - 0.12) * amp * 0.8)))
    wings("idle", -6, 3, -10, 26)
    wings("walk", -4, 5, -10, 24)
    wings("run", 4, 12, -4, 20, 2)
    wings("charge", 10, 6, 4, 30)
    f, keys, root = m.actions["jump"]
    legs = {"leg_fl": (-30, 0, 0), "leg_fr": (-22, 0, 0), "shin_fl": (60, 0, 0), "shin_fr": (56, 0, 0), "leg_bl": (52, 0, 0), "leg_br": (58, 0, 0), "shin_bl": (-14, 0, 0), "shin_br": (-14, 0, 0)}
    m.action("glide", 40, {**{b: [(0, v), (40, v)] for b, v in legs.items()}, "hips": loop(40, n, lambda a: (-4, 0, sinf(a) * 3)), "neck": loop(40, n, lambda a: (-18, 0, 0)), "head": loop(40, n, lambda a: (14 + sinf(a) * 3, 0, 0)),
                          "tail1": loop(40, n, lambda a: (-14 + sinf(a) * 6, 0, 0)), "tail2": loop(40, n, lambda a: (-10 + sinf(a - .1) * 8, 0, 0))}, root=loop(40, n, lambda a: (0, sinf(a) * 0.05, 0)))
    wings("glide", 48, 5, 6)
    f, keys, root = m.actions["jump"]
    for s, sx in (("l", 1), ("r", -1)):
        keys["wing_" + s] = [(0, (0, 0, sx * -14)), (6, (0, 0, sx * 78)), (12, (0, 0, sx * 20))]
        keys["tip_" + s] = [(0, (0, 0, sx * -20)), (6, (0, 0, sx * 30)), (12, (0, 0, 0))]
    m.actions["jump"] = (12, keys, root)
    wings("fall", 34, 12, 4, 0, 1)
    for nm in m.actions:  # every other clip: open them wide on the big gestures, hold them half raised otherwise
        f, keys, root = m.actions[nm]
        if "wing_l" in keys:
            continue
        for s, sx in (("l", 1), ("r", -1)):
            if nm in ("roar", "special", "attack", "attack2", "attack3"):
                keys["wing_" + s] = [(0, (0, sx * 26, sx * -6)), (int(f * 0.3), (0, 0, sx * -22)), (int(f * 0.55), (0, 0, sx * 38)), (f, (0, sx * 26, sx * -6))]
                keys["tip_" + s] = [(0, (0, sx * 18, sx * -10)), (int(f * 0.3), (0, 0, sx * -16)), (int(f * 0.55), (0, 0, sx * 14)), (f, (0, sx * 18, sx * -10))]
            else:
                keys["wing_" + s] = [(0, (0, sx * 26, sx * -6)), (f, (0, sx * 26, sx * -6))]
                keys["tip_" + s] = [(0, (0, sx * 18, sx * -10)), (f, (0, sx * 18, sx * -10))]
    m.actions["swim"] = m.actions["walk"]
    return m

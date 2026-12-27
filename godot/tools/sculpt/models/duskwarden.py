"""Duskwarden (original design): the city's last night watchman, long after there was anyone to wake. Robes of dusk with nothing
under them, an owl's face carved from bone, a mantle of black feathers and a crescent moon on a pole. It has no legs; it hangs
in the air. Stage 1 gives it a crown of quills, stage 2 a ring of little moons."""
import math

from mathutils import Vector

from coat import vane
from k64blend import Model, T, S, RX, RY, RZ, loop, sinf, cosf
from quad import absolute, spike, tube, bez

ROBE = (0.17, 0.17, 0.34)
ROBE_D = (0.08, 0.08, 0.18)
ROBE_L = (0.33, 0.33, 0.60)
TRIM = (0.76, 0.62, 0.34)
BONE = (0.90, 0.86, 0.76)
BONE_D = (0.60, 0.54, 0.46)
BEAK = (0.28, 0.23, 0.24)
FEATHER = (0.12, 0.12, 0.22)
FEATHER_L = (0.36, 0.38, 0.58)
STEEL = (0.74, 0.80, 0.92)
WOOD = (0.20, 0.15, 0.17)
MOON = (0.72, 0.84, 1.0)
EMBER = (1.0, 0.80, 0.42)
VOID = (0.03, 0.03, 0.07)
FOLDS = [("robe_f", 0.0), ("robe_r", 1.0), ("robe_b", 2.0), ("robe_l", 3.0)]


def feather(m, col, p, d, L, w):
    """A flat feather from p towards direction d (unit)."""
    d = Vector(d)
    out = Vector((p[0], 0.0, p[2])) if abs(p[0]) + abs(p[2]) > 0.05 else Vector((0, 0, 1))
    vane(m, col, tuple(min(c * 1.35 + 0.05, 1) for c in col), [tuple(Vector(p) + d * L * t + out.normalized() * L * 0.06 * math.sin(math.pi * t)) for t in (0, 0.35, 0.7, 1.0)], w * 1.25, lambda t: out)


def build():
    m = Model("duskwarden").glows(MOON, EMBER)
    m.TRIS, m.PAINT, m.RAGGED, m.SCALE, m.SKIN = 17000, 0.004, 0.012, 1.5, 0.05
    m.dense = lambda p: 1 + 1.3 * (p[:, 1] > 1.55)
    m.surf = {BONE: "horn", BONE_D: "horn", BEAK: "horn", TRIM: "metal", STEEL: "metal", WOOD: "leather", FEATHER: "hair", FEATHER_L: "hair", "*": "cloth"}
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
    # robe: folds that run into tatters
    n = 24
    for i in range(n):
        a = i * math.tau / n
        absolute(m, FOLDS[int(round(a / (math.pi / 2))) % 4][0])
        out, L = 0.40 + 0.05 * (i % 2), 0.10 + 0.13 * ((i * 7) % 5) / 4
        s, c = math.sin(a), -math.cos(a)
        m.blend = 0.03
        col = (ROBE, ROBE_D, ROBE, ROBE_L)[i % 4]
        q = bez((s * 0.18, 1.02, c * 0.16), (s * 0.25, 0.60, c * 0.23), (s * out, L, c * (out - 0.02) + 0.06), 6)
        tube(m, col, q, [0.075, 0.074, 0.072, 0.070, 0.062, 0.044, 0.008])
    for i in range(4):
        absolute(m, FOLDS[i][0])
        a = i * math.pi / 2
        m.blend = 0.06
        m.limb(ROBE_D, (0, 0.98, 0.02), (math.sin(a) * 0.16, 0.42, -math.cos(a) * 0.16 + 0.03), 0.17, 0.13)
    absolute(m, "hips")
    m.blend = 0.05
    m.sphere(ROBE, 0.215, T(0, 1.02, 0.01) @ S(1.0, 0.85, 0.88))
    m.blend = 0.008
    for i in range(22):
        a = i * math.tau / 22
        m.sphere(TRIM, 0.026, T(math.sin(a) * 0.205, 1.105, 0.01 - math.cos(a) * 0.180))
    m.sphere(TRIM, 0.066, T(0, 1.10, -0.180) @ S(1, 1, 0.5))
    m.blend = 0.02  # a sash hanging from the buckle
    absolute(m, "robe_f")
    for sx in (-1, 1):
        tube(m, ROBE_L, bez((sx * 0.03, 1.06, -0.20), (sx * 0.05, 0.74, -0.30), (sx * 0.08, 0.38 + 0.08 * sx, -0.40), 6), [0.030, 0.034, 0.036, 0.038, 0.038, 0.030, 0.008])
    absolute(m, "spine")
    m.blend = 0.05
    m.sphere(ROBE, 0.200, T(0, 1.22, 0.01) @ S(1.0, 1.05, 0.86))
    absolute(m, "chest")
    m.sphere(ROBE, 0.245, T(0, 1.42, 0.0) @ S(1.10, 0.88, 0.84))
    m.blend = 0.012
    for sx in (-1, 1):  # crossed bands
        tube(m, ROBE_L, bez((sx * 0.20, 1.56, -0.12), (sx * 0.04, 1.42, -0.24), (-sx * 0.10, 1.16, -0.18), 6), [0.034] * 7)
        tube(m, TRIM, bez((sx * 0.16, 1.575, -0.15), (0, 1.43, -0.262), (-sx * 0.135, 1.17, -0.19), 6), [0.010] * 7)
    # the mantle: three rows of feathers
    for r in range(3):
        k = 20 - r * 2
        for i in range(k):
            a = (i + 0.5 * (r % 2)) * math.tau / k
            s, c = math.sin(a), math.cos(a)
            absolute(m, "chest")
            m.blend = 0.012
            p = (s * (0.30 - 0.085 * r), 1.525 + r * 0.055, c * (0.215 - 0.05 * r))
            v = (s * 0.72, -0.60 - 0.1 * r, c * 0.62)
            L = math.sqrt(sum(q * q for q in v))
            feather(m, (FEATHER, FEATHER_L, FEATHER)[(i + r) % 3], p, tuple(q / L for q in v), 0.30 - 0.045 * r, 0.050)
    for s, sx in (("l", -1), ("r", 1)):  # the cape, two halves that open like wings
        absolute(m, "cape_" + s)
        for i in range(8):
            t = i / 7
            m.blend = 0.02
            a = (sx * (0.04 + 0.20 * t), 1.52 - 0.03 * t, 0.17 - 0.03 * t)
            b = (sx * (0.10 + 0.50 * t), 0.34 + 0.44 * t * t + 0.07 * (i % 2), 0.42 - 0.10 * t)
            tube(m, (FEATHER, ROBE_D, FEATHER, ROBE)[i % 4], bez(a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2 + 0.05), b, 5), [0.050, 0.052, 0.054, 0.050, 0.040, 0.006])
            m.blend = 0.008
            feather(m, FEATHER_L, tuple(a[k] + (b[k] - a[k]) * 0.62 + (0, 0, 0.03)[k] for k in range(3)), (sx * 0.30, -0.95, 0.10), 0.26, 0.030)
    absolute(m, "head")
    m.blend = 0.04
    m.sphere(ROBE_D, 0.235, T(0, 1.86, 0.0) @ S(1.05, 1.02, 0.98))
    m.sphere(ROBE, 0.13, T(0, 1.68, 0.0))
    m.sphere(VOID, 0.19, T(0, 1.85, -0.09) @ S(1.08, 1.0, 0.85))
    m.blend = 0.018
    for sx in (-1, 1):  # the owl's face: two discs with rays
        X = T(sx * 0.098, 1.875, -0.215) @ RY(-sx * 0.42)
        m.sphere(BONE, 0.128, X @ S(1.0, 1.12, 0.34))
        for i in range(16):
            a = i * math.tau / 16
            m.blend = 0.008
            p = (X @ T(math.sin(a) * 0.082, math.cos(a) * 0.092, -0.026)).translation
            q = (X @ T(math.sin(a) * 0.150, math.cos(a) * 0.168, 0.018)).translation
            m.limb(BONE if i % 2 else BONE_D, tuple(p), tuple(q), 0.016, 0.009)
        m.blend = 0.006
        m.sphere(VOID, 0.066, X @ T(0, 0, -0.036) @ S(1.0, 1.0, 0.30))
        # brows that rise into horns
        m.blend = 0.014
        tube(m, BONE, bez((sx * 0.015, 1.900, -0.300), (sx * 0.15, 2.02, -0.26), (sx * 0.30, 2.27, -0.10), 8), [0.024, 0.032, 0.036, 0.037, 0.034, 0.029, 0.022, 0.014, 0.005])
        tube(m, FEATHER_L, bez((sx * 0.11, 2.02, -0.16), (sx * 0.22, 2.12, -0.10), (sx * 0.27, 2.34, 0.06), 6), [0.036, 0.040, 0.040, 0.034, 0.026, 0.016, 0.005])
    m.blend = 0.012
    tube(m, BEAK, bez((0, 1.915, -0.285), (0, 1.86, -0.385), (0, 1.750, -0.330), 7), [0.024, 0.036, 0.040, 0.038, 0.032, 0.022, 0.012, 0.004])
    for i in range(7):  # a fringe of feathers below the mask
        x = (i - 3) * 0.045
        feather(m, BONE_D if i % 2 else FEATHER_L, (x, 1.755, -0.215 + abs(x) * 0.35), (x * 1.2, -0.96, -0.12), 0.16, 0.024)
    m.sphere(TRIM, 0.040, T(0, 1.985, -0.262) @ S(1, 1.2, 0.5))
    absolute(m, "jaw")
    m.sphere(BEAK, 0.026, T(0, 1.775, -0.285) @ S(0.8, 0.5, 1.2))
    absolute(m, "head")
    for r in range(4):  # the back of its head is feathered
        k = 9 + 2 * (r % 2)
        for i in range(k):
            a = (i - (k - 1) / 2) * 0.33
            m.blend = 0.010
            s_, c_, y = math.sin(a), math.cos(a), 2.02 - r * 0.085
            w = math.sqrt(max(0.02, 0.0576 - (y - 1.86) ** 2)) + 0.01
            feather(m, (FEATHER_L, FEATHER, ROBE_L)[(i + r) % 3], (s_ * w, y, c_ * w), (s_ * 0.40, -0.80, c_ * 0.45), 0.17, 0.038)
    m.force_clay = False
    absolute(m, "head")
    for sx in (-1, 1):
        m.sphere(EMBER, 0.041, T(sx * 0.108, 1.875, -0.268) @ RY(-sx * 0.42) @ S(1.0, 1.0, 0.35), segs=14, rings=8)
    m.force_clay = True
    for s, x in (("l", -1), ("r", 1)):
        A, E, H = (x * 0.27, 1.50, 0), (x * 0.46, 1.24, -0.02), (x * 0.50, 1.02, -0.24)
        absolute(m, "arm_" + s)
        m.blend = 0.04
        m.limb(ROBE, A, E, 0.095, 0.080)
        absolute(m, "fore_" + s)
        m.limb(ROBE, E, H, 0.080, 0.105)
        m.blend = 0.015
        for k in range(8):  # wide sleeve
            a = k * math.tau / 8
            tube(m, ROBE_D if k % 2 else ROBE_L, [(E[0] + math.sin(a) * 0.05, E[1] + math.cos(a) * 0.05, E[2]), (H[0] + math.sin(a) * 0.105, H[1] + 0.02 + math.cos(a) * 0.100, H[2] + 0.02), (H[0] + math.sin(a) * 0.125, H[1] - 0.10 + math.cos(a) * 0.12, H[2] + 0.07)], [0.040, 0.040, 0.008])
        for k in range(12):
            a = k * math.tau / 12
            m.sphere(TRIM, 0.015, T(H[0] + math.sin(a) * 0.100, H[1] + 0.045 + math.cos(a) * 0.085, H[2] + 0.035 - math.cos(a) * 0.075))
        absolute(m, "hand_" + s)
        m.blend = 0.02
        m.sphere(BONE_D, 0.058, T(H[0], H[1] - 0.045, H[2] - 0.055))
        for k in range(4):  # talons
            y = H[1] - 0.095 + 0.030 * k
            q = bez((H[0] + x * 0.045, y, H[2] - 0.06), (H[0] + x * 0.060, y, H[2] - 0.155), (H[0] - x * 0.030, y - 0.006, H[2] - 0.165), 5)
            tube(m, BONE, q, [0.021, 0.021, 0.019, 0.017, 0.013, 0.004])
    # the glaive in its right hand, blade up
    absolute(m, "hand_r")
    px, pz = 0.498, -0.36
    m.blend = 0.01
    m.limb(WOOD, (px, 0.18, pz), (px, 2.10, pz), 0.026, 0.026)
    for y in (0.22, 0.62, 1.32, 1.72, 2.04):
        m.sphere(TRIM, 0.040, T(px, y, pz) @ S(1, 0.7, 1))
    m.sphere(TRIM, 0.055, T(px, 0.16, pz) @ S(1, 1.3, 1))
    R, cy = 0.37, 2.42
    for i in range(22):  # the crescent, open towards its owner's back
        a = -2.45 + i * 4.9 / 21
        th = 0.115 * (1 - (abs(i - 10.5) / 10.9) ** 1.7) + 0.010
        m.sphere(STEEL, 1.0, T(px, cy + math.sin(a) * R, pz - math.cos(a) * R) @ RX(a) @ S(0.020, 0.050 + 0.018, th))
    m.limb(TRIM, (px, 2.06, pz), (px, 2.12, pz - 0.05), 0.040, 0.034)
    m.force_clay = False
    m.sphere(MOON, 0.075, T(px, 2.42, pz), segs=14, rings=9)
    absolute(m, "hips")   # a lantern at its belt
    m.sphere(MOON, 0.052, T(-0.215, 0.90, -0.13), segs=10, rings=7)
    m.force_clay = True
    m.blend = 0.008
    for k in range(4):
        a = k * math.pi / 2 + 0.78
        tube(m, TRIM, [(-0.215, 1.00, -0.13), (-0.215 + math.sin(a) * 0.062, 0.90, -0.13 + math.cos(a) * 0.062), (-0.215, 0.81, -0.13)], [0.010, 0.010, 0.010])
    absolute(m, "head", 1)  # stage 1: a crown of quills
    for i in range(11):
        a = (i - 5) * 0.27
        spike(m, FEATHER_L if i % 2 else BONE, (math.sin(a) * 0.17, 1.98 + math.cos(a) * 0.05, 0.05), (math.sin(a) * 0.52, 2.12 + math.cos(a) * 0.40, 0.20), 0.036, n=5)
    absolute(m, "chest", 2)  # stage 2: moons that hang behind it
    m.force_clay = False
    for i in range(9):
        a = (i - 4) * 0.42
        m.sphere(MOON, 0.050 + 0.030 * (1 - abs(i - 4) / 4), T(math.sin(a) * 0.98, 1.62 + math.cos(a) * 0.98, 0.32), segs=12, rings=8)
    m.force_clay = True
    m.blend = 0.01
    tube(m, TRIM, [(math.sin((i - 10) * 0.18) * 0.98, 1.62 + math.cos((i - 10) * 0.18) * 0.98, 0.34) for i in range(21)], [0.012] * 21)
    m.cur_stage = 0
    motions(m)
    return m


def motions(m):
    """Every clip of a warden that hangs in the air; Stormwarden shares the bones and so the motions."""
    N, Z = 12, (0, 0, 0)

    def drift(f, back, sway=6):
        """The cloth always trails; back is how far it streams behind."""
        return {"robe_f": loop(f, N, lambda a: (-back * 0.55 + sinf(a) * sway, 0, 0)), "robe_b": loop(f, N, lambda a: (-back + sinf(a + .15) * sway, 0, 0)),
                "robe_l": loop(f, N, lambda a: (-back * 0.8 + sinf(a + .1) * sway, 0, -4 + cosf(a) * sway * 0.7)), "robe_r": loop(f, N, lambda a: (-back * 0.8 + sinf(a + .2) * sway, 0, 4 + cosf(a + .2) * sway * 0.7)),
                "cape_l": loop(f, N, lambda a: (-back * 1.1 + sinf(a + .2) * sway, 0, -4 - sinf(a) * sway * 0.6)), "cape_r": loop(f, N, lambda a: (-back * 1.1 + sinf(a + .3) * sway, 0, 4 + sinf(a) * sway * 0.6))}
    hold = {"arm_l": (-10, 0, -10), "fore_l": (-24, 0, 0), "arm_r": (-12, 0, 8), "fore_r": (-16, 0, 0), "hand_r": (24, 0, 0)}

    def pose(f, over, amp=2.0):
        return {b: loop(f, N, lambda a, v=v, i=i: (v[0] + sinf(a + i * .13) * amp, v[1], v[2])) for i, (b, v) in enumerate({**hold, **over}.items())}
    m.action("idle", 72, {**drift(72, 6), **pose(72, {"head": (0, 0, 0)}), "head": loop(72, N, lambda a: (sinf(a) * 3, sinf(a) * 16, sinf(a * 2) * 5)), "chest": loop(72, N, lambda a: (sinf(a * 2) * 2.5, 0, 0))}, root=loop(72, N, lambda a: (0, 0.06 + sinf(a) * 0.05, 0)))
    m.action("walk", 40, {**drift(40, 20), **pose(40, {"spine": (-8, 0, 0), "head": (6, 0, 0)})}, root=loop(40, N, lambda a: (0, 0.06 + sinf(a) * 0.04, 0)))
    m.action("run", 26, {**drift(26, 46, 8), **pose(26, {"hips": (-14, 0, 0), "spine": (-14, 0, 0), "head": (24, 0, 0), "arm_r": (22, 0, 16), "arm_l": (26, 0, -18)})}, root=loop(26, N, lambda a: (0, 0.06 + sinf(a) * 0.04, 0)))
    for a_, b_ in (("charge", "run"), ("swim", "walk")):
        m.actions[a_] = m.actions[b_]
    for name, d in (("jump", {"robe_f": (-26, 0, 0), "robe_b": (-20, 0, 0), "cape_l": (-20, 0, -26), "cape_r": (-20, 0, 26), "arm_l": (-30, 0, -40), "arm_r": (-30, 0, 30)}), ("fall", {"robe_f": (24, 0, 0), "robe_b": (-34, 0, 0), "robe_l": (0, 0, -30), "robe_r": (0, 0, 30), "cape_l": (-50, 0, -50), "cape_r": (-50, 0, 50), "arm_l": (-20, 0, -66), "arm_r": (-20, 0, 56)}),
                    ("glide", {"robe_f": (-34, 0, 0), "robe_b": (-46, 0, 0), "cape_l": (-46, 0, -78), "cape_r": (-46, 0, 78), "arm_l": (-6, 0, -74), "arm_r": (-6, 0, 60), "hips": (-16, 0, 0), "head": (14, 0, 0)})):
        m.action(name, 12, {b: [(0, v), (12, v)] for b, v in {**hold, **d}.items()})
    k = lambda *q: [(f, v if isinstance(v, tuple) else (v, 0, 0)) for f, v in q]
    al, ar, fl, fr, hr = hold["arm_l"], hold["arm_r"], hold["fore_l"], hold["fore_r"], hold["hand_r"]
    # a flat sweep of the glaive, the whole body behind it
    m.action("attack", 24, {"hips": k((0, 0), (8, (0, -44, 0)), (14, (0, 62, 0)), (18, (0, 70, 0)), (24, 0)), "spine": k((0, 0), (8, (4, -22, 0)), (14, (-16, 26, 0)), (24, 0)), "head": k((0, 0), (8, (0, 50, 0)), (14, (10, -50, 0)), (24, 0)),
                            "arm_r": k((0, ar), (8, (-40, 0, 92)), (14, (-86, 0, 30)), (18, (-84, 0, 10)), (24, ar)), "fore_r": k((0, fr), (8, -30), (14, -4), (24, fr)), "hand_r": k((0, hr), (8, (-20, 0, 50)), (12, (-66, 0, 10)), (18, (-66, 0, 0)), (24, hr)),
                            "arm_l": k((0, al), (8, (-60, 0, 10)), (14, (30, 0, -50)), (24, al)), "cape_l": k((0, 0), (8, (-10, 0, 0)), (14, (-50, 0, -40)), (24, 0)), "cape_r": k((0, 0), (8, (-40, 0, 30)), (14, (-50, 0, 10)), (24, 0)), "robe_b": k((0, 0), (14, -36), (24, 0))}, root=[(0, Z), (8, (0, 0.08, 0.10)), (14, (0, 0.0, -0.26)), (24, Z)])
    # overhead chop
    m.action("attack2", 22, {"spine": k((0, 0), (8, 18), (13, -34), (17, -32), (22, 0)), "chest": k((0, 0), (8, 12), (13, -18), (22, 0)), "head": k((0, 0), (8, -10), (13, 30), (22, 0)), "arm_r": k((0, ar), (8, (-170, 0, 10)), (13, (-62, 0, 2)), (17, (-58, 0, 2)), (22, ar)), "fore_r": k((0, fr), (8, -40), (13, -4), (22, fr)), "hand_r": k((0, hr), (8, 30), (13, -58), (17, -58), (22, hr)),
                             "arm_l": k((0, al), (8, (-150, 0, -10)), (13, (-60, 0, 0)), (22, al)), "cape_l": k((0, 0), (8, (-10, 0, -60)), (13, (-60, 0, -20)), (22, 0)), "cape_r": k((0, 0), (8, (-10, 0, 60)), (13, (-60, 0, 20)), (22, 0)), "robe_b": k((0, 0), (13, -30), (22, 0))}, root=[(0, Z), (8, (0, 0.20, 0.06)), (13, (0, -0.06, -0.22)), (17, (0, -0.06, -0.22)), (22, Z)])
    # opens its cape: orbs, or a roar without a voice
    wide = {"cape_l": k((0, 0), (8, (-10, 0, 20)), (14, (-40, 0, -88)), (24, (-40, 0, -84)), (30, 0)), "cape_r": k((0, 0), (8, (-10, 0, -20)), (14, (-40, 0, 88)), (24, (-40, 0, 84)), (30, 0)), "arm_l": k((0, al), (8, (-60, 0, 24)), (14, (-30, 0, -96)), (24, (-30, 0, -92)), (30, al)), "arm_r": k((0, ar), (8, (-40, 0, 10)), (14, (-20, 0, 74)), (24, (-20, 0, 70)), (30, ar)), "hand_r": k((0, hr), (14, (20, 0, -84)), (24, (20, 0, -80)), (30, hr)),
            "head": k((0, 0), (8, -18), (14, 16), (24, 12), (30, 0)), "chest": k((0, 0), (8, -14), (14, 14), (24, 12), (30, 0)), "robe_f": k((0, 0), (14, 18), (30, 0)), "robe_b": k((0, 0), (14, -24), (30, 0)), "robe_l": k((0, 0), (14, (0, 0, -20)), (30, 0)), "robe_r": k((0, 0), (14, (0, 0, 20)), (30, 0))}
    for nm in ("special", "roar"):
        m.action(nm, 30, dict(wide), root=[(0, Z), (8, (0, -0.10, 0)), (14, (0, 0.24, 0)), (24, (0, 0.20, 0)), (30, Z)])
    m.action("hurt", 12, {"spine": k((0, 0), (3, 22), (12, 0)), "head": k((0, 0), (3, (20, -30, 0)), (12, 0)), "arm_l": k((0, al), (3, (-40, 0, -60)), (12, al)), "robe_f": k((0, 0), (3, 26), (12, 0))}, root=[(0, Z), (3, (0, 0, 0.14)), (12, Z)])
    m.action("land", 12, {"spine": k((0, 0), (3, -16), (12, 0)), "robe_l": k((0, 0), (3, (0, 0, -34)), (12, 0)), "robe_r": k((0, 0), (3, (0, 0, 34)), (12, 0)), "robe_f": k((0, 0), (3, 26), (12, 0)), "arm_r": k((0, ar), (12, ar)), "hand_r": k((0, hr), (12, hr))}, root=[(0, Z), (3, (0, -0.10, 0)), (12, Z)])
    m.action("dodge", 14, {"hips": k((0, 0), (14, (0, -360, 0))), "cape_l": k((0, 0), (7, (-30, 0, -70)), (14, 0)), "cape_r": k((0, 0), (7, (-30, 0, 70)), (14, 0))}, root=[(0, Z), (7, (0, 0.05, 0)), (14, Z)])
    m.action("eat", 26, {"arm_l": k((0, al), (6, (-110, 0, 20)), (18, (-108, 0, 20)), (26, al)), "fore_l": k((0, fl), (6, -90), (18, -90), (26, fl)), "head": k((0, 0), (6, -10), (12, 6), (18, -6), (26, 0)), "arm_r": k((0, ar), (26, ar)), "hand_r": k((0, hr), (26, hr))})
    # its head turns all the way round, as an owl's does
    m.action("fidget", 60, {"head": k((0, 0), (12, (0, 90, 0)), (24, (0, 175, 0)), (34, (0, 175, 12)), (48, (0, 40, 0)), (60, 0)), **{b: [(0, v), (60, v)] for b, v in hold.items()}, "robe_b": loop(60, N, lambda a: (-6 + sinf(a) * 5, 0, 0))}, root=loop(60, N, lambda a: (0, 0.05 + sinf(a) * 0.04, 0)))
    m.action("stun", 48, {"hips": loop(48, N, lambda a: (0, 0, sinf(a) * 5)), "spine": loop(48, N, lambda a: (-26, 0, sinf(a) * 5)), "chest": loop(48, N, lambda a: (-18, 0, 0)), "head": loop(48, N, lambda a: (-16, sinf(a) * 14, sinf(a) * 14)), "arm_l": loop(48, N, lambda a: (-30, 0, -8)), "arm_r": loop(48, N, lambda a: (-36, 0, 16)), "hand_r": loop(48, N, lambda a: (46, 0, 0)), "robe_l": loop(48, N, lambda a: (0, 0, -26)), "robe_r": loop(48, N, lambda a: (0, 0, 26)), "robe_f": loop(48, N, lambda a: (22, 0, 0)), "robe_b": loop(48, N, lambda a: (-26, 0, 0))}, root=loop(48, N, lambda a: (0, -0.22, 0)))

"""Lumisprite (original design): a moon moth in the shape of a small, slender sprite. Cream fur, a thick ruff, a tunic of petals, wide
night eyes under feathered antennae, four see-through wings, and a lantern of light at the end of its body. It never walks: it hovers.
Stage 1 adds a ring of motes, stage 2 a gold ruff and crown."""
import math

import hero
import moves
from coat import vane
from hero import off
from k64blend import T, S, RX, RY, RZ, loop, sinf, cosf
from quad import absolute, bez, spike, tube

FUR, FUR_D, DUSK = (0.96, 0.88, 0.70), (0.68, 0.48, 0.66), (0.34, 0.22, 0.50)
GLOW, WING, WING_G, GOLD = (1.0, 0.86, 0.45), (0.86, 0.80, 1.0), (1.0, 0.88, 0.55), (0.98, 0.70, 0.22)
PETAL, PETAL_D, DARK, EYE = (0.56, 0.36, 0.72), (0.36, 0.20, 0.54), (0.08, 0.05, 0.12), (0.50, 0.28, 0.86)
WINGS = ("wing_fl", "wing_fr", "wing_bl", "wing_br")

J = dict(hip=(0.060, 0.68, 0.02), knee=(0.082, 0.42, -0.030), ankle=(0.088, 0.160, 0.030), shoulder=(0.130, 0.985, 0.0), elbow=(0.215, 0.815, 0.020), wrist=(0.255, 0.645, -0.045),
         waist=(0, 0.78, 0.01), chest=(0, 0.87, 0.005), neck=(0, 1.030, 0.0), head=(0, 1.065, -0.01), jaw=(0, 1.105, -0.070))


def slipper(m, s, x, W):
    m.limb(DUSK, W, (W[0], 0.075, W[2] - 0.035), 0.028, 0.030)
    m.blend = 0.010
    tube(m, DUSK, [(W[0], 0.075, W[2] - 0.030), (W[0], 0.040, W[2] - 0.085), (W[0], 0.022, W[2] - 0.135)], [0.031, 0.027, 0.012])


def build():
    m = hero.start("lumisprite", J, 15000, 0.85, ((0, 0.70, 0.075), (0, 0.50, 0.200)))
    for s, x in (("l", -1), ("r", 1)):
        m.bone("wing_f" + s, (x * 0.045, 0.985, 0.075), "chest")
        m.bone("wing_b" + s, (x * 0.040, 0.890, 0.080), "chest")
    m.TUFT = 0.024
    m.PAINT, m.RAGGED = 0.0028, 0.004
    m.surf = {PETAL: "cloth", PETAL_D: "cloth", DARK: "eye", GOLD: "metal", "*": "fur"}
    m.glows(GLOW)
    m.dense = lambda p: 1 + 1.6 * (p[:, 1] > 1.06)
    m.hairy = lambda p: 0.35 + 0.65 * (p[:, 1] > 0.92)
    # a slim body under fur and petals
    absolute(m, "hips")
    m.blend = 0.05
    m.sphere(PETAL_D, 1.0, T(0, 0.720, 0.015) @ S(0.078, 0.080, 0.070))
    absolute(m, "spine")
    m.sphere(PETAL_D, 1.0, T(0, 0.800, 0.010) @ S(0.070, 0.090, 0.064))
    absolute(m, "chest")
    m.sphere(PETAL_D, 1.0, T(0, 0.920, 0.005) @ S(0.098, 0.105, 0.080))
    m.blend = 0.03
    m.limb(FUR, (0, 1.00, 0), (0, 1.10, -0.01), 0.044, 0.044)
    hero.arms(m, FUR, 0.034, 0.035, 0.080, fingers=4, Hc=DUSK, Fc=FUR_D, fist=0.4)
    for s, x, f in hero.sides(J):
        A, B, W = f("hip"), f("knee"), f("ankle")
        absolute(m, "leg_" + s)
        m.blend = 0.020
        m.limb(FUR_D, off(A, 0, 0.02, 0), B, 0.052, 0.036)
        absolute(m, "shin_" + s)
        m.limb(FUR_D, B, W, 0.036, 0.026)
        hero.mus(m, FUR_D, off(B, 0, -0.01, 0.014), off(hero.lerp(B, W, 0.6), 0, 0, 0.012), 0.034)
        m.limb(DUSK, hero.lerp(B, W, 0.55), W, 0.032, 0.029)
        absolute(m, "foot_" + s)
        slipper(m, s, x, W)
        absolute(m, "fore_" + s)      # cuffs of fluff and a gold band
        B, W = f("elbow"), f("wrist")
        m.blend = 0.008
        for i in range(7):
            a = i * math.tau / 7
            c = hero.lerp(B, W, 0.66)
            spike(m, FUR, off(c, math.sin(a) * 0.016, 0, math.cos(a) * 0.016), off(c, math.sin(a) * 0.052, -0.050, math.cos(a) * 0.052), 0.022, n=5)
        m.sphere(GOLD, 0.0360, T(*hero.lerp(B, W, 0.94)) @ S(1, 0.24, 1))
        absolute(m, "arm_" + s)
        petal(m, off(f("shoulder"), x * 0.005, 0.035, 0), (x * 0.215, 1.000, 0.0), (x * 0.245, 0.905, 0.005), 0.052, 0.045, PETAL, x)
    # tunic: rows of petals round the waist
    absolute(m, "hips")
    for N, y, L, w, out, col, half in ((9, 0.780, 0.270, 0.105, 0.120, PETAL_D, 0.5), (9, 0.792, 0.190, 0.095, 0.128, PETAL, 0.0), (7, 0.800, 0.105, 0.080, 0.112, FUR_D, 0.25)):
        for i in range(N):
            a = (i + half) * math.tau / N
            s_, c_ = math.sin(a), math.cos(a)
            q = bez((s_ * 0.060, y, 0.010 - c_ * 0.056), (s_ * (out + 0.030), y - L * 0.25, 0.010 - c_ * (out + 0.022)), (s_ * out, y - L, 0.012 - c_ * out), 8)
            vane(m, col, GOLD if col != FUR_D else FUR, q, w, lambda t, s_=s_, c_=c_: (s_, 0.35, -c_), notch=False, veins=True)
    hero.belt(m, GOLD, 0.800, 0.074, 0.070, 0.010, 0.009, GLOW)
    absolute(m, "chest")
    m.blend = 0.012
    for r in range(2):           # thick ruff
        for i in range(13):
            a = (i + 0.5 * r) * math.tau / 13
            s_, c_ = math.sin(a), math.cos(a)
            spike(m, FUR if (i + r) % 3 else FUR_D, (s_ * 0.045, 1.060 - 0.02 * r, c_ * 0.045), (s_ * (0.150 - 0.012 * r), 0.985 - 0.050 * r, c_ * (0.135 - 0.010 * r)), 0.036, bend=(s_ * 0.022, 0.025, c_ * 0.022))
    absolute(m, "chest", 2)
    for i in range(13):
        a = i * math.tau / 13
        s_, c_ = math.sin(a), math.cos(a)
        spike(m, GOLD, (s_ * 0.060, 1.060, c_ * 0.060), (s_ * 0.225, 1.045, c_ * 0.200), 0.030, bend=(s_ * 0.015, 0.045, c_ * 0.015))
    m.cur_stage = 0
    with hero.bigger(m, (0, 1.07, -0.01), 1.28):
        head(m)
    # the lantern behind
    absolute(m, "tail1")
    m.blend = 0.03
    tp = bez((0, 0.715, 0.060), (0, 0.640, 0.200), (0, 0.440, 0.225), 6)
    for i in range(6):
        absolute(m, "tail1" if i < 3 else "tail2")
        m.blend = 0.010
        m.limb(FUR_D if i % 2 else DUSK, tp[i], tp[i + 1], 0.058 - 0.004 * i, 0.054 - 0.004 * i)
    m.force_clay = False
    absolute(m, "tail2")
    m.sphere(GLOW, 0.074, T(0, 0.375, 0.225) @ S(0.92, 1.12, 0.92), segs=16, rings=10)
    for i in range(10):  # stage 1: ring of motes
        absolute(m, "head", 1)
        a = i * math.tau / 10
        m.sphere(GLOW, 0.015 if i % 2 else 0.023, T(math.sin(a) * 0.27, 1.25 + math.cos(a) * 0.25, 0.08), segs=8, rings=6)
    m.cur_stage = 0

    def wing(bone, root, tip, w, col, a):
        absolute(m, bone)
        d = [tip[k] - root[k] for k in range(3)]
        L = math.sqrt(sum(x * x for x in d))
        mid = [root[k] + d[k] * 0.56 for k in range(3)]
        m.sphere(col, 1.0, T(*mid) @ RZ(math.atan2(d[1], d[0])) @ S(L * 0.52, w, 0.006), segs=20, rings=10, alpha=a)
        for t in (-0.6, 0.0, 0.6):  # veins
            m.tongue(DUSK, [tuple(root), tuple(mid[k] + (0, w * 0.62 * t, 0)[k] for k in range(3)), tuple(root[k] + d[k] * (1.0 - 0.10 * abs(t)) + (0, w * 0.50 * t, 0)[k] for k in range(3))], [0.009, 0.005, 0.002], sides=6)
        m.sphere(GLOW, 0.026, T(root[0] + d[0] * 0.78, root[1] + d[1] * 0.78, root[2]) @ S(1, 1, 0.3), segs=10, rings=6)
    for s, sx in (("l", -1), ("r", 1)):
        wing("wing_f" + s, (sx * 0.045, 0.985, 0.078), (sx * 0.700, 1.360, 0.140), 0.185, WING, 0.45)
        wing("wing_b" + s, (sx * 0.040, 0.890, 0.082), (sx * 0.520, 0.560, 0.160), 0.140, WING_G, 0.45)
    m.force_clay = True
    clips(m)
    return m


def petal(m, a, b, c, w, w2, col, x):
    vane(m, col, GOLD, bez(a, b, c, 7), w * 1.9, lambda t: (x * 0.3, 1, 0), notch=False, veins=True)


def head(m):
    absolute(m, "head")
    m.blend = 0.030
    m.sphere(FUR, 0.104, T(0, 1.190, -0.020) @ S(1.02, 0.98, 1.0))
    m.sphere(FUR, 0.062, T(0, 1.130, -0.055) @ S(1.05, 0.80, 0.95))
    m.blend = 0.010
    m.sphere(FUR, 1.0, T(0, 1.158, -0.112) @ S(0.013, 0.013, 0.014))                        # a small nose
    m.blend = 0.002
    for sx in (-1, 1):
        tube(m, DUSK, bez((0, 1.1235, -0.1110), (sx * 0.012, 1.1190, -0.1110), (sx * 0.024, 1.1270, -0.1030), 4), [0.0030, 0.0032, 0.0030, 0.0025, 0.0015])   # a smile
        m.blend = 0.010
        m.sphere(FUR, 0.030, T(sx * 0.056, 1.138, -0.075))
        e = T(sx * 0.0460, 1.186, -0.0985) @ RY(-sx * 0.40) @ RZ(sx * 0.16)
        m.blend = 0.003
        m.sphere(DARK, 0.0370, e @ T(0, 0, 0.007) @ S(1.02, 1.10, 0.62))
        m.eye(e, 0.0330, 0.0370, EYE, iris_r=0.95, pupil=(0.58, 0.60), white=(0.95, 0.92, 1.0), depth=0.62)
        m.blend = 0.006
        tube(m, FUR_D, bez((sx * 0.020, 1.236, -0.1080), (sx * 0.050, 1.256, -0.1020), (sx * 0.088, 1.240, -0.066), 5), [0.004, 0.006, 0.007, 0.006, 0.005, 0.003])
        q = bez((sx * 0.036, 1.272, -0.045), (sx * 0.060, 1.420, -0.050), (sx * 0.180, 1.450, -0.010), 12)
        tube(m, DUSK, q, [0.010 - 0.0005 * i for i in range(13)])
        for i in range(2, 13):   # feathered antennae
            L = 0.052 * math.sin(math.pi * i / 13.5)
            for d in (-1, 1):
                m.limb(FUR_D, q[i], (q[i][0] + sx * 0.014, q[i][1] + d * L * 0.9, q[i][2] - 0.010), 0.0070, 0.0040)
        for i in range(3):       # tufts for hair at the sides
            spike(m, FUR_D if i % 2 else FUR, (sx * 0.080, 1.225 - 0.034 * i, -0.010), (sx * (0.150 - 0.008 * i), 1.215 - 0.060 * i, 0.055), 0.032, bend=(sx * 0.010, 0.012, 0))
    m.blend = 0.010
    for i in range(7):           # a swept fringe
        x = (i - 3) * 0.024
        spike(m, FUR if i % 2 else FUR_D, (x, 1.288 - abs(x) * 0.5, -0.030), (x * 1.9 + 0.012, 1.268 - abs(x) * 0.5, -0.112 + abs(x) * 0.35), 0.026, bend=(0, 0.032, -0.012))
        spike(m, FUR if i % 2 else FUR_D, (x, 1.275 - abs(x) * 0.5, 0.010), (x * 2.2, 1.265 - abs(x), 0.130), 0.034, bend=(0, 0.045, 0.01))
        spike(m, FUR_D if i % 2 else FUR, (x, 1.215, 0.060), (x * 2.0, 1.120, 0.140), 0.036, bend=(0, 0.020, 0.02))
    absolute(m, "head", 2)
    for i in range(5):
        a = (i - 2) * 0.42
        spike(m, GOLD, (math.sin(a) * 0.080, 1.278, -0.050 + 0.02 * abs(i - 2)), (math.sin(a) * 0.130, 1.278 + 0.090 * (1 - 0.16 * abs(i - 2)), -0.060 + 0.02 * abs(i - 2)), 0.016)
    m.cur_stage = 0


def clips(m):
    n = 12

    def flut(f, amp, k=2, base=0):
        d = {}
        for b in WINGS:
            sx, lag = (-1 if b[-1] == "l" else 1), (0.12 if b[5] == "b" else 0)
            d[b] = loop(f, n, lambda a, sx=sx, lag=lag: (0, sx * (base + sinf(a * k + lag) * amp), 0))
        return d

    def pose(f, lean=0, legs=(10, 24), arms=(-10, 20, -46), sway=1.0):
        """Hangs in the air: legs trail, one knee drawn up a little, arms out for balance."""
        d = {"hips": loop(f, n, lambda a: (lean, 0, sinf(a) * 2 * sway)), "spine": loop(f, n, lambda a: (2, 0, 0)), "chest": loop(f, n, lambda a: (4 + sinf(a) * 2, 0, -sinf(a) * 2 * sway)), "head": loop(f, n, lambda a: (-lean * 0.75 + sinf(a + .1) * 3, sinf(a) * 7 * sway, sinf(a) * 3 * sway)),
             "tail1": loop(f, n, lambda a: (-lean * 0.3 + sinf(a) * 7, 0, 0)), "tail2": loop(f, n, lambda a: (sinf(a + 0.2) * 9, 0, 0))}
        for s, x in (("l", -1), ("r", 1)):
            up = -20 if s == "r" else 0
            d["leg_" + s] = loop(f, n, lambda a, up=up, x=x: (legs[0] + up + sinf(a + (.1 if x > 0 else 0)) * 5, 0, x * 3))
            d["shin_" + s] = loop(f, n, lambda a, up=up, x=x: (legs[1] - up * 1.6 + sinf(a + .15) * 6, 0, 0))
            d["foot_" + s] = loop(f, n, lambda a: (42, 0, 0))
            d["arm_" + s] = loop(f, n, lambda a, x=x: (arms[0] + sinf(a + .1) * 4, 0, x * (arms[1] + sinf(a) * 5)))
            d["fore_" + s] = loop(f, n, lambda a, x=x: (arms[2] + sinf(a + .2) * 5, 0, 0))
            d["hand_" + s] = loop(f, n, lambda a, x=x: (8, 0, x * 14))
        return d
    hov = lambda f, h: loop(f, n, lambda a: (0, 0.10 + sinf(a) * h, 0))
    m.action("idle", 48, {**pose(48), **flut(48, 32, 4)}, root=hov(48, 0.05))
    for name, f, amp, lean in (("walk", 24, 40, -16), ("run", 14, 50, -46), ("swim", 24, 30, -12)):
        m.action(name, f, {**pose(f, lean, (14, 20), (16 if name == "run" else 0, 24, -30), 0.4), **flut(f, amp, 2)}, root=hov(f, 0.03))
    m.action("jump", 12, {**pose(12, -4, (16, 14), (-20, 60, -20), 0.2), **flut(12, 58, 2)}, root=hov(12, 0))
    m.action("fall", 12, {**pose(12, 6, (-10, 40), (-30, 80, -20), 0.2), **flut(12, 30, 2)}, root=hov(12, 0))
    m.action("glide", 24, {**pose(24, -34, (16, 10), (6, 70, -10), 0.4), **flut(24, 16, 2)}, root=hov(24, 0.02))
    z = (0, 0, 0)
    H = (0, 0.10, 0)
    base = {b: k[0][1] for b, k in pose(48).items()}

    def act(name, f, moves_, wings=None, root=None):
        """Starts and ends in the hover."""
        keys = {b: [(0, q), (f, q)] for b, q in base.items()}
        for b, ks in moves_.items():
            q = base.get(b, z)
            keys[b] = [(0, q)] + [(t, tuple(q[i] + v[i] for i in range(3))) for t, v in ks] + [(f, q)]
        m.action(name, f, {**keys, **(wings or flut(f, 34, 2))}, root=root or [(0, H), (f, H)])
    both = lambda t, v, w: ({"arm_l": [(a, (p[0], -p[1], -p[2])) for a, p in zip(t, v)], "arm_r": list(zip(t, v)), "fore_l": [(a, (p, 0, 0)) for a, p in zip(t, w)], "fore_r": [(a, (p, 0, 0)) for a, p in zip(t, w)]})
    act("attack", 14, {"spine": [(4, (12, 0, 0)), (7, (-14, 0, 0))], **both((4, 7, 10), ((-60, 0, 30), (-74, 0, -14), (-70, 0, -12)), (-50, 34, 30)), "head": [(4, (-10, 0, 0)), (7, (12, 0, 0))]})
    act("attack2", 16, {"hips": [(4, (0, 30, 0)), (12, (0, -360, 0))], **both((4, 10), ((-20, 0, 50), (-30, 0, 70)), (10, 30))})
    m.actions["attack2"][1]["hips"][-1] = (16, (0, -360, 0))
    act("special", 22, {"hips": [(11, (0, 180, 0))], "chest": [(8, (14, 0, 0)), (16, (12, 0, 0))], "head": [(8, (18, 0, 0)), (16, (16, 0, 0))], **both((8, 16), ((-40, 0, 110), (-40, 0, 115)), (30, 30))}, flut(22, 60, 3), [(0, H), (11, (0, 0.28, 0)), (22, H)])
    m.actions["special"][1]["hips"][-1] = (22, (0, 360, 0))
    act("roar", 36, {"chest": [(8, (-10, 0, 0)), (14, (16, 0, 0)), (28, (14, 0, 0))], "head": [(8, (-14, 0, 0)), (14, (16, 0, 0)), (28, (14, 0, 0))], **both((8, 14, 28), ((-60, 0, -10), (-20, 0, 96), (-20, 0, 92)), (-60, 30, 30))}, flut(36, 55, 4), [(0, H), (14, (0, 0.24, 0)), (28, (0, 0.24, 0)), (36, H)])
    act("eat", 26, {"head": [(4, (22, 0, 0)), (8, (-18, 0, 0)), (12, (0, 0, 10)), (16, (0, 0, -10))], **both((5, 9, 18), ((-50, 0, 0), (-74, 0, -16), (-70, 0, -14)), (-30, -60, -56))})
    act("land", 10, {"spine": [(3, (-12, 0, 0))], "leg_l": [(3, (-26, 0, 0))], "leg_r": [(3, (-20, 0, 0))], "shin_l": [(3, (34, 0, 0))], "shin_r": [(3, (30, 0, 0))]}, None, [(0, H), (3, (0, 0.02, 0)), (10, H)])
    act("fidget", 60, {"head": [(10, (-6, 34, 10)), (22, (-6, 34, 10)), (34, (4, -30, -6)), (46, (4, -30, -6))], "arm_r": [(10, (-60, 0, 10)), (22, (-60, 0, 10)), (34, z)], "fore_r": [(10, (-50, 0, 0)), (22, (-56, 0, 0)), (34, z)], "hips": [(30, (0, 14, 6))]}, flut(60, 32, 5))
    act("hurt", 10, {"hips": [(3, (20, 0, 12))], "head": [(3, (-16, 10, 0))], **both((3,), ((-30, 0, 50),), (20,)), "leg_l": [(3, (-30, 0, 0))], "leg_r": [(3, (-24, 0, 0))]})
    act("dodge", 10, {"hips": [(5, (0, 0, 60))]})

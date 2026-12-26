"""Gloomflit (original design): a moth-bat made of cave dark, with a lantern in its belly that only wakes near the light."""
import math

import moves
from k64blend import Model, T, S, RX, RY, RZ, loop, sinf, cosf
from quad import absolute, spike, tube, bez

FUR = (0.30, 0.22, 0.42)
FUR_D = (0.18, 0.13, 0.28)
RUFF = (0.62, 0.52, 0.78)
WING = (0.36, 0.20, 0.52)
WING_L = (0.72, 0.42, 0.78)
BONE = (0.22, 0.15, 0.30)
SPOT = (0.55, 1.0, 0.85)
FANG = (0.90, 0.88, 0.80)
EYE = (1.0, 0.78, 0.25)


def build():
    m = Model("gloomflit").glows(SPOT)
    m.TRIS, m.PAINT, m.RAGGED, m.SCALE, m.SKIN = 8500, 0.004, 0.03, 0.9, 0.04
    m.surf = {WING: "cloth", WING_L: "cloth", FANG: "horn", "*": "fur"}
    m.force_clay = True
    m.bone("hips", (0, 0.72, 0.05))
    m.bone("chest", (0, 0.86, 0.0), "hips")
    m.bone("head", (0, 1.05, -0.06), "chest")
    for s, x in (("l", -1), ("r", 1)):
        m.bone("wing_" + s, (x * 0.16, 0.94, 0.04), "chest")
        m.bone("tip_" + s, (x * 0.62, 1.12, 0.06), "wing_" + s)
        m.bone("leg_" + s, (x * 0.09, 0.62, 0.05), "hips")
    absolute(m, "chest")
    m.blend = 0.07
    m.sphere(FUR, 0.205, T(0, 0.88, 0.0) @ S(1.02, 1.0, 0.95))
    for i in range(18):  # ruff
        a = i * math.tau / 18
        m.blend = 0.015
        spike(m, RUFF if i % 2 else FUR, (math.sin(a) * 0.12, 0.99, math.cos(a) * 0.11 - 0.02), (math.sin(a) * 0.27, 0.88 - 0.02 * (i % 3), math.cos(a) * 0.25 - 0.02), 0.052, n=4)
    absolute(m, "hips")
    m.blend = 0.06
    m.sphere(FUR_D, 0.175, T(0, 0.70, 0.03) @ S(0.98, 1.1, 0.95))
    m.limb(FUR_D, (0, 0.62, 0.05), (0, 0.40, 0.14), 0.12, 0.035)
    m.force_clay = False
    m.sphere(SPOT, 0.085, T(0, 0.68, -0.115) @ S(1, 1.25, 0.55), segs=12, rings=8)
    m.force_clay = True
    absolute(m, "head")
    m.blend = 0.05
    m.sphere(FUR, 0.185, T(0, 1.12, -0.07) @ S(1.08, 0.94, 0.98))
    m.sphere(RUFF, 0.095, T(0, 1.055, -0.20) @ S(1.1, 0.75, 0.8))
    m.blend = 0.01
    m.sphere(FUR_D, 0.028, T(0, 1.085, -0.275) @ S(1.2, 0.8, 0.7))
    for sx in (-1, 1):
        spike(m, FANG, (sx * 0.042, 1.02, -0.255), (sx * 0.046, 0.945, -0.262), 0.018, n=4)
        m.blend = 0.02   # tall ears
        q = bez((sx * 0.10, 1.22, -0.03), (sx * 0.20, 1.42, -0.02), (sx * 0.24, 1.62, 0.07), 8)
        for k, p in enumerate(q):
            m.sphere(FUR if k % 8 else FUR_D, 0.082 * math.sin(math.pi * min(0.95, 0.35 + 0.62 * k / 8)) + 0.010, T(*p) @ RZ(-sx * 0.35) @ S(0.95, 1.1, 0.42))
        for k, p in enumerate(q[1:7]):
            m.sphere(WING_L, 0.048 * math.sin(math.pi * min(0.95, 0.4 + 0.55 * k / 6)) + 0.006, T(p[0], p[1], p[2] - 0.030) @ RZ(-sx * 0.35) @ S(0.8, 1.1, 0.3))
        tube(m, BONE, bez((sx * 0.05, 1.27, -0.12), (sx * 0.09, 1.48, -0.26), (sx * 0.22, 1.50, -0.40), 7), [0.014, 0.012, 0.011, 0.010, 0.009, 0.009, 0.010, 0.018])   # feelers
        m.eye(T(sx * 0.098, 1.145, -0.205) @ RY(-sx * 0.55), 0.068, 0.074, EYE, iris_r=0.94, pupil=(0.40, 0.62), white=(1.0, 0.85, 0.45), depth=0.85, lid=0.15)
    for s, sx in (("l", -1), ("r", 1)):
        A, W = (sx * 0.16, 0.94, 0.04), (sx * 0.62, 1.12, 0.06)
        tips = [(sx * 1.30, 1.02, 0.12), (sx * 1.12, 0.72, 0.16), (sx * 0.80, 0.56, 0.17), (sx * 0.44, 0.56, 0.14)]
        absolute(m, "wing_" + s)
        m.blend = 0.02
        tube(m, BONE, [A, ((A[0] + W[0]) / 2, 1.09, 0.03), W], [0.050, 0.038, 0.032])
        m.blend = 0.008
        for i in range(9):  # inner skin, between body and wrist
            t = i / 8
            top = (A[0] + (W[0] - A[0]) * t, 0.94 + 0.18 * t + 0.05 * math.sin(math.pi * t), 0.045)
            bot = (sx * (0.15 + 0.32 * t), 0.66 - 0.08 * t + 0.06 * math.sin(math.pi * t), 0.11)
            m.limb(WING if i % 3 else WING_L, top, bot, 0.030, 0.016)
        absolute(m, "tip_" + s)
        for i, q in enumerate(tips):
            tube(m, BONE, bez(W, ((W[0] + q[0]) / 2 + sx * 0.05, (W[1] + q[1]) / 2 + 0.05, 0.08), q, 5), [0.030, 0.025, 0.021, 0.017, 0.013, 0.006])
        for a, b in zip(tips, tips[1:]):
            for k in range(1, 7):
                t = k / 7
                e = [a[j] + (b[j] - a[j]) * t for j in range(3)]
                p = [W[j] + (e[j] - W[j]) * (0.95 - 0.16 * math.sin(math.pi * t)) for j in range(3)]
                m.limb(WING_L if k in (3, 4) else WING, W, tuple(p), 0.022, 0.015)
        m.force_clay = False
        m.sphere(SPOT, 0.045, T(sx * 0.98, 0.86, 0.095) @ S(1, 1.2, 0.30), segs=10, rings=6)
        m.sphere(SPOT, 0.028, T(sx * 0.82, 0.78, 0.10) @ S(1, 1.2, 0.35), segs=8, rings=5)
        m.force_clay = True
        absolute(m, "leg_" + s)
        m.blend = 0.02
        m.limb(BONE, (sx * 0.09, 0.62, 0.04), (sx * 0.10, 0.46, 0.0), 0.030, 0.020)
        for k in (-1, 0, 1):
            spike(m, BONE, (sx * 0.10, 0.46, 0.0), (sx * 0.10 + k * 0.05, 0.40, -0.05), 0.016, n=3)
    n, z = 12, (0, 0, 0)

    def flap(f, amp, base, k=1):
        return {"wing_l": loop(f, n, lambda a: (0, 0, -(base + sinf(a * k) * amp))), "wing_r": loop(f, n, lambda a: (0, 0, base + sinf(a * k) * amp)),
                "tip_l": loop(f, n, lambda a: (0, 0, cosf(a * k) * amp * 0.7)), "tip_r": loop(f, n, lambda a: (0, 0, -cosf(a * k) * amp * 0.7))}
    bob = lambda f, h, k=1: loop(f, n, lambda a: (0, -cosf(a * k) * h, 0))
    dang = lambda f, v: {"leg_l": loop(f, n, lambda a: (v + sinf(a) * 8, 0, 0)), "leg_r": loop(f, n, lambda a: (v + sinf(a + .3) * 8, 0, 0))}
    m.action("idle", 16, {**flap(16, 34, 4), "head": loop(16, n, lambda a: (sinf(a) * 4, 0, 0)), "hips": loop(16, n, lambda a: (sinf(a) * 5, 0, 0)), **dang(16, 10)}, root=bob(16, 0.05))
    m.action("walk", 14, {**flap(14, 38, 4), "chest": loop(14, n, lambda a: (-12, 0, 0)), "head": loop(14, n, lambda a: (10, 0, 0)), **dang(14, 30)}, root=bob(14, 0.05))
    m.action("run", 10, {**flap(10, 46, 6), "chest": loop(10, n, lambda a: (-28, 0, 0)), "head": loop(10, n, lambda a: (24, 0, 0)), **dang(10, 50)}, root=bob(10, 0.05))
    m.action("attack", 14, {"wing_l": [(0, z), (4, (0, 30, -62)), (8, (0, -40, 26)), (14, z)], "wing_r": [(0, z), (4, (0, -30, 62)), (8, (0, 40, -26)), (14, z)], "chest": [(0, z), (4, (26, 0, 0)), (8, (-46, 0, 0)), (14, z)], "head": [(0, z), (4, (-20, 0, 0)), (8, (30, 0, 0)), (14, z)],
                              "leg_l": [(0, z), (8, (-60, 0, 0)), (14, z)], "leg_r": [(0, z), (8, (-60, 0, 0)), (14, z)]}, root=[(0, z), (4, (0, 0.12, 0.08)), (8, (0, -0.12, -0.20)), (14, z)])
    m.action("special", 18, {**{k: [(0, z), (6, (0, 0, v)), (12, (0, 0, v * 0.8)), (18, z)] for k, v in (("wing_l", -70), ("wing_r", 70))}, "head": [(0, z), (6, (-24, 0, 0)), (18, z)]})
    m.action("hurt", 10, {"chest": [(0, z), (3, (24, 0, 18)), (10, z)], "wing_l": [(0, z), (3, (0, 0, -56)), (10, z)], "wing_r": [(0, z), (3, (0, 0, 40)), (10, z)]})
    m.action("stun", 40, {**flap(40, 8, -52, 2), "head": loop(40, n, lambda a: (16, sinf(a) * 14, sinf(a) * 12)), "hips": loop(40, n, lambda a: (0, 0, sinf(a) * 8))}, root=loop(40, n, lambda a: (0, -0.30, 0)))
    moves.simple(m)
    return m

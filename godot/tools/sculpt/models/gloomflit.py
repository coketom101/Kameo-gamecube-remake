"""Gloomflit (original design): a thief of the caves, half man, half moth-bat, made of the dark itself. A small wiry body in black fur, bat
wings on its back, tall ears and feelers, a ragged vest and scarf, claws, and a lantern of stolen light at the belt."""
import math

import hero
from coat import web
from hero import off
from k64blend import T, S, RX, RY, RZ, loop, sinf, cosf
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
VEST, SCARF, BRASS = (0.12, 0.09, 0.17), (0.46, 0.14, 0.34), (0.70, 0.52, 0.26)

J = dict(hip=(0.058, 0.610, 0.02), knee=(0.088, 0.390, -0.040), ankle=(0.092, 0.170, 0.030), shoulder=(0.140, 0.895, 0.0), elbow=(0.225, 0.735, 0.020), wrist=(0.262, 0.570, -0.050),
         waist=(0, 0.690, 0.01), chest=(0, 0.780, 0.005), neck=(0, 0.940, 0.0), head=(0, 0.965, -0.02), jaw=(0, 1.000, -0.090))


def claw_foot(m, s, x, W):
    m.sphere(BONE, 0.026, T(W[0], W[1] - 0.030, W[2] - 0.010))
    for a in (-0.5, 0.0, 0.5, math.pi):
        spike(m, BONE, (W[0], W[1] - 0.030, W[2] - 0.010), (W[0] + math.sin(a) * 0.080, W[1] - 0.075, W[2] - 0.010 - math.cos(a) * 0.080), 0.017, n=4, bend=(0, 0.018, 0))


def build():
    m = hero.start("gloomflit", J, 13000, 0.80, ((0, 0.620, 0.075), (0, 0.500, 0.160)))
    m.glows(SPOT)
    m.PAINT, m.RAGGED, m.TUFT = 0.003, 0.010, 0.022
    for s, x in (("l", -1), ("r", 1)):
        m.bone("wing_" + s, (x * 0.060, 0.930, 0.085), "chest")
        m.bone("tip_" + s, (x * 0.580, 1.140, 0.110), "wing_" + s)
    m.surf = {WING: "cloth", WING_L: "cloth", FANG: "horn", BONE: "horn", VEST: "cloth", SCARF: "cloth", BRASS: "metal", "*": "fur"}
    m.dense = lambda p: 1 + 0.9 * (p[:, 1] > 0.98) * (abs(p[:, 0]) < 0.3)
    hero.torso(m, FUR, FUR, 0.118, 0.074, 0.080, pecs=0.7)
    hero.arms(m, FUR, 0.036, 0.037, 0.092, fingers=4, claw=FANG, Hc=BONE)
    hero.legs(m, FUR_D, 0.056, 0.040, foot=claw_foot)
    absolute(m, "chest")         # vest, open in front
    m.blend = 0.008
    for x in (-1, 1):
        for i in range(5):
            y = 0.900 - 0.050 * i
            absolute(m, "chest" if i < 3 else "spine")
            for a in (0.75, 1.45, 2.15, 2.85):
                r = (0.122 - 0.010 * max(0, i - 1))
                m.sphere(VEST, 1.0, T(x * math.sin(a) * r * 0.86, y, 0.005 - math.cos(a) * r * 0.66) @ RY(-x * a) @ S(0.046, 0.034, 0.018))
        absolute(m, "spine")
        spike(m, VEST, (x * 0.060, 0.690, -0.055), (x * 0.085, 0.590, -0.075), 0.026, n=4)
        spike(m, VEST, (x * 0.070, 0.690, 0.045), (x * 0.090, 0.560, 0.085), 0.030, n=4)
    absolute(m, "chest")
    m.blend = 0.010
    for i in range(16):          # ruff over a scarf
        a = i * math.tau / 16
        spike(m, RUFF if i % 2 else FUR, (math.sin(a) * 0.050, 0.955, -0.010 - math.cos(a) * 0.050), (math.sin(a) * 0.150, 0.885 - 0.012 * (i % 3), -0.010 - math.cos(a) * 0.130), 0.034, n=4)
    tube(m, SCARF, [(math.sin(i * math.tau / 16) * 0.076, 0.940 - 0.012 * math.cos(i * math.tau / 16), -0.012 - math.cos(i * math.tau / 16) * 0.076) for i in range(17)], [0.022 + 0.003 * math.sin(i * 1.9) for i in range(17)])
    for x, L in ((-0.020, 0.30), (0.030, 0.24)):     # its ends fly behind, between the wings
        for d in (-0.018, 0, 0.018):
            tube(m, SCARF, [off(p, d * (0.6 + 0.12 * i), 0, 0) for i, p in enumerate(bez((x, 0.930, 0.070), (x * 1.6, 0.930, 0.190), (x * 2.6, 0.930 - L, 0.240), 7))], [0.0120] * 8)
    hero.belt(m, VEST, 0.645, 0.076, 0.074, 0.012, 0.014, BRASS)
    absolute(m, "hips")          # the lantern
    m.blend = 0.004
    c = (-0.092, 0.560, -0.050)
    tube(m, BRASS, [off(c, 0, 0.085, 0.010), off(c, -0.004, 0.062, 0), off(c, 0, 0.040, 0)], [0.005] * 3)
    for y in (0.036, -0.038):
        m.sphere(BRASS, 0.028, T(*off(c, 0, y, 0)) @ S(1, 0.35, 1))
    for i in range(4):
        a = i * math.tau / 4 + 0.6
        m.limb(BRASS, off(c, math.sin(a) * 0.029, 0.034, math.cos(a) * 0.029), off(c, math.sin(a) * 0.029, -0.036, math.cos(a) * 0.029), 0.0045, 0.0045)
    m.force_clay = False
    m.sphere(SPOT, 0.027, T(*c) @ S(1, 1.2, 1), segs=12, rings=8)
    m.force_clay = True
    absolute(m, "tail1")
    m.blend = 0.015
    m.limb(FUR_D, (0, 0.620, 0.060), (0, 0.500, 0.150), 0.034, 0.024)
    absolute(m, "tail2")
    spike(m, FUR_D, (0, 0.500, 0.150), (0, 0.400, 0.260), 0.026, n=4)
    with hero.bigger(m, (0, 1.000, -0.05), 0.82, (0, 0.010, 0.010)):
        head(m)
    wings(m)
    clips(m)
    return m


def head(m):
    absolute(m, "head")
    m.blend = 0.05
    m.sphere(FUR, 0.185, T(0, 1.12, -0.07) @ S(1.08, 0.94, 0.98))
    m.sphere(RUFF, 0.095, T(0, 1.055, -0.20) @ S(1.1, 0.75, 0.8))
    m.blend = 0.01
    m.sphere(FUR_D, 0.028, T(0, 1.085, -0.275) @ S(1.2, 0.8, 0.7))
    for sx in (-1, 1):
        spike(m, FANG, (sx * 0.042, 1.02, -0.255), (sx * 0.046, 0.965, -0.262), 0.014, n=4)
        m.blend = 0.012
        tube(m, FUR_D, bez((sx * 0.020, 1.175, -0.262), (sx * 0.085, 1.235, -0.250), (sx * 0.180, 1.235, -0.130), 6), [0.012, 0.018, 0.021, 0.021, 0.018, 0.013, 0.007])   # brow
        m.blend = 0.02   # tall ears
        q = bez((sx * 0.10, 1.22, -0.03), (sx * 0.20, 1.42, -0.02), (sx * 0.24, 1.62, 0.07), 8)
        for k, p in enumerate(q):
            m.sphere(FUR if k % 8 else FUR_D, 0.082 * math.sin(math.pi * min(0.95, 0.35 + 0.62 * k / 8)) + 0.010, T(*p) @ RZ(-sx * 0.35) @ S(0.95, 1.1, 0.42))
        for k, p in enumerate(q[1:7]):
            m.sphere(WING_L, 0.048 * math.sin(math.pi * min(0.95, 0.4 + 0.55 * k / 6)) + 0.006, T(p[0], p[1], p[2] - 0.030) @ RZ(-sx * 0.35) @ S(0.8, 1.1, 0.3))
        tube(m, BONE, bez((sx * 0.05, 1.27, -0.12), (sx * 0.09, 1.48, -0.26), (sx * 0.22, 1.50, -0.40), 7), [0.014, 0.012, 0.011, 0.010, 0.009, 0.009, 0.010, 0.018])   # feelers
        m.eye(T(sx * 0.098, 1.145, -0.205) @ RY(-sx * 0.55) @ RZ(sx * 0.22), 0.068, 0.062, EYE, iris_r=0.94, pupil=(0.40, 0.62), white=(1.0, 0.85, 0.45), depth=0.85, lid=0.15)


def wings(m):
    for s, sx in (("l", -1), ("r", 1)):
        A, W = (sx * 0.06, 0.93, 0.085), (sx * 0.58, 1.14, 0.11)
        tips = [(sx * 1.30, 1.02, 0.12), (sx * 1.12, 0.72, 0.16), (sx * 0.80, 0.56, 0.17), (sx * 0.44, 0.56, 0.14)]
        absolute(m, "wing_" + s)
        m.blend = 0.02
        tube(m, BONE, [A, ((A[0] + W[0]) / 2, 1.10, 0.08), W], [0.050, 0.038, 0.032])
        m.blend = 0.008
        top = [(A[0] + (W[0] - A[0]) * t, 0.93 + 0.21 * t + 0.05 * math.sin(math.pi * t), 0.090) for t in (i / 4 for i in range(5))]
        bot = [(sx * (0.06 + 0.38 * t), 0.66 - 0.10 * t, 0.12 + 0.02 * t) for t in (i / 4 for i in range(5))]
        web(m, WING, WING_L, [[t, tuple((t[k] + q[k]) / 2 + (0, 0, 0.03)[k] for k in range(3)), q] for t, q in zip(top, bot)], dip=0.04, billow=0.0, nu=2, nv=6)
        absolute(m, "tip_" + s)
        for i, q in enumerate(tips):
            tube(m, BONE, bez(W, ((W[0] + q[0]) / 2 + sx * 0.05, (W[1] + q[1]) / 2 + 0.05, 0.08), q, 5), [0.030, 0.025, 0.021, 0.017, 0.013, 0.006])
        web(m, WING, WING_L, [bez(W, ((W[0] + q[0]) / 2 + sx * 0.05, (W[1] + q[1]) / 2 + 0.05, 0.08), q, 5) for q in tips], dip=0.20, billow=0.10)
        m.force_clay = False
        m.sphere(SPOT, 0.045, T(sx * 0.98, 0.86, 0.095) @ S(1, 1.2, 0.30), segs=10, rings=6)
        m.sphere(SPOT, 0.028, T(sx * 0.82, 0.78, 0.10) @ S(1, 1.2, 0.35), segs=8, rings=5)
        m.force_clay = True


def clips(m):
    """The body hangs in the air as Lumisprite's does, carried by slower, wider wings."""
    n, z = 12, (0, 0, 0)
    hero.script("lumisprite").clips(m)

    def flap(f, amp, base, k=1):
        return {"wing_l": loop(f, n, lambda a: (0, 0, -(base + sinf(a * k) * amp))), "wing_r": loop(f, n, lambda a: (0, 0, base + sinf(a * k) * amp)),
                "tip_l": loop(f, n, lambda a: (0, 0, cosf(a * k) * amp * 0.7)), "tip_r": loop(f, n, lambda a: (0, 0, -cosf(a * k) * amp * 0.7))}
    beats = {"idle": (30, 4, 4), "walk": (36, 4, 2), "run": (44, 6, 2), "swim": (30, 4, 2), "jump": (46, 6, 1), "fall": (24, 10, 1), "glide": (12, 8, 2)}
    for name, (f, keys, _) in m.actions.items():
        for b in ("wing_fl", "wing_fr", "wing_bl", "wing_br"):
            keys.pop(b, None)
        keys.update(flap(f, *beats.get(name, (34, 4, 2 if f > 12 else 1))))
    f, keys, _ = m.actions["attack"]
    a, b = round(f * 0.3), round(f * 0.55)
    keys.update({"wing_l": [(0, z), (a, (0, 30, -62)), (b, (0, -40, 26)), (f, z)], "wing_r": [(0, z), (a, (0, -30, 62)), (b, (0, 40, -26)), (f, z)]})
    m.action("stun", 40, {**m.actions["idle"][1], **flap(40, 8, -52, 2), "head": loop(40, n, lambda a: (16, sinf(a) * 14, sinf(a) * 12)), "hips": loop(40, n, lambda a: (0, 0, sinf(a) * 8))}, root=loop(40, n, lambda a: (0, -0.12, 0)))

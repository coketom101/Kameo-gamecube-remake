"""Stormtail (original design): a storm runner. A marten that stands like a sprinter: slim, long-legged, the colour of a thunderhead, forks
of light down arms and flanks, copper bands to catch the lightning, a short sash, and a tail that is a cloud with its own weather.
Stage 1 grows a mane of cloud, stage 2 lets lightning stand up along the back."""
import math

import hero
import numpy as np
from hero import off
from k64blend import T, S, RX, RY, RZ
from quad import absolute, bez, spike, tube

FUR, FUR_D, FUR_L, CREAM = (0.25, 0.30, 0.54), (0.12, 0.14, 0.30), (0.48, 0.55, 0.80), (0.94, 0.93, 0.88)
CLOUD, CLOUD_D, BOLT, BOLT_B = (0.66, 0.71, 0.88), (0.36, 0.40, 0.62), (1.0, 0.88, 0.25), (0.55, 0.90, 1.0)
DARK, CLAW, EYE = (0.04, 0.04, 0.08), (0.90, 0.88, 0.76), (1.0, 0.84, 0.16)
CLOTH, SASH, COPPER = (0.16, 0.17, 0.24), (0.90, 0.66, 0.14), (0.86, 0.48, 0.26)

J = dict(hip=(0.096, 0.80, 0.03), knee=(0.140, 0.470, -0.055), ankle=(0.150, 0.150, 0.095), shoulder=(0.192, 1.205, 0.0), elbow=(0.285, 0.965, 0.025), wrist=(0.320, 0.735, -0.045),
         waist=(0, 0.92, 0.02), chest=(0, 1.055, 0.01), neck=(0, 1.275, 0.0), head=(0, 1.325, -0.015), jaw=(0, 1.385, -0.080))
TP = bez((0, 0.840, 0.110), (0, 0.560, 0.560), (0, 1.060, 0.680), 12)


def fork(m, col, pts, w):
    """A flat zigzag of light."""
    for a, b in zip(pts, pts[1:]):
        m.seg(col, a, b, w, w * 0.9)


def build():
    m = hero.start("stormtail", J, 18000, 0.88, (TP[0], TP[4], TP[8]))
    m.TUFT, m.PAINT, m.RAGGED = 0.028, 0.0028, 0.005
    m.glows(BOLT, BOLT_B)
    m.surf = {DARK: "eye", CLAW: "horn", CLOTH: "cloth", SASH: "cloth", COPPER: "metal", "*": "fur"}
    m.dense = lambda p: 1 + 1.6 * (p[:, 1] > 1.31)
    m.hairy = lambda p: 0.5 + 0.5 * ((p[:, 1] > 1.10) | (p[:, 2] > 0.16))
    hero.torso(m, FUR, FUR, 0.165, 0.102, 0.108, pecs=0.85)
    hero.arms(m, FUR, 0.055, 0.053, 0.102, fingers=4, claw=CLAW, Hc=FUR_D)
    hero.legs(m, CLOTH, 0.096, 0.064, Lc=FUR, foot=hero.paw(FUR_D, CLAW, 0.094), cuff=SASH, loose=0.006)
    hero.tint(m, FUR, CREAM, lambda p, n: np.interp(p[:, 1], (0.86, 0.96, 1.08, 1.18, 1.26), (0.030, 0.042, 0.062, 0.074, 0.050)) - np.abs(p[:, 0]) - 1.6 * np.maximum(p[:, 2] + 0.03, 0) - 9 * (p[:, 1] > 1.31))
    hero.tint(m, FUR, FUR_D, lambda p, n: 0.050 - np.abs(p[:, 0]) - 9 * ((p[:, 2] < 0.05) | (p[:, 1] > 1.28) | (p[:, 1] < 0.86)), 0.014)
    absolute(m, "chest")
    m.blend = 0.03
    m.limb(FUR, (0, 1.24, 0.0), (0, 1.37, -0.020), 0.054, 0.050)
    m.blend = 0.012
    for i in range(7):       # bib
        x = (i - 3) * 0.026
        spike(m, CREAM, (x, 1.300, -0.062), (x * 1.5, 1.165 + abs(i - 3) * 0.022, -0.118), 0.032, bend=(0, 0, -0.022))
    for s, x, f in hero.sides(J):
        A, B, W = f("shoulder"), f("elbow"), f("wrist")
        absolute(m, "arm_" + s)
        m.blend = 0.003
        m.sphere(COPPER, 0.0535, T(*hero.lerp(A, B, 0.60)) @ RZ(x * 0.36) @ S(1, 0.36, 1.06))
        absolute(m, "fore_" + s)
        for t in (0.60, 0.72, 0.84):
            m.sphere(COPPER if t != 0.72 else CLOTH, 0.0450 - 0.006 * (t - 0.6) + (0 if t != 0.72 else -0.002), T(*hero.lerp(B, W, t)) @ RZ(x * 0.14) @ S(1, 0.36, 1.04))
        spike(m, COPPER, off(hero.lerp(B, W, 0.72), x * 0.030, 0, 0.018), off(hero.lerp(B, W, 0.30), x * 0.062, 0.030, 0.060), 0.013, n=5)     # a small rod
        m.sphere(COPPER, 0.0130, T(*off(hero.lerp(B, W, 0.28), x * 0.064, 0.034, 0.063)))
        spike(m, FUR_L, off(B, x * 0.008, 0.01, 0.018), off(B, x * 0.018, 0.055, 0.075), 0.024)
        K, L = f("knee"), f("ankle")
        absolute(m, "shin_" + s)
        m.blend = 0.014
        m.limb(FUR_D, hero.lerp(K, L, 0.55), L, 0.042, 0.043)
        spike(m, FUR_D, off(hero.lerp(K, L, 0.72), 0, 0, 0.018), off(L, x * 0.006, 0.105, 0.060), 0.026)
        m.blend = 0.003
        m.sphere(COPPER, 0.0500, T(*hero.lerp(K, L, 0.90)) @ S(1, 0.30, 1.04))
    # sash and strap
    hero.belt(m, CLOTH, 0.885, 0.114, 0.108, 0.020, 0.026, None, 0.004)
    hero.belt(m, SASH, 0.905, 0.112, 0.106, 0.020, 0.012, COPPER, 0.006)
    hero.flap(m, CLOTH, SASH, 0.875, 0.610, 0.056, -0.095, 0.045)
    absolute(m, "chest")
    m.blend = 0.004
    q = hero.onto(m, bez((0.140, 1.255, -0.050), (0.0, 1.130, -0.165), (-0.115, 0.970, -0.080), 14), (0, 0, 1), 0.003)
    for d in (-0.011, 0, 0.011):
        tube(m, CLOTH, [off(p, d, -d, 0) for p in q], [0.0115] * 15)
    for i in (3, 5, 7, 9):   # copper pins on the strap
        spike(m, COPPER, off(q[i], 0.018, 0.018, -0.012), off(q[i], -0.020, -0.022, -0.014), 0.0085, n=5)
    with hero.bigger(m, (0, 1.32, -0.02), 1.20):
        head(m)
    cloud(m)
    m.force_clay = False     # lightning on arms, flanks and shins
    for s, x, f in hero.sides(J):
        A, B, W = f("shoulder"), f("elbow"), f("wrist")
        K, L = f("knee"), f("ankle")
        for bone, pts, d, w in (("arm_" + s, [off(A, x * 0.020, 0.040, -0.050), off(A, x * 0.055, -0.020, -0.040), off(A, x * 0.030, -0.045, -0.060), off(A, x * 0.070, -0.125, -0.040)], (-x * 0.35, 0, 1), 0.0095),
                                ("fore_" + s, [off(B, x * 0.010, -0.010, -0.040), off(B, x * 0.032, -0.055, -0.045), off(B, x * 0.010, -0.075, -0.055), off(B, x * 0.028, -0.125, -0.055)], (-x * 0.25, 0, 1), 0.0080),
                                ("spine", [(x * 0.108, 1.075, -0.05), (x * 0.078, 1.015, -0.07), (x * 0.108, 0.995, -0.06), (x * 0.075, 0.930, -0.07)], (-x * 0.7, 0, 1), 0.0085),
                                ("shin_" + s, [off(K, x * 0.010, -0.120, -0.040), off(K, x * 0.036, -0.160, -0.030), off(K, x * 0.008, -0.180, -0.030), off(K, x * 0.026, -0.235, -0.010)], (-x * 0.3, 0, 1), 0.0080)):
            absolute(m, bone)
            fork(m, BOLT, hero.onto(m, pts, d, 0.0015), w)
    m.force_clay = True
    absolute(m, "chest", 1)
    for i in range(13):      # stage 1: a mane of cloud
        a = (i - 6) * 0.40
        spike(m, CLOUD if i % 2 else CLOUD_D, (math.sin(a) * 0.070, 1.305 + math.cos(a) * 0.020, 0.040), (math.sin(a) * 0.185, 1.290 + math.cos(a) * 0.145, 0.165), 0.044, n=4)
    m.force_clay = False     # stage 2: standing lightning
    for i in range(5):
        absolute(m, "chest" if i < 3 else "spine", 2)
        y = 1.270 - 0.085 * i
        z = 0.110 + (0, 0.012, 0.010, -0.005, -0.02)[i]
        h, w = 0.30 + 0.08 * math.sin(i * 1.3 + 1), 0.050 if i % 2 else -0.050
        fork(m, BOLT if i % 2 else BOLT_B, [(0, y, z), (w, y + 0.04, z + h * 0.40), (-w * 0.6, y + 0.10, z + h * 0.46), (w * 0.4, y + 0.16, z + h)], 0.015)
    absolute(m, "tail3", 2)
    for i in range(6):
        a, q = i * math.tau / 6, TP[9]
        fork(m, BOLT if i % 2 else BOLT_B, [(math.sin(a) * 0.09, q[1] + math.cos(a) * 0.09, q[2]), (math.sin(a + .3) * 0.18, q[1] + math.cos(a + .3) * 0.18, q[2] + 0.04), (math.sin(a) * 0.20, q[1] + math.cos(a) * 0.20, q[2] - 0.02), (math.sin(a + .1) * 0.32, q[1] + math.cos(a + .1) * 0.32, q[2] + 0.03)], 0.014)
    m.force_clay = True
    m.cur_stage = 0
    hero.clips(m, ("tail1", "tail2", "tail3"), stride=33, run=56, heavy=0.7)
    return m


def cloud(m):
    for i in range(12):      # puffs round the bone of the tail
        absolute(m, ("tail1", "tail2", "tail3")[min(2, i // 4)])
        t = i / 11
        r = 0.036 + 0.092 * math.sin(min(1.0, t * 1.15) * math.pi * 0.86) ** 1.2
        m.blend = 0.035
        m.sphere(CLOUD_D if t < 0.25 else CLOUD, r, T(*TP[i]))
        m.blend = 0.015
        for k in range(5 if t > 0.2 else 0):
            a = k * math.tau / 5 + i * 0.9
            m.sphere((CLOUD, CLOUD_D, CLOUD, CREAM, CLOUD)[(k + i) % 5], r * 0.60, T(TP[i][0] + math.sin(a) * r * 0.78, TP[i][1] + math.cos(a) * r * 0.62, TP[i][2] + math.cos(a + 0.8) * r * 0.55))
    spike(m, CLOUD, TP[11], (0, 1.260, 0.610), 0.066, n=5, bend=(0, 0.02, 0.05))
    m.force_clay = False
    q = TP[8]
    for sx in (-1, 1):
        absolute(m, "tail3")
        fork(m, BOLT_B, hero.onto(m, [(sx * 0.2, q[1] - 0.075, q[2] + 0.01), (sx * 0.2, q[1] + 0.010, q[2] + 0.045), (sx * 0.2, q[1] + 0.015, q[2] - 0.02), (sx * 0.2, q[1] + 0.120, q[2] + 0.03)], (-sx, 0, 0), 0.002), 0.0105)
    m.force_clay = True
    for i in range(12):      # stage 1: a bigger cloud
        absolute(m, "tail3" if i % 2 else "tail2", 1)
        a, q = i * 2.4, TP[6 + i % 6]
        m.blend = 0.02
        m.sphere((CLOUD, CREAM, CLOUD_D)[i % 3], 0.082 - 0.006 * (i % 3), T(math.sin(a) * 0.130, q[1] + 0.04 + math.cos(a) * 0.070, q[2] + math.cos(a * 1.7) * 0.090))
    m.cur_stage = 0


def head(m):
    absolute(m, "head")
    m.blend = 0.034
    m.sphere(FUR, 0.101, T(0, 1.450, -0.030) @ S(0.98, 0.98, 1.05))
    m.sphere(FUR, 0.074, T(0, 1.395, -0.070) @ S(1.0, 0.80, 0.95))
    m.blend = 0.016
    m.limb(FUR_L, (0, 1.418, -0.108), (0, 1.404, -0.172), 0.032, 0.022)
    m.limb(CREAM, (0, 1.394, -0.104), (0, 1.390, -0.162), 0.032, 0.022)
    m.blend = 0.005
    m.sphere(DARK, 0.0130, T(0, 1.413, -0.184) @ S(1.30, 0.85, 0.75))
    m.blend = 0.0025
    m.sphere(DARK, 1.0, T(0, 1.3785, -0.132) @ S(0.034, 0.0038, 0.050))
    for sx in (-1, 1):
        m.blend = 0.012
        m.sphere(CREAM, 0.034, T(sx * 0.048, 1.396, -0.084) @ S(0.95, 0.80, 0.90))
        spike(m, CREAM, (sx * 0.060, 1.400, -0.060), (sx * 0.128, 1.352, 0.010), 0.032)
        spike(m, FUR_L, (sx * 0.070, 1.428, -0.045), (sx * 0.150, 1.402, 0.035), 0.030)
        pts = bez((sx * 0.054, 1.515, -0.015), (sx * 0.098, 1.580, 0.010), (sx * 0.120, 1.690, 0.085), 12)     # ears swept back
        for i, p in enumerate(pts):
            t = i / 12
            m.sphere(FUR_D if t > 0.6 else FUR, 0.041 * (1 - t) ** 0.65 * (1 + 0.5 * t) + 0.004, T(*p) @ RY(-sx * 0.35) @ S(1, 1.25, 0.40))
        m.blend = 0.005
        spike(m, FUR_L, (sx * 0.062, 1.530, -0.030), (sx * 0.098, 1.612, 0.018), 0.019, bend=(0, 0, -0.006))
        m.blend = 0.010      # a mask that sweeps to a point
        tube(m, FUR_D, bez((sx * 0.014, 1.436, -0.136), (sx * 0.050, 1.462, -0.128), (sx * 0.108, 1.478, -0.030), 7), [0.010, 0.017, 0.022, 0.023, 0.021, 0.017, 0.011, 0.004])
        e = T(sx * 0.0440, 1.446, -0.1230) @ RY(-sx * 0.40) @ RZ(sx * 0.30)
        m.blend = 0.003
        m.sphere(DARK, 0.0275, e @ T(0, 0, 0.006) @ S(1.22, 0.86, 0.70))
        m.eye(e, 0.0250, 0.0185, EYE, iris_r=0.90, pupil=(0.40, 0.54), slit=True, white=(1.0, 0.96, 0.76), depth=0.80, lid=0.22)
        m.blend = 0.006
        tube(m, FUR_D, bez((sx * 0.014, 1.450, -0.146), (sx * 0.044, 1.480, -0.140), (sx * 0.088, 1.494, -0.082), 6), [0.007, 0.011, 0.013, 0.013, 0.011, 0.008, 0.004])     # brow
    m.blend = 0.010
    for i in range(6):       # hair thrown back
        x = (i - 2.5) * 0.026
        spike(m, FUR_D if i % 2 else FUR_L, (x, 1.535 - abs(x) * 0.4, -0.050), (x * 1.8, 1.610 - abs(x) * 0.8, 0.085), 0.027, bend=(0, 0.020, -0.01))
        spike(m, FUR_D if i % 2 else FUR, (x, 1.500 - abs(x) * 0.4, 0.040), (x * 2.0, 1.480 - abs(x), 0.150), 0.030, bend=(0, 0.018, 0))
    m.force_clay = False
    fork(m, BOLT, hero.onto(m, [(0, 1.545, -0.12), (0.016, 1.518, -0.12), (-0.013, 1.508, -0.12), (0.002, 1.474, -0.12)], (0, -0.3, 1), 0.001), 0.0070)
    m.force_clay = True
    absolute(m, "jaw")
    m.blend = 0.008
    m.limb(CREAM, (0, 1.368, -0.080), (0, 1.369, -0.146), 0.030, 0.018)

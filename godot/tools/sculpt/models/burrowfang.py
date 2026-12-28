"""Burrowfang (original design): a digger like a stout miner. Short strong legs, a barrel of a body, arms made for shovelling with great
amber claws, a badger's face with jutting fangs under a cap of slate, leather braces, a tool belt and a lamp.
Stage 1 bristles with quills, stage 2 carries stone plates."""
import math

import hero
import numpy as np
from hero import off
from k64blend import T, S, RX, RY, RZ, loop, sinf
from quad import absolute, bez, spike, tube

FUR, FUR_L, SADDLE = (0.70, 0.48, 0.25), (0.92, 0.78, 0.54), (0.30, 0.19, 0.12)
SLATE, SLATE_L, CLAW, CLAW_D = (0.38, 0.41, 0.46), (0.56, 0.59, 0.62), (0.98, 0.64, 0.20), (0.62, 0.33, 0.12)
FANG, NOSE, EYE, DARK = (0.95, 0.89, 0.75), (0.22, 0.11, 0.11), (1.0, 0.76, 0.16), (0.05, 0.03, 0.03)
CLOTH, STRAP, BRASS, LAMP = (0.20, 0.26, 0.30), (0.26, 0.10, 0.075), (0.88, 0.64, 0.26), (1.0, 0.86, 0.45)

J = dict(hip=(0.130, 0.52, 0.03), knee=(0.185, 0.315, -0.030), ankle=(0.200, 0.110, 0.030), shoulder=(0.300, 0.985, 0.0), elbow=(0.430, 0.735, 0.030), wrist=(0.475, 0.490, -0.060),
         waist=(0, 0.64, 0.02), chest=(0, 0.79, 0.01), neck=(0, 1.060, -0.02), head=(0, 1.090, -0.05), jaw=(0, 1.120, -0.130))


def shovel(m, W, x, hand):
    """Broad digging claws in place of nails."""
    for i in range(4):
        z = W[2] - 0.010 + (i - 1.5) * 0.050
        p = (W[0] + x * 0.012, W[1] - 0.165, z)
        L = 0.185 - 0.018 * abs(i - 1.5)
        q = bez(p, off(p, x * 0.040, -L * 0.55, (i - 1.5) * 0.008), off(p, -x * 0.030, -L, (i - 1.5) * 0.018), 6)
        m.blend = 0.006
        tube(m, CLAW, q, [0.027, 0.028, 0.027, 0.024, 0.018, 0.011, 0.003])
        m.sphere(CLAW_D, 0.030, T(*p) @ S(1, 0.8, 1))


def build():
    m = hero.start("burrowfang", J, 19000, 1.15, ((0, 0.55, 0.20), (0, 0.44, 0.34)))
    m.TUFT, m.RAGGED = 0.036, 0.010
    m.surf = {SLATE: "stone", SLATE_L: "stone", CLAW: "horn", CLAW_D: "horn", FANG: "horn", NOSE: "wet", DARK: "eye", CLOTH: "cloth", STRAP: "leather", BRASS: "metal", "*": "fur"}
    m.glows(LAMP)
    m.dense = lambda p: 1 + 1.4 * (p[:, 1] > 1.07)
    m.hairy = lambda p: 0.6 + 0.4 * (p[:, 1] > 0.75)
    hero.torso(m, FUR, FUR, 0.255, 0.205, 0.190, pecs=0.9, belly=0.055)
    hero.arms(m, FUR, 0.092, 0.108, 0.160, fingers=4, Hc=SADDLE)
    hero.legs(m, CLOTH, 0.128, 0.098, Lc=SADDLE, foot=hero.paw(SADDLE, CLAW, 0.118), cuff=STRAP, loose=0.012)
    hero.tint(m, FUR, FUR_L, lambda p, n: np.interp(p[:, 1], (0.56, 0.66, 0.80, 0.92, 1.02), (0.10, 0.130, 0.140, 0.120, 0.070)) - np.abs(p[:, 0]) - 1.6 * np.maximum(p[:, 2] + 0.06, 0) - 9 * (p[:, 1] > 1.05))
    hero.tint(m, FUR, SADDLE, lambda p, n: 0.20 * (n[:, 2] - 0.35) - 9 * ((np.abs(p[:, 0]) > 0.30) | (p[:, 1] > 1.09)), 0.020)
    absolute(m, "chest")
    m.blend = 0.04
    m.limb(FUR, (0, 1.02, 0.0), (0, 1.14, -0.055), 0.128, 0.118)
    m.blend = 0.014
    for i in range(9):       # a shaggy collar
        a = (i - 4) * 0.36
        spike(m, FUR_L if i % 2 else FUR, (math.sin(a) * 0.105, 1.070, -0.040 - math.cos(a) * 0.105), (math.sin(a) * 0.190, 0.945, -0.040 - math.cos(a) * 0.180), 0.050, bend=(0, 0.01, -0.02))
    for s, x, f in hero.sides(J):
        A, B, W = f("shoulder"), f("elbow"), f("wrist")
        absolute(m, "arm_" + s)
        m.blend = 0.014
        for i in range(5):
            a = (i - 2) * 0.55
            p = off(A, x * 0.055 * math.cos(a), 0.070, 0.085 * math.sin(a))
            spike(m, FUR if i % 2 else FUR_L, p, off(p, x * 0.085 * math.cos(a), -0.110, 0.060 * math.sin(a)), 0.046, bend=(x * 0.03, 0.02, 0))
        absolute(m, "fore_" + s)
        m.blend = 0.005
        for t, r in ((0.52, 0.098), (0.64, 0.096), (0.76, 0.092), (0.88, 0.087)):      # leather bracers with brass studs
            m.sphere(STRAP, r, T(*hero.lerp(B, W, t)) @ RZ(x * 0.18) @ S(1, 0.36, 1.02))
        for t in (0.58, 0.82):
            m.sphere(BRASS, 0.020, T(*off(hero.lerp(B, W, t), x * 0.088, 0, -0.030)))
        for i in range(3):
            p = off(hero.lerp(B, W, 0.05 + 0.13 * i), x * 0.030, 0, 0.060)
            spike(m, FUR, p, off(p, x * 0.050, -0.030, 0.110), 0.040)
        absolute(m, "hand_" + s)
        shovel(m, W, x, 0.160)
    # braces, belt, pouches
    absolute(m, "chest")
    for x in (-1, 1):
        q = bez((x * 0.150, 1.045, -0.090), (x * 0.150, 0.880, -0.300), (x * 0.120, 0.640, -0.215), 12)
        q = hero.onto(m, q, (0, 0, 1), 0.004)
        m.blend = 0.004
        for d in (-0.014, 0, 0.014):
            tube(m, STRAP, [off(p, d, 0, 0) for p in q], [0.016] * 13)
        m.sphere(BRASS, 0.026, T(*q[6]) @ S(1, 1, 0.55))
        q = bez((x * 0.150, 1.045, 0.080), (x * 0.130, 0.880, 0.265), (x * 0.060, 0.640, 0.190), 12)
        q = hero.onto(m, q, (0, 0, -1), 0.004)
        for d in (-0.014, 0, 0.014):
            tube(m, STRAP, [off(p, d, 0, 0) for p in q], [0.016] * 13)
    hero.belt(m, STRAP, 0.605, 0.222, 0.212, 0.012, 0.038, BRASS)
    absolute(m, "hips")
    for x, z in ((0.150, -0.155), (-0.165, -0.140), (0.220, 0.030)):
        m.blend = 0.010
        m.box(STRAP, (0.040, 0.046, 0.028), T(x, 0.565, z) @ RY(-math.atan2(x, -z)))
        m.blend = 0.004
        m.box(SADDLE, (0.044, 0.018, 0.032), T(x, 0.598, z * 1.03) @ RY(-math.atan2(x, -z)))
        m.sphere(BRASS, 0.010, T(x * 1.10, 0.580, z * 1.23))
    with hero.bigger(m, (0, 1.10, -0.05), 1.12):
        head(m)
    absolute(m, "tail1")
    m.blend = 0.03
    m.limb(SADDLE, (0, 0.55, 0.16), (0, 0.44, 0.32), 0.064, 0.052)
    absolute(m, "tail2")
    m.limb(FUR, (0, 0.44, 0.32), (0, 0.42, 0.46), 0.052, 0.018)
    for i in range(20):      # stage 1: quills
        r, c = i // 4, i % 4
        absolute(m, "chest" if r < 4 else "spine", 1)
        m.blend = 0.008
        x = (c - 1.5) * 0.105 + 0.02 * (-1) ** r
        y, z = 1.050 - 0.085 * r, 0.150 + (0.0, 0.03, 0.045, 0.045, 0.030)[r] - abs(x) * 0.25
        spike(m, FUR_L if i % 2 else SADDLE, (x, y, z - 0.03), (x * 1.6, y + 0.105, z + 0.165), 0.021, n=5)
    for i in range(4):       # stage 2: plates
        absolute(m, "chest" if i < 3 else "spine", 2)
        m.blend = 0.012
        y, z = 1.040 - 0.120 * i, 0.165 + (0.0, 0.040, 0.050, 0.030)[i]
        m.sphere(SLATE if i % 2 else SLATE_L, 1.0, T(0, y, z) @ RX(0.42 - 0.2 * i) @ S(0.170 - 0.015 * i, 0.088, 0.044))
    for s, x, f in hero.sides(J):
        absolute(m, "arm_" + s, 2)
        A = f("shoulder")
        m.sphere(SLATE, 1.0, T(A[0] + x * 0.060, A[1] + 0.090, A[2]) @ RZ(-x * 0.65) @ S(0.150, 0.052, 0.140))
        m.sphere(SLATE_L, 1.0, T(A[0] + x * 0.115, A[1] - 0.005, A[2]) @ RZ(-x * 1.10) @ S(0.110, 0.045, 0.120))
        spike(m, CLAW, off(A, x * 0.080, 0.110, 0), off(A, x * 0.195, 0.235, 0.02), 0.036, n=5)
    m.cur_stage = 0
    tail = ("tail1", "tail2")
    hero.clips(m, tail, stride=26, run=42, heavy=1.0)
    n = 12                   # head first into the ground, arms shovelling
    d = {"hips": loop(16, n, lambda a: (-42, sinf(a) * 6, 0)), "spine": loop(16, n, lambda a: (-12, 0, 0)), "chest": loop(16, n, lambda a: (-14, -sinf(a) * 12, 0)), "head": loop(16, n, lambda a: (34 + sinf(a * 2) * 4, 0, 0)), "tail1": loop(16, n, lambda a: (30, sinf(a * 2) * 22, 0))}
    for s, x in (("l", -1), ("r", 1)):
        d["arm_" + s] = loop(16, n, lambda a, x=x: (-62 + x * sinf(a) * 46, 0, x * 14))
        d["fore_" + s] = loop(16, n, lambda a, x=x: (-46 - x * sinf(a + .2) * 26, 0, 0))
        d["leg_" + s] = loop(16, n, lambda a, x=x: (-10 - x * sinf(a) * 20, 0, x * 6))
        d["shin_" + s] = loop(16, n, lambda a, x=x: (46 + x * sinf(a) * 14, 0, 0))
    m.action("charge", 16, d, root=[(0, (0, -0.10, 0)), (16, (0, -0.10, 0))])
    return m


def head(m):
    absolute(m, "head")
    m.blend = 0.040
    m.sphere(FUR, 0.150, T(0, 1.215, -0.080) @ S(1.04, 0.94, 1.0))
    m.sphere(FUR_L, 0.105, T(0, 1.150, -0.150) @ S(1.10, 0.78, 0.95))
    m.blend = 0.018
    m.limb(FUR_L, (0, 1.180, -0.200), (0, 1.165, -0.282), 0.060, 0.046)
    m.blend = 0.008
    m.sphere(NOSE, 0.032, T(0, 1.186, -0.318) @ S(1.35, 0.85, 0.80))
    m.blend = 0.003
    m.sphere(DARK, 1.0, T(0, 1.1285, -0.225) @ S(0.078, 0.0060, 0.078))
    # a cap of slate, the peak forward like a miner's
    m.blend = 0.008
    m.sphere(SLATE, 1.0, T(0, 1.315, -0.075) @ RX(0.06) @ S(0.128, 0.060, 0.140))
    m.box(SLATE_L, (0.074, 0.017, 0.066), T(0, 1.334, -0.175) @ RX(-0.50))
    m.box(SLATE, (0.092, 0.015, 0.050), T(0, 1.286, -0.246) @ RX(-0.30))
    for sx in (-1, 1):
        m.box(SLATE_L, (0.042, 0.016, 0.070), T(sx * 0.098, 1.305, -0.118) @ RZ(-sx * 0.75) @ RX(-0.15))
    m.sphere(BRASS, 0.034, T(0, 1.352, -0.205) @ RX(math.pi / 2 - 0.35) @ S(1, 0.55, 1))
    for sx in (-1, 1):
        m.blend = 0.016
        m.sphere(FUR_L, 0.062, T(sx * 0.092, 1.145, -0.135) @ S(0.95, 0.9, 1.0))
        for i in range(3):   # whiskers of fur at the cheeks
            spike(m, FUR if i % 2 else FUR_L, (sx * 0.112, 1.170 - 0.030 * i, -0.085), (sx * (0.225 - 0.015 * i), 1.135 - 0.060 * i, 0.010), 0.044)
        m.sphere(FUR, 0.052, T(sx * 0.146, 1.280, -0.010) @ RZ(-sx * 0.7) @ S(0.95, 1.10, 0.45))
        m.blend = 0.006
        m.sphere(NOSE, 0.032, T(sx * 0.150, 1.284, -0.030) @ RZ(-sx * 0.7) @ S(0.9, 1.0, 0.35))
        # badger stripes through the eyes
        tube(m, SADDLE, bez((sx * 0.040, 1.190, -0.248), (sx * 0.086, 1.250, -0.215), (sx * 0.150, 1.245, -0.060), 7), [0.013, 0.021, 0.028, 0.031, 0.031, 0.028, 0.022, 0.014])
        e = T(sx * 0.076, 1.226, -0.2240) @ RY(-sx * 0.42) @ RZ(sx * 0.14)
        m.blend = 0.004
        m.sphere(DARK, 0.0350, e @ T(0, 0, 0.007) @ S(1.12, 0.90, 0.66))
        m.eye(e, 0.0330, 0.0290, EYE, iris_r=0.86, pupil=(0.42, 0.46), white=(0.97, 0.92, 0.80), depth=0.80, lid=0.22)
        m.blend = 0.006
        tube(m, SADDLE, bez((sx * 0.026, 1.234, -0.262), (sx * 0.070, 1.272, -0.262), (sx * 0.132, 1.278, -0.170), 6), [0.010, 0.015, 0.018, 0.018, 0.015, 0.011, 0.006])   # brow
    m.force_clay = False
    m.sphere(LAMP, 0.024, T(0, 1.357, -0.219), segs=12, rings=8)
    m.force_clay = True
    absolute(m, "jaw")
    m.blend = 0.016
    m.sphere(FUR_L, 1.0, T(0, 1.095, -0.185) @ S(0.082, 0.036, 0.082))
    for sx in (-1, 1):
        spike(m, FANG, (sx * 0.060, 1.106, -0.232), (sx * 0.086, 1.176, -0.246), 0.017, n=5, bend=(sx * 0.010, 0, -0.008))
    for i in range(5):       # chin beard
        x = (i - 2) * 0.026
        spike(m, FUR_L, (x, 1.075, -0.215), (x * 1.3, 1.000 + abs(x) * 0.8, -0.235), 0.026)

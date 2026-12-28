"""Frostmaw (original design): a wrestler of the high snows. A bear of a body in shaggy white fur with slate arms and a dark stripe from
brow to back, a badger's face with icicle tusks and a frozen beard, one shoulder of ice, a hide kilt and wrapped shins.
Stage 1 grows a mane of frost, stage 2 tall spires of ice."""
import math

import hero
import numpy as np
from hero import off
from k64blend import T, S, RX, RY, RZ
from quad import absolute, bez, spike, tube

FUR, FUR_S, SLATE, SLATE_L = (0.90, 0.94, 0.98), (0.66, 0.75, 0.87), (0.19, 0.24, 0.35), (0.34, 0.42, 0.56)
ICE, ICE_B, NOSE, CLAW = (0.62, 0.86, 1.00), (0.80, 0.95, 1.00), (0.14, 0.12, 0.19), (0.86, 0.92, 0.95)
EYE, DARK, CLOTH, STRAP, SILVER = (0.25, 0.78, 1.00), (0.04, 0.05, 0.09), (0.16, 0.24, 0.42), (0.33, 0.22, 0.17), (0.75, 0.80, 0.86)

J = dict(hip=(0.150, 0.80, 0.03), knee=(0.215, 0.470, -0.035), ankle=(0.235, 0.140, 0.050), shoulder=(0.385, 1.390, 0.0), elbow=(0.535, 1.075, 0.030), wrist=(0.585, 0.775, -0.070),
         waist=(0, 0.96, 0.02), chest=(0, 1.15, 0.01), neck=(0, 1.490, -0.02), head=(0, 1.540, -0.06), jaw=(0, 1.580, -0.155))


def build():
    m = hero.start("frostmaw", J, 20000, 1.4, ((0, 0.84, 0.24),))
    m.TUFT, m.RAGGED, m.PAINT = 0.050, 0.012, 0.0036
    m.surf = {CLAW: "horn", ICE: "horn", NOSE: "wet", DARK: "eye", CLOTH: "cloth", STRAP: "leather", SILVER: "metal", "*": "fur"}
    m.dense = lambda p: 1 + 1.4 * ((p[:, 1] > 1.52) & (p[:, 2] < 0.05))
    m.hairy = lambda p: 0.55 + 0.45 * (p[:, 1] > 1.0)
    hero.torso(m, FUR, FUR, 0.330, 0.225, 0.225, pecs=1.0, belly=0.03)
    hero.arms(m, FUR, 0.122, 0.128, 0.195, fingers=4, claw=CLAW, Hc=SLATE, Fc=SLATE_L)
    hero.legs(m, CLOTH, 0.165, 0.120, Lc=SLATE, foot=hero.paw(SLATE, CLAW, 0.150), cuff=STRAP, loose=0.012)
    hero.tint(m, FUR, SLATE, lambda p, n: np.interp(p[:, 1], (0.80, 1.0, 1.3, 1.5), (0.05, 0.10, 0.155, 0.110)) - np.abs(p[:, 0]) - 9 * ((p[:, 2] < 0.06) | (p[:, 1] > 1.54)), 0.022, like=0.12)
    absolute(m, "chest")
    m.blend = 0.05
    m.limb(FUR, (0, 1.45, 0.0), (0, 1.60, -0.060), 0.150, 0.140)
    m.sphere(FUR, 1.0, T(0, 1.46, 0.07) @ S(0.27, 0.12, 0.16))
    m.blend = 0.020
    for r in range(3):       # a great ruff over chest and shoulders
        N = 11 - r
        for i in range(N):
            a = (i - (N - 1) / 2) * (0.40 + 0.02 * r)
            s_, c_ = math.sin(a), math.cos(a)
            R0, R1, y = 0.150 + 0.035 * r, 0.255 + 0.040 * r, 1.545 - 0.075 * r
            spike(m, FUR if (i + r) % 3 else FUR_S, (s_ * R0 * 1.15, y, -0.030 - c_ * R0 * 0.85), (s_ * R1 * 1.20, y - 0.185 + 0.03 * (i % 2), -0.030 - c_ * R1 * 0.90), 0.062, bend=(s_ * 0.03, 0.03, -c_ * 0.03))
    for i in range(7):       # and down the back
        x = (i - 3) * 0.085
        spike(m, SLATE if abs(i - 3) < 2 else FUR_S, (x, 1.52 - abs(x) * 0.3, 0.150 - abs(x) * 0.2), (x * 1.25, 1.27 - abs(x) * 0.2, 0.300 - abs(x) * 0.25), 0.066, bend=(0, 0.02, 0.03))
    for s, x, f in hero.sides(J):
        A, B, W = f("shoulder"), f("elbow"), f("wrist")
        absolute(m, "arm_" + s)
        m.blend = 0.018
        for r in range(2):
            for i in range(6):
                a = (i - 2.5) * 0.55
                p = off(A, x * (0.055 + 0.030 * r) * math.cos(a), 0.085 - 0.110 * r, 0.115 * math.sin(a))
                spike(m, FUR if (i + r) % 2 else FUR_S, p, off(p, x * 0.105 * math.cos(a), -0.165, 0.070 * math.sin(a)), 0.060, bend=(x * 0.04, 0.02, 0))
        absolute(m, "fore_" + s)
        for i in range(6):   # fur over the elbow, then bare slate skin and wraps
            a = i * math.tau / 6
            p = off(B, math.sin(a) * 0.070, 0.030, math.cos(a) * 0.075)
            spike(m, FUR, p, off(p, math.sin(a) * 0.045, -0.130, math.cos(a) * 0.045), 0.052)
        m.blend = 0.005
        for i in range(4):
            m.sphere(STRAP, 0.106 - 0.004 * i, T(*hero.lerp(B, W, 0.62 + 0.105 * i)) @ RZ(x * (0.14 + 0.08 * (-1) ** i)) @ S(1, 0.36, 1.03))
        m.sphere(SILVER, 0.030, T(*off(hero.lerp(B, W, 0.78), x * 0.092, 0, -0.030)) @ S(0.6, 1.2, 1.2))
        K, L = f("knee"), f("ankle")
        absolute(m, "shin_" + s)
        for i in range(3):
            m.sphere(STRAP, 0.090 - 0.003 * i, T(*hero.lerp(K, L, 0.62 + 0.13 * i)) @ RZ(0.10 * (-1) ** i) @ S(1, 0.34, 1.04))
    # belt and kilt
    hero.belt(m, STRAP, 0.905, 0.250, 0.240, 0.018, 0.046)
    absolute(m, "hips")
    m.blend = 0.005
    m.sphere(SILVER, 1.0, T(0, 0.905, -0.236) @ S(0.075, 0.075, 0.026))
    m.sphere(CLOTH, 1.0, T(0, 0.905, -0.256) @ S(0.042, 0.042, 0.020))
    hero.flap(m, CLOTH, FUR_S, 0.885, 0.480, 0.125, -0.200, 0.060)
    hero.flap(m, CLOTH, FUR_S, 0.885, 0.540, 0.120, 0.250, 0.055, back=True)
    absolute(m, "chest")
    q = bez((-0.265, 1.490, -0.110), (0.0, 1.310, -0.395), (0.270, 1.020, -0.120), 14)
    for d in (-0.018, 0, 0.018):
        tube(m, STRAP, [off(p, d, d, 0) for p in q], [0.019] * 15)
    with hero.bigger(m, (0, 1.56, -0.06), 1.14):
        head(m)
    absolute(m, "tail1")
    m.blend = 0.03
    m.sphere(FUR, 0.095, T(0, 0.85, 0.285) @ S(0.95, 0.9, 1.2))
    m.sphere(SLATE, 0.055, T(0, 0.85, 0.385) @ S(0.9, 0.9, 1.1))
    m.force_clay = False
    absolute(m, "arm_l")     # a shoulder of ice
    for i, (dx, dz, h, r) in enumerate(((0.02, 0.0, 0.27, 0.062), (0.09, 0.06, 0.20, 0.050), (0.08, -0.07, 0.22, 0.050), (0.15, 0.0, 0.17, 0.045), (-0.05, 0.05, 0.17, 0.042))):
        m.cyl(ICE if i % 2 else ICE_B, r, 0.0, h, T(-0.385 - dx, 1.505 - dx * 0.45, dz) @ RZ(0.25 + dx * 5.0) @ RX(dz * 4), segs=6, smooth=False)
    for i in range(11):      # stage 1: a mane of frost
        a = (i - 5) * 0.30
        absolute(m, "chest", 1)
        s_, c_ = math.sin(a), math.cos(a)
        m.cyl(ICE if i % 2 else ICE_B, 0.036, 0.0, 0.24 + 0.10 * (i % 2) * c_, T(s_ * 0.200, 1.545 + c_ * 0.100, 0.085) @ RZ(-a) @ RX(0.70), segs=5, smooth=False)
    for i in range(9):       # stage 2: spires
        r = (i + 1) // 2
        absolute(m, "chest" if r < 4 else "spine", 2)
        sx = (-1 if i % 2 else 1) if i else 0
        m.cyl(ICE if i % 3 else ICE_B, 0.058, 0.0, 0.50 - 0.04 * i + 0.07 * (i % 3), T(sx * 0.115, 1.500 - 0.105 * r, 0.205 + 0.018 * min(r, 2)) @ RZ(-sx * 0.42) @ RX(0.72 + 0.10 * r), segs=6, smooth=False)
    m.cur_stage = 0
    m.force_clay = True
    hero.clips(m, ("tail1",), stride=26, run=42, heavy=1.1)
    return m


def head(m):
    absolute(m, "head")
    m.blend = 0.048
    m.sphere(FUR, 0.168, T(0, 1.700, -0.100) @ S(1.02, 0.95, 1.0))
    m.sphere(FUR, 0.115, T(0, 1.625, -0.180) @ S(1.12, 0.78, 0.95))
    m.blend = 0.020
    m.limb(FUR, (0, 1.660, -0.235), (0, 1.640, -0.320), 0.066, 0.050)
    m.blend = 0.008
    m.sphere(NOSE, 0.036, T(0, 1.664, -0.360) @ S(1.35, 0.85, 0.80))
    m.blend = 0.003
    m.sphere(DARK, 1.0, T(0, 1.5995, -0.262) @ S(0.090, 0.0065, 0.088))
    m.blend = 0.016
    tube(m, SLATE, bez((0, 1.800, -0.225), (0, 1.880, -0.120), (0, 1.790, 0.050), 7), [0.024, 0.040, 0.050, 0.055, 0.057, 0.057, 0.055, 0.050])   # the stripe over the skull
    for sx in (-1, 1):
        m.blend = 0.016
        tube(m, SLATE, bez((sx * 0.040, 1.668, -0.292), (sx * 0.096, 1.745, -0.245), (sx * 0.170, 1.755, -0.060), 7), [0.013, 0.023, 0.031, 0.035, 0.036, 0.033, 0.027, 0.018])
        m.sphere(FUR_S, 0.066, T(sx * 0.105, 1.620, -0.160) @ S(0.95, 0.9, 1.0))
        for i in range(4):   # side whiskers
            spike(m, FUR if i % 2 else FUR_S, (sx * 0.128, 1.680 - 0.040 * i, -0.095), (sx * (0.265 - 0.020 * i), 1.640 - 0.080 * i, 0.000), 0.050)
        m.sphere(SLATE_L, 0.056, T(sx * 0.140, 1.818, -0.040) @ RZ(-sx * 0.6) @ S(1.0, 1.05, 0.48))
        m.blend = 0.006
        m.sphere(FUR, 0.034, T(sx * 0.143, 1.820, -0.062) @ RZ(-sx * 0.6) @ S(0.9, 0.95, 0.35))
        m.blend = 0.010
        tube(m, FUR, bez((sx * 0.030, 1.720, -0.262), (sx * 0.075, 1.768, -0.255), (sx * 0.140, 1.762, -0.160), 6), [0.010, 0.016, 0.019, 0.019, 0.016, 0.012, 0.006])   # heavy brow
        e = T(sx * 0.082, 1.708, -0.2460) @ RY(-sx * 0.40) @ RZ(sx * 0.16)
        m.blend = 0.004
        m.sphere(DARK, 0.0370, e @ T(0, 0, 0.008) @ S(1.12, 0.88, 0.66))
        m.eye(e, 0.0315, 0.0250, EYE, iris_r=0.84, pupil=(0.42, 0.46), white=(0.93, 0.97, 0.99), depth=0.80, lid=0.32)
        m.blend = 0.004
        spike(m, ICE, (sx * 0.060, 1.612, -0.292), (sx * 0.066, 1.490, -0.322), 0.021, n=6, bend=(sx * 0.008, 0, -0.012))      # icicle tusks
    absolute(m, "jaw")
    m.blend = 0.018
    m.sphere(FUR_S, 1.0, T(0, 1.562, -0.215) @ S(0.098, 0.042, 0.095))
    for i in range(5):       # a beard with frozen ends
        x = (i - 2) * 0.034
        L = (0.12, 0.175, 0.215, 0.175, 0.12)[i]
        spike(m, FUR, (x, 1.548, -0.245), (x * 1.3, 1.548 - L, -0.285), 0.034, bend=(0, 0, -0.02))
    m.force_clay = False
    for i in (1, 2, 3):
        x = (i - 2) * 0.034
        L = (0, 0.135, 0.170, 0.135)[i]
        m.cyl(ICE_B, 0.017, 0.0, 0.095, T(x * 1.22, 1.548 - L, -0.282) @ RX(math.pi), segs=6, smooth=False)
    m.force_clay = True

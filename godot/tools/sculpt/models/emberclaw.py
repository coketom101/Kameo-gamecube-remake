"""Emberclaw (original design): an ember fox that stands like a fighter. A lean athlete's body in short red fur, dark clawed hands and
paws, a fox's head with a human brow and gaze, a sash and wrapped wrists, and fire for a mane and a tail tip.
Stage 1 lengthens the mane, stage 2 sets the shoulders and back alight."""
import math

import hero
import numpy as np
from hero import mus, off
from k64blend import T, S, RX, RY, RZ
from quad import absolute, bez, spike, tube

FUR, FUR_D, CREAM = (0.86, 0.27, 0.06), (0.52, 0.11, 0.04), (0.98, 0.78, 0.48)
SOCK, FLAME, FLAME_D = (0.17, 0.085, 0.07), (1.0, 0.72, 0.18), (1.0, 0.42, 0.06)
EYE, DARK, CLAW = (1.0, 0.70, 0.10), (0.05, 0.03, 0.03), (0.96, 0.88, 0.70)
CLOTH, TRIM, WRAP = (0.30, 0.13, 0.17), (0.93, 0.62, 0.20), (0.80, 0.68, 0.50)

J = dict(hip=(0.108, 0.84, 0.03), knee=(0.165, 0.49, -0.055), ankle=(0.180, 0.17, 0.10), shoulder=(0.225, 1.300, 0.0), elbow=(0.325, 1.045, 0.025), wrist=(0.360, 0.800, -0.045),
         waist=(0, 0.98, 0.02), chest=(0, 1.14, 0.01), neck=(0, 1.375, 0.0), head=(0, 1.435, -0.01), jaw=(0, 1.500, -0.075))


def build():
    m = hero.start("emberclaw", J, 19000, 0.9, ((0, 0.90, 0.13), (0, 0.80, 0.36), (0, 0.92, 0.60)))
    m.TUFT = 0.034
    m.surf = {DARK: "eye", CLAW: "horn", CLOTH: "cloth", TRIM: "metal", WRAP: "cloth", "*": "fur"}
    m.glows(FLAME, FLAME_D)
    m.dense = lambda p: 1 + 1.6 * (p[:, 1] > 1.42)
    m.hairy = lambda p: 0.55 + 0.45 * ((p[:, 1] > 1.18) | (p[:, 2] > 0.16))
    hero.torso(m, FUR, FUR, 0.195, 0.120, 0.122, pecs=0.95)
    hero.arms(m, FUR, 0.069, 0.066, 0.116, fingers=4, claw=CLAW, Hc=SOCK, Fc=FUR)
    hero.legs(m, CLOTH, 0.108, 0.074, Lc=FUR, foot=hero.paw(SOCK, CLAW, 0.106), cuff=TRIM, loose=0.010)
    hero.tint(m, FUR, CREAM, lambda p, n: np.interp(p[:, 1], (0.96, 1.05, 1.16, 1.28, 1.36), (0.035, 0.050, 0.074, 0.092, 0.050)) - np.abs(p[:, 0]) - 1.6 * np.maximum(p[:, 2] + 0.03, 0) - 9 * (p[:, 1] > 1.42), like=0.12)
    for k in range(3):      # dark bars on the upper arms
        hero.tint(m, FUR, SOCK, lambda p, n, k=k: 0.0085 - np.abs(p[:, 1] - 1.215 + 0.040 * k - 0.35 * (np.abs(p[:, 0]) - 0.28)) - 9 * (np.abs(p[:, 0]) < 0.235) - 0.5 * np.maximum(-p[:, 2] - 0.02, 0), 0.004)
    absolute(m, "chest")
    m.blend = 0.03
    m.limb(FUR, (0, 1.34, 0.0), (0, 1.47, -0.02), 0.062, 0.056)
    m.blend = 0.012
    for i in range(5):   # a small ruff at the collar
        x = (i - 2) * 0.036
        spike(m, CREAM, (x, 1.385, -0.075), (x * 1.5, 1.265 + abs(i - 2) * 0.022, -0.128), 0.036, bend=(0, 0, -0.022))
    for s, x, f in hero.sides(J):
        absolute(m, "fore_" + s)
        B, W = f("elbow"), f("wrist")
        m.blend = 0.012
        m.limb(SOCK, hero.lerp(B, W, 0.52), W, 0.046, 0.040)
        spike(m, FUR, off(B, x * 0.01, 0.01, 0.02), off(B, x * 0.020, 0.050, 0.075), 0.026)            # elbow tuft
        m.blend = 0.003
        for i in range(4):   # wrist wraps
            c = hero.lerp(B, W, 0.60 + i * 0.105)
            m.sphere(WRAP, 0.0535 - i * 0.0015, T(*c) @ RZ(x * (0.14 + 0.10 * (-1) ** i)) @ S(1, 0.33, 1))
        absolute(m, "shin_" + s)
        B, W = f("knee"), f("ankle")
        m.blend = 0.014
        m.limb(SOCK, hero.lerp(B, W, 0.50), W, 0.047, 0.048)
        spike(m, SOCK, off(hero.lerp(B, W, 0.72), 0, 0, 0.02), off(W, x * 0.006, 0.105, 0.060), 0.028)  # heel tuft
    # sash and hanging cloth
    hero.belt(m, CLOTH, 0.935, 0.134, 0.122, 0.022, 0.030, TRIM, 0.008)
    hero.belt(m, TRIM, 0.972, 0.128, 0.114, 0.020, 0.008)
    hero.flap(m, CLOTH, TRIM, 0.925, 0.600, 0.070, -0.105, 0.045)
    hero.flap(m, CLOTH, TRIM, 0.925, 0.660, 0.062, 0.150, 0.050, back=True)
    # strap across the chest
    absolute(m, "chest")
    m.blend = 0.004
    q = bez((-0.165, 1.350, -0.050), (0.0, 1.215, -0.185), (0.135, 1.050, -0.085), 12)
    for dy in (-0.012, 0, 0.012):
        tube(m, CLOTH, [off(p, dy, dy, 0) for p in q], [0.012] * 13)
    m.sphere(TRIM, 0.024, T(-0.045, 1.258, -0.138) @ RX(0.2) @ S(1, 1, 0.5))

    with hero.bigger(m, (0, 1.43, -0.02), 1.20):
        head(m)
    tp = bez((0, 0.905, 0.12), (0, 0.66, 0.42), (0, 1.02, 0.66), 12)
    for i in range(12):
        absolute(m, ("tail1", "tail2", "tail3")[i // 4])
        m.blend = 0.03
        r = lambda j: 0.030 + 0.062 * math.sin(j / 12 * math.pi) ** 0.9
        m.limb(FUR if i < 9 else SOCK, tp[i], tp[i + 1], r(i), r(i + 1))
    m.force_clay = False

    def lick(p, h, r, lean=(0, 0), stage=0, bone="tail3"):
        absolute(m, bone, stage)
        q = bez(p, (p[0] + lean[0] * 0.2, p[1] + h * 0.55, p[2] + lean[1] * 0.2), (p[0] + lean[0], p[1] + h, p[2] + lean[1]), 7)
        q = [q[0]] + q
        m.tongue(FLAME, q, [0.002] + [1.25 * r * (0.45 + 1.1 * t) * (1 - t) ** 0.75 + 0.001 for t in (i / 7 for i in range(8))])
    e = tp[-1]
    lick((e[0], e[1] - 0.03, e[2]), 0.29, 0.062, (0, 0.08))
    lick((e[0] - 0.035, e[1] - 0.03, e[2] + 0.02), 0.19, 0.038, (-0.06, 0.07))
    lick((e[0] + 0.035, e[1] - 0.03, e[2] + 0.01), 0.21, 0.038, (0.06, 0.05))
    for i in range(6):   # hair of fire from the brow down the neck
        a = i / 5
        y, z = 1.715 - 0.25 * a ** 1.5, -0.085 + 0.185 * math.sin(a * 1.75)
        lick((0, y, z), 0.165 - 0.009 * i, 0.033, (0.012 * (-1) ** i, 0.085 + 0.02 * i), 0, "head")
        if i < 5:
            for sx in (-1, 1):
                lick((sx * 0.036, y - 0.014, z + 0.020), 0.125, 0.026, (sx * 0.028, 0.080), 0, "head")
        lick((0.022 * (-1) ** i, y - 0.01, z + 0.012), 0.23, 0.034, (0.05 * (-1) ** i, 0.15), 1, "head")
    for sx in (-1, 1):
        for i in range(3):
            lick((sx * (0.235 + 0.02 * i), 1.345 - 0.025 * i, 0.0 + 0.025 * i), 0.19 - 0.03 * i, 0.034, (sx * 0.06, 0.08), 2, "arm_r" if sx > 0 else "arm_l")
    for i in range(4):
        lick((0, 1.36 - i * 0.085, 0.105 + 0.006 * i), 0.18, 0.036, (0.015 * (-1) ** i, 0.14), 2, "chest" if i < 3 else "spine")
    m.force_clay = True
    hero.clips(m, ("tail1", "tail2", "tail3"), stride=32, run=52, heavy=0.8)
    return m


def head(m):
    # the head: human brow, cheekbones and gaze on a short fox's muzzle
    absolute(m, "head")
    m.blend = 0.035
    m.sphere(FUR, 0.108, T(0, 1.565, -0.035) @ S(0.96, 1.0, 1.06))
    m.sphere(FUR, 0.080, T(0, 1.505, -0.075) @ S(0.96, 0.80, 0.95))
    m.blend = 0.018
    m.limb(FUR, (0, 1.535, -0.115), (0, 1.519, -0.200), 0.038, 0.024)
    m.limb(CREAM, (0, 1.508, -0.110), (0, 1.503, -0.190), 0.036, 0.024)
    m.blend = 0.006
    m.sphere(DARK, 0.0145, T(0, 1.529, -0.206) @ S(1.25, 0.85, 0.75))
    m.blend = 0.003
    m.sphere(DARK, 1.0, T(0, 1.4915, -0.150) @ S(0.036, 0.0040, 0.062))                     # the line of the mouth
    for sx in (-1, 1):
        spike(m, DARK, (sx * 0.012, 1.548, -0.150), (sx * 0.074, 1.585, -0.090), 0.012, bend=(sx * 0.004, -0.010, -0.014))   # dark round the eyes
        m.blend = 0.014
        m.sphere(CREAM, 0.040, T(sx * 0.052, 1.512, -0.092) @ S(0.95, 0.80, 0.90))
        spike(m, CREAM, (sx * 0.066, 1.512, -0.066), (sx * 0.142, 1.462, 0.000), 0.036)
        spike(m, FUR, (sx * 0.076, 1.540, -0.050), (sx * 0.168, 1.512, 0.030), 0.034)
        m.blend = 0.016
        pts = bez((sx * 0.058, 1.632, -0.018), (sx * 0.105, 1.730, -0.005), (sx * 0.150, 1.870, 0.045), 16)
        for i, p in enumerate(pts):
            t = i / 16
            m.sphere(SOCK if t > 0.66 else FUR, 0.047 * (1 - t) ** 0.70 * (1 + 0.55 * t) + 0.004, T(*p) @ RY(-sx * 0.35) @ RZ(-sx * 0.30) @ S(1, 1.2, 0.38))
        m.blend = 0.006
        spike(m, CREAM, (sx * 0.066, 1.652, -0.034), (sx * 0.112, 1.765, -0.006), 0.023, bend=(-sx * 0.002, 0, -0.008))
        m.blend = 0.010
        tube(m, FUR_D, bez((sx * 0.016, 1.572, -0.146), (sx * 0.045, 1.600, -0.142), (sx * 0.088, 1.604, -0.096), 6), [0.009, 0.013, 0.0145, 0.014, 0.012, 0.009, 0.004])  # brow
        e = T(sx * 0.0445, 1.560, -0.1270) @ RY(-sx * 0.38) @ RZ(sx * 0.26)
        m.blend = 0.003
        m.sphere(DARK, 0.0285, e @ T(0, 0, 0.006) @ S(1.22, 0.88, 0.70))
        m.eye(e, 0.0250, 0.0185, EYE, iris_r=0.90, pupil=(0.40, 0.52), slit=True, white=(0.95, 0.90, 0.78), depth=0.80)
    absolute(m, "jaw")
    m.blend = 0.008
    m.limb(CREAM, (0, 1.480, -0.090), (0, 1.482, -0.166), 0.034, 0.020)

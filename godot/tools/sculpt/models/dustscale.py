"""Dustscale (original design): a raider of the dunes, half man, half sand lizard. It swims under the dust and bursts out: a lean, scaly
body in bands of rust and sand, wrapped in desert cloth, with a frill that opens round a wide mouth, sails of fins down its back,
curved bone blades strapped to the forearms and a long tail."""
import math

import hero
import numpy as np
from hero import off
from k64blend import T, S, RX, RY, RZ
from quad import absolute, bez, spike, tube

SAND = (0.84, 0.60, 0.34)
SAND_D = (0.58, 0.32, 0.18)
BELLY = (0.96, 0.85, 0.62)
BAND = (0.36, 0.17, 0.15)
FIN = (0.86, 0.30, 0.16)
FIN_L = (0.98, 0.62, 0.24)
MOUTH = (0.56, 0.12, 0.18)
TOOTH = (0.92, 0.88, 0.74)
EYE = (0.55, 0.95, 0.30)
CLOTH, CLOTH_D, STRAP = (0.16, 0.33, 0.42), (0.08, 0.17, 0.26), (0.24, 0.13, 0.09)

J = dict(hip=(0.100, 0.660, 0.03), knee=(0.170, 0.390, -0.060), ankle=(0.185, 0.115, 0.050), shoulder=(0.215, 1.060, -0.01), elbow=(0.325, 0.830, 0.030), wrist=(0.365, 0.600, -0.070),
         waist=(0, 0.780, 0.02), chest=(0, 0.920, 0.01), neck=(0, 1.120, -0.02), head=(0, 1.160, -0.06), jaw=(0, 1.205, -0.090))
HEAD = ((0, 0.52, -0.60), 0.86, (0, 0.755, 0.470))    # the head is drawn round (0, 0.52, -0.60) and put on the neck


def foot(m, s, x, W):
    m.sphere(SAND_D, 1.0, T(W[0], 0.045, W[2] - 0.045) @ S(0.056, 0.038, 0.085))
    m.blend = 0.010
    for t in range(4):
        a = (t - 1.5) * 0.42 + x * 0.15
        spike(m, BAND, (W[0], 0.040, W[2] - 0.060), (W[0] + math.sin(a) * 0.165, 0.010, W[2] - 0.060 - math.cos(a) * 0.165), 0.026, n=5, bend=(0, 0.020, 0))


def build():
    m = hero.start("dustscale", J, 14000, 0.9, ((0, 0.700, 0.13), (0, 0.480, 0.38), (0, 0.300, 0.70)))
    m.PAINT, m.RAGGED = 0.004, 0.008
    m.dense = lambda p: 1 + 0.8 * (p[:, 1] > 1.15) * (p[:, 2] < 0.02)
    m.surf = {FIN: "cloth", FIN_L: "cloth", MOUTH: "wet", TOOTH: "horn", CLOTH: "cloth", CLOTH_D: "cloth", STRAP: "leather", "*": "scale"}
    hero.torso(m, SAND, BELLY, 0.180, 0.106, 0.112, pecs=0.85, seam=SAND)
    hero.arms(m, SAND, 0.058, 0.060, 0.120, fingers=4, claw=BAND, Hc=SAND_D)
    hero.legs(m, CLOTH, 0.094, 0.066, Lc=SAND, foot=foot, cuff=CLOTH_D, loose=0.010)
    hero.tint(m, SAND, BELLY, lambda p, n: np.interp(p[:, 1], (0.70, 0.82, 0.96, 1.06, 1.12), (0.040, 0.052, 0.078, 0.070, 0.050)) - np.abs(p[:, 0]) - 1.6 * np.maximum(p[:, 2] + 0.02, 0) - 9 * (p[:, 1] > 1.13))
    # bands of rust over back, arms and shins
    hero.tint(m, SAND, SAND_D, lambda p, n: 0.022 - np.abs((p[:, 1] + 0.25 * np.abs(p[:, 0]) + 0.04) % 0.090 - 0.045) - 9 * ((p[:, 1] > 1.12) | ((n[:, 2] < -0.1) & (np.abs(p[:, 0]) < 0.17)) | (p[:, 2] > 0.20)), 0.008)
    absolute(m, "chest")
    m.blend = 0.03
    m.limb(SAND, (0, 1.080, -0.01), (0, 1.230, -0.060), 0.070, 0.076)
    for i in range(8):           # sails down the back
        y = 1.090 - 0.058 * i
        h = 0.080 + 0.120 * math.sin(math.pi * (i + 1) / 9)
        absolute(m, "chest" if i < 4 else "spine")
        m.blend = 0.008
        z = hero.onto(m, [(0, y, 0)], (0, 0, -1))[0][2]
        spike(m, FIN if i % 2 else FIN_L, (0, y, z - 0.02), (0, y + 0.060, z + h), 0.034, n=5)
    # desert cloth: a wrapped shawl, a sash and a tattered skirt
    absolute(m, "chest")
    m.blend = 0.010
    for r, y, q in ((0.128, 1.095, 0.030), (0.112, 1.130, 0.026)):
        tube(m, CLOTH, [(math.sin(i * math.tau / 20) * r * 1.15, y - 0.030 * math.cos(i * math.tau / 20), -0.020 - math.cos(i * math.tau / 20) * r) for i in range(21)], [q * (1 + 0.16 * math.sin(i * 1.9)) for i in range(21)])
    for i in range(7):           # its corner hangs over the chest
        x = (i - 3) * 0.034
        p = hero.onto(m, [(x, 1.075, 0), (x * 0.85, 1.020, 0), (x * 0.6, 0.960 + abs(x) * 0.6, 0)], (0, 0, 1), 0.014)
        tube(m, CLOTH, p, [0.026, 0.024, 0.016])
    hero.belt(m, CLOTH_D, 0.735, 0.120, 0.116, 0.020, 0.024)
    hero.belt(m, STRAP, 0.760, 0.114, 0.110, 0.020, 0.010, TOOTH)
    hero.flap(m, CLOTH, CLOTH_D, 0.725, 0.480, 0.066, -0.098, 0.040, n=7)
    hero.flap(m, CLOTH, CLOTH_D, 0.725, 0.440, 0.070, 0.140, 0.040, n=7, back=True)
    for s, x, f in hero.sides(J):
        B, W = f("elbow"), f("wrist")
        absolute(m, "fore_" + s)
        m.blend = 0.004
        for t in (0.30, 0.55, 0.80):
            m.sphere(STRAP, 0.052 - 0.006 * t, T(*hero.lerp(B, W, t)) @ RZ(x * 0.14) @ S(1, 0.30, 1.04))
        q = bez(off(hero.lerp(B, W, 0.95), x * 0.050, 0, -0.010), off(hero.lerp(B, W, 0.30), x * 0.085, 0, 0.035), off(B, x * 0.050, 0.150, 0.130), 10)
        for i, p in enumerate(q):  # a blade of bone along the arm, its point behind the elbow
            t = i / 10
            m.sphere(TOOTH, 0.034 * math.sin(math.pi * min(0.97, 0.22 + 0.78 * t)) + 0.004, T(*p) @ S(0.32, 1.35, 1.0))
        absolute(m, "shin_" + s)
        spike(m, FIN, off(f("knee"), x * 0.030, -0.100, 0.030), off(f("knee"), x * 0.050, -0.060, 0.130), 0.022, n=4)
    with hero.bigger(m, *HEAD):
        head(m)
    pts = bez((0, 0.710, 0.10), (0, 0.340, 0.36), (0, 0.220, 1.02), 11)
    for i in range(11):
        absolute(m, "tail1" if i < 4 else ("tail2" if i < 7 else "tail3"))
        m.blend = 0.020
        m.limb(SAND, pts[i], pts[i + 1], 0.086 - 0.0070 * i, 0.086 - 0.0070 * (i + 1))
        m.blend = 0.008
        m.sphere(BAND if i % 2 else SAND_D, 0.0865 - 0.0068 * i, T(*pts[i]) @ RX(-0.5) @ S(1.02, 1.02, 0.25))
        if i > 1:
            spike(m, FIN if i % 2 else FIN_L, off(pts[i], 0, 0.050, 0), off(pts[i], 0, 0.155 - 0.008 * i, 0.080), 0.022, n=4)
    hero.clips(m, ("tail1", "tail2", "tail3"), stride=32, run=52, heavy=0.8)
    return m


def head(m):
    absolute(m, "head")
    for sx in (-1, 1):  # neck frill
        for i in range(6):
            a = 0.35 + i * 0.36
            m.blend = 0.012
            d = (sx * math.sin(a), math.cos(a))
            q = bez((d[0] * 0.11, 0.49 + d[1] * 0.10, -0.44), (d[0] * 0.27, 0.50 + d[1] * 0.25, -0.44), (d[0] * 0.42, 0.50 + d[1] * 0.38, -0.32), 6)
            for k, p in enumerate(q):
                m.sphere(FIN if k < 5 else FIN_L, 0.064 * math.sin(math.pi * min(0.80, 0.32 + 0.6 * k / 6)) + 0.016, T(*p) @ RZ(-sx * a) @ S(1.15, 1.1, 0.26))
    absolute(m, "head")
    m.blend = 0.05
    m.sphere(SAND, 0.165, T(0, 0.55, -0.60) @ S(1.15, 0.72, 1.1))
    m.sphere(SAND, 0.125, T(0, 0.535, -0.77) @ S(1.12, 0.62, 1.15))
    m.blend = 0.012
    m.sphere(MOUTH, 0.135, T(0, 0.49, -0.72) @ S(1.12, 0.18, 1.35))
    spike(m, FIN_L, (0, 0.60, -0.80), (0, 0.72, -0.86), 0.032, n=4)
    for sx in (-1, 1):
        m.blend = 0.025
        m.sphere(SAND_D, 0.075, T(sx * 0.115, 0.635, -0.635) @ RY(sx * 0.3) @ S(1.0, 0.62, 1.3))
        m.blend = 0.008
        m.sphere(BAND, 0.014, T(sx * 0.045, 0.575, -0.90))
        m.eye(T(sx * 0.140, 0.590, -0.690) @ RY(-sx * 0.85), 0.050, 0.046, EYE, iris_r=0.86, pupil=(0.18, 0.78), white=(0.95, 0.90, 0.55), depth=0.9, lid=0.35)
        for k in range(4):
            spike(m, TOOTH, (sx * (0.115 - 0.018 * k), 0.500, -0.68 - k * 0.062), (sx * (0.122 - 0.018 * k), 0.445, -0.69 - k * 0.062), 0.014, n=3)
    absolute(m, "jaw")
    m.blend = 0.03
    m.sphere(BELLY, 0.140, T(0, 0.445, -0.68) @ S(1.08, 0.36, 1.35))

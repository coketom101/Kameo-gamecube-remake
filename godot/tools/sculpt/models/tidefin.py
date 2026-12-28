"""Tidefin (original design): a river guardian, half swimmer, half seal. Broad shoulders and a narrow waist in sleek blue hide with a white
front, webbed hands and feet, a crest of fins for hair, blades of fin on the forearms and calves, and a paddle of a tail."""
import math

import coat
import hero
import numpy as np
from hero import mus, off
from k64blend import T, S, RX, RY, RZ
from quad import absolute, bez, spike, tube

BLUE, BLUE_D, PALE = (0.10, 0.45, 0.72), (0.05, 0.19, 0.42), (0.86, 0.94, 0.93)
FIN, FIN_D, SPOT = (0.12, 0.74, 0.74), (0.04, 0.42, 0.55), (0.46, 0.92, 0.94)
DARK, CLOTH, SHELL, NAIL = (0.03, 0.05, 0.08), (0.10, 0.17, 0.27), (0.96, 0.80, 0.56), (0.80, 0.93, 0.94)
EYE = (0.10, 0.66, 0.78)

J = dict(hip=(0.116, 0.79, 0.03), knee=(0.175, 0.45, -0.025), ankle=(0.190, 0.13, 0.04), shoulder=(0.275, 1.245, 0.0), elbow=(0.385, 0.985, 0.025), wrist=(0.425, 0.735, -0.045),
         waist=(0, 0.92, 0.02), chest=(0, 1.08, 0.01), neck=(0, 1.330, 0.0), head=(0, 1.380, -0.01), jaw=(0, 1.440, -0.070))


def blade(m, root, tips, ribs=(0.012, 0.004), dark=FIN_D, light=FIN):
    """A fin: rays from points along root to the tips, with bright skin between."""
    rows = [bez(a, off(hero.lerp(a, b, 0.5), 0, 0.012, 0), b, 5) for a, b in zip(root, tips)]
    m.blend = 0.006
    for r in rows:
        tube(m, FIN_D, r, [ribs[0] + (ribs[1] - ribs[0]) * i / 5 for i in range(6)])
    coat.web(m, dark, light, rows, dip=0.18, billow=0.02)


def flipper(m, s, x, W):
    """Long webbed toes."""
    m.limb(BLUE, W, (W[0], 0.045, W[2] - 0.03), 0.045, 0.045)
    m.sphere(BLUE, 1.0, T(W[0], 0.040, W[2] - 0.075) @ S(0.056, 0.036, 0.095))
    m.sphere(BLUE, 0.038, T(W[0], 0.036, W[2] + 0.035))
    m.blend = 0.006
    rays = []
    for i in range(4):
        t = (i - 1.5) / 1.5
        p = [(W[0] + t * 0.034, 0.040, W[2] - 0.130), (W[0] + t * 0.058, 0.040, W[2] - 0.205), (W[0] + t * 0.086, 0.014, W[2] - 0.285 + abs(t) * 0.030)]
        tube(m, BLUE, p, [0.021, 0.017, 0.010])
        spike(m, NAIL, p[2], off(p[2], t * 0.006, -0.004, -0.030), 0.010, n=3)
        rays.append(bez(*p, 5))
    coat.web(m, FIN_D, FIN, rays, dip=0.12, billow=0.0)


def build():
    m = hero.start("tidefin", J, 18000, 0.9, ((0, 0.84, 0.13), (0, 0.66, 0.34)))
    m.surf = {DARK: "eye", CLOTH: "cloth", SHELL: "horn", NAIL: "horn", BLUE: "scale", FIN: "wet", FIN_D: "wet", "*": "wet"}
    m.PAINT, m.RAGGED = 0.003, 0.004
    m.dense = lambda p: 1 + 1.6 * (p[:, 1] > 1.36)
    hero.torso(m, BLUE, BLUE, 0.232, 0.134, 0.134, pecs=1.0)
    hero.arms(m, BLUE, 0.082, 0.077, 0.126, fingers=4, claw=NAIL, Hc=BLUE, web=FIN)
    hero.legs(m, CLOTH, 0.112, 0.080, Lc=BLUE, foot=flipper, cuff=SHELL)
    hero.tint(m, BLUE, PALE, lambda p, n: np.interp(p[:, 1], (0.90, 1.00, 1.12, 1.24, 1.31, 1.40), (0.055, 0.066, 0.098, 0.118, 0.060, 0.050)) - np.abs(p[:, 0]) - 1.6 * np.maximum(p[:, 2] + 0.03, 0) - 9 * ((p[:, 1] > 1.43) | (p[:, 1] < 0.90)))
    # dark saddle over the back and shoulders, and bars down the outside of the arms and shins
    hero.tint(m, BLUE, BLUE_D, lambda p, n: 0.30 * (n[:, 2] - 0.35) + 0.5 * (p[:, 1] - 1.12) * (p[:, 1] < 1.12) - 9 * (np.abs(p[:, 0]) > 0.27) * (p[:, 1] < 1.20), 0.016)
    for y0, dy, lo, hi in ((1.205, 0.052, 1.02, 1.24), (0.350, 0.050, 0.16, 0.37)):
        hero.tint(m, BLUE, BLUE_D, lambda p, n, y0=y0, dy=dy, lo=lo, hi=hi: 0.011 - np.abs((p[:, 1] - y0 + 0.30 * np.abs(p[:, 2]) + dy / 2) % dy - dy / 2) - 9 * ((p[:, 1] < lo) | (p[:, 1] > hi)) - 0.06 * (np.sign(p[:, 0]) * n[:, 0] < 0.35), 0.005)
    absolute(m, "chest")
    m.blend = 0.035
    m.limb(BLUE, (0, 1.28, 0.0), (0, 1.43, -0.015), 0.082, 0.074)
    m.blend = 0.010
    m.limb(PALE, (0, 1.27, -0.052), (0, 1.40, -0.052), 0.046, 0.044)
    for i in range(3):       # gills
        for sx in (-1, 1):
            tube(m, FIN_D, bez((sx * 0.045, 1.372 - i * 0.022, -0.066), (sx * 0.078, 1.366 - i * 0.022, -0.040), (sx * 0.086, 1.372 - i * 0.022, 0.0), 4), [0.004, 0.006, 0.006, 0.005, 0.003])
    spots = [(a, y, z, q) for a, y, z, q in ((0.330, 1.300, 0.060, 0.022), (0.350, 1.245, 0.070, 0.018), (0.362, 1.190, 0.072, 0.014), (0.225, 1.215, 0.085, 0.022), (0.200, 1.150, 0.090, 0.018), (0.172, 1.090, 0.088, 0.014),
                                            (0.088, 1.625, -0.040, 0.013), (0.104, 1.595, -0.010, 0.010))]      # bright spots like lamps
    hero.tint(m, BLUE, SPOT, lambda p, n: np.max([q - np.sqrt((np.abs(p[:, 0]) - a) ** 2 + (p[:, 1] - y) ** 2 + (p[:, 2] - z) ** 2) for a, y, z, q in spots], 0), 0.003)
    hero.tint(m, BLUE_D, SPOT, lambda p, n: np.max([q - np.sqrt((np.abs(p[:, 0]) - a) ** 2 + (p[:, 1] - y) ** 2 + (p[:, 2] - z) ** 2) for a, y, z, q in spots], 0), 0.003)
    # a dark mask that sweeps back from the eyes
    hero.tint(m, BLUE, BLUE_D, lambda p, n: 0.022 - np.abs(p[:, 1] - 1.548 - 0.30 * (p[:, 2] + 0.150)) - 9 * ((p[:, 1] < 1.48) | (p[:, 2] > 0.06)), 0.006)
    for s, x, f in hero.sides(J):
        B, W = f("elbow"), f("wrist")
        absolute(m, "fore_" + s)
        root = [off(hero.lerp(B, W, t), x * 0.030, 0, 0.034) for t in (0.0, 0.30, 0.60, 0.88)]
        blade(m, root, [off(root[0], x * 0.075, 0.105, 0.130), off(root[1], x * 0.080, 0.050, 0.140), off(root[2], x * 0.062, 0.010, 0.105), off(root[3], x * 0.030, -0.005, 0.050)])
        m.blend = 0.004
        for t in (0.80, 0.90):
            m.sphere(CLOTH, 0.056, T(*hero.lerp(B, W, t)) @ RZ(x * 0.16) @ S(1, 0.26, 1))
        m.sphere(SHELL, 0.020, T(*off(hero.lerp(B, W, 0.85), x * 0.046, 0, -0.020)) @ S(0.7, 1.2, 1.2))
        B, W = f("knee"), f("ankle")
        absolute(m, "shin_" + s)
        root = [off(hero.lerp(B, W, t), x * 0.020, 0, 0.052 - 0.020 * t) for t in (0.18, 0.46, 0.76)]
        blade(m, root, [off(root[0], x * 0.050, 0.060, 0.110), off(root[1], x * 0.052, 0.010, 0.120), off(root[2], x * 0.030, -0.005, 0.065)])
    hero.belt(m, CLOTH, 0.872, 0.150, 0.138, 0.020, 0.030, None, 0.006)
    absolute(m, "hips")
    m.blend = 0.006          # a scallop shell for a buckle
    for i in range(5):
        a = (i - 2) * 0.42
        m.limb(SHELL, (0, 0.846, -0.146), (math.sin(a) * 0.040, 0.846 + math.cos(a) * 0.046, -0.152), 0.010, 0.013)
    hero.flap(m, CLOTH, FIN, 0.862, 0.575, 0.078, -0.120, 0.045)
    hero.flap(m, CLOTH, FIN, 0.862, 0.640, 0.066, 0.155, 0.050, back=True)

    # a shell on the left shoulder, held by a strap
    absolute(m, "arm_l")
    m.blend = 0.008
    C = T(-0.318, 1.292, 0.0) @ RZ(0.62)
    m.sphere(SHELL, 1.0, C @ S(0.118, 0.058, 0.122))
    for i in range(9):
        a = (i - 4) * 0.36
        d = (-math.cos(a), math.sin(a))
        pts = [(C @ T(0.085 + d[0] * q * 0.215 - 0.0, 0.066 * math.sin(math.pi * min(0.25 + 0.62 * q, 1)), d[1] * q * 0.135)).translation for q in (0, 0.25, 0.5, 0.75, 1.0)]
        tube(m, SHELL, [tuple(q) for q in pts], [0.010, 0.014, 0.017, 0.019, 0.017])
    absolute(m, "chest")
    m.blend = 0.004
    q = bez((-0.205, 1.325, -0.060), (0.0, 1.170, -0.220), (0.165, 0.985, -0.075), 12)
    for d in (-0.011, 0, 0.011):
        tube(m, CLOTH, [off(p, d, d, 0) for p in q], [0.012] * 13)
    with hero.bigger(m, (0, 1.385, -0.02), 1.20):
        head(m)
    tp = bez((0, 0.84, 0.12), (0, 0.66, 0.24), (0, 0.50, 0.52), 8)
    for i in range(8):
        absolute(m, "tail1" if i < 4 else "tail2")
        m.blend = 0.03
        m.limb(BLUE, tp[i], tp[i + 1], 0.070 - 0.0055 * i, 0.070 - 0.0055 * (i + 1))
    e = tp[-1]
    absolute(m, "tail2")
    root = [off(e, x * 0.016, 0.01 - abs(x) * 0.004, -0.02 - abs(x) * 0.012) for x in (-3, -2, -1, 0, 1, 2, 3)]
    tips = [off(e, x * 0.066, -0.05 + 0.012 * abs(x), (0.150, 0.215, 0.215, 0.105)[3 - abs(x)] if False else (0.105, 0.165, 0.205, 0.175)[abs(x)]) for x in (-3, -2, -1, 0, 1, 2, 3)]
    blade(m, root, tips, (0.013, 0.004))
    hero.clips(m, ("tail1", "tail2"), stride=30, run=46, heavy=0.9, swim=True)
    return m


def head(m):
    absolute(m, "head")
    m.blend = 0.040
    m.sphere(BLUE, 0.112, T(0, 1.520, -0.030) @ S(0.98, 1.02, 1.05))
    m.sphere(BLUE, 0.086, T(0, 1.450, -0.066) @ S(1.02, 0.80, 0.95))
    m.blend = 0.018
    m.sphere(BLUE, 1.0, T(0, 1.488, -0.128) @ S(0.034, 0.036, 0.040))                     # low bridge of the nose
    for sx in (-1, 1):
        m.sphere(PALE, 1.0, T(sx * 0.026, 1.455, -0.138) @ S(0.036, 0.027, 0.034))         # soft muzzle
        m.sphere(BLUE, 0.040, T(sx * 0.062, 1.478, -0.092) @ S(1, 0.8, 0.8))               # cheekbones
    m.blend = 0.005
    m.sphere(DARK, 0.0150, T(0, 1.476, -0.168) @ S(1.35, 0.75, 0.75))
    for sx in (-1, 1):
        m.blend = 0.012
        tube(m, BLUE_D, bez((sx * 0.016, 1.531, -0.139), (sx * 0.046, 1.558, -0.136), (sx * 0.094, 1.566, -0.086), 6), [0.008, 0.013, 0.015, 0.015, 0.013, 0.010, 0.005])
        e = T(sx * 0.0465, 1.520, -0.1200) @ RY(-sx * 0.40) @ RZ(sx * 0.20)
        m.blend = 0.003
        m.sphere(DARK, 0.0305, e @ T(0, 0, 0.007) @ S(1.18, 0.90, 0.68))
        m.eye(e, 0.0265, 0.0210, EYE, iris_r=0.92, pupil=(0.46, 0.50), white=(0.90, 0.95, 0.96), depth=0.80)
        # ears of fin
        root = [(sx * 0.100, 1.550 - 0.026 * i, -0.020 + 0.006 * i) for i in range(4)]
        blade(m, root, [(sx * 0.215, 1.665, 0.075), (sx * 0.240, 1.592, 0.090), (sx * 0.225, 1.515, 0.082), (sx * 0.170, 1.455, 0.055)], (0.010, 0.0035))
    # the crest, swept back like hair
    root, tips = [], []
    for i in range(6):
        a = -0.62 + i * 0.44
        root.append((0, 1.520 + math.cos(a) * 0.110, -0.030 + math.sin(a) * 0.112))
        h = (0.085, 0.150, 0.190, 0.185, 0.150, 0.095)[i]
        tips.append((0, root[-1][1] + math.cos(a * 0.62 + 0.42) * h, root[-1][2] + math.sin(a * 0.62 + 0.62) * h))
    blade(m, root, tips, (0.013, 0.004))
    absolute(m, "jaw")
    m.blend = 0.012
    m.sphere(PALE, 1.0, T(0, 1.424, -0.108) @ S(0.048, 0.026, 0.046))
    m.blend = 0.004
    absolute(m, "head")
    m.sphere(DARK, 1.0, T(0, 1.4395, -0.126) @ S(0.048, 0.0045, 0.040))

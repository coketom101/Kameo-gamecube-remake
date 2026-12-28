"""Clingtail (original design): a cliff gecko that stands like a wiry climber. Long arms, wide hands and feet with amber pads, a broad
grinning gecko's face with turret eyes, a scarf, a coil of rope, short trousers, and a tail that curls like a fern.
Stage 1 grows leafy frills over the shoulders and back, stage 2 a gold frill round the neck."""
import math

import hero
import numpy as np
from hero import off
from k64blend import T, S, RX, RY, RZ, loop, sinf, cosf
from quad import absolute, bez, tube

HIDE, HIDE_D, SPOT, BELLY = (0.30, 0.52, 0.15), (0.12, 0.27, 0.10), (0.68, 0.76, 0.20), (0.92, 0.85, 0.58)
PAD, FRILL, GOLD, MOUTH = (0.98, 0.55, 0.14), (0.50, 0.78, 0.22), (0.95, 0.66, 0.18), (0.30, 0.08, 0.09)
CLOTH, SCARF, ROPE, STEEL = (0.33, 0.20, 0.12), (0.78, 0.30, 0.10), (0.78, 0.64, 0.40), (0.80, 0.70, 0.45)
EYE, DARK = (1.0, 0.68, 0.08), (0.05, 0.06, 0.03)

J = dict(hip=(0.092, 0.68, 0.03), knee=(0.165, 0.40, -0.060), ankle=(0.185, 0.115, 0.045), shoulder=(0.190, 1.075, 0.0), elbow=(0.300, 0.840, 0.030), wrist=(0.345, 0.610, -0.050),
         waist=(0, 0.80, 0.02), chest=(0, 0.94, 0.01), neck=(0, 1.140, -0.005), head=(0, 1.180, -0.02), jaw=(0, 1.235, -0.075))


def toes(m, s, x, W):
    """A splayed foot with a round pad at the end of each toe."""
    m.limb(HIDE, W, (W[0], 0.045, W[2] - 0.035), 0.040, 0.044)
    m.sphere(HIDE, 1.0, T(W[0], 0.040, W[2] - 0.055) @ S(0.052, 0.034, 0.075))
    for a, L in ((-0.62, 0.150), (-0.20, 0.185), (0.22, 0.180), (0.66, 0.145), (math.pi - 0.25 * x, 0.105)):
        m.blend = 0.008
        c = (W[0], 0.038, W[2] - 0.060) if a < 2 else (W[0], 0.038, W[2] - 0.02)
        p = (c[0] + math.sin(a) * L, 0.026, c[2] - math.cos(a) * L)
        tube(m, HIDE, [c, off(hero.lerp(c, p, 0.55), 0, 0.012, 0), p], [0.024, 0.018, 0.017])
        m.sphere(PAD, 1.0, T(*p) @ RY(-a) @ S(0.032, 0.019, 0.036))


def build():
    m = hero.start("clingtail", J, 16000, 0.9, ((0, 0.72, 0.12), (0, 0.50, 0.34), (0, 0.52, 0.62)))
    m.surf = {DARK: "eye", CLOTH: "cloth", SCARF: "cloth", ROPE: "cloth", FRILL: "cloth", GOLD: "cloth", STEEL: "metal", PAD: "wet", MOUTH: "wet", "*": "scale"}
    m.RAGGED = 0.004
    m.dense = lambda p: 1 + 1.4 * (p[:, 1] > 1.16)
    hero.torso(m, HIDE, HIDE, 0.158, 0.098, 0.104, pecs=0.75)
    hero.arms(m, HIDE, 0.050, 0.053, 0.128, fingers=4, pad=PAD, fist=0.5)
    hero.legs(m, CLOTH, 0.084, 0.060, Lc=HIDE, foot=toes, cuff=SCARF, loose=0.012)
    hero.tint(m, HIDE, BELLY, lambda p, n: np.interp(p[:, 1], (0.74, 0.84, 0.95, 1.05, 1.12, 1.17), (0.040, 0.050, 0.070, 0.074, 0.048, 0.060)) - np.abs(p[:, 0]) - 1.6 * np.maximum(p[:, 2] + 0.02, 0) - 9 * (p[:, 1] > 1.17))
    hero.tint(m, HIDE, HIDE_D, lambda p, n: 0.16 * (n[:, 2] - 0.55) - 9 * ((p[:, 1] > 1.15) | (np.abs(p[:, 0]) > 0.20) | (p[:, 1] < 0.70)), 0.014)
    rng = np.random.default_rng(4)
    dots = [(sx * 0.0 + a, y, z, q) for sx in (1,) for a, y, z, q in [(0.05 + 0.10 * rng.random(), 0.80 + 0.045 * i, 0.095, 0.013 + 0.010 * rng.random()) for i in range(7)]]
    dots += [(0.232 + 0.02 * i, 1.080 - 0.050 * i, 0.035 - 0.03 * (i % 2), 0.018 - 0.0015 * i) for i in range(5)] + [(0.305 + 0.012 * i, 0.80 - 0.045 * i, 0.055 - 0.04 * (i % 2), 0.013) for i in range(4)] + [(0.200, 0.30 - 0.05 * i, 0.055, 0.013) for i in range(3)]
    spot = lambda p, n: np.max([q - np.sqrt((np.abs(p[:, 0]) - a) ** 2 + (p[:, 1] - y) ** 2 + (p[:, 2] - z) ** 2 * 0.6) for a, y, z, q in dots], 0)
    hero.tint(m, HIDE, SPOT, spot, 0.004)
    hero.tint(m, HIDE_D, SPOT, spot, 0.004)
    absolute(m, "chest")
    m.blend = 0.030
    m.limb(HIDE, (0, 1.10, 0.0), (0, 1.22, -0.020), 0.054, 0.056)
    # knobs down the spine
    m.blend = 0.010
    for i in range(7):
        absolute(m, "chest" if i < 4 else "spine")
        m.sphere(HIDE_D, 0.018, T(0, 1.10 - 0.055 * i, 0.112 - 0.004 * abs(i - 2)) @ S(0.75, 1.3, 1.1))
    # scarf, its ends blown over the back
    absolute(m, "chest")
    m.blend = 0.010
    for r, y, q in ((0.098, 1.145, 0.026), (0.090, 1.172, 0.022)):
        pts = [(math.sin(i * math.tau / 20) * r, y - 0.018 * math.cos(i * math.tau / 20), -0.012 - math.cos(i * math.tau / 20) * r * 0.95) for i in range(21)]
        tube(m, SCARF, pts, [q * (1 + 0.16 * math.sin(i * 1.9)) for i in range(21)])
    for x0, L, w in ((0.034, 0.36, 0.030), (-0.030, 0.27, 0.027)):
        q = bez((x0, 1.150, 0.085), (x0 * 2.4, 1.150, 0.215), (x0 * 3.6, 1.150 - L, 0.215), 10)
        for d in (-1, -0.33, 0.33, 1):
            r = [(p[0] + d * w * (0.5 + 0.09 * i), p[1] - 0.010 * abs(d) * (i > 8), p[2] + 0.010 * math.sin(i * 0.9 + d * 2)) for i, p in enumerate(q)]
            tube(m, SCARF, r[:9], [0.0135] * 9)
            tube(m, GOLD, r[8:], [0.0140, 0.0140, 0.0120])
    # a coil of rope across the chest
    m.blend = 0.003
    for k in range(3):
        d = 0.0265 * k
        q = bez((0.150 - d, 1.135 - d * 0.3, -0.030), (0.020 - d, 1.010 - d, -0.205), (-0.135 - d * 0.2, 0.835 - d, -0.060), 26)
        tube(m, ROPE, [off(p, 0, 0.0022 * math.sin(i * 2.1), 0.0022 * math.cos(i * 2.1)) for i, p in enumerate(q)], [0.0098 + 0.0022 * math.sin(i * 2.1) for i in range(27)])
    # belt with a climbing hook
    hero.belt(m, ROPE, 0.752, 0.112, 0.108, 0.020, 0.018, None, 0.004)
    hero.belt(m, CLOTH, 0.730, 0.114, 0.110, 0.022, 0.016)
    absolute(m, "hips")
    m.blend = 0.004
    tube(m, STEEL, [(0.118 + 0.0 * i, 0.722 - 0.036 * (1 - math.cos(i * 0.55)), -0.030 - 0.028 * math.sin(i * 0.55)) for i in range(10)], [0.008] * 10)
    for s, x, f in hero.sides(J):      # wraps on wrists
        absolute(m, "fore_" + s)
        B, W = f("elbow"), f("wrist")
        m.blend = 0.003
        for i in range(3):
            m.sphere(ROPE, 0.0440 - i * 0.001, T(*hero.lerp(B, W, 0.66 + i * 0.095)) @ RZ(x * (0.12 + 0.10 * (-1) ** i)) @ S(1, 0.34, 1))
    with hero.bigger(m, (0, 1.19, -0.02), 1.18):
        head(m)
    # a fern of a tail
    pts = bez((0, 0.70, 0.10), (0, 0.44, 0.22), (0, 0.42, 0.50), 5) + bez((0, 0.42, 0.50), (0, 0.42, 0.80), (0, 0.66, 0.84), 5)[1:]
    c, r0 = (0, 0.680, 0.745), 0.098
    pts += [(0, c[1] + math.sin(a) * r0 * k, c[2] + math.cos(a) * r0 * k) for a, k in ((0.55, 0.96), (1.25, 0.88), (2.0, 0.78), (2.8, 0.66), (3.7, 0.54), (4.7, 0.42))]
    n = len(pts) - 1
    rad = lambda i: 0.062 * (1 - i / n) ** 0.85 + 0.014
    for i in range(n):
        absolute(m, "tail1" if i < 3 else ("tail2" if i < 6 else "tail3"))
        m.blend = 0.012
        m.limb(HIDE, pts[i], pts[i + 1], rad(i), rad(i + 1))
    hero.tint(m, HIDE, HIDE_D, lambda p, n: 0.013 - np.abs((np.hypot(p[:, 2] - 0.05, (p[:, 1] - 0.72)) + 0.03) % 0.075 - 0.0375) - 9 * ((p[:, 2] < 0.17) | (p[:, 1] > 0.92)), 0.005)
    # stage 1: leaves over shoulders and back
    for i in range(6):
        absolute(m, "chest" if i < 4 else "spine", 1)
        m.blend = 0.01
        y = 1.115 - 0.060 * i
        for sx in (-1, 1):
            q = bez((sx * 0.02, y, 0.095), (sx * 0.09, y + 0.075, 0.170), (sx * 0.150, y + 0.030, 0.250 - 0.012 * i), 6)
            for k, p in enumerate(q):
                m.sphere(FRILL, 0.044 * math.sin(math.pi * min(0.96, 0.2 + 0.78 * k / 6)) + 0.009, T(*p) @ RZ(-sx * 0.5) @ S(0.35, 1, 1))
    for s, x, f in hero.sides(J):
        absolute(m, "arm_" + s, 1)
        A = f("shoulder")
        for i in range(3):
            q = bez(off(A, x * 0.02, 0.05 - 0.02 * i, -0.02 + 0.02 * i), off(A, x * 0.11, 0.11 - 0.05 * i, 0.0), off(A, x * 0.165, 0.04 - 0.06 * i, 0.03 + 0.02 * i), 6)
            for k, p in enumerate(q):
                m.sphere(FRILL, 0.042 * math.sin(math.pi * min(0.96, 0.2 + 0.78 * k / 6)) + 0.009, T(*p) @ RZ(-x * 0.7) @ S(1, 0.35, 1))
    for i in range(11):  # stage 2: neck frill
        a = (i - 5) * 0.40
        absolute(m, "chest", 2)
        m.blend = 0.012
        s, co = math.sin(a), math.cos(a)
        q = bez((s * 0.07, 1.175 + co * 0.03, 0.045), (s * 0.20, 1.20 + co * 0.15, 0.085), (s * 0.31, 1.215 + co * 0.25, 0.155), 8)
        for k, p in enumerate(q):
            m.sphere(GOLD if k < 6 else PAD, 0.054 * math.sin(math.pi * min(0.93, 0.3 + 0.62 * k / 8)) + 0.010, T(*p) @ RZ(-a) @ S(1, 1, 0.3))
    m.cur_stage = 0
    tail = ("tail1", "tail2", "tail3")
    hero.clips(m, tail, stride=32, run=52, heavy=0.8, swim=True)
    crawl(m, tail)
    return m


def crawl(m, tail):
    """Flat against the rock, one hand and the other foot reaching at a time."""
    f, n = 20, 12
    d = {"hips": loop(f, n, lambda a: (-84, 0, sinf(a) * 9)), "spine": loop(f, n, lambda a: (3, 0, -sinf(a) * 7)), "chest": loop(f, n, lambda a: (4, 0, -sinf(a) * 9)), "head": loop(f, n, lambda a: (38, 0, sinf(a) * 8))}
    for s, x in (("l", -1), ("r", 1)):
        w = lambda a, x=x: sinf(a + (0 if x > 0 else 0.5))           # 1: this hand reaches up
        lift = lambda a, x=x: max(0, cosf(a + (0 if x > 0 else 0.5)))
        d["arm_" + s] = loop(f, n, lambda a, w=w, l=lift, x=x: (-10 + l(a) * 16, 0, x * (102 + w(a) * 34)))
        d["fore_" + s] = loop(f, n, lambda a, w=w, l=lift: (-52 + w(a) * 18, 0, x * (18 - w(a) * 14)))
        d["hand_" + s] = loop(f, n, lambda a, w=w: (60, 0, 0))
        d["leg_" + s] = loop(f, n, lambda a, w=w, l=lift, x=x: (-62 - w(a) * -26, 0, x * 52))
        d["shin_" + s] = loop(f, n, lambda a, w=w: (84 + w(a) * -30, 0, 0))
        d["foot_" + s] = loop(f, n, lambda a: (-36, 0, 0))
    for i, t in enumerate(tail):
        d[t] = loop(f, n, lambda a, i=i: (58 if i == 0 else 8, sinf(a - i * .12) * 14, 0))
    m.action("climb", f, d, root=[(0, (0, -0.47, 0)), (f, (0, -0.47, 0))])


def head(m):
    absolute(m, "head")
    m.blend = 0.040
    m.sphere(HIDE, 1.0, T(0, 1.325, -0.030) @ S(0.112, 0.092, 0.112))
    m.sphere(HIDE, 1.0, T(0, 1.288, -0.095) @ S(0.112, 0.058, 0.090))
    m.blend = 0.014
    m.sphere(HIDE, 1.0, T(0, 1.302, -0.160) @ S(0.050, 0.030, 0.034))                      # nose
    for sx in (-1, 1):
        m.sphere(HIDE, 0.036, T(sx * 0.088, 1.285, -0.065) @ S(0.9, 0.9, 1.1))              # cheeks
        m.blend = 0.004
        m.sphere(DARK, 0.0055, T(sx * 0.017, 1.312, -0.190))
        # turret eyes under a heavy brow
        m.blend = 0.018
        e = T(sx * 0.070, 1.358, -0.098) @ RY(-sx * 0.42) @ RZ(sx * 0.16)
        m.sphere(HIDE, 0.050, e @ T(0, 0.002, 0.016) @ S(1.02, 1.0, 0.95))
        m.blend = 0.008
        tube(m, HIDE_D, bez((sx * 0.024, 1.372, -0.140), (sx * 0.066, 1.424, -0.130), (sx * 0.122, 1.392, -0.066), 7), [0.007, 0.012, 0.015, 0.015, 0.014, 0.012, 0.009, 0.005])
        m.blend = 0.003
        m.sphere(DARK, 0.0400, e @ T(0, 0, -0.004) @ S(1.05, 0.98, 0.72))
        m.eye(e @ T(0, 0, -0.012), 0.0360, 0.0335, EYE, iris_r=0.90, pupil=(0.24, 0.70), slit=True, white=(0.97, 0.90, 0.62), depth=0.84)
        m.blend = 0.010
        for i in range(3):                                                                  # small horns behind the brow
            a = 0.25 + 0.5 * i
            p = (sx * (0.050 + 0.026 * i), 1.405 - 0.022 * i, 0.005 + 0.012 * i)
            tube(m, HIDE_D, [p, off(p, sx * 0.012, 0.030, 0.030), off(p, sx * 0.020, 0.044 - 0.008 * i, 0.066)], [0.017, 0.011, 0.004])
    m.blend = 0.003                                                                         # a wide grin
    for sx in (-1, 1):
        tube(m, MOUTH, bez((0, 1.264, -0.183), (sx * 0.086, 1.250, -0.172), (sx * 0.112, 1.300, -0.074), 8), [0.0065] * 8 + [0.0040])
    absolute(m, "jaw")
    m.blend = 0.016
    m.sphere(BELLY, 1.0, T(0, 1.240, -0.090) @ S(0.098, 0.030, 0.084))
    m.sphere(BELLY, 1.0, T(0, 1.226, -0.050) @ S(0.066, 0.034, 0.055))

"""Stonehorn (original design): a mountain of a man with a horned beast's head. Hunched shoulders under slate plates, arms like pillars,
three-fingered fists, a low heavy brow, one ivory horn, tusks and a braided beard; a belt of hide and a worn cloth.
Stage 1 grows moss, stage 2 a ridge of blue crystal."""
import math

import hero
from hero import mus, off
from k64blend import T, S, RX, RY, RZ
from quad import absolute, bez, spike, tube

HIDE, HIDE_D, BELLY = (0.50, 0.41, 0.35), (0.35, 0.28, 0.25), (0.70, 0.58, 0.46)
SLATE, SLATE_L, HORN, HORN_D = (0.36, 0.40, 0.46), (0.52, 0.56, 0.60), (0.92, 0.84, 0.66), (0.62, 0.48, 0.32)
MOSS, EYE, DARK = (0.34, 0.52, 0.16), (1.0, 0.66, 0.12), (0.07, 0.05, 0.05)
HIDES = (0.21, 0.20, 0.25)
CLOTH, STRAP, BRASS, BEARD = (0.44, 0.17, 0.12), (0.26, 0.17, 0.11), (0.86, 0.62, 0.26), (0.24, 0.19, 0.18)

J = dict(hip=(0.215, 0.82, 0.08), knee=(0.300, 0.47, 0.01), ankle=(0.320, 0.15, 0.07), shoulder=(0.560, 1.500, -0.02), elbow=(0.765, 1.090, 0.02), wrist=(0.820, 0.690, -0.10),
         waist=(0, 0.98, 0.06), chest=(0, 1.22, 0.02), neck=(0, 1.600, -0.10), head=(0, 1.640, -0.22), jaw=(0, 1.600, -0.36))


def hoof(m, s, x, W):
    m.sphere(HIDE_D, 1.0, T(W[0], 0.115, W[2] - 0.07) @ S(0.155, 0.115, 0.205))
    m.blend = 0.010
    for t in (-1, 0, 1):
        m.sphere(HORN_D, 1.0, T(W[0] + t * 0.090, 0.056, W[2] - 0.245 + abs(t) * 0.040) @ S(0.056, 0.060, 0.062))


def build():
    m = hero.start("stonehorn", J, 19000, 1.7, ((0, 0.92, 0.34), (0, 0.74, 0.52)))
    m.RAGGED, m.PAINT = 0.022, 0.004
    m.surf = {SLATE: "stone", SLATE_L: "stone", HORN: "horn", HORN_D: "horn", MOSS: "fur", CLOTH: "cloth", HIDES: "cloth", STRAP: "leather", BRASS: "metal", BEARD: "hair", "*": "leather"}
    m.dense = lambda p: 1 + 1.0 * ((p[:, 2] < -0.26) & (p[:, 1] > 1.4))
    hero.torso(m, HIDE, BELLY, 0.44, 0.31, 0.29, pecs=1.05, belly=0.05, seam=HIDE)
    hero.arms(m, HIDE, 0.170, 0.175, 0.250, fingers=3, claw=None, Hc=HIDE_D)
    hero.legs(m, HIDES, 0.215, 0.160, Lc=HIDE, foot=hoof, cuff=STRAP, loose=0.010)
    absolute(m, "chest")
    m.blend = 0.08
    m.sphere(HIDE, 1.0, T(0, 1.56, 0.06) @ S(0.40, 0.20, 0.27))                             # the hump of the shoulders
    m.limb(HIDE, (0, 1.56, -0.06), (0, 1.66, -0.26), 0.215, 0.185)
    # slate down the back, overlapping
    for i in range(4):
        y, z, w = 1.735 - i * 0.185, 0.125 + (0.085, 0.170, 0.165, 0.095)[i], (0.285, 0.300, 0.240, 0.170)[i]
        absolute(m, "chest" if i < 3 else "spine")
        m.blend = 0.014
        tl = (0.95, 0.45, 0.10, -0.10)[i]
        m.sphere(SLATE if i % 2 else SLATE_L, 1.0, T(0, y, z) @ RX(tl) @ S(w * 0.62, 0.145, 0.075))
        for sx in (-1, 1):
            m.sphere(SLATE_L if i % 2 else SLATE, 1.0, T(sx * w * 0.86, y - 0.045, z - 0.035) @ RY(sx * 0.40) @ RX(tl) @ RZ(-sx * 0.30) @ S(w * 0.50, 0.125, 0.065))
        absolute(m, "chest" if i < 3 else "spine", 1)
        m.blend = 0.04
        for x, dy in ((-0.16, 0.05), (0.07, 0.07), (0.20, 0.02)):
            m.sphere(MOSS, 0.085, T(x, y + dy, z + 0.055) @ RX(tl) @ S(1.25, 1.0, 0.42))
        absolute(m, "chest" if i < 3 else "spine", 2)
        m.force_clay = False
        for dx, h, r in ((0, 0.46 - 0.05 * i, 0.080), (-0.12, 0.27, 0.052), (0.13, 0.31, 0.056)):
            m.cyl((0.45, 0.72, 1.0), r, 0.0, h, T(dx, y + 0.02, z + 0.03) @ RZ(-dx * 2.4) @ RX(0.75 + 0.25 * i), segs=5, smooth=False)
        m.force_clay = True
    m.cur_stage = 0
    for s, x, f in hero.sides(J):
        A, B, W = f("shoulder"), f("elbow"), f("wrist")
        absolute(m, "arm_" + s)
        m.blend = 0.014                                                                      # boulders on the shoulders
        m.sphere(SLATE, 1.0, T(A[0] + x * 0.075, A[1] + 0.105, A[2]) @ RZ(-x * 0.55) @ S(0.245, 0.105, 0.225))
        m.sphere(SLATE_L, 1.0, T(A[0] + x * 0.165, A[1] - 0.035, A[2]) @ RZ(-x * 1.02) @ S(0.195, 0.080, 0.200))
        spike(m, SLATE_L, off(A, x * 0.12, 0.16, 0.02), off(A, x * 0.24, 0.33, 0.06), 0.070)
        absolute(m, "fore_" + s)
        m.blend = 0.012
        for t, r in ((0.30, 0.165), (0.52, 0.158), (0.73, 0.146)):                          # stone grown over the forearm
            p = off(hero.lerp(B, W, t), x * 0.075, 0, 0.015)
            m.sphere(SLATE_L if t == 0.52 else SLATE, 1.0, T(*p) @ RZ(x * 0.16) @ RX(-0.12) @ S(r * 0.72, 0.085, r))
        m.blend = 0.006
        c = hero.lerp(B, W, 0.93)
        m.sphere(STRAP, 0.134, T(*c) @ RZ(x * 0.14) @ S(1, 0.30, 1))
        m.sphere(BRASS, 0.036, T(c[0] + x * 0.05, c[1], c[2] - 0.125) @ S(1, 1, 0.5))
        absolute(m, "shin_" + s)
        B, W = f("knee"), f("ankle")
        m.blend = 0.012
        m.sphere(SLATE, 1.0, T(B[0], B[1] + 0.005, B[2] - 0.130) @ RX(0.10) @ S(0.098, 0.105, 0.048))
        m.sphere(SLATE_L, 1.0, T(B[0], B[1] - 0.135, B[2] - 0.100) @ RX(0.05) @ S(0.084, 0.085, 0.044))
    # clothes
    hero.belt(m, STRAP, 0.905, 0.345, 0.310, 0.055, 0.060)
    absolute(m, "hips")
    m.blend = 0.006
    m.sphere(BRASS, 1.0, T(0, 0.905, -0.285) @ S(0.105, 0.105, 0.036))
    m.sphere(SLATE_L, 1.0, T(0, 0.905, -0.312) @ S(0.060, 0.060, 0.026))
    hero.flap(m, CLOTH, STRAP, 0.885, 0.420, 0.165, -0.240, 0.060)
    hero.flap(m, CLOTH, STRAP, 0.885, 0.480, 0.150, 0.340, 0.050, back=True)
    absolute(m, "chest")
    q = bez((-0.36, 1.560, -0.200), (0.02, 1.300, -0.430), (0.330, 1.060, -0.170), 14)
    for dy in (-0.022, 0, 0.022):
        tube(m, STRAP, [off(p, dy, dy, 0) for p in q], [0.022] * 15)
    m.sphere(BRASS, 1.0, T(-0.075, 1.375, -0.325) @ RX(0.25) @ S(0.050, 0.050, 0.022))

    with hero.bigger(m, (0, 1.62, -0.24), 1.14):
        head(m)
    absolute(m, "tail1")
    m.blend = 0.04
    m.limb(HIDE, (0, 0.92, 0.32), (0, 0.74, 0.52), 0.080, 0.052)
    absolute(m, "tail2")
    m.limb(HIDE, (0, 0.74, 0.52), (0, 0.50, 0.58), 0.052, 0.040)
    m.sphere(SLATE, 0.080, T(0, 0.45, 0.59) @ S(1, 1.2, 1))
    hero.clips(m, ("tail1", "tail2"), stride=24, run=38, heavy=1.2)
    return m


def head(m):
    # the head hangs low between the shoulders
    absolute(m, "head")
    m.blend = 0.055
    m.sphere(HIDE, 0.200, T(0, 1.735, -0.340) @ S(0.94, 0.95, 1.02))
    m.sphere(HIDE, 1.0, T(0, 1.640, -0.440) @ S(0.150, 0.110, 0.150))
    m.blend = 0.030
    m.limb(HIDE, (0, 1.735, -0.480), (0, 1.660, -0.575), 0.072, 0.078)                      # broad nose
    m.sphere(HIDE, 1.0, T(0, 1.605, -0.530) @ S(0.122, 0.058, 0.085))                       # upper lip
    m.blend = 0.014
    m.sphere(SLATE, 1.0, T(0, 1.895, -0.330) @ RX(0.10) @ S(0.150, 0.056, 0.165))           # skull plate
    pts = bez((0, 1.720, -0.590), (0, 1.800, -0.840), (0, 2.100, -0.800), 12)
    tube(m, HORN, pts, [0.074 * (1 - i / 12) ** 0.75 + 0.005 for i in range(13)])
    m.blend = 0.007
    m.sphere(HORN_D, 0.096, T(0, 1.722, -0.592) @ RX(-1.05) @ S(1, 0.30, 1))
    for i in (2, 4):
        d = [pts[i + 1][j] - pts[i][j] for j in range(3)]
        m.sphere(HORN_D, 0.078 - 0.007 * i, T(*pts[i]) @ RX(-math.atan2(-d[2], d[1])) @ S(1, 0.13, 1))
    for sx in (-1, 1):
        m.blend = 0.022
        tube(m, HIDE_D, bez((sx * 0.040, 1.790, -0.525), (sx * 0.105, 1.830, -0.530), (sx * 0.185, 1.800, -0.420), 6), [0.030, 0.038, 0.042, 0.042, 0.038, 0.030, 0.018])  # brow
        m.sphere(HIDE, 0.072, T(sx * 0.112, 1.680, -0.470) @ S(1.0, 0.72, 0.85))            # cheekbones
        m.blend = 0.008
        m.sphere(DARK, 0.020, T(sx * 0.044, 1.648, -0.640) @ S(1.1, 0.75, 0.6))
        m.blend = 0.020
        spike(m, HIDE, (sx * 0.165, 1.790, -0.300), (sx * 0.345, 1.850, -0.225), 0.066, bend=(0, 0.02, 0))        # ears
        m.blend = 0.008
        spike(m, BELLY, (sx * 0.195, 1.802, -0.325), (sx * 0.300, 1.838, -0.262), 0.036)
        m.sphere(BRASS, 0.026, T(sx * 0.262, 1.775, -0.262) @ S(0.45, 1.2, 1.2))
        e = T(sx * 0.090, 1.745, -0.502) @ RY(-sx * 0.36) @ RZ(sx * 0.10)
        m.blend = 0.006
        m.sphere(HIDE_D, 0.049, e @ T(0, 0, 0.014) @ S(1.12, 0.90, 0.62))
        m.eye(e, 0.042, 0.035, EYE, iris_r=0.70, pupil=(0.38, 0.42), white=(0.93, 0.88, 0.78), depth=0.80, lid=0.45)
    absolute(m, "jaw")
    m.blend = 0.030
    m.sphere(HIDE, 1.0, T(0, 1.545, -0.450) @ S(0.150, 0.068, 0.130))                       # square jaw
    m.sphere(HIDE, 1.0, T(0, 1.530, -0.545) @ S(0.088, 0.054, 0.052))
    m.blend = 0.006
    m.sphere(HIDE_D, 1.0, T(0, 1.577, -0.520) @ S(0.126, 0.009, 0.100))
    for sx in (-1, 1):
        spike(m, HORN, (sx * 0.098, 1.562, -0.540), (sx * 0.142, 1.705, -0.600), 0.030, bend=(sx * 0.022, -0.02, -0.012))
    for i, x in enumerate((-0.088, -0.045, 0, 0.045, 0.088)):                              # beard, the middle one bound with brass
        L = (0.115, 0.170, 0.250, 0.170, 0.115)[i]
        spike(m, BEARD, (x, 1.505, -0.530 + abs(x) * 0.5), (x * 1.15, 1.505 - L, -0.560 + abs(x) * 0.4), 0.036, bend=(0, 0, -0.030))
    m.sphere(BRASS, 0.034, T(0, 1.360, -0.578) @ S(1, 0.62, 1))

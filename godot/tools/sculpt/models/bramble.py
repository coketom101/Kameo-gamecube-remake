"""Thornling (original design): the glade's blight creature, a goblin of bark. A stooped, wiry body with long arms and thorn claws, thorny
vine wound round it, a leaf cloth on a rope belt, and for a head a swollen seed-bulb with a petal crown and ember eyes under a bark brow."""
import math

import hero
from coat import vane
from hero import off
from k64blend import T, S, RX, RY, RZ
from quad import absolute, spike, tube, bez

BARK = (0.33, 0.20, 0.20)
BARK_D = (0.20, 0.11, 0.14)
FLESH = (0.44, 0.52, 0.18)
VINE = (0.26, 0.40, 0.14)
THORN = (0.88, 0.76, 0.52)
PETAL = (0.62, 0.10, 0.30)
PETAL_L = (0.86, 0.28, 0.44)
MAW = (0.30, 0.04, 0.10)
EYE = (1.0, 0.62, 0.10)
GLOW = (1.0, 0.48, 0.10)
CLOTH, CLOTH_L = (0.24, 0.33, 0.12), (0.40, 0.50, 0.18)

BASE = {k: v for k, v in globals().items() if k.isupper()}

# The blight takes an element from whatever ground it grows in. Same bulb, different bark, crown and eyes.
KINDS = {
    "bramble": {},
    "cinderling": dict(BARK=(0.19, 0.13, 0.13), BARK_D=(0.10, 0.07, 0.08), FLESH=(0.62, 0.20, 0.08), VINE=(0.34, 0.17, 0.12), THORN=(0.42, 0.30, 0.26), PETAL=(0.70, 0.16, 0.04), PETAL_L=(0.98, 0.50, 0.12), CLOTH=(0.25, 0.09, 0.06), CLOTH_L=(0.50, 0.17, 0.06)),
    "rimeling": dict(BARK=(0.40, 0.55, 0.68), BARK_D=(0.22, 0.34, 0.50), FLESH=(0.50, 0.66, 0.80), VINE=(0.32, 0.50, 0.62), THORN=(0.86, 0.96, 1.0), PETAL=(0.46, 0.72, 0.92), PETAL_L=(0.82, 0.95, 1.0), EYE=(0.45, 0.95, 1.0), CLOTH=(0.66, 0.74, 0.82), CLOTH_L=(0.90, 0.94, 0.98)),
    "boulderling": dict(BARK=(0.40, 0.38, 0.35), BARK_D=(0.25, 0.24, 0.24), FLESH=(0.46, 0.36, 0.26), VINE=(0.28, 0.34, 0.14), THORN=(0.66, 0.60, 0.50), PETAL=(0.44, 0.41, 0.37), PETAL_L=(0.58, 0.54, 0.47), CLOTH=(0.31, 0.21, 0.13), CLOTH_L=(0.44, 0.32, 0.20)),
}


J = dict(hip=(0.098, 0.420, 0.03), knee=(0.165, 0.255, -0.055), ankle=(0.170, 0.085, 0.025), shoulder=(0.225, 0.735, -0.01), elbow=(0.345, 0.545, 0.030), wrist=(0.385, 0.335, -0.070),
         waist=(0, 0.500, 0.03), chest=(0, 0.600, 0.01), neck=(0, 0.790, -0.04), head=(0, 0.810, -0.07), jaw=(0, 0.845, -0.150))
HEAD = ((0, 0.70, 0), 0.62, (0, 0.265, -0.100))      # the bulb is drawn round (0, 0.70, 0) and put on the shoulders


def extras(m, kind):
    """Element dressing on the shared head."""
    if kind == "cinderling":
        m.force_clay = False
        absolute(m, "crown")
        for i in range(8):
            a = i * 2 * math.pi / 8
            r, h = (0.12, 0.34) if i % 2 else (0.17, 0.24)
            q = bez((math.sin(a) * r * 0.5, 0.97, math.cos(a) * r * 0.5), (math.sin(a) * r * 1.5, 1.10, math.cos(a) * r * 1.5), (math.sin(a) * r * 0.9, 1.02 + h, math.cos(a) * r * 0.9 + 0.05), 6)
            m.tongue(GLOW, q, [0.045, 0.062, 0.060, 0.047, 0.031, 0.015, 0.002])
        m.tongue(GLOW, bez((0, 0.98, 0), (0, 1.25, 0.02), (0.02, 1.50, 0.07), 6), [0.06, 0.085, 0.08, 0.06, 0.04, 0.018, 0.002])
        absolute(m, "head")
        for i in range(7):  # glowing cracks between the ribs
            a = i * 2 * math.pi / 9 + 1.05 + 0.35
            m.tongue(GLOW, [(math.sin(a + 0.10 * (k % 2)) * r, y, -math.cos(a + 0.10 * (k % 2)) * r) for k, (r, y) in enumerate(((0.265, 0.48), (0.312, 0.58), (0.322, 0.70), (0.300, 0.82)))], [0.004, 0.017, 0.015, 0.004])
    elif kind == "rimeling":
        absolute(m, "crown")
        m.blend = 0.004
        for i in range(9):
            a = i * 2 * math.pi / 9 + 0.2
            h, r = (0.44, 0.075) if i % 3 == 0 else (0.27, 0.055)
            m.cyl(THORN if i % 2 else PETAL_L, r, 0.004, h, T(math.sin(a) * 0.12, 0.97, math.cos(a) * 0.12) @ RY(a) @ RX(0.42), segs=5)
    elif kind == "boulderling":
        absolute(m, "head")
        m.blend = 0.006
        for i in range(12):  # slabs of rock grown over the bulb
            a = 0.75 + i * (2 * math.pi - 1.5) / 5.5 % (2 * math.pi - 1.5)
            y = 0.52 + 0.20 * (i // 6) + 0.05 * (i % 2)
            m.sphere(PETAL_L if i % 3 == 0 else PETAL, 0.155, T(math.sin(a) * 0.27, y + 0.03, -math.cos(a) * 0.27) @ RY(-a) @ RZ(0.3 * (i % 3 - 1)) @ S(1.05, 0.85, 0.42))
        absolute(m, "crown")
        for i in range(6):
            a = i * 2 * math.pi / 6
            m.sphere(PETAL if i % 2 else PETAL_L, 0.13, T(math.sin(a) * 0.15, 1.02 + 0.05 * (i % 2), math.cos(a) * 0.15) @ RY(a) @ S(0.95, 0.75, 0.8))
        m.sphere(PETAL_L, 0.14, T(0, 1.12, 0.01) @ S(1, 0.8, 1))


def root_foot(m, s, x, W):
    m.sphere(BARK, 0.048, T(W[0], 0.055, W[2]))
    m.blend = 0.014
    for a, L in ((-0.6, 0.120), (0.0, 0.145), (0.6, 0.120), (2.9, 0.085)):
        spike(m, BARK_D, (W[0], 0.050, W[2]), (W[0] + math.sin(a) * L, 0.012, W[2] - math.cos(a) * L), 0.034, n=5, bend=(0, 0.030, 0))


def dressing(m, kind):
    """What each element puts on the body."""
    for s, x, f in hero.sides(J):
        A, B, W, K = f("shoulder"), f("elbow"), f("wrist"), f("knee")
        absolute(m, "arm_" + s)
        m.blend = 0.010
        if kind == "boulderling":
            m.sphere(PETAL_L, 1.0, T(A[0] + x * 0.035, A[1] + 0.045, A[2]) @ RZ(-x * 0.55) @ S(0.098, 0.052, 0.095))
            absolute(m, "fore_" + s)
            for t in (0.35, 0.70):
                m.sphere(PETAL if t < 0.5 else PETAL_L, 1.0, T(*off(hero.lerp(B, W, t), x * 0.026, 0, 0)) @ RZ(x * 0.2) @ S(0.058, 0.044, 0.068))
            absolute(m, "hand_" + s)
            for i in range(3):
                m.sphere(PETAL_L, 0.026, T(W[0] + x * 0.030, W[1] - 0.115, W[2] - 0.008 + (i - 1) * 0.038))
        elif kind == "rimeling":
            for i, (dx, dz, h, t) in enumerate(((0.020, 0.0, 0.170, 0.45), (0.045, -0.030, 0.115, 0.90), (0.045, 0.030, 0.120, 0.90))):
                m.cyl(THORN if i == 0 else PETAL_L, 0.032, 0.004, h, T(*off(A, x * dx, 0.020, dz)) @ RZ(-x * t), segs=5)
        else:
            for i in range(2):
                spike(m, THORN, off(A, x * (0.015 + 0.030 * i), 0.030 - 0.02 * i, 0.010), off(A, x * (0.055 + 0.075 * i), 0.130 - 0.055 * i, 0.030), 0.024, n=4)
        absolute(m, "fore_" + s)
        m.blend = 0.008
        if kind != "boulderling":
            spike(m, THORN, off(B, x * 0.005, 0.0, 0.020), off(B, x * 0.030, 0.070, 0.090), 0.022, n=4)
        tube(m, VINE, [off(hero.lerp(B, W, 0.28 + 0.065 * i), math.sin(i * 1.05) * 0.040, 0, math.cos(i * 1.05) * 0.040) for i in range(10)], [0.0125] * 10)
        if kind == "cinderling":
            m.force_clay = False
            for bone, pts in (("arm_" + s, [off(A, x * 0.015, -0.030, 0), off(A, x * 0.045, -0.060, 0), off(A, x * 0.030, -0.090, 0), off(A, x * 0.070, -0.130, 0)]), ("chest", [(x * 0.050, 0.735, 0), (x * 0.085, 0.700, 0), (x * 0.055, 0.665, 0), (x * 0.095, 0.625, 0)]),
                              ("leg_" + s, [off(K, -x * 0.030, 0.110, 0), off(K, -x * 0.005, 0.080, 0), off(K, -x * 0.020, 0.050, 0)])):
                absolute(m, bone)
                m.tongue(GLOW, hero.onto(m, pts, (0, 0, 1), 0.002), [0.002] + [0.011] * (len(pts) - 2) + [0.002], sides=6)
            m.force_clay = True
    if kind == "rimeling":           # ice down the back
        for i in range(6):
            absolute(m, "chest" if i < 4 else "spine")
            x = 0.055 * (-1) ** i
            m.cyl(PETAL_L if i % 2 else THORN, 0.036, 0.004, 0.170 - 0.012 * i, T(x, 0.760 - 0.050 * i, 0.085) @ RZ(-x * 4) @ RX(1.05), segs=5)
    if kind == "boulderling":
        for i in range(5):
            absolute(m, "chest" if i < 3 else "spine")
            m.sphere(PETAL_L if i % 2 else PETAL, 1.0, T(0.060 * (-1) ** i, 0.765 - 0.058 * i, 0.098) @ RX(0.2) @ RZ(0.3 * (-1) ** i) @ S(0.088, 0.050, 0.040))


def build(kind="bramble"):
    globals().update(BASE)
    globals().update(KINDS[kind])
    m = hero.start(kind, J, 12000, 0.72)
    m.PAINT, m.RAGGED = 0.004, 0.014
    m.dense = lambda p: 1 + 0.8 * (p[:, 2] < -0.15) * (p[:, 1] > 0.80)
    m.surf = {THORN: "horn", PETAL: "cloth", PETAL_L: "cloth", MAW: "wet", FLESH: "wet", VINE: "wood", CLOTH: "cloth", CLOTH_L: "cloth", "*": "wood" if kind in ("bramble", "cinderling") else "stone"}
    if kind in ("rimeling", "boulderling"):
        m.surf.update({THORN: "eye" if kind == "rimeling" else "stone", PETAL: "horn" if kind == "rimeling" else "stone", PETAL_L: "eye" if kind == "rimeling" else "stone"})
    m.glows(EYE, GLOW) if kind == "cinderling" else m.glows(EYE)
    k = 1.18 if kind == "boulderling" else 1.0
    m.bone("crown", (0, 0.985, -0.08), "head")
    hero.torso(m, BARK, BARK_D, 0.180 * k, 0.108 * k, 0.112 * k, pecs=0.9, belly=0.0 if kind != "boulderling" else 0.030)
    absolute(m, "chest")
    m.blend = 0.05
    m.sphere(BARK, 1.0, T(0, 0.765, 0.045) @ S(0.150, 0.080, 0.100))                      # stooped shoulders
    m.limb(BARK, (0, 0.760, 0.0), (0, 0.870, -0.085), 0.075, 0.075)
    # thorny vine wound round the body
    m.blend = 0.008
    pts = []
    for i in range(29):
        t = i / 28
        a = t * 1.7 * math.tau + 1.0
        w = 0.130 + 0.075 * math.sin(math.pi * min(1, 0.15 + 0.75 * t))
        pts.append((math.sin(a) * w, 0.500 + 0.240 * t, 0.020 - math.cos(a) * w))
    pts = [hero.onto(m, [p], (-p[0], 0, 0.02 - p[2]), 0.004)[0] for p in pts]
    for i in range(28):
        absolute(m, "spine" if i < 13 else "chest")
        m.limb(VINE, pts[i], pts[i + 1], 0.0165, 0.0165)
        if i % 4 == 1:
            p = pts[i]
            spike(m, THORN, p, (p[0] * 1.30, p[1] + 0.022, 0.02 + (p[2] - 0.02) * 1.30), 0.0135, n=3)
    hero.arms(m, BARK, 0.056 * k, 0.060 * k, 0.128, fingers=3, claw=THORN if kind != "boulderling" else None, Hc=BARK_D)
    hero.legs(m, BARK, 0.076 * k, 0.056 * k, foot=root_foot)
    dressing(m, kind)
    hero.belt(m, VINE, 0.470, 0.122 * k, 0.112 * k, 0.030, 0.018, THORN)
    if kind in ("bramble", "rimeling"):      # leaves, or rags stiff with frost
        for i in range(11):
            a = (i + 0.5) * math.tau / 11
            s_, c_ = math.sin(a), math.cos(a)
            vane(m, CLOTH if i % 2 else CLOTH_L, CLOTH_L, bez((s_ * 0.115, 0.462, 0.030 - c_ * 0.106), (s_ * 0.205, 0.430, 0.030 - c_ * 0.190), (s_ * 0.200, 0.300 + 0.03 * (i % 2), 0.030 - c_ * 0.185), 5), 0.062, lambda t, s_=s_, c_=c_: (s_, 0.3, -c_), notch=False, veins=True)
    else:
        hero.flap(m, CLOTH, CLOTH_L, 0.462, 0.275, 0.066 * k, -0.095, 0.040, n=7)
        hero.flap(m, CLOTH, CLOTH_L, 0.462, 0.300, 0.062 * k, 0.135, 0.040, n=7, back=True)
    with hero.bigger(m, *HEAD):
        head(m, kind)
        extras(m, kind)
    hero.clips(m, (), stride=30, run=44, heavy=0.8)
    from k64blend import loop, sinf
    z = (0, 0, 0)
    for name, (f, keys, _) in m.actions.items():      # the crown nods after the head, the jaw works
        if name in ("idle", "walk", "run", "stun"):
            keys["crown"] = loop(f, 12, lambda a: (sinf(a * 2 + .2) * 6, 0, sinf(a) * 5))
            keys["jaw"] = loop(f, 12, lambda a: (-4 - sinf(a) * 4, 0, 0))
        else:
            keys["crown"] = [(0, z), (round(f * 0.35), (14, 0, 0)), (round(f * 0.6), (-18, 0, 0)), (f, z)]
            if name in ("attack", "roar", "eat"):
                keys["jaw"] = [(0, z), (round(f * 0.35), (-40, 0, 0)), (round(f * 0.75), (-30 if name == "roar" else 2, 0, 0)), (f, z)]
    return m


def head(m, kind):
    absolute(m, "head")
    m.blend = 0.09
    m.sphere(BARK, 0.30, T(0, 0.70, 0) @ S(1.02, 1.05, 0.98))
    m.sphere(BARK, 0.22, T(0, 0.45, 0) @ S(1, 0.7, 1))
    m.blend = 0.03
    for i in range(9):  # bark ribs
        a = i * 2 * math.pi / 9 + 0.35
        if math.cos(a) > 0.75:
            continue
        p = [(math.sin(a) * r, y, -math.cos(a) * r) for r, y in ((0.20, 0.36), (0.31, 0.56), (0.32, 0.76), (0.20, 0.97))]
        tube(m, BARK_D, p, [0.045, 0.05, 0.045, 0.03])
    m.sphere(MAW, 0.16, T(0, 0.60, -0.225) @ S(1.18, 0.42, 0.55))
    m.sphere(FLESH, 0.17, T(0, 0.665, -0.235) @ S(1.25, 0.24, 0.5))
    for sx in (-1, 1):
        m.blend = 0.03
        spike(m, BARK_D, (sx * 0.02, 0.80, -0.30), (sx * 0.27, 0.95, -0.20), 0.055, bend=(0, 0.0, -0.05))
        m.blend = 0.02
        m.sphere(BARK_D, 0.075, T(sx * 0.115, 0.775, -0.265) @ S(1.1, 0.85, 0.5))
    absolute(m, "jaw")
    m.blend = 0.03
    m.sphere(FLESH, 0.165, T(0, 0.515, -0.205) @ S(1.22, 0.42, 0.72))
    # thorny vine wound round the bulb
    absolute(m, "head")
    m.blend = 0.012
    pts = []
    for i in range(41):
        t = i / 40
        a = t * 2.6 * 2 * math.pi + 2.2
        r = 0.335 * math.sin(math.pi * (0.2 + 0.62 * t)) + 0.035
        pts.append((math.sin(a) * r, 0.36 + t * 0.62, -math.cos(a) * r))
    keep = [not (abs(p[0]) < 0.24 and p[2] < 0 and 0.50 < p[1] < 0.86) for p in pts]
    for i in range(40):
        if keep[i] and keep[i + 1]:
            m.seg(VINE, pts[i], pts[i + 1], 0.028, 0.028)
            if i % 3 == 0:
                p = pts[i]
                k = 1.42
                spike(m, THORN, p, (p[0] * k, p[1] + 0.05, p[2] * k), 0.022, n=3)
    m.force_clay = False
    for sx in (-1, 1):
        e = T(sx * 0.118, 0.772, -0.318) @ RY(-sx * 0.3) @ RZ(-sx * 0.35)
        m.sphere(EYE, 0.054, e @ S(1.15, 0.72, 0.6))
        m.sphere((0.1, 0.02, 0.02), 0.019, e @ T(-sx * 0.006, 0, -0.027) @ S(0.55, 1.3, 0.7))
        for t in range(3):  # fangs
            m.cyl(THORN, 0.017, 0.001, 0.07 - 0.012 * t, T(sx * (0.035 + t * 0.055), 0.648, -0.312 + t * 0.022) @ RX(math.pi), segs=4)
            m.cyl(THORN, 0.015, 0.001, 0.055, T(sx * (0.06 + t * 0.05), 0.535, -0.315 + t * 0.022), segs=4)
    m.force_clay = True
    absolute(m, "crown")
    m.blend = 0.012
    for i in range(7 if kind in ("bramble", "cinderling") else 0):
        a = i * 2 * math.pi / 7
        sa, ca = math.sin(a), -math.cos(a)
        q = bez((sa * 0.05, 0.98, ca * 0.05), (sa * 0.30, 1.20, ca * 0.30), (sa * 0.52, 1.02 + 0.08 * (i % 2), ca * 0.52), 6)
        vane(m, PETAL, PETAL_L, q, 0.150, lambda t: (-sa * 0.5, 1, -ca * 0.5), notch=False, veins=True, n=5)
    m.blend = 0.02
    m.sphere(THORN, 0.06, T(0, 1.02, 0))
    for i in range(5 if kind == "bramble" else 0):
        a = i * 2 * math.pi / 5
        spike(m, PETAL_L, (0, 1.02, 0), (math.sin(a) * 0.09, 1.20, math.cos(a) * 0.09), 0.018, n=4)

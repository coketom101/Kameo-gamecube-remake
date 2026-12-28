"""Pearl (original design): an otter who fishes the village pond and knows everybody's business. Yellow oilskin coat, a hat with
a float in it and a landing net."""
from folk import *

FUR, CREAM = (0.48, 0.33, 0.22), (0.94, 0.84, 0.68)
COAT, COAT_D, SHIRT, TRIM = (0.96, 0.74, 0.20), (0.76, 0.52, 0.12), (0.34, 0.52, 0.66), (0.90, 0.90, 0.86)
BOOT, WOOD, NET, FLOAT = (0.24, 0.42, 0.44), (0.60, 0.43, 0.26), (0.86, 0.82, 0.68), (0.92, 0.26, 0.20)


def build():
    m = start("pearl", 13000, {COAT: "wet", COAT_D: "wet", SHIRT: "cloth", BOOT: "wet", WOOD: "leather", NET: "cloth", TRIM: "metal", FLOAT: "wet", NOSE: "wet"}, 1.05, tail=[(0, 0.44, 0.16), (0, 0.28, 0.32), (0, 0.18, 0.52)])
    body(m, FUR, CREAM, COAT, SHIRT, TRIM, 1.0, boots=BOOT, cuff=COAT_D)
    m.blend = 0.03
    pts = bez((0, 0.46, 0.10), (0, 0.16, 0.30), (0.05, 0.14, 0.72), 9)
    for i in range(9):
        absolute(m, "tail%d" % min(3, 1 + i // 3))
        m.limb(FUR, pts[i], pts[i + 1], 0.084 - 0.0075 * i, 0.0765 - 0.0075 * i)
    absolute(m, "hips")
    m.blend = 0.020
    for i in range(14):  # coat tails, open at the front
        a = 0.55 + i * (math.tau - 1.10) / 13
        s, c = math.sin(a), -math.cos(a)
        tube(m, COAT if i % 2 else COAT_D, bez((s * 0.155, 0.64, c * 0.145), (s * 0.215, 0.48, c * 0.205), (s * 0.235, 0.28, c * 0.225), 4), [0.050, 0.054, 0.054, 0.050, 0.038])
    absolute(m, "chest")
    m.blend = 0.010
    m.sphere(SHIRT, 0.085, T(0, 0.80, -0.095) @ S(0.8, 1.5, 0.75))
    for sx in (-1, 1):
        tube(m, COAT_D, bez((sx * 0.085, 0.945, -0.10), (sx * 0.055, 0.78, -0.195), (sx * 0.075, 0.55, -0.190), 6), [0.026] * 7)
        for i in range(3):
            m.sphere(TRIM, 0.017, T(sx * 0.092, 0.83 - 0.085 * i, -0.158 - 0.012 * i) @ S(1, 1, 0.6))
        m.sphere(COAT_D, 0.080, T(sx * 0.090, 0.925, -0.02) @ S(1.0, 0.45, 1.25))
    absolute(m, "head")
    m.blend = 0.05
    m.sphere(FUR, 0.185, T(0, 1.150, 0.015) @ S(1.08, 0.92, 1.0))
    m.sphere(FUR, 0.12, T(0, 1.00, 0.01) @ S(1.05, 1.0, 1.0))
    m.sphere(CREAM, 0.095, T(0, 1.065, -0.130) @ S(1.25, 0.76, 0.95))
    m.blend = 0.025
    for sx in (-1, 1):
        m.sphere(CREAM, 0.062, T(sx * 0.052, 1.082, -0.190) @ S(1.05, 0.85, 0.85))
    m.blend = 0.006
    m.sphere(NOSE, 0.040, T(0, 1.128, -0.236) @ S(1.25, 0.72, 0.62))
    for sx in (-1, 1):
        for i in range(3):
            tube(m, WHITE, [(sx * 0.082, 1.085 - 0.014 * i, -0.215), (sx * 0.215, 1.085 - 0.045 * i, -0.215)], [0.0048, 0.0036])
    absolute(m, "jaw")
    m.blend = 0.012
    m.sphere(CREAM, 0.052, T(0, 1.020, -0.160) @ S(1.2, 0.5, 1.1))
    for s, sx in (("l", -1), ("r", 1)):
        absolute(m, "ear_" + s)
        m.blend = 0.016
        m.sphere(FUR, 0.040, T(sx * 0.180, 1.225, 0.02) @ S(0.8, 1, 0.55))
    absolute(m, "head")
    eyes(m, (0.20, 0.36, 0.42), FUR, x=0.082, y=1.172, z=-0.146, r=0.036, lid=(0.28, 0.18, 0.12))
    m.blend = 0.010  # sou'wester
    m.sphere(COAT, 0.172, T(0, 1.275, 0.03) @ S(1.06, 0.72, 1.06))
    for r in range(3):
        ring = [(math.sin(a) * (0.178 + 0.030 * r), 1.268 - 0.012 * r - 0.050 * max(0, -math.cos(a)) * r * 0.6 + 0.0, 0.03 - math.cos(a) * (0.178 + (0.030 + 0.030 * max(0, -math.cos(a))) * r)) for a in [i * math.tau / 24 for i in range(25)]]
        tube(m, COAT_D if r == 2 else COAT, ring, [0.020] * 25)
    m.sphere(FLOAT, 0.030, T(0.13, 1.335, -0.100) @ S(1, 1.2, 1))
    m.sphere(WHITE, 0.028, T(0.13, 1.312, -0.100) @ S(1, 0.7, 1))
    tube(m, WHITE, [(0.13, 1.360, -0.100), (0.145, 1.425, -0.105)], [0.006, 0.005])
    absolute(m, "hand_r")  # the landing net
    m.blend = 0.006
    X = 0.325
    tube(m, WOOD, [(X - 0.06, 0.02, -0.07), (X, 0.49, -0.07), (X + 0.10, 1.20, -0.07)], [0.018, 0.018, 0.017])
    X += 0.125
    hoop = [(X + math.sin(a) * 0.135, 1.36 - math.cos(a) * 0.150, -0.07) for a in [i * math.tau / 20 for i in range(21)]]
    tube(m, WOOD, hoop, [0.013] * 21)
    for i in range(7):
        a = (i - 3) * 0.42
        tube(m, NET, bez((X + math.sin(a) * 0.130, 1.36 - math.cos(a) * 0.145, -0.07), (X + math.sin(a) * 0.12, 1.33 - math.cos(a) * 0.10, 0.10), (X, 1.34, 0.17), 5), [0.006] * 6)
        tube(m, NET, bez((X + math.sin(a) * 0.130, 1.36 + math.cos(a) * 0.145, -0.07), (X + math.sin(a) * 0.12, 1.35 + math.cos(a) * 0.10, 0.10), (X, 1.34, 0.17), 5), [0.006] * 6)
    clips(m, tail=3, tool=True)
    return m

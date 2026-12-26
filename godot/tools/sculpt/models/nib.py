"""Nib (original design): the mouse child who is always hiding somewhere. Ears bigger than its head, a red scarf, a satchel and a
paper crown."""
from folk import *

FUR, BELLY, PINK = (0.78, 0.66, 0.52), (0.98, 0.93, 0.84), (0.98, 0.66, 0.64)
SHIRT, SHORTS, SCARF, SCARF_D = (0.36, 0.62, 0.74), (0.42, 0.36, 0.52), (0.92, 0.28, 0.22), (0.68, 0.16, 0.16)
PAPER, BAG, TRIM = (0.99, 0.88, 0.50), (0.58, 0.38, 0.22), (0.92, 0.72, 0.30)


def build():
    m = start("nib", 11000, {SHIRT: "cloth", SHORTS: "cloth", SCARF: "cloth", SCARF_D: "cloth", PAPER: "leather", BAG: "leather", TRIM: "metal", PINK: "wet", NOSE: "wet"}, 0.80, tail=[(0, 0.42, 0.16), (0, 0.32, 0.32), (0, 0.34, 0.48)])
    body(m, FUR, BELLY, SHIRT, SHORTS, TRIM, 0.92, cuff=SHIRT)
    m.blend = 0.012
    pts = bez((0, 0.42, 0.14), (0, 0.18, 0.40), (0.03, 0.50, 0.62), 11)
    for i in range(11):
        absolute(m, "tail%d" % min(3, 1 + i // 4))
        m.limb(PINK, pts[i], pts[i + 1], 0.026 - 0.0018 * i, 0.0242 - 0.0018 * i)
    absolute(m, "chest")  # scarf with two long ends
    m.blend = 0.014
    for r in range(2):
        ring = [(math.sin(a) * (0.135 - 0.015 * r), 0.905 + 0.040 * r + 0.012 * math.sin(a * 3), -0.005 - math.cos(a) * (0.128 - 0.015 * r)) for a in [i * math.tau / 18 for i in range(19)]]
        tube(m, SCARF if r else SCARF_D, ring, [0.040] * 19)
    for i, (x, L) in enumerate(((0.10, 0.34), (0.165, 0.27))):
        p = bez((x * 0.7, 0.90, 0.12), (x * 1.2, 0.84, 0.25), (x * 1.5, 0.90 - L, 0.24), 6)
        for j in range(6):
            m.limb(SCARF if (j + i) % 2 else SCARF_D, p[j], p[j + 1], 0.034, 0.034)
    m.blend = 0.006
    tube(m, BAG, bez((-0.13, 0.90, -0.06), (0.02, 0.72, -0.215), (0.19, 0.52, -0.09), 7), [0.016] * 8)
    absolute(m, "hips")
    m.box(BAG, (0.038, 0.070, 0.082), T(0.225, 0.47, 0.0))
    m.box((0.70, 0.48, 0.28), (0.046, 0.034, 0.088), T(0.228, 0.515, 0.0))
    m.sphere(TRIM, 0.016, T(0.278, 0.488, 0.0))
    absolute(m, "head")
    m.blend = 0.045
    m.sphere(FUR, 0.205, T(0, 1.160, 0.0) @ S(1.05, 0.95, 0.98))
    m.sphere(BELLY, 0.120, T(0, 1.080, -0.105) @ S(1.15, 0.72, 1.0))
    m.sphere(FUR, 0.070, T(0, 1.125, -0.200) @ S(0.95, 0.80, 1.15))
    m.blend = 0.03
    for sx in (-1, 1):
        m.sphere(BELLY, 0.056, T(sx * 0.070, 1.078, -0.180) @ S(1.05, 0.85, 0.9))
    m.blend = 0.006
    m.sphere(PINK, 0.028, T(0, 1.140, -0.280) @ S(1.15, 0.85, 0.8))
    for sx in (-1, 1):
        for i in range(3):
            tube(m, WHITE, [(sx * 0.085, 1.085 - 0.012 * i, -0.215), (sx * 0.230, 1.110 - 0.045 * i, -0.205)], [0.0045, 0.0035])
    for sx in (-1, 1):  # front teeth
        m.box(WHITE, (0.013, 0.020, 0.007), T(sx * 0.0145, 1.050, -0.246))
    absolute(m, "jaw")
    m.blend = 0.012
    m.sphere(BELLY, 0.046, T(0, 1.030, -0.170) @ S(1.1, 0.5, 1.1))
    for s, sx in (("l", -1), ("r", 1)):
        absolute(m, "ear_" + s)
        m.blend = 0.014
        X = T(sx * 0.225, 1.370, 0.045) @ RZ(-sx * 0.55) @ RY(-sx * 0.25)
        m.sphere(FUR, 0.150, X @ S(1.0, 1.08, 0.16))
        m.sphere(PINK, 0.118, X @ T(0, 0, -0.018) @ S(1.0, 1.08, 0.12))
        m.limb(FUR, (sx * 0.12, 1.28, 0.03), (sx * 0.165, 1.31, 0.04), 0.045, 0.040)
    absolute(m, "head")  # paper crown, a bit crooked
    m.blend = 0.004
    for i in range(12):
        a = i * math.tau / 12
        s, c = math.sin(a), -math.cos(a)
        X = T(0.02 + s * 0.092, 1.365 + 0.014 * s, 0.015 + c * 0.092) @ RZ(-0.12) @ RY(-a)
        m.box(PAPER, (0.027, 0.028, 0.006), X)
        if i % 2 == 0:
            p = tuple((X @ T(0, 0.02, 0)).translation)
            spike(m, PAPER, p, (p[0] + s * 0.012 + 0.008, p[1] + 0.066, p[2] + c * 0.012), 0.023, 4)
    eyes(m, (0.36, 0.22, 0.12), FUR, x=0.084, y=1.180, z=-0.166, r=0.043, lid=(0.40, 0.28, 0.20))
    clips(m, tail=3, lively=1.6)
    return m

"""Thornling (original design): the glade's blight creature. A swollen seed-bulb on root legs, wrapped in thorny vine,
with a petal crown and ember eyes set deep under a bark brow."""
import math

from k64blend import Model, T, S, RX, RY, RZ, loop, sinf, cosf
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


def build():
    m = Model("bramble")
    m.TRIS = 9000
    m.PAINT = 0.004
    m.RAGGED = 0.02
    m.SCALE = 1.0
    m.dense = lambda p: 1 + 0.5 * (p[:, 2] < -0.15) * (p[:, 1] > 0.45)
    m.SKIN = 0.035
    m.surf = {THORN: "horn", PETAL: "cloth", PETAL_L: "cloth", MAW: "wet", FLESH: "wet", "*": "stone"}
    m.force_clay = True
    m.glows(EYE)
    m.bone("hips", (0, 0.42, 0))
    m.bone("body", (0, 0.52, 0), "hips")
    m.bone("crown", (0, 0.98, 0), "body")
    m.bone("jaw", (0, 0.56, -0.12), "body")
    for s, x in (("l", -1), ("r", 1)):
        m.bone("arm_" + s, (x * 0.27, 0.72, 0), "body")
        m.bone("fore_" + s, (x * 0.50, 0.62, -0.05), "arm_" + s)
        m.bone("leg_" + s, (x * 0.15, 0.40, 0), "hips")
        m.bone("shin_" + s, (x * 0.24, 0.24, -0.03), "leg_" + s)
    absolute(m, "body")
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
    absolute(m, "body")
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
        e = T(sx * 0.115, 0.775, -0.298) @ RY(-sx * 0.3) @ RZ(-sx * 0.35)
        m.sphere(EYE, 0.044, e @ S(1.15, 0.72, 0.6))
        m.sphere((0.1, 0.02, 0.02), 0.016, e @ T(-sx * 0.006, 0, -0.022) @ S(0.55, 1.3, 0.7))
        for t in range(3):  # fangs
            m.cyl(THORN, 0.017, 0.001, 0.07 - 0.012 * t, T(sx * (0.035 + t * 0.055), 0.648, -0.312 + t * 0.022) @ RX(math.pi), segs=4)
            m.cyl(THORN, 0.015, 0.001, 0.055, T(sx * (0.06 + t * 0.05), 0.535, -0.315 + t * 0.022), segs=4)
    m.force_clay = True
    absolute(m, "crown")
    m.blend = 0.012
    for i in range(7):
        a = i * 2 * math.pi / 7
        sa, ca = math.sin(a), -math.cos(a)
        q = bez((sa * 0.05, 0.95, ca * 0.05), (sa * 0.24, 1.10, ca * 0.24), (sa * 0.36, 0.98 + 0.05 * (i % 2), ca * 0.36), 6)
        for k, p in enumerate(q):
            t = k / 6
            m.sphere(PETAL if t < 0.6 else PETAL_L, 0.085 * math.sin(math.pi * min(0.97, 0.22 + 0.76 * t)) + 0.006, T(*p) @ RY(-a) @ RX(-0.7 + 1.5 * t) @ S(1, 0.2, 0.9))
    m.blend = 0.02
    m.sphere(THORN, 0.06, T(0, 1.02, 0))
    for i in range(5):
        a = i * 2 * math.pi / 5
        spike(m, PETAL_L, (0, 1.02, 0), (math.sin(a) * 0.09, 1.20, math.cos(a) * 0.09), 0.018, n=4)
    for s, sx in (("l", -1), ("r", 1)):
        absolute(m, "arm_" + s)
        m.blend = 0.04
        m.seg(VINE, (sx * 0.24, 0.72, 0), (sx * 0.50, 0.62, -0.05), 0.058, 0.042)
        absolute(m, "fore_" + s)
        m.seg(VINE, (sx * 0.50, 0.62, -0.05), (sx * 0.56, 0.40, -0.16), 0.042, 0.055)
        m.blend = 0.015
        for d in ((-0.05, -0.17, -0.06), (0.03, -0.18, -0.02), (0.00, -0.15, -0.13)):
            spike(m, THORN, (sx * 0.56, 0.39, -0.16), (sx * (0.56 + d[0]), 0.39 + d[1], -0.16 + d[2]), 0.032, n=5, bend=(sx * 0.03, 0, -0.02))
        spike(m, THORN, (sx * 0.50, 0.64, -0.04), (sx * 0.60, 0.76, 0.0), 0.03, n=4)
        absolute(m, "leg_" + s)
        m.blend = 0.05
        m.seg(BARK, (sx * 0.12, 0.42, 0), (sx * 0.24, 0.24, -0.03), 0.10, 0.065)
        absolute(m, "shin_" + s)
        m.seg(BARK, (sx * 0.24, 0.24, -0.03), (sx * 0.23, 0.06, 0.0), 0.065, 0.075)
        m.blend = 0.02
        for a in (-0.7, 0.0, 0.7, 2.6):
            spike(m, BARK_D, (sx * 0.23, 0.06, 0.0), (sx * 0.23 + math.sin(a) * 0.17, 0.02, -math.cos(a) * 0.17), 0.045, n=5, bend=(0, 0.05, 0))
    n = 12
    m.action("idle", 48, {
        "body": loop(48, n, lambda a: (sinf(a) * 3, sinf(a) * 5, sinf(a) * 2)), "crown": loop(48, n, lambda a: (sinf(a + .2) * 7, 0, sinf(a) * 4)),
        "jaw": loop(48, n, lambda a: (-4 - sinf(a) * 4, 0, 0)), "arm_l": loop(48, n, lambda a: (0, 0, sinf(a) * 6)), "arm_r": loop(48, n, lambda a: (0, 0, -sinf(a) * 6)),
        "fore_l": loop(48, n, lambda a: (sinf(a + .2) * 8, 0, 0)), "fore_r": loop(48, n, lambda a: (sinf(a + .3) * 8, 0, 0))}, root=loop(48, n, lambda a: (0, sinf(a) * 0.015, 0)))
    for name, f, amp in (("walk", 20, 26), ("run", 13, 40)):
        m.action(name, f, {
            "leg_l": loop(f, n, lambda a: (-cosf(a) * amp, 0, 0)), "leg_r": loop(f, n, lambda a: (cosf(a) * amp, 0, 0)),
            "shin_l": loop(f, n, lambda a: (amp * 1.3 * max(0, -sinf(a)), 0, 0)), "shin_r": loop(f, n, lambda a: (amp * 1.3 * max(0, sinf(a)), 0, 0)),
            "body": loop(f, n, lambda a: (-8, cosf(a) * 10, sinf(a) * 9)), "crown": loop(f, n, lambda a: (12 + sinf(a * 2) * 8, 0, -sinf(a) * 6)),
            "arm_l": loop(f, n, lambda a: (cosf(a) * 30, 0, -8)), "arm_r": loop(f, n, lambda a: (-cosf(a) * 30, 0, 8)),
        }, root=loop(f, n, lambda a: (0, abs(sinf(a)) * 0.05, 0)))
    m.action("attack", 14, {
        "body": [(0, (0, 0, 0)), (5, (22, 0, 0)), (8, (-30, 0, 0)), (14, (0, 0, 0))], "jaw": [(0, (0, 0, 0)), (5, (-42, 0, 0)), (8, (4, 0, 0)), (14, (0, 0, 0))],
        "arm_l": [(0, (0, 0, 0)), (5, (-110, 0, -20)), (8, (-20, 25, 0)), (14, (0, 0, 0))], "arm_r": [(0, (0, 0, 0)), (5, (-110, 0, 20)), (8, (-20, -25, 0)), (14, (0, 0, 0))],
    }, root=[(0, (0, 0, 0)), (5, (0, 0.03, 0.06)), (8, (0, 0, -0.2)), (14, (0, 0, 0))])
    m.action("hurt", 10, {"body": [(0, (0, 0, 0)), (3, (28, 0, 14)), (10, (0, 0, 0))], "crown": [(0, (0, 0, 0)), (3, (-30, 0, 0)), (10, (0, 0, 0))]})
    return m

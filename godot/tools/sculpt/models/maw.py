"""The Bramblemaw (original design), boss of Whisperwood Glade: a huge blighted bulb with three long-necked heads, one for
each element it has swallowed. The bulb and every head are separate models, so each neck can strike by itself."""
import math

from k64blend import Model, T, S, RX, RY, RZ, loop, sinf, cosf
from quad import absolute, spike, tube, bez

GLOW = (1.0, 0.48, 0.10)
PAL = {
    "maw_stone": dict(skin=(0.40, 0.37, 0.33), dark=(0.24, 0.22, 0.21), belly=(0.52, 0.42, 0.30), horn=(0.70, 0.64, 0.52), eye=(1.0, 0.70, 0.15)),
    "maw_fire": dict(skin=(0.24, 0.13, 0.12), dark=(0.12, 0.07, 0.08), belly=(0.70, 0.26, 0.08), horn=(0.36, 0.26, 0.23), eye=(1.0, 0.85, 0.25)),
    "maw_frost": dict(skin=(0.36, 0.54, 0.70), dark=(0.20, 0.32, 0.50), belly=(0.70, 0.84, 0.92), horn=(0.86, 0.96, 1.0), eye=(0.45, 0.95, 1.0)),
}


def body():
    BARK, BARK_D, VINE, PETAL, PETAL_L, THORN, POD = (0.33, 0.20, 0.20), (0.18, 0.10, 0.13), (0.24, 0.36, 0.13), (0.58, 0.09, 0.28), (0.84, 0.28, 0.44), (0.88, 0.76, 0.52), (0.46, 0.50, 0.18)
    m = Model("maw_body")
    m.TRIS, m.PAINT, m.RAGGED, m.SCALE, m.SKIN = 10000, 0.012, 0.05, 1.0, 0.1
    m.surf = {THORN: "horn", PETAL: "cloth", PETAL_L: "cloth", "*": "stone"}
    m.force_clay = True
    m.bone("hips", (0, 0.2, 0))
    m.bone("body", (0, 0.6, 0), "hips")
    absolute(m, "body")
    m.blend = 0.25
    m.sphere(BARK, 1.25, T(0, 0.85, 0) @ S(1.1, 0.82, 1.1))
    m.sphere(POD, 0.85, T(0, 1.45, 0) @ S(1, 0.6, 1))
    m.blend = 0.08
    for i in range(11):
        a = i * 2 * math.pi / 11
        tube(m, BARK_D, [(math.sin(a) * r, y, math.cos(a) * r) for r, y in ((1.25, 0.25), (1.38, 0.75), (1.20, 1.25), (0.75, 1.62))], [0.13, 0.15, 0.13, 0.07])
    for i in range(8):  # roots gripping the ground
        a = i * 2 * math.pi / 8 + 0.2
        s, c = math.sin(a), math.cos(a)
        q = bez((s * 1.0, 0.55, c * 1.0), (s * 1.9, 0.75, c * 1.9), (s * 2.6 + c * 0.4, -0.08, c * 2.6 - s * 0.4), 7)
        tube(m, BARK, q, [0.30 - 0.03 * k for k in range(8)])
        for k in (3, 5):
            spike(m, THORN, q[k], (q[k][0] * 1.06, q[k][1] + 0.42, q[k][2] * 1.06), 0.07, n=4)
    m.blend = 0.03
    for ring, (n, r0, r1, y1, y2, w) in enumerate(((9, 0.75, 1.75, 1.95, 1.45, 0.36), (7, 0.55, 1.10, 2.25, 2.05, 0.28))):
        for i in range(n):
            a = i * 2 * math.pi / n + ring * 0.4
            s, c = math.sin(a), math.cos(a)
            q = bez((s * r0, 1.5, c * r0), (s * r1 * 0.85, y1, c * r1 * 0.85), (s * r1, y2, c * r1), 14)
            for k, p in enumerate(q):
                t = k / 14
                m.sphere(PETAL if t < 0.65 else PETAL_L, w * math.sin(math.pi * min(0.97, 0.22 + 0.76 * t)) + 0.05, T(*p) @ RY(a + math.pi) @ RX(-0.7 + 1.5 * t) @ S(1, 0.24, 0.8))
    m.action("idle", 60, {"body": loop(60, 12, lambda a: (sinf(a) * 1.5, 0, cosf(a) * 1.5))}, root=loop(60, 12, lambda a: (0, sinf(a) * 0.02, 0)))
    return m


def build(kind="maw_body"):
    if kind == "maw_body":
        return body()
    c = PAL[kind]
    SKIN, DARK, BELLY, HORN, EYE = c["skin"], c["dark"], c["belly"], c["horn"], c["eye"]
    IN, TONGUE = (0.34, 0.05, 0.12), (0.72, 0.22, 0.34)
    m = Model(kind)
    m.TRIS, m.PAINT, m.RAGGED, m.SCALE, m.SKIN = 9000, 0.008, 0.03, 1.0, 0.07
    m.surf = {HORN: "eye" if kind == "maw_frost" else "horn", IN: "wet", TONGUE: "wet", BELLY: "leather", "*": "stone"}
    m.force_clay = True
    m.glows(EYE, GLOW)
    # The head alone: the game bends the neck out of segments, so this model starts where the neck ends.
    m.bone("hips", (0, 0, 0))
    m.bone("head", (0, 0, 0), "hips")
    m.bone("jaw", (0, -0.10, -0.10), "head")
    absolute(m, "head")
    m.blend = 0.12
    m.sphere(SKIN, 0.46, T(0, 0.10, -0.12) @ S(1.05, 0.86, 1.05))
    m.sphere(SKIN, 0.36, T(0, 0.14, -0.58) @ S(1.05, 0.62, 1.15))
    m.sphere(SKIN, 0.30, T(0, 0.02, 0.24))
    m.blend = 0.03
    m.sphere(IN, 0.34, T(0, -0.05, -0.50) @ S(0.98, 0.34, 1.25))
    for sx in (-1, 1):
        m.blend = 0.05
        tube(m, DARK, bez((sx * 0.10, 0.36, -0.62), (sx * 0.30, 0.50, -0.42), (sx * 0.52, 0.40, -0.10), 6), [0.08, 0.10, 0.11, 0.10, 0.08, 0.05, 0.03])
        m.sphere(DARK, 0.13, T(sx * 0.30, 0.24, -0.44) @ S(0.8, 0.8, 1))
        m.sphere(DARK, 0.055, T(sx * 0.12, 0.30, -0.93))
    # petals or plates folding back like a mane
    for i in range(9):
        a = (i - 4) * 0.46
        s, k = math.sin(a), math.cos(a)
        m.blend = 0.02
        q = bez((s * 0.34, 0.12 + k * 0.30, 0.05), (s * 0.66, 0.14 + k * 0.62, 0.12), (s * 0.82, 0.10 + k * 0.72, 0.52), 13)
        for j, p in enumerate(q):
            t = j / 13
            r = (0.17 if i % 2 == 0 else 0.13) * math.sin(math.pi * min(0.96, 0.25 + 0.72 * t)) + 0.03
            m.sphere(SKIN if t < 0.35 else (DARK if t < 0.6 else BELLY), r, T(*p) @ RZ(-a) @ RX(0.7 - 0.9 * t) @ S(1, 0.36 if kind != "maw_stone" else 0.6, 1))
    m.blend = 0.01
    for i in range(7):  # upper teeth
        a = (i - 3) * 0.42
        p = (math.sin(a) * 0.335, 0.02, -0.55 - math.cos(a) * 0.36)
        spike(m, HORN, p, (p[0] * 0.98, p[1] - (0.26 if i in (1, 5) else 0.16), p[2] + 0.03), 0.052, n=4)
    m.blend = 0.02
    if kind == "maw_stone":
        for i in range(8):
            a = i * 2.4
            m.sphere(HORN if i % 3 == 0 else SKIN, 0.17, T(math.sin(a) * 0.30, 0.36 + 0.05 * (i % 2), -0.14 + math.cos(a) * 0.26) @ RY(a) @ S(1.1, 0.7, 0.9))
        spike(m, HORN, (0, 0.34, -0.80), (0, 0.78, -1.02), 0.12, bend=(0, 0, -0.06))
    elif kind == "maw_frost":
        for i in range(7):
            a = (i - 3) * 0.42
            m.cyl(HORN, 0.08, 0.004, 0.62 - 0.08 * abs(i - 3), T(math.sin(a) * 0.30, 0.18 + math.cos(a) * 0.26, -0.02) @ RZ(-a) @ RX(-0.55 + math.pi * 0), segs=5)
    m.force_clay = False
    for sx in (-1, 1):
        e = T(sx * 0.335, 0.285, -0.50) @ RY(-sx * 0.75) @ RZ(-sx * 0.35)
        m.sphere(EYE, 0.10, e @ S(1.1, 0.72, 0.6))
        m.sphere((0.05, 0.01, 0.02), 0.045, e @ T(0, 0, -0.045) @ S(0.4, 1.35, 0.6))
    if kind == "maw_fire":
        for i in range(9):
            a = (i - 4) * 0.42
            s, k = math.sin(a), math.cos(a)
            m.tongue(GLOW, bez((s * 0.32, 0.10 + k * 0.30, 0.0), (s * 0.62, 0.12 + k * 0.66, 0.05), (s * 0.72, 0.22 + k * 0.85, 0.50), 6), [0.08, 0.13, 0.13, 0.10, 0.07, 0.03, 0.004])
    m.force_clay = True
    absolute(m, "jaw")
    m.blend = 0.08
    m.sphere(SKIN, 0.32, T(0, -0.20, -0.42) @ S(1.02, 0.42, 1.35))
    m.sphere(BELLY, 0.26, T(0, -0.26, -0.40) @ S(1.0, 0.42, 1.4))
    m.blend = 0.02
    m.sphere(IN, 0.27, T(0, -0.11, -0.46) @ S(1, 0.25, 1.25))
    m.sphere(TONGUE, 0.15, T(0, -0.09, -0.50) @ S(0.95, 0.35, 1.9))
    for i in range(6):
        a = (i - 2.5) * 0.44
        p = (math.sin(a) * 0.30, -0.12, -0.50 - math.cos(a) * 0.32)
        spike(m, HORN, p, (p[0], p[1] + (0.20 if i in (1, 4) else 0.13), p[2]), 0.045, n=4)
    n = 12
    m.action("idle", 40, {"jaw": loop(40, n, lambda a: (6 + sinf(a) * 5, 0, 0)), "head": loop(40, n, lambda a: (sinf(a) * 4, sinf(a) * 6, cosf(a) * 4))})
    m.action("attack", 20, {"jaw": [(0, (6, 0, 0)), (7, (44, 0, 0)), (13, (40, 0, 0)), (16, (0, 0, 0)), (20, (6, 0, 0))], "head": [(0, (0, 0, 0)), (7, (24, 0, 0)), (14, (-10, 0, 0)), (20, (0, 0, 0))]})
    m.action("hurt", 12, {"jaw": [(0, (6, 0, 0)), (3, (38, 0, 0)), (12, (6, 0, 0))], "head": [(0, (0, 0, 0)), (3, (20, 18, 22)), (7, (8, -14, -12)), (12, (0, 0, 0))]})
    m.action("dead", 40, {"jaw": loop(40, n, lambda a: (30, 0, 0)), "head": loop(40, n, lambda a: (-12, 0, 24))})
    return m

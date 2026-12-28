"""Tansy (original design): the village gardener, a hedgehog in a straw hat with flowers in her quills."""
from folk import *

FACE, QUILL, QUILL_L = (0.93, 0.80, 0.64), (0.36, 0.25, 0.19), (0.78, 0.64, 0.46)
DRESS, DRESS_D, APRON, TRIM = (0.86, 0.42, 0.40), (0.62, 0.26, 0.28), (0.95, 0.90, 0.76), (0.44, 0.66, 0.30)
STRAW, STRAW_D, BAND = (0.92, 0.77, 0.42), (0.74, 0.57, 0.28), (0.36, 0.60, 0.72)
PETAL, YOLK, STEEL, WOOD = (1.0, 0.96, 0.92), (1.0, 0.78, 0.22), (0.72, 0.76, 0.80), (0.50, 0.34, 0.20)


def flower(m, p, r, turn=(0, 0), col=PETAL):
    X = T(*p) @ RY(turn[0]) @ RX(turn[1])
    for i in range(5):
        a = i * math.tau / 5
        m.sphere(col, r * 0.52, X @ T(math.sin(a) * r * 0.62, math.cos(a) * r * 0.62, 0) @ S(1, 1, 0.35))
    m.sphere(YOLK, r * 0.38, X @ T(0, 0, -r * 0.14) @ S(1, 1, 0.6))


def build():
    m = start("tansy", 13000, {DRESS: "cloth", DRESS_D: "cloth", APRON: "cloth", BAND: "cloth", STRAW: "leather", STRAW_D: "leather", STEEL: "metal", WOOD: "leather", QUILL: "horn", QUILL_L: "horn", NOSE: "wet"})
    body(m, FACE, FACE, DRESS, DRESS_D, TRIM, 1.10, cuff=DRESS_D)
    absolute(m, "hips")
    m.blend = 0.022
    for i in range(16):
        a = i * math.tau / 16
        s, c = math.sin(a), -math.cos(a)
        tube(m, DRESS if i % 2 else DRESS_D, bez((s * 0.16, 0.60, c * 0.15), (s * 0.25, 0.46, c * 0.24), (s * 0.27, 0.25, c * 0.26), 4), [0.055, 0.060, 0.060, 0.056, 0.042])
    apron(m, APRON, TRIM, 1.18, 0.24)
    m.blend = 0.006
    m.sphere(APRON, 0.060, T(0, 0.42, -0.292) @ S(1.25, 0.85, 0.35))
    flower(m, (0, 0.425, -0.325), 0.034)
    # quills over the back and head
    for r in range(8):
        y = 0.62 + r * 0.095
        k = 11 if r < 6 else 9
        bone = "spine" if r < 1 else ("chest" if r < 3 else "head")
        absolute(m, bone)
        for i in range(k):
            a = (i - (k - 1) / 2) * (0.27 if r < 3 else 0.33) + 0.07 * (r % 2)
            s, c = math.sin(a), math.cos(a)
            R = (0.14, 0.15, 0.13, 0.15, 0.185, 0.185, 0.155, 0.09)[r]
            m.blend = 0.010
            spike(m, QUILL if (i + r) % 2 else QUILL_L, (s * R, y, c * R), (s * (R + 0.135), y + 0.02 + 0.03 * (r > 4), c * (R + 0.150)), 0.026, 4)
    absolute(m, "head")
    m.blend = 0.045
    m.sphere(QUILL, 0.200, T(0, 1.165, 0.035) @ S(1.04, 0.98, 0.95))
    m.sphere(FACE, 0.180, T(0, 1.125, -0.050) @ S(1.02, 0.90, 0.92))
    m.sphere(FACE, 0.080, T(0, 1.090, -0.190) @ S(0.90, 0.75, 1.25))
    m.blend = 0.03
    for sx in (-1, 1):
        m.sphere((0.98, 0.70, 0.58), 0.050, T(sx * 0.115, 1.075, -0.150) @ S(1, 0.85, 0.7))
    m.blend = 0.006
    m.sphere(NOSE, 0.034, T(0, 1.118, -0.292) @ S(1.1, 0.9, 0.9))
    absolute(m, "jaw")
    m.sphere(FACE, 0.044, T(0, 1.040, -0.190) @ S(1.1, 0.5, 1.2))
    for s, sx in (("l", -1), ("r", 1)):
        absolute(m, "ear_" + s)
        m.blend = 0.018
        m.sphere(FACE, 0.052, T(sx * 0.178, 1.235, -0.035) @ RZ(-sx * 0.8) @ S(1, 1.1, 0.45))
    absolute(m, "head")  # the hat
    m.blend = 0.012
    m.sphere(STRAW, 0.165, T(0, 1.330, 0.03) @ RX(-0.14) @ S(1.0, 0.72, 1.0))
    for r in range(4):
        R = 0.175 + r * 0.042
        ring = [(math.sin(a) * R, 1.300 - 0.012 * r + 0.022 * math.sin(a * 2 + r * .2), 0.03 - math.cos(a) * R) for a in [i * math.tau / 26 for i in range(27)]]
        tube(m, STRAW_D if r % 2 else STRAW, ring, [0.025] * 27)
    band = [(math.sin(a) * 0.170, 1.335, 0.028 - math.cos(a) * 0.170) for a in [i * math.tau / 22 for i in range(23)]]
    tube(m, BAND, band, [0.020] * 23)
    m.blend = 0.004
    flower(m, (0.10, 1.365, -0.130), 0.056, (-0.6, 0.3))
    flower(m, (0.165, 1.350, -0.045), 0.042, (-1.2, 0.2), (1.0, 0.74, 0.84))
    flower(m, (0.21, 1.05, 0.20), 0.046, (-2.3, 0), (0.98, 0.80, 0.40))
    flower(m, (-0.18, 0.86, 0.26), 0.050, (2.6, 0), (1.0, 0.74, 0.84))
    eyes(m, (0.24, 0.48, 0.24), FACE, x=0.078, y=1.165, z=-0.178, r=0.037, lid=QUILL)
    absolute(m, "hand_r")  # a hand fork
    m.blend = 0.006
    tube(m, WOOD, [(0.318, 0.47, 0.03), (0.318, 0.46, -0.13)], [0.020, 0.018])
    tube(m, STEEL, [(0.318, 0.46, -0.13), (0.318, 0.455, -0.19)], [0.011, 0.011])
    for d in (-1, 0, 1):
        tube(m, STEEL, [(0.318, 0.455, -0.19), (0.318 + d * 0.030, 0.452, -0.215), (0.318 + d * 0.030, 0.440, -0.300)], [0.010, 0.010, 0.004])
    clips(m)
    return m

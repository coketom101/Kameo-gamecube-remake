"""Tidefin (original design), re-sculpted: a sleek river-seal with a sail fin, broad flippers and a leaf-shaped tail fluke."""
import math

import moves
from k64blend import Model, T, S, RX, RY, RZ, loop, sinf, cosf
from quad import absolute, tube, bez

BLUE = (0.10, 0.42, 0.68)
BLUE_D = (0.06, 0.24, 0.48)
PALE = (0.86, 0.94, 0.92)
FIN = (0.12, 0.72, 0.72)
SPOT = (0.38, 0.80, 0.86)
DARK = (0.03, 0.05, 0.08)


def fan(m, col, root, d, side, length, width, n=5, thick=0.02):
    """A webbed flipper: overlapping flat ribs from root along d, spreading along side."""
    for k in range(n):
        t = (k / (n - 1) - 0.5) * 2
        L = length * (1 - 0.32 * t * t)
        tip = tuple(root[i] + d[i] * L + side[i] * width * t for i in range(3))
        base = tuple(root[i] + side[i] * width * 0.22 * t for i in range(3))
        tube(m, col, [base, tuple((base[i] + tip[i]) / 2 for i in range(3)), tip], [thick * 1.5, thick * 1.5, thick * 0.6])
    webs = n * 3
    for k in range(webs):  # skin between the ribs, thinner and a little shorter
        t = (k / (webs - 1) - 0.5) * 2
        L = length * (1 - 0.32 * t * t) * (0.90 + 0.05 * math.cos(k * math.tau / 3))
        tip = tuple(root[i] + d[i] * L + side[i] * width * t for i in range(3))
        base = tuple(root[i] + side[i] * width * 0.22 * t for i in range(3))
        m.limb(col, base, tip, thick * 0.9, thick * 0.55)


def build():
    m = Model("tidefin")
    m.TRIS = 10000
    m.PAINT = 0.008
    m.RAGGED = 0.03
    m.SCALE = 0.9
    m.dense = lambda p: 1 + 0.8 * (p[:, 2] < -0.40) * (p[:, 1] > 0.6)
    m.SKIN = 0.05
    m.surf = {DARK: "eye", "*": "wet"}
    m.force_clay = True
    m.bone("hips", (0, 0.40, 0.10))
    m.bone("chest", (0, 0.44, -0.10), "hips")
    m.bone("head", (0, 0.70, -0.42), "chest")
    m.bone("tail1", (0, 0.32, 0.45), "hips")
    m.bone("tail2", (0, 0.24, 0.80), "tail1")
    for s, x in (("l", -1), ("r", 1)):
        m.bone("fin_" + s, (x * 0.24, 0.32, -0.22), "chest")
    absolute(m, "chest")
    m.blend = 0.12
    m.sphere(BLUE, 0.29, T(0, 0.42, -0.16) @ S(0.95, 0.95, 1.05))
    m.sphere(BLUE, 0.20, T(0, 0.60, -0.36) @ S(0.95, 1.1, 0.95))
    m.blend = 0.05
    m.sphere(PALE, 0.23, T(0, 0.34, -0.24) @ S(0.9, 0.9, 1.05))
    m.sphere(PALE, 0.14, T(0, 0.55, -0.45) @ S(0.9, 1.1, 0.8))
    absolute(m, "hips")
    m.blend = 0.12
    m.sphere(BLUE, 0.255, T(0, 0.36, 0.20) @ S(0.95, 0.88, 1.35))
    m.sphere(PALE, 0.19, T(0, 0.26, 0.10) @ S(0.95, 0.72, 1.6))
    absolute(m, "tail1")
    m.seg(BLUE, (0, 0.34, 0.45), (0, 0.24, 0.80), 0.17, 0.075)
    absolute(m, "tail2")
    m.blend = 0.05
    m.sphere(BLUE_D, 0.08, T(0, 0.24, 0.82))
    m.blend = 0.03
    for sx in (-1, 1):
        fan(m, FIN, (sx * 0.02, 0.24, 0.84), (sx * 0.62, 0.05, 0.78), (sx * 0.70, 0, -0.55), 0.36, 0.13, 5, 0.018)
    absolute(m, "chest")
    m.blend = 0.02
    for i in range(6):  # sail fin
        z = -0.16 + i * 0.085
        h = 0.27 * math.sin(math.pi * (i + 1.2) / 7.4) + 0.05
        tube(m, FIN, [(0, 0.60 - i * 0.012, z), (0, 0.66 + h * 0.5, z + 0.07), (0, 0.62 + h, z + 0.18)], [0.030, 0.022, 0.008])
        for j in range(1, 5):  # webbing to the next ray
            t, h2 = j / 5, 0.27 * math.sin(math.pi * (i + 2.2) / 7.4) + 0.05
            if i < 5:
                hh = (h + (h2 - h) * t) * (0.88 + 0.12 * abs(2 * t - 1))
                zz, y0 = z + 0.085 * t, 0.60 - (i + t) * 0.012
                tube(m, FIN, [(0, y0, zz), (0, y0 + 0.06 + hh * 0.5, zz + 0.07), (0, y0 + 0.02 + hh, zz + 0.17)], [0.016, 0.012, 0.007])
    for i, (x, y, z) in enumerate(((0.17, 0.60, -0.02), (0.20, 0.53, 0.14), (0.15, 0.55, 0.28), (0.19, 0.47, 0.36), (0.19, 0.60, -0.16))):
        for sx in (-1, 1):
            m.sphere(SPOT, 0.045 - i * 0.004, T(sx * x, y, z) @ S(1, 0.9, 1.1))
    absolute(m, "head")
    m.blend = 0.06
    m.sphere(BLUE, 0.20, T(0, 0.80, -0.50) @ S(1.02, 0.95, 1.0))
    m.blend = 0.03
    m.sphere(PALE, 0.105, T(0, 0.735, -0.655) @ S(1.15, 0.78, 0.85))
    m.sphere(DARK, 0.032, T(0, 0.785, -0.735) @ S(1.25, 0.8, 0.7))
    m.blend = 0.015
    m.sphere(BLUE_D, 0.05, T(0, 0.715, -0.742) @ S(0.08, 0.6, 0.3))
    for sx in (-1, 1):
        m.blend = 0.03
        tube(m, FIN, [(sx * 0.15, 0.90, -0.46), (sx * 0.25, 0.99, -0.40), (sx * 0.33, 1.02, -0.30)], [0.045, 0.036, 0.01])
        tube(m, FIN, [(sx * 0.17, 0.85, -0.45), (sx * 0.27, 0.90, -0.38), (sx * 0.34, 0.90, -0.27)], [0.04, 0.034, 0.01])
        m.blend = 0.012
        m.sphere(BLUE_D, 0.05, T(sx * 0.088, 0.915, -0.655) @ RZ(sx * 0.25) @ S(0.9, 0.22, 0.4))
        m.force_clay = False
        e = T(sx * 0.108, 0.835, -0.655) @ RY(-sx * 0.6)
        m.eye(e, 0.052, 0.060, (0.10, 0.52, 0.72), iris_r=0.88, pupil=(0.60, 0.62), white=(0.85, 0.93, 0.95), depth=0.72)
        for i in range(3):
            m.seg(PALE, (sx * 0.075, 0.745 - i * 0.02, -0.715), (sx * 0.27, 0.765 - i * 0.045, -0.70), 0.0035, 0.001, segs=2)
        m.force_clay = True
    for s, sx in (("l", -1), ("r", 1)):
        absolute(m, "fin_" + s)
        m.blend = 0.04
        m.sphere(BLUE, 0.10, T(sx * 0.25, 0.31, -0.22))
        m.blend = 0.03
        fan(m, FIN, (sx * 0.27, 0.27, -0.22), (sx * 0.72, -0.52, 0.30), (0.1 * sx, 0.12, -0.9), 0.36, 0.13, 5, 0.02)
    n = 12
    m.action("idle", 60, {"chest": loop(60, n, lambda a: (sinf(a) * 2, 0, 0)), "head": loop(60, n, lambda a: (sinf(a + .2) * 5, sinf(a) * 12, sinf(a) * 5)),
                          "tail1": loop(60, n, lambda a: (sinf(a) * 5, 0, 0)), "tail2": loop(60, n, lambda a: (8 + sinf(a + .2) * 10, 0, 0)),
                          "fin_l": loop(60, n, lambda a: (0, sinf(a) * 5, 0)), "fin_r": loop(60, n, lambda a: (0, -sinf(a) * 5, 0))})
    for name, f, amp in (("walk", 18, 1.0), ("run", 13, 1.4)):
        m.action(name, f, {"hips": loop(f, n, lambda a: (sinf(a) * 9 * amp, 0, 0)), "chest": loop(f, n, lambda a: (-sinf(a) * 9 * amp, 0, 0)), "head": loop(f, n, lambda a: (-sinf(a + .1) * 7, 0, 0)),
                           "tail1": loop(f, n, lambda a: (sinf(a - .2) * 16 * amp, 0, 0)), "tail2": loop(f, n, lambda a: (sinf(a - .35) * 20 * amp, 0, 0)),
                           "fin_l": loop(f, n, lambda a: (-cosf(a) * 32 * amp, 0, 0)), "fin_r": loop(f, n, lambda a: (-cosf(a) * 32 * amp, 0, 0))}, root=loop(f, n, lambda a: (0, abs(sinf(a)) * 0.08 * amp, 0)))
    m.action("swim", 24, {"hips": loop(24, n, lambda a: (sinf(a) * 6, 0, 0)), "chest": loop(24, n, lambda a: (-22 - sinf(a) * 6, 0, 0)), "head": loop(24, n, lambda a: (-14, 0, 0)),
                          "tail1": loop(24, n, lambda a: (sinf(a - .2) * 22, 0, 0)), "tail2": loop(24, n, lambda a: (sinf(a - .35) * 30, 0, 0)),
                          "fin_l": loop(24, n, lambda a: (30, 0, -25 + sinf(a) * 14)), "fin_r": loop(24, n, lambda a: (30, 0, 25 - sinf(a) * 14))})
    for name, v in (("jump", 14), ("fall", -10)):
        m.action(name, 10, {"chest": [(0, (v, 0, 0)), (10, (v, 0, 0))], "tail1": [(0, (-v, 0, 0)), (10, (-v, 0, 0))], "fin_l": [(0, (0, 0, -40)), (10, (0, 0, -40))], "fin_r": [(0, (0, 0, 40)), (10, (0, 0, 40))]})
    m.action("attack", 12, {"chest": [(0, (0, 0, 0)), (4, (14, 0, 0)), (7, (-12, 0, 0)), (12, (0, 0, 0))], "head": [(0, (0, 0, 0)), (4, (20, 0, 0)), (7, (-16, 0, 0)), (12, (0, 0, 0))]})
    m.action("special", 16, {"hips": [(0, (0, 0, 0)), (5, (22, 0, 0)), (11, (-45, 0, 0)), (16, (0, 0, 0))]}, root=[(0, (0, 0, 0)), (6, (0, .25, 0)), (16, (0, 0, 0))])
    m.action("hurt", 10, {"chest": [(0, (0, 0, 0)), (3, (16, 0, 12)), (10, (0, 0, 0))]})
    m.action("dodge", 12, {"hips": [(0, (0, 0, 0)), (6, (0, 0, 180)), (12, (0, 0, 360))]})
    moves.simple(m)
    return m

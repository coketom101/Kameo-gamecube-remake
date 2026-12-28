"""Tidefin (original design), in the bold cartoon look: a barrel-chested river-seal with a blade of a sail, paddle arms far too
big for it, a wide grin and a dark saddle down its back."""
import math

import numpy as np

import moves
import toon
from k64blend import Model, T, S, RX, RY, RZ, loop, sinf, cosf
from quad import absolute, spike, tube, bez

BLUE = (0.05, 0.42, 0.86)
BLUE_D = (0.07, 0.10, 0.26)
PALE = (0.93, 0.98, 0.94)
FIN = (0.10, 0.86, 0.78)
FIN_D = (0.04, 0.55, 0.62)
SPOT = (0.55, 0.98, 0.92)
DARK = (0.06, 0.06, 0.12)
EYE = (0.35, 1.0, 0.80)


def fan(m, root, d, side, length, width, thick=0.03):
    """A paddle: three thick blades from root along d, spread along side, with darker skin between them."""
    for t in (-1, 0, 1):
        L = length * (1 - 0.22 * abs(t))
        base = tuple(root[i] + side[i] * width * 0.30 * t for i in range(3))
        tip = tuple(root[i] + d[i] * L + side[i] * width * t for i in range(3))
        mid = tuple(root[i] + d[i] * L * 0.55 + side[i] * width * 0.78 * t for i in range(3))
        m.blend = 0.012
        tube(m, FIN, [base, mid, tip], [thick * 1.5, thick * 1.35, 0.006])
    for t in (-0.75, -0.5, -0.25, 0.25, 0.5, 0.75):
        L = length * (0.70 - 0.12 * abs(t))
        base = tuple(root[i] + side[i] * width * 0.30 * t for i in range(3))
        tip = tuple(root[i] + d[i] * L + side[i] * width * t * 0.95 for i in range(3))
        m.limb(FIN_D, base, tip, thick * 0.75, thick * 0.55)


def build():
    m = Model("tidefin")
    m.TRIS = 11000
    m.SCALE = 0.9
    toon.style(m, 0.005, 0.0045)
    m.dense = lambda p: 1 + 0.8 * (p[:, 2] < -0.40) * (p[:, 1] > 0.6)
    m.SKIN = 0.05
    m.force_clay = True
    m.bone("hips", (0, 0.40, 0.10))
    m.bone("chest", (0, 0.44, -0.10), "hips")
    m.bone("head", (0, 0.70, -0.42), "chest")
    m.bone("tail1", (0, 0.32, 0.45), "hips")
    m.bone("tail2", (0, 0.24, 0.80), "tail1")
    for s, x in (("l", -1), ("r", 1)):
        m.bone("fin_" + s, (x * 0.28, 0.38, -0.22), "chest")
    absolute(m, "chest")
    m.blend = 0.10
    m.sphere(BLUE, 0.35, T(0, 0.46, -0.16) @ S(1.0, 0.94, 0.96))
    m.sphere(BLUE, 0.25, T(0, 0.66, -0.30) @ S(1.15, 0.9, 0.95))
    absolute(m, "hips")
    m.sphere(BLUE, 0.215, T(0, 0.34, 0.22) @ S(0.95, 0.88, 1.45))
    absolute(m, "tail1")
    m.blend = 0.06
    m.seg(BLUE, (0, 0.32, 0.42), (0, 0.24, 0.80), 0.145, 0.065)
    absolute(m, "tail2")
    m.sphere(BLUE_D, 0.075, T(0, 0.24, 0.82))
    for sx in (-1, 1):
        fan(m, (sx * 0.02, 0.24, 0.84), (sx * 0.62, 0.05, 0.78), (sx * 0.70, 0, -0.55), 0.46, 0.15, 0.028)
    absolute(m, "chest")
    for i in range(4):  # the sail: four blades leaning back, dark skin between
        z = -0.20 + i * 0.13
        h = (0.40, 0.46, 0.36, 0.22)[i]
        y0 = 0.72 - i * 0.055
        m.blend = 0.010
        tube(m, FIN, [(0, y0, z), (0, y0 + h * 0.55, z + 0.10), (0, y0 + h, z + 0.30)], [0.050, 0.036, 0.006])
        if i < 3:
            for j in range(1, 6):
                t = j / 6
                hh = (h + ((0.40, 0.46, 0.36, 0.22)[i + 1] - h) * t) * 0.62
                tube(m, FIN_D, [(0, y0 - 0.055 * t, z + 0.13 * t), (0, y0 - 0.055 * t + hh * 0.6, z + 0.13 * t + 0.08), (0, y0 - 0.055 * t + hh, z + 0.13 * t + 0.18)], [0.026, 0.022, 0.014])
    absolute(m, "head")
    m.blend = 0.05
    m.sphere(BLUE, 0.235, T(0, 0.86, -0.50) @ S(1.08, 0.82, 0.98))
    m.sphere(BLUE, 0.150, T(0, 0.83, -0.68) @ S(1.25, 0.62, 0.90))
    m.blend = 0.012
    m.sphere(PALE, 0.170, T(0, 0.735, -0.64) @ S(1.22, 0.48, 0.96))        # big lower jaw
    m.sphere(DARK, 0.172, T(0, 0.785, -0.652) @ S(1.18, 0.11, 0.96))        # the grin
    m.sphere(DARK, 0.040, T(0, 0.895, -0.810) @ S(1.35, 0.75, 0.7))
    for sx in (-1, 1):
        m.blend = 0.006
        spike(m, PALE, (sx * 0.075, 0.755, -0.800), (sx * 0.088, 0.850, -0.830), 0.026, n=4)   # two lower teeth
        spike(m, FIN, (sx * 0.17, 0.96, -0.46), (sx * 0.46, 1.16, -0.20), 0.062, bend=(sx * 0.03, 0.03, -0.02))   # ear blades
        spike(m, FIN, (sx * 0.19, 0.88, -0.44), (sx * 0.44, 0.94, -0.18), 0.052, bend=(sx * 0.03, 0.01, -0.02))
        m.blend = 0.010
        e = T(sx * 0.128, 0.938, -0.660) @ RY(-sx * 0.62) @ RZ(sx * 0.30)
        m.sphere(BLUE_D, 0.108, e @ T(0, 0.004, 0.045) @ S(1.10, 0.76, 0.60))
        m.eye(e, 0.084, 0.056, EYE, pupil=(0.30, 0.48), depth=0.62)
    for s, sx in (("l", -1), ("r", 1)):
        absolute(m, "fin_" + s)
        m.blend = 0.05
        m.sphere(BLUE, 0.155, T(sx * 0.32, 0.42, -0.22))
        m.limb(BLUE, (sx * 0.34, 0.38, -0.22), (sx * 0.50, 0.16, -0.24), 0.11, 0.085)
        m.blend = 0.010
        m.limb(BLUE_D, (sx * 0.475, 0.195, -0.238), (sx * 0.505, 0.145, -0.24), 0.098, 0.100)     # cuff
        fan(m, (sx * 0.50, 0.12, -0.24), (sx * 0.62, -0.16, -0.62), (0.75 * sx, 0.0, 0.62), 0.40, 0.17, 0.034)
    # markings: white front, a dark saddle that runs to a point on the brow, bright dashes on the flank
    toon.mark(m, PALE, lambda p: 0.19 - np.abs(p[:, 0]) - 0.30 * np.maximum(p[:, 2] + 0.1, 0), lambda p: (p[:, 1] < 0.72) & (p[:, 2] < 0.45) & ((p[:, 2] < -0.25) | (p[:, 1] < 0.34)), only=[BLUE], line=0.007)
    toon.mark(m, BLUE_D, lambda p: 0.15 - np.abs(p[:, 0]) - 0.16 * np.maximum(-0.30 - p[:, 2], 0) * 2.2, lambda p: (p[:, 1] > 0.42 - 0.35 * np.maximum(p[:, 2] - 0.1, 0)) & ((p[:, 1] > 0.94) | (p[:, 2] > -0.30)), only=[BLUE])
    for k, z0 in enumerate((0.02, 0.14, 0.26)):
        toon.mark(m, SPOT, lambda p, z0=z0, k=k: np.minimum(0.020 - np.abs(p[:, 2] - z0 - 0.5 * (p[:, 1] - 0.45)), 0.060 - 0.008 * k - np.abs(p[:, 1] - 0.45 + 0.035 * k)), lambda p: np.abs(p[:, 0]) > 0.14, only=[BLUE])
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

"""Emberclaw (original design), in the bold cartoon look: a lightning-quick ember fox-cat drawn with a ruler. Deep chest,
wasp waist, black gauntlet paws, blade ears, a masked face and a burning tail. Stage 1 lengthens the mane, stage 2 adds a
blaze along the back."""
import math

import numpy as np

import toon
from k64blend import Model, T, S, RX, RY, RZ
from quad import absolute, clips, leg_bones, spike, tube, LEGS, bez

FUR = (0.96, 0.30, 0.05)
FUR_D = (0.72, 0.13, 0.05)
CREAM = (1.0, 0.84, 0.50)
SOCK = (0.11, 0.08, 0.11)
FLAME = (1.0, 0.78, 0.16)
FLAME_D = (1.0, 0.45, 0.06)
EYE = (1.0, 0.88, 0.10)
DARK = (0.06, 0.05, 0.07)


def build():
    m = Model("emberclaw")
    m.TRIS = 12000
    m.SCALE = 0.9
    toon.style(m, 0.004, 0.0045)
    m.dense = lambda p: 1 + 0.9 * (p[:, 2] < -0.42)
    m.SKIN = 0.035
    m.force_clay = True
    m.glows(FLAME, FLAME_D)
    m.bone("hips", (0, 0.68, 0.34))
    m.bone("chest", (0, 0.72, -0.02), "hips")
    m.bone("neck", (0, 0.82, -0.32), "chest")
    m.bone("head", (0, 1.00, -0.50), "neck")
    m.bone("jaw", (0, 0.95, -0.58), "head")
    m.bone("tail1", (0, 0.74, 0.52), "hips")
    m.bone("tail2", (0, 0.86, 0.78), "tail1")
    m.bone("tail3", (0, 1.06, 0.98), "tail2")
    F = ((0.17, 0.70, -0.24), (0.20, 0.37, -0.17), (0.20, 0.11, -0.25))
    B = ((0.14, 0.66, 0.36), (0.19, 0.44, 0.26), (0.19, 0.17, 0.48))
    leg_bones(m, F, B)

    absolute(m, "chest")
    m.blend = 0.07
    m.sphere(FUR, 0.27, T(0, 0.74, -0.18) @ S(0.88, 0.98, 0.98))        # deep chest
    m.sphere(FUR, 0.135, T(0, 0.75, 0.14) @ S(0.86, 0.86, 1.5))         # thin waist
    absolute(m, "hips")
    m.sphere(FUR, 0.185, T(0, 0.71, 0.37) @ S(0.92, 0.95, 1.05))
    absolute(m, "neck")
    m.seg(FUR, (0, 0.82, -0.27), (0, 0.99, -0.46), 0.17, 0.125)
    m.blend = 0.010
    for i in range(3):  # chest ruff, three big blades
        x = (i - 1) * 0.10
        spike(m, CREAM, (x, 0.86, -0.40), (x * 1.35, 0.50 + abs(i - 1) * 0.09, -0.47), 0.088, bend=(0, 0, -0.05))
    for sx in (-1, 1):
        for i in range(2):  # collar blades that sweep back
            spike(m, SOCK if i else FUR, (sx * 0.12, 0.95 - i * 0.09, -0.38), (sx * (0.36 - i * 0.04), 0.90 - i * 0.14, -0.12), 0.075, bend=(sx * 0.05, 0.02, 0))

    absolute(m, "head")
    m.blend = 0.03
    m.sphere(FUR, 0.18, T(0, 1.07, -0.52) @ S(1.06, 0.84, 0.98))
    m.limb(FUR, (0, 1.03, -0.60), (0, 1.005, -0.79), 0.088, 0.044)      # wedge of a muzzle
    m.blend = 0.010
    m.limb(CREAM, (0, 0.985, -0.62), (0, 0.982, -0.785), 0.072, 0.040)
    m.sphere(DARK, 0.034, T(0, 1.032, -0.832) @ S(1.2, 0.8, 0.7))
    for sx in (-1, 1):
        m.blend = 0.012
        spike(m, CREAM, (sx * 0.12, 1.00, -0.53), (sx * 0.31, 0.88, -0.36), 0.066)               # cheek blades
        spike(m, FUR, (sx * 0.12, 1.05, -0.52), (sx * 0.37, 1.02, -0.32), 0.075)
        # ears like blades, black at the tips
        pts = bez((sx * 0.10, 1.15, -0.48), (sx * 0.20, 1.36, -0.45), (sx * 0.30, 1.66, -0.26), 20)
        m.blend = 0.03
        for i, p in enumerate(pts):
            t = i / 20
            m.sphere(SOCK if t > 0.60 else FUR, 0.092 * (1 - t) ** 0.75 * (1 + 0.5 * t) + 0.007, T(*p) @ RY(-sx * 0.35) @ RZ(-sx * 0.3) @ S(1, 1.2, 0.40))
        m.blend = 0.012
        spike(m, CREAM, (sx * 0.110, 1.185, -0.512), (sx * 0.222, 1.445, -0.425), 0.046, bend=(-sx * 0.004, 0, -0.018))
        e = T(sx * 0.088, 1.080, -0.655) @ RY(-sx * 0.62) @ RZ(sx * 0.42)
        spike(m, SOCK, (sx * 0.045, 1.078, -0.668), (sx * 0.235, 1.175, -0.44), 0.050, bend=(sx * 0.03, 0.005, -0.045))   # mask sweeping back from the eyes
        m.eye(e, 0.068, 0.042, EYE, slit=True, pupil=(0.34, 0.60), depth=0.62)
    absolute(m, "jaw")
    m.blend = 0.010
    m.limb(CREAM, (0, 0.945, -0.62), (0, 0.940, -0.72), 0.050, 0.032)

    for n in LEGS:
        sx = -1 if n[1] == "l" else 1
        f = n[0] == "f"
        a, b, c = [(sx * q[0], q[1], q[2]) for q in (F if f else B)]
        absolute(m, "leg_" + n)
        m.blend = 0.04
        m.sphere(FUR, 0.125 if f else 0.145, T(a[0], a[1], a[2]) @ S(0.75, 1.15, 1.0))
        m.seg(FUR, a, b, 0.095 if f else 0.12, 0.050)
        absolute(m, "shin_" + n)
        m.blend = 0.02
        m.sphere(FUR, 0.052, T(*b))
        m.blend = 0.008
        m.seg(SOCK, (b[0], b[1] - 0.03, b[2]), c, 0.056, 0.075 if f else 0.056)                    # black gauntlets that widen
        spike(m, SOCK, (b[0], b[1] - 0.05, b[2] + 0.02), (b[0] + sx * 0.05, b[1] + 0.09, b[2] + 0.15), 0.046)   # elbow and hock blades
        absolute(m, "foot_" + n)
        m.blend = 0.02
        m.sphere(SOCK, 0.066, T(*c))
        if not f:
            m.seg(SOCK, c, (c[0], 0.06, c[2] - 0.05), 0.055, 0.06)
        zf = c[2] - (0.05 if f else 0.10)
        w = 1.3 if f else 1.1
        m.sphere(SOCK, 0.080 * w, T(c[0], 0.058, zf) @ S(1.0, 0.62, 1.20))
        m.blend = 0.006
        for t in (-1, 0, 1):
            spike(m, CREAM, (c[0] + t * 0.056 * w, 0.048, zf - 0.075 * w + abs(t) * 0.014), (c[0] + t * 0.070 * w, 0.012, zf - 0.165 * w + abs(t) * 0.02), 0.024 * w, n=4, bend=(0, 0.018, 0))

    tp = bez((0, 0.74, 0.50), (0, 0.66, 0.92), (0, 1.12, 1.00), 9)
    for i in range(9):
        absolute(m, ("tail1", "tail2", "tail3")[i // 3])
        m.blend = 0.03 if i != 6 else 0.006
        r = 0.045 + 0.075 * math.sin(i / 9 * math.pi)
        m.limb(FUR if i < 6 else SOCK, tp[i], tp[i + 1], r, 0.045 + 0.075 * math.sin((i + 1) / 9 * math.pi))
    # markings: pale underside, black stripes over the back
    toon.mark(m, CREAM, lambda p: 0.10 - np.abs(p[:, 0]), lambda p: (p[:, 1] < 0.72) & (p[:, 1] > 0.45) & (p[:, 2] < 0.32), only=[FUR], line=0.007)
    for k, z0 in enumerate((0.02, 0.15, 0.28, 0.41)):
        toon.mark(m, SOCK, lambda p, z0=z0: 0.034 * np.clip((p[:, 1] - 0.70) / 0.12, 0, 1) - 0.003 - np.abs(p[:, 2] - z0 - 0.5 * (0.88 - p[:, 1])), lambda p: p[:, 1] > 0.68, only=[FUR])
    # flames: crisp glowing licks
    m.force_clay = False

    def lick(p, h, r, lean=(0, 0), stage=0, bone="tail3"):
        absolute(m, bone, stage)
        q = bez(p, (p[0] + lean[0] * 0.2, p[1] + h * 0.55, p[2] + lean[1] * 0.2), (p[0] + lean[0], p[1] + h, p[2] + lean[1]), 7)
        q = [q[0]] + q
        m.tongue(FLAME, q, [0.002] + [1.25 * r * (0.45 + 1.1 * t) * (1 - t) ** 0.75 + 0.001 for t in (i / 7 for i in range(8))])
    e = tp[-1]
    lick((e[0], e[1] - 0.02, e[2]), 0.36, 0.085, (0, 0.10))
    lick((e[0] - 0.05, e[1] - 0.02, e[2] + 0.03), 0.23, 0.05, (-0.08, 0.10))
    lick((e[0] + 0.05, e[1] - 0.02, e[2] + 0.02), 0.25, 0.05, (0.08, 0.06))
    for i in range(4):  # mane
        z = -0.42 + i * 0.085
        y = 1.165 - i * 0.075
        lick((0, y, z), 0.19 - i * 0.012, 0.042, (0.02 * (-1) ** i, 0.13), 0, "head" if i == 0 else "neck")
        lick((0.05 * (-1) ** i, y - 0.02, z + 0.02), 0.27, 0.045, (0.08 * (-1) ** i, 0.20), 1, "neck")
    for i in range(5):
        lick((0, 0.92 - i * 0.012, -0.10 + i * 0.12), 0.24, 0.05, (0.02 * (-1) ** i, 0.14), 2, "chest" if i < 3 else "hips")
    m.force_clay = True
    clips(m, ("tail1", "tail2", "tail3"), stride=30, run_stride=50, bob=0.025, run_bob=0.10, jaw="jaw")
    return m

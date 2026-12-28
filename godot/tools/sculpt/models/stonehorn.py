"""Stonehorn (original design), in the bold cartoon look: all shoulders and fists. A wedge of a body on two huge
gauntlet forelegs, small hindquarters, a jutting jaw, one thick blade of a horn, and big slate plates down the back.
Stage 1 grows moss, stage 2 a ridge of blue crystal."""
import numpy as np

import toon
from k64blend import Model, T, S, RX, RY, RZ
from quad import absolute, clips, leg_bones, spike, tube, LEGS, bez

HIDE = (0.74, 0.40, 0.15)
HIDE_D = (0.62, 0.32, 0.11)
BELLY = (0.98, 0.82, 0.52)
SLATE = (0.15, 0.20, 0.34)
SLATE_L = (0.30, 0.42, 0.62)
HORN = (0.99, 0.93, 0.76)
HORN_D = (0.80, 0.62, 0.38)
MOSS = (0.42, 0.68, 0.16)
EYE = (1.0, 0.74, 0.06)
DARK = (0.09, 0.08, 0.12)


def build():
    m = Model("stonehorn")
    m.TRIS = 14000
    m.SCALE = 2.0
    toon.style(m, 0.005, 0.009)
    m.dense = lambda p: 1 + 0.7 * (p[:, 2] < -0.85)
    m.SKIN = 0.06
    m.force_clay = True
    m.bone("hips", (0, 1.05, 0.55))
    m.bone("chest", (0, 1.15, 0.05), "hips")
    m.bone("neck", (0, 1.18, -0.62), "chest")
    m.bone("head", (0, 1.05, -0.95), "neck")
    m.bone("tail1", (0, 1.06, 0.88), "hips")
    m.bone("tail2", (0, 0.92, 1.14), "tail1")
    F = ((0.56, 1.10, -0.40), (0.70, 0.60, -0.38), (0.70, 0.20, -0.44))
    B = ((0.26, 0.88, 0.60), (0.36, 0.50, 0.50), (0.36, 0.16, 0.64))
    leg_bones(m, F, B)

    absolute(m, "chest")
    m.blend = 0.14
    m.sphere(HIDE, 0.70, T(0, 1.20, -0.26) @ S(0.98, 0.84, 0.92))
    m.sphere(HIDE, 0.46, T(0, 1.56, -0.32) @ S(1.25, 0.62, 1.0))
    m.sphere(HIDE, 0.44, T(0, 1.06, 0.22) @ S(0.86, 0.80, 1.0))
    absolute(m, "hips")
    m.sphere(HIDE, 0.38, T(0, 0.96, 0.56) @ S(0.95, 0.86, 1.05))
    # four great plates like roof tiles, each with a blade on the ridge
    for i in range(4):
        t = i / 3
        z = -0.50 + t * 1.18
        top = 1.90 - 0.10 * t - 0.50 * t * t
        w = 0.74 - 0.34 * t
        absolute(m, "chest" if i < 3 else "hips")
        c = SLATE_L if i % 2 == 0 else SLATE
        m.blend = 0.010
        m.sphere(c, 1.0, T(0, top - 0.32 + 0.12 * t, z) @ RX(0.42) @ S(w, 0.36 - 0.12 * t, 0.29 - 0.05 * t))
        m.blend = 0.03
        spike(m, c, (0, top - 0.06, z), (0, top + 0.26 - 0.08 * t, z + 0.30 - 0.08 * t), 0.15 - 0.04 * t, bend=(0, 0.03, -0.02))
        for sx in (-1, 1):
            q = (sx * w * 0.62, top - 0.13 + 0.03 * t, z + 0.03)
            spike(m, c, q, (q[0] + sx * 0.13, q[1] + 0.17 - 0.05 * t, q[2] + 0.20 - 0.06 * t), 0.10 - 0.03 * t)
        absolute(m, "chest" if i < 3 else "hips", 1)
        m.blend = 0.03
        for x, dz in ((-0.24, 0.02), (0.15, -0.04), (0.33, 0.05)):
            m.sphere(MOSS, 0.14, T(x * (1 - t * .3), top + 0.05 - abs(x) * 0.36, z + dz) @ S(1.2, 0.5, 1.0))
        if i:
            absolute(m, "chest" if i < 3 else "hips", 2)
            m.force_clay = False
            for dx, h, r in ((0, 0.66 - 0.08 * i, 0.12), (-0.17, 0.38, 0.08), (0.18, 0.42, 0.085)):
                m.cyl((0.45, 0.80, 1.0), r, 0.0, h, T(dx, top - 0.05, z) @ RZ(-dx * 2.4) @ RX(0.35), segs=4, smooth=False)
            m.force_clay = True
    m.cur_stage = 0

    absolute(m, "neck")
    m.blend = 0.10
    m.sphere(HIDE, 0.44, T(0, 1.20, -0.74) @ S(1.0, 0.92, 0.85))
    whole, big = m._add, T(0, 1.10, -0.92) @ S(1.24, 1.24, 1.24) @ T(0, -1.10, 0.92)
    m._add = lambda k, xf, *q: whole(k, big @ xf, *q)       # the head is drawn a quarter bigger than life
    absolute(m, "head")
    m.blend = 0.05
    m.sphere(HIDE, 0.35, T(0, 1.14, -1.02) @ S(0.96, 0.80, 0.98))
    m.box(HIDE, (0.23, 0.15, 0.22), T(0, 1.02, -1.28) @ RX(-0.10))                    # square muzzle
    m.blend = 0.02
    m.box(BELLY, (0.29, 0.115, 0.27), T(0, 0.79, -1.27) @ RX(0.16))                    # great lower jaw, pushed forward
    m.box(DARK, (0.262, 0.026, 0.25), T(0, 0.905, -1.30) @ RX(0.05))                   # mouth
    m.blend = 0.015
    m.box(SLATE, (0.20, 0.07, 0.24), T(0, 1.42, -0.98) @ RX(0.30))                     # skull plate
    pts = bez((0, 1.10, -1.38), (0, 1.36, -1.98), (0, 2.06, -1.68), 12)
    tube(m, HORN, pts, [0.20 * (1 - i / 12) ** 0.8 + 0.008 for i in range(13)])
    m.sphere(SLATE, 0.235, T(0, 1.11, -1.41) @ RX(-0.95) @ S(1, 0.34, 1))              # collar of the horn
    for sx in (-1, 1):
        m.blend = 0.02
        m.box(SLATE, (0.155, 0.045, 0.10), T(sx * 0.20, 1.315, -1.22) @ RY(-sx * 0.50) @ RZ(sx * 0.42) @ RX(-0.15))   # one hard angry brow
        m.sphere(DARK, 0.034, T(sx * 0.13, 1.03, -1.50) @ S(1.1, 0.7, 0.6))
        spike(m, HORN, (sx * 0.235, 0.84, -1.44), (sx * 0.34, 1.12, -1.58), 0.065, bend=(sx * 0.05, -0.04, -0.02))     # tusks
        m.sphere(HORN, 0.04, T(sx * 0.10, 0.895, -1.53) @ S(0.9, 1.2, 0.6))
        m.blend = 0.03
        spike(m, HIDE, (sx * 0.28, 1.28, -0.90), (sx * 0.62, 1.42, -0.80), 0.115, bend=(0, 0.02, 0))                   # ears
        e = T(sx * 0.225, 1.185, -1.262) @ RY(-sx * 0.62) @ RZ(sx * 0.34)
        m.sphere(DARK, 0.135, e @ T(0, -0.005, 0.055) @ S(1.15, 0.80, 0.60))
        scaled, m._add = m._add, whole
        m.eye(big @ e, 0.130, 0.087, EYE, pupil=(0.26, 0.42), depth=0.62)
        m._add = scaled

    m._add = whole
    for n in LEGS:
        sx = -1 if n[1] == "l" else 1
        f = n[0] == "f"
        a, b, c = [(sx * q[0], q[1], q[2]) for q in (F if f else B)]
        absolute(m, "leg_" + n)
        m.blend = 0.08
        if f:
            m.sphere(HIDE, 0.34, T(a[0] * 1.02, 1.24, a[2]) @ S(0.92, 1.05, 1))
            m.seg(HIDE, a, b, 0.24, 0.20)
            m.blend = 0.012
            m.sphere(SLATE_L, 0.33, T(sx * 0.66, 1.33, -0.40) @ RZ(-sx * 0.75) @ S(1.0, 0.62, 1.05))   # shoulder guard
            m.blend = 0.03
            spike(m, SLATE_L, (sx * 0.80, 1.44, -0.40), (sx * 1.06, 1.74, -0.34), 0.12, bend=(sx * 0.03, -0.02, 0))
        else:
            m.sphere(HIDE, 0.27, T(a[0] * 1.05, a[1], a[2]) @ S(0.8, 1.15, 1.05))
            m.seg(HIDE, a, b, 0.22, 0.135)
        absolute(m, "shin_" + n)
        m.blend = 0.05
        if f:
            m.seg(HIDE, (b[0], b[1] + 0.04, b[2]), c, 0.20, 0.31)                                 # forearms swell towards the fists
            m.blend = 0.010
            m.seg(SLATE, (c[0], 0.42, c[2] + 0.015), (c[0], 0.24, c[2]), 0.305, 0.335)             # gauntlet
        else:
            m.seg(HIDE, b, c, 0.13, 0.15)
        absolute(m, "foot_" + n)
        m.blend = 0.03
        w = 0.33 if f else 0.18
        m.sphere(HIDE if f else SLATE, w, T(c[0], w * 0.58, c[2] - 0.04) @ S(1.02, 0.66, 1.05))
        m.blend = 0.010
        for t in (-1, 0, 1):
            m.sphere(HORN if f else HORN_D, w * 0.40, T(c[0] + t * w * 0.62, w * 0.34, c[2] - 0.04 - w * 0.94 + abs(t) * w * 0.24) @ S(0.95, 0.86, 0.90))
    absolute(m, "tail1")
    m.blend = 0.04
    m.seg(HIDE, (0, 1.04, 0.86), (0, 0.92, 1.14), 0.11, 0.075)
    absolute(m, "tail2")
    m.seg(HIDE, (0, 0.92, 1.14), (0, 0.74, 1.30), 0.075, 0.06)
    m.blend = 0.010
    m.sphere(SLATE, 0.17, T(0, 0.66, 1.36) @ S(1, 0.95, 1.05))
    # markings: a pale chest shield and dark chevrons on the flanks
    toon.mark(m, BELLY, lambda p: 0.36 - np.abs(p[:, 0]) - 0.35 * np.maximum(0.95 - p[:, 1], 0), lambda p: (p[:, 1] < 1.02) & (p[:, 2] < 0.75) & (p[:, 2] > -0.98), only=[HIDE], line=0.012)
    for y0 in (0.62, 0.76):      # two bars on each foreleg
        toon.mark(m, DARK, lambda p, y0=y0: 0.026 - np.abs(p[:, 1] - y0 - 0.25 * np.abs(p[:, 2] + 0.40)), lambda p: (np.abs(p[:, 0]) > 0.42) & (p[:, 2] < -0.12), only=[HIDE])
    clips(m, ("tail1", "tail2"), stride=20, run_stride=34, bob=0.03, run_bob=0.07, heavy=True)
    return m

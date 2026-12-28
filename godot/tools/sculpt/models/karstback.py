"""Karstback (original design): the old warrior of the caves, a tortoise who stands like a mountain hermit. The shell on its back is a
cracked geode, stone outside and a crown of crystal where it has split; plates on the belly, thick arms with stone knuckles, a beaked
face with heavy brows and a beard of moss. It pulls everything in and rolls. Stage 1 adds crystals round the rim, stage 2 tall spires."""
import math

import hero
from hero import off
from k64blend import T, S, RX, RY, RZ, loop, sinf
from quad import absolute, bez, spike, tube

SKIN, SKIN_D, SKIN_L = (0.38, 0.48, 0.46), (0.23, 0.30, 0.33), (0.66, 0.72, 0.62)
STONE, STONE_L, STONE_D = (0.44, 0.42, 0.44), (0.62, 0.59, 0.56), (0.27, 0.26, 0.31)
BEAK, CLAW, MOSS, MOSS_L = (0.84, 0.72, 0.50), (0.30, 0.28, 0.30), (0.22, 0.50, 0.38), (0.46, 0.70, 0.50)
CRYST, CRYST_B, EYE, DARK = (0.40, 0.90, 1.0), (0.72, 0.52, 1.0), (0.45, 1.0, 0.85), (0.05, 0.06, 0.07)
CLOTH, ROPE, PLATE = (0.30, 0.20, 0.36), (0.72, 0.58, 0.36), (0.74, 0.66, 0.50)

J = dict(hip=(0.260, 0.80, 0.06), knee=(0.365, 0.470, -0.020), ankle=(0.385, 0.160, 0.060), shoulder=(0.640, 1.450, -0.040), elbow=(0.870, 1.070, -0.010), wrist=(0.940, 0.690, -0.150),
         waist=(0, 0.98, 0.06), chest=(0, 1.22, 0.04), neck=(0, 1.590, -0.120), head=(0, 1.670, -0.260), jaw=(0, 1.700, -0.420))
SHELL, RAD = (0, 1.330, 0.300), (0.700, 0.790, 0.520)


def foot(m, s, x, W):
    m.sphere(SKIN_D, 1.0, T(W[0], 0.115, W[2] - 0.05) @ S(0.185, 0.115, 0.225))
    m.blend = 0.012
    for t in (-1, 0, 1):
        m.sphere(CLAW, 1.0, T(W[0] + t * 0.112, 0.060, W[2] - 0.250 + abs(t) * 0.045) @ S(0.062, 0.058, 0.078))


def on_shell(lat, a, k=1.0):
    """A point of the shell and the turn that lays a plate on it. lat from the middle of the back, a round it."""
    d = (math.sin(lat) * math.sin(a), math.sin(lat) * math.cos(a), math.cos(lat))
    p = tuple(SHELL[i] + d[i] * RAD[i] * k for i in range(3))
    n = [d[i] / RAD[i] for i in range(3)]
    h = math.hypot(n[0], n[2])
    return p, T(*p) @ RY(math.atan2(n[0], n[2])) @ RX(-math.atan2(n[1], h))


def build():
    m = hero.start("karstback", J, 22000, 2.0, ((0, 0.72, 0.40), (0, 0.56, 0.62)))
    m.glows(CRYST, CRYST_B)
    m.RAGGED, m.PAINT = 0.022, 0.0045
    m.surf = {STONE: "stone", STONE_L: "stone", STONE_D: "stone", PLATE: "horn", BEAK: "horn", CLAW: "horn", MOSS: "fur", MOSS_L: "fur", DARK: "eye", CLOTH: "cloth", ROPE: "cloth", "*": "leather"}
    m.dense = lambda p: 1 + 1.2 * ((p[:, 2] < -0.20) & (p[:, 1] > 1.58))
    hero.torso(m, SKIN, SKIN, 0.470, 0.380, 0.300, pecs=0.8, belly=0.05)
    hero.arms(m, SKIN, 0.185, 0.200, 0.290, fingers=3, Hc=SKIN_D)
    hero.legs(m, SKIN, 0.245, 0.195, foot=foot)
    absolute(m, "chest")
    m.blend = 0.08
    m.limb(SKIN, (0, 1.52, -0.02), (0, 1.72, -0.30), 0.215, 0.170)
    for i in range(4):       # folds of the neck
        m.blend = 0.020
        m.sphere(SKIN_D, 0.208 - 0.010 * i, T(0, 1.560 + 0.036 * i, -0.085 - 0.056 * i) @ RX(-1.0) @ S(1.02, 0.14, 1.0))
    # plates over chest and belly
    for r, (y, w, h) in enumerate(((1.400, 0.180, 0.094), (1.215, 0.185, 0.080), (1.055, 0.180, 0.070))):
        z = min(q[2] for q in hero.onto(m, [(w * 0.5, y, 0), (w * 1.5, y, 0), (w, y - h * 0.6, 0)]))
        for x in (-1, 1):
            absolute(m, "chest" if r < 1 else "spine")
            m.blend = 0.012
            m.box(PLATE, (w * 0.94, h * 0.92, 0.050), T(x * w * 1.0, y, z + 0.022) @ RY(-x * 0.34) @ RX((0.10, 0.0, -0.10)[r]))
    # the shell: a dome of worn plates
    absolute(m, "chest")
    m.blend = 0.04
    m.sphere(STONE_D, 1.0, T(*SHELL) @ S(*RAD))
    for r, (lat, n, size) in enumerate(((0.0, 1, 0.38), (0.58, 6, 0.34), (1.08, 11, 0.29))):
        for i in range(n):
            a = i * math.tau / n + 0.26 * r
            if r == 1 and math.cos(a) > 0.80:
                continue     # where the shell has split
            p, X = on_shell(lat, a)
            m.blend = 0.018
            m.box((STONE, STONE_L, STONE)[(i + r) % 3], (size * 0.50, size * 0.50, 0.070), X @ RZ(a * 0.5 + 0.12 * ((i * 7) % 5 - 2)))
            m.sphere(STONE_L, size * 0.24, T(*on_shell(lat, a, 1.06)[0]))
            if (i * 3 + r) % 4 == 0:
                m.blend = 0.035
                m.sphere(MOSS, 0.125, on_shell(lat, a, 1.05)[1] @ T(0, 0.06, 0.015) @ S(1.2, 0.9, 0.36))
    for i in range(20):      # rim
        a = i * math.tau / 20
        m.blend = 0.018
        m.sphere(STONE_L if i % 2 else STONE, 1.0, T(math.sin(a) * 0.730, 1.330 + math.cos(a) * 0.815, 0.215) @ RZ(-a) @ S(0.135, 0.088, 0.120))
    m.force_clay = False     # the split: a crown of crystal behind the head
    for i in range(12):
        a, o = i * 2.4, 0.066 * i ** 0.75
        x, z = math.sin(a) * o + 0.06, 0.420 + math.cos(a) * o * 0.8
        h = 0.60 - 0.030 * i + 0.09 * (i % 3)
        m.cyl(CRYST_B if i % 4 == 1 else CRYST, 0.088 - 0.0025 * i, 0.0, h, T(x, 1.900 - 0.35 * o - 0.25 * max(0, z - 0.42), z) @ RZ(-(x - 0.06) * 1.7) @ RX(0.42 + (z - 0.42) * 1.6), segs=6, smooth=False)
    for i in range(14):      # stage 1: crystals round the rim
        a = (i + 0.5) * math.tau / 14
        if math.cos(a) < -0.86:
            continue
        absolute(m, "chest", 1)
        m.cyl(CRYST if i % 3 else CRYST_B, 0.056, 0.0, 0.30 + 0.09 * (i % 2), T(math.sin(a) * 0.760, 1.330 + math.cos(a) * 0.850, 0.260) @ RZ(-a) @ RX(0.50), segs=6, smooth=False)
    for i in range(9):       # stage 2: tall spires
        a, lat = i * 2.4 + 1, 0.30 + 0.085 * i
        absolute(m, "chest", 2)
        p, X = on_shell(lat, a, 0.95)
        m.cyl(CRYST_B if i % 3 == 0 else CRYST, 0.105, 0.0, 0.84 - 0.035 * i, X @ RX(math.pi / 2) @ RX(-0.45), segs=6, smooth=False)
    m.force_clay = True
    m.cur_stage = 0
    for s, x, f in hero.sides(J):
        A, B, W = f("shoulder"), f("elbow"), f("wrist")
        absolute(m, "arm_" + s)
        m.blend = 0.014
        for k in range(3):   # scutes over shoulder and arm
            for i in range(3):
                a = (i - 1) * 0.62
                p = off(A, x * (0.095 + 0.055 * k) * math.cos(a), 0.165 - 0.125 * k, math.sin(a) * 0.170)
                m.sphere(STONE_L if (i + k) % 2 else STONE, 1.0, T(*p) @ RZ(-x * (0.35 + 0.35 * k)) @ S(0.090, 0.046, 0.086))
        absolute(m, "fore_" + s)
        for k in range(4):
            for i in range(3):
                a = (i - 1) * 0.66
                c = hero.lerp(B, W, 0.12 + 0.215 * k)
                r = 0.175 - 0.012 * k
                m.sphere(STONE if (i + k) % 2 else STONE_L, 1.0, T(c[0] + x * math.cos(a) * r, c[1], c[2] + math.sin(a) * r) @ RY(-x * a if x > 0 else a) @ S(0.045, 0.054, 0.066))
        m.blend = 0.005
        for i in range(3):
            m.sphere(ROPE, 0.150, T(*hero.lerp(B, W, 0.90 + 0.05 * i)) @ RZ(x * (0.18 + 0.05 * (-1) ** i)) @ S(1, 0.20, 1.02))
        absolute(m, "hand_" + s)
        for i in range(3):   # stone knuckles
            m.blend = 0.010
            m.sphere(STONE_L, 1.0, T(W[0] + x * 0.075, W[1] - 0.280, W[2] - 0.018 + (i - 1) * 0.098) @ S(0.050, 0.056, 0.050))
        K, L = f("knee"), f("ankle")
        absolute(m, "shin_" + s)
        for i in range(3):
            a = (i - 1) * 0.72
            m.sphere(STONE_L if i % 2 else STONE, 1.0, T(K[0] + math.sin(a) * 0.170, K[1] + 0.01 - 0.02 * abs(i - 1), K[2] - math.cos(a) * 0.170) @ RY(-a) @ S(0.075, 0.080, 0.042))
            m.sphere(STONE if i % 2 else STONE_L, 1.0, T(K[0] + math.sin(a) * 0.150, K[1] - 0.150, K[2] + 0.02 - math.cos(a) * 0.155) @ RY(-a) @ S(0.064, 0.064, 0.036))
    # rope belt, cloth, a geode for a charm
    for k in range(2):
        hero.belt(m, ROPE, 0.880 - 0.052 * k, 0.420, 0.372, 0.045, 0.027, None, 0.010 * (-1) ** k)
    hero.flap(m, CLOTH, ROPE, 0.830, 0.360, 0.180, -0.330, 0.050)
    absolute(m, "hips")
    m.blend = 0.006
    m.sphere(STONE_D, 0.078, T(0.175, 0.800, -0.350))
    m.force_clay = False
    m.sphere(CRYST_B, 0.050, T(0.178, 0.800, -0.392), segs=6, rings=4)
    m.force_clay = True
    with hero.bigger(m, (0, 1.68, -0.28), 1.10):
        head(m)
    absolute(m, "tail1")
    m.blend = 0.04
    m.limb(SKIN, (0, 0.74, 0.34), (0, 0.56, 0.62), 0.130, 0.080)
    absolute(m, "tail2")
    m.limb(SKIN_D, (0, 0.56, 0.62), (0, 0.44, 0.80), 0.080, 0.030)
    tail = ("tail1", "tail2")
    hero.clips(m, tail, stride=20, run=32, heavy=1.2)
    # head and limbs pulled in, the middle of the shell where the game turns the model
    n = 4
    tuck = {"head": (30, 0, 0), "chest": (0, 0, 0), "spine": (0, 0, 0), "hips": (0, 0, 0), "tail1": (-60, 0, 0)}
    for s, x in (("l", -1), ("r", 1)):
        tuck.update({"leg_" + s: (-118, 0, x * 4), "shin_" + s: (126, 0, 0), "foot_" + s: (20, 0, 0), "arm_" + s: (-44, 0, x * 4), "fore_" + s: (-62, 0, -x * 58), "hand_" + s: (-30, 0, 0)})
    R = (0, 0.83 - SHELL[1], 0.06 - SHELL[2])
    m.action("charge", 12, {b: loop(12, n, lambda a, v=v: v) for b, v in tuck.items()}, root=[(0, R), (12, R)])
    # face down like any tortoise: the game then turns it over on its shell
    flail = {"hips": loop(30, 12, lambda a: (-90, 0, 0)), "head": loop(30, 12, lambda a: (44 + sinf(a) * 10, sinf(a + .1) * 18, 0)), "tail1": loop(30, 12, lambda a: (60, sinf(a * 2) * 20, 0))}
    for i, (s, x) in enumerate((("l", -1), ("r", 1))):
        flail["arm_" + s] = loop(30, 12, lambda a, i=i, x=x: (-92 + sinf(a * 2 + i * 0.4) * 30, 0, x * (34 + sinf(a * 2 + i * .3) * 14)))
        flail["fore_" + s] = loop(30, 12, lambda a, i=i: (-34 + sinf(a * 2 + i * 0.4 + .2) * 26, 0, 0))
        flail["leg_" + s] = loop(30, 12, lambda a, i=i, x=x: (-72 + sinf(a * 2 + i * 0.5 + .3) * 30, 0, x * 16))
        flail["shin_" + s] = loop(30, 12, lambda a, i=i: (52 + sinf(a * 2 + i * 0.5 + .5) * 30, 0, 0))
    hy, hz = J["hip"][1] + 0.04, J["hip"][2]
    R = (0, 0.86 - (SHELL[2] - hz) - hy, 0.06 + (SHELL[1] - hy) - hz)
    m.action("stun", 30, flail, root=[(0, R), (30, R)])
    return m


def head(m):
    absolute(m, "head")
    m.blend = 0.050
    m.sphere(SKIN, 0.175, T(0, 1.830, -0.360) @ S(0.98, 0.94, 1.05))
    m.sphere(SKIN, 1.0, T(0, 1.755, -0.440) @ S(0.150, 0.095, 0.130))
    m.blend = 0.016
    tube(m, BEAK, bez((0, 1.785, -0.500), (0, 1.810, -0.640), (0, 1.660, -0.655), 7), [0.105, 0.098, 0.086, 0.070, 0.052, 0.034, 0.018, 0.005])
    m.blend = 0.012
    for i, (y, z, s) in enumerate(((1.990, -0.300, 0.110), (1.988, -0.415, 0.094), (1.925, -0.510, 0.062))):       # a cap of stone
        m.box(STONE_L if i % 2 else STONE, (s, 0.034, 0.062), T(0, y, z) @ RX(-0.10 - 0.30 * i))
    for sx in (-1, 1):
        m.blend = 0.012
        m.sphere(SKIN_L, 0.066, T(sx * 0.112, 1.765, -0.420) @ S(0.95, 0.75, 1.0))
        m.sphere(DARK, 0.0120, T(sx * 0.040, 1.800, -0.592))
        m.blend = 0.004
        tube(m, DARK, bez((sx * 0.030, 1.7170, -0.590), (sx * 0.100, 1.7240, -0.540), (sx * 0.146, 1.7300, -0.420), 6), [0.006] * 7)
        m.blend = 0.010
        tube(m, STONE, bez((sx * 0.030, 1.865, -0.530), (sx * 0.110, 1.915, -0.520), (sx * 0.200, 1.880, -0.390), 6), [0.022, 0.032, 0.038, 0.038, 0.034, 0.028, 0.016])     # brow
        for i in range(3):   # bushy brows of moss
            a = (sx * (0.080 + 0.042 * i), 1.905 - 0.010 * i, -0.515 + 0.036 * i)
            spike(m, MOSS_L, a, off(a, sx * (0.040 + 0.020 * i), 0.030 - 0.03 * i, -0.075 + 0.02 * i), 0.024)
        e = T(sx * 0.090, 1.832, -0.5060) @ RY(-sx * 0.46) @ RZ(sx * 0.14)
        m.blend = 0.005
        m.sphere(DARK, 0.043, e @ T(0, 0, 0.012) @ S(1.12, 0.88, 0.66))
        m.eye(e, 0.0380, 0.0310, EYE, iris_r=0.80, pupil=(0.30, 0.62), white=(0.86, 0.93, 0.86), depth=0.80, lid=0.36)
    absolute(m, "jaw")
    m.blend = 0.022
    m.sphere(SKIN_L, 1.0, T(0, 1.682, -0.440) @ S(0.125, 0.050, 0.120))
    m.sphere(BEAK, 1.0, T(0, 1.688, -0.545) @ S(0.072, 0.030, 0.060))
    m.blend = 0.012
    for i in range(7):       # beard of moss
        x = (i - 3) * 0.040
        L = 0.300 - 0.055 * abs(i - 3)
        spike(m, MOSS if i % 2 else MOSS_L, (x, 1.665, -0.480 + abs(x) * 0.4), (x * 1.4, 1.665 - L, -0.560 + abs(x) * 0.4), 0.042, bend=(0, 0, -0.03))

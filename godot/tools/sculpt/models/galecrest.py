"""Galecrest (original design): a hawk that stands like a knight of the air. A slim, strong body in white down and blue feathers, great
wings folded on the back, gold armguards, a tabard, and a hawk's stern head with a swept crest. The legs end in talons.
Stage 1 lengthens the crest, stage 2 grows two streamers from the tail."""
import math

import hero
import numpy as np
from coat import vane
from hero import off
from k64blend import T, S, RX, RY, RZ, loop, sinf, cosf
from mathutils import Vector
from quad import absolute, bez, spike, tube

DOWN, BLUE, BLUE_D, SKY = (0.93, 0.94, 0.96), (0.20, 0.45, 0.78), (0.08, 0.19, 0.46), (0.50, 0.78, 0.94)
GOLD, BEAK, BEAK_D, EYE = (0.96, 0.66, 0.20), (0.98, 0.60, 0.14), (0.40, 0.20, 0.07), (1.0, 0.62, 0.10)
CLOTH, DARK, CLAW = (0.10, 0.14, 0.30), (0.04, 0.04, 0.06), (0.16, 0.12, 0.12)

J = dict(hip=(0.104, 0.86, 0.03), knee=(0.155, 0.51, -0.060), ankle=(0.170, 0.150, 0.075), shoulder=(0.230, 1.325, 0.0), elbow=(0.335, 1.065, 0.025), wrist=(0.370, 0.810, -0.045),
         waist=(0, 1.00, 0.02), chest=(0, 1.16, 0.01), neck=(0, 1.405, 0.0), head=(0, 1.460, -0.01), jaw=(0, 1.535, -0.085))


def feather(m, a, b, c, w, up, col=BLUE, tip=SKY, n=8):
    up = Vector(up)
    vane(m, col, tip, bez(a, b, c, n), w, lambda t: up)


def talons(m, s, x, W):
    """A bird's foot: three toes ahead, one behind."""
    m.limb(BEAK, W, (W[0], 0.050, W[2] - 0.010), 0.031, 0.034)
    for a, L in ((-0.50, 0.150), (0.0, 0.175), (0.50, 0.150), (math.pi, 0.095)):
        m.blend = 0.008
        c = (W[0], 0.046, W[2] - 0.015)
        p = (c[0] + math.sin(a) * L, 0.026, c[2] - math.cos(a) * L)
        tube(m, BEAK, [c, off(hero.lerp(c, p, 0.5), 0, 0.020, 0), p], [0.029, 0.024, 0.021])
        spike(m, CLAW, p, (p[0] + math.sin(a) * 0.055, 0.002, p[2] - math.cos(a) * 0.055), 0.018, n=5, bend=(0, 0.018, 0))


def build():
    m = hero.start("galecrest", J, 19000, 0.92, ((0, 0.90, 0.13),))
    for s, x in (("l", -1), ("r", 1)):
        m.bone("wing_" + s, (x * 0.085, 1.325, 0.115), "chest")
        m.bone("tip_" + s, (x * 0.150, 1.090, 0.260), "wing_" + s)
    m.TUFT = 0.020
    m.surf = {BEAK: "horn", BEAK_D: "leather", GOLD: "metal", CLOTH: "cloth", CLAW: "horn", DARK: "eye", "*": "fur"}
    m.dense = lambda p: 1 + 1.6 * (p[:, 1] > 1.44) * (p[:, 2] < 0.10)
    m.hairy = lambda p: 0.45 + 0.35 * (p[:, 1] < 0.95)
    hero.torso(m, BLUE, BLUE, 0.192, 0.116, 0.120, pecs=1.05)
    hero.arms(m, BLUE, 0.066, 0.062, 0.112, fingers=4, claw=CLAW, Hc=BEAK, Fc=BLUE)
    hero.legs(m, BLUE_D, 0.108, 0.070, Lc=BEAK, foot=talons)
    hero.tint(m, BLUE, DOWN, lambda p, n: np.interp(p[:, 1], (0.92, 1.02, 1.14, 1.28, 1.40, 1.48), (0.060, 0.075, 0.105, 0.120, 0.090, 0.085)) - np.abs(p[:, 0]) - 1.4 * np.maximum(p[:, 2] + 0.02, 0) - 9 * (p[:, 1] > 1.47))
    absolute(m, "chest")
    m.blend = 0.03
    m.limb(BLUE, (0, 1.36, 0.0), (0, 1.50, -0.02), 0.064, 0.060)
    m.blend = 0.012
    for r in range(2):       # a ruff of down
        for i in range(7 - r):
            x = (i - (3 if r == 0 else 2.5)) * 0.036
            spike(m, DOWN, (x, 1.430 - 0.045 * r, -0.075 - 0.020 * r + abs(x) * 0.35), (x * 1.5, 1.300 - 0.055 * r + abs(x) * 0.5, -0.135 - 0.012 * r + abs(x) * 0.5), 0.036, bend=(0, 0, -0.020))
    # back and shoulder feathers
    for r in range(4):
        for i in range(5 - r % 2):
            x = (i - (2 if r % 2 == 0 else 1.5)) * 0.068
            y, z = 1.370 - 0.082 * r, 0.112 - abs(x) * 0.22 + (0.012 if r in (1, 2) else -0.008)
            absolute(m, "chest" if r < 3 else "spine")
            feather(m, (x, y, z), (x * 1.08, y - 0.060, z + 0.030), (x * 1.12, y - 0.128, z + 0.010), 0.056, (x * 1.5, 0.25, 1), BLUE if (i + r) % 2 else BLUE_D)
    for s, x, f in hero.sides(J):
        A, B, W = f("shoulder"), f("elbow"), f("wrist")
        absolute(m, "arm_" + s)
        for r in range(3):
            for i in range(5):
                a = (i - 2) * 0.62 + (0.3 if r % 2 else 0)
                d = Vector((x * math.cos(a), 0.30, math.sin(a)))
                p = off(A, x * (0.028 + 0.030 * r) + d.x * 0.055, 0.058 - 0.060 * r, d.z * 0.074)
                feather(m, p, off(p, d.x * 0.036, -0.045, d.z * 0.022), off(p, d.x * 0.040, -0.110, d.z * 0.026), 0.050, tuple(d), BLUE if (i + r) % 2 else BLUE_D)
        absolute(m, "fore_" + s)
        for i in range(4):     # feathers off the elbow
            p = off(hero.lerp(B, W, 0.05 + 0.13 * i), x * 0.012, 0, 0.040)
            feather(m, p, off(p, x * 0.030, 0.030, 0.080), off(p, x * 0.045, 0.060 - 0.035 * i, 0.165 - 0.022 * i), 0.040, (x, 0.5, 0), BLUE_D if i % 2 else BLUE)
        m.blend = 0.004        # gold armguard
        for i in range(9):
            t = 0.42 + 0.052 * i
            q = 0.0560 - 0.0100 * (i / 8) + (0.0045 if i in (0, 8) else 0)
            m.sphere(GOLD if i in (0, 8, 4) else CLOTH, q, T(*hero.lerp(B, W, t)) @ RZ(x * 0.14) @ S(1, 0.30, 1))
        spike(m, GOLD, off(hero.lerp(B, W, 0.80), x * 0.022, 0, -0.040), off(hero.lerp(B, W, 0.24), x * 0.040, 0.010, -0.050), 0.026, n=5, bend=(x * 0.012, 0, -0.012))
        K, W2 = f("knee"), f("ankle")
        absolute(m, "leg_" + s)
        for i in range(7):     # feathered breeches
            a = i * math.tau / 7
            p = off(K, math.sin(a) * 0.050, 0.075, math.cos(a) * 0.055)
            feather(m, p, off(p, math.sin(a) * 0.040, -0.040, math.cos(a) * 0.040), off(p, math.sin(a) * 0.030, -0.150, math.cos(a) * 0.030 + 0.012), 0.062, (math.sin(a), 0.2, math.cos(a)), BLUE_D if i % 2 else BLUE)
        absolute(m, "shin_" + s)
        m.blend = 0.004
        for i in range(6):     # horny rings on the shin
            m.sphere(BEAK, 0.0385 - 0.0008 * i, T(*hero.lerp(K, W2, 0.42 + 0.095 * i)) @ S(1, 0.36, 1.06))
        absolute(m, "foot_" + s)
        m.sphere(GOLD, 0.041, T(*off(W2, 0, 0.012, 0)) @ S(1, 0.30, 1.05))
    # belt and tabard
    hero.belt(m, CLOTH, 0.955, 0.130, 0.122, 0.020, 0.026, GOLD, 0.0)
    hero.belt(m, GOLD, 0.988, 0.124, 0.114, 0.018, 0.007)
    hero.flap(m, CLOTH, GOLD, 0.945, 0.560, 0.074, -0.110, 0.050)
    with hero.bigger(m, (0, 1.455, -0.02), 1.16):
        head(m)
    for s, x in (("l", -1), ("r", 1)):
        wing(m, s, x)
    absolute(m, "tail1")
    for i in range(7):
        a = (i - 3) * 0.17
        feather(m, (math.sin(a) * 0.06, 0.930, 0.110), (math.sin(a) * 0.20, 0.840, 0.250), (math.sin(a) * 0.42, 0.560 + 0.020 * abs(i - 3), 0.345), 0.064, (math.sin(a), 0.5, 1), BLUE if i % 2 else BLUE_D, DOWN)
    absolute(m, "tail1", 2)
    for sx in (-1, 1):
        q = bez((sx * 0.03, 0.92, 0.130), (sx * 0.16, 0.90, 0.62), (sx * 0.30, 0.34, 0.86), 26)
        for k, p in enumerate(q):
            t = k / 26
            m.sphere(SKY if k % 6 < 4 else BLUE, (0.022 if t < 0.8 else 0.022 + 0.046 * math.sin(math.pi * min(0.95, (t - 0.8) * 5))) + 0.004, T(*p) @ S(1, 1.2, 0.6))
    m.cur_stage = 0
    clips(m)
    return m


def wing(m, s, x):
    """Folded: the arm of the wing rises behind the shoulder and the long feathers hang to the calves. Its flat side looks out."""
    R, E, H = (x * 0.085, 1.325, 0.115), (x * 0.165, 1.455, 0.300), (x * 0.150, 1.120, 0.330)
    absolute(m, "wing_" + s)
    m.blend = 0.014
    tube(m, BLUE, [R, hero.lerp(R, E, 0.5), E], [0.044, 0.038, 0.034])
    tube(m, BLUE, [E, off(hero.lerp(E, H, 0.5), x * 0.006, 0, 0.020), H], [0.034, 0.030, 0.024])
    out = (x, 0.15, 0.10)
    for r in range(3):          # small feathers in rows below the arm
        for i in range(7):
            t = i / 6
            p = off(hero.lerp(R, E, t * 2) if t < 0.5 else hero.lerp(E, H, t * 2 - 1), x * (0.024 - 0.006 * r), -0.020 - 0.075 * r, -0.010 - 0.020 * r)
            feather(m, p, off(p, x * 0.018, -0.060, 0.012), off(p, x * 0.012, -0.150, 0.030), 0.056, out, BLUE if (i + r) % 2 else BLUE_D)
    for i in range(6):          # secondaries
        t = i / 5
        p = off(hero.lerp(R, H, t), x * 0.004, 0.02 + 0.10 * math.sin(t * math.pi), 0)
        feather(m, p, off(p, x * 0.020, -0.24, 0.030), off(p, x * 0.004, -0.50 + 0.03 * i, 0.070), 0.072, out, BLUE_D if i % 2 else BLUE, SKY, 9)
    absolute(m, "tip_" + s)
    for i in range(8):          # the long ones
        t = i / 7
        p = off(H, x * (0.010 - 0.003 * i), 0.050 - 0.028 * i, 0.012 - 0.026 * i + 0.02)
        feather(m, p, off(p, x * 0.020, -0.34, 0.080 - 0.030 * t), off(p, -x * 0.010, -0.76 + 0.245 * t, 0.115 - 0.13 * t), 0.066, out, BLUE if i % 2 else BLUE_D, DOWN if i % 2 else SKY, 10)
    for i in range(4):
        p = off(H, x * 0.020, 0.030 - 0.035 * i, 0.012 - 0.020 * i)
        feather(m, p, off(p, x * 0.020, -0.10, 0.030), off(p, x * 0.010, -0.26, 0.040), 0.060, out, BLUE if i % 2 else BLUE_D)


def head(m):
    absolute(m, "head")
    m.blend = 0.032
    m.sphere(BLUE, 0.106, T(0, 1.590, -0.030) @ S(0.94, 1.0, 1.06))
    m.sphere(DOWN, 0.074, T(0, 1.532, -0.060) @ S(1.0, 0.82, 0.98))
    for sx in (-1, 1):
        m.blend = 0.014
        m.sphere(DOWN, 0.040, T(sx * 0.055, 1.545, -0.084) @ S(0.9, 0.85, 0.9))
        spike(m, DOWN, (sx * 0.070, 1.548, -0.050), (sx * 0.128, 1.492, 0.030), 0.034)
        spike(m, BLUE, (sx * 0.078, 1.580, -0.040), (sx * 0.146, 1.548, 0.050), 0.034)
    m.blend = 0.006          # a short hooked beak
    tube(m, BEAK, bez((0, 1.568, -0.098), (0, 1.604, -0.196), (0, 1.505, -0.216), 8), [0.044, 0.044, 0.041, 0.036, 0.029, 0.021, 0.014, 0.008, 0.003])
    m.blend = 0.002
    for sx in (-1, 1):
        m.sphere(BEAK_D, 0.0055, T(sx * 0.031, 1.590, -0.150) @ S(0.6, 0.7, 1.3))
        tube(m, BEAK_D, bez((sx * 0.012, 1.532, -0.186), (sx * 0.044, 1.538, -0.150), (sx * 0.058, 1.532, -0.104), 6), [0.0035] * 7)      # the line of the mouth
        m.blend = 0.008
        tube(m, BLUE_D, bez((sx * 0.020, 1.602, -0.148), (sx * 0.050, 1.636, -0.142), (sx * 0.108, 1.648, -0.070), 7), [0.009, 0.014, 0.016, 0.016, 0.014, 0.011, 0.008, 0.004])
        e = T(sx * 0.0520, 1.592, -0.1180) @ RY(-sx * 0.48) @ RZ(sx * 0.24)
        m.blend = 0.003
        m.sphere(DARK, 0.0290, e @ T(0, 0, 0.006) @ S(1.20, 0.90, 0.70))
        spike(m, DARK, (sx * 0.074, 1.585, -0.098), (sx * 0.098, 1.548, -0.040), 0.012)
        m.eye(e, 0.0250, 0.0195, EYE, iris_r=0.92, pupil=(0.46, 0.48), white=(0.96, 0.95, 0.90), depth=0.80)
    for i in range(7):       # the crest
        x = (i - 3) * 0.019
        k = 1 - 0.13 * abs(i - 3)
        feather(m, (x, 1.676 - abs(x) * 0.4, -0.082 + 0.012 * abs(i - 3)), (x * 2.4, 1.676 + 0.150 * k, -0.070), (x * 4.2, 1.676 + 0.165 * k, 0.190 * k), 0.040, (x * 30, 1, -0.5), BLUE_D if i % 2 else BLUE, GOLD if i == 3 else SKY)
    for i in range(5):
        x = (i - 2) * 0.030
        feather(m, (x, 1.672 - abs(x) * 0.4, 0.010), (x * 1.6, 1.735, 0.110), (x * 2.0, 1.600, 0.230), 0.050, (x * 5, 1, 0.5), BLUE if i % 2 else BLUE_D)
        x2 = (i - 2) * 0.034
        feather(m, (x2, 1.610, 0.062), (x2 * 1.6, 1.600, 0.140), (x2 * 2.0, 1.450, 0.165), 0.052, (x2 * 5, 0.5, 1), BLUE_D if i % 2 else BLUE)
    absolute(m, "head", 1)
    for i in range(5):
        x = (i - 2) * 0.026
        feather(m, (x, 1.678 - abs(x) * 0.4, -0.050), (x * 2.4, 1.90 - abs(x), 0.060), (x * 4.4, 1.80 - abs(x) * 1.4, 0.400), 0.056, (x * 6, 1, -0.4), SKY, GOLD, 10)
    m.cur_stage = 0
    absolute(m, "jaw")
    m.blend = 0.006
    tube(m, BEAK, [(0, 1.526, -0.092), (0, 1.523, -0.140), (0, 1.522, -0.178)], [0.026, 0.017, 0.005])


def clips(m):
    n = 12
    hero.clips(m, ("tail1",), stride=31, run=50, heavy=0.8)
    # wing(out, sweep): 0 hangs folded on the back, 95 is spread level
    def wings(name, fn, tip):
        f, keys, root = m.actions[name]
        for s, x in (("l", -1), ("r", 1)):
            keys["wing_" + s] = loop(f, n, lambda a, x=x: (0, x * fn(a)[1], x * fn(a)[0]))
            keys["tip_" + s] = loop(f, n, lambda a, x=x: (0, 0, x * tip(a)))
    for name in m.actions:
        wings(name, lambda a: (4, 40), lambda a: -4)
    wings("idle", lambda a: (4 + sinf(a * 2) * 2, 42), lambda a: -4 + sinf(a * 2) * 2)
    wings("walk", lambda a: (7 + sinf(a * 2) * 4, 38), lambda a: -4 + cosf(a * 2) * 3)
    for name in ("run", "charge"):
        wings(name, lambda a: (24 + sinf(a * 2) * 8, 22), lambda a: -8 + cosf(a * 2) * 6)
    z = (0, 0, 0)

    def key(name, k):
        """k: frame, how far the wings are out, how far swept back, and the tip."""
        keys = m.actions[name][1]
        for s, x in (("l", -1), ("r", 1)):
            keys["wing_" + s] = [(f, (0, x * sw, x * o)) for f, o, sw, _ in k]
            keys["tip_" + s] = [(f, (0, 0, x * t)) for f, _, _, t in k]
    end = lambda name: m.actions[name][0]
    key("attack", [(0, 4, 40, -4), (8, 88, 8, 10), (15, 40, 26, -16), (end("attack"), 4, 40, -4)])
    key("attack2", [(0, 4, 40, -4), (6, 60, 20, 6), (11, 95, 0, 0), (end("attack2"), 4, 40, -4)])
    key("special", [(0, 4, 40, -4), (9, 142, -8, 16), (15, 40, 10, -26), (end("special"), 4, 40, -4)])
    if "roar" in m.actions:
        key("roar", [(0, 4, 40, -4), (12, 118, 0, 8), (end("roar") - 8, 112, 0, 6), (end("roar"), 4, 40, -4)])
    key("hurt", [(0, 4, 40, -4), (3, 56, 24, 8), (end("hurt"), 4, 40, -4)])
    # in the air: flat like a glider, legs trailing, arms back
    fly = lambda f, lean, arm: {"hips": loop(f, n, lambda a: (lean, 0, sinf(a) * 2)), "spine": loop(f, n, lambda a: (5, 0, 0)), "chest": loop(f, n, lambda a: (6 + sinf(a) * 1.5, 0, 0)), "head": loop(f, n, lambda a: (-lean * 0.62, 0, 0)),
                                "arm_l": loop(f, n, lambda a: (arm, 0, -24)), "arm_r": loop(f, n, lambda a: (arm, 0, 24)), "fore_l": loop(f, n, lambda a: (-26, 0, 0)), "fore_r": loop(f, n, lambda a: (-26, 0, 0)),
                                "leg_l": loop(f, n, lambda a: (14 + sinf(a) * 3, 0, -3)), "leg_r": loop(f, n, lambda a: (4 - sinf(a) * 3, 0, 3)), "shin_l": loop(f, n, lambda a: (12, 0, 0)), "shin_r": loop(f, n, lambda a: (26, 0, 0)),
                                "foot_l": loop(f, n, lambda a: (44, 0, 0)), "foot_r": loop(f, n, lambda a: (44, 0, 0)), "tail1": loop(f, n, lambda a: (16 + sinf(a) * 5, 0, 0))}
    m.action("glide", 40, fly(40, -62, 20), root=[(0, (0, -0.25, 0)), (40, (0, -0.25, 0))])
    wings("glide", lambda a: (96 + sinf(a) * 4, 0), lambda a: 4 + sinf(a - .1) * 4)
    m.action("jump", 10, fly(10, -26, 10), root=loop(10, n, lambda a: (0, -sinf(a) * 0.07, 0)))
    wings("jump", lambda a: (84 + sinf(a) * 50, 4), lambda a: -cosf(a) * 22)
    m.action("fall", 14, fly(14, -14, -10))
    wings("fall", lambda a: (100 + sinf(a) * 22, 4), lambda a: 6 - cosf(a) * 10)

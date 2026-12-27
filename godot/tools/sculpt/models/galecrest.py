"""Galecrest (original design), re-sculpted: a plump sky bird, white down under a layered blue mantle, with broad feathered
wings, a hooked beak and a swept crest. Stage 1 lengthens the crest, stage 2 grows two streamer tail feathers."""
import math

from mathutils import Vector

import moves
from coat import vane
from k64blend import Model, T, S, RX, RY, RZ, loop, sinf, cosf
from quad import absolute, spike, tube, bez

DOWN = (0.93, 0.94, 0.96)
BLUE = (0.22, 0.48, 0.80)
BLUE_D = (0.09, 0.22, 0.50)
SKY = (0.50, 0.78, 0.94)
GOLD = (0.98, 0.66, 0.20)
BEAK = (0.98, 0.58, 0.14)
BEAK_D = (0.62, 0.30, 0.08)
EYE = (1.0, 0.62, 0.12)


def feather(m, col, tip_col, pts, w, thick=0.22, xf=lambda t: T(0, 0, 0), n=9):
    vane(m, col, tip_col, bez(*pts, n), w * 1.12, lambda t: xf(t).to_3x3() @ Vector((0, 1, 0)))


def build():
    m = Model("galecrest")
    m.TRIS, m.PAINT, m.RAGGED, m.SCALE, m.SKIN = 13000, 0.004, 0.018, 1.2, 0.045
    m.dense = lambda p: 1 + 0.9 * (p[:, 1] > 1.0) * (p[:, 2] < -0.2)
    m.surf = {BEAK: "horn", BEAK_D: "leather", "*": "fur"}
    m.force_clay = True
    m.bone("hips", (0, 0.62, 0.05))
    m.bone("body", (0, 0.72, 0), "hips")
    m.bone("head", (0, 1.08, -0.18), "body")
    m.bone("jaw", (0, 1.10, -0.42), "head")
    m.bone("tail", (0, 0.72, 0.36), "body")
    for s, x in (("l", -1), ("r", 1)):
        m.bone("wing_" + s, (x * 0.26, 0.92, -0.04), "body")
        m.bone("tip_" + s, (x * 0.40, 0.74, 0.12), "wing_" + s)
        m.bone("leg_" + s, (x * 0.13, 0.48, 0.02), "hips")
        m.bone("foot_" + s, (x * 0.14, 0.10, 0.02), "leg_" + s)
    absolute(m, "body")
    m.blend = 0.12
    m.sphere(DOWN, 0.34, T(0, 0.72, -0.02) @ S(0.98, 1.06, 1.05))
    m.sphere(DOWN, 0.25, T(0, 0.98, -0.12) @ S(1, 1, 1))
    m.sphere(BLUE, 0.24, T(0, 0.78, 0.22) @ RX(0.4) @ S(1.05, 0.95, 1.1))
    for r in range(5):  # rows of feathers down the back, like tiles on a roof
        for i in range(7 - (r % 2)):
            a = (i - (3 if r % 2 == 0 else 2.5)) * 0.36
            v = 1.15 - r * 0.42                                        # angle over the back, from the shoulders to the rump
            d = Vector((math.sin(a) * math.cos(v * 0.8), math.sin(v), math.cos(a) * math.cos(v)))
            p = Vector((0, 0.80, 0.16)) + Vector((d.x * 0.29, d.y * 0.27, d.z * 0.30))
            q = p + Vector((d.x * 0.05, -0.10 - 0.02 * r, 0.12 - 0.035 * r))
            e = q + Vector((d.x * 0.02, -0.09, 0.03 - 0.01 * r))
            vane(m, BLUE if (i + r) % 2 else BLUE_D, SKY, [tuple(p - d * 0.012), tuple((p + q) / 2 + d * 0.030), tuple(q + d * 0.016), tuple(e)], 0.062, lambda t, d=d: d + Vector((0, 0.35, 0)))
    m.blend = 0.015
    for i in range(13):  # mantle feathers over the shoulders
        a = (i - 6) * 0.30
        s, c = math.sin(a), math.cos(a)
        feather(m, BLUE if i % 2 else BLUE_D, SKY, ((s * 0.17, 1.13, 0.00 + c * 0.07), (s * 0.36, 1.08, 0.08 + c * 0.22), (s * 0.38, 0.80, 0.08 + c * 0.34)), 0.085, 0.45, lambda t, a=a: RY(a) @ RX(1.1))
    for i in range(7):  # chest tufts
        x = (i - 3) * 0.075
        spike(m, DOWN, (x, 0.98 - abs(x) * 0.3, -0.33 + abs(x) * 0.35), (x * 1.3, 0.76 - abs(x) * 0.2, -0.42 + abs(x) * 0.35), 0.055, bend=(0, 0, -0.03))
    absolute(m, "head")
    m.blend = 0.06
    m.sphere(DOWN, 0.225, T(0, 1.20, -0.22) @ S(1.02, 0.96, 1.02))
    m.sphere(DOWN, 0.11, T(0.11, 1.12, -0.33) @ S(1, 0.85, 0.9))
    m.sphere(DOWN, 0.11, T(-0.11, 1.12, -0.33) @ S(1, 0.85, 0.9))
    m.blend = 0.02
    m.sphere(BLUE, 0.215, T(0, 1.27, -0.15) @ RX(0.25) @ S(0.98, 0.78, 0.98))
    tube(m, BEAK, bez((0, 1.185, -0.40), (0, 1.22, -0.56), (0, 1.07, -0.62), 7), [0.092, 0.088, 0.078, 0.064, 0.048, 0.032, 0.018, 0.006])
    for sx in (-1, 1):
        m.blend = 0.012
        spike(m, BLUE_D, (sx * 0.05, 1.29, -0.415), (sx * 0.24, 1.34, -0.25), 0.036, bend=(sx * 0.02, 0.02, -0.03))
        m.sphere(BEAK_D, 0.012, T(sx * 0.045, 1.215, -0.475))
        m.eye(T(sx * 0.128, 1.225, -0.392) @ RY(-sx * 0.55), 0.058, 0.066, EYE, iris_r=0.86, pupil=(0.52, 0.56), white=(0.96, 0.96, 0.94), depth=0.8, lid=0.2)
    m.blend = 0.01
    for i in range(5):
        x = (i - 2) * 0.05
        feather(m, BLUE, GOLD if i == 2 else SKY, ((x, 1.38, -0.24), (x * 1.8, 1.62 - abs(x), -0.18), (x * 2.6, 1.60 - abs(x) * 1.6, 0.10)), 0.062, 0.4, lambda t: RX(0.6 - 1.4 * t))
    absolute(m, "head", 1)
    for i in range(5):
        x = (i - 2) * 0.06
        feather(m, SKY, GOLD, ((x, 1.38, -0.14), (x * 2.0, 1.78 - abs(x), -0.02), (x * 3.4, 1.72 - abs(x) * 1.4, 0.40)), 0.075, 0.4, lambda t: RX(0.4 - 1.4 * t))
    m.cur_stage = 0
    absolute(m, "jaw")
    m.blend = 0.012
    tube(m, BEAK_D, [(0, 1.125, -0.39), (0, 1.09, -0.48), (0, 1.07, -0.54)], [0.066, 0.045, 0.012])
    for s, sx in (("l", -1), ("r", 1)):
        absolute(m, "wing_" + s)
        m.blend = 0.03
        m.sphere(BLUE, 0.15, T(sx * 0.32, 0.88, 0.02) @ RZ(-sx * 0.25) @ S(0.45, 1.1, 1.3))
        m.blend = 0.01
        for r in range(3):  # small feathers over the shoulder
            for i in range(5):
                z, y = -0.13 + 0.072 * i + 0.03 * (r % 2), 1.03 - 0.075 * r - 0.018 * abs(i - 1.5)
                x = 0.355 + 0.045 * r - 0.012 * (i - 2) ** 2 * 0.6
                vane(m, BLUE_D if (i + r) % 2 else BLUE, SKY, [(sx * (x - 0.03), y, z), (sx * (x + 0.045), y - 0.05, z + 0.02), (sx * (x + 0.05), y - 0.13, z + 0.045)], 0.048, lambda t: Vector((sx, 0.3, 0)))
        for i in range(6):
            feather(m, BLUE if i % 2 else BLUE_D, SKY, ((sx * 0.33, 0.96 - 0.02 * i, -0.12 + 0.05 * i), (sx * 0.45, 0.84 - 0.02 * i, 0.02 + 0.05 * i), (sx * 0.40, 0.66 - 0.01 * i, 0.10 + 0.06 * i)), 0.068, 0.4, lambda t: RZ(sx * 1.2) @ RY(0.3))
        absolute(m, "tip_" + s)
        for i in range(6):
            feather(m, BLUE_D if i % 2 else BLUE, SKY if i % 2 else DOWN, ((sx * 0.37, 0.80 - 0.03 * i, 0.04 + 0.02 * i), (sx * 0.44, 0.66 - 0.03 * i, 0.26 + 0.02 * i), (sx * 0.30, 0.60 - 0.055 * i, 0.58 - 0.045 * i)), 0.058, 0.35, lambda t: RZ(sx * 1.3))
        absolute(m, "leg_" + s)
        m.blend = 0.05
        m.sphere(DOWN, 0.115, T(sx * 0.13, 0.44, 0.02) @ S(1, 1.15, 1.1))
        m.blend = 0.015
        m.limb(BEAK, (sx * 0.135, 0.36, 0.02), (sx * 0.14, 0.09, 0.02), 0.036, 0.030)
        absolute(m, "foot_" + s)
        for a in (-0.55, 0.0, 0.55, math.pi):
            L = 0.17 if a != math.pi else 0.11
            tip = (sx * 0.14 + math.sin(a) * L, 0.022, 0.02 - math.cos(a) * L)
            m.limb(BEAK, (sx * 0.14, 0.07, 0.02), tip, 0.032, 0.022)
            spike(m, BEAK_D, tip, (tip[0] + math.sin(a) * 0.05, 0.004, tip[2] - math.cos(a) * 0.05), 0.02, n=3)
    absolute(m, "tail")
    m.blend = 0.01
    for i in range(7):
        a = (i - 3) * 0.20
        feather(m, BLUE if i % 2 else BLUE_D, DOWN, ((math.sin(a) * 0.08, 0.74, 0.34), (math.sin(a) * 0.32, 0.74, 0.58), (math.sin(a) * 0.52, 0.64 - 0.04 * abs(i - 3), 0.80 - 0.02 * abs(i - 3))), 0.062, 0.3)
    absolute(m, "tail", 2)
    for sx in (-1, 1):
        q = bez((sx * 0.05, 0.76, 0.40), (sx * 0.25, 1.05, 0.95), (sx * 0.38, 0.70, 1.45), 26)
        for k, p in enumerate(q):
            t = k / 26
            m.sphere(SKY if k % 6 < 4 else BLUE, (0.034 if t < 0.8 else 0.034 + 0.062 * math.sin(math.pi * min(0.95, (t - 0.8) * 5))) + 0.006, T(*p) @ S(1, 0.5, 1.2))
    m.cur_stage = 0

    n = 12
    flap = lambda f, amp, base, k=1: {"wing_l": loop(f, n, lambda a: (0, 0, -(base + sinf(a * k) * amp))), "wing_r": loop(f, n, lambda a: (0, 0, base + sinf(a * k) * amp)),
                                      "tip_l": loop(f, n, lambda a: (0, 0, -(base * 0.35 - cosf(a * k) * amp * 0.5))), "tip_r": loop(f, n, lambda a: (0, 0, base * 0.35 - cosf(a * k) * amp * 0.5))}
    m.action("idle", 60, {"head": loop(60, n, lambda a: (sinf(a * 2) * 4, sinf(a) * 16, sinf(a) * 5)), "body": loop(60, n, lambda a: (sinf(a * 2) * 1.5, 0, 0)), "tail": loop(60, n, lambda a: (sinf(a * 2) * 5, 0, 0)), **flap(60, 3, 3, 2)})
    for name, f, amp in (("walk", 20, 30), ("run", 12, 46)):
        m.action(name, f, {"leg_l": loop(f, n, lambda a: (-cosf(a) * amp, 0, 0)), "leg_r": loop(f, n, lambda a: (cosf(a) * amp, 0, 0)), "foot_l": loop(f, n, lambda a: (cosf(a) * amp * 0.6 + 20 * max(0, -sinf(a)), 0, 0)), "foot_r": loop(f, n, lambda a: (-cosf(a) * amp * 0.6 + 20 * max(0, sinf(a)), 0, 0)),
                           "body": loop(f, n, lambda a: (-8, 0, sinf(a) * 5)), "head": loop(f, n, lambda a: (8 + sinf(a * 2) * 8, 0, -sinf(a) * 4)), **flap(f, 10, 16, 2)}, root=loop(f, n, lambda a: (0, abs(sinf(a)) * 0.04, 0)))
    tuck = {"leg_l": loop(10, 4, lambda a: (55, 0, 0)), "leg_r": loop(10, 4, lambda a: (55, 0, 0))}
    m.action("jump", 10, {**flap(10, 48, 78), "body": loop(10, 4, lambda a: (-18, 0, 0)), **tuck}, root=loop(10, n, lambda a: (0, -sinf(a) * 0.06, 0)))
    m.action("fall", 14, {**flap(14, 20, 88), "body": loop(14, 4, lambda a: (-8, 0, 0)), "leg_l": loop(14, 4, lambda a: (25, 0, 0)), "leg_r": loop(14, 4, lambda a: (25, 0, 0))})
    m.action("glide", 40, {**flap(40, 5, 92), "body": loop(40, 4, lambda a: (-32, 0, 0)), "head": loop(40, 4, lambda a: (28, 0, 0)), "leg_l": loop(40, 4, lambda a: (70, 0, 0)), "leg_r": loop(40, 4, lambda a: (70, 0, 0)), "tail": loop(40, n, lambda a: (6 + sinf(a) * 4, 0, 0))})
    m.action("swim", 24, {**flap(24, 6, 14), "leg_l": loop(24, n, lambda a: (-cosf(a) * 40, 0, 0)), "leg_r": loop(24, n, lambda a: (cosf(a) * 40, 0, 0))})
    z = (0, 0, 0)
    m.action("attack", 12, {"body": [(0, z), (3, (12, 0, 0)), (6, (-34, 0, 0)), (12, z)], "head": [(0, z), (3, (-20, 0, 0)), (6, (26, 0, 0)), (12, z)], "jaw": [(0, z), (3, (-24, 0, 0)), (6, z), (12, z)], "wing_l": [(0, z), (3, (0, 0, -70)), (6, (0, 30, -30)), (12, z)], "wing_r": [(0, z), (3, (0, 0, 70)), (6, (0, -30, 30)), (12, z)]}, root=[(0, z), (6, (0, 0.03, -0.15)), (12, z)])
    m.action("special", 16, {"wing_l": [(0, z), (5, (0, 0, -120)), (9, (0, 0, -20)), (16, z)], "wing_r": [(0, z), (5, (0, 0, 120)), (9, (0, 0, 20)), (16, z)], "body": [(0, z), (5, (14, 0, 0)), (9, (-24, 0, 0)), (16, z)]})
    m.action("hurt", 10, {"body": [(0, z), (3, (22, 0, 14)), (10, z)], "wing_l": [(0, z), (3, (0, 0, -60)), (10, z)], "wing_r": [(0, z), (3, (0, 0, 60)), (10, z)]})
    m.action("dodge", 10, {"body": [(0, z), (5, (0, 0, 40)), (10, z)]})
    moves.simple(m)
    return m

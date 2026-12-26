"""Lumisprite (original design), re-sculpted: a small moon-moth sprite, cream fur round a big-eyed face, feathered antennae,
four see-through wings and a lantern of light at the end of its tail. Stage 1 adds a ring of motes, stage 2 a gold ruff."""
import math

import moves
from k64blend import Model, T, S, RX, RY, RZ, loop, sinf, cosf
from quad import absolute, spike, tube, bez

FUR = (0.96, 0.88, 0.70)
FUR_D = (0.66, 0.48, 0.62)
DUSK = (0.40, 0.26, 0.52)
GLOW = (1.0, 0.86, 0.45)
WING = (0.86, 0.80, 1.0)
WING_G = (1.0, 0.88, 0.55)
GOLD = (0.98, 0.70, 0.22)
EYE = (0.45, 0.25, 0.75)
WINGS = ("wing_fl", "wing_fr", "wing_bl", "wing_br")


def build():
    m = Model("lumisprite")
    m.TRIS, m.PAINT, m.RAGGED, m.SCALE, m.SKIN = 9000, 0.003, 0.014, 0.85, 0.035
    m.dense = lambda p: 1 + 0.8 * (p[:, 1] > 0.75)
    m.surf = {"*": "fur"}
    m.force_clay = True
    m.glows(GLOW)
    m.bone("hips", (0, 0.62, 0.05))
    m.bone("body", (0, 0.66, 0), "hips")
    m.bone("head", (0, 0.82, -0.06), "body")
    m.bone("tail", (0, 0.52, 0.08), "body")
    m.bone("tail2", (0, 0.36, 0.24), "tail")
    for s, x in (("l", -1), ("r", 1)):
        m.bone("wing_f" + s, (x * 0.08, 0.76, 0.10), "body")
        m.bone("wing_b" + s, (x * 0.07, 0.64, 0.12), "body")
        m.bone("arm_" + s, (x * 0.13, 0.66, -0.05), "body")
    absolute(m, "body")
    m.blend = 0.06
    m.sphere(FUR, 0.155, T(0, 0.65, 0) @ S(0.95, 1.05, 0.95))
    m.blend = 0.015
    for i in range(13):  # thick ruff
        a = i * 2 * math.pi / 13
        s, c = math.sin(a), math.cos(a)
        spike(m, FUR if i % 2 else FUR_D, (s * 0.09, 0.775, c * 0.09), (s * 0.215, 0.665, c * 0.20), 0.052, bend=(s * 0.03, 0.03, c * 0.03))
    absolute(m, "body", 2)
    for i in range(11):
        a = i * 2 * math.pi / 11
        s, c = math.sin(a), math.cos(a)
        spike(m, GOLD, (s * 0.10, 0.79, c * 0.10), (s * 0.30, 0.76, c * 0.28), 0.045, bend=(s * 0.02, 0.06, c * 0.02))
    m.cur_stage = 0
    absolute(m, "head")
    m.blend = 0.05
    m.sphere(FUR, 0.20, T(0, 0.96, -0.06) @ S(1.08, 0.93, 1.0))
    for sx in (-1, 1):
        m.sphere(FUR, 0.085, T(sx * 0.11, 0.89, -0.17))
        m.blend = 0.01
        m.eye(T(sx * 0.095, 0.965, -0.232) @ RY(-sx * 0.36), 0.068, 0.084, EYE, iris_r=0.93, pupil=(0.6, 0.62), white=(0.95, 0.92, 1.0), depth=0.7, lid=0.1)
        q = bez((sx * 0.07, 1.12, -0.09), (sx * 0.13, 1.36, -0.12), (sx * 0.32, 1.40, -0.16), 10)
        tube(m, DUSK, q, [0.018 - 0.001 * i for i in range(11)])
        for i in range(2, 11):  # feathered antennae
            L = 0.085 * math.sin(math.pi * i / 11.5)
            for d in (-1, 1):
                m.limb(FUR_D, q[i], (q[i][0] + sx * 0.025, q[i][1] + d * L * 0.9, q[i][2] - 0.02), 0.012, 0.006)
        m.blend = 0.05
    m.sphere(DUSK, 0.014, T(0, 0.905, -0.262) @ S(1.3, 0.8, 1))
    for s, sx in (("l", -1), ("r", 1)):
        absolute(m, "arm_" + s)
        m.blend = 0.02
        m.limb(DUSK, (sx * 0.12, 0.66, -0.06), (sx * 0.19, 0.56, -0.14), 0.030, 0.024)
        m.sphere(FUR_D, 0.034, T(sx * 0.195, 0.55, -0.145))
    absolute(m, "tail")
    m.blend = 0.04
    tube(m, FUR_D, [(0, 0.54, 0.04), (0, 0.44, 0.13), (0, 0.37, 0.22)], [0.115, 0.09, 0.07])
    absolute(m, "tail2")
    tube(m, DUSK, [(0, 0.37, 0.22), (0, 0.32, 0.30)], [0.066, 0.052])
    m.force_clay = False
    m.sphere(GLOW, 0.115, T(0, 0.26, 0.38), segs=16, rings=10)
    for i in range(10):  # stage 1: ring of motes
        absolute(m, "head", 1)
        a = i * 2 * math.pi / 10
        m.sphere(GLOW, 0.022 if i % 2 else 0.034, T(math.sin(a) * 0.34, 1.10 + math.cos(a) * 0.30, 0.10), segs=8, rings=6)
    m.cur_stage = 0

    def wing(bone, sx, root, tip, w, col, a):
        absolute(m, bone)
        d = [tip[k] - root[k] for k in range(3)]
        L = math.sqrt(sum(x * x for x in d))
        mid = [root[k] + d[k] * 0.56 for k in range(3)]
        rz = math.atan2(d[1], d[0])
        m.sphere(col, 1.0, T(*mid) @ RZ(rz) @ S(L * 0.52, w, 0.006), segs=20, rings=10, alpha=a)
        m.force_clay = False
        for t in (-0.6, 0.0, 0.6):  # veins
            m.tongue(DUSK, [tuple(root), tuple(mid[k] + (0, w * 0.62 * t, 0)[k] for k in range(3)), tuple(root[k] + d[k] * (1.0 - 0.10 * abs(t)) + (0, w * 0.50 * t, 0)[k] for k in range(3))], [0.010, 0.006, 0.002], sides=6)
        m.sphere(GLOW, 0.030, T(root[0] + d[0] * 0.78, root[1] + d[1] * 0.78, root[2]) @ S(1, 1, 0.3), segs=10, rings=6)
    for s, sx in (("l", -1), ("r", 1)):
        wing("wing_f" + s, sx, (sx * 0.07, 0.76, 0.11), (sx * 0.74, 1.16, 0.16), 0.20, WING, 0.45)
        wing("wing_b" + s, sx, (sx * 0.06, 0.66, 0.12), (sx * 0.54, 0.40, 0.18), 0.15, WING_G, 0.45)
    n = 12

    def flut(f, amp, k=2, base=0):
        d = {}
        for b in WINGS:
            sx = -1 if b[-1] == "l" else 1
            lag = 0.12 if b[5] == "b" else 0
            d[b] = loop(f, n, lambda a, sx=sx, lag=lag: (0, sx * (base + sinf(a * k + lag) * amp), 0))
        return d
    hov = lambda f, h: loop(f, n, lambda a: (0, sinf(a) * h, 0))
    tail = lambda f, b: {"tail": loop(f, n, lambda a: (b + sinf(a) * 8, sinf(a) * 6, 0)), "tail2": loop(f, n, lambda a: (b * 0.6 + sinf(a + 0.2) * 12, 0, 0))}
    m.action("idle", 48, {**flut(48, 32, 4), **tail(48, 0), "head": loop(48, n, lambda a: (sinf(a) * 3, sinf(a) * 8, sinf(a) * 4))}, root=hov(48, 0.05))
    for name, f, amp, lean in (("walk", 24, 40, -14), ("run", 14, 50, -34), ("swim", 24, 30, -10)):
        m.action(name, f, {**flut(f, amp, 2), **tail(f, -lean * 0.8), "body": loop(f, n, lambda a: (lean, 0, 0)), "head": loop(f, n, lambda a: (-lean * 0.7, 0, 0))}, root=hov(f, 0.03))
    m.action("jump", 12, {**flut(12, 58, 2), **tail(12, 25)})
    m.action("fall", 12, {**flut(12, 30, 2), **tail(12, -20)})
    m.action("glide", 24, {**flut(24, 16, 2), **tail(24, 20), "body": loop(24, 4, lambda a: (-12, 0, 0))})
    z = (0, 0, 0)
    m.action("attack", 12, {"body": [(0, z), (3, (16, 0, 0)), (6, (-22, 0, 0)), (12, z)], "arm_l": [(0, z), (3, (-60, 0, 0)), (6, (-100, 0, 0)), (12, z)], "arm_r": [(0, z), (3, (-60, 0, 0)), (6, (-100, 0, 0)), (12, z)], "tail": [(0, z), (6, (-50, 0, 0)), (12, z)]})
    m.action("special", 18, {**flut(18, 60, 3), "hips": [(0, z), (9, (0, 180, 0)), (18, (0, 360, 0))]}, root=[(0, z), (9, (0, 0.14, 0)), (18, z)])
    m.action("hurt", 10, {"body": [(0, z), (3, (24, 0, 16)), (10, z)]})
    m.action("dodge", 10, {"hips": [(0, z), (5, (0, 0, 60)), (10, z)]})
    moves.simple(m)
    return m

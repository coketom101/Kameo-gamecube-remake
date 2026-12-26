"""Auroramane (original design): Frostmaw and Lumisprite fused. A tall snow wolf that carries the northern lights: a mane of
frosted fur, antennae and moth wings of pale light, ribbons of aurora for a tail. Stage 1 crowns it with ice, stage 2 hangs a
ring of stars behind its shoulders."""
import math

from k64blend import Model, T, S, RX, RY, RZ, loop, sinf
from quad import absolute, clips, leg_bones, spike, tube, bez, LEGS
from models.blazecrest import plume

FUR = (0.90, 0.94, 1.00)
FUR_S = (0.62, 0.72, 0.90)
NIGHT = (0.22, 0.26, 0.52)
NIGHT_L = (0.38, 0.44, 0.78)
ICE = (0.60, 0.88, 1.00)
ICE_B = (0.84, 0.97, 1.00)
WING = (0.74, 0.90, 0.98)
GREEN = (0.42, 1.0, 0.72)
TEAL = (0.36, 0.86, 1.0)
VIOLET = (0.80, 0.56, 1.0)
STAR = (1.0, 0.94, 0.66)
NOSE = (0.16, 0.15, 0.26)
CLAW = (0.80, 0.90, 0.96)
EYE = (0.40, 1.0, 0.84)
DARK = (0.04, 0.05, 0.10)


def build():
    m = Model("auroramane")
    m.TRIS, m.PAINT, m.RAGGED, m.SCALE, m.SKIN = 17500, 0.004, 0.022, 1.5, 0.045
    m.dense = lambda p: 1 + 1.0 * (p[:, 2] < -0.62) * (p[:, 1] > 0.8)
    m.surf = {CLAW: "horn", NOSE: "wet", DARK: "eye", WING: "cloth", "*": "fur"}
    m.force_clay = True
    m.glows(GREEN, TEAL, VIOLET, STAR)
    m.bone("hips", (0, 0.92, 0.46))
    m.bone("chest", (0, 0.98, -0.10), "hips")
    m.bone("neck", (0, 1.12, -0.46), "chest")
    m.bone("head", (0, 1.38, -0.70), "neck")
    m.bone("jaw", (0, 1.29, -0.80), "head")
    m.bone("tail1", (0, 0.98, 0.74), "hips")
    m.bone("tail2", (0, 1.10, 1.06), "tail1")
    m.bone("tail3", (0, 1.24, 1.42), "tail2")
    for s, sx in (("l", -1), ("r", 1)):
        m.bone("wing_" + s, (sx * 0.16, 1.24, -0.06), "chest")
    F = ((0.20, 0.92, -0.32), (0.22, 0.52, -0.26), (0.22, 0.13, -0.32))
    B = ((0.19, 0.90, 0.48), (0.23, 0.56, 0.40), (0.23, 0.20, 0.62))
    leg_bones(m, F, B)
    absolute(m, "chest")
    m.blend = 0.12
    m.sphere(FUR, 0.345, T(0, 0.98, -0.22) @ S(0.90, 1.06, 1.08))
    m.sphere(FUR, 0.265, T(0, 0.95, 0.14) @ S(0.90, 0.94, 1.35))
    absolute(m, "hips")
    m.sphere(FUR, 0.290, T(0, 0.94, 0.48) @ S(0.90, 0.98, 1.08))
    for i in range(9):  # a night-blue saddle
        z = -0.36 + i * 0.125
        absolute(m, "chest" if z < 0.26 else "hips")
        m.blend = 0.035
        m.sphere(NIGHT if i % 2 else NIGHT_L, 0.16, T(0, 1.225 - 0.05 * math.sin(max(0, i - 1) * 0.45), z) @ S(1.05, 0.42, 0.80))
    for r in range(2):  # hanging fur along belly and flanks
        for i in range(11):
            for sx in (-1, 1):
                z = -0.40 + i * 0.095
                absolute(m, "chest" if z < 0.26 else "hips")
                m.blend = 0.02
                spike(m, (FUR, FUR_S)[(i + r) % 2], (sx * (0.25 - 0.05 * r), 0.92 - 0.16 * r, z), (sx * (0.29 - 0.08 * r), 0.70 - 0.14 * r + 0.02 * math.sin(i * 2.2), z + 0.11), 0.055, n=4)
    absolute(m, "neck")
    m.blend = 0.08
    m.seg(FUR, (0, 1.02, -0.36), (0, 1.38, -0.66), 0.245, 0.165)
    m.blend = 0.016
    for r in range(5):  # the mane, white in front, night blue behind
        for i in range(13):
            a = (i - 6) * 0.46
            y, z, w = 1.40 - r * 0.090, -0.60 + r * 0.075, 0.165 + r * 0.030
            c = (FUR, FUR_S)[(i + r) % 2] if abs(i - 6) < 4 else (NIGHT, NIGHT_L)[(i + r) % 2]
            s, k = math.sin(a), math.cos(a)
            spike(m, c, (s * w, y, z - k * w * 0.8), (s * (w + 0.13), y - 0.22 + 0.10 * (abs(i - 6) > 3), z - k * (w * 0.8 + 0.06) + 0.10), 0.066, n=5, bend=(s * 0.04, 0.03, -k * 0.04))
    absolute(m, "head")
    m.blend = 0.055
    m.sphere(FUR, 0.205, T(0, 1.44, -0.74) @ S(1.04, 0.94, 1.04))
    m.sphere(FUR, 0.115, T(0, 1.385, -0.93) @ S(0.98, 0.82, 1.35))
    m.blend = 0.02
    m.sphere(NOSE, 0.044, T(0, 1.405, -1.085) @ S(1.2, 0.8, 0.8))
    tube(m, NIGHT, bez((0, 1.62, -0.66), (0, 1.59, -0.84), (0, 1.47, -0.96), 6), [0.045, 0.052, 0.050, 0.044, 0.036, 0.026, 0.012])   # blaze down the brow
    for sx in (-1, 1):
        m.blend = 0.03
        m.sphere(FUR, 0.085, T(sx * 0.130, 1.375, -0.80) @ S(0.9, 0.85, 1.1))
        spike(m, FUR, (sx * 0.150, 1.39, -0.74), (sx * 0.32, 1.27, -0.60), 0.070)
        spike(m, FUR_S, (sx * 0.160, 1.45, -0.70), (sx * 0.35, 1.38, -0.54), 0.062)
        m.blend = 0.014
        pts = bez((sx * 0.105, 1.57, -0.68), (sx * 0.19, 1.74, -0.64), (sx * 0.21, 1.94, -0.52), 8)   # ears
        for i, p in enumerate(pts):
            t = i / 8
            m.sphere(NIGHT if t > 0.6 else FUR, 0.090 * (1 - t) ** 0.65 * (1 + 0.5 * t) + 0.008, T(*p) @ RY(-sx * 0.35) @ S(1, 1.3, 0.42))
        for i, p in enumerate(pts[1:6]):
            m.sphere(VIOLET if False else FUR_S, 0.048 * (1 - i / 8), T(p[0] - sx * 0.007, p[1], p[2] - 0.033) @ RY(-sx * 0.35) @ S(1, 1.3, 0.32))
        tube(m, NIGHT, [(sx * 0.055, 1.500, -0.905), (sx * 0.130, 1.530, -0.875), (sx * 0.200, 1.555, -0.76), (sx * 0.235, 1.590, -0.66)], [0.012, 0.019, 0.017, 0.004])
        e = T(sx * 0.122, 1.462, -0.872) @ RY(-sx * 0.58) @ RZ(-sx * 0.14)
        m.blend = 0.004
        m.sphere(DARK, 0.066, e @ T(0, 0.001, 0.007) @ S(1.16, 0.94, 0.66))
        m.eye(e, 0.062, 0.055, EYE, iris_r=0.86, pupil=(0.46, 0.58), white=(0.90, 0.96, 1.0), depth=0.78)
        # feathered antennae
        q = bez((sx * 0.055, 1.62, -0.78), (sx * 0.12, 1.92, -0.98), (sx * 0.34, 2.10, -0.92), 9)
        m.blend = 0.006
        tube(m, NIGHT_L, q, [0.017 - 0.0012 * i for i in range(10)])
        for i in range(3, 10):
            for u in (-1, 1):
                L = 0.13 * math.sin(math.pi * (i - 2) / 9) + 0.03
                spike(m, FUR, q[i], (q[i][0] + u * L * 0.55, q[i][1] + L * 0.5, q[i][2] + L * 0.6), 0.012, n=3)
    absolute(m, "jaw")
    m.blend = 0.03
    m.sphere(FUR_S, 0.085, T(0, 1.305, -0.91) @ S(0.95, 0.50, 1.45))
    for n in LEGS:
        sx = -1 if n[1] == "l" else 1
        f = n[0] == "f"
        a, b, c = [(sx * q[0], q[1], q[2]) for q in (F if f else B)]
        absolute(m, "leg_" + n)
        m.blend = 0.06
        m.seg(FUR, a, b, 0.145 if f else 0.180, 0.080)
        m.blend = 0.015
        for i in range(5):
            spike(m, FUR_S if i % 2 else FUR, (b[0] + sx * 0.02, b[1] + 0.22 - i * 0.05, b[2] + 0.06), (b[0] + sx * 0.03, b[1] + 0.10 - i * 0.05, b[2] + 0.18), 0.042, n=4)
        absolute(m, "shin_" + n)
        m.blend = 0.03
        m.sphere(FUR, 0.082, T(*b))
        m.seg(NIGHT_L, b, c, 0.075, 0.062)
        absolute(m, "foot_" + n)
        m.seg(NIGHT, c, (c[0], 0.08, c[2] - 0.05), 0.064, 0.068)
        zf = c[2] - 0.10
        m.sphere(NIGHT, 0.108, T(c[0], 0.070, zf) @ S(1.0, 0.68, 1.25))
        m.blend = 0.008
        for t in (-1, 0, 1):
            m.sphere(NIGHT, 0.048, T(c[0] + t * 0.062, 0.050, zf - 0.110 + abs(t) * 0.018))
            spike(m, CLAW, (c[0] + t * 0.062, 0.055, zf - 0.145 + abs(t) * 0.018), (c[0] + t * 0.066, 0.010, zf - 0.215 + abs(t) * 0.018), 0.020, n=3)
    # moth wings of pale light: broad overlapping panes with a dark edge
    for s, sx in (("l", -1), ("r", 1)):
        absolute(m, "wing_" + s)
        fl = lambda p: (sx * p[0], p[1], p[2])
        nrm = (sx * -0.62, 0.62, -0.30)
        for i in range(9):
            t = i / 8
            a = 1.25 - 1.55 * t
            L = 1.02 - 0.42 * t + 0.08 * math.sin(i * 2.1)
            p0 = (0.15, 1.25, -0.06 + 0.10 * t)
            p2 = (0.15 + L * 0.62 * math.cos(a * 0.55), 1.25 + L * math.sin(a) * 0.80 + 0.06, 0.02 + L * (0.40 + 0.35 * t))
            p1 = tuple((p0[k] + p2[k]) / 2 + (0.06, 0.10, 0)[k] for k in range(3))
            m.blend = 0.010
            plume(m, (FUR_S, WING, NIGHT_L if i % 2 else NIGHT), (fl(p0), fl(p1), fl(p2)), 0.235, nrm, 0.10, 10)
        m.force_clay = False
        for i in (1, 4, 7):  # eyespots
            t = i / 8
            a = 1.25 - 1.55 * t
            L = (1.02 - 0.42 * t) * 0.78
            p = (0.15 + L * 0.62 * math.cos(a * 0.55) + 0.02, 1.25 + L * math.sin(a) * 0.80 + 0.10, 0.02 + L * (0.40 + 0.35 * t))
            m.sphere((GREEN, TEAL, VIOLET)[i // 3], 0.052, T(*fl(p)) @ RZ(-sx * 0.78) @ RX(-0.3) @ S(1, 0.42, 1.2))
        m.force_clay = True
    absolute(m, "tail1")
    m.blend = 0.04
    m.seg(FUR, (0, 0.98, 0.72), (0, 1.08, 1.02), 0.090, 0.110)
    absolute(m, "tail2")
    m.blend = 0.015
    for i in range(9):
        a = i * math.tau / 9
        spike(m, (FUR, FUR_S, NIGHT_L)[i % 3], (math.sin(a) * 0.05, 1.06 + math.cos(a) * 0.05, 0.98), (math.sin(a) * 0.17, 1.20 + math.cos(a) * 0.14, 1.36), 0.072, n=5)
    m.force_clay = False
    for i in range(5):  # ribbons of aurora
        x = (i - 2) * 0.085
        q = [(x * (1 + 2.4 * t) + 0.09 * math.sin(t * 7 + i * 1.3), 1.10 + 0.34 * t + 0.16 * math.sin(t * 5 + i * 0.8), 1.06 + 1.10 * t) for t in (k / 11 for k in range(12))]
        for part, bone in ((q[:6], "tail2"), (q[5:], "tail3")):
            absolute(m, bone)
            r = [0.046 * math.sin(math.pi * min(0.97, 0.10 + 0.86 * (k + (0 if bone == "tail2" else 5)) / 11)) + 0.003 for k in range(len(part))]
            m.tongue((GREEN, TEAL, VIOLET, TEAL, GREEN)[i], part, r, sides=6)
    absolute(m, "head")
    m.sphere(STAR, 0.030, T(0, 1.565, -0.925) @ S(0.8, 1.3, 0.6))   # the star on its brow
    for i in range(9):  # stage 1: a crown of ice
        a = (i - 4) * 0.36
        absolute(m, "head", 1)
        s, c = math.sin(a), math.cos(a)
        m.cyl(ICE if i % 2 else ICE_B, 0.038, 0.0, 0.26 + 0.20 * c * (1 if i % 2 == 0 else 0.6), T(s * 0.17, 1.56 + c * 0.055, -0.62) @ RZ(-a * 0.9) @ RX(0.42), segs=5, smooth=False)
    for i in range(10):
        absolute(m, "chest" if i < 6 else "hips", 1)
        sx = -1 if i % 2 else 1
        z = -0.20 + (i // 2) * 0.17
        m.cyl(ICE if i % 3 else ICE_B, 0.050, 0.0, 0.34 - 0.03 * (i // 2), T(sx * 0.11, 1.22 - 0.02 * (i // 2), z) @ RZ(-sx * 0.42) @ RX(0.50), segs=5, smooth=False)
    absolute(m, "chest", 2)  # stage 2: a ring of stars and a veil of light
    c = lambda q, R: (math.sin(q) * R, 1.80 + math.cos(q) * R, 0.24)
    for i in range(12):
        a = i * math.tau / 12
        m.tongue((TEAL, GREEN, VIOLET)[i % 3], [c(a + k * math.tau / 60, 0.74) for k in range(6)], [0.014] * 6, sides=5)
        k = 0.105 if i % 2 == 0 else 0.060
        p = c(a, 0.74)
        for u in range(4):
            q = a + u * math.pi / 2
            m.tongue(STAR, [p, (p[0] + math.sin(q) * k * 0.5, p[1] + math.cos(q) * k * 0.5, p[2]), (p[0] + math.sin(q) * k * 1.6, p[1] + math.cos(q) * k * 1.6, p[2])], [k * 0.34, k * 0.20, 0.001], sides=5)
    m.force_clay = True
    m.cur_stage = 0
    clips(m, ("tail1", "tail2", "tail3"), stride=28, run_stride=46, bob=0.028, run_bob=0.09, jaw="jaw")
    n = 12
    beat = {"run": (16, 14, 2), "glide": (24, 10, 2)}
    f, keys, root = m.actions["jump"]
    legs = {"leg_fl": (-34, 0, 0), "leg_fr": (-26, 0, 0), "shin_fl": (56, 0, 0), "shin_fr": (50, 0, 0), "leg_bl": (46, 0, 0), "leg_br": (52, 0, 0), "shin_bl": (-12, 0, 0), "shin_br": (-12, 0, 0)}
    m.action("glide", 40, {**{b: [(0, v), (40, v)] for b, v in legs.items()}, "hips": loop(40, n, lambda a: (-3, 0, sinf(a) * 3)), "neck": loop(40, n, lambda a: (-10, 0, 0)), "head": loop(40, n, lambda a: (8 + sinf(a) * 3, 0, 0)),
                          "tail1": loop(40, n, lambda a: (sinf(a) * 8, 0, 0)), "tail2": loop(40, n, lambda a: (sinf(a - .1) * 12, 0, 0)), "tail3": loop(40, n, lambda a: (sinf(a - .2) * 14, 0, 0))}, root=loop(40, n, lambda a: (0, sinf(a) * 0.05, 0)))
    for nm in m.actions:
        f, keys, root = m.actions[nm]
        base, amp, k = beat.get(nm, (0, 4, 1))
        for s, sx in (("l", 1), ("r", -1)):
            if nm in ("roar", "special", "attack", "attack2", "attack3"):
                keys["wing_" + s] = [(0, (0, 0, 0)), (int(f * 0.3), (0, 0, sx * -18)), (int(f * 0.55), (0, 0, sx * 34)), (f, (0, 0, 0))]
            elif f >= 16:
                keys["wing_" + s] = loop(f, n, lambda a: (0, sx * sinf(a * k) * amp * 0.5, sx * (base + sinf(a * k) * amp)))
    m.actions["swim"] = m.actions["walk"]
    return m

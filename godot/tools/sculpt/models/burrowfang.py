"""Burrowfang (original design), re-sculpted: a stocky digger with dusty ochre fur, a slate shovel over its snout, jutting
lower fangs and huge amber claws on its forelegs. Stage 1 bristles with quills, stage 2 carries stone plates."""
import math

from k64blend import Model, T, S, RX, RY, RZ, loop, sinf
from quad import absolute, clips, leg_bones, spike, tube, bez, LEGS

FUR = (0.70, 0.50, 0.28)
FUR_L = (0.88, 0.72, 0.48)
SADDLE = (0.36, 0.24, 0.16)
SLATE = (0.40, 0.43, 0.48)
SLATE_L = (0.56, 0.59, 0.62)
CLAW = (0.96, 0.64, 0.22)
CLAW_D = (0.66, 0.36, 0.14)
FANG = (0.92, 0.86, 0.72)
NOSE = (0.26, 0.14, 0.14)
EYE = (1.0, 0.78, 0.18)


def build():
    m = Model("burrowfang")
    m.TRIS, m.PAINT, m.RAGGED, m.SCALE, m.SKIN = 12500, 0.005, 0.035, 1.3, 0.05
    m.dense = lambda p: 1 + 0.8 * (p[:, 2] < -0.55)
    m.surf = {SLATE: "stone", SLATE_L: "stone", CLAW: "horn", CLAW_D: "horn", FANG: "horn", NOSE: "wet", "*": "fur"}
    m.force_clay = True
    m.bone("hips", (0, 0.50, 0.36))
    m.bone("chest", (0, 0.55, -0.08), "hips")
    m.bone("neck", (0, 0.58, -0.46), "chest")
    m.bone("head", (0, 0.60, -0.62), "neck")
    m.bone("jaw", (0, 0.50, -0.66), "head")
    m.bone("tail1", (0, 0.52, 0.66), "hips")
    m.bone("tail2", (0, 0.44, 0.86), "tail1")
    F = ((0.32, 0.52, -0.32), (0.46, 0.34, -0.30), (0.46, 0.13, -0.42))
    B = ((0.26, 0.46, 0.38), (0.36, 0.30, 0.32), (0.36, 0.10, 0.42))
    leg_bones(m, F, B)
    absolute(m, "chest")
    m.blend = 0.14
    m.sphere(FUR, 0.40, T(0, 0.58, -0.22) @ S(1.10, 0.88, 1.0))
    m.sphere(FUR, 0.38, T(0, 0.55, 0.08) @ S(1.06, 0.86, 1.05))
    m.blend = 0.07
    m.sphere(FUR_L, 0.32, T(0, 0.40, -0.12) @ S(1.05, 0.62, 1.4))
    m.sphere(SADDLE, 0.36, T(0, 0.70, 0.02) @ S(0.98, 0.62, 1.25))
    absolute(m, "hips")
    m.blend = 0.12
    m.sphere(FUR, 0.35, T(0, 0.50, 0.40) @ S(1.08, 0.88, 1.0))
    m.sphere(SADDLE, 0.27, T(0, 0.64, 0.42) @ S(1.0, 0.66, 1.1))
    m.blend = 0.03
    for i in range(16):  # shaggy skirt of fur
        a = i * 0.42
        for sx in (-1, 1):
            z = -0.42 + i * 0.064
            absolute(m, "chest" if z < 0.2 else "hips")
            spike(m, FUR if i % 3 else FUR_L, (sx * 0.37, 0.48 + 0.04 * math.sin(a * 3), z), (sx * (0.43 + 0.02 * math.sin(a * 5)), 0.27, z + 0.09), 0.055, n=4)
    absolute(m, "neck")
    m.blend = 0.10
    m.sphere(FUR, 0.30, T(0, 0.60, -0.46) @ S(1.08, 0.92, 0.95))
    absolute(m, "head")
    m.blend = 0.07
    m.sphere(FUR, 0.255, T(0, 0.62, -0.68) @ S(1.10, 0.88, 1.0))
    m.sphere(FUR_L, 0.17, T(0, 0.55, -0.86) @ S(1.12, 0.72, 1.1))
    m.blend = 0.02
    m.sphere(NOSE, 0.068, T(0, 0.575, -1.045) @ S(1.25, 0.8, 0.8))
    # the shovel: overlapping slates running down to a blunt edge past the nose
    for i, (y, z, w, tilt) in enumerate(((0.838, -0.62, 0.095, 0.12), (0.805, -0.76, 0.105, 0.34), (0.735, -0.89, 0.130, 0.56), (0.645, -1.01, 0.170, 0.74))):
        m.blend = 0.015
        m.box(SLATE_L if i % 2 else SLATE, (w, 0.034, 0.115), T(0, y, z) @ RX(-tilt))
        m.sphere(SLATE, 0.10, T(0, y + 0.01, z - 0.03) @ RX(-tilt) @ S(0.45, 0.42, 1.1))
    for sx in (-1, 1):
        m.blend = 0.03
        m.sphere(FUR_L, 0.10, T(sx * 0.17, 0.53, -0.76) @ S(0.9, 0.9, 1.1))    # cheek
        m.sphere(FUR, 0.10, T(sx * 0.23, 0.79, -0.52) @ RZ(-sx * 0.6) @ S(0.95, 1.05, 0.5))   # ear
        m.sphere(NOSE, 0.062, T(sx * 0.235, 0.795, -0.555) @ RZ(-sx * 0.6) @ S(0.9, 1.0, 0.35))
        e = T(sx * 0.178, 0.695, -0.845) @ RY(-sx * 0.62)
        m.blend = 0.01
        m.sphere(SADDLE, 0.072, e @ T(0, 0, 0.02) @ S(1.2, 1.0, 0.7))
        m.eye(e, 0.056, 0.056, EYE, iris_r=0.80, pupil=(0.46, 0.54), white=(0.95, 0.90, 0.80), depth=0.85, lid=0.30)
    absolute(m, "jaw")
    m.blend = 0.04
    m.sphere(FUR_L, 0.16, T(0, 0.475, -0.82) @ S(1.10, 0.50, 1.15))
    for sx in (-1, 1):
        m.blend = 0.012
        spike(m, FANG, (sx * 0.105, 0.49, -0.945), (sx * 0.155, 0.70, -1.045), 0.046, bend=(sx * 0.03, -0.03, -0.03))
    for n in LEGS:
        sx = -1 if n[1] == "l" else 1
        f = n[0] == "f"
        a, b, c = [(sx * q[0], q[1], q[2]) for q in (F if f else B)]
        absolute(m, "leg_" + n)
        m.blend = 0.08
        m.sphere(FUR, 0.21 if f else 0.20, T(*a) @ S(0.85, 1.1, 1.05))
        m.limb(FUR, a, b, 0.17 if f else 0.15, 0.13 if f else 0.10)
        absolute(m, "shin_" + n)
        m.blend = 0.05
        m.limb(SADDLE, b, c, 0.135 if f else 0.10, 0.125 if f else 0.085)
        absolute(m, "foot_" + n)
        m.blend = 0.03
        m.sphere(SADDLE, 0.15 if f else 0.105, T(c[0], c[1] - 0.02, c[2] - 0.03) @ S(1.1, 0.62, 1.15))
        m.blend = 0.01
        for t in range(-1, 3) if f else (-1, 0, 1):
            o = (t - 0.5) * 0.085 if f else t * 0.06
            L = (0.36 - 0.05 * abs(t - 0.5)) if f else 0.11
            p = (c[0] + o, c[1] - 0.01, c[2] - (0.13 if f else 0.09))
            if f:
                q = bez(p, (p[0] + o * 0.35, p[1] + 0.10, p[2] - L * 0.6), (p[0] + o * 0.6, 0.015, p[2] - L), 6)
                tube(m, CLAW, q, [0.052, 0.052, 0.048, 0.041, 0.031, 0.019, 0.006])
                m.sphere(CLAW_D, 0.056, T(*p))
            else:
                spike(m, CLAW, p, (p[0], 0.012, p[2] - L), 0.028, n=4)
    absolute(m, "tail1")
    m.blend = 0.05
    m.limb(SADDLE, (0, 0.52, 0.66), (0, 0.45, 0.86), 0.12, 0.085)
    absolute(m, "tail2")
    m.limb(FUR, (0, 0.45, 0.86), (0, 0.40, 1.06), 0.085, 0.03)
    for i in range(22):  # stage 1: quills
        t = i / 21
        z = -0.34 + (i // 3) * 0.125
        x = (i % 3 - 1) * 0.15
        absolute(m, "chest" if z < 0.24 else "hips", 1)
        m.blend = 0.01
        y = 0.90 - 0.16 * abs(z - 0.02) ** 1.6 - abs(x) * 0.28
        spike(m, FUR_L if i % 2 else SADDLE, (x, y - 0.03, z), (x * 1.7, y + 0.24, z + 0.23), 0.034, n=4)
    for i in range(5):  # stage 2: stone plates
        z = -0.34 + i * 0.19
        absolute(m, "chest" if z < 0.24 else "hips", 2)
        m.blend = 0.015
        y = 0.94 - 0.15 * abs(z) ** 1.6
        m.sphere(SLATE if i % 2 else SLATE_L, 1.0, T(0, y, z) @ RX(0.34) @ S(0.30 - 0.02 * i, 0.075, 0.16))
        for sx in (-1, 1):
            m.sphere(SLATE_L if i % 2 else SLATE, 1.0, T(sx * 0.29, y - 0.15, z + 0.03) @ RZ(-sx * 0.9) @ RX(0.3) @ S(0.17, 0.062, 0.135))
            spike(m, CLAW, (sx * 0.33, y - 0.10, z), (sx * 0.55, y + 0.05, z + 0.08), 0.045, n=4)
    m.cur_stage = 0

    def dig(m):
        n = 12
        z = (0, 0, 0)
        d = {"hips": loop(16, n, lambda a: (-10, sinf(a) * 5, 0)), "chest": loop(16, n, lambda a: (-16, -sinf(a) * 7, 0)), "neck": loop(16, n, lambda a: (-14, 0, 0)), "head": loop(16, n, lambda a: (-14 + sinf(a * 2) * 5, 0, 0)),
             "tail1": loop(16, n, lambda a: (24, sinf(a * 2) * 22, 0))}
        for l, s in (("fl", 1), ("fr", -1)):
            d["leg_" + l] = loop(16, n, lambda a, s=s: (-35 + s * sinf(a) * 48, 0, 0))
            d["shin_" + l] = loop(16, n, lambda a, s=s: (25 - s * sinf(a + .15) * 30, 0, 0))
        m.action("charge", 16, d)
    clips(m, ("tail1", "tail2"), stride=24, run_stride=38, bob=0.022, run_bob=0.055, jaw="jaw", extra=dig)
    return m

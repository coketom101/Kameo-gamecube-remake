"""Forgefang (original design): Magmaback and Burrowfang fused. A digging furnace: a low, broad beast with obsidian shovel claws,
a slate snout and a back of cracked basalt with the melt showing through. Two vents smoke on its shoulders. Stage 1 raises a
ridge of glowing quills, stage 2 opens a crater on its back."""
import math

from k64blend import Model, T, S, RX, RY, RZ
from quad import absolute, clips, leg_bones, spike, tube, bez, LEGS

FUR = (0.30, 0.15, 0.10)
FUR_D = (0.14, 0.08, 0.07)
FUR_L = (0.62, 0.34, 0.18)
ROCK = (0.20, 0.17, 0.18)
ROCK_L = (0.36, 0.31, 0.31)
OBS = (0.10, 0.08, 0.12)
OBS_L = (0.34, 0.26, 0.34)
FANG = (0.96, 0.86, 0.66)
NOSE = (0.12, 0.08, 0.08)
LAVA = (1.0, 0.46, 0.08)
LAVA_L = (1.0, 0.78, 0.26)
EYE = (1.0, 0.72, 0.16)
DARK = (0.05, 0.03, 0.03)


def hide(a, z, lift=0.0):
    """A point on the skin of the back: a = angle from the spine, z = along the body."""
    best = (0, (0, 0))
    for cy, cz, rx, ry, rz in ((0.82, -0.28, 0.616, 0.495, 0.54), (0.74, 0.12, 0.515, 0.412, 0.515), (0.66, 0.52, 0.473, 0.396, 0.45), (0.82, -0.60, 0.443, 0.377, 0.39)):
        k = math.sqrt(max(0.0, 1 - ((z - cz) / rz) ** 2))
        x, y = math.sin(a) * (rx * k + lift), cy + math.cos(a) * (ry * k + lift)
        r = math.hypot(x, y - 0.70)
        if k and r > best[0]:
            best = (r, (x, y))
    return best[1][0], best[1][1], z


def build():
    m = Model("forgefang")
    m.TRIS, m.PAINT, m.RAGGED, m.SCALE, m.SKIN = 17500, 0.005, 0.03, 1.7, 0.05
    m.dense = lambda p: 1 + 0.9 * (p[:, 2] < -0.72)
    m.surf = {ROCK: "stone", ROCK_L: "stone", OBS: "horn", OBS_L: "horn", FANG: "horn", NOSE: "wet", DARK: "eye", "*": "fur"}
    m.force_clay = True
    m.glows(LAVA, LAVA_L)
    m.bone("hips", (0, 0.66, 0.46))
    m.bone("chest", (0, 0.76, -0.10), "hips")
    m.bone("neck", (0, 0.80, -0.60), "chest")
    m.bone("head", (0, 0.82, -0.82), "neck")
    m.bone("jaw", (0, 0.68, -0.90), "head")
    m.bone("tail1", (0, 0.68, 0.86), "hips")
    m.bone("tail2", (0, 0.56, 1.12), "tail1")
    F = ((0.44, 0.74, -0.42), (0.64, 0.46, -0.40), (0.64, 0.17, -0.54))
    B = ((0.33, 0.62, 0.50), (0.46, 0.40, 0.42), (0.46, 0.13, 0.54))
    leg_bones(m, F, B)
    absolute(m, "chest")
    m.blend = 0.15
    m.sphere(FUR, 0.55, T(0, 0.82, -0.28) @ S(1.12, 0.90, 0.98))
    m.sphere(FUR, 0.49, T(0, 0.74, 0.12) @ S(1.05, 0.84, 1.05))
    m.blend = 0.07
    m.sphere(FUR_L, 0.42, T(0, 0.54, -0.16) @ S(1.04, 0.62, 1.4))
    absolute(m, "hips")
    m.blend = 0.13
    m.sphere(FUR, 0.45, T(0, 0.66, 0.52) @ S(1.05, 0.88, 1.0))
    # basalt plates in rows over the back, with gaps the melt shines through
    for r in range(7):
        z = -0.66 + r * 0.22
        for i in range(5):
            a = (i - 2) * 0.52 + (0.13 if r % 2 else -0.05)
            absolute(m, "chest" if z < 0.28 else "hips")
            m.blend = 0.012
            k = 0.20 + 0.025 * math.sin(r * 2.3 + i * 1.7)
            m.sphere(ROCK_L if (r + i) % 3 == 0 else ROCK, 1.0, T(*hide(a, z, 0.035)) @ RZ(-a) @ RX(0.16) @ S(k * 0.92, 0.085, k * 0.72))
    for i in range(15):  # shaggy skirt
        for sx in (-1, 1):
            z = -0.62 + i * 0.094
            absolute(m, "chest" if z < 0.26 else "hips")
            m.blend = 0.03
            spike(m, (FUR, FUR_L, FUR_D)[i % 3], (sx * 0.52, 0.66, z), (sx * (0.60 + 0.02 * math.sin(i * 2)), 0.36 - 0.03 * math.sin(i * 3.1), z + 0.12), 0.075, n=4)
    absolute(m, "neck")
    m.blend = 0.11
    m.sphere(FUR, 0.41, T(0, 0.82, -0.60) @ S(1.08, 0.92, 0.95))
    m.blend = 0.02
    for i in range(15):  # collar of singed fur
        a = (i - 7) * 0.40
        s, c = math.sin(a), math.cos(a)
        spike(m, (FUR_L, FUR, FUR_D)[i % 3], (s * 0.36, 0.80 - c * 0.30, -0.74), (s * 0.56, 0.74 - c * 0.52, -0.54), 0.085, n=4)
    absolute(m, "head")
    m.blend = 0.08
    m.sphere(FUR, 0.335, T(0, 0.86, -0.94) @ S(1.10, 0.88, 1.0))
    m.sphere(FUR_L, 0.225, T(0, 0.75, -1.18) @ S(1.12, 0.74, 1.12))
    m.blend = 0.02
    m.sphere(NOSE, 0.086, T(0, 0.765, -1.435) @ S(1.25, 0.8, 0.8))
    for i, (y, z, w, tilt) in enumerate(((1.155, -0.86, 0.13, 0.10), (1.115, -1.04, 0.145, 0.32), (1.020, -1.21, 0.175, 0.54), (0.900, -1.365, 0.215, 0.70))):   # shovel
        m.blend = 0.015
        m.box(ROCK_L if i % 2 else ROCK, (w, 0.046, 0.150), T(0, y, z) @ RX(-tilt))
    for sx in (-1, 1):
        m.blend = 0.03
        m.sphere(FUR_L, 0.13, T(sx * 0.225, 0.72, -1.04) @ S(0.9, 0.9, 1.1))
        # ears, then a pair of short swept horns
        m.sphere(FUR, 0.125, T(sx * 0.315, 1.05, -0.70) @ RZ(-sx * 0.75) @ S(0.95, 1.05, 0.5))
        m.sphere(FUR_D, 0.075, T(sx * 0.320, 1.055, -0.745) @ RZ(-sx * 0.75) @ S(0.9, 1.0, 0.35))
        m.blend = 0.02
        tube(m, OBS, bez((sx * 0.20, 1.10, -0.86), (sx * 0.40, 1.34, -0.80), (sx * 0.36, 1.50, -0.46), 8), [0.085, 0.082, 0.077, 0.070, 0.060, 0.048, 0.034, 0.019, 0.005])
        for k in range(3):
            q = bez((sx * 0.20, 1.10, -0.86), (sx * 0.40, 1.34, -0.80), (sx * 0.36, 1.50, -0.46), 8)[k + 1]
            m.sphere(OBS_L, 0.090 - 0.008 * k, T(*q) @ RX(-0.9 + k * 0.3) @ S(1, 0.16, 1))
        m.blend = 0.03
        m.sphere(ROCK, 0.115, T(sx * 0.215, 1.035, -1.10) @ RZ(-sx * 0.32) @ RY(sx * 0.3) @ RX(-0.35) @ S(1.15, 0.36, 0.85))   # heavy brow
        e = T(sx * 0.232, 0.940, -1.150) @ RY(-sx * 0.64)
        m.blend = 0.01
        m.sphere(DARK, 0.088, e @ T(0, 0, 0.024) @ S(1.18, 0.95, 0.66))
        m.eye(e, 0.070, 0.066, EYE, iris_r=0.82, pupil=(0.42, 0.56), slit=True, white=(1.0, 0.90, 0.66), depth=0.85, lid=0.34)
    absolute(m, "jaw")
    m.blend = 0.04
    m.sphere(FUR_L, 0.215, T(0, 0.635, -1.12) @ S(1.10, 0.52, 1.18))
    for sx in (-1, 1):
        m.blend = 0.012
        spike(m, FANG, (sx * 0.145, 0.66, -1.29), (sx * 0.225, 0.98, -1.42), 0.062, bend=(sx * 0.04, -0.04, -0.04))
        spike(m, FANG, (sx * 0.190, 0.66, -1.18), (sx * 0.260, 0.83, -1.24), 0.040, bend=(sx * 0.02, -0.02, 0))
    for n in LEGS:
        sx = -1 if n[1] == "l" else 1
        f = n[0] == "f"
        a, b, c = [(sx * q[0], q[1], q[2]) for q in (F if f else B)]
        absolute(m, "leg_" + n)
        m.blend = 0.09
        m.sphere(FUR, 0.29 if f else 0.27, T(*a) @ S(0.86, 1.1, 1.05))
        m.limb(FUR, a, b, 0.235 if f else 0.20, 0.180 if f else 0.135)
        if f:
            m.blend = 0.015
            for i in range(3):  # pauldrons
                m.sphere(ROCK_L if i == 1 else ROCK, 1.0, T(sx * (0.60 + 0.06 * i), 0.98 - 0.15 * i, -0.44) @ RZ(-sx * (0.75 + 0.22 * i)) @ S(0.22 - 0.02 * i, 0.075, 0.23 - 0.02 * i))
        absolute(m, "shin_" + n)
        m.blend = 0.05
        m.limb(FUR_D, b, c, 0.185 if f else 0.135, 0.175 if f else 0.115)
        if f:
            m.blend = 0.015
            for i in range(2):
                m.sphere(ROCK if i else ROCK_L, 1.0, T(b[0] + sx * 0.05, b[1] - 0.02 - i * 0.14, b[2] - 0.13) @ RX(0.25) @ S(0.17, 0.10, 0.075))
        absolute(m, "foot_" + n)
        m.blend = 0.03
        m.sphere(FUR_D, 0.21 if f else 0.14, T(c[0], c[1] - 0.03, c[2] - 0.03) @ S(1.1, 0.62, 1.15))
        m.blend = 0.01
        for t in range(-1, 3) if f else (-1, 0, 1):
            o = (t - 0.5) * 0.118 if f else t * 0.08
            L = (0.50 - 0.06 * abs(t - 0.5)) if f else 0.15
            p = (c[0] + o, c[1] - 0.02, c[2] - (0.18 if f else 0.12))
            if f:
                q = bez(p, (p[0] + o * 0.35, p[1] + 0.15, p[2] - L * 0.6), (p[0] + o * 0.6, 0.015, p[2] - L), 6)
                tube(m, OBS, q, [0.074, 0.074, 0.068, 0.058, 0.044, 0.027, 0.007])
                m.sphere(OBS_L, 0.079, T(*p))
            else:
                spike(m, OBS, p, (p[0], 0.012, p[2] - L), 0.040, n=4)
    tp = bez((0, 0.68, 0.84), (0, 0.66, 1.18), (0, 0.44, 1.42), 6)
    for i in range(6):
        absolute(m, "tail1" if i < 3 else "tail2")
        m.blend = 0.04
        r = 0.175 - 0.020 * i
        m.seg(FUR, tp[i], tp[i + 1], r, r - 0.02)
        m.blend = 0.012
        m.sphere(ROCK if i % 2 else ROCK_L, 1.0, T(tp[i][0], tp[i][1] + r * 0.75, tp[i][2] + 0.03) @ RX(0.35) @ S(r * 0.95, 0.055, 0.12))
    absolute(m, "tail2")
    m.sphere(ROCK, 0.115, T(0, 0.44, 1.44) @ S(1.1, 0.9, 1.2))
    for sx in (-1, 1):  # the two vents, always smoking
        absolute(m, "chest")
        m.blend = 0.03
        base = (sx * 0.30, 1.18, -0.34)
        tip = (sx * 0.43, 1.52, -0.24)
        m.limb(ROCK, base, tip, 0.185, 0.105)
        m.blend = 0.010
        for k in range(6):
            q = k * math.tau / 6
            m.sphere(ROCK_L if k % 2 else ROCK, 0.060, T(tip[0] + math.sin(q) * 0.092, tip[1] + 0.01, tip[2] + math.cos(q) * 0.092) @ S(1, 1.1, 1))
    m.force_clay = False

    def flame(p, h, r, lean, stage=0, bone="chest"):
        absolute(m, bone, stage)
        q = bez(p, (p[0] + lean[0] * 0.2, p[1] + h * 0.55, p[2] + lean[1] * 0.2), (p[0] + lean[0], p[1] + h, p[2] + lean[1]), 7)
        m.tongue(LAVA, [q[0]] + q, [0.002] + [1.25 * r * (0.45 + 1.1 * t) * (1 - t) ** 0.75 + 0.001 for t in (i / 7 for i in range(8))])
    for sx in (-1, 1):
        flame((sx * 0.43, 1.50, -0.24), 0.36, 0.070, (sx * 0.06, 0.18))
        flame((sx * 0.40, 1.50, -0.26), 0.24, 0.050, (sx * -0.04, 0.12))
    flame((0, 0.48, 1.46), 0.30, 0.070, (0, 0.20), 0, "tail2")
    for r in range(6):  # molten seams between the plates
        z = -0.55 + r * 0.22
        absolute(m, "chest" if z < 0.28 else "hips")
        q = []
        for i in range(11):
            a = (i - 5) * 0.24
            q.append(hide(a, z + 0.030 * (-1) ** i, 0.045))
        m.tongue(LAVA_L if r % 2 else LAVA, q, [0.006] + [0.030] * 9 + [0.006], sides=5)
    m.force_clay = True
    for i in range(18):  # stage 1: glowing quills
        row, x = i // 3, (i % 3 - 1) * 0.24
        z = -0.42 + row * 0.20
        absolute(m, "chest" if z < 0.28 else "hips", 1)
        m.blend = 0.01
        y = hide(x * 1.9, z, 0.06)[1]
        b, t = (x, y - 0.05, z), (x * 1.8, y + 0.36, z + 0.28)
        spike(m, OBS, b, t, 0.056, n=4)
        m.force_clay = False
        q = [tuple(b[k] + (t[k] - b[k]) * u for k in range(3)) for u in (0.62, 0.80, 0.95, 1.10)]
        m.tongue(LAVA_L, q, [0.030, 0.026, 0.016, 0.001], sides=5)
        m.force_clay = True
    absolute(m, "chest", 2)  # stage 2: a crater with a crown of basalt
    for k in range(9):
        q = k * math.tau / 9
        m.blend = 0.03
        b = (math.sin(q) * 0.33, 1.14, 0.10 + math.cos(q) * 0.33)
        spike(m, ROCK_L if k % 2 else ROCK, b, (math.sin(q) * 0.30, 1.60 + 0.10 * (k % 3), 0.12 + math.cos(q) * 0.30), 0.165, n=4, bend=(math.sin(q) * 0.08, 0, math.cos(q) * 0.08))
    for k in range(5):
        q = k * math.tau / 5
        m.force_clay = False
        flame((math.sin(q) * 0.12, 1.42, 0.10 + math.cos(q) * 0.12), 0.58 + 0.08 * (k % 2), 0.115, (math.sin(q) * 0.16, 0.12 + math.cos(q) * 0.14), 2)
        m.force_clay = True
    m.cur_stage = 0
    clips(m, ("tail1", "tail2"), stride=20, run_stride=34, bob=0.025, run_bob=0.065, heavy=True, jaw="jaw")
    return m

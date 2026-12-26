"""Karstback (original design): an ancient cave tortoise whose shell is a cracked geode. Stone outside, a crown of crystal
where it has split open, a beaked face, moss and pale fungus on its shoulders. It rolls itself up to charge."""
import math

from k64blend import Model, T, S, RX, RY, RZ, loop, sinf
from quad import absolute, clips, leg_bones, spike, tube, bez, LEGS

SKIN = (0.42, 0.50, 0.50)
SKIN_D = (0.25, 0.31, 0.35)
SKIN_L = (0.66, 0.72, 0.64)
STONE = (0.44, 0.42, 0.44)
STONE_L = (0.62, 0.59, 0.56)
STONE_D = (0.27, 0.26, 0.31)
BEAK = (0.84, 0.74, 0.54)
CLAW = (0.30, 0.28, 0.30)
MOSS = (0.24, 0.56, 0.44)
CRYST = (0.40, 0.90, 1.0)
CRYST_B = (0.72, 0.52, 1.0)
EYE = (0.45, 1.0, 0.85)


def build():
    m = Model("karstback").glows(CRYST, CRYST_B)
    m.TRIS, m.PAINT, m.RAGGED, m.SCALE, m.SKIN = 16000, 0.004, 0.03, 2.0, 0.06
    m.dense = lambda p: 1 + 0.9 * (p[:, 2] < -0.95)
    m.surf = {STONE: "stone", STONE_L: "stone", STONE_D: "stone", BEAK: "horn", CLAW: "horn", MOSS: "fur", "*": "leather"}
    m.force_clay = True
    m.bone("hips", (0, 0.80, 0.52))
    m.bone("chest", (0, 0.86, -0.02), "hips")
    m.bone("neck", (0, 0.82, -0.86), "chest")
    m.bone("head", (0, 0.92, -1.22), "neck")
    m.bone("jaw", (0, 0.82, -1.26), "head")
    m.bone("tail1", (0, 0.62, 1.02), "hips")
    m.bone("tail2", (0, 0.50, 1.26), "tail1")
    F = ((0.58, 0.72, -0.56), (0.76, 0.46, -0.58), (0.76, 0.16, -0.66))
    B = ((0.54, 0.66, 0.60), (0.70, 0.42, 0.56), (0.70, 0.16, 0.68))
    leg_bones(m, F, B)
    # body under the shell
    absolute(m, "chest")
    m.blend = 0.12
    m.sphere(SKIN_L, 0.76, T(0, 0.66, 0.02) @ S(0.98, 0.42, 1.18))
    m.sphere(SKIN, 0.40, T(0, 0.74, -0.72) @ S(1.25, 0.72, 0.8))
    # shell: a dome of worn plates
    m.blend = 0.05
    m.sphere(STONE_D, 0.94, T(0, 0.86, 0.06) @ S(1.0, 0.86, 1.12))
    rows = ((0.30, 6, 0.40), (0.72, 10, 0.36), (1.12, 13, 0.31))
    for r, (lat, n, size) in enumerate(rows):
        for i in range(n):
            a = i * math.tau / n + r * 0.3
            if r == 0 and i in (0, 1):
                continue   # where the shell has split
            d = (math.sin(lat) * math.sin(a), math.cos(lat), math.sin(lat) * math.cos(a))
            p = (d[0] * 0.95, 0.86 + d[1] * 0.81, 0.06 + d[2] * 1.06)
            m.blend = 0.02
            m.box((STONE, STONE_L, STONE)[(i + r) % 3], (size * 0.50, 0.085, size * 0.50), T(*p) @ RY(a) @ RX(lat) @ RY(0.3 * ((i * 7) % 5 - 2) * 0.4))
            m.sphere(STONE_L, size * 0.24, T(p[0] * 1.035, 0.86 + d[1] * 0.86, 0.06 + d[2] * 1.10) @ S(1, 1, 1))
            if (i * 3 + r) % 4 == 0:
                m.blend = 0.04
                m.sphere(MOSS, 0.15, T(p[0] * 1.03, p[1] + 0.07, p[2] * 1.02) @ RY(a) @ RX(lat) @ S(1.2, 0.35, 1.0))
    for i in range(18):  # rim
        a = i * math.tau / 18
        m.blend = 0.02
        m.sphere(STONE_L if i % 2 else STONE, 0.20, T(math.sin(a) * 1.0, 0.62 + 0.06 * math.cos(a), 0.06 + math.cos(a) * 1.13) @ RY(a) @ S(1.0, 0.55, 0.85))
    # the split: a crown of crystal
    m.force_clay = False
    for i in range(13):
        a, o = i * 2.4, 0.075 * i ** 0.75
        x, z = 0.12 + math.sin(a) * o, 0.16 + math.cos(a) * o * 1.2
        h = 0.62 - 0.030 * i + 0.10 * (i % 3)
        m.cyl(CRYST_B if i % 4 == 1 else CRYST, 0.105 - 0.003 * i, 0.0, h, T(x, 1.50 - 0.25 * o, z) @ RZ(-(x - 0.12) * 1.5) @ RX((z - 0.16) * 1.4), segs=6, smooth=False)
    m.force_clay = True
    for i in range(16):  # stage 1: crystals along the rim and shoulders
        a = i * math.tau / 16 + 0.2
        absolute(m, "chest", 1)
        m.force_clay = False
        m.cyl(CRYST if i % 3 else CRYST_B, 0.075, 0.0, 0.34 + 0.10 * (i % 2), T(math.sin(a) * 0.98, 0.78, 0.06 + math.cos(a) * 1.10) @ RY(a) @ RX(1.05), segs=6, smooth=False)
        m.force_clay = True
    for i in range(9):  # stage 2: tall spires
        a, o = i * 2.4 + 1, 0.30 + 0.045 * i
        absolute(m, "chest", 2)
        m.force_clay = False
        x, z = math.sin(a) * o, 0.06 + math.cos(a) * o * 1.2
        m.cyl(CRYST_B if i % 3 == 0 else CRYST, 0.145, 0.0, 1.15 - 0.05 * i, T(x, 1.46 - 0.30 * o, z) @ RZ(-x * 1.1) @ RX((z - 0.06) * 1.0), segs=6, smooth=False)
        m.force_clay = True
    m.cur_stage = 0
    absolute(m, "neck")
    m.blend = 0.08
    m.limb(SKIN, (0, 0.76, -0.84), (0, 0.90, -1.18), 0.30, 0.235)
    for i in range(4):  # folds
        m.blend = 0.03
        m.sphere(SKIN_D, 0.29 - 0.012 * i, T(0, 0.775 + 0.036 * i, -0.90 - 0.085 * i) @ RX(-0.4) @ S(1.02, 1.0, 0.16))
    absolute(m, "head")
    m.blend = 0.07
    m.sphere(SKIN, 0.265, T(0, 0.97, -1.32) @ S(1.05, 0.86, 1.1))
    m.sphere(SKIN, 0.20, T(0, 0.90, -1.52) @ S(1.02, 0.78, 1.0))
    m.blend = 0.025
    m.sphere(BEAK, 0.165, T(0, 0.915, -1.645) @ S(1.0, 0.85, 0.85))
    spike(m, BEAK, (0, 0.90, -1.735), (0, 0.72, -1.80), 0.085, bend=(0, 0.02, -0.05))
    m.sphere(SKIN_D, 0.17, T(0, 0.80, -1.50) @ S(1.02, 0.10, 1.2))
    for i, (y, z, s) in enumerate(((1.185, -1.22, 0.17), (1.165, -1.38, 0.14), (1.09, -1.53, 0.10))):   # stone cap
        m.box(STONE_L if i % 2 else STONE, (s, 0.055, 0.085), T(0, y, z) @ RX(-0.12 - 0.2 * i))
    for sx in (-1, 1):
        m.blend = 0.03
        m.sphere(STONE, 0.115, T(sx * 0.175, 1.105, -1.435) @ RZ(-sx * 0.35) @ RY(sx * 0.35) @ S(1.1, 0.42, 0.85))    # brow
        m.sphere(SKIN_L, 0.12, T(sx * 0.175, 0.88, -1.36) @ S(0.9, 0.8, 1.2))
        spike(m, STONE_L, (sx * 0.24, 1.02, -1.18), (sx * 0.42, 1.10, -0.98), 0.075, n=5)
        m.blend = 0.01
        m.sphere(SKIN_D, 0.022, T(sx * 0.055, 0.965, -1.775))
        e = T(sx * 0.192, 1.015, -1.495) @ RY(-sx * 0.72)
        m.sphere(SKIN_D, 0.078, e @ T(0, 0, 0.022) @ S(1.15, 1.0, 0.7))
        m.eye(e, 0.062, 0.060, EYE, iris_r=0.80, pupil=(0.24, 0.74), white=(0.72, 0.86, 0.78), depth=0.85, lid=0.40)
    absolute(m, "jaw")
    m.blend = 0.04
    m.sphere(SKIN_L, 0.17, T(0, 0.775, -1.44) @ S(1.02, 0.42, 1.25))
    m.sphere(BEAK, 0.10, T(0, 0.775, -1.625) @ S(1.1, 0.5, 0.9))
    for n in LEGS:
        sx = -1 if n[1] == "l" else 1
        a, b, c = [(sx * q[0], q[1], q[2]) for q in (F if n[0] == "f" else B)]
        absolute(m, "leg_" + n)
        m.blend = 0.09
        m.limb(SKIN, a, b, 0.29, 0.23)
        absolute(m, "shin_" + n)
        m.blend = 0.05
        m.limb(SKIN, b, c, 0.23, 0.22)
        m.blend = 0.015
        for k in range(5):  # scutes
            an = (k - 2) * 0.55
            m.sphere(STONE if k % 2 else STONE_L, 0.078, T(b[0] + sx * 0.02 + math.sin(an) * 0.21, b[1] - 0.04 - 0.05 * (k % 2), b[2] - math.cos(an) * 0.20) @ S(1, 1.1, 0.6))
        absolute(m, "foot_" + n)
        m.blend = 0.04
        m.sphere(SKIN_D, 0.255, T(c[0], 0.125, c[2] - 0.02) @ S(1.02, 0.55, 1.08))
        m.blend = 0.012
        for t in (-1, 0, 1):
            m.sphere(CLAW, 0.088, T(c[0] + t * 0.13, 0.075, c[2] - 0.25 + abs(t) * 0.05) @ S(0.9, 0.85, 1.15))
    absolute(m, "tail1")
    m.blend = 0.05
    m.limb(SKIN, (0, 0.62, 1.0), (0, 0.50, 1.26), 0.17, 0.11)
    absolute(m, "tail2")
    m.limb(SKIN_D, (0, 0.50, 1.26), (0, 0.42, 1.50), 0.11, 0.04)
    m.sphere(STONE, 0.12, T(0, 0.45, 1.44) @ S(0.9, 0.9, 1.1))

    def roll(m):  # head and legs pulled in; the game spins the model itself
        n = 4
        tuck = {"neck": (30, 0, 0), "head": (40, 0, 0), "tail1": (-50, 0, 0)}
        for l in LEGS:
            tuck["leg_" + l] = (62 if l[0] == "f" else -62, 0, 0)
            tuck["shin_" + l] = (-70 if l[0] == "f" else 70, 0, 0)
        m.action("charge", 12, {b: loop(12, n, lambda a, v=v: v) for b, v in tuck.items()}, root=loop(12, n, lambda a: (0, 0.02, 0)))
        flail = {"neck": loop(30, 12, lambda a: (-22 + sinf(a) * 8, sinf(a) * 12, 0)), "head": loop(30, 12, lambda a: (-12, sinf(a + .1) * 16, 0)), "tail1": loop(30, 12, lambda a: (0, sinf(a * 2) * 20, 0))}
        for i, l in enumerate(LEGS):
            flail["leg_" + l] = loop(30, 12, lambda a, i=i: (sinf(a * 2 + i * 0.23) * 38, 0, 0))
            flail["shin_" + l] = loop(30, 12, lambda a, i=i: (sinf(a * 2 + i * 0.23 + .2) * 30, 0, 0))
        m.action("stun", 30, flail)
    clips(m, ("tail1", "tail2"), stride=17, run_stride=26, bob=0.025, run_bob=0.05, heavy=True, jaw="jaw", extra=roll)
    return m

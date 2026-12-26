"""Stormfin (original design): Tidefin and Stormtail fused. A long sea dragon with a thunderhead for a mane, sail fins strung
with lightning and a broad fluke. It runs on four short legs and swims with its whole body. Stage 1 raises more sails,
stage 2 puts standing bolts along its back."""
import math

import moves
from k64blend import Model, T, S, RX, RY, RZ, loop, sinf, cosf
from quad import absolute, clips, leg_bones, spike, tube, bez, LEGS

BLUE = (0.07, 0.22, 0.48)
BLUE_D = (0.04, 0.10, 0.27)
TEAL = (0.08, 0.50, 0.64)
PALE = (0.78, 0.92, 0.94)
FIN = (0.14, 0.74, 0.82)
FIN_D = (0.10, 0.36, 0.66)
CLOUD = (0.72, 0.78, 0.90)
CLOUD_D = (0.40, 0.45, 0.62)
HORN = (0.92, 0.88, 0.76)
BOLT = (1.0, 0.90, 0.42)
BOLT_B = (0.62, 0.88, 1.0)
EYE = (1.0, 0.86, 0.25)
DARK = (0.03, 0.05, 0.08)


def web(m, a, b, tips, th=0.016):
    """A fin: ribs from the line a-b to the tips with skin between them."""
    n = len(tips)
    root = [tuple(a[k] + (b[k] - a[k]) * i / (n - 1) for k in range(3)) for i in range(n)]
    for i in range(n):
        mid = tuple((root[i][k] + tips[i][k]) / 2 for k in range(3))
        tube(m, FIN_D, [root[i], mid, tips[i]], [th * 1.7, th * 1.5, th * 0.9])
        if i < n - 1:
            for j in range(1, 6):
                t = j / 6
                r = tuple(root[i][k] + (root[i + 1][k] - root[i][k]) * t for k in range(3))
                q = tuple(tips[i][k] + (tips[i + 1][k] - tips[i][k]) * t for k in range(3))
                sag = 0.80 + 0.14 * abs(2 * t - 1)
                m.limb(FIN, r, tuple(r[k] + (q[k] - r[k]) * sag for k in range(3)), th * 1.25, th * 1.0)


def bolt(m, col, pts, r):
    m.tongue(col, [pts[0]] + pts, [0.002] + [r * (1 - 0.75 * i / (len(pts) - 1)) for i in range(len(pts))], sides=5)


def build():
    m = Model("stormfin")
    m.TRIS, m.PAINT, m.RAGGED, m.SCALE, m.SKIN = 17000, 0.006, 0.02, 1.4, 0.05
    m.dense = lambda p: 1 + 1.1 * (p[:, 2] < -0.72) * (p[:, 1] > 0.95)
    m.surf = {DARK: "eye", CLOUD: "fur", CLOUD_D: "fur", HORN: "horn", "*": "wet"}
    m.force_clay = True
    m.glows(BOLT, BOLT_B)
    m.bone("hips", (0, 0.62, 0.52))
    m.bone("chest", (0, 0.68, -0.14), "hips")
    m.bone("neck", (0, 0.86, -0.50), "chest")
    m.bone("head", (0, 1.30, -0.74), "neck")
    m.bone("jaw", (0, 1.24, -0.84), "head")
    m.bone("tail1", (0, 0.56, 0.86), "hips")
    m.bone("tail2", (0, 0.46, 1.32), "tail1")
    m.bone("tail3", (0, 0.52, 1.76), "tail2")
    F = ((0.19, 0.60, -0.32), (0.27, 0.34, -0.26), (0.27, 0.11, -0.34))
    B = ((0.18, 0.56, 0.50), (0.26, 0.34, 0.44), (0.26, 0.13, 0.58))
    leg_bones(m, F, B)
    spine = [(0, 1.32, -0.74), (0, 1.12, -0.66), (0, 0.90, -0.54), (0, 0.72, -0.34), (0, 0.66, -0.06), (0, 0.64, 0.22), (0, 0.62, 0.50), (0, 0.58, 0.80), (0, 0.48, 1.12), (0, 0.46, 1.44), (0, 0.54, 1.76)]
    rad = [0.125, 0.150, 0.190, 0.245, 0.250, 0.225, 0.230, 0.180, 0.130, 0.090, 0.060]
    bones = ["neck", "neck", "neck", "chest", "chest", "chest", "hips", "tail1", "tail1", "tail2"]
    for i in range(10):
        absolute(m, bones[i])
        m.blend = 0.09
        m.limb(BLUE, spine[i], spine[i + 1], rad[i], rad[i + 1])
        m.blend = 0.04
        a, b = spine[i], spine[i + 1]
        dn = 0.42
        front = (0, 0, -1) if i < 3 else (0, -1, 0)
        m.limb(PALE, tuple(a[k] + front[k] * rad[i] * dn for k in range(3)), tuple(b[k] + front[k] * rad[i + 1] * dn for k in range(3)), rad[i] * 0.72, rad[i + 1] * 0.72)
    m.blend = 0.012
    for i in range(40):  # scale bands along the belly line
        t = i / 39 * 9.6
        k = min(9, int(t))
        u = t - k
        p = tuple(spine[k][c] + (spine[k + 1][c] - spine[k][c]) * u for c in range(3))
        r = rad[k] + (rad[k + 1] - rad[k]) * u
        absolute(m, bones[k])
        for sx in (-1, 1):
            m.sphere(TEAL, 0.050 * (0.5 + r * 2.2), T(sx * r * 0.93, p[1] - r * 0.12, p[2]) @ S(0.35, 0.8, 0.9))
    absolute(m, "head")
    m.blend = 0.05
    m.sphere(BLUE, 0.165, T(0, 1.40, -0.80) @ S(1.02, 0.92, 1.05))
    m.limb(BLUE, (0, 1.385, -0.86), (0, 1.33, -1.12), 0.125, 0.082)
    m.blend = 0.025
    m.sphere(BLUE_D, 0.10, T(0, 1.46, -0.92) @ RX(0.25) @ S(0.75, 0.45, 1.5))
    m.sphere(PALE, 0.085, T(0, 1.292, -1.06) @ S(1.05, 0.55, 1.35))
    for sx in (-1, 1):
        m.blend = 0.02
        m.sphere(BLUE_D, 0.030, T(sx * 0.045, 1.372, -1.160))
        m.sphere(DARK, 0.014, T(sx * 0.050, 1.380, -1.184))
        for i in range(4):  # teeth
            spike(m, PALE, (sx * (0.066 + 0.008 * i), 1.300, -1.14 + 0.055 * i), (sx * (0.070 + 0.008 * i), 1.252 if i else 1.235, -1.145 + 0.055 * i), 0.012, n=3)
        q = bez((sx * 0.09, 1.52, -0.76), (sx * 0.17, 1.70, -0.56), (sx * 0.24, 1.98, -0.52), 8)   # horns like forked lightning
        tube(m, HORN, q, [0.044, 0.041, 0.037, 0.033, 0.028, 0.023, 0.017, 0.011, 0.004])
        spike(m, HORN, q[4], (sx * 0.34, 1.80, -0.72), 0.024, n=4)
        web(m, (sx * 0.15, 1.46, -0.70), (sx * 0.14, 1.30, -0.66), [(sx * 0.34, 1.68, -0.42), (sx * 0.43, 1.53, -0.36), (sx * 0.43, 1.36, -0.36), (sx * 0.33, 1.22, -0.42)], 0.016)
        m.blend = 0.01
        w = bez((sx * 0.075, 1.33, -1.14), (sx * 0.32, 1.28, -1.22), (sx * 0.42, 1.08, -0.90), 10)   # whiskers
        tube(m, FIN, w, [0.024 - 0.0008 * i for i in range(11)])
        m.sphere(BLUE_D, 0.062, T(sx * 0.098, 1.475, -0.905) @ RZ(-sx * 0.35) @ S(1.1, 0.35, 0.8))
        e = T(sx * 0.116, 1.418, -0.905) @ RY(-sx * 0.72) @ RZ(-sx * 0.12)
        m.blend = 0.004
        m.sphere(DARK, 0.049, e @ T(0, 0, 0.007) @ S(1.14, 0.98, 0.66))
        m.eye(e, 0.045, 0.041, EYE, iris_r=0.88, pupil=(0.46, 0.60), slit=True, white=(1.0, 0.95, 0.75), depth=0.78)
    absolute(m, "jaw")
    m.blend = 0.03
    m.limb(BLUE_D, (0, 1.265, -0.86), (0, 1.215, -1.08), 0.080, 0.055)
    m.sphere(PALE, 0.055, T(0, 1.195, -1.02) @ S(1.0, 0.6, 1.4))
    absolute(m, "neck")   # the thunderhead: a mane of cloud
    for i in range(30):
        t = i / 29
        a = i * 2.4
        k = t * 2.6
        j = min(2, int(k))
        p = tuple(spine[j][c] + (spine[j + 1][c] - spine[j][c]) * (k - j) for c in range(3))
        r = 0.16 + 0.10 * math.sin(math.pi * min(1, t * 1.1))
        s, c = math.sin(a), math.cos(a)
        z = p[2] + 0.06 + c * r * 0.7 + 0.05
        if c < -0.35:   # leave the throat bare
            continue
        m.blend = 0.03
        m.sphere((CLOUD, CLOUD_D, CLOUD)[i % 3], 0.095 + 0.028 * (i % 3), T(s * r, p[1] + 0.03 * c, z))
    for n in LEGS:
        sx = -1 if n[1] == "l" else 1
        f = n[0] == "f"
        a, b, c = [(sx * q[0], q[1], q[2]) for q in (F if f else B)]
        absolute(m, "leg_" + n)
        m.blend = 0.05
        m.limb(BLUE, a, b, 0.115 if f else 0.125, 0.068)
        absolute(m, "shin_" + n)
        m.blend = 0.03
        m.limb(BLUE_D, b, c, 0.066, 0.050)
        m.blend = 0.012
        web(m, (b[0] + sx * 0.02, b[1] + 0.03, b[2] + 0.05), (b[0] + sx * 0.01, b[1] - 0.12, b[2] + 0.03), [(b[0] + sx * 0.14, b[1] + 0.16, b[2] + 0.26), (b[0] + sx * 0.16, b[1] + 0.05, b[2] + 0.30), (b[0] + sx * 0.11, b[1] - 0.06, b[2] + 0.24)], 0.015)
        absolute(m, "foot_" + n)
        m.blend = 0.02
        m.sphere(BLUE_D, 0.068, T(c[0], 0.075, c[2]))
        for q in (-0.6, 0.0, 0.6):  # webbed toes
            tip = (c[0] + math.sin(q) * 0.15, 0.030, c[2] - math.cos(q) * 0.15)
            m.limb(BLUE_D, (c[0], 0.065, c[2] - 0.02), tip, 0.040, 0.028)
            spike(m, HORN, tip, (tip[0] + math.sin(q) * 0.05, 0.008, tip[2] - math.cos(q) * 0.05), 0.020, n=3)
        for q in (-0.42, -0.2, 0.2, 0.42):
            m.limb(FIN, (c[0], 0.050, c[2] - 0.03), (c[0] + math.sin(q) * 0.115, 0.022, c[2] - math.cos(q) * 0.115), 0.022, 0.014)
    # sails: a tall one over the shoulders, a second over the hips
    m.blend = 0.012

    def sail(z0, z1, y0, y1, n, h, bone, stage=0, lean=0.30):
        absolute(m, bone, stage)
        web(m, (0, y0, z0), (0, y1, z1), [(0, y0 + (y1 - y0) * i / (n - 1) + h * math.sin(math.pi * (i + 1.1) / (n + 0.9)), z0 + (z1 - z0) * i / (n - 1) + lean) for i in range(n)], 0.015)
    sail(-0.30, 0.34, 0.90, 0.84, 7, 0.52, "chest")
    sail(0.42, 0.86, 0.82, 0.70, 5, 0.30, "hips")
    absolute(m, "tail3")
    m.blend = 0.02
    for sy in (-1, 1):  # an upright fluke
        web(m, (0, 0.50, 1.62), (0, 0.55, 1.80), [(0, 0.54 + sy * 0.40, 2.02), (0, 0.54 + sy * 0.38, 2.16), (0, 0.54 + sy * 0.24, 2.16), (0, 0.54 + sy * 0.06, 2.06)], 0.016)
    for i in range(8):   # and a wisp of cloud at its root
        a = i * math.tau / 8
        m.sphere(CLOUD if i % 2 else CLOUD_D, 0.070, T(math.sin(a) * 0.075, 0.51 + math.cos(a) * 0.075, 1.60))
    absolute(m, "chest", 1)
    for sx in (-1, 1):  # stage 1: side sails
        m.blend = 0.012
        web(m, (sx * 0.20, 0.74, -0.24), (sx * 0.20, 0.68, 0.14), [(sx * 0.62, 1.06, 0.00), (sx * 0.76, 0.98, 0.18), (sx * 0.72, 0.82, 0.34), (sx * 0.52, 0.68, 0.40)], 0.016)
    absolute(m, "tail1", 1)
    sail(0.94, 1.40, 0.66, 0.55, 5, 0.24, "tail1", 1, 0.22)
    m.force_clay = False
    def skin(sx, y, z):
        """A point just above the hide of the body at this height."""
        k = next(i for i in range(9, 2, -1) if spine[i][2] <= z)
        u = (z - spine[k][2]) / (spine[k + 1][2] - spine[k][2])
        r, c = rad[k] + (rad[k + 1] - rad[k]) * u, spine[k][1] + (spine[k + 1][1] - spine[k][1]) * u
        return (sx * (math.sqrt(max(0.0004, r * r - (y * r) ** 2)) + 0.030), c + y * r, z)
    for sx in (-1, 1):  # lightning strung down the flanks and through the sails
        for bone, col, pts in (("chest", BOLT, ((0.55, -0.30), (0.05, -0.20), (0.45, -0.12), (-0.10, 0.02), (0.40, 0.10), (0.0, 0.26))), ("hips", BOLT, ((0.60, 0.38), (0.15, 0.48), (0.50, 0.56), (0.0, 0.74))),
                               ("tail1", BOLT_B, ((0.5, 0.86), (-0.1, 0.98), (0.45, 1.06), (-0.1, 1.22))), ("tail2", BOLT_B, ((0.5, 1.34), (-0.1, 1.44), (0.4, 1.50), (0.0, 1.62)))):
            absolute(m, bone)
            q = []
            for (y0, z0), (y1, z1) in zip(pts, pts[1:]):   # follow the curve of the hide between the corners
                q += [skin(sx, y0 + (y1 - y0) * j / 4, z0 + (z1 - z0) * j / 4) for j in range(4)]
            bolt(m, col, q + [skin(sx, *pts[-1])], 0.024 if bone != "tail2" else 0.017)
        absolute(m, "chest")
        bolt(m, BOLT_B, [(sx * 0.022, 0.96, -0.12), (sx * 0.022, 1.12, 0.06), (sx * 0.020, 1.14, -0.02), (sx * 0.018, 1.34, 0.22)], 0.015)
        bolt(m, BOLT_B, [(sx * 0.022, 0.94, 0.14), (sx * 0.022, 1.06, 0.30), (sx * 0.020, 1.09, 0.22), (sx * 0.018, 1.24, 0.42)], 0.013)
    absolute(m, "head")
    for sx in (-1, 1):  # charged whisker tips
        m.sphere(BOLT_B, 0.026, T(sx * 0.42, 1.08, -0.90), segs=8, rings=6)
        m.sphere(BOLT, 0.022, T(sx * 0.24, 1.985, -0.52), segs=8, rings=6)
    for i in range(7):  # stage 2: standing bolts
        z = -0.36 + i * 0.24
        absolute(m, "chest" if z < 0.36 else "hips", 2)
        sx = 1 if i % 2 else -1
        h = 0.56 + 0.12 * math.sin(i * 1.3 + 1)
        bolt(m, BOLT if i % 2 else BOLT_B, [(sx * 0.12, 0.84 - 0.03 * i, z), (sx * 0.24, 0.84 + h * 0.40, z + 0.05), (sx * 0.12, 0.84 + h * 0.48, z + 0.09), (sx * 0.30, 0.84 + h, z + 0.18)], 0.028)
    absolute(m, "head", 2)
    for i in range(5):
        a = (i - 2) * 0.5
        bolt(m, BOLT if i % 2 else BOLT_B, [(math.sin(a) * 0.12, 1.54, -0.74), (math.sin(a + .2) * 0.24, 1.70, -0.66), (math.sin(a) * 0.24, 1.74, -0.60), (math.sin(a + .1) * 0.44, 1.60 + math.cos(a) * 0.44, -0.46)], 0.022)
    m.force_clay = True
    m.cur_stage = 0
    tail = ("tail1", "tail2", "tail3")
    clips(m, tail, stride=30, run_stride=46, bob=0.02, run_bob=0.09, jaw="jaw")
    n = 12
    for nm, k in (("walk", 1.0), ("run", 1.5)):  # it snakes as it goes
        f, keys, root = m.actions[nm]
        keys["hips"] = loop(f, n, lambda a: (sinf(a * 2) * 3 * k, sinf(a) * 7 * k, 0))
        keys["chest"] = loop(f, n, lambda a: (-sinf(a * 2) * 3 * k, -sinf(a) * 11 * k, 0))
        keys["neck"] = loop(f, n, lambda a: (sinf(a * 2) * 4, sinf(a + .1) * 7 * k, 0))
        for i, t in enumerate(tail):
            keys[t] = loop(f, n, lambda a, i=i: (0, sinf(a - .16 * (i + 1)) * 13 * k, 0))
    tuck = {"leg_fl": (58, 0, 0), "leg_fr": (58, 0, 0), "leg_bl": (62, 0, 0), "leg_br": (62, 0, 0), "shin_fl": (22, 0, 0), "shin_fr": (22, 0, 0)}
    m.action("swim", 24, {**{b: [(0, v), (24, v)] for b, v in tuck.items()}, "hips": loop(24, n, lambda a: (0, sinf(a) * 9, 0)), "chest": loop(24, n, lambda a: (-10, -sinf(a) * 13, 0)), "neck": loop(24, n, lambda a: (-34, sinf(a + .1) * 8, 0)), "head": loop(24, n, lambda a: (30, 0, 0)),
                         **{t: loop(24, n, lambda a, i=i: (0, sinf(a - .16 * (i + 1)) * 18, 0)) for i, t in enumerate(tail)}})
    return m

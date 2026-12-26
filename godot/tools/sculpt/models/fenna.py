"""Fenna, the heroine (original design), re-sculpted for the Godot version.
A young forest fairy: copper windswept bob with a leaf sprig, sky-blue leaf-cut tunic with gold trim,
tall brown boots, fingerless gloves, a lantern charm on her belt and two pairs of dragonfly wings.
Game space: metres, +Y up, front facing -Z."""
import math

import numpy as np

from bake import mix, smooth
from k64blend import Model, T, S, RX, RY, RZ, loop, sinf, cosf

SKIN = (0.98, 0.78, 0.64)
CHEEK = (0.97, 0.62, 0.52)
TUNIC = (0.20, 0.50, 0.84)
TUNIC_D = (0.13, 0.34, 0.66)
TRIM = (0.92, 0.66, 0.22)
HAIR = (0.80, 0.30, 0.10)
HAIR_L = (0.93, 0.46, 0.16)
HAIR_D = (0.62, 0.20, 0.08)
BOOT = (0.42, 0.24, 0.13)
BOOT_L = (0.62, 0.40, 0.22)
LEAF = (0.36, 0.72, 0.22)
LASH = (0.16, 0.07, 0.05)
IRIS = (0.10, 0.46, 0.42)
WING = (0.70, 0.93, 0.95)
VEIN = (0.30, 0.66, 0.74)


def tube(m, color, pts, radii, colors=None):
    for i in range(len(pts) - 1):
        c = colors[i] if colors else color
        m.limb(c, pts[i], pts[i + 1], radii[i], radii[i + 1])


def lock(m, color, a, b, c, r, n=6, flat=0.6):
    """One lock of hair: a bezier from a via b to c, thick at the root and tapering to a point."""
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append(tuple((1 - t) ** 2 * a[k] + 2 * t * (1 - t) * b[k] + t * t * c[k] for k in range(3)))
    for i, p in enumerate(pts):
        t = i / n
        rad = r * (1 - t) ** 0.7 * (0.75 + 0.6 * math.sin(math.pi * min(1, t + 0.25))) + 0.006
        if i:
            m.limb(color, pts[i - 1], p, last, rad)
        last = rad


def build():
    m = Model("fenna")
    m.TRIS = 22000
    m.PAINT = 0.0009
    m.FLOW = (0.0, -1.0, 0.25)
    m.dense = lambda p: 1 + 1.5 * (p[:, 1] > 1.27) * (p[:, 2] < -0.05)
    m.paint = [face, outfit]
    m.SKIN = 0.022
    m.surf = {TUNIC: "cloth", TUNIC_D: "cloth", TRIM: "metal", HAIR: "hair", HAIR_L: "hair", HAIR_D: "hair", BOOT: "leather", BOOT_L: "leather", LEAF: "wet"}
    m.force_clay = True
    m.bone("hips", (0, 0.82, 0))
    m.bone("spine", (0, 0.92, 0), "hips")
    m.bone("chest", (0, 1.06, 0.005), "spine")
    m.bone("head", (0, 1.275, 0.005), "chest")
    m.bone("hair", (0, 1.44, 0.10), "head")
    for s, x in (("l", -1), ("r", 1)):
        m.bone("arm_" + s, (x * 0.135, 1.205, 0.01), "chest")
        m.bone("fore_" + s, (x * 0.205, 0.99, 0.015), "arm_" + s)
        m.bone("hand_" + s, (x * 0.25, 0.80, 0.0), "fore_" + s)
        m.bone("leg_" + s, (x * 0.072, 0.80, 0), "hips")
        m.bone("shin_" + s, (x * 0.082, 0.45, -0.005), "leg_" + s)
        m.bone("foot_" + s, (x * 0.088, 0.09, 0.015), "shin_" + s)
        m.bone("wing_" + s, (x * 0.03, 1.15, 0.09), "chest")
        m.bone("wing2_" + s, (x * 0.03, 1.10, 0.09), "chest")
    m.bone("skirt_f", (0, 0.86, -0.06), "hips")
    m.bone("skirt_b", (0, 0.86, 0.06), "hips")

    def at(bone):  # author in absolute coordinates
        m.part(bone)
        m.offset = m.offset * 0

    # ---- torso ----
    at("hips")
    m.blend = 0.05
    m.sphere(TUNIC, 0.1, T(0, 0.84, 0.005) @ S(1.12, 0.8, 0.88))
    at("spine")
    m.sphere(TUNIC, 0.1, T(0, 0.95, 0) @ S(0.86, 0.95, 0.70))
    at("chest")
    m.sphere(TUNIC, 0.1, T(0, 1.10, 0.0) @ S(1.08, 1.15, 0.82))
    m.sphere(TUNIC, 0.055, T(-0.04, 1.105, -0.034))
    m.sphere(TUNIC, 0.055, T(0.04, 1.105, -0.034))
    m.sphere(TUNIC, 0.05, T(-0.10, 1.19, 0.01) @ S(1.1, 0.8, 0.95))
    m.sphere(TUNIC, 0.05, T(0.10, 1.19, 0.01) @ S(1.1, 0.8, 0.95))
    m.blend = 0.015
    m.cyl(SKIN, 0.040, 0.036, 0.12, T(0, 1.205, 0.012))
    # leaf collar
    m.blend = 0.008
    for i in range(8):
        a = i * math.pi / 4 + math.pi / 8
        m.sphere(TRIM, 0.04, T(math.sin(a) * 0.062, 1.222, 0.012 - math.cos(a) * 0.056) @ RY(-a) @ RX(-0.9) @ S(0.72, 1.0, 0.2))
    # belt, buckle, sash
    at("spine")
    m.cyl(BOOT, 0.112, 0.118, 0.032, T(0, 0.875, 0.002) @ S(1.04, 1, 0.90))
    m.sphere(TRIM, 0.027, T(0, 0.891, -0.106) @ S(1, 1, 0.42))
    m.sphere(LEAF, 0.013, T(0, 0.891, -0.117))
    # gold tunic edging down the front
    at("chest")
    edge = [(0, 0.915 + i * 0.0335, z) for i, z in enumerate((-0.072, -0.069, -0.071, -0.077, -0.084, -0.088, -0.086, -0.078, -0.066))]
    tube(m, TRIM, edge, [0.0085] * 9)
    for q in (2, 4, 6):
        m.sphere(TRIM, 0.013, T(edge[q][0], edge[q][1], edge[q][2] - 0.004))
    # ---- leaf-cut skirt ----
    m.blend = 0.018
    for i in range(10):
        a = (i + 0.5) * math.pi / 5
        at("skirt_f" if math.cos(a) > 0 else "skirt_b")
        sx, sz = math.sin(a), -math.cos(a)
        c = TUNIC if i % 2 else TUNIC_D
        r0, r1 = 0.088, 0.155 + (0.0 if i % 2 else 0.012)
        y1 = 0.68 if i % 2 else 0.655
        for j in range(7):
            t = j / 6
            r = r0 + (r1 - r0) * t ** 0.8
            y = 0.88 + (y1 - 0.88) * t
            w = 0.040 + 0.028 * math.sin(math.pi * min(t * 0.95 + 0.12, 1))
            if j == 6:
                w = 0.018
            m.sphere(TRIM if j == 6 else c, w, T(sx * r, y, sz * r * 0.92) @ RY(-a) @ S(1, 0.9, 0.26))

    # ---- head ----
    at("head")
    m.blend = 0.05
    m.sphere(SKIN, 0.128, T(0, 1.44, 0.0) @ S(1.0, 1.02, 1.0))
    m.sphere(SKIN, 0.075, T(0, 1.365, -0.052) @ S(1.02, 0.86, 0.9))
    m.sphere(SKIN, 0.03, T(0, 1.325, -0.085) @ S(1.1, 0.8, 0.9))
    m.blend = 0.03
    for sx in (-1, 1):
        m.sphere(SKIN, 0.036, T(sx * 0.066, 1.375, -0.083) @ S(1, 0.85, 0.75))
    m.blend = 0.012
    m.sphere(SKIN, 0.012, T(0, 1.393, -0.131) @ S(0.85, 0.8, 1.1))
    m.blend = 0.006
    m.sphere(SKIN, 0.017, T(0, 1.3515, -0.1145) @ S(1.15, 0.22, 0.42))
    m.sphere(SKIN, 0.017, T(0, 1.3425, -0.1125) @ S(0.95, 0.26, 0.42))
    for sx in (-1, 1):  # pointed ears
        m.blend = 0.015
        m.seg(SKIN, (sx * 0.115, 1.41, 0.01), (sx * 0.225, 1.475, 0.055), 0.03, 0.005)
        # brows
        m.blend = 0.004
        m.sphere(HAIR_D, 0.027, T(sx * 0.054, 1.489, -0.117) @ RZ(sx * 0.18) @ S(1, 0.12, 0.3))
    # eyes: crisp meshes set into the face
    m.force_clay = False
    for sx in (-1, 1):
        x = sx * 0.050
        yaw = RY(-sx * 0.34)
        base = T(x, 1.427, -0.1045) @ yaw
        m.eye(base @ T(0, 0.002, 0), 0.0315, 0.0355, IRIS, iris_r=0.80, pupil=(0.38, 0.42), gaze=(-sx * 0.08, -0.03), depth=0.60, skin=SKIN)
        for i in range(7):  # upper lash line
            a = -1.1 + i * 2.2 / 6
            m.sphere(LASH, 0.0055 + 0.0022 * (sx * a > 0.4), base @ T(math.sin(a) * 0.0325, 0.006 + math.cos(a) * 0.0345, -0.011 - math.cos(a) * 0.006) @ RZ(-a) @ S(1.9, 0.55, 1))
    m.force_clay = True

    # ---- hair ----
    m.blend = 0.03
    m.sphere(HAIR, 0.142, T(0, 1.462, 0.022) @ S(1.0, 0.98, 1.0))
    m.blend = 0.008
    fr = [(-0.012, 1.602, -0.02)]
    root = (0.03, 1.60, -0.02)
    lock(m, HAIR_L, root, (-0.05, 1.60, -0.15), (-0.125, 1.455, -0.105), 0.034)
    lock(m, HAIR, root, (0.00, 1.60, -0.17), (-0.055, 1.487, -0.142), 0.030)
    lock(m, HAIR_L, root, (0.09, 1.60, -0.14), (0.125, 1.45, -0.10), 0.034)
    lock(m, HAIR, root, (0.05, 1.605, -0.165), (0.048, 1.497, -0.143), 0.026)
    for sx in (-1, 1):
        lock(m, HAIR, (sx * 0.08, 1.55, -0.04), (sx * 0.17, 1.50, -0.06), (sx * 0.128, 1.33, -0.075), 0.032)
        lock(m, HAIR_D, (sx * 0.10, 1.54, 0.03), (sx * 0.19, 1.45, 0.05), (sx * 0.165, 1.30, 0.045), 0.036)
    at("hair")
    m.blend = 0.02
    m.sphere(HAIR_D, 0.118, T(0, 1.395, 0.072) @ S(1.08, 1.0, 0.86))      # mass under the back locks
    m.blend = 0.010
    crown = (0.02, 1.603, 0.0)
    for i in range(7):                                                    # long top layer, swept back and flicking out
        x = (i - 3) / 3
        c = (HAIR, HAIR_L, HAIR, HAIR_L, HAIR, HAIR_L, HAIR_D)[i]
        lock(m, c, (crown[0] + x * 0.05, 1.592 - abs(x) * 0.02, 0.02), (x * 0.215, 1.585 - 0.03 * abs(x), 0.255 - 0.09 * abs(x)),
             (x * 0.185, 1.285 + 0.02 * (i % 2), 0.200 - 0.055 * abs(x)), 0.047, n=9)
    for i in range(6):                                                    # shorter layer beneath
        x = (i - 2.5) / 2.5
        lock(m, HAIR_D if i % 2 else HAIR, (x * 0.10, 1.47, 0.12), (x * 0.18, 1.36, 0.225 - 0.06 * abs(x)), (x * 0.150, 1.228, 0.150 - 0.05 * abs(x)), 0.043, n=7)
    # leaf sprig
    at("head")
    tube(m, LEAF, [(0.03, 1.60, 0.0), (0.045, 1.655, 0.01), (0.075, 1.69, 0.02)], [0.008, 0.006, 0.005])
    m.blend = 0.004
    m.sphere(LEAF, 0.05, T(0.125, 1.715, 0.02) @ RZ(0.45) @ S(1.15, 0.16, 0.5))
    m.sphere((0.50, 0.82, 0.26), 0.04, T(0.045, 1.73, 0.02) @ RZ(1.75) @ S(1.15, 0.18, 0.5))

    # ---- arms ----
    for s, sx in (("l", -1), ("r", 1)):
        A, B, H = (sx * 0.135, 1.205, 0.01), (sx * 0.205, 0.99, 0.015), (sx * 0.25, 0.80, 0.0)
        at("arm_" + s)
        m.blend = 0.02
        m.sphere(TUNIC, 0.047, T(sx * 0.143, 1.19, 0.01))
        m.seg(TUNIC, A, (sx * 0.165, 1.115, 0.012), 0.043, 0.047)
        m.blend = 0.006
        m.sphere(TRIM, 0.047, T(sx * 0.167, 1.11, 0.012) @ RZ(sx * 0.32) @ S(1.02, 0.2, 1.02))
        m.blend = 0.015
        m.seg(SKIN, (sx * 0.16, 1.13, 0.012), B, 0.032, 0.026)
        m.sphere(SKIN, 0.027, T(*B))
        at("fore_" + s)
        m.seg(SKIN, B, (sx * 0.225, 0.905, 0.009), 0.026, 0.028)
        m.blend = 0.006
        m.seg(BOOT, (sx * 0.224, 0.91, 0.009), H, 0.033, 0.025)  # glove cuff
        m.sphere(BOOT_L, 0.036, T(sx * 0.224, 0.91, 0.009) @ RZ(sx * 0.23) @ S(1, 0.25, 1))
        at("hand_" + s)
        m.blend = 0.012
        m.sphere(BOOT, 0.03, T(sx * 0.257, 0.765, -0.004) @ S(0.62, 1.15, 0.95))
        m.blend = 0.006
        for f in range(4):
            z = -0.024 + f * 0.0135
            tube(m, SKIN, [(sx * 0.258, 0.742, z), (sx * 0.262, 0.712, z - 0.003), (sx * 0.254, 0.690 + 0.005 * abs(f - 1.3), z - 0.006)], [0.0095, 0.0088, 0.0075])
        tube(m, SKIN, [(sx * 0.248, 0.775, -0.026), (sx * 0.243, 0.752, -0.042), (sx * 0.241, 0.732, -0.047)], [0.0105, 0.0095, 0.008])

        # ---- legs ----
        at("leg_" + s)
        m.blend = 0.03
        L, K, F = (sx * 0.062, 0.80, 0.0), (sx * 0.082, 0.45, -0.008), (sx * 0.088, 0.09, 0.015)
        m.seg(SKIN, L, K, 0.066, 0.040)
        m.sphere(TUNIC_D, 0.074, T(sx * 0.055, 0.80, 0.0))
        m.sphere(SKIN, 0.041, T(*K))
        at("shin_" + s)
        m.blend = 0.015
        m.seg(SKIN, K, (sx * 0.084, 0.35, 0.0), 0.038, 0.042)
        m.blend = 0.01
        m.seg(BOOT, (sx * 0.084, 0.385, 0.004), F, 0.052, 0.036)
        m.sphere(BOOT, 0.050, T(sx * 0.085, 0.29, 0.016) @ S(0.95, 1.6, 0.95))
        m.blend = 0.006
        m.sphere(BOOT_L, 0.062, T(sx * 0.084, 0.385, 0.002) @ S(1, 0.36, 1))
        m.sphere(TRIM, 0.016, T(sx * 0.084, 0.385, -0.060))
        for q in (0.17, 0.25):
            m.cyl(BOOT_L, 0.048 if q > 0.2 else 0.042, 0.048 if q > 0.2 else 0.042, 0.014, T(sx * 0.086, q, 0.012))
        at("foot_" + s)
        m.blend = 0.03
        m.sphere(BOOT, 0.042, T(sx * 0.088, 0.075, 0.02))
        m.sphere(BOOT, 0.045, T(sx * 0.092, 0.045, -0.055) @ S(1.0, 0.85, 1.55))
        m.blend = 0.006
        m.box(tuple(c * 0.55 for c in BOOT), (0.042, 0.012, 0.105), T(sx * 0.091, 0.012, -0.035))

    # lantern charm on the belt
    at("hips")
    m.blend = 0.004
    m.seg(BOOT, (0.095, 0.89, -0.03), (0.165, 0.80, -0.045), 0.006, 0.006)
    m.sphere(TRIM, 0.024, T(0.170, 0.80, -0.047) @ S(1, 0.4, 1))
    m.sphere(TRIM, 0.024, T(0.172, 0.742, -0.047) @ S(1, 0.35, 1))
    m.force_clay = False
    m.glows((1.0, 0.86, 0.45))
    m.sphere((1.0, 0.86, 0.45), 0.024, T(0.171, 0.77, -0.047) @ S(1, 1.1, 1))

    # ---- dragonfly wings ----
    for s, sx in (("l", -1), ("r", 1)):
        for bone, L, w, up, sweep in (("wing_" + s, 0.62, 0.115, 0.50, 0.30), ("wing2_" + s, 0.44, 0.095, -0.32, 0.34)):
            m.part(bone)
            n = 12
            top, bot = [], []
            for i in range(n + 1):
                t = i / n
                x = L * t
                prof = w * math.sin(math.pi * min(1, 0.08 + 0.95 * t ** 1.35) * 0.97) ** 0.75 if i < n else 0.0
                y0 = up * x + 0.10 * up * math.sin(t * math.pi)
                top.append((sx * x, y0 + prof * 0.38, 0.03 + sweep * x))
                bot.append((sx * x, y0 - prof * 0.95, 0.045 + sweep * x))
            for i in range(n):
                m.fin(WING, top[i], top[i + 1], bot[i + 1], alpha=0.34)
                m.fin(WING, top[i], bot[i + 1], bot[i], alpha=0.34)
                m.seg(VEIN, top[i], top[i + 1], 0.0052, 0.0045, segs=3, alpha=0.9)
                m.seg(VEIN, bot[i], bot[i + 1], 0.0026, 0.0024, segs=3, alpha=0.8)
                if i > 0:
                    m.seg(VEIN, top[i], bot[min(i + 1, n)], 0.0022, 0.0016, segs=3, alpha=0.7)
    animate(m)
    return m


def face(c):
    """Lips, blush, freckles, warm nose and eye shadow, painted on the skin."""
    i = np.flatnonzero((c.kind == 0) & (c.p[:, 1] > 1.29) & (c.p[:, 2] < -0.02))
    x, y = c.p[i, 0], c.p[i, 1]
    ax = np.abs(x)
    col = c.col[i]
    col = mix(col, np.array((0.95, 0.47, 0.40)), 0.55 * np.exp(-(((ax - 0.072) / 0.026) ** 2 + ((y - 1.378) / 0.018) ** 2)))
    col = mix(col, np.array((0.95, 0.52, 0.42)), 0.35 * np.exp(-((x / 0.014) ** 2 + ((y - 1.394) / 0.011) ** 2)))
    col = mix(col, np.array((0.78, 0.42, 0.36)), 0.45 * np.exp(-(((ax - 0.052) / 0.032) ** 2 + ((y - 1.468) / 0.010) ** 2)))
    line = 1.3465 + 4.2 * x * x                                             # a small closed smile
    half = 0.0285
    w = np.clip(1 - (ax / half) ** 2, 0, 1)
    up = line + 0.0062 * w ** 0.6 * (1 - 0.35 * np.exp(-(x / 0.004) ** 2))
    lo = line - 0.0082 * w ** 0.7
    lips = smooth(-0.0008, 0.0008, up - y) * smooth(-0.0008, 0.0008, y - lo) * (ax < half)
    col = mix(col, np.array((0.84, 0.36, 0.35)), 0.85 * lips)
    col = mix(col, np.array((0.40, 0.10, 0.10)), 0.9 * smooth(0.0017, 0.0005, np.abs(y - line)) * smooth(half + 0.003, half - 0.003, ax))
    for fx, fy in ((0.030, 1.392), (0.044, 1.398), (0.037, 1.383), (0.056, 1.388), (0.050, 1.379), (0.066, 1.395)):
        for s in (-1, 1):
            d = np.hypot(x - s * fx - 0.002 * s, y - fy + 0.003 * (s > 0))
            col = mix(col, np.array((0.74, 0.42, 0.28)), 0.55 * smooth(0.0021, 0.0011, d))
    c.col[i] = col
    c.rough[i] = np.where(lips > 0.5, 0.30, c.rough[i])


def outfit(c):
    """Leaf veins stitched into the skirt, seams, boot laces."""
    p = c.p
    a = np.arctan2(p[:, 0], -p[:, 2] / 0.92) / (math.pi / 5)
    i = np.flatnonzero((c.kind == 2) & (p[:, 1] < 0.865) & (p[:, 1] > 0.6) & (np.hypot(p[:, 0], p[:, 2]) > 0.08))
    u = (a[i] % 1.0 - 0.5) * np.hypot(p[i, 0], p[i, 2]) * 0.63               # metres from the panel's midrib
    side = np.abs(((p[i, 1] + np.abs(u) * 0.8) * 34) % 1.0 - 0.5) / 34
    vein = np.maximum(smooth(0.0022, 0.0010, np.abs(u)), 0.75 * smooth(0.0013, 0.0005, side) * smooth(0.040, 0.030, np.abs(u)))
    c.col[i] = mix(c.col[i], np.array((0.50, 0.78, 0.96)), 0.75 * vein)
    c.h[i] += vein * 0.0010
    c.col[i] *= (0.78 + 0.30 * smooth(0.64, 0.86, p[i, 1]))[:, None]          # deeper blue towards the hem
    i = np.flatnonzero((c.kind == 2) & (p[:, 1] > 0.90))
    ax = np.abs(p[i, 0])
    front = p[i, 2] < -0.02
    seam = smooth(0.0016, 0.0007, np.abs(ax - 0.026 - 0.30 * np.clip(p[i, 1] - 0.95, 0, 0.3) * 0.6)) * front
    dash = (np.sin(p[i, 1] * 620) > -0.2)
    c.col[i] = mix(c.col[i], np.array((0.93, 0.74, 0.34)), 0.9 * seam * dash)
    c.h[i] += seam * dash * 0.0012
    i = np.flatnonzero((c.kind == 3) & (p[:, 1] > 0.10) & (p[:, 1] < 0.37) & (p[:, 2] < 0.0))   # criss-cross laces
    x = np.abs(p[i, 0]) - 0.0855
    t = np.abs(((p[i, 1] * 20) % 1.0) * 2 - 1) - 0.5
    lace = np.maximum(smooth(0.0032, 0.0018, np.abs(x - t * 0.036)), smooth(0.0032, 0.0018, np.abs(x + t * 0.036))) * (np.abs(x) < 0.0195)
    c.col[i] = mix(c.col[i], np.array((0.86, 0.70, 0.44)), lace)
    c.h[i] += lace * 0.0022


def animate(m):
    # X = pitch (positive swings a hanging limb backward), Y = turn, Z = roll.
    n = 12

    def wings(f, amp, base=0.0, w=0.8):
        return {
            "wing_l": loop(f, 24, lambda a: (0, base, sinf(a * w) * amp)), "wing_r": loop(f, 24, lambda a: (0, -base, -sinf(a * w) * amp)),
            "wing2_l": loop(f, 24, lambda a: (0, base * 0.8, -sinf(a * w + 0.15) * amp)), "wing2_r": loop(f, 24, lambda a: (0, -base * 0.8, sinf(a * w + 0.15) * amp)),
        }

    m.action("idle", 72, {
        "hips": loop(72, n, lambda a: (0, 5 + sinf(a) * 1.5, sinf(a) * 1.5)),
        "spine": loop(72, n, lambda a: (sinf(a * 2) * 1.4, -3, -sinf(a) * 1.5)),
        "chest": loop(72, n, lambda a: (1 + sinf(a * 2 + 0.1) * 1.6, -2, 0)),
        "head": loop(72, n, lambda a: (-2 + sinf(a * 2 + 0.2) * 1.5, sinf(a) * 6, sinf(a) * 2)),
        "hair": loop(72, n, lambda a: (sinf(a * 2 + 0.3) * 3, 0, 0)),
        "arm_l": loop(72, n, lambda a: (4 + sinf(a * 2) * 2, 0, 2)), "arm_r": loop(72, n, lambda a: (2 - sinf(a * 2) * 2, 0, -2)),
        "fore_l": loop(72, n, lambda a: (-22 + sinf(a * 2) * 3, 0, 0)), "fore_r": loop(72, n, lambda a: (-18 - sinf(a * 2) * 3, 0, 0)),
        "leg_l": loop(72, n, lambda a: (-5, 0, -4 - sinf(a) * 1.5)), "leg_r": loop(72, n, lambda a: (4, 0, 3 - sinf(a) * 1.5)),
        "shin_l": loop(72, n, lambda a: (7, 0, 0)), "shin_r": loop(72, n, lambda a: (3, 0, 0)),
        **wings(72, 7, 12, 3),
    }, root=loop(72, n, lambda a: (sinf(a) * 0.006, sinf(a * 2) * 0.004 - 0.004, 0)))

    def gait(name, f, hip, knee, arm, elbow, lean, bob):
        def leg(p):
            return lambda a: (-cosf(a + p) * hip - hip * 0.12, 0, 0)

        def shin(p):  # the knee folds while the leg swings forward
            return lambda a: (6 + knee * max(0.0, -sinf(a + p)) ** 1.2, 0, 0)

        def foot(p):
            return lambda a: (sinf(a + p) * 18 - 6, 0, 0)
        # phase: a leg at angle -hip is forward (contact), swings back during stance
        m.action(name, f, {
            "hips": loop(f, n, lambda a: (0, -cosf(a) * hip * 0.18, sinf(a) * 3)),
            "spine": loop(f, n, lambda a: (-lean * 0.5, cosf(a) * hip * 0.16, 0)),
            "chest": loop(f, n, lambda a: (-lean * 0.5, cosf(a) * hip * 0.18, -sinf(a) * 2)),
            "head": loop(f, n, lambda a: (lean * 0.75 + sinf(a * 2) * 1.5, -cosf(a) * hip * 0.14, 0)),
            "hair": loop(f, n, lambda a: (lean * 0.9 + sinf(a * 2 + 0.2) * 8, 0, sinf(a) * 4)),
            "leg_l": loop(f, n, leg(0)), "leg_r": loop(f, n, leg(0.5)),
            "shin_l": loop(f, n, shin(0)), "shin_r": loop(f, n, shin(0.5)),
            "foot_l": loop(f, n, foot(0)), "foot_r": loop(f, n, foot(0.5)),
            "arm_l": loop(f, n, lambda a: (cosf(a) * arm, 0, -5)), "arm_r": loop(f, n, lambda a: (-cosf(a) * arm, 0, 5)),
            "fore_l": loop(f, n, lambda a: (-elbow + cosf(a) * 14, 0, 0)), "fore_r": loop(f, n, lambda a: (-elbow - cosf(a) * 14, 0, 0)),
            "skirt_f": loop(f, n, lambda a: (-abs(cosf(a)) * hip * 0.45, 0, 0)), "skirt_b": loop(f, n, lambda a: (abs(cosf(a)) * hip * 0.5, 0, 0)),
            **wings(f, 8, 24, 1),
        }, root=loop(f, n, lambda a: (0, -abs(cosf(a)) * bob + bob * 0.3, 0)))

    gait("walk", 24, 24, 42, 22, 24, 5, 0.03)
    gait("run", 16, 44, 88, 48, 78, 16, 0.065)

    def pose(name, f, d, extra=None, root=None):
        m.action(name, f, {**{b: [(0, v), (f, v)] for b, v in d.items()}, **(extra or {})}, root=root)

    pose("jump", 12, {"leg_l": (-62, 0, 0), "shin_l": (82, 0, 0), "foot_l": (25, 0, 0), "leg_r": (12, 0, 0), "shin_r": (18, 0, 0), "foot_r": (35, 0, 0),
                      "arm_l": (-120, 0, -20), "arm_r": (-60, 0, 35), "fore_l": (-25, 0, 0), "fore_r": (-40, 0, 0), "chest": (6, 0, 0), "head": (6, 0, 0),
                      "skirt_f": (-35, 0, 0), "hair": (-10, 0, 0)}, wings(12, 25, 0, 2))
    pose("fall", 12, {"leg_l": (-32, 0, -4), "shin_l": (48, 0, 0), "leg_r": (6, 0, 4), "shin_r": (34, 0, 0), "foot_l": (20, 0, 0), "foot_r": (28, 0, 0),
                      "arm_l": (-15, 0, -80), "arm_r": (-15, 0, 80), "fore_l": (-28, 0, -10), "fore_r": (-28, 0, 10), "head": (-10, 0, 0),
                      "skirt_f": (-28, 0, 0), "skirt_b": (28, 0, 0), "hair": (-28, 0, 0)}, wings(12, 22, 0, 2))
    pose("glide", 24, {"hips": (-22, 0, 0), "chest": (6, 0, 0), "head": (16, 0, 0), "leg_l": (14, 0, -2), "shin_l": (20, 0, 0), "leg_r": (4, 0, 2), "shin_r": (42, 0, 0),
                       "foot_l": (35, 0, 0), "foot_r": (35, 0, 0), "arm_l": (10, 0, -72), "arm_r": (10, 0, 72), "fore_l": (-12, 0, 0), "fore_r": (-12, 0, 0),
                       "skirt_f": (8, 0, 0), "skirt_b": (22, 0, 0), "hair": (18, 0, 0)}, wings(24, 26, -8, 6))
    m.action("attack", 12, {
        "hips": [(0, (0, 10, 0)), (3, (0, 22, 0)), (6, (0, -18, 0)), (12, (0, 0, 0))],
        "chest": [(0, (0, 10, 0)), (3, (0, 24, 0)), (6, (-6, -22, 0)), (12, (0, 0, 0))],
        "head": [(0, (0, -14, 0)), (3, (0, -36, 0)), (6, (4, 34, 0)), (12, (0, 0, 0))],
        "arm_r": [(0, (20, 0, 30)), (3, (30, 0, 62)), (6, (-96, 0, 6)), (9, (-88, 0, 8)), (12, (0, 0, 4))],
        "fore_r": [(0, (-70, 0, 0)), (3, (-105, 0, 0)), (6, (-6, 0, 0)), (12, (-20, 0, 0))],
        "hand_r": [(0, (0, 0, 0)), (6, (45, 0, 0)), (12, (0, 0, 0))],
        "arm_l": [(0, (-30, 0, -20)), (6, (36, 0, -28)), (12, (0, 0, -2))], "fore_l": [(0, (-50, 0, 0)), (6, (-55, 0, 0)), (12, (-20, 0, 0))],
        "leg_l": [(0, (-14, 0, -4)), (6, (-28, 0, -4)), (12, (-5, 0, -4))], "shin_l": [(0, (15, 0, 0)), (6, (30, 0, 0)), (12, (7, 0, 0))],
        "leg_r": [(0, (10, 0, 3)), (6, (22, 0, 3)), (12, (4, 0, 3))], **wings(12, 12, 15, 1),
    }, root=[(0, (0, -0.01, 0)), (6, (0, -0.04, 0)), (12, (0, 0, 0))])
    m.action("special", 20, {
        "arm_l": [(0, (0, 0, -5)), (6, (-150, 0, -22)), (14, (-155, 0, -22)), (20, (0, 0, -5))],
        "arm_r": [(0, (0, 0, 5)), (6, (-150, 0, 22)), (14, (-155, 0, 22)), (20, (0, 0, 5))],
        "chest": [(0, (0, 0, 0)), (6, (9, 0, 0)), (14, (9, 0, 0)), (20, (0, 0, 0))],
        "head": [(0, (0, 0, 0)), (6, (18, 0, 0)), (14, (18, 0, 0)), (20, (0, 0, 0))], **wings(20, 25, 0, 3),
    }, root=[(0, (0, 0, 0)), (8, (0, 0.05, 0)), (20, (0, 0, 0))])
    m.action("hurt", 12, {
        "hips": [(0, (0, 0, 0)), (3, (16, 0, 6)), (12, (0, 0, 0))], "chest": [(0, (0, 0, 0)), (3, (-24, 0, 0)), (12, (0, 0, 0))],
        "head": [(0, (0, 0, 0)), (3, (-18, 12, 0)), (12, (0, 0, 0))],
        "arm_l": [(0, (0, 0, -5)), (3, (-50, 0, -50)), (12, (0, 0, -5))], "arm_r": [(0, (0, 0, 5)), (3, (-50, 0, 50)), (12, (0, 0, 5))],
        "leg_l": [(0, (0, 0, 0)), (3, (-30, 0, 0)), (12, (0, 0, 0))], "shin_l": [(0, (0, 0, 0)), (3, (40, 0, 0)), (12, (0, 0, 0))],
    })
    m.action("dodge", 12, {
        "hips": [(0, (0, 0, 0)), (3, (-110, 0, 0)), (6, (-220, 0, 0)), (9, (-330, 0, 0)), (12, (-360, 0, 0))],
        **{b: [(0, (0, 0, 0)), (3, v), (9, v), (12, (0, 0, 0))] for b, v in {
            "chest": (-35, 0, 0), "head": (-30, 0, 0), "leg_l": (-95, 0, 0), "leg_r": (-95, 0, 0), "shin_l": (120, 0, 0), "shin_r": (120, 0, 0),
            "arm_l": (-70, 0, 0), "arm_r": (-70, 0, 0), "fore_l": (-80, 0, 0), "fore_r": (-80, 0, 0), "wing_l": (0, 60, 0), "wing_r": (0, -60, 0), "wing2_l": (0, 60, 0), "wing2_r": (0, -60, 0)}.items()},
    }, root=[(0, (0, 0, 0)), (3, (0, -0.35, 0)), (9, (0, -0.35, 0)), (12, (0, 0, 0))])
    m.action("climb", 20, {
        "arm_l": loop(20, n, lambda a: (-140 + sinf(a) * 28, 0, -8)), "arm_r": loop(20, n, lambda a: (-140 - sinf(a) * 28, 0, 8)),
        "fore_l": loop(20, n, lambda a: (-35 - sinf(a) * 22, 0, 0)), "fore_r": loop(20, n, lambda a: (-35 + sinf(a) * 22, 0, 0)),
        "leg_l": loop(20, n, lambda a: (-50 - sinf(a) * 25, 0, -8)), "leg_r": loop(20, n, lambda a: (-50 + sinf(a) * 25, 0, 8)),
        "shin_l": loop(20, n, lambda a: (75 + sinf(a) * 25, 0, 0)), "shin_r": loop(20, n, lambda a: (75 - sinf(a) * 25, 0, 0)),
        "head": loop(20, n, lambda a: (16, 0, 0)), **wings(20, 5, 20, 1),
    })
    m.action("swim", 28, {
        "hips": loop(28, n, lambda a: (-68, 0, 0)), "head": loop(28, n, lambda a: (50, 0, 0)),
        "arm_l": loop(28, n, lambda a: (-120 + sinf(a) * 45, 0, -30 + cosf(a) * 28)), "arm_r": loop(28, n, lambda a: (-120 + sinf(a) * 45, 0, 30 - cosf(a) * 28)),
        "leg_l": loop(28, n, lambda a: (sinf(a * 2) * 24, 0, 0)), "leg_r": loop(28, n, lambda a: (-sinf(a * 2) * 24, 0, 0)),
        "shin_l": loop(28, n, lambda a: (18 + sinf(a * 2) * 14, 0, 0)), "shin_r": loop(28, n, lambda a: (18 - sinf(a * 2) * 14, 0, 0)), **wings(28, 6, 40, 1),
    })
    z = (0, 0, 0)
    rest = {"arm_l": (4, 0, 2), "arm_r": (2, 0, -2), "fore_l": (-22, 0, 0), "fore_r": (-18, 0, 0), "leg_l": (-5, 0, -4), "leg_r": (4, 0, 3), "shin_l": (7, 0, 0), "shin_r": (3, 0, 0)}

    def clip(name, f, keys, root=None, w=(12, 15, 1)):
        """Every key list starts and ends at the resting pose, so the clip blends in and out cleanly."""
        full = {}
        for b in set(rest) | set(keys):
            r = rest.get(b, z)
            full[b] = [(0, r)] + [(t, v if isinstance(v, tuple) else (v, 0, 0)) for t, v in keys.get(b, [])] + [(f, r)]
        m.action(name, f, {**full, **wings(f, *w)}, root=[(0, z)] + (root or []) + [(f, z)])

    # second blow: a backhand across the body
    clip("attack2", 12, {"hips": [(3, (0, -26, 0)), (6, (0, 24, 0))], "chest": [(3, (0, -34, 0)), (6, (-4, 34, 0)), (8, (-4, 30, 0))], "head": [(3, (0, 46, 0)), (6, (2, -46, 0))],
                         "arm_r": [(3, (-60, 0, -46)), (6, (-92, 0, 58)), (8, (-86, 0, 66))], "fore_r": [(3, -100), (6, -8), (8, -4)], "arm_l": [(3, (20, 0, -24)), (6, (44, 0, -18))], "fore_l": [(6, -60)],
                         "leg_r": [(6, -26)], "shin_r": [(6, 28)], "leg_l": [(6, 20)], "skirt_f": [(6, (-14, 10, 0))], "hair": [(3, (0, 0, 14)), (6, (0, 0, -18))]}, [(6, (0, -0.04, -0.04))])
    # third blow: a full spin that ends with both palms thrown forward
    clip("attack3", 18, {"hips": [(3, (0, 40, 0)), (10, (0, -330, 0)), (12, (0, -360, 0)), (17, (0, -360, 0))], "chest": [(3, (10, 20, 0)), (10, (-10, 0, 0)), (13, (-14, 0, 0))], "head": [(3, (0, -30, 0)), (10, (10, 0, 0)), (13, (12, 0, 0))],
                         "arm_l": [(3, (0, 0, -80)), (8, (-20, 0, -86)), (11, (-94, 0, 12)), (14, (-90, 0, 12))], "arm_r": [(3, (0, 0, 80)), (8, (-20, 0, 86)), (11, (-94, 0, -12)), (14, (-90, 0, -12))], "fore_l": [(3, -20), (9, -80), (11, -4), (14, -8)], "fore_r": [(3, -20), (9, -80), (11, -4), (14, -8)],
                         "hand_l": [(11, 50), (14, 46)], "hand_r": [(11, 50), (14, 46)], "leg_l": [(3, -10), (7, (-34, 0, -10)), (11, -32)], "shin_l": [(7, 60), (11, 36)], "leg_r": [(11, 24)], "skirt_f": [(7, -34)], "skirt_b": [(7, 34)], "hair": [(7, (-24, 0, 10)), (12, (20, 0, 0))]},
         [(3, (0, -0.05, 0)), (7, (0, 0.10, -0.02)), (11, (0, -0.05, -0.08)), (14, (0, -0.04, -0.08))], (22, 10, 2))
    # throws a creature out of the pouch: reach to the hip, wind up, step and let go
    clip("throw", 22, {"hips": [(4, (0, 16, 0)), (9, (0, 46, 0)), (13, (0, -26, 0)), (17, (0, -20, 0))], "chest": [(4, (-10, 14, 0)), (9, (14, 34, 0)), (13, (-22, -34, 0)), (17, (-16, -26, 0))], "head": [(4, (-18, 10, 0)), (9, (4, -60, 0)), (13, (14, 44, 0)), (17, (8, 34, 0))],
                       "arm_r": [(4, (14, 0, 6)), (9, (40, 0, 88)), (11, (-90, 0, 70)), (13, (-128, 0, 12)), (17, (-40, 0, -16))], "fore_r": [(4, -72), (9, -96), (11, -80), (13, -4), (17, -20)], "hand_r": [(9, -30), (13, 40)],
                       "arm_l": [(4, (0, 0, -10)), (9, (-88, 0, -14)), (13, (30, 0, -46)), (17, (20, 0, -30))], "fore_l": [(9, -10), (13, -70)], "leg_l": [(4, -8), (9, (-58, 0, -4)), (13, -36), (17, -30)], "shin_l": [(9, 60), (13, 34), (17, 30)], "leg_r": [(9, 8), (13, 28), (17, 20)], "shin_r": [(9, 14), (13, 18), (17, 26)], "foot_r": [(13, 30)],
                       "hair": [(9, (0, 0, 14)), (13, (26, 0, -14))], "skirt_f": [(9, -26), (13, -8)], "skirt_b": [(13, 26)]}, [(4, (0, -0.03, 0.02)), (9, (0, 0.02, 0.05)), (13, (0, -0.07, -0.12)), (17, (0, -0.06, -0.10))])
    # a power: gathers light at the waist, then opens her arms to the sky
    clip("cast", 26, {"hips": [(7, (-10, 0, 0)), (12, (6, 0, 0))], "chest": [(7, (-24, 0, 0)), (12, (20, 0, 0)), (20, (18, 0, 0))], "head": [(7, (-26, 0, 0)), (12, (26, 0, 0)), (20, (22, 0, 0))], "arm_l": [(7, (-46, 0, 26)), (12, (-150, 0, -40)), (20, (-146, 0, -46))], "arm_r": [(7, (-46, 0, -26)), (12, (-150, 0, 40)), (20, (-146, 0, 46))],
                      "fore_l": [(7, (-98, 0, 0)), (12, -6), (20, -10)], "fore_r": [(7, (-98, 0, 0)), (12, -6), (20, -10)], "hand_l": [(12, 40)], "hand_r": [(12, 40)], "leg_l": [(7, -46), (12, (-4, 0, -10)), (20, (-4, 0, -10))], "leg_r": [(7, -42), (12, (4, 0, 10)), (20, (4, 0, 10))], "shin_l": [(7, 84), (12, 4)], "shin_r": [(7, 80), (12, 4)],
                      "foot_l": [(12, 40), (20, 36)], "foot_r": [(12, 40), (20, 36)], "hair": [(7, 20), (12, -26)], "skirt_f": [(7, 10), (12, -30), (20, -24)], "skirt_b": [(12, 30), (20, 24)]}, [(7, (0, -0.17, 0)), (12, (0, 0.10, 0)), (20, (0, 0.08, 0))], (32, 0, 4))
    clip("land", 12, {"chest": [(3, -22)], "head": [(3, 12)], "arm_l": [(2, (-10, 0, -70)), (5, (10, 0, -30))], "arm_r": [(2, (-10, 0, 70)), (5, (10, 0, 30))], "leg_l": [(3, -58), (7, -20)], "leg_r": [(3, -50), (7, -14)], "shin_l": [(3, 100), (7, 34)], "shin_r": [(3, 92), (7, 28)], "foot_l": [(3, -34)], "foot_r": [(3, -34)], "hair": [(2, -30), (5, 26)], "skirt_f": [(2, -30)], "skirt_b": [(2, 30)]}, [(3, (0, -0.24, 0)), (8, (0, 0.01, 0))])
    # a hop with one fist in the air
    clip("cheer", 40, {"chest": [(5, -16), (10, (14, 0, 6)), (24, (10, 0, 6))], "head": [(5, -14), (10, (18, 0, 10)), (24, (14, 0, 10))], "arm_r": [(5, (20, 0, 8)), (10, (-172, 0, 10)), (15, (-150, 0, 10)), (20, (-172, 0, 10)), (28, (-160, 0, 10))], "fore_r": [(5, -90), (10, -8), (15, -46), (20, -8), (28, -20)], "arm_l": [(5, (20, 0, -8)), (10, (10, 0, -46)), (28, (14, 0, -40))], "fore_l": [(10, -90), (28, -86)],
                       "leg_l": [(5, -44), (10, (10, 0, -6)), (15, -30), (20, 0)], "shin_l": [(5, 80), (10, 70), (15, 52), (20, 8)], "leg_r": [(5, -40), (10, 4), (15, -28), (20, 0)], "shin_r": [(5, 74), (10, 14), (15, 50), (20, 8)], "foot_r": [(10, 44)], "hair": [(5, 14), (10, -28), (15, 22)], "skirt_f": [(10, -24)], "skirt_b": [(10, 24)]}, [(5, (0, -0.16, 0)), (10, (0, 0.24, 0)), (15, (0, -0.10, 0)), (20, z), (30, z)], (30, 0, 5))
    # looks over her shoulder at her wings, stretches, rises on her toes
    clip("fidget", 90, {"hips": [(10, (0, 14, 0)), (30, (0, 14, 0)), (44, z)], "chest": [(10, (0, 20, 0)), (30, (0, 20, 0)), (46, (12, 0, 0)), (66, (14, 0, 0))], "head": [(10, (-6, 54, 0)), (30, (-6, 50, 6)), (46, (20, 0, 0)), (66, (22, 0, 0)), (78, (-4, -14, 0))],
                        "arm_l": [(12, (16, 0, -30)), (30, (16, 0, -30)), (46, (-160, 0, 16)), (66, (-164, 0, 18))], "arm_r": [(12, (6, 0, 0)), (30, (6, 0, 0)), (46, (-160, 0, -16)), (66, (-164, 0, -18))], "fore_l": [(12, -30), (46, -40), (66, -30)], "fore_r": [(46, -40), (66, -30)],
                        "foot_l": [(40, z), (50, 34), (64, 34), (72, z)], "foot_r": [(40, z), (50, 34), (64, 34), (72, z)], "hair": [(10, (0, 0, 10)), (46, -18), (66, -16)]}, [(40, z), (50, (0, 0.05, 0)), (64, (0, 0.05, 0)), (72, z)], (9, 12, 5))

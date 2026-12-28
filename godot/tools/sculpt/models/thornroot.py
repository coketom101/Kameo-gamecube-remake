"""Thornroot (original design): the warden of the grove, a stag that stands like a tall, quiet guardian. Braided roots for muscles, wooden
hands, a cape and collar of leaves, a kilt of ferns, hooves, and branches for antlers that flower when it is pleased.
Stage 1 fills the crown with leaves, stage 2 puts a blossoming tree on it."""
import math

import hero
from coat import vane
from hero import off
from k64blend import T, S, RX, RY, RZ
from mathutils import Vector
from quad import absolute, bez, spike, tube

BARK = (0.46, 0.33, 0.21)
BARK_D = (0.29, 0.20, 0.13)
BARK_L = (0.64, 0.49, 0.31)
MOSS = (0.38, 0.56, 0.20)
LEAF = (0.36, 0.66, 0.22)
LEAF_L = (0.62, 0.84, 0.34)
HOOF = (0.18, 0.13, 0.10)
FACE = (0.80, 0.68, 0.48)
BUD = (1.0, 0.55, 0.74)
BUD_L = (1.0, 0.82, 0.62)
EYE = (0.55, 0.90, 0.30)
DARK = (0.05, 0.04, 0.03)

J = dict(hip=(0.112, 0.94, 0.03), knee=(0.170, 0.590, -0.070), ankle=(0.180, 0.200, 0.110), shoulder=(0.262, 1.430, 0.0), elbow=(0.370, 1.140, 0.025), wrist=(0.410, 0.850, -0.055),
         waist=(0, 1.08, 0.02), chest=(0, 1.25, 0.01), neck=(0, 1.515, 0.0), head=(0, 1.600, -0.02), jaw=(0, 1.670, -0.090))


def leaf(m, col, p, yaw, pitch, L, stage=None):
    """One pointed leaf lying along its own -Z."""
    X = T(*(Vector(p) + m.offset)) @ RY(yaw) @ RX(pitch)
    q = [tuple(X @ Vector((0, L * h, -L * z)) - m.offset) for h, z in ((0, -0.04), (0.05, 0.40), (0.0, 0.96))]
    up = X.to_3x3() @ Vector((0, 1, 0))
    vane(m, col, tuple(min(c * 1.15 + 0.04, 1) for c in col), q, L * 0.27, lambda t: up, notch=False, veins=True, n=3 if m.cur_stage == 0 else 2)


def blossom(m, p, r, up=(0, 1, 0)):
    """Five petals and a bright middle, facing along up."""
    was, m.detail = m.detail, 1.0  # small and many
    X = T(*p) @ RY(math.atan2(up[0], up[2])) @ RX(math.acos(max(-1, min(1, up[1])))) 
    for i in range(5):
        m.sphere(BUD, r * 0.62, X @ RY(i * math.tau / 5) @ T(0, r * 0.25, -r * 0.62) @ RX(0.45) @ S(0.80, 0.28, 1.0), segs=7, rings=5)
    m.sphere(BUD_L, r * 0.34, X @ T(0, r * 0.30, 0), segs=7, rings=5)
    m.detail = was


def branch(sx):
    return bez((sx * 0.050, 1.835, -0.050), (sx * 0.215, 1.965, 0.035), (sx * 0.250, 2.215, -0.055), 9)


TINES = ((2, (0.030, 0.095, -0.130)), (4, (0.140, 0.080, 0.040)), (6, (-0.055, 0.130, 0.030)))


def antler(m, sx):
    q = branch(sx)
    tube(m, BARK_L, q, [0.030, 0.029, 0.027, 0.025, 0.023, 0.021, 0.018, 0.015, 0.011, 0.005])
    for i, (k, d) in enumerate(TINES):
        a = q[k]
        b = off(a, sx * d[0], d[1], d[2])
        tube(m, BARK_L, bez(a, off(hero.lerp(a, b, 0.5), sx * 0.02, -0.018, 0), b, 4), [0.020, 0.018, 0.015, 0.011, 0.004])
        for j in range(2):
            leaf(m, LEAF if j else LEAF_L, b, sx * (0.9 + j * 1.7) + i, 0.5 - j * 0.3, 0.110)


def hoof(m, s, x, W):
    m.limb(BARK, W, (W[0], 0.105, W[2] - 0.055), 0.042, 0.045)
    m.blend = 0.008
    for t in (-1, 1):
        m.sphere(HOOF, 1.0, T(W[0] + t * 0.030, 0.045, W[2] - 0.090) @ RY(-t * 0.12) @ S(0.034, 0.048, 0.066))
    for k in range(6):       # a cuff of leaves over the hoof
        q = k * math.tau / 6
        leaf(m, LEAF if k % 2 else LEAF_L, (W[0] + math.sin(q) * 0.036, W[1] + 0.010, W[2] - 0.010 - math.cos(q) * 0.036), -q, -0.95, 0.125)


def braid(m, bone, a, b, r, turns, k0=0.0, w=0.020, cols=(BARK_L, BARK_D)):
    """Roots wound round a limb."""
    absolute(m, bone)
    d = (Vector(b) - Vector(a))
    u = d.normalized()
    e1 = u.cross(Vector((0, 0, 1))).normalized()
    e2 = u.cross(e1)
    for k, c in enumerate(cols):
        pts = []
        for i in range(9):
            t = i / 8
            an = k0 + k * math.tau / len(cols) + turns * math.tau * t
            rr = r[0] + (r[1] - r[0]) * t
            pts.append(tuple(Vector(a) + d * t + (e1 * math.cos(an) + e2 * math.sin(an)) * rr))
        m.blend = 0.008
        tube(m, c, pts, [w * (0.55 + 0.45 * math.sin(math.pi * i / 8)) for i in range(9)])


def build():
    m = hero.start("thornroot", J, 19000, 1.05, ((0, 1.00, 0.13),))
    m.glows(BUD, BUD_L)
    m.PAINT, m.RAGGED = 0.0032, 0.010
    m.dense = lambda p: 1 + 1.4 * ((p[:, 1] > 1.58) & (p[:, 1] < 1.90))
    m.surf = {HOOF: "horn", DARK: "eye", LEAF: "cloth", LEAF_L: "cloth", FACE: "skin", MOSS: "fur", "*": "wood"}
    hero.torso(m, BARK, BARK, 0.222, 0.128, 0.132, pecs=0.95)
    hero.arms(m, BARK, 0.074, 0.072, 0.130, fingers=4, Hc=BARK_D)
    hero.legs(m, BARK, 0.118, 0.078, foot=hoof)
    absolute(m, "chest")
    m.blend = 0.03
    m.limb(BARK, (0, 1.47, 0.0), (0, 1.65, -0.025), 0.072, 0.066)
    for sx in (-1, 1):       # roots laid over chest and belly
        for k in range(4):
            y0 = 1.470 - 0.045 * k
            q = bez((sx * (0.235 - 0.02 * k), y0, -0.040), (sx * (0.130 - 0.01 * k), y0 - 0.050, -0.200), (sx * 0.012, 1.270 - 0.062 * k, -0.140), 8)
            absolute(m, "chest" if k < 3 else "spine")
            m.blend = 0.008
            tube(m, (BARK_L, BARK_D, BARK_L, BARK)[k], hero.onto(m, q, (0, 0, 1), 0.002), [0.010, 0.014, 0.017, 0.018, 0.018, 0.017, 0.015, 0.012, 0.008])
        absolute(m, "spine")
        q = bez((sx * 0.120, 1.230, -0.05), (sx * 0.050, 1.120, -0.150), (sx * 0.085, 1.000, -0.08), 7)
        tube(m, BARK_L, hero.onto(m, q, (0, 0, 1), 0.002), [0.010, 0.013, 0.015, 0.015, 0.014, 0.012, 0.010, 0.007])
    back = {(r, i): hero.onto(m, [((i - (5 - r % 2) / 2) * (0.082 + 0.004 * r), 1.550 - 0.085 * r, 0.3)], (0, 0, -1), 0.006 + 0.006 * r)[0] for r in range(6) for i in range(6 - r % 2)}
    for s, x, f in hero.sides(J):
        A, B, W, H, K, L = (f(k) for k in ("shoulder", "elbow", "wrist", "hip", "knee", "ankle"))
        braid(m, "arm_" + s, off(A, 0, -0.03, 0), B, (0.074, 0.054), 0.85 * x, 0.4)
        braid(m, "fore_" + s, B, W, (0.064, 0.044), -1.0 * x, 0.9)
        braid(m, "leg_" + s, off(H, x * 0.02, -0.10, 0), K, (0.105, 0.066), 0.7 * x, 0.2, 0.024)
        braid(m, "shin_" + s, K, L, (0.062, 0.042), -1.0 * x, 0.6)
        absolute(m, "arm_" + s)
        for r in range(2):   # leaves on the shoulders
            for i in range(5):
                a = (i - 2) * 0.60 + 0.25 * r
                leaf(m, (LEAF, LEAF_L, MOSS)[(i + r) % 3], off(A, x * (0.020 + 0.045 * r) * math.cos(a), 0.090 - 0.045 * r, 0.070 * math.sin(a)), -x * math.pi / 2 - a * x, -0.35 - 0.45 * r, 0.190)
        absolute(m, "fore_" + s)
        for i in range(5):   # a guard of leaves and thorns
            a = (i - 2) * 0.60
            c = hero.lerp(B, W, 0.72)
            leaf(m, LEAF if i % 2 else LEAF_L, off(c, x * math.cos(a) * 0.036, 0.0, math.sin(a) * 0.040), -x * math.pi / 2 - a * x, 1.05, 0.150)
        for i in range(3):
            c = hero.lerp(B, W, 0.15 + 0.22 * i)
            m.blend = 0.006
            spike(m, BARK_L, off(c, x * 0.040, 0, 0.022), off(c, x * 0.085, 0.045, 0.065), 0.017, n=5)
    # kilt of ferns on a belt of vine
    absolute(m, "hips")
    for r, (N, y, L, half) in enumerate(((13, 0.985, 0.36, 0.5), (13, 1.000, 0.25, 0.0))):
        for i in range(N):
            a = (i + half) * math.tau / N
            leaf(m, (LEAF, MOSS, LEAF_L)[(i + r) % 3], (math.sin(a) * 0.150, y, 0.022 - math.cos(a) * 0.128), -a, (-0.98 if abs(math.cos(a)) < 0.75 else -1.24) + 0.10 * r, L * (1.12 if abs(math.cos(a)) > 0.8 else 0.95))
    for k in range(2):
        hero.belt(m, BARK_L if k else BARK_D, 1.010 - 0.020 * k, 0.136, 0.128, 0.020, 0.015, None, 0.016 * (-1) ** k)
    # collar and cape
    for r in range(3):
        N = 11 - r
        for i in range(N):
            a = (i - (N - 1) / 2) * 0.42
            absolute(m, "chest")
            leaf(m, (LEAF, LEAF_L, LEAF, MOSS)[(i + r) % 4], (math.sin(a) * (0.066 + 0.030 * r), 1.590 - 0.040 * r, -0.012 - math.cos(a) * (0.060 + 0.030 * r)), -a, -0.95 + 0.12 * (i % 2), 0.205)
    for r in range(6):
        N = 6 - (r % 2)
        for i in range(N):
            x = (i - (N - 1) / 2) * (0.082 + 0.004 * r)
            absolute(m, "chest" if r < 4 else "spine")
            p = back[r, i]
            leaf(m, (LEAF, LEAF_L, MOSS, LEAF)[(i * 2 + r) % 4], p, math.pi - x * 1.6, -1.12, 0.235 + 0.012 * r)
    with hero.bigger(m, (0, 1.61, -0.02), 1.12):
        head(m)
    absolute(m, "tail1")
    m.blend = 0.02
    m.limb(BARK, (0, 1.00, 0.12), (0, 1.02, 0.21), 0.036, 0.020)
    for i in range(7):
        q = i * 2.4
        leaf(m, (LEAF, LEAF_L, MOSS)[i % 3], (0, 1.0 + 0.004 * i, 0.150 + 0.008 * i), math.pi + math.sin(q) * 0.7, math.cos(q) * 0.5 - 0.3, 0.19)
    m.cur_stage = 0
    hero.clips(m, ("tail1",), stride=32, run=50, heavy=0.8)
    return m


def head(m):
    absolute(m, "head")
    m.blend = 0.036
    m.sphere(BARK, 0.106, T(0, 1.745, -0.035) @ S(0.94, 1.0, 1.05))
    m.sphere(BARK, 0.078, T(0, 1.690, -0.070) @ S(0.96, 0.85, 0.95))
    m.blend = 0.022
    m.limb(FACE, (0, 1.735, -0.120), (0, 1.680, -0.215), 0.052, 0.036)
    m.sphere(FACE, 1.0, T(0, 1.795, -0.105) @ S(0.045, 0.060, 0.040))
    m.blend = 0.006
    m.sphere(HOOF, 0.022, T(0, 1.688, -0.246) @ S(1.35, 0.85, 0.7))
    m.blend = 0.003
    m.sphere(DARK, 1.0, T(0, 1.6540, -0.185) @ S(0.034, 0.0040, 0.050))
    for sx in (-1, 1):
        m.blend = 0.010
        m.sphere(FACE, 0.036, T(sx * 0.055, 1.700, -0.105) @ S(0.9, 0.9, 0.9))
        for k in range(2):   # ears are leaves
            leaf(m, LEAF_L if k else LEAF, (sx * 0.082, 1.775 - 0.012 * k, 0.000 - 0.006 * k), -sx * 1.62, 0.18 - 0.20 * k, 0.215 - 0.035 * k)
        m.blend = 0.008
        tube(m, BARK_D, bez((sx * 0.018, 1.778, -0.150), (sx * 0.050, 1.808, -0.143), (sx * 0.100, 1.796, -0.080), 6), [0.009, 0.014, 0.016, 0.016, 0.013, 0.010, 0.005])
        e = T(sx * 0.0520, 1.757, -0.1240) @ RY(-sx * 0.46) @ RZ(sx * 0.16)
        m.blend = 0.003
        m.sphere(DARK, 0.0285, e @ T(0, 0, 0.006) @ S(1.18, 0.92, 0.68))
        m.eye(e, 0.0250, 0.0210, EYE, iris_r=0.90, pupil=(0.50, 0.54), white=(0.96, 0.97, 0.86), depth=0.80, lid=0.15)
        m.blend = 0.010
        antler(m, sx)
    for i in range(9):       # hair of leaves
        x = (i % 3 - 1) * 0.044
        r = i // 3
        leaf(m, (LEAF, MOSS, LEAF_L)[i % 3], (x, 1.842 - 0.050 * r - abs(x) * 0.3, -0.030 + 0.052 * r), math.pi - x * 5, 0.10 - 0.42 * r, 0.190)
    m.force_clay = False
    for sx in (-1, 1):       # blossoms at the ends of the antlers
        q = branch(sx)
        for p in [q[9]] + [off(q[k], sx * d[0], d[1], d[2]) for k, d in TINES[:2]]:
            blossom(m, p, 0.042)
    m.force_clay = True
    absolute(m, "jaw")
    m.blend = 0.010
    m.limb(FACE, (0, 1.648, -0.095), (0, 1.640, -0.195), 0.034, 0.023)
    for i in range(5):       # a beard of leaves
        x = (i - 2) * 0.020
        leaf(m, LEAF if i % 2 else MOSS, (x, 1.632, -0.150 + abs(x)), -x * 9, -1.30, 0.165 - 0.018 * abs(i - 2))
    for sx in (-1, 1):       # stage 1: the antlers leaf out
        absolute(m, "head", 1)
        for i in range(16):
            a = i * 2.4
            p = branch(sx)[min(9, 2 + i // 2)]
            leaf(m, LEAF if i % 3 else LEAF_L, off(p, 0.02 * math.sin(a), 0.01 * (i % 2), 0.02 * math.cos(a)), a, 0.4 * math.cos(a * 2), 0.165)
    absolute(m, "head", 2)   # stage 2: a whole crown in blossom
    for i in range(48):
        t = (i + 0.5) / 48
        a, u = i * 2.4, math.acos(1 - 1.35 * t)
        d = (math.sin(u) * math.cos(a), math.cos(u), math.sin(u) * math.sin(a))
        leaf(m, (LEAF, LEAF_L, MOSS, LEAF)[i % 4], (d[0] * 0.34, 2.130 + d[1] * 0.19, 0.010 + d[2] * 0.28), math.atan2(-d[0], -d[2]), 0.70 * (math.asin(max(-1, min(1, d[1]))) - math.pi / 2), 0.27)
    m.force_clay = False
    for i in range(20):
        t = (i + 0.5) / 20
        a, u = i * 2.4 + 1, math.acos(1 - 1.3 * t)
        d = (math.sin(u) * math.cos(a), math.cos(u), math.sin(u) * math.sin(a))
        blossom(m, (d[0] * 0.44, 2.140 + d[1] * 0.27, 0.010 + d[2] * 0.37), 0.055 + 0.011 * (i % 3), d)
    m.force_clay = True
    m.cur_stage = 0

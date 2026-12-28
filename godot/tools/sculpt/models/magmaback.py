"""Magmaback (original design): a smith of the deep fires, cut from basalt. A boxer's shoulders and huge stone forearms, molten seams
across chest and arms, curled horns, a beard of glowing coals, an iron belt and a scorched leather apron.
Stage 1 adds basalt columns on the shoulders, stage 2 a burning ridge down the back."""
import math

import hero
from hero import off
from k64blend import T, S, RX, RY, RZ
from quad import absolute, bez, spike, tube

ROCK, ROCK_L, ROCK_D, BELLY = (0.31, 0.26, 0.26), (0.50, 0.44, 0.41), (0.16, 0.13, 0.14), (0.42, 0.29, 0.23)
HOT, IVORY, EYE, DARK = (1.0, 0.50, 0.10), (0.86, 0.74, 0.54), (1.0, 0.70, 0.16), (0.06, 0.04, 0.04)
APRON, IRON, STRAP = (0.30, 0.15, 0.09), (0.46, 0.42, 0.42), (0.15, 0.10, 0.09)

J = dict(hip=(0.215, 1.02, 0.05), knee=(0.300, 0.590, -0.025), ankle=(0.325, 0.170, 0.070), shoulder=(0.560, 1.735, 0.0), elbow=(0.755, 1.310, 0.040), wrist=(0.830, 0.905, -0.100),
         waist=(0, 1.20, 0.04), chest=(0, 1.44, 0.02), neck=(0, 1.850, -0.03), head=(0, 1.910, -0.08), jaw=(0, 1.960, -0.200))


def boot(m, s, x, W):
    m.sphere(ROCK_D, 1.0, T(W[0], 0.105, W[2] - 0.075) @ S(0.145, 0.100, 0.215))
    m.blend = 0.010
    for t in (-1, 0, 1):
        m.box(ROCK_L if t else ROCK, (0.046, 0.046, 0.058), T(W[0] + t * 0.092, 0.060, W[2] - 0.262 + abs(t) * 0.035) @ RY(-t * 0.2))


def build():
    m = hero.start("magmaback", J, 20000, 1.8)
    m.RAGGED, m.PAINT = 0.022, 0.0045
    m.surf = {BELLY: "stone", IVORY: "horn", DARK: "eye", APRON: "leather", STRAP: "leather", IRON: "metal", "*": "stone"}
    m.glows(HOT)
    m.dense = lambda p: 1 + 1.2 * ((p[:, 1] > 1.88) & (p[:, 2] < 0.05))
    hero.torso(m, ROCK, BELLY, 0.460, 0.275, 0.275, pecs=1.10, seam=ROCK)
    hero.arms(m, ROCK, 0.165, 0.195, 0.290, fingers=4, Hc=ROCK_L)
    hero.legs(m, ROCK_D, 0.205, 0.155, Lc=ROCK, foot=boot)
    absolute(m, "chest")
    m.blend = 0.06
    m.limb(ROCK, (0, 1.80, 0.0), (0, 1.99, -0.08), 0.185, 0.165)
    m.sphere(ROCK, 1.0, T(0, 1.80, 0.10) @ S(0.36, 0.16, 0.20))
    for r in range(4):       # slabs of basalt down the back
        for i in range(4 - r % 2):
            x = (i - (3 - r % 2) / 2) * 0.200
            absolute(m, "chest" if r < 3 else "spine")
            m.blend = 0.012
            p = hero.onto(m, [(x, 1.850 - r * 0.150, 0.3)], (0, 0, -1), -0.010)[0]
            m.box((ROCK_L, ROCK, ROCK_D)[(i + r) % 3], (0.086, 0.076, 0.046), T(*p) @ RY(x * 1.3) @ RX(0.42 - r * 0.24) @ RZ(0.10 * (-1) ** i))
    for s, x, f in hero.sides(J):
        A, B, W = f("shoulder"), f("elbow"), f("wrist")
        absolute(m, "arm_" + s)
        for k in range(3):   # shoulder slabs
            m.blend = 0.014
            m.box((ROCK_L, ROCK_D, ROCK)[k], (0.140 - 0.012 * k, 0.042, 0.150), T(A[0] + x * (0.045 + 0.105 * k), A[1] + 0.190 - 0.075 * k * k, A[2]) @ RZ(-x * (0.30 + 0.42 * k)) @ RY(0.12 * (-1) ** k))
        absolute(m, "fore_" + s)
        m.blend = 0.014
        for i, (t, a) in enumerate(((0.26, 0.2), (0.30, 1.5), (0.52, 0.8), (0.55, 2.1), (0.56, -0.4), (0.78, 0.2), (0.80, 1.5))):
            c = hero.lerp(B, W, t)
            r = 0.150 - 0.030 * t
            m.box((ROCK_L, ROCK, ROCK_D)[i % 3], (0.080, 0.072, 0.045), T(c[0] + x * math.cos(a) * r, c[1], c[2] + math.sin(a) * r) @ RY(-x * a if x > 0 else math.pi + a) @ RY(math.pi / 2) @ RZ(0.12 * (-1) ** i))
        m.blend = 0.006
        m.sphere(IRON, 0.150, T(*hero.lerp(B, W, 0.965)) @ RZ(x * 0.18) @ S(1, 0.30, 1.05))
        for i in range(6):
            a = i * math.tau / 6
            c = hero.lerp(B, W, 0.965)
            m.sphere(IRON, 0.022, T(c[0] + math.sin(a) * 0.146, c[1], c[2] + math.cos(a) * 0.152))
        K, L = f("knee"), f("ankle")
        absolute(m, "shin_" + s)
        m.blend = 0.012
        m.box(ROCK_L, (0.078, 0.082, 0.040), T(K[0], K[1] + 0.005, K[2] - 0.140) @ RX(0.12))
        m.box(ROCK, (0.070, 0.095, 0.034), T(K[0], K[1] - 0.175, K[2] - 0.080) @ RX(-0.12))
    # iron belt, apron, strap
    hero.belt(m, IRON, 1.115, 0.312, 0.280, 0.040, 0.056)
    absolute(m, "hips")
    m.blend = 0.006
    for i in range(12):
        a = (i + 0.5) * math.tau / 12
        m.sphere(STRAP, 0.024, T(math.sin(a) * 0.335, 1.115, 0.040 - math.cos(a) * 0.302))
    m.box(IRON, (0.105, 0.085, 0.030), T(0, 1.115, -0.268))
    m.box(STRAP, (0.070, 0.052, 0.030), T(0, 1.115, -0.280))
    hero.flap(m, APRON, STRAP, 1.080, 0.480, 0.215, -0.235, 0.075, n=11)
    hero.flap(m, APRON, STRAP, 1.080, 0.600, 0.200, 0.300, 0.060, back=True)
    absolute(m, "chest")
    q = bez((0.400, 1.800, -0.150), (0.02, 1.560, -0.440), (-0.330, 1.230, -0.180), 16)
    for dy in (-0.026, 0, 0.026):
        tube(m, STRAP, [off(p, dy, -dy, 0) for p in q], [0.024] * 17)
    m.box(IRON, (0.046, 0.046, 0.018), T(0.085, 1.620, -0.318) @ RX(0.2) @ RZ(0.7))
    with hero.bigger(m, (0, 1.93, -0.08), 1.10):
        head(m)
    seams(m)
    for s, x, f in hero.sides(J):
        for i in range(3):   # stage 1: columns
            absolute(m, "arm_" + s, 1)
            m.blend = 0.012
            m.cyl(ROCK_L if i % 2 else ROCK, 0.082, 0.062, 0.40 - 0.08 * i, T(x * (0.490 + 0.135 * i), 1.900 - 0.055 * i, 0.02 + 0.06 * (i % 2)) @ RZ(-x * (0.10 + 0.32 * i)), segs=6)
    m.force_clay = False
    for i in range(5):       # stage 2: a ridge of fire
        absolute(m, "chest" if i < 4 else "spine", 2)
        y, z = 1.930 - i * 0.150, 0.200 + (0.0, 0.105, 0.135, 0.120, 0.075)[i]
        m.tongue(HOT, bez((0, y, z - 0.05), (0, y + 0.06, z + 0.18), (0, y + 0.34 - 0.03 * i, z + 0.30), 6), [0.070, 0.105, 0.098, 0.076, 0.050, 0.026, 0.003])
    m.cur_stage = 0
    m.force_clay = True
    hero.clips(m, (), stride=25, run=40, heavy=1.1)
    return m


def seams(m):
    """Molten light in the cracks."""
    m.force_clay = False

    def seam(bone, pts, r=0.022, d=(0, 0, 1)):
        absolute(m, bone)
        pts = hero.onto(m, pts, d, 0.004)
        n = len(pts)
        m.tongue(HOT, pts, [0.003] + [r * (0.8 + 0.4 * (i % 2)) for i in range(n - 2)] + [0.003], sides=6)
    for s, x, f in hero.sides(J):
        A, B, W = f("shoulder"), f("elbow"), f("wrist")
        seam("chest", [(x * 0.045, 1.700, -0.300), (x * 0.135, 1.660, -0.352), (x * 0.175, 1.720, -0.345), (x * 0.285, 1.690, -0.325), (x * 0.330, 1.760, -0.260)])
        seam("chest", [(x * 0.030, 1.560, -0.315), (x * 0.070, 1.625, -0.338), (x * 0.040, 1.690, -0.318), (x * 0.075, 1.770, -0.285)], 0.018)
        seam("spine", [(x * 0.050, 1.420, -0.262), (x * 0.115, 1.385, -0.258), (x * 0.090, 1.320, -0.256), (x * 0.165, 1.270, -0.225)], 0.017)
        seam("arm_" + s, [off(A, x * 0.080, -0.110, -0.200), off(A, x * 0.150, -0.175, -0.182), off(A, x * 0.100, -0.250, -0.182), off(A, x * 0.180, -0.345, -0.135)])
        seam("fore_" + s, [off(B, x * 0.030, -0.040, -0.215), off(B, x * 0.100, -0.120, -0.215), off(B, x * 0.030, -0.200, -0.232), off(B, x * 0.105, -0.310, -0.205)], 0.024)
        seam("leg_" + s, [(x * 0.330, 0.940, -0.140), (x * 0.385, 0.860, -0.120), (x * 0.340, 0.790, -0.150), (x * 0.390, 0.700, -0.120)], 0.018, (-x * 0.8, 0, 1))
        for i in range(3):   # between the knuckles
            z = W[2] - 0.018 + (i - 1) * 0.074
            seam("hand_" + s, [(W[0] + x * 0.104, W[1] - 0.110, z), (W[0] + x * 0.116, W[1] - 0.180, z), (W[0] + x * 0.118, W[1] - 0.250, z)], 0.010, (-x, 0, 0))
    m.force_clay = True


def head(m):
    absolute(m, "head")
    m.blend = 0.050
    m.sphere(ROCK, 0.180, T(0, 2.080, -0.120) @ S(0.96, 0.98, 1.02))
    m.sphere(ROCK, 1.0, T(0, 1.985, -0.190) @ S(0.145, 0.095, 0.125))
    m.blend = 0.022
    m.sphere(ROCK_L, 1.0, T(0, 2.035, -0.290) @ S(0.052, 0.062, 0.050))                     # broad nose
    m.sphere(ROCK_L, 1.0, T(0, 1.985, -0.285) @ S(0.098, 0.036, 0.050))                     # upper lip
    m.blend = 0.012
    m.box(ROCK_L, (0.150, 0.026, 0.046), T(0, 2.146, -0.248) @ RX(-0.25))                   # the brow is one slab
    m.box(ROCK_D, (0.070, 0.075, 0.110), T(0, 2.235, -0.140) @ RX(0.10))
    for sx in (-1, 1):
        m.blend = 0.012
        m.box(ROCK, (0.045, 0.060, 0.100), T(sx * 0.120, 2.205, -0.120) @ RZ(-sx * 0.55))
        m.box(ROCK_L, (0.044, 0.034, 0.040), T(sx * 0.118, 2.025, -0.248) @ RY(-sx * 0.5) @ RZ(sx * 0.2))        # cheekbones
        m.box(ROCK_D, (0.030, 0.085, 0.052), T(sx * 0.164, 2.015, -0.140) @ RZ(sx * 0.12))                       # sideburns
        m.sphere(DARK, 0.0130, T(sx * 0.026, 2.012, -0.330) @ S(1.1, 0.7, 0.6))
        m.blend = 0.010
        q = bez((sx * 0.135, 2.175, -0.090), (sx * 0.430, 2.200, -0.030), (sx * 0.330, 2.440, -0.180), 12)
        tube(m, ROCK_D, q[:9], [0.062 * (1 - i / 12) ** 0.8 + 0.004 for i in range(9)])
        tube(m, IVORY, q[8:], [0.062 * (1 - i / 12) ** 0.8 + 0.005 for i in range(8, 13)])
        for i in (2, 4, 6):
            m.sphere(ROCK_L, 0.066 - 0.0045 * i, T(*q[i]) @ RY(sx * 0.2) @ RZ(-sx * (1.45 - 0.24 * i)) @ S(1, 0.16, 1))
        e = T(sx * 0.076, 2.078, -0.276) @ RY(-sx * 0.32) @ RZ(sx * 0.12)
        m.blend = 0.005
        m.sphere(DARK, 0.043, e @ T(0, 0, 0.012) @ S(1.15, 0.85, 0.62))
        m.eye(e, 0.040, 0.032, EYE, iris_r=0.82, pupil=(0.35, 0.40), white=(1.0, 0.86, 0.55), depth=0.80, lid=0.25)
    absolute(m, "jaw")
    m.blend = 0.022
    m.sphere(ROCK, 1.0, T(0, 1.918, -0.205) @ S(0.142, 0.058, 0.112))
    m.box(ROCK_L, (0.070, 0.040, 0.034), T(0, 1.905, -0.292))
    m.blend = 0.004
    m.sphere(DARK, 1.0, T(0, 1.954, -0.255) @ S(0.108, 0.007, 0.080))
    for i in range(7):       # a beard of basalt with glowing ends
        a = (i - 3) * 0.33
        p = (math.sin(a) * 0.118, 1.915, -0.205 - math.cos(a) * 0.092)
        L = 0.215 - 0.042 * abs(i - 3)
        e = off(p, math.sin(a) * 0.020, -L, -0.030)
        m.blend = 0.008
        tube(m, ROCK_D if i % 2 else ROCK, bez(p, off(p, 0, -L * 0.5, -0.035), e, 5), [0.034, 0.033, 0.030, 0.027, 0.024, 0.020])
        m.force_clay = False
        m.tongue(HOT, bez(off(e, 0, 0.020, 0), off(e, 0, -0.030, -0.010), off(e, 0, -0.075, 0.010), 4), [0.012, 0.024, 0.021, 0.012, 0.002], sides=6)
        m.force_clay = True
    for sx in (-1, 1):
        spike(m, IVORY, (sx * 0.084, 1.940, -0.290), (sx * 0.112, 2.030, -0.345), 0.021, n=5, bend=(sx * 0.012, -0.012, -0.012))

"""Voltick (original design): a knight of the old city, half man, half stag beetle. Plates of blue chitin edged in gold, wing cases worn like
a cloak, a forked horn like a tuning fork, a second pair of small arms held to the chest, and glass in belly and back that shines with
the lightning it has drunk. Touching it then is a bad idea."""
import math

import hero
from hero import off
from k64blend import T, S, RX, RY, RZ, loop, sinf
from quad import absolute, bez, spike, tube

SHELL, SHELL_L, GOLD = (0.16, 0.24, 0.40), (0.30, 0.46, 0.62), (0.78, 0.58, 0.24)
LEGC, BELLY, CLOTH = (0.13, 0.13, 0.20), (0.36, 0.34, 0.40), (0.42, 0.10, 0.16)
VOLT, VOLT_Y, EYE = (0.55, 0.92, 1.0), (1.0, 0.92, 0.45), (0.95, 0.75, 0.25)

J = dict(hip=(0.100, 0.620, 0.03), knee=(0.165, 0.360, -0.050), ankle=(0.180, 0.110, 0.040), shoulder=(0.235, 1.040, 0.0), elbow=(0.350, 0.805, 0.030), wrist=(0.390, 0.570, -0.060),
         waist=(0, 0.740, 0.02), chest=(0, 0.890, 0.01), neck=(0, 1.110, -0.01), head=(0, 1.140, -0.03), jaw=(0, 1.185, -0.110))
HEAD = ((0, 0.43, -0.42), 0.82, (0, 0.825, 0.360))    # the head is drawn round (0, 0.43, -0.42) and put on the neck


def boot(m, s, x, W):
    m.sphere(SHELL, 1.0, T(W[0], 0.055, W[2] - 0.045) @ S(0.060, 0.050, 0.095))
    m.blend = 0.008
    m.sphere(GOLD, 1.0, T(W[0], 0.075, W[2] - 0.060) @ RX(0.3) @ S(0.058, 0.012, 0.080))
    for t in (-1, 1):
        spike(m, LEGC, (W[0] + t * 0.026, 0.035, W[2] - 0.110), (W[0] + t * 0.040, 0.012, W[2] - 0.200), 0.024, n=4, bend=(0, 0.016, 0))


def build():
    m = hero.start("voltick", J, 15000, 0.92)
    for s, x in (("l", -1), ("r", 1)):
        m.bone("shell_" + s, (x * 0.060, 1.080, 0.110), "chest")
        m.bone("arm2_" + s, (x * 0.140, 0.880, -0.070), "chest")
    m.PAINT, m.RAGGED = 0.003, 0.004
    m.glows(VOLT, VOLT_Y)
    m.dense = lambda p: 1 + 0.8 * (p[:, 1] > 1.12)
    m.surf = {SHELL: "wet", SHELL_L: "wet", GOLD: "metal", LEGC: "horn", CLOTH: "cloth", "*": "skin"}
    hero.torso(m, LEGC, BELLY, 0.190, 0.112, 0.122, pecs=0.9, seam=SHELL)
    hero.arms(m, LEGC, 0.056, 0.058, 0.124, fingers=3, claw=GOLD, Hc=LEGC)
    hero.legs(m, LEGC, 0.090, 0.064, foot=boot)
    absolute(m, "chest")
    m.blend = 0.03
    m.limb(LEGC, (0, 1.06, 0), (0, 1.20, -0.040), 0.066, 0.066)
    m.blend = 0.010              # breastplate in two halves, collar
    m.sphere(SHELL, 1.0, T(0, 1.000, -0.072) @ RX(-0.12) @ S(0.178, 0.105, 0.078))
    m.sphere(SHELL_L, 1.0, T(0, 0.905, -0.070) @ S(0.142, 0.042, 0.072))
    for x in (-1, 1):
        tube(m, GOLD, hero.onto(m, bez((x * 0.165, 1.060, 0), (x * 0.140, 0.945, 0), (0, 0.925, 0), 8), (0, 0, 1), 0.0), [0.0085] * 9)
        tube(m, GOLD, hero.onto(m, bez((x * 0.110, 1.070, 0), (x * 0.060, 1.020, 0), (0, 0.990, 0), 6), (0, 0, 1), 0.0), [0.0070] * 7)
    tube(m, GOLD, hero.onto(m, [(0, 1.085 - 0.020 * i, 0) for i in range(9)], (0, 0, 1), 0.0), [0.0090] * 9)
    for i in range(18):
        a = i * math.tau / 18
        m.sphere(GOLD, 0.021, T(math.sin(a) * 0.108, 1.105 - 0.012 * math.cos(a), -0.018 - math.cos(a) * 0.092))
    for s, x, f in hero.sides(J):
        A, B, W, H, K, L = (f(k) for k in ("shoulder", "elbow", "wrist", "hip", "knee", "ankle"))
        absolute(m, "arm_" + s)
        for k in range(3):       # shoulder plates
            m.blend = 0.008
            X = T(A[0] + x * (0.016 + 0.034 * k), A[1] + 0.052 - 0.048 * k, A[2]) @ RZ(-x * (0.30 + 0.36 * k))
            m.sphere(SHELL if k != 1 else SHELL_L, 1.0, X @ S(0.092 - 0.006 * k, 0.034, 0.098 - 0.006 * k))
        spike(m, GOLD, off(A, x * 0.040, 0.075, 0), off(A, x * 0.105, 0.170, 0.015), 0.022, n=5)
        absolute(m, "fore_" + s)
        for t, r in ((0.30, 0.052), (0.56, 0.052), (0.82, 0.048)):
            m.sphere(SHELL_L if t == 0.56 else SHELL, 1.0, T(*off(hero.lerp(B, W, t), x * 0.018, 0, 0)) @ RZ(x * 0.16) @ S(r, 0.042, r * 1.15))
        m.sphere(GOLD, 0.046, T(*hero.lerp(B, W, 0.97)) @ RZ(x * 0.16) @ S(1, 0.24, 1.05))
        spike(m, LEGC, off(B, x * 0.010, 0, 0.018), off(B, x * 0.030, 0.050, 0.100), 0.020, n=4)
        absolute(m, "leg_" + s)
        m.sphere(SHELL, 1.0, T(*off(hero.lerp(H, K, 0.42), x * 0.036, 0, -0.022)) @ RZ(x * 0.22) @ S(0.066, 0.100, 0.080))
        absolute(m, "shin_" + s)
        m.sphere(GOLD, 0.036, T(K[0], K[1] + 0.005, K[2] - 0.052) @ S(1, 1.1, 0.6))
        m.sphere(SHELL_L, 1.0, T(*off(hero.lerp(K, L, 0.48), 0, 0, -0.022)) @ RX(-0.25) @ S(0.050, 0.090, 0.042))
        # the small second arms, folded on the ribs
        absolute(m, "arm2_" + s)
        m.blend = 0.008
        q = [(x * 0.140, 0.880, -0.070), (x * 0.215, 0.800, -0.125), (x * 0.110, 0.775, -0.215)]
        m.limb(LEGC, q[0], q[1], 0.026, 0.022)
        m.sphere(GOLD, 0.025, T(*q[1]))
        m.limb(SHELL_L, q[1], q[2], 0.024, 0.016)
        for d in (-1, 1):
            spike(m, LEGC, q[2], off(q[2], -x * 0.040, 0.030 * d, -0.045), 0.013, n=4, bend=(x * 0.006, 0.010 * d, -0.006))
        case(m, s, x)
    hero.belt(m, GOLD, 0.700, 0.122, 0.122, 0.020, 0.016)
    hero.belt(m, LEGC, 0.675, 0.126, 0.124, 0.020, 0.018, GOLD)
    hero.flap(m, CLOTH, GOLD, 0.665, 0.420, 0.064, -0.104, 0.040, n=7)
    m.force_clay = False         # the charge it carries
    for i in range(3):
        absolute(m, "spine")
        z = hero.onto(m, [(0, 0.830 - 0.052 * i, 0)])[0][2]
        m.sphere(VOLT, 1.0, T(0, 0.830 - 0.052 * i, z + 0.002) @ S(0.052 - 0.006 * i, 0.021, 0.018), segs=12, rings=7)
        absolute(m, "chest" if i < 2 else "spine")
        z = hero.onto(m, [(0, 1.030 - 0.100 * i, 0)], (0, 0, -1))[0][2]
        m.sphere(VOLT, 1.0, T(0, 1.030 - 0.100 * i, z) @ S(0.055, 0.042, 0.040), segs=12, rings=7)
    m.force_clay = True
    with hero.bigger(m, *HEAD):
        head(m)
    hero.clips(m, (), stride=28, run=48, heavy=0.9)
    z = (0, 0, 0)
    for name, (f, keys, _) in m.actions.items():
        k = {"idle": 1.0, "walk": 1.6, "run": 2.4}.get(name, 1.4)
        for s, x in (("l", -1), ("r", 1)):
            keys["shell_" + s] = loop(f, 12, lambda a, x=x: (-2 * k, 0, x * (3 + 2 * sinf(a * 2)) * k))
            keys["arm2_" + s] = loop(f, 12, lambda a, x=x: (sinf(a + x * .2) * 5 * k, x * sinf(a) * 5 * k, 0))
    f, keys, _ = m.actions["special"]      # opens its shell and lets go of the charge
    for s, x in (("l", -1), ("r", 1)):
        keys["shell_" + s] = [(0, z), (round(f * 0.3), (24, 0, x * 58)), (round(f * 0.75), (24, 0, x * 52)), (f, z)]
    return m


def case(m, s, x):
    """A wing case with ribs of gold, hanging from the shoulder like half a cloak."""
    absolute(m, "shell_" + s)
    c, r = (x * 0.092, 0.790, 0.165), (0.118, 0.345, 0.082)
    X = T(*c) @ RZ(x * 0.10) @ RY(x * 0.22) @ RX(0.06)
    m.blend = 0.016
    m.sphere(SHELL, 1.0, X @ S(*r))
    m.blend = 0.005
    for k in range(3):
        u = (-0.42, 0.06, 0.52)[k] * x
        pts = []
        for i in range(10):
            v = -0.86 + 1.70 * i / 9
            w = math.sqrt(1 - v * v)
            pts.append(tuple((X @ T(u * w * r[0], v * r[1], math.sqrt(max(0, 1 - u * u)) * w * r[2])).translation))
        tube(m, GOLD if k == 1 else SHELL_L, pts, [0.0085] * 10)
    for i in range(4):
        v = 0.55 - 0.36 * i
        m.sphere(SHELL_L, 0.020, X @ T(-0.18 * x * r[0], v * r[1], math.sqrt(1 - v * v) * r[2]) @ S(1.2, 1, 0.5))


def head(m):
    absolute(m, "head")
    m.blend = 0.03
    m.sphere(SHELL_L, 0.155, T(0, 0.43, -0.42) @ S(1.02, 0.96, 0.92))
    m.sphere(SHELL, 1.0, T(0, 0.525, -0.400) @ S(0.150, 0.070, 0.140))
    m.blend = 0.012
    m.box(GOLD, (0.012, 0.012, 0.100), T(0, 0.590, -0.420) @ RX(-0.10))
    # a forked horn, bent like a tuning fork
    tube(m, GOLD, bez((0, 0.52, -0.47), (0, 0.66, -0.60), (0, 0.80, -0.62), 6), [0.050, 0.045, 0.040, 0.036, 0.034, 0.034, 0.034])
    for sx in (-1, 1):
        tube(m, GOLD, bez((0, 0.79, -0.62), (sx * 0.17, 0.80, -0.64), (sx * 0.12, 1.05, -0.66), 7), [0.034, 0.032, 0.030, 0.028, 0.026, 0.023, 0.020, 0.012])
        m.blend = 0.02
        spike(m, LEGC, (sx * 0.095, 0.350, -0.49), (sx * 0.030, 0.255, -0.69), 0.030, n=8, bend=(sx * 0.105, -0.020, -0.010))   # jaws
        m.sphere(SHELL, 1.0, T(sx * 0.105, 0.505, -0.500) @ RZ(sx * 0.42) @ S(0.074, 0.024, 0.052))                    # brow
        tube(m, LEGC, bez((sx * 0.09, 0.52, -0.50), (sx * 0.24, 0.70, -0.60), (sx * 0.36, 0.64, -0.74), 6), [0.014, 0.012, 0.011, 0.010, 0.010, 0.012, 0.018])
        m.blend = 0.006
        m.eye(T(sx * 0.088, 0.445, -0.530) @ RY(-sx * 0.50) @ RZ(sx * 0.30), 0.050, 0.040, EYE, iris_r=0.95, pupil=(0.34, 0.6), white=(1.0, 0.86, 0.5), depth=0.9)
    absolute(m, "jaw")
    m.blend = 0.015
    m.sphere(LEGC, 1.0, T(0, 0.325, -0.480) @ S(0.085, 0.034, 0.070))
    m.force_clay = False
    absolute(m, "head")
    for sx in (-1, 1):
        m.sphere(VOLT_Y, 0.034, T(sx * 0.12, 1.07, -0.66), segs=9, rings=6)
    m.force_clay = True

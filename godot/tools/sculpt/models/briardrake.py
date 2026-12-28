"""Briardrake (original design): Clingtail and Bramblemaw fused. The climber turned into a wild garden: rose-spotted hide, a mane of
petals, horns and spurs of thorn, wings of leaves, and two snapping buds on vines that look over its shoulders."""
import math

import hero
from coat import vane
from hero import off
from k64blend import T, S, RX, RY, RZ
from quad import absolute, bez, spike, tube

HIDE, HIDE_D, ROSE, BELLY = (0.15, 0.42, 0.31), (0.05, 0.20, 0.17), (0.96, 0.48, 0.64), (0.95, 0.88, 0.70)
PETAL, PETAL_D, PETAL_L = (0.94, 0.34, 0.52), (0.62, 0.10, 0.28), (1.0, 0.78, 0.74)
LEAF, LEAF_D, VINE, THORN, BARK = (0.40, 0.68, 0.22), (0.18, 0.42, 0.16), (0.25, 0.42, 0.14), (0.95, 0.84, 0.62), (0.34, 0.20, 0.14)
MOUTH, CORE, CORE_L = (0.35, 0.05, 0.12), (1.0, 0.80, 0.30), (1.0, 0.62, 0.40)
WINGS = (("wing_l", -1, 0.0), ("wing_r", 1, 0.0), ("wing2_l", -1, 0.4), ("wing2_r", 1, 0.4))


def build():
    m, g = hero.based_on("clingtail", "briardrake", HIDE=HIDE, HIDE_D=HIDE_D, SPOT=ROSE, BELLY=BELLY, PAD=(0.93, 0.36, 0.50), FRILL=PETAL, GOLD=PETAL_L, SCARF=(0.26, 0.46, 0.15), CLOTH=(0.30, 0.17, 0.13), ROPE=(0.44, 0.34, 0.18), EYE=(1.0, 0.76, 0.16))
    m.TRIS = 19000
    m.surf.update({PETAL: "cloth", PETAL_D: "cloth", LEAF: "cloth", VINE: "wood", THORN: "horn", BARK: "horn", MOUTH: "wet"})
    m.glows(CORE)
    for s, x in (("l", -1), ("r", 1)):
        m.bone("wing_" + s, (x * 0.050, 1.050, 0.090), "chest")
        m.bone("wing2_" + s, (x * 0.045, 0.950, 0.095), "chest")
        m.bone("bud_" + s, (x * 0.100, 1.080, 0.080), "chest")
        m.bone("maw_" + s, (x * 0.330, 1.400, 0.060), "bud_" + s)
    with hero.bigger(m, (0, 1.19, -0.02), 1.18):
        absolute(m, "head")
        for r in range(3):           # the mane: three rings of petals
            n = 14
            for i in range(n):
                a = (i + 0.5 * (r % 2)) * math.tau / n
                s_, c_ = math.sin(a), math.cos(a)
                if c_ < -0.72:
                    continue         # open under the chin
                k = (0.80, 1.0, 1.16)[r]
                o = (0, 1.290, 0.020 + 0.030 * r)
                q = bez((s_ * 0.075, o[1] + c_ * 0.065, o[2]), (s_ * 0.190 * k, o[1] + c_ * 0.170 * k, o[2] - 0.010), (s_ * 0.255 * k, o[1] + c_ * 0.230 * k, o[2] + 0.115), 8)
                vane(m, (PETAL, PETAL_D, LEAF_D)[r], (PETAL_L, PETAL, LEAF)[r], q, 0.066 * k, lambda t, s_=s_, c_=c_: (s_ * 0.35, c_ * 0.35, -1), notch=False, veins=True)
        for x in (-1, 1):            # horns of thorn
            m.blend = 0.010
            spike(m, BARK, (x * 0.058, 1.402, -0.030), (x * 0.135, 1.600, 0.110), 0.027, n=8, bend=(x * 0.040, 0.030, -0.030))
            spike(m, THORN, (x * 0.104, 1.535, 0.022), (x * 0.139, 1.612, 0.120), 0.0165, n=5, bend=(x * 0.010, 0.010, -0.008))
            spike(m, BARK, (x * 0.092, 1.370, 0.000), (x * 0.215, 1.450, 0.090), 0.019, n=6, bend=(x * 0.020, 0.020, -0.010))
    for s, x in (("l", -1), ("r", 1)):
        bud(m, s, x)
        wing(m, s, x)
    for s, x, f in hero.sides(g.J):
        A, B, W, K, L = (f(k) for k in ("shoulder", "elbow", "wrist", "knee", "ankle"))
        for bone, a, b, r in (("arm_" + s, A, B, 0.046), ("fore_" + s, B, W, 0.045), ("shin_" + s, hero.lerp(K, L, 0.4), L, 0.040)):
            absolute(m, bone)
            m.blend = 0.006
            for i in range(3):       # spurs
                p = off(hero.lerp(a, b, 0.22 + 0.24 * i), x * r * 0.55, 0, r * 0.55)
                spike(m, THORN if i % 2 else BARK, p, off(p, x * 0.040, 0.012, 0.050), 0.0135, n=4)
        absolute(m, "fore_" + s)     # a vine round the forearm, one leaf
        m.blend = 0.004
        tube(m, VINE, [off(hero.lerp(B, W, 0.05 + 0.055 * i), math.sin(i * 0.95) * 0.050, 0, math.cos(i * 0.95) * 0.050) for i in range(11)], [0.0095] * 11)
        p = off(hero.lerp(B, W, 0.30), x * 0.050, 0, 0)
        vane(m, LEAF, (0.62, 0.84, 0.34), bez(p, off(p, x * 0.050, 0.040, 0.020), off(p, x * 0.110, 0.015, 0.050), 5), 0.030, lambda t: (0, 1, 0), notch=False, veins=True)
    absolute(m, "hips")              # leaves over the belt
    for i in range(11):
        a = (i + 0.5) * math.tau / 11
        s_, c_ = math.sin(a), math.cos(a)
        vane(m, LEAF_D if i % 2 else LEAF, (0.62, 0.84, 0.34), bez((s_ * 0.108, 0.745, 0.020 - c_ * 0.105), (s_ * 0.165, 0.690, 0.020 - c_ * 0.160), (s_ * 0.150, 0.560, 0.020 - c_ * 0.150), 6), 0.050, lambda t, s_=s_, c_=c_: (s_, 0.3, -c_), notch=False, veins=True)
    for i in range(4):               # thorns along the tail
        absolute(m, "tail1" if i < 2 else "tail2")
        y, z = ((0.640, 0.200), (0.555, 0.310), (0.510, 0.430), (0.515, 0.560))[i]
        spike(m, THORN if i % 2 else BARK, (0, y, z), (0, y + 0.075, z + 0.045), 0.018, n=4)
    m.actions.pop("glide", None)
    air(m)
    hero.wings(m, WINGS, fold=52, drop=2, amp=34)
    vines(m)
    return m


def bud(m, s, x):
    """A flower that bites, on a vine from behind the shoulder."""
    absolute(m, "bud_" + s)
    m.blend = 0.008
    q = bez((x * 0.080, 1.060, 0.070), (x * 0.300, 1.180, 0.260), (x * 0.330, 1.400, 0.075), 11)
    tube(m, VINE, q, [0.024 - 0.0007 * i for i in range(12)])
    for i in (3, 6, 8):
        spike(m, THORN, q[i], off(q[i], x * 0.030, 0.012, 0.045), 0.0110, n=4)
    vane(m, LEAF, (0.62, 0.84, 0.34), bez(q[5], off(q[5], x * 0.080, 0.050, 0.030), off(q[5], x * 0.150, 0.000, 0.060), 5), 0.042, lambda t: (0, 1, 0), notch=False, veins=True)
    absolute(m, "maw_" + s)
    c = (x * 0.330, 1.420, 0.010)
    m.blend = 0.012
    m.sphere(VINE, 0.036, T(*off(c, 0, -0.020, 0.050)))
    m.sphere(PETAL, 1.0, T(*off(c, 0, 0.022, -0.020)) @ RX(0.30) @ S(0.056, 0.038, 0.085))         # upper half
    m.sphere(PETAL_D, 1.0, T(*off(c, 0, -0.030, -0.015)) @ RX(-0.24) @ S(0.049, 0.027, 0.074))      # lower half
    m.sphere(MOUTH, 1.0, T(*off(c, 0, -0.005, -0.005)) @ S(0.042, 0.022, 0.062))
    m.blend = 0.004
    for i in range(5):               # teeth
        a = (i - 2) * 0.55
        p = off(c, math.sin(a) * 0.044, 0.018, -0.022 - math.cos(a) * 0.066)
        spike(m, THORN, p, off(p, 0, -0.030, -0.006), 0.0085, n=3)
        if i < 4:
            a += 0.27
            p = off(c, math.sin(a) * 0.038, -0.030, -0.016 - math.cos(a) * 0.058)
            spike(m, THORN, p, off(p, 0, 0.026, -0.004), 0.0070, n=3)
    for i in range(6):               # petals folded back, green leaves behind
        a = i * math.tau / 6
        s_, c_ = math.sin(a), math.cos(a)
        vane(m, LEAF_D if i % 2 else PETAL, LEAF if i % 2 else PETAL_L, bez(off(c, s_ * 0.026, c_ * 0.026, 0.040), off(c, s_ * 0.090, c_ * 0.085, 0.020), off(c, s_ * 0.120, c_ * 0.110, 0.080), 5), 0.036, lambda t, s_=s_, c_=c_: (s_ * 0.5, c_ * 0.5, -1), notch=False, veins=True)
    m.force_clay = False
    for d in (-1, 1):                # two small lights for eyes
        m.sphere(CORE, 0.0105, T(*off(c, d * 0.032, 0.052, -0.048)), segs=8, rings=6)
    m.force_clay = True


def wing(m, s, x):
    for bone, root, leaves in (("wing_" + s, (x * 0.050, 1.050, 0.095), ((0.780, 1.430, 0.200, 0.120), (0.840, 1.130, 0.240, 0.125))),
                               ("wing2_" + s, (x * 0.045, 0.950, 0.100), ((0.700, 0.860, 0.250, 0.110), (0.480, 0.640, 0.230, 0.090)))):
        absolute(m, bone)
        for i, (tx, ty, tz, w) in enumerate(leaves):
            tip = (x * tx, ty, tz)
            mid = off(hero.lerp(root, tip, 0.5), 0, 0.060, -0.020)
            q = bez(root, mid, tip, 10)
            m.blend = 0.006
            tube(m, VINE, q[:7], [0.020, 0.017, 0.015, 0.012, 0.010, 0.008, 0.005])
            vane(m, LEAF_D if i else LEAF, (0.66, 0.86, 0.36), q[2:], w, lambda t: (0, 0.30, -1), notch=False, veins=True, n=8)


def vines(m):
    """The buds look about and snap."""
    from k64blend import loop, sinf
    n = 12
    for name, (f, keys, _) in m.actions.items():
        k = 1.0 if name in ("idle", "walk") else 1.8
        for s, x in (("l", -1), ("r", 1)):
            keys["bud_" + s] = loop(f, n, lambda a, x=x: (sinf(a + x * .2) * 4 * k, sinf(a) * 5 * k, x * sinf(a + .1) * 4 * k))
            keys["maw_" + s] = loop(f, n, lambda a, x=x: (sinf(a * 2 + x * .4) * 7 * k, sinf(a + x) * 12 * k, 0))
    for name in ("attack", "attack2", "special", "roar"):
        if name in m.actions:
            f, keys, _ = m.actions[name]
            for s, x, t in (("l", -1, 0.42), ("r", 1, 0.30)):
                a, b = round(f * (t - 0.18)), round(f * t)
                keys["bud_" + s] = [(0, (0, 0, 0)), (a, (24, 0, 0)), (b, (-46, 0, x * 8)), (f, (0, 0, 0))]
                keys["maw_" + s] = [(0, (0, 0, 0)), (a, (34, 0, 0)), (b, (18, 0, 0)), (f, (0, 0, 0))]


def air(m):
    hero.script("auroramane").air(m)

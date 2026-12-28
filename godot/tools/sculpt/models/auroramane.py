"""Auroramane (original design): Frostmaw and Lumisprite fused. A slender white runner of the snow with a mane like northern lights, four
clear moth wings, feathered antennae, a brow and shoulders of ice, icicle fangs and a tail of coloured light."""
import math

import hero
from hero import off
from k64blend import T, S, RX, RY, RZ
from quad import absolute, bez, spike, tube

SNOW, SNOW_D, FROST = (0.90, 0.94, 0.98), (0.40, 0.56, 0.78), (0.78, 0.90, 0.97)
MINT, VIOLET, ROSE = (0.42, 0.92, 0.80), (0.60, 0.50, 0.94), (0.96, 0.60, 0.88)
GLOW, GLOW_V, ICE, NIGHT, SILVER = (0.55, 1.0, 0.88), (0.82, 0.66, 1.0), (0.62, 0.90, 1.0), (0.15, 0.17, 0.38), (0.76, 0.82, 0.92)
WINGS = (("wing_fl", -1, 0.0), ("wing_fr", 1, 0.0), ("wing_bl", -1, 0.5), ("wing_br", 1, 0.5))


def build():
    m, g = hero.based_on("stormtail", "auroramane", FUR=SNOW, FUR_D=SNOW_D, FUR_L=(0.97, 0.98, 1.0), CREAM=FROST, CLOUD=MINT, CLOUD_D=VIOLET, BOLT=GLOW, BOLT_B=GLOW_V, CLOTH=NIGHT, SASH=(0.60, 0.46, 0.90), COPPER=SILVER, EYE=(0.62, 0.40, 1.0), CLAW=(0.66, 0.88, 0.98))
    m.TRIS = 20000
    m.glows(GLOW, GLOW_V)
    m.surf.update({ICE: "wet", ROSE: "fur"})
    for s, x in (("l", -1), ("r", 1)):
        m.bone("wing_f" + s, (x * 0.050, 1.190, 0.100), "chest")
        m.bone("wing_b" + s, (x * 0.045, 1.050, 0.100), "chest")
    absolute(m, "chest")
    m.blend = 0.010
    for r in range(2):           # a snowy ruff, coloured at the back
        for i in range(13):
            a = (i + 0.5 * r) * math.tau / 13
            s_, c_ = math.sin(a), math.cos(a)
            col = (SNOW, FROST, SNOW)[i % 3] if c_ > -0.35 else (MINT, VIOLET, ROSE)[i % 3]
            k = 1.0 if c_ > -0.35 else 1.45
            spike(m, col, (s_ * 0.050, 1.310 - 0.020 * r, 0.004 - c_ * 0.050), (s_ * 0.165 * k, 1.225 - 0.045 * r + (0.05 if k > 1 else 0), 0.006 - c_ * 0.145 * k), 0.040, bend=(s_ * 0.020, 0.028, -c_ * 0.020))
    with hero.bigger(m, (0, 1.32, -0.02), 1.20):
        absolute(m, "head")
        for x in (-1, 1):
            q = bez((x * 0.030, 1.535, -0.070), (x * 0.060, 1.690, -0.100), (x * 0.200, 1.725, -0.040), 13)
            m.blend = 0.004
            tube(m, NIGHT, q, [0.0095 - 0.00045 * i for i in range(14)])
            for i in range(2, 14):   # feathered antennae
                L = 0.060 * math.sin(math.pi * i / 14.5)
                for d in (-1, 1):
                    m.limb(MINT if i % 2 else VIOLET, q[i], (q[i][0] + x * 0.016, q[i][1] + d * L * 0.9, q[i][2] - 0.010), 0.0068, 0.0040)
            spike(m, ICE, (x * 0.026, 1.386, -0.148), (x * 0.030, 1.318, -0.156), 0.0095, n=4)          # icicle fangs
        m.blend = 0.006
        for i in range(7):           # the mane runs down from the brow
            x = (i - 3) * 0.026
            spike(m, (MINT, VIOLET, ROSE)[i % 3], (x, 1.535 - abs(x) * 0.5, -0.020), (x * 2.6, 1.640 - abs(x) * 1.2, 0.170), 0.032, bend=(0, 0.035, 0))
            spike(m, (VIOLET, MINT, MINT)[i % 3], (x, 1.490 - abs(x) * 0.4, 0.050), (x * 2.4, 1.450 - abs(x), 0.215), 0.034, bend=(0, 0.030, 0.01))
        m.force_clay = False
        for i, (x, h) in enumerate(((0, 0.115), (-0.036, 0.080), (0.036, 0.080), (-0.064, 0.055), (0.064, 0.055))):      # a crown of ice
            m.cyl(ICE, 0.0165, 0.0, h, T(x, 1.525 - abs(x) * 0.45, -0.098 + abs(x) * 0.5) @ RZ(-x * 5.0) @ RX(-0.18), segs=5, smooth=False, alpha=0.80)
        m.force_clay = True
    m.force_clay = False
    for s, x, f in hero.sides(g.J):
        A, B, W = f("shoulder"), f("elbow"), f("wrist")
        absolute(m, "arm_" + s)
        for i, (dx, dz, h, t) in enumerate(((0.030, 0.0, 0.190, 0.55), (0.058, -0.030, 0.130, 0.95), (0.056, 0.036, 0.135, 0.95), (0.008, 0.034, 0.120, 0.25), (0.076, 0.004, 0.105, 1.30))):
            m.cyl(ICE, 0.031 - 0.003 * (i > 0), 0.0, h, T(*off(A, x * dx, 0.030 - 0.25 * dx, dz)) @ RZ(-x * t) @ RX(dz * 6), segs=6, smooth=False, alpha=0.82)
        absolute(m, "fore_" + s)
        for i in range(3):
            p = off(hero.lerp(B, W, 0.10 + 0.15 * i), x * 0.022, 0, 0.016)
            m.cyl(ICE, 0.018, 0.0, 0.110 - 0.02 * i, T(*p) @ RZ(-x * 0.75) @ RX(0.8), segs=5, smooth=False, alpha=0.82)

    def wing(bone, root, tip, w, col, vein, back):
        absolute(m, bone)
        d = [tip[k] - root[k] for k in range(3)]
        L = math.sqrt(d[0] ** 2 + d[1] ** 2)
        X = T(*root) @ RY(-math.atan2(d[2], d[0]) if d[0] > 0 else math.pi - math.atan2(d[2], d[0])) if back else None
        X = T(*root) @ RZ(math.atan2(d[1], d[0])) @ RY(-math.atan2(d[2], L))
        at = lambda u, v: tuple((X @ T(u * L, v * w, 0)).translation)
        m.sphere(col, 1.0, X @ T(L * 0.58, 0, 0) @ S(L * 0.46, w, 0.006), segs=24, rings=10, alpha=0.42)
        m.sphere(col, 1.0, X @ T(L * 0.82, 0, 0.001) @ S(L * 0.20, w * 0.92, 0.006), segs=20, rings=8, alpha=0.42)
        for v in (-0.75, -0.38, 0.0, 0.38, 0.75):
            m.tongue(vein, [at(0, 0), at(0.40, v * 0.80), at(0.97 - 0.10 * abs(v), v * 0.88)], [0.010, 0.0060, 0.0025], sides=6)
        for u, v, r in ((0.80, 0.0, 0.042), (0.62, 0.42, 0.022), (0.62, -0.42, 0.022)):
            m.sphere(GLOW if col == MINT else GLOW_V, r, X @ T(u * L, v * w, 0) @ S(1, 1, 0.25), segs=12, rings=6)
    for s, x in (("l", -1), ("r", 1)):
        wing("wing_f" + s, (x * 0.050, 1.190, 0.105), (x * 0.800, 1.700, 0.200), 0.215, MINT, NIGHT, False)
        wing("wing_b" + s, (x * 0.045, 1.050, 0.105), (x * 0.620, 0.660, 0.210), 0.165, VIOLET, NIGHT, False)
    m.force_clay = True
    air(m)
    hero.swims(m, ("tail1", "tail2", "tail3"))
    hero.wings(m, WINGS, fold=50, drop=4, amp=36)
    return m


def air(m):
    """Flying: the body leans into it, legs trail, arms back."""
    from k64blend import loop, sinf
    n = 12

    def fly(f, lean, arm):
        d = {"hips": loop(f, n, lambda a: (lean, 0, sinf(a) * 2)), "chest": loop(f, n, lambda a: (6 + sinf(a) * 1.5, 0, 0)), "head": loop(f, n, lambda a: (-lean * 0.62, 0, 0))}
        for s, x, l, k in (("l", -1, 14, 12), ("r", 1, 2, 28)):
            d.update({"arm_" + s: loop(f, n, lambda a, x=x: (arm, 0, x * 24)), "fore_" + s: loop(f, n, lambda a: (-26, 0, 0)), "leg_" + s: loop(f, n, lambda a, x=x, l=l: (l + x * sinf(a) * 3, 0, x * 3)), "shin_" + s: loop(f, n, lambda a, k=k: (k, 0, 0)), "foot_" + s: loop(f, n, lambda a: (40, 0, 0))})
        for i, t in enumerate(("tail1", "tail2", "tail3")):
            d[t] = loop(f, n, lambda a, i=i: ((14 if i == 0 else -6) + sinf(a - i * .15) * 6, 0, 0))
        return d
    m.action("glide", 40, fly(40, -56, 20), root=[(0, (0, -0.25, 0)), (40, (0, -0.25, 0))])
    m.action("jump", 10, fly(10, -24, 10), root=loop(10, n, lambda a: (0, -sinf(a) * 0.06, 0)))
    m.action("fall", 14, fly(14, -12, -10))

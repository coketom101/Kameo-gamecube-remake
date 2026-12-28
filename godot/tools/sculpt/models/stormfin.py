"""Stormfin (original design): Tidefin and Stormtail fused. The river guardian the colour of deep water under thunder: electric fins, forks
of light down its arms, chest and legs, copper bands, a collar of storm cloud, and two copper horns that call the lightning."""
import math

import hero
from hero import off
from k64blend import T, S, RZ
from quad import absolute, bez, spike, tube

DEEP, DEEP_D, PALE = (0.13, 0.17, 0.44), (0.05, 0.06, 0.20), (0.80, 0.86, 0.97)
FIN, FIN_D = (0.42, 0.72, 1.0), (0.17, 0.22, 0.62)
CLOUD, CLOUD_D, COPPER = (0.68, 0.73, 0.90), (0.36, 0.40, 0.62), (0.86, 0.48, 0.26)
BOLT, BOLT_B = (1.0, 0.88, 0.25), (0.55, 0.90, 1.0)
fork = hero.script("stormtail").fork


def build():
    m, g = hero.based_on("tidefin", "stormfin", BLUE=DEEP, BLUE_D=DEEP_D, PALE=PALE, FIN=FIN, FIN_D=FIN_D, SPOT=(1.0, 0.90, 0.40), CLOTH=(0.12, 0.12, 0.18), SHELL=COPPER, EYE=(1.0, 0.82, 0.18))
    m.TRIS = 20000
    m.surf.update({COPPER: "metal", CLOUD: "fur", CLOUD_D: "fur"})
    m.glows(BOLT, BOLT_B)
    absolute(m, "chest")         # a collar of cloud
    for r in range(2):
        n = 13 - 3 * r
        for i in range(n):
            a = (i + 0.5 * r) * math.tau / n
            m.blend = 0.014
            q = 0.050 + 0.012 * math.sin(i * 2.3)
            m.sphere((CLOUD, PALE, CLOUD_D)[(i + r) % 3], q, T(math.sin(a) * (0.128 - 0.030 * r), 1.300 + 0.052 * r + 0.012 * math.cos(i * 1.7), 0.008 - math.cos(a) * (0.112 - 0.026 * r)))
    with hero.bigger(m, (0, 1.385, -0.02), 1.20):
        absolute(m, "head")
        for x in (-1, 1):
            m.blend = 0.006      # horns to catch the storm
            q = bez((x * 0.066, 1.598, -0.050), (x * 0.150, 1.690, -0.060), (x * 0.118, 1.800, 0.020), 10)
            tube(m, COPPER, q, [0.0235 - 0.0017 * i for i in range(11)])
            for i in (2, 4, 6):
                m.sphere(DEEP_D, 0.0245 - 0.0017 * i, T(*q[i]) @ RZ(-x * (0.8 - 0.14 * i)) @ S(1, 0.22, 1))
            tube(m, FIN, bez((x * 0.044, 1.450, -0.150), (x * 0.130, 1.425, -0.190), (x * 0.190, 1.330, -0.110), 8), [0.0080, 0.0078, 0.0074, 0.0068, 0.0060, 0.0052, 0.0046, 0.0040, 0.0040])     # whiskers
        m.force_clay = False
        for x in (-1, 1):
            m.sphere(BOLT_B, 0.0150, T(x * 0.118, 1.806, 0.024), segs=10, rings=7)
        fork(m, BOLT, hero.onto(m, [(0, 1.625, -0.12), (0.016, 1.598, -0.12), (-0.012, 1.588, -0.12), (0.002, 1.556, -0.12)], (0, -0.3, 1), 0.001), 0.0075)
        m.force_clay = True
    for s, x, f in hero.sides(g.J):
        A, B, W, K, L = (f(k) for k in ("shoulder", "elbow", "wrist", "knee", "ankle"))
        m.blend = 0.003
        absolute(m, "arm_" + s)
        m.sphere(COPPER, 0.0760, T(*hero.lerp(A, B, 0.62)) @ RZ(x * 0.40) @ S(1, 0.28, 1.06))
        absolute(m, "fore_" + s)
        for t in (0.62, 0.72):
            m.sphere(COPPER, 0.0615 - 0.03 * (t - 0.62), T(*hero.lerp(B, W, t)) @ RZ(x * 0.16) @ S(1, 0.28, 1.04))
        absolute(m, "shin_" + s)
        m.sphere(COPPER, 0.0560, T(*hero.lerp(K, L, 0.88)) @ S(1, 0.30, 1.04))
        m.force_clay = False
        for bone, pts, d, w in (("arm_" + s, [off(A, x * 0.030, 0.050, -0.070), off(A, x * 0.080, -0.030, -0.060), off(A, x * 0.040, -0.060, -0.080), off(A, x * 0.085, -0.145, -0.060)], (-x * 0.35, 0, 1), 0.0125),
                                ("fore_" + s, [off(B, x * 0.012, -0.020, -0.050), off(B, x * 0.042, -0.070, -0.055), off(B, x * 0.012, -0.090, -0.065), off(B, x * 0.030, -0.145, -0.065)], (-x * 0.25, 0, 1), 0.0105),
                                ("spine", [(x * 0.135, 1.085, -0.05), (x * 0.092, 1.020, -0.07), (x * 0.130, 0.995, -0.06), (x * 0.090, 0.925, -0.07)], (-x * 0.7, 0, 1), 0.0110),
                                ("shin_" + s, [off(K, x * 0.010, -0.140, -0.050), off(K, x * 0.044, -0.185, -0.040), off(K, x * 0.008, -0.205, -0.040), off(K, x * 0.030, -0.265, -0.010)], (-x * 0.3, 0, 1), 0.0100)):
            absolute(m, bone)
            fork(m, BOLT, hero.onto(m, pts, d, 0.002), w)
        m.force_clay = True
    m.force_clay = False
    for x in (-1, 1):            # and down the tail
        absolute(m, "tail1")
        fork(m, BOLT_B, hero.onto(m, [(x * 0.2, 0.790, 0.150), (x * 0.2, 0.745, 0.215), (x * 0.2, 0.700, 0.200), (x * 0.2, 0.635, 0.290)], (-x, 0, 0), 0.002), 0.0095)
    m.force_clay = True
    return m

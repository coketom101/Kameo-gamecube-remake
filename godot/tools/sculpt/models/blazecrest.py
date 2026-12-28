"""Blazecrest (original design): Emberclaw and Galecrest fused. The hawk knight's body in ember red and gold, with a fire fox's tall
ears and bushy tail, wings that smoulder along their upper edge, burning forearms and a crest that is half feathers, half fire."""
import math

from mathutils import Matrix, Vector

import hero
from hero import off
from k64blend import T, S, RY
from quad import absolute, bez, spike, tube

RED, WINE, SUN, PALE = (0.84, 0.27, 0.09), (0.36, 0.08, 0.09), (1.0, 0.74, 0.24), (0.98, 0.89, 0.72)
SOOT, GOLD, CLOTH, FIRE, FIRE_L = (0.22, 0.15, 0.14), (0.96, 0.70, 0.24), (0.17, 0.07, 0.13), (1.0, 0.50, 0.10), (1.0, 0.82, 0.32)


def plume(m, cols, pts, w, nrm=(0, 1, 0), thin=0.24, n=8):
    """A flat feather along pts, its vane facing nrm."""
    q = [Vector(p) for p in bez(*pts, n)]
    for k, p in enumerate(q):
        t = k / n
        z = (q[min(n, k + 1)] - q[max(0, k - 1)]).normalized()
        x = Vector(nrm).cross(z).normalized()
        y = z.cross(x)
        r = Matrix(((x.x, y.x, z.x, p.x), (x.y, y.y, z.y, p.y), (x.z, y.z, z.z, p.z), (0, 0, 0, 1)))
        L = (q[-1] - q[0]).length / n
        ww = w * math.sin(math.pi * min(0.93, 0.26 + 0.70 * t)) + 0.012
        m.sphere(cols[0] if t < 0.45 else (cols[1] if t < 0.8 else cols[2]), 1.0, r @ S(ww, max(0.013, ww * thin), max(ww, L * 1.1)))


def flame(m, col, a, b, c, r):
    q = bez(a, b, c, 7)
    m.tongue(col, q, [r * k for k in (0.55, 0.95, 1.0, 0.86, 0.66, 0.44, 0.22, 0.02)], sides=7)


def build():
    m, g = hero.based_on("galecrest", "blazecrest", DOWN=PALE, BLUE=RED, BLUE_D=WINE, SKY=SUN, GOLD=GOLD, BEAK=SOOT, BEAK_D=(0.10, 0.06, 0.06), CLOTH=CLOTH, CLAW=(0.93, 0.80, 0.56), EYE=(1.0, 0.78, 0.16))
    m.TRIS = 21000
    m.glows(FIRE, FIRE_L)
    m.bone("tail2", (0, 0.640, 0.400), "tail1")
    m.bone("tail3", (0, 0.800, 0.700), "tail2")
    with hero.bigger(m, (0, 1.455, -0.02), 1.16):
        absolute(m, "head")
        for x in (-1, 1):        # tall ears
            q = bez((x * 0.060, 1.640, -0.020), (x * 0.118, 1.730, 0.000), (x * 0.150, 1.880, 0.055), 12)
            m.blend = 0.012
            for i, p in enumerate(q):
                t = i / 12
                m.sphere(WINE if t > 0.62 else RED, 0.048 * (1 - t) ** 0.65 * (1 + 0.5 * t) + 0.004, T(*p) @ RY(-x * 0.40) @ S(1, 1.25, 0.40))
            m.blend = 0.004
            spike(m, PALE, (x * 0.070, 1.655, -0.040), (x * 0.126, 1.790, 0.004), 0.024, bend=(0, 0, -0.006))
            for i in range(3):   # fur at the cheeks
                spike(m, RED if i % 2 else PALE, (x * 0.080, 1.560 - 0.022 * i, -0.040), (x * (0.180 - 0.015 * i), 1.520 - 0.045 * i, 0.030), 0.030)
        m.force_clay = False
        for i in range(5):       # fire in the crest
            x = (i - 2) * 0.026
            k = 1 - 0.16 * abs(i - 2)
            flame(m, FIRE_L if i % 2 else FIRE, (x, 1.660, -0.055 + 0.03 * abs(i - 2)), (x * 2.2, 1.800 + 0.05 * k, -0.040), (x * 3.4, 1.800 + 0.090 * k, 0.170 * k), 0.026)
        m.force_clay = True
    # a fox's tail under the feathers
    q = bez((0, 0.880, 0.100), (0, 0.480, 0.560), (0, 1.080, 0.800), 14)
    for i, p in enumerate(q):
        t = i / 14
        absolute(m, "tail1" if i < 5 else ("tail2" if i < 10 else "tail3"))
        m.blend = 0.020
        r = 0.034 + 0.080 * math.sin(min(1.0, t * 1.10) * math.pi * 0.88) ** 1.1
        m.sphere(PALE if t > 0.80 else (RED if t > 0.15 else WINE), r, T(*p))
        if 2 < i < 13:
            for k in range(4):
                a = k * math.tau / 4 + i * 0.8
                b = off(p, math.sin(a) * r * 0.75, math.cos(a) * r * 0.75, 0)
                spike(m, PALE if t > 0.74 else (WINE if (i + k) % 3 == 0 else RED), b, off(b, math.sin(a) * r * 0.55, math.cos(a) * r * 0.35 + 0.045 * t, 0.095), r * 0.42, n=4)
    m.force_clay = False
    absolute(m, "tail3")
    for i in range(6):
        a = i * math.tau / 6
        flame(m, FIRE if i % 2 else FIRE_L, (math.sin(a) * 0.030, 1.050, 0.785 + math.cos(a) * 0.030), (math.sin(a) * 0.085, 1.150, 0.800 + math.cos(a) * 0.080), (math.sin(a) * 0.035, 1.300 + 0.03 * (i % 3), 0.760 + math.cos(a) * 0.050), 0.036)
    for s, x, f in hero.sides(g.J):
        B, W = f("elbow"), f("wrist")
        absolute(m, "fore_" + s)
        for i in range(3):       # burning elbows
            p = off(hero.lerp(B, W, 0.04 + 0.14 * i), x * 0.016, 0, 0.044)
            flame(m, FIRE_L if i == 1 else FIRE, p, off(p, x * 0.040, 0.020, 0.090), off(p, x * 0.050, 0.120 - 0.03 * i, 0.150 - 0.02 * i), 0.024)
        absolute(m, "wing_" + s)
        for i in range(4):       # the edge of the wing smoulders
            p = (x * (0.120 + 0.014 * i), 1.390 + 0.018 * i - 0.012 * max(0, i - 2) ** 2, 0.180 + 0.050 * i)
            flame(m, FIRE if i % 2 else FIRE_L, p, off(p, x * (0.050 - 0.03 * (i % 2)), 0.075, -0.010), off(p, x * 0.020 * (-1) ** i, 0.165 + 0.035 * (i % 2), 0.075), 0.018)
        absolute(m, "shin_" + s)
        K = f("knee")
        flame(m, FIRE, off(K, x * 0.020, -0.120, 0.030), off(K, x * 0.045, -0.090, 0.110), off(K, x * 0.050, 0.010, 0.170), 0.022)
    m.force_clay = True
    hero.follow(m, ("tail2", "tail3"))
    hero.swims(m, ("tail1", "tail2", "tail3"))
    return m

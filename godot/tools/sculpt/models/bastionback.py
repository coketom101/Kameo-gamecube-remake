"""Bastionback (original design): Karstback and Prism Golem fused. The old warrior with a keep for a shell: walls of cut stone, battlements
along the rim, two towers roofed in crystal with lights in their windows, bronze fittings and a pair of heavy tusks."""
import math

import hero
from hero import off
from k64blend import T, S, RX, RY, RZ
from quad import absolute, bez, spike, tube

WALL, WALL_L, WALL_D = (0.45, 0.47, 0.56), (0.70, 0.71, 0.75), (0.24, 0.25, 0.36)
SKIN, SKIN_D, SKIN_L = (0.32, 0.40, 0.50), (0.17, 0.22, 0.32), (0.60, 0.68, 0.72)
BRONZE, IVORY, AQUA, ROSE, WARM = (0.76, 0.52, 0.24), (0.92, 0.84, 0.66), (0.40, 0.90, 1.0), (1.0, 0.56, 0.86), (1.0, 0.82, 0.40)


def build():
    m, g = hero.based_on("karstback", "bastionback", SKIN=SKIN, SKIN_D=SKIN_D, SKIN_L=SKIN_L, STONE=WALL, STONE_L=WALL_L, STONE_D=WALL_D, PLATE=(0.62, 0.62, 0.66), BEAK=(0.82, 0.76, 0.62), MOSS=(0.40, 0.47, 0.66), MOSS_L=(0.70, 0.76, 0.88),
                         CRYST=AQUA, CRYST_B=ROSE, CLOTH=(0.15, 0.20, 0.46), ROPE=BRONZE, EYE=(0.46, 0.92, 1.0))
    m.TRIS = 25000
    m.surf.update({BRONZE: "metal", IVORY: "horn", (0.62, 0.62, 0.66): "stone"})
    m.glows(WARM)
    absolute(m, "chest")
    for i in range(20):              # battlements along the rim
        a = (i + 0.5) * math.tau / 20
        if math.cos(a) < -0.70:
            continue
        m.blend = 0.006
        X = T(math.sin(a) * 0.790, 1.330 + math.cos(a) * 0.880, 0.215) @ RZ(-a)
        m.box(WALL_L if i % 2 else WALL, (0.072, 0.075, 0.095), X)
        m.box(WALL_D, (0.082, 0.018, 0.104), X @ T(0, -0.052, 0))
    for x in (-1, 1):                # towers
        c = (x * 0.470, 1.760, 0.330)
        X = T(*c) @ RZ(-x * 0.14)
        m.blend = 0.010
        m.cyl(WALL, 0.172, 0.150, 0.52, X, segs=10)
        for y, r, col in ((0.10, 0.172, WALL_D), (0.47, 0.182, WALL_L), (0.42, 0.166, BRONZE)):
            m.sphere(col, r, X @ T(0, y, 0) @ S(1, 0.12, 1))
        for i in range(8):
            m.box(WALL_L if i % 2 else WALL, (0.040, 0.052, 0.028), X @ RY(i * math.tau / 8) @ T(0, 0.540, 0.150))
        for i in range(9):           # courses of stone
            a = i * 2.4
            m.box(WALL_L if i % 3 else WALL_D, (0.050, 0.030, 0.020), X @ RY(a) @ T(0, 0.150 + 0.030 * i, 0.156))
        for a in (math.pi, math.pi + x * 1.35, 0.3):     # windows
            m.box(WALL_D, (0.034, 0.066, 0.016), X @ RY(a) @ T(0, 0.290, 0.158))
        m.force_clay = False
        for a in (math.pi, math.pi + x * 1.35, 0.3):
            m.box(WARM, (0.017, 0.044, 0.010), X @ RY(a) @ T(0, 0.290, 0.172))
        m.cyl(AQUA if x > 0 else ROSE, 0.128, 0.0, 0.46, X @ T(0, 0.500, 0), segs=6, smooth=False)
        m.force_clay = True
    for s, x, f in hero.sides(g.J):
        A, B, W = f("shoulder"), f("elbow"), f("wrist")
        absolute(m, "arm_" + s)      # shoulder walls
        m.blend = 0.008
        X = T(A[0] + x * 0.110, A[1] + 0.150, A[2] - 0.02) @ RZ(-x * 0.42)
        m.box(WALL_L, (0.175, 0.050, 0.180), X)
        m.box(BRONZE, (0.184, 0.016, 0.189), X @ T(0, -0.040, 0))
        for i in range(3):
            m.box(WALL if i % 2 else WALL_L, (0.036, 0.046, 0.040), X @ T(x * 0.135, 0.085, (i - 1) * 0.125))
            m.box(WALL_L if i % 2 else WALL, (0.036, 0.046, 0.030), X @ T((i - 1) * 0.110 - x * 0.02, 0.085, -0.150))
        absolute(m, "fore_" + s)
        for t in (0.70, 0.86):
            m.sphere(BRONZE, 0.176 - 0.03 * (t - 0.7), T(*hero.lerp(B, W, t)) @ RZ(x * 0.18) @ S(1, 0.13, 1.03))
    absolute(m, "hips")              # a buckle like a gate
    m.blend = 0.006
    m.box(WALL_D, (0.105, 0.095, 0.022), T(0, 0.850, -0.352))
    for i in range(3):
        m.box(BRONZE, (0.010, 0.095, 0.014), T((i - 1) * 0.052, 0.850, -0.376))
        m.box(BRONZE, (0.105, 0.010, 0.014), T(0, 0.850 + (i - 1) * 0.055, -0.378))
    with hero.bigger(m, (0, 1.68, -0.28), 1.10):
        absolute(m, "head")
        m.blend = 0.006
        for i in range(9):           # a crown of battlements
            a = (i - 4) * 0.46
            m.box(WALL_L if i % 2 else WALL, (0.030, 0.042, 0.022), T(math.sin(a) * 0.158, 2.010 - 0.010 * abs(i - 4), -0.335 - math.cos(a) * 0.150) @ RY(-a))
        tube(m, BRONZE, [(math.sin((i - 8) * 0.24) * 0.166, 1.962 - 0.004 * abs(i - 8), -0.335 - math.cos((i - 8) * 0.24) * 0.158) for i in range(17)], [0.018] * 17)
        m.force_clay = False
        m.cyl(ROSE, 0.030, 0.0, 0.060, T(0, 1.968, -0.500) @ RX(-math.pi / 2), segs=6, smooth=False)
        m.force_clay = True
        for x in (-1, 1):            # tusks
            m.blend = 0.010
            tube(m, IVORY, bez((x * 0.105, 1.705, -0.480), (x * 0.215, 1.640, -0.690), (x * 0.175, 1.850, -0.780), 9), [0.044 * (1 - i / 9) ** 0.7 + 0.004 for i in range(10)])
            m.sphere(BRONZE, 0.046, T(x * 0.132, 1.695, -0.545) @ RY(-x * 0.5) @ S(1, 1, 0.35))
    m.actions.clear()                # it charges on its feet, head down, where Karstback would roll
    hero.clips(m, ("tail1", "tail2"), stride=20, run=32, heavy=1.2)
    return m

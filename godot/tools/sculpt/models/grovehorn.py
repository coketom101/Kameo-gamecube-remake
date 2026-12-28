"""Grovehorn (original design): Stonehorn and Thornroot fused. The mountain of a man grown over by the forest: bark for hide, mossy
boulders, roots wound round the arms, a collar and kilt of leaves, a stag's antlers over the ivory horn, and a small tree in blossom on
its back. The powers wake with it: stage 1 grows moss, stage 2 the ridge of crystal."""
import math

import hero
from hero import off
from k64blend import T, S
from mathutils import Vector
from quad import absolute, bez, tube

wood = hero.script("thornroot")
BARK, BARK_D, BARK_L = (0.42, 0.30, 0.19), (0.25, 0.17, 0.12), (0.62, 0.48, 0.31)
ROCK, ROCK_L = (0.32, 0.38, 0.31), (0.50, 0.55, 0.42)
LEAF, LEAF_L, BUD, BUD_L, BEARD = wood.LEAF, wood.LEAF_L, wood.BUD, wood.BUD_L, (0.28, 0.45, 0.15)
TINTS = (LEAF, LEAF_L, (0.24, 0.50, 0.17))


def build():
    m, g = hero.based_on("stonehorn", "grovehorn", HIDE=BARK, HIDE_D=BARK_D, BELLY=BARK_L, SLATE=ROCK, SLATE_L=ROCK_L, BEARD=BEARD, CLOTH=(0.21, 0.36, 0.13), HIDES=(0.20, 0.17, 0.11), EYE=(0.62, 0.92, 0.28))
    m.TRIS = 22000
    m.surf.update({"*": "wood", LEAF: "cloth", LEAF_L: "cloth", TINTS[2]: "cloth", BEARD: "fur"})
    m.glows(BUD, BUD_L)
    # antlers
    absolute(m, "head")
    m.blend = 0.012
    with hero.bigger(m, (0, 1.835, -0.05), 1.75, (0, 0.085, -0.255)):
        for x in (-1, 1):
            wood.antler(m, x)
    m.blend = 0.030              # moss for hair
    for i in range(11):
        a = i * 2.4
        r = 0.050 * i ** 0.5
        hero.spike(m, BEARD if i % 3 else TINTS[2], (math.sin(a) * r, 1.965 - r * 0.25, -0.350 + math.cos(a) * r), (math.sin(a) * r * 1.9, 1.990 - r * 0.6, -0.310 + math.cos(a) * r * 1.8), 0.066, n=3)
    # leaves round the neck and over the shoulders
    absolute(m, "chest")
    for r in range(3):
        n = 15 - r
        for i in range(n):
            a = (i + 0.5 * (r % 2)) * math.tau / n
            if math.cos(a) > 0.80:
                continue         # room for the face
            p = (math.sin(a) * (0.300 + 0.075 * r), 1.735 - 0.055 * r, 0.030 - math.cos(a) * (0.220 + 0.060 * r))
            wood.leaf(m, TINTS[(i + r) % 3], p, -a, -0.42 - 0.20 * r, 0.270)
    absolute(m, "hips")          # kilt
    for r in range(2):
        for i in range(16):
            a = (i + 0.5 * r) * math.tau / 16
            if abs(math.sin(a)) < 0.42 and math.cos(a) > 0:
                continue
            wood.leaf(m, TINTS[(i + r) % 3], (math.sin(a) * 0.345, 0.900 - 0.06 * r, 0.055 - math.cos(a) * 0.310), -a, -1.18 + 0.14 * r, 0.330)
    for s, x, f in hero.sides(g.J):
        A, B, W = f("shoulder"), f("elbow"), f("wrist")
        wood.braid(m, "arm_" + s, hero.lerp(A, B, 0.30), hero.lerp(A, B, 1.05), (0.172, 0.145), 1.1 * x, 0.5, 0.034, (BARK_L, BARK_D))
        wood.braid(m, "fore_" + s, hero.lerp(B, W, 0.06), hero.lerp(B, W, 0.86), (0.168, 0.135), -1.2 * x, 1.2, 0.030, (BARK_L, BARK_D))
        absolute(m, "arm_" + s)
        for i in range(7):       # ferns out of the boulders
            a = i * math.tau / 7
            wood.leaf(m, TINTS[i % 3], off(A, x * 0.080 + math.sin(a) * 0.10, 0.150 - 0.05 * max(0, x * math.sin(a)), math.cos(a) * 0.11), a + math.pi, 0.15, 0.240)
        wood.blossom(m, off(A, x * 0.115, 0.215, -0.120), 0.066, (x * 0.4, 0.8, -0.5))
    tree(m)
    return m


def tree(m):
    """Its trunk leans back from between the shoulders."""
    absolute(m, "chest")
    m.blend = 0.030
    trunk = bez((-0.02, 1.640, 0.240), (0.060, 1.950, 0.340), (-0.030, 2.180, 0.430), 7)
    tube(m, BARK, trunk, [0.105, 0.080, 0.068, 0.062, 0.058, 0.054, 0.050, 0.046])
    for x, z in ((-0.20, 0.27), (0.18, 0.25), (-0.06, 0.42)):    # roots over the slate
        tube(m, BARK, bez((0, 1.700, 0.250), (x * 0.7, 1.690, z + 0.04), (x * 1.6, 1.480, z + 0.03), 5), [0.060, 0.050, 0.040, 0.032, 0.024, 0.014])
    ends = []
    for k, d in ((7, (0.02, 0.26, 0.06)), (6, (0.30, 0.17, 0.02)), (5, (-0.30, 0.16, -0.02)), (6, (-0.16, 0.18, 0.24)), (5, (0.17, 0.12, 0.25))):
        a = trunk[k]
        b = off(a, *d)
        m.blend = 0.012
        tube(m, BARK, bez(a, off(hero.lerp(a, b, 0.5), 0, -0.030, 0), b, 5), [0.046, 0.038, 0.031, 0.025, 0.019, 0.012])
        ends.append(b)
    for j, b in enumerate(ends):
        for i in range(13):      # a ball of leaves on each branch
            u = 1 - 2 * (i + 0.5) / 13
            a = i * 2.4 + j
            h = math.sqrt(1 - u * u)
            p = off(b, math.sin(a) * h * 0.095, u * 0.085 + 0.02, -math.cos(a) * h * 0.095)
            wood.leaf(m, TINTS[(i + j) % 3], p, -a, u * 0.9 - 0.15, 0.200)
        for i in range(3):
            a = i * 2.1 + j * 1.3
            v = Vector((math.sin(a), 0.75, -math.cos(a)))
            wood.blossom(m, tuple(Vector(b) + v * 0.115), 0.052, tuple(v))

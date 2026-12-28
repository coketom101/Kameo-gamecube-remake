"""Original props for the Moonfall Ruins: weathered masonry, columns, braziers, lightning rods, seed beds, a sunken moon dial.
  PYTHONPATH=<bpy env> python3 godot/tools/sculpt/ruins_props.py [name ...]"""
import math
import sys

import props
from props import Prop, bez
from sculpt import Prim
from k64blend import T, S, RX, RY, RZ

ST, ST_D, ST_L = (0.50, 0.52, 0.56), (0.34, 0.36, 0.41), (0.68, 0.69, 0.70)
BRONZE, BRONZE_D, COPPER = (0.52, 0.38, 0.20), (0.30, 0.22, 0.14), (0.30, 0.55, 0.48)
SOIL, WOOD, WOOD_L = (0.22, 0.15, 0.11), (0.60, 0.58, 0.55), (0.76, 0.74, 0.70)
ROOT, ROOT_L = (0.34, 0.25, 0.17), (0.46, 0.35, 0.23)


def masonry(p, w, h, gap=None, ragged=1.6, deep=0.55, course=0.62):
    """Courses of rough blocks, the top ones fallen away. gap(x, y) leaves a hole."""
    R, y, i = p.rng, 0.0, 0
    top = [h - ragged * abs(math.sin(k * 1.7 + p.seed)) * R.random() for k in range(24)]
    while y < h:
        x = -w / 2 + (0.0 if i % 2 else -0.45)
        while x < w / 2 - 0.1:
            bw = R.uniform(0.85, 1.45)
            c = min(max(x + bw / 2, -w / 2), w / 2)
            if y < top[int((c + w / 2) / w * 23)] and not (gap and gap(c, y + course / 2)):
                p.box((ST, ST, ST_L, ST_D)[R.randrange(4)], (bw / 2 - 0.025, course / 2 - 0.02, deep + R.uniform(-0.05, 0.07)), T(c, y + course / 2, R.uniform(-0.03, 0.03)) @ RZ(R.uniform(-0.012, 0.012)), 0.03)
            x += bw
        y += course
        i += 1


def wall_a():
    p = Prop("wall_a", 201)
    masonry(p, 6.4, 4.8, ragged=2.4)
    p.box(ST_D, (3.4, 0.35, 0.78), T(0, 0.05, 0), 0.04)
    p.build(2600, disp=0.05, freq=1.7, res=170, ridged=0.45, moss=0.75)


def wall_b():
    p = Prop("wall_b", 202)
    masonry(p, 6.4, 6.4, gap=lambda x, y: abs(x) < 1.0 and 1.7 < y < 4.3 + 0.0, ragged=2.0)
    for i in range(7):
        a = math.pi * (i + 0.5) / 7
        p.box(ST_L, (0.24, 0.34, 0.68), T(math.cos(a) * 1.16, 3.7 + math.sin(a) * 1.16, 0) @ RZ(a - math.pi / 2), 0.03)
    p.box(ST_L, (1.4, 0.13, 0.78), T(0, 1.62, 0), 0.03)
    p.box(ST_D, (3.4, 0.35, 0.78), T(0, 0.05, 0), 0.04)
    p.build(3000, disp=0.05, freq=1.7, res=180, ridged=0.45, moss=0.75)


def tower():
    """A round tower whose crown has broken open on one side."""
    p = Prop("tower", 203)
    R = p.rng
    for i in range(14):
        y = i * 0.78
        n = 13
        for k in range(n):
            a = (k + 0.5 * (i % 2)) * math.tau / n
            if y > 5.2 + 4.6 * (0.5 + 0.5 * math.cos(a - 0.8)):
                continue
            p.box((ST, ST_L, ST_D, ST)[R.randrange(4)], (0.60, 0.36, 0.42), T(math.cos(a) * 2.35, y + 0.39, math.sin(a) * 2.35) @ RY(-a + math.pi / 2) @ RZ(R.uniform(-0.02, 0.02)), 0.03)
    p.prims.append(Prim("cone", T(0, -0.6, 0), (2.95, 2.7, 1.0), ST_D, 0, 0.05))
    p.build(4200, disp=0.06, freq=1.4, res=190, ridged=0.45, moss=0.8)


def shaft(p, h, r, broken=False):
    p.box(ST_D, (r * 1.7, 0.30, r * 1.7), T(0, 0.10, 0), 0.03)
    p.box(ST, (r * 1.45, 0.20, r * 1.45), T(0, 0.52, 0), 0.03)
    n = int(h / 1.25)
    for i in range(n):
        p.prims.append(Prim("cone", T(0.02 * (-1) ** i, 0.7 + i * 1.25, 0) @ RY(i), (r * (1.0 - 0.02 * i), r * (0.98 - 0.02 * i), 1.22), ST_L if i % 2 else ST, 0, 0.02))
    for k in range(10):  # flutes
        a = k * math.tau / 10
        p.box(ST, (0.05, n * 1.25 / 2 - 0.1, 0.07), T(math.cos(a) * r * 0.98, 0.7 + n * 0.625, math.sin(a) * r * 0.98) @ RY(-a), 0.03)
    if broken:
        p.box(ST_D, (r * 0.75, 0.5, r * 0.6), T(0.12, 0.7 + n * 1.25, 0.05) @ RZ(0.5) @ RY(0.6), 0.10)
    return 0.7 + n * 1.25


def col_tall():
    p = Prop("col_tall", 204)
    y = shaft(p, 7.6, 0.62)
    p.box(ST_L, (0.86, 0.20, 0.86), T(0, y + 0.14, 0), 0.03)
    p.box(ST, (1.10, 0.22, 1.10), T(0, y + 0.52, 0), 0.03)
    for a in range(4):  # crescent carved on each side of the capital
        q = RY(a * math.pi / 2)
        for k in range(6):
            b = 0.6 + k * 0.42
            p.ell(ST_L, 0.10, q @ T(math.cos(b) * 0.36, y + 0.50 + math.sin(b) * 0.30 - 0.15, 1.10) @ S(1, 1, 0.6), 0.02)
    p.build(2200, disp=0.04, freq=1.8, res=170, ridged=0.4, moss=0.6)


def col_broken():
    p = Prop("col_broken", 205)
    shaft(p, 2.9, 0.62, True)
    p.prims.append(Prim("cone", T(1.5, 0.42, 1.0) @ RZ(math.pi / 2 - 0.05) @ RX(0.3), (0.60, 0.58, 1.9), ST, 0, 0.03))
    p.box(ST_D, (0.5, 0.32, 0.4), T(-1.2, 0.18, 0.7) @ RY(0.6) @ RZ(0.2), 0.05)
    p.build(1800, disp=0.05, freq=1.8, res=130, ridged=0.45, moss=0.8)


def moon_arch():
    """A freestanding ring of stone, a moon set on two piers."""
    p = Prop("moon_arch", 206)
    R = p.rng
    for sx in (-1, 1):
        for i in range(4):
            p.box((ST, ST_L, ST_D)[i % 3], (0.85 + R.uniform(-0.04, 0.06), 0.62, 0.95), T(sx * 3.5, 0.3 + i * 1.22, 0) @ RY(R.uniform(-0.05, 0.05)), 0.03)
    n = 19
    for i in range(n):
        a = -0.30 + (math.pi + 0.60) * i / (n - 1)
        if i in (13, 14):
            continue  # two stones have fallen
        p.box((ST, ST_L)[i % 2], (0.36, 0.62, 0.72), T(math.cos(a) * 3.55, 5.6 + math.sin(a) * 3.55, 0) @ RZ(a - math.pi / 2) @ RY(R.uniform(-0.04, 0.04)), 0.03)
    p.box(ST, (0.5, 0.4, 0.6), T(-2.0, 0.2, 1.6) @ RY(0.7) @ RZ(0.3), 0.05)
    p.build(3200, disp=0.05, freq=1.5, res=180, ridged=0.45, moss=0.7)


def brazier():
    p = Prop("brazier", 207)
    p.prims.append(Prim("cone", T(0, -0.2, 0), (0.62, 0.50, 0.42), ST_D, 0, 0.03))
    p.prims.append(Prim("cone", T(0, 0.2, 0), (0.30, 0.24, 0.95), ST, 0, 0.04))
    p.prims.append(Prim("cone", T(0, 1.05, 0), (0.30, 0.78, 0.42), ST_L, 0, 0.03))
    p.prims.append(Prim("cone", T(0, 1.42, 0), (0.80, 0.82, 0.12), BRONZE, 0, 0.02))
    p.ell(BRONZE_D, 0.62, T(0, 1.50, 0) @ S(1, 0.14, 1), 0.02)
    for i in range(3):
        a = i * math.tau / 3
        p.tube(BRONZE, bez((math.cos(a) * 0.80, 1.45, math.sin(a) * 0.80), (math.cos(a) * 1.12, 1.55, math.sin(a) * 1.12), (math.cos(a) * 1.0, 1.95, math.sin(a) * 1.0), 4), [0.07, 0.065, 0.055, 0.045, 0.02], 0.02)
    for i in range(6):
        a = i * 1.05
        p.box(props.BARK_D, (0.10, 0.09, 0.38), T(math.cos(a) * 0.25, 1.62, math.sin(a) * 0.25) @ RY(a) @ RX(0.3), 0.03)
    p.build(1500, disp=0.02, freq=2.6, res=130, ridged=0.3)


def rod():
    """A bronze lightning rod with copper coils: a storm creature can leap to it."""
    p = Prop("rod", 208)
    p.prims.append(Prim("cone", T(0, -0.3, 0), (0.95, 0.72, 0.75), ST_D, 0, 0.03))
    p.prims.append(Prim("cone", T(0, 0.42, 0), (0.62, 0.52, 0.32), ST_L, 0, 0.03))
    p.tube(BRONZE, [(0, 0.7, 0), (0, 2.6, 0), (0, 4.4, 0)], [0.20, 0.15, 0.10], 0.02)
    for i in range(7):
        r = 0.36 - 0.025 * i
        for k in range(12):
            a = k * math.tau / 12
            p.ell(COPPER, 0.065, T(math.cos(a) * r, 1.15 + i * 0.36 + k * 0.03, math.sin(a) * r) @ S(1.3, 0.8, 1.3), 0.03)
    for i in range(4):
        a = i * math.tau / 4
        p.tube(BRONZE, bez((0, 3.9, 0), (math.cos(a) * 0.62, 4.0, math.sin(a) * 0.62), (math.cos(a) * 0.46, 4.75, math.sin(a) * 0.46), 5), [0.08, 0.075, 0.07, 0.06, 0.045, 0.02], 0.02)
    p.build(2200, disp=0.012, freq=2.6, res=170)


def seedbed():
    p = Prop("seedbed", 209)
    for i in range(11):
        a = i * math.tau / 11
        p.box((ST, ST_L, ST_D)[i % 3], (0.36, 0.24, 0.22), T(math.cos(a) * 1.15, 0.10, math.sin(a) * 1.15) @ RY(-a + math.pi / 2) @ RZ((-1) ** i * 0.05), 0.04)
    p.ell(SOIL, 1.05, T(0, 0.08, 0) @ S(1, 0.22, 1), 0.04)
    for i in range(9):
        a = i * 2.4
        p.ell(SOIL, 0.20, T(math.cos(a) * 0.55, 0.26, math.sin(a) * 0.55) @ S(1, 0.6, 1), 0.08)
    p.build(1100, disp=0.03, freq=2.2, res=110)


def iron_gate():
    """A barred gate that something strong has to push up from below."""
    p = Prop("iron_gate", 210)
    for i in range(7):
        x = -2.1 + i * 0.7
        p.tube(BRONZE_D, [(x, 0.0, 0), (x, 5.6, 0)], [0.10, 0.10], 0.01)
        p.prims.append(Prim("cone", T(x, 0.0, 0) @ RZ(math.pi), (0.13, 0.01, 0.42), BRONZE, 0, 0.01))
    for y in (0.7, 2.1, 3.5, 4.9):
        p.box(BRONZE_D, (2.35, 0.13, 0.12), T(0, y, 0), 0.01)
    for i in range(9):
        a = i * math.tau / 9 - 0.6
        if i < 6:
            p.box(BRONZE, (0.15, 0.24, 0.10), T(math.cos(a * 0.8) * 0.72, 2.8 + math.sin(a * 0.8) * 0.72, 0.16) @ RZ(a * 0.8), 0.04)
    p.build(1800, disp=0.012, freq=2.4, res=180)


def gate_house():
    """Two square piers and a lintel that the iron gate runs in."""
    p = Prop("gate_house", 211)
    R = p.rng
    for sx in (-1, 1):
        for i in range(9):
            for sz in (-1, 1):
                p.box((ST, ST_L, ST_D, ST)[R.randrange(4)], (1.05 + R.uniform(-0.05, 0.05), 0.40, 0.62), T(sx * 3.55, 0.35 + i * 0.82, sz * 0.66), 0.03)
        p.box(ST_D, (1.35, 0.45, 1.65), T(sx * 3.55, -0.05, 0), 0.03)
        p.prims.append(Prim("cone", T(sx * 3.55, 7.5, 0), (1.5, 0.2, 1.7), ST_D, 0, 0.04))
    p.box(ST_L, (3.6, 0.55, 1.05), T(0, 6.55, 0), 0.03)
    p.box(ST, (3.0, 0.45, 0.9), T(0, 7.5, 0), 0.03)
    for k in range(12):  # a crescent moon over the way in
        b = 0.5 + k * 0.40
        p.ell(ST_L, 0.10 + 0.13 * math.sin(math.pi * k / 11), T(math.cos(b) * 0.85 - 0.1, 7.3 + math.sin(b) * 0.85, 1.05) @ S(1, 1, 0.7), 0.04)
    p.build(3400, disp=0.05, freq=1.6, res=190, ridged=0.4, moss=0.6)


def owl_statue():
    """A seated guardian with an owl's face, half the size of a house."""
    p = Prop("owl_statue", 212)
    p.box(ST_D, (1.7, 0.55, 1.5), T(0, 0.3, 0), 0.04)
    p.box(ST, (1.45, 0.25, 1.25), T(0, 1.05, 0), 0.04)
    p.ell(ST, 1.15, T(0, 2.5, 0.1) @ S(1.0, 1.25, 0.92), 0.2)
    p.ell(ST_L, 0.82, T(0, 2.35, -0.55) @ S(0.95, 1.2, 0.65), 0.12)
    p.ell(ST, 0.92, T(0, 4.15, -0.05) @ S(1.12, 0.92, 0.95), 0.2)
    for sx in (-1, 1):
        p.ell(ST_D, 0.62, T(sx * 1.02, 2.6, 0.15) @ RZ(sx * 0.12) @ S(0.42, 1.75, 1.05), 0.08)
        p.prims.append(Prim("cone", T(sx * 0.62, 4.65, -0.1) @ RZ(-sx * 0.35), (0.30, 0.03, 0.75), ST_D, 0, 0.10))
        p.prims.append(Prim("cone", T(sx * 0.40, 4.25, -0.72) @ RX(-math.pi / 2), (0.40, 0.34, 0.14), ST_L, 0, 0.03))
        p.ell(ST_D, 0.20, T(sx * 0.40, 4.25, -0.90) @ S(1, 1, 0.5), 0.02)
        for k in range(3):
            p.ell(ST_L, 0.17, T(sx * 0.45 + (k - 1) * 0.22, 1.42, -0.95) @ S(0.7, 0.8, 1.4), 0.04)
    p.prims.append(Prim("cone", T(0, 4.10, -0.85) @ RX(-math.pi * 0.72), (0.17, 0.02, 0.45), ST_D, 0, 0.03))
    for r in range(4):
        for k in range(5 - r % 2):
            p.ell(ST, 0.17, T((k - 2 + 0.5 * (r % 2)) * 0.30, 2.95 - r * 0.32, -1.02 + 0.07 * abs(k - 2)) @ S(1, 1.2, 0.4), 0.02)
    p.build(3200, disp=0.04, freq=1.7, res=170, ridged=0.4, moss=0.7)


def ghost_tree():
    """A bare white tree, for the skyline."""
    p = Prop("ghost_tree", 213)
    R = p.rng

    def grow(b, d, ln, r, n):
        e = [b[i] + d[i] * ln for i in range(3)]
        m = [(b[i] + e[i]) / 2 + R.uniform(-0.12, 0.12) * ln for i in range(3)]
        q = bez(b, m, e, 4)
        p.tube(WOOD if n > 1 else WOOD_L, q, [r, r * 0.93, r * 0.85, r * 0.76, r * 0.66], 0.05)
        if n:
            for k in range(3 if n > 2 else 2):
                a = R.uniform(0, 6.28)
                s = R.uniform(0.45, 0.85)
                v = [d[0] + math.cos(a) * s, d[1] * 0.85 + 0.12, d[2] + math.sin(a) * s]
                l = math.sqrt(sum(c * c for c in v))
                grow(e, [c / l for c in v], ln * R.uniform(0.62, 0.8), r * 0.62, n - 1)
    grow((0, -0.3, 0), (0.12, 0.99, 0.05), 2.5, 0.42, 4)
    for i in range(6):
        a = i * 1.05
        p.tube(WOOD, bez((0, 0.5, 0), (math.cos(a) * 0.6, 0.35, math.sin(a) * 0.6), (math.cos(a) * 1.35, -0.25, math.sin(a) * 1.35), 4), [0.26, 0.22, 0.17, 0.12, 0.07], 0.08)
    p.build(3000, disp=0.03, freq=2.2, res=190, ridged=0.5, stretch=(1, 3, 1))


def moon_dial():
    """The floor of the last court: rings of stone round a sunken crescent."""
    p = Prop("moon_dial", 214)
    for r0, n, w, c in ((4.6, 26, 0.50, 0), (3.5, 20, 0.46, 1), (2.45, 14, 0.42, 2)):
        for i in range(n):
            a = i * math.tau / n
            p.box((ST, ST_L, ST_D)[(i + c) % 3], (math.pi * r0 / n - 0.03, 0.16, w), T(math.cos(a) * r0, 0, math.sin(a) * r0) @ RY(-a + math.pi / 2), 0.02)
    p.prims.append(Prim("cone", T(0, -0.16, 0), (1.85, 1.80, 0.26), ST_D, 0, 0.02))
    for k in range(14):
        b = 0.4 + k * 0.34
        p.ell(ST_L, 0.12 + 0.26 * math.sin(math.pi * k / 13), T(math.cos(b) * 1.15, 0.08, math.sin(b) * 1.15) @ S(1, 0.35, 1), 0.04)
    p.build(3200, disp=0.02, freq=1.9, res=200, ridged=0.3, moss=0.3)


def tangle():
    """What a seed grows into: ropes of root that shoulder a weight upwards. Grows from y = 0."""
    p = Prop("tangle", 215)
    R = p.rng
    for i in range(7):
        a = i * math.tau / 7
        r = 0.55
        pts = []
        for k in range(13):
            t = k / 12
            b = a + t * 4.2 * (1 if i % 2 else -1)
            s = r * (0.75 + 0.5 * math.sin(t * 5 + i))
            pts.append((math.cos(b) * s, t * 5.6 - 0.2, math.sin(b) * s))
        p.tube(ROOT if i % 2 else ROOT_L, pts, [0.21 - 0.011 * k for k in range(13)], 0.05)
    for i in range(16):
        y = 0.6 + i * 0.31
        a = i * 2.4
        p.ell((0.34, 0.58, 0.20), 0.34, T(math.cos(a) * 0.85, y, math.sin(a) * 0.85) @ RY(-a) @ RZ(0.5) @ S(1.2, 0.14, 0.65), 0.02)
    p.build(2600, disp=0.02, freq=2.4, res=170, ridged=0.3)


ALL = [wall_a, wall_b, tower, col_tall, col_broken, moon_arch, brazier, rod, seedbed, iron_gate, gate_house, owl_statue, ghost_tree, moon_dial, tangle]
if __name__ == "__main__":
    for fn in ALL:
        if len(sys.argv) < 2 or fn.__name__ in sys.argv[1:]:
            fn()

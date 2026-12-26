"""Original props for Rootholm, the hub village: the Great Tree, cottages, a mushroom house, a stump house, the smithy, the
mill, stalls and everything that stands about in a street.
  PYTHONPATH=<bpy env> python3 godot/tools/sculpt/village_props.py [name ...]"""
import math
import sys

import props
from mathutils import Vector
from props import Prop, bez, canopy
from sculpt import Prim
from k64blend import T, S, RX, RY, RZ

BARK, BARK_D, BARK_L = (0.44, 0.31, 0.21), (0.27, 0.18, 0.13), (0.60, 0.45, 0.30)
ST, ST_D, ST_L, PLASTER = (0.60, 0.57, 0.52), (0.42, 0.40, 0.40), (0.74, 0.70, 0.62), (0.93, 0.86, 0.70)
WOOD, WOOD_D, WOOD_L = (0.52, 0.35, 0.21), (0.34, 0.22, 0.14), (0.70, 0.52, 0.33)
TEAL, TEAL_D, RUST, RUST_D = (0.20, 0.50, 0.52), (0.13, 0.36, 0.41), (0.76, 0.36, 0.20), (0.56, 0.24, 0.15)
MOSS, MOSS_D, IRON, GOLD = (0.42, 0.58, 0.22), (0.28, 0.43, 0.17), (0.26, 0.27, 0.31), (0.88, 0.66, 0.24)
CAP, CAP_D, SPOT, STEM = (0.84, 0.26, 0.20), (0.64, 0.15, 0.15), (0.98, 0.91, 0.76), (0.94, 0.86, 0.71)
SOIL, LEAF, ORANGE, CREAM = (0.30, 0.20, 0.14), (0.36, 0.62, 0.24), (0.95, 0.52, 0.14), (0.96, 0.91, 0.78)
tau = math.tau


def ringpos(a, r, y): return (math.sin(a) * r, y, -math.cos(a) * r)


def shingles(p, y0, y1, r0, r1, cols, rows, size=0.42, curl=0.0, lean=(0, 0), skip=None):
    """A round roof of overlapping leaf-shaped shingles, from the eaves (y0, r0) to the tip (y1, r1)."""
    R = p.rng
    for i in range(rows):
        t = i / (rows - 1)
        y = y0 + (y1 - y0) * t
        r = r0 + (r1 - r0) * t ** (0.82 + curl)
        n = max(5, int(r * tau / (size * 1.45)))
        slope = math.atan2(y1 - y0, r0 - r1)
        for k in range(n):
            a = (k + 0.5 * (i % 2)) * tau / n
            if skip and skip(a, y):
                continue
            x, _, z = ringpos(a, r, 0)
            p.box(cols[R.randrange(len(cols))], (size * 0.80, size * 0.86, 0.055), T(x + lean[0] * t * t, y, z + lean[1] * t * t) @ RY(-a) @ RX(math.pi / 2 - slope + 0.10) @ RZ(R.uniform(-0.05, 0.05)), 0.025)


def door(p, r, w=0.62, h=1.75, y=0.0, a=0.0, col=WOOD):
    """An arched plank door with a stone frame, set in a round wall of radius r."""
    X = RY(-a)
    for i in range(5):
        x = (i - 2) * w * 0.40
        p.box(col if i % 2 else WOOD_L, (w * 0.185, (h - 0.16 * abs(i - 2)) / 2, 0.07), X @ T(x, y + (h - 0.16 * abs(i - 2)) / 2, -r - 0.03), 0.012)
    for yy in (0.45, 1.30):
        p.box(IRON, (w * 0.92, 0.045, 0.035), X @ T(0, y + yy, -r - 0.12), 0.01)
    p.ell(GOLD, 0.055, X @ T(w * 0.62, y + 0.88, -r - 0.15), 0.01)
    for i in range(11):
        b = math.pi * i / 10
        p.box((ST_L, ST)[i % 2], (0.15, 0.15, 0.17), X @ T(math.cos(b) * (w + 0.17), y + 1.12 + math.sin(b) * (h - 0.95), -r - 0.03) @ RZ(b), 0.03)
    for sx in (-1, 1):
        for j in range(4):
            p.box((ST, ST_L)[j % 2], (0.16, 0.145, 0.18), X @ T(sx * (w + 0.17), y + 0.13 + j * 0.29, -r - 0.03), 0.03)
    p.box(ST_L, (w + 0.36, 0.10, 0.42), X @ T(0, y - 0.02, -r - 0.24), 0.04)


def window(p, r, a, y, w=0.34, h=0.42, box=True):
    X = RY(-a)
    f = (X @ T(0, 0, -1)).translation
    p.pane((X @ T(0, y, -r - 0.075)).translation, f, w, h)
    for sx in (-1, 1):
        p.box(WOOD_D, (0.055, h + 0.06, 0.09), X @ T(sx * (w + 0.02), y, -r - 0.05), 0.012)
        p.box(TEAL, (0.17, h, 0.035), X @ T(sx * (w + 0.27), y, -r - 0.02) @ RY(sx * 0.30), 0.012)  # shutters
    for sy in (-1, 1):
        p.box(WOOD_D, (w + 0.08, 0.055, 0.10), X @ T(0, y + sy * (h + 0.02), -r - 0.05), 0.012)
    p.box(WOOD_D, (0.024, h, 0.04), X @ T(0, y, -r - 0.09), 0.008)
    p.box(WOOD_D, (w, 0.024, 0.04), X @ T(0, y + 0.04, -r - 0.09), 0.008)
    if box:
        p.box(WOOD, (w + 0.10, 0.10, 0.13), X @ T(0, y - h - 0.16, -r - 0.20), 0.02)
        for i in range(7):
            x = (i - 3) * w * 0.33
            p.ell(LEAF, 0.10, X @ T(x, y - h - 0.03, -r - 0.21), 0.03)
            if i % 2 == 0:
                p.ell(((0.98, 0.45, 0.55), (1.0, 0.82, 0.3), CREAM)[i // 2 % 3], 0.062, X @ T(x, y - h + 0.055, -r - 0.27), 0.012)


def stones(p, r, h, a0=0.0, courses=5):
    """The stones that show through the plaster near the ground."""
    R = p.rng
    for j in range(courses):
        n = int(r * tau / 0.62)
        for k in range(n):
            if R.random() < 0.10 + j * 0.17:
                continue
            a = (k + 0.5 * (j % 2)) * tau / n + a0
            x, y, z = ringpos(a, r, 0.16 + j * 0.30)
            p.box((ST, ST_L, ST_D)[R.randrange(3)], (0.27, 0.135, 0.13), T(x, y, z) @ RY(-a), 0.05)


def chimney(p, x, z, y0, y1):
    y, i = y0, 0
    while y < y1:
        p.box((ST, ST_D, ST_L)[i % 3], (0.30, 0.15, 0.30), T(x + 0.02 * (i % 2), y, z) @ RY(0.1 * (i % 3)), 0.04)
        y += 0.27
        i += 1
    p.box(ST_L, (0.38, 0.08, 0.38), T(x, y1, z), 0.03)
    p.prims.append(Prim("cone", T(x, y1 + 0.05, z), (0.17, 0.13, 0.35), RUST, 0, 0.02))


def cottage_a():
    """A round cottage with a leaf-shingled roof whose tip has gone floppy."""
    p = Prop("cottage_a", 301)
    p.prims.append(Prim("cone", T(0, -0.4, 0), (2.62, 2.50, 3.2), PLASTER, 0, 0.05))
    stones(p, 2.56, 2.4)
    for k in range(8):
        a = (k + 0.5) * tau / 8
        x, y, z = ringpos(a, 2.52, 1.35)
        p.box(WOOD_D, (0.10, 1.35, 0.10), T(x, y, z) @ RY(-a), 0.03)
    p.prims.append(Prim("cone", T(0, 2.45, 0), (3.05, 0.25, 3.0), RUST_D, 0, 0.05))
    shingles(p, 2.42, 5.7, 3.30, 0.22, (RUST, RUST, RUST_D, (0.84, 0.46, 0.26)), 11, lean=(0.55, 0.1))
    p.tube(RUST_D, bez((0.50, 5.5, 0.1), (0.75, 6.3, 0.1), (1.25, 6.15, 0.1), 5), [0.24, 0.20, 0.15, 0.10, 0.07, 0.04])
    door(p, 2.52)
    for a in (1.05, -1.05, 2.5):
        window(p, 2.50, a, 1.38)
    chimney(p, -1.55, 1.1, 3.4, 5.4)
    p.build(9000, disp=0.012, freq=2.4, res=270, moss=0.35)


def cottage_b():
    """A house in a toadstool."""
    p = Prop("cottage_b", 302)
    p.tube(STEM, [(0, -0.4, 0), (0, 1.0, 0), (0.05, 2.4, 0), (0.1, 3.9, 0)], [2.55, 2.15, 1.95, 2.15], 0.3)
    p.ell((0.90, 0.80, 0.64), 3.45, T(0.1, 3.95, 0) @ S(1, 0.20, 1), 0.2)
    p.ell(CAP, 3.75, T(0.1, 4.15, 0) @ S(1, 0.60, 1), 0.12)
    for k in range(26):  # gills
        a = k * tau / 26
        x, _, z = ringpos(a, 2.6, 0)
        p.box(CREAM, (0.045, 0.20, 0.85), T(0.1 + x, 3.72, z) @ RY(-a), 0.03)
    R = p.rng
    for i in range(17):
        a, t = i * 2.4, 0.22 + 0.72 * ((i * 0.618) % 1)
        r = 3.75 * math.sin(t * math.pi / 2)
        y = 4.15 + 3.75 * 0.60 * math.cos(t * math.pi / 2)
        x, _, z = ringpos(a, r, 0)
        p.ell(SPOT, R.uniform(0.26, 0.50), T(0.1 + x, y, z) @ RY(-a) @ RX(-t * 1.0) @ S(1, 0.32, 1), 0.04)
    door(p, 2.16)
    window(p, 2.02, 1.1, 1.55)
    window(p, 2.02, -1.1, 1.55)
    window(p, 1.98, 0.0, 2.95, 0.28, 0.26, False)
    window(p, 2.02, 2.7, 1.6)
    p.tube(STEM, [(2.9, -0.3, -0.7), (2.95, 0.9, -0.75)], [0.32, 0.22], 0.05)  # its little ones
    p.ell(CAP, 0.62, T(2.95, 0.98, -0.75) @ S(1, 0.6, 1), 0.05)
    p.tube(STEM, [(-2.7, -0.3, 0.9), (-2.75, 0.55, 0.95)], [0.24, 0.17], 0.05)
    p.ell(CAP_D, 0.44, T(-2.75, 0.62, 0.95) @ S(1, 0.6, 1), 0.05)
    p.build(9000, disp=0.015, freq=1.8, res=260, moss=0.12)


def cottage_c():
    """A house in the stump of an old oak, with a turf roof and an upstairs."""
    p = Prop("cottage_c", 303)
    p.tube(BARK, [(0, -0.5, 0), (0, 0.8, 0), (0.05, 2.4, 0), (0.0, 4.5, 0)], [2.95, 2.45, 2.25, 2.35], 0.2)
    for i in range(22):  # ridges of bark
        a = i * tau / 22 + 0.14
        if abs((a + math.pi) % tau - math.pi) < 0.38:
            continue
        x, _, z = ringpos(a, 1, 0)
        p.tube((BARK_D, BARK, BARK_L)[i % 3], [(x * 3.0, -0.3, z * 3.0), (x * 2.48, 0.9, z * 2.48), (x * 2.28, 2.5, z * 2.28), (x * 2.40, 4.4, z * 2.40)], [0.32, 0.24, 0.20, 0.17], 0.10)
    for i in range(8):
        a = i * tau / 8 + 0.4
        x, _, z = ringpos(a, 1, 0)
        p.tube(BARK_D, bez((x * 2.3, 0.7, z * 2.3), (x * 3.1, 0.3, z * 3.1), (x * 4.0, -0.4, z * 4.0), 4), [0.48, 0.40, 0.30, 0.2, 0.1], 0.2)
    p.ell(MOSS, 2.75, T(0, 4.35, 0) @ S(1, 0.42, 1), 0.2)
    R = p.rng
    for i in range(44):
        a, r = i * 2.4, 2.72 * math.sqrt((i + 0.5) / 44)
        x, _, z = ringpos(a, r, 0)
        p.ell((MOSS, MOSS_D, (0.52, 0.68, 0.28))[i % 3], R.uniform(0.34, 0.52), T(x, 4.40 + 1.05 * math.sqrt(max(0, 1 - (r / 2.85) ** 2)), z) @ S(1, 0.6, 1), 0.10)
    door(p, 2.42, col=TEAL)
    window(p, 2.32, 1.0, 1.45)
    window(p, 2.32, -1.0, 1.45)
    window(p, 2.22, 0.12, 3.30, 0.34, 0.36)
    window(p, 2.30, 2.4, 2.2)
    for i in range(7):  # bracket mushrooms climb one side like steps
        a = 1.45 + i * 0.13
        x, _, z = ringpos(a, 2.42, 0)
        p.ell((0.90, 0.66, 0.36), 0.42, T(x, 0.5 + i * 0.42, z) @ RY(-a) @ S(1.1, 0.24, 1.0), 0.05)
    p.tube(BARK, bez((-1.7, 3.6, 0.6), (-2.8, 4.4, 0.8), (-3.1, 5.5, 0.6), 5), [0.42, 0.36, 0.30, 0.24, 0.17, 0.09], 0.15)
    canopy(p, (-3.1, 5.8, 0.6), (1.0, 0.75, 1.0), 40, 0.42)
    chimney(p, 1.2, 0.9, 5.0, 6.3)
    p.build(9000, disp=0.03, freq=2.2, res=260, ridged=0.4, moss=0.35, stretch=(1, 2.4, 1))


def smithy():
    """An open shed with a stone forge at the back. The coals are lit by the game."""
    p = Prop("smithy", 304)
    R = p.rng
    for x, z in ((-2.7, -1.7), (2.7, -1.7), (-2.7, 1.9), (2.7, 1.9)):
        p.tube(WOOD, [(x, -0.4, z), (x * 0.99, 1.5, z), (x * 0.97, 3.1, z)], [0.20, 0.17, 0.18], 0.04)
        p.box(ST, (0.34, 0.22, 0.34), T(x, 0.08, z), 0.05)
        p.tube(WOOD_D, [(x * 0.97, 2.2, z), (x * 0.74, 2.95, z)], [0.09, 0.09], 0.03)
    for z in (-1.75, 1.95):
        p.box(WOOD_D, (3.2, 0.15, 0.15), T(0, 3.10, z), 0.03)
    for side in (-1, 1):  # pitched roof of planks and shingles
        for j in range(6):
            for i in range(9):
                t = j / 5
                p.box((TEAL, TEAL_D, (0.26, 0.58, 0.58))[R.randrange(3)], (0.40, 0.055, 0.34), T(-3.1 + i * 0.775 + 0.20 * (j % 2), 3.25 + 1.55 * t, 0.1 + side * (2.55 - 2.45 * t)) @ RX(side * 0.565) @ RY(R.uniform(-0.05, 0.05)), 0.02)
    p.box(WOOD_D, (3.5, 0.12, 0.12), T(0, 4.88, 0.1), 0.03)
    for j in range(4):  # the forge
        for k in range(7):
            p.box((ST, ST_D, ST_L)[R.randrange(3)], (0.24, 0.13, 0.62), T(-0.95 + k * 0.32 + 0.1 * (j % 2), 0.14 + j * 0.27, 1.25), 0.04)
    p.box(ST_D, (1.25, 0.09, 0.75), T(0, 1.14, 1.20), 0.03)
    p.ell((0.16, 0.12, 0.12), 0.62, T(0, 1.22, 1.15) @ S(1.3, 0.25, 0.8), 0.04)
    for sx in (-1, 1):
        for j in range(4):
            p.box((ST, ST_L)[j % 2], (0.16, 0.16, 0.55), T(sx * 1.08, 1.36 + j * 0.30, 1.35), 0.04)
    p.prims.append(Prim("cone", T(0, 2.4, 1.45), (1.05, 0.42, 1.2), ST, 0, 0.08))
    chimney(p, 0, 1.45, 3.4, 5.9)
    p.tube(WOOD, [(1.45, -0.2, -0.5), (1.45, 0.55, -0.5)], [0.36, 0.33], 0.05)  # anvil on its block
    p.box(IRON, (0.20, 0.10, 0.17), T(1.45, 0.64, -0.5), 0.03)
    p.box(IRON, (0.13, 0.10, 0.11), T(1.45, 0.78, -0.5), 0.03)
    p.box(IRON, (0.36, 0.09, 0.17), T(1.45, 0.93, -0.5), 0.03)
    p.tube(IRON, [(1.10, 0.95, -0.5), (0.80, 0.99, -0.5)], [0.11, 0.02], 0.03)
    p.tube(WOOD_D, [(-1.75, -0.2, -0.3), (-1.75, 0.62, -0.3)], [0.42, 0.44], 0.04)  # water barrel
    for y in (0.1, 0.5):
        p.tube(IRON, [(-1.75, y, -0.3), (-1.75, y + 0.05, -0.3)], [0.46, 0.46], 0.01)
    for i in range(3):  # tools on the beam
        p.tube(WOOD_L, [(-1.6 + i * 0.5, 2.92, -1.9), (-1.6 + i * 0.5, 2.25, -1.93)], [0.035, 0.035], 0.02)
        p.box(IRON, (0.14, 0.09, 0.06), T(-1.6 + i * 0.5, 2.20, -1.94), 0.02)
    p.build(9500, disp=0.012, freq=2.4, res=280, moss=0.25)


def mill():
    """A round mill with a door and a balcony; its sails are a prop of their own."""
    p = Prop("mill", 305)
    p.prims.append(Prim("cone", T(0, -0.5, 0), (2.9, 1.85, 8.2), PLASTER, 0, 0.05))
    stones(p, 2.82, 2.4, courses=5)
    for y, r in ((3.0, 2.52), (5.5, 2.20)):
        for k in range(20):
            a = k * tau / 20
            x, _, z = ringpos(a, r, 0)
            p.box(WOOD_D, (0.40, 0.09, 0.09), T(x, y, z) @ RY(-a), 0.02)
    p.prims.append(Prim("cone", T(0, 7.5, 0), (2.25, 0.2, 2.6), TEAL_D, 0, 0.05))
    shingles(p, 7.5, 10.1, 2.45, 0.25, (TEAL, TEAL_D, (0.26, 0.58, 0.58)), 9)
    p.ell(GOLD, 0.20, T(0, 10.35, 0), 0.03)
    p.tube(WOOD_D, [(0, 6.9, -1.4), (0, 7.0, -2.75)], [0.22, 0.20], 0.04)
    door(p, 2.74)
    window(p, 2.36, 0.0, 4.2, 0.32, 0.40)
    window(p, 2.62, 1.6, 1.9)
    window(p, 2.62, -1.6, 1.9)
    window(p, 2.20, 2.6, 5.0, 0.28, 0.34, False)
    p.build(8000, disp=0.012, freq=2.0, res=290, moss=0.2)


def sails():
    """Four sails like dragonfly wings, turning round z."""
    p = Prop("sails", 306)
    p.ell(GOLD, 0.34, T(0, 0, -0.10) @ S(1, 1, 0.7), 0.04)
    for i in range(4):
        X = RZ(i * math.pi / 2 + 0.3)
        v = lambda x, y, z=0.0: tuple((X @ T(x, y, z)).translation)
        p.tube(WOOD_D, [v(0, 0), v(0, 2.2), v(0, 4.5)], [0.12, 0.10, 0.07], 0.02)
        p.tube(WOOD, [v(0, 0.8), v(0.75, 1.6), v(1.10, 3.0), v(0.70, 4.2), v(0, 4.5)], [0.06, 0.06, 0.06, 0.055, 0.05], 0.02)
        for j in range(8):
            y = 1.05 + j * 0.45
            w = 1.10 * math.sin(math.pi * min(1, max(0.12, (y - 0.55) / 4.15)))
            p.tube(WOOD, [v(0, y), v(w, y + 0.05)], [0.035, 0.03], 0.01)
            p.box(CREAM if j % 2 else (0.93, 0.62, 0.34), (w / 2, 0.215, 0.022), X @ T(w / 2, y + 0.22, 0.02), 0.01)
    p.build(3600, res=260)


def stall():
    p = Prop("stall", 307)
    for x in (-1.25, 1.25):
        for z, h in ((-0.65, 2.15), (0.65, 2.55)):
            p.tube(WOOD, [(x, -0.2, z), (x, h, z)], [0.07, 0.06], 0.02)
    for i in range(7):  # striped awning with a scalloped edge
        x = -1.35 + i * 0.45
        c = CREAM if i % 2 else (0.90, 0.36, 0.30)
        p.box(c, (0.226, 0.035, 0.95), T(x, 2.38, -0.05) @ RX(-0.30), 0.01)
        p.ell(c, 0.225, T(x, 2.09, -0.955) @ S(1, 1, 0.14), 0.01)
    p.box(WOOD_L, (1.40, 0.06, 0.62), T(0, 0.88, 0), 0.02)
    for i in range(8):
        p.box((WOOD, WOOD_D)[i % 2], (0.165, 0.38, 0.035), T(-1.19 + i * 0.34, 0.46, -0.55), 0.01)
    R = p.rng
    for b, (x, c) in enumerate(((-0.90, (0.90, 0.22, 0.18)), (-0.05, ORANGE), (0.85, (0.56, 0.74, 0.22)))):
        p.box(WOOD_D, (0.36, 0.09, 0.36), T(x, 1.02, -0.12), 0.02)
        for i in range(12):
            p.ell(c, 0.115, T(x - 0.24 + (i % 4) * 0.16, 1.14 + 0.09 * (i // 8), -0.34 + (i // 4 % 3) * 0.20 + R.uniform(-0.02, 0.02)), 0.015)
    p.build(3600, res=170)


def well():
    p = Prop("well", 308)
    R = p.rng
    for j in range(4):
        for k in range(12):
            a = (k + 0.5 * (j % 2)) * tau / 12
            x, _, z = ringpos(a, 1.0, 0)
            p.box((ST, ST_L, ST_D)[R.randrange(3)], (0.25, 0.13, 0.15), T(x, 0.10 + j * 0.25, z) @ RY(-a), 0.04)
    p.prims.append(Prim("cone", T(0, 0.55, 0), (0.92, 0.92, 0.06), (0.10, 0.26, 0.34), 0, 0.02))
    for sx in (-1, 1):
        p.tube(WOOD, [(sx * 1.05, 0, 0), (sx * 1.05, 2.35, 0)], [0.12, 0.10], 0.03)
    p.tube(WOOD_D, [(-1.05, 1.75, 0), (1.05, 1.75, 0)], [0.11, 0.11], 0.02)
    p.tube(WOOD_L, [(0, 1.7, 0), (0, 1.25, 0)], [0.028, 0.028], 0.01)
    p.tube(WOOD_D, [(0, 0.92, 0), (0, 1.22, 0)], [0.16, 0.20], 0.02)
    shingles(p, 2.25, 3.35, 1.55, 0.15, (MOSS, MOSS_D, (0.52, 0.68, 0.28)), 6, 0.34)
    p.prims.append(Prim("cone", T(0, 2.22, 0), (1.4, 0.15, 1.05), MOSS_D, 0, 0.03))
    p.build(3600, disp=0.01, freq=2.4, res=170, moss=0.3)


def lantern():
    """A street lantern grown from a crook of root. The flame is the game's."""
    p = Prop("lantern", 309)
    p.tube(BARK, bez((0, -0.3, 0), (0.05, 2.5, 0), (0.1, 3.05, 0), 6), [0.17, 0.12, 0.10, 0.09, 0.09, 0.08, 0.08], 0.03)
    p.tube(BARK, bez((0.1, 3.05, 0), (0.12, 3.7, 0), (0.85, 3.35, 0), 7), [0.08, 0.08, 0.075, 0.07, 0.065, 0.06, 0.05, 0.03], 0.03)
    p.tube(BARK_L, bez((0.02, 1.6, 0), (0.45, 2.3, 0.1), (0.35, 2.9, 0), 5), [0.05, 0.05, 0.045, 0.04, 0.03, 0.02], 0.03)
    for i in range(5):
        a = i * tau / 5
        p.tube(BARK_D, [(0, 0.3, 0), (math.cos(a) * 0.40, -0.15, math.sin(a) * 0.40)], [0.12, 0.05], 0.05)
    p.tube(IRON, [(0.85, 3.33, 0), (0.85, 3.10, 0)], [0.02, 0.02], 0.01)
    p.prims.append(Prim("cone", T(0.85, 2.96, 0), (0.24, 0.04, 0.18), TEAL, 0, 0.02))
    p.ell(IRON, 0.17, T(0.85, 2.50, 0) @ S(1, 0.3, 1), 0.02)
    for i in range(5):
        a = i * tau / 5
        p.tube(IRON, [(0.85 + math.cos(a) * 0.165, 2.52, math.sin(a) * 0.165), (0.85 + math.cos(a) * 0.18, 2.97, math.sin(a) * 0.18)], [0.018, 0.018], 0.01)
    p.shard((1.0, 0.86, 0.45), (0.85, 2.54, 0), (0.85, 2.98, 0), 0.11, 7)
    p.build(1500, res=190)


def fence():
    p = Prop("fence", 310)
    R = p.rng
    for i in range(7):
        x = -1.35 + i * 0.45
        h = 0.95 + R.uniform(-0.09, 0.10)
        p.tube((WOOD_L, WOOD, BARK_L)[i % 3], [(x, -0.25, 0), (x + R.uniform(-0.03, 0.03), h, 0), (x, h + 0.14, 0)], [0.095, 0.085, 0.015], 0.02)
    for y in (0.32, 0.72):
        p.tube(WOOD_D, [(-1.55, y, 0.08), (0, y + 0.03, 0.08), (1.55, y - 0.02, 0.08)], [0.055, 0.06, 0.055], 0.02)
    p.build(1000, res=130, moss=0.3)


def signpost():
    p = Prop("signpost", 311)
    p.tube(WOOD, [(0, -0.3, 0), (0.03, 1.3, 0), (0, 2.6, 0)], [0.12, 0.10, 0.09], 0.02)
    for y, a, c in ((2.25, 0.0, WOOD_L), (1.85, math.pi * 0.52, CREAM), (1.45, -math.pi * 0.48, WOOD_L)):
        X = T(0, y, 0) @ RY(a)
        p.box(c, (0.12, 0.14, 0.48), X @ T(0, 0, -0.55) @ S(0.35, 1, 1), 0.02)
        p.box(c, (0.042, 0.115, 0.115), X @ T(0, 0, -1.05) @ RX(math.pi / 4), 0.02)
    p.ell(GOLD, 0.11, T(0, 2.68, 0), 0.02)
    p.build(1200, res=150, moss=0.2)


def stores():
    """Barrels, a crate and a sack."""
    p = Prop("stores", 312)
    for x, z, h, r in ((0, 0, 0.95, 0.36), (0.75, 0.25, 0.80, 0.31)):
        p.tube(WOOD, [(x, 0, z), (x, h * 0.5, z), (x, h, z)], [r * 0.86, r, r * 0.86], 0.03)
        for t in (0.18, 0.80):
            p.tube(IRON, [(x, h * t, z), (x, h * t + 0.05, z)], [r * 0.96, r * 0.96], 0.008)
        p.tube(WOOD_L, [(x, h - 0.02, z), (x, h + 0.01, z)], [r * 0.74, r * 0.74], 0.01)
    p.box(WOOD_L, (0.34, 0.30, 0.34), T(-0.80, 0.30, 0.1) @ RY(0.25), 0.02)
    for s in (-1, 1):
        p.box(WOOD_D, (0.37, 0.05, 0.37), T(-0.80, 0.30 + s * 0.25, 0.1) @ RY(0.25), 0.02)
    p.ell((0.80, 0.70, 0.50), 0.30, T(-0.25, 0.26, -0.55) @ S(1, 1.05, 0.85), 0.06)
    p.ell((0.80, 0.70, 0.50), 0.12, T(-0.25, 0.60, -0.55), 0.10)
    p.build(1800, res=150)


def bench():
    p = Prop("bench", 313)
    p.box(WOOD_L, (0.85, 0.055, 0.22), T(0, 0.46, 0), 0.02)
    p.box(WOOD_L, (0.85, 0.12, 0.04), T(0, 0.86, 0.22) @ RX(-0.12), 0.02)
    for sx in (-1, 1):
        p.tube(BARK, bez((sx * 0.70, -0.1, -0.12), (sx * 0.74, 0.4, 0.05), (sx * 0.70, 1.0, 0.24), 4), [0.09, 0.08, 0.075, 0.065, 0.045], 0.03)
        p.tube(BARK, [(sx * 0.70, -0.1, 0.20), (sx * 0.70, 0.45, 0.10)], [0.075, 0.07], 0.03)
    p.build(900, res=130)


def garden():
    """Two rows in the vegetable patch: cabbages and pumpkins."""
    p = Prop("garden", 314)
    R = p.rng
    for z in (-0.7, 0.7):
        p.box(SOIL, (2.2, 0.16, 0.42), T(0, 0.02, z), 0.10)
        for i in range(5):
            x = -1.7 + i * 0.85 + R.uniform(-0.08, 0.08)
            if z < 0:
                for k in range(7):
                    a = k * tau / 7
                    p.ell(((0.48, 0.70, 0.36), (0.36, 0.60, 0.30))[k % 2], 0.19, T(x + math.cos(a) * 0.14, 0.28, z + math.sin(a) * 0.14) @ RY(-a) @ RZ(0.9) @ S(1, 0.25, 0.9), 0.02)
                p.ell((0.66, 0.82, 0.46), 0.15, T(x, 0.30, z), 0.03)
            else:
                for k in range(7):
                    a = k * tau / 7
                    p.ell(ORANGE, 0.16, T(x + math.cos(a) * 0.12, 0.30, z + math.sin(a) * 0.12) @ S(1, 1.05, 1), 0.02)
                p.tube(LEAF, [(x, 0.42, z), (x + 0.04, 0.58, z)], [0.045, 0.03], 0.02)
    p.build(2600, disp=0.01, freq=3.0, res=190)


def bunting():
    """A string of flags between two poles, 8 m apart."""
    p = Prop("bunting", 315)
    C = ((0.92, 0.32, 0.28), (0.98, 0.78, 0.28), (0.30, 0.62, 0.66), CREAM, (0.62, 0.44, 0.72))
    y = lambda x: 3.5 + 0.055 * x * x - 0.05
    for sx in (-1, 1):
        p.tube(WOOD, [(sx * 4, -0.3, 0), (sx * 4, 4.5, 0)], [0.10, 0.075], 0.02)
        p.ell(GOLD, 0.13, T(sx * 4, 4.6, 0), 0.02)
    p.tube(WOOD_L, [(-4 + i * 0.5, y(-4 + i * 0.5), 0) for i in range(17)], [0.024] * 17, 0.008)
    for i in range(15):
        x = -3.5 + i * 0.5
        for j in range(4):
            p.box(C[i % 5], (0.17 - 0.042 * j, 0.052, 0.020), T(x, y(x) - 0.07 - j * 0.095, 0.0), 0.006)
    p.build(2400, res=330)


def boat():
    p = Prop("boat", 316)
    for i in range(9):
        t = i / 8
        z = -1.5 + 3.0 * t
        w = 0.66 * math.sin(math.pi * (0.10 + 0.80 * t)) ** 0.7
        for sx in (-1, 1):
            p.tube((WOOD, WOOD_L)[i % 2], bez((0, -0.12, z), (sx * w, -0.05, z), (sx * w * 1.12, 0.42 + 0.22 * (2 * t - 1) ** 2, z), 4), [0.17, 0.16, 0.13, 0.11, 0.09], 0.05)
    for z in (-0.55, 0.55):
        p.box(WOOD_L, (0.62, 0.035, 0.15), T(0, 0.30, z), 0.02)
    p.tube(WOOD_D, [(0, -0.10, -1.45), (0, 0.45, -1.80), (0, 0.85, -1.85)], [0.12, 0.10, 0.06], 0.04)
    p.tube(WOOD_D, [(0.55, 0.45, 0.9), (1.25, 0.52, -0.9)], [0.035, 0.035], 0.01)
    p.box(WOOD_L, (0.10, 0.018, 0.26), T(1.35, 0.53, -1.12) @ RY(-0.37), 0.01)
    p.build(1800, res=150)


def jetty():
    p = Prop("jetty", 317)
    for i in range(11):
        p.box((WOOD, WOOD_L, BARK_L)[i % 3], (0.82, 0.055, 0.21), T(0.02 * (-1) ** i, 0.42, -2.3 + i * 0.46), 0.02)
    for sx in (-1, 1):
        for z in (-2.2, 0, 2.2):
            p.tube(WOOD_D, [(sx * 0.78, -2.2, z), (sx * 0.78, 0.85, z)], [0.12, 0.11], 0.03)
        p.tube(WOOD_D, [(sx * 0.72, 0.32, -2.4), (sx * 0.72, 0.32, 2.4)], [0.07, 0.07], 0.02)
    p.build(1600, res=170, moss=0.25)


def great_tree():
    """The Great Tree. 30 m of it, a door between its roots and a bough with three hollows for the Heartstones."""
    p = Prop("great_tree", 318)
    R = p.rng
    trunk = bez((0, -1.2, 0), (0.5, 9.0, 0.4), (-0.4, 18.5, 0), 9)
    p.tube(BARK, trunk, [5.0, 4.1, 3.55, 3.25, 3.0, 2.8, 2.6, 2.4, 2.1, 1.7], 0.8)
    for i in range(13):  # ropes of bark that twist up the trunk
        a = i * tau / 13
        pts = []
        for k in range(8):
            t = k / 7
            b = a + t * 1.1
            r = 4.55 - 2.6 * t ** 0.55
            c = bez((0, -1.2, 0), (0.5, 9.0, 0.4), (-0.4, 18.5, 0), 7)[k]
            pts.append((c[0] + math.sin(b) * r, -0.8 + 17.5 * t, c[2] - math.cos(b) * r))
        p.tube((BARK_D, BARK, BARK_L)[i % 3], pts, [0.95, 0.80, 0.68, 0.60, 0.54, 0.48, 0.42, 0.34], 0.35)
    for i in range(11):  # roots that run out into the square
        a = (i + 0.5) * tau / 11
        if i in (5, 10) or abs((a + math.pi) % tau - math.pi) < 0.40:
            a += 0.25
        L = R.uniform(7.5, 10.0)
        s, c = math.sin(a), -math.cos(a)
        w = R.uniform(-0.35, 0.35)
        p.tube((BARK, BARK_D)[i % 2], bez((s * 2.8, 3.6, c * 2.8), (s * 5.0 + c * w * 2, 0.9, c * 5.0 - s * w * 2), (math.sin(a + w) * L, -0.9, -math.cos(a + w) * L), 8), [1.35, 1.25, 1.10, 0.95, 0.80, 0.66, 0.52, 0.36, 0.18], 0.7)
    for sx in (-1, 1):  # a lintel of root over the door
        p.tube(BARK_L, bez((sx * 1.75, -0.4, -4.75), (sx * 1.9, 3.4, -4.7), (0, 3.9, -4.35), 7), [0.52, 0.48, 0.44, 0.40, 0.38, 0.36, 0.34, 0.32], 0.2)
    for i in range(7):
        x = (i - 3) * 0.36
        h = 2.95 - 0.10 * (i - 3) ** 2
        p.box(WOOD if i % 2 else WOOD_L, (0.172, h / 2, 0.12), T(x, h / 2, -4.72), 0.02)
    for y in (0.7, 2.0):
        p.box(IRON, (1.25, 0.07, 0.05), T(0, y, -4.87), 0.02)
    p.ell(GOLD, 0.13, T(0.72, 1.35, -4.92), 0.02)
    for i, x in enumerate((-1.55, 0.0, 1.55)):  # three hollows for the Heartstones, over the door
        y = 5.0 + (0.45 if i == 1 else 0.0)
        for k in range(10):
            b = k * tau / 10
            p.ell(GOLD if k % 2 else BARK_L, 0.17, T(x + math.cos(b) * 0.55, y + math.sin(b) * 0.55, -4.02 + abs(x) * 0.16), 0.05)
        p.ell(BARK_D, 0.52, T(x, y, -3.80 + abs(x) * 0.16) @ S(1, 1, 0.45), 0.08)
    puffs = [((-0.4, 25.5, 0), (8.6, 5.2, 8.6)), ((-8.2, 20.2, 1.8), (6.0, 3.6, 5.8)), ((7.8, 19.6, -2.2), (6.2, 3.7, 6.0)), ((1.6, 19.4, 8.0), (5.8, 3.5, 5.6)), ((-1.8, 20.6, -8.2), (6.0, 3.4, 5.6)), ((5.6, 23.0, 5.4), (4.6, 3.2, 4.4)), ((-6.2, 23.6, -5.2), (4.8, 3.3, 4.6))]
    for c, r in puffs:
        s = trunk[7 if c[1] < 22 else 8]
        e = (c[0] * 0.92, c[1] - r[1] * 0.3, c[2] * 0.92)
        p.tube(BARK, bez(s, ((s[0] + e[0]) / 2, s[1] + 0.6, (s[2] + e[2]) / 2), e, 6), [1.25, 1.05, 0.85, 0.68, 0.52, 0.38, 0.22], 0.4)
        canopy(p, c, r, int(7.2 * r[0] * r[0]), 1.55)
    p.build(15000, disp=0.13, freq=0.75, res=330, ridged=0.6, moss=0.55, stretch=(1, 3.2, 1))



def bell():
    """Pearl's ferry bell."""
    p = Prop("bell", 77)
    rim = [(0.02, 0.62), (0.16, 0.60), (0.22, 0.50), (0.25, 0.34), (0.30, 0.18), (0.40, 0.05)]
    for (r0, y0), (r1, y1) in zip(rim, rim[1:]):
        p.ell(GOLD, ((r0 + r1) / 2, abs(y1 - y0) * 0.75 + 0.02, (r0 + r1) / 2), T(0, (y0 + y1) / 2, 0), 0.05)
    for k in range(16):
        a, b = k * tau / 16, (k + 1) * tau / 16
        p.tube((0.70, 0.48, 0.16), [ringpos(a, 0.40, 0.04), ringpos(b, 0.40, 0.04)], [0.05, 0.05], 0.03)
    p.tube(IRON, [(-0.09, 0.62, 0), (-0.06, 0.78, 0), (0.06, 0.78, 0), (0.09, 0.62, 0)], [0.03] * 4, 0.02)
    p.ell(IRON, (0.09, 0.09, 0.09), T(0, -0.02, 0), 0.02)
    p.build(700, disp=0.004, freq=3, res=90)


ALL = [bell, cottage_a, cottage_b, cottage_c, smithy, mill, sails, stall, well, lantern, fence, signpost, stores, bench, garden, bunting, boat, jetty, great_tree]
if __name__ == "__main__":
    for fn in ALL:
        if len(sys.argv) < 2 or fn.__name__ in sys.argv[1:]:
            fn()

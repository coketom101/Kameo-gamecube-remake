"""Other outfits for Fenna, on the same body with the same face. All of them are our own designs.
trail: a traveller's green coat with a hood. dawn: a white and crimson festival tunic with one golden shoulder."""
import numpy as np

import villagers as V
from forge import Part, ball, grid, outwards, smooth, spline, tube, unit
from people import Folk, X, Y, Z, rgb

GOLD = dict(a=rgb(0.96, 0.78, 0.38), b=rgb(0.70, 0.46, 0.16))
LEAFY = ("bodice", "piping", "leaflet", "stalk", "brooch", "collar", "shoulder", "skirt")
SLEEVES = V.ARMS


def dress(f, name):
    for m in ("add", "shell", "piping", "drape", "hang", "lathe", "bent", "strap", "bow", "sleeve", "petal", "buckle", "BRASS", "IRONM", "locks"):
        if not hasattr(f, m) or m in ("add",):
            setattr(type(f), m, getattr(Folk, m))
    f.parts = [p for p in f.parts if p.name not in LEAFY]
    for p in f.parts:
        if p.name == "leggings":  # close to the skin where a coat or a skirt lies over them
            p.v = p.v - p.normals() * (0.011 * smooth(0.60, 0.72, p.v[:, 1]))[:, None]
    globals()[name](f)


def trail(f):
    J, belt = f.F.J, f.belt
    neck = J["neck"][1]
    f.dye = {"legging": [0.42, 0.34, 0.27], "boot": [0.38, 0.23, 0.14], "trim": [0.30, 0.42, 0.24], "bracer": [0.36, 0.22, 0.13], "belt": [0.40, 0.24, 0.13]}
    LINEN = dict(a=rgb(0.96, 0.91, 0.79), b=rgb(0.80, 0.72, 0.58), weave=0.0030)
    MOSS, DEEP = rgb(0.33, 0.50, 0.29), rgb(0.17, 0.30, 0.18)
    coat = dict(a=MOSS, b=DEEP, weave=0.0028, soft=1.2)
    shirt = f.shell("helper-tights", SLEEVES, 0.3, "fabric", LINEN, 0.007, 12, V.cutter(f, neck - 0.012, belt - 0.05, 0.3), name="shirt")
    for l in "lr":
        rim, d = f.sleeve("fabric", LINEN, l, 0.052, 0.050, 1.32, start=-0.35, folds=6, bell=0.004)

    def opening(p):
        a, y = np.abs(p.v[:, 0]), p.v[:, 1]
        s = V.cutter(f, neck - 0.030, belt - 0.06, 0.02)(p)
        gap = 0.010 + 0.30 * np.maximum(y - (belt + 0.10), 0) ** 1.15
        return np.maximum(s, np.where(p.v[:, 2] > 0.02, gap - a, -1))
    seam = lambda p, q: np.exp(-((np.abs(p[:, 0]) - 0.066 - 0.25 * np.maximum(p[:, 1] - belt - 0.1, 0)) / 0.0018) ** 2)
    vest = f.shell("helper-tights", SLEEVES, 0.3, "fabric", dict(coat, trim=(rgb(0.86, 0.68, 0.32), seam)), 0.017, 14, opening, name="vest")
    f.piping(vest, 0.0052, "hide", dict(a=rgb(0.50, 0.31, 0.18), b=rgb(0.30, 0.17, 0.10)), points=80)
    # laces across the front
    for i in range(5):
        y = belt + 0.045 + 0.034 * i
        w = 0.016 + 0.30 * max(y - belt - 0.10, 0) ** 1.15 + 0.010
        z = f.front(shirt, y) + 0.016
        for s in (1, -1):
            f.bent([rgb(-s * w, y - 0.012, z - 0.004), rgb(0, y, z + 0.004 + 0.001 * s), rgb(s * w, y + 0.012, z - 0.004)], 0.0026, "hide", dict(a=rgb(0.80, 0.62, 0.40), b=rgb(0.55, 0.38, 0.22)), 6, {"chest": 0.5, "spine": 0.5}, n=8, name="lace")
            f.add(ball(rgb(s * w, y + 0.012, z - 0.003), 0.005, 5, 9, (1, 1, 0.6)), "steel", f.BRASS, bone={"chest": 0.5, "spine": 0.5}, dens=0.6, name="stud")
    ring = f.belt_ring - Y * 0.010
    lead = dict(a=rgb(0.86, 0.68, 0.32), b=rgb(0.6, 0.42, 0.18))
    f.drape(ring, lambda a: 0.455 + 0.10 * smooth(120, 20, np.abs(((a + 360) % 360) - 180) * -1 + 180), 0.100, "fabric", dict(coat, trim=(lead["a"], lambda p, q: smooth(0.945, 0.955, q[:, 0]) * smooth(0.985, 0.975, q[:, 0])), folds=lambda p, q: np.sin(q[:, 1] * 2 * np.pi * 9) * q[:, 0] * 0.5), pleats=9, amp=0.009, a0=24, a1=336, cols=84, name="coat tails", leg=0.80)
    f.drape(ring, 0.640, 0.050, "fabric", LINEN, pleats=17, amp=0.006, rows=10, name="shirt tail", leg=0.86, off=-0.010)
    # the hood, thrown back, and its cowl
    t = np.linspace(np.pi, 3 * np.pi, 41)
    c0 = rgb(0, neck - 0.030, -0.008)
    for r, dy, w, th, tilt in ((0.098, 0.004, 0.030, 0.018, 0.020), (0.082, 0.030, 0.026, 0.015, 0.012)):
        c = np.stack([np.sin(t) * r * 1.12, c0[1] + dy - tilt * np.cos(t) + 0.004 * np.sin(3 * t), c0[2] + np.cos(t) * r], 1)
        p = tube(c, w, th, unit(c - [0, c0[1] - 0.05, c0[2]]), 14, shape=lambda a: 1 + 0.07 * np.sin(a * 5))
        f.add(p, "fabric", dict(coat, folds=lambda p, q: np.sin(q[:, 0] * 40 + 3 * np.sin(q[:, 1] * 6))), bone={"chest": 0.8, "neck": 0.2}, name="cowl")
    b = np.linspace(-1, 1, 21)
    rows = []
    for v in np.linspace(0, 1, 12):
        wide = 0.105 * np.sin(np.pi * (0.30 + 0.66 * v)) ** 0.8
        y = c0[1] + 0.030 - 0.175 * v
        z = c0[2] - 0.085 - 0.060 * np.sin(np.pi * min(1, v * 1.05 + 0.10)) + 0.012 * v
        rows.append(np.stack([b * wide, y + 0.020 * (1 - v) * b * b, z + 0.055 * np.abs(b) ** 2.6], 1))
    p = grid(np.stack(rows))
    if p.normals()[:, 2].mean() > 0:
        p.f = p.f[:, ::-1].copy()
    f.add(p.hem(0.008), "fabric", dict(coat, folds=lambda p, q: np.sin(q[:, 0] * 14 + 4 * (q[:, 1] - 0.5) ** 2 * 8)), bone={"chest": 1.0}, name="hood")
    # a clasp shaped like a leaf
    z = c0[2] + 0.098 + 0.024
    f.add(f.petal(rgb(0.0, neck - 0.012, z + 0.002), rgb(0, -1, 0.10), Z, 0.050, 0.017, curl=0.0, cup=0.35, n=9, m=6, point=True), "steel", f.BRASS, bone={"chest": 0.8, "neck": 0.2}, dens=1.2, name="clasp")
    # a strap with pouches
    s = f.strap([rgb(-0.115, neck - 0.075, 0.035), rgb(-0.050, 1.04, 0.10), rgb(0.045, 0.94, 0.11), rgb(0.112, belt + 0.02, 0.060), rgb(0.10, belt + 0.015, -0.03)], 0.0125, "hide", dict(a=rgb(0.50, 0.31, 0.18), b=rgb(0.30, 0.17, 0.10)), vest, lift=0.010)


def dawn(f):
    J, belt = f.F.J, f.belt
    neck = J["neck"][1]
    f.dye = {"legging": [0.32, 0.17, 0.22], "boot": [0.78, 0.70, 0.60], "trim": [0.72, 0.17, 0.17], "bracer": [0.70, 0.17, 0.16], "belt": [0.55, 0.13, 0.14]}
    IVORY, SAND = rgb(0.97, 0.94, 0.87), rgb(0.82, 0.76, 0.67)
    RED, WINE = rgb(0.84, 0.20, 0.19), rgb(0.50, 0.08, 0.12)
    ray = lambda p, q: np.exp(-((np.abs(p[:, 0]) - 0.030 - 0.10 * np.maximum(p[:, 1] - belt, 0)) / 0.0040) ** 2) + np.exp(-((np.abs(p[:, 0]) - 0.040 - 0.10 * np.maximum(p[:, 1] - belt, 0)) / 0.0014) ** 2)

    def shape(p):
        s = V.cutter(f, neck - 0.022, belt - 0.06, 0.10)(p)
        a = np.abs(p.v[:, 0])
        slit = np.where(p.v[:, 2] > 0.02, 0.055 - a * 1.3 - np.maximum(neck - 0.022 - p.v[:, 1], 0), -1)  # a short slit at the throat
        return np.maximum(s, slit)
    top = f.shell("helper-tights", SLEEVES, 0.3, "fabric", dict(a=IVORY, b=SAND, weave=0.0024, trim=(rgb(0.90, 0.68, 0.28), ray)), 0.011, 12, shape, name="tunic")
    f.piping(top, 0.0052, "steel", GOLD, keep=lambda c: c[:, 1].mean() > belt, points=70)
    for l in "lr":
        rim, d = f.sleeve("fabric", dict(a=RED, b=WINE), l, 0.060, 0.050, 0.72, start=-0.30, folds=7, bell=0.0)
        f.add(tube(f.smooth_loop(rim, 1), 0.0062, 0.0062, d, 7), "steel", GOLD, bone={"arm_" + l: 1.0}, dens=0.7, name="cuff")
    ring = f.belt_ring - Y * 0.010
    band = lambda lo, hi: (lambda p, q: smooth(lo, lo + 0.012, q[:, 0]) * smooth(hi, hi - 0.012, q[:, 0]))
    f.drape(ring, lambda a: 0.535 - 0.055 * np.cos(np.radians(a)) * -1 - 0.030, 0.105, "fabric", dict(a=RED, b=WINE, trim=(rgb(0.95, 0.74, 0.32), band(0.90, 0.955)), folds=lambda p, q: np.sin(q[:, 1] * 2 * np.pi * 12) * q[:, 0] * 0.6), pleats=12, amp=0.012, cols=96, name="skirt", leg=0.84)
    f.drape(ring, lambda a: 0.600 + 0.055 * np.abs(((a / 24.0) % 2) - 1), 0.098, "fabric", dict(a=IVORY, b=SAND, trim=(rgb(0.95, 0.74, 0.32), band(0.93, 0.985)), folds=lambda p, q: np.sin(q[:, 1] * 2 * np.pi * 12) * q[:, 0] * 0.5), pleats=12, amp=0.010, off=0.010, cols=120, name="overskirt", leg=0.84)
    # a sash tied at the left, with two long ends
    out = unit((ring - [0, 0, ring[:, 2].mean()]) * [1, 0, 1])
    k = np.argmin(np.abs(ring[:, 0] - 0.105) + np.abs(ring[:, 2] - 0.05) + (ring[:, 2] < 0))
    r, o = ring[k], out[k]
    for ln, dz, w in ((0.36, 0.030, 0.026), (0.29, -0.020, 0.023)):
        c = spline([r + o * 0.016, r + o * 0.075 + rgb(0, -ln * 0.35, dz * 0.5), r + o * 0.112 + rgb(0, -ln * 0.70, dz), r + o * 0.128 + rgb(0, -ln, dz * 1.2)], 14)
        s = np.linspace(0, 1, 14)
        p = tube(c, w * (0.55 + 0.45 * s), 0.0035, np.repeat(o[None], 14, 0), 8)
        f.add(p, "fabric", dict(a=rgb(0.96, 0.74, 0.32), b=rgb(0.80, 0.52, 0.18), trim=(RED, lambda p, q: smooth(0.90, 0.91, q[:, 0]))), bone={"hips": 0.45, "leg_l": 0.55}, name="sash end")
    f.add(ball(r + o * 0.022, 0.018, 7, 12, (1, 0.9, 1)), "fabric", dict(a=rgb(0.96, 0.74, 0.32), b=rgb(0.80, 0.52, 0.18)), bone="hips", name="knot")
    # the golden shoulder: three plates over her left arm, with a small sun
    A, E = J["arm_l"], J["fore_l"]
    d = unit(E - A)
    up = unit(np.cross(np.cross(d, Y), d))
    fr = np.cross(up, d)
    for i in range(3):
        a = np.linspace(-1.55, 1.55, 17)
        u = np.linspace(0, 1, 7)
        rad = 0.074 - 0.005 * i
        base = -0.022 + 0.033 * i
        P = np.stack([A + d * (base + 0.050 * x) + (np.cos(a)[:, None] * up + np.sin(a)[:, None] * fr) * (rad * (0.80 + 0.26 * np.sin(np.pi * (0.18 + 0.62 * x)))) for x in u])
        p = outwards(grid(P), np.repeat((A + d * (base + 0.050 * u[:, None]))[:, None], 17, 1).reshape(-1, 3))
        f.add(p.hem(0.005), "steel", GOLD, bone={"clav_l": 0.55 - 0.18 * i, "arm_l": 0.45 + 0.18 * i}, dens=1.2, name="pauldron")
    c = A + d * 0.005 + up * 0.080
    f.add(ball(c, 0.014, 7, 14, (1, 0.7, 1)), "plain", dict(a=rgb(0.95, 0.24, 0.18), b=rgb(0.7, 0.08, 0.08), rough=0.12), bone={"clav_l": 0.55, "arm_l": 0.45}, dens=1.0, name="stone")
    f.add(ball(rgb(0, neck - 0.082, f.front(top, neck - 0.085) + 0.004), 0.013, 7, 14, (1, 1, 0.6)), "plain", dict(a=rgb(0.95, 0.24, 0.18), b=rgb(0.7, 0.08, 0.08), rough=0.12), bone="chest", dens=1.0, name="stone")

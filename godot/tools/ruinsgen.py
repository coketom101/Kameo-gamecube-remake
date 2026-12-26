"""Moonfall Ruins (original design): a fallen city on a hill at night. An avenue climbs from the waygate to a court, a barred
gate leads to the inner city, and three lightning rods open the way to the moon dial. Writes assets/world/ruins.json,
ruins_height.bin, ruins_paint.bin and ruins_far.bin."""
import json, math, os, random, sys
import numpy as np
from landkit import blur, mix, seg, ss, vn
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "world")
N, STEP, HALF = 289, 0.5, 72.0
# where one can walk: a line and how far the hills stand back from it
OPEN = [([(0, 54), (0, 40)], 9.5), ([(0, 30), (0, 28)], 14.0), ([(-10, 30), (-28, 30)], 5.0), ([(-35, 30), (-36, 30)], 9.5), ([(12, 27), (28, 25)], 5.0), ([(35, 24), (36, 24)], 9.0),
        ([(0, 18), (0, 4)], 5.2), ([(-2, -5), (2, -5)], 13.0), ([(-12, -6), (-28, -8)], 4.6), ([(-36, -9), (-37, -9)], 9.0), ([(12, -7), (28, -10)], 4.6), ([(36, -11), (37, -11)], 9.5), ([(0, -16), (0, -30)], 4.6), ([(0, -44), (0, -45)], 16.5)]
ROADS = [([(0, 60), (0, 40), (0, 18), (0, -6), (0, -30), (0, -40)], 3.6), ([(0, 30), (-30, 30)], 1.9), ([(0, 27), (30, 25)], 1.9), ([(0, -6), (-34, -9)], 2.0), ([(0, -6), (34, -11)], 2.0)]
COURTS = [((0, 29), 8.5), ((0, -5), 7.5), ((0, -44.5), 12.0), ((-36, -9), 4.5), ((36, -11), 4.5)]
MERE = (36.0, 24.0, 6.2)  # a small sunken bath that has filled with rain


def height(x, z):
    d = np.min([seg(x, z, p) - r for p, r in OPEN], 0) + 1.5 * vn(x, z, .09, 201) + .6 * vn(x, z, .27, 202)
    pin = ss(4.5, 1.5, np.hypot(x, (z - 9) * .6)) + ss(4.5, 1.5, np.hypot(x, (z + 23) * .6)); d = np.maximum(d, np.abs(x) - 5.2) * np.clip(pin, 0, 1) + d * (1 - np.clip(pin, 0, 1))
    rise = 1.0 + 1.1 * ss(36, 30, z) * ss(-60, 0, z + 60) + 1.3 * ss(6, -2, z) + 1.6 * ss(-26, -33, z)  # the city climbs in broad steps
    f = rise + .30 * vn(x, z, .08, 203) * ss(3, 9, seg(x, z, ROADS[0][0])) + .07 * vn(x, z, .5, 204)
    hill = 6.0 * ss(-.4, 3.2, d) + 5.5 * ss(3.5, 9.0, d + vn(x, z, .15, 205)) + (3 + 2.4 * vn(x, z, .05, 206)) * ss(8, 20, d)
    h = f + hill
    m = np.hypot(x - MERE[0], z - MERE[1]) + .4 * vn(x, z, .4, 207); return mix(h, -2.6 + .2 * vn(x, z, .5, 208), ss(MERE[2] + .6, MERE[2] - 1.4, m))


ax = np.arange(N) * STEP - HALF
X, Z = np.meshgrid(ax, ax)
H = height(X, Z).astype(np.float32); D0 = np.min([seg(X, Z, p) - r for p, r in OPEN], 0)
gz, gx = np.gradient(H, STEP); slope = np.hypot(gx, gz)
rd = np.min([seg(X, Z, p) - w for p, w in ROADS] + [np.hypot(X - a, Z - b) - r for (a, b), r in COURTS], 0) + .9 * vn(X, Z, .4, 210) + .5 * vn(X, Z, 1.2, 211)
path = ss(.5, -.5, rd) * ss(1.4, .8, slope); path *= 1 - .8 * ss(.35, .6, vn(X, Z, .22, 212))  # grass has taken some of the paving back
rock = ss(1.0, 1.7, slope + .25 * vn(X, Z, .4, 213)); sand = ss(.7, .1, H) * (H < .8)
occ = np.clip(1 - .070 * np.maximum(blur(H, 5) - H, 0) - .028 * np.maximum(blur(H, 14) - H, 0), .45, 1)
np.stack([path, rock, sand, occ], -1).astype(np.float32).tofile(OUT + "/ruins_paint.bin"); H.tofile(OUT + "/ruins_height.bin")
sm = lambda x, z, A=H: float(A[int(np.clip(round((z + HALF) / STEP), 0, N - 1)), int(np.clip(round((x + HALF) / STEP), 0, N - 1))])

R = random.Random(31); build, rocks, trees, bushes = [], [], [], []
P = lambda x, z, l=0.: [x, round(sm(x, z) + l, 3), z]


def put(kind, x, z, yaw=0.0, s=1.0, sink=.25): build.append((kind, x, z, round(sm(x, z) - sink, 3), yaw, s))


W = math.pi / 2
for i, z in enumerate(range(50, 18, -6)):  # the avenue
    for sx in (-1, 1):
        put("col_broken" if (i * 2 + (sx > 0)) % 5 in (1, 3) else "col_tall", sx * 6.0, z, R.uniform(0, 6), R.uniform(.92, 1.05))
put("moon_arch", 0, 41.5, 0, 1.0); put("moon_arch", 0, -30.5, 0, .92)
for x, z, y, k in [(-13.2, 34, W + .15, "wall_a"), (-13.6, 24.3, W - .1, "wall_b"), (13.0, 35, W - .1, "wall_b"), (12.6, 19.5, W + .5, "wall_a"), (-9.0, 17.2, .35, "wall_b"), (9.4, 16.6, -.35, "wall_a"),
                   (-13.5, 2.5, W - .3, "wall_b"), (13.2, 3.0, W + .3, "wall_a"), (-10.5, -15.5, .55, "wall_a"), (10.8, -15.8, -.55, "wall_b"), (-24, 34.2, .06, "wall_a"), (-24, 25.6, .1, "wall_b"), (22, 30.4, -.1, "wall_b"),
                   (-22, -12.6, -.1, "wall_b"), (22, -14.6, .1, "wall_a"), (20, -4.4, .15, "wall_a"), (-44.5, 31, W, "wall_b"), (-36, 39.2, .1, "wall_a"), (44.6, 24, W, "wall_a"), (36, 32.6, 0, "wall_b"), (-45.2, -9, W, "wall_a"), (45.6, -12, W, "wall_b"),
                   (-14.6, -52, .9, "wall_a"), (14.6, -52, -.9, "wall_b"), (0, -60.2, 0, "wall_b"), (-7.2, -58.6, .35, "wall_a"), (7.2, -58.6, -.35, "wall_a"), (-16.2, -44, W, "wall_b"), (16.2, -44, W, "wall_a")]:
    put(k, x, z, y, 1.0, .35)
put("tower", -10.5, 52, 1.0, 1.0, .3); put("tower", 14.5, -18.5, 4.0, 1.15, .4); put("tower", -44, 21.5, 2.4, .95, .3); put("tower", 43.5, -19, 5.2, 1.1, .3); put("tower", -20.5, -36, .5, 1.25, 2.0); put("tower", 22, -37, 3.1, 1.1, 2.0)
put("gate_house", 0, 9.0, 0, 1.0, .2); put("gate_house", 0, -22.5, 0, 1.0, .2)
put("owl_statue", -4.9, 20.4, math.pi + .35, .8); put("owl_statue", 4.9, 20.4, math.pi - .35, .8); put("owl_statue", 0, -56.4, math.pi, 1.35, .4)
put("moon_dial", 0, -44.5, 0, 1.5, -.02)
for x, z in [(-8, 35), (8.6, 24.5), (-9.5, 0), (12.2, 0.5), (-30, 34), (-40, 24), (30, 19), (-32, -14.5), (31, -5.5), (-10.4, -37), (10.6, -51.4), (-11, -52), (11, -37)]:
    put(R.choice(["col_broken", "col_broken", "col_tall"]), x, z, R.uniform(0, 6), R.uniform(.85, 1.05))
solid = lambda x, z, g: any(math.hypot(x - q[1], z - q[2]) < g + (2.6 if q[0][:4] in ("wall", "towe", "gate") else 1.2) for q in build)
spots = [(0, 55), (-36, 30), (36, 24), (-36, -9), (36, -11), (0, 9), (0, -22)]
free = lambda x, z, g: min(math.hypot(x - a, z - b) for a, b in spots) > 6 and sm(x, z, rd) > g
near = lambda x, z, l, g: any(math.hypot(x - q[1], z - q[2]) < g for q in l)
for _ in range(20000):
    if len(rocks) >= 80: break
    x, z = R.uniform(-60, 60), R.uniform(-62, 62); d = sm(x, z, D0)
    if not -3 < d < 9 or not free(x, z, 1.2) or solid(x, z, .8) or near(x, z, rocks, 2.6) or sm(x, z) < .6: continue
    rocks.append((R.choice(["rock_a", "rock_b", "rock_c"]), x, z, sm(x, z) - .3, R.uniform(0, 6.28), R.uniform(.5, 1.25)))
for _ in range(20000):
    if len(trees) >= 70: break
    x, z = R.uniform(-66, 66), R.uniform(-66, 66); d = sm(x, z, D0)
    if not 2.2 < d < 26 or sm(x, z, slope) > 1.6 or solid(x, z, 1) or near(x, z, trees, 4.4): continue
    trees.append((R.choice(["ghost_tree", "tree_a", "tree_b", "tree_c"]), x, z, sm(x, z) - .35, R.uniform(0, 6.28), R.uniform(.85, 1.35)))
for _ in range(20000):
    if len(bushes) >= 90: break
    x, z = R.uniform(-50, 50), R.uniform(-60, 60); d = sm(x, z, D0)
    if not -4.5 < d < 3 or not free(x, z, .9) or solid(x, z, .4) or near(x, z, bushes, 2.6) or sm(x, z) < .6: continue
    bushes.append((R.choice(["bush", "bush", "mushroom", "glowcap"]), x, z, sm(x, z) - .1, R.uniform(0, 6.28), R.uniform(.7, 1.2)))
motes = [P(x, z, .9) for x, z in [(0, 46), (-7.5, 28), (7.5, 31), (0, 36), (-20, 30), (-41, 34), (-33, 27.5), (20, 27), (30, 28.5), (42, 18), (0, 13.5), (-9, -8), (9, -2), (-20, -7), (-41, -4), (-31, -13), (20, -8.5), (41, -6), (33, -12.5), (0, -27), (-11, -44), (11, -46)]] + [P(-10.5, 52, 9.0), [36, -1.7, 24]]
json.dump(dict(size=N, step=STEP, half=HALF, water=0.0, pool=[36, 24, 16, 16], spawn=P(0, 55), gate=P(0, 60.2), vine=[-999, 0, -999, 0], motes=motes, rocks=rocks, trees=trees, bushes=bushes, build=build), open(OUT + "/ruins.json", "w"))

# dark hills that ring the city
fa = np.concatenate([np.linspace(-560, -72, 60), np.linspace(-60, 60, 11), np.linspace(72, 560, 60)]); FX, FZ = np.meshgrid(fa, fa); fr = np.hypot(FX, FZ); edge = np.maximum(abs(FX), abs(FZ))
FH = 14 + 5 * vn(FX, FZ, .022, 220) + 26 * ss(110, 330, fr) * (.55 + .45 * vn(FX, FZ, .012, 221)); FH = np.where(edge < 71, -14, FH); FH = np.where(np.abs(edge - 72) < 1, 14, FH)
np.concatenate([[len(fa)], fa, FH.ravel()]).astype(np.float32).tofile(OUT + "/ruins_far.bin")
print(len(build), "pieces", len(rocks), "rocks", len(trees), "trees; height", float(H.min()), float(H.max()))
if "map" in sys.argv:
    from PIL import Image
    im = np.clip((H + 3) / 22, 0, 1)[..., None] * np.array([120, 160, 210]) + path[..., None] * 70 + rock[..., None] * np.array([40, 0, 0])
    for q in build: a, b = int((q[2] + 72) * 2), int((q[1] + 72) * 2); im[a - 3:a + 4, b - 3:b + 4] = (255, 220, 120)
    for q in motes: a, b = int((q[2] + 72) * 2), int((q[0] + 72) * 2); im[a - 1:a + 2, b - 1:b + 2] = 255
    Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).resize((867, 867)).save("/tmp/map.png")

"""Rootholm (original design): the village round the Great Tree. Three waygates meet here: south to the glade, west to the
canyon, east to the ruins. Writes assets/world/village.json, village_height.bin, village_paint.bin and village_far.bin."""
import json, math, os, random, sys
import numpy as np
from landkit import blur, mix, seg, ss, vn
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "world")
N, STEP, HALF = 289, 0.5, 72.0
TREE = (0.0, -6.0)
MILL = (18.0, -39.0)
POND = (30.0, 20.0, 8.6)
# where one can walk: a line and how far the hills stand back from it
OPEN = [([(-4, -5), (6, -4)], 24.0), ([(0, 56), (0, 20)], 8.0), ([(-52, -2), (-20, 0)], 7.5), ([(52, -6), (20, -4)], 7.5), ([(-24, 19), (-20, 21)], 11.0), ([(27, 20), (30, 20)], 14.0),
        ([(15, 33), (16, 34)], 8.5), ([(-19, -22), (-17, -22)], 9.0), ([(24, -17), (25, -16)], 9.5), ([(14, -26), MILL], 6.5), ([(17, -39), (19, -39)], 9.0), ([(-33, -14), (-32, -14)], 8.0)]
ROADS = [([(0, 60), (0, 40), (.6, 24), (0, 12)], 2.5), ([(-56, -2), (-30, -1), (-13, 0)], 2.2), ([(56, -6), (30, -5), (13, -2)], 2.2), ([(-9, 9), (-16, 15), (-19, 16.4)], 1.4), ([(-9, -14), (-14, -18), (-17.5, -18.6)], 1.3), ([(12, -9), (18, -12), (22, -13.2)], 1.5),
         ([(11, -13), (13, -24), (18, -34)], 1.3), ([(10, 10), (17, 16), (21.5, 20)], 1.5), ([(3, 27), (10, 29.5), (14, 29.6)], 1.2), ([(-22, -3), (-28, -7), (-31, -10.4)], 1.1)]


def height(x, z):
    d = np.min([seg(x, z, p) - r for p, r in OPEN], 0) + 1.6 * vn(x, z, .08, 301) + .7 * vn(x, z, .24, 302)
    f = 1.4 + .42 * vn(x, z, .07, 303) + .10 * vn(x, z, .35, 304) + 1.3 * ss(12.5, 5.5, np.hypot(x - TREE[0], z - TREE[1])) + 5.2 * ss(15.0, 5.0, np.hypot(x - MILL[0], z - MILL[1]))
    h = f + 3.0 * ss(-1.0, 4.0, d) + 5.0 * ss(3.0, 12.0, d + 1.5 * vn(x, z, .13, 305)) + (3 + 2.6 * vn(x, z, .05, 306)) * ss(9, 22, d)
    m = np.hypot(x - POND[0], (z - POND[1]) * 1.05) + .7 * vn(x, z, .25, 307)
    h = mix(h, .55, ss(POND[2] + 3.2, POND[2] + .6, m) * .9); return mix(h, -3.3 + .3 * vn(x, z, .4, 308), ss(POND[2] + .8, POND[2] - 3.0, m))


ax = np.arange(N) * STEP - HALF
X, Z = np.meshgrid(ax, ax)
H = height(X, Z).astype(np.float32); D0 = np.min([seg(X, Z, p) - r for p, r in OPEN], 0)
gz, gx = np.gradient(H, STEP); slope = np.hypot(gx, gz)
ring = np.abs(np.hypot(X - TREE[0], (Z - TREE[1])) - 13.0) - 1.9  # the lane that runs round the tree
rd = np.min([seg(X, Z, p) - w for p, w in ROADS] + [ring, np.hypot(X, Z - 9) - 5.0, np.hypot(X - MILL[0], Z - MILL[1] - 3.6) - 2.6], 0) + .55 * vn(X, Z, .4, 310) + .35 * vn(X, Z, 1.2, 311)
path = ss(.6, -.5, rd) * ss(1.4, .8, slope) * (H > .5)
rock = ss(1.05, 1.75, slope + .25 * vn(X, Z, .4, 313)); sand = ss(.75, .15, H)
occ = np.clip(1 - .070 * np.maximum(blur(H, 5) - H, 0) - .024 * np.maximum(blur(H, 14) - H, 0), .5, 1)
np.stack([path, rock, sand, occ], -1).astype(np.float32).tofile(OUT + "/village_paint.bin"); H.tofile(OUT + "/village_height.bin")
sm = lambda x, z, A=H: float(A[int(np.clip(round((z + HALF) / STEP), 0, N - 1)), int(np.clip(round((x + HALF) / STEP), 0, N - 1))])

R = random.Random(41); build, rocks, trees, bushes = [], [], [], []
P = lambda x, z, l=0.: [x, round(sm(x, z) + l, 3), z]
to = lambda x, z, a, b: math.atan2(-(a - x), -(b - z))  # the turn that makes a prop at x, z look at a, b


def put(kind, x, z, yaw=0.0, s=1.0, sink=.1, y=None): build.append((kind, x, z, round((sm(x, z) if y is None else y) - sink, 3), round(yaw, 3), s))


put("great_tree", TREE[0], TREE[1], math.pi, 1.0, .5)
put("cottage_a", -21.5, 21.5, to(-21.5, 21.5, -8, 8)); put("cottage_b", -19, -23, to(-19, -23, -12, -14)); put("cottage_c", 16, 34.5, to(16, 34.5, 9, 28)); put("cottage_b", -33.5, -15, to(-33.5, -15, -28, -4), .92); put("cottage_a", -17.5, 38, to(-17.5, 38, 0, 34), .95); put("cottage_c", 34, 5.5, to(34, 5.5, 26, -3), .9)
put("smithy", 24.5, -18, to(24.5, -18, 14, -8)); put("mill", MILL[0], MILL[1], to(*MILL, 4, -8), 1.0, .3)
put("stall", 8.8, 11.4, to(8.8, 11.4, 0, 10)); put("stall", -9.6, 13.4, to(-9.6, 13.4, -2, 9)); put("well", -14.5, 5.0, .4); put("stores", 11.6, 13.6, 2.2); put("stores", 19.4, -20.6, .9); put("stores", -12.6, 15.6, 5.2, .9); put("stores", 22, -36.4, 1.2)
for x, z, a, b in [(5.6, 15, 0, 10), (-5.8, 17, 0, 10), (-13.8, -8, 0, -6), (13.6, -13, 0, -6), (22.6, 27.4, 30, 20), (13.8, -34.6, 0, -6)]: put("bench", x, z, to(x, z, a, b))
for i in range(8): a = i * math.tau / 8 + .39; x, z = TREE[0] + 16.2 * math.sin(a), TREE[1] + 16.2 * math.cos(a); put("lantern", x, z, a - math.pi / 2)
for x, z, y in [(-3.9, 27, 0), (4.1, 38, math.pi), (-3.9, 48, 0), (-26, 2.2, math.pi / 2), (-41, -4.9, -math.pi / 2), (26, -8.2, -math.pi / 2), (41, -2.8, math.pi / 2), (19.6, 17, 1.0), (13.4, 27, .5), (-15.4, 18.6, 2.4), (20.8, -35.4, 0)]: put("lantern", x, z, y)
put("bunting", .4, 21.5, 0, 1.0, .1, sm(.4, 21.5)); put("bunting", 0, 33.5, 0, 1.0, .1, sm(0, 33.5)); put("bunting", -21, -.6, math.pi / 2, 1.0, .1, sm(-21, -.6)); put("bunting", 21, -4.4, math.pi / 2, 1.0, .1, sm(21, -4.4))
put("signpost", 4.2, 19.2, math.pi); put("signpost", -3.6, 52, math.pi)
put("jetty", 22.9, 20, math.pi / 2, 1.0, 0, .55); put("boat", 25.6, 17.2, 2.0, 1.0, 0, .02)
put("garden", -28.6, 14.6, .3); put("garden", -28.2, 26.2, 1.7); put("garden", -14.4, -27.4, .6)
for x, z, y in [(-33, 11, 0.1), (-30, 10.6, 0.1), (-27, 10.6, -.1), (-35.2, 12.8, 1.5), (-35.4, 15.8, 1.6), (-35.2, 18.8, 1.5), (-9.6, 34.4, 1.5), (-9.6, 41, 1.6), (9.6, 24, -.4), (-24.5, -17, .9), (-26.8, -20, 1.0), (28.4, 11.6, .1), (31.4, 11.4, 0)]: put("fence", x, z, y)

big = {"great_tree": 9.0, "mill": 5.5, "smithy": 5.0, "jetty": 3.0, "boat": 2.5, "garden": 2.9, "bunting": 4.2, "stall": 2.6, "well": 2.6, "fence": 1.8}
solid = lambda x, z, g: any(math.hypot(x - q[1], z - q[2]) < g + (5.2 if q[0][:4] == "cott" else big.get(q[0], 1.3)) for q in build)
spots = [(0, 50), (-50, -2), (50, -6), (-31, 21), (18, -33), (0, 9)]
free = lambda x, z, g: min(math.hypot(x - a, z - b) for a, b in spots) > 5 and sm(x, z, rd) > g
near = lambda x, z, l, g: any(math.hypot(x - q[1], z - q[2]) < g for q in l)
for x, z, k in [(-33, 30, "tree_a"), (-7.6, 27.5, "tree_b"), (11.2, 20.5, "tree_a"), (-25.5, 8.6, "tree_b"), (28, -26, "tree_a"), (-11, -29, "tree_a"), (7, -29, "tree_b"), (38, 27, "tree_a"), (39, 13, "tree_b"), (31, 1.6, "tree_b"), (-37, 6, "tree_a"), (24, 33, "tree_b"), (9, 47, "tree_a"), (-9, 53, "tree_b")]: trees.append((k, x, z, sm(x, z) - .3, R.uniform(0, 6.28), R.uniform(.85, 1.1)))
for _ in range(20000):
    if len(trees) >= 125: break
    x, z = R.uniform(-67, 67), R.uniform(-67, 67); d = sm(x, z, D0)
    if not 1.5 < d < 28 or sm(x, z, slope) > 1.6 or solid(x, z, 2) or near(x, z, trees, 4.2): continue
    trees.append((R.choice(["tree_a", "tree_a", "tree_b", "tree_c"]), x, z, sm(x, z) - .35, R.uniform(0, 6.28), R.uniform(.9, 1.5)))
for _ in range(20000):
    if len(rocks) >= 46: break
    x, z = R.uniform(-62, 62), R.uniform(-62, 62); d = sm(x, z, D0)
    if not .8 < d < 10 or not free(x, z, 1.4) or solid(x, z, 1) or near(x, z, rocks, 3.4) or near(x, z, trees, 1.6): continue
    rocks.append((R.choice(["rock_a", "rock_b", "rock_c"]), x, z, sm(x, z) - .3, R.uniform(0, 6.28), R.uniform(.4, 1.1)))
for _ in range(20000):
    if len(bushes) >= 120: break
    x, z = R.uniform(-56, 56), R.uniform(-56, 60); d = sm(x, z, D0)
    if not -14 < d < 3 or not free(x, z, .7) or solid(x, z, .3) or near(x, z, bushes, 2.4) or near(x, z, rocks, 1.2) or sm(x, z) < .7: continue
    bushes.append((R.choice(["bush", "bush", "bush", "mushroom"]), x, z, sm(x, z) - .1, R.uniform(0, 6.28), R.uniform(.6, 1.15)))
motes = [P(x, z, .9) for x, z in [(0, 44), (-5.5, 30), (6.5, 27), (0, 17), (-9.5, 3), (10.5, 3.4), (-10.5, -13), (9.5, -16.5), (-30, -1), (-44, -3.5), (31, -5), (44, -7.5), (-31.5, 24.5), (-15.5, 27), (-24, -27.5), (-36.5, -9), (29.5, -21), (21.6, 33.5), (37.6, 21), (12.4, -29)]]
motes += [[23.8, 1.95, 20.0], [30.5, -1.9, 21.5], [MILL[0], round(sm(*MILL) + 11.6, 2), MILL[1]], [0, round(sm(0, -17) + 1.0, 2), -17.6]]
json.dump(dict(size=N, step=STEP, half=HALF, water=0.0, spawn=P(0, 50), vine=[-999, 0, -999, 0], motes=motes, rocks=rocks, trees=trees, bushes=bushes, build=build), open(OUT + "/village.json", "w"))

# green hills all round
fa = np.concatenate([np.linspace(-560, -72, 60), np.linspace(-60, 60, 11), np.linspace(72, 560, 60)]); FX, FZ = np.meshgrid(fa, fa); fr = np.hypot(FX, FZ); edge = np.maximum(abs(FX), abs(FZ))
FH = 10 + 4 * vn(FX, FZ, .022, 320) + 30 * ss(110, 340, fr) * (.5 + .5 * vn(FX, FZ, .011, 321)); FH = np.where(edge < 71, -14, FH); FH = np.where(np.abs(edge - 72) < 1, 10.5, FH)
np.concatenate([[len(fa)], fa, FH.ravel()]).astype(np.float32).tofile(OUT + "/village_far.bin")
print(len(build), "pieces", len(rocks), "rocks", len(trees), "trees", len(bushes), "bushes", len(motes), "motes; height", float(H.min()), float(H.max()))
if "map" in sys.argv:
    from PIL import Image
    im = np.clip((H + 3) / 20, 0, 1)[..., None] * np.array([120, 200, 120]) + path[..., None] * np.array([90, 60, 20]) + (H < 0)[..., None] * np.array([0, 0, 160])
    dot = lambda l, r, c: [im.__setitem__((slice(int((z + 72) * 2) - r, int((z + 72) * 2) + r + 1), slice(int((x + 72) * 2) - r, int((x + 72) * 2) + r + 1)), c) for x, z in l]
    dot([q[1:3] for q in trees], 2, (20, 90, 30)); dot([q[1:3] for q in build], 3, (255, 220, 120)); dot([(q[0], q[2]) for q in motes], 1, 255)
    Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).resize((867, 867)).save("/tmp/map.png")

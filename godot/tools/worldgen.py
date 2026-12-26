"""Whisperwood Glade: terrain, ground paint and placement. Same route as the C++ version (WORLD_DESIGN.md), reshaped into
rolling ground, natural cliffs and a wooded rim. Writes assets/world/glade.json, height.bin, paint.bin, far.bin."""
import json, math, os, random
import numpy as np
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "world")
N, STEP, HALF = 289, 0.5, 72.0
rng = np.random.default_rng(3)
G = {}


def vn(x, z, f, seed):
    if seed not in G:
        G[seed] = np.random.default_rng(seed).random((256, 256)) * 2 - 1
    g = G[seed]; x = x * f + 500; z = z * f + 500; i, j = np.floor(x).astype(int), np.floor(z).astype(int); a, b = x - i, z - j
    a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b); g_ = lambda u, v: g[u % 256, v % 256]
    return (g_(i, j) * (1 - a) + g_(i + 1, j) * a) * (1 - b) + (g_(i, j + 1) * (1 - a) + g_(i + 1, j + 1) * a) * b


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def mix(a, b, t): return a + (b - a) * t


def seg(x, z, pts):
    d = np.full(np.shape(x), 1e9)
    for (ax, az), (bx, bz) in zip(pts, pts[1:]):
        t = np.clip(((x - ax) * (bx - ax) + (z - az) * (bz - az)) / ((bx - ax) ** 2 + (bz - az) ** 2), 0, 1); d = np.minimum(d, np.hypot(x - ax - t * (bx - ax), z - az - t * (bz - az)))
    return d


MAIN = [(0, 58)] + [(2.6 * math.sin(z * .085), z) for z in range(54, -29, -4)]
PATHS = [MAIN, [(1, 0), (-10, -1.5), (-22, 0.5), (-31, 0), (-41, 0)], [(-0.5, -10), (8, -15), (17, -18.5)], [(2.4, 14), (12, 13), (21, 10)], [(33, -34), (22, -41), (4, -43), (-14, -40), (-29, -38.8), (-33.5, -40), (-34, -50)], [(0, 54), (-6, 56), (-10, 55)]]
LEDGES = [((20, -20), 3.3, 1.65), ((26, -24.2), 3.2, 3.3), ((32, -28.2), 3.3, 4.95)]


def height(x, z):
    r = np.maximum(np.abs(x), np.abs(z)) + (4.6 * vn(x, z, .05, 11) + 1.2 * vn(x, z, .16, 24)) * (1 - ss(38, 44, x) * ss(-20, -14, z) * ss(40, 34, z))
    pd = np.min([seg(x, z, p) for p in PATHS], 0)
    roll = 1.15 * vn(x, z, .045, 1) + .45 * vn(x, z, .13, 2) + .10 * vn(x, z, .5, 3)
    h = 1.0 + roll * ss(1.5, 9, pd) + .25 * vn(x, z, .05, 1) + .10 * ss(1.6, 3.2, pd)
    # gentle banks beside the main path make a valley
    h += 1.5 * ss(9, 20, np.abs(x - 2)) * ss(24, 34, z) * ss(26, 17, np.abs(x))
    h = np.maximum(h, .55 + .1 * roll)
    # pond
    d = np.hypot((x - 42) / 20.5, (z - 10) / 22.5) + .05 * vn(x, z, .16, 5); pond = ss(1.04, .62, d); h = mix(h, -3.6, pond)
    h = np.maximum(h, .9 - .6 * np.maximum(np.hypot(x - 54, z - 10) + .6 * vn(x, z, .3, 6) - 2.6, 0))
    # the plateau and its cliff
    line = -31 + (2.4 * vn(x, z * 0, .10, 7) + .9 * vn(x, z * 0, .3, 25)) * ss(4, 9, np.abs(x)) * ss(6, 11, np.abs(x - 31)); up = ss(line + .75, line - .75, z); plate = 6.6 + .9 * vn(x, z, .06, 8) * ss(2, 8, pd) + .2 * vn(x, z, .3, 9); h = mix(h, plate, up)
    for (lx, lz), lr, lh in LEDGES:
        q = (np.abs(x - lx) ** 3 + np.abs(z - lz) ** 3) ** (1 / 3) + .35 * vn(x, z, .5, 10); h = np.maximum(h, mix(-5, lh + .05 * vn(x, z, .8, 12), ss(lr + .45, lr - .35, q)))
    # west ridge with a gap for the ice wall
    wob = 2.3 * vn(x * 0, z, .09, 13) + .8 * vn(x, z, .3, 26); rd = np.abs(x + 30.7 + wob * ss(4, 8, np.abs(z))); ridge = ss(3.9, 1.6, rd) * ss(-33.5, -30, z); gap = ss(3.0, 4.6, np.abs(z)); top = 13 + 2.2 * vn(x, z, .12, 14); h = mix(h, np.maximum(h, top), ridge * gap)
    # the fold behind the ridge closes off the plateau
    h = mix(h, np.maximum(h, 14 + 2 * vn(x, z, .1, 15)), ss(-27.5, -31, x) * ss(-28.5, -31.5, z) * ss(-36.6, -34.4, z))
    # the hollow on the plateau, opened by the cracked wall
    cx, cz = -34, -50.5; cd = np.hypot(x - cx, z - cz) + .5 * vn(x, z, .3, 16); ring = ss(5.8, 7.6, cd) * ss(12.5, 9.8, cd); door = np.maximum(ss(2.7, 3.7, np.abs(x + 33.5)), ss(-46, -48, z)); h = mix(h, np.maximum(h, 14.5 + 1.5 * vn(x, z, .15, 17)), ring * door)
    # curtain cliff over the pond, with the drowned gap
    cw = ss(3.4, 1.5, np.abs(x - 45 + .7 * vn(x, z, .15, 18))) * ss(-20, -17, z) * ss(40, 37, z); gp = ss(3.1, 4.6, np.abs(z - 10)); h = mix(h, np.maximum(h, 11 + 1.5 * vn(x, z, .13, 19)), cw * gp)
    for zz in (-15.5, 34.5):
        w = ss(3.6, 1.6, np.abs(z - zz + .8 * vn(x, z, .15, 20))) * ss(41, 45, x); h = mix(h, np.maximum(h, 12 + 1.5 * vn(x, z, .13, 21)), w)
    # outer rim
    rim = ss(56.5, 61, r); h = mix(h, np.maximum(h, 13 + 4.5 * vn(x, z, .07, 22) + 1.4 * vn(x, z, .3, 23) + .5 * np.maximum(r - 60, 0)), rim)
    return h


ax = np.arange(N) * STEP - HALF
X, Z = np.meshgrid(ax, ax)  # row = z, column = x
H = height(X, Z).astype(np.float32)
gz, gx = np.gradient(H, STEP); slope = np.hypot(gx, gz)
pd = np.min([seg(X, Z, p) for p in PATHS], 0) + .7 * vn(X, Z, .35, 30) + .35 * vn(X, Z, 1.1, 31)
path = ss(2.5, 1.1, pd) * ss(1.3, .7, slope)
rock = ss(.95, 1.45, slope + .25 * vn(X, Z, .4, 32))
sand = ss(.75, .15, H + .25 * vn(X, Z, .3, 33)) * (1 - rock)


def blur(a, n):
    k = np.ones(2 * n + 1) / (2 * n + 1); p = np.pad(a, n, "edge"); p = np.apply_along_axis(np.convolve, 0, p, k, "valid"); return np.apply_along_axis(np.convolve, 1, p, k, "valid")


occ = np.clip(1 - .11 * np.maximum(blur(H, 5) - H, 0) - .05 * np.maximum(blur(H, 14) - H, 0), .35, 1)
sm = lambda x, z, A=H: float(A[int(np.clip(round((z + HALF) / STEP), 0, N - 1)), int(np.clip(round((x + HALF) / STEP), 0, N - 1))])
R = random.Random(5); trees, rocks, bushes, deco = [], [], [], []
KEEP = [((0, 50), 6), ((-12, 22), 6.5), ((-10, 56), 5), ((-34, -50), 5.5), ((-45, 0), 6), ((54, 10), 7), ((26, -48), 9), ((33, -31), 5), ((8, 10), 5)]


def free(x, z, rad, lst, gap):
    return all(math.hypot(x - a, z - b) > r + rad for (a, b), r in KEEP) and all(math.hypot(x - q[1], z - q[2]) > gap for q in lst)


t = 0
while len(trees) < 105 and t < 9000:
    t += 1; x, z = R.uniform(-57, 57), R.uniform(-57, 57); h = sm(x, z)
    if sm(x, z, slope) > .55 or h < .75 or sm(x, z, pd) < 3.1 or not free(x, z, 0, trees, 5.2): continue
    # keep the middle meadow open; crowd the edges
    if -24 < x < 17 and -9 < z < 42 and R.random() < .72: continue
    if any(max(abs(x - lx), abs(z - lz)) < lr + 2 for (lx, lz), lr, _ in LEDGES): continue
    k = "tree_c" if R.random() < .13 else ("tree_b" if R.random() < .42 else "tree_a"); trees.append((k, x, z, h - .12, R.uniform(0, 6.28), R.uniform(.85, 1.25)))
rim = []
t = 0
while len(rim) < 150 and t < 9000:  # forest on the rim, seen but not reached
    t += 1; x, z = R.uniform(-71, 71), R.uniform(-71, 71)
    if max(abs(x), abs(z)) < 61.5 or sm(x, z, slope) > 1.5 or not all(math.hypot(x - q[1], z - q[2]) > 4.2 for q in rim): continue
    rim.append((R.choice(["tree_a", "tree_b", "tree_b", "tree_c"]), x, z, sm(x, z) - .3, R.uniform(0, 6.28), R.uniform(.9, 1.4)))
for _ in range(9000):
    if len(rocks) >= 150: break
    x, z = R.uniform(-60, 60), R.uniform(-60, 60); s = sm(x, z, slope); near = float(np.max(slope[max(0, int((z + HALF) / STEP) - 5):int((z + HALF) / STEP) + 6, max(0, int((x + HALF) / STEP) - 5):int((x + HALF) / STEP) + 6]))
    if s > .8 or near < 1.6 or sm(x, z, pd) < 2.4 or not free(x, z, -1.5, rocks, 1.9): continue
    if any(max(abs(x - lx), abs(z - lz)) < lr + 1.6 for (lx, lz), lr, _ in LEDGES) or abs(x) < 4 and -31 < z < -26 or (abs(z) < 5 and -38 < x < -24) or (abs(z - 10) < 6 and 38 < x < 52) or (-38 < x < -24 and -43 < z < -33): continue
    rocks.append((R.choice(["rock_a", "rock_a", "rock_b"]), x, z, sm(x, z) - .25, R.uniform(0, 6.28), R.uniform(.6, 1.25)))
cl = []
for _ in range(30000):  # slabs that break up the big rock faces
    if len(cl) >= 95: break
    x, z = R.uniform(-62, 62), R.uniform(-62, 62); s = sm(x, z, slope)
    if s < 2.4 or not all(math.hypot(x - q[1], z - q[2]) > 4.4 for q in cl): continue
    if any(max(abs(x - lx), abs(z - lz)) < lr + 2.2 for (lx, lz), lr, _ in LEDGES) or abs(x) < 5 and -34 < z < -27 or (abs(z) < 6.5 and -38 < x < -24) or (abs(z - 10) < 7 and 38 < x < 52) or (-39 < x < -24 and -47 < z < -32.5): continue
    g = (sm(x, z, gx), sm(x, z, gz)); l = math.hypot(*g); dx, dz = -g[0] / l, -g[1] / l
    foot = sm(x + dx * 1.8, z + dz * 1.8); cl.append(("rock_c", x + dx * .5, z + dz * .5, foot - .7, math.atan2(dx, dz), R.uniform(.8, 1.35)))
for _ in range(6000):
    if len(bushes) >= 130: break
    x, z = R.uniform(-58, 58), R.uniform(-58, 58)
    if sm(x, z, slope) > .7 or sm(x, z) < .8 or sm(x, z, pd) < 2.6 or not free(x, z, -2, bushes, 2.6): continue
    if -20 < x < 15 and -9 < z < 40 and R.random() < .8: continue
    bushes.append(("bush", x, z, sm(x, z) - .1, R.uniform(0, 6.28), R.uniform(.7, 1.35)))
for _ in range(4000):
    if len(deco) >= 46: break
    k = R.choice(trees); a = R.uniform(0, 6.28); x, z = k[1] + math.cos(a) * 1.7, k[2] + math.sin(a) * 1.7
    if sm(x, z, slope) < .6 and sm(x, z, pd) > 1.6: deco.append(("mushroom", x, z, sm(x, z), R.uniform(0, 6.28), R.uniform(.45, 1.0)))
grass = np.clip((1 - path * 1.35) * (1 - rock * 1.5) * (1 - sand * 1.6), 0, 1) * (slope < 1.0)
np.stack([path, rock, sand, occ], -1).astype(np.float32).tofile(OUT + "/paint.bin"); H.tofile(OUT + "/height.bin")
# far hills: a coarse ring around the play area
fa = np.concatenate([np.linspace(-520, -72, 40), np.linspace(-60, 60, 11), np.linspace(72, 520, 40)]); FX, FZ = np.meshgrid(fa, fa); fr = np.hypot(FX, FZ)
FH = 9 + 13 * vn(FX, FZ, .012, 40) + 5 * vn(FX, FZ, .035, 41) + np.maximum(fr - 130, 0) * .16 * (1 + .9 * vn(FX, FZ, .008, 42)); FH = np.where(np.maximum(abs(FX), abs(FZ)) < 71, -12, FH); FH = np.where(np.abs(np.maximum(abs(FX), abs(FZ)) - 72) < 1, 9, FH)
np.concatenate([[len(fa)], fa, FH.ravel()]).astype(np.float32).tofile(OUT + "/far.bin")
P = lambda x, z, l=0.: [x, round(sm(x, z) + l, 3), z]
motes = [P(x, z, .9) for x, z in [(1, 40), (1, 32), (2, 24), (2, 14), (0, 4), (-1, -6), (-2, -16), (20, -20), (26, -24), (32, -28), (-10, -40), (10, -48), (-30, -50), (-50, -10), (-50, 12), (-42, 28), (30, 40), (-20, 45), (14, 30), (-22, 8)]] + [[0, 4.4, -29.2], [36, -2.2, 6], [41, -2.4, 14], [45, -2.6, 10], [54, 2.2, 14]]
json.dump(dict(size=N, step=STEP, half=HALF, water=0.0, spawn=P(0, 51), gate=P(-10, 57), cages=dict(stonehorn=P(-12, 22), emberclaw=P(-34, -51), tidefin=P(-46, 0)), heartstone=P(54, 10, 1.5), cracked=P(-33.5, -42.3), ice=P(-30.7, 0), arch=[45, 0.15, 10], vine=[0, 1.0, -30.2, 6.6], motes=motes,
               enemies=[P(9, 9), P(-7, -8), P(11, -8), P(-12, -46), P(14, -46), P(38, -45), P(-46, 26)], columns=[P(-39, 5), P(-39, -5), P(-51, 5), P(-51, -5), P(50, 5), P(50, 15)],
               trees=trees, rim=rim, rocks=rocks, cliffs=cl, bushes=bushes, deco=deco), open(OUT + "/glade.json", "w"))
print(len(trees), len(rim), len(rocks), len(cl), len(bushes), len(deco), "motes", len(motes), "h", H.min(), H.max())
if __import__("sys").argv[1:]:
    from PIL import Image
    im = np.clip((H + 4) / 22, 0, 1)[..., None] * np.array([90, 200, 70]) * (1 - path[..., None]) + path[..., None] * np.array([190, 140, 90]); im = im * (1 - rock[..., None]) + rock[..., None] * np.clip((H[..., None] + 8) / 26, 0, 1) * 200; im = np.where((H < 0)[..., None], [60, 120, 200], im)
    for k, c in ((trees, (10, 60, 10)), (rocks, (120, 0, 0)), (cl, (255, 0, 255))):
        for q in k: a, b = int((q[2] + 72) * 2), int((q[1] + 72) * 2); im[max(0, a - 1):a + 2, max(0, b - 1):b + 2] = c
    Image.fromarray(im.astype("uint8")).resize((867, 867), 0).save("/tmp/map.png")

"""Sunfall Canyon and the Glowdeep (original design): a sandstone canyon with stepped walls that leads through a stone gate
into a dark cave with a roof of its own. Writes assets/world/canyon.json, canyon_height.bin, canyon_paint.bin,
canyon_far.bin and canyon_roof.bin (the cave ceiling and the mesa on top of it)."""
import json, math, os, random, sys
import numpy as np
from landkit import blur, mix, seg, ss, vn
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "world")
N, STEP, HALF = 289, 0.5, 72.0
DOOR = -9.0  # the cave starts here, everything north of it has a roof

# floors: a line and how far the walls stand back from it
CANYON = [([(0, 50), (0, 52)], 10.5), ([(0, 50), (-3, 40), (3, 29)], 8.0), ([(4, 32), (22, 32)], 4.6), ([(31, 33), (31, 34)], 12.5), ([(-6, 42), (-26, 40)], 4.2), ([(-35, 38), (-35, 40)], 9.5),
          ([(2, 28), (1, 13)], 3.6), ([(0, 3), (0, 4)], 11.0), ([(-9, 3), (-22, 2)], 3.4), ([(-27, 2), (-28, 2)], 7.5), ([(9, 4), (22, 6)], 3.6), ([(28, 6), (29, 6)], 7.0), ([(0, 0), (0, -12)], 3.1)]
CAVE = [([(0, -7), (0, -15), (-6, -21)], 3.0), ([(-9, -33), (-4, -32)], 11.5), ([(-4, -30), (16, -26)], 5.0), ([(19, -25), (20, -25)], 10.0), ([(-17, -34), (-31, -30)], 3.0), ([(-41, -30), (-42, -31)], 8.0),
        ([(-5, -40), (2, -50), (14, -53), (24, -49)], 3.2), ([(38, -44), (39, -44)], 13.0)]
PATHS = [[(0, 57), (-1, 48), (-3, 40), (2, 31), (2, 24), (1, 13), (0, 4), (0, -9)], [(2, 32), (12, 32), (24, 32)], [(-3, 41), (-16, 41), (-29, 40)]]


def sd(x, z, parts, wob=1.0):
    n = wob * (1.5 * vn(x, z, .10, 101) + .6 * vn(x, z, .27, 102) + .22 * vn(x, z, .8, 103))
    return np.min([seg(x, z, p) - r for p, r in parts], 0) + n * ss(3.4, 5.5, np.min([seg(x, z, [(0, 24), (0, -20)])], 0) + 2.0)


def fields(x, z):
    c = np.where(z > DOOR - 5, sd(x, z, CANYON), 1e3)
    k = np.where(z < DOOR + 3, sd(x, z, CAVE, .8), 1e3)
    return c, k


def height(x, z):
    c, k = fields(x, z); floor = 1.0 + .38 * vn(x, z, .07, 104) + .10 * vn(x, z, .45, 105)
    inside = ss(DOOR + 1.5, DOOR - 1.5, z); d = np.minimum(c, k)
    # canyon: three stone steps, each worn back a little further
    e = d + .5 * vn(x, z, .35, 106); wall = 5.2 * ss(0, 1.0, e) + 4.6 * ss(2.3, 3.4, e + .5 * vn(x, z, .2, 107)) + (6.6 + 1.6 * vn(x, z, .06, 108)) * ss(4.9, 6.2, e + .9 * vn(x, z, .16, 109))
    talus = .9 * ss(-2.2, 0, d) * (vn(x, z, .3, 110) * .5 + .5)
    h = floor + wall + talus
    # cave: one steep wall
    kw = floor + 14.5 * ss(0, 2.4, k + .5 * vn(x, z, .4, 111)) + .7 * ss(-1.8, 0, k)
    h = mix(h, kw, inside)
    pool = ss(9.0, 5.6, np.hypot(x - 20, z + 25) + .8 * vn(x, z, .3, 112)); h = mix(h, -2.9 + .3 * vn(x, z, .3, 113), pool)
    h = np.where(pool > .3, np.maximum(h, .75 - .7 * np.maximum(np.hypot(x - 22, z + 26) - 1.7, 0)), h)
    # rim round the whole map
    return h


def roof(x, z):
    _, k = fields(x, np.minimum(z, DOOR + 2)); tall = ss(16, 8, np.hypot(x - 38, z + 44)) * 2.5 + ss(15, 6, np.hypot(x + 7, z + 32)) * 2.0
    c = 4.7 + (6.0 + tall) * ss(-.5, 9.5, -k) + .9 * vn(x, z, .25, 120) * ss(0, 3, -k) - 1.3 * np.maximum(vn(x, z, .33, 121), 0) * ss(1, 4, -k)
    return c, 17.5 + 2.2 * vn(x, z, .06, 122) + .5 * vn(x, z, .3, 123)


ax = np.arange(N) * STEP - HALF
X, Z = np.meshgrid(ax, ax)
H = height(X, Z).astype(np.float32); C0, K0 = fields(X, Z)
gz, gx = np.gradient(H, STEP); slope = np.hypot(gx, gz)
pd = np.min([seg(X, Z, p) for p in PATHS], 0) + .8 * vn(X, Z, .35, 130) + .4 * vn(X, Z, 1.1, 131)
path = ss(2.7, 1.0, pd) * ss(1.3, .7, slope)
rock = ss(.8, 1.4, slope + .25 * vn(X, Z, .4, 132)); rock = np.maximum(rock, ss(1.0, 2.2, C0) * (Z > DOOR))
cave = ss(DOOR + .5, DOOR - 1.5, Z)
occ = np.clip(1 - .075 * np.maximum(blur(H, 5) - H, 0) - .030 * np.maximum(blur(H, 14) - H, 0), .42, 1)
occ = mix(occ, np.clip(1 - .05 * np.maximum(blur(H, 4) - H, 0), .5, 1), cave)
np.stack([path, rock, cave, occ], -1).astype(np.float32).tofile(OUT + "/canyon_paint.bin"); H.tofile(OUT + "/canyon_height.bin")
sm = lambda x, z, A=H: float(A[int(np.clip(round((z + HALF) / STEP), 0, N - 1)), int(np.clip(round((x + HALF) / STEP), 0, N - 1))])

# ceiling, 1 m grid: x0, z0, nx, nz, then ceiling, mesa top and whether the cell is open
rx, rz = np.arange(-62, 63), np.arange(-63, int(DOOR) + 1); RX, RZ = np.meshgrid(rx.astype(float), rz.astype(float)); C, T = roof(RX, RZ); _, RK = fields(RX, np.minimum(RZ, DOOR + 2))
np.concatenate([[rx[0], rz[0], len(rx), len(rz)], C.ravel(), T.ravel(), RK.ravel()]).astype(np.float32).tofile(OUT + "/canyon_roof.bin")
ceil = lambda x, z: float(roof(np.array([float(x)]), np.array([float(z)]))[0][0])

R = random.Random(8); rocks, cliffs, deco, hang, glow = [], [], [], [], []
KEEP = [((0, 53), 5), ((31, 32), 9), ((-35, 39), 5), ((0, 3), 7), ((-27, 2), 4), ((38, -44), 11), ((-42, -31), 4.5), ((-7, -32), 7), ((1, 20), 5), ((0, -12), 5), ((-20, 35), 3)]
WAY = [[(0, -9), (0, -14), (-3, -24), (-6, -31), (-3, -41), (-1, -47), (2.5, -51), (10, -52.3), (18, -52.2), (24, -49), (30, -46)], [(-6, -31), (-24, -32), (-42, -31)], [(-4, -28), (10, -27)]]  # through the cave: nothing stands in it
free = lambda x, z: z > DOOR or min(float(seg(np.float64(x), np.float64(z), p)) for p in WAY) > 2.6
near = lambda x, z, l, g: any(math.hypot(x - q[1], z - q[2]) < g for q in l)
kept = lambda x, z, g=0: any(math.hypot(x - a, z - b) < r + g for (a, b), r in KEEP)
for _ in range(30000):
    if len(rocks) >= 120: break
    x, z = R.uniform(-58, 58), R.uniform(-58, 62); d = min(sm(x, z, C0), sm(x, z, K0))
    if not -2.2 < d < .2 or abs(z - DOOR) < 6 or sm(x, z, pd) < 2.0 or kept(x, z, -3) or near(x, z, rocks, 1.7) or sm(x, z) < .5 or not free(x, z): continue
    rocks.append((R.choice(["rock_a", "rock_a", "rock_b"]), x, z, sm(x, z) - .3, R.uniform(0, 6.28), R.uniform(.55, 1.35)))
for _ in range(40000):  # slabs that break up the walls
    if len(cliffs) >= 130: break
    x, z = R.uniform(-64, 64), R.uniform(-62, 66); d = min(sm(x, z, C0), sm(x, z, K0))
    if not .3 < d < 5.5 or sm(x, z, slope) < 2.0 or abs(z - DOOR) < 5 or (abs(x) < 7 and 10 < z < 26) or near(x, z, cliffs, 3.9): continue
    g = (sm(x, z, gx), sm(x, z, gz)); l = math.hypot(*g); dx, dz = -g[0] / l, -g[1] / l
    cliffs.append(("slab", x + dx * .8, z + dz * .8, sm(x + dx * 1.6, z + dz * 1.6) - .6, math.atan2(dx, dz), R.uniform(.7, 1.25)))
PILLARS = [(-8.6, 54.5, 1.0), (9.4, 47, 1.15), (-9.6, 36, .9), (8.6, 25.5, .8), (23.5, 40.5, 1.0), (39.5, 25, 1.1), (40, 39, .85), (-41, 45, 1.05), (-30, 32.5, .8), (-8.6, 8.4, .9), (8.8, 9.6, 1.0), (33, 3.0, .85)]
pillars = [("pillar" if i % 3 else "spire", x, z, sm(x, z) - .4, R.uniform(0, 6.28), s) for i, (x, z, s) in enumerate(PILLARS)]
for _ in range(20000):  # dry brush and aloes in the canyon, mushrooms and stalagmites in the cave
    if len(deco) >= 150: break
    x, z = R.uniform(-56, 56), R.uniform(-58, 61); d = min(sm(x, z, C0), sm(x, z, K0)); out = z > DOOR + 5
    if not (-5.0 if out else -3.6) < d < -.4 or (not out and z > DOOR - 3) or sm(x, z, pd) < 1.8 or sm(x, z) < .6 or kept(x, z, -3.5) or near(x, z, deco, 2.3) or near(x, z, pillars, 1.8) or not free(x, z): continue
    k = R.choice(["aloe", "aloe", "deadbush", "deadbush", "deadbush"]) if out else R.choice(["stalagmite", "stalagmite", "glowcap", "glowcap", "glowcap"])
    deco.append((k, x, z, sm(x, z) - .08, R.uniform(0, 6.28), R.uniform(.65, 1.3)))
for _ in range(20000):  # stalactites
    if len(hang) >= 90: break
    x, z = R.uniform(-52, 54), R.uniform(-60, DOOR - 5); d = sm(x, z, K0)
    room = (ceil(x, z) - max(sm(x, z), 0) - 4.8) / 3.0  # the tips stay above the camera
    if d > -1.2 or near(x, z, hang, 2.4) or room < .45: continue
    hang.append(("stalagmite", x, z, ceil(x, z) + .35, R.uniform(0, 6.28), min(room, R.uniform(.7, 1.9))))
for x, z, c, s in [(-3, -17.5, 0, .8), (-18.5, -38, 1, 1.5), (-8, -43, 0, 1.25), (5.5, -36.5, 2, 1.1), (-17, -25.5, 2, 1.1), (3.5, -23.5, 1, .9), (28, -30.5, 0, 1.4), (12, -17.5, 2, 1.0), (26, -17.5, 1, 1.1), (-26, -34.6, 2, .8), (-48.5, -35.5, 1, 1.4), (-38, -24, 0, 1.0),
                   (1.5, -45.5, 1, .8), (12.5, -56.3, 0, .8), (27.5, -36, 2, 1.4), (49.5, -39, 0, 1.6), (47, -53.5, 1, 1.3), (31, -55, 2, 1.1)]:
    glow.append((x, z, sm(x, z) - .25, c, s))
P = lambda x, z, l=0.: [x, round(sm(x, z) + l, 3), z]
motes = [P(x, z, .9) for x, z in [(0, 44), (-2, 36), (13, 32), (31, 42), (37, 33), (-16, 41), (-37, 46), (1.5, 24), (1, 9), (-28, -1), (32, 7), (0, -13), (-13, -29), (-3, -38), (22, -26), (-33, -30), (-44, -26), (4, -50.5), (31, -38), (46, -48)]] + [[-35, 9.4, 38], [-27, 10.2, 3], [16.5, -2.0, -22], [8.5, 8.6, 41.5]]
json.dump(dict(size=N, step=STEP, half=HALF, water=0.0, pool=[20, -25, 22, 22], spawn=P(0, 54), gate=P(0, 59.2), vine=[-999, 0, -999, 0], motes=motes, rocks=rocks, cliffs=cliffs, pillars=pillars, deco=deco, hang=hang, glow=glow), open(OUT + "/canyon.json", "w"))
# the land beyond: flat desert with mesas standing on it
fa = np.concatenate([np.linspace(-560, -72, 60), np.linspace(-60, 60, 11), np.linspace(72, 560, 60)]); FX, FZ = np.meshgrid(fa, fa); fr = np.hypot(FX, FZ)
m = vn(FX, FZ, .016, 140) + .45 * vn(FX, FZ, .045, 141); FH = 15 + 3 * vn(FX, FZ, .03, 142) + 26 * ss(.18, .32, m) + 20 * ss(.52, .64, m) * ss(120, 180, fr); FH = np.where(np.maximum(abs(FX), abs(FZ)) < 71, -14, FH); FH = np.where(np.abs(np.maximum(abs(FX), abs(FZ)) - 72) < 1, 16, FH)
np.concatenate([[len(fa)], fa, FH.ravel()]).astype(np.float32).tofile(OUT + "/canyon_far.bin")
print(len(rocks), "rocks", len(cliffs), "slabs", len(deco), "plants", len(hang), "stalactites; height", H.min(), H.max())
if sys.argv[1:]:
    from PIL import Image
    im = np.clip((H + 4) / 22, 0, 1)[..., None] * np.array([230, 170, 110]) * (1 - .35 * path[..., None]); im = np.where((Z < DOOR)[..., None], im * [.5, .7, .9], im); im = np.where((H < 0)[..., None], [40, 160, 150], im)
    for k, c in ((rocks, (120, 0, 0)), (cliffs, (255, 0, 255)), (pillars, (255, 255, 0)), (deco, (0, 160, 0))):
        for q in k: a, b = int((q[2] + 72) * 2), int((q[1] + 72) * 2); im[max(0, a - 1):a + 2, max(0, b - 1):b + 2] = c
    for q in motes: a, b = int((q[2] + 72) * 2), int((q[0] + 72) * 2); im[a - 1:a + 2, b - 1:b + 2] = (255, 255, 255)
    Image.fromarray(im.astype("uint8")).resize((867, 867), 0).save("/tmp/map.png")

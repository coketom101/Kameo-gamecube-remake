"""Original painted-look textures, drawn in code: python3 godot/tools/textures.py
Any ground texture that also exists in assets/textures/free/ is replaced by the free one at load time."""
import math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "textures")
rng = np.random.default_rng(7)
R = random.Random(7)


def tile_noise(n, cells):
    g = rng.random((cells, cells)); x = np.arange(n) * cells / n; i = x.astype(int); f = x - i; f = f * f * (3 - 2 * f); j = (i + 1) % cells
    a = g[np.ix_(i, i)] * (1 - f)[None] + g[np.ix_(i, j)] * f[None]; b = g[np.ix_(j, i)] * (1 - f)[None] + g[np.ix_(j, j)] * f[None]
    return a * (1 - f)[:, None] + b * f[:, None]


def fbm(n, c0, o=5):
    s = sum(tile_noise(n, c0 * 2 ** k) * 0.5 ** k for k in range(o)); return (s - s.min()) / (s.max() - s.min())


def ramp(v, stops):
    v = np.clip(v, 0, 1); xs = [s[0] for s in stops]
    return np.stack([np.interp(v, xs, [s[1][k] for s in stops]) for k in range(3)], -1)


def strokes(img, n, cols, L, w, ang, spread):
    """Tiled brush strokes, the way ground textures were painted by hand."""
    N = img.size[0]; big = Image.new("RGB", (N, N)); big.paste(img); d = ImageDraw.Draw(big, "RGBA")
    for _ in range(n):
        x, y = R.random() * N, R.random() * N; a = ang + R.uniform(-spread, spread); l = R.uniform(.5, 1) * L
        dx, dy = math.cos(a) * l, math.sin(a) * l; c = R.choice(cols)
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                if -L < x + ox < N + L and -L < y + oy < N + L:
                    p = (x + ox, y + oy); q = (p[0] + dx, p[1] + dy); nx, ny = -dy / l * w / 2, dx / l * w / 2
                    d.polygon([(p[0] - nx, p[1] - ny), (p[0] + nx, p[1] + ny), q], fill=c)
    return big


N = 512
n = fbm(N, 4)
g = Image.fromarray(ramp(n, [(0, (62, 90, 30)), (.5, (94, 126, 40)), (1, (138, 160, 58))]).astype("uint8"))
g = strokes(g, 5200, [(50, 80, 24, 120), (118, 150, 50, 130), (158, 180, 78, 110), (80, 114, 34, 130)], 26, 5, -math.pi / 2, .7)
g.filter(ImageFilter.GaussianBlur(.7)).save(OUT + "/grass.png")
n = fbm(N, 5)
d = Image.fromarray(ramp(n, [(0, (104, 72, 44)), (.5, (146, 106, 66)), (1, (184, 144, 94))]).astype("uint8"))
d = strokes(d, 900, [(92, 62, 38, 70), (196, 158, 108, 70)], 40, 9, 0.2, .5)
dr = ImageDraw.Draw(d, "RGBA")
for _ in range(120):
    x, y, r = R.randrange(20, 490), R.randrange(20, 490), R.uniform(3, 11); c = R.choice([(150, 134, 112), (122, 108, 92), (176, 158, 130)])
    dr.ellipse((x - r, y - r * .7 + 2, x + r, y + r * .7 + 3), fill=(60, 40, 26, 120)); dr.ellipse((x - r, y - r * .7, x + r, y + r * .7), fill=c + (235,)); dr.ellipse((x - r * .6, y - r * .55, x + r * .3, y), fill=tuple(min(255, k + 26) for k in c) + (170,))
d.filter(ImageFilter.GaussianBlur(.8)).save(OUT + "/path.png")
yy, xx = np.mgrid[0:N, 0:N]
# weathered rock: tilted strata broken by a few long cracks, lit from above like a hand-painted tile
w1, w2 = fbm(N, 3, 4), fbm(N, 7, 5)
def cells(k, sx, sy, seed):
    q = np.random.default_rng(seed).random((k, 2)) * N; ds = []
    ux, uy = xx + (w1 - .5) * 90, yy + (w2 - .5) * 60
    for a_, b_ in q:
        dx = np.abs((ux - a_ + N / 2) % N - N / 2); dy = np.abs((uy - b_ + N / 2) % N - N / 2); ds.append(np.hypot(dx * sx, dy * sy))
    ds = np.stack(ds); i_ = ds.argmin(0); so = np.sort(ds, 0); return np.random.default_rng(seed + 1).random(k)[i_], so[1] - so[0]
t1, e1 = cells(13, .55, 1.25, 5); t2, e2 = cells(44, .6, 1.3, 6)
relief = .55 * t1 + .28 * t2 + .55 * w2 + .25 * fbm(N, 14, 4) + .10 * np.sin((yy / N * 7 + w1 * 1.4) * 2 * np.pi)
light = np.clip((relief - np.roll(relief, 3, 0)) * 3.2, -.35, .35)
v = .36 + .16 * (t1 - .5) + .10 * (t2 - .5) + .30 * (w2 - .5) + light * .55
v *= (.62 + .38 * np.clip(e1 / 13, 0, 1)) * (.86 + .14 * np.clip(e2 / 6, 0, 1))
rk = ramp(v, [(0, (50, 46, 52)), (.25, (98, 92, 92)), (.45, (140, 131, 120)), (.7, (178, 166, 144)), (1, (214, 204, 178))])
rk = rk * (1 + .10 * (fbm(N, 3, 3) - .5)[..., None] * np.array([1.6, .3, -1.2]))
Image.fromarray(np.clip(rk, 0, 255).astype("uint8")).filter(ImageFilter.GaussianBlur(.6)).save(OUT + "/rock.png")
n = fbm(N, 4); s = np.sin((xx / N * 11 + fbm(N, 3, 3) * 1.6) * 2 * np.pi) * .5 + .5; s2 = np.array(Image.fromarray((fbm(N, 16, 3) * 255).astype("uint8")).resize((N, N * 4)).crop((0, 0, N, N))) / 255
v = .55 * s ** .7 + .45 * s2
Image.fromarray(ramp(v, [(0, (96, 90, 84)), (.4, (170, 160, 148)), (1, (240, 230, 214))]).astype("uint8")).save(OUT + "/bark.png")
n = fbm(N, 5); Image.fromarray(ramp(n, [(0, (142, 122, 82)), (.6, (190, 168, 118)), (1, (218, 200, 150))]).astype("uint8")).save(OUT + "/sand.png")


def leafcard(name, cols, count, size):
    M = 512; im = Image.new("RGBA", (M, M), cols[0] + (0,)); 
    for k in range(count):
        t = k / count; a = R.uniform(0, 2 * math.pi); rr = (R.random() ** .6) * M * .40 * (1 - .25 * t); x, y = M / 2 + math.cos(a) * rr, M / 2 + math.sin(a) * rr
        c = cols[min(len(cols) - 1, int(t * len(cols) + R.uniform(-.4, .4)) if t > 0 else 0)]; L = size * R.uniform(.75, 1.2); b = a + R.uniform(-.9, .9)
        lf = Image.new("RGBA", (M, M), c + (0,)); ld = ImageDraw.Draw(lf); P, Q = [], []
        for i in range(9):
            u = i / 8; w = math.sin(math.pi * u ** .8) * L * .27; px, py = x + math.cos(b) * L * (u - .3), y + math.sin(b) * L * (u - .3)
            P.append((px - math.sin(b) * w, py + math.cos(b) * w)); Q.append((px + math.sin(b) * w, py - math.cos(b) * w))
        mid = [(x + math.cos(b) * L * (i / 8 - .3), y + math.sin(b) * L * (i / 8 - .3)) for i in range(9)]
        ld.polygon(P + Q[::-1], fill=c + (255,)); ld.polygon(P + mid[::-1], fill=tuple(int(q * .82) for q in c) + (255,)); ld.line(mid, fill=tuple(min(255, int(q * 1.22)) for q in c) + (255,), width=3)
        im.alpha_composite(lf)
    rgb = im.convert("RGB"); im.resize((256, 256), Image.LANCZOS).save(OUT + "/" + name)


leafcard("leaves.png", [(44, 82, 22), (66, 112, 30), (92, 142, 40), (126, 172, 54), (158, 196, 74)], 120, 118)
# soft round particle and cloud puff
r = np.hypot(np.linspace(-1, 1, 128)[None], np.linspace(-1, 1, 128)[:, None]); a = np.clip(1 - r, 0, 1) ** 1.8
Image.fromarray(np.dstack([np.full((128, 128, 3), 255), a * 255]).astype("uint8")).save(OUT + "/soft.png")
c = np.clip((1 - r) * 1.6, 0, 1) * np.clip(fbm(128, 4) * 1.7 - .35, 0, 1); Image.fromarray(np.dstack([np.full((128, 128, 3), 255), c * 255]).astype("uint8")).save(OUT + "/smoke.png")
# hearts: full on the left, empty on the right
im = Image.new("RGBA", (512, 256), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
H = lambda cx, s: [(cx + 16 * math.sin(a) ** 3 * s, 118 - (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) * s) for a in [i * math.tau / 90 for i in range(90)]]
for cx, c1, c2 in ((128, (206, 28, 52), (246, 62, 78)), (384, (58, 26, 36), (74, 34, 46))):
    d.polygon(H(cx, 7.4), fill=(26, 8, 14, 240)); d.polygon(H(cx, 6.0), fill=c1 + (255,)); d.polygon([(x - 3, y - 5) for x, y in H(cx, 5.0)], fill=c2 + (255,))
    if cx == 128: d.ellipse((66, 54, 102, 84), fill=(255, 196, 200, 255))
im.resize((256, 128), Image.LANCZOS).save(OUT + "/hearts.png")

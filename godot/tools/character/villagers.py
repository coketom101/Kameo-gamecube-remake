"""Who lives in Rootholm: each one's head, fur, clothes and tools. All of them are our own designs."""
import numpy as np

from bake import fbm, noise
from clay import Clay, scatter, turn
from people import EARS, Folk, X, Y, Z, blend, flow_face, rgb
from forge import Part, ball, grid, outwards, smooth, spline, tube, unit
from surface import bump, f32, groove


def dots(size, r, col, seed=0.0, on=None):
    """Little five-petalled flowers, printed on cloth: q = (down, round)."""
    def f(p, q):
        a, b = p[:, 1] / size, np.arctan2(p[:, 0], p[:, 2]) * 0.24 / size
        if on:  # a sleeve: (length, girth)
            a, b = q[:, 0] * on[0] / size, q[:, 1] * np.round(on[1] / size)
        i = np.floor(a)
        b = b + 0.5 * (i % 2) + seed
        x, y = (b % 1) - 0.5, (a % 1) - 0.5
        w = np.arctan2(y, x) + i * 1.3 + np.floor(b) * 2.1
        d = np.hypot(x, y) / (r * (0.80 + 0.28 * np.cos(5 * w)))
        c = np.where((d < 0.36)[:, None], [0.96, 0.74, 0.25], col)
        return c, 1 - smooth(0.9, 1.08, d)
    return f


def stripes(axis, every, share, col):
    def f(p, q):
        x = (p @ np.asarray(axis, float)) / every
        d = np.abs((x % 1) - 0.5) * 2
        return np.tile(col, (len(p), 1)), 1 - smooth(share - 0.06, share + 0.06, d)
    return f


def check(size, c1, c2, on=None):
    def f(p, q):
        a, b = p[:, 1] / size, np.arctan2(p[:, 0], p[:, 2]) * 0.22 / size
        if on:
            a, b = q[:, 0] * on[0] / size, q[:, 1] * np.round(on[1] / size)
        u, v = (np.abs(a % 1 - 0.5) < 0.16), (np.abs(b % 1 - 0.5) < 0.16)
        thin = (np.abs((a + 0.5) % 1 - 0.5) < 0.03) | (np.abs((b + 0.5) % 1 - 0.5) < 0.03)
        c = np.where(thin[:, None], c2, c1)
        return c, np.where(thin, 0.75, 0.42 * u + 0.42 * v)
    return f


class Tansy(Folk):
    """The gardener: a hedgehog in a straw hat, with daisies in her quills."""
    extra = EARS(0.128, 1.20, 0.02)
    IRIS = ([0.10, 0.20, 0.05], [0.36, 0.58, 0.18], [0.72, 0.76, 0.30])
    CORNER, HINGE = rgb(0.040, 1.052, 0.150), rgb(0, 1.055, 0.02)

    def build(self):
        nose = rgb(0, 1.105, 0.262)
        FACE, CREAM = rgb(0.90, 0.72, 0.52), rgb(1.0, 0.92, 0.78)

        def col(p):
            c = blend(FACE, CREAM, smooth(0.02, -0.035, p[:, 1] - 1.095 + 0.10 * np.maximum(np.abs(p[:, 0]) - 0.05, 0)))
            c = blend(c, [0.60, 0.42, 0.29], smooth(0.055, -0.045, p[:, 2] - 0.3 * (p[:, 1] - 1.1)) * (p[:, 1] > 1.0))
            c = blend(c, [0.62, 0.43, 0.30], 0.75 * np.exp(-((p[:, 0] / 0.022) ** 2)) * smooth(1.10, 1.17, p[:, 1]))
            return blend(c, [0.98, 0.56, 0.46], 0.55 * np.exp(-((np.abs(p[:, 0]) - 0.098) ** 2 + (p[:, 1] - 1.070) ** 2) / 0.022 ** 2) * (p[:, 2] > 0.03))
        fur = dict(col=col, flow=flow_face(nose), long=0.9)
        c = Clay().ball((0, 1.125, 0), (0.160, 0.150, 0.150)).ball((0.068, 1.070, 0.070), (0.070, 0.060, 0.070), 0.05, both=True).limb((0, 1.090, 0.09), (0, 1.098, 0.232), 0.078, 0.032, 0.05)
        c.limb((0, 1.03, -0.01), (0, 0.89, 0.0), 0.088, 0.066, 0.06).ball((0.034, 1.066, 0.150), (0.034, 0.024, 0.040), 0.02, both=True)
        c.ball((0.072, 1.142, 0.108), 0.040, 0.012, cut=True, both=True)
        c.limb((0, 1.030, 0.055), (0, 1.038, 0.185), 0.052, 0.024, 0.032)
        self.head(c, fur, mouth=(1.054, 1.079, 0.125))
        self.eyes((0.072, 1.142, 0.108), 0.0375, fur, out=26, lash=0.26, upper=52, lower=-50, tilt=7)
        self.add(ball(nose, 0.027, 8, 14, (1.12, 0.88, 0.95)), "plain", self.NOSE, "skin", "head", 1.5, "nose")
        self.brows([(0.040, 1.196, 0.126), (0.072, 1.206, 0.118), (0.104, 1.192, 0.090)], rgb(0.42, 0.27, 0.18), 0.0065, long=0.030)
        for sx, l in ((1, "l"), (-1, "r")):
            self.ear(sx, (0.118, 1.178, 0.030), (0.75, 0.60, -0.1), (0.35, 0.1, 1), 0.078, 0.040, dict(col=lambda p: np.tile(FACE * 0.86, (len(p), 1)), flow=lambda p: np.tile(Y, (len(p), 1)), long=0.6), dict(a=rgb(0.98, 0.74, 0.62), b=rgb(0.86, 0.50, 0.42), rough=0.6), "ear_" + l)
        self.quills()
        self.clothes()
        self.hat()

    def quills(self):
        rng = self.rng
        roots, outs, cols = [], [], []
        for y in np.linspace(0.955, 1.205, 10):
            n = int(13 + 7 * np.sin(np.pi * np.clip((y - 0.88) / 0.36, 0, 1)))
            for a in np.linspace(80, 280, n) + rng.normal(0, 3, n) + 5 * (int(y * 30) % 2):
                d = rgb(np.sin(np.radians(a)), 0, np.cos(np.radians(a)))
                r = 0.150 * np.sqrt(np.clip(1 - ((y - 1.125) / 0.21) ** 2, 0.25, 1))
                roots.append(rgb(0, y, 0) + d * r)
                outs.append(unit(d + Y * (0.9 * (y - 1.05) / 0.2 - 0.25)))
        t = np.linspace(0, 1, 6)
        for r, d in zip(roots, outs):
            L = rng.uniform(0.085, 0.125)
            d = unit(d + rng.normal(0, 0.10, 3))
            c_ = r + d * (t * L)[:, None] + Y * (-0.10 * L * t * t)[:, None]
            w = 0.0078 * np.sin(np.pi * (0.24 + 0.76 * t)) ** 0.7 + 0.0002
            p = tube(c_, w, w, Y + 0.01 * X, 5)
            k = np.repeat(t, 6)
            band = smooth(0.52, 0.62, k) * (1 - smooth(0.80, 0.88, k))
            p.c = blend(np.tile([0.46, 0.25, 0.13], (len(k), 1)), [1.0, 0.86, 0.60], band) * rng.uniform(0.85, 1.1)
            self.put(p, "hair", "hair", bone="head" if r[1] > 1.02 else "neck", name="quill")

    def clothes(self):
        J = self.F.J
        ROSE, ROSE_D, LINEN = rgb(0.90, 0.46, 0.44), rgb(0.70, 0.27, 0.30), rgb(0.97, 0.93, 0.82)
        waist = 0.565
        dress = dict(a=ROSE, b=ROSE_D, print=dots(0.052, 0.20, rgb(1.0, 0.95, 0.90)))

        def neckline(p):
            a = np.abs(p.v[:, 0])
            s = np.where(a < 0.15, p.v[:, 1] - 0.918, -1.0)
            for l in "lr":
                t = self.along(p.v, "arm_" + l, "fore_" + l)
                s = np.maximum(s, np.where((p.v[:, 0] * (1 if l == "l" else -1)) > 0.12, (t - 0.86) * 0.15, -1))
            return np.maximum(s, waist - 0.05 - p.v[:, 1])
        top = self.shell("helper-tights", ["hips", "spine", "chest", "clav_l", "clav_r", "neck", "arm_l", "arm_r", "fore_l", "fore_r"], 0.3, "fabric", dress, 0.012, 14, neckline, name="bodice")
        lace = dict(a=LINEN, b=LINEN * 0.86, weave=0.0034)
        self.piping(top, 0.0065, "fabric", lace, keep=lambda c: c[:, 1].mean() > waist)
        # puffed sleeves
        for l, sx in (("l", 1), ("r", -1)):
            A, E = J["arm_" + l], J["fore_" + l]
            d = unit(E - A)
            t = np.linspace(-0.30, 0.92, 15)
            c_ = A + (E - A) * t[:, None]
            u = np.linspace(0, 1, 15)
            r = 0.094 * np.sin(np.pi * (0.06 + 0.80 * u)) ** 0.75 + 0.006
            p = tube(c_, r, r, Y, 26, shape=lambda a: 1 + 0.045 * np.sin(a * 11))
            W = np.zeros((len(p.v), len(self.B)))
            k = np.repeat(smooth(0, 0.35, t), 27)
            W[:, self.B.index("arm_" + l)], W[:, self.B.index("clav_" + l)] = 0.35 + 0.65 * k, 0.65 * (1 - k)
            p.W = W
            self.add(p, "fabric", dict(dress, print=dots(0.052, 0.20, rgb(1.0, 0.95, 0.90), on=(0.21, 0.52))), name="sleeve")
            self.add(tube(self.smooth_loop(c_[-1] + np.stack([np.cos(q) * unit(np.cross(d, Y)) + np.sin(q) * unit(np.cross(np.cross(d, Y), d)) for q in np.linspace(0, 2 * np.pi, 25)]) * 0.059, 1), 0.0075, 0.0075, d, 7), "fabric", lace, bone={"arm_" + l: 0.7, "fore_" + l: 0.3}, dens=0.7, name="cuff")
        ring = self.ring(top, waist)
        self.drape(ring, 0.165, 0.135, "fabric", dict(dress, folds=lambda p, q: np.sin((q[:, 1] - 0.5) * 2 * np.pi * 15 * 1.0) * q[:, 0] * 0.5, trim=(LINEN, lambda p, q: smooth(0.90, 0.94, q[:, 0]))), pleats=15, amp=0.013, back=1.15)
        self.drape(ring, 0.125, 0.115, "fabric", dict(a=LINEN, b=LINEN * 0.85), pleats=19, amp=0.010, rows=10, name="petticoat", off=-0.012)
        ap = dict(a=LINEN, b=LINEN * 0.88, trim=(rgb(0.46, 0.66, 0.30), lambda p, q: np.maximum(smooth(0.93, 0.95, q[:, 0]) * (1 - smooth(0.965, 0.98, q[:, 0])), 0)), folds=lambda p, q: np.sin((q[:, 1]) * 2 * np.pi * 9) * q[:, 0] * 0.4)
        self.drape(ring, lambda a: 0.235 + 0.035 * (np.abs(a) / 66) ** 3, 0.128, "fabric", ap, pleats=9, amp=0.008, a0=-66, a1=66, off=0.018, cols=44, name="apron")
        # the bib
        def bib(p):
            x, y = np.abs(p.v[:, 0]), p.v[:, 1]
            return np.maximum(np.maximum(x - 0.082 - 0.10 * np.maximum(0.62 - y, 0), y - 0.805), np.where(p.v[:, 2] > 0.02, waist - 0.01 - y, 1.0))
        b = self.shell("helper-tights", ["hips", "spine", "chest", "clav_l", "clav_r", "neck"], 0.3, "fabric", dict(a=LINEN, b=LINEN * 0.88), 0.020, 14, bib, name="bib")
        self.piping(b, 0.0045, "fabric", dict(a=rgb(0.50, 0.70, 0.32), b=rgb(0.34, 0.52, 0.22)))
        for sx in (1, -1):
            pts = [rgb(sx * 0.074, 0.775, self.front(b, 0.76) - 0.006), rgb(sx * 0.096, 0.880, 0.078), rgb(sx * 0.098, 0.935, 0.0), rgb(sx * 0.075, 0.83, -0.115), rgb(sx * 0.03, 0.60, -0.140)]
            self.strap(pts, 0.013, "fabric", dict(a=LINEN, b=LINEN * 0.88), top, lift=0.014)
        sash = ring + unit((ring - [0, 0, ring[:, 2].mean()]) * [1, 0, 1]) * 0.021
        self.add(tube(sash, 0.017, 0.006, Y, 10) if False else outwards(grid(np.stack([sash + Y * y + unit((sash - [0, 0, ring[:, 2].mean()]) * [1, 0, 1]) * o for y, o in ((-0.020, -0.006), (-0.018, 0.002), (0.0, 0.004), (0.018, 0.002), (0.020, -0.006))])), np.tile([0, waist, 0], (5 * len(sash), 1))), "fabric", dict(a=rgb(0.52, 0.72, 0.34), b=rgb(0.34, 0.54, 0.22)), bone={"hips": 0.6, "spine": 0.4}, name="sash")
        self.bow(rgb(0, waist, ring[:, 2].min() - 0.030), dict(a=rgb(0.52, 0.72, 0.34), b=rgb(0.34, 0.54, 0.22)), "hips")
        self.shell("helper-tights", ["shin_l", "shin_r", "leg_l", "leg_r"], 0.4, "fabric", dict(a=rgb(0.96, 0.94, 0.88), b=rgb(0.86, 0.82, 0.76), print=stripes((0, 1, 0), 0.030, 0.5, rgb(0.52, 0.72, 0.34))), 0.004, 5, lambda p: p.v[:, 1] - 0.30, name="stockings")
        self.boots(0.115, "hide", dict(a=rgb(0.58, 0.36, 0.20), b=rgb(0.36, 0.20, 0.11)), dict(a=rgb(0.86, 0.68, 0.44), b=rgb(0.62, 0.44, 0.26)), dict(a=rgb(0.66, 0.44, 0.26), b=rgb(0.46, 0.28, 0.15)))
        FACE = rgb(0.90, 0.72, 0.52)
        self.paws(dict(col=lambda p: np.tile(FACE, (len(p), 1)), flow=lambda p: unit(p * [1, 0, 0] * 1.0 - Y * 0.8 + Z * 0.6), long=0.7), 0.0)
        # a hand fork
        g = self.grip()
        self.bent([g + [0, 0.02, -0.055], g, g + [0, -0.005, 0.075]], [0.012, 0.014, 0.012], "bark", dict(a=rgb(0.78, 0.55, 0.32), b=rgb(0.48, 0.30, 0.16), along=[0, 0, 1.0]), bone="hand_r", n=8, up=Y)
        self.bent([g + [0, -0.005, 0.07], g + [0, -0.004, 0.115]], 0.006, "steel", self.IRONM, bone="hand_r", up=Y)
        for d in (-1, 0, 1):
            q = g + [0, -0.004, 0.112]
            self.bent([q, q + [d * 0.024, 0, 0.018], q + [d * 0.026, -0.006, 0.090]], [0.0052, 0.0052, 0.0016], "steel", self.IRONM, bone="hand_r", n=9, up=Y)

    def strap(self, pts, wide, look, m, over, n=22, lift=0.010):
        """A flat strap laid on the clothes below."""
        from scipy.spatial import cKDTree
        c = spline(pts, n)
        t = cKDTree(over.v)
        N = over.normals()
        i = t.query(c, 6)[1]
        nn = unit(N[i].mean(1))
        c = over.v[i].mean(1) + nn * lift
        from scipy.ndimage import gaussian_filter1d
        c = gaussian_filter1d(c, 1.2, axis=0, mode="nearest")
        return self.add(tube(c, wide, 0.004, nn, 8), look, m, dens=0.9, name="strap")

    def bow(self, c, m, bone, r=0.075):
        for sx in (1, -1):
            for ln, dy, w in ((r, 0.35, 0.026), (r * 1.7, -1.6, 0.020)):
                d = unit([sx, dy, -0.25])
                t = np.linspace(0, 1, 9)
                loop = c + d * (ln * (np.sin(np.pi * t * (0.98 if dy > 0 else 0.5)) if dy > 0 else t))[:, None] - Z * (0.020 * np.sin(2 * np.pi * t) * (dy > 0))[:, None]
                self.add(tube(loop, w * (0.35 + 0.65 * np.sin(np.pi * np.clip(t * 0.8 + 0.12, 0, 1))), 0.0035, Z * -1 + 0.01 * X, 8), "fabric", m, bone=bone, dens=0.9, name="bow")
        self.add(ball(c - Z * 0.006, 0.015, 6, 10), "fabric", m, bone=bone, dens=0.8, name="knot")

    def hat(self):
        T = turn(x=-9, z=4)
        prof = [(0.001, 0.118), (0.05, 0.115), (0.092, 0.098), (0.118, 0.066), (0.128, 0.026), (0.134, 0.006), (0.152, -0.003), (0.190, -0.008), (0.225, -0.010), (0.250, -0.006), (0.253, -0.012), (0.225, -0.018), (0.150, -0.011), (0.126, -0.004)]
        c = rgb(0, 1.212, -0.012)

        def wob(r, a):
            k = smooth(0.14, 0.25, r)
            return np.stack([0 * r * a, k * (0.016 * np.sin(2 * a + 0.6) + 0.008 * np.sin(5 * a)), 0 * r * a], -1)
        s = np.interp(np.linspace(0, 1, 26), np.linspace(0, 1, len(prof)), np.arange(len(prof)))
        P = np.array([[np.interp(x, np.arange(len(prof)), [q[i] for q in prof]) for i in (0, 1)] for x in s])
        h = self.lathe(P, c, 56, wob, (1.02, 1.0), T)
        self.add(h, "straw", dict(a=rgb(0.98, 0.84, 0.50), b=rgb(0.80, 0.58, 0.26), rounds=26, cols=120), bone="head", dens=1.2, name="hat")
        t = np.linspace(0, 2 * np.pi, 41)
        for y, r in ((0.020, 0.134),):
            band = np.stack([np.stack([np.sin(t) * (r + o), t * 0 + y + dy, np.cos(t) * (r + o)], 1) for dy, o in ((-0.014, 0.0), (-0.013, 0.005), (0.013, 0.002), (0.014, -0.004))]) @ T.T + c
            self.add(outwards(grid(band), np.tile(c, (4 * 41, 1))), "fabric", dict(a=rgb(0.42, 0.68, 0.82), b=rgb(0.24, 0.46, 0.62)), bone="head", name="band")
        at = lambda a, r, y: c + rgb(np.sin(a) * r, y, np.cos(a) * r) @ T.T
        for a, r, col, y in ((0.62, 0.047, (1.0, 0.97, 0.92), 0.036), (1.02, 0.038, (1.0, 0.76, 0.84), 0.030), (0.28, 0.034, (0.98, 0.84, 0.42), 0.026)):
            n = rgb(np.sin(a), 0.45, np.cos(a))
            self.flower(at(a, 0.140, y), n, r, col, "head")
        for a in (0.10, 0.45, 0.85, 1.25):
            q = at(a, 0.141, 0.018)
            o = rgb(np.sin(a), 0.2, np.cos(a))
            self.add(self.petal(q, rgb(np.cos(a) * (1 if a > 0.6 else -1), 0.1, -np.sin(a) * (1 if a > 0.6 else -1)) + o * 0.3, o, 0.055, 0.017, curl=-0.2, cup=0.3, n=8, m=4, point=True), "leafgreen", {}, bone="head", name="leaf")
        self.flower(rgb(0.135, 1.03, -0.115), rgb(0.8, 0.1, -0.7), 0.036, (1.0, 0.97, 0.92), "head")
        self.flower(rgb(-0.150, 1.09, -0.095), rgb(-0.9, 0.1, -0.5), 0.032, (1.0, 0.78, 0.86), "head")


Folk.strap, Folk.bow = Tansy.strap, Tansy.bow


def sleeve(self, look, m, l, r0, r1, end, start=-0.25, folds=0, n=16, bell=0.0, name="sleeve"):
    """A sleeve from the shoulder to `end` (1 = elbow, 2 = wrist), widening by bell."""
    J = self.F.J
    A, E, H = J["arm_" + l], J["fore_" + l], J["hand_" + l]
    t = np.linspace(start, end, n)
    c = np.where(t[:, None] < 1, A + (E - A) * t[:, None], E + (H - E) * (t[:, None] - 1))
    from scipy.ndimage import gaussian_filter1d
    c = gaussian_filter1d(c, 1.0, axis=0, mode="nearest")
    u = np.linspace(0, 1, n)
    r = (r0 + (r1 - r0) * u) * np.sin(np.pi * np.clip(0.10 + 1.4 * u, 0, 0.5)) ** 0.8 + bell * u ** 3
    p = tube(c, r, r * 1.06, Y, 24, shape=(lambda a: 1 + 0.05 * np.sin(a * folds)) if folds else None)
    W = np.zeros((len(p.v), len(self.B)))
    T = np.repeat(t, 25)
    k = smooth(-0.15, 0.30, T)
    f = smooth(0.80, 1.20, T)
    W[:, self.B.index("clav_" + l)], W[:, self.B.index("arm_" + l)], W[:, self.B.index("fore_" + l)] = 1 - k, k * (1 - f), k * f
    p.W = W
    raw = p.v.copy()
    f = p.f[:, ::-1].copy()
    self.add(p.hem(0.006), look, m, name=name)
    # the lining, seen when an arm is raised
    core = np.repeat(c, 25, 0)
    li = Part(core + (raw - core) * 0.93, f, W, np.stack([T, np.tile(np.linspace(0, 1, 25), n)], 1))
    li = li.take((T[f] > start + (end - start) * 0.45).all(1))
    self.add(li, "plain", dict(a=np.asarray(m["b"]) * 0.8, b=np.asarray(m["b"]) * 0.6, rough=0.8, rim=0.0), dens=0.3, name="lining")
    d = unit(c[-1] - c[-2])
    s = unit(np.cross(d, Y))
    q = np.linspace(0, 2 * np.pi, 25)
    rim = c[-1] + (np.cos(q)[:, None] * s + np.sin(q)[:, None] * np.cross(s, d) * 1.06) * r[-1]
    return rim, d


Folk.sleeve = sleeve
ARMS = ["hips", "spine", "chest", "clav_l", "clav_r", "neck", "arm_l", "arm_r", "fore_l", "fore_r"]


def cutter(self, neck, low, arm=0.5):
    """Where a top ends: at the neck, below the waist and part way down the arms."""
    def f(p):
        s = np.where(np.abs(p.v[:, 0]) < 0.17, p.v[:, 1] - (neck(p.v) if callable(neck) else neck), -1.0)
        for l in "lr":
            t = self.along(p.v, "arm_" + l, "fore_" + l)
            s = np.maximum(s, np.minimum((t - arm) * 0.15, (self.w(p.W, *[b + l for b in ("arm_", "fore_", "hand_", "fing1_", "fing2_", "thumb1_", "thumb2_")]) - 0.60) * 0.08))
        return np.maximum(s, low - p.v[:, 1])
    return f


class Olm(Folk):
    """The keeper of the Great Tree: an old badger in a moss-green robe, with half-moon glasses, a beard to the belt and a living staff."""
    extra = EARS(0.135, 1.24, -0.01)
    IRIS = ([0.22, 0.10, 0.03], [0.70, 0.42, 0.12], [0.95, 0.72, 0.30])
    CORNER, HINGE = rgb(0.050, 1.050, 0.165), rgb(0, 1.055, 0.02)
    GLOW = [0.62, 0.30, 0.44]
    WIDE = 1.24

    def build(self):
        nose = rgb(0, 1.108, 0.275)
        WHITE, COAL, GREY = rgb(0.97, 0.95, 0.90), rgb(0.15, 0.14, 0.16), rgb(0.52, 0.51, 0.52)

        def col(p):
            x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
            mid = np.interp(z, [-0.15, 0.02, 0.12, 0.27], [0.108, 0.100, 0.078, 0.030])
            half = np.interp(z, [-0.15, 0.02, 0.12, 0.27], [0.036, 0.040, 0.033, 0.010])
            k = 1 - smooth(half * 0.85, half * 1.15, np.abs(x - mid - 0.25 * np.minimum(y - 1.13, 0)))
            c = blend(WHITE, COAL, k * smooth(1.055, 1.10, y))
            c = blend(c, GREY, smooth(0.02, -0.07, z) * smooth(0.0, 0.3, 1 - k * 0.8))
            return blend(c, COAL * 1.5, smooth(1.00, 0.95, y) * smooth(0.06, 0.0, z))
        fur = dict(col=col, flow=flow_face(nose), long=1.25)
        c = Clay().ball((0, 1.135, -0.005), (0.170, 0.150, 0.160)).ball((0.080, 1.075, 0.060), (0.080, 0.064, 0.080), 0.05, both=True).limb((0, 1.095, 0.09), (0, 1.092, 0.235), 0.086, 0.046, 0.05)
        c.limb((0, 1.03, -0.01), (0, 0.89, 0.0), 0.095, 0.072, 0.06).ball((0.036, 1.068, 0.185), (0.040, 0.030, 0.050), 0.02, both=True).ball((0.074, 1.180, 0.100), (0.044, 0.022, 0.034), 0.03, both=True)
        c.ball((0.075, 1.142, 0.122), 0.036, 0.012, cut=True, both=True)
        c.limb((0, 1.030, 0.06), (0, 1.032, 0.205), 0.056, 0.032, 0.018)
        self.head(c, fur, mouth=(1.050, 1.072, 0.135))
        self.eyes((0.075, 1.142, 0.122), 0.0335, fur, out=20, upper=26, lower=-40, tilt=-6)
        self.add(ball(nose, 0.032, 8, 14, (1.20, 0.80, 0.85)), "plain", self.NOSE, "skin", "head", 1.5, "nose")
        self.brows([(0.030, 1.186, 0.150), (0.075, 1.202, 0.142), (0.122, 1.182, 0.105)], rgb(1.0, 0.99, 0.96), 0.011, n=8, long=0.066, lift=0.15)
        for sx, l in ((1, "l"), (-1, "r")):
            self.ear(sx, (0.112, 1.222, 0.0), (0.60, 0.80, -0.1), (0.25, 0, 1), 0.082, 0.046, dict(col=lambda p: blend(COAL, WHITE, smooth(0.052, 0.070, np.linalg.norm(p - rgb(sx * 0.112, 1.222, 0), axis=1))), flow=lambda p: np.tile(Y, (len(p), 1)), long=0.8), dict(a=rgb(0.62, 0.50, 0.48), b=rgb(0.36, 0.28, 0.28), rough=0.7), "ear_" + l)
        self.beard()
        self.robe()
        self.staff()

    def beard(self):
        rng = self.rng
        W = rgb(1.0, 0.99, 0.95)
        shade = lambda k: (lambda p: np.tile(W * k, (len(p), 1)))
        # rows of long locks from the jaw, the lower ones first, then the moustache
        for row, (y, z, w, L, k) in enumerate(((1.005, 0.105, 0.085, 0.37, 0.86), (1.012, 0.155, 0.074, 0.33, 0.93), (1.022, 0.200, 0.055, 0.27, 1.0))):
            for x in np.linspace(-1, 1, 12 - row):
                r = rgb(x * w, y + 0.022 * x * x, z - 0.060 * x * x)
                t = np.linspace(0, 1, 11)
                ln = L * (1 - 0.40 * x * x) * rng.uniform(0.92, 1.08)
                end = r + rgb(-x * w * 0.55, -ln, 0.035 - 0.02 * row)
                c = spline([r, r + rgb(x * 0.018, -ln * 0.33, 0.042), r + rgb(x * 0.002, -ln * 0.70, 0.045), end], 11)
                wd = 0.0175 * np.sin(np.pi * (0.03 + 0.97 * t)) ** 0.6 + 0.0006
                c = c + X * (0.004 * np.sin(t * 9 + x * 5 + row) * t)[:, None]
                p = tube(c, wd, wd * 0.55, Z + 0.4 * x * X, 7)
                p.c = np.tile(W * k * rng.uniform(0.93, 1.05), (len(p.v), 1)).clip(0, 1)
                self.put(p, "hair", "hair", bone="head", name="beard")
                h = smooth(1.02, 0.80, p.v[:, 1])
                p.W[:, self.B.index("head")], p.W[:, self.B.index("chest")] = 1 - 0.35 * h, 0.35 * h
                self.faces(p, True)
                p.shapes["open"] = p.v + (p.shapes["open"] - p.v) * 0.8
        for sx in (1, -1):
            for i in range(5):
                a = i / 4
                r = rgb(sx * (0.020 + 0.030 * a), 1.066 - 0.004 * i, 0.262 - 0.045 * a)
                self.faces(self.locks([r], [rgb(sx * 0.8, -0.55 - 0.2 * a, -0.12)], [rgb(sx * 0.4, 0.3, 1)], 0.115 - 0.02 * a, 0.013, shade(1.0), "head", n=8, sides=6, drop=0.35, thick=0.6)[0])
            # cheek fur
            for i in range(9):
                a = i / 8
                r = rgb(sx * (0.130 + 0.018 * np.sin(np.pi * a)), 1.140 - 0.105 * a, 0.045 - 0.02 * a)
                self.locks([r], [rgb(sx * 0.55, -0.9, -0.25)], [rgb(sx, 0, 0.3)], 0.075, 0.015, shade(0.94), "head", n=6, thick=0.4)

    def robe(self):
        MOSS, MOSS_D, GOLD = rgb(0.42, 0.54, 0.30), rgb(0.22, 0.33, 0.19), rgb(0.90, 0.70, 0.30)
        waist = 0.570

        def vine(p, q):
            a = q[:, 1] * 2 * np.pi * 22
            y = q[:, 0] - 0.865 - 0.022 * np.sin(a)
            leaf = ((np.abs(y) - 0.020) / 0.011) ** 2 + (np.sin(a + 0.6) / 0.40) ** 2
            return np.maximum(np.exp(-(y / 0.0065) ** 2), smooth(1.3, 0.7, leaf))
        cloth = dict(a=MOSS, b=MOSS_D, weave=0.0032, soft=1.4)
        top = self.shell("helper-tights", ARMS, 0.3, "fabric", cloth, 0.020, 18, cutter(self, 0.930, waist - 0.05, 0.35), name="robe top")
        ring = self.ring(top, waist)
        gold = dict(a=rgb(0.96, 0.78, 0.38), b=rgb(0.70, 0.46, 0.16), weave=0.0030)
        self.drape(ring, 0.055, 0.115, "fabric", dict(cloth, print=lambda p, q: (np.tile(GOLD, (len(p), 1)), vine(p, q)), folds=lambda p, q: np.sin((q[:, 1]) * 2 * np.pi * 13) * q[:, 0] * 0.6, trim=(GOLD, lambda p, q: smooth(0.935, 0.95, q[:, 0]))), pleats=13, amp=0.018, rows=20, cols=104, name="robe", leg=0.62, hang=0.9)
        for l, sx in (("l", 1), ("r", -1)):
            rim, d = self.sleeve("fabric", cloth, l, 0.082, 0.072, 1.72, folds=7, bell=0.052)
            self.add(tube(self.smooth_loop(rim, 1), 0.0085, 0.0085, d, 7), "fabric", gold, bone="fore_" + l, dens=0.7, name="cuff")
        out = unit((ring - [0, 0, ring[:, 2].mean()]) * [1, 0, 1])
        for k, (y, m) in enumerate(((0.012, gold), (-0.004, gold))):  # a cord, twice round, with tassels
            self.add(tube(ring + Y * y + out * 0.010, 0.0095, 0.0095, Y, 8, shape=None), "knit", dict(a=rgb(0.96, 0.76, 0.36), b=GOLD, rows=90, cols=2), bone={"hips": 0.5, "spine": 0.5}, dens=0.8, name="cord")
        f = rgb(0.045, waist, ring[:, 2].max() + 0.014)
        for k, (dx, L) in enumerate(((0.012, 0.19), (0.040, 0.15))):
            c = spline([f, f + [dx, -L * 0.5, 0.030], f + [dx * 1.5, -L, 0.045]], 10)
            self.add(tube(c, 0.0065, 0.0065, Z, 7), "knit", dict(a=rgb(0.96, 0.76, 0.36), b=GOLD, rows=26, cols=2), bone={"hips": 0.6, "leg_l": 0.4}, dens=0.8, name="cord end")
            self.locks(np.repeat(c[-1:], 7, 0), [rgb(np.sin(a) * 0.3, -1, np.cos(a) * 0.3) for a in np.linspace(0, 6, 7)], [rgb(np.sin(a), 0, np.cos(a)) for a in np.linspace(0, 6, 7)], 0.05, 0.006, lambda p: np.tile([0.98, 0.76, 0.36], (len(p), 1)), {"hips": 0.6, "leg_l": 0.4}, n=4, thick=0.8, jitter=0.05)
        # the collar of leaves, two rows
        neck = max(top.rims(), key=lambda r: top.v[r, 1].mean())
        R = self.smooth_loop(top.v[neck], 2, 48)
        mid = R[:-1].mean(0)
        for row, (n, L, w, lift) in enumerate(((13, 0.118, 0.036, 0.25), (12, 0.086, 0.030, 0.55))):
            for i in range(n):
                k = int((i + 0.5 * row) / n * 48) % 48
                o = unit((R[k] - mid) * [1, 0, 1])
                p = self.petal(R[k] + o * 0.004 + Y * (0.014 + 0.008 * row), o * (1.0 - 0.25 * row) - Y * (0.52 - 0.2 * row), Y + o * 0.6, L, w, curl=-0.12, cup=0.28, n=10, m=6, point=True)
                p.c = p.c * self.rng.uniform(0.82, 1.08)
                self.add(p, "leafgreen", {}, bone={"chest": 0.8, "neck": 0.2}, dens=1.0, name="collar")
        self.boots(0.10, "hide", dict(a=rgb(0.44, 0.33, 0.24), b=rgb(0.24, 0.17, 0.12)), dict(a=rgb(0.40, 0.29, 0.20), b=rgb(0.22, 0.15, 0.10)), dict(a=rgb(0.44, 0.33, 0.24), b=rgb(0.24, 0.17, 0.12)))
        self.paws(dict(col=lambda p: np.tile([0.34, 0.33, 0.35], (len(p), 1)), flow=lambda p: unit(p * [1, 0, 0] - Y * 0.8 + Z * 0.6), long=0.8), 0.0)
        # half-moon glasses
        for sx in (1, -1):
            c = rgb(sx * 0.063, 1.126, 0.216)
            t = np.linspace(np.pi * 0.97, np.pi * 2.03, 16)
            P = c + np.stack([np.cos(t) * 0.031, np.sin(t) * 0.025, -0.006 * (np.cos(t) * sx + 1)], 1)
            P = np.r_[P, P[:1]]
            self.add(tube(P, 0.0026, 0.0026, Z, 6), "steel", self.BRASS, bone="head", dens=0.7, name="glasses")
            self.bent([c + rgb(sx * 0.031, 0.0, -0.012), rgb(sx * 0.140, 1.140, 0.095), rgb(sx * 0.158, 1.160, 0.0)], 0.0022, "steel", self.BRASS, 6, "head", n=10, up=Y, name="glasses")
        self.bent([rgb(0.032, 1.126, 0.217), rgb(0, 1.146, 0.226), rgb(-0.032, 1.126, 0.217)], 0.0026, "steel", self.BRASS, 6, "head", n=9, up=Y, name="glasses")

    def staff(self):
        g, first = self.grip(), len(self.parts)
        B = dict(a=rgb(0.64, 0.46, 0.28), b=rgb(0.28, 0.18, 0.10))
        low, top = -0.80, 0.66
        t = np.linspace(low, top, 26)
        c = g + np.stack([0.010 * np.sin(t * 7), t, 0.008 * np.cos(t * 5.3)], 1)
        r = 0.0155 + 0.0045 * (t - low) / (top - low) + 0.0022 * np.sin(t * 31) ** 2
        self.bent(c, r, "bark", B, 9, "hand_r", up=Z, name="staff")
        e = c[-1]
        twig = lambda *p, r: self.bent([e] + [e + rgb(*q) for q in p], r, "bark", B, 7, "hand_r", n=14, name="twig")
        twig((-0.085, 0.075, 0.0), (-0.105, 0.175, 0.01), (-0.040, 0.250, 0.0), r=[0.019, 0.015, 0.011, 0.005])
        twig((0.070, 0.060, 0.0), (0.095, 0.150, -0.01), (0.050, 0.215, 0.0), r=[0.017, 0.013, 0.009, 0.004])
        twig((0.020, 0.05, 0.05), (0.030, 0.10, 0.075), r=[0.012, 0.008, 0.003])
        for x, y, z, dx, dy, L in ((-0.10, 0.12, 0.0, -1, 0.5, 0.085), (-0.10, 0.19, 0.01, -0.8, 0.9, 0.078), (-0.04, 0.25, 0, 0.3, 1, 0.090), (0.09, 0.11, 0, 1, 0.3, 0.080), (0.085, 0.17, 0, 0.9, 0.8, 0.075), (0.05, 0.215, 0, -0.1, 1, 0.080), (0.03, 0.10, 0.075, 0.4, 0.3, 0.070), (-0.05, 0.05, 0.0, -0.9, -0.3, 0.06)):
            p = self.petal(e + rgb(x, y, z), rgb(dx, dy, 0.25), rgb(-dy * 0.3, 0.4, 1), L, L * 0.36, curl=-0.35, cup=0.3, n=10, m=6, point=True)
            self.add(p, "leafgreen", {}, bone="hand_r", dens=1.0, name="leaf")
            self.add(Part(p.v, p.f[:, ::-1].copy(), None, p.q.copy(), c=p.c.copy()), "leafgreen", {}, bone="hand_r", dens=0.6, name="leaf")
        self.put(ball(e + rgb(-0.005, 0.120, 0.005), 0.034, 10, 16), "lamp", "glow", bone="hand_r", name="bloom")
        for i in range(5):
            w = i / 5 * 2 * np.pi
            d = rgb(np.cos(w), 0.55, np.sin(w))
            self.add(self.petal(e + rgb(-0.005, 0.078, 0.005) + d * 0.006, d, d * [1, -0.6, 1] * -1 + Y, 0.066, 0.024, curl=0.75, cup=0.3, n=9, m=5, stem=0.5), "plain", dict(a=rgb(1.0, 0.80, 0.90), b=rgb(0.90, 0.42, 0.62), rough=0.5), bone="hand_r", dens=0.8, name="bloom petal")
        self.add(tube(self.circle(g * [1, 0, 1] + Y * (g[1] - 0.12), 0.020, 0.020, 18)[:, [0, 1, 2]] * 0 + np.stack([g[0] + 0.019 * np.sin(np.linspace(0, 2 * np.pi, 19)), np.full(19, g[1] + 0.13), g[2] + 0.019 * np.cos(np.linspace(0, 2 * np.pi, 19))], 1), 0.006, 0.009, Y, 6), "steel", self.BRASS, bone="hand_r", dens=0.7, name="ring")
        self.held(first, g)


class Grumble(Folk):
    """The smith: a mole as wide as he is tall. Leather apron, brass goggles, shovel hands and the hammer he likes better than most people."""
    extra = EARS(0.18, 1.17, 0.0)
    IRIS = ([0.10, 0.05, 0.03], [0.32, 0.19, 0.12], [0.55, 0.36, 0.20])
    CORNER, HINGE = rgb(0.060, 1.030, 0.165), rgb(0, 1.040, 0.02)
    GLOW = [0.60, 0.27, 0.06]
    WIDE, LEG = 1.42, 0.62

    def build(self):
        nose = rgb(0, 1.125, 0.345)
        FUR, SOFT, PINK = rgb(0.25, 0.22, 0.31), rgb(0.43, 0.38, 0.48), rgb(0.98, 0.64, 0.60)

        def col(p):
            return blend(FUR, SOFT, smooth(0.02, 0.16, p[:, 2] + 0.45 * (1.08 - p[:, 1])))
        snout = lambda p: smooth(0.222, 0.246, p[:, 2] + 0.012 * (noise(f32(p * 90)) - 0.5))
        fur = dict(col=col, flow=flow_face(nose), long=0.65, bare=snout, skin=PINK, root=[0.70, 0.66, 0.74])
        c = Clay().ball((0, 1.120, -0.005), (0.200, 0.160, 0.175)).ball((0, 1.02, -0.01), (0.205, 0.105, 0.160), 0.06).ball((0.085, 1.065, 0.085), (0.085, 0.068, 0.080), 0.05, both=True)
        c.chain([(0, 1.085, 0.10), (0, 1.088, 0.22), (0, 1.110, 0.315)], [0.090, 0.056, 0.036], 0.05).limb((0, 1.0, -0.01), (0, 0.89, 0.0), 0.13, 0.088, 0.06).ball((0.080, 1.182, 0.110), (0.055, 0.024, 0.042), 0.03, turn(z=-12), both=True)
        c.ball((0.082, 1.140, 0.138), 0.029, 0.012, cut=True, both=True)
        c.limb((0, 1.005, 0.06), (0, 1.015, 0.195), 0.062, 0.038, 0.018)
        self.head(c, fur, mouth=(1.040, 1.066, 0.13), tris=9500)
        self.eyes((0.082, 1.140, 0.138), 0.027, fur, out=22, upper=30, lower=-40, tilt=-8)
        self.add(ball(nose, 0.036, 9, 16, (1.25, 0.95, 0.85)), "plain", dict(a=rgb(1.0, 0.62, 0.60), b=rgb(0.92, 0.46, 0.46), rough=0.28, deep=0.0008), "skin", "head", 1.5, "nose")
        for sx in (1, -1):
            self.add(ball(nose + rgb(sx * 0.016, 0.001, 0.0275), 0.0068, 5, 8, (1, 1.2, 0.5)), "plain", dict(a=rgb(0.35, 0.10, 0.12), b=rgb(0.30, 0.08, 0.10)), "skin", "head", 0.6, "nostril")
        self.brows([(0.036, 1.172, 0.165), (0.085, 1.192, 0.152), (0.140, 1.166, 0.095)], rgb(0.60, 0.55, 0.64), 0.014, n=8, long=0.060)
        # a moustache like a broom
        rng = self.rng
        for sx in (1, -1):
            for row in range(2):
                for i in range(7):
                    a = i / 6
                    r = rgb(sx * (0.008 + 0.050 * a), 1.052 - 0.006 * row + 0.004 * a, 0.258 - 0.055 * a - 0.012 * row)
                    q = self.locks([r], [rgb(sx * (0.35 + 0.9 * a), -0.85 + 0.35 * a, 0.18)], [rgb(sx * 0.3, 0.35, 1)], 0.105 + 0.02 * a, 0.0125, lambda p: np.tile(rgb(0.96, 0.94, 0.95) * (0.86 + 0.14 * row), (len(p), 1)), "head", n=8, sides=6, curl=0.10, drop=0.05, thick=0.6)[0]
                    self.faces(q)
        for sx, l in ((1, "l"), (-1, "r")):
            self.ear(sx, (0.180, 1.150, 0.0), (0.75, 0.55, -0.1), (0.45, 0, 1), 0.050, 0.030, dict(col=lambda p: np.tile(FUR * 1.2, (len(p), 1)), flow=lambda p: np.tile(Y, (len(p), 1)), long=0.6), dict(a=PINK, b=PINK * 0.75, rough=0.6), "ear_" + l)
        self.goggles()
        self.clothes(PINK)
        self.hammer()

    def goggles(self):
        t = np.linspace(0, 2 * np.pi, 41)
        a = np.stack([np.sin(t) * 0.176, 1.203 + 0.024 * np.cos(t), -0.004 + np.cos(t) * 0.154], 1)
        mid = rgb(0, 1.215, 0)
        o = unit((a - mid) * [1, 0.2, 1])
        self.add(tube(a, 0.015, 0.0045, o, 8), "hide", dict(a=rgb(0.48, 0.29, 0.16), b=rgb(0.28, 0.16, 0.09)), bone="head", dens=0.9, name="goggle strap")
        for sx in (1, -1):
            T = turn(y=sx * 20) @ turn(x=-26)
            C = rgb(sx * 0.066, 1.246, 0.146)
            for prof, look, m in (([(0.044, -0.030), (0.054, -0.026), (0.055, 0.012), (0.062, 0.014), (0.062, 0.026), (0.050, 0.028), (0.047, 0.018)], "steel", self.BRASS),):
                p = self.lathe(prof, rgb(0, 0, 0), 28)
                p.v = (p.v @ turn(x=90).T) @ T.T + C
                self.add(outwards(p, np.tile(C, (len(p.v), 1))), look, m, bone="head", dens=1.0, name="goggle")
            for k in range(6):
                w = k / 6 * 2 * np.pi
                self.add(ball(C + rgb(np.cos(w) * 0.056, np.sin(w) * 0.056, 0.027) @ T.T, 0.0045, 4, 7), "steel", self.BRASS, bone="head", dens=0.4, name="rivet")
            g = ball([0, 0, 0], 1.0, 8, 20, (0.048, 0.048, 0.014))
            g.v = (g.v + [0, 0, 0.016]) @ T.T + C
            self.put(g, "lamp", "glow", bone="head", name="goggle glass")
        self.bent([rgb(-0.020, 1.262, 0.176), rgb(0, 1.268, 0.180), rgb(0.020, 1.262, 0.176)], 0.008, "steel", self.BRASS, bone="head", n=6, up=Y)

    def clothes(self, PINK):
        J = self.F.J
        waist = 0.505
        RED = dict(a=rgb(0.84, 0.36, 0.22), b=rgb(0.56, 0.18, 0.13), print=check(0.050, rgb(0.42, 0.12, 0.12), rgb(0.98, 0.72, 0.40)))
        LEATHER, DARK = dict(a=rgb(0.66, 0.42, 0.23), b=rgb(0.38, 0.22, 0.12)), dict(a=rgb(0.42, 0.25, 0.14), b=rgb(0.22, 0.12, 0.07))
        top = self.shell("helper-tights", ARMS, 0.3, "fabric", RED, 0.014, 16, cutter(self, 0.935, waist - 0.06, 0.3), name="shirt")
        for l, sx in (("l", 1), ("r", -1)):
            rim, d = self.sleeve("fabric", dict(RED, print=check(0.050, rgb(0.42, 0.12, 0.12), rgb(0.98, 0.72, 0.40), on=(0.26, 0.55))), l, 0.098, 0.082, 0.98, start=-0.45, folds=5)
            for k in range(2):  # rolled up
                q = rim - d * 0.020 * k
                self.add(tube(self.smooth_loop(q + unit(q - q.mean(0)) * 0.003, 1), 0.012, 0.015, d, 8), "fabric", RED, bone={"arm_" + l: 0.6, "fore_" + l: 0.4}, dens=0.9, name="rolled sleeve")
        self.shell("helper-tights", ["hips", "spine", "leg_l", "leg_r", "shin_l", "shin_r"], 0.4, "fabric", dict(a=rgb(0.42, 0.45, 0.54), b=rgb(0.24, 0.26, 0.34), weave=0.0036, folds=lambda p, q: np.sin(p[:, 1] * 2 * np.pi / 0.035 + 6 * noise(f32(p * 14))) * np.exp(-((p[:, 1] - 0.17) / 0.06) ** 2)), 0.014, 12, lambda p: np.maximum(p.v[:, 1] - waist - 0.03, 0.10 - p.v[:, 1]), name="trousers")
        ring = self.ring(top, waist)
        edge = lambda p, q: smooth(0.86, 0.98, q[:, 0])
        self.drape(ring, lambda a: 0.150 + 0.05 * (np.abs(a) / 80) ** 3, 0.085, "hide", dict(LEATHER, edge=lambda p, q: np.clip(np.maximum((q[:, 0] - 0.88) / 0.12, (np.abs(q[:, 1] - 0.5) * 360 - 72) / 8), 0, 1)), pleats=5, amp=0.012, a0=-80, a1=80, off=0.014, cols=48, name="apron")

        def bib(p):
            x, y = np.abs(p.v[:, 0]), p.v[:, 1]
            return np.maximum(np.maximum(x - 0.105 - 0.35 * np.maximum(0.66 - y, 0), y - 0.815), np.where(p.v[:, 2] > 0.02, waist - 0.01 - y, 1.0))
        b = self.shell("helper-tights", ["hips", "spine", "chest", "clav_l", "clav_r", "neck"], 0.3, "hide", LEATHER, 0.024, 16, bib, name="bib")
        self.piping(b, 0.0055, "hide", DARK)
        for sx in (1, -1):
            self.strap([rgb(sx * 0.090, 0.790, self.front(b, 0.77) - 0.01), rgb(sx * 0.115, 0.90, 0.075), rgb(sx * 0.115, 0.945, -0.01), rgb(sx * 0.06, 0.80, -0.14), rgb(-sx * 0.075, 0.55, -0.150)], 0.018, "hide", DARK, top, lift=0.013)
            q = rgb(sx * 0.090, 0.795, 0)
            q[2] = self.front(b, 0.79) - 0.004
            self.add(ball(q, 0.013, 6, 12, (1, 1, 0.5)), "steel", self.BRASS, bone="chest", dens=0.8, name="button")
        out = unit((ring - [0, 0, ring[:, 2].mean()]) * [1, 0, 1])
        sec = [(-0.024, 0.014), (-0.022, 0.022), (0, 0.024), (0.022, 0.022), (0.024, 0.014)]
        self.add(outwards(grid(np.stack([ring + Y * y + out * o for y, o in sec])), np.tile([0, waist, 0], (5 * len(ring), 1))), "hide", DARK, bone={"hips": 0.6, "spine": 0.4}, name="belt")
        self.buckle(rgb(0, waist, ring[:, 2].max() + 0.027), 0.036, self.BRASS, {"hips": 0.6, "spine": 0.4})
        # tongs through the belt
        k = np.argmin(np.abs(ring[:, 0] - 0.19) + np.abs(ring[:, 2] - 0.06) * 0.7 + (ring[:, 2] < 0))
        h = ring[k] + out[k] * 0.034
        for s in (1, -1):
            self.bent([h + rgb(0, 0.055, 0), h + rgb(0.0, -0.03, s * 0.014), h + rgb(0.012, -0.13, s * 0.010), h + rgb(0.018, -0.18, s * 0.022), h + rgb(0.020, -0.215, s * 0.004)], [0.0055, 0.0055, 0.006, 0.007, 0.004], "steel", self.IRONM, bone={"hips": 1.0}, n=16, up=X, name="tongs")
        self.boots(0.150, "hide", dict(a=rgb(0.40, 0.26, 0.17), b=rgb(0.20, 0.12, 0.08)), dict(a=rgb(0.30, 0.24, 0.20), b=rgb(0.16, 0.12, 0.10)), dict(a=rgb(0.46, 0.30, 0.20), b=rgb(0.26, 0.16, 0.10)), r=0.011, inflate=0.016)
        # digging hands: broad, bare and clawed
        FURD = rgb(0.25, 0.22, 0.31)
        paw = self.paws(dict(col=lambda p: np.tile(FURD, (len(p), 1)), flow=lambda p: unit(p * [1, 0, 0] - Y * 0.8 + Z * 0.6), long=0.6, bare=lambda p: smooth(-0.02, 0.03, np.max([((p - J["hand_" + l]) @ unit(J["fing1_" + l] - J["hand_" + l])) for l in "lr"], 0)), skin=PINK), 0.0)
        paw.inflate(0.0055 * self.w(paw.W, *[b + l for b in ("hand_", "fing1_", "fing2_", "thumb1_", "thumb2_") for l in "lr"]).clip(0, 1))
        self.claws(paw, 0.046, 0.0115, dict(a=rgb(0.95, 0.90, 0.78), b=rgb(0.72, 0.62, 0.48), rough=0.35))

    def hammer(self):
        g = self.grip()
        self.bent([g + rgb(0, 0.0, -0.10), g, g + rgb(0, -0.01, 0.30)], [0.013, 0.015, 0.014], "bark", dict(a=rgb(0.80, 0.58, 0.34), b=rgb(0.50, 0.32, 0.18), along=[0, 0, 1.0]), 10, "hand_r", n=16, up=Y, name="handle")
        self.bent([g + rgb(0, 0.0, -0.105), g + rgb(0, 0, -0.085)], 0.0185, "steel", self.BRASS, 10, "hand_r", up=Y, name="cap")
        for k in range(5):
            self.bent([g + rgb(0, 0.0, -0.055 + 0.022 * k), g + rgb(0, 0, -0.037 + 0.022 * k)], 0.0170, "hide", dict(a=rgb(0.42, 0.25, 0.14), b=rgb(0.22, 0.12, 0.07)), 10, "hand_r", up=Y, name="wrap")
        h = g + rgb(0, -0.012, 0.285)
        q = np.linspace(0, 2 * np.pi, 33)
        sq = lambda r: np.stack([np.sign(np.sin(q)) * np.abs(np.sin(q)) ** 0.45, np.sign(np.cos(q)) * np.abs(np.cos(q)) ** 0.45], 1) * r
        rows = [(-0.100, 0.002), (-0.100, 0.040), (-0.094, 0.046), (-0.060, 0.046), (-0.052, 0.038), (0.030, 0.038), (0.038, 0.045), (0.070, 0.045), (0.078, 0.039), (0.078, 0.002)]
        P = np.stack([np.stack([h[0] + sq(r)[:, 0], np.full(33, h[1] + y), h[2] + sq(r)[:, 1]], 1) for y, r in rows])
        self.add(outwards(grid(P), h), "steel", dict(a=rgb(0.56, 0.58, 0.63), b=rgb(0.22, 0.23, 0.28)), bone="hand_r", dens=1.1, name="hammer head")
        for y in (-0.066, 0.044):
            self.add(tube(np.stack([h[0] + sq(0.0465)[:, 0], np.full(33, h[1] + y + 0.002), h[2] + sq(0.0465)[:, 1]], 1), 0.004, 0.004, Y, 6), "steel", self.BRASS, bone="hand_r", dens=0.6, name="band")


class Nib(Folk):
    """The mouse child who is always hiding somewhere: ears bigger than its head, a red scarf, a satchel and a paper crown."""
    extra = EARS(0.115, 1.225, 0.0) + [("tail1", "hips", (0, 0.43, -0.10)), ("tail2", "tail1", (0, 0.27, -0.25)), ("tail3", "tail2", (0, 0.24, -0.42))]
    IRIS = ([0.16, 0.07, 0.03], [0.50, 0.28, 0.13], [0.80, 0.52, 0.24])
    CORNER, HINGE = rgb(0.040, 1.052, 0.155), rgb(0, 1.050, 0.02)
    WIDE, LEG, SCALE = 1.10, 0.66, 0.90

    def build(self):
        nose = rgb(0, 1.118, 0.246)
        FUR, BELLY, PINK = rgb(0.80, 0.62, 0.44), rgb(1.0, 0.95, 0.86), rgb(1.0, 0.68, 0.66)

        def col(p):
            c = blend(FUR, BELLY, smooth(0.015, -0.030, p[:, 1] - 1.088 + 0.35 * np.maximum(np.abs(p[:, 0]) - 0.06, 0)) * smooth(-0.04, 0.04, p[:, 2]))
            c = blend(c, FUR * 0.72, 0.7 * np.exp(-(p[:, 0] / 0.030) ** 2) * smooth(1.15, 1.24, p[:, 1]))
            return blend(c, [1.0, 0.60, 0.54], 0.55 * np.exp(-((np.abs(p[:, 0]) - 0.112) ** 2 + (p[:, 1] - 1.080) ** 2) / 0.024 ** 2) * (p[:, 2] > 0.02))
        fur = dict(col=col, flow=flow_face(nose), long=0.85)
        c = Clay().ball((0, 1.140, 0.0), (0.180, 0.160, 0.165)).ball((0.082, 1.075, 0.070), (0.080, 0.062, 0.075), 0.05, both=True).limb((0, 1.095, 0.08), (0, 1.106, 0.215), 0.080, 0.034, 0.05)
        c.limb((0, 1.03, -0.01), (0, 0.89, 0.0), 0.080, 0.060, 0.06).ball((0.030, 1.076, 0.175), (0.034, 0.026, 0.036), 0.018, both=True).ball((0.082, 1.155, 0.118), 0.046, 0.012, cut=True, both=True)
        c.limb((0, 1.036, 0.055), (0, 1.040, 0.172), 0.050, 0.023, 0.018)
        self.head(c, fur, mouth=(1.056, 1.080, 0.12))
        self.eyes((0.082, 1.155, 0.118), 0.0435, fur, out=24, upper=46, lower=-52, tilt=4)
        self.add(ball(nose, 0.022, 8, 14, (1.20, 0.88, 0.9)), "plain", dict(a=rgb(1.0, 0.62, 0.62), b=rgb(0.90, 0.42, 0.44), rough=0.2), "skin", "head", 1.5, "nose")
        self.brows([(0.044, 1.218, 0.132), (0.082, 1.230, 0.118), (0.116, 1.212, 0.085)], rgb(0.50, 0.32, 0.20), 0.0065, long=0.030)
        self.whiskers((0.052, 1.080, 0.185), 3, 0.15)
        for sx in (1, -1):  # front teeth
            t = ball(rgb(sx * 0.0085, 1.052, 0.196), 1.0, 6, 10, (0.0085, 0.016, 0.005))
            self.faces(self.add(t, "plain", dict(a=rgb(1.0, 0.99, 0.94), b=rgb(0.96, 0.93, 0.84), rough=0.2), "skin", "head", 1.0, "tooth"))
        for sx, l in ((1, "l"), (-1, "r")):
            self.ear(sx, (0.092, 1.218, -0.005), (0.72, 0.80, -0.12), (0.12, -0.1, 1), 0.235, 0.112, dict(col=lambda p: np.tile(FUR, (len(p), 1)), flow=lambda p: unit(p - rgb(0, 1.2, 0)), long=0.7), dict(col=lambda p: np.tile(FUR, (len(p), 1)), flow=lambda p: unit(p - rgb(0, 1.2, 0)), long=0.5, bare=lambda p, sx=sx: 1 - smooth(0.088, 0.100, np.linalg.norm((p - rgb(sx * 0.175, 1.312, -0.02)) * [1, 1, 0], axis=1) + 0.010 * noise(f32(p * 60))), skin=PINK), "ear_" + l, cup=0.24, thick=0.016, n=18, k=14)
        self.locks([rgb(x, 1.292, 0.03) for x in (-0.014, 0.0, 0.016)], [rgb(-0.3, 1, 0.3), rgb(0.1, 1, 0.45), rgb(0.5, 0.9, 0.2)], [Z] * 3, 0.055, 0.011, lambda p: np.tile(FUR * 0.92, (len(p), 1)), "head", n=7, curl=0.25)
        self.clothes(FUR)
        self.crown()

    def clothes(self, FUR):
        J = self.F.J
        waist = 0.520
        BLUE = dict(a=rgb(0.46, 0.74, 0.86), b=rgb(0.26, 0.52, 0.68), print=stripes((0, 1, 0), 0.046, 0.42, rgb(0.93, 0.95, 0.92)))
        top = self.shell("helper-tights", ARMS, 0.3, "fabric", BLUE, 0.013, 14, cutter(self, 0.930, 0.450, 0.3), name="shirt")
        for l, sx in (("l", 1), ("r", -1)):
            rim, d = self.sleeve("fabric", BLUE, l, 0.066, 0.058, 1.25, start=-0.35)
            self.add(tube(self.smooth_loop(rim, 1), 0.0075, 0.0075, d, 7), "fabric", dict(a=rgb(0.93, 0.95, 0.92), b=rgb(0.80, 0.84, 0.84)), bone="fore_" + l, dens=0.7, name="cuff")
        PLUM = dict(a=rgb(0.58, 0.48, 0.70), b=rgb(0.36, 0.28, 0.48), weave=0.0034)
        sh = self.shell("helper-tights", ["hips", "spine", "leg_l", "leg_r", "shin_l", "shin_r"], 0.4, "fabric", PLUM, 0.019, 14, lambda p: np.maximum(p.v[:, 1] - waist, 0.205 - p.v[:, 1]), name="shorts")
        self.piping(sh, 0.0075, "fabric", PLUM)
        for sx, y, z in ((1, 0.30, 0.085),):  # a patch
            pass
        legs = self.shell("body", ["leg_l", "leg_r", "shin_l", "shin_r", "foot_l", "foot_r"], 0.4, "fur", dict(col=lambda p: np.tile(FUR, (len(p), 1)), flow=lambda p: np.tile(-Y + 0.2 * Z, (len(p), 1)), long=0.6), 0.003, 3, lambda p: p.v[:, 1] - 0.26, hem=0)
        self.parts[-1].tex = "skin"
        self.boots(0.075, "hide", dict(a=rgb(0.80, 0.52, 0.28), b=rgb(0.52, 0.30, 0.15)), dict(a=rgb(0.95, 0.90, 0.80), b=rgb(0.78, 0.72, 0.62)), dict(a=rgb(0.92, 0.30, 0.24), b=rgb(0.68, 0.17, 0.15)), r=0.011)
        self.paws(dict(col=lambda p: np.tile(FUR, (len(p), 1)), flow=lambda p: unit(p * [1, 0, 0] - Y * 0.8 + Z * 0.6), long=0.6), 0.1)
        # the scarf: two turns and two long ends
        RED = dict(a=rgb(0.95, 0.30, 0.24), b=rgb(0.98, 0.86, 0.72), rows=70, cols=9)
        t = np.linspace(np.pi, 3 * np.pi, 41)
        for y, r, w in ((0.930, 0.112, 0.034), (0.968, 0.104, 0.032)):
            c = np.stack([np.sin(t) * r * 1.08, y + 0.010 * np.sin(2 * t + y * 40), np.cos(t) * r - 0.008], 1)
            p = tube(c, w, 0.021, unit(c - [0, y, 0]), 14, shape=lambda a: 1 + 0.05 * np.sin(a * 6))
            self.add(p, "knit", RED, bone={"chest": 0.5, "neck": 0.5}, dens=1.0, name="scarf")
        for sx, L, z in ((-1, 0.30, -0.115), (-0.35, 0.24, -0.125)):
            c = spline([rgb(sx * 0.060, 0.945, z + 0.01), rgb(sx * 0.085, 0.90, z - 0.030), rgb(sx * 0.10, 0.80, z - 0.045), rgb(sx * 0.12, 0.93 - L, z - 0.040)], 16)
            s = np.linspace(0, 1, 16)
            p = tube(c, 0.034 * (0.75 + 0.25 * s), 0.009, -Z, 12)
            self.add(p, "knit", dict(RED, rows=36, cols=9, band=lambda q: ((q[:, 0] > 0.78) & (q[:, 0] < 0.86)) | (q[:, 0] > 0.92)), bone={"chest": 1.0}, dens=1.0, name="scarf end")
            for x in np.linspace(-0.028, 0.028, 6):
                self.locks([c[-1] + rgb(x, 0.004, 0)], [-Y], [-Z], 0.030, 0.0048, lambda p: np.tile([0.98, 0.84, 0.70], (len(p), 1)), "chest", n=4, jitter=0.08, thick=0.8)
        # satchel at the left hip
        BAG, STR = dict(a=rgb(0.76, 0.50, 0.28), b=rgb(0.48, 0.28, 0.15)), dict(a=rgb(0.56, 0.35, 0.19), b=rgb(0.34, 0.20, 0.11))
        q = np.linspace(0, 2 * np.pi, 33)
        c = rgb(0.168, 0.420, 0.0)
        bx = lambda x, h, w, dy=0: np.stack([np.full(33, c[0] + x), c[1] + dy + np.sign(np.cos(q)) * np.abs(np.cos(q)) ** 0.4 * h, c[2] + np.sign(np.sin(q)) * np.abs(np.sin(q)) ** 0.4 * w], 1)
        self.add(outwards(grid(np.stack([bx(-0.022, 0.002, 0.002), bx(-0.022, 0.050, 0.066), bx(-0.016, 0.056, 0.072), bx(0.016, 0.056, 0.072), bx(0.024, 0.050, 0.066), bx(0.026, 0.002, 0.002)])), c), "hide", BAG, bone={"hips": 0.8, "leg_l": 0.2}, name="satchel")
        fl = np.stack([np.stack([np.full(13, c[0] + x), np.full(13, c[1] + y) - 0.012 * (k > 3) * (1 - np.linspace(-1, 1, 13) ** 2), c[2] + np.linspace(-w, w, 13)], 1) for k, (x, y, w) in enumerate(((-0.020, 0.060, 0.074), (0.0, 0.064, 0.076), (0.022, 0.060, 0.076), (0.033, 0.046, 0.076), (0.036, 0.010, 0.074), (0.034, -0.010, 0.066)))])
        self.add(outwards(grid(fl), c), "hide", dict(BAG, edge=lambda p, q: np.clip(np.maximum((q[:, 0] - 0.80) / 0.2, (np.abs(q[:, 1] - 0.5) - 0.42) / 0.08), 0, 1)), bone={"hips": 0.8, "leg_l": 0.2}, name="flap")
        self.add(ball(c + rgb(0.038, -0.012, 0), 0.011, 6, 12, (0.5, 1, 1)), "steel", self.BRASS, bone={"hips": 0.8, "leg_l": 0.2}, dens=0.7, name="button")
        for z in (1, -1):
            self.strap([rgb(0.150, 0.485, z * 0.055), rgb(0.080, 0.70, z * 0.105), rgb(-0.02, 0.83, z * 0.108), rgb(-0.090, 0.925, z * 0.045), rgb(-0.092, 0.945, 0)], 0.0095, "hide", STR, top, lift=0.008)
        pts = [rgb(0, 0.43, -0.095), rgb(0, 0.33, -0.20), rgb(0.02, 0.22, -0.34), rgb(0.05, 0.27, -0.50), rgb(0.02, 0.42, -0.58), rgb(-0.03, 0.46, -0.54)]
        self.tail(pts, [0.019, 0.016, 0.013, 0.010, 0.007, 0.004], dict(col=lambda p: np.tile([1.0, 0.70, 0.67], (len(p), 1)), flow=lambda p: np.tile(-Z, (len(p), 1)), bare=lambda p: np.ones(len(p)), skin=rgb(1.0, 0.70, 0.67)), n=30, sides=10)

    def crown(self):
        n = 56
        t = np.linspace(0, 2 * np.pi, n + 1)
        T = turn(x=-6, z=-9)
        c = rgb(-0.016, 1.262, 0.004)
        pt = 0.062 * np.abs(((t / (2 * np.pi) * 7) % 1) * 2 - 1)
        rows = [np.stack([np.sin(t) * r, 0 * t + y + pt * k, np.cos(t) * r], 1) for r, y, k in ((0.100, 0.0, 0), (0.103, 0.025, 0.2), (0.107, 0.045, 1.0), (0.1045, 0.045, 1.0), (0.099, 0.025, 0.2), (0.096, 0.0, 0))]
        p = grid(np.stack(rows) @ T.T + c)
        self.add(outwards(p, np.tile(c, (len(p.v), 1))), "fabric", dict(a=rgb(1.0, 0.86, 0.42), b=rgb(0.94, 0.72, 0.28), weave=0.0060, trim=(rgb(0.92, 0.34, 0.28), lambda p, q: smooth(0.10, 0.12, q[:, 0]) * smooth(0.20, 0.18, q[:, 0])), rough=0.8), bone="head", dens=1.2, name="crown")


class Pearl(Folk):
    """The fisher, who knows everybody's business: an otter in a yellow oilskin coat, with a float in her hat and a landing net."""
    extra = EARS(0.150, 1.18, -0.01) + [("tail1", "hips", (0, 0.42, -0.10)), ("tail2", "tail1", (0, 0.27, -0.26)), ("tail3", "tail2", (0, 0.17, -0.44))]
    IRIS = ([0.05, 0.12, 0.18], [0.22, 0.44, 0.56], [0.60, 0.76, 0.72])
    CORNER, HINGE = rgb(0.062, 1.048, 0.130), rgb(0, 1.050, 0.0)
    WIDE = 1.16

    def build(self):
        nose = rgb(0, 1.118, 0.196)
        FUR, CREAM = rgb(0.56, 0.37, 0.23), rgb(1.0, 0.90, 0.72)

        def col(p):
            y = 1.092 + 0.012 * smooth(0.10, 0.18, p[:, 2]) - 0.25 * np.maximum(np.abs(p[:, 0]) - 0.09, 0)
            return blend(FUR, CREAM, smooth(0.014, -0.016, p[:, 1] - y) * smooth(-0.06, 0.02, p[:, 2]))
        fur = dict(col=col, flow=flow_face(nose), long=0.85)
        c = Clay().ball((0, 1.135, -0.010), (0.172, 0.138, 0.160)).ball((0.078, 1.080, 0.050), (0.082, 0.062, 0.080), 0.05, both=True).ball((0, 1.090, 0.110), (0.088, 0.056, 0.076), 0.05)
        c.ball((0.040, 1.084, 0.150), (0.046, 0.036, 0.040), 0.018, both=True).limb((0, 1.03, -0.01), (0, 0.89, 0.0), 0.105, 0.074, 0.07).ball((0.079, 1.148, 0.112), 0.0395, 0.012, cut=True, both=True)
        c.limb((0, 1.026, 0.030), (0, 1.030, 0.120), 0.052, 0.038, 0.018)
        self.head(c, fur, mouth=(1.049, 1.076, 0.105))
        self.eyes((0.079, 1.148, 0.112), 0.0370, fur, out=24, upper=50, lower=-46, tilt=6, lash=0.24)
        self.add(ball(nose, 0.034, 8, 16, (1.25, 0.72, 0.62)), "plain", self.NOSE, "skin", "head", 1.5, "nose")
        self.brows([(0.042, 1.200, 0.128), (0.080, 1.210, 0.116), (0.114, 1.192, 0.084)], rgb(0.34, 0.20, 0.12), 0.0065, long=0.032)
        self.whiskers((0.066, 1.086, 0.166), 4, 0.17, droop=0.35)
        for sx in (1, -1):  # freckles the whiskers grow from
            for i in range(5):
                self.faces(self.add(ball(rgb(sx * (0.050 + 0.011 * (i % 3)), 1.094 - 0.010 * (i // 2), 0.1855 - 0.005 * (i % 3)), 0.0022, 3, 6), "plain", dict(a=rgb(0.36, 0.22, 0.15), b=rgb(0.36, 0.22, 0.15)), "skin", "head", 0.3, "freckle"))
        for sx, l in ((1, "l"), (-1, "r")):
            self.ear(sx, (0.146, 1.158, -0.005), (0.85, 0.35, -0.1), (0.35, 0, 1), 0.052, 0.034, dict(col=lambda p: np.tile(FUR, (len(p), 1)), flow=lambda p: np.tile(Y, (len(p), 1)), long=0.6), dict(a=rgb(0.74, 0.52, 0.42), b=rgb(0.46, 0.29, 0.22), rough=0.7), "ear_" + l)
        self.clothes(FUR)
        self.hat()
        self.net()

    def clothes(self, FUR):
        waist = 0.555
        COAT, DEEP = rgb(1.0, 0.80, 0.22), rgb(0.82, 0.55, 0.10)
        coat = dict(a=COAT, b=DEEP)
        W, B = rgb(0.93, 0.95, 0.94), rgb(0.26, 0.46, 0.62)
        self.shell("helper-tights", ["hips", "spine", "chest", "clav_l", "clav_r", "neck"], 0.3, "fabric", dict(a=W, b=W * 0.86, weave=0.005, print=stripes((0, 1, 0), 0.040, 0.5, B)), 0.010, 12, lambda p: np.maximum(p.v[:, 1] - 0.955, 0.42 - p.v[:, 1]), name="jumper")
        rib = self.ring(self.parts[-1], 0.950) if False else None
        gap = lambda v: 0.022 + 0.055 * smooth(0.72, 0.95, v[:, 1])

        def cut(p):
            s = cutter(self, 0.958, waist - 0.05, 0.35)(p)
            return np.maximum(s, np.where(p.v[:, 2] > 0.02, gap(p.v) - np.abs(p.v[:, 0]), -1))
        top = self.shell("helper-tights", ARMS, 0.3, "oilskin", dict(coat, seam=lambda p, q: bump(np.abs(p[:, 0]), 0.105, 0.0025)), 0.024, 18, cut, name="coat")
        self.piping(top, 0.0050, "oilskin", dict(a=DEEP, b=DEEP * 0.75), points=70)
        full = self.cut("helper-tights", lambda p: self.w(p.W, *ARMS[:4]) > 0.3, "x").relax(18, 0.5).inflate(0.024)
        ring = self.ring(full, waist)
        self.drape(ring, 0.235, 0.115, "oilskin", dict(coat, seam=lambda p, q: bump(q[:, 0], 0.93, 0.008) + bump(np.abs(q[:, 1] - 0.5), 0.30, 0.004), folds=lambda p, q: np.sin(q[:, 1] * 2 * np.pi * 8) * q[:, 0] * 0.5), pleats=8, amp=0.010, a0=9, a1=351, cols=90, name="coat tails")
        out = unit((ring - [0, 0, ring[:, 2].mean()]) * [1, 0, 1])
        k = np.degrees(np.arctan2(ring[:, 0], ring[:, 2] - ring[:, 2].mean()))
        bk = ring[np.abs(k) > 95]
        bk = bk[np.argsort(-(np.degrees(np.arctan2(bk[:, 0], -(bk[:, 2] - ring[:, 2].mean())))))]
        self.add(tube(bk - Z * 0.008, 0.020, 0.005, -Z, 8), "oilskin", dict(a=DEEP * 1.1, b=DEEP * 0.8), bone={"hips": 0.6, "spine": 0.4}, name="half belt")
        TRIM = dict(a=rgb(0.96, 0.94, 0.88), b=rgb(0.80, 0.76, 0.68), rough=0.25)
        for sx in (1, -1):
            for i in range(4):
                y = 0.835 - 0.085 * i
                m = top.v[(np.abs(top.v[:, 1] - y) < 0.02) & (np.abs(top.v[:, 0] - sx * (gap(rgb(0, y, 0)[None])[0] + 0.020)) < 0.02) & (top.v[:, 2] > 0)]
                if len(m):
                    self.add(ball(rgb(sx * (gap(rgb(0, y, 0)[None])[0] + 0.022), y, m[:, 2].max() + 0.004), 0.0105, 6, 12, (1, 1, 0.45)), "plain", TRIM, bone={"chest": 1.0} if y > 0.68 else {"spine": 0.6, "hips": 0.4}, dens=0.8, name="button")
            # collar wings
            r = rgb(sx * 0.050, 0.955, 0.085)
            p = self.petal(r + rgb(0, 0.012, -0.01), rgb(sx * 0.75, -0.75, 0.35), rgb(sx * 0.3, 0.6, 1), 0.105, 0.040, curl=-0.25, cup=0.15, n=9, m=6, stem=0.8)
            self.add(p, "oilskin", dict(a=DEEP * 1.15, b=DEEP * 0.85), bone={"chest": 0.9, "neck": 0.1}, name="collar")
        t = np.linspace(np.radians(35), np.radians(325), 33)
        P = np.stack([np.stack([np.sin(t) * r, 0 * t + y, np.cos(t) * r - 0.010], 1) for r, y in ((0.105, 0.945), (0.120, 0.985), (0.132, 0.985), (0.150, 0.935), (0.142, 0.930))])
        self.add(outwards(grid(P), np.tile([0, 0.93, 0], (5 * 33, 1))), "oilskin", dict(a=DEEP * 1.15, b=DEEP * 0.85), bone={"chest": 0.8, "neck": 0.2}, name="collar")
        for l, sx in (("l", 1), ("r", -1)):
            rim, d = self.sleeve("oilskin", coat, l, 0.078, 0.066, 1.66, start=-0.35, folds=4)
            for k in range(2):
                q = rim - d * 0.024 * k
                self.add(tube(self.smooth_loop(q + unit(q - q.mean(0)) * 0.004, 1), 0.012, 0.016, d, 8), "oilskin", dict(a=DEEP * 1.1, b=DEEP * 0.8), bone="fore_" + l, dens=0.8, name="cuff")
            # pockets
            a = np.radians(52) * sx
            o = rgb(np.sin(a), 0, np.cos(a))
            kk = np.argmax(ring @ o)
            c = ring[kk] + rgb(0, -0.115, 0) + o * 0.062
            u = np.cross(Y, o)
            g = np.stack([np.stack([c + u * x + Y * y + o * (0.010 - 0.35 * (x * x) * 6 + (0.22 * (0.045 - y))) for x in np.linspace(-0.050, 0.050, 9)]) for y in (0.050, 0.035, 0.0, -0.040, -0.050)])
            self.add(outwards(grid(g), np.tile([0, c[1], 0], (45, 1))).hem(0.012), "oilskin", dict(a=COAT * 0.97, b=DEEP), bone={"hips": 0.45, "leg_" + l: 0.55}, name="pocket")
        self.shell("helper-tights", ["hips", "leg_l", "leg_r", "shin_l", "shin_r"], 0.4, "fabric", dict(a=rgb(0.36, 0.44, 0.52), b=rgb(0.20, 0.26, 0.34)), 0.006, 6, lambda p: np.maximum(p.v[:, 1] - waist, 0.12 - p.v[:, 1]), name="trousers")
        self.boots(0.205, "oilskin", dict(a=rgb(0.30, 0.54, 0.52), b=rgb(0.14, 0.32, 0.33)), dict(a=rgb(0.90, 0.84, 0.70), b=rgb(0.68, 0.60, 0.46)), dict(a=rgb(0.92, 0.86, 0.72), b=rgb(0.76, 0.68, 0.52)), r=0.010, inflate=0.017)
        self.paws(dict(col=lambda p: np.tile(FUR, (len(p), 1)), flow=lambda p: unit(p * [1, 0, 0] - Y * 0.8 + Z * 0.6), long=0.7), 0.3)
        self.tail([rgb(0, 0.43, -0.06), rgb(0, 0.33, -0.20), rgb(0.01, 0.20, -0.36), rgb(0.03, 0.12, -0.54), rgb(0.06, 0.13, -0.70)], [0.070, 0.062, 0.050, 0.034, 0.012], dict(col=lambda p: blend(FUR, FUR * 0.62, smooth(-0.3, -0.7, p[:, 2])), flow=lambda p: np.tile(-Z - 0.4 * Y, (len(p), 1)), long=1.0), n=24, sides=16, flat=0.82)

    def hat(self):
        T = turn(x=-7)
        prof = np.array([(0.001, 0.128), (0.05, 0.124), (0.100, 0.104), (0.136, 0.066), (0.150, 0.022), (0.154, 0.002), (0.172, -0.010), (0.200, -0.024), (0.222, -0.040), (0.224, -0.046), (0.198, -0.034), (0.165, -0.016), (0.150, -0.006)])
        c = rgb(0, 1.205, -0.015)
        s = np.linspace(0, len(prof) - 1, 24)
        P = np.stack([np.interp(s, np.arange(len(prof)), prof[:, i]) for i in (0, 1)], 1)

        def wob(r, a):  # longer behind, turned up in front
            k = smooth(0.155, 0.225, r)
            b = smooth(0.2, -1.0, np.cos(a))
            f = smooth(0.4, 1.0, np.cos(a))
            return np.stack([k * 0.0 * a, k * (-0.050 * b + 0.042 * f), k * (-0.045 * b - 0.012 * f)], -1)
        self.add(self.lathe(P, c, 48, wob, (1.04, 1.02), T), "oilskin", dict(a=rgb(1.0, 0.80, 0.22), b=rgb(0.82, 0.55, 0.10), seam=lambda p, q: bump((q[:, 1] * 6 + 0.5) % 1, 0.5, 0.012) * (q[:, 0] < 0.40) + bump(q[:, 0], 0.62, 0.006)), bone="head", dens=1.1, name="hat")
        t = np.linspace(0, 2 * np.pi, 41)
        band = np.stack([np.sin(t) * 0.158, 0 * t + 0.014, np.cos(t) * 0.155], 1) @ T.T + c
        self.add(tube(band, 0.0095, 0.004, unit(band - c), 8), "hide", dict(a=rgb(0.48, 0.32, 0.20), b=rgb(0.28, 0.18, 0.11)), bone="head", dens=0.8, name="hat band")
        f = c + rgb(0.116, 0.040, 0.112) @ T.T
        o = unit(rgb(0.7, 0.25, 0.7))
        self.add(ball(f + o * 0.014, 0.024, 8, 14, (1, 1.15, 1)), "plain", dict(a=rgb(0.94, 0.26, 0.20), b=rgb(1.0, 0.97, 0.92), rough=0.18), bone="head", dens=0.9, name="float")
        self.bent([f + o * 0.014 - Y * 0.055, f + o * 0.014 + Y * 0.062], [0.0035, 0.0022], "plain", dict(a=rgb(0.98, 0.95, 0.88), b=rgb(0.90, 0.85, 0.75)), 6, "head", up=Z, name="float")
        self.locks([f + o * 0.004 + rgb(-0.02, 0, 0.02)] * 3, [rgb(-0.6, 0.9, 0.2), rgb(-0.9, 0.7, 0.2), rgb(-0.4, 1.0, 0.0)], [o] * 3, 0.085, 0.011, lambda p: np.tile([0.55, 0.78, 0.86], (len(p), 1)), "head", n=7, curl=0.1)

    def net(self):
        g, first = self.grip(), len(self.parts)
        ASH = dict(a=rgb(0.84, 0.64, 0.40), b=rgb(0.52, 0.36, 0.20))
        t = np.linspace(-0.82, 0.52, 18)
        self.bent(g + np.stack([0.004 * np.sin(t * 9), t, 0.004 * np.cos(t * 7)], 1), 0.0125, "bark", ASH, 9, "hand_r", up=Z, name="pole")
        c = g + rgb(0, 0.70, 0)
        a = np.linspace(0, 2 * np.pi, 37)
        R, H = 0.145, 0.175
        hoop = np.stack([c[0] + np.sin(a) * R * (1 - 0.22 * (np.cos(a) > 0) * np.cos(a)) , c[1] - np.cos(a) * H, 0 * a + c[2]], 1)
        self.add(tube(hoop, 0.0088, 0.0088, Z, 8), "bark", ASH, bone="hand_r", dens=0.8, name="hoop")
        self.bent([g + rgb(0, 0.49, 0), g + rgb(0, 0.545, 0)], 0.0165, "steel", self.BRASS, 10, "hand_r", up=Z, name="collar ring")
        # the net bag, knotted cords sagging behind
        CORD = dict(a=rgb(0.95, 0.91, 0.78), b=rgb(0.78, 0.72, 0.58))
        n, m = 18, 7

        def at(u, v):
            w = 2 * np.pi * u
            k = (1 - v) ** 0.62
            return np.stack([c[0] + np.sin(w) * R * 0.97 * k, c[1] - np.cos(w) * H * 0.97 * k - 0.075 * v, c[2] - 0.20 * v ** 0.8], -1)
        for i in range(n):
            for s in (1, -1):
                v = np.linspace(0, 0.94, 12)
                self.bent(at(i / n + s * v * 0.22, v), 0.0019, "plain", CORD, 4, "hand_r", dens=0.3, name="net")
        self.held(first, g)

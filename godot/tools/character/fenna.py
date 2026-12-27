"""Fenna, remade from the free MakeHuman body: copper hair, leaf sprig, blue leaf-cut tunic with gold, laced boots, lantern charm and
dragonfly wings. The design is our own; only the bare body underneath is free data (see ASSET_SOURCES.md)."""
import numpy as np
from scipy.ndimage import gaussian_filter1d

import shapes
from figure import Figure
from person import Person
from forge import Skin, Part, ball, frames, grid, outwards, smooth, spline, tube, unit

Y = np.array([0, 1.0, 0])
EXTRA = [("hair_l1", "head", (0.085, 1.33, 0.04)), ("hair_l2", "hair_l1", (0.100, 1.23, 0.05)), ("hair_r1", "head", (-0.085, 1.33, 0.04)), ("hair_r2", "hair_r1", (-0.100, 1.23, 0.05)),
         ("hair_b1", "head", (0, 1.32, -0.065)), ("hair_b2", "hair_b1", (0, 1.22, -0.085)), ("sprig", "head", (0.088, 1.385, 0.03)), ("lantern", "hips", (-0.135, 0.80, 0.03)),
         ("wing_l", "chest", (0.03, 1.07, -0.075)), ("wing_r", "chest", (-0.03, 1.07, -0.075)), ("wing2_l", "chest", (0.028, 1.02, -0.07)), ("wing2_r", "chest", (-0.028, 1.02, -0.07))]


HAIRLINE = ([0, 30, 55, 75, 95, 130, 180], [0.076, 0.072, 0.052, 0.022, -0.004, -0.060, -0.072])  # round the head, metres above its middle


K = 0.77  # her head against the larger one of the first remake, for which the hair was measured


class Fenna(Person):
    k = K

    HAIR = ([0.30, 0.085, 0.035], [0.72, 0.29, 0.10], [0.98, 0.60, 0.27])

    def __init__(self, more={}, outfit="leaf"):
        shape = dict(shapes.FENNA)
        for k, v in more.items():
            shape[k] = shape.get(k, 0) + v
        self.F = F = Figure(shape, extra=EXTRA, **shapes.FENNA_FORM)
        self.shapes = {}
        self.parts = []
        self.B = F.bones
        body = F.H.span("body")
        self.skin = Skin(F.v[body], F.W[body])
        self.rng = np.random.default_rng(5)
        if more:  # only the face, for an expression
            self.face()
            return
        self.body()
        self.clothes()
        self.skirt()
        self.boots()
        self.arms()
        self.face()
        self.hair()
        self.wings()
        if outfit != "leaf":
            import outfits
            outfits.dress(self, outfit)

    # ---- helpers ----
    def body(self):
        F = self.F
        J = F.J
        skirt_ = lambda v: v[:, 1]

        def bare(p):
            W, v = p.W, p.v
            head = self.w(W, "head", "neck") > 0.45
            a = np.abs(v[:, 0])
            top = (v[:, 1] > np.where(v[:, 2] > J["neck"][2] + 0.01, J["chest"][1] + 0.105 + 1.0 * a, J["neck"][1] - 0.06)) & (a < 0.10)
            arm = np.zeros(len(v), bool)
            for s in "lr":
                arm |= (self.w(W, "arm_" + s) > 0.5) & (self.along(v, "arm_" + s, "fore_" + s) > 0.24)
                arm |= (self.w(W, "fore_" + s) > 0.4) & (self.along(v, "fore_" + s, "hand_" + s) < 0.30)
                arm |= self.w(W, "hand_" + s, "fing1_" + s, "fing2_" + s, "thumb1_" + s, "thumb2_" + s) > 0.35
            return head | top | arm
        p = self.cut("body", bare, "skin")
        self.put(self.close_up(p), "skin", "skin", dens=1.0)
        p = self.parts[-1]
        # what lies inside the mouth
        m = F.mouth()
        near = np.where((np.abs(p.v[:, 0]) < 0.05) & (np.abs(p.v[:, 1] - m[1]) < 0.05) & (p.v[:, 2] > m[2] - 0.13) & (self.w(p.W, "head") > 0.9))[0]
        p.deep = np.zeros(len(p.v), bool)
        for i in near:
            p.deep[i] = p.v[i, 2] < F.depth(p.v[i, 0] + 1e-4, p.v[i, 1] + 1e-4) - 0.006 and p.v[i, 1] > m[1] - 0.035

    def close_up(self, p):
        """Leaves out the scalp that the hair hides, and gives the face a larger chart of its own."""
        self.scalp()
        d = p.v - self.mid
        az = np.degrees(np.abs(np.arctan2(d[:, 0], d[:, 2])))
        head = self.w(p.W, "head") > 0.9
        hid = head & (d[:, 1] > np.interp(az, *HAIRLINE) + 0.027) & (np.abs(p.v[:, 0]) < 0.081)
        p = p.take(~hid[p.f].all(1))
        d = p.v - self.mid
        az = np.degrees(np.abs(np.arctan2(d[:, 0], d[:, 2])))
        face = ((self.w(p.W, "head") > 0.8) & (az < 68) & (d[:, 1] > -0.118))[p.f].all(1)
        a, b = p.take(face), p.take(~face)
        q = Part(np.concatenate([a.v, b.v]), np.concatenate([a.f, b.f + len(a.v)]), np.concatenate([a.W, b.W]), look="skin", uv=np.concatenate([a.uv * 2.9, b.uv + 9]))
        q.src = np.concatenate([a.src, b.src])
        return q

    def clothes(self):
        F, J = self.F, self.F.J
        belt = self.belt = 0.822

        # leggings
        def legs(p):
            return (self.w(p.W, "hips", "leg_l", "leg_r", "shin_l", "shin_r") > 0.4) & (p.v[:, 1] < belt + 0.03) & (p.v[:, 1] > 0.20)
        p = self.cut("helper-tights", legs, "legging").inflate(0.002).relax(4, 0.4)
        p = p.clip(0.25 - p.v[:, 1])
        self.put(p, "legging", name="leggings")

        # the bodice, one piece with short sleeves and a neckline cut like two leaves
        def torso(p):
            keep = (self.w(p.W, "hips", "spine", "chest", "clav_l", "clav_r", "neck", "arm_l", "arm_r") > 0.3) & (p.v[:, 1] > belt - 0.10)
            for s in "lr":
                keep &= ~((self.w(p.W, "arm_" + s, "fore_" + s) > 0.4) & (self.along(p.v, "arm_" + s, "fore_" + s) > 0.75))
            return keep
        p = self.cut("helper-tights", torso, "tunic")
        p.relax(10, 0.5).inflate(0.009).relax(3, 0.4)
        a = np.abs(p.v[:, 0])
        front = p.v[:, 2] > J["neck"][2] + 0.01
        line = np.where(front, J["chest"][1] + 0.135 + 1.05 * np.maximum(a - 0.004, 0) ** 0.9, J["neck"][1] - 0.035 + 0.25 * a)
        s = np.where(a < 0.13, (p.v[:, 1] - line) * 0.7, -1.0)
        for l in "lr":
            t = self.along(p.v, "arm_" + l, "fore_" + l)
            side = p.v[:, 0] * (1 if l == "l" else -1) > 0.11
            s = np.maximum(s, np.where(side, (t - 0.40) * 0.2, -1))
        s = np.maximum(s, belt - 0.06 - p.v[:, 1])
        p = p.clip(s)
        self.bodice = p
        from scipy.spatial import cKDTree
        rim = cKDTree(np.concatenate([p.v[r] for r in p.rims()]))
        inner = p.v[rim.query(p.v)[0] > 0.016]
        i = next(i for i, q in enumerate(self.parts) if q.look == "skin")
        k = self.parts[i]
        near = cKDTree(inner).query(k.v)[0] < 0.022
        new = k.take(~near[k.f].all(1))
        new.look, new.name = "skin", "skin"
        self.parts[i] = new
        rims = p.rims()
        self.put(p.hem(0.006), "tunic", dens=1.15, name="bodice")
        # gold piping on every edge except the one below the belt
        for r in rims:
            c = p.v[r]
            if c[:, 1].mean() < belt:
                continue
            nn = p.normals()[r]
            m = min(len(c) - 1, 44)
            c = self.smooth_loop(c, 1, m)
            self.put(tube(c, 0.0050, 0.0050, unit(self.smooth_loop(nn, 1, m)), 6), "gold", dens=0.7, name="piping")
        # belt
        ring = self.ring(p, belt)
        self.belt_ring = ring
        out = unit(np.stack([ring[:, 0], ring[:, 1] * 0, ring[:, 2]], 1) - [0, 0, ring[:, 2].mean()])
        c = ring + out * 0.007
        q = np.linspace(0, 2 * np.pi, 13)
        sec = np.stack([np.clip(np.cos(q) * 1.3, -1, 1) * 0.006, np.clip(np.sin(q) * 1.3, -1, 1) * 0.019], 1)
        P = c[:, None] + out[:, None] * sec[None, :, :1] + Y * sec[None, :, 1:]
        self.put(outwards(grid(P), np.repeat(c, 13, 0)), "belt", dens=1.1)
        f = c[np.argmax(c[:, 2])] * [0, 1, 1]
        self.put(tube(self.circle(f + [0, 0, 0.012], 0.024, 0.024, 24), 0.0055, 0.0055, [0, 0, 1], 8), "gold", dens=0.8, name="buckle")
        self.put(ball(f + [0, 0, 0.008], 0.020, 8, 16, (1, 1, 0.62)), "gem", dens=0.8)
        # a seam of small golden leaves down the front
        for i in range(6):
            y = 0.868 + i * 0.031
            z = self.front(p, y)
            k = 0.8 + 0.12 * i
            for sx in (-1, 1):
                self.put(self.petal([sx * 0.001, y, z + 0.004], [sx * 0.9, 0.8, -0.12], [0, 0.1, 1], 0.034 * k, 0.0115 * k, curl=-0.4, cup=0.4, n=8, m=2, point=True), "gold", dens=0.5, name="leaflet")
        c = np.array([[0, y, self.front(p, y) + 0.005] for y in np.linspace(belt + 0.02, 0.875 + 6 * 0.030, 14)])
        self.put(tube(c, 0.0035, 0.0035, [0, 0, 1], 6), "gold", dens=0.6, name="stalk")
        f = np.array([0, J["chest"][1] + 0.142, 0])
        f[2] = self.front(p, f[1] - 0.008) + 0.010
        self.put(ball(f, 0.013, 8, 12, (0.9, 1.25, 0.6)), "gem", dens=0.8, name="brooch")
        # collar leaves, standing up along the neckline
        neck = max((r for r in rims), key=lambda r: p.v[r, 1].mean())
        R = p.v[neck]
        ang = np.degrees(np.arctan2(R[:, 0], R[:, 2] - J["neck"][2]))
        for a in np.linspace(-180, 180, 11)[:-1] + 18:
            if abs(a) < 40:
                continue
            k = np.argmin(np.abs((ang - a + 180) % 360 - 180))
            d = np.array([np.sin(np.radians(a)), 0, np.cos(np.radians(a))])
            self.put(self.petal(R[k] + d * 0.006 - Y * 0.004, d * 0.55 + Y, d, 0.056, 0.027, curl=0.75, cup=0.16, n=7, m=4, stem=0.6), "leafblue", dens=0.9, name="collar", bone={"chest": 0.8, "neck": 0.2})
        # leaves over the shoulders
        nn = p.normals()
        for l, sx in (("l", 1), ("r", -1)):
            A, E = J["arm_" + l], J["fore_" + l]
            d = unit(E - A)
            up = unit(np.cross(np.cross(d, Y), d))
            for k, (o, ln, back) in enumerate(((-0.95, 0.092, 0.006), (0.95, 0.092, 0.006), (0.0, 0.110, -0.012))):
                fr = np.array([0, 0, 1.0]) * np.sin(o) + up * np.cos(o)
                j = np.argmin(np.linalg.norm(p.v - (A + d * back + fr * 0.055), axis=1))
                n_ = unit(nn[j] + fr)
                along = unit(d - n_ * (d @ n_))
                self.put(self.petal(p.v[j] + n_ * (0.003 + 0.003 * (k == 2)), along + n_ * 0.16, n_, ln, 0.038, curl=-0.42, cup=0.30, n=9, m=5, point=True), "leafblue", dens=1.0, name="shoulder", bone={"arm_" + l: 0.55, "clav_" + l: 0.45})

    def skirt(self):
        """Two rows of leaves. Near the belt they go with the hips, lower down with the thighs."""
        J, ring = self.F.J, self.belt_ring
        n = len(ring) - 1
        mid = np.array([0, 0, ring[:, 2].mean()])
        for row, (count, long, wide, lift, look, off) in enumerate(((9, 0.235, 0.066, 0.44, "leafdeep", 0.5), (9, 0.205, 0.062, 0.62, "leafblue", 0.0))):
            for i in range(count):
                a = (i + off) / count
                x = (a * n + n / 2) % n
                k = int(x)
                r = ring[k] * (1 - x + k) + ring[k + 1] * (x - k)
                o = unit((r - mid) * [1, 0, 1])
                back = smooth(0.2, -1, o[2])
                p = self.petal(r - o * 0.002 + Y * 0.004 + o * 0.004 * row, o * (lift + 0.10 * back) - Y, o + Y * 0.3, long * (1 + 0.10 * back + 0.05 * np.sin(i * 2.4)), wide, curl=-0.42 + 0.16 * row, cup=0.20, n=14, m=8, stem=0.62, fold=0.10)
                h = smooth(0.0, 0.17, self.belt - p.v[:, 1])
                left = smooth(-0.05, 0.05, p.v[:, 0])
                W = np.zeros((len(p.v), len(self.B)))
                leg = (0.86 + 0.10 * smooth(0, 0.7, o[2])) * h
                W[:, self.B.index("hips")] = 1 - leg
                W[:, self.B.index("leg_l")], W[:, self.B.index("leg_r")] = leg * left, leg * (1 - left)
                p.W = W
                p.c = p.c * (0.94 + 0.06 * np.sin(i * 1.7 + row))
                self.put(p, look, dens=1.1, name="skirt")
        # lantern charm on a short chain at the right hip
        L = J["lantern"]
        self.put(tube(np.array([L + [0.004, 0.012, 0.0], L + [-0.010, -0.02, 0.004], L + [-0.014, -0.05, 0.004]]), 0.0022, 0.0022, [0, 0, 1], 5), "gold", bone="lantern", dens=0.4, name="chain")
        c = L + [-0.016, -0.085, 0.004]
        self.put(ball(c, 0.021, 8, 14), "lamp", "glow", bone="lantern", name="lamp")
        for y, r in ((0.026, 0.012), (0.021, 0.019), (-0.021, 0.018), (-0.027, 0.009)):
            self.put(tube(np.roll(self.circle([0, 0, 0], r, r, 16), 1, 1)[:, [1, 0, 2]][:, [0, 1, 2]] * [1, 0, 1] + c + [0, y, 0] + np.zeros(3), 0.0035, 0.0035, Y, 6), "gold", bone="lantern", dens=0.4, name="cap")
        for i in range(5):
            a = i / 5 * 2 * np.pi
            d = np.array([np.sin(a), 0, np.cos(a)])
            self.put(tube(np.array([c + d * 0.018 + Y * 0.021, c + d * 0.026, c + d * 0.018 - Y * 0.021]), 0.002, 0.002, d, 5), "gold", bone="lantern", dens=0.4, name="rib")

    def boots(self):
        J = self.F.J

        def foot(p):
            return (self.w(p.W, "shin_l", "shin_r", "foot_l", "foot_r", "toe_l", "toe_r") > 0.5) & (p.v[:, 1] < 0.45)
        p = self.cut("helper-tights", foot, "boot")
        low = 1 - smooth(0.06, 0.14, p.v[:, 1])
        p.relax(12, 0.5).inflate(0.009 + 0.006 * low + 0.004 * smooth(0.25, 0.38, p.v[:, 1])).relax(3, 0.4)
        p.v[:, 1] = np.maximum(p.v[:, 1], 0.014)
        top = 0.350
        for l, sx in (("l", 1), ("r", -1)):
            q = p.take((p.v[p.f][:, :, 0].mean(1) * sx) > 0)
            z = q.v[:, 2] - J["shin_" + l][2]
            q = q.clip(q.v[:, 1] - (top + 0.35 * np.maximum(z, 0)))
            r = max(q.rims(), key=lambda r: q.v[r, 1].mean())
            rim = self.smooth_loop(q.v[r], 1, 28)
            nn = unit((rim - rim.mean(0)) * [1, 0, 1])
            self.put(q.hem(0.006), "boot", dens=1.0, name="boot_" + l)
            self.put(tube(rim, 0.006, 0.006, nn, 8), "trim", dens=0.7, name="boot rim")
            # leaves folded down over the top
            for i in range(5):
                k = int((i + 0.5) / 5 * (len(rim) - 1))
                o = nn[k]
                self.put(self.petal(rim[k] + o * 0.004 + Y * 0.004, o * 0.45 - Y, o, 0.070, 0.030, curl=-0.25, cup=0.22, n=8, m=5, stem=0.55), "trim", bone="shin_" + l, dens=0.8, name="cuff")
            # the sole and the heel, from the outline of the foot
            from scipy.spatial import ConvexHull
            g = q.v[q.v[:, 1] < 0.05][:, [0, 2]]
            h = g[ConvexHull(g).vertices]
            t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[h, h[:1]], axis=0), axis=1))]
            e = np.linspace(0, t[-1], 37)
            h = np.stack([np.interp(e, t, np.r_[h[:, i], h[:1, i]]) for i in range(2)], 1)
            h = self.smooth_loop(np.c_[h, h[:, 0] * 0], 2)[:, :2]
            c = h[:-1].mean(0)
            rows = [(0.004, 0.026), (0.0065, 0.022), (0.0065, 0.004), (0.003, 0.0), (-0.02, 0.0), (-0.9, 0.0)]
            d = unit(h - c)
            P = np.stack([np.stack([h[:, 0] + d[:, 0] * o, np.full(len(h), y), h[:, 1] + d[:, 1] * o], 1) if o > -0.5 else np.tile([c[0], y, c[1]], (len(h), 1)) for o, y in rows])
            P[3:5, :, 1] = np.where((np.abs(P[3:5, :, 2] - (J["foot_" + l][2] + 0.045)) < 0.022), 0.006, 0.0)
            v = outwards(grid(P), np.array([c[0], 0.013, c[1]]))
            self.put(v, "sole", dens=0.6)
            # laces up the front
            ys = np.linspace(0.115, 0.300, 7)
            fr = []
            for y in ys:
                m = np.abs(q.v[:, 1] - y) < 0.016
                x = q.v[m]
                xc = (x[:, 0].max() + x[:, 0].min()) / 2
                m2 = np.abs(x[:, 0] - xc) < 0.018
                fr.append([xc, y, x[m2, 2].max() + 0.002])
            fr = np.array(fr)
            for i in range(len(ys) - 1):
                for s in (-1, 1):
                    a, b = fr[i] + [s * 0.017, 0, -0.005], fr[i + 1] + [-s * 0.017, 0, -0.005]
                    m = (a + b) / 2 + [0, 0, 0.0085 + 0.001 * s]
                    self.put(tube(spline([a, m, b], 5), 0.0028, 0.0018, [0, 0, 1], 5), "lace", dens=0.4)
            for i in range(len(ys)):
                for s in (-1, 1):
                    self.put(ball(fr[i] + [s * 0.018, 0, -0.004], 0.0042, 3, 6), "gold", dens=0.3, name="eyelet")

    def arms(self):
        J = self.F.J
        for l, sx in (("l", 1), ("r", -1)):
            def fore(p):
                t = self.along(p.v, "fore_" + l, "hand_" + l)
                return (self.w(p.W, "fore_" + l, "hand_" + l) > 0.5) & (t > 0.10) & (t < 1.15)
            p = self.cut("body", fore, "bracer")
            p.relax(4, 0.4).inflate(0.006)
            t = self.along(p.v, "fore_" + l, "hand_" + l)
            p = p.clip(np.maximum(0.24 - t, t - 0.93) * 0.17)
            rims = [self.smooth_loop(p.v[r], 1, 24) for r in p.rims()]
            p.q[:, 0] = self.along(p.v, "fore_" + l, "hand_" + l)
            self.put(p.hem(0.005), "bracer", dens=1.0)
            ax = unit(J["hand_" + l] - J["fore_" + l])
            for r in rims:
                o = r - r.mean(0)
                self.put(tube(r, 0.0048, 0.0048, unit(o), 7), "gold", dens=0.5, name="bracer rim")
            # a leaf on the back of the bracer
            up = unit(np.cross(np.cross(ax, Y), ax))
            root = J["fore_" + l] + ax * 0.045 + up * 0.037
            self.put(self.petal(root, ax * 1.0 - up * 0.10, up, 0.100, 0.020, curl=0.0, cup=0.5, n=8, m=4, point=True), "gold", dens=0.8, name="bracer leaf", bone="fore_" + l)

    def face(self):
        F = self.F
        for l, sx in (("l", 1), ("r", -1)):
            c, r = F.eye[l]
            e = ball([0, 0, 0], 1.0, 16, 28)
            a = np.arctan2(e.v[:, 1], e.v[:, 0])
            th = np.arccos(np.clip(e.v[:, 2], -1, 1))
            e.q = np.stack([th, a], 1)
            # the iris sits on a slightly domed front
            e.uv = 0.5 + 0.5 * np.stack([np.cos(a), np.sin(a)], 1) * (th / (np.pi * 0.62))[:, None].clip(0, 1)
            keep = th < np.pi * 0.62
            e.v = c + e.v * r * 0.995
            e = e.take(keep[e.f].all(1))
            self.put(e, "eye", "eye", bone="head")
            # lashes: a dark, tapering edge on the upper lid
            lid = F.v[F.H.span("helper-%s-eyelashes-2" % l)]
            d = (lid - c) / r
            up = []
            for x in np.linspace(-0.96, 0.92, 11) * sx:
                m = np.where(np.abs(d[:, 0] - x) < 0.17)[0]
                if len(m):
                    up.append(lid[m[np.argmin(d[m, 2])]])
            up = np.array(up)
            up = up[np.r_[True, np.linalg.norm(np.diff(up, axis=0), axis=1) > 1e-3]]
            up = spline(up, 17)
            t = np.linspace(0, 1, 17)
            o = np.array([0, 0.25, 1.0]) + np.array([sx * 0.6, 0.2, 0]) * t[:, None]
            ln = r * (0.20 + 0.18 * t) * smooth(-0.1, 0.12, t) + r * 0.22 * smooth(0.72, 1.0, t)
            a_, b_ = up - Y * 0.0008 - unit(o) * 0.002, up + unit(o) * ln[:, None] + Y * (ln * 0.42 + 0.0005)[:, None]
            P = np.stack([a_, (a_ + b_) / 2 - Y * (ln * 0.08)[:, None], b_, (a_ + b_) / 2 + Y * 0.0018, a_ + Y * 0.0020, a_], 1)
            self.put(grid(P, flip=sx > 0), "lash", "eye", bone="head")
            # brow
            m = c + [0, r * 0.80, r * 0.9]
            pts = np.array([m + [sx * -0.018, 0.0080, 0.008], m + [sx * -0.004, 0.0135, 0.006], m + [sx * 0.012, 0.0145, -0.002], m + [sx * 0.027, 0.0070, -0.012]])
            b = spline(pts, 12)
            self.brow_on(b)
            t = np.linspace(0, 1, 12)
            self.put(tube(b, 0.0018 + 0.0040 * np.sin(np.pi * (0.22 + 0.74 * t)) ** 1.0 * (1 - 0.5 * t), 0.0028 * (1 - 0.6 * t), unit(b - (c + [0, 0, -0.04])), 6), "brow", "eye", bone="head")

    def scalp(self):
        F = self.F
        body = F.H.span("body")
        v = F.v[body]
        m = (F.W[body][:, self.B.index("head")] > 0.9) & (v[:, 1] > F.eye["l"][0][1] - 0.03)
        ear = np.abs(v[:, 0]) > 0.084
        v = v[m & ~ear]
        self.top = v[:, 1].max()
        self.mid = np.array([0, F.eye["l"][0][1] + 0.0155, (v[:, 2].max() + v[:, 2].min()) / 2 - 0.004])
        from scipy.spatial import cKDTree
        d = unit(v - self.mid)
        self._t, self._r = cKDTree(d), np.linalg.norm(v - self.mid, axis=1)

    def lock(self, az0, pol0, az1, y1, wide, lift=0.012, flip=0.03, n=16, thick=0.36, shade=1.0, wave=0.0, bone="", hug=1.0):
        wide, lift, flip = wide * K * 1.12, lift * K, flip * K
        """One lock: from (azimuth, angle from the crown) round the head to azimuth az1 and down to height y1. Azimuth 0 is the front."""
        t = np.linspace(0, 1, 24)
        c = []
        pmax = np.radians(98)
        p0 = np.radians(pol0)
        side = self.skull([np.sin(np.radians(az1)), np.cos(pmax), np.cos(np.radians(az1))], np.array(lift))
        arc = np.linalg.norm(self.skull([0, 1, 0], np.array(0.0)) - side) * (pmax - p0) / (np.pi / 2)
        drop = max(side[1] - y1, 0.0)
        k = arc / (arc + drop + 1e-6)
        for s in t:
            u = min(s / k, 1.0)
            az = np.radians(az0 + (az1 - az0) * smooth(0, 1, min(1, s * 1.15)))
            if y1 > side[1]:
                pol = p0 + (np.arccos(np.clip((y1 - self.mid[1]) / 0.115, -1, 1)) - p0) * s
                q = self.skull([np.sin(az) * np.sin(pol), np.cos(pol), np.cos(az) * np.sin(pol)], np.array(lift * (-0.3 + 1.6 * min(1, s * 2.6) ** 0.7 - 0.75 * s ** 2)))
            else:
                pol = p0 + (pmax - p0) * u
                q = self.skull([np.sin(az) * np.sin(pol), np.cos(pol), np.cos(az) * np.sin(pol)], np.array(lift * (-0.3 + 1.6 * min(1, u * 2.6) ** 0.7)))
                if s > k:
                    v = (s - k) / max(1 - k, 1e-6)
                    o = np.array([np.sin(az), 0, np.cos(az)])
                    q = q - Y * drop * v + o * (flip * v ** 2.2 - 0.017 * hug * np.sin(np.pi * min(1, v * 0.9)))
            c.append(q)
        c = gaussian_filter1d(np.array(c), 1.3, axis=0, mode="nearest")
        c = spline(c, n)
        t = np.linspace(0, 1, n)
        out = c - self.mid
        out[:, 1] = np.maximum(out[:, 1], 0) * smooth(0.0, 0.09, out[:, 1])
        out = unit(gaussian_filter1d(unit(out), 2.0, axis=0, mode="nearest"))
        _, sd, _ = frames(c, out)
        c = c + sd * (wave * np.sin(t * 7 + az0))[:, None] * t[:, None]
        wide = wide * self.rng.uniform(0.85, 1.35)
        thick = 0.27
        w = wide * (0.20 + 0.80 * smooth(-0.03, 0.26, t)) * (1 - smooth(0.55, 1.0, t) ** 1.5 * 0.97)
        a = tube(c, w, w * thick, out, 8, shape=lambda a: 1 + 0.16 * np.maximum(0, np.sin(a)) * np.cos(4 * a))
        W = np.zeros((len(a.v), len(self.B)))
        W[:, self.B.index("head")] = 1
        if bone:
            y = a.v[:, 1]
            j1, j2 = self.F.J[bone + "1"][1], self.F.J[bone + "2"][1]
            k1, k2 = smooth(j1 + 0.02, j1 - 0.06, y), smooth(j2 + 0.02, j2 - 0.05, y)
            W[:, self.B.index("head")] = 1 - k1
            W[:, self.B.index(bone + "1")], W[:, self.B.index(bone + "2")] = k1 * (1 - k2), k1 * k2
        a.W = W
        a.c = np.repeat(a.c * shade, 1, 0)
        a.q = np.stack([a.q[:, 0], a.q[:, 1]], 1)
        self.put(a, "hair", "hair", dens=1.0)

    def hair(self):
        self.scalp()
        rng = self.rng
        F = self.F
        # a cap close to the skin, so that no skin shows between the locks
        J = F.J
        p = self.cut("body", lambda p: (self.w(p.W, "head") > 0.6) & (p.v[:, 1] > J["head"][1] - 0.06) & (np.abs(p.v[:, 0]) < 0.0885), "hair")
        d = p.v - self.mid
        az = np.degrees(np.abs(np.arctan2(d[:, 0], d[:, 2])))
        line = np.interp(az, *HAIRLINE)
        p.relax(3, 0.4).inflate(0.008 + 0.012 * smooth(0.06, 0.115, d[:, 1]))
        p = p.clip(line - (p.v[:, 1] - self.mid[1]))
        p.q = np.stack([(np.degrees(np.arctan2(p.v[:, 0], p.v[:, 2] - self.mid[2])) + 180) / 360 * 6, (p.v[:, 1] - 1.2) * 4], 1)
        p.uv = None
        p.c = p.c * 0.62
        self.put(p, "haircap", "hair", bone="head", dens=0.4)
        jit = lambda s: rng.normal(0, s)
        part = 24  # the parting lies over her left eye
        neck = J["neck"][1]
        side = lambda az: "hair_l" if 20 < az < 125 else ("hair_r" if -125 < az < -20 else "hair_b")
        back = lambda az: smooth(75, 130, abs(az))  # longer behind, where it falls over the shoulders
        for i, az in enumerate(np.linspace(-172, 180, 19)):  # the lowest row
            if abs(az) < 64:
                continue
            self.lock(az * 0.9, 58, az + jit(4), neck + 0.020 - 0.085 * back(az) + jit(0.012), 0.030, 0.010, 0.012 + 0.050 * back(az), n=20, shade=0.76, wave=0.007, bone=side(az))
        for i, az in enumerate(np.linspace(-178, 166, 18)):
            if abs(az) < 60:
                continue
            self.lock(part * 0.3 + az * 0.8, 34, az + jit(5), neck + 0.040 - 0.075 * back(az) + jit(0.014), 0.030, 0.019, 0.020 + 0.050 * back(az), n=20, shade=0.90, wave=0.009, bone=side(az))
        for i, az in enumerate(np.linspace(-170, 178, 19)):  # the top row, from the parting over the crown
            if abs(az) < 60:
                continue
            self.lock(part + (az - part) * 0.92, 2 + 5 * (i % 2), az + jit(5), neck + 0.068 - 0.060 * back(az) + jit(0.020), 0.031, 0.026 + 0.005 * (i % 2), 0.026 + 0.045 * back(az), n=20, shade=1.0 + jit(0.05), wave=0.011, bone=side(az))
        for az, y in ((-150, 0.17), (-108, 0.13), (84, 0.135), (112, 0.13), (146, 0.17), (174, 0.14)):  # a few that lie across the others
            self.lock(part + (az - part) * 0.8, 14, az + 10 * np.sign(az) + jit(6), neck + y - 0.03, 0.025, 0.033, 0.018, shade=1.05 + jit(0.05), wave=0.012, bone=side(az))
        # locks that frame the face, in front of the ears
        for az, y, w, s in ((64, neck + 0.012, 0.024, 0.96), (76, neck - 0.004, 0.026, 0.9), (-78, neck + 0.004, 0.027, 0.92)):
            self.lock(part + (az - part) * 0.4, 14, az, y, w, 0.016, 0.004, n=20, shade=s, wave=0.010, bone="hair_l" if az > 0 else "hair_r", hug=0.5)
        # the fringe is swept from the parting to her right, and a little to her left
        e = F.eye["l"][0][1]
        for az, y, w, l, s in ((56, e - 0.016, 0.022, 0.036, 0.95), (44, e + 0.020, 0.020, 0.030, 1.04), (2, e + 0.050, 0.022, 0.024, 0.95), (-12, e + 0.043, 0.023, 0.028, 1.03), (-27, e + 0.034, 0.024, 0.026, 0.97), (-42, e + 0.018, 0.025, 0.032, 1.05), (-58, e - 0.024, 0.025, 0.036, 0.99)):
            self.lock(part + (az - part) * 0.12, 9, az, y, w, l, 0.0, shade=s, wave=0.003)
        self.braid(neck)
        # leaves and a small flower that hold the hair back over her left ear
        root = self.skull([0.80, 0.42, 0.66], np.array(0.036))
        o = unit(root - self.mid)
        for d, ln in (((0.05, 0.5, 0.8), 0.052), ((0.25, 0.9, -0.1), 0.056), ((0.1, -0.35, -0.9), 0.060)):
            self.put(self.petal(root, d, o, ln, ln * 0.33, curl=-0.35, cup=0.30, n=10, m=6, point=True), "leafgreen", "cloth", bone="sprig", dens=1.0, name="clip")
        for i in range(5):
            w = i / 5 * 2 * np.pi
            a_ = unit(np.cross(o, Y))
            d = a_ * np.cos(w) + np.cross(o, a_) * np.sin(w)
            self.put(self.petal(root + o * 0.005 + d * 0.003, d + o * 0.35, o, 0.018, 0.0085, curl=-0.4, cup=0.3, n=6, m=4, stem=0.5), "blossom", "cloth", bone="sprig", dens=1.4, name="clip")
        self.put(ball(root + o * 0.008, 0.0055, 6, 10), "gold", "cloth", bone="sprig", dens=1.0, name="clip")

    def braid(self, neck):
        """A thin braid in front of her right shoulder, closed with a gold ring."""
        a = self.skull([-0.80, 0.35, 0.60], np.array(0.018))
        b = self.skull([-0.95, -0.35, 0.50], np.array(0.020))
        c = spline([a, b, [b[0] * 1.02, neck + 0.010, b[2] + 0.012], [b[0] * 1.05, neck - 0.060, b[2] + 0.034], [b[0] * 1.0, neck - 0.118, b[2] + 0.040]], 60)
        t = np.linspace(0, 1, 60)
        o = unit(np.stack([c[:, 0] * 0 - 0.75, c[:, 0] * 0, c[:, 0] * 0 + 0.65], 1))
        _, sd, up = frames(c, o)
        r = 0.0085 * (0.75 + 0.35 * np.sin(np.pi * np.clip(t * 0.9 + 0.1, 0, 1))) * smooth(-0.02, 0.06, t)
        for k in range(3):
            w = t * 2 * np.pi * 5.5 + k * 2 * np.pi / 3
            q = c + sd * (np.sin(w) * r * 1.05)[:, None] + up * (np.sin(2 * w) * r * 0.55)[:, None]
            p = tube(q, r * 0.80, r * 0.62, o, 8)
            W = np.zeros((len(p.v), len(self.B)))
            j1, j2 = self.F.J["hair_r1"][1], self.F.J["hair_r2"][1]
            k1, k2 = smooth(j1 + 0.02, j1 - 0.06, p.v[:, 1]), smooth(j2 + 0.02, j2 - 0.05, p.v[:, 1])
            W[:, self.B.index("head")], W[:, self.B.index("hair_r1")], W[:, self.B.index("hair_r2")] = 1 - k1, k1 * (1 - k2), k1 * k2
            p.W = W
            p.c = p.c * (1.04 - 0.05 * k)
            p.q[:, 0] = (p.q[:, 0] * 3) % 1
            self.put(p, "hair", "hair", dens=1.0, name="braid")
        e = c[-1]
        self.put(tube(c[-4:], 0.0095, 0.0085, o[-4:], 10), "gold", "cloth", bone="hair_r2", dens=0.8, name="braid ring")
        for dx in (-0.006, 0.0, 0.006):
            tip = spline([e, e + [dx, -0.018, 0.003], e + [dx * 1.6, -0.040, 0.0]], 8)
            s = np.linspace(0, 1, 8)
            self.put(tube(tip, 0.0055 * (1 - s) ** 0.6 + 0.0003, 0.0045 * (1 - s) ** 0.6 + 0.0003, o[-1], 7), "hair", "hair", bone="hair_r2", name="braid end")

    def wings(self):
        for l, sx in (("l", 1), ("r", -1)):
            for name, d, long, wide in (("wing_", (0.80, 0.60, -0.28), 0.52, 0.082), ("wing2_", (0.90, -0.28, -0.30), 0.38, 0.070)):
                r = self.F.J[name + l]
                d = unit(np.array(d) * [sx, 1, 1])
                face = unit(np.array([sx * 0.25, 0.0, 1.0]))
                face = unit(face - d * (face @ d))
                s = np.cross(d, face) * sx  # towards the trailing edge
                t = np.linspace(0, 1, 22)
                x = np.linspace(-1, 1, 7)
                w = wide * (0.10 + 0.90 * np.sin(np.pi * np.clip(t, 0, 1) ** 0.85) ** 0.62) * (1 - 0.0 * t)
                w[-1] = wide * 0.08
                mid = r + d * (t * long)[:, None] + s * (0.028 * np.sin(np.pi * t))[:, None] - face * (0.05 * t * t)[:, None]
                P = mid[:, None] + (w[:, None] * x)[..., None] * s + ((0.10 * w[:, None] * (x * x - 0.4)))[..., None] * face
                p = grid(P, flip=sx < 0)
                rim = np.maximum(np.abs(p.q[:, 1] * 2 - 1) ** 6, smooth(0.86, 1, p.q[:, 0]))
                p.c = np.array([0.60, 0.85, 1.0]) * (1 - rim[:, None]) + np.array([0.75, 0.95, 1.0]) * rim[:, None]
                p.alpha = 0.26 + 0.24 * rim + 0.18 * smooth(0.5, 0, p.q[:, 0])
                self.put(p, "membrane", "glass", bone=name + l)
                # veins: a strong leading edge, long ribs, small cross ribs
                at = lambda a, b: mid_at(P, a, b)

                def rib(q):  # of the same glass, so that the whole wing can fade
                    q.c = np.tile([0.72, 0.90, 1.0], (len(q.v), 1))
                    q.alpha = np.full(len(q.v), 0.92)
                    self.put(q, "vein", "glass", bone=name + l)
                for b, rad in ((0.02, 0.0036), (0.98, 0.0022), (0.30, 0.0024), (0.55, 0.0018), (0.78, 0.0016)):
                    c = np.array([at(a, b) for a in np.linspace(0, 0.985, 14)])
                    rib(tube(c, np.linspace(rad, rad * 0.45, 14), np.linspace(rad, rad * 0.45, 14), face, 5))
                for i in range(9):
                    a = 0.16 + i * 0.088
                    c = np.array([at(a + 0.05 * np.sin(b * 3) * (1 if i % 2 else -1) * 0.5 + 0.035 * b, b) for b in np.linspace(0.02, 0.98, 6)])
                    rib(tube(c, 0.0011, 0.0011, face, 4))


def mid_at(P, a, b):
    i, j = np.clip(a, 0, 1) * (P.shape[0] - 1), np.clip(b, 0, 1) * (P.shape[1] - 1)
    i0, j0 = min(int(i), P.shape[0] - 2), min(int(j), P.shape[1] - 2)
    u, v = i - i0, j - j0
    return (P[i0, j0] * (1 - u) + P[i0 + 1, j0] * u) * (1 - v) + (P[i0, j0 + 1] * (1 - u) + P[i0 + 1, j0 + 1] * u) * v


def make(outfit="leaf"):
    """Fenna with her expressions: every blend shape is her own face, shaped once more with a few other targets."""
    f = Fenna(outfit=outfit)
    skin = next(p for p in f.parts if p.look == "skin")
    rest = {p.look + str(i): p for i, p in enumerate(p for p in f.parts if p.look in ("lash", "brow"))}
    for name, more in shapes.FENNA_FACES.items():
        g = Fenna(more)
        f.shapes[name] = True
        k = {"blink": 1.62, "fierce": 1.05}.get(name, 1.0)

        def moved(v, d, off):
            v = v + d * k
            if name == "blink":  # the lids slide over the ball of the eye, not through it
                for c, r in f.F.eye.values():
                    o = v - c
                    n = np.linalg.norm(o, axis=1)
                    v = np.where(((n < r * off) & (np.linalg.norm(d, axis=1) > 0.001))[:, None], c + o / n[:, None] * r * off, v)
            return v
        skin.shapes[name] = moved(skin.v, (g.F.v - f.F.v)[skin.src], 1.035)
        for i, q in enumerate(p for p in g.parts if p.look in ("lash", "brow")):
            own = rest[q.look + str(i)]
            own.shapes[name] = moved(own.v, q.v - own.v, 1.07)
            if name == "fierce" and own.look == "brow":  # drawn down towards the nose
                a = np.abs(own.v[:, 0])
                t = (a - a.min()) / (np.ptp(a) + 1e-9)
                own.shapes[name][:, 1] = own.v[:, 1] - 0.010 + 0.018 * t
    return f

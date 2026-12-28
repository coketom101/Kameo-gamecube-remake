"""The look of every surface: colour, relief, gloss and metal, worked out for each texel from where it lies on the figure.
Each function gets t: p (place), n, q (design coordinates), c (tint) and returns colour (sRGB), height in metres, roughness, metal, rim."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sculpt"))
from bake import fbm, noise, strands  # noqa: E402
from forge import smooth, unit  # noqa: E402


def mix(a, b, k):
    return np.asarray(a) * (1 - k[:, None]) + np.asarray(b) * k[:, None]


def f32(x):
    return np.asarray(x, np.float32)


def bump(x, c, w):
    return np.exp(-((x - c) / w) ** 2)


def groove(x, every, w):
    """A line every so often: 1 on the line."""
    d = np.abs((x / every + 0.5) % 1 - 0.5) * every
    return np.exp(-(d / w) ** 2)


class Look:
    def __init__(self, fig):
        self.fig, self.F = fig, fig.F

    def skin(self, t):
        F, p, k_ = self.F, t.p, getattr(self.fig, "k", 1.0)
        col = np.tile([0.905, 0.675, 0.545], (len(p), 1))
        col = mix(col, [0.945, 0.735, 0.610], smooth(0.35, 0.7, fbm(f32(p * 14), 2)) * 0.5)
        red = np.zeros(len(p))
        e = F.eye["l"][0]
        r = F.eye["l"][1]
        for sx in (-1, 1):
            red += 0.34 * np.exp(-(((p[:, 0] - sx * 0.064 * k_) / (0.024 * k_)) ** 2 + ((p[:, 1] - e[1] + 0.047 * k_) / (0.017 * k_)) ** 2)) * (p[:, 2] > 0.05)
            ear = np.exp(-(((p[:, 0] - sx * 0.125 * k_) / (0.022 * k_)) ** 2)) * smooth(e[1] - 0.05 * k_, e[1] + 0.01 * k_, p[:, 1]) * (p[:, 1] < e[1] + 0.05 * k_)
            red += 0.55 * ear
        red += 0.40 * np.exp(-((p[:, 0] / (0.012 * k_)) ** 2 + ((p[:, 1] - e[1] + 0.045 * k_) / (0.012 * k_)) ** 2)) * (p[:, 2] > 0.10 * k_)
        for l in "lr":
            for b, k in (("fing2_", 0.5), ("thumb2_", 0.45), ("fing1_", 0.25)):
                red += k * np.exp(-(np.linalg.norm(p - F.J[b + l], axis=1) / 0.022) ** 2)
        col = mix(col, [0.86, 0.40, 0.31], np.clip(red, 0, 0.75))
        # freckles over the nose and the cheeks
        fr = smooth(0.70, 0.80, noise(f32(p * 430 + 3.1))) * np.exp(-((np.abs(p[:, 0]) - 0.030 * k_) / (0.030 * k_)) ** 2 - ((p[:, 1] - e[1] + 0.036 * k_) / (0.013 * k_)) ** 2) * (p[:, 2] > 0.08)
        col = mix(col, [0.68, 0.38, 0.24], fr * 0.34)
        # round the eyes: a warm shade in the fold and a dark edge on the lids
        for l in "lr":
            c, r = F.eye[l]
            d = np.linalg.norm((p - c) * [0.92, 1, 1], axis=1) / r
            up = smooth(-0.1, 0.5, (p[:, 1] - c[1]) / r)
            col = mix(col, [0.80, 0.47, 0.40], 0.50 * np.exp(-((d - 1.18) / 0.16) ** 2) * (0.08 + 0.92 * up) * (p[:, 2] > c[2]))
            col = mix(col, [0.34, 0.15, 0.13], (1 - smooth(1.03, 1.10, d)) * (0.18 + 0.82 * up))
        # lips
        L = F.lips
        x, y0 = p[:, 0], np.interp(p[:, 0], L[:, 0], L[:, 1:].mean(1))
        w = L[-1, 0] + 0.002
        k = np.clip(1 - (x / w) ** 2, 0, 1) ** 0.62
        dy = p[:, 1] - y0
        bow = 0.0072 * k + 0.0014 * np.exp(-((np.abs(x) - 0.007) / 0.004) ** 2)
        lip = np.where(dy > 0, 1 - smooth(bow * 0.75, bow * 1.1 + 1e-5, dy), 1 - smooth(0.0100 * k * 0.80, 0.0100 * k * 1.08 + 1e-5, -dy)) * (k > 0) * (p[:, 2] > 0.07)
        col = mix(col, [0.76, 0.32, 0.29], lip * 0.80)
        deep = lip * np.exp(-(dy / 0.0012) ** 2)
        col = mix(col, [0.45, 0.15, 0.14], deep * 0.85)
        inside = t.deep * 1.0
        col = mix(col, [0.35, 0.09, 0.09], inside * 1.0)
        h = 0.00022 * fbm(f32(p * 420), 2) + 0.0004 * lip * groove(x + 0.0006 * noise(f32(p * 300)), 0.0032, 0.0008) * -0.6
        rough = 0.52 - 0.16 * lip + 0.05 * noise(f32(p * 60))
        return col, h, rough, 0.0, 0.85

    def _weave(self, p, size=0.0021):
        a, b = p[:, 0] + p[:, 2], p[:, 1]
        s = 2 * np.pi / size
        return np.sin(a * s) * np.sin(b * s)

    def tunic(self, t):
        p = t.p
        w = self._weave(p)
        big = fbm(f32(p * [9, 5, 9]), 3)
        col = mix([0.10, 0.31, 0.70], [0.17, 0.44, 0.83], smooth(0.3, 0.75, big))
        up = smooth(self.fig.belt, self.fig.belt + 0.28, p[:, 1])
        col = mix(col * np.array([0.80, 0.82, 0.86]), col, up * 0.8 + 0.2)
        # shaped seams and embroidered tendrils
        a = np.abs(p[:, 0])
        y = p[:, 1] - self.fig.belt
        torso = t.w["arm"] < 0.35
        seam = bump(a, 0.052 + 0.10 * np.maximum(y - 0.05, 0) ** 1.3, 0.0016) * torso
        stitch = bump(a, 0.0565 + 0.10 * np.maximum(y - 0.05, 0) ** 1.3, 0.0011) * (np.sin(p[:, 1] * 2 * np.pi / 0.0075) > -0.1) * torso
        front = (t.n[:, 2] > 0.1) & torso
        vine = bump(a, 0.028 + 0.009 * np.sin(y * 62), 0.0017) * front
        # a small leaf in every bend of the tendril
        i = np.round(y * 62 / np.pi - 0.5)
        yc, sg = (i + 0.5) * np.pi / 62, np.where(i % 2 == 0, 1, -1)
        lx, ly = (a - (0.028 + 0.009 * sg) + sg * 0.012) / 0.0085, (y - yc) / 0.0060
        lx, ly = lx * 0.8 + ly * 0.35, ly
        dots = smooth(1.0, 0.82, np.abs(ly) + lx ** 2) * front * (np.abs(lx) < 1)
        col = mix(col, [0.07, 0.20, 0.50], seam * 0.8)
        col = mix(col, [0.93, 0.70, 0.22], np.clip(vine * 1.5 + stitch, 0, 1))
        col = mix(col, [0.35, 0.66, 0.93], dots * 0.45)
        # folds: drawn in at the waist, pulled from the arms
        fold = np.sin((np.arctan2(p[:, 0], p[:, 2]) * 17 + 2.2 * noise(f32(p * [10, 5, 10])) * 3)) * np.exp(-((y - 0.02) / 0.055) ** 2)
        pull = np.sin(((a - 0.10) * 0.8 + p[:, 1] * 0.7) * 2 * np.pi / 0.026 + 5 * noise(f32(p * 16))) * np.exp(-((a - 0.105) / 0.035) ** 2) * smooth(0.12, 0.22, y)
        h = 0.00022 * w + 0.0022 * fold * torso + 0.0017 * pull + 0.0016 * fbm(f32(p * 30), 2) - 0.0012 * seam + 0.0009 * np.clip(vine + stitch, 0, 1) + 0.0007 * dots
        col = col * (1 + 0.05 * w[:, None]) * (1 + 0.07 * np.clip(fold, -1, 1) * torso)[:, None]
        return col, h, 0.80 - 0.25 * np.clip(vine + stitch, 0, 1), 0.0, 0.8

    def legging(self, t):
        p = t.p
        J = self.F.J
        w = np.sin(p[:, 1] * 2 * np.pi / 0.0030) * 0.5 + np.sin((p[:, 0] - p[:, 2]) * 2 * np.pi / 0.0026) * 0.5
        col = mix([0.19, 0.24, 0.29], [0.27, 0.33, 0.37], smooth(0.3, 0.75, fbm(f32(p * 12), 3)))
        k = np.exp(-((p[:, 1] - J["shin_l"][1]) / 0.05) ** 2)
        crease = np.sin(p[:, 1] * 2 * np.pi / 0.019 + 6 * noise(f32(p * [24, 9, 24]))) * k
        side = bump(p[:, 2], J["leg_l"][2] + 0.004, 0.0018) * (np.abs(p[:, 0]) > J["leg_l"][0])
        col = mix(col, [0.45, 0.42, 0.28], side * 0.7)
        return col * (1 + 0.04 * w[:, None]), 0.00018 * w + 0.0016 * crease + 0.0010 * fbm(f32(p * 26), 2) + 0.0006 * side, 0.85, 0.0, 0.7

    def _leaf(self, t, base, tip, vein, edge, ribs=8, metal=0.0):
        a, x = t.q[:, 0], t.q[:, 1] * 2 - 1
        ax = np.abs(x)
        mid = np.exp(-(ax / (0.055 * (1.15 - a) + 0.012)) ** 2)
        s = (a - 0.42 * ax * (1 - 0.35 * ax)) * ribs
        rib = np.exp(-(np.abs((s + 0.5) % 1 - 0.5) / 0.055) ** 2) * smooth(1.0, 0.8, ax) * smooth(0.02, 0.12, a)
        fine = noise(f32(np.stack([s * 5, ax * 16, t.p[:, 0] * 40], 1)))
        col = mix(base, tip, smooth(0.05, 1.0, a + 0.18 * (fine - 0.5)))
        col = col * (0.88 + 0.24 * fbm(f32(t.p * 24), 2))[:, None]
        col = mix(col, vein, np.clip(mid * 0.85 + rib * 0.55, 0, 1))
        rim = np.maximum(smooth(0.86, 0.92, ax), smooth(0.955, 0.98, a))
        col = mix(col, edge, rim * (1 if edge is not None else 0))
        puff = np.sin(np.pi * ((s + 0.5) % 1)) * smooth(1, 0.6, ax)
        h = 0.0014 * mid + 0.0007 * rib + 0.0009 * puff + 0.00025 * fine + 0.0009 * rim
        return col, h, 0.55 - 0.18 * rim - 0.06 * mid, 0.75 * rim * (metal > 0), 0.9

    GOLD = [0.90, 0.68, 0.27]

    def leafblue(self, t):
        return self._leaf(t, [0.08, 0.27, 0.66], [0.30, 0.60, 0.93], [0.55, 0.80, 0.98], self.GOLD, 8, 1)

    def leafdeep(self, t):
        return self._leaf(t, [0.05, 0.14, 0.40], [0.11, 0.30, 0.64], [0.28, 0.52, 0.85], self.GOLD, 9, 1)

    def blossom(self, t):
        return mix([1.0, 0.98, 0.94], [0.98, 0.80, 0.84], smooth(0.5, 0.0, t.q[:, 0])), 0.0, 0.6, 0.0, 0.8

    def leafgreen(self, t):
        return self._leaf(t, [0.24, 0.50, 0.10], [0.52, 0.80, 0.20], [0.78, 0.93, 0.45], [0.60, 0.85, 0.28], 7, 0)

    def trim(self, t):
        if t.name == "cuff":
            return self._leaf(t, [0.42, 0.24, 0.11], [0.66, 0.42, 0.20], [0.78, 0.55, 0.30], [0.50, 0.30, 0.14], 6, 0)
        return self._leather(t, [0.50, 0.30, 0.14], [0.66, 0.43, 0.22])

    def stem(self, t):
        p = t.p
        return mix([0.24, 0.42, 0.12], [0.45, 0.62, 0.20], fbm(f32(p * 60), 2)), 0.0005 * np.sin(t.q[:, 1] * 2 * np.pi * 5), 0.6, 0.0, 0.8

    def _leather(self, t, a, b, grain=1.0):
        p = t.p
        n = fbm(f32(p * 11), 3)
        cell = np.abs(noise(f32(p * 230)) - 0.5) * 2
        col = mix(a, b, smooth(0.25, 0.8, n))
        scuff = smooth(0.66, 0.85, fbm(f32(p * [55, 18, 55]), 2))
        col = mix(col, np.asarray(b) * 1.22, scuff * 0.45)
        return col * (0.92 + 0.10 * cell[:, None]), 0.00035 * grain * cell + 0.0010 * n, 0.60 + 0.12 * scuff - 0.08 * cell, 0.0, 0.7

    def boot(self, t):
        col, h, r, m, rim = self._leather(t, [0.30, 0.155, 0.075], [0.50, 0.285, 0.14])
        p = t.p
        J = self.F.J
        s = np.where(p[:, 0] > 0, 1, -1)
        z = p[:, 2] - J["foot_l"][2]
        ankle = np.exp(-((p[:, 1] - 0.095) / 0.035) ** 2)
        crease = np.sin((p[:, 1] + 0.35 * np.abs(z)) * 2 * np.pi / 0.017 + 4 * noise(f32(p * 20))) * ankle
        cap = z - 0.092 - 1.2 * (p[:, 0] * s - J["foot_l"][0]) ** 2 * 6
        seam = bump(cap, 0, 0.0016) * (p[:, 1] < 0.09)
        st = (bump(cap, -0.0042, 0.0010) + bump(cap, 0.0042, 0.0010)) * (p[:, 1] < 0.09) * (np.sin(p[:, 0] * 2 * np.pi / 0.006) > -0.2)
        back = bump(p[:, 0] * s, J["foot_l"][0] + 0.10 * (J["shin_l"][0] - J["foot_l"][0]) * 0 + 0.0 + (J["shin_l"][0] - J["foot_l"][0]) * np.clip((p[:, 1] - 0.06) / 0.37, 0, 1), 0.0016) * (t.n[:, 2] < -0.2)
        tongue = bump(np.abs(p[:, 0] * s - np.interp(p[:, 1], [0.06, 0.43], [J["foot_l"][0], J["shin_l"][0]])), 0.023, 0.0016) * (t.n[:, 2] > 0.35) * (p[:, 1] > 0.10)
        col = mix(col, [0.17, 0.08, 0.04], np.clip(seam + back + tongue, 0, 1) * 0.75)
        col = mix(col, [0.80, 0.62, 0.38], st * 0.8)
        col = col * (1 - 0.35 * (1 - smooth(0.015, 0.07, p[:, 1])))[:, None]
        h = h + 0.0022 * crease - 0.0012 * np.clip(seam + back, 0, 1) + 0.0010 * tongue + 0.0007 * st + 0.0014 * smooth(-0.001, 0.003, cap) * (p[:, 1] < 0.09)
        return col, h, r - 0.10 * smooth(0, 0.01, cap), m, rim

    def bracer(self, t):
        col, h, r, m, rim = self._leather(t, [0.32, 0.17, 0.08], [0.52, 0.30, 0.15])
        a = t.q[:, 0]
        line = bump(a, 0.36, 0.008) + bump(a, 0.82, 0.008)
        st = (bump(a, 0.39, 0.005) + bump(a, 0.79, 0.005)) * (np.sin(t.p[:, 2] * 2 * np.pi / 0.006 + t.p[:, 1] * 700) > -0.2)
        col = mix(col, [0.18, 0.09, 0.04], line * 0.7)
        col = mix(col, [0.80, 0.62, 0.38], st * 0.8)
        return col, h - 0.0010 * line + 0.0006 * st, r, m, rim

    def belt(self, t):
        col, h, r, m, rim = self._leather(t, [0.26, 0.13, 0.06], [0.44, 0.25, 0.12])
        y = (t.p[:, 1] - self.fig.belt) / 0.019
        st = bump(np.abs(y), 0.72, 0.05) * (np.sin(np.arctan2(t.p[:, 0], t.p[:, 2]) * 130) > -0.2)
        a = np.arctan2(t.p[:, 0], t.p[:, 2]) * 11
        knot = bump(y, 0.42 * np.sin(a), 0.10) + bump(y, -0.42 * np.sin(a), 0.10)
        col = mix(col, [0.80, 0.62, 0.38], st * 0.8)
        col = mix(col, [0.16, 0.08, 0.04], np.clip(knot, 0, 1) * 0.6)
        return col, h + 0.0006 * st - 0.0010 * np.clip(knot, 0, 1), r - 0.06, m, rim

    def sole(self, t):
        p = t.p
        return mix([0.13, 0.08, 0.05], [0.24, 0.15, 0.09], fbm(f32(p * 40), 3)), 0.0012 * groove(p[:, 1], 0.0085, 0.0010) * -1 + 0.0006 * fbm(f32(p * 90), 2), 0.82, 0.0, 0.5

    def lace(self, t):
        a = t.q[:, 0] * 14 + t.q[:, 1] * 2
        return mix([0.62, 0.47, 0.29], [0.86, 0.72, 0.50], 0.5 + 0.5 * np.sin(a * 2 * np.pi)), 0.0004 * np.sin(a * 2 * np.pi), 0.85, 0.0, 0.6

    def gold(self, t):
        p = t.p
        n = fbm(f32(p * 75), 2)
        col = mix([0.72, 0.47, 0.15], [0.98, 0.80, 0.40], smooth(0.25, 0.7, n))
        return col, 0.0007 * n, 0.27 + 0.16 * noise(f32(p * 40)), 0.85, 0.8

    def gem(self, t):
        d = t.n[:, 2]
        n = fbm(f32(t.p * 90), 2)
        col = mix([0.02, 0.28, 0.13], [0.20, 0.85, 0.42], smooth(0.2, 1.0, 1 - np.abs(d) * 0.8 + 0.5 * (n - 0.5)))
        return col, 0.0, 0.08, 0.0, 1.0

    def vein(self, t):
        return np.tile([0.72, 0.88, 0.97], (len(t.p), 1)), 0.0, 0.35, 0.2, 1.0


    # ---- surfaces that take their colours from the part (t.mat) ----
    def fur(self, t):
        """col(p): colour; flow(p): the way the hair lies; long: how coarse it is."""
        m, p = t.mat, t.p
        d = np.asarray(m["flow"](p), float)
        d = unit(d - t.n * (d * t.n).sum(1, keepdims=True))
        k = m.get("long", 1.0)
        s1 = strands(f32(p), f32(d), 95 / k, 0.034 * k)
        s2 = strands(f32(p + 3.1), f32(d), 260 / k, 0.020 * k, 9)
        s = 0.55 * s1 + 0.45 * s2
        col = np.asarray(m["col"](p + (d * (s1[:, None] - 0.5)) * 0.016 * k), float)  # ragged where colours meet
        lum = col.max(1, keepdims=True)
        col = col * (1 - 0.15 * smooth(0.80, 1.0, lum))  # white fur keeps some room for light
        big = fbm(f32(p * 13), 2)
        tone = 0.74 + 0.42 * s + 0.16 * (big - 0.5)
        dark = np.asarray(m.get("root", [0.80, 0.72, 0.68]))
        col = col * (dark + (1 - dark) * np.clip(tone, 0, 1.2)[:, None]) * (0.90 + 0.16 * s[:, None])
        if "bare" in m:  # naked skin: nose, paws, inside of ears
            b = np.clip(m["bare"](p), 0, 1)
            pores = np.abs(noise(f32(p * 330)) - 0.5) * 2
            col = mix(col, np.asarray(m["skin"]) * (0.94 + 0.10 * pores[:, None]), b)
            s = s * (1 - b) + 0.22 * pores * b
        else:
            b = np.zeros(len(p))
        if "line" in m:  # where the lips meet
            col = mix(col, [0.17, 0.07, 0.07], np.exp(-(m["line"](p) / 0.0024) ** 2) * 0.92)
        return col, 0.0018 * k * s, 0.74 - 0.14 * s - 0.14 * b, 0.0, 1.0

    def lid(self, t):
        """An eyelid: fur, with a dark rounded edge."""
        col, h, r, me, rim = self.fur(t)
        k = 1 - smooth(0.10, 0.24, t.q[:, 0])
        return mix(col, t.mat["edge"], k), h * (1 - k), r - 0.35 * k, me, 0.4

    def fabric(self, t):
        """a, b: light and dark of the cloth; plus stripes, checks, a border (trim: colour, edge(p, q))."""
        m, p = t.mat, t.p
        size = m.get("weave", 0.0024)
        w = np.sin((p[:, 0] + p[:, 2]) * 2 * np.pi / size) * np.sin(p[:, 1] * 2 * np.pi / size)
        big = fbm(f32(p * [8, 5, 8]), 3)
        col = mix(m["b"], m["a"], smooth(0.22, 0.78, big))
        h = 0.00022 * w * (size / 0.0024) + 0.0016 * fbm(f32(p * 26), 2) * m.get("soft", 1.0)
        if "print" in m:
            c, k = m["print"](p, t.q)
            col = mix(col, c, np.clip(k, 0, 1))
        if "folds" in m:
            f = m["folds"](p, t.q)
            h = h + 0.0024 * f
            col = col * (1 + 0.08 * np.clip(f, -1, 1))[:, None]
        r = np.full(len(p), m.get("rough", 0.85))
        rim = np.full(len(p), 0.8)
        if "trim" in m:
            c, edge = m["trim"]
            k = np.clip(edge(p, t.q), 0, 1)
            st = bump(k, 0.5, 0.25) * 0
            col = mix(col, c, smooth(0.45, 0.55, k)) * (1 - 0.35 * bump(k, 0.5, 0.06))[:, None]
            h = h + 0.0012 * smooth(0.4, 0.6, k) + 0.0 * st
        return col * (1 + 0.05 * w[:, None]), h, r, 0.0, rim

    def knit(self, t):
        m = t.mat
        a, b = t.q[:, 0] * m.get("rows", 60), t.q[:, 1] * m.get("cols", 24)
        v = np.abs((b % 1) - 0.5) * 2
        s = (a + 0.55 * v) % 1
        k = np.sin(np.pi * s) ** 0.7 * np.sin(np.pi * np.clip(v, 0.04, 1)) ** 0.5
        c = m["a"] if "band" not in m else np.where((m["band"](t.q) > 0.5)[:, None], m["b"], m["a"])
        col = np.asarray(c) * (0.62 + 0.44 * k[:, None]) * (0.92 + 0.14 * fbm(f32(t.p * 40), 2))[:, None]
        return col, 0.0026 * k, 0.92, 0.0, 0.9

    def straw(self, t):
        """Plaited straw in rounds: q = (from the middle out, round)."""
        m = t.mat
        a, b = t.q[:, 0] * m.get("rounds", 16), t.q[:, 1] * m.get("cols", 150)
        i = np.floor(a)
        z = ((b + 0.5 * (i % 2) + 0.35 * (a % 1)) % 1)
        k = np.sin(np.pi * z) ** 0.6 * np.sin(np.pi * (a % 1)) ** 0.6
        n = noise(f32(np.stack([np.floor(b + 0.5 * (i % 2)) * 3.7, i * 5.1, i * 0], 1)))
        col = mix(m["b"], m["a"], np.clip(0.25 + 0.75 * n, 0, 1)) * (0.60 + 0.46 * k[:, None])
        return col, 0.0022 * k, 0.70, 0.0, 0.7

    def bark(self, t):
        m, p = t.mat, t.p
        g = strands(f32(p), f32(np.tile([0.0, 1.0, 0.0], (len(p), 1)) if "along" not in m else np.tile(m["along"], (len(p), 1))), 110, 0.07)
        n = fbm(f32(p * 30), 3)
        col = mix(m["b"], m["a"], np.clip(0.75 * g + 0.4 * (n - 0.3), 0, 1))
        return col, 0.0022 * g + 0.0012 * n, 0.74 - 0.10 * g, 0.0, 0.6

    def hide(self, t):
        """Leather in the part's own colours, with a stitched edge where edge(p, q) is 0.5."""
        m = t.mat
        col, h, r, me, rim = self._leather(t, m["b"], m["a"])
        if "edge" in m:
            k = m["edge"](t.p, t.q)
            st = bump(k, 0.5, 0.10) * (np.sin(t.p @ np.array([1.0, 0.7, 0.4]) * 2 * np.pi / 0.0075) > -0.15)
            col = mix(col * (1 - 0.3 * smooth(0.6, 1.0, k))[:, None], [0.88, 0.72, 0.48], st * 0.85)
            h = h + 0.0006 * st + 0.0008 * smooth(0.7, 0.9, k)
        return col, h, r, me, rim

    def oilskin(self, t):
        m, p = t.mat, t.p
        n = fbm(f32(p * 9), 3)
        cr = np.abs(fbm(f32(p * [30, 18, 30]), 3) - 0.5) * 2
        col = mix(m["b"], m["a"], smooth(0.15, 0.7, n)) * (0.90 + 0.14 * cr[:, None])
        h = 0.0028 * cr + 0.0012 * n
        if "seam" in m:
            k = np.clip(m["seam"](p, t.q), 0, 1)
            st = k * (np.sin(p[:, 1] * 2 * np.pi / 0.008) > -0.1)
            col = mix(col, np.asarray(m["b"]) * 0.6, k * 0.6)
            h = h - 0.0010 * k + 0.0004 * st
        if "folds" in m:
            f = m["folds"](p, t.q)
            h = h + 0.0024 * f
            col = col * (1 + 0.08 * np.clip(f, -1, 1))[:, None]
        return col, h, 0.34 + 0.14 * (1 - cr), 0.0, 0.9

    def steel(self, t):
        m, p = t.mat, t.p
        n = fbm(f32(p * 60), 3)
        dent = np.abs(noise(f32(p * 42)) - 0.5) * 2
        col = mix(m["b"], m["a"], smooth(0.2, 0.75, n))
        return col, 0.0012 * dent + 0.0004 * n, 0.36 + 0.18 * n, 0.8, 0.8

    def plain(self, t):
        """Horn, buttons, noses, petals: even colour from root (b) to tip (a), smooth."""
        m, p = t.mat, t.p
        k = np.clip(t.q[:, 0], 0, 1)
        n = fbm(f32(p * 50), 2)
        g = strands(f32(p), f32(np.tile([0.3, 1.0, 0.2], (len(p), 1))), 120, 0.02) if m.get("grain") else n
        col = mix(m["b"], m["a"], k) * (0.90 + 0.18 * g[:, None])
        return col, m.get("deep", 0.0004) * g, m.get("rough", 0.4), m.get("metal", 0.0), m.get("rim", 0.8)


COPPER = ([0.42, 0.115, 0.03], [0.80, 0.32, 0.085], [1.0, 0.60, 0.24])


def hair(size, tones=COPPER):
    """Four strips of locks side by side: along the picture's height from root to tip. tones: root, middle, tip."""
    v, u = np.meshgrid((np.arange(size) + 0.5) / size, (np.arange(size) + 0.5) / size, indexing="ij")
    k = np.floor(u * 4)
    x = (u * 4) % 1
    P = lambda fx, fy, o: noise(f32(np.stack([np.cos(x * 2 * np.pi).ravel() * fx + k.ravel() * 9.7 + o, np.sin(x * 2 * np.pi).ravel() * fx + o, v.ravel() * fy + k.ravel() * 3.3], 1))).reshape(size, size)
    big, mid, fine = P(1.6, 1.2, 0.0), P(5.0, 1.8, 5.0), P(15.0, 2.6, 11.0)
    s = 0.40 * big + 0.36 * mid + 0.24 * fine
    s = np.clip((s - 0.5) * 2.6 + 0.5, 0, 1)
    tone = np.clip(0.18 + 0.62 * v + 0.75 * (s - 0.5), 0, 1)[..., None]
    a, b, c = (np.array(x) for x in tones)
    col = np.where(tone < 0.55, a + (b - a) * (tone / 0.55), b + (c - b) * ((tone - 0.55) / 0.45))
    h = 0.0060 * big + 0.0040 * mid + 0.0016 * fine
    return col, h, 0.42 + 0.16 * (1 - s), 0.0, 1.0


GREEN = ([0.02, 0.24, 0.22], [0.10, 0.62, 0.50], [0.45, 0.70, 0.30])


def eye(size, tones=GREEN):
    """The iris in the lower left three quarters, plain colours for lashes and brows at the right."""
    v, u = np.meshgrid((np.arange(size) + 0.5) / size, (np.arange(size) + 0.5) / size, indexing="ij")
    x, y = (u / 0.75 - 0.5) * 2, (v / 0.75 - 0.5) * 2
    r = np.hypot(x, y) * 1.95  # angle from the middle, radians
    a = np.arctan2(-y, x)
    col = np.tile([0.965, 0.955, 0.94], (size, size, 1))
    m = lambda c, k: col * (1 - k[..., None]) + np.array(c) * k[..., None]
    col = m([0.80, 0.70, 0.70], smooth(0.8, 1.5, r) * 0.7)
    I = 0.72
    ang = np.stack([np.cos(a).ravel() * 7, np.sin(a).ravel() * 7, r.ravel() * 2.0], 1)
    fib = noise(f32(ang)).reshape(size, size) * 0.55 + noise(f32(ang * [3, 3, 1.5] + 7)).reshape(size, size) * 0.45
    fib = np.clip((fib - 0.5) * 2.4 + 0.5, 0, 1)
    k = np.clip(r / I, 0, 1)
    low = 0.5 + 0.5 * np.clip(y / 0.36, -1, 1)
    d0, d1, d2 = (np.array(x) for x in tones)
    iris = d0 + (d1 - d0) * (0.25 + 0.55 * fib + 0.2 * low)[..., None]
    iris = iris + d2 * (np.exp(-((k - 0.52) / 0.13) ** 2) * fib * 0.55)[..., None] + (d1 * 0.9) * (smooth(0.35, 1.0, low) * smooth(0.35, 0.8, k) * (1 - smooth(0.86, 0.97, k)) * 0.55)[..., None]
    iris = iris * (1 - 0.85 * smooth(0.82, 0.98, k))[..., None] * (1 - 0.45 * smooth(0.15, -0.3, y))[..., None]
    pup = 1 - smooth(0.38, 0.43, k)
    iris = iris * (1 - pup[..., None]) + np.array([0.01, 0.02, 0.03]) * pup[..., None]
    e = 1 - smooth(I - 0.02, I + 0.03, r)
    col = col * (1 - e[..., None]) + iris * e[..., None]
    for hx, hy, rad, s in ((0.13, -0.17, 0.085, 1.0), (-0.15, 0.17, 0.045, 0.75)):
        g = (1 - smooth(rad * 0.75, rad, np.hypot(x - hx, y - hy))) * s
        col = col * (1 - g[..., None]) + g[..., None]
    col = col * (1 - 0.35 * smooth(-0.25, -0.62, y))[..., None]  # the shade of the upper lid
    side = u > 0.77
    n = noise(f32(np.stack([u.ravel() * 90, v.ravel() * 9, u.ravel() * 0], 1))).reshape(size, size)
    col[side & (v < 0.5)] = [0.10, 0.045, 0.035]
    col[side & (v >= 0.5)] = (np.array([0.50, 0.17, 0.05]) * (0.75 + 0.5 * n)[..., None])[side & (v >= 0.5)]
    rough = np.where(side, 0.7, 0.06)
    return np.clip(col, 0, 1), np.zeros((size, size)), rough, 0.0, np.where(side, 0.4, 0.15)

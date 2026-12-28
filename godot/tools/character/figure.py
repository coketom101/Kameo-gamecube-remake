"""From the free body to one of our figures: larger head and eyes, our bones, our size."""
import numpy as np

import human
from forge import smooth, unit

BONES = {  # name: (parent, joint of the free body)
    "hips": ("", "pelvis"), "spine": ("hips", "spine-3"), "chest": ("spine", "spine-2"), "neck": ("chest", "neck"), "head": ("neck", "head"),
    **{b + s: (p + (s if p not in ("chest", "hips") else ""), "%s-" % s[1] + j) for s in ("_l", "_r") for b, p, j in (
        ("clav", "chest", "clavicle"), ("arm", "clav", "shoulder"), ("fore", "arm", "elbow"), ("hand", "fore", "hand"), ("fing1", "hand", "finger-3-1"), ("fing2", "fing1", "finger-3-2"),
        ("thumb1", "hand", "finger-1-1"), ("thumb2", "thumb1", "finger-1-2"), ("leg", "hips", "upper-leg"), ("shin", "leg", "knee"), ("foot", "shin", "ankle"), ("toe", "foot", "foot-1"))}}
FROM = {"pelvis": "hips", "Root": "hips", "spine_01": "spine", "spine_02": "chest", "spine_03": "chest", "neck_01": "neck", "head": "head", "clavicle": "clav", "upperarm": "arm", "lowerarm": "fore", "hand": "hand",
        "thigh": "leg", "calf": "shin", "foot": "foot", "ball": "toe", "thumb_01": "thumb1", "thumb_02": "thumb2", "thumb_03": "thumb2",
        **{f + "_01": "fing1" for f in ("index", "middle", "ring", "pinky")}, **{f + n: "fing2" for f in ("index", "middle", "ring", "pinky") for n in ("_02", "_03")}}


class Figure:
    def __init__(self, shape, head=1.4, eyes=1.3, hands=1.0, tall=1.5, legs=1.0, extra=(), short=0.02, wide=1.3):
        H = self.H = human.Human(shape)
        self.bones = list(BONES) + [e[0] for e in extra]
        self.parent = {b: p for b, (p, _) in BONES.items()}
        self.parent.update({e[0]: e[1] for e in extra})
        W = np.zeros((len(H.v), len(self.bones)))
        for i, b in enumerate(H.bones):
            base, s = (b[:-2], b[-2:]) if b[-2:] in ("_l", "_r") else (b, "")
            W[:, self.bones.index(FROM[base] + s)] += H.W[:, i]
        self.W = W / np.maximum(W.sum(1, keepdims=True), 1e-9)
        w = lambda *n: self.W[:, [self.bones.index(x) for x in n]].sum(1)
        v = H.v
        neck, up = H.joint("neck"), w("head") + w("neck") * smooth(H.joint("neck")[1] - 0.01, H.joint("head")[1], v[:, 1])
        helper = np.zeros(len(v), bool)
        for n in ("helper-l-eye", "helper-r-eye", "helper-l-eyelashes-1", "helper-l-eyelashes-2", "helper-r-eyelashes-1", "helper-r-eyelashes-2", "helper-upper-teeth", "helper-lower-teeth", "helper-tongue", "helper-hair",
                  "joint-head", "joint-head-2", "joint-l-eye", "joint-r-eye", "joint-mouth", "joint-jaw"):
            helper[H.span(n)] = True
        up = np.where(helper, 1.0, up)[:, None]
        self.steps = []

        def warp(f):
            H.v = f(H.v, None)
            self.steps.append(f)
        pivot = neck + [0, 0.012, 0.01]
        H.v = v + (v - pivot) * (np.array([head, head * 0.98, head]) - 1) * up - np.array([0, short, 0]) * np.maximum(up, w("neck")[:, None] * smooth(neck[1] - 0.03, neck[1] + 0.05, v[:, 1])[:, None])
        # the eyes: a ball round each eye grows evenly, so the eyeball stays round
        self.eye = {}
        before = H.v.copy()
        for s in "lr":
            c = H.v[H.span("helper-%s-eye" % s)]
            mid, r = (c.max(0) + c.min(0)) / 2, (c[:, 0].max() - c[:, 0].min()) / 2
            on = np.concatenate([H.span("body")] + [H.span("helper-%s-%s" % (s, n)) for n in ("eye", "eyelashes-1", "eyelashes-2")] + [H.span("joint-%s-eye" % s)])
            d = np.linalg.norm((H.v[on] - mid) * [0.85, 1, 0.8], axis=1) / r
            k = (eyes - 1) * (1 - np.clip((d - 1.15) / 3.6, 0, 1) ** 0.7) ** 1.6
            side = np.where(before[on, 0] * mid[0] < 0, 0, 1) * smooth(0, 1.15 * r, np.abs(before[on, 0]))
            k = (k * (side + (1 - side) * (d < 1.2)))[:, None]
            H.v[on] += (before[on] - mid) * k
            self.eye[s] = [mid, r * eyes]
            # the lids open wider than on a real face
            d = np.linalg.norm((H.v[on] - mid) / (r * eyes) * [0.8, 0.8, 0.5], axis=1)
            H.v[on, 1] += (H.v[on, 1] - mid[1]) * (wide - 1) * (1 - smooth(0.8, 1.5, d))
        self.soften(before)
        self.close_mouth()
        for s in "lr":
            j = H.joint(s + "-hand")
            H.v += (H.v - j) * (hands - 1) * w("hand_" + s, "fing1_" + s, "fing2_" + s, "thumb1_" + s, "thumb2_" + s)[:, None]
        ground = H.v[H.span("body"), 1].min()
        k = tall / (H.v[H.span("body"), 1].max() - ground)
        put = lambda p: (p - [0, ground, 0]) * k
        H.v = put(H.v)
        self.eye = {s: (put(c), r * k) for s, (c, r) in self.eye.items()}
        if len(self.lips):
            self.lips = np.c_[self.lips[:, 0] * k, (self.lips[:, 1:] - ground) * k]
        self.v = H.v
        self.J = {b: H.joint(j) for b, (_, j) in BONES.items()}
        self.J.update({e[0]: np.array(e[2]) for e in extra})
        for b in self.J:  # a symmetric skeleton
            if b.endswith("_l") and b in BONES:
                m = (self.J[b] + self.J[b[:-2] + "_r"] * [-1, 1, 1]) / 2
                self.J[b], self.J[b[:-2] + "_r"] = m, m * [-1, 1, 1]

    def mouth(self):
        """Where the teeth meet, at the front."""
        H = self.H
        a, b = H.v[H.span("helper-upper-teeth")], H.v[H.span("helper-lower-teeth")]
        return np.array([0, (a[:, 1].min() + b[:, 1].max()) / 2, a[:, 2].max()])

    def soften(self, before):
        """Evens the skin round the enlarged eyes out; the lids, the nose and the mouth stay crisp."""
        from forge import Part
        H = self.H
        b = H.span("body")
        p = Part(H.v[: b[-1] + 1], H.faces("body"))
        v = p.v
        d = np.min([np.linalg.norm(v - c, axis=1) / r for c, r in self.eye.values()], 0)
        front = smooth(-0.02, 0.03, v[:, 2] - self.eye["l"][0][2] + 0.09)
        nose = self.mouth()
        near = np.minimum(np.linalg.norm((v - nose) * [0.7, 1, 0.6], axis=1) / 0.055, np.linalg.norm((v - (nose + [0, 0.036, 0.0])) * [1.7, 0.8, 0.6], axis=1) / 0.035)
        w = np.where(v[:, 1] < self.eye["l"][0][1] - 0.4 * self.eye["l"][1], smooth(1.15, 1.35, d), smooth(1.3, 1.65, d)) * (1 - smooth(2.5, 3.7, d)) * front * smooth(0.8, 1.3, near)
        p.relax(12, 0.5, w)
        under = np.zeros(len(v))
        for c, r in self.eye.values():
            q = (p.v - c) / r
            dd = np.linalg.norm(q * [0.85, 1, 0.8], axis=1)
            under = np.maximum(under, smooth(1.12, 1.3, dd) * (1 - smooth(2.8, 3.8, dd)) * smooth(-0.25, -0.6, q[:, 1]) * smooth(0.0, 0.5, q[:, 2]))
        tip = self.depth(0, nose[1] + 0.040)
        q = p.v - np.array([0, nose[1] + 0.040, tip])
        p.relax(7, 0.5, np.exp(-(np.linalg.norm(q * [1, 1, 0.8], axis=1) / 0.022) ** 2))
        crisp = np.minimum(np.linalg.norm((v - nose) / [0.046, 0.025, 0.09], axis=1), np.linalg.norm((v - (nose + [0, 0.038, 0.0])) / [0.019, 0.034, 0.06], axis=1))
        p.relax(90, 0.6, under * smooth(0.9, 1.25, crisp))
        H.v[: b[-1] + 1] = p.v

    def close_mouth(self):
        """The free face rests with its lips apart: finds the gap by looking at it from the front, and closes it."""
        H = self.H
        nb = H.span("body")[-1] + 1
        v = H.v[:nb]
        m = self.mouth()
        t = H.faces("body")
        t = np.concatenate([t[:, [0, 1, 2]], t[:, [0, 2, 3]]])
        c = v[t].mean(1)
        t = t[(np.abs(c[:, 0]) < 0.05) & (np.abs(c[:, 1] - m[1]) < 0.05) & (c[:, 2] > m[2] - 0.06)]
        a, b, d = (v[t[:, i]] for i in range(3))
        det = (b[:, 0] - a[:, 0]) * (d[:, 1] - a[:, 1]) - (d[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1])
        ok = np.abs(det) > 1e-12
        a, b, d, det = a[ok], b[ok], d[ok], det[ok]
        ys = np.arange(-0.012, 0.014, 0.0003) + m[1]
        line = []
        for x in np.linspace(-0.030, 0.030, 31):
            z = np.full(len(ys), -9.0)
            for i, y in enumerate(ys):
                u = ((x - a[:, 0]) * (d[:, 1] - a[:, 1]) - (d[:, 0] - a[:, 0]) * (y - a[:, 1])) / det
                w = ((b[:, 0] - a[:, 0]) * (y - a[:, 1]) - (x - a[:, 0]) * (b[:, 1] - a[:, 1])) / det
                k = (u >= 0) & (w >= 0) & (u + w <= 1)
                if k.any():
                    z[i] = (a[k, 2] + u[k] * (b[k, 2] - a[k, 2]) + w[k] * (d[k, 2] - a[k, 2])).max()
            front = np.median(z[z > -1])
            dark = np.where(z < front - 0.009)[0]
            if len(dark):
                line.append([x, ys[dark[0]], ys[dark[-1]]])
        self.lips = line = np.array(line)
        if len(line) < 3:
            return
        lo, hi = np.interp(v[:, 0], line[:, 0], line[:, 1]), np.interp(v[:, 0], line[:, 0], line[:, 2])
        g, y0 = (hi - lo) + 0.0006, lo * 0.4 + hi * 0.6
        dy = v[:, 1] - y0
        k = (1 - smooth(0.004, 0.022, np.abs(dy))) * (1 - smooth(line[-1, 0], line[-1, 0] + 0.012, np.abs(v[:, 0]))) * (v[:, 2] > m[2] - 0.05)
        v[:, 1] -= np.where(dy > 0, 0.4, -0.6) * g * k * smooth(0, 0.0006, np.abs(dy))
        H.v[:nb] = v

    def depth(self, x, y):
        """The skin furthest forward at (x, y)."""
        H = self.H
        v, t = H.v, H.faces("body")
        t = np.concatenate([t[:, [0, 1, 2]], t[:, [0, 2, 3]]])
        a, b, d = (v[t[:, i]] for i in range(3))
        det = (b[:, 0] - a[:, 0]) * (d[:, 1] - a[:, 1]) - (d[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1]) + 1e-15
        u = ((x - a[:, 0]) * (d[:, 1] - a[:, 1]) - (d[:, 0] - a[:, 0]) * (y - a[:, 1])) / det
        w = ((b[:, 0] - a[:, 0]) * (y - a[:, 1]) - (x - a[:, 0]) * (b[:, 1] - a[:, 1])) / det
        k = (u >= 0) & (w >= 0) & (u + w <= 1)
        return (a[k, 2] + u[k] * (b[k, 2] - a[k, 2]) + w[k] * (d[k, 2] - a[k, 2])).max() if k.any() else -9.0

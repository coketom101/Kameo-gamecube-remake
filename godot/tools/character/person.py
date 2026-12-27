"""What every remade figure is made with: cutting cloth from the free body, leaves, loops, rings and places on the skin."""
import numpy as np
from scipy.ndimage import gaussian_filter1d  # noqa: F401

from forge import Part, grid, outwards, smooth, unit  # noqa: F401

Y = np.array([0, 1.0, 0])


class Person:
    def put(self, p, look, tex=None, bone=None, dens=1.0, name=""):
        """Adds a part. bone: one bone, {bone: share}, or None for the weights of the skin below."""
        p.look, p.dens, p.name = look, dens, name or look
        p.tex = tex or p.tex
        if isinstance(bone, str):
            bone = {bone: 1.0}
        if bone:
            p.W = np.zeros((len(p.v), len(self.B)))
            for b, w in bone.items():
                p.W[:, self.B.index(b)] = w
        elif p.W is None:
            p.W = self.skin.at(p.v)
        self.parts.append(p)
        return p

    def w(self, W, *n):
        return W[:, [self.B.index(x) for x in n]].sum(1)

    def cut(self, group, keep, look, **k):
        """A piece of the free body or of its tights, with the free body's own flat map as chart."""
        H = self.F.H
        on = H.g == group
        f, fuv = H.f[on], H.fuv[on]
        t, tu = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]), np.concatenate([fuv[:, [0, 1, 2]], fuv[:, [0, 2, 3]]])
        key, inv = np.unique(np.stack([t.ravel(), tu.ravel()], 1), axis=0, return_inverse=True)
        p = Part(self.F.v[key[:, 0]], inv.reshape(-1, 3), self.F.W[key[:, 0]], look=look, uv=H.uv[key[:, 1]])
        p.src = key[:, 0]
        m = keep(p)
        return p.take(m[p.f].any(1))

    def along(self, p, a, b):
        """How far along the limb from joint a to joint b."""
        J = self.F.J
        d = J[b] - J[a]
        return ((p - J[a]) @ d) / (d @ d)

    def petal(self, root, down, out, long, wide, curl=0.0, cup=0.25, n=12, m=6, tip=0.0, stem=0.25, fold=0.0, point=False):
        """A leaf: root, where it grows to, which way its face looks. q = (along, across)."""
        down, out = unit(np.asarray(down, float)), np.asarray(out, float)
        s = unit(np.cross(down, out))
        out = np.cross(s, down)
        t = np.linspace(0, 1, n + 1)
        a = np.cumsum(np.r_[0, np.full(n, long / n)])
        turn = curl * t
        cx = np.r_[0, np.cumsum(np.cos((turn[1:] + turn[:-1]) / 2) * long / n)]
        cz = np.r_[0, np.cumsum(np.sin((turn[1:] + turn[:-1]) / 2) * long / n)]
        w = wide * (stem + (1 - stem) * np.sin(np.pi * np.clip(t * 0.72 + 0.10, 0, 1)) ** 0.8) * (1 - smooth(0.62, 1.0, t) ** 1.25 * (1 - tip)) 
        if point:
            w = w * smooth(-0.02, 0.32, t) ** 0.7
        x = np.linspace(-1, 1, m + 1)
        P = np.asarray(root, float) + cx[:, None, None] * down + cz[:, None, None] * out + (w[:, None] * x)[..., None] * s
        P = P + ((w[:, None] * (-cup * x * x + fold * (1 - np.abs(x)) * 0.35)))[..., None] * out
        p = grid(P)
        if (p.normals() @ out).sum() < 0:
            p.f = p.f[:, ::-1].copy()
        return p

    def smooth_loop(self, c, n, points=0):
        if points:
            s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
            c = np.stack([np.interp(np.linspace(0, s[-1], points + 1), s, c[:, i]) for i in range(3)], 1)
        c = c[:-1].copy()
        for _ in range(n):
            c = (np.roll(c, 1, 0) + 2 * c + np.roll(c, -1, 0)) / 4
        return np.r_[c, c[:1]]

    def circle(self, c, a, b, n):
        t = np.linspace(0, 2 * np.pi, n + 1)
        return np.asarray(c) + np.stack([np.sin(t) * a, np.cos(t) * b, t * 0], 1)

    def ring(self, p, y, n=48):
        """The outline of a part at a height, evenly spaced, starting at the back."""
        sel = p.v[np.abs(p.v[:, 1] - y) < 0.022]
        c = sel[:, [0, 2]].mean(0)
        a = np.arctan2(sel[:, 0] - c[0], sel[:, 2] - c[1])
        r = np.hypot(sel[:, 0] - c[0], sel[:, 2] - c[1])
        t = np.linspace(-np.pi, np.pi, n + 1)
        R = []
        for x in t:
            d = np.abs((a - x + np.pi) % (2 * np.pi) - np.pi)
            w = np.exp(-(d / 0.10) ** 2)
            R.append((r * w).sum() / w.sum())
        R = np.array(R)
        R[-1] = R[0]
        return np.stack([c[0] + np.sin(t) * R, np.full(n + 1, y), c[1] + np.cos(t) * R], 1)

    def front(self, p, y):
        m = (np.abs(p.v[:, 1] - y) < 0.03) & (np.abs(p.v[:, 0]) < 0.03) & (p.v[:, 2] > 0)
        w = np.exp(-((p.v[m, 1] - y) / 0.012) ** 2 - (p.v[m, 0] / 0.012) ** 2)
        return (p.v[m, 2] * w).sum() / w.sum()

    def brow_on(self, b):
        """Lays a curve onto the skin of the face."""
        F = self.F
        v = F.v[F.H.span("body")]
        for i, x in enumerate(b):
            m = np.hypot(v[:, 0] - x[0], v[:, 1] - x[1]) < 0.012
            m &= v[:, 2] > 0
            if m.any():
                w = np.exp(-(np.hypot(v[m, 0] - x[0], v[m, 1] - x[1]) / 0.006) ** 2)
                b[i, 2] = (v[m, 2] * w).sum() / w.sum() + 0.0022

    def skull(self, d, h):
        """The point on the head in direction d, h above the skin. Below the ears it goes on as a cylinder."""
        d = unit(np.asarray(d, float))
        dd, i = self._t.query(d, 60)
        w = np.exp(-(dd / 0.16) ** 2) + 1e-6
        r = (self._r[i] * w).sum(-1) / w.sum(-1)
        return self.mid + d * (r + h)[..., None]

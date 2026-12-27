"""Building blocks for a clothed figure: skin and cloth cut from the free body, petals, locks of hair, straps and tubes.
Every Part is a triangle mesh with skin weights and with design coordinates q, which its surface (colour, relief) is drawn from."""
import numpy as np
from scipy.sparse import coo_matrix, diags
from scipy.spatial import cKDTree


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def smooth(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def tris(f):
    f = np.asarray(f)
    if f.shape[1] == 3:
        return f
    q = f[f[:, 3] >= 0]
    return np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]], f[f[:, 3] < 0][:, :3]])


def weld(v, eps=1e-5):
    return np.unique(np.round(v / eps).astype(np.int64), axis=0, return_inverse=True)[1].ravel()


def normals(v, f, key=None):
    key = weld(v) if key is None else key
    n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    a = np.zeros((key.max() + 1, 3))
    for i in range(3):
        np.add.at(a, key[f[:, i]], n)
    return unit(a)[key]


class Part:
    def __init__(self, v, f, W=None, q=None, look="", tex="cloth", dens=1.0, uv=None, c=None):
        self.v, self.f = np.asarray(v, float), tris(f).astype(int)
        n = len(self.v)
        self.W = W
        self.q = np.zeros((n, 2)) if q is None else np.asarray(q, float)
        self.look, self.tex, self.dens = look, tex, dens
        self.uv = uv        # charts it brings along (any scale), or None to be unwrapped
        self.c = np.ones((n, 3)) if c is None else c
        self.shapes = {}    # blend shapes: name -> moved positions

    def take(self, keep):
        """Only the triangles for which keep is true."""
        f = self.f[keep]
        used, inv = np.unique(f, return_inverse=True)
        p = Part(self.v[used], inv.reshape(-1, 3), None if self.W is None else self.W[used], self.q[used], self.look, self.tex, self.dens, None if self.uv is None else self.uv[used], self.c[used])
        p.shapes = {k: x[used] for k, x in self.shapes.items()}
        for k in ("src", "deep"):
            if hasattr(self, k):
                setattr(p, k, getattr(self, k)[used])
        return p

    def normals(self):
        return normals(self.v, self.f)

    def edges(self):
        e = np.concatenate([self.f[:, [0, 1]], self.f[:, [1, 2]], self.f[:, [2, 0]]])
        return e

    def rims(self):
        """Loops of open edges, as lists of vertex numbers (welded)."""
        key = weld(self.v)
        first = np.full(key.max() + 1, -1)
        first[key[::-1]] = np.arange(len(key))[::-1]
        e = key[self.edges()]
        m = key.max() + 1
        code, rev = e[:, 0] * m + e[:, 1], e[:, 1] * m + e[:, 0]
        b = e[~np.isin(code, rev)]
        nxt = dict(b.tolist())
        out = []
        while nxt:
            a, z = nxt.popitem()
            loop = [a, z]
            while z in nxt:
                z = nxt.pop(z)
                loop.append(z)
            if len(loop) > 3:
                out.append(first[np.array(loop)])
        return out

    def relax(self, n=1, k=0.5, w=None, pin=True):
        """Evens the surface out; open edges only slide along themselves."""
        key = weld(self.v)
        m = key.max() + 1
        e = key[self.edges()]
        A = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(m, m)).tocsr()
        A = ((A + A.T) > 0).astype(float)
        if pin:
            rim = np.zeros(m, bool)
            rims = self.rims()
            for r in rims:
                rim[key[r]] = True
            A = diags((~rim).astype(float)) @ A
            for r in rims:
                r = key[r]
                A = A + coo_matrix((np.ones(2 * len(r) - 2), (np.r_[r[1:], r[:-1]], np.r_[r[:-1], r[1:]])), shape=(m, m))
        d = np.asarray(A.sum(1)).ravel()
        A = diags(1 / np.maximum(d, 1)) @ A
        p = np.zeros((m, 3))
        p[key] = self.v
        kk = np.full(m, k)
        if w is not None:
            kk[key] = k * w
        for _ in range(n):
            p = p + (A @ p - p) * kk[:, None]
        self.v = p[key]
        return self

    def inflate(self, t):
        self.v = self.v + self.normals() * (t[:, None] if np.ndim(t) else t)
        return self

    def clip(self, s):
        """Cuts along s = 0 and keeps the side where s < 0. The cut is exact, not along the edges of the mesh."""
        f, sf = self.f, s[self.f]
        inside = sf < 0
        k = inside.sum(1)
        out, verts, extra = [f[k == 3]], [], {}
        base = len(self.v)
        pairs, lam = [], []

        def cut(a, b):
            c = (min(a, b), max(a, b))
            if c not in extra:
                extra[c] = base + len(pairs)
                pairs.append(c)
                lam.append(s[c[0]] / (s[c[0]] - s[c[1]]))
            return extra[c]
        new = []
        for t, i in zip(f[(k == 1) | (k == 2)], inside[(k == 1) | (k == 2)]):
            if i.sum() == 1:
                j = int(np.argmax(i))
                a, b, c = t[j], t[(j + 1) % 3], t[(j + 2) % 3]
                new.append([a, cut(a, b), cut(a, c)])
            else:
                j = int(np.argmin(i))
                a, b, c = t[j], t[(j + 1) % 3], t[(j + 2) % 3]
                x, y = cut(a, b), cut(a, c)
                new += [[x, b, c], [x, c, y]]
        if new:
            out.append(np.array(new))
        P, L = np.array(pairs, int).reshape(-1, 2), np.array(lam)[:, None]

        def ex(x):
            return None if x is None else np.concatenate([x, x[P[:, 0]] * (1 - L) + x[P[:, 1]] * L]) if len(P) else x
        p = Part(ex(self.v), np.concatenate(out), ex(self.W), ex(self.q), self.look, self.tex, self.dens, ex(self.uv), ex(self.c))
        p.shapes = {k_: ex(x) for k_, x in self.shapes.items()}
        return p.take(np.ones(len(p.f), bool))

    def hem(self, depth):
        """Gives cloth its thickness: the open edges turn inwards."""
        key = weld(self.v)
        m = key.max() + 1
        e = self.edges()
        code, rev = key[e[:, 0]] * m + key[e[:, 1]], key[e[:, 1]] * m + key[e[:, 0]]
        b = e[~np.isin(code, rev)]
        nrm = self.normals()
        used, inv = np.unique(b, return_inverse=True)
        inv = inv.reshape(-1, 2)
        n0 = len(self.v)
        # the wall gets its own upper ring, so the edge stays crisp
        ring, low = self.v[used], self.v[used] - nrm[used] * depth
        g = lambda x: None if x is None else np.concatenate([x, x[used], x[used]])
        f = np.concatenate([np.column_stack([n0 + inv[:, 1], n0 + inv[:, 0], n0 + len(used) + inv[:, 0]]), np.column_stack([n0 + inv[:, 1], n0 + len(used) + inv[:, 0], n0 + len(used) + inv[:, 1]])])
        self.W, self.q, self.c = g(self.W), g(self.q), g(self.c)
        if self.uv is not None:
            self.uv = g(self.uv)
        self.v, self.f = np.concatenate([self.v, ring, low]), np.concatenate([self.f, f])
        return self

    def add(self, other):
        n = len(self.v)
        p = Part(np.concatenate([self.v, other.v]), np.concatenate([self.f, other.f + n]), None if self.W is None else np.concatenate([self.W, other.W]), np.concatenate([self.q, other.q]), self.look, self.tex, self.dens,
                 None if self.uv is None else np.concatenate([self.uv, other.uv]), np.concatenate([self.c, other.c]))
        return p


def grid(P, closed=False, flip=False, **k):
    """A sheet or a tube from rows of points P[i, j]; q = (along, across), 0..1."""
    a, b = P.shape[:2]
    i, j = np.meshgrid(np.arange(a - 1), np.arange(b - 1), indexing="ij")
    n = lambda x, y: (x * b + y).ravel()
    f = np.stack([n(i, j), n(i, j + 1), n(i + 1, j + 1), n(i + 1, j)], 1)
    if flip:
        f = f[:, ::-1]
    u, w = np.meshgrid(np.linspace(0, 1, a), np.linspace(0, 1, b), indexing="ij")
    return Part(P.reshape(-1, 3), f, q=np.stack([u.ravel(), w.ravel()], 1), **k)


def spline(pts, n):
    """An even, smooth curve through points."""
    from scipy.interpolate import CubicSpline
    p = np.asarray(pts, float)
    t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1) ** 0.7)]
    c = CubicSpline(t, p)
    fine = c(np.linspace(0, t[-1], 400))
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(fine, axis=0), axis=1))]
    return np.stack([np.interp(np.linspace(0, s[-1], n), s, fine[:, i]) for i in range(3)], 1)


def frames(c, up):
    """Along a curve: tangent, side and up; `up` is one direction or one for each point."""
    t = unit(np.gradient(c, axis=0))
    u = np.broadcast_to(np.asarray(up, float), c.shape)
    u = unit(u - t * (u * t).sum(1, keepdims=True))
    return t, np.cross(t, u), u


def tube(c, wide, thick, up, sides=8, shape=None, close=True, **k):
    """A tube along a curve. wide, thick: half sizes along it; shape(angle) may dent the round section."""
    c = np.asarray(c, float)
    _, s, u = frames(c, up)
    a = np.linspace(0, 2 * np.pi, sides + 1)
    r = np.ones(sides + 1) if shape is None else shape(a)
    P = c[:, None] + s[:, None] * (np.cos(a) * r)[None, :, None] * np.reshape(np.broadcast_to(wide, len(c)), (-1, 1, 1)) + u[:, None] * (np.sin(a) * r)[None, :, None] * np.reshape(np.broadcast_to(thick, len(c)), (-1, 1, 1))
    P[:, -1] = P[:, 0]
    return outwards(grid(P, **k), np.repeat(c, sides + 1, 0))


def outwards(p, core):
    """Turns the triangles so that the surface looks away from its core."""
    if ((p.v - core) * p.normals()).sum() < 0:
        p.f = p.f[:, ::-1].copy()
    return p


def ball(centre, r, rows=10, cols=16, squash=(1, 1, 1), **k):
    a, b = np.linspace(0, np.pi, rows + 1), np.linspace(0, 2 * np.pi, cols + 1)
    P = np.stack([np.sin(a)[:, None] * np.sin(b)[None], np.repeat(np.cos(a)[:, None], cols + 1, 1), np.sin(a)[:, None] * np.cos(b)[None]], -1)
    P[:, -1] = P[:, 0]
    return outwards(grid(np.asarray(centre) + P * r * np.asarray(squash), **k), np.asarray(centre, float))


class Skin:
    """Weights for parts that were not cut from the body: taken from the nearest skin."""

    def __init__(self, v, W):
        self.t, self.W = cKDTree(v), W

    def at(self, p, k=6):
        d, i = self.t.query(p, k)
        w = 1 / (d + 1e-4)
        return (self.W[i] * w[..., None]).sum(1) / w.sum(1)[:, None]

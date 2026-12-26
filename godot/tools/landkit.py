"""Shared by the world generators: value noise, smooth steps, distance to a path, a tiling blur."""
import numpy as np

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


def blur(a, n):
    k = np.ones(2 * n + 1) / (2 * n + 1); p = np.pad(a, n, "edge"); p = np.apply_along_axis(np.convolve, 0, p, k, "valid"); return np.apply_along_axis(np.convolve, 1, p, k, "valid")

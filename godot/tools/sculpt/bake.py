"""Texture baking for sculpted characters. Every texel of the unwrapped low-poly mesh is projected onto the full-detail
clay, which gives it colour, soft shadow, surface kind and grain (hair strands, fur, weave, cracks). Output per clay stage:
  <name>_<stage>_a.png  colour with baked shadow        <name>_<stage>_n.png  tangent-space normal map
  <name>_<stage>_m.png  R soft rim, G roughness, B metal
"""
import os

import bpy
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter, label, map_coordinates

_rng = np.random.default_rng(7)
N = 64
_vol = gaussian_filter(_rng.random((N, N, N)).astype(np.float32), 0.7, mode="wrap")
_vol = np.clip((_vol - _vol.mean()) / _vol.std() * 0.22 + 0.5, 0, 1).astype(np.float32)


_spots = _rng.random((8192, 4)).astype(np.float32) * (0.8, 0.8, 0.8, 1) + (0.1, 0.1, 0.1, 0)
_spots = _spots.astype(np.float32)


# a turned lattice, so grain never lines up with the axes
_turn = np.linalg.qr(np.array([[0.61, 0.33, -0.72], [-0.48, 0.87, 0.09], [0.55, 0.41, 0.71]]))[0].astype(np.float32)


def noise(p):
    """Smooth periodic noise, one cell per unit, 0..1."""
    p = p @ _turn
    f = np.floor(p)
    t = (p - f).astype(np.float32)
    i = f.astype(np.int32) % N
    j = (i + 1) % N
    t = t * t * (3 - 2 * t)
    x, y, z = t[:, 0], t[:, 1], t[:, 2]
    v = _vol

    def lx(b, c):
        a0 = v[i[:, 0], b, c]
        return a0 + (v[j[:, 0], b, c] - a0) * x
    c0 = lx(i[:, 1], i[:, 2]); c0 = c0 + (lx(j[:, 1], i[:, 2]) - c0) * y
    c1 = lx(i[:, 1], j[:, 2]); c1 = c1 + (lx(j[:, 1], j[:, 2]) - c1) * y
    return c0 + (c1 - c0) * z


def fbm(p, o=3):
    return sum(noise(p * 2 ** k + 17.3 * k) * 0.5 ** k for k in range(o)) / sum(0.5 ** k for k in range(o))


def strands(p, d, freq, length, steps=14):
    """Noise smeared along the direction field d: reads as strands that follow it."""
    a = np.zeros(len(p), np.float32)
    for k in range(steps):
        a += noise((p + d * ((k / (steps - 1) - 0.5) * length)) * freq)
    a /= steps
    return np.clip((a - 0.5) * 3.6 + 0.5, 0, 1)


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    return a + (b - a) * t[:, None]


def unwrap(ob, dense):
    """UVs for the mesh; faces for which dense(points) > 1 get that much more texture."""
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.0, area_weight=0.6)
    bpy.ops.uv.average_islands_scale()
    bpy.ops.object.mode_set(mode="OBJECT")
    me = ob.data
    if dense:
        n = len(me.loops)
        uv = np.empty(n * 2, np.float32); me.uv_layers.active.data.foreach_get("uv", uv); uv = uv.reshape(-1, 2)
        vi = np.empty(n, np.int32); me.loops.foreach_get("vertex_index", vi)
        key = np.unique(np.column_stack([vi, np.round(uv * 1e5).astype(np.int64)]), axis=0, return_inverse=True)[1].ravel()
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components
        t = key.reshape(-1, 3)
        m = key.max() + 1
        g = coo_matrix((np.ones(len(t) * 2), (np.r_[t[:, 0], t[:, 1]], np.r_[t[:, 1], t[:, 2]])), shape=(m, m))
        lab = connected_components(g, directed=False)[1][key]
        co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
        s = dense(np.stack([-co[:, 0], co[:, 2], co[:, 1]], -1))[vi]
        k = np.bincount(lab, s) / np.bincount(lab)
        uv *= k[lab][:, None]
        me.uv_layers.active.data.foreach_set("uv", uv.ravel())
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(margin=0.003, rotate=True, shape_method="CONCAVE")
    bpy.ops.object.mode_set(mode="OBJECT")


def rasterise(ob, size):
    """Per texel: point, low-poly normal, tangent, bitangent (all game space) and metres per texel."""
    me = ob.data
    for p in me.polygons:
        p.use_smooth = True
    me.calc_tangents()
    n = len(me.loops)

    def get(attr, k, src):
        a = np.empty(n * k, np.float32); src.foreach_get(attr, a); return a.reshape(-1, k)
    uv = get("uv", 2, me.uv_layers.active.data)
    nr, tg, sg = get("normal", 3, me.loops), get("tangent", 3, me.loops), get("bitangent_sign", 1, me.loops)
    vi = np.empty(n, np.int32); me.loops.foreach_get("vertex_index", vi)
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)[vi]
    bt = np.cross(nr, tg) * sg
    game = lambda a: np.stack([-a[:, 0], a[:, 2], a[:, 1]], -1)
    data = np.concatenate([game(co), game(nr), game(tg), game(bt)], 1).reshape(-1, 3, 12)
    px = np.stack([uv[:, 0] * size, (1 - uv[:, 1]) * size], -1).reshape(-1, 3, 2)
    out = np.zeros((size, size, 12), np.float32)
    isl = np.zeros((size, size), bool)
    e1, e2 = px[:, 1] - px[:, 0], px[:, 2] - px[:, 0]
    det = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]
    for t in range(len(px)):
        if abs(det[t]) < 1e-8:
            continue
        q = px[t]
        x0, y0 = np.maximum(np.floor(q.min(0) - 0.5).astype(int), 0)
        x1, y1 = np.minimum(np.ceil(q.max(0) + 0.5).astype(int), size)
        X, Y = np.meshgrid(np.arange(x0, x1) + 0.5 - q[0, 0], np.arange(y0, y1) + 0.5 - q[0, 1])
        b = (X * e2[t, 1] - Y * e2[t, 0]) / det[t]
        c = (Y * e1[t, 0] - X * e1[t, 1]) / det[t]
        ok = (b >= -0.02) & (c >= -0.02) & (b + c <= 1.02)
        w = np.stack([1 - b - c, b, c], -1)[ok]
        out[y0:y1, x0:x1][ok] = w @ data[t]
        isl[y0:y1, x0:x1] |= ok
    area = np.linalg.norm(np.cross(data[:, 1, :3] - data[:, 0, :3], data[:, 2, :3] - data[:, 0, :3]), axis=1)
    mpt = np.sqrt(area / np.maximum(np.abs(det), 1e-6))
    return out, isl, float(np.median(mpt))


def unit(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-6)


def near(prims, p, pad):
    """For each shape, the points close enough to feel it."""
    order = np.argsort(p[:, 1])
    ys = p[order, 1]
    out = []
    for pr in prims:
        m = pr.k + pad
        ix = order[np.searchsorted(ys, pr.lo[1] - m):np.searchsorted(ys, pr.hi[1] + m)]
        for ax in (0, 2):
            v = p[ix, ax]
            ix = ix[(v > pr.lo[ax] - m) & (v < pr.hi[ax] + m)]
        out.append(ix)
    return out


def field(prims, p, cand, owners=False):
    """Blended distance at p. cand comes from near()."""
    d = np.full(len(p), 1.0, np.float32)
    parts = []
    for pr, ix in zip(prims, cand):
        if len(ix) == 0:
            parts.append((ix, ix)); continue
        e = pr.dist(p[ix]).astype(np.float32)
        o = d[ix]
        h = np.maximum(pr.k - np.abs(o - e), 0) / pr.k
        d[ix] = np.minimum(o, e) - h * h * pr.k * 0.25
        if owners:
            parts.append((ix, np.abs(e)))
    return (d, parts) if owners else d


def melted(vol, p, d, g=None):
    """The smoothed clay at p where it was smoothed, the exact shapes (distance d, slope g) where not."""
    if vol is None:
        return d if g is None else (d, g)
    lo, step, v, w = vol
    q = ((p - lo) / step).T
    k = map_coordinates(w, q, order=1, mode="nearest")
    out = d * (1 - k) + map_coordinates(v, q, order=1, mode="nearest") * k
    if g is None:
        return out
    s = np.stack([(map_coordinates(v, q + np.eye(3)[i][:, None], order=1, mode="nearest") - map_coordinates(v, q - np.eye(3)[i][:, None], order=1, mode="nearest")) for i in range(3)], -1)
    return out, unit(unit(g) * (1 - k)[:, None] + unit(s) * k[:, None])


def cells(p, soft=0.0):
    """Cobbles of about one unit: how far inside its cobble each point is (0 at the seams), and a number for each cobble."""
    p = (p @ _turn).astype(np.float32)
    f = np.floor(p).astype(np.int32)
    a = np.full(len(p), 9.0, np.float32); b = a.copy(); who = np.zeros(len(p), np.float32)
    for x in (-1, 0, 1):
        for y in (-1, 0, 1):
            for z in (-1, 0, 1):
                c = f + (x, y, z)
                h = (c[:, 0] * 73856093 ^ c[:, 1] * 19349663 ^ c[:, 2] * 83492791) & 0xFFFFF
                r = _spots[h % len(_spots)]
                d = np.sqrt(((c + r[:, :3] - p) ** 2).sum(1))
                n = d < a
                b = np.where(n, a, np.minimum(b, d)); who = np.where(n, r[:, 3], who); a = np.where(n, d, a)
    return b - a, who


def bake(model, ob, prims, stage, kinds, size, path, scale):
    tex, mask, mpt = rasterise(ob, size)
    P = tex[mask]
    p, n0, T, B = P[:, :3].copy(), unit(P[:, 3:6]), unit(P[:, 6:9]), unit(P[:, 9:12])
    # slide onto the real clay surface, then take its true normal
    flat = p.copy()
    e = 0.0015 * scale
    cand = near(prims, p, 0.03 * scale)
    for _ in range(2):
        d = field(prims, p, cand)
        g = unit(np.stack([field(prims, p + np.eye(3, dtype=np.float32)[i] * e, cand) - d for i in range(3)], -1))
        d, g = melted(model.vol, p, d, g)
        p -= g * np.clip(d, -0.02 * scale, 0.02 * scale)[:, None]
    d, parts = field(prims, p, cand, True)
    g = np.stack([field(prims, p + np.eye(3, dtype=np.float32)[i] * e, cand) - d for i in range(3)], -1)
    n = melted(model.vol, p, d, g)[1]
    n = unit(n)
    bad = (n * n0).sum(1) < 0.2
    n[bad] = n0[bad]
    # nearest shape decides the paint; furry edges are ragged
    rag = (fbm(p * 90 / scale, 2) - 0.5)
    tint = {}
    dmin = np.full(len(p), 9.0, np.float32)
    adj = []
    for pr, (ix, a) in zip(prims, parts):
        s = tint.setdefault(tuple(pr.color), 1 if len(tint) % 2 else -1)
        if len(ix):
            a = a + rag[ix] * s * model.RAGGED
            dmin[ix] = np.minimum(dmin[ix], a)
        adj.append(a)
    W = np.zeros(len(p), np.float32); col = np.zeros((len(p), 3), np.float32)
    kind = np.full(len(p), -1, np.int8); kd = np.full(len(p), 9.0, np.float32)
    dirs = np.zeros((len(p), 3), np.float32)
    ref = np.array(model.FLOW, np.float32)
    for pr, kk, (ix, _), a in zip(prims, kinds, parts, adj):
        if len(ix) == 0:
            continue
        w = np.exp(-(a - dmin[ix]) / model.PAINT) + 1e-9
        W[ix] += w
        col[ix] += w[:, None] * pr.color
        c = a < kd[ix]
        kind[ix[c]] = kk; kd[ix[c]] = a[c]
        ax = pr.axis()
        if ax @ ref < 0:
            ax = -ax
        dirs[ix] += (np.exp(-(a - dmin[ix]) / (0.012 * scale)))[:, None] * ax
    col /= np.maximum(W, 1e-9)[:, None]
    dirs = unit(dirs + ref * 0.15)
    dirs = unit(dirs - n * (dirs * n).sum(1, keepdims=True))
    # occlusion on a coarser grid of texels, it is soft anyway
    grid = np.zeros((size, size), bool)
    st = max(1, size // 512)
    grid[::st, ::st] = True
    sub = np.flatnonzero(grid[mask])
    ps, ns = p[sub], n[sub]
    far = near(prims, ps, 0.13 * scale)
    occ = np.zeros(len(sub), np.float32)
    for r, w in ((0.012, 0.3), (0.035, 0.3), (0.08, 0.25), (0.16, 0.15)):
        r *= scale
        occ += (1 - np.clip(field(prims, ps + ns * r, far) / r, 0, 1)) * w
    from scipy.spatial import cKDTree
    dd, nb = cKDTree(ps).query(p, k=4, workers=2)
    w = 1 / (dd + 1e-4)
    ao = (occ[nb] * w).sum(1) / w.sum(1)
    ao = 1 - 0.85 * np.clip(ao, 0, 1)
    ctx = type("Ctx", (), {})()
    ctx.p, ctx.n, ctx.col, ctx.kind, ctx.dir, ctx.s = p, n, col, kind, dirs, scale
    ctx.h = np.zeros(len(p), np.float32)            # relief in metres
    ctx.rough = np.full(len(p), 0.7, np.float32)
    ctx.rim = np.full(len(p), 0.5, np.float32)
    ctx.metal = np.zeros(len(p), np.float32)
    ctx.ao = ao
    if model.TOON:
        flat_paint(ctx, model, prims, parts, kinds)
    else:
        grain(ctx)
    ctx.p = flat                                    # painted lines follow the simple mesh, so they stay straight
    for fn in model.paint:
        fn(ctx)
    # relief to slope, along the texture axes
    H = np.zeros((size, size), np.float32); H[mask] = ctx.h
    dx = np.zeros_like(H); dy = np.zeros_like(H)
    dx[:, 1:-1] = np.where(mask[:, 2:] & mask[:, :-2], (H[:, 2:] - H[:, :-2]) * 0.5, 0)
    dy[1:-1] = np.where(mask[2:] & mask[:-2], (H[:-2] - H[2:]) * 0.5, 0)
    ts = np.stack([(n * T).sum(1) - np.clip(dx[mask] / mpt, -1.2, 1.2), (n * B).sum(1) - np.clip(dy[mask] / mpt, -1.2, 1.2),
                   np.maximum((n * n0).sum(1), 0.25)], -1)
    ts = unit(ts)
    c = np.clip(ctx.col, 0, 1)
    lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    lin = lin * np.clip(ctx.ao, 0.05, 1)[:, None] ** np.array([0.85, 1.05, 0.95])   # shadows lean warm
    c = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * np.maximum(lin, 1e-6) ** (1 / 2.4) - 0.055)
    idx = distance_transform_edt(~mask, return_distances=False, return_indices=True)
    model.land = label(mask)[0]                     # which patch of the picture each texel is in
    for tag, v in (("a", c), ("n", ts * 0.5 + 0.5), ("m", np.stack([ctx.rim, ctx.rough, ctx.metal], -1))):
        im = np.zeros((size, size, 3), np.uint8)
        im[mask] = np.clip(v * 255 + 0.5, 0, 255).astype(np.uint8)
        im = im[idx[0], idx[1]]
        out = Image.fromarray(im)
        if tag == "m" and out.width > 512:  # gloss maps are soft
            out = out.resize((512, 512), Image.LANCZOS)
        elif stage and out.width > 1024:  # nor do the small grown-on parts need more
            out = out.resize((1024, 1024), Image.LANCZOS)
        out.save("%s_%d_%s.png" % (path, stage, tag))
    print("  baked stage %d: %d px, %.0f%% used, %.2f mm per texel" % (stage, size, mask.mean() * 100, mpt * 1000))


def flat_paint(c, model, prims, parts, kinds):
    """The cartoon look: plain colours without grain, only a breath of shade in the folds, and an ink line where two colours meet."""
    c.rough[:] = 0.75; c.rim[:] = 0.6
    near_ = {}
    for pr, (ix, a) in zip(prims, parts):
        v = near_.setdefault(tuple(pr.color), np.full(len(c.p), 9.0, np.float32))
        if len(ix):
            v[ix] = np.minimum(v[ix], a)
    if len(near_) > 1:
        two = np.partition(np.stack(list(near_.values())), 1, axis=0)[:2]
        line = smooth(model.INK * 1.25, model.INK * 0.75, two[1] - two[0])
        c.col[:] = mix(c.col, np.array(model.INK_COLOR, np.float32), line)
    c.ao[:] = 0.80 + 0.20 * smooth(0.25, 0.55, c.ao)


def ink_eye(inv, r, iris, slit=False, pupil=(0.30, 0.40), gaze=(0.0, 0.0), white=None, **_):
    """A cartoon eye: one bright colour in a heavy dark ring, a hard pupil and one highlight."""
    iris = np.array(iris, np.float32)

    def fn(c):
        q = c.p @ inv[:3, :3].T + inv[:3, 3]
        x, y = q[:, 0] / r[0], q[:, 1] / r[1]
        i = np.flatnonzero((c.kind == 7) & (np.abs(x) < 1.6) & (np.abs(y) < 1.6) & (np.abs(q[:, 2]) < 1.6 * max(r)))
        if not len(i):
            return
        x, y = x[i], y[i]
        col = np.tile(iris, (len(i), 1))
        col = mix(col, np.minimum(iris * 1.15 + 0.22, 1), smooth(0.02, -0.02, y + 0.15))                   # lighter below, in one hard step
        if pupil:
            pd = np.hypot((x - gaze[0]) / (pupil[0] * (0.5 if slit else 1)), (y - gaze[1]) / (pupil[1] * (1.6 if slit else 1)))
            col = mix(col, np.array((0.03, 0.03, 0.05), np.float32), smooth(1.05, 0.95, pd))
        col = mix(col, np.ones(3, np.float32), smooth(0.19, 0.16, np.hypot(x + 0.30, y - 0.30)))
        col = mix(col, np.array((0.03, 0.03, 0.05), np.float32), smooth(0.80, 0.85, np.hypot(x, y)))
        c.col[i] = col; c.h[i] = 0; c.ao[i] = 1; c.rough[i] = 0.3; c.rim[i] = 0
    return fn


def grain(c):
    """Default look of each surface kind (numbers match SURF in sculpt.py)."""
    p, s = c.p / c.s, c.s

    def on(k):
        return np.flatnonzero(c.kind == k)
    broad = fbm(p * 7, 3)
    c.col *= (0.92 + 0.16 * broad)[:, None]
    i = on(0)                                     # skin
    if len(i):
        h = fbm(p[i] * 260, 2)
        c.col[i] *= (0.985 + 0.03 * h)[:, None]
        c.h[i] = h * 0.00012 * s; c.rough[i] = 0.52; c.rim[i] = 0.75
    i = on(1)                                     # hair
    if len(i):
        big = strands(p[i], c.dir[i], 210, 0.075); fine = strands(p[i], c.dir[i], 520, 0.04)
        h = 0.6 * big + 0.4 * fine
        c.col[i] = c.col[i] * (0.50 + 0.85 * h)[:, None] + np.array([0.10, 0.06, 0.02]) * smooth(0.6, 0.95, h)[:, None]
        c.h[i] = h * 0.0022 * s; c.rough[i] = 0.58 - 0.16 * h; c.rim[i] = 0.7
    i = on(2)                                     # cloth
    if len(i):
        q = p[i] * 1000
        an = np.abs(c.n[i]); sx = np.where(an[:, 0] > an[:, 2], q[:, 2], q[:, 0])
        weave = 0.5 + 0.25 * np.sign(np.sin(sx) * np.sin(q[:, 1])) * (np.abs(np.sin(sx * 1)) + np.abs(np.sin(q[:, 1]))) * 0.5
        down = np.tile(np.array([[0, -1, 0]], np.float32), (len(i), 1))
        fold = strands(p[i], down, 26, 0.22)
        c.col[i] *= (0.80 + 0.30 * fold + 0.10 * weave)[:, None]
        c.h[i] = (fold * 0.0045 + weave * 0.00035) * s; c.rough[i] = 0.86; c.rim[i] = 0.85
    i = on(3)                                     # leather, thick hide: wrinkles over a pebbled skin
    if len(i):
        w = p[i] + (fbm(p[i] * 14, 2)[:, None] - 0.5) * 0.09
        a = fbm(p[i] * 9, 3)
        down = unit(np.cross(c.dir[i], c.n[i]) + 0.2)
        fold = strands(w, down, 42, 0.10); big, who = cells(w * 34); fine, _ = cells(w * 100 + 3)
        some = smooth(0.35, 0.65, fbm(p[i] * 6 + 40, 2))                                              # folds here, pebbles there
        crease = smooth(0.42, 0.14, fold) * (0.35 + 0.65 * some)
        big, fine = smooth(0.0, 0.30, big), smooth(0.0, 0.40, fine)
        c.col[i] *= ((0.72 + 0.44 * a + 0.05 * who) * (0.86 + 0.14 * big) * (0.90 + 0.10 * fine) * (1 - 0.34 * crease))[:, None]
        c.h[i] = (0.0014 * big * (1.2 - some) + 0.0008 * fine - 0.0034 * crease + 0.004 * a) * s; c.rough[i] = 0.62 + 0.16 * crease - 0.06 * fine; c.rim[i] = 0.4
    i = on(10)                                    # scales
    if len(i):
        w = p[i] + (fbm(p[i] * 16, 2)[:, None] - 0.5) * 0.05
        a = fbm(p[i] * 20, 3)
        big, who = cells(w * 30); fine, _ = cells(w * 92 + 3)
        big, fine = smooth(0.0, 0.34, big), smooth(0.0, 0.40, fine)
        h = 0.55 * big + 0.45 * fine
        c.col[i] *= ((0.66 + 0.28 * a + 0.14 * who) * (0.70 + 0.30 * smooth(0, 0.7, big)) * (0.88 + 0.12 * fine))[:, None]
        c.h[i] = (0.0030 * big + 0.0011 * fine + 0.002 * a) * s; c.rough[i] = 0.74 - 0.24 * h; c.rim[i] = 0.4
    i = on(4)                                     # fur
    if len(i):
        d = c.dir[i]
        d = unit(d + 0.35 * (np.stack([fbm(p[i] * 11 + 31 * k, 2) for k in range(3)], -1) - 0.5) * 2)  # it waves a little
        lock = strands(p[i], d, 46, 0.13); clump = strands(p[i], d, 125, 0.09); fine = strands(p[i], d, 330, 0.05)
        h = 0.34 * lock + 0.36 * clump + 0.30 * fine
        c.col[i] = c.col[i] * (0.58 + 0.66 * h)[:, None] * (1 - 0.16 * smooth(0.45, 0.10, lock))[:, None] + np.array([0.10, 0.075, 0.045]) * smooth(0.60, 0.92, h)[:, None]
        c.h[i] = (0.0032 * lock + 0.0016 * clump + 0.0007 * fine) * s; c.rough[i] = 0.90 - 0.10 * fine; c.rim[i] = 1.0
    i = on(5)                                     # stone, bark
    if len(i):
        w = p[i] + (fbm(p[i] * 9, 2)[:, None] - 0.5) * 0.10
        a = fbm(w * np.array([14, 22, 14]), 4)
        seam, who = cells(w * 6.5 + 4); chip, tone = cells(w * 21 + 8)
        keep = smooth(0.38, 0.55, fbm(p[i] * 5 + 70, 2))                                             # cracks run out here and there
        cr = 1 - (1 - smooth(0.0, 0.07, seam)) * (0.35 + 0.65 * keep); cr *= 1 - 0.16 * (1 - smooth(0.0, 0.09, chip)) * (1 - keep)
        grit = fbm(p[i] * 95, 3)
        a = 0.74 * a + 0.13 * tone + 0.07 * who + 0.12 * (grit - 0.25)
        c.col[i] *= ((0.52 + 0.85 * a) * (0.50 + 0.50 * cr))[:, None]
        edge = smooth(0.62, 0.8, a)
        c.col[i] = mix(c.col[i], c.col[i] * 1.25 + 0.06, edge)
        c.h[i] = (a * 0.7 + cr * 0.3) * 0.010 * s; c.rough[i] = 0.82; c.rim[i] = 0.3
    i = on(11)                                    # wood: grooved bark that follows the limb, with knots
    if len(i):
        d = unit(c.dir[i] + 0.35 * (np.stack([fbm(p[i] * 7 + 31 * k, 2) for k in range(3)], -1) - 0.5) * 2)
        groove = strands(p[i], d, 38, 0.16); fine = strands(p[i], d, 130, 0.08); a = fbm(p[i] * 6, 3)
        ridge = smooth(0.18, 0.42, groove)
        c.col[i] *= ((0.62 + 0.42 * a + 0.24 * fine) * (0.70 + 0.30 * ridge))[:, None]
        c.col[i] = mix(c.col[i], c.col[i] * 1.25 + 0.05, smooth(0.72, 1.0, groove) * 0.4)
        c.h[i] = (0.0050 * ridge + 0.0014 * fine) * s; c.rough[i] = 0.84 - 0.12 * ridge; c.rim[i] = 0.35
    i = on(6)                                     # horn, claw
    if len(i):
        g = strands(p[i], c.dir[i], 60, 0.12); a = fbm(p[i] * 30, 2)
        c.col[i] *= (0.66 + 0.30 * g + 0.22 * a)[:, None]
        c.h[i] = g * 0.0016 * s; c.rough[i] = 0.42; c.rim[i] = 0.35
    i = on(7)
    if len(i):
        c.rough[i] = 0.08; c.rim[i] = 0.05
    i = on(8)                                     # brass
    if len(i):
        a = fbm(p[i] * 90, 3)
        c.col[i] *= (0.78 + 0.42 * a)[:, None] * (0.6 + 0.4 * smooth(0.3, 0.8, c.ao[i]))[:, None]
        c.h[i] = a * 0.0008 * s; c.rough[i] = 0.34; c.metal[i] = 0.55; c.rim[i] = 0.4
    i = on(9)                                     # wet skin, leaf, petal
    if len(i):
        a = fbm(p[i] * 42, 3); cell = smooth(0.0, 0.40, cells(p[i] * 75 + 2)[0])
        c.col[i] *= (0.78 + 0.30 * a + 0.10 * cell)[:, None]
        c.h[i] = (a * 0.6 + cell * 0.4) * 0.0012 * s; c.rough[i] = 0.24 + 0.16 * a; c.rim[i] = 0.7


def eye(inv, r, iris, iris_r=0.62, pupil=(0.34, 0.40), slit=False, white=(0.97, 0.96, 0.93), gaze=(0.0, 0.0), rim=(0.08, 0.05, 0.05), lid=0.30, skin=None):
    """Paints an eyeball: shaded white, ringed and fibred iris, pupil and two highlights. inv maps game space into the
    eye's own frame (looking down -Z); r is its half width and height."""
    iris = np.array(iris, np.float32)

    def fn(c):
        q = c.p @ inv[:3, :3].T + inv[:3, 3]
        x, y = q[:, 0] / r[0], q[:, 1] / r[1]
        i = np.flatnonzero((c.kind == 7) & (np.abs(x) < 1.5) & (np.abs(y) < 1.5) & (np.abs(q[:, 2]) < 1.5 * max(r)))
        if not len(i):
            return
        x, y = x[i], y[i]
        rr = np.hypot(x, y)
        ux, uy = x - gaze[0], (y - gaze[1]) / 1.04
        d = np.hypot(ux * r[0] / r[1] if r[1] > r[0] else ux, uy); a = np.arctan2(uy, ux)
        col = np.tile(np.array(white, np.float32), (len(i), 1)) * (1 - 0.30 * smooth(0.55, 1.05, rr))[:, None]
        fib = 0.5 + 0.5 * np.sin(a * 23 + 3 * np.sin(a * 7)) * smooth(0.3, 0.9, d / iris_r)
        ic = iris * (0.62 + 0.25 * fib)[:, None] * (1.0 + 0.75 * smooth(0.25, -0.9, y / iris_r))[:, None]
        ic = mix(ic, np.array(rim, np.float32), smooth(0.80, 0.98, d / iris_r))
        col = mix(col, ic, smooth(iris_r + 0.02, iris_r - 0.02, d))
        pd = np.hypot(ux / (pupil[0] * (0.42 if slit else 1.0)), uy / (pupil[1] * (1.35 if slit else 1.0)))
        col = mix(col, np.array((0.015, 0.015, 0.03), np.float32), smooth(1.06, 0.94, pd))
        col *= (1 - lid * smooth(0.30, 1.0, y))[:, None]                          # shadow of the lid
        col = mix(col, np.ones(3, np.float32), smooth(0.20, 0.15, np.hypot(x + 0.20, (y - 0.34) / 1.15)))
        col = mix(col, np.ones(3, np.float32), 0.75 * smooth(0.10, 0.06, np.hypot(x - 0.24, y + 0.28)))
        if skin is not None:                                                       # the ball shows past the eyelids: paint those
            col = mix(col, np.array((0.35, 0.16, 0.12), np.float32), 0.7 * smooth(0.90, 0.97, rr))
            col = mix(col, np.array(skin, np.float32) * 0.97, smooth(0.98, 1.06, rr))
            c.rough[i] = np.where(rr > 1.0, 0.52, c.rough[i])
        c.col[i] = col
        c.h[i] = 0
        c.ao[i] = np.maximum(c.ao[i], 0.85)
    return fn

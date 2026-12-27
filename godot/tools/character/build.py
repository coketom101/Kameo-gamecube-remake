"""Builds a remade character: PYTHONPATH=<bpy env> python3 godot/tools/character/build.py fenna
Shapes the figure, lays its surfaces out flat, paints colour, relief and gloss for every texel, bakes the soft shadow in Blender and writes
assets/models/<name>.glb with <name>_<set>_{a,n,m}.png. Then tools/motion/build.py <name> gives it its clips."""
import importlib
import os
import sys

import bpy
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(os.path.dirname(HERE)), "assets", "models")
sys.path.insert(0, HERE)
import glb  # noqa: E402
import human  # noqa: E402
import look  # noqa: E402
import shapes  # noqa: E402
import surface  # noqa: E402
from forge import smooth, unit, weld  # noqa: E402

SIZE = {"skin": 2048, "cloth": 2048, "hair": 1024, "eye": 512}  # a figure may ask for others with its own SIZE
SHARE = {"eyelet", "lace", "vein", "leaflet", "rib", "cap"}  # many of the same: they all use the first one's picture


def area(v, f):
    a = v[f[:, 1]] - v[f[:, 0]]
    b = v[f[:, 2]] - v[f[:, 0]]
    return np.linalg.norm(np.cross(a, b), axis=1).sum() / 2 if v.shape[1] == 3 else np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]).sum() / 2


def flat(p):
    """The chart of a part in metres (times its density)."""
    if p.uv is not None:
        uv = p.uv.copy()
    else:
        n = p.grid if hasattr(p, "grid") else None
        uv = p.q[:, ::-1].copy()
        # sheets and tubes: true width against true length
        f = p.f
        e = lambda k: np.concatenate([np.linalg.norm(p.v[f[:, i]] - p.v[f[:, (i + 1) % 3]], axis=1)[np.abs(p.q[f[:, i], 1 - k] - p.q[f[:, (i + 1) % 3], 1 - k]) < 1e-6] / np.maximum(np.abs(p.q[f[:, i], k] - p.q[f[:, (i + 1) % 3], k])[np.abs(p.q[f[:, i], 1 - k] - p.q[f[:, (i + 1) % 3], 1 - k]) < 1e-6], 1e-6) for i in range(3)])
        long, wide = np.median(e(0)), np.quantile(e(1), 0.7)
        uv = uv * [max(wide, 0.004), max(long, 0.004)]
    s = np.sqrt(area(p.v, p.f) / max(area(uv, p.f), 1e-12)) if p.uv is not None else 1.0
    return uv * s * p.dens


def pack(parts, size):
    """Lets Blender place the charts on one picture."""
    first, own = {}, []
    for p in parts:
        k = (p.name, len(p.v)) if p.name in SHARE else id(p)
        p.key = k
        if k not in first:
            first[k] = p
            own.append(p)
    V, F, n = [], [], 0
    for p in own:
        V.append(np.c_[flat(p), np.zeros(len(p.v))])
        F.append(p.f + n)
        n += len(p.v)
    V, F = np.concatenate(V), np.concatenate(F)
    a = V[F]
    ok = np.abs(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0])[:, 2]) > 1e-12
    G = F[ok]
    look.clear()
    me = bpy.data.meshes.new("pack")
    me.from_pydata(V.tolist(), [], G.tolist())
    ob = bpy.data.objects.new("pack", me)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    lay = me.uv_layers.new(name="uv")
    lay.data.foreach_set("uv", V[G.ravel(), :2].astype("f4").ravel())
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(margin_method="FRACTION", margin=5 / size, rotate=True, shape_method="CONCAVE", scale=True)
    bpy.ops.object.mode_set(mode="OBJECT")
    uv = np.empty(len(me.loops) * 2, "f4")
    me.uv_layers.active.data.foreach_get("uv", uv)
    R = np.zeros((len(V), 2))
    R[G.ravel()] = uv.reshape(-1, 2)
    # corners that only hems use lie on top of their twins
    seen = np.zeros(len(V), bool)
    seen[G.ravel()] = True
    if (~seen).any():
        from scipy.spatial import cKDTree
        off = np.concatenate([np.full(len(p.v), i * 100.0) for i, p in enumerate(own)])
        A = np.c_[V[:, :2], off]
        R[~seen] = R[seen][cKDTree(A[seen]).query(A[~seen])[1]]
    n = 0
    for p in own:
        p.at = R[n:n + len(p.v)]
        n += len(p.v)
    for p in parts:
        p.at = first[p.key].at
    fill = area(R, G)
    print("  packed %d charts, %d%% used" % (len(own), 100 * fill), flush=True)
    return own


class Texels:
    pass


def raster(p, size):
    """For every texel of a part's chart: which triangle, and where in it."""
    uv = p.at * size
    f = p.f
    px, tri, bc = [], [], []
    for i, t in enumerate(f):
        a, b, c = uv[t]
        d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(d) < 1e-9:
            continue
        x0, x1 = int(np.floor(min(a[0], b[0], c[0]))) - 1, int(np.ceil(max(a[0], b[0], c[0]))) + 1
        y0, y1 = int(np.floor(min(a[1], b[1], c[1]))) - 1, int(np.ceil(max(a[1], b[1], c[1]))) + 1
        X, Yy = np.meshgrid(np.arange(max(x0, 0), min(x1, size)) + 0.5, np.arange(max(y0, 0), min(y1, size)) + 0.5)
        X, Yy = X.ravel(), Yy.ravel()
        u = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Yy - a[1])) / d
        v = ((b[0] - a[0]) * (Yy - a[1]) - (X - a[0]) * (b[1] - a[1])) / d
        e = 0.75 / np.sqrt(abs(d))
        k = (u >= -e) & (v >= -e) & (u + v <= 1 + e)
        if k.any():
            px.append(((Yy[k] - 0.5).astype(int) * size + (X[k] - 0.5).astype(int)))
            tri.append(np.full(k.sum(), i))
            u, v = u[k].clip(0, 1), v[k].clip(0, 1)
            bc.append(np.stack([1 - u - v, u, v], 1))
    return np.concatenate(px), np.concatenate(tri), np.concatenate(bc)


def paint(fig, own, size):
    L = surface.Look(fig)
    A, H, M = np.zeros((size * size, 3), "f4"), np.zeros(size * size, "f4"), np.zeros((size * size, 3), "f4")
    D, on = np.zeros(size * size, "f4"), np.zeros(size * size, bool)
    arm = [fig.B.index(b) for b in ("arm_l", "arm_r", "fore_l", "fore_r")]
    for p in own:
        px, tri, bc = raster(p, size)
        i = p.f[tri]
        at = lambda x: (x[i] * bc[..., None]).sum(1)
        t = Texels()
        t.mat, t.name, t.p, t.n, t.q, t.c = getattr(p, "mat", {}), p.name, at(p.v), unit(at(p.normals())), at(p.q), at(p.c[:, :3])
        t.w = {"arm": (at(p.W[:, arm])).sum(1)}
        t.deep = at(p.deep[:, None].astype(float))[:, 0] > 0.5 if hasattr(p, "deep") else np.zeros(len(px), bool)
        col, h, r, m, rim = getattr(L, p.look)(t)
        dye = getattr(fig, "dye", {}).get(p.look)
        if dye is not None:  # another outfit in the same cut
            lum = col @ np.array([0.3, 0.59, 0.11])
            col = np.asarray(dye) * (0.30 + 0.70 * lum / max(lum.mean(), 1e-3))[:, None]
        A[px] = np.clip(col * t.c, 0, 1)
        H[px] = h
        M[px] = np.stack([np.broadcast_to(np.asarray(x, "f4"), (len(px),)) for x in (rim, r, m)], 1)
        k = np.sqrt(area(p.at * size, p.f) / max(area(p.v, p.f), 1e-9))  # texels a metre
        D[px] = k
        on[px] = True
    return [x.reshape(size, size, *x.shape[1:]) for x in (A, H, M, D, on)]


def grow(on, *xs):
    i = distance_transform_edt(~on, return_distances=False, return_indices=True)
    return [x[i[0], i[1]] for x in xs]


def relief(H, D):
    """Normal map from heights; rows go down the picture, green points up."""
    dx = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) / 2 * D
    dy = (np.roll(H, -1, 0) - np.roll(H, 1, 0)) / 2 * D
    n = np.stack([-dx, -dy * -1, np.ones_like(H)], -1)
    n = n / np.linalg.norm(n, axis=-1, keepdims=True)
    return n * 0.5 + 0.5


def shade(fig, sets):
    """Soft shadow from the whole figure on itself, baked by Blender: into the pictures, and into the corners of hair."""
    look.clear()
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.samples = 24
    s.world = bpy.data.worlds.new("w")
    s.world.light_settings.distance = 0.16
    out, obs = {}, {}
    for name, parts in sets.items():
        if name == "glass":
            continue
        n, V, F, U = 0, [], [], []
        for p in parts:
            V.append(p.v)
            F.append(p.f + n)
            U.append(p.at if hasattr(p, "at") else p.v[:, :2] * 0)
            n += len(p.v)
        V, F, U = np.concatenate(V), np.concatenate(F), np.concatenate(U)
        # shared charts must not be baked several times over each other
        if name in ("skin", "cloth"):
            seen, m = set(), 0
            for p in parts:
                if p.key in seen:
                    U[m:m + len(p.v)] = -5 - np.random.rand(1)
                seen.add(p.key)
                m += len(p.v)
        ob = look.add(name, V, F)
        me = ob.data
        lay = me.uv_layers.new(name="uv")
        vi = np.empty(len(me.loops), "i4")
        me.loops.foreach_get("vertex_index", vi)
        q = U[vi].copy()
        q[:, 1] = 1 - q[:, 1]
        lay.data.foreach_set("uv", q.astype("f4").ravel())
        obs[name] = ob
    for name in ("skin", "cloth"):
        ob = obs[name]
        size = SIZE[name] // 2
        im = bpy.data.images.new(name, size, size, float_buffer=True)
        nt = ob.active_material.node_tree
        nd = nt.nodes.new("ShaderNodeTexImage")
        nd.image = im
        nt.nodes.active = nd
        bpy.ops.object.select_all(action="DESELECT")
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.bake(type="AO", margin=4)
        px = np.empty(size * size * 4, "f4")
        im.pixels.foreach_get(px)
        a = px.reshape(size, size, 4)[::-1, :, 0]
        out[name] = a
        print("  shadow on", name, "mean %.2f" % a[a > 0].mean(), flush=True)
    ob = obs["hair"]
    me = ob.data
    col = me.color_attributes.new("ao", "FLOAT_COLOR", "POINT")
    me.color_attributes.active_color = col
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.bake(type="AO", target="VERTEX_COLORS")
    c = np.empty(len(me.vertices) * 4, "f4")
    col.data.foreach_get("color", c)
    out["hair"] = c.reshape(-1, 4)[:, 0]
    return out


def png(path, x):
    Image.fromarray(np.round(np.clip(x, 0, 1) * 255).astype(np.uint8)).save(path)


def main(name):
    human.pack(shapes.USED) if os.path.isdir(human.RAW) else None
    base_, _, outfit = name.partition("_")
    mod = importlib.import_module("fenna" if base_ == "fenna" else "people")
    fig = mod.make(outfit or "leaf") if base_ == "fenna" else mod.make(name)
    SIZE.update(getattr(fig, "SIZE", {}))
    sets = {}
    for p in fig.parts:
        sets.setdefault(p.tex, []).append(p)
    pic = {}
    for s in ("skin", "cloth"):
        own = pack(sets[s], SIZE[s])
        pic[s] = paint(fig, own, SIZE[s])
    for k, p in enumerate(sets["hair"]):
        a = np.abs((p.q[:, 0] % 2) - 1) if p.name == "haircap" else p.q[:, 1]
        p.at = np.stack([(k % 4 + 0.02 + 0.96 * a) / 4, (p.q[:, 1].clip(0, 1) * 0.35 if p.name == "haircap" else 0.01 + 0.98 * p.q[:, 0])], 1)
    for p in sets["eye"]:
        p.at = p.uv * [1, -1] * 0.75 + [0, 0.75] if p.look == "eye" else np.tile([0.88, 0.25 if p.look == "lash" else 0.75], (len(p.v), 1)) + (p.q[:, ::-1] - 0.5) * [0.1, 0.3] * (p.look == "brow")
    for s in ("glow", "glass"):
        for p in sets.get(s, []):
            p.at = p.q
    ao = shade(fig, sets)
    base = os.path.join(OUT, name + "_")
    for s in ("skin", "cloth"):
        if outfit and s == "skin":
            continue  # the same skin under every outfit
        A, H, M, D, on = pic[s]
        a = np.asarray(Image.fromarray(ao[s]).resize((SIZE[s], SIZE[s]), Image.BICUBIC))
        a = np.where(on, a, 1)
        a = gaussian_filter(a, 1.0)
        k = ((0.50 if s == "skin" else 0.30) + (0.50 if s == "skin" else 0.70) * np.clip(a, 0, 1) ** 0.9)[..., None]
        tint = np.array([1.06, 0.80, 0.72]) if s == "skin" and not hasattr(fig, "HAIR") else np.array([1.0, 1.0, 1.0])
        A = A * (k + (1 - k) * k * (tint - 1) * -0.0) * (1 - (1 - k) * (1 - tint))
        A, M, H, D = grow(on, A, M, H, D)
        png(base + s + "_a.png", A)
        png(base + s + "_n.png", relief(H, D))
        png(base + s + "_m.png", M.reshape(M.shape[0] // 2, 2, M.shape[1] // 2, 2, 3).mean((1, 3)))  # gloss needs less detail
    if not outfit:
        extras(fig, base)
    export(fig, sets, ao, name)


def extras(fig, base):
    """Hair and eyes."""
    A, H, r, m, rim = surface.hair(SIZE["hair"], getattr(fig, "HAIR", surface.COPPER))
    png(base + "hair_a.png", A)
    n = relief(H, np.full(H.shape, SIZE["hair"] / 4 / 0.075))
    png(base + "hair_n.png", n)
    png(base + "hair_m.png", np.stack([np.broadcast_to(x, H.shape) for x in (rim, r, m)], -1))
    A, H, r, m, rim = surface.eye(SIZE["eye"], getattr(fig, "IRIS", surface.GREEN))
    png(base + "eye_a.png", A)
    png(base + "eye_n.png", np.broadcast_to([0.5, 0.5, 1.0], A.shape))
    png(base + "eye_m.png", np.stack([np.broadcast_to(x, H.shape) for x in (rim, r, m)], -1))


def export(fig, sets, ao, name):
    if hasattr(fig, "finish"):
        fig.finish()
    meshes = []
    for s, parts in sets.items():
        n, X = 0, {k: [] for k in ("v", "n", "uv", "c", "W", "f")}
        sh = {k: [] for k in fig.shapes}
        for p in parts:
            X["v"].append(p.v)
            X["n"].append(p.normals())
            X["uv"].append(p.at)
            al = p.alpha[:, None] if hasattr(p, "alpha") else np.ones((len(p.v), 1))
            c = p.c[:, :3] if s in ("hair", "glass") else np.ones((len(p.v), 3))
            X["c"].append(np.c_[c, al])
            X["W"].append(p.W)
            X["f"].append(p.f + n)
            for k in sh:
                sh[k].append(p.shapes.get(k, p.v))
            n += len(p.v)
        X = {k: np.concatenate(x) for k, x in X.items()}
        X["shapes"] = {k: np.concatenate(x) for k, x in sh.items()}
        if s == "hair":
            X["c"][:, :3] *= (0.25 + 0.75 * ao["hair"].clip(0, 1) ** 0.8)[:, None]
        if s == "glow":
            X["c"][:, :3] = getattr(fig, "GLOW", [1.0, 0.86, 0.45])
        meshes.append(({"glass": "glass", "glow": "lamp_glow"}.get(s, "set_" + s), X))
    glb.save(os.path.join(OUT, name + ".glb"), fig.B, fig.F.parent, fig.F.J, meshes, list(fig.shapes))
    print("%s: %d triangles, %d bones, shapes %s" % (name, sum(len(m["f"]) for _, m in meshes), len(fig.B), list(fig.shapes)))


for n_ in sys.argv[1:]:
    main(n_)

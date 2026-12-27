"""Round shapes that melt together (a distance field), meshed into one even skin: heads, bodies and paws of animals."""
import numpy as np
from skimage.measure import marching_cubes

from forge import Part, unit


def turn(x=0.0, y=0.0, z=0.0):
    """Turn matrix from degrees: x nods, y turns, z tilts."""
    a, b, c = np.radians([x, y, z])
    X = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])
    Yy = np.array([[np.cos(b), 0, np.sin(b)], [0, 1, 0], [-np.sin(b), 0, np.cos(b)]])
    Z = np.array([[np.cos(c), -np.sin(c), 0], [np.sin(c), np.cos(c), 0], [0, 0, 1]])
    return Yy @ X @ Z


class Clay:
    def __init__(self):
        self.ops = []

    def ball(self, c, r, k=0.03, rot=None, cut=False, both=False):
        """An egg at c with half sizes r. k: how far it melts into its neighbours. both: the same on the other side."""
        r = np.broadcast_to(np.asarray(r, float), 3).copy()
        self.ops.append(("ball", np.asarray(c, float), r, k, np.eye(3) if rot is None else rot, cut))
        if both:
            M = np.diag([-1.0, 1, 1])
            self.ops.append(("ball", np.asarray(c, float) * [-1, 1, 1], r, k, M @ (np.eye(3) if rot is None else rot) @ M, cut))
        return self

    def limb(self, a, b, ra, rb, k=0.03, cut=False, both=False):
        """A tapering segment with round ends."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        self.ops.append(("limb", a, b, k, (ra, rb), cut))
        if both:
            self.ops.append(("limb", a * [-1, 1, 1], b * [-1, 1, 1], k, (ra, rb), cut))
        return self

    def chain(self, pts, radii, k=0.03, both=False):
        for i in range(len(pts) - 1):
            self.limb(pts[i], pts[i + 1], radii[i], radii[i + 1], k, both=both)
        return self

    def __call__(self, p):
        d = None
        for o in self.ops:
            if o[0] == "ball":
                _, c, r, k, R, cut = o
                q = (p - c) @ R
                k0, k1 = np.linalg.norm(q / r, axis=-1), np.linalg.norm(q / (r * r), axis=-1)
                e = np.where(k1 > 1e-6, k0 * (k0 - 1) / np.maximum(k1, 1e-6), -r.min())
            else:
                _, a, b, k, (ra, rb), cut = o
                ab = b - a
                t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1)
                e = np.linalg.norm(p - a - t[..., None] * ab, axis=-1) - (ra + (rb - ra) * t)
            if d is None:
                d = e
            elif cut:
                h = np.maximum(k - np.abs(d + e), 0) / k
                d = np.maximum(d, -e) + h * h * k / 4
            else:
                h = np.maximum(k - np.abs(d - e), 0) / k
                d = np.minimum(d, e) - h * h * k / 4
        return d

    def box(self):
        lo, hi = [], []
        for o in self.ops:
            if o[5]:
                continue
            m = max(o[2]) if o[0] == "ball" else max(o[4])
            pts = [o[1]] if o[0] == "ball" else [o[1], o[2]]
            for q in pts:
                lo.append(q - m)
                hi.append(q + m)
        return np.min(lo, 0) - 0.03, np.max(hi, 0) + 0.03

    def mesh(self, step=0.0085, relax=4):
        lo, hi = self.box()
        n = np.ceil((hi - lo) / step).astype(int) + 1
        g = np.stack(np.meshgrid(*[lo[i] + np.arange(n[i]) * step for i in range(3)], indexing="ij"), -1)
        d = np.stack([self(s) for s in g])
        v, f, _, _ = marching_cubes(d.astype("f4"), 0.0)
        p = Part(v * step + lo, f[:, ::-1])
        for _ in range(3):  # even triangles, still on the true surface
            p.relax(relax, 0.5)
            e = 1e-4
            for _ in range(2):
                a = self(p.v)
                gr = np.stack([self(p.v + np.eye(3)[i] * e) - a for i in range(3)], 1) / e
                p.v = p.v - gr * (a / np.maximum((gr * gr).sum(1), 0.2))[:, None]
        if ((p.v - p.v.mean(0)) * p.normals()).sum() < 0:
            p.f = p.f[:, ::-1].copy()
        return p


def thin(p, faces):
    """Fewer triangles where the surface is flat."""
    import bpy
    me = bpy.data.meshes.new("thin")
    me.from_pydata(p.v.tolist(), [], p.f.tolist())
    ob = bpy.data.objects.new("thin", me)
    bpy.context.scene.collection.objects.link(ob)
    m = ob.modifiers.new("d", "DECIMATE")
    m.ratio = min(1.0, faces / len(p.f))
    m.use_symmetry, m.symmetry_axis = False, "X"
    me2 = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    me2.calc_loop_triangles()
    v = np.empty(len(me2.vertices) * 3)
    me2.vertices.foreach_get("co", v)
    f = np.empty(len(me2.loop_triangles) * 3, "i4")
    me2.loop_triangles.foreach_get("vertices", f)
    q = Part(v.reshape(-1, 3), f.reshape(-1, 3))
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
    return q


def unwrap(p, angle=62):
    """Charts from Blender; corners on the seams become two."""
    import bpy
    me = bpy.data.meshes.new("uw")
    me.from_pydata(p.v.tolist(), [], p.f.tolist())
    ob = bpy.data.objects.new("uw", me)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=np.radians(angle), island_margin=0.0, area_weight=0.6, correct_aspect=False, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    n = len(me.loops)
    uv, vi = np.empty(n * 2, "f4"), np.empty(n, "i4")
    me.uv_layers.active.data.foreach_get("uv", uv)
    me.loops.foreach_get("vertex_index", vi)
    uv = uv.reshape(-1, 2)
    key, inv = np.unique(np.c_[vi, np.round(uv * 1e5)].astype(np.int64), axis=0, return_inverse=True)
    inv = inv.ravel()
    first = np.zeros(len(key), int)
    first[inv] = np.arange(n)
    q = Part(p.v[key[:, 0]], inv.reshape(-1, 3), None if p.W is None else p.W[key[:, 0]], p.q[key[:, 0]], p.look, p.tex, p.dens, uv[first].astype(float), p.c[key[:, 0]])
    q.shapes = {k: x[key[:, 0]] for k, x in p.shapes.items()}
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
    return q


def scatter(p, count, rng, keep=None):
    """Even points on a part: places and normals."""
    a = p.v[p.f]
    n = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0])
    w = np.linalg.norm(n, axis=1)
    if keep is not None:
        w = w * keep(a.mean(1))
    i = rng.choice(len(w), count * 8, p=w / w.sum())
    b = rng.random((len(i), 2))
    b = np.where(b.sum(1, keepdims=True) > 1, 1 - b, b)
    v = a[i, 0] + (a[i, 1] - a[i, 0]) * b[:, :1] + (a[i, 2] - a[i, 0]) * b[:, 1:]
    N = p.normals()[p.f[i]].mean(1)
    # keep those that stand apart
    r = np.sqrt(w.sum() / 2 / count) * 0.72
    out = []
    for j in range(len(v)):
        if len(out) >= count:
            break
        if not out or np.min(np.linalg.norm(v[out] - v[j], axis=1)) > r:
            out.append(j)
    return v[out], unit(N[out])

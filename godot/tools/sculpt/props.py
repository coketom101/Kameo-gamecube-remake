"""Original props for Whisperwood Glade, sculpted from distance fields: trees, rocks, arch, walls, cage, gate.
  PYTHONPATH=<bpy env> python3 godot/tools/sculpt/props.py [name ...]"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Matrix, Vector
from scipy.ndimage import map_coordinates
from skimage.measure import marching_cubes
import sculpt
from sculpt import Prim
from k64blend import T, S, RX, RY, RZ
from quad import bez

OUT = os.path.join(sculpt.ROOT, "godot", "assets", "props")
BARK, BARK_D, BARK_L, MOSS = (0.42, 0.30, 0.21), (0.27, 0.18, 0.13), (0.56, 0.42, 0.29), (0.36, 0.50, 0.16)
ROCK, ROCK_D, ROCK_L = (0.52, 0.50, 0.47), (0.36, 0.35, 0.36), (0.66, 0.63, 0.57)


def noise3(p, seed=0):
    """Smooth value noise, about -1..1."""
    i = np.floor(p).astype(np.int64)
    f = p - i
    f = f * f * (3 - 2 * f)

    def h(o):
        q = i + np.array(o)
        n = (q[..., 0] * 374761393 + q[..., 1] * 668265263 + q[..., 2] * 2147483647 + seed * 1274126177) & 0xFFFFFFFF
        n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
        return ((n ^ (n >> 16)) & 0xFFFF) / 32767.5 - 1
    r = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[..., 0] if dx else 1 - f[..., 0]) * (f[..., 1] if dy else 1 - f[..., 1]) * (f[..., 2] if dz else 1 - f[..., 2])
                r = r + w * h((dx, dy, dz))
    return r


class Prop:
    def __init__(self, name, seed=1):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.name, self.prims, self.cards = name, [], []
        self.rng = random.Random(seed)
        self.seed = seed
        self.crisp = []

    def ell(self, c, r, m, k=0.1):
        self.prims.append(Prim("ell", m, (r,), c, 0, k))

    def box(self, c, h, m, k=0.05):
        self.prims.append(Prim("box", m, tuple(h), c, 0, k))

    def tube(self, c, pts, radii, k=0.08):
        for i in range(len(pts) - 1):
            p, q = Vector(pts[i]), Vector(pts[i + 1])
            d = q - p
            if d.length < 1e-5:
                continue
            rot = Vector((0, 1, 0)).rotation_difference(d.normalized()).to_matrix().to_4x4()
            self.prims.append(Prim("cone", T(*p) @ rot, (radii[i], radii[i + 1], d.length), c, 0, k))
            self.ell(c, radii[i + 1], T(*q), k)

    def shard(self, c, base, tip, r, sides=6):
        self.crisp.append((c, Vector(base), Vector(tip), r, sides))

    def card(self, p, n, size, shade):
        self.cards.append((Vector(p), Vector(n), size, shade))

    def build(self, tris, disp=0.0, freq=1.5, res=110, ridged=0.0, moss=0.0, facet=0.0, stretch=(1, 1, 1)):
        verts, faces, cols, nrms = [], [], [], []
        if self.prims:
            pad = 0.15 + disp * 1.5
            lo = np.min([p.lo for p in self.prims], 0) - pad
            hi = np.max([p.hi for p in self.prims], 0) + pad
            step = float((hi - lo).max() / res)
            n = np.ceil((hi - lo) / step).astype(int) + 1
            ax = [lo[i] + np.arange(n[i], dtype=np.float32) * step for i in range(3)]
            vol = np.full(tuple(n), 1.0, np.float32)
            for pr in self.prims:
                m = pr.k + 4 * step + disp
                a = np.maximum(np.floor((pr.lo - m - lo) / step).astype(int), 0)
                b = np.minimum(np.ceil((pr.hi + m - lo) / step).astype(int) + 1, n)
                sl = tuple(slice(a[i], b[i]) for i in range(3))
                g = np.stack(np.meshgrid(*[ax[i][sl[i]] for i in range(3)], indexing="ij"), -1)
                e = pr.dist(g)
                d = vol[sl]
                h = np.maximum(pr.k - np.abs(d - e), 0) / pr.k
                vol[sl] = np.minimum(d, e) - h * h * pr.k * 0.25
            if disp:
                near = np.abs(vol) < disp * 3 + 3 * step
                ii = np.argwhere(near)
                p = (lo + ii * step) * freq / np.array(stretch)
                q = noise3(p, self.seed) + 0.5 * noise3(p * 2.1, self.seed + 1) + 0.25 * noise3(p * 4.3, self.seed + 2)
                if ridged:
                    q = q * (1 - ridged) - ridged * (1 - 2.2 * np.abs(noise3(p * 1.3, self.seed + 5)))
                vol[near] += (q * disp).astype(np.float32)
            v, f, _, _ = marching_cubes(vol, 0.0)
            v = v * step + lo
            me = bpy.data.meshes.new("x")
            me.from_pydata([tuple(x) for x in v], [], [tuple(int(i) for i in t) for t in f])
            ob = bpy.data.objects.new("x", me)
            bpy.context.scene.collection.objects.link(ob)
            bpy.context.view_layer.objects.active = ob
            if len(f) > tris:
                md = ob.modifiers.new("d", "DECIMATE")
                md.ratio = tris / len(f)
                bpy.ops.object.modifier_apply(modifier="d")
            me = ob.data
            co = np.array([x.co[:] for x in me.vertices], np.float32)
            ds = np.stack([np.abs(pr.dist(co)) for pr in self.prims], -1)
            dn = ds - ds.min(-1, keepdims=True)
            w = np.exp(-dn / 0.03)
            w /= w.sum(-1, keepdims=True)
            col = w @ np.stack([pr.color for pr in self.prims])

            def samp(q):
                return map_coordinates(vol, ((q - lo) / step).T, order=1, mode="nearest")
            nr = np.array([x.normal[:] for x in me.vertices], np.float32)
            occ = 0
            size = float((hi - lo).max())
            for i, hh in enumerate((0.02, 0.05, 0.1)):
                hh = max(hh * size, step * 1.5)
                occ = occ + (1 - np.clip(samp(co + nr * hh) / hh, 0, 1)) * (0.4, 0.35, 0.25)[i]
            ao = 1 - 0.72 * np.clip(occ, 0, 1)
            if moss:
                t = np.clip((nr[:, 1] - 0.45 + 0.35 * noise3(co * 2.2, 9)) * 3, 0, 1) * moss
                col = col * (1 - t[:, None]) + np.array(MOSS) * t[:, None]
            col = np.clip(col * (1 + 0.10 * noise3(co * 1.7, 4))[:, None], 0, 1)
            lin = np.where(col <= 0.04045, col / 12.92, ((col + 0.055) / 1.055) ** 2.4) * ao[:, None]
            verts = [tuple(x) for x in co]
            cols = [(*c, 1.0) for c in lin]
            faces = [tuple(p.vertices) for p in me.polygons]
            nrms = [tuple(x) for x in nr]
            bpy.data.objects.remove(ob)
        mats, mi = ["solid"], [0] * len(faces)
        smooth = [True] * len(faces)
        uvs = [[(0, 0)] * len(f) for f in faces]
        if self.crisp:
            mats.append("crystal")
            for c, b, t, r, sides in self.crisp:
                d = (t - b)
                rot = Vector((0, 1, 0)).rotation_difference(d.normalized()).to_matrix()
                L = d.length
                rings = []
                for y, rr in ((0, r * 0.8), (L * 0.7, r), (L, 0.0)):
                    ring = []
                    for s in range(sides if rr else 1):
                        a = s * 2 * math.pi / sides
                        p = b + rot @ Vector((math.cos(a) * rr, y, math.sin(a) * rr))
                        ring.append(len(verts))
                        verts.append(tuple(p))
                        g = 0.55 + 0.45 * y / L
                        cols.append((*[sculpt.srgb(min(1, x * g)) for x in c], 1.0))
                        nrms.append(tuple((p - b).normalized()))
                    rings.append(ring)
                for s in range(sides):
                    e = (s + 1) % sides
                    for f in ((rings[0][s], rings[1][s], rings[1][e], rings[0][e]), (rings[1][s], rings[2][0], rings[1][e])):
                        faces.append(f)
                        mi.append(1)
                        smooth.append(False)
                        uvs.append([(0, 0)] * len(f))
        if self.cards:
            li = len(mats)
            mats.append("leaves")
            for p, nn, s, shade in self.cards:
                nn = nn.normalized()
                tilt = Vector((self.rng.uniform(-1, 1), self.rng.uniform(-1, 1), self.rng.uniform(-1, 1)))
                face = (nn * 0.75 + tilt * 0.75).normalized()
                up = Vector((self.rng.uniform(-1, 1), self.rng.uniform(-1, 1), self.rng.uniform(-1, 1)))
                x = up.cross(face).normalized()
                y = face.cross(x)
                k = len(verts)
                for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    q = p + x * a * s + y * b * s - face * (0.25 * s if a * b > 0 else 0)
                    verts.append(tuple(q))
                    cols.append((shade, shade, shade, 1.0))
                    nrms.append(tuple((nn + (q - p) * 0.4 / s).normalized()))
                faces.append((k, k + 1, k + 2, k + 3))
                mi.append(li)
                smooth.append(True)
                uvs.append([(0, 0), (1, 0), (1, 1), (0, 1)])
        # props are authored in Godot space (+Y up); convert to Blender's Z-up for the exporter
        cv = lambda p: (p[0], -p[2], p[1])
        me = bpy.data.meshes.new(self.name)
        me.from_pydata([cv(v) for v in verts], [], faces)
        me.polygons.foreach_set("material_index", mi)
        me.polygons.foreach_set("use_smooth", smooth)
        for mn in mats:
            mat = bpy.data.materials.new(mn)
            mat.use_nodes = True
            vc = mat.node_tree.nodes.new("ShaderNodeVertexColor")
            vc.layer_name = "Color"
            mat.node_tree.links.new(vc.outputs[0], mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
            me.materials.append(mat)
        ca = me.color_attributes.new("Color", "FLOAT_COLOR", "POINT")
        ca.data.foreach_set("color", np.array(cols, np.float32).ravel())
        uv = me.uv_layers.new(name="UV")
        uv.data.foreach_set("uv", np.array([c for f in uvs for c in f], np.float32).ravel())
        if self.cards:
            me.normals_split_custom_set_from_vertices([cv(x) for x in nrms])
        ob = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(ob)
        bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, self.name + ".glb"), export_format="GLB", export_yup=True, export_animations=False,
                                  export_vertex_color="ACTIVE", export_normals=True)
        print("prop %s: %d faces" % (self.name, len(faces)))


def canopy(p, centre, r, n, size, top=1.0):
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n
        a = i * 2.39996
        s = math.sqrt(1 - y * y)
        d = Vector((math.cos(a) * s, y, math.sin(a) * s))
        if d.y < -0.55:
            continue
        jitter = p.rng.uniform(0.72, 1.05)
        q = Vector(centre) + Vector((d.x * r[0], d.y * r[1], d.z * r[2])) * jitter
        shade = (0.42 + 0.58 * (d.y * 0.5 + 0.5)) * (0.72 + 0.28 * (jitter - 0.72) / 0.33) * p.rng.uniform(0.88, 1.08) * top
        p.card(q, d, size * p.rng.uniform(0.8, 1.2), min(shade, 1.1))


def tree(name, seed, h, r, puffs, lean, cards, size, tris=1500):
    p = Prop(name, seed)
    R = p.rng
    trunk = bez((0, -0.6, 0), (lean[0] * 0.2, h * 0.55, lean[1] * 0.2), (lean[0], h, lean[1]), 7)
    p.tube(BARK, trunk, [r * (1.35 - 0.85 * (i / 7) ** 0.6) for i in range(8)], 0.25 * r)
    for i in range(7):  # buttress roots
        a = i * 2 * math.pi / 7 + R.uniform(-0.3, 0.3)
        L = r * R.uniform(2.6, 4.0)
        p.tube(BARK_D if i % 2 else BARK, bez((math.cos(a) * r * 0.4, r * R.uniform(1.6, 2.6), math.sin(a) * r * 0.4), (math.cos(a) * r * 1.4, r * 0.5, math.sin(a) * r * 1.4), (math.cos(a) * L, -0.35, math.sin(a) * L), 5),
               [r * 0.55, r * 0.5, r * 0.40, r * 0.30, r * 0.2, r * 0.1], r * 0.5)
    for c, rad in puffs:
        s = trunk[4 + (hash((round(c[0], 2), seed)) % 3)]
        e = (c[0], c[1] - rad[1] * 0.25, c[2])
        mid = ((s[0] + e[0]) / 2, min(s[1], e[1]) + abs(e[1] - s[1]) * 0.25, (s[2] + e[2]) / 2)
        p.tube(BARK, bez(s, mid, e, 5), [r * 0.42 * (1 - i / 6.5) + 0.03 for i in range(6)], r * 0.25)
        canopy(p, c, rad, int(cards * rad[0] * rad[0] / 4), size)
    p.build(tris, disp=0.09 * r / 0.5, freq=3.0, res=170, ridged=0.6, moss=0.55, stretch=(1, 3.5, 1))


def rock(name, seed, blobs, tris, disp, freq):
    p = Prop(name, seed)
    for (x, y, z), (a, b, c), ry, col in blobs:
        p.box(col, (a, b, c), T(x, y, z) @ RY(ry) @ RZ(p.rng.uniform(-0.2, 0.2)) @ RX(p.rng.uniform(-0.2, 0.2)), 0.18)
    p.build(tris, disp=disp, freq=freq, res=100, ridged=0.45, moss=0.9)


def tree_a():
    tree("tree_a", 3, 5.2, 0.42, [((0.2, 6.7, 0), (2.5, 1.7, 2.5)), ((-1.9, 5.7, 0.7), (1.7, 1.15, 1.7)), ((1.8, 5.5, -1.0), (1.8, 1.2, 1.7)), ((0.3, 5.4, 1.9), (1.6, 1.05, 1.6)), ((-0.6, 5.9, -1.8), (1.6, 1.1, 1.6))], (0.3, 0.1), 78, 0.62)


def tree_far():
    """tree_a for the woods beyond the glade: a few big leaf clumps instead of hundreds of small ones."""
    tree("tree_far", 3, 5.2, 0.42, [((0.2, 6.7, 0), (2.5, 1.7, 2.5)), ((-1.9, 5.7, 0.7), (1.7, 1.15, 1.7)), ((1.8, 5.5, -1.0), (1.8, 1.2, 1.7)), ((0.3, 5.4, 1.9), (1.6, 1.05, 1.6)), ((-0.6, 5.9, -1.8), (1.6, 1.1, 1.6))], (0.3, 0.1), 9, 1.75, tris=110)


def tree_b():
    tree("tree_b", 8, 7.6, 0.36, [((1.1, 8.6, 0.2), (3.5, 1.05, 3.4)), ((-1.8, 7.3, -0.9), (1.9, 0.75, 1.9)), ((2.7, 7.4, 1.5), (1.6, 0.65, 1.6))], (1.1, 0.2), 82, 0.6)


def tree_c():
    tree("tree_c", 21, 10.5, 0.85, [((0.4, 13.2, 0), (4.2, 2.9, 4.2)), ((-3.4, 11.2, 1.3), (3.0, 1.9, 2.9)), ((3.4, 10.9, -1.2), (3.0, 1.9, 3.0)), ((0.6, 10.6, 3.5), (2.7, 1.7, 2.7)), ((-0.8, 11.5, -3.4), (2.8, 1.9, 2.8))], (0.5, 0.0), 56, 0.95)


def bush():
    p = Prop("bush", 5)
    p.tube(BARK, [(0, -0.2, 0), (0, 0.4, 0)], [0.07, 0.04])
    canopy(p, (0, 0.55, 0), (0.95, 0.65, 0.9), 70, 0.36)
    canopy(p, (0.7, 0.35, 0.3), (0.6, 0.42, 0.6), 30, 0.32)
    p.build(100, res=30)


def rock_a():
    rock("rock_a", 11, [((0, 0.45, 0), (0.75, 0.6, 0.6), 0.3, ROCK), ((0.55, 0.2, 0.35), (0.45, 0.35, 0.4), 0.9, ROCK_D)], 900, 0.10, 1.6)


def rock_b():
    rock("rock_b", 12, [((0, 1.2, 0), (1.1, 1.6, 0.9), 0.2, ROCK), ((0.95, 0.6, 0.35), (0.8, 0.95, 0.8), 0.8, ROCK_L), ((-0.8, 0.45, -0.3), (0.75, 0.7, 0.7), 1.4, ROCK_D)], 1700, 0.17, 0.95)


def rock_c():
    """A cliff slab for dressing rock faces."""
    rock("rock_c", 13, [((0, 2.6, 0), (1.9, 3.1, 1.0), 0.1, ROCK), ((1.7, 1.8, 0.2), (1.1, 2.3, 0.95), 0.4, ROCK_L), ((-1.7, 1.5, 0.15), (1.1, 2.0, 0.95), -0.3, ROCK_D), ((0.3, 5.2, -0.2), (1.2, 0.8, 0.9), 0.2, ROCK_L)], 2600, 0.24, 0.62)


def arch():
    """Rock bridge over the drowned gap: only a diver fits beneath it."""
    p = Prop("arch", 31)
    pts = bez((0, 1.8, -6.2), (0, 0.7, 0), (0, 1.8, 6.2), 9)
    p.tube(ROCK, pts, [2.6, 2.4, 2.2, 2.1, 2.05, 2.05, 2.1, 2.2, 2.4, 2.6], 0.6)
    for i, (y, z, r) in enumerate(((4.6, -4.5, 2.5), (4.6, 0.3, 2.6), (4.8, 4.6, 2.5), (7.4, -2, 2.0), (7.3, 2.4, 1.9))):
        p.box(ROCK_L if i % 2 else ROCK_D, (1.5, r, r), T(0, y, z) @ RX(i * 0.35), 0.5)
    p.build(4200, disp=0.35, freq=0.55, res=130, ridged=0.5, moss=0.9)


def cracked_wall():
    p = Prop("cracked_wall", 41)
    R = p.rng
    for row in range(5):
        for i in range(5):
            x = -2.6 + i * 1.3 + (0.6 if row % 2 else 0)
            p.box(R.choice([ROCK, ROCK_D, ROCK_L, (0.60, 0.48, 0.36)]), (0.66, 0.60, 0.62), T(x, 0.5 + row * 1.12, R.uniform(-0.12, 0.12)) @ RZ(R.uniform(-0.14, 0.14)) @ RY(R.uniform(-0.2, 0.2)), 0.03)
    p.build(4200, disp=0.07, freq=1.8, res=130, ridged=0.5, moss=0.25)


def chunk():
    rock("chunk", 42, [((0, 0, 0), (0.42, 0.36, 0.36), 0.3, ROCK)], 220, 0.08, 2.5)


def ice_wall():
    p = Prop("ice_wall", 51)
    R = p.rng
    for i in range(26):
        z = -3.3 + 6.6 * (i / 25)
        for k in range(2):
            h = R.uniform(3.2, 6.4) * (1 - 0.25 * abs(z) / 3.3)
            x = R.uniform(-0.5, 0.5)
            c = R.choice([(0.62, 0.86, 1.0), (0.45, 0.74, 0.96), (0.80, 0.95, 1.0)])
            p.shard(c, (x, -0.6, z + R.uniform(-0.15, 0.15)), (x + R.uniform(-0.7, 0.7), h, z + R.uniform(-0.8, 0.8)), R.uniform(0.32, 0.6))
    p.build(10)


def heartstone():
    p = Prop("heartstone", 61)
    p.shard((0.35, 1.0, 0.45), (0, 0, 0), (0, 0.75, 0), 0.34, 6)
    p.shard((0.25, 0.85, 0.40), (0, 0, 0), (0, -0.55, 0), 0.30, 6)
    for i in range(5):
        a = i * 2 * math.pi / 5
        p.shard((0.55, 1.0, 0.60), (math.cos(a) * 0.12, 0, math.sin(a) * 0.12), (math.cos(a) * 0.42, 0.34, math.sin(a) * 0.42), 0.10, 5)
    p.build(10)


def cage():
    p = Prop("cage", 71)
    th = (0.36, 0.17, 0.25)
    for i in range(9):
        a = i * 2 * math.pi / 9
        c, s = math.cos(a), math.sin(a)
        c2, s2 = math.cos(a + 0.9), math.sin(a + 0.9)
        pts = bez((c * 1.7, -0.3, s * 1.7), (c * 2.4, 2.3, s * 2.4), (c2 * 0.25, 3.25, s2 * 0.25), 9)
        p.tube(th, pts, [0.17 - 0.011 * k for k in range(10)], 0.06)
        for k in (2, 4, 6):
            q = Vector(pts[k])
            o = Vector((q.x, 0.5, q.z)).normalized()
            p.tube((0.88, 0.70, 0.50), [tuple(q), tuple(q + o * 0.4)], [0.07, 0.008], 0.02)
    ring = [(math.cos(a) * 2.06, 1.35 + 0.18 * math.sin(3 * a), math.sin(a) * 2.06) for a in [k * 2 * math.pi / 26 for k in range(27)]]
    p.tube((0.30, 0.36, 0.14), ring, [0.085] * 27, 0.05)
    p.build(6500, disp=0.035, freq=4, res=170)


def waygate():
    p = Prop("waygate", 81)
    n = 15
    for i in range(n):
        a = math.pi * (-0.13 + 1.26 * i / (n - 1))
        p.box(ROCK_L if i % 2 else ROCK, (0.36, 0.34, 0.42), T(math.cos(a) * 2.0, 1.75 + math.sin(a) * 2.0, 0) @ RZ(a) @ RX(p.rng.uniform(-.06, .06)), 0.03)
    for sx in (-1, 1):
        p.box(ROCK_D, (0.62, 0.5, 0.72), T(sx * 1.95, 0.25, 0), 0.04)
    p.box(ROCK, (2.4, 0.16, 1.25), T(0, 0.0, 0), 0.05)
    p.tube((0.30, 0.42, 0.14), bez((-2.6, 0, 0.5), (-2.9, 3.2, 0.2), (0.4, 4.35, 0.42), 10), [0.09] * 11, 0.05)
    p.build(4200, disp=0.045, freq=2.2, res=150, ridged=0.4, moss=0.8)


def pedestal():
    p = Prop("pedestal", 82)
    p.prims.append(Prim("cone", T(0, -0.6, 0), (3.0, 2.8, 1.0), ROCK_D, 0, 0.05))
    p.prims.append(Prim("cone", T(0, 0.3, 0), (2.4, 2.25, 0.5), ROCK, 0, 0.05))
    for i in range(8):
        a = i * math.pi / 4
        p.ell(ROCK_L, 0.42, T(math.cos(a) * 2.3, 0.62, math.sin(a) * 2.3) @ S(1, 0.7, 1), 0.06)
    p.build(2600, disp=0.05, freq=1.8, res=130, ridged=0.4, moss=0.7)


def column():
    p = Prop("column", 83)
    p.box(ROCK, (0.62, 0.28, 0.62), T(0, 0.15, 0), 0.04)
    for i in range(4):
        p.prims.append(Prim("cone", T(0.03 * (-1) ** i, 0.4 + i * 0.86, 0) @ RY(i), (0.44, 0.42, 0.85), ROCK_L if i % 2 else ROCK, 0, 0.02))
    p.box(ROCK_L, (0.58, 0.2, 0.58), T(0.05, 3.95, 0) @ RZ(0.06), 0.03)
    p.build(1700, disp=0.05, freq=2.0, res=110, ridged=0.5, moss=0.8)


def mushroom():
    p = Prop("mushroom", 91)
    for x, z, h, r in ((0, 0, 0.62, 0.42), (0.42, 0.2, 0.34, 0.25), (-0.28, 0.32, 0.24, 0.19)):
        p.tube((0.88, 0.80, 0.66), bez((x, -0.1, z), (x + 0.05, h * 0.5, z), (x, h, z), 4), [r * 0.34, r * 0.26, r * 0.23, r * 0.22, r * 0.22], 0.03)
        p.ell((0.80, 0.22, 0.16), r, T(x, h, z) @ S(1, 0.52, 1), 0.03)
        for i in range(6):
            a = i * 1.05 + x * 9
            p.ell((0.98, 0.90, 0.72), r * 0.17, T(x + math.cos(a) * r * 0.62, h + r * 0.38, z + math.sin(a) * r * 0.62) @ S(1, 0.5, 1), 0.01)
    p.build(1500, res=130)


def vine_wall():
    """Climbable ivy on the north cliff (leans back with the slope)."""
    p = Prop("vine_wall", 95)
    R = p.rng
    for i in range(9):
        x = -2.3 + i * 0.57
        pts = [(x + 0.28 * math.sin(k * 0.9 + i * 2), -0.3 + k * 0.62, 0.22 - k * 0.62 * 0.27 + 0.06 * math.sin(k + i)) for k in range(12)]
        p.tube((0.33, 0.27, 0.13) if i % 2 else (0.28, 0.36, 0.12), pts, [0.075] * 12, 0.03)
        for k in range(1, 12):
            for _ in range(3):
                q = pts[k]
                p.card((q[0] + R.uniform(-.35, .35), q[1] + R.uniform(-.3, .3), q[2] + 0.14 + R.uniform(0, .1)), (R.uniform(-.3, .3), .5, 1), R.uniform(.2, .34), R.uniform(.6, 1.0))
    p.build(2200, res=150)


ALL = [vine_wall, tree_a, tree_far, tree_b, tree_c, bush, rock_a, rock_b, rock_c, arch, cracked_wall, chunk, ice_wall, heartstone, cage, waygate, pedestal, column, mushroom]
if __name__ == "__main__":
    want = sys.argv[1:]
    for fn in ALL:
        if not want or fn.__name__ in want:
            fn()

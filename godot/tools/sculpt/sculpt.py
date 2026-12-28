"""Sculpting back end for the Godot version.

The model scripts in tools/blender/models describe creatures as spheres, cones and boxes. The C++
game draws those shapes as they are. Here the same shapes become one signed-distance field, blended
smoothly like clay, then meshed, decimated, skinned and baked to colour, normal and gloss textures.
Small crisp parts (eyes, claws, crystals, wings) stay as separate meshes.

The clay is unwrapped and textured by bake.py. The small crisp parts carry vertex colours only.

  PYTHONPATH=<bpy env> python3 godot/tools/sculpt/build.py fenna stonehorn
"""
import math
import os
import sys

import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector
from scipy.ndimage import gaussian_filter
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from skimage.measure import marching_cubes

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, "tools", "blender"))
import k64blend  # noqa: E402
from k64blend import C, T  # noqa: E402
import bake  # noqa: E402
import coat  # noqa: E402

_Base = k64blend.Model


def _npm(m):
    return np.array([[m[i][j] for j in range(4)] for i in range(4)], dtype=np.float32)


class Prim:
    """One clay shape: distance function in world (game) space, colour, bone, blend radius."""

    def __init__(self, kind, m, params, color, bone, k):
        self.kind, self.params, self.color, self.bone, self.k = kind, params, np.array(color, np.float32), bone, k
        loc, rot, scl = m.decompose()
        self.scl = np.array([abs(s) for s in scl], np.float32)
        r = Matrix.LocRotScale(loc, rot, None)
        self.inv = _npm(r.inverted())
        ext = self.extent()
        corners = np.array([[x, y, z, 1] for x in ext[0] for y in ext[1] for z in ext[2]], np.float32)
        w = corners @ _npm(r).T
        self.lo, self.hi = w[:, :3].min(0), w[:, :3].max(0)

    def extent(self):
        s = self.scl
        if self.kind == "ell":
            r = self.params[0] * s
            return [(-r[0], r[0]), (-r[1], r[1]), (-r[2], r[2])]
        if self.kind == "cone":
            r0, r1, h = self.params
            r = max(r0, r1)
            return [(-r * s[0], r * s[0]), (0, h * s[1]), (-r * s[2], r * s[2])]
        if self.kind == "round":
            r0, r1, h = self.params
            r = max(r0, r1)
            return [(-r, r), (-r0, h + r1), (-r, r)]
        h = np.array(self.params) * s
        return [(-h[0], h[0]), (-h[1], h[1]), (-h[2], h[2])]

    def axis(self):
        """Direction hair and fur follow on this shape: along a limb, or the longest way across a blob."""
        if self.kind in ("cone", "round"):
            return self.inv[1, :3] * 1.0
        s = self.scl if self.kind == "ell" else self.scl * np.array(self.params, np.float32)
        i = int(np.argmax(s))
        return self.inv[i, :3] * float(1 - np.sort(s)[1] / s[i])

    def thick(self):
        """Its smallest radius."""
        s = self.scl
        if self.kind == "ell":
            return float(self.params[0] * s.min())
        if self.kind == "box":
            return float((np.array(self.params) * s).min())
        return float(max(self.params[0], self.params[1]) * (min(s[0], s[2]) if self.kind == "cone" else 1))

    def dist(self, p):
        q = p @ self.inv[:3, :3].T + self.inv[:3, 3]
        s = self.scl
        if self.kind == "ell":
            r = np.maximum(self.params[0] * s, 1e-4)
            k0 = np.linalg.norm(q / r, axis=-1)
            k1 = np.linalg.norm(q / (r * r), axis=-1)
            return np.where(k1 > 1e-6, k0 * (k0 - 1) / np.maximum(k1, 1e-6), -r.min())
        if self.kind == "cone":  # capped cone, slightly rounded
            r0, r1, h = self.params
            sxz = 0.5 * (s[0] + s[2])
            r0, r1, h = r0 * sxz, r1 * sxz, h * s[1]
            rd = min(0.25 * max(r0, r1), 0.03, h * 0.3)
            x = np.hypot(q[..., 0] * sxz / s[0], q[..., 2] * sxz / s[2])
            hh = h / 2 - rd
            a0, a1 = max(r0 - rd, 1e-3), max(r1 - rd, 1e-3)
            y = q[..., 1] - h / 2
            k1x, k1y, k2x, k2y = a1, hh, a1 - a0, 2 * hh
            cax = x - np.minimum(x, np.where(y < 0, a0, a1))
            cay = np.abs(y) - hh
            t = np.clip(((k1x - x) * k2x + (k1y - y) * k2y) / (k2x * k2x + k2y * k2y), 0, 1)
            cbx, cby = x - k1x + k2x * t, y - k1y + k2y * t
            sg = np.where((cbx < 0) & (cay < 0), -1.0, 1.0)
            return sg * np.sqrt(np.minimum(cax * cax + cay * cay, cbx * cbx + cby * cby)) - rd
        if self.kind == "round":  # two balls and the skin stretched between them
            r0, r1, h = self.params
            x, y = np.hypot(q[..., 0], q[..., 2]), q[..., 1]
            b = np.clip((r0 - r1) / h, -0.999, 0.999)
            a = math.sqrt(1 - b * b)
            k = -b * x + a * y
            return np.where(k < 0, np.hypot(x, y) - r0, np.where(k > a * h, np.hypot(x, y - h) - r1, x * a + y * b - r0))
        h = np.array(self.params, np.float32) * s
        rd = 0.4 * h.min()
        d = np.abs(q) - (h - rd)
        return np.linalg.norm(np.maximum(d, 0), axis=-1) + np.minimum(d.max(-1), 0) - rd


# surface kinds understood by bake.py
SURF = {"skin": 0, "hair": 1, "cloth": 2, "leather": 3, "fur": 4, "stone": 5, "horn": 6, "eye": 7, "metal": 8, "wet": 9, "scale": 10, "wood": 11}


class SculptModel(_Base):
    BLEND = 0.45     # how much neighbouring shapes melt together, relative to their thickness
    BLEND_MAX = 0.09
    TRIS = 7000
    PAINT = 0.002    # softness of colour borders, metres
    RAGGED = 0.0     # how uneven colour borders are, metres
    FLOW = (0.0, -0.4, 1.0)  # way fur lies where the shapes don't say
    TEX = int(os.environ.get("TEX", 2048))
    SCALE = 1.0      # size of the surface grain
    MELT = 0.013     # how far the big forms flow into each other, metres (times SCALE)
    SMALL = 0.050    # shapes thinner than this stay crisp, metres (times SCALE)
    FINE = 250       # sculpting grid: cells along the longest side
    TUFT = None      # length of the locks of fur; 0 for none
    LAND = True      # it stands on the ground, so no locks at its feet
    LID = 40         # how far open the upper lids rest, degrees
    TOON = False     # the cartoon look: plain colours and ink lines, see bake.flat_paint
    INK = 0.007      # half the width of those lines, metres
    INK_COLOR = (0.05, 0.05, 0.08)
    hairy = None     # function(points) -> 0..1, where locks grow
    dense = None     # function(points) -> how much more texture they get

    def __init__(self, name, detail=1.0):
        super().__init__(name, detail)
        self.detail = 2.0
        self.clay = {}  # stage -> [Prim]
        self.crisp_colors = []
        self.col = self.bm.loops.layers.float_color.new("Color")
        self.force_clay = False
        self.blend = None
        self.surf = {}   # colour -> surface kind (see SURF); shapes default to skin
        self.eyes = []   # (centre, size, into its frame, radii, bone, lid colour)
        self.normals = {}
        self.paint = []  # functions(ctx) that paint on top of the default surfaces, see bake.py

    def _add(self, kind, xf, params, color, rmin):
        m = T(*self.offset) @ xf
        k = self.blend if self.blend is not None else min(self.BLEND * rmin, self.BLEND_MAX)
        self.clay.setdefault(self.cur_stage, []).append(Prim(kind, m, params, color, self.bone_index[self.cur_bone], max(k, 0.004)))

    def _finish(self, verts, color, alpha, smooth, noise, grad):
        faces = set()
        for v in verts:
            faces.update(v.link_faces)
            v[self.deform][self.bone_index[self.cur_bone]] = 1.0
        mi = self._material(alpha, tuple(color) in self.glow_colors)
        lin = tuple(srgb(c) for c in color) + (alpha,)
        for f in faces:
            f.material_index = mi
            f.smooth = smooth
            for lp in f.loops:
                lp[self.col] = lin

    def _crisp(self, color, alpha, size):
        return not self.force_clay and (alpha < 0.999 or tuple(color) in self.glow_colors or size < 0.05
                                        or min(color) > 0.93 or max(color) < 0.17)

    def sphere(self, color, r, xf=Matrix(), segs=10, rings=7, alpha=1.0, noise=0.06, grad=0.12):
        s = [abs(x) * r for x in xf.to_scale()]
        if self._crisp(color, alpha, max(s)):
            return super().sphere(color, r, xf, segs, rings, alpha, noise, grad)
        self._add("ell", xf, (r,), color, min(s))

    def cyl(self, color, r0, r1, h, xf=Matrix(), segs=10, alpha=1.0, smooth=True, noise=0.06, grad=0.12):
        if not smooth or self._crisp(color, alpha, max(r0, r1, h / 2)):
            return super().cyl(color, r0, r1, h, xf, segs, alpha, smooth, noise, grad)
        self._add("cone", xf, (r0, r1, h), color, max(min(r0, r1), 0.3 * max(r0, r1)))

    def box(self, color, half, xf=Matrix(), alpha=1.0, noise=0.05, grad=0.12):
        if self._crisp(color, alpha, max(half)):
            return super().box(color, half, xf, alpha, noise, grad)
        self._add("box", xf, tuple(half), color, min(half))

    def limb(self, color, a, b, r0, r1):
        """A smooth tapering segment with ball ends; chains of these have no ridges at the joints."""
        a, b = Vector(a), Vector(b)
        d = b - a
        if d.length < 1e-5:
            return
        self._add("round", Matrix.LocRotScale(a, Vector((0, 1, 0)).rotation_difference(d), None), (r0, r1, d.length), color, min(r0, r1) + 0.3 * max(r0, r1))

    def tongue(self, color, pts, radii, sides=10):
        """One smooth lathed shape along pts, for flames."""
        rings = []
        for i, (p, r) in enumerate(zip(pts, radii)):
            d = (Vector(pts[min(i + 1, len(pts) - 1)]) - Vector(pts[max(i - 1, 0)])).normalized()
            u = d.cross(Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))).normalized()
            w = u.cross(d)
            rings.append([self.bm.verts.new(k64blend.G(Vector(p) + (u * math.cos(a) + w * math.sin(a)) * r)) for a in (k * math.tau / sides for k in range(sides))])
        for a, b in zip(rings, rings[1:]):
            for k in range(sides):
                self.bm.faces.new((a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]))
        fs = {f for r in rings for v in r for f in v.link_faces}
        bmesh.ops.recalc_face_normals(self.bm, faces=list(fs))
        self._finish([v for r in rings for v in r], color, 1.0, True, 0, 0)

    def eye(self, xf, rx, ry, iris, depth=0.62, **kw):
        """A painted eyeball at xf, looking down its -Z."""
        m = T(*self.offset) @ xf
        loc, rot, _ = m.decompose()
        was, self.force_clay = self.force_clay, True
        blend, self.blend = self.blend, 0.002
        col = (0.95, 0.95, 0.941)
        self.surf[col] = "eye"
        self.sphere(col, 1.0, xf @ Matrix.Diagonal((rx, ry, rx * depth, 1)))
        self.force_clay, self.blend = was, blend
        inv = _npm(Matrix.LocRotScale(loc, rot, None).inverted())
        self.paint.append((bake.ink_eye if self.TOON else bake.eye)(inv, (rx, ry), iris, **kw))
        if self.LID:
            self.eyes.append([np.array(loc, np.float32), max(rx, ry), inv, (rx, ry, rx * depth), self.cur_bone, None])

    # ---- meshing ----
    def _field(self, prims, p):
        d = None
        for pr in prims:
            e = pr.dist(p)
            if d is None:
                d = e
            else:
                h = np.maximum(pr.k - np.abs(d - e), 0) / pr.k
                d = np.minimum(d, e) - h * h * pr.k * 0.25
        return d

    def _mesh_clay(self, stage, prims, tris):
        melt = self.MELT * self.SCALE
        pad = 0.06 + 3 * melt
        lo = np.min([p.lo for p in prims], 0) - pad
        hi = np.max([p.hi for p in prims], 0) + pad
        step = float(np.clip((hi - lo).max() / self.FINE, 0.0045, 0.016))
        n = np.ceil((hi - lo) / step).astype(int) + 1
        ax = [lo[i] + np.arange(n[i], dtype=np.float32) * step for i in range(3)]
        vol = np.full(tuple(n), 1.0, np.float32)
        thin = np.full(tuple(n), 1.0, np.float32)
        for pr in prims:  # each shape only touches its own neighbourhood of the grid
            m = pr.k + 3 * step + 4 * melt
            a = np.maximum(np.floor((pr.lo - m - lo) / step).astype(int), 0)
            b = np.minimum(np.ceil((pr.hi + m - lo) / step).astype(int) + 1, n)
            sl = tuple(slice(a[i], b[i]) for i in range(3))
            g = np.stack(np.meshgrid(*[ax[i][sl[i]] for i in range(3)], indexing="ij"), -1)
            e = pr.dist(g).astype(np.float32)
            d = vol[sl]
            h = np.maximum(pr.k - np.abs(d - e), 0) / pr.k
            vol[sl] = np.minimum(d, e) - h * h * pr.k * 0.25
            if pr.thick() < self.SMALL * self.SCALE:
                thin[sl] = np.minimum(thin[sl], e)
        # let the big forms flow together like clay under a thumb; the small ones keep their edges
        if melt > 0:
            soft = gaussian_filter(np.clip(vol, -4 * melt, 4 * melt), melt / step)
            w = bake.smooth(0.0, 1.6 * melt, thin)
            vol = vol + (soft - np.clip(vol, -4 * melt, 4 * melt)) * w
            self.vol = (lo, step, vol, w)
        else:
            self.vol = None
        v, f, _, _ = marching_cubes(vol, 0.0)
        # crumbs that broke off thin tips
        lab = connected_components(coo_matrix((np.ones(len(f) * 2), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), shape=(len(v),) * 2), directed=False)[1]
        big = np.bincount(lab[f[:, 0]], minlength=lab.max() + 1) * step * step * 0.5 > (0.035 * self.SCALE) ** 2
        f = f[big[lab[f[:, 0]]]]
        used = np.unique(f)
        to = np.zeros(len(v), int)
        to[used] = np.arange(len(used))
        v, f = v[used], to[f]
        v = v * step + lo
        me = bpy.data.meshes.new("clay")
        me.from_pydata([tuple(k64blend.G(x)) for x in v], [], [tuple(int(i) for i in t) for t in f])
        ob = bpy.data.objects.new("clay", me)
        bpy.context.scene.collection.objects.link(ob)
        bpy.context.view_layer.objects.active = ob
        if len(f) > tris:
            mod = ob.modifiers.new("d", "DECIMATE")
            mod.ratio = tris / len(f)
            bpy.ops.object.modifier_apply(modifier="d")
        me = ob.data
        co = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        gp = np.stack([-co[:, 0], co[:, 2], co[:, 1]], -1)  # Blender -> game space
        # bone weights from the nearest shapes
        ds = np.stack([np.abs(pr.dist(gp)) for pr in prims], -1)
        dn = ds - ds.min(-1, keepdims=True)
        wb0 = np.exp(-dn / getattr(self, "SKIN", 0.03))
        wb = np.zeros((len(gp), len(self.bones)), np.float32)
        for i, pr in enumerate(prims):
            wb[:, pr.bone] = np.maximum(wb[:, pr.bone], wb0[:, i])
        kinds = [SURF[self.surf.get(tuple(round(float(x), 4) for x in pr.color), self.surf.get("*", "skin"))] for pr in prims]
        bake.unwrap(ob, self.dense)
        bake.bake(self, ob, prims, stage, kinds, self.TEX if stage == 0 else self.TEX // 2, self.texpath, self.SCALE)
        uvs = np.empty(len(me.loops) * 2, np.float32)
        me.uv_layers.active.data.foreach_get("uv", uvs)
        uvs = uvs.reshape(-1, 2)
        polys = [(tuple(p.vertices), tuple(p.loop_indices)) for p in me.polygons]
        bpy.data.objects.remove(ob)
        # append to the crisp mesh
        base = [self.bm.verts.new(c) for c in co]
        for i, vt in enumerate(base):
            w = wb[i]
            idx = np.argsort(-w)[:4]
            tot = w[idx].sum()
            for j in idx:
                if w[j] / tot > 0.03:
                    vt[self.deform][int(j)] = float(w[j] / tot)
        if stage == 0:
            for e in self.eyes:  # lids take the colour of the skin over the eye
                q = (np.linalg.inv(e[2]) @ np.array([0, e[3][1] * 1.5, -e[3][2] * 0.5, 1]))[:3].astype(np.float32)[None]
                c = [(abs(float(pr.dist(q)[0])), i) for i, pr in enumerate(prims) if kinds[i] != SURF["eye"] and max(pr.color) > 0.2]
                e[5] = tuple(float(x) for x in prims[min(c)[1]].color)
            at = [[(int(j), float(w[j] / w.sum())) for j in np.argsort(-w)[:4] if w[j] / w.sum() > 0.03] for w in wb]
            coat.tufts(self, prims, kinds, gp, polys, uvs, at, np.random.default_rng(len(self.name) * 7 + 3))
        self.cur_stage = stage
        mi = self._clay_material()
        for vs, ls in polys:
            try:
                fc = self.bm.faces.new([base[i] for i in vs])
            except ValueError:
                continue
            fc.smooth = True
            fc.material_index = mi
            for lp, i in zip(fc.loops, ls):
                lp[self.uv].uv = uvs[i]
                lp[self.col] = (1, 1, 1, 1)
        return len(polys)

    def _clay_material(self):
        name = "clay" + ("" if self.cur_stage == 0 else "_stage%d" % self.cur_stage)
        if name not in self.mat_index:
            self.mat_index[name] = len(self.materials)
            self.materials.append(name)
        return self.mat_index[name]

    def build(self, out_glb, out_blend):
        self.texpath = os.path.splitext(out_glb)[0]
        for stage, prims in self.clay.items():
            self._mesh_clay(stage, prims, int(self.TRIS if stage == 0 else self.TRIS * 0.25))
        self.bm.verts.ensure_lookup_table()
        self._out = (out_glb, out_blend)
        me = bpy.data.meshes.new(self.name)
        bmesh.ops.triangulate(self.bm, faces=[f for f in self.bm.faces if len(f.verts) > 3])
        self.bm.normal_update()
        self.bm.verts.index_update()
        lit = {v.index: n for v, n in self.normals.items()}
        self.bm.to_mesh(me)
        self.bm.free()
        obj = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(obj)
        if lit:
            me.normals_split_custom_set([lit.get(lp.vertex_index, (0, 0, 0)) for lp in me.loops])
        me.color_attributes.active_color_index = 0
        me.color_attributes.render_color_index = 0
        for name, _, _ in self.bones:
            obj.vertex_groups.new(name=name)
        for mname in self.materials:
            mat = bpy.data.materials.new(mname)
            mat.use_nodes = True
            nt = mat.node_tree
            vc = nt.nodes.new("ShaderNodeVertexColor")
            vc.layer_name = "Color"
            nt.links.new(vc.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
            me.materials.append(mat)
        self._rig(obj, me, out_glb, out_blend)

    def _rig(self, obj, me, out_glb, out_blend):
        arm = bpy.data.armatures.new(self.name + "_rig")
        rig = bpy.data.objects.new(self.name + "_rig", arm)
        bpy.context.scene.collection.objects.link(rig)
        bpy.context.view_layer.objects.active = rig
        bpy.ops.object.mode_set(mode="EDIT")
        for name, head, parent in self.bones:
            eb = arm.edit_bones.new(name)
            eb.head = k64blend.G(head)
            eb.tail = k64blend.G(head) + Vector((0, 0, 0.12))
            if parent:
                eb.parent = arm.edit_bones[parent]
        bpy.ops.object.mode_set(mode="OBJECT")
        obj.parent = rig
        obj.modifiers.new("Armature", "ARMATURE").object = rig
        coat.lids(self, rig, obj)
        rig.animation_data_create()
        bpy.context.scene.render.fps = 24
        for aname, (frames, keys, root) in self.actions.items():
            act = bpy.data.actions.new(aname)
            act.use_fake_user = True
            rig.animation_data.action = act
            for pb in rig.pose.bones:
                pb.rotation_mode = "XYZ"
                pb.location = (0, 0, 0)
                pb.rotation_euler = (0, 0, 0)
            for bname, seq in keys.items():
                pb = rig.pose.bones[bname]
                for f, (rx, ry, rz) in seq:
                    pb.rotation_euler = (math.radians(-rx), math.radians(ry), math.radians(-rz))
                    pb.keyframe_insert("rotation_euler", frame=f)
            pb = rig.pose.bones[self.bones[0][0]]
            for f, (x, y, z) in root or [(0, (0, 0, 0)), (frames, (0, 0, 0))]:
                pb.location = (-x, y, -z)
                pb.keyframe_insert("location", frame=f)
            for pb in rig.pose.bones:
                if pb.name not in keys:
                    pb.rotation_euler = (0, 0, 0)
                    pb.keyframe_insert("rotation_euler", frame=0)
                    pb.keyframe_insert("rotation_euler", frame=frames)
        if out_blend:
            bpy.ops.wm.save_as_mainfile(filepath=out_blend, compress=True)
        bpy.ops.object.select_all(action="SELECT")
        bpy.ops.export_scene.gltf(filepath=out_glb, export_format="GLB", export_animations=True, export_animation_mode="ACTIONS",
                                  export_force_sampling=True, export_frame_step=1, export_skins=True, export_try_sparse_sk=False, export_yup=True, export_tangents=True,
                                  export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True)
        tris = sum(len(p.vertices) - 2 for p in me.polygons)
        print("sculpted %s: %d triangles, %d bones, %d clips, materials %s" % (self.name, tris, len(self.bones), len(self.actions), self.materials))


def srgb(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


k64blend.Model = SculptModel  # the shared model scripts now build clay instead of primitives

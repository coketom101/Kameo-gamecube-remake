"""Sculpting back end for the Godot version.

The model scripts in tools/blender/models describe creatures as spheres, cones and boxes. The C++
game draws those shapes as they are. Here the same shapes become one signed-distance field, blended
smoothly like clay, then meshed, decimated, skinned and vertex painted (colour + baked occlusion).
Small crisp parts (eyes, claws, crystals, wings) stay as separate meshes.

Rest-pose position is stored in UV (x, y) and UV2 (z, side) so the game's shader can add skin or fur
detail that sticks to the body while it animates.

  PYTHONPATH=<bpy env> python3 godot/tools/sculpt/build.py fenna stonehorn
"""
import math
import os
import sys

import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector
from skimage.measure import marching_cubes

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, "tools", "blender"))
import k64blend  # noqa: E402
from k64blend import C, T  # noqa: E402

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
        h = np.array(self.params) * s
        return [(-h[0], h[0]), (-h[1], h[1]), (-h[2], h[2])]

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
        h = np.array(self.params, np.float32) * s
        rd = 0.4 * h.min()
        d = np.abs(q) - (h - rd)
        return np.linalg.norm(np.maximum(d, 0), axis=-1) + np.minimum(d.max(-1), 0) - rd


class SculptModel(_Base):
    BLEND = 0.45     # how much neighbouring shapes melt together, relative to their thickness
    BLEND_MAX = 0.09
    TRIS = 7000

    def __init__(self, name, detail=1.0):
        super().__init__(name, detail)
        self.detail = 2.0
        self.clay = {}  # stage -> [Prim]
        self.crisp_colors = []
        self.col = self.bm.loops.layers.float_color.new("Color")
        self.force_clay = False
        self.blend = None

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
        pad = 0.06
        lo = np.min([p.lo for p in prims], 0) - pad
        hi = np.max([p.hi for p in prims], 0) + pad
        step = float(np.clip((hi - lo).max() / 170, 0.006, 0.02))
        n = np.ceil((hi - lo) / step).astype(int) + 1
        ax = [lo[i] + np.arange(n[i], dtype=np.float32) * step for i in range(3)]
        vol = np.full(tuple(n), 1.0, np.float32)
        first = True
        for pr in prims:  # each shape only touches its own neighbourhood of the grid
            m = pr.k + 3 * step
            a = np.maximum(np.floor((pr.lo - m - lo) / step).astype(int), 0)
            b = np.minimum(np.ceil((pr.hi + m - lo) / step).astype(int) + 1, n)
            sl = tuple(slice(a[i], b[i]) for i in range(3))
            g = np.stack(np.meshgrid(*[ax[i][sl[i]] for i in range(3)], indexing="ij"), -1)
            e = pr.dist(g).astype(np.float32)
            d = vol[sl]
            h = np.maximum(pr.k - np.abs(d - e), 0) / pr.k
            vol[sl] = np.minimum(d, e) - h * h * pr.k * 0.25
        v, f, _, _ = marching_cubes(vol, 0.0)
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
        # colour and bone weights from the nearest shapes
        ds = np.stack([np.abs(pr.dist(gp)) for pr in prims], -1)
        dn = ds - ds.min(-1, keepdims=True)
        wc = np.exp(-dn / getattr(self, 'PAINT', 0.007))
        wc /= wc.sum(-1, keepdims=True)
        col = wc @ np.stack([pr.color for pr in prims])
        wb0 = np.exp(-dn / getattr(self, "SKIN", 0.03))
        wb = np.zeros((len(gp), len(self.bones)), np.float32)
        for i, pr in enumerate(prims):
            wb[:, pr.bone] = np.maximum(wb[:, pr.bone], wb0[:, i])
        # normals and ambient occlusion from the field
        e = step * 1.5
        ex = np.eye(3, dtype=np.float32) * e
        nrm = np.stack([self._field(prims, gp + ex[i]) - self._field(prims, gp - ex[i]) for i in range(3)], -1)
        nrm /= np.maximum(np.linalg.norm(nrm, axis=-1, keepdims=True), 1e-6)
        occ, size = 0, float((hi - lo).max())
        for i, h in enumerate((0.02, 0.05, 0.1, 0.18)):
            h *= size / 1.6
            occ = occ + (1 - np.clip(self._field(prims, gp + nrm * h) / h, 0, 1)) * (0.42, 0.28, 0.18, 0.12)[i]
        ao = 1 - 0.75 * np.clip(occ, 0, 1)
        shade = ao * (0.9 + 0.1 * nrm[:, 1])
        # painted shadows: darker areas lean towards the saturated, cooler side of the colour
        lin = np.where(col <= 0.04045, col / 12.92, ((col + 0.055) / 1.055) ** 2.4)
        lin = lin * (shade[:, None] ** np.array([0.9, 1.05, 0.85]))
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
        self.cur_stage = stage
        mi = self._material(1.0)
        for p in me.polygons:
            vs = [base[i] for i in p.vertices]
            try:
                fc = self.bm.faces.new(vs)
            except ValueError:
                continue
            fc.smooth = True
            fc.material_index = mi
            for lp, i in zip(fc.loops, p.vertices):
                lp[self.col] = (*[float(x) for x in lin[i]], 1.0)
        return len(me.polygons)

    def build(self, out_glb, out_blend):
        total = sum(len(p) for p in self.clay.values()) or 1
        for stage, prims in self.clay.items():
            self._mesh_clay(stage, prims, int(self.TRIS if stage == 0 else self.TRIS * 0.25))
        self.bm.verts.ensure_lookup_table()
        uv2 = self.bm.loops.layers.uv.new("Rest2")
        for f in self.bm.faces:
            for lp in f.loops:
                x, y, z = lp.vert.co
                lp[self.uv].uv = (x, z)
                lp[uv2].uv = (y, 0)
        self._out = (out_glb, out_blend)
        me = bpy.data.meshes.new(self.name)
        self.bm.normal_update()
        self.bm.to_mesh(me)
        self.bm.free()
        obj = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(obj)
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
                                  export_force_sampling=True, export_frame_step=1, export_skins=True, export_yup=True,
                                  export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True)
        tris = sum(len(p.vertices) - 2 for p in me.polygons)
        print("sculpted %s: %d triangles, %d bones, %d clips, materials %s" % (self.name, tris, len(self.bones), len(self.actions), self.materials))


def srgb(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


k64blend.Model = SculptModel  # the shared model scripts now build clay instead of primitives

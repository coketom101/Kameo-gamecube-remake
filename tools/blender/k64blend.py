"""Shapebloom Blender toolkit: build original low-poly, GameCube-era models from Python.

Each model script (tools/blender/models/<name>.py) describes its shapes in *game space*
(metres, +Y up, front facing -Z, like the C++ code) and its skeleton and animations.
This module turns that into a textured, rigged, animated Blender scene, then saves a
.blend (to tweak by hand) and exports the .glb the game loads.

Run headless:   blender --background --python tools/blender/build.py -- fenna
            or: python tools/blender/build.py fenna      (with the `bpy` module installed)
"""
import math
import random

import bpy  # must come first: it makes bmesh importable
import bmesh
from mathutils import Matrix, Vector

# Game space (x, y up, z back) -> Blender (x', y' = depth, z' up) with the front at Blender -Y.
# A proper rotation (det +1), so faces keep their winding.
C = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
CI = C.inverted()


def T(x, y, z):
    return Matrix.Translation((x, y, z))


def S(x, y, z):
    return Matrix.Diagonal((x, y, z, 1.0))


def RX(a):
    return Matrix.Rotation(a, 4, 'X')


def RY(a):
    return Matrix.Rotation(a, 4, 'Y')


def RZ(a):
    return Matrix.Rotation(a, 4, 'Z')


def G(v):
    """Game-space point -> Blender point."""
    return (C @ Vector((v[0], v[1], v[2], 1.0))).to_3d()


ATLAS = 256
CELL = 32  # 8 x 8 swatches


class Model:
    def __init__(self, name, detail=1.0):
        self.name = name
        self.detail = detail
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.verify()
        self.deform = self.bm.verts.layers.deform.verify()
        self.swatches = []  # (rgb, alpha, noise, grad)
        self.sw_index = {}
        self.bones = []  # (name, head_game, parent)
        self.bone_index = {}
        self.cur_bone = None
        self.offset = Vector((0, 0, 0))
        self.materials = []  # names
        self.mat_index = {}
        self.cur_stage = 0
        self.glow_colors = set()  # colours drawn full-bright in game (eyes, magma, light)
        self.actions = {}  # name -> (frames, {bone: [(frame, (rx, ry, rz))]}, root_loc [(frame, (x,y,z))])
        self.rng = random.Random(hash(name) & 0xFFFF)

    # ---------- palette ----------
    def swatch(self, rgb, alpha=1.0, noise=0.06, grad=0.12):
        key = (tuple(round(c, 3) for c in rgb), round(alpha, 2), round(noise, 3), round(grad, 3))
        if key in self.sw_index:
            return self.sw_index[key]
        if len(self.swatches) >= (ATLAS // CELL) ** 2:
            raise RuntimeError("too many colours for one atlas")
        self.sw_index[key] = len(self.swatches)
        self.swatches.append(key)
        return self.sw_index[key]

    # ---------- skeleton ----------
    def bone(self, name, head, parent=None):
        self.bone_index[name] = len(self.bones)
        self.bones.append((name, Vector(head), parent))

    def part(self, bone, stage=0, at=(0, 0, 0)):
        """Following shapes belong to `bone`; coordinates are relative to its head (plus `at`).
        stage 1 / 2 shapes only show once the creature has evolved that far."""
        self.cur_bone = bone
        self.offset = self.bones[self.bone_index[bone]][1] + Vector(at)
        self.cur_stage = stage
        return self

    def stage(self, s):
        self.cur_stage = s
        return self

    # ---------- shapes ----------
    def glows(self, *colors):
        """Shapes in these colours get a "_glow" material: the game draws them full-bright (unlit)."""
        self.glow_colors.update(tuple(c) for c in colors)
        return self

    def _material(self, alpha, glow=False):
        name = (("glass" if alpha < 0.999 else "skin") + ("_glow" if glow else "")
                + ("" if self.cur_stage == 0 else "_stage%d" % self.cur_stage))
        if name not in self.mat_index:
            self.mat_index[name] = len(self.materials)
            self.materials.append(name)
        return self.mat_index[name]

    def _finish(self, verts, color, alpha, smooth, noise, grad):
        sw = self.swatch(color, alpha, noise, grad)
        cx, cy = (sw % (ATLAS // CELL)) * CELL, (sw // (ATLAS // CELL)) * CELL
        m = 2.0 / ATLAS
        size = (CELL - 4) / ATLAS
        faces = set()
        for v in verts:
            faces.update(v.link_faces)
            v[self.deform][self.bone_index[self.cur_bone]] = 1.0
        mi = self._material(alpha, tuple(color) in self.glow_colors)
        for f in faces:
            f.material_index = mi
            f.smooth = smooth
            for loop in f.loops:
                u, w = loop[self.uv].uv
                u = min(max(u, 0.0), 1.0)
                w = min(max(w, 0.0), 1.0)
                loop[self.uv].uv = (cx / ATLAS + m + u * size, cy / ATLAS + m + w * size)

    def _xf(self, xf):
        return C @ T(*self.offset) @ xf @ CI

    def sphere(self, color, r, xf=Matrix(), segs=10, rings=7, alpha=1.0, noise=0.06, grad=0.12):
        segs = max(4, int(segs * self.detail))
        rings = max(3, int(rings * self.detail))
        res = bmesh.ops.create_uvsphere(self.bm, u_segments=segs, v_segments=rings, radius=r, matrix=self._xf(xf), calc_uvs=True)
        self._finish(res['verts'], color, alpha, True, noise, grad)

    def cyl(self, color, r0, r1, h, xf=Matrix(), segs=10, alpha=1.0, smooth=True, noise=0.06, grad=0.12):
        """Cylinder / cone along local +Y from 0 to h."""
        segs = max(3, int(segs * self.detail))
        # bmesh cones run along Blender Z, centred; _xf's trailing CI maps Blender Z to game Y.
        m = self._xf(xf @ T(0, h / 2, 0))
        res = bmesh.ops.create_cone(self.bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r0, radius2=max(r1, 1e-4),
                                    depth=h, matrix=m, calc_uvs=True)
        self._finish(res['verts'], color, alpha, smooth, noise, grad)

    def box(self, color, half, xf=Matrix(), alpha=1.0, noise=0.05, grad=0.12):
        res = bmesh.ops.create_cube(self.bm, size=1.0, matrix=self._xf(xf @ S(2 * half[0], 2 * half[1], 2 * half[2])), calc_uvs=True)
        self._finish(res['verts'], color, alpha, False, noise, grad)

    def seg(self, color, p, q, r0, r1, segs=8, alpha=1.0, smooth=True, noise=0.06, grad=0.12, cap=False):
        """A cylinder / cone from game-space point p to q (relative to the part), radius r0 at p and r1 at q.
        cap=True adds a sphere at q so chains of segments read as one bendy limb."""
        d = Vector(q) - Vector(p)
        ln = d.length
        if ln < 1e-6:
            return
        y = d.normalized()
        ref = Vector((0, 0, 1)) if abs(y.z) < 0.9 else Vector((1, 0, 0))
        x = ref.cross(y).normalized()
        z = x.cross(y)
        rot = Matrix(((x.x, y.x, z.x, 0), (x.y, y.y, z.y, 0), (x.z, y.z, z.z, 0), (0, 0, 0, 1)))
        self.cyl(color, r0, r1, ln, T(*p) @ rot, segs=segs, alpha=alpha, smooth=smooth, noise=noise, grad=grad)
        if cap and r1 > 1e-3:
            self.sphere(color, r1, T(*q), segs=max(4, segs - 2), rings=4, alpha=alpha, noise=noise, grad=grad)

    def chain(self, color, pts, radii, segs=8, alpha=1.0, noise=0.06, grad=0.12, colors=None):
        """A bendy tube through game-space points with a radius per point (tails, trunks, tentacles)."""
        for i in range(len(pts) - 1):
            c = colors[i] if colors else color
            self.seg(c, pts[i], pts[i + 1], radii[i], radii[i + 1], segs=segs, alpha=alpha, noise=noise, grad=grad,
                     cap=i < len(pts) - 2)

    def fin(self, color, a, b, c, alpha=1.0, noise=0.03, grad=0.0):
        """A double-sided triangle (wings, fins, leaves)."""
        to_blender = C @ T(*self.offset)  # the points are already in game space
        pts = [to_blender @ Vector((p[0], p[1], p[2])) for p in (a, b, c)]
        vs = []
        for order in ((0, 1, 2), (0, 2, 1)):
            tri = [self.bm.verts.new(pts[i]) for i in order]
            f = self.bm.faces.new(tri)
            uvs = [(0.0, 0.0), (1.0, 0.0), (0.5, 1.0)] if order == (0, 1, 2) else [(0.0, 0.0), (0.5, 1.0), (1.0, 0.0)]
            for loop, uv in zip(f.loops, uvs):
                loop[self.uv].uv = uv
            vs += tri
        self._finish(vs, color, alpha, False, noise, grad)

    # ---------- animation ----------
    def action(self, name, frames, keys, root=None):
        """keys: {bone: [(frame, (rx, ry, rz) degrees about game X/Y/Z)]}; root: [(frame, (x, y, z))] game-space offset."""
        self.actions[name] = (frames, keys, root or [])

    # ---------- output ----------
    def _atlas(self):
        img = bpy.data.images.new(self.name + "_atlas", ATLAS, ATLAS, alpha=True)
        px = [0.0] * (ATLAS * ATLAS * 4)
        per = ATLAS // CELL
        for i, (rgb, alpha, noise, grad) in enumerate(self.swatches):
            cx, cy = (i % per) * CELL, (i // per) * CELL
            rng = random.Random(i * 7919 + 13)
            for y in range(CELL):
                # bottom of the swatch (v=0) is the underside of a sphere: shade it a little darker
                g = 1.0 + grad * ((y / (CELL - 1)) - 0.5)
                for x in range(CELL):
                    n = 1.0 + (rng.random() - 0.5) * 2 * noise
                    o = ((cy + y) * ATLAS + cx + x) * 4
                    for k in range(3):
                        px[o + k] = max(0.0, min(1.0, rgb[k] * g * n))
                    px[o + 3] = alpha
        img.pixels = px
        img.file_format = 'PNG'
        img.pack()
        return img

    def build(self, out_glb, out_blend):
        # Mesh
        me = bpy.data.meshes.new(self.name)
        self.bm.normal_update()
        self.bm.to_mesh(me)
        self.bm.free()
        obj = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(obj)
        for name, _, _ in self.bones:
            obj.vertex_groups.new(name=name)
        img = self._atlas()
        for mname in self.materials:
            mat = bpy.data.materials.new(mname)
            mat.use_nodes = True
            nt = mat.node_tree
            bsdf = nt.nodes.get("Principled BSDF")
            tex = nt.nodes.new("ShaderNodeTexImage")
            tex.image = img
            tex.interpolation = 'Linear'
            nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
            bsdf.inputs["Roughness"].default_value = 0.8
            if "_glow" in mname:  # shows as emissive in Blender; the game keys off the name
                nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
                bsdf.inputs["Emission Strength"].default_value = 1.0
            if mname.startswith("glass"):
                nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
                if hasattr(mat, "surface_render_method"):
                    mat.surface_render_method = 'BLENDED'
                mat.use_backface_culling = False
            me.materials.append(mat)
        # Armature: every bone points straight up from its joint, so pose rotations
        # about local X / Y / Z are rotations about the joint's side / up / depth axes.
        arm = bpy.data.armatures.new(self.name + "_rig")
        rig = bpy.data.objects.new(self.name + "_rig", arm)
        bpy.context.scene.collection.objects.link(rig)
        bpy.context.view_layer.objects.active = rig
        bpy.ops.object.mode_set(mode='EDIT')
        for name, head, parent in self.bones:
            eb = arm.edit_bones.new(name)
            eb.head = G(head)
            eb.tail = G(head) + Vector((0, 0, 0.12))
            eb.roll = 0
            if parent:
                eb.parent = arm.edit_bones[parent]
        bpy.ops.object.mode_set(mode='OBJECT')
        obj.parent = rig
        mod = obj.modifiers.new("Armature", 'ARMATURE')
        mod.object = rig
        # Actions
        rig.animation_data_create()
        fps = 24
        bpy.context.scene.render.fps = fps
        for aname, (frames, keys, root) in self.actions.items():
            act = bpy.data.actions.new(aname)
            act.use_fake_user = True
            rig.animation_data.action = act
            for pb in rig.pose.bones:
                pb.rotation_mode = 'XYZ'
            for bname, seq in keys.items():
                pb = rig.pose.bones[bname]
                for f, (rx, ry, rz) in seq:
                    # game X -> -bone X, game Y (up) -> bone Y, game Z (back) -> bone -Z... (see C)
                    pb.rotation_euler = (math.radians(-rx), math.radians(ry), math.radians(-rz))
                    pb.keyframe_insert("rotation_euler", frame=f)
            if root:
                pb = rig.pose.bones[self.bones[0][0]]
                for f, (x, y, z) in root:
                    # bone-local: X = Blender X = -game x, Y = up = game y, Z = Blender -Y = -game z
                    pb.location = (-x, y, -z)
                    pb.keyframe_insert("location", frame=f)
            # make sure every bone has a key at the start and end so the clip lengths match
            for pb in rig.pose.bones:
                if pb.name not in keys:
                    pb.rotation_euler = (0, 0, 0)
                    pb.keyframe_insert("rotation_euler", frame=0)
                    pb.keyframe_insert("rotation_euler", frame=frames)
            for fc in _fcurves(act):
                for kp in fc.keyframe_points:
                    kp.interpolation = 'LINEAR'
        rig.animation_data.action = self.actions and bpy.data.actions.get("idle") or None
        bpy.ops.wm.save_as_mainfile(filepath=out_blend)
        bpy.ops.object.select_all(action='SELECT')
        bpy.ops.export_scene.gltf(filepath=out_glb, export_format='GLB', use_selection=False, export_apply=True,
                                  export_animations=True, export_animation_mode='ACTIONS', export_force_sampling=True,
                                  export_frame_step=2, export_skins=True, export_yup=True)
        tris = sum(len(p.vertices) - 2 for p in me.polygons)
        print("built %s: %d triangles, %d bones, %d colours, %d clips" % (self.name, tris, len(self.bones), len(self.swatches),
                                                                       len(self.actions)))


def _fcurves(act):
    # Blender 4.4+ keeps curves in layered action channelbags; older versions on the action.
    if hasattr(act, "fcurves") and len(getattr(act, "fcurves", [])):
        return list(act.fcurves)
    out = []
    for layer in getattr(act, "layers", []):
        for strip in layer.strips:
            for bag in getattr(strip, "channelbags", []):
                out += list(bag.fcurves)
    return out


# ---------- animation helpers ----------
def loop(frames, n, f):
    """Sample a looping function f(phase 0..1) -> value at n evenly spaced keys, closing the loop."""
    return [(round(i * frames / n), f(i / n)) for i in range(n + 1)]


def sinf(a):
    return math.sin(2 * math.pi * a)


def cosf(a):
    return math.cos(2 * math.pi * a)


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def quad_anims(m, legs, head="head", tail=None, body="body", stride=26, bob=0.04, swim=False, extra=None):
    """A standard animation set for four-legged creatures. legs = (front-left, front-right, back-left, back-right)."""
    fl, fr, bl, br = legs
    n = 8
    keys = lambda d: {k: v for k, v in d.items() if k}
    m.action("idle", 48, keys({
        body: loop(48, n, lambda a: (sinf(a) * 1.5, 0, 0)),
        head: loop(48, n, lambda a: (sinf(a + 0.3) * 4, sinf(a) * 10, 0)),
        tail: loop(48, n, lambda a: (0, sinf(a) * 18, 0)) if tail else None,
    }), root=loop(48, n, lambda a: (0, sinf(a) * 0.01, 0)))

    def gait(name, frames, amp, b):
        m.action(name, frames, keys({
            fl: loop(frames, n, lambda a: (-sinf(a) * amp, 0, 0)),
            br: loop(frames, n, lambda a: (-sinf(a) * amp, 0, 0)),
            fr: loop(frames, n, lambda a: (sinf(a) * amp, 0, 0)),
            bl: loop(frames, n, lambda a: (sinf(a) * amp, 0, 0)),
            head: loop(frames, n, lambda a: (sinf(a * 2) * 4, 0, 0)),
            tail: loop(frames, n, lambda a: (sinf(a * 2) * 8, sinf(a) * 14, 0)) if tail else None,
            body: loop(frames, n, lambda a: (0, 0, sinf(a) * 3)),
        }), root=loop(frames, n, lambda a: (0, abs(sinf(a)) * b, 0)))

    gait("walk", 18, stride, bob)
    gait("run", 12, stride * 1.5, bob * 1.6)
    m.action("jump", 12, keys({fl: [(0, (-40, 0, 0)), (12, (-40, 0, 0))], fr: [(0, (-40, 0, 0)), (12, (-40, 0, 0))],
                               bl: [(0, (35, 0, 0)), (12, (35, 0, 0))], br: [(0, (35, 0, 0)), (12, (35, 0, 0))],
                               head: [(0, (-12, 0, 0)), (12, (-12, 0, 0))]}))
    m.action("fall", 12, keys({fl: [(0, (-15, 0, 0)), (12, (-15, 0, 0))], fr: [(0, (-15, 0, 0)), (12, (-15, 0, 0))],
                               bl: [(0, (15, 0, 0)), (12, (15, 0, 0))], br: [(0, (15, 0, 0)), (12, (15, 0, 0))],
                               head: [(0, (8, 0, 0)), (12, (8, 0, 0))]}))
    m.action("attack", 12, keys({  # a forward butt / bite
        head: [(0, (0, 0, 0)), (3, (-20, 0, 0)), (6, (25, 0, 0)), (12, (0, 0, 0))],
        body: [(0, (0, 0, 0)), (3, (-6, 0, 0)), (6, (6, 0, 0)), (12, (0, 0, 0))],
        fl: [(0, (0, 0, 0)), (6, (-25, 0, 0)), (12, (0, 0, 0))], fr: [(0, (0, 0, 0)), (6, (-25, 0, 0)), (12, (0, 0, 0))],
    }), root=[(0, (0, 0, 0)), (6, (0, 0, -0.12)), (12, (0, 0, 0))])
    m.action("special", 16, keys({  # rear up and slam / breathe
        body: [(0, (0, 0, 0)), (6, (-18, 0, 0)), (10, (4, 0, 0)), (16, (0, 0, 0))],
        head: [(0, (0, 0, 0)), (6, (-15, 0, 0)), (10, (15, 0, 0)), (16, (0, 0, 0))],
        fl: [(0, (0, 0, 0)), (6, (-45, 0, 0)), (10, (-5, 0, 0)), (16, (0, 0, 0))],
        fr: [(0, (0, 0, 0)), (6, (-45, 0, 0)), (10, (-5, 0, 0)), (16, (0, 0, 0))],
    }))
    m.action("hurt", 10, keys({body: [(0, (0, 0, 0)), (3, (6, 0, 8)), (10, (0, 0, 0))],
                               head: [(0, (0, 0, 0)), (3, (-20, 0, 0)), (10, (0, 0, 0))]}))
    m.action("dodge", 10, keys({body: [(0, (0, 0, 0)), (5, (0, 0, 25)), (10, (0, 0, 0))]}))
    if swim:
        m.action("swim", 20, keys({
            fl: loop(20, n, lambda a: (-sinf(a) * 40, 0, 0)), fr: loop(20, n, lambda a: (sinf(a) * 40, 0, 0)),
            bl: loop(20, n, lambda a: (sinf(a) * 30, 0, 0)), br: loop(20, n, lambda a: (-sinf(a) * 30, 0, 0)),
            tail: loop(20, n, lambda a: (0, sinf(a) * 25, 0)) if tail else None,
        }))
    if extra:
        extra(m)


def hold(frames, pose):
    """A held pose for a whole clip: {bone: (rx, ry, rz)} -> keys."""
    return {b: [(0, v), (frames, v)] for b, v in pose.items()}


def biped_anims(m, arms, legs, head="head", body="body", stride=30, arm_swing=25, bob=0.05, extra=None):
    """A standard set for upright two-legged creatures. arms / legs = (left, right)."""
    al, ar = arms
    ll, lr = legs
    n = 8
    m.action("idle", 48, {
        body: loop(48, n, lambda a: (sinf(a) * 2, 0, 0)),
        head: loop(48, n, lambda a: (sinf(a + 0.25) * 4, sinf(a) * 8, 0)),
        al: loop(48, n, lambda a: (sinf(a) * 4, 0, -6)), ar: loop(48, n, lambda a: (-sinf(a) * 4, 0, 6)),
    }, root=loop(48, n, lambda a: (0, sinf(a * 2) * 0.012, 0)))

    def gait(name, frames, amp, b):
        m.action(name, frames, {
            ll: loop(frames, n, lambda a: (sinf(a) * amp, 0, 0)),
            lr: loop(frames, n, lambda a: (-sinf(a) * amp, 0, 0)),
            al: loop(frames, n, lambda a: (-sinf(a) * arm_swing * amp / stride, 0, -8)),
            ar: loop(frames, n, lambda a: (sinf(a) * arm_swing * amp / stride, 0, 8)),
            body: loop(frames, n, lambda a: (-4 * amp / stride, sinf(a) * 6, sinf(a) * 3)),
            head: loop(frames, n, lambda a: (sinf(a * 2) * 3, -sinf(a) * 4, 0)),
        }, root=loop(frames, n, lambda a: (0, abs(sinf(a)) * b, 0)))

    gait("walk", 20, stride, bob)
    gait("run", 14, stride * 1.5, bob * 1.6)
    m.action("jump", 12, hold(12, {ll: (35, 0, 0), lr: (-10, 0, 0), al: (-30, 0, -40), ar: (-30, 0, 40), body: (-6, 0, 0)}))
    m.action("fall", 12, hold(12, {ll: (10, 0, -6), lr: (-6, 0, 6), al: (0, 0, -60), ar: (0, 0, 60), head: (-8, 0, 0)}))
    m.action("attack", 12, {  # a right-arm swing
        ar: [(0, (0, 0, 8)), (3, (60, 0, 50)), (6, (-70, 0, 10)), (12, (0, 0, 8))],
        body: [(0, (0, 0, 0)), (3, (0, 20, 0)), (6, (-8, -25, 0)), (12, (0, 0, 0))],
        al: [(0, (0, 0, -8)), (6, (20, 0, -20)), (12, (0, 0, -8))],
    })
    m.action("special", 16, {  # both arms up, then slam down
        al: [(0, (0, 0, -8)), (6, (150, 0, -10)), (10, (-40, 0, -10)), (16, (0, 0, -8))],
        ar: [(0, (0, 0, 8)), (6, (150, 0, 10)), (10, (-40, 0, 10)), (16, (0, 0, 8))],
        body: [(0, (0, 0, 0)), (6, (10, 0, 0)), (10, (-15, 0, 0)), (16, (0, 0, 0))],
    }, root=[(0, (0, 0, 0)), (6, (0, 0.08, 0)), (10, (0, -0.06, 0)), (16, (0, 0, 0))])
    m.action("hurt", 10, {body: [(0, (0, 0, 0)), (3, (12, 0, 8)), (10, (0, 0, 0))],
                          head: [(0, (0, 0, 0)), (3, (15, 0, 0)), (10, (0, 0, 0))]})
    m.action("dodge", 10, {body: [(0, (0, 0, 0)), (5, (0, 0, 30)), (10, (0, 0, 0))]})
    if extra:
        extra(m)


def bird_anims(m, wings, legs=None, head="head", tail=None, body="body", extra=None):
    """Wings modelled spread out flat. Folded at rest, flap to jump, held spread to glide."""
    wl, wr = wings
    n = 8
    lg = legs or (None, None)
    keys = lambda d: {k: v for k, v in d.items() if k}
    fold = lambda a=0: {wl: (0, 70, -10 + a), wr: (0, -70, 10 - a)}
    m.action("idle", 48, keys({
        **{k: [(0, v), (48, v)] for k, v in fold().items()},
        body: loop(48, n, lambda a: (sinf(a) * 2, 0, 0)),
        head: loop(48, n, lambda a: (sinf(a * 2) * 6, sinf(a) * 20, 0)),
        tail: loop(48, n, lambda a: (sinf(a) * 6, 0, 0)) if tail else None,
    }))
    for name, frames, amp in (("walk", 16, 25), ("run", 10, 35)):
        m.action(name, frames, keys({
            wl: loop(frames, n, lambda a: (0, 55, -20 - abs(sinf(a)) * 15)),
            wr: loop(frames, n, lambda a: (0, -55, 20 + abs(sinf(a)) * 15)),
            lg[0]: loop(frames, n, lambda a, amp=amp: (sinf(a) * amp, 0, 0)),
            lg[1]: loop(frames, n, lambda a, amp=amp: (-sinf(a) * amp, 0, 0)),
            body: loop(frames, n, lambda a: (-8, 0, sinf(a) * 6)),
            head: loop(frames, n, lambda a: (sinf(a * 2) * 10, 0, 0)),
        }), root=loop(frames, n, lambda a: (0, abs(sinf(a)) * 0.05, 0)))
    flap = lambda frames, amp: {wl: loop(frames, n, lambda a: (0, 0, -sinf(a) * amp)),
                                wr: loop(frames, n, lambda a: (0, 0, sinf(a) * amp))}
    m.action("jump", 10, keys({**flap(10, 45), body: [(0, (10, 0, 0)), (10, (10, 0, 0))],
                               lg[0]: [(0, (-40, 0, 0)), (10, (-40, 0, 0))], lg[1]: [(0, (-40, 0, 0)), (10, (-40, 0, 0))]}))
    m.action("fall", 12, keys({**flap(12, 20), lg[0]: [(0, (-20, 0, 0)), (12, (-20, 0, 0))],
                               lg[1]: [(0, (-20, 0, 0)), (12, (-20, 0, 0))]}))
    m.action("glide", 48, keys({
        wl: loop(48, n, lambda a: (0, 0, sinf(a) * 6 - 4)), wr: loop(48, n, lambda a: (0, 0, -sinf(a) * 6 + 4)),
        body: loop(48, n, lambda a: (-6, 0, sinf(a) * 5)),
        tail: loop(48, n, lambda a: (0, sinf(a) * 8, 0)) if tail else None,
        lg[0]: [(0, (-60, 0, 0)), (48, (-60, 0, 0))], lg[1]: [(0, (-60, 0, 0)), (48, (-60, 0, 0))],
    }))
    m.action("attack", 12, keys({  # a lunging wing strike
        wl: [(0, (0, 60, -10)), (4, (0, 0, -60)), (7, (0, -20, 30)), (12, (0, 60, -10))],
        wr: [(0, (0, -60, 10)), (4, (0, 0, 60)), (7, (0, 20, -30)), (12, (0, -60, 10))],
        head: [(0, (0, 0, 0)), (4, (15, 0, 0)), (7, (-25, 0, 0)), (12, (0, 0, 0))],
        body: [(0, (0, 0, 0)), (7, (-15, 0, 0)), (12, (0, 0, 0))],
    }), root=[(0, (0, 0, 0)), (7, (0, 0, -0.15)), (12, (0, 0, 0))])
    m.action("special", 16, keys({**flap(16, 60), body: [(0, (0, 0, 0)), (8, (20, 0, 0)), (16, (0, 0, 0))]}),
             root=[(0, (0, 0, 0)), (8, (0, 0.15, 0)), (16, (0, 0, 0))])
    m.action("hurt", 10, keys({body: [(0, (0, 0, 0)), (3, (15, 0, 10)), (10, (0, 0, 0))],
                               wl: [(0, (0, 60, -10)), (3, (0, 0, -50)), (10, (0, 60, -10))],
                               wr: [(0, (0, -60, 10)), (3, (0, 0, 50)), (10, (0, -60, 10))]}))
    m.action("dodge", 10, keys({body: [(0, (0, 0, 0)), (5, (0, 0, 40)), (10, (0, 0, 0))], **flap(10, 30)}))
    if extra:
        extra(m)

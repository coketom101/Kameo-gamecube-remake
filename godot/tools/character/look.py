"""Quick clay pictures of arrays, for working on a figure."""
import bpy
import numpy as np
from mathutils import Vector


def zup(v):
    v = np.asarray(v, float)
    return np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)


def add(name, v, f, color=(0.8, 0.7, 0.62), smooth=True, colors=None, rough=0.6, sub=0):
    me = bpy.data.meshes.new(name)
    me.from_pydata(zup(v).tolist(), [], [[i for i in q if i >= 0] for q in np.asarray(f).tolist()] if not isinstance(f, list) else f)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    if colors is not None:
        a = me.color_attributes.new("c", "FLOAT_COLOR", "POINT")
        a.data.foreach_set("color", np.concatenate([colors, np.ones((len(colors), 1))], 1).ravel().astype("f4"))
        n = m.node_tree.nodes.new("ShaderNodeVertexColor")
        n.layer_name = "c"
        m.node_tree.links.new(n.outputs[0], b.inputs["Base Color"])
    me.materials.append(m)
    if sub:
        s = ob.modifiers.new("s", "SUBSURF")
        s.levels = s.render_levels = sub
    return ob


def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def shoot(path, views, size=(480, 640), samples=12):
    """views: [(target xyz, distance, yaw degrees, pitch degrees)] in our space; pictures go side by side."""
    from PIL import Image
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.samples = samples
    s.cycles.use_denoising = True
    s.cycles.max_bounces = 3
    s.render.resolution_x, s.render.resolution_y = size
    s.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w")
    s.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.42, 0.47, 0.52, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.7
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.lens = 85
    s.collection.objects.link(cam)
    s.camera = cam
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy, sun.data.angle = 2.6, 0.2
    s.collection.objects.link(sun)
    out = []
    for t, dist, yaw, pitch in views:
        y, p = np.radians(yaw), np.radians(pitch)
        d = np.array([np.sin(y) * np.cos(p), np.sin(p), np.cos(y) * np.cos(p)])
        P, T = zup([np.array(t) + d * dist])[0], zup([t])[0]
        cam.location = P
        cam.rotation_euler = (Vector(T) - Vector(P)).to_track_quat("-Z", "Y").to_euler()
        sy = y + 0.6
        L = zup([[np.sin(sy), 1.0, np.cos(sy)]])[0]
        sun.rotation_euler = (-Vector(L)).to_track_quat("-Z", "Y").to_euler()
        s.render.filepath = "/tmp/_v.png"
        bpy.ops.render.render(write_still=True)
        out.append(Image.open("/tmp/_v.png").convert("RGB"))
    im = Image.new("RGB", (size[0] * len(out), size[1]))
    for i, o in enumerate(out):
        im.paste(o, (i * size[0], 0))
    im.save(path, quality=90)

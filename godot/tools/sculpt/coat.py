"""Finishing touches for sculpted creatures: locks of fur that stand off the body, and eyelids that blink.

The locks borrow their colour from the coat they grow on (their corners all point at the texel of the root) and are lit like
the body, so they only show where they should: along the outline, and as soft layers over the back."""
import math

import bpy
import numpy as np
from mathutils import Vector

import bake
import k64blend


def _unit(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)


def flow(prims, p, n, ref, scale):
    """The way hair lies at the points p: along the nearest shapes, always towards ref."""
    ds = np.stack([np.abs(q.dist(p)) for q in prims], -1)
    w = np.exp(-(ds - ds.min(-1, keepdims=True)) / (0.012 * scale))
    d = np.zeros_like(p)
    for i, q in enumerate(prims):
        ax = q.axis()
        d += w[:, i:i + 1] * (ax if ax @ ref >= 0 else -ax)
    d = _unit(d + ref * 0.15)
    return _unit(d - n * (d * n).sum(1, keepdims=True)), ds.argmin(-1)


def tufts(m, prims, kinds, co, faces, uvs, weights, rng):
    """Adds locks of fur to m.bm. co: points of the clay mesh in game space; faces: (corners, loops)."""
    L = m.TUFT if m.TUFT is not None else 0.055 * m.SCALE
    if L <= 0 or 4 not in kinds:
        return
    tri = np.array([f[0] for f in faces if len(f[0]) == 3])
    lps = np.array([f[1] for f in faces if len(f[0]) == 3])
    a, b, c = (co[tri[:, i]] for i in range(3))
    nn = np.cross(b - a, c - a)
    area = np.linalg.norm(nn, axis=1) / 2
    want = min(int(area.sum() / (L * L * 0.17)), 3400)
    k = rng.choice(len(tri), want, p=area / area.sum())
    u, v = rng.random(want), rng.random(want)
    s = u + v > 1
    u[s], v[s] = 1 - u[s], 1 - v[s]
    p = (a[k] * (1 - u - v)[:, None] + b[k] * u[:, None] + c[k] * v[:, None]).astype(np.float32)
    uv = uvs[lps[k, 0]] * (1 - u - v)[:, None] + uvs[lps[k, 1]] * u[:, None] + uvs[lps[k, 2]] * v[:, None]
    vn = np.zeros_like(co)
    for i in range(3):
        np.add.at(vn, tri[:, i], nn)
    vn = _unit(vn)
    n = _unit(vn[tri[k, 0]] * (1 - u - v)[:, None] + vn[tri[k, 1]] * u[:, None] + vn[tri[k, 2]] * v[:, None]).astype(np.float32)
    d, own = flow(prims, p, n, np.array(m.FLOW, np.float32), m.SCALE)
    size = np.array([kinds[i] == 4 for i in own], np.float32)
    thick = np.array([min(q.scl) * (q.params[0] if q.kind == "ell" else max(q.params[0], q.params[1]) if q.kind != "box" else min(q.params)) for q in prims])
    size *= np.clip(thick[own] / (1.1 * L), 0, 1)                            # short on thin limbs
    for e in m.eyes:                                                        # and short on the face
        size *= 0.18 + 0.82 * bake.smooth(1.6, 6.0, np.linalg.norm(p - e[0], axis=1) / e[1])
    size *= bake.smooth(0.03, 0.16, p[:, 1] / m.SCALE) if m.LAND else 1
    if m.hairy is not None:
        size *= m.hairy(p)
    # the coat's own strands run on along each lock: how texture places change with places on the body
    e1, e2 = b[k] - a[k], c[k] - a[k]
    f1, f2 = uvs[lps[k, 1]] - uvs[lps[k, 0]], uvs[lps[k, 2]] - uvs[lps[k, 0]]
    lay = np.einsum("nui,nix->nux", np.stack([f1, f2], -1), np.linalg.pinv(np.stack([e1, e2], -1)))
    side = np.cross(d, n)
    bm = m.bm
    m.cur_stage = 0
    mi = m._clay_material()
    count = 0
    px = len(m.land)

    def patch(q):
        x, y = int(q[0] * px), int((1 - q[1]) * px)
        return m.land[y, x] if 0 <= x < px and 0 <= y < px else 0
    for i in np.flatnonzero(size > 0.30):
        ln = L * size[i] * rng.uniform(0.75, 1.3)
        w = ln * rng.uniform(0.11, 0.19)
        yaw = rng.normal(0, 0.22)
        dd = d[i] * math.cos(yaw) + side[i] * math.sin(yaw)
        ss = side[i] * math.cos(yaw) - d[i] * math.sin(yaw)
        lift = rng.uniform(0.16, 0.36)
        q0 = p[i] - n[i] * ln * 0.07
        q1 = p[i] + dd * ln * 0.50 + n[i] * ln * lift * 0.62
        q2 = p[i] + dd * ln + n[i] * ln * lift * 0.70 + ss * ln * rng.normal(0, 0.10)
        pts = (q0 - ss * w * 0.7, q0 + ss * w * 0.7, q1 + ss * w, q1 - ss * w, q2)
        vs = [bm.verts.new(k64blend.G(x)) for x in pts]
        wt = weights[tri[k[i], int(np.argmax([1 - u[i] - v[i], u[i], v[i]]))]]
        for q in vs:
            for j, x in wt:
                q[m.deform][j] = x
            m.normals[q] = k64blend.G(n[i] + d[i] * 0.25).normalized()
        run = next((r for r in (0.7, 0.35, 0.15) if patch(uv[i]) and patch(uv[i] + lay[i] @ ((q2 - p[i]) * r)) == patch(uv[i])), 0)
        tone = (0.74, 0.74, 0.96, 0.96, 1.0)
        for f in ((0, 1, 2, 3), (3, 2, 4)):
            fc = bm.faces.new([vs[j] for j in f])
            fc.smooth = True
            fc.material_index = mi
            for lp, j in zip(fc.loops, f):
                lp[m.uv].uv = uv[i] + lay[i] @ ((pts[j] - p[i]) * run)
                lp[m.col] = (tone[j],) * 3 + (1,)
        count += 1
    print("  %d locks of fur" % count)


def lids(m, rig, obj):
    """A mesh of its own with upper and lower lids; its one blend shape closes them."""
    if not m.eyes:
        return
    verts, shut, faces, cols, bones = [], [], [], [], []
    A, E = 13, 5
    for (at, _, inv, r, bone, color) in m.eyes:
        out = np.linalg.inv(inv)
        wide = max(r[0], r[1])
        for up in (1, -1):
            base = len(verts)
            open_, close_ = ((m.LID, -14) if up > 0 else (-(m.LID + 8), -16))
            for ia in range(A):
                az = math.radians(-96 + 192 * ia / (A - 1))
                arch = max(math.cos(az), 0.0) ** 0.55
                for ie in range(E + 1):
                    t = 0 if ie == 0 else (ie - 1) / (E - 1)
                    for store, edge in ((verts, open_), (shut, close_)):
                        lo = edge * arch
                        el = math.radians(lo + (88 * up - lo) * t)
                        grow = (1.055 if up > 0 else 1.045) + 0.05 * (0 < t < 0.6) - (0.09 if ie == 0 else 0)  # the first row folds in
                        q = np.array([math.sin(az) * math.cos(el) * r[0] * grow, math.sin(el) * r[1] * grow, -math.cos(az) * math.cos(el) * r[2] * grow, 1.0])
                        store.append((out @ q)[:3])
                    k = 0.16 if ie == 0 else (0.30 if ie == 1 and up > 0 else 0.62 if ie == 1 else 0.92 if t < 0.5 else 0.80)
                    cols.append(tuple(k64blend_srgb(min(c * k, 1.0)) for c in color) + (1.0,))
                    bones.append(bone)
            for ia in range(A - 1):
                for ie in range(E):
                    i, j = base + ia * (E + 1) + ie, base + (ia + 1) * (E + 1) + ie
                    faces.append((i, i + 1, j + 1, j) if up > 0 else (i, j, j + 1, i + 1))
    me = bpy.data.meshes.new("lids")
    me.from_pydata([k64blend.G(v) for v in verts], [], faces)
    ob = bpy.data.objects.new("lids", me)
    bpy.context.scene.collection.objects.link(ob)
    layer = me.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
    for lp in me.loops:
        layer.data[lp.index].color = cols[lp.vertex_index]
    me.color_attributes.active_color_index = 0
    me.color_attributes.render_color_index = 0
    for f in me.polygons:
        f.use_smooth = True
    mat = bpy.data.materials.new("lid")
    mat.use_nodes = True
    vc = mat.node_tree.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "Color"
    mat.node_tree.links.new(vc.outputs["Color"], mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    mat.use_backface_culling = False
    me.materials.append(mat)
    for name, _, _ in m.bones:
        ob.vertex_groups.new(name=name)
    for i, b in enumerate(bones):
        ob.vertex_groups[b].add([i], 1.0, "REPLACE")
    me.uv_layers.new(name="UVMap")
    ob.shape_key_add(name="Basis")
    key = ob.shape_key_add(name="blink")
    key.value = 0
    for i, v in enumerate(shut):
        key.data[i].co = k64blend.G(v)
    ob.parent = rig
    ob.modifiers.new("Armature", "ARMATURE").object = rig


def k64blend_srgb(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def vane(m, col, tip, pts, w, normal, notch=True, veins=False, n=6):
    """One crisp feather (or, with veins, a leaf) along pts: a light shaft, darker edges, the tip in its own colour.
    normal(t) is the way its upper side looks."""
    bm = m.bm
    name = "vane" + ("" if m.cur_stage == 0 else "_stage%d" % m.cur_stage)
    if name not in m.mat_index:
        m.mat_index[name] = len(m.materials)
        m.materials.append(name)
    mi, bone = m.mat_index[name], m.bone_index[m.cur_bone]
    off = np.array(m.offset)
    P = np.array(pts, float) + off
    ln = np.linalg.norm(np.diff(P, axis=0), axis=1).sum()
    rows = []
    for k in range(n + 1):
        t = k / n
        x = t * (len(P) - 1)
        i = min(int(x), len(P) - 2)
        p = P[i] + (P[i + 1] - P[i]) * (x - i)
        d = _unit((P[min(i + 2, len(P) - 1)] - P[i])[None])[0]
        up = np.array(normal(t), float)
        up = _unit((up - d * (up @ d))[None])[0]
        side = np.cross(d, up)
        half = w * (math.sin(math.pi * min(0.97, 0.16 + 0.80 * t)) ** 0.7 if not veins else math.sin(math.pi * min(0.985, 0.10 + 0.88 * t ** 0.85)) ** 0.9)
        rag = (0.10 if notch and k % 2 and 0 < k < n else 0.0)
        back = d * ln * (0.05 if not veins else 0.02) * (k > 0)
        rows.append((p - side * half * (1 - rag) - up * half * 0.22 - back, p + up * 0.002, p + side * half * (1 - rag) - up * half * 0.22 - back, t, up))
    for face in (1, -1):
        grid = []
        for a, b, c, t, up in rows:
            u = min(max((t - 0.62) / 0.2, 0), 1)
            base = np.array(col) * (1 - u) + np.array(tip) * u
            vs = [bm.verts.new(k64blend.G(q + up * 0.0015 * face)) for q in (a, b, c)]
            for q in vs:
                q[m.deform][bone] = 1.0
            shade = (0.62 + 0.38 * t) * (1.0 if face > 0 else 0.66)
            grid.append([(q, base * shade * e + g) for q, e, g in zip(vs, (0.86, 1.12, 0.80), (0, 0.05, 0))])
        for r0, r1 in zip(grid, grid[1:]):
            for j in (0, 1):
                quad = [r0[j], r0[j + 1], r1[j + 1], r1[j]]
                if face < 0:
                    quad.reverse()
                f = bm.faces.new([q for q, _ in quad])
                f.smooth = True
                f.material_index = mi
                dark = 0.88 if veins and n > 2 and r0 is grid[1] else 1.0
                for lp, (_, c) in zip(f.loops, quad):
                    lp[m.col] = tuple(k64blend_srgb(min(max(x * dark, 0), 1)) for x in c) + (1.0,)


def web(m, dark, light, ribs, dip=0.16, billow=0.05, nu=4, nv=6):
    """Wing skin stretched between ribs (lists of points of equal length): hollow along the free edge, full of wind, darker
    by the bones and veined with light."""
    bm = m.bm
    name = "vane" + ("" if m.cur_stage == 0 else "_stage%d" % m.cur_stage)
    if name not in m.mat_index:
        m.mat_index[name] = len(m.materials)
        m.materials.append(name)
    mi, bone = m.mat_index[name], m.bone_index[m.cur_bone]
    R = np.array(ribs, float) + np.array(m.offset)

    def at(rib, v):
        x = v * (len(rib) - 1)
        i = min(int(x), len(rib) - 2)
        return rib[i] + (rib[i + 1] - rib[i]) * (x - i)
    for a, b in zip(R, R[1:]):
        nrm = _unit(np.cross(a[-1] - a[0], b[-1] - b[0])[None])[0]
        wide = np.linalg.norm(a[-1] - b[-1])
        for face in (1, -1):
            grid = []
            for i in range(nu + 1):
                u = i / nu
                col = []
                for k in range(nv + 1):
                    v = k / nv * (1 - dip * math.sin(math.pi * u))
                    p = at(a, v) * (1 - u) + at(b, v) * u + nrm * (billow * wide * math.sin(math.pi * u) * math.sin(math.pi * min(v * 0.8 + 0.1, 1)) + 0.0015 * face)
                    q = bm.verts.new(k64blend.G(p))
                    q[m.deform][bone] = 1.0
                    glow = math.sin(math.pi * u) ** 0.8 * (0.25 + 0.75 * v) * (1.0 if (k + i) % 2 else 0.72)
                    c = (np.array(dark) * (1 - glow) + np.array(light) * glow) * (0.72 if k == nv else 1.0) * (1 if face > 0 else 0.88)
                    col.append((q, tuple(k64blend_srgb(min(max(x, 0), 1)) for x in c) + (1.0,)))
                grid.append(col)
            for i in range(nu):
                for k in range(nv):
                    quad = [grid[i][k], grid[i][k + 1], grid[i + 1][k + 1], grid[i + 1][k]]
                    if face < 0:
                        quad.reverse()
                    try:
                        f = bm.faces.new([q for q, _ in quad])
                    except ValueError:
                        continue
                    f.smooth = True
                    f.material_index = mi
                    for lp, (_, c) in zip(f.loops, quad):
                        lp[m.col] = c

#!/usr/bin/env python3
"""Writes assets/models/samples/sprout_sample.gltf: a tiny skinned, textured,
animated glTF used by the tests and as a reference for the import pipeline.

The design (a "lantern sprout": a leafy stalk with a glowing bulb) is original
placeholder art. Standard library only, so it runs anywhere.

Usage: python3 tools/make_sample_gltf.py [output.gltf]
"""
import base64, json, math, struct, sys, zlib


def png_rgba(w, h, pixel):
    raw = b"".join(b"\x00" + b"".join(bytes(pixel(x, y)) for x in range(w)) for y in range(h))
    def chunk(t, d):
        c = t + d
        return struct.pack(">I", len(d)) + c + struct.pack(">I", zlib.crc32(c) & 0xFFFFFFFF)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def texture(x, y):
    # top half: leaf green stripes; bottom half: warm bulb glow
    if y < 32:
        g = 150 + 60 * ((x // 4 + y // 8) % 2)
        return (60, g, 70, 255)
    r = 255 - abs(x - 32) * 3
    return (r, 200, 90, 255)


def build():
    # A hexagonal prism stalk in 3 rings (y = 0, 0.6, 1.2) skinned to 2 joints,
    # plus a bulb (octahedron) on top bound fully to joint 1.
    sides = 6
    pos, nor, uv, joints, weights, idx = [], [], [], [], [], []
    rings = [(0.0, 0.18, 0.0), (0.6, 0.14, 0.5), (1.2, 0.10, 1.0)]  # y, radius, weight of joint 1
    for ri, (y, r, w1) in enumerate(rings):
        for s in range(sides + 1):
            a = 2 * math.pi * s / sides
            pos.append((math.cos(a) * r, y, math.sin(a) * r))
            nor.append((math.cos(a), 0.0, math.sin(a)))
            uv.append((s / sides, 0.45 - 0.4 * y / 1.2))
            joints.append((0, 1, 0, 0))
            weights.append((1 - w1, w1, 0, 0))
    for ri in range(len(rings) - 1):
        for s in range(sides):
            a = ri * (sides + 1) + s
            b = a + sides + 1
            idx += [a, b, a + 1, a + 1, b, b + 1]
    # bulb
    top = 1.2
    base = len(pos)
    bulb = [(0, top + 0.55, 0), (0, top + 0.05, 0), (0.25, top + 0.3, 0), (-0.25, top + 0.3, 0), (0, top + 0.3, 0.25), (0, top + 0.3, -0.25)]
    for p in bulb:
        pos.append(p)
        n = (p[0], p[1] - top - 0.3, p[2])
        l = math.sqrt(sum(c * c for c in n)) or 1
        nor.append(tuple(c / l for c in n))
        uv.append((0.5, 0.75))
        joints.append((1, 0, 0, 0))
        weights.append((1, 0, 0, 0))
    for (a, b, c) in [(0, 2, 4), (0, 4, 3), (0, 3, 5), (0, 5, 2), (1, 4, 2), (1, 3, 4), (1, 5, 3), (1, 2, 5)]:
        idx += [base + a, base + b, base + c]

    # animation keys: joint 1 sways around Z ("idle") and nods around X ("run")
    times = [0.0, 0.5, 1.0, 1.5, 2.0]
    def qz(a):
        return (0.0, 0.0, math.sin(a / 2), math.cos(a / 2))
    def qx(a):
        return (math.sin(a / 2), 0.0, 0.0, math.cos(a / 2))
    idle = [qz(0), qz(0.35), qz(0), qz(-0.35), qz(0)]
    run = [qx(0), qx(0.5), qx(0), qx(-0.5), qx(0)]
    ibm = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1,   # joint 0 at origin
           1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, -0.6, 0, 1]  # joint 1 at y = 0.6

    blobs, views, accessors = [], [], []
    def add(data, fmt, count, comp, typ, target=None, minmax=None):
        off = sum(len(b) for b in blobs)
        pad = (-off) % 4
        if pad:
            blobs.append(b"\x00" * pad)
            off += pad
        raw = b"".join(struct.pack("<" + fmt, *(v if isinstance(v, tuple) else (v,))) for v in data)
        blobs.append(raw)
        view = {"buffer": 0, "byteOffset": off, "byteLength": len(raw)}
        if target:
            view["target"] = target
        views.append(view)
        acc = {"bufferView": len(views) - 1, "componentType": comp, "count": count, "type": typ}
        if minmax:
            acc["min"], acc["max"] = minmax
        accessors.append(acc)
        return len(accessors) - 1

    mn = [min(p[i] for p in pos) for i in range(3)]
    mx = [max(p[i] for p in pos) for i in range(3)]
    a_pos = add(pos, "3f", len(pos), 5126, "VEC3", 34962, (mn, mx))
    a_nor = add(nor, "3f", len(nor), 5126, "VEC3", 34962)
    a_uv = add(uv, "2f", len(uv), 5126, "VEC2", 34962)
    a_j = add(joints, "4H", len(joints), 5123, "VEC4", 34962)
    a_w = add(weights, "4f", len(weights), 5126, "VEC4", 34962)
    a_idx = add(idx, "H", len(idx), 5123, "SCALAR", 34963)
    a_ibm = add([tuple(ibm[0:16]), tuple(ibm[16:32])], "16f", 2, 5126, "MAT4")
    a_t = add(times, "f", len(times), 5126, "SCALAR", None, ([0.0], [2.0]))
    a_idle = add(idle, "4f", len(idle), 5126, "VEC4")
    a_run = add(run, "4f", len(run), 5126, "VEC4")
    buf = b"".join(blobs)

    png = png_rgba(64, 64, texture)
    return {
        "asset": {"version": "2.0", "generator": "kameo-reconstruction make_sample_gltf.py"},
        "scene": 0,
        "scenes": [{"nodes": [0, 1]}],
        "nodes": [
            {"name": "sprout_mesh", "mesh": 0, "skin": 0},
            {"name": "root_joint", "children": [2]},
            {"name": "top_joint", "translation": [0, 0.6, 0]},
        ],
        "meshes": [{"name": "sprout", "primitives": [{"attributes": {"POSITION": a_pos, "NORMAL": a_nor, "TEXCOORD_0": a_uv, "JOINTS_0": a_j, "WEIGHTS_0": a_w}, "indices": a_idx, "material": 0}]}],
        "materials": [{"name": "sprout_mat", "pbrMetallicRoughness": {"baseColorTexture": {"index": 0}, "metallicFactor": 0}}],
        "textures": [{"source": 0}],
        "images": [{"uri": "data:image/png;base64," + base64.b64encode(png).decode()}],
        "skins": [{"joints": [1, 2], "inverseBindMatrices": a_ibm}],
        "animations": [
            {"name": "idle", "channels": [{"sampler": 0, "target": {"node": 2, "path": "rotation"}}], "samplers": [{"input": a_t, "output": a_idle}]},
            {"name": "run", "channels": [{"sampler": 0, "target": {"node": 2, "path": "rotation"}}], "samplers": [{"input": a_t, "output": a_run}]},
        ],
        "buffers": [{"byteLength": len(buf), "uri": "data:application/octet-stream;base64," + base64.b64encode(buf).decode()}],
        "bufferViews": views,
        "accessors": accessors,
    }


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "assets/models/samples/sprout_sample.gltf"
    with open(out, "w") as f:
        json.dump(build(), f, indent=1)
    print("wrote", out)

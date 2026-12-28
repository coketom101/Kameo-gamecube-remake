"""Writes a skinned, textured figure as GLB: bones without rest turns, blend shapes, vertex colours."""
import json
import struct

import numpy as np


def save(path, bones, parent, joints, meshes, shape_names=()):
    """joints: {bone: place}. meshes: [(material, dict(v, n, uv, c (rgba), W, f, shapes {name: moved}))]"""
    out, views, acc = bytearray(), [], []

    def put(x, kind, target=34962, mm=False):
        while len(out) % 4:
            out.append(0)
        b = x.tobytes()
        views.append({"buffer": 0, "byteOffset": len(out), "byteLength": len(b), "target": target} if target else {"buffer": 0, "byteOffset": len(out), "byteLength": len(b)})
        out.extend(b)
        a = {"bufferView": len(views) - 1, "componentType": {"f": 5126, "u": {1: 5121, 2: 5123, 4: 5125}[x.itemsize]}[x.dtype.kind], "count": x.size if kind == "SCALAR" else len(x), "type": kind}
        if x.dtype == np.uint8 and kind == "VEC4" and target == 34962 and mm == "norm":
            a["normalized"] = True
        if mm is True:
            a["min"], a["max"] = [float(y) for y in x.min(0)], [float(y) for y in x.max(0)]
        acc.append(a)
        return len(acc) - 1
    nodes = [{"name": b, "translation": [float(x) for x in joints[b] - (joints[parent[b]] if parent[b] else 0)]} for b in bones]
    for i, b in enumerate(bones):
        if parent[b]:
            nodes[bones.index(parent[b])].setdefault("children", []).append(i)
    prims, mats = [], []
    for mat, m in meshes:
        o = np.argsort(-m["W"], 1)[:, :4]
        w = np.take_along_axis(m["W"], o, 1)
        w = w / np.maximum(w.sum(1, keepdims=True), 1e-9)
        o = np.where(w > 0, o, 0)
        at = {"POSITION": put(m["v"].astype("<f4"), "VEC3", mm=True), "NORMAL": put(m["n"].astype("<f4"), "VEC3"), "TEXCOORD_0": put(m["uv"].astype("<f4"), "VEC2"),
              "COLOR_0": put(np.round(np.clip(m["c"], 0, 1) * 255).astype(np.uint8), "VEC4", mm="norm"), "JOINTS_0": put(o.astype(np.uint8), "VEC4"), "WEIGHTS_0": put(w.astype("<f4"), "VEC4")}
        p = {"attributes": at, "indices": put(m["f"].astype("<u4").ravel(), "SCALAR", 34963), "material": len(mats)}
        if shape_names:
            p["targets"] = []
            for s in shape_names:
                d = (m["shapes"][s] - m["v"]) if s in m["shapes"] else np.zeros_like(m["v"])
                p["targets"].append({"POSITION": put(d.astype("<f4"), "VEC3", mm=True)})
        mats.append({"name": mat, "pbrMetallicRoughness": {"metallicFactor": 0.0, "roughnessFactor": 0.7}, "doubleSided": True})
        prims.append(p)
    ib = np.tile(np.eye(4, dtype="<f4"), (len(bones), 1, 1))
    for i, b in enumerate(bones):
        ib[i, 3, :3] = -joints[b]
    skin = {"joints": list(range(len(bones))), "inverseBindMatrices": put(ib.reshape(len(bones), 16), "MAT4", None), "skeleton": 0}
    mesh = {"primitives": prims}
    if shape_names:
        mesh["extras"] = {"targetNames": list(shape_names)}
        mesh["weights"] = [0.0] * len(shape_names)
    nodes += [{"name": "body", "mesh": 0, "skin": 0}, {"name": "figure", "children": [0, len(bones)]}]
    while len(out) % 4:
        out.append(0)
    j = {"asset": {"version": "2.0", "generator": "godot/tools/character"}, "scene": 0, "scenes": [{"nodes": [len(nodes) - 1]}], "nodes": nodes, "meshes": [mesh], "skins": [skin], "materials": mats, "accessors": acc, "bufferViews": views, "buffers": [{"byteLength": len(out)}]}
    s = json.dumps(j, separators=(",", ":")).encode()
    s += b" " * (-len(s) % 4)
    with open(path, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(s) + len(out)) + struct.pack("<I4s", len(s), b"JSON") + s + struct.pack("<I4s", len(out), b"BIN\0") + bytes(out))

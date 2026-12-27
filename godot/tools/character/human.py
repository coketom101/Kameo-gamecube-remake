"""The free MakeHuman body (CC0) as arrays: shape it with its targets, read its joints and skin weights.
Space: metres, +Y up, the face towards +Z, the left hand at +X. That is the space of our GLB files."""
import gzip
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.environ.get("MPFB", "/tmp/dl/anny/anny/data/mpfb2")
PACK = os.path.join(HERE, "src", "human.npz")


def _obj(path):
    v, uv, faces, groups, g = [], [], [], [], ""
    for line in open(path):
        q = line.split()
        if not q:
            continue
        if q[0] == "v":
            v.append([float(x) for x in q[1:4]])
        elif q[0] == "vt":
            uv.append([float(x) for x in q[1:3]])
        elif q[0] == "g":
            g = q[1] if len(q) > 1 else ""
        elif q[0] == "f":
            t = [[int(y) - 1 for y in x.split("/")[:2]] for x in q[1:]]
            faces.append([a[0] for a in t] + [-1] * (4 - len(t)))
            groups.append((g, [a[1] for a in t] + [-1] * (4 - len(t))))
    return np.array(v), np.array(uv), np.array(faces), [x[0] for x in groups], np.array([x[1] for x in groups])


def pack(targets):
    """Keeps only what we use, so that the repository stays small."""
    v, uv, f, g, fuv = _obj(os.path.join(RAW, "3dobjs", "base.obj"))
    names = sorted(set(g))
    d = {"v": v.astype("f4"), "uv": uv.astype("f4"), "f": f.astype("i4"), "fuv": fuv.astype("i4"), "g": np.array([names.index(x) for x in g], "u1"), "gn": np.array(names)}
    vg = json.load(open(os.path.join(RAW, "mesh_metadata", "basemesh_vertex_groups.json")))
    for k, spans in vg.items():
        if k.startswith(("joint-", "helper-")) or k == "body":
            d["V:" + k] = np.array(spans, "i4")
    w = json.load(open(os.path.join(RAW, "rigs", "standard", "weights.game_engine.json")))["weights"]
    bones = sorted(w)
    W = np.zeros((len(v), len(bones)), "f4")
    for i, b in enumerate(bones):
        for q in w[b]:
            W[q[0], i] = q[1]
    order = np.argsort(-W, 1)[:, :6]
    d["bones"], d["wi"], d["ww"] = np.array(bones), order.astype("u1"), np.take_along_axis(W, order, 1)
    for t in targets:
        rows = [x.split() for x in gzip.open(os.path.join(RAW, "targets", t + ".target.gz"), "rt") if x.strip() and x[0] != "#"]
        d["Ti:" + t], d["Td:" + t] = np.array([int(r[0]) for r in rows], "i4"), np.array([[float(x) for x in r[1:4]] for r in rows], "f4").reshape(-1, 3)
    np.savez_compressed(PACK, **d)


class Human:
    def __init__(self, shape):
        """shape: {target: amount}"""
        d = self.d = np.load(PACK)
        self.v = d["v"].astype(float)
        for t, k in shape.items():
            self.v[d["Ti:" + t]] += d["Td:" + t] * k
        self.v *= 0.1
        self.f, self.uv, self.fuv = d["f"], d["uv"], d["fuv"]
        self.gn = [str(x) for x in d["gn"]]
        self.g = np.array(self.gn)[d["g"]]
        self.bones = [str(x) for x in d["bones"]]
        self.W = np.zeros((len(self.v), len(self.bones)))
        np.put_along_axis(self.W, d["wi"].astype(int), d["ww"].astype(float), 1)

    def span(self, name):
        return np.concatenate([np.arange(a, b + 1) for a, b in self.d["V:" + name]])

    def joint(self, name):
        return self.v[self.span("joint-" + name)].mean(0)

    def faces(self, *groups):
        return self.f[np.isin(self.g, groups)]

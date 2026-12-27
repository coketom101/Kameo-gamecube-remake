"""Packs decoded free animation files (see src/README.md) into src/<name>.npz: joint names, parents, rest pose and every clip
sampled 30 times a second as local rotations and moves.  python3 pack.py folder-with-json"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30


def slerp_track(t, v, at):
    v = np.asarray(v, float).reshape(len(t), -1)
    if len(t) == 1:
        return np.repeat(v, len(at), 0)
    i = np.clip(np.searchsorted(t, at, "right") - 1, 0, len(t) - 2)
    k = np.clip((at - t[i]) / np.maximum(t[i + 1] - t[i], 1e-9), 0, 1)[:, None]
    a, b = v[i], v[i + 1].copy()
    if v.shape[1] == 4:
        b *= np.where((a * b).sum(1) < 0, -1, 1)[:, None]
    o = a + (b - a) * k
    return o / np.linalg.norm(o, axis=1, keepdims=True) if v.shape[1] == 4 else o


def pack(files, out, drop=("IK", "Pole", "FF")):
    d, names = {}, None
    for f in files:
        j = json.load(open(f))
        n = j["nodes"]
        if names is None:
            par = [-1] * len(n)
            for i, x in enumerate(n):
                for c in x["children"]:
                    par[c] = i
            order = []

            def walk(i):
                order.append(i)
                for c in n[i]["children"]:
                    walk(c)
            for i in range(len(n)):
                if par[i] < 0:
                    walk(i)
            names = [n[i]["name"] for i in order]
            d["names"], d["parents"] = np.array(names), np.array([order.index(par[i]) if par[i] >= 0 else -1 for i in order], np.int16)
            d["t"], d["r"], d["s"] = (np.array([n[i][k] for i in order], np.float32) for k in "trs")
        here = {x["name"]: x for x in n}
        idx = {i: names.index(x["name"]) for i, x in enumerate(n) if x["name"] in names}
        for c, ch in j["clips"].items():
            end = max(q["t"][-1] for q in ch)
            at = np.arange(max(1, round(end * FPS)) + 1) / FPS
            R, P = np.repeat(d["r"][None], len(at), 0), np.repeat(d["t"][None], len(at), 0)
            for q in ch:
                if q["node"] in idx:
                    (R if q["path"] == "rotation" else P)[:, idx[q["node"]]] = slerp_track(np.array(q["t"]), q["v"], at)
            d["R:" + c], d["P:" + c] = R.astype(np.float16), P.astype(np.float16)
    np.savez_compressed(os.path.join(HERE, "src", out + ".npz"), **d)
    print(out, len(names), "joints", len([k for k in d if k[0:2] == "R:"]), "clips")


if __name__ == "__main__":
    s = sys.argv[1]
    for size in ("medium", "large"):
        pack(sorted(os.path.join(s, f) for f in os.listdir(s) if f.startswith("rig-" + size) and f.endswith(".json")), "kaykit_" + size)
    for f in ("wolf", "fox", "stag", "triceratops", "trex", "raptor", "wyvern", "dragon", "bat", "frog", "yeti", "adventurer"):
        pack([os.path.join(s, f + ".json")], f)

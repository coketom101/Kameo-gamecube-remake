"""Shared pieces for four-legged sculpts: jointed legs, tapered spines and a full clip set."""
import math

import moves

from k64blend import T, S, RX, RY, RZ, loop, sinf, cosf


def bez(a, b, c, n):
    return [tuple((1 - t) ** 2 * a[k] + 2 * t * (1 - t) * b[k] + t * t * c[k] for k in range(3)) for t in [i / n for i in range(n + 1)]]


def tube(m, col, pts, radii):
    for i in range(len(pts) - 1):
        m.limb(col, pts[i], pts[i + 1], max(radii[i], 0.004), max(radii[i + 1], 0.004))


def spike(m, col, base, tip, r, n=6, bend=(0, 0, 0)):
    mid = tuple((base[k] + tip[k]) / 2 + bend[k] for k in range(3))
    p = bez(base, mid, tip, n)
    tube(m, col, p, [r * (1 - i / n) ** 0.8 + 0.004 for i in range(n + 1)])


def absolute(m, bone, stage=0):
    m.part(bone, stage=stage)
    m.offset = m.offset * 0


LEGS = ("fl", "fr", "bl", "br")


def leg_bones(m, front, back, body_f="chest", body_b="hips"):
    """front / back = (hip, knee, ankle) points for the right side (+X)."""
    for n in LEGS:
        sx = -1 if n[1] == "l" else 1
        a, b, c = front if n[0] == "f" else back
        m.bone("leg_" + n, (sx * a[0], a[1], a[2]), body_f if n[0] == "f" else body_b)
        m.bone("shin_" + n, (sx * b[0], b[1], b[2]), "leg_" + n)
        m.bone("foot_" + n, (sx * c[0], c[1], c[2]), "shin_" + n)


def clips(m, tail=(), stride=26, run_stride=42, bob=0.03, run_bob=0.08, heavy=False, jaw=None, extra=None):
    n = 12
    tl = {t: loop(60, n, lambda a, i=i: (sinf(a - i * 0.12) * 3, sinf(a * 2 - i * 0.15) * 12, 0)) for i, t in enumerate(tail)}
    m.action("idle", 60, {
        "hips": loop(60, n, lambda a: (0, 0, sinf(a) * 1.2)), "chest": loop(60, n, lambda a: (sinf(a * 2) * 1.5, 0, 0)),
        "neck": loop(60, n, lambda a: (sinf(a * 2 + .1) * 3, sinf(a) * 7, 0)), "head": loop(60, n, lambda a: (sinf(a * 2 + .2) * 3, sinf(a) * 9, sinf(a) * 3)),
        **{"leg_" + l: loop(60, n, lambda a: (0, 0, 0)) for l in LEGS}, **tl}, root=loop(60, n, lambda a: (0, sinf(a * 2) * 0.008, 0)))

    def gait(name, f, amp, knee, b, ph, sway):
        d = {}
        for l in LEGS:
            p, fwd = ph[l], l[0] == "f"
            d["leg_" + l] = loop(f, n, lambda a, p=p: (-cosf(a + p) * amp, 0, 0))
            k = knee if fwd else -knee  # front knees fold back, hocks fold the other way
            d["shin_" + l] = loop(f, n, lambda a, p=p, k=k: (k * max(0, -sinf(a + p)), 0, 0))
            d["foot_" + l] = loop(f, n, lambda a, p=p, k=k: (k * 0.5 * max(0, -sinf(a + p)) + cosf(a + p) * amp * 0.4, 0, 0))
        d["hips"] = loop(f, n, lambda a: (sinf(a) * sway, 0, sinf(a) * 2.5))
        d["chest"] = loop(f, n, lambda a: (-sinf(a + .1) * sway, 0, -sinf(a) * 2.5))
        d["neck"] = loop(f, n, lambda a: (sinf(a * 2) * 4, 0, 0))
        d["head"] = loop(f, n, lambda a: (-sinf(a * 2 + .1) * 4, 0, 0))
        for i, t in enumerate(tail):
            d[t] = loop(f, n, lambda a, i=i: (sinf(a * 2 - i * .1) * 6 + (8 if i == 0 else 0), sinf(a - i * .12) * 12, 0))
        m.action(name, f, d, root=loop(f, n, lambda a: (0, abs(sinf(a)) * b - b * .4, 0)))

    gait("walk", 28 if heavy else 22, stride, 40, bob, {"fl": 0, "br": 0.05, "fr": 0.5, "bl": 0.55}, 1)
    gait("run", 18 if heavy else 13, run_stride, 70, run_bob, {"fl": 0, "fr": 0.12, "bl": 0.5, "br": 0.62}, 7 if not heavy else 4)
    gait("charge", 11, run_stride * 1.1, 80, run_bob, {"fl": 0, "fr": 0.12, "bl": 0.5, "br": 0.62}, 5)
    f, keys, root = m.actions["charge"]
    keys["neck"] = loop(f, n, lambda a: (-24 + sinf(a) * 3, 0, 0))
    keys["head"] = loop(f, n, lambda a: (-16, 0, 0))

    def pose(name, d, f=12):
        m.action(name, f, {b: [(0, v), (f, v)] for b, v in d.items()})
    up = {"leg_fl": (-48, 0, 0), "leg_fr": (-38, 0, 0), "shin_fl": (55, 0, 0), "shin_fr": (45, 0, 0), "leg_bl": (38, 0, 0), "leg_br": (46, 0, 0), "shin_bl": (-10, 0, 0), "shin_br": (-10, 0, 0), "hips": (8, 0, 0), "neck": (8, 0, 0)}
    pose("jump", up)
    pose("fall", {"leg_fl": (-28, 0, 0), "leg_fr": (-20, 0, 0), "leg_bl": (12, 0, 0), "leg_br": (18, 0, 0), "shin_bl": (-22, 0, 0), "shin_br": (-22, 0, 0), "hips": (-7, 0, 0), "neck": (6, 0, 0)})
    j = {jaw: [(0, (0, 0, 0)), (4, (-26, 0, 0)), (7, (0, 0, 0)), (12, (0, 0, 0))]} if jaw else {}
    m.action("attack", 12, {
        "chest": [(0, (0, 0, 0)), (3, (10, 12, 0)), (6, (-14, -12, 0)), (12, (0, 0, 0))], "neck": [(0, (0, 0, 0)), (3, (-22, 14, 0)), (6, (20, -16, 0)), (12, (0, 0, 0))],
        "head": [(0, (0, 0, 0)), (3, (-18, 0, 0)), (6, (24, 0, -14)), (12, (0, 0, 0))],
        "leg_fr": [(0, (0, 0, 0)), (3, (-58, 0, 0)), (6, (-12, 0, 0)), (12, (0, 0, 0))], "shin_fr": [(0, (0, 0, 0)), (3, (52, 0, 0)), (6, (0, 0, 0)), (12, (0, 0, 0))],
        "leg_bl": [(0, (0, 0, 0)), (6, (16, 0, 0)), (12, (0, 0, 0))], "leg_br": [(0, (0, 0, 0)), (6, (16, 0, 0)), (12, (0, 0, 0))], **j,
    }, root=[(0, (0, 0, 0)), (6, (0, -0.03, -0.18)), (12, (0, 0, 0))])
    jj = {jaw: [(0, (0, 0, 0)), (4, (-32, 0, 0)), (14, (-32, 0, 0)), (18, (0, 0, 0))]} if jaw else {}
    m.action("special", 18, {
        "neck": [(0, (0, 0, 0)), (3, (18, 0, 0)), (5, (-8, 0, 0)), (14, (-8, 0, 0)), (18, (0, 0, 0))], "chest": [(0, (0, 0, 0)), (3, (6, 0, 0)), (5, (-6, 0, 0)), (14, (-6, 0, 0)), (18, (0, 0, 0))], **jj})
    m.action("hurt", 10, {"chest": [(0, (0, 0, 0)), (3, (12, 0, 9)), (10, (0, 0, 0))], "neck": [(0, (0, 0, 0)), (3, (20, 16, 0)), (10, (0, 0, 0))],
                          "leg_fl": [(0, (0, 0, 0)), (3, (-26, 0, 0)), (10, (0, 0, 0))]})
    m.action("dodge", 10, {"hips": [(0, (0, 0, 0)), (5, (0, 0, 22)), (10, (0, 0, 0))]}, root=[(0, (0, 0, 0)), (5, (0, .15, 0)), (10, (0, 0, 0))])
    moves.four(m, jaw or "jaw", heavy)
    if extra:
        extra(m)

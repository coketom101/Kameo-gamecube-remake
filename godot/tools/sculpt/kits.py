"""The parts a creature lends to a fusion: what grows on the leader's head, back and tail when this one joins it.
  PYTHONPATH=<bpy env> python3 godot/tools/sculpt/kits.py [stonehorn ...]     -> assets/kits/<creature>_<piece>.glb

Every piece is made in its own small space and fitted by scripts/mix.gd. Front is -Z.
  head: the crown of the skull is at 0, the skull is a ball of radius 0.5 under it.
  back: the top of the shoulders is at 0; the body under it is a barrel of radius 0.5 that runs from z = -0.5 to z = 1.4.
  tail: 0 is the tip of the tail, which points along +Z.     wl, wr: a wing whose shoulder is at 0."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sculpt  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402
from k64blend import Model, T, S, RX, RY, RZ, G  # noqa: E402
from quad import absolute, bez  # noqa: E402

sin, cos, pi, tau = math.sin, math.cos, math.pi, math.tau
CREAM, HORN, HORN_D = (0.94, 0.88, 0.72), (0.86, 0.76, 0.56), (0.52, 0.42, 0.32)
STONE, STONE_L, STONE_D = (0.46, 0.42, 0.40), (0.66, 0.60, 0.54), (0.28, 0.25, 0.27)
FIRE, FIRE_L = (1.0, 0.34, 0.05), (1.0, 0.58, 0.14)
FIN, FIN_L, FIN_D = (0.16, 0.56, 0.86), (0.52, 0.90, 0.98), (0.10, 0.28, 0.56)
LEAF, LEAF_L, LEAF_D = (0.30, 0.60, 0.18), (0.64, 0.84, 0.28), (0.15, 0.36, 0.14)
SKY, SKY_L, SKY_D = (0.42, 0.68, 0.94), (0.92, 0.96, 1.0), (0.18, 0.34, 0.66)
ROCK, ROCK_L = (0.22, 0.18, 0.19), (0.38, 0.32, 0.31)
WINGC, LIGHT, LIGHT_B = (0.98, 0.86, 0.70), (1.0, 0.90, 0.50), (0.72, 0.94, 1.0)
PETAL, PETAL_L, THORN = (0.70, 0.10, 0.34), (0.98, 0.42, 0.58), (0.92, 0.80, 0.56)
VIO, ROSE = (0.68, 0.50, 1.0), (1.0, 0.58, 0.88)
SAND, SAND_L = (0.52, 0.34, 0.20), (0.90, 0.72, 0.46)
ICE, ICE_L = (0.55, 0.86, 1.0), (0.84, 0.97, 1.0)
AQUA = (0.40, 0.92, 0.96)
BARK, BUD = (0.40, 0.27, 0.17), (1.0, 0.64, 0.80)
CLOUD, CLOUD_L, BOLT, BOLT_B = (0.36, 0.40, 0.64), (0.54, 0.60, 0.82), (1.0, 0.88, 0.28), (0.58, 0.90, 1.0)
NIGHT, NIGHT_L, MOON = (0.13, 0.13, 0.27), (0.38, 0.40, 0.66), (0.74, 0.84, 1.0)


class Kit:
    def __init__(self, name):
        self.m = m = Model(name)
        m._crisp = lambda *a: True   # small plain shapes with a colour per corner; nothing here is worth a texture
        m.glows(FIRE, FIRE_L, LIGHT, LIGHT_B, VIO, ROSE, AQUA, BOLT, BOLT_B, MOON)
        m.bone("hips", (0, 0, 0))
        absolute(m, "hips")

    def lathe(self, col, pts, radii, flat=1.0, nrm=(0, 0, 1), sides=8):
        """A smooth shape along pts. flat below 1 presses it into a blade whose face looks along nrm."""
        m, rings = self.m, []
        for i, (p, r) in enumerate(zip(pts, radii)):
            d = (Vector(pts[min(i + 1, len(pts) - 1)]) - Vector(pts[max(i - 1, 0)])).normalized()
            u = d.cross(Vector(nrm))
            u = u.normalized() if u.length > 1e-3 else d.orthogonal().normalized()
            w = u.cross(d)
            rings.append([m.bm.verts.new(G(Vector(p) + u * cos(a) * r + w * sin(a) * r * flat)) for a in (k * tau / sides for k in range(sides))])
        for a, b in zip(rings, rings[1:]):
            for k in range(sides):
                m.bm.faces.new((a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]))
        fs = {f for r in rings for v in r for f in v.link_faces}
        bmesh.ops.recalc_face_normals(m.bm, faces=list(fs))
        m._finish([v for r in rings for v in r], col, 1.0, True, 0.05, 0)

    def horn(self, col, a, b, c, r, n=8, tip=None, tip_at=0.62):
        """A curved horn from a to c; its last part may have a colour of its own."""
        q = bez(a, b, c, n)
        rr = [r * (1 - (i / n) ** 1.5) + 0.004 for i in range(n + 1)]
        k = int(n * tip_at) if tip else n
        self.lathe(col, q[:k + 1], rr[:k + 1])
        if tip:
            self.lathe(tip, q[k:], [x * 1.01 for x in rr[k:]])

    def blade(self, cols, a, b, c, w, nrm=(0, 0, 1), flat=0.16, n=9):
        """A leaf, feather or petal in up to three colours, from its root to its tip."""
        q = bez(a, b, c, n)
        rr = [w * sin(pi * min(0.985, 0.16 + 0.83 * i / n)) ** 0.8 + 0.003 for i in range(n + 1)]
        cut = [0, n] if len(cols) == 1 else ([0, 5, n] if len(cols) == 2 else [0, 4, 7, n])
        for k, col in enumerate(cols):
            self.lathe(col, q[cut[k]:cut[k + 1] + 1], rr[cut[k]:cut[k + 1] + 1], flat, nrm)

    def ball(self, col, r, x, y, z, s=(1, 1, 1), rot=None, segs=10, rings=7):
        self.m.sphere(col, r, T(x, y, z) @ (rot or T(0, 0, 0)) @ S(*s), segs=segs, rings=rings)

    def gem(self, col, r, h, xf, segs=6):
        self.m.cyl(col, r * 0.82, r, h * 0.62, xf, segs=segs, smooth=False)
        self.m.cyl(col, r, 0.0, h * 0.38, xf @ T(0, h * 0.62, 0), segs=segs, smooth=False)

    def flame(self, p, h, r, lean, col=FIRE):
        q = bez(p, (p[0] + lean[0] * 0.2, p[1] + h * 0.55, p[2] + lean[1] * 0.2), (p[0] + lean[0], p[1] + h, p[2] + lean[1]), 7)
        self.lathe(col, [q[0]] + q, [0.002] + [1.25 * r * (0.45 + 1.1 * t) * (1 - t) ** 0.75 + 0.001 for t in (i / 7 for i in range(8))])

    def fork(self, col, pts, w):
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            k = 1 - i / len(pts) * 0.6
            self.lathe(col, [a, b], [w * 1.7 * k, w * 1.7 * k * (0.8 if i < len(pts) - 2 else 0.05)], sides=5)

    def puff(self, x, y, z, r, seed=0):
        """A small heap of cloud: one ball and a ring of lesser ones."""
        self.ball(CLOUD, r, x, y, z, (1, 0.8, 1), segs=8, rings=6)
        for i in range(5):
            a, u = i * tau / 5 + seed * 1.7, 0.35 + 0.5 * ((i * 7 + seed * 3) % 5) / 5
            self.ball(CLOUD_L if (i + seed) % 3 else CLOUD, r * (0.52 + 0.14 * ((i + seed) % 3)), x + sin(a) * r * 0.72, y + r * (u - 0.25), z + cos(a) * r * 0.72, segs=7, rings=5)


def skull(a, tilt=0.0, lift=0.0):
    """A point on the skull: a turns it from the crown to a side, tilt forward."""
    r = 0.5 + lift
    return sin(a) * r, -0.5 + cos(a) * cos(tilt) * r, -sin(tilt) * cos(a) * r


def ribs(a, z, lift=0.0):
    r = 0.5 + lift
    return sin(a) * r, -0.5 + cos(a) * r - 0.10 * max(0.0, z - 0.5), z


SIDES = (-1, 1)


# ---- heads -------------------------------------------------------------------------------------------------------------
def stonehorn_head(k):
    k.horn(HORN_D, (0, -0.12, -0.36), (0, 0.22, -0.72), (0, 0.72, -0.70), 0.17, tip=HORN, tip_at=0.4)
    k.horn(HORN_D, (0, -0.02, -0.12), (0, 0.18, -0.28), (0, 0.38, -0.24), 0.11, tip=HORN, tip_at=0.4)
    for sx in SIDES:
        k.ball(STONE_L, 0.20, sx * 0.24, -0.06, -0.18, (1.0, 0.45, 1.1), RZ(-sx * 0.5))
        k.ball(STONE, 0.17, sx * 0.36, -0.18, 0.10, (0.9, 0.5, 1.1), RZ(-sx * 0.9))


def emberclaw_head(k):
    for i in range(7):
        a = (i - 3) * 0.30
        k.flame((sin(a) * 0.42, cos(a) * 0.42 - 0.47, 0.02 + 0.05 * (i % 2)), 0.62 - 0.05 * abs(i - 3), 0.10, (sin(a) * 0.34, 0.36), FIRE if i % 2 else FIRE_L)
    for i in range(4):
        k.flame(((i - 1.5) * 0.13, -0.05, 0.24), 0.46, 0.085, ((i - 1.5) * 0.12, 0.42))


def tidefin_head(k):
    for i in range(7):
        t = i / 6
        a = (0, -0.06 - 0.10 * t, -0.30 + 0.62 * t)
        k.blade((FIN_D, FIN, FIN_L), a, (0, a[1] + 0.34, a[2] + 0.06), (0, a[1] + 0.62 - 0.30 * abs(t - 0.4), a[2] + 0.34), 0.15, (1, 0, 0), 0.12)
    for sx in SIDES:
        for i in range(3):
            a = (sx * 0.42, -0.34 - 0.08 * i, 0.02)
            k.blade((FIN_D, FIN, FIN_L), a, (sx * 0.70, a[1] + 0.12, 0.14), (sx * (0.98 - 0.12 * i), a[1] + 0.16 - 0.16 * i, 0.40), 0.12, (0, 0.5, -0.8), 0.13)


def clingtail_head(k):
    for i in range(9):
        a = (i - 4) * 0.30
        p = (sin(a) * 0.44, cos(a) * 0.44 - 0.48, 0.05)
        k.blade((LEAF_D, LEAF, LEAF_L), p, (sin(a) * 0.74, cos(a) * 0.72 - 0.42, 0.10), (sin(a) * 0.86, cos(a) * 0.80 - 0.42, 0.46), 0.15, (sin(a) * 0.4, cos(a) * 0.4, -0.8), 0.12)
    cur = [(0, 0.10 + 0.34 + sin(-1.5 + j * 0.62) * (0.24 - 0.018 * j), -0.16 + cos(-1.5 + j * 0.62) * -(0.24 - 0.018 * j)) for j in range(10)]
    k.lathe(LEAF_L, [(0, -0.05, -0.10)] + cur, [0.055 - 0.0042 * j for j in range(11)])


def galecrest_head(k):
    for r in range(2):
        for i in range(5):
            a = (i - 2) * (0.24 + 0.06 * r)
            z = -0.12 + 0.24 * r
            k.blade((SKY_D, SKY, SKY_L), (sin(a) * 0.30, -0.06 - 0.05 * r, z), (sin(a) * 0.52, 0.42, z + 0.10), (sin(a) * 0.80, 0.86 - 0.12 * abs(i - 2) - 0.1 * r, z + 0.62), 0.105, (sin(a), 0.2, -0.9), 0.15)


def magmaback_head(k):
    for sx in SIDES:
        k.horn(ROCK, (sx * 0.24, -0.10, -0.06), (sx * 0.72, 0.12, -0.10), (sx * 0.60, 0.70, -0.26), 0.16, tip=FIRE)
        k.ball(ROCK_L, 0.18, sx * 0.24, -0.08, -0.08, (1.1, 0.7, 1.1))
        k.ball(ROCK, 0.15, sx * 0.20, -0.10, -0.36, (1.2, 0.5, 0.7), RX(-0.5))
    k.ball(ROCK, 0.17, 0, 0.0, -0.10, (1, 0.6, 1.2))


def lumisprite_head(k):
    for sx in SIDES:
        q = bez((sx * 0.13, -0.05, -0.16), (sx * 0.26, 0.60, -0.46), (sx * 0.62, 0.92, -0.42), 9)
        k.lathe(WINGC, q, [0.030 - 0.0018 * i for i in range(10)])
        k.ball(LIGHT, 0.105, *q[-1])
        for i in range(3, 9):
            for u in SIDES:
                L = 0.20 * sin(pi * (i - 2) / 8)
                k.lathe(LIGHT_B if i % 2 else LIGHT, [q[i], (q[i][0] + u * L * 0.5, q[i][1] + L * 0.5, q[i][2] + L * 0.6)], [0.015, 0.003], sides=4)
    k.ball(LIGHT, 0.075, 0, -0.03, -0.30, (0.8, 1.2, 0.6))


def bramblemaw_head(k):
    for r in range(2):
        for i in range(9):
            a = (i - 4) * 0.42 + 0.2 * r
            p = (sin(a) * 0.44, cos(a) * 0.44 - 0.50, 0.10 + 0.10 * r)
            k.blade((PETAL, PETAL, PETAL_L) if r == 0 else (LEAF_D, LEAF, LEAF_L), p, (sin(a) * 0.84, cos(a) * 0.82 - 0.46, 0.08 + 0.12 * r), (sin(a) * 1.02, cos(a) * 0.98 - 0.44, 0.46 + 0.12 * r), 0.20, (sin(a) * 0.4, cos(a) * 0.4, -0.85), 0.11)
    for i in range(5):
        a = (i - 2) * 0.42
        k.horn(THORN, (sin(a) * 0.40, cos(a) * 0.40 - 0.44, -0.10), (sin(a) * 0.56, cos(a) * 0.62 - 0.44, -0.14), (sin(a) * 0.66, cos(a) * 0.86 - 0.44, 0.02), 0.055, 6)


def prismgolem_head(k):
    for i in range(9):
        a = (i - 4) * 0.27
        k.gem((VIO, ROSE, AQUA)[i % 3], 0.085, 0.46 + 0.32 * cos(a * 1.5) + 0.10 * (i % 2), T(sin(a) * 0.40, cos(a) * 0.40 - 0.50, 0.0) @ RZ(-a) @ RX(0.10))
    k.gem(ROSE, 0.075, 0.42, T(0, -0.10, -0.34) @ RX(-0.75))


def burrowfang_head(k):
    for i, (y, z, w, t) in enumerate(((-0.01, 0.04, 0.17, -0.05), (-0.02, -0.12, 0.19, 0.15), (-0.06, -0.27, 0.20, 0.42))):
        k.m.box(STONE_L if i % 2 else STONE, (w, 0.04, 0.10), T(0, y, z) @ RX(-t))
    for i in range(11):
        a = (i - 5) * 0.27
        k.horn(SAND, (sin(a) * 0.42, cos(a) * 0.42 - 0.48, 0.12), (sin(a) * 0.58, cos(a) * 0.62 - 0.46, 0.22), (sin(a) * 0.72, cos(a) * 0.80 - 0.46, 0.60), 0.050, 6, tip=SAND_L, tip_at=0.5)


def frostmaw_head(k):
    for i in range(9):
        a = (i - 4) * 0.32
        k.m.cyl(ICE if i % 2 else ICE_L, 0.075, 0.0, 0.42 + 0.34 * cos(a) * (1 if i % 2 == 0 else 0.55), T(sin(a) * 0.42, cos(a) * 0.42 - 0.50, 0.06) @ RZ(-a) @ RX(0.42), segs=5, smooth=False)
    for sx in SIDES:
        for i in range(4):
            k.horn(SKY_L if i % 2 else (0.70, 0.78, 0.90), (sx * 0.42, -0.40 - 0.05 * i, 0.02), (sx * 0.62, -0.46 - 0.07 * i, 0.06), (sx * 0.74, -0.66 - 0.07 * i, 0.24), 0.085, 6)


def karstback_head(k):
    k.ball(STONE, 0.28, 0, -0.06, 0.02, (1.2, 0.40, 1.1), RX(-0.15))
    for i in range(7):
        a, o = i * 2.4, 0.07 * i ** 0.7
        k.gem(AQUA if i % 3 else VIO, 0.085 - 0.004 * i, 0.60 - 0.05 * i, T(sin(a) * o, -0.05, -0.08 + cos(a) * o) @ RZ(-sin(a) * o * 2.6) @ RX(cos(a) * o * 2.6))
    for sx in SIDES:
        k.ball(STONE_L, 0.18, sx * 0.32, -0.12, 0.06, (0.9, 0.5, 1.0), RZ(-sx * 0.8))


def thornroot_head(k):
    for sx in SIDES:
        q = bez((sx * 0.15, -0.08, 0.0), (sx * 0.62, 0.34, 0.16), (sx * 0.52, 1.08, -0.02), 10)
        k.lathe(BARK, q, [0.075 - 0.006 * i for i in range(11)])
        for i, L in ((3, 0.42), (5, 0.40), (7, 0.32)):
            p = q[i]
            e = (p[0] + sx * L * 0.75, p[1] + L * 0.75, p[2] - L * 0.35)
            k.horn(BARK, p, (p[0] + sx * L * 0.5, p[1] + L * 0.2, p[2] - L * 0.2), e, 0.045, 6)
            for u in range(3):
                b = u * 2.1 + i
                k.blade((LEAF, LEAF_L), e, (e[0] + sin(b) * 0.10, e[1] + 0.05, e[2] + cos(b) * 0.10), (e[0] + sin(b) * 0.24, e[1] + 0.02, e[2] + cos(b) * 0.24), 0.065, (0, 1, 0), 0.2, 7)
        k.ball(BUD, 0.075, *q[-1])
        k.ball(BUD, 0.060, q[5][0] - sx * 0.05, q[5][1] + 0.05, q[5][2] - 0.04)


def stormtail_head(k):
    for i in range(5):
        a = (i - 2) * 0.40
        s, c = sin(a), cos(a)
        L = 0.72 - 0.08 * abs(i - 2)
        k.fork(BOLT if i % 2 == 0 else BOLT_B, [(s * 0.38, c * 0.38 - 0.46, 0.0), (s * (0.40 + L * 0.35) + 0.07, c * (0.42 + L * 0.35) - 0.46, 0.05), (s * (0.40 + L * 0.42) - 0.05, c * (0.42 + L * 0.48) - 0.46, 0.07), (s * (0.44 + L), c * (0.44 + L) - 0.46, 0.14)], 0.052)
    for i in range(8):
        a = (i - 3.5) * 0.34
        k.puff(sin(a) * 0.44, cos(a) * 0.44 - 0.50, 0.10, 0.12, i)


def duskwarden_head(k):
    for sx in SIDES:
        k.horn(CREAM, (sx * 0.05, -0.06, -0.42), (sx * 0.44, 0.10, -0.38), (sx * 0.80, 0.62, -0.02), 0.085)
        for i in range(3):
            k.blade((NIGHT, NIGHT_L), (sx * (0.20 + 0.08 * i), -0.06 - 0.05 * i, 0.0), (sx * (0.38 + 0.10 * i), 0.24 - 0.06 * i, 0.10), (sx * (0.52 + 0.12 * i), 0.44 - 0.12 * i, 0.48), 0.10, (sx * 0.5, 0.7, -0.5), 0.16)
    for i in range(17):
        a = -2.3 + i * 4.6 / 16
        th = 0.055 * (1 - (abs(i - 8) / 8.6) ** 1.8) + 0.008
        k.ball(MOON, 1.0, sin(a) * 0.26, 0.52 - cos(a) * 0.26, 0.05, (th, th, 0.030), segs=7, rings=5)


# ---- backs -------------------------------------------------------------------------------------------------------------
def stonehorn_back(k):
    for i in range(6):
        z = -0.42 + i * 0.32
        for j in range(3):
            a = (j - 1) * 0.62
            p = ribs(a, z)
            k.ball((STONE_L, STONE, STONE_D)[(i + j) % 3], 0.24, *p, (1.0, 0.36, 0.82), RZ(-a) @ RX(0.22))
        k.horn(HORN_D, ribs(0, z, -0.04), (0, 0.22, z), (0, 0.44 - 0.04 * i, z + 0.20), 0.13, 6, tip=HORN, tip_at=0.5)


def emberclaw_back(k):
    for i in range(16):
        z = -0.46 + i * 0.12
        a = (0.0, 0.34, -0.34)[i % 3]
        p = ribs(a, z, -0.03)
        k.flame(p, 0.62 - 0.012 * i - abs(a) * 0.3, 0.115, (sin(a) * 0.30, 0.34), FIRE if i % 2 else FIRE_L)


def tidefin_back(k):
    for i in range(9):
        t = i / 8
        z = -0.40 + 1.55 * t
        y = -0.03 - 0.10 * max(0, z - 0.5)
        h = 0.72 * sin(pi * (0.24 + 0.66 * t))
        k.blade((FIN_D, FIN, FIN_L), (0, y, z), (0, y + h * 0.6, z + 0.08), (0, y + h, z + 0.36), 0.16, (1, 0, 0), 0.10)
    for sx in SIDES:
        for i in range(4):
            p = ribs(sx * 1.25, -0.18 + 0.12 * i)
            k.blade((FIN_D, FIN, FIN_L), p, (sx * 0.90, p[1] + 0.10, p[2] + 0.14), (sx * (1.28 - 0.14 * i), p[1] - 0.10 - 0.05 * i, p[2] + 0.52), 0.14, (0, 0.95, 0.2), 0.10)


def clingtail_back(k):
    for i in range(10):
        z = -0.46 + i * 0.19
        for sx in SIDES:
            p = ribs(sx * 0.16, z, -0.03)
            k.blade((LEAF_D, LEAF, LEAF_L), p, (sx * 0.22, 0.30, z + 0.05), (sx * 0.44, 0.44 - 0.02 * i, z + 0.32), 0.135, (-sx * 0.7, 0.5, -0.4), 0.13)


def galecrest_back(k):
    for i in range(6):
        for sx in SIDES:
            z = 0.10 + i * 0.20
            p = ribs(sx * 0.35, z, -0.02)
            k.blade((SKY_D, SKY, SKY_L), p, (sx * 0.30, 0.10, z + 0.16), (sx * 0.36, 0.06, z + 0.42), 0.13, (0, 1, 0), 0.18, 7)


def wing(k, sx, cols, n, span, w, seed=0.0, drop=1.55, arm=None):
    a = bez((0, 0, 0), (0.42, 0.56, -0.12), (0.86, 0.86, 0.22), 10)
    k.lathe(arm or cols[0], [(sx * q[0], q[1], q[2]) for q in a], [0.085 - 0.005 * i for i in range(11)])
    for r in range(2):
        for i in range(n):
            t = i / (n - 1)
            q = a[int(round(10 * (1 - 0.92 * t)))]
            an = 1.05 - drop * t
            L = span * (1 - 0.34 * t) * (1 if r == 0 else 0.55) + 0.05 * sin(i * 2.1 + seed)
            e = (q[0] + L * 0.55 * cos(an * 0.6), q[1] + L * sin(an) * 0.72, q[2] + L * (0.50 + 0.30 * t))
            mid = [(q[j] + e[j]) / 2 + (0.05, 0.10, 0)[j] for j in range(3)]
            f = lambda p: (sx * p[0], p[1], p[2] - 0.03 * r)
            k.blade(cols if r == 0 else (cols[1], cols[2]), f(q), f(mid), f(e), w * (1 if r == 0 else 0.85), (-sx * 0.66, 0.62, -0.32), 0.10)


def galecrest_wl(k): wing(k, -1, (SKY_D, SKY, SKY_L), 9, 1.45, 0.15)
def galecrest_wr(k): wing(k, 1, (SKY_D, SKY, SKY_L), 9, 1.45, 0.15)


def magmaback_back(k):
    for sx in SIDES:
        k.lathe(ROCK, [ribs(sx * 0.6, -0.12, -0.1), (sx * 0.38, 0.16, -0.10), (sx * 0.46, 0.44, 0.0)], [0.26, 0.20, 0.15])
        for i in range(6):
            a = i * tau / 6
            k.ball(ROCK_L if i % 2 else ROCK, 0.075, sx * 0.46 + sin(a) * 0.13, 0.45, cos(a) * 0.13, segs=7, rings=5)
        k.flame((sx * 0.46, 0.42, 0.0), 0.46, 0.10, (sx * 0.05, 0.20))
        k.flame((sx * 0.42, 0.42, 0.03), 0.30, 0.08, (-sx * 0.05, 0.14), FIRE_L)
    for i in range(12):
        z, a = 0.22 + (i // 3) * 0.28, (i % 3 - 1) * 0.55
        k.ball(ROCK_L if i % 2 else ROCK, 0.21, *ribs(a, z), (1, 0.42, 0.72), RZ(-a) @ RX(0.2))
    for i in range(3):
        z = 0.36 + 0.28 * i
        k.lathe(FIRE, [ribs((j - 4) * 0.22, z + 0.03 * (-1) ** j, 0.045) for j in range(9)], [0.01] + [0.032] * 7 + [0.01], sides=5)


def lumisprite_back(k):
    for i in range(7):
        z = -0.30 + i * 0.24
        k.ball(LIGHT if i % 2 else LIGHT_B, 0.070 - 0.004 * i, *ribs(0, z, 0.02), segs=9, rings=6)


def lumi_wing(k, sx):
    for u, (L, up, w) in enumerate(((1.35, 1.0, 0.30), (1.0, 0.15, 0.26))):
        for i in range(4):
            a = up - 0.30 * i
            e = (L * cos(a) * 0.72, L * sin(a) * 0.95, 0.40 + 0.16 * i + 0.2 * u)
            f = lambda p: (sx * p[0], p[1], p[2])
            k.blade((WINGC, (0.94, 0.74, 0.80), LIGHT_B if u == 0 else LIGHT), (0, -0.02, 0.05 * u), f((e[0] * 0.5, e[1] * 0.5 + 0.12, e[2] * 0.4)), f(e), w * 0.72, (-sx * 0.6, 0.6, -0.45), 0.055)


def lumisprite_wl(k): lumi_wing(k, -1)
def lumisprite_wr(k): lumi_wing(k, 1)


def bramblemaw_back(k):
    for i in range(7):
        z = -0.40 + i * 0.27
        for sx in SIDES:
            k.horn(THORN, ribs(sx * 0.5, z, -0.03), (sx * 0.44, 0.16, z), (sx * 0.62, 0.34 - 0.02 * i, z + 0.18), 0.075, 6)
    for j, z in enumerate((-0.18, 0.44, 1.02)):
        o = ribs(0, z, 0.02)
        for i in range(8):
            a = i * tau / 8 + j
            k.blade((PETAL, PETAL_L), o, (o[0] + sin(a) * 0.20, o[1] + 0.12, o[2] + cos(a) * 0.20), (o[0] + sin(a) * 0.42, o[1] + 0.10, o[2] + cos(a) * 0.42), 0.12, (0, 1, 0), 0.16, 7)
        k.ball(FIRE_L, 0.10, o[0], o[1] + 0.05, o[2])


def prismgolem_back(k):
    for i in range(17):
        z = -0.46 + (i // 3) * 0.32
        a = (i % 3 - 1) * 0.52
        p = ribs(a, z, -0.06)
        k.gem((VIO, ROSE, AQUA)[(i * 2 + i // 3) % 3], 0.105, (0.74 if i % 3 == 1 else 0.50) - 0.05 * (i // 3), T(*p) @ RZ(-a * 1.1) @ RX(0.30))


def burrowfang_back(k):
    for i in range(30):
        z = -0.46 + (i // 5) * 0.32 + 0.05 * (i % 2)
        a = (i % 5 - 2) * 0.36
        p = ribs(a, z, -0.03)
        k.horn(SAND, p, (p[0] * 1.3, p[1] + 0.30, z + 0.10), (p[0] * 1.7, p[1] + 0.48, z + 0.42), 0.062, 6, tip=SAND_L, tip_at=0.5)


def frostmaw_back(k):
    for i in range(16):
        z = -0.46 + (i // 3) * 0.34
        a = (i % 3 - 1) * 0.50
        p = ribs(a, z, -0.05)
        k.m.cyl(ICE if i % 2 else ICE_L, 0.125, 0.0, (0.86 if i % 3 == 1 else 0.58) - 0.06 * (i // 3), T(*p) @ RZ(-a * 1.1) @ RX(0.45), segs=6, smooth=False)


def karstback_back(k):
    for r, (lat, n, size) in enumerate(((0.0, 1, 0.46), (0.55, 7, 0.36), (1.05, 11, 0.34))):
        for i in range(n):
            a = i * tau / n + r * 0.3
            d = (sin(lat) * sin(a), cos(lat), sin(lat) * cos(a))
            k.m.box((STONE, STONE_L, STONE_D)[(i + r) % 3], (size * 0.5, 0.07, size * 0.5), T(d[0] * 0.70, -0.42 + d[1] * 0.58, 0.42 + d[2] * 1.0) @ RY(a) @ RX(lat))
    k.ball(STONE_D, 1.0, 0, -0.32, 0.42, (0.66, 0.42, 0.93), segs=16, rings=10)
    for i in range(9):
        a, o = i * 2.4, 0.09 * i ** 0.75
        k.gem(AQUA if i % 3 else VIO, 0.115 - 0.004 * i, 0.72 - 0.05 * i, T(sin(a) * o, 0.10 - o * 0.3, 0.40 + cos(a) * o) @ RZ(-sin(a) * o * 1.8) @ RX(cos(a) * o * 1.6))


def thornroot_back(k):
    for j, (x, z, h, r) in enumerate(((0.0, 0.0, 0.62, 0.40), (-0.16, 0.62, 0.46, 0.32), (0.18, 1.02, 0.34, 0.26))):
        k.lathe(BARK, [(x * 0.4, -0.10, z), (x, h * 0.5, z + 0.03), (x * 1.3, h, z)], [0.10, 0.065, 0.045])
        n = 26 - 5 * j
        for i in range(n):
            t = (i + 0.5) / n
            a, u = i * 2.4 + j, math.acos(1 - 1.6 * t)
            d = (sin(u) * cos(a), cos(u), sin(u) * sin(a))
            p = (x * 1.3 + d[0] * r * 0.7, h + d[1] * r * 0.6, z + d[2] * r * 0.7)
            k.blade(((LEAF, LEAF_L), (LEAF_D, LEAF))[i % 2], p, (p[0] + d[0] * 0.12, p[1] + d[1] * 0.10 + 0.02, p[2] + d[2] * 0.12), (p[0] + d[0] * 0.26, p[1] + d[1] * 0.16 - 0.04, p[2] + d[2] * 0.26), 0.095, d, 0.18, 6)
        for i in range(4):
            a = i * 1.9 + j
            k.ball(BUD, 0.065, x * 1.3 + sin(a) * r * 0.9, h + r * 0.45, z + cos(a) * r * 0.9, segs=7, rings=5)


def stormtail_back(k):
    for i in range(18):
        z = -0.44 + (i // 3) * 0.34
        a = (i % 3 - 1) * 0.60
        k.puff(*ribs(a, z, 0.0), 0.19 - 0.03 * (i % 2), i)
    for i in range(6):
        z = -0.38 + i * 0.31
        sx = -1 if i % 2 else 1
        k.fork(BOLT if i % 2 else BOLT_B, [(sx * 0.10, 0.06, z), (sx * 0.24, 0.30, z + 0.05), (sx * 0.12, 0.38, z + 0.08), (sx * 0.30, 0.74 - 0.05 * i, z + 0.18)], 0.050)


def duskwarden_back(k):
    for i in range(9):
        a = (i - 4) * 0.36
        k.ball(MOON, 0.050 + 0.045 * (1 - abs(i - 4) / 4), sin(a) * 0.86, -0.10 + cos(a) * 0.98, 0.10, segs=10, rings=7)
    k.lathe(GOLDEN, [(sin((i - 8) * 0.20) * 0.86, -0.10 + cos((i - 8) * 0.20) * 0.98, 0.13) for i in range(17)], [0.018] * 17, sides=5)
    for i in range(10):
        a = (i - 4.5) * 0.30
        p = ribs(a, -0.30, 0.0)
        k.blade((NIGHT, NIGHT_L), p, (p[0] * 1.2, p[1] + 0.04, -0.02), (p[0] * 1.25, p[1] - 0.06, 0.36), 0.12, (sin(a), cos(a), 0), 0.2, 7)


GOLDEN = (0.82, 0.64, 0.30)


def duskwarden_wl(k): wing(k, -1, (NIGHT, (0.20, 0.20, 0.42), NIGHT_L), 8, 1.20, 0.17, 1.0, 1.9, CREAM)
def duskwarden_wr(k): wing(k, 1, (NIGHT, (0.20, 0.20, 0.42), NIGHT_L), 8, 1.20, 0.17, 1.0, 1.9, CREAM)


# ---- tails -------------------------------------------------------------------------------------------------------------
def star_of(n, turn=1.9):
    """n directions spread over a ball, none of them straight ahead."""
    for i in range(n):
        a, u = i * 2.4, math.acos(1 - turn * (i + 0.5) / n)
        yield i, (sin(u) * cos(a), sin(u) * sin(a), cos(u))


def stonehorn_tail(k):
    k.ball(STONE_D, 0.22, 0, 0, 0.10)
    for i, d in star_of(12):
        k.ball(STONE_L if i % 2 else STONE, 0.12, d[0] * 0.18, d[1] * 0.18, 0.10 + d[2] * 0.20, segs=7, rings=5)


def emberclaw_tail(k):
    for i in range(6):
        a = i * tau / 6
        k.flame((sin(a) * 0.06, cos(a) * 0.05, -0.04), 0.62, 0.12, (sin(a) * 0.24, 0.40), FIRE if i % 2 else FIRE_L)


def tidefin_tail(k):
    for sx in SIDES:
        for i in range(4):
            k.blade((FIN_D, FIN, FIN_L), (0, 0, -0.05), (sx * (0.20 + 0.10 * i), 0.05, 0.26), (sx * (0.24 + 0.22 * i), 0.06, 0.78 - 0.13 * i), 0.14, (0, 1, 0), 0.10)


def clingtail_tail(k):
    q = [(0, 0.24 + sin(-1.57 + j * 0.60) * (0.24 - 0.017 * j), 0.10 + cos(-1.57 + j * 0.60) * (0.24 - 0.017 * j)) for j in range(12)]
    k.lathe(LEAF, [(0, 0, -0.14)] + q, [0.075] + [0.072 - 0.0052 * j for j in range(12)])
    for j in range(0, 9):
        for sx in SIDES:
            p = q[j]
            k.blade((LEAF, LEAF_L), p, (sx * 0.10, p[1] + (p[1] - 0.24) * 0.2, p[2] + (p[2] - 0.10) * 0.2), (sx * 0.20, p[1] + (p[1] - 0.24) * 0.5, p[2] + (p[2] - 0.10) * 0.5), 0.050, (0, p[1] - 0.24, p[2] - 0.10), 0.2, 6)


def galecrest_tail(k):
    for i in range(7):
        a = (i - 3) * 0.26
        k.blade((SKY_D, SKY, SKY_L), (0, 0, -0.06), (sin(a) * 0.34, 0.10, 0.36), (sin(a) * 0.72, 0.04, cos(a) * 0.98), 0.115, (0, 1, 0), 0.12)


def magmaback_tail(k):
    magma = ((0, 0, 0.08),)
    k.ball(ROCK, 0.21, *magma[0])
    for i, d in star_of(9):
        k.ball(ROCK_L if i % 2 else ROCK, 0.11, d[0] * 0.17, d[1] * 0.17, 0.08 + d[2] * 0.18, segs=7, rings=5)
    k.lathe(FIRE, [(sin(j * 0.70) * 0.225, cos(j * 0.70) * 0.225, 0.08 + 0.03 * (-1) ** j) for j in range(10)], [0.028] * 10, sides=5)
    k.flame((0, 0.10, 0.16), 0.42, 0.09, (0, 0.22))


def lumisprite_tail(k):
    k.ball(LIGHT, 0.17, 0, 0, 0.12, segs=14, rings=9)
    for i in range(5):
        a = i * tau / 5
        k.blade((WINGC, LIGHT_B), (0, 0, -0.04), (sin(a) * 0.30, cos(a) * 0.30, 0.10), (sin(a) * 0.20, cos(a) * 0.20, 0.52), 0.085, (sin(a), cos(a), 0), 0.12, 7)


def bramblemaw_tail(k):
    for r in range(2):
        for i in range(6):
            a = i * tau / 6 + 0.5 * r
            w = 0.30 if r else 0.20
            k.blade((LEAF, PETAL, PETAL_L), (0, 0, -0.04), (sin(a) * w * 1.3, cos(a) * w * 1.3, 0.18), (sin(a) * w, cos(a) * w, 0.52 + 0.06 * (1 - r)), 0.13, (sin(a), cos(a), 0), 0.16)
    k.ball(FIRE_L, 0.11, 0, 0, 0.26)


def prismgolem_tail(k):
    for i, d in star_of(9, 1.5):
        k.gem((VIO, ROSE, AQUA)[i % 3], 0.075, 0.46, T(0, 0, 0.02) @ RZ(-math.atan2(d[0], d[1])) @ RX(math.acos(max(-1, min(1, d[2]))) * -1 + pi / 2))


def burrowfang_tail(k):
    for i, d in star_of(16, 1.6):
        k.horn(SAND, (d[0] * 0.05, d[1] * 0.05, 0.0), (d[0] * 0.24, d[1] * 0.24, 0.10 + d[2] * 0.2), (d[0] * 0.40, d[1] * 0.40, 0.24 + d[2] * 0.36), 0.055, 6, tip=SAND_L, tip_at=0.5)


def frostmaw_tail(k):
    for i, d in star_of(11, 1.6):
        k.m.cyl(ICE if i % 2 else ICE_L, 0.085, 0.0, 0.44, T(0, 0, 0.02) @ RZ(-math.atan2(d[0], d[1])) @ RX(pi / 2 - math.acos(max(-1, min(1, d[2])))), segs=5, smooth=False)


def karstback_tail(k):
    stonehorn_tail(k)
    for i, d in star_of(6, 1.3):
        k.gem(AQUA if i % 3 else VIO, 0.07, 0.38, T(0, 0, 0.10) @ RZ(-math.atan2(d[0], d[1])) @ RX(pi / 2 - math.acos(max(-1, min(1, d[2])))))


def thornroot_tail(k):
    for i, d in star_of(14, 1.5):
        k.blade((LEAF_D, LEAF, LEAF_L) if i % 2 else (LEAF, LEAF_L), (0, 0, -0.03), (d[0] * 0.26, d[1] * 0.26, 0.12 + d[2] * 0.2), (d[0] * 0.40, d[1] * 0.40, 0.22 + d[2] * 0.42), 0.095, d if abs(d[2]) < 0.8 else (0, 1, 0), 0.18, 7)
    k.ball(BUD, 0.085, 0, 0.12, 0.30)


def stormtail_tail(k):
    for i in range(9):
        a = i * 2.4
        k.puff(sin(a) * 0.12, 0.02 + cos(a) * 0.10, 0.02 + 0.06 * i, 0.14 - 0.008 * i, i)
    for i in range(3):
        a = i * tau / 3 + 0.4
        s, c = sin(a), cos(a)
        k.fork(BOLT if i else BOLT_B, [(s * 0.18, c * 0.18, 0.18), (s * 0.34, c * 0.30, 0.34), (s * 0.24, c * 0.24, 0.42), (s * 0.40, c * 0.40, 0.76)], 0.042)


def duskwarden_tail(k):
    for i in range(17):
        a = -2.3 + i * 4.6 / 16
        th = 0.075 * (1 - (abs(i - 8) / 8.6) ** 1.8) + 0.010
        k.ball(MOON, 1.0, 0, sin(a) * 0.30, 0.34 - cos(a) * 0.30, (0.032, th, th), segs=7, rings=5)
    for i in range(3):
        k.blade((NIGHT, NIGHT_L), (0, 0, -0.08), ((i - 1) * 0.16, 0.05, 0.10), ((i - 1) * 0.30, -0.02, 0.34), 0.085, (0, 1, 0), 0.2, 6)


if __name__ == "__main__":
    want = sys.argv[1:]
    out = os.path.join(sculpt.ROOT, "godot", "assets", "kits")
    os.makedirs(out, exist_ok=True)
    for nm, fn in list(globals().items()):
        if "_" in nm and nm.rsplit("_", 1)[1] in ("head", "back", "tail", "wl", "wr") and (not want or nm.split("_")[0] in want):
            k = Kit(nm)
            fn(k)
            k.m.build(os.path.join(out, nm + ".glb"), None)

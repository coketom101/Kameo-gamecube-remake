"""The village folk (original designs): small upright animals in clothes, built from one shared body.
Each villager's script gives the measurements, the colours and its own head, clothes and tools."""
import math

from k64blend import Model, T, S, RX, RY, RZ, loop, sinf, cosf
from quad import absolute, spike, tube, bez

NOSE, DARK, WHITE = (0.10, 0.07, 0.07), (0.05, 0.03, 0.04), (0.96, 0.94, 0.88)
Z = (0, 0, 0)


def start(name, tris=11000, surf=None, scale=1.0, tail=()):
    m = Model(name)
    m.TRIS, m.PAINT, m.RAGGED, m.SCALE, m.SKIN = tris, 0.0035, 0.008, scale, 0.035
    m.surf = {**(surf or {}), "*": "hair"}
    m.force_clay = True
    m.dense = lambda p: 1 + 1.4 * (p[:, 1] > 0.92)
    m.bone("hips", (0, 0.46, 0.01))
    m.bone("spine", (0, 0.56, 0.01), "hips")
    m.bone("chest", (0, 0.74, 0.0), "spine")
    m.bone("head", (0, 0.95, -0.01), "chest")
    m.bone("jaw", (0, 1.06, -0.12), "head")
    for s, x in (("l", -1), ("r", 1)):
        m.bone("ear_" + s, (x * 0.13, 1.28, 0.02), "head")
        m.bone("arm_" + s, (x * 0.19, 0.84, 0.0), "chest")
        m.bone("fore_" + s, (x * 0.27, 0.66, -0.01), "arm_" + s)
        m.bone("hand_" + s, (x * 0.30, 0.50, -0.05), "fore_" + s)
        m.bone("leg_" + s, (x * 0.10, 0.44, 0.01), "hips")
        m.bone("shin_" + s, (x * 0.11, 0.25, -0.01), "leg_" + s)
        m.bone("foot_" + s, (x * 0.115, 0.07, 0.01), "shin_" + s)
    last = "hips"
    for i, p in enumerate(tail):
        m.bone("tail%d" % (i + 1), p, last)
        last = "tail%d" % (i + 1)
    return m


def body(m, fur, belly, shirt, trousers, trim, wide=1.0, boots=None, sleeve=None, cuff=None):
    """Torso, arms, legs and feet. `wide` fattens the trunk and shoulders."""
    w = wide
    absolute(m, "hips")
    m.blend = 0.05
    m.sphere(trousers, 0.175, T(0, 0.47, 0.01) @ S(1.02 * w, 0.78, 0.92 * w))
    absolute(m, "spine")
    m.sphere(shirt, 0.185, T(0, 0.60, 0.0) @ S(1.02 * w, 0.92, 0.95 * w))
    absolute(m, "chest")
    m.sphere(shirt, 0.165, T(0, 0.79, 0.0) @ S(1.04 * w, 0.90, 0.88 * w))
    m.limb(fur, (0, 0.84, 0.0), (0, 1.04, 0.0), 0.095, 0.090)
    for s, x in (("l", -1), ("r", 1)):
        k = 0.02 * (w - 1) * 8
        A, B, H = (x * (0.17 + k), 0.86, 0.0), (x * (0.27 + k), 0.67, -0.01), (x * (0.30 + k), 0.51, -0.05)
        absolute(m, "arm_" + s)
        m.blend = 0.03
        m.limb(sleeve or shirt, A, B, 0.070 * (0.6 + 0.4 * w), 0.062)
        absolute(m, "fore_" + s)
        m.limb(fur if cuff else (sleeve or shirt), B, H, 0.052, 0.046)
        m.blend = 0.008
        c = tuple(B[i] + (H[i] - B[i]) * (0.12 if cuff else 0.72) for i in range(3))
        m.sphere(cuff or trim, 0.066, T(*c) @ RZ(x * 0.2) @ S(1, 0.36, 1))
        absolute(m, "hand_" + s)
        m.blend = 0.018
        m.sphere(fur, 0.054, T(H[0], H[1] - 0.025, H[2] - 0.01) @ S(0.82, 1.05, 1.0))
        m.blend = 0.008
        for f in range(3):
            z = -0.040 + f * 0.030
            tube(m, fur, [(H[0], H[1] - 0.05, H[2] + z), (H[0] - x * 0.006, H[1] - 0.095, H[2] + z - 0.012)], [0.020, 0.015])
        tube(m, fur, [(H[0] - x * 0.025, H[1] - 0.02, H[2] - 0.045), (H[0] - x * 0.040, H[1] - 0.055, H[2] - 0.075)], [0.018, 0.013])
        absolute(m, "leg_" + s)
        m.blend = 0.03
        m.limb(trousers, (x * 0.09 * w, 0.43, 0.01), (x * 0.11, 0.25, -0.01), 0.088, 0.070)
        absolute(m, "shin_" + s)
        m.limb(boots or fur, (x * 0.11, 0.24, -0.01), (x * 0.115, 0.08, 0.01), 0.066, 0.056)
        m.blend = 0.008
        m.sphere(trim if boots else trousers, 0.078, T(x * 0.11, 0.225, -0.005) @ S(1, 0.30, 1))
        absolute(m, "foot_" + s)
        m.blend = 0.03
        m.sphere(boots or fur, 0.070, T(x * 0.12, 0.052, -0.06) @ S(0.95, 0.72, 1.65))
        if not boots:
            m.blend = 0.010
            for t in range(3):
                m.sphere(fur, 0.024, T(x * 0.12 + (t - 1) * 0.036, 0.034, -0.165 + 0.012 * abs(t - 1)) @ S(1, 0.85, 1.2))


def eyes(m, iris, skin, x=0.082, y=1.175, z=-0.168, r=0.036, turn=0.42, lid=None):
    m.force_clay = False
    for sx in (-1, 1):
        m.eye(T(sx * x, y, z) @ RY(-sx * turn), r, r * 1.15, iris, iris_r=0.80, pupil=(0.44, 0.50), gaze=(-sx * 0.05, -0.02), depth=0.62, skin=skin)
    m.force_clay = True
    if lid:
        m.blend = 0.006
        for sx in (-1, 1):
            tube(m, lid, bez((sx * (x - 0.040), y + 0.050, z - 0.012), (sx * x, y + 0.078, z - 0.016), (sx * (x + 0.046), y + 0.046, z + 0.030), 5), [0.008, 0.012, 0.014, 0.013, 0.010, 0.005])


def apron(m, col, trim, w=1.0, low=0.30):
    """A bib with a pocket that hangs clear of the trousers."""
    absolute(m, "chest")
    m.blend = 0.012
    m.sphere(col, 0.150, T(0, 0.76, -0.045 * w) @ S(0.86 * w, 0.95, 0.88 * w))
    absolute(m, "hips")
    for i in range(13):
        a = (i - 6) * 0.15
        p = bez((math.sin(a) * 0.185 * w, 0.62, -math.cos(a) * 0.180 * w), (math.sin(a) * 0.215 * w, 0.48, -math.cos(a) * 0.210 * w), (math.sin(a) * 0.225 * w, low + 0.012 * abs(i - 6), -math.cos(a) * 0.235 * w), 4)
        tube(m, col, p, [0.034, 0.036, 0.036, 0.036, 0.028])
    m.blend = 0.006
    for i in range(18):
        a = i * math.tau / 18
        m.sphere(trim, 0.020, T(math.sin(a) * 0.192 * w, 0.575, 0.005 - math.cos(a) * 0.180 * w) @ S(1.7, 0.75, 1.0))


def clips(m, tail=0, tool=False, stoop=0.0, lively=1.0):
    """Standing, walking, talking, waving, working and cheering. +X tips a hanging limb back; a minus lifts it forward."""
    n = 12
    have = {b[0] if isinstance(b, (tuple, list)) else b for b in m.bones}
    tl = lambda f, k=1.0: {"tail%d" % (i + 1): loop(f, n, lambda a, i=i: (sinf(a - i * .1) * 3, sinf(a * k - i * .14) * 11, 0)) for i in range(tail)}
    ears = lambda f: {"ear_l": loop(f, n, lambda a: (0, 0, max(0, sinf(a * 3)) ** 6 * 14)), "ear_r": loop(f, n, lambda a: (0, 0, -max(0, sinf(a * 3 + .3)) ** 6 * 14))}
    ar = (-58, 0, 6) if tool else (-6, 0, 7)
    fr = (-46, 0, 0) if tool else (-24, 0, 0)

    def act(name, f, d, root=None):
        # the wrist keeps a staff upright
        if tool and name not in ("work", "cheer"):
            d["hand_r"] = [(0, (92, 0, 0)), (f, (92, 0, 0))]
        m.action(name, f, {b: v for b, v in d.items() if b in have}, root=root)
    act("idle", 72, {
        "hips": loop(72, n, lambda a: (0, sinf(a) * 2, sinf(a) * 1.6)), "spine": loop(72, n, lambda a: (-stoop * .5 + sinf(a * 2) * 1.5, 0, -sinf(a) * 1.6)), "chest": loop(72, n, lambda a: (-stoop * .5 + sinf(a * 2 + .1) * 2.2, 0, 0)),
        "head": loop(72, n, lambda a: (stoop + sinf(a * 2 + .2) * 2, sinf(a) * 9 * lively, sinf(a + .1) * 3)), "arm_l": loop(72, n, lambda a: (-6 + sinf(a * 2) * 3, 0, -7)), "arm_r": loop(72, n, lambda a: (ar[0] + sinf(a * 2) * 2, 0, ar[2])),
        "fore_l": loop(72, n, lambda a: (-24 + sinf(a * 2 + .1) * 4, 0, 0)), "fore_r": loop(72, n, lambda a: (fr[0] + sinf(a * 2 + .1) * 2, 0, 0)), **tl(72), **ears(72)}, root=loop(72, n, lambda a: (sinf(a) * .006, sinf(a * 2) * .006, 0)))
    c = lambda a: sinf(a + .25)

    def gait(name, f, hip, knee, lean, arm, b):
        d = {}
        for s, p in (("l", 0), ("r", .5)):
            d["leg_" + s] = loop(f, n, lambda a, p=p: (-c(a + p) * hip - 4, 0, 0))
            d["shin_" + s] = loop(f, n, lambda a, p=p: (6 + knee * max(0, -sinf(a + p)) ** 1.2, 0, 0))
            d["foot_" + s] = loop(f, n, lambda a, p=p: (sinf(a + p) * 16 - 4, 0, 0))
            if s == "r" and tool:
                d["arm_r"], d["fore_r"] = loop(f, n, lambda a: (ar[0] + c(a) * 8, 0, 6)), loop(f, n, lambda a: fr)
            else:
                d["arm_" + s] = loop(f, n, lambda a, p=p, z=(-8 if s == "l" else 8): (c(a + p) * arm, 0, z))
                d["fore_" + s] = loop(f, n, lambda a, p=p: (-32 + sinf(a + p) * 14, 0, 0))
        d.update({"hips": loop(f, n, lambda a: (0, -c(a) * hip * .25, sinf(a) * 4)), "spine": loop(f, n, lambda a: (-lean * .5 - stoop * .5, c(a) * hip * .2, -sinf(a) * 3)), "chest": loop(f, n, lambda a: (-lean * .5 - stoop * .5, c(a) * hip * .25, 0)),
                  "head": loop(f, n, lambda a: (lean * .8 + stoop + sinf(a * 2) * 3, 0, 0)), **tl(f)})
        act(name, f, d, root=loop(f, n, lambda a: (0, -abs(c(a)) * b + b * .3, 0)))
    gait("walk", 26, 26, 44, 6, 26, .025)
    gait("run", 16, 42, 80, 18, 46, .05)
    k = lambda *q: [(f, v if isinstance(v, tuple) else (v, 0, 0)) for f, v in q]
    # talking: the free hand tells the story, the jaw goes with it
    act("talk", 60, {"head": loop(60, n, lambda a: (stoop + sinf(a * 3) * 5, sinf(a) * 8, sinf(a * 2) * 6)), "jaw": loop(60, 24, lambda a: (-9 - sinf(a * 8) * 9, 0, 0)), "chest": loop(60, n, lambda a: (-stoop * .5 + sinf(a * 2) * 3, sinf(a) * 7, 0)), "spine": loop(60, n, lambda a: (-stoop * .5, 0, 0)),
                     "arm_l": loop(60, n, lambda a: (-44 - sinf(a * 2) * 20, 0, -12 - sinf(a) * 12)), "fore_l": loop(60, n, lambda a: (-62 + sinf(a * 2 + .2) * 26, 0, 0)), "hand_l": loop(60, n, lambda a: (sinf(a * 2) * 20, 0, 0)),
                     "arm_r": loop(60, n, lambda a: (ar[0] - sinf(a + .5) * 10, 0, ar[2])), "fore_r": loop(60, n, lambda a: (fr[0], 0, 0)), **tl(60, 2.0), **ears(60)}, root=loop(60, n, lambda a: (0, sinf(a * 2) * .010, 0)))
    act("wave", 40, {"arm_l": k((0, (-6, 0, -7)), (7, (-24, 0, -138)), (33, (-24, 0, -138)), (40, (-6, 0, -7))), "fore_l": k((0, -24), (7, (0, 0, -20)), (12, (0, 0, 32)), (17, (0, 0, -20)), (22, (0, 0, 32)), (27, (0, 0, -20)), (33, 0), (40, -24)), "head": k((0, stoop), (8, (stoop + 4, 0, 9)), (32, (stoop + 4, 0, 9)), (40, stoop)), "chest": k((0, 0), (8, (4, 0, 5)), (32, (4, 0, 5)), (40, 0)), "jaw": k((0, 0), (8, -16), (30, -16), (40, 0))}, root=[(0, Z), (8, (0, .015, 0)), (40, Z)])
    act("cheer", 40, {**{q: k((0, (-6, 0, x * 7)), (6, (30, 0, x * 14)), (12, (-164, 0, x * 16)), (20, (-140, 0, x * 26)), (28, (-164, 0, x * 16)), (40, (-6, 0, x * 7))) for q, x in (("arm_l", -1), ("arm_r", 1))}, "fore_l": k((0, -24), (6, -70), (12, -8), (28, -8), (40, -24)), "fore_r": k((0, -24), (6, -70), (12, -8), (28, -8), (40, -24)),
                      "chest": k((0, 0), (6, -14), (12, 14), (28, 12), (40, 0)), "head": k((0, 0), (6, -10), (12, 16), (28, 14), (40, 0)), "jaw": k((0, 0), (12, -26), (28, -24), (40, 0)), "leg_l": k((0, 0), (6, -34), (12, 6), (18, -28), (28, 6), (40, 0)), "leg_r": k((0, 0), (6, -34), (12, 6), (18, -28), (28, 6), (40, 0)), "shin_l": k((0, 6), (6, 62), (12, 10), (18, 52), (28, 10), (40, 6)), "shin_r": k((0, 6), (6, 62), (12, 10), (18, 52), (28, 10), (40, 6))},
        root=[(0, Z), (6, (0, -.07, 0)), (12, (0, .14, 0)), (18, (0, -.05, 0)), (25, (0, .12, 0)), (32, (0, -.03, 0)), (40, Z)])
    act("sad", 60, {"head": loop(60, n, lambda a: (-26 + sinf(a) * 3, sinf(a) * 8, 0)), "chest": loop(60, n, lambda a: (-12 + sinf(a * 2) * 2, 0, 0)), "spine": loop(60, n, lambda a: (-8, 0, 0)), "arm_l": loop(60, n, lambda a: (-14, 0, -2)), "arm_r": loop(60, n, lambda a: (-14, 0, 2)), "ear_l": loop(60, n, lambda a: (0, 0, -34)), "ear_r": loop(60, n, lambda a: (0, 0, 34)), **tl(60, 0.5)}, root=loop(60, n, lambda a: (0, -.012, 0)))
    # working: hammer, hoe or net, up and down
    act("work", 40, {"arm_r": k((0, (-30, 0, 6)), (12, (-150, 0, 10)), (17, (-156, 0, 10)), (22, (-44, 0, 0)), (28, (-40, 0, 0)), (40, (-30, 0, 6))), "fore_r": k((0, -40), (12, -64), (17, -66), (22, -10), (28, -14), (40, -40)), "arm_l": k((0, (-40, 0, 6)), (12, (-50, 0, 4)), (22, (-44, 0, 6)), (40, (-40, 0, 6))), "fore_l": k((0, -30), (22, -20), (40, -30)),
                     "chest": k((0, -10), (12, 10), (17, 12), (22, -22), (28, -20), (40, -10)), "head": k((0, -8), (12, -14), (22, -2), (40, -8)), "hips": k((0, 0), (12, (0, 12, 0)), (22, (0, -10, 0)), (40, 0))}, root=[(0, Z), (12, (0, .01, 0)), (22, (0, -.05, 0)), (28, (0, -.04, 0)), (40, Z)])
    act("fidget", 60, {"head": k((0, stoop), (10, (stoop + 8, 34, 0)), (22, (stoop + 8, 34, 0)), (34, (stoop, -34, 6)), (46, (stoop, -34, 6)), (60, stoop)), "arm_l": k((0, (-6, 0, -7)), (30, (-6, 0, -7)), (36, (-120, 0, 12)), (50, (-120, 0, 12)), (60, (-6, 0, -7))), "fore_l": k((0, -24), (30, -24), (36, -112), (40, -98), (44, -112), (48, -98), (52, -112), (60, -24))})

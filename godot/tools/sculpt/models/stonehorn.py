"""Stonehorn (original design), re-sculpted: a hulking, rock-hided grazer. Huge shoulders, a low heavy head with
one ivory horn, overlapping slate plates down the back. Stage 1 grows moss, stage 2 a ridge of blue crystal."""
import math

from k64blend import Model, T, S, RX, RY, RZ
from quad import absolute, clips, leg_bones, spike, tube, LEGS

HIDE = (0.50, 0.42, 0.36)
HIDE_D = (0.36, 0.30, 0.27)
BELLY = (0.72, 0.60, 0.46)
SLATE = (0.38, 0.41, 0.46)
SLATE_L = (0.52, 0.55, 0.58)
HORN = (0.92, 0.84, 0.66)
HORN_D = (0.62, 0.48, 0.32)
MOSS = (0.34, 0.52, 0.16)
EYE = (1.0, 0.66, 0.12)
DARK = (0.07, 0.05, 0.05)


def build():
    m = Model("stonehorn")
    m.TRIS = 14000
    m.PAINT = 0.004
    m.RAGGED = 0.03
    m.SCALE = 2.0
    m.dense = lambda p: 1 + 0.7 * (p[:, 2] < -0.85)
    m.SKIN = 0.06
    m.surf = {SLATE: "stone", SLATE_L: "stone", HORN: "horn", HORN_D: "horn", MOSS: "fur", "*": "leather"}
    m.force_clay = True
    m.bone("hips", (0, 1.05, 0.55))
    m.bone("chest", (0, 1.15, 0.05), "hips")
    m.bone("neck", (0, 1.18, -0.62), "chest")
    m.bone("head", (0, 1.05, -0.95), "neck")
    m.bone("tail1", (0, 1.12, 0.92), "hips")
    m.bone("tail2", (0, 0.92, 1.14), "tail1")
    F = ((0.42, 0.98, -0.42), (0.50, 0.55, -0.40), (0.50, 0.16, -0.44))
    B = ((0.32, 0.92, 0.62), (0.40, 0.55, 0.56), (0.40, 0.18, 0.68))
    leg_bones(m, F, B)

    absolute(m, "chest")
    m.blend = 0.16
    m.sphere(HIDE, 0.62, T(0, 1.12, -0.22) @ S(0.98, 0.92, 1.0))
    m.sphere(HIDE, 0.42, T(0, 1.50, -0.28) @ S(1.05, 0.62, 1.0))
    m.sphere(BELLY, 0.45, T(0, 0.80, -0.05) @ S(0.95, 0.62, 1.25))
    absolute(m, "hips")
    m.sphere(HIDE, 0.50, T(0, 1.02, 0.52) @ S(0.96, 0.88, 1.05))
    # slate plates, overlapping backwards
    for i in range(6):
        t = i / 5
        z = -0.62 + t * 1.42
        top = 1.76 - 0.10 * abs(i - 1) - 0.30 * t * t
        absolute(m, "chest" if i < 4 else "hips")
        m.blend = 0.02
        w = 0.44 - 0.17 * t
        m.sphere(SLATE if i % 2 else SLATE_L, 1.0, T(0, top - 0.05, z) @ RX(0.36) @ S(w, 0.115, 0.25))
        for sx in (-1, 1):
            m.sphere(SLATE_L if i % 2 else SLATE, 1.0, T(sx * w * 0.92, top - 0.20, z + 0.05) @ RZ(-sx * 0.75) @ RX(0.32) @ S(0.24, 0.085, 0.21))
        absolute(m, "chest" if i < 4 else "hips", 1)
        m.blend = 0.05
        for k, (x, dz) in enumerate(((-0.22, 0.02), (0.1, -0.04), (0.27, 0.05))):
            m.sphere(MOSS, 0.12, T(x * (1 - t * .3), top + 0.05 - abs(x) * 0.18, z + dz) @ S(1.2, 0.42, 1.0))
        if i in (1, 2, 3, 4):
            absolute(m, "chest" if i < 4 else "hips", 2)
            m.force_clay = False
            for dx, h, r in ((0, 0.52 - 0.05 * i, 0.10), (-0.13, 0.30, 0.065), (0.14, 0.34, 0.07)):
                m.cyl((0.45, 0.72, 1.0), r, 0.0, h, T(dx, top, z) @ RZ(-dx * 2.4) @ RX(0.25), segs=3, smooth=False)
            m.force_clay = True
    m.cur_stage = 0

    absolute(m, "neck")
    m.blend = 0.12
    m.sphere(HIDE, 0.40, T(0, 1.14, -0.72) @ S(0.95, 0.95, 0.9))
    absolute(m, "head")
    m.blend = 0.08
    m.sphere(HIDE, 0.33, T(0, 1.04, -1.04) @ S(0.95, 0.88, 1.05))
    m.sphere(HIDE, 0.24, T(0, 0.90, -1.32) @ S(1.0, 0.82, 1.05))
    m.sphere(BELLY, 0.20, T(0, 0.79, -1.32) @ S(1.02, 0.62, 1.15))
    m.blend = 0.02
    m.sphere(HIDE_D, 0.17, T(0, 0.845, -1.36) @ S(1.22, 0.09, 1.2))     # mouth line
    m.blend = 0.03
    m.sphere(SLATE, 0.24, T(0, 1.30, -1.0) @ RX(0.25) @ S(1.05, 0.42, 1.1))  # skull plate
    # horn with growth rings
    pts = [(0, 1.06, -1.44), (0, 1.17, -1.62), (0, 1.36, -1.77), (0, 1.60, -1.84), (0, 1.84, -1.82)]
    tube(m, HORN, pts, [0.165, 0.138, 0.102, 0.06, 0.012])
    m.blend = 0.012
    m.sphere(HORN_D, 0.195, T(0, 1.055, -1.43) @ RX(-0.95) @ S(1, 0.33, 1))
    m.sphere(HORN_D, 0.150, T(0, 1.165, -1.60) @ RX(-0.75) @ S(1, 0.12, 1))
    m.sphere(HORN_D, 0.118, T(0, 1.31, -1.735) @ RX(-0.5) @ S(1, 0.12, 1))
    for sx in (-1, 1):
        m.blend = 0.05
        m.sphere(SLATE, 0.14, T(sx * 0.20, 1.205, -1.20) @ RZ(-sx * 0.35) @ RY(sx * 0.35) @ S(1.05, 0.38, 0.75))   # heavy brow
        m.sphere(HIDE, 0.10, T(sx * 0.21, 0.98, -1.22))
        m.blend = 0.015
        m.sphere(HIDE_D, 0.036, T(sx * 0.10, 0.955, -1.545) @ S(1, 0.7, 0.6))   # nostril
        spike(m, HORN, (sx * 0.20, 0.82, -1.36), (sx * 0.33, 1.00, -1.52), 0.045, bend=(sx * 0.05, -0.05, 0))   # tusk
        m.blend = 0.03
        m.sphere(HIDE, 0.14, T(sx * 0.36, 1.27, -0.88) @ RZ(-sx * 0.9) @ RY(sx * 0.4) @ S(0.42, 1.1, 0.75))     # ear
        m.sphere(BELLY, 0.09, T(sx * 0.385, 1.275, -0.935) @ RZ(-sx * 0.9) @ RY(sx * 0.4) @ S(0.3, 1.05, 0.55))
        e = T(sx * 0.238, 1.112, -1.250) @ RY(-sx * 0.75)
        m.blend = 0.01
        m.sphere(HIDE_D, 0.082, e @ T(0, 0, 0.022) @ S(1.1, 0.95, 0.62))
        m.eye(e, 0.066, 0.062, EYE, iris_r=0.72, pupil=(0.40, 0.46), white=(0.93, 0.88, 0.78), depth=0.85, lid=0.45)

    for n in LEGS:
        sx = -1 if n[1] == "l" else 1
        f = n[0] == "f"
        a, b, c = [(sx * q[0], q[1], q[2]) for q in (F if f else B)]
        absolute(m, "leg_" + n)
        m.blend = 0.10
        m.seg(HIDE, a, b, 0.27 if f else 0.27, 0.17)
        m.sphere(HIDE, 0.30 if f else 0.32, T(a[0] * 0.96, a[1] + 0.02, a[2]) @ S(0.75, 1.1, 1))
        m.blend = 0.03
        if f:
            m.sphere(SLATE, 0.24, T(sx * 0.60, 1.12, -0.42) @ RZ(-sx * 1.15) @ S(1.1, 0.34, 1.05))   # shoulder boulder
            m.sphere(SLATE_L, 0.16, T(sx * 0.66, 0.90, -0.44) @ RZ(-sx * 1.3) @ S(1.0, 0.36, 1.05))
        absolute(m, "shin_" + n)
        m.blend = 0.05
        m.sphere(HIDE, 0.175, T(*b))
        m.seg(HIDE_D, b, c, 0.165, 0.175)
        m.blend = 0.02
        m.sphere(SLATE, 0.13, T(b[0], b[1] + 0.01, b[2] - (0.13 if f else 0.10)) @ S(0.95, 1.05, 0.5))
        absolute(m, "foot_" + n)
        m.blend = 0.05
        m.sphere(HIDE_D, 0.215, T(c[0], 0.13, c[2] - 0.03) @ S(1.0, 0.68, 1.05))
        m.blend = 0.012
        for t in (-1, 0, 1):
            m.sphere(HORN_D, 0.078, T(c[0] + t * 0.115, 0.072, c[2] - 0.205 + abs(t) * 0.045) @ S(0.95, 0.95, 0.9))
    absolute(m, "tail1")
    m.blend = 0.04
    m.seg(HIDE, (0, 1.16, 0.92), (0, 0.92, 1.14), 0.105, 0.062)
    absolute(m, "tail2")
    m.seg(HIDE, (0, 0.92, 1.14), (0, 0.66, 1.20), 0.062, 0.05)
    m.sphere(SLATE, 0.115, T(0, 0.60, 1.21) @ S(1, 1.2, 1))
    clips(m, ("tail1", "tail2"), stride=20, run_stride=34, bob=0.03, run_bob=0.07, heavy=True)
    return m

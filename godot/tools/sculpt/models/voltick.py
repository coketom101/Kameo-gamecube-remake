"""Voltick (original design): a beetle that lives on the city's lightning rods and stores what it drinks. When the glass of its
belly shines, touching it is a bad idea."""
import math

from k64blend import Model, T, S, RX, RY, RZ, loop, sinf, cosf
from quad import absolute, clips, leg_bones, spike, tube, bez, LEGS

SHELL = (0.16, 0.24, 0.40)
SHELL_L = (0.30, 0.46, 0.62)
GOLD = (0.78, 0.58, 0.24)
LEGC = (0.13, 0.13, 0.20)
BELLY = (0.45, 0.42, 0.44)
VOLT = (0.55, 0.92, 1.0)
VOLT_Y = (1.0, 0.92, 0.45)
EYE = (0.95, 0.75, 0.25)


def build():
    m = Model("voltick").glows(VOLT, VOLT_Y)
    m.TRIS, m.PAINT, m.RAGGED, m.SCALE, m.SKIN = 10500, 0.003, 0.006, 1.0, 0.03
    m.surf = {SHELL: "wet", SHELL_L: "wet", GOLD: "metal", LEGC: "horn", "*": "skin"}
    m.force_clay = True
    m.bone("hips", (0, 0.42, 0.22))
    m.bone("chest", (0, 0.42, -0.10), "hips")
    m.bone("neck", (0, 0.42, -0.30), "chest")
    m.bone("head", (0, 0.42, -0.38), "neck")
    m.bone("jaw", (0, 0.34, -0.52), "head")
    F = ((0.17, 0.38, -0.20), (0.42, 0.46, -0.34), (0.56, 0.12, -0.48))
    B = ((0.18, 0.38, 0.14), (0.44, 0.48, 0.32), (0.56, 0.12, 0.52))
    leg_bones(m, F, B)
    for s, sx in (("l", -1), ("r", 1)):
        m.bone("leg_m" + s, (sx * 0.18, 0.38, -0.03), "chest")
        m.bone("shin_m" + s, (sx * 0.47, 0.48, -0.02), "leg_m" + s)
        m.bone("shell_" + s, (sx * 0.05, 0.66, -0.12), "hips")
    absolute(m, "hips")
    m.blend = 0.05
    m.sphere(BELLY, 0.25, T(0, 0.40, 0.24) @ S(1.0, 0.72, 1.35))
    absolute(m, "chest")
    m.sphere(SHELL, 0.235, T(0, 0.46, -0.16) @ S(1.08, 0.82, 0.72))
    m.blend = 0.01
    for i in range(9):
        a = (i - 4) * 0.36
        m.sphere(GOLD, 0.030, T(math.sin(a) * 0.235, 0.47 + math.cos(a) * 0.170, -0.065))
    for s, sx in (("l", -1), ("r", 1)):  # wing cases, with ribs of gold
        absolute(m, "shell_" + s)
        m.blend = 0.03
        m.sphere(SHELL, 0.30, T(sx * 0.115, 0.47, 0.26) @ RZ(-sx * 0.12) @ S(0.80, 0.82, 1.38))
        m.blend = 0.008
        for k in range(3):
            pts = []
            for i in range(8):
                t = i / 7
                a = 0.30 + k * 0.48
                w = math.sin(math.pi * (0.12 + 0.80 * t)) ** 0.6
                pts.append((sx * (0.115 + math.sin(a) * 0.245 * w), 0.47 + math.cos(a) * 0.252 * w, -0.12 + t * 0.76))
            tube(m, GOLD if k == 1 else SHELL_L, pts, [0.012] * 8)
        for k in range(4):
            m.sphere(SHELL_L, 0.030, T(sx * (0.20 + 0.03 * math.sin(k)), 0.655 - 0.012 * k * k, 0.02 + k * 0.15) @ S(1, 0.5, 1.2))
    absolute(m, "head")
    m.blend = 0.03
    m.sphere(SHELL_L, 0.155, T(0, 0.43, -0.42) @ S(1.10, 0.86, 0.90))
    m.blend = 0.015
    # a forked horn, bent like a tuning fork
    tube(m, GOLD, bez((0, 0.52, -0.47), (0, 0.66, -0.60), (0, 0.80, -0.62), 6), [0.050, 0.045, 0.040, 0.036, 0.034, 0.034, 0.034])
    for sx in (-1, 1):
        tube(m, GOLD, bez((0, 0.79, -0.62), (sx * 0.17, 0.80, -0.64), (sx * 0.12, 1.05, -0.66), 7), [0.034, 0.032, 0.030, 0.028, 0.026, 0.023, 0.020, 0.012])
        m.blend = 0.02
        spike(m, LEGC, (sx * 0.07, 0.36, -0.52), (sx * 0.055, 0.31, -0.70), 0.034, n=5, bend=(sx * 0.07, 0, 0))   # jaws
        tube(m, LEGC, bez((sx * 0.09, 0.50, -0.50), (sx * 0.22, 0.66, -0.64), (sx * 0.34, 0.60, -0.84), 6), [0.014, 0.012, 0.011, 0.010, 0.010, 0.012, 0.018])
        m.blend = 0.006
        m.eye(T(sx * 0.115, 0.455, -0.515) @ RY(-sx * 0.70), 0.060, 0.056, EYE, iris_r=0.95, pupil=(0.34, 0.6), white=(1.0, 0.86, 0.5), depth=0.9, lid=0.25)
    for n in LEGS + ("ml", "mr"):
        sx = -1 if n[1] == "l" else 1
        a, b, c = ((sx * 0.18, 0.38, -0.03), (sx * 0.47, 0.48, -0.02), (sx * 0.64, 0.12, -0.02)) if n[0] == "m" else [(sx * q[0], q[1], q[2]) for q in (F if n[0] == "f" else B)]
        absolute(m, "leg_" + n)
        m.blend = 0.02
        m.limb(LEGC, a, b, 0.050, 0.038)
        m.sphere(GOLD, 0.044, T(*b))
        absolute(m, "shin_" + n)
        m.limb(SHELL_L, b, c, 0.042, 0.026)
        spike(m, LEGC, c, (c[0] + sx * 0.03, 0.005, c[2]), 0.026, n=3)
        spike(m, LEGC, tuple((b[k] + c[k]) / 2 for k in range(3)), tuple((b[k] + c[k]) / 2 + (sx * 0.09, 0.05, 0)[k] for k in range(3)), 0.020, n=3)
    m.force_clay = False  # the charge it carries
    absolute(m, "hips")
    for i in range(4):
        m.sphere(VOLT, 0.090 - 0.010 * abs(i - 1), T(0, 0.655 - 0.022 * (i - 1) ** 2, 0.06 + i * 0.145) @ S(0.50, 0.60, 0.95), segs=10, rings=7)
        for sx in (-1, 1):
            m.sphere(VOLT, 0.060, T(sx * 0.235, 0.335, 0.06 + i * 0.12) @ S(0.40, 0.55, 0.9), segs=8, rings=6)
    absolute(m, "head")
    for sx in (-1, 1):
        m.sphere(VOLT_Y, 0.034, T(sx * 0.12, 1.07, -0.66), segs=9, rings=6)
    m.force_clay = True
    clips(m, (), stride=16, run_stride=24, bob=0.02, run_bob=0.03, jaw="jaw")
    n = 12
    for name, (f, keys, root) in m.actions.items():  # spider-like steps: every other leg together
        go = name in ("walk", "run", "charge")
        amp = {"walk": 16, "run": 26, "charge": 26}.get(name, 0)
        for i, l in enumerate(("fl", "mr", "bl", "fr", "ml", "br")):
            ph, sx = (0 if i < 3 else 0.5), -1 if l[1] == "l" else 1
            if go or name == "idle":
                keys["leg_" + l] = loop(f, n, lambda a, ph=ph, sx=sx: (0, sx * cosf(a + ph) * amp, sx * max(0, -sinf(a + ph)) * amp * 1.1))
                keys["shin_" + l] = loop(f, n, lambda a, ph=ph, sx=sx: (0, 0, -sx * max(0, -sinf(a + ph)) * amp * 0.8))
                keys.pop("foot_" + l, None)
            else:
                for k in ("leg_", "shin_", "foot_"):
                    keys.pop(k + l, None)
    z = (0, 0, 0)
    fr = m.actions["idle"][0]
    m.actions["idle"][1].update({"shell_l": loop(fr, n, lambda a: (0, 0, -2 - 2 * sinf(a * 2))), "shell_r": loop(fr, n, lambda a: (0, 0, 2 + 2 * sinf(a * 2)))})
    f, keys, root = m.actions["special"]   # opens its shell and lets go of the charge
    keys.update({"shell_l": [(0, z), (5, (20, -24, 38)), (14, (20, -24, 34)), (18, z)], "shell_r": [(0, z), (5, (20, 24, -38)), (14, (20, 24, -34)), (18, z)]})
    m.action("stun", 40, {"hips": loop(40, n, lambda a: (0, 0, sinf(a) * 5)), "head": loop(40, n, lambda a: (14, sinf(a) * 14, sinf(a) * 10)), **{"leg_" + l: loop(40, n, lambda a, s=(1 if l[1] == "l" else -1): (0, 0, s * -16)) for l in LEGS + ("ml", "mr")}}, root=loop(40, n, lambda a: (0, -0.12, 0)))
    return m

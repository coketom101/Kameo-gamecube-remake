"""Gives every model its clips: python3 godot/tools/motion/build.py [names]   (needs bpy only for the hand-written poses)
Free animations (src/README.md) are fitted to our skeletons; what no free clip offers comes from the poses in tools/sculpt.
Only the animations inside assets/models/<name>.glb change. The speed of the ground under the feet goes to scripts/pace.gd."""
import importlib.util
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GODOT = os.path.dirname(os.path.dirname(HERE))
SCULPT = os.path.join(GODOT, "tools", "sculpt")
sys.path[:0] = [HERE, SCULPT]
from motion import *  # noqa: E402,F403
import motion  # noqa: E402

LOOPS = {"idle", "walk", "run", "back", "left", "right", "fall", "glide", "swim", "climb", "charge", "stun", "dead", "talk", "work", "sad", "stand", "sit", "sneak"}
ON_SPOT = {"idle", "attack", "attack2", "attack3", "special", "roar", "eat", "hurt", "fidget", "stun", "talk", "work", "sad", "stand", "cast", "throw", "cheer", "wave", "land"}
FEET2, FEET4 = ("foot_l", "foot_r"), ("foot_fl", "foot_fr", "foot_bl", "foot_br")
HANDS = ("hand_l", "hand_r")


def poses(name):
    import sculpt  # noqa: F401
    path = os.path.join(SCULPT, "models", name + ".py")
    spec = importlib.util.spec_from_file_location("m_" + name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.build().actions


# ---- who moves like whom ----
FOX = dict(src="fox", walk=1.15, run=1.35)
WOLF = dict(src="wolf", walk=1.15, run=1.35)
LIZARD = dict(src="wolf", walk=1.3, run=1.3, body=0.6, low=True)
STAG = dict(src="stag", walk=1.1, run=1.3)
RHINO = dict(src="triceratops", walk=1.25, run=1.35)
FOUR = {"auroramane": FOX, "blazecrest": FOX, "dustscale": LIZARD, "briardrake": LIZARD, "stormfin": LIZARD,
        "forgefang": WOLF, "grovehorn": RHINO, "bastionback": RHINO}
FOLK = ("olm", "tansy", "grumble", "nib", "pearl")
GOLEM = ("prismgolem", "thornguard", "stillstone", "stonehorn", "magmaback", "frostmaw", "karstback")
FIGHTER = ("emberclaw", "tidefin", "clingtail", "galecrest", "burrowfang", "thornroot", "stormtail")  # creatures built like people


def hero(sk, old):
    A, K = "adventurer", "kaykit_medium"
    t = lambda src, clip, **k: two(sk, src, clip, **k)
    hit = lambda c, at, share: aimed(c, HANDS, at, share)
    ats = {n: strike(old[n], HANDS) for n in ("attack", "attack2", "attack3", "throw")}
    c = {
        "idle": t(A, "Idle_Neutral", loop=True), "walk": t(A, "Walk", loop=True), "run": stride(t(K, "Running_A", loop=True, arms=12), 1.12),
        "back": t(A, "Run_Back", loop=True), "left": t(K, "Running_Strafe_Left", loop=True, arms=10), "right": t(K, "Running_Strafe_Right", loop=True, arms=10),
        "sneak": t(K, "Sneaking", loop=True, arms=8),
        "jump": t(K, "Jump_Start", a=0.35, b=1.0), "fall": t(K, "Jump_Idle", loop=True, ground=False), "land": t(K, "Jump_Land"),
        "dodge": t(A, "Roll", a=0.06, b=0.9), "dodge_left": t(K, "Dodge_Left"), "dodge_right": t(K, "Dodge_Right"), "dodge_back": t(K, "Dodge_Backward"),
        "attack": hit(t(A, "Punch_Right"), ats["attack"], 0.8), "attack2": hit(t(A, "Punch_Left"), ats["attack2"], 0.8), "attack3": hit(t(K, "Melee_2H_Attack_Spin", arms=8), ats["attack3"], 0.62),
        "attack_2": hit(t(K, "Ranged_Magic_Shoot", arms=8), ats["attack"], 0.9), "attack2_2": hit(t(K, "Melee_Unarmed_Attack_Kick", arms=8), ats["attack2"], 0.9),
        "throw": hit(t(K, "Throw", arms=8), ats["throw"], 0.75), "cast": t(K, "Ranged_Magic_Raise", arms=8), "special": t(K, "Ranged_Magic_Spellcasting_Long", a=0, b=0.55, arms=8), "roar": t(K, "Ranged_Magic_Summon", a=0.1, b=0.75, arms=8),
        "hurt": t(A, "HitRecieve"), "hurt_2": t(A, "HitRecieve_2"), "hurt_3": t(K, "Hit_B", arms=8), "death": t(A, "Death"), "getup": t(K, "Lie_StandUp", arms=8),
        "cheer": t(K, "Cheering"), "wave": t(A, "Wave"), "take": t(K, "PickUp", arms=8), "use": t(A, "Interact"),
        "fidget_2": t(K, "Idle_B", arms=10), "fidget_3": t(A, "Wave"), "sit": t(K, "Sit_Floor_Idle", loop=True, arms=8),
    }
    return c


def folk(sk, old):
    A, K = "adventurer", "kaykit_medium"
    t = lambda src, clip, **k: two(sk, src, clip, **{"arms": 0, **k})
    return {"idle": t(A, "Idle_Neutral", loop=True), "walk": t(A, "Walk", loop=True), "run": t(K, "Running_A", loop=True), "wave": t(A, "Wave"), "wave_2": t(K, "Waving"), "cheer": t(K, "Cheering"), "cheer_2": t(A, "Punch_Right"),
            "fidget_2": t(K, "Idle_B", loop=False), "use": t(K, "Use_Item"), "sit": t(K, "Sit_Floor_Idle", loop=True)}


def golem(sk, old):
    L = "kaykit_large"
    t = lambda clip, **k: two(sk, L, clip, **k)
    hit = lambda c, n, share: aimed(c, HANDS, strike(old[n], HANDS), share)
    return {"idle": t("Idle_A", loop=True), "walk": t("Walking_A", loop=True), "run": t("Running_A", loop=True), "charge": stride(t("Running_A", loop=True).speed(1.25), 1.15), "attack": hit(t("Melee_2H_Slam"), "attack", 0.8), "attack2": hit(t("Melee_1H_Slash"), "attack2", 0.9),
            "attack_2": hit(t("Melee_Unarmed_Smash"), "attack", 0.62), "attack2_2": hit(t("Melee_Unarmed_Punch"), "attack2", 0.95), "hurt": t("Hit_A"), "roar": t("Flexing", a=0.05, b=0.6), "fidget_2": t("Idle_B", a=0, b=0.6), "death": t("Death_A")}


def fighter(sk, old):
    A, K = "adventurer", "kaykit_medium"
    t = lambda src, clip, **k: two(sk, src, clip, **{"legs": -6 if src == A else 0, "arms": -6 if src == A else 4, **k})
    ats = {n: strike(old[n], HANDS) for n in ("attack", "attack2")}
    hit = lambda c, n, share: aimed(c, HANDS, ats[n], share)
    return {"idle": t(A, "Idle_Neutral", loop=True), "walk": t(A, "Walk", loop=True), "run": stride(t(K, "Running_A", loop=True, arms=10), 1.15), "charge": stride(t(K, "Running_A", loop=True, arms=10).speed(1.25), 1.2),
            "attack": hit(t(A, "Punch_Right"), "attack", 0.8), "attack_2": hit(t(A, "Punch_Left"), "attack", 0.8), "attack2": hit(t(K, "Melee_Unarmed_Attack_Kick", arms=8), "attack2", 0.9), "attack2_2": hit(t(K, "Melee_2H_Attack_Spin", arms=8), "attack2", 0.62),
            "jump": t(K, "Jump_Start", a=0.35, b=1.0), "fall": t(K, "Jump_Idle", loop=True, ground=False), "land": t(K, "Jump_Land"), "dodge": t(A, "Roll", a=0.06, b=0.9),
            "special": t(K, "Ranged_Magic_Spellcasting_Long", a=0, b=0.55, arms=8), "roar": t(K, "Ranged_Magic_Summon", a=0.1, b=0.75, arms=8), "throw": t(K, "Throw", arms=8), "cheer": t(K, "Cheering"),
            "hurt": t(A, "HitRecieve"), "hurt_2": t(A, "HitRecieve_2"), "death": t(A, "Death"), "fidget_2": t(K, "Idle_B", arms=8)}


def beast(sk, old, src, walk, run, body=0.8, low=False):
    tri = src == "triceratops"
    t = lambda clip, **k: four(sk, src, clip, **{"body": body, **k})
    ats = {n: strike(old[n], ("head",)) for n in ("attack", "attack2")}
    c = {"walk": t("Walk", loop=True, stride=walk).speed(2.2 if tri else 1.0), "run": t("Run" if tri else "Gallop", loop=True, stride=run), "idle": t("Idle", loop=True, head=0.6)}
    c["charge"] = t("Run" if tri else "Gallop", loop=True, stride=run * 1.1).speed(1.15)
    for i in [sk.at[b] for b in ("neck",) if b in sk]:
        c["charge"].r[:, i] = qmul(axis((1.0, 0, 0), 22), c["charge"].r[:, i])  # head down
    if tri:
        c["attack"] = aimed(t("Attack"), ("head",), ats["attack"], 1.0)
        c["jump"], c["land"] = t("Jump", a=0.12, b=0.42), t("Jump", a=0.62, b=0.95)
        c["death"] = t("Death")
        return c
    A = {"stag": ("Attack_Headbutt", "Attack_Kick")}.get(src, ("Attack", "Attack"))
    c["attack"] = aimed(t(A[0]), ("head",), ats["attack"], 0.85)
    if src == "stag":
        c["attack_2"] = aimed(t(A[1]), ("foot_bl", "foot_br"), ats["attack"], 0.95)
    c["hurt"], c["hurt_2"] = t("Idle_HitReact_Left"), t("Idle_HitReact_Right")
    j = "Jump_toIdle" if src == "stag" else "Jump_ToIdle"
    c["jump"], c["land"] = t("Gallop_Jump", a=0.05, b=0.45), t(j, a=0.45, b=1.0)
    c["fidget_2"], c["fidget_3"] = t("Idle_2"), t("Idle_Headlow" if src == "stag" else "Idle_2_HeadLow")
    c["eat_2"] = t("Eating", a=0.0, b=0.25 if src == "stag" else 0.7)
    c["death"] = t("Death", body=1.0, head=1.0, bob=1.3)
    return c


STAFF = {"olm": (), "pearl": ()}  # who leans on something, and when they do not


HOLD = {"olm": 66, "pearl": 66, "tansy": 62, "grumble": 58}  # right hands closed round a tool
FIST = qmul(axis(np.array([0, 1.0, 0]), np.array([38.0])), axis(np.array([1.0, 0, 0]), np.array([-90.0])))  # knuckles ahead, thumb up


def upright(c, idle, side):
    """The arm that holds a staff stays forward and the wrist keeps the staff upright, whatever the body does."""
    sk = c.sk
    sway = 0.25
    for b in ("arm_", "fore_"):
        i = sk.at[b + side]
        r = c.r[:, i] * np.sign((c.r[:, i] * idle.r[:1, i]).sum(-1, keepdims=True) + 1e-9)
        c.r[:, i] = unit(idle.r[:1, i] * (1 - sway) + r * sway)
    R, _ = c.fk()
    c.r[:, sk.at["hand_" + side]] = qmul(qinv(R[:, sk.at["fore_" + side]]), np.repeat(FIST, len(R), 0))


def step(c, high):
    """Lifts the feet of short bird legs, drawn up into the feathers, while they swing forward."""
    sk = c.sk
    _, P = c.fk()
    for l in ("l", "r"):
        z = P[:, sk.at["foot_" + l], 2]
        v = np.gradient(np.concatenate([z[-3:-1], z, z[1:3]]))[2:-2]
        c.t[:, sk.at["leg_" + l], 1] += high * np.clip(v / np.abs(v).max(), 0, 1) ** 0.7


def recoil(sk, old):
    """A second way to take a hit and a second idle for those that no free skeleton fits, made from their own first ones."""
    c = {}
    for a, b in (("hurt", "hurt_2"), ("fidget", "fidget_2"), ("attack", "attack_2")):
        if a in old and b not in old:
            c[b] = mirror(old[a])
    return c


def mirror(c):
    """The same move to the other side."""
    sk, d = c.sk, c.copy()
    for i, n in enumerate(sk.names):
        base, u, s = n.rpartition("_")
        m = {"l": "r", "r": "l", "fl": "fr", "fr": "fl", "bl": "br", "br": "bl", "ml": "mr", "mr": "ml"}.get(s, s)
        k = sk.at.get(base + u + m, i)
        d.r[:, i] = c.r[:, k] * (1, -1, -1, 1)
        d.t[:, i] = sk.t[i] + (c.t[:, k] - sk.t[k]) * (-1, 1, 1)
    return d


FIRST = {"fenna", "olm", "tansy", "grumble", "nib", "pearl"}  # remade since: their hand-written poses belong to the skeleton of the first model
CURL = {"run": 48, "charge": 55, "attack": 55, "attack2": 55, "attack3": 40, "climb": 45, "back": 40, "left": 45, "right": 45, "dodge": 40, "walk": 14, "idle": 10, "throw": 30, "fall": 6, "glide": 0, "swim": 0, "cast": 0, "special": 0, "roar": 6, "wave": 0, "cheer": 45}


def clips(name, sk, acts):
    old = {}
    new_sk = sk
    if name.split("_")[0] in FIRST:
        d = np.load(os.path.join(HERE, "src", name.split("_")[0] + "_first.npz"))
        sk = Skeleton([str(x) for x in d["names"]], d["parents"].tolist(), d["t"], unit(d["r"].astype(float)))
    for n, (f, keys, root) in acts.items():
        old[n] = written(sk, f, keys, root, n in LOOPS or n == "jump")
        if n in ON_SPOT and name not in ("voltick", "bramblemaw"):
            plant(old[n])
    if new_sk is not sk:
        sk = new_sk
        old = {n: two(sk, Source.of(c), "", loop=n in LOOPS, ground=n not in ("swim", "climb", "glide", "fall", "jump")) for n, c in old.items()}
    if name.startswith("fenna"):
        new = hero(sk, old)
    elif name in FOLK:
        new = folk(sk, old)
    elif name in GOLEM:
        new = golem(sk, old)
    elif name in FIGHTER:
        new = fighter(sk, old)
    elif name in FOUR:
        new = beast(sk, old, **FOUR[name])
    else:
        new = {}
    if name in GOLEM:
        for n in new:
            above(new[n], 0.42 * sk.P0[sk.at["hand_l"], 1])
    like = {"back": "run", "left": "run", "right": "run", "sneak": "walk", "death": "hurt", "sit": "idle", "getup": "land", "take": "idle", "use": "idle", "wave": "idle"}
    for n, c in new.items():
        w = old.get(n) or old.get(n.rpartition("_")[0]) or old.get(like.get(n, "idle"))
        borrow(c, w, n in LOOPS)
        if n not in LOOPS and n not in ("jump", "land", "death", "getup") and not n.startswith("dodge"):
            c.eased(new.get("idle") or old["idle"])
    out = {**old, **new}
    if name in STAFF:
        for n, c in out.items():
            if n not in STAFF[name]:
                upright(c, old["idle"], "r")
            else:  # the staff lies in the fist, not along the fingers as on the first model
                i = c.sk.at["hand_r"]
                c.r[:, i] = qmul(c.r[:, i], np.repeat(axis(np.array([1.0, 0, 0]), np.array([-90.0])), len(c.r), 0))
    if name in ("burrowfang", "karstback"):
        out["charge"] = old["charge"]  # digging, and rolled up in the shell
    if name == "galecrest":  # wings carry it, no free clip does
        for n in ("jump", "fall"):
            out[n] = old[n]
    out.update(recoil(sk, out))
    for n, c in out.items():
        fingers(c, CURL.get(n, CURL.get(n.rpartition("_")[0], 14)), HOLD.get(name))
    return out


def main(names):
    path = os.path.join(GODOT, "scripts", "pace.gd")
    pace_ = {}
    if os.path.exists(path):
        pace_ = json.loads(re.search(r":= (\{.*\})", open(path).read(), re.S).group(1))
    for name in names or sorted(f[:-4] for f in os.listdir(os.path.join(GODOT, "assets", "models")) if f.endswith(".glb")):
        sk = Glb(os.path.join(GODOT, "assets", "models", name + ".glb"))
        c = clips(name, sk, poses(name.split("_")[0] if name.startswith("fenna") else name))
        feet = [f for f in FEET2 + FEET4 if f in sk] or [f for f in ("shin_l", "shin_r") if f in sk]
        p = {n: round(motion.pace(sk, c[n], feet), 2) for n in ("walk", "run", "charge", "back", "sneak") if n in c and feet}
        for n, s in (("left", 0), ("right", 0)):
            if n in c:
                p[n] = round(motion.pace(sk, c[n], feet, 0), 2)
        if not name.startswith("fenna_"):  # her outfits walk as she does
            pace_[name] = p
        sk.save(c)
        print(name, len(c), p, flush=True)
    body = ",\n\t".join("%s: %s" % (json.dumps(k), json.dumps(v)) for k, v in sorted(pace_.items()))
    open(path, "w").write("class_name Pace\n## Written by tools/motion/build.py: metres a second the ground passes under the feet at normal clip speed.\nconst P := {\n\t%s}\n" % body)


main(sys.argv[1:])

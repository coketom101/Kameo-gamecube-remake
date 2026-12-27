"""The figures: which targets of the free body, how much of each."""


def both(names):
    """A target for the left side and the same for the right."""
    out = {}
    for k, v in names.items():
        d, _, n = k.rpartition("/")
        out[d + "/l-" + n] = v
        out[d + "/r-" + n] = v
    return out


M = "macrodetails/"
FENNA = {
    M + "caucasian-female-young": 0.75, M + "asian-female-young": 0.25,
    M + "universal-female-young-averagemuscle-averageweight": 0.45, M + "universal-female-young-averagemuscle-minweight": 0.55,
    M + "proportions/female-young-averagemuscle-averageweight-idealproportions": 0.5, M + "proportions/female-young-averagemuscle-minweight-idealproportions": 0.4,
    "head/head-oval": 0.3, "head/head-fat-incr": 0.35, "head/head-scale-vert-decr": 0.35, "head/head-age-decr": 1.0, "forehead/forehead-scale-vert-incr": 0.2,
    "chin/chin-width-decr": 0.55, "chin/chin-height-decr": 0.6, "hip/hip-scale-horiz-decr": 0.5, "breast/breast-point-decr": 1.0, "mouth/mouth-trans-up": 0.3, "mouth/mouth-lowerlip-middle-up": 0.0, "chin/chin-jaw-drop-decr": 0.4, "chin/chin-prominent-decr": 0.1, "chin/chin-triangle": 0.15, "chin/chin-bones-decr": 0.5,
    "nose/nose-scale-vert-decr": 0.5, "nose/nose-scale-horiz-decr": 0.6, "nose/nose-point-up": 0.5, "nose/nose-curve-concave": 0.55, "nose/nose-volume-decr": 0.4, "nose/nose-width2-decr": 0.4, "nose/nose-flaring-decr": 0.4,
    "mouth/mouth-scale-horiz-decr": 0.35, "mouth/mouth-angles-up": 0.75, "expression/units/caucasian/mouth-compression": 0.3, "mouth/mouth-upperlip-volume-incr": 0.3, "mouth/mouth-lowerlip-volume-incr": 0.35, "mouth/mouth-cupidsbow-incr": 0.4,
    "eyebrows/eyebrows-trans-up": 0.4, "neck/neck-scale-horiz-decr": 0.3,
    **both({"eyes/eye-scale-incr": 1.0, "eyes/eye-height2-incr": 1.0, "eyes/eye-height1-incr": 0.8, "eyes/eye-height3-incr": 0.8, "eyes/eye-corner1-down": 0.1, "eyes/eye-corner2-up": 0.5, "eyes/eye-bag-decr": 0.8, "eyes/eye-trans-down": 0.5, "eyes/eye-trans-out": 0.35,
            "ears/ear-shape-pointed": 1.0, "ears/ear-scale-vert-incr": 0.5, "ears/ear-wing-incr": 0.4, "ears/ear-rot-backward": 0.5,
            "cheek/cheek-volume-incr": 0.6, "cheek/cheek-bones-incr": 0.2}),
}
FENNA_FORM = dict(head=1.62, eyes=1.42, hands=1.08, short=0.022, tall=1.52)

U = "expression/units/caucasian/"
FENNA_FACES = {
    "blink": {U + "eye-left-closure": 1.0, U + "eye-right-closure": 1.0},
    "smile": {U + "mouth-corner-puller": 0.8, "mouth/mouth-angles-up": 0.5, U + "eye-left-slit": 0.25, U + "eye-right-slit": 0.25, U + "eyebrows-left-up": 0.3, U + "eyebrows-right-up": 0.3},
    "open": {U + "mouth-open": 0.55},
    "fierce": {U + "eyebrows-left-down": 1.0, U + "eyebrows-right-down": 1.0, U + "eye-left-slit": 0.35, U + "eye-right-slit": 0.35, U + "mouth-compression": 0.5, "mouth/mouth-angles-up": -0.6},
    "wow": {U + "eyebrows-left-up": 1.0, U + "eyebrows-right-up": 1.0, U + "eye-left-opened-up": 0.6, U + "eye-right-opened-up": 0.6, U + "mouth-open": 0.3},
}

def folk(sex="male", fat=1.0, age="young", muscle="average"):
    """An upright animal's body under its clothes; its head is our own."""
    b = M + "universal-%s-%s-%smuscle-" % (sex, age, muscle)
    return {M + "caucasian-%s-%s" % (sex, age): 1.0, b + "maxweight": fat, b + "averageweight": 1 - fat, "breast/breast-point-decr": 0.0}


FOLK = {"olm": folk("male", 0.75, "old"), "tansy": folk("female", 0.8), "grumble": folk("male", 1.0, "young", "max"), "nib": folk("male", 0.35), "pearl": folk("female", 0.35)}
USED = sorted({k for f in FOLK.values() for k in f} | set(FENNA) | {k for f in FENNA_FACES.values() for k in f})

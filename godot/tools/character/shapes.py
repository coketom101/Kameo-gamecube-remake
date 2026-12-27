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
    M + "universal-female-young-averagemuscle-averageweight": 0.55, M + "universal-female-young-averagemuscle-minweight": 0.45,
    M + "proportions/female-young-averagemuscle-averageweight-idealproportions": 0.6, M + "proportions/female-young-averagemuscle-minweight-idealproportions": 0.4,
    "head/head-oval": 0.5, "head/head-fat-incr": 0.10, "head/head-age-decr": 0.35,
    "chin/chin-width-decr": 0.45, "chin/chin-height-decr": 0.25, "hip/hip-scale-horiz-decr": 0.3, "breast/breast-point-decr": 1.0, "mouth/mouth-trans-up": 0.15, "chin/chin-jaw-drop-decr": 0.3, "chin/chin-triangle": 0.2, "chin/chin-bones-decr": 0.4,
    "nose/nose-scale-vert-decr": 0.25, "nose/nose-scale-horiz-decr": 0.5, "nose/nose-point-up": 0.35, "nose/nose-curve-concave": 0.3, "nose/nose-volume-decr": 0.3, "nose/nose-width2-decr": 0.35, "nose/nose-flaring-decr": 0.4,
    "mouth/mouth-angles-up": 0.45, "expression/units/caucasian/mouth-compression": 0.15, "mouth/mouth-upperlip-volume-incr": 0.35, "mouth/mouth-lowerlip-volume-incr": 0.35, "mouth/mouth-cupidsbow-incr": 0.4,
    "eyebrows/eyebrows-trans-up": 0.25, "neck/neck-scale-horiz-decr": 0.4,
    **both({"eyes/eye-scale-incr": 0.75, "eyes/eye-height2-incr": 0.8, "eyes/eye-height1-incr": 0.5, "eyes/eye-height3-incr": 0.5, "eyes/eye-corner2-up": 0.6, "eyes/eye-bag-decr": 0.8, "eyes/eye-trans-down": 0.15, "eyes/eye-trans-out": 0.1,
            "cheek/cheek-volume-incr": 0.25, "cheek/cheek-bones-incr": 0.45}),
}
FENNA_FORM = dict(head=1.26, eyes=1.20, hands=1.02, short=0.008, tall=1.466, wide=1.12)  # a person's proportions, eyes a little large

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

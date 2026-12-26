class_name Elements
extends Object
## Stone, fire, water and leaf: who has which, what each foe needs, and how creatures grow by eating glow.

const COL := {"light": Color(1.0, 0.86, 0.45), "stone": Color(0.86, 0.68, 0.42), "fire": Color(1.0, 0.45, 0.15), "water": Color(0.30, 0.78, 1.0), "leaf": Color(0.50, 0.90, 0.35)}
const OF := {"fenna": "light", "stonehorn": "stone", "charge": "stone", "emberclaw": "fire", "fire": "fire", "tidefin": "water", "clingtail": "leaf", "galecrest": "light", "magmaback": "fire", "lumisprite": "light", "thornling": "leaf", "boulderling": "stone", "cinderling": "fire", "rimeling": "water"}
## need: only these elements get through the shell. weak: takes double from this one.
const FOES := {
	"thornling": {"title": "Thornling", "model": "bramble", "need": [], "weak": "fire", "hp": 6, "speed": 3.7, "size": "Height 1.2 m    Weight 38 kg", "about": "Its roots split Boulderling stone."},
	"boulderling": {"title": "Boulderling", "model": "boulderling", "need": ["stone", "leaf"], "weak": "", "hp": 10, "speed": 2.9, "size": "Height 1.3 m    Weight 210 kg", "about": "Rams other stone shells to pieces."},
	"cinderling": {"title": "Cinderling", "model": "cinderling", "need": ["water"], "weak": "", "hp": 6, "speed": 4.5, "size": "Height 1.5 m    Weight 30 kg", "about": "Melts Rimeling ice."},
	"rimeling": {"title": "Rimeling", "model": "rimeling", "need": ["fire"], "weak": "", "hp": 8, "speed": 3.3, "size": "Height 1.4 m    Weight 64 kg", "about": "Its cold puts out Cinderling fire."},
	"maw_stone": {"title": "Stone Maw", "model": "maw_stone", "need": ["stone", "leaf"], "weak": "", "hp": 24},
	"maw_fire": {"title": "Ember Maw", "model": "maw_fire", "need": ["water"], "weak": "", "hp": 22},
	"maw_frost": {"title": "Frost Maw", "model": "maw_frost", "need": ["fire"], "weak": "", "hp": 24},
}
const WHO := {"stone": "Stonehorn", "fire": "Emberclaw", "water": "Tidefin", "leaf": "Clingtail"}
const GROW := [5, 14]  # glow eaten to reach stage 1 and 2

static func of(id: String) -> String: return OF.get(id, "light")
static func color(id: String) -> Color: return COL[of(id)]
static func title(id: String) -> String: return Forms.S[id].title if Forms.S.has(id) else FOES[id].title
static func model(id: String) -> String: return FOES[id].model if FOES.has(id) else id
static func stage(n: int) -> int: return 2 if n >= GROW[1] else (1 if n >= GROW[0] else 0)
## Can this creature hurt that foe through its shell?
static func beats(id: String, foe: String) -> bool: return FOES[foe].need.is_empty() or of(id) in FOES[foe].need

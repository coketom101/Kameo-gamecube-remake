class_name Elements
extends Object
## Stone, fire, water and leaf: who has which, what each foe needs, and how creatures grow by eating glow.

const COL := {"light": Color(1.0, 0.86, 0.45), "stone": Color(0.86, 0.68, 0.42), "fire": Color(1.0, 0.45, 0.15), "water": Color(0.30, 0.78, 1.0), "leaf": Color(0.50, 0.90, 0.35), "storm": Color(0.70, 0.86, 1.0), "prism": Color(1.0, 0.72, 0.95)}
const OF := {"fenna": "light", "stonehorn": "stone", "charge": "stone", "emberclaw": "fire", "fire": "fire", "tidefin": "water", "clingtail": "leaf", "galecrest": "light", "magmaback": "fire", "lumisprite": "light", "thornling": "leaf", "boulderling": "stone", "cinderling": "fire", "rimeling": "water", "thornguard": "leaf", "bramblemaw": "prism", "prismgolem": "prism",
	"burrowfang": "stone", "frostmaw": "water", "dustscale": "stone", "gloomflit": "light", "karstback": "stone", "spin": "stone",
	"thornroot": "leaf", "stormtail": "storm", "duskwarden": "light", "stillstone": "stone", "voltick": "storm", "blazecrest": "fire", "grovehorn": "leaf", "stormfin": "storm", "forgefang": "fire", "auroramane": "water", "briardrake": "leaf", "bastionback": "stone", "stormwarden": "storm"}
const BOTH := {"blazecrest": ["fire", "light"], "grovehorn": ["leaf", "stone"], "stormfin": ["storm", "water"], "forgefang": ["fire", "stone"], "auroramane": ["water", "light"], "briardrake": ["leaf", "prism"], "bastionback": ["stone", "prism"], "stormwarden": ["storm", "light"]}  # fused creatures carry two
## need: only these elements get through the shell. weak: takes double from this one.
const FOES := {
	"thornling": {"title": "Thornling", "model": "bramble", "need": [], "weak": "fire", "hp": 6, "speed": 3.7, "size": "Height 1.2 m    Weight 38 kg", "about": "Its roots split Boulderling stone."},
	"boulderling": {"title": "Boulderling", "model": "boulderling", "need": ["stone", "leaf"], "weak": "", "hp": 10, "speed": 2.9, "size": "Height 1.3 m    Weight 210 kg", "about": "Rams other stone shells to pieces."},
	"cinderling": {"title": "Cinderling", "model": "cinderling", "need": ["water"], "weak": "", "hp": 6, "speed": 4.5, "size": "Height 1.5 m    Weight 30 kg", "about": "Melts Rimeling ice."},
	"rimeling": {"title": "Rimeling", "model": "rimeling", "need": ["fire"], "weak": "", "hp": 8, "speed": 3.3, "size": "Height 1.4 m    Weight 64 kg", "about": "Its cold puts out Cinderling fire."},
	"thornguard": {"title": "Thornguard", "model": "thornguard", "need": [], "weak": "fire", "hp": 22, "speed": 3.0, "size": "Height 2.6 m    Weight 640 kg", "about": "Its stump shield stops blows from the front."},
	"dustscale": {"title": "Dustscale", "model": "dustscale", "need": [], "weak": "water", "hp": 9, "speed": 5.0, "size": "Height 1.5 m    Weight 55 kg", "about": "Swims under the sand and bursts out."},
	"gloomflit": {"title": "Gloomflit", "model": "gloomflit", "need": ["light"], "weak": "", "hp": 5, "speed": 5.2, "size": "Wingspan 2.1 m    Weight 9 kg", "about": "Made of cave dark. Only light can touch it."},
	"stillstone": {"title": "Stillstone", "model": "stillstone", "need": ["stone", "storm"], "weak": "", "hp": 14, "speed": 6.4, "size": "Height 2.0 m    Weight 900 kg", "about": "Only moves when nobody is looking."},
	"voltick": {"title": "Voltick", "model": "voltick", "need": [], "weak": "stone", "hp": 9, "speed": 4.4, "size": "Height 1.9 m    Weight 48 kg", "about": "Drinks lightning. Do not touch it while it shines."},
	"duskwarden": {"title": "Duskwarden", "model": "duskwarden", "need": [], "weak": "", "hp": 96},
	"karstback": {"title": "Karstback", "model": "karstback", "need": [], "weak": "", "hp": 84},
	"prismgolem": {"title": "Prism Golem", "model": "prismgolem", "need": ["water"], "weak": "", "hp": 70},
	"maw_stone": {"title": "Stone Maw", "model": "maw_stone", "need": ["stone", "leaf"], "weak": "", "hp": 24},
	"maw_fire": {"title": "Ember Maw", "model": "maw_fire", "need": ["water"], "weak": "", "hp": 22},
	"maw_frost": {"title": "Frost Maw", "model": "maw_frost", "need": ["fire"], "weak": "", "hp": 24},
}
const WHO := {"stone": "Stonehorn", "fire": "Emberclaw", "water": "Tidefin", "leaf": "Clingtail", "light": "Fenna", "storm": "Stormtail"}
const GROW := [5, 14, 30]  # glow eaten to reach stage 1, 2 and 3 (levels 3, 6 and 9)
const LEVELS := [2, 5, 8, 11, 14, 19, 24, 30, 38]  # glow eaten to reach levels 2 to 10
const MOTES := [2, 5, 7, 9, 12, 15, 18, 21, 25]  # Fenna grows with the glimmer motes she gathers instead
const SIZE := [1.0, 1.18, 1.5, 2.5]  # the last stage towers over Fenna
const NAMES := {"stonehorn": ["Pebblehorn", "Stonehorn", "Ridgehorn", "Mountainhorn"], "emberclaw": ["Emberkit", "Emberclaw", "Blazeclaw", "Infernoclaw"], "tidefin": ["Tidepup", "Tidefin", "Wavefin", "Tidelord"],
	"clingtail": ["Stickling", "Clingtail", "Vinetail", "Cragclinger"], "galecrest": ["Breezling", "Galecrest", "Stormcrest", "Cyclonecrest"], "magmaback": ["Cinderback", "Magmaback", "Furnaceback", "Calderaback"], "lumisprite": ["Glimling", "Lumisprite", "Dawnsprite", "Starsprite"],
	"bramblemaw": ["Bramblebud", "Bramblemaw", "Thornmaw", "Elder Bramblemaw"], "prismgolem": ["Prism Shard", "Prism Golem", "Prism Titan", "Prism Colossus"],
	"burrowfang": ["Burrowkit", "Burrowfang", "Quillfang", "Bedrockfang"], "frostmaw": ["Frostcub", "Frostmaw", "Rimemaw", "Glaciermaw"], "karstback": ["Karstling", "Karstback", "Geodeback", "Mountainback"],
	"thornroot": ["Sproutling", "Thornroot", "Briarstag", "Eldergrove"], "stormtail": ["Sparkit", "Stormtail", "Tempesttail", "Thunderlord"], "duskwarden": ["Duskling", "Duskwarden", "Nightwarden", "Eclipsewarden"],
	"blazecrest": ["Blazecrest", "Suncrest", "Solarcrest", "Dawncrest"], "grovehorn": ["Grovehorn", "Wildhorn", "Eldenhorn", "Worldhorn"], "stormfin": ["Stormfin", "Galefin", "Tempestfin", "Maelstromfin"],
	"forgefang": ["Forgefang", "Smelterfang", "Volcanofang", "Worldforge"], "auroramane": ["Auroramane", "Frostlight", "Polarmane", "Skyfire Wolf"], "briardrake": ["Briardrake", "Bloomdrake", "Wilddrake", "Eden Drake"], "bastionback": ["Bastionback", "Rampartback", "Citadelback", "Kingdomback"], "stormwarden": ["Stormwarden", "Galewarden", "Thunderwarden", "Warden of Midnight"]}

static func of(id: String) -> String: return OF.get(Mix.base(id), "light")
static var _all := {}
static func all(id: String) -> Array:
	if not _all.has(id):
		var l := []; for q: String in id.split("+"): for e: String in BOTH.get(q, [OF.get(q, "light")]): if e not in l: l.append(e)
		_all[id] = l
	return _all[id]
static func known(id: String) -> bool: return OF.has(Mix.base(id))
## Whether any element it carries is one of these; the two bosses carry them all.
static func gets(id: String, need: Array) -> bool: return all(id).any(func(e: String) -> bool: return through(e, need))
static func has(id: String, els: Array) -> bool: return all(id).any(func(e: String) -> bool: return e in els)
static func color(id: String) -> Color: return COL[of(id)]
static func title(id: String) -> String: return Forms.s(id).title if Forms.has(id) else FOES[id].title
static func model(id: String) -> String: return FOES[id].model if FOES.has(id) else id
static func stage(n: int) -> int: return GROW.filter(func(g: int) -> bool: return n >= g).size()
static func level(n: int, steps: Array = LEVELS) -> int: return 1 + steps.filter(func(g: int) -> bool: return n >= g).size()
static func rank(id: String, st: int) -> String: return NAMES[id][st] if NAMES.has(id) else title(id)
## Does this element get through a shell that needs one of those? The two bosses carry every element at once.
static func through(el: String, need: Array) -> bool: return need.is_empty() or el in need or el == "prism"

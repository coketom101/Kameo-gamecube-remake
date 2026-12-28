class_name Forms
extends Object
## Movement numbers carried over from the C++ version (src/game/creatures.cpp).
const PAGES := [["stonehorn", "emberclaw", "tidefin"], ["clingtail", "galecrest", "magmaback"], ["lumisprite", "bramblemaw", "prismgolem"], ["burrowfang", "frostmaw", "karstback"], ["thornroot", "stormtail", "duskwarden"]]  # three at a time, like face buttons
const BOSSES := ["bramblemaw", "prismgolem", "karstback", "duskwarden"]
const S := {
	"fenna": {"title": "Fenna", "walk": 4.0, "run": 7.4, "acc": 40.0, "jump": 10.5, "grav": 28.0, "r": 0.34, "h": 1.6, "glide": true, "climb": true, "cam": 4.9, "eye": 1.35, "stride": 5.6, "color": Color(0.45, 0.8, 1.0), "atk": "Wisp Bolt", "spc": "-", "hint": "Glides and climbs ivy"},
	"stonehorn": {"title": "Stonehorn", "walk": 3.5, "run": 6.5, "acc": 18.0, "jump": 7.4, "grav": 34.0, "r": 0.72, "h": 1.9, "glide": false, "climb": false, "cam": 7.2, "eye": 1.85, "stride": 5.0, "color": Color(1.0, 0.75, 0.4), "atk": "Stone Fists", "spc": "Boulder Charge", "hint": "Charges through cracked rock", "scale": 0.92},
	"emberclaw": {"title": "Emberclaw", "walk": 5.0, "run": 10.5, "acc": 50.0, "jump": 12.0, "grav": 30.0, "r": 0.42, "h": 1.5, "glide": false, "climb": false, "cam": 5.7, "eye": 1.45, "stride": 7.0, "color": Color(1.0, 0.5, 0.2), "atk": "Claw Flurry", "spc": "Flame Breath", "hint": "Fast, and melts ice", "scale": 0.98},
	"tidefin": {"title": "Tidefin", "walk": 3.4, "run": 6.0, "acc": 20.0, "jump": 7.5, "grav": 28.0, "r": 0.42, "h": 1.5, "glide": false, "climb": false, "cam": 5.6, "eye": 1.4, "stride": 4.6, "color": Color(0.3, 0.9, 1.0), "atk": "Bubble Spit", "spc": "Deep Dive", "hint": "Dives and swims fast"},
	"clingtail": {"title": "Clingtail", "walk": 4.2, "run": 8.5, "acc": 45.0, "jump": 9.0, "grav": 28.0, "r": 0.42, "h": 1.3, "glide": false, "climb": false, "cam": 5.4, "eye": 1.25, "stride": 5.5, "color": Color(0.55, 0.9, 0.35), "atk": "Tongue Snap", "spc": "-", "hint": "Runs straight up cliffs"},
	"galecrest": {"title": "Galecrest", "walk": 4.0, "run": 8.0, "acc": 34.0, "jump": 10.0, "grav": 22.0, "r": 0.42, "h": 1.6, "glide": true, "climb": false, "cam": 6.0, "eye": 1.5, "stride": 5.0, "color": Color(0.65, 0.85, 1.0), "atk": "Talon Strike", "spc": "Soar", "hint": "Beats its wings to fly and rides the wind"},
	"magmaback": {"title": "Magmaback", "walk": 3.0, "run": 5.6, "acc": 18.0, "jump": 7.0, "grav": 36.0, "r": 0.70, "h": 1.9, "glide": false, "climb": false, "cam": 7.0, "eye": 1.75, "stride": 4.6, "color": Color(1.0, 0.55, 0.15), "atk": "Fist Slam", "spc": "Magma Bomb", "hint": "Lays bombs that crack any shell", "scale": 0.85},
	"lumisprite": {"title": "Lumisprite", "walk": 3.5, "run": 6.5, "acc": 30.0, "jump": 9.6, "grav": 20.0, "r": 0.38, "h": 1.3, "glide": true, "climb": false, "cam": 5.0, "eye": 1.2, "stride": 5.0, "color": Color(1.0, 0.92, 0.6), "atk": "Glint", "spc": "Flare", "hint": "Its light pushes the gloom away"},
	"bramblemaw": {"title": "Bramblemaw", "walk": 3.4, "run": 7.0, "acc": 22.0, "jump": 8.0, "grav": 32.0, "r": 0.72, "h": 1.7, "glide": false, "climb": false, "cam": 6.8, "eye": 1.6, "stride": 5.0, "color": Color(1.0, 0.45, 0.70), "atk": "Triple Bite", "spc": "Triple Breath", "hint": "Three heads: stone, fire and frost all at once", "scale": 0.85, "boss": true},
	"prismgolem": {"title": "Prism Golem", "walk": 2.8, "run": 5.8, "acc": 16.0, "jump": 7.0, "grav": 36.0, "r": 0.74, "h": 2.0, "glide": false, "climb": false, "cam": 7.4, "eye": 1.9, "stride": 4.6, "color": Color(0.75, 0.80, 1.0), "atk": "Crystal Fists", "spc": "Crystal Row", "hint": "Its crystals take on every element", "scale": 0.86, "boss": true},
	"burrowfang": {"title": "Burrowfang", "walk": 3.8, "run": 7.6, "acc": 30.0, "jump": 8.0, "grav": 30.0, "r": 0.52, "h": 1.35, "glide": false, "climb": false, "cam": 5.6, "eye": 1.3, "stride": 5.0, "color": Color(1.0, 0.72, 0.35), "atk": "Claw Rake", "spc": "Burrow", "hint": "Digs under walls and bursts out below foes", "scale": 1.05},
	"frostmaw": {"title": "Frostmaw", "walk": 3.8, "run": 7.4, "acc": 28.0, "jump": 8.4, "grav": 30.0, "r": 0.52, "h": 1.75, "glide": false, "climb": false, "cam": 6.4, "eye": 1.6, "stride": 5.0, "color": Color(0.60, 0.88, 1.0), "atk": "Icicle Claws", "spc": "Frost Breath", "hint": "Freezes water into floes and shuts steam vents", "scale": 1.0},
	"karstback": {"title": "Karstback", "walk": 2.6, "run": 5.4, "acc": 16.0, "jump": 6.6, "grav": 36.0, "r": 0.80, "h": 1.8, "glide": false, "climb": false, "cam": 7.4, "eye": 1.7, "stride": 4.0, "color": Color(0.50, 0.92, 1.0), "atk": "Shell Slam", "spc": "Geode Roll", "hint": "Rolls through anything, and nothing gets through its shell", "scale": 0.85, "boss": true},
	"thornroot": {"title": "Thornroot", "walk": 4.0, "run": 9.0, "acc": 34.0, "jump": 10.5, "grav": 28.0, "r": 0.48, "h": 1.8, "glide": false, "climb": false, "cam": 6.3, "eye": 1.6, "stride": 6.4, "color": Color(0.62, 0.95, 0.40), "atk": "Root Fists", "spc": "Grow", "hint": "Wakes seed beds, and raises a pillar of roots under its own feet"},
	"stormtail": {"title": "Stormtail", "walk": 4.8, "run": 10.8, "acc": 52.0, "jump": 11.5, "grav": 29.0, "r": 0.40, "h": 1.5, "glide": false, "climb": false, "cam": 5.6, "eye": 1.35, "stride": 6.6, "color": Color(1.0, 0.90, 0.40), "atk": "Shock Claws", "spc": "Spark Dash", "hint": "Leaps from rod to rod as lightning", "scale": 1.0},
	"duskwarden": {"title": "Duskwarden", "walk": 3.4, "run": 7.4, "acc": 24.0, "jump": 9.4, "grav": 18.0, "r": 0.50, "h": 2.0, "glide": true, "climb": false, "cam": 7.2, "eye": 1.8, "stride": 6.0, "color": Color(0.66, 0.62, 1.0), "atk": "Moon Glaive", "spc": "Shade Step", "hint": "Steps through foes and hangs on the night air", "scale": 1.0, "boss": true},
	"blazecrest": {"title": "Blazecrest", "walk": 4.8, "run": 11.0, "acc": 46.0, "jump": 11.5, "grav": 22.0, "r": 0.50, "h": 1.8, "glide": true, "climb": false, "cam": 6.6, "eye": 1.65, "stride": 7.0, "color": Color(1.0, 0.62, 0.22), "atk": "Sunfire Talons", "spc": "Sunfire Breath", "hint": "Flies on burning wings and breathes fire from the air", "scale": 1.12},
	"grovehorn": {"title": "Grovehorn", "walk": 3.4, "run": 7.4, "acc": 20.0, "jump": 8.4, "grav": 33.0, "r": 0.80, "h": 2.0, "glide": false, "climb": false, "cam": 8.0, "eye": 2.0, "stride": 5.2, "color": Color(0.66, 0.92, 0.40), "atk": "Grove Slam", "spc": "Root Charge", "hint": "Breaks through cracked rock, wakes seed beds, and roots follow where it runs", "scale": 1.0},
	"stormfin": {"title": "Stormfin", "walk": 4.6, "run": 10.4, "acc": 46.0, "jump": 11.0, "grav": 28.0, "r": 0.48, "h": 1.7, "glide": false, "climb": false, "cam": 6.4, "eye": 1.55, "stride": 6.6, "color": Color(0.45, 0.82, 1.0), "atk": "Thunder Spit", "spc": "Storm Surge", "hint": "Swims, dives, and rides the lightning rods", "scale": 1.12},
	"forgefang": {"title": "Forgefang", "walk": 3.6, "run": 7.8, "acc": 24.0, "jump": 8.0, "grav": 32.0, "r": 0.76, "h": 1.7, "glide": false, "climb": false, "cam": 7.0, "eye": 1.65, "stride": 5.0, "color": Color(1.0, 0.52, 0.18), "atk": "Furnace Claws", "spc": "Magma Burrow", "hint": "Digs under walls and comes up in a burst of fire", "scale": 1.3},
	"auroramane": {"title": "Auroramane", "walk": 4.8, "run": 10.8, "acc": 46.0, "jump": 11.0, "grav": 21.0, "r": 0.48, "h": 1.75, "glide": true, "climb": false, "cam": 6.6, "eye": 1.6, "stride": 7.0, "color": Color(0.55, 0.95, 0.95), "atk": "Frostlight Claws", "spc": "Aurora Breath", "hint": "Flies on moth wings, freezes water and vents, and lights up the dark", "scale": 1.15},
	"briardrake": {"title": "Briardrake", "walk": 4.2, "run": 9.4, "acc": 34.0, "jump": 10.0, "grav": 24.0, "r": 0.60, "h": 1.65, "glide": true, "climb": true, "cam": 6.6, "eye": 1.5, "stride": 6.2, "color": Color(0.98, 0.42, 0.62), "atk": "Snapping Buds", "spc": "Garden Breath", "hint": "Runs straight up cliffs, glides on leaf wings, and breathes every element", "scale": 1.2},
	"bastionback": {"title": "Bastionback", "walk": 2.8, "run": 6.0, "acc": 17.0, "jump": 7.0, "grav": 36.0, "r": 0.86, "h": 2.0, "glide": false, "climb": false, "cam": 8.6, "eye": 1.95, "stride": 4.4, "color": Color(0.72, 0.80, 1.0), "atk": "Rampart Fists", "spc": "Siege Charge", "hint": "A walking fortress: hardly anything hurts it, and crystals follow where it charges", "scale": 0.92},
	"stormwarden": {"title": "Stormwarden", "walk": 4.0, "run": 9.0, "acc": 34.0, "jump": 10.5, "grav": 18.0, "r": 0.50, "h": 2.2, "glide": true, "climb": false, "cam": 7.8, "eye": 2.0, "stride": 6.4, "color": Color(0.70, 0.78, 1.0), "atk": "Thunder Glaive", "spc": "Storm Step", "hint": "Steps through foes as lightning, rides the rods, and hangs on the air", "scale": 1.0},
}
## What some of them can do in the world; a fused creature keeps the gifts of both its halves.
const CAN := {"burrow": ["burrowfang", "forgefang"], "frost": ["frostmaw", "auroramane"], "light": ["lumisprite", "auroramane"], "cling": ["clingtail", "briardrake"], "flap": ["galecrest", "blazecrest", "auroramane"], "rods": ["stormtail", "stormfin", "stormwarden"], "armor": ["karstback", "bastionback"], "charge": ["stonehorn", "karstback", "grovehorn", "bastionback"],
	"swim": ["tidefin", "stormfin"], "seeds": ["thornroot", "grovehorn"]}
const PASSED_ON := ["light", "cling", "flap", "rods", "armor", "swim", "seeds"]  # what a creature gives a fusion it does not lead
static func can(id: String, what: String) -> bool:
	if "+" not in id: return id in CAN[what]
	return Mix.base(id) in CAN[what] or (what in PASSED_ON and Mix.extra(id).any(func(q: String) -> bool: return q in CAN[what]))
const HEAVY := ["stonehorn", "magmaback", "prismgolem", "bramblemaw", "karstback", "grovehorn", "forgefang", "bastionback"]
const SHOOTS := ["fenna", "tidefin", "lumisprite", "stormfin"]
## Power: from level 3. Ultimate: from level 6, and it takes the whole energy ring.
const POWER := {
	"fenna": ["Wisp Fan", "Moonburst"], "stonehorn": ["Quake", "Rockfall"], "emberclaw": ["Fire Dash", "Inferno"], "tidefin": ["Tidal Ring", "Whirlpool"], "clingtail": ["Vine Snare", "Thorn Storm"],
	"galecrest": ["Gale Ring", "Tornado"], "magmaback": ["Magma Geysers", "Eruption"], "lumisprite": ["Healing Light", "Starfall"], "bramblemaw": ["Head Slam", "Thornquake"], "prismgolem": ["Shard Ring", "Prism Storm"],
	"burrowfang": ["Sand Burst", "Sinkhole"], "frostmaw": ["Ice Spikes", "Blizzard"], "karstback": ["Shell Spin", "Geode Quake"],
	"thornroot": ["Briar Rows", "Great Bloom"], "stormtail": ["Chain Spark", "Thunderhead"], "duskwarden": ["Crescent Cut", "Moonfall"],
	"blazecrest": ["Comet Dive", "Rising Sun"], "grovehorn": ["Living Wall", "Great Grove"], "stormfin": ["Charged Wave", "Maelstrom"],
	"forgefang": ["Molten Rows", "Caldera"], "auroramane": ["Frostlight Rows", "Northern Lights"], "briardrake": ["Garden Quake", "Wild Spring"], "bastionback": ["Crystal Rampart", "Falling Citadel"], "stormwarden": ["Thunder Crescents", "Midnight Storm"],
}
## Two more powers each, at levels 5 and 8. Fusions take over those of everyone in them.
const MORE := {
	"fenna": ["Wisp Ring", "Moonbeam"], "stonehorn": ["Stone Skin", "Boulder Ring"], "emberclaw": ["Flame Wheel", "Fire Pillars"], "tidefin": ["Bubble Shield", "Water Jet"], "clingtail": ["Pounce", "Thorn Ring"],
	"galecrest": ["Feather Storm", "Sky Dive"], "magmaback": ["Lava Shield", "Meteor"], "lumisprite": ["Sun Ray", "Star Ring"], "bramblemaw": ["Three Rays", "Devour"], "prismgolem": ["Prism Ray", "Crystal Shell"],
	"burrowfang": ["Boulder Toss", "Quake Leap"], "frostmaw": ["Ice Armour", "Ice Ring"], "karstback": ["Crystal Ring", "Geode Beam"],
	"thornroot": ["Healing Grove", "Root Cage"], "stormtail": ["Static Ring", "Thunder Leap"], "duskwarden": ["Moon Shield", "Night Ray"]}
const AT := [3, 5, 8]  # the levels those three come at
static func has(id: String) -> bool: return S.has(id) or Mix.is_mix(id)
static func s(id: String) -> Dictionary: return S[id] if S.has(id) else Mix.s(id)
static var _moves := {}
## Everything the Power button can do as this creature: n (name), lv, src (whose power it is) and k (0 to 2, or 3 for the bonus power of a fusion).
static func moves(id: String) -> Array:
	if _moves.has(id): return _moves[id]
	var l := []; var ps := Mix.parts(id); var b := Mix.base(id)
	if ps.size() == 1: for k in 3: l.append({"n": POWER[id][0] if k == 0 else MORE[id][k - 1], "lv": AT[k], "src": id, "k": k})
	else:
		if Bonds.FUSE.has(b): l.append({"n": POWER[b][0], "lv": 3, "src": b, "k": 0})
		for i in ps.size(): for k in (3 if i == 0 else 2): l.append({"n": POWER[ps[i]][0] if k == 0 else MORE[ps[i]][k - 1], "lv": 3, "src": ps[i], "k": k})
		for i in range(1, ps.size()): l.append({"n": Bonds.move(ps[0], ps[i]), "lv": 3, "src": ps[0], "with": ps[i], "k": 3})
	_moves[id] = l; return l
static func ultimate(id: String) -> String: return POWER[id][1] if POWER.has(id) else "%s of %s" % ["Trinity" if Mix.parts(id).size() > 2 else "Union", {"stone": "Stone", "fire": "Fire", "water": "Tides", "leaf": "Thorns", "light": "Light", "storm": "Storms", "prism": "Colours"}[Elements.of(Mix.extra(id)[-1])]]

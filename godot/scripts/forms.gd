class_name Forms
extends Object
## Movement numbers carried over from the C++ version (src/game/creatures.cpp).
const PAGES := [["stonehorn", "emberclaw", "tidefin"], ["clingtail", "galecrest", "magmaback"], ["lumisprite", "bramblemaw", "prismgolem"], ["burrowfang", "frostmaw", "karstback"]]  # three at a time, like face buttons
const S := {
	"fenna": {"title": "Fenna", "walk": 4.0, "run": 7.4, "acc": 40.0, "jump": 10.5, "grav": 28.0, "r": 0.34, "h": 1.6, "glide": true, "climb": true, "cam": 4.9, "eye": 1.35, "stride": 5.6, "color": Color(0.45, 0.8, 1.0), "atk": "Wisp Bolt", "spc": "-", "hint": "Glides and climbs ivy"},
	"stonehorn": {"title": "Stonehorn", "walk": 3.5, "run": 6.5, "acc": 18.0, "jump": 7.4, "grav": 34.0, "r": 0.72, "h": 1.7, "glide": false, "climb": false, "cam": 6.8, "eye": 1.7, "stride": 5.0, "color": Color(1.0, 0.75, 0.4), "atk": "Horn Swipe", "spc": "Boulder Charge", "hint": "Charges through cracked rock", "scale": 0.92},
	"emberclaw": {"title": "Emberclaw", "walk": 5.0, "run": 10.5, "acc": 50.0, "jump": 12.0, "grav": 30.0, "r": 0.42, "h": 1.2, "glide": false, "climb": false, "cam": 5.4, "eye": 1.15, "stride": 7.0, "color": Color(1.0, 0.5, 0.2), "atk": "Claw Flurry", "spc": "Flame Breath", "hint": "Fast, and melts ice", "scale": 1.1},
	"tidefin": {"title": "Tidefin", "walk": 2.5, "run": 4.2, "acc": 20.0, "jump": 7.5, "grav": 28.0, "r": 0.42, "h": 1.0, "glide": false, "climb": false, "cam": 5.2, "eye": 1.0, "stride": 4.2, "color": Color(0.3, 0.9, 1.0), "atk": "Bubble Spit", "spc": "Deep Dive", "hint": "Dives and swims fast"},
	"clingtail": {"title": "Clingtail", "walk": 4.2, "run": 8.5, "acc": 45.0, "jump": 9.0, "grav": 28.0, "r": 0.42, "h": 0.9, "glide": false, "climb": false, "cam": 5.4, "eye": 0.9, "stride": 5.5, "color": Color(0.55, 0.9, 0.35), "atk": "Tongue Snap", "spc": "-", "hint": "Runs straight up cliffs"},
	"galecrest": {"title": "Galecrest", "walk": 4.0, "run": 8.0, "acc": 34.0, "jump": 10.0, "grav": 22.0, "r": 0.42, "h": 1.3, "glide": true, "climb": false, "cam": 6.0, "eye": 1.3, "stride": 5.0, "color": Color(0.65, 0.85, 1.0), "atk": "Beak Dart", "spc": "Soar", "hint": "Beats its wings to fly and rides the wind"},
	"magmaback": {"title": "Magmaback", "walk": 3.0, "run": 5.6, "acc": 18.0, "jump": 7.0, "grav": 36.0, "r": 0.70, "h": 1.6, "glide": false, "climb": false, "cam": 6.6, "eye": 1.5, "stride": 4.6, "color": Color(1.0, 0.55, 0.15), "atk": "Fist Slam", "spc": "Magma Bomb", "hint": "Lays bombs that crack any shell", "scale": 0.72},
	"lumisprite": {"title": "Lumisprite", "walk": 3.5, "run": 6.5, "acc": 30.0, "jump": 9.6, "grav": 20.0, "r": 0.38, "h": 1.2, "glide": true, "climb": false, "cam": 5.0, "eye": 1.2, "stride": 5.0, "color": Color(1.0, 0.92, 0.6), "atk": "Glint", "spc": "Flare", "hint": "Its light pushes the gloom away"},
	"bramblemaw": {"title": "Bramblemaw", "walk": 3.4, "run": 7.0, "acc": 22.0, "jump": 8.0, "grav": 32.0, "r": 0.72, "h": 1.7, "glide": false, "climb": false, "cam": 6.8, "eye": 1.6, "stride": 5.0, "color": Color(1.0, 0.45, 0.70), "atk": "Triple Bite", "spc": "Triple Breath", "hint": "Three heads: stone, fire and frost all at once", "scale": 0.85, "boss": true},
	"prismgolem": {"title": "Prism Golem", "walk": 2.8, "run": 5.8, "acc": 16.0, "jump": 7.0, "grav": 36.0, "r": 0.74, "h": 2.0, "glide": false, "climb": false, "cam": 7.4, "eye": 1.9, "stride": 4.6, "color": Color(0.75, 0.80, 1.0), "atk": "Crystal Fists", "spc": "Crystal Row", "hint": "Its crystals take on every element", "scale": 0.86, "boss": true},
	"burrowfang": {"title": "Burrowfang", "walk": 3.8, "run": 7.6, "acc": 30.0, "jump": 8.0, "grav": 30.0, "r": 0.52, "h": 1.1, "glide": false, "climb": false, "cam": 5.6, "eye": 1.1, "stride": 5.0, "color": Color(1.0, 0.72, 0.35), "atk": "Claw Rake", "spc": "Burrow", "hint": "Digs under walls and bursts out below foes", "scale": 1.12},
	"frostmaw": {"title": "Frostmaw", "walk": 3.8, "run": 7.4, "acc": 28.0, "jump": 8.4, "grav": 30.0, "r": 0.52, "h": 1.3, "glide": false, "climb": false, "cam": 5.8, "eye": 1.2, "stride": 5.0, "color": Color(0.60, 0.88, 1.0), "atk": "Icicle Bite", "spc": "Frost Breath", "hint": "Freezes water into floes and shuts steam vents", "scale": 1.05},
	"karstback": {"title": "Karstback", "walk": 2.6, "run": 5.4, "acc": 16.0, "jump": 6.6, "grav": 36.0, "r": 0.80, "h": 1.7, "glide": false, "climb": false, "cam": 7.2, "eye": 1.6, "stride": 4.0, "color": Color(0.50, 0.92, 1.0), "atk": "Shell Slam", "spc": "Geode Roll", "hint": "Rolls through anything, and nothing gets through its shell", "scale": 0.82, "boss": true},
}
const HEAVY := ["stonehorn", "magmaback", "prismgolem", "bramblemaw", "karstback"]
const SHOOTS := ["fenna", "tidefin", "lumisprite"]
## Power: from level 3. Ultimate: from level 6, and it takes the whole energy ring.
const POWER := {
	"fenna": ["Wisp Fan", "Moonburst"], "stonehorn": ["Quake", "Rockfall"], "emberclaw": ["Fire Dash", "Inferno"], "tidefin": ["Tidal Ring", "Whirlpool"], "clingtail": ["Vine Snare", "Thorn Storm"],
	"galecrest": ["Gale Ring", "Tornado"], "magmaback": ["Magma Geysers", "Eruption"], "lumisprite": ["Healing Light", "Starfall"], "bramblemaw": ["Head Slam", "Thornquake"], "prismgolem": ["Shard Ring", "Prism Storm"],
	"burrowfang": ["Sand Burst", "Sinkhole"], "frostmaw": ["Ice Spikes", "Blizzard"], "karstback": ["Shell Spin", "Geode Quake"],
}

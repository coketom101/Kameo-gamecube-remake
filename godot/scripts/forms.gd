class_name Forms
extends Object
## Movement numbers carried over from the C++ version (src/game/creatures.cpp).
const ORDER := ["fenna", "stonehorn", "emberclaw", "tidefin"]
const S := {
	"fenna": {"title": "Fenna", "walk": 4.0, "run": 7.4, "acc": 40.0, "jump": 10.5, "grav": 28.0, "r": 0.34, "h": 1.6, "glide": true, "climb": true, "cam": 4.9, "eye": 1.35, "stride": 5.6, "color": Color(0.45, 0.8, 1.0), "atk": "Wisp Bolt", "spc": "-", "hint": "Glides and climbs ivy"},
	"stonehorn": {"title": "Stonehorn", "walk": 3.5, "run": 6.5, "acc": 18.0, "jump": 7.4, "grav": 34.0, "r": 0.72, "h": 1.7, "glide": false, "climb": false, "cam": 6.8, "eye": 1.7, "stride": 5.0, "color": Color(1.0, 0.75, 0.4), "atk": "Horn Swipe", "spc": "Boulder Charge", "hint": "Charges through cracked rock", "scale": 0.92},
	"emberclaw": {"title": "Emberclaw", "walk": 5.0, "run": 10.5, "acc": 50.0, "jump": 12.0, "grav": 30.0, "r": 0.42, "h": 1.2, "glide": false, "climb": false, "cam": 5.4, "eye": 1.15, "stride": 7.0, "color": Color(1.0, 0.5, 0.2), "atk": "Claw Flurry", "spc": "Flame Breath", "hint": "Fast, and melts ice", "scale": 1.1},
	"tidefin": {"title": "Tidefin", "walk": 2.5, "run": 4.2, "acc": 20.0, "jump": 7.5, "grav": 28.0, "r": 0.42, "h": 1.0, "glide": false, "climb": false, "cam": 5.2, "eye": 1.0, "stride": 4.2, "color": Color(0.3, 0.9, 1.0), "atk": "Bubble Spit", "spc": "Deep Dive", "hint": "Dives and swims fast"},
}

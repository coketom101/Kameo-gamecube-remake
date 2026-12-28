# Project Status

_Updated 2026-12-14. Prototype 0.20 (the campaign can be finished)._

## Godot version (preview 12, 2026-12-28)
On 2026-12-26 Thomas asked for GameCube-quality design with free assets and a better-fitting engine, on Windows and Android. The first region is rebuilt in `godot/`.
- **Verified:** `tests/route.gd` plays Whisperwood Glade from the start to the Heartstone, 32 of 32 checks. In-game screenshots were reviewed on the phone renderer. Both builds export; the APK's signature is valid and its packed files start without script errors on Linux.
- **Human-like creatures (preview 12, 2026-12-28):** all twelve creatures, seven special fusions and the seven ordinary enemies that were beasts. Seen in the viewer from all sides and in their main moves; `tests/gait.gd` and all twelve test runs (mechanics, bonds, story, four regions, four routes) pass with them. Also seen in the game: the canyon boss fight with its stun, climbing a cliff and swimming. Not run on a phone or a Windows PC yet.
- **Preview 2 on a real phone:** Thomas ran it on his Android phone and said it runs smoothly and the buttons feel right.
- **Not verified:** previews 3 to 12 have not been run on a phone, so the frame rate there in the canyon, the ruins and the village is unknown, and no build has been run on a Windows PC. The music was chosen by measuring key, tempo and loudness, not by ear.
- **Preview 2, verified by `tests/mechanics.gd`** (each one played headless): elemental shells, pouch summoning and companions, eating glow and evolving, catching, lock-on, wind columns, cliff climbing, flying, bombs, light against gloom, the Bramblemaw fight from face-off to end, saving, and the touch buttons.
- **Preview 3, verified by `tests/mechanics.gd`:** both boss forms (as Fenna and from the pouch), the Prism Golem fight, the Thornguard's shield, ten levels and four shapes, all twenty powers and ultimates, the three-blow combo, music changes, the creature book and credits.
- **Preview 4, verified by `tests/canyon.gd` and `tests/canyon_route.gd`:** the waygate both ways, burrowing and the stockade, the plates and the sun gate, frost on vents and water, companions doing those jobs, Dustscales and Gloomflits, the Karstback fight from waking to the Heartstone, the six new powers, saving across regions, and a walk from the canyon's waygate to its Heartstone.
- **Preview 5, verified by `tests/ruins.gd` and `tests/ruins_route.gd`:** the second waygate both ways, Grow on the seed bed and as a pillar, the rods and the storm gate, companions doing both jobs, Stillstones and Volticks, the Duskwarden fight from waking to the Heartstone, the six new powers, Shade Step and Spark Dash, saving, and a walk from the ruins' waygate to the Heartstone.
- **Preview 6, verified by `tests/village.gd` and `tests/village_route.gd`:** all three village waygates both ways, talking (buttons and touch), each of the seven quests from the first word to its reward, Nib's hiding places, three companions at once, the Great Tree's three stages, the Tasks page, saving halfway through quests, and a walk along every road.
- **Preview 7, verified by `tests/bonds.gd`:** what fills the bond, all 22 team attacks (each hurts a Thornling), fusing by button in every way (two out, in one half's form, from the pouch), becoming and parting, running out, travelling and fainting while fused, both elements against shells, the nine new moves, flight with fire, Root Charge through cracked rock, seed beds, rods, diving, the touch buttons, the creature book, Olm's lesson and saving.
- **Preview 8, verified by `tests/story.gd` and the four route walks with the scenes on:** every scene plays to its end by itself with the right number of shots and lines, the camera stays above the ground, skipping (keys and touch) loses nothing, boss scenes lead into the fight and play once, growing has no scene in a fight, and the save remembers what was seen.
- **Preview 10, verified by `tests/gait.gd`:** every character's feet move the right way in walk, run and charge; every character has its minimum of clips; Fenna blinks, looks fierce when she strikes and calms down. The mechanics, route, canyon, ruins, village, story and bonds suites passed again with the new Fenna. Looked at in rendered pictures: all her poses, her five expressions, creatures running. Not run on a phone yet. Fenna's lips can move for talking, but she has no spoken lines yet.
- **Preview 11, verified by `tests/gait.gd` and `tests/village.gd`:** all five villagers blink, speak and look sad; fifteen creatures and a fusion of three blink; feet still move the right way; Fenna starts in the trail coat, changes outfit in the pause menu and keeps it after loading; her wings show only in the air.
- **Preview 9, verified by `tests/bonds.gd` (groups `mixes` and `moves`):** every power of every creature does its job, pairs and triples fuse with bosses in them, the leader changes the result, a third creature joins, swapping powers by key and touch, the Mix page and saving the chosen mix. About 95 fusions were looked at in the viewer, not all of them; a piece may sit badly on some of the others.
- **Not ported yet:** Springhop, Pyrowing and Abysshell, companion temperaments and orders, and every other region.

## Direction
On 2026-12-13 Thomas changed the target from N64-era to **GameCube-era design on PC**. N64 presentation remains as an optional retro mode.

## Verified working
Verified by `k64_tests`, 61/61 passing on Linux.
- Renderer: projection, culling, depth, near clipping, RGB555 dither, CRT, bilinear, three-point filter, bloom
- Movement: running, variable jump, glide (falls more than 2× slower), vine climb to the plateau
- Puzzles:
  - bolt-rescuing Stonehorn from its cage
  - Stonehorn charge breaks the cracked wall (bolts don't)
  - Emberclaw flame melts the ice (bolts don't)
  - Tidefin dives under the curtain wall (Fenna can't)
  - Stonehorn can't swim
- Locked forms are refused
- Combat and progression: element multipliers, XP, levels and stages; defeating an enemy grants creature XP
- Saves and settings round-trip
- A full frame renders with over 200 triangles
- Audio synth produces samples
- The **full level chain**, scripted from start to Heartstone, now including the boss
- Boss: bolts can't hurt armoured bulbs; a charge followed by fire defeats it; the Heartstone stays sealed until then
- Capture needs a weakened enemy; companions kill enemies, gain XP, and persist through save and load
- Thornroot vine lets Fenna climb the Sunspire (impossible without it)
- Galecrest Gust Jump reaches the sky ledge (impossible without it)
- 28/28 tests passed at 0.2
- **0.3 additions (tested):**
  - the settings menu changes values
  - waygates glade → hub → glade, hub → caverns → hub
  - the caverns gate refuses entry until the Forest Heartstone is recovered
  - region, per-region motes and caverns flags survive save and load; the glade's cracked wall stays separate from the caverns wall
  - Warden Olm's talk replaces the attack button nearby
  - caverns chain: Stonehorn breaks the gallery wall, Fenna frees Magmaback, walking into obsidian does nothing, Quake Slam shatters it, then the Crystal Heartstone is collected
  - model import: the skinned glTF sample loads with the right triangle, joint, texture and clip counts; animation moves the skinned bone and leaves the root still; clips loop; the model renders; OBJ loads with its material colour; budget warnings work
  - an imported `mote.gltf` replaces the built-in mote in the running game; a broken file falls back to built-in art; `reloadmodels` works
- **0.4 additions (tested):**
  - capture vortex: steering the bubble into the heart captures; hands off, the creature breaks free and the world stays frozen during the vortex
  - quick-swap slots fill on rescue, transform and toggle back to Fenna, can be re-equipped from the Creatures screen, and survive save and load
  - glowgrubs: pouch pickup as Fenna, instant XP as a creature, feeding from the Creatures screen, respawn on the next visit
  - temperaments: an Aggressive Thornling engages an enemy 8 m from Fenna; a Passive one does not
  - boss face-off: plays when the Matriarch wakes, freezes the world, renders, and ends by itself
  - Prism Golem: armour ignores fire; a Quake Slam topples it; one topple can't finish it; the full caverns chain now includes beating it
- **0.5 additions (tested):**
  - Great Tree: the hub celebrates each newly returned Heartstone once (not again on later visits), and the count survives save and load
  - companion orders: on Attack, a Passive Thornling reaches an enemy 12 m away; on Hold it stays put while Fenna walks 15 m off; Follow brings it back
  - Clingtail: Fenna can't grip moss (and gets a hint); Clingtail climbs the mossy pillar, clambers on top and collects the mote there; Tongue Snap pulls in a glowgrub from 5 m; the grotto ice melts under Emberclaw and is saved separately from the glade's ice
  - Springhop: caged on the spire; Fenna's jump and Galecrest's glide plus gust both fall short of the Thunder Perch; a short coil gives a small hop; a full coil (peaks around 7.7 m) lands on the perch and collects its mote
  - lock-on strafe: holding sideways sweeps about 2 rad round the target, stays within 5.7–6.0 m, and keeps facing it within 0.02 rad
- **0.6 additions (tested):** the Mossgate Ruins chain runs through the intended routes:
  - the hub's north gate stays shut until the Crystal Heartstone is home
  - Emberclaw lights the courtyard brazier
  - Clingtail climbs the Long Wall's moss, then Emberclaw lights the wall-top brazier
  - Springhop leaps the terrace wall and lands on the terrace, then Emberclaw lights the third brazier
  - the rune seal lifts, Fenna walks in and takes the Amber Heartstone
  - all of it survives save and load
- **0.7 additions (tested):** Mirefang wakes near the cistern; raised heads ignore fire; a head slams where Fenna stands; burning dazed heads sinks all three; the seal holds until both the braziers and Mirefang are done; the full ruins chain still runs end to end, now including the fight.
- **0.8 additions (tested):**
  - as Fenna, the phantom steps have no collision
  - Lumisprite climbs all six steps jump by jump onto the 10 m Lumen Alcove and collects a mote there
  - switching back to Fenna on a step drops her through it
- **0.9 additions (tested):**
  - the hub's west gate stays shut until the Amber Heartstone is home
  - in Frostfall, Fenna can't swim the lake and is sent back with a "too cold" message
  - Frostmaw breathes a walkway of floes from the shore to the island
  - Fenna walks it and collects the Frost Heartstone, which makes four
- **0.15 additions (tested):** the Cinder Wyrm rises when Fenna stands on the mesa; earth and fire hits do nothing to the molten crust; Tidefin's bubbles cool it, Stonehorn cracks the slumped head, and it falls after three coolings; the Ember Heartstone stays sealed until then; the Wyrm's Stair appears and Fenna walks and hops down it to the south shore without touching lava.
- Screenshots reviewed (0.15): the Cinder Wyrm molten over the rim, then cooled and slumped.
- **0.16 additions (tested):** the Clockwork Seneschal wakes when Fenna enters the keep hall; plain blows do nothing; Stormtail's storm hits fill its overload and stun it; it falls after three overloads; the Clockwork Heartstone stays locked until then.
- Screenshots reviewed (0.16): the Seneschal awake in the hall (new flagstone floor), then overloaded.
- **0.17 additions (tested):** the Gloomeel wakes when Abysshell walks the bed near its burrow; plain blows do nothing; an open shell gets bitten (Abysshell loses health); a bite on a closed Shell Guard stuns it; Shell Bash beats it in three stuns; the Tide Heartstone stays clouded until then; the defeat persists through save/load.
- **0.18 additions (tested):** the Skyroot door stays sealed with six Heartstones and opens with seven; walking off an isle drops into the clouds, costs health and returns Fenna to solid ground; Galecrest rides the Gale Spout to 16 m and glides to Windward; its gust spins the vane; Stormtail bolts across all four rods and charges the storm dynamo; Springhop leaps the Ember Spire and Emberclaw lights the fire beacon; the Sky Stair appears and Fenna climbs it to the Sky Heartstone (8 of 8); save/load keeps it all.
- **0.19 additions (tested):** the Veilwing wakes when Fenna steps onto the Crown; its veil seals the Sky Heartstone; earth blows do nothing to the veiled ray; its swoop hurts; a Radiant Pulse during a swoop unveils it; Stonehorn beats it in three unveilings; the Heartstone can then be taken; the defeat persists through save/load.
- **0.20 additions (tested):** the Rootgate stays shut with seven Heartstones and opens with eight; Fenna can't pass the thorn hedge but Burrowfang tunnels under it; Fenna falls into the Thornpit and is returned, hurt; Lumisprite crosses on the phantom steps; Clingtail climbs the 9 m moss wall; the Thornwarden ignores off-element blows; matching-element hits from Emberclaw, Abysshell, Stormtail and Stonehorn broke 9 wards across 3 exposures and Stonehorn beat it; the ending screen appears; the win persists through save/load.
- Screenshots reviewed (0.20): the thorn hedge, Lumisprite on the phantom steps, the Thornwarden with its fire ward, its bare heart, and the ending panel.
- Screenshots reviewed (0.19): the veiled Veilwing circling the Crown, and the bare ray stunned inside the stone ring.
- Screenshots reviewed (0.18): the Landing over the cloud sea, Galecrest by the Gale Spout (the wind column is faint against the clouds), the Sky Stair up to the Crown, the Windward vane.
- Screenshots reviewed (0.17): the Gloomeel risen from its burrow with its lure lit (murky by design: underwater fog), then stunned beside Abysshell.
- **0.14 additions (tested):**
  - the hub's north-east gate stays shut until the Clockwork Heartstone is home
  - Tidefin dives and bubbles open Abysshell's cage on the bed; it is too light for a plate; the Undertow pushes it back out of the channel
  - Abysshell walks the bed (never swims), presses all three plates including the one at the end of the Undertow; the gate stays shut until the third
  - Abysshell climbs from the bed onto the island and into the temple for the Tide Heartstone (seven in all); plates and Heartstone survive save and load
- Screenshots reviewed (0.14): the sanctum basin, Abysshell beside a bed plate underwater, the temple gate from the water.
- **0.13 additions (tested):**
  - the hub's north-west gate stays shut until the Ember Heartstone is home
  - Stormtail's cage is inside the Old Stable stockade; Fenna can't climb the rampart
  - Stormtail perches on rods 1 to 4 in turn and charges the Lift Dynamo; the gate stays shut with one dynamo
  - the Gear Lift rises above 9 m and carries Fenna up, and she steps off onto the rampart
  - Stormtail bolts up the spire rods, charges the Gate Dynamo (gate opens) and hops onto the spire top
  - Fenna walks into the hall for the Clockwork Heartstone (six in all); dynamos, gate and Heartstone survive save and load
- Screenshots reviewed (0.13): keep courtyard with rods and rampart, Stormtail mid Bolt Dash, the spire and open hall.
- **0.12 additions (tested):** Fenna is stopped by the Ash Hollow stockade; Burrowfang burrows, can't transform or surface under the stakes, tunnels inside, pops up on the dig spot (glowgrub +1), collects the mote, tunnels back out; dug spots survive save and load.
- Screenshots reviewed (0.12): Burrowfang at the stockade, the burrow mound tunnelling toward it.
- **0.11 additions (tested):**
  - Pyrowing gets exactly two wing beats per flight (peak gain about 4.1 m, short of the mesa from the stack); Ember Dive plunges and burns an enemy where it lands
  - the hub's south-east gate stays shut until the Frost Heartstone is home, then leads to the Molten Highlands
  - lava sends Fenna back to shore with a message; Frostmaw's breath makes no floes on it
  - Fire Darts light both beacons from the shore, which wakes the Great Vent
  - Pyrowing rides the Ember Vent to 10 m, glides onto the Cinder Stack, rides the Great Vent to 15 m and glides to the mesa shrine for the Ember Heartstone (five in all); beacons and Heartstone survive save and load
- Screenshots reviewed (0.11): Highlands lava river, Pyrowing over the Cinder Stack, both beacons lit with the two updrafts, the mesa shrine.
- **0.10 additions (tested):**
  - Hailmother wakes as Fenna nears the south shore; a non-fire hit leaves her health and shell untouched
  - Emberclaw's flame melts the shell, she is exposed and takes damage, refreezes, and falls after three exposures; hail falls during the fight
  - the Frost Heartstone stays sealed while she lives and can be collected after; her defeat survives re-entering the region
- Screenshots reviewed (0.10): Hailmother shelled on the shore, Hailmother exposed with Emberclaw.
- Screenshots reviewed (0.9): Frostfall arrival, Frostmaw's floe walkway towards the island shrine.
- **After 0.8 (tested):** at stage 2, Magmaback's Dodge lays a Magma Bomb; below stage 2 it still rolls. The bomb blasts the caverns' cracked gallery wall after its fuse.
- Screenshots reviewed (0.8): phantom steps lit by Lumisprite.
- Screenshots reviewed (0.7): Mirefang's raised heads, a slammed head on the shore.
- Screenshots reviewed (0.6): ruins arrival, courtyard brazier and Long Wall breach, terrace wall, sanctum rune seal.
- Screenshots reviewed (0.5): hub after two Heartstones, companion order label, Clingtail on the mossy wall, grotto ice gate, 8-slot wheel, Springhop coiling and leaping at the perch.
- Screenshots reviewed: capture vortex, Creatures screen with slots, slot HUD, morph shell (Stonehorn, Magmaback), golem intro, beam and toppled golem.
- Screenshots reviewed: hub arrival, keeper, east gate, caverns (GameCube and N64 Retro looks), Magmaback, 7-slot wheel, model-checker preview of the sample

- **0.21 additions (tested):**
  - Save files: Pause > Save Game writes the chosen file, and autosaves then go to it. Saving over another playthrough's file needs a second press. Title > Load Game opens the file list. Continue loads the newest save. Each file's summary is read back correctly.
  - Post-game: the full-bloom homecoming happens once and survives save/load; Warden Olm's thank-you and mote-count lines appear.
  - New Game opens the storybook (Enter steps through it, Esc skips it); credits open from the title menu; tutorial hints show once each; every region has its own music track.
- **0.23 additions (tested):**
  - The full-campaign test passes: New Game to the ending in one save, with no save edits.
  - Damage per realm for the scripted (non-dodging) run after rebalancing, in hearts: glade 0.5, caverns 3, ruins 4.5, frostfall 4, highlands 5, keep 0, sanctum 1.5, sky 0, citadel 1. The script repositions between rounds in the late fights, so those numbers understate their threat.
  - Not covered: a human balance pass.
- Screenshots reviewed (0.23): Fenna before and after the model pass, and the new Stonehorn.
- **0.22 additions (tested):**
  - The map opens and closes from play and from the pause menu, and the world waits while it is open.
  - Bloom Seeds: in every realm the spots are stable between visits, on dry ground and spread apart. Walking onto them collects them; all 27 give a heart; they survive save/load.
  - Each villager's quest runs from ask to keepsake to reward, and survives save/load.
  - Pad bindings can be rebound (a button in use swaps) and persist in settings.ini.
  - Difficulty scales damage taken (0.5×/1×/1.5×) and enemy health.
  - Every sound effect produces audio.
- Gamepad remapping and the new sound effects have not been tried with a real pad or speakers; only the logic is tested.
- Polish (0.25): clip cross-fade maths (test `imported_clip_cross_fade`) and hit-stop on/off (test `hit_stop_freezes_on_landed_hits`) are tested. Rim light, dust and the transformation pop were checked in screenshots only. Camera look-ahead passes the existing camera and route tests; it has not been tried with a real pad.
- Blender models (0.24): Fenna and all 14 creatures are built from `tools/blender/models/*.py` with the `bpy` module (Blender 5.x), pass `k64_modelcheck` within budget, load in game with their clips and stage parts (test `blender_models_ship_complete`), and were reviewed in-game at all three evolution stages (`k64_shots <dir> evo 2`). The .blend files were written by the same run; they have not been opened in the Blender UI here.
- Screenshots reviewed (0.22): region maps (glade, highlands), villager Tansy, a Bloom Seed in a nook, and an evolution lineup of all 14 creatures at stages 1 to 3.
- Screenshots reviewed (0.21): storybook card, credits, Load Game menu, the hub in full bloom.

## Built
- Linux `shapebloom`: launched under Xvfb, initialised and ran until stopped. No interactive play-test was possible in this environment.
- Windows `shapebloom.exe`: cross-compiled with MinGW, statically linked PE32+ GUI binary. **Ran on real Windows (0.20+, GitHub Actions windows-latest, 2026-12-14):**
  - `k64_tests.exe` passed every test
  - `shapebloom.exe --smoke-test` created its window, used the Direct3D 11 renderer, visited every region over 630 frames, logged "SMOKE TEST PASSED" and exited with code 0
  - Not covered: interactive play with a keyboard or gamepad on Windows. Wine in the build container still crashes, so Windows runs happen only in CI.

## Not yet built
- Hand-sculpted models: Fenna and the creatures are scripted Blender models (0.24); bosses, villagers and props still use built-in primitive art
- GPU renderer backend

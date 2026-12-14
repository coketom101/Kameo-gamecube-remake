# World Design (original reconstruction content)

Hub: **Great Tree Hollow**. Each region returns a Heartstone to the hub.

| Region | Identity | Key creatures | Boss (planned) | Status |
|---|---|---|---|---|
| Enchanted Forest (Whisperwood Glade) | Starting woodland, ruins, pond grotto | Stonehorn, Emberclaw, Tidefin, Thornroot, Galecrest | Bramble Matriarch (charge cracks bark, fire burns bulbs) | **Playable**, boss built |
| Crystal Caverns | Glowing crystals, mining trench, underground lake | Magmaback (built); Burrowfang, Lumisprite (planned) | Prism Golem (built) | **First chamber playable** |
| Molten Highlands | Lava river, updrafts, beacon braziers | Pyrowing (built) | Cinder Wyrm (built) | **Playable** (0.11), boss built (0.15) |
| Clockspire Keep (renamed from "Forgotten Kingdom") | Ruined clockwork castle, lightning rods, machinery | Stormtail (built) | Clockwork Seneschal (built) | **Playable** (0.13), boss built (0.16) |
| Tidewell Sanctum (renamed from "Sunken Sanctuary") | Drowned temple basin, bed plates, undertow | Abysshell (built) | Gloomeel (built) | **Playable** (0.14), boss built (0.17) |
| Frozen Peaks | Ice caves, slippery slopes | Frostmaw | Avalanche Ram | Planned |
| Skyreach Isles (renamed from "Celestial Islands") | Rock isles over a cloud sea, wind columns, three sky beacons | Galecrest, Stormtail, Springhop | Veilwing (built) | **Playable** (0.18), boss built (0.19) |
| Briarhold (renamed from "The Dark Citadel") | The blighted final fortress: thorn hedge, Thornpit, mossy inner wall | Burrowfang, Lumisprite, Clingtail, then any four elements | The Thornwarden (built) | **Playable** (0.20), final boss built |

## Great Tree Hollow (implemented)
- A ringed clearing around the Great Tree, with eight Heartstone pedestals around the trunk. Recovered Heartstones float above their pedestal.
- Four waygates. South leads to the glade. East leads to the Crystal Caverns and stays dark until the Forest Heartstone is recovered. North and west are dormant for now.
- **Warden Olm**, the keeper: a mossy, shell-backed elder with a lantern staff. Talk to him with the attack button. His hints change with progress.
- 3 motes and 2 glowgrubs, plus a small pond.
- **Mossback Spire** (0.5): a 10 m rock lookout west of the tree. Its east face is moss that only Clingtail can climb. Springhop's cage, a mote and a glowgrub are on top.
- **Thunder Perch** (0.5): a sheer 6.3 m column north-west of the tree. It is too tall for any jump or a glide plus gust; only Springhop's Coil Leap reaches its mote and glowgrub.
- **Great Tree reaction** (0.5): each newly returned Heartstone sets off a burst of light and a message. The canopy greens and blossoms multiply with the number of Heartstones home.

## Crystal Caverns, first chamber (implemented)
- Arrive from the hub at the east end of a mining trench. Ledges climb the north side; there are two pillars, glowing crystal clusters and an underground lake to the west.
- **South-east gallery:** sealed by cracked rock (Stonehorn). Magmaback's cage is inside.
- **North-west chamber:** sealed by an obsidian barrier that only Magmaback's Quake Slam breaks. Inside, the **Prism Golem** guards the Crystal Heartstone.
- **Prism Golem:** a crystal-armoured guardian. All damage bounces off until a Quake Slam topples it, exposing its molten core for a few seconds; fire does extra damage. It takes three topples. Attacks: a sweeping prism beam at waist height (jump it), crystal shards dropped on glowing markers, and a stomp up close.
- **Mossy pillar** (0.5): the east face of the second pillar is moss; Clingtail climbs to a mote on top.
- **Lumen Alcove** (0.8): a 10 m crystal pillar against the west wall, reached by six phantom steps that only Lumisprite's glow makes solid. 2 motes and a glowgrub on top.
- **North-east grotto** (0.5): sealed by an ice wall (Emberclaw). Clingtail's cage is inside, with a mote.
- 11 motes, 4 glowgrubs, 3 Brambleblights.

## Mossgate Ruins (implemented in 0.6)
- Reached through the hub's north waygate, which opens once the Crystal Heartstone is home. Amber late-afternoon light.
- **Courtyard** (south): arrival from the hub, toppled columns, the first rune brazier, 4 motes.
- **Long Wall** across the middle: a cracked breach (Stonehorn) and a moss face at its east end (Clingtail) up to a walkway with 2 motes, a glowgrub and the second brazier.
- **Plaza:** a broken arcade whose lintel is a high walkway with 2 motes, a raised dais, and a flooded **cistern** to the east with a mote on the bottom (Tidefin).
- **Sanctum interior:** the Amber Heartstone, plus Lumisprite's cage (0.8).
- **Mirefang** (0.7): a three-headed weed serpent in the cistern. Raised heads are slick and spit water globs. A head rears, slams where Fenna stood and lies dazed; burn or hit it then (two slams per head). Its curse holds the sanctum seal until all three heads sink.
- **Sanctum terrace** (north): behind a sheer 6.9 m retaining wall that only Springhop's Coil Leap clears. It holds the third brazier and the sanctum. Its **rune seal** lifts once all three braziers burn and Mirefang is beaten; the **Amber Heartstone** waits inside.

## Briarhold (implemented in 0.20, original reconstruction)
- Reached through the Rootgate on the south side of the Great Tree once all eight Heartstones are home. A bruised violet dusk over a blighted fortress floor.
- **Thorn hedge**: a wall-to-wall stockade of briars. Burrowfang tunnels under it.
- **The Thornpit**: a chasm across the whole floor. A fall costs a heart and returns you to the lip. Six phantom steps cross it, solid only while Lumisprite glows.
- **Inner ward wall**: 9 m of stone with a mossy stretch in the middle that Clingtail climbs.
- **The Thornwarden** (final boss): stands on a mound in the inner ward, ringed by eight thorn-wrapped pillars.
  - Three heart-wards, each glowing fire, water, storm or earth. The element shifts every 6 s, and only a matching blow breaks a layer.
  - With all three broken, the seed-heart is bare for 6 s (damage capped per exposure). Three exposures beat it.
  - Thorn spikes erupt under Fenna after a 1 s warning ring.
  - Defeat triggers the ending panel. A waygate behind the arena leads home.

## Skyreach Isles (implemented in 0.18, original reconstruction)
- Reached through the Skyroot door in the Great Tree's trunk once all seven realm Heartstones are home. Bright high-altitude light; rock isles stand out of a sea of cloud (a fall costs a heart and a gust returns you to the last footing).
- **The Landing** (waygate home) joins **Galeroot** isle by the narrow Cloudspine ridge.
- Fire beacon on the **Ember Spire**, a 6.3 m stack on Galeroot: Springhop leaps it, then a fire form lights it.
- **Gale Spout**: a wind column off Galeroot's west edge. Gliding Galecrest (or Pyrowing) rides it to 16 m and glides to the **Windward** isle, where a gust spins the wind vane.
- Four lightning rods run east across a stone needle to **Thunderhead** isle and the storm beacon's dynamo.
- All three beacons raise the **Sky Stair**: eight cloud-stone steps up to **the Crown**, a ring of standing stones around the **Sky Heartstone** (the eighth; it fills the hub's empty pedestal).
- 10 motes, 3 glowgrubs, 3 enemies, 1 dig spot.
- **Veilwing** (boss, 0.19, original reconstruction): a great sky ray wrapped in whirling cloud that circles the Crown 6 m up and swoops low across it every few seconds. Blows pass through the veil; light (a Lumisprite Flare or Radiant Pulse) burns it off and the bare ray tumbles onto the Crown for 5 s of hits (capped per stun). Three unveilings beat it. Its veil wraps the Sky Heartstone until then.

## Tidewell Sanctum (implemented in 0.14, original reconstruction)
- Reached through the hub's north-east waygate once the Clockwork Heartstone is home. A deep, drowned temple basin (bed about 6 m down) under cool sea light, with broken pillars rising from the water.
- Abysshell's cage lies on the bed in the south-west; Tidefin dives to free it.
- Three heavy **bed plates**: one in open water, one in the west hollow, one at the far end of **the Undertow**, a walled channel whose current throws swimmers and divers straight back out. Abysshell walks through it.
- With all three plates down, the temple's **Tide Gate** sinks open on the island, and the **Tide Heartstone** waits inside (seven in all).
- 10 motes (three on the bed, two on the island), 3 glowgrubs, 3 enemies.
- **Gloomeel** (boss, 0.17, original reconstruction): a huge eel with a glowing lure that lives in a burrow on the bed in front of the island. It wakes when someone comes into the water within 12 m, coils back with its eyes flaring, then lunges up to 10 m. Its slick hide turns blows; a bite on Abysshell's closed Shell Guard jars its jaw and it lies stunned on the bed for 5 s (damage capped per stun). Three stuns beat it. Its lure-light holds a glamour over the Tide Heartstone until then.

## Clockspire Keep (implemented in 0.13, original reconstruction)
- Reached through the hub's north-west waygate once the Ember Heartstone is home. A ruined clockwork castle under a grey, thundery sky.
- The courtyard runs north to a sheer 9 m stone rampart with merlons. Nothing jumps, glides or leaps that high.
- **The Old Stable**: a gateless stockade west of the road. Stormtail's cage is inside, along with a mote and a dig spot. Burrowfang tunnels in.
- **Lightning rods**: three copper rods climb toward the rampart. Stormtail bolts from rod to rod and onto the **Lift Dynamo**, which sets the **Gear Lift** moving. The lift then carries anyone between the courtyard and the rampart.
- **The Clock Spire** (21.5 m) stands in the keep yard. Two more rods lead up to the **Gate Dynamo** on its top.
- With both dynamos humming, the keep hall's bronze gate opens on the **Clockwork Heartstone**.
- 10 motes (two at rod tips, one on the spire top, one in the stable), 3 glowgrubs, 3 enemies, 2 dig spots. - **Clockwork Seneschal** (boss, 0.16, original reconstruction): a brass automaton on a plinth inside the hall. It wakes when Fenna enters, plods after her and stamps out expanding shockwave rings that hurt anyone on the ground. Plain blows glance off; each storm hit adds overload, and a full gauge stuns it for 5 s of free hits (earth hits harder, capped per stun). Three overloads beat it; until then its brass lock grips the Clockwork Heartstone.

## Molten Highlands (implemented in 0.11, original reconstruction)
- Reached through the hub's south-east waygate once the Frost Heartstone is home. A volcanic upland at smoky dusk, split wall to wall by a lava river (z -26 to -2).
- Lava burns any form that touches it and sends it back to its last safe footing. Frost can't freeze it.
- Pyrowing is caged near the arrival. Its Fire Dart lights the two **beacon braziers** on basalt columns out in the lava (x ±18); nothing else can reach them.
- The **Ember Vent** (always on) lifts Pyrowing to 10 m; from there it glides onto the 6 m **Cinder Stack** mid-river.
- Lighting both beacons wakes the **Great Vent** (15 m) beside the stack. Riding it is the only way onto the 11 m **Ember Mesa**, where the **Ember Heartstone** sits in a shrine.
- 10 motes (one on the stack, one high in the Ember Vent, two on the mesa), 3 glowgrubs, 3 enemies.
- **Cinder Wyrm** (boss, 0.15, original reconstruction): a serpent of molten rock that rises from the lava beside the mesa and leans over the rim when someone stands there. Blows and fire glance off its molten crust; water or frost (Tidefin's bubbles, Frostmaw's breath) cools it to stone, and its head slumps onto the rim for 5 s, where any non-fire blow cracks it (earth hits harder, capped per cooling). It spits magma globs. Its heat seals the Ember Heartstone; once it falls, its cooled coils form the **Wyrm's Stair** from the mesa down to the south shore.
- **Burrowfang** (0.12) is caged on the mesa. **Ash Hollow**, east of the arrival, is an 8.5 m stockade with no gate: Burrowfang tunnels in for an 11th mote and a dig spot.
- **Dig spots** (0.12): 2 in the hub, 2 in the glade, 2 in the Highlands.

## Frostfall Shelf (implemented in 0.9)
- Reached through the hub's west waygate once the Amber Heartstone is home. A snowy highland with pale light, wind-carved rocks and a freezing lake in the north half.
- The lake is too cold for anyone to swim. Frostmaw (caged near the arrival) freezes floes onto it.
- The shrine island holds the **Frost Heartstone** and 2 motes; a small islet to the east has a mote and a glowgrub.
- **Hailmother** (boss, 0.10, original reconstruction): an ice-shelled snow crab at (0, 8) on the south shore, roaming x -14..14, z 0..16. Fire melts her shell; she is exposed for 6 s (capped damage per exposure), calls hail and sweeps her claws. Her frost seals the Frost Heartstone until she falls.

## Whisperwood Glade layout (implemented)
- **South:** spawn and dirt path north, with the Stonehorn cage at (-12, 22).
- **North:** a 6-unit cliff. The heroine can climb the vine at x=0, or anyone can use the four-step wooden ledge stair on the east side.
- **Plateau:** a sealed cave behind a cracked wall (Stonehorn charge) holds the Emberclaw cage.
- **West:** a stone ridge with an ice barrier (Emberclaw flame). The shrine behind it holds the Tidefin cage.
- **East pond:** a curtain wall reaches below the surface. Only Tidefin can dive under it to reach the grotto island with the Forest Heartstone.
- **Sunspire (south-east):** a stone pillar. Thornroot grows a vine from the seed socket at its base. The Galecrest cage is on top. Galecrest's Gust Jump reaches the sky ledge, which holds the Heartbloom (+1 heart).
- **Plateau boss arena:** the Bramble Matriarch at (26, -48). The Thornroot cage is nearby at (8, -52).
- **Collectibles:** 27 glimmer motes, including some on ledges, the vine, inside the cave, underwater, and in the grotto.
- **Enemies:** 6 Brambleblights.

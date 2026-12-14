# Creature Design (original reconstruction content)

All 12 creatures are **new designs** for this project. They are not recovered or recreated Rare content. The *systems* (capture, raising young creatures, evolving through battle, companions, transformation) follow publicly documented GameCube-era concepts (see HISTORICAL_EVIDENCE.md).

| # | Creature | Element | Role | Traversal | Puzzle use | Stages | Status |
|---|---|---|---|---|---|---|---|
| 1 | Emberclaw | Fire | Fast melee, Flame Breath | Sprint, pounce jump | Melts ice, burns brambles | Emberkit → Emberclaw → Infernoclaw | **Playable** |
| 2 | Magmaback | Fire | Armoured tank | Walks on cooled lava | Shatters obsidian | Cinderback → Magmaback → Calderaback | Planned |
| 3 | Pyrowing | Fire | Aerial striker | Short flight, updrafts | Lights braziers | Sparkwing → Pyrowing → Phoenixwing | Implemented (0.11) |
| 4 | Tidefin | Water | Water projectiles | Fast swim, deep dive | Submerged tunnels | Tidepup → Tidefin → Tidelord | **Playable** |
| 5 | Frostmaw | Ice | Freezing breath | Freezes water into platforms | Freezes enemies and fans | Frostcub → Frostmaw → Glaciermaw | Planned |
| 6 | Abysshell | Water | Underwater guardian | Walks on lake beds | Heavy switches | Shellet → Abysshell → Leviashell | Implemented (0.14) |
| 7 | Stonehorn | Earth | Charging bruiser | Bulldozes rubble | Breaks cracked walls | Pebblehorn → Stonehorn → Mountainhorn | **Playable** |
| 8 | Thornroot | Plant | Snaring support | Grows climbable vines | Vine bridges | Sproutling → Thornroot → Elderroot | **Playable** |
| 9 | Burrowfang | Earth | Ambush digger | Tunnels under walls | Buried switches | Diglet → Burrowfang → Quakefang | Implemented (0.12) |
| 10 | Stormtail | Storm | Lightning dasher | Chain-dash between rods | Powers machinery | Zapkit → Stormtail → Tempesttail | Implemented (0.13) |
| 11 | Galecrest | Air | Wind control | Long glide, gust jump | Windmills, clears fog | Breezling → Galecrest → Cyclonecrest | **Playable** |
| 12 | Lumisprite | Light | Healing, light | Lights dark rooms | Reveals hidden platforms | Glimmer → Lumisprite → Radiance | Planned |

## Implemented forms
- **Stonehorn** (Earth). Slow and heavy: low jump, cannot swim (deep water resets it to shore with 1 damage).
  - Horn Swipe: melee, 2 damage
  - Boulder Charge: 25 energy; breaks Cracked walls and rams enemies
  - Evolution: mossy plates (stage 1), crystal ridge (stage 2); larger, longer and stronger charge
- **Emberclaw** (Fire). Fastest runner, highest jump; hates water.
  - Claw Flurry: fast melee
  - Flame Breath: hold, drains energy; melts Ice, deals double damage to Plant enemies
  - Evolution: flame mane, then flame wings; longer breath range
- **Tidefin** (Water). Clumsy hop on land, fast swimmer (11 u/s).
  - Bubble Spit: arcing projectile
  - Deep Dive: hold Special in deep water to dive; Jump rises. The only way under the pond's curtain wall.
  - Evolution: dorsal crest, then a larger crest; faster swimming
- **Elemental chart:** Fire ×2 vs Plant and Ice; Water ×2 vs Fire; Earth ×2 vs Storm; Water ×0.5 vs Plant; Fire ×0.5 vs Water.
- **Progression:** XP from defeating enemies while transformed. Level needs (L−1)²×10 XP. Stage 1 at level 3, stage 2 at level 6. Each stage changes the model, not just numbers.

- **Thornroot** (Plant): a slow walking sapling. Thorn Lash melee. Special at a seed socket grows a climbable vine; elsewhere it's Bramble Snare (area damage, 20 energy).
- **Galecrest** (Air): a wind bird. Wing Slash is a short-range air blade. It glides very slowly (falls at 0.9 u/s), and Gust Jump gives one mid-air boost per jump.
- **Magmaback** (Fire): a hunched, knuckle-walking basalt brute with glowing magma seams. It is the slowest form, with a low jump, and it can't swim.
  - Hammer Fist: heavy melee, 2.5 damage
  - Quake Slam: 30 energy; fists overhead, then a shockwave that damages everything nearby, shatters obsidian and topples the Prism Golem
  - Evolution: basalt shoulder slabs, then magma spires
- **Clingtail** (Earth, 0.5): a low, flat cave gecko with mottled moss-green hide, amber toe pads, a curled tail and a leafy back frill.
  - Tail Whip: a spin that hits all around, 1.2 damage
  - Tongue Snap: 10 energy; snatches motes and glowgrubs in a 7 m cone, or flicks the nearest enemy
  - Climbs mossy walls (only it can) and vines, 1.5× faster than Fenna
  - Evolution: Stickling, Clingtail, Cragclinger (back frills, then amber neck fans)
- **Springhop** (Storm, 0.5): a round slate-blue storm cricket with huge folded hind legs, a yellow zig-zag stripe and spark-tipped feelers.
  - Hop Kick: a lunging double kick
  - Coil Leap: 15 energy; hold to coil (it slows down), release to leap. A full coil reaches about 7 m and thumps on landing.
  - Evolution: Hopling, Springhop, Thunderhop (wing cases, then a crest)
- **Lumisprite** (Light, 0.8): a hovering orb of warm light with four pale moth wings, feathered antennae and a wisp tail.
  - Flare: a light bolt
  - Radiant Pulse: 40 energy; heals Fenna (more at higher stages) and hits everything within 4.5 m
  - Passive glow: phantom crystal steps are solid only while Lumisprite is out
  - It glides, and can't swim
  - Evolution: Glimmer, Lumisprite, Radiance (a halo ring, then a second wing pair)
- **Frostmaw** (Ice, 0.9): a low, broad snow badger with a white-and-slate striped coat, icicle tusks and a frost-crystal mane.
  - Frost Swipe: melee
  - Freeze Breath: hold; freezes water into 2.2 m ice floes on a 2 m grid
  - Evolution: Frostcub, Frostmaw, Glaciermaw (mane crystals, then larger spires)
- **Pyrowing** (Fire, 0.11, original reconstruction): a lean ember falcon with a charcoal back, a glowing orange breast, soot-black wingtips, a three-plume crest that smoulders like a wick and a forked tail with hot tips.
  - Fire Dart (J): a long-range ember bolt (about 30 m). With no lock-on target it bends toward an unlit brazier within about 25 degrees of where Pyrowing faces.
  - Wing beats: tap jump in the air for up to two extra beats per flight (three at evolution stage 2). Glides when jump is held. No free flight.
  - Updraft riding: inside a lava updraft, gliding Pyrowing is carried up to the column's top. Other forms only get a "scorching" warning.
  - Ember Dive (K in the air, 20 energy): plunges head first and bursts into flame where it lands.
  - Evolution: Sparkwing, Pyrowing, Phoenixwing
- **Burrowfang** (Earth, 0.12, original reconstruction): a stocky, low-slung digger with dusty ochre fur, a slate shovel plate over its snout, two jutting lower fangs and huge amber digging claws.
  - Claw Rake (J): melee
  - Burrow (K on soft ground): only a moving hump of earth shows. It tunnels under **stockades** (Palisade walls), takes no damage and drains energy. K again pops it up with a shower of earth that hurts anything close. It can't come up under the stakes, and it can't dig under water or lava.
  - Dig spots: glinting mounds of turned earth in several regions. Burrowfang digs each up once for a glowgrub (or XP if the pouch is full).
  - Caged on the Ember Mesa beside the Ember Heartstone.
  - Evolution: Diglet, Burrowfang, Quakefang
- **Stormtail** (Storm, 0.13, original reconstruction): a sleek, long-bodied storm marten with slate-blue fur, a pale belly, copper-tipped ear tufts and a jagged zigzag tail whose tips glow like charged wire.
  - Spark Snap (J): a crackling bite
  - Bolt Dash (K, 15 energy): snaps along a line of lightning to the nearest copper rod within about 9 m and 37 degrees of its facing, and perches on the tip. Jump lets go. With no rod in reach it streaks straight ahead, shocking whatever it passes.
  - Perching on a dynamo's rod charges that machine (Clockspire Keep).
  - Caged in the Old Stable stockade in Clockspire Keep (Burrowfang digs in).
  - Evolution: Zapkit, Stormtail, Tempesttail
- **Abysshell** (Water, 0.14, original reconstruction): a squat deep-water walker under a heavy bell-shaped dome of teal shell, ridged like cast bronze and freckled with pale glowing spots, on four stubby pillar legs with a hooked beak.
  - Shell Bash (J): a heavy shove
  - Shell Guard (hold K): pulls in under the dome. Blows glance off while it lasts, but it shuffles slowly.
  - Too heavy to float. In deep water it sinks and walks the lake bed, clambers up steep underwater slopes and barely feels currents. Only its weight presses the sanctum's bed plates.
  - Caged on the bed of Tidewell Sanctum; Tidefin dives down and bubbles the cage open (Tidefin can now attack while diving).
  - Evolution: Shellet, Abysshell, Leviashell
- **Thornlings** (tamed companions): captured with the Spirit Lantern once a wild bramble is below 50% health. They fight in a party of 2 and evolve Thornling → Briarguard → Rosewarden.

## GameCube-era systems (implemented in 0.4)
- **Capture vortex:** a weakened wild creature hit by the Spirit Lantern opens a swirling vortex. Steer the bubble into the dark heart and hold it there while the creature tugs it away. Failing lets the creature break free.
- **Temperaments:** each Thornling is Brave, Aggressive, Timid or Passive. This changes how far it ranges to fight, how often it attacks and how hard.
- **Glowgrubs:** small glowing larvae found in every region. A transformed creature eats one on the spot for XP; Fenna can carry up to 9 and feed them from the Creatures screen. There is no hunger meter.
- **Quick-swap slots:** three forms sit on their own buttons (Z/X/C, or D-pad left / Y / D-pad right on a gamepad). Equip them from the Creatures screen.
- **Status card:** the Creatures screen shows the selected form's abilities, traversal and its next evolution stage and level.
- **Morph shell:** creature forms are drawn see-through with a small glowing Fenna inside (can be switched off in settings).

## Companion orders (0.5)
- V (gamepad Back) cycles **Follow** (temperament decides when to fight), **Attack** (fight anything within 18 m of Fenna, or her lock-on target; overrides Timid) and **Hold** (guard the spot where the order was given, defend only within 3.5 m).

## Next
- Age and trust for wild creatures.
- Tiny-critter form and the stealth puzzle; Lumisprite.

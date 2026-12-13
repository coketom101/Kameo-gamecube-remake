# Creature Design (original reconstruction content)

All 12 creatures are **new designs** for this project. They are not recovered or recreated Rare content. The *systems* (capture, raising young creatures, evolving through battle, companions, transformation) follow publicly documented GameCube-era concepts (see HISTORICAL_EVIDENCE.md).

| # | Creature | Element | Role | Traversal | Puzzle use | Stages | Status |
|---|---|---|---|---|---|---|---|
| 1 | Emberclaw | Fire | Fast melee, Flame Breath | Sprint, pounce jump | Melts ice, burns brambles | Emberkit → Emberclaw → Infernoclaw | **Playable** |
| 2 | Magmaback | Fire | Armoured tank | Walks on cooled lava | Shatters obsidian | Cinderback → Magmaback → Calderaback | Planned |
| 3 | Pyrowing | Fire | Aerial striker | Short flight, updrafts | Lights braziers | Sparkwing → Pyrowing → Phoenixwing | Planned |
| 4 | Tidefin | Water | Water projectiles | Fast swim, deep dive | Submerged tunnels | Tidepup → Tidefin → Tidelord | **Playable** |
| 5 | Frostmaw | Ice | Freezing breath | Freezes water into platforms | Freezes enemies and fans | Frostcub → Frostmaw → Glaciermaw | Planned |
| 6 | Abysshell | Water | Underwater guardian | Walks on lake beds | Heavy switches | Shellet → Abysshell → Leviashell | Planned |
| 7 | Stonehorn | Earth | Charging bruiser | Bulldozes rubble | Breaks cracked walls | Pebblehorn → Stonehorn → Mountainhorn | **Playable** |
| 8 | Thornroot | Plant | Snaring support | Grows climbable vines | Vine bridges | Sproutling → Thornroot → Elderroot | **Playable** |
| 9 | Burrowfang | Earth | Ambush digger | Tunnels under walls | Buried switches | Diglet → Burrowfang → Quakefang | Planned |
| 10 | Stormtail | Storm | Lightning dasher | Chain-dash between rods | Powers machinery | Zapkit → Stormtail → Tempesttail | Planned |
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
- **Thornlings** (tamed companions): captured with the Spirit Lantern once a wild bramble is below 50% health. They fight in a party of 2 and evolve Thornling → Briarguard → Rosewarden.

## Next (GameCube-era systems)
- **Capture bubble:** weaken a wild creature, then trap and bind it. Some creatures are rescued, others captured.
- **Two companions:** summon up to two creatures that fight alongside Fenna, with simple commands (follow, attack, hold).
- **Feeding / training areas:** raise young creatures. A collection menu shows stats and the next stage.

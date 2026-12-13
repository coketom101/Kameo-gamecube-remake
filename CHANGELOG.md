# Changelog

## 0.3.0 (2026-12-13)
- **In-game settings menu:** look, CRT, glow, dither, FPS cap, volumes, mouse sensitivity, invert Y, auto camera, screen shake, large text, high-contrast HUD and game speed. Includes a **Controls** screen for rebinding 17 actions.
- **Great Tree Hollow hub** (original): the Great Tree, eight Heartstone pedestals, four waygates and Warden Olm, a keeper you can talk to. Recovered Heartstones float above their pedestals.
- **Waygates and regions:** walk into a gate to travel between the glade, the hub and the caverns. The east gate stays dark until the Forest Heartstone is recovered; north and west are dormant. Each region shows a title card on arrival.
- **Crystal Caverns, first chamber:** underground lighting and fog, glowing crystals, a lake, ledges, 9 motes and 3 enemies.
  - A Stonehorn-sealed gallery holds the new creature's cage.
  - An obsidian-sealed chamber holds the **Crystal Heartstone**.
- **Magmaback** (original heavy-brute form, Fire): slow and strong, with a Hammer Fist attack. Its Quake Slam shockwave hurts enemies and shatters obsidian. The transformation wheel and number keys now cover 7 forms (keys 1–7).
- **Saves** now store the current region, motes for each region, and the caverns puzzle flags. Older saves still load.
- **Model import pipeline:**
  - glTF 2.0 (.glb/.gltf) with textures, skinning and animation clips; OBJ for static props.
  - Files in `assets/models/` replace the built-in art. The `reloadmodels` console command reloads them.
  - `k64_modelcheck` tool and `MODELING_GUIDE.md` (Blender workflow and GameCube-era budgets).
- Research: NeoGamer prototype-footage compilation added to `HISTORICAL_EVIDENCE.md` as a second-hand source.
- 37 headless tests.

## 0.2.0 (2026-12-13)
- **Bramble Matriarch boss** (Enchanted Forest). A Stonehorn charge cracks the bark on a seed bulb, then the exposed bulb must be burned with fire before it regrows. She fights with thorn volleys, a slam shockwave (jump to avoid) and minion summons. The Heartstone stays sealed until she is defeated.
- **Spirit Lantern capture** (Fenna's Special): weaken a wild bramble, then bubble it to tame it as a Thornling.
- **Two companions:** tamed Thornlings follow Fenna and fight, gain XP and evolve (Thornling → Briarguard → Rosewarden). Up to 6 can be kept, 2 in the party.
- **New transformations:**
  - Thornroot (Plant): Vine Sprout grows a climbable vine from seed sockets; Bramble Snare is an area attack.
  - Galecrest (Air): long glide; Gust Jump is a mid-air second jump.
- New glade area: the Sunspire pillar (vine puzzle), the Galecrest cage, and a sky ledge with a Heartbloom (+1 heart).
- Creature collection screen in the pause menu. The transformation wheel now has 6 slots; keys 1–6.
- 28 headless tests.

## 0.1.0 (2026-12-13)
- First playable build: Whisperwood Glade test level with heroine Fenna and the Stonehorn, Emberclaw and Tidefin transformations.
- Software renderer with GameCube-era, N64 Retro and Enhanced presentation modes; CRT filter.
- Puzzles: cracked wall, ice barrier, underwater passage. Thorn-cage rescues, Brambleblight enemies, creature XP and evolution.
- Saves and autosave, menus, transformation wheel, debug console, crash log, gamepad support.
- 22 headless tests; Linux and Windows (MinGW) builds.
- Research archive and project documentation.
- Direction changed from N64-era to GameCube-era design at Thomas's request.

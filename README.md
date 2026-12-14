# Shapebloom: Fenna and the Great Tree

_Working title until 0.18 was "Kameo 64: Recompiled & Restored". Thomas approved the rename on 2026-12-14 so the game carries an original name._

A non-commercial fan homage that imagines the creature-transformation adventure Rare was developing around 1999 to 2002. It is built as a native PC game, styled after the GameCube era, with an optional N64-style "retro" look.

**Important:**
- This project contains **no** original Rare or Microsoft code, data, art, audio or characters. No N64 or GameCube build of Kameo is publicly available, so nothing is recompiled. See HISTORICAL_EVIDENCE.md.
- The heroine (Fenna), all creatures, the world, the story, the textures, the models, the sound and the music are **original** work for this project. Only publicly documented *game mechanics* (capturing, evolving, companions, transformation) inform the design.
- Not affiliated with or endorsed by Rare or Microsoft.

## Status (prototype 0.1)
Playable today, built and tested headless:
- A forest test level (Whisperwood Glade)
- The heroine can run, jump, glide, swim, climb, dodge and fire magic bolts
- Three transformations: Stonehorn, Emberclaw and Tidefin
- Thorn-cage creature rescue
- Elemental puzzles (cracked wall, ice barrier, underwater passage)
- Brambleblight enemies with elemental weaknesses
- Creature XP, levels and evolution stages
- Glimmer-mote collectibles and a Heartstone goal
- Three save files plus autosave, a Load Game menu, main and pause menus, a debug console
- A region map, villager side quests, 27 hidden Bloom Seeds
- Difficulty (Gentle, Normal, Fierce) and gamepad remapping
- Three presentation modes

See PROJECT_STATUS.md for the full status.

## Controls (defaults; rebind keys and gamepad buttons in Settings > Controls)
| Action | Keyboard / mouse | Gamepad |
|---|---|---|
| Move / camera | WASD / mouse or arrow keys | Left / right stick |
| Jump (hold in air to glide) | Space | A |
| Attack | J / left click | X |
| Special (Fenna: Spirit Lantern capture; creatures: Charge, Flame Breath, Dive, Vine Sprout, Gust Jump, Quake Slam, Tongue Snap, Coil Leap) | K / right click | B |
| Dodge roll | L | LB |
| Lock on (left/right circle-strafes) | F / middle click | LT |
| Transformation wheel (hold, point, release) | Q | RB |
| Quick-swap form slots | Z / X / C | D-pad left / Y / D-pad right |
| Companion order (Follow, Attack, Hold) | V | Back |
| Region map | M | Right stick click |
| Walk | Left Ctrl | Left stick click |
| Direct transform | 1 Fenna, 2 Stonehorn, 3 Emberclaw, 4 Tidefin, 5 Thornroot, 6 Galecrest, 7 Magmaback, 8 Clingtail, 9 Springhop, 0 Lumisprite, - Frostmaw, = Pyrowing, [ Burrowfang, ] Stormtail, \\ Abysshell | |
| Pause | Esc | Start |
| Presentation / CRT / dither / filter | F2 / F3 / F4 / F5 | |
| Fullscreen / screenshot / console | F11 / F12 / F1 or ` | |

## Presentation modes
- **GameCube Era** (default): 640×480, 4:3, 60 FPS, bilinear filtering, glow, higher-detail models and textures.
- **N64 Retro**: 320×240, 30 FPS, RGB555 dithering, three-point filtering, chunkier assets.
- **Enhanced Wide**: configurable resolution (default 960×540), fps cap (default 120).
- CRT scanline filter: optional in every mode.

Build instructions: BUILD.md.

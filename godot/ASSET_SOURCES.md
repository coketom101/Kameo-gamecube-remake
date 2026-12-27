# Where the Godot version's assets come from

Nothing here comes from Rare, Microsoft or any released or unreleased Kameo build.

## Free third-party assets
| File | Source | Author | Licence |
|---|---|---|---|
| `assets/textures/free/grass.png` | [Leafy Grass](https://polyhaven.com/a/leafy_grass), Poly Haven | Charlotte Baglioni | CC0 |
| `assets/textures/free/path.png` | [Forest Sand 01](https://polyhaven.com/a/forrest_sand_01), Poly Haven | Rob Tuytel | CC0 |
| `assets/textures/free/rock.png` | [Marble Cliff 01](https://polyhaven.com/a/marble_cliff_01), Poly Haven | Amal Kumar | CC0 |
| `assets/textures/free/sand.png` | [Coast Sand 01](https://polyhaven.com/a/coast_sand_01), Poly Haven | Rob Tuytel | CC0 |
| `assets/textures/free/bark.png` | [Tree Bark 03](https://polyhaven.com/a/tree_bark_03), Poly Haven | Rob Tuytel | CC0 |
| `assets/textures/free/canyon_rock.png` | [Cliff Side](https://polyhaven.com/a/cliff_side), Poly Haven | James Ray Cock, Jenelle van Heerden, Dario Barresi | CC0 |
| `assets/textures/free/canyon_ground.png` | [Mud Cracked Dry 03](https://polyhaven.com/a/mud_cracked_dry_03), Poly Haven | Dario Barresi, Dimitrios Savva | CC0 |
| `assets/textures/free/canyon_path.png` | [Worn Rock Natural 01](https://polyhaven.com/a/worn_rock_natural_01), Poly Haven | Rob Tuytel, Dimitrios Savva | CC0 |
| `assets/textures/free/cave_rock.png` | [Dry Riverbed Rock](https://polyhaven.com/a/dry_riverbed_rock), Poly Haven | Amal Kumar | CC0 |
| `assets/textures/free/ruin_floor.png` | [Monastery Stone Floor](https://polyhaven.com/a/monastery_stone_floor), Poly Haven | Amal Kumar | CC0 |
| `assets/fonts/fredoka-*.woff2` | Fredoka, from the `@fontsource/fredoka` npm package | The Fredoka Project Authors | SIL OFL 1.1 (`fredoka-OFL.txt`) |
| `assets/fonts/berkshire-swash-*.woff2` | Berkshire Swash, from the `@fontsource/berkshire-swash` npm package | Astigmatic | SIL OFL 1.1 (`berkshire-swash-OFL.txt`) |

| `assets/audio/music_title.ogg` | "Heroes Theme", first published on opengameart.org | Alexandr Zhelanov | [CC-BY 3.0](https://creativecommons.org/licenses/by/3.0/) |
| `assets/audio/music_quiet.ogg` | "Mystical Theme", first published on opengameart.org | Alexandr Zhelanov | CC-BY 3.0 |
| `assets/audio/music_battle.ogg` | "Heroic Minority", first published on opengameart.org | Alexandr Zhelanov | CC-BY 3.0 |
| `assets/audio/music_boss.ogg` | "Battle in the winter", first published on opengameart.org | Johan Brodd | CC-BY 3.0 |
| `assets/audio/music_canyon.ogg` | "Steeps of Destiny", first published on opengameart.org | Alexandr Zhelanov | CC-BY 3.0 |
| `assets/audio/music_deep.ogg` | "Mystical Caverns", first published on opengameart.org | MichaelTheCrow | CC-BY 3.0 |
| `assets/audio/music_village.ogg` | "Lazy Day", first published on opengameart.org | FoxSynergy | CC-BY 3.0 |
| `assets/audio/music_glade.ogg` | "Danza del bosque", first published on opengameart.org | xXUnderTowerXx | [CC-BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) |
| `assets/audio/music_ruins.ogg` | "Ruinous Laments", first published on opengameart.org | Eliot Corley | CC-BY-SA 3.0 |
| `assets/audio/` quake, blast, whirl, gather, ultra, shimmer, heal, levelup, victory, summon, swing, swing2, clang, thud, crystal, beam (`.ogg`) | the CC0 sounds in the `@fastmotion/sfx` 0.7.0 npm package | see that package | CC0 |

The nine tunes were taken from Ubuntu's `edgar-data` package (the free game "The Legend of Edgar"), whose `copyright` file
gives the authors and licences above. `tools/audio.py` cut them into loops and set their loudness; those are our only
changes. CC-BY and CC-BY-SA ask for credit, which the game gives on its Credits screen. The changed "Danza del bosque" and "Ruinous Laments" loops are shared under CC-BY-SA 3.0 too.

The ten photo textures are repainted by `tools/free_textures.py`: their cracks and grain are kept, their colours are
replaced with the game's palette.

## Motions and the base figure (preview 10)
| Files | Source | Author | Licence |
|---|---|---|---|
| people's motions in `tools/motion/src/` | "KayKit Character Animations", from the npm package `@nice2dev/assets-3d-games` 1.1.0 | Kay Lousberg | CC0 |
| people's, animals' and monsters' motions in `tools/motion/src/` | Quaternius' animated packs, from the npm package `@netforge/asset-library-files` 0.2.0 | Quaternius | CC0 |
| `tools/character/src/human.npz` (body, tights and shape targets) | MakeHuman / MPFB data, from the PyPI package `anny` 0.6.2 | the MakeHuman team | CC0 |

Only the movement was taken from the first two, not their models. `tools/motion/build.py` fits it to our own skeletons.
Fenna's figure is reshaped from the third by `tools/character/`; her face, hair, clothes, wings and colours are our own design.

## Made for this project (original reconstruction)
| Files | Made by |
|---|---|
| `assets/models/*.glb` and their `_a`, `_n`, `_m` textures | `tools/sculpt/build.py` (sculpted, rigged, animated and texture-baked by script) |
| `assets/models/fenna.glb`, `fenna_*` | `tools/character/build.py` (Blender), then `tools/motion/build.py` |
| `assets/kits/*.glb` | `tools/sculpt/kits.py` (horns, wings, tails and back pieces for fusions) |
| `assets/props/*.glb` | `tools/sculpt/props.py`, `tools/sculpt/ruins_props.py`, `tools/sculpt/village_props.py` |
| `assets/world/*` | `tools/worldgen.py` (glade), `tools/canyongen.py` (canyon and cave), `tools/ruinsgen.py` (ruins), `tools/villagegen.py` (village) |
| other `assets/textures/*.png` | `tools/textures.py` |
| `assets/audio/*.wav` | this project's own C++ synthesiser (`src/audio/synth.cpp`) |
| `assets/icon_192.png` | a render of the game's own Fenna portrait |

## Reference only
Stills from a video of an unreleased Kameo prototype, supplied by the project owner, were looked at for the general style
of the period and for which mechanics it shows. Nothing from it is in the game.

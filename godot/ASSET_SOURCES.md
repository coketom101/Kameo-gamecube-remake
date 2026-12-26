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
| `assets/fonts/fredoka-*.woff2` | Fredoka, from the `@fontsource/fredoka` npm package | The Fredoka Project Authors | SIL OFL 1.1 (`fredoka-OFL.txt`) |
| `assets/fonts/berkshire-swash-*.woff2` | Berkshire Swash, from the `@fontsource/berkshire-swash` npm package | Astigmatic | SIL OFL 1.1 (`berkshire-swash-OFL.txt`) |

The five photo textures are repainted by `tools/free_textures.py`: their cracks and grain are kept, their colours are
replaced with the game's palette.

## Made for this project (original reconstruction)
| Files | Made by |
|---|---|
| `assets/models/*.glb` and their `_a`, `_n`, `_m` textures | `tools/sculpt/build.py` (sculpted, rigged, animated and texture-baked by script) |
| `assets/props/*.glb` | `tools/sculpt/props.py` |
| `assets/world/*` | `tools/worldgen.py` |
| other `assets/textures/*.png` | `tools/textures.py` |
| `assets/audio/*` | this project's own C++ synthesiser (`src/audio/synth.cpp`) |
| `assets/icon_192.png` | a render of the game's own Fenna portrait |

## Reference only
Stills from a video of an unreleased Kameo prototype, supplied by the project owner, were looked at for the general style
of the period and for which mechanics it shows. Nothing from it is in the game.

# Asset Manifest

Every asset is original and generated in code. No external or proprietary assets are used.

| Asset | Source | Status |
|---|---|---|
| Textures (grass, path, bark, leaves, stone, cracked stone, ice, water, thorn, spark, cloud, moss, crystal, vine) | `src/render/textures.cpp`, procedural value noise | Placeholder; final versions to be hand-painted at 32/64 px |
| Fenna, Stonehorn, Emberclaw, Tidefin, Brambleblight, thorn cage, mote, Heartstone models | `src/game/models.cpp`, built from primitives | Placeholder; final versions are low-poly hand-modelled (glTF pipeline planned) |
| Terrain, cliffs, ledges, pond, trees, grass tufts, mountains | `src/game/world.cpp` | Placeholder layout geometry |
| UI font (5×7) and hearts | `src/render/font.cpp` | Original pixel font |
| SFX (18) and music (title and glade themes) | `src/audio/synth.cpp`, synthesised; melodies composed for this project | Placeholder; final versions to use a sample-based orchestral set |

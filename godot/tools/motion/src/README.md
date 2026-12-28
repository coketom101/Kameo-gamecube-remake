# Free animation sources

Each `.npz` holds the skeleton and the clips of one free model, sampled at 30 frames a second. No meshes or textures are kept.

| Files | From | Licence |
|---|---|---|
| kaykit_medium, kaykit_large | KayKit Character Animations by Kay Lousberg (kaylousberg.com), through npm `@nice2dev/assets-3d-games` 1.1.0 | CC0 |
| adventurer, wolf, fox, stag, triceratops, trex, raptor, wyvern, dragon, bat, frog, yeti | Quaternius animal, monster and character packs (quaternius.com), through npm `@netforge/asset-library-files` 0.2.0 | CC0 |

`decode.cjs` turns a GLB into JSON (needs `meshopt_decoder.cjs` from the MIT-licensed `meshoptimizer` package):
`node decode.cjs meshopt_decoder.cjs in.glb out.json`. `../pack.py` packs the JSON files into the `.npz` files.

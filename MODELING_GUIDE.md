# Modeling guide: making GameCube-era models for the game

This guide explains how to build a character, creature or prop in Blender and get it into the game. The game loads it in place of the built-in placeholder art.

The importer is in `src/render/modelimport.*`. These are all covered by tests: loading, skinning, animation playback, replacing the built-in art, and a bad file falling back to the built-in model.

## 1. The short version

1. Model, rig and animate in Blender (4.x or newer). 1 Blender unit = 1 metre. The character faces the viewer in **Front view** (numpad 1). The origin sits on the ground between the feet.
2. Export with **File > Export > glTF 2.0**, format **glTF Binary (.glb)**.
3. Name the file after the model it replaces (see the table below), for example `stonehorn.glb`.
4. Check it: `k64_modelcheck stonehorn.glb --kind creature`. This prints its stats, checks the budget and writes `preview.bmp` with four views.
5. Copy it into `assets/models/` next to `shapebloom.exe`. Start the game, or open the console with the backtick key and type `reloadmodels`.

If a file fails to load, the game keeps the built-in model and writes the reason to `shapebloom.log`.

## 2. File names

| File name (.glb / .gltf / .obj) | Replaces | Kind for budget |
|---|---|---|
| `fenna` | Fenna, the heroine | hero |
| `stonehorn`, `emberclaw`, `tidefin`, `thornroot`, `galecrest`, `magmaback`, `clingtail`, `springhop`, `lumisprite`, `frostmaw`, `pyrowing`, `burrowfang`, `stormtail`, `abysshell` | Playable creatures (all 14) | creature |
| `bramble` | Bramble enemy (also used for tamed Thornlings, tinted green) | enemy |
| `cage`, `mote`, `heartstone` | Props | prop |

If more than one format exists, `.glb` wins over `.gltf`, which wins over `.obj`.

## 3. Budgets (GameCube era, 2001–2002)

These are **project budgets**. They are meant to make new art sit well next to games of that period. They are based on approximate figures from the polycount.com community: Mario in *Super Mario Sunshine* about 1,500 polygons, Link in *The Wind Waker* about 2,800, Jak in *Jak and Daxter* (PS2) about 4,000. Source: the project's research notes in `/mnt/project-files/kameo64/research/`.

| Kind | Triangles | Textures | Texture size | Joints |
|---|---|---|---|---|
| hero | 2,500 to 4,000 | up to 4 | 256 px max | up to 48 |
| creature | 1,000 to 3,500 | up to 3 | 256 px max | up to 40 |
| boss | up to 8,000 | up to 6 | 256 px max | up to 64 |
| enemy | 600 to 1,500 | up to 2 | 128 px max | up to 24 |
| prop | up to 800 | up to 2 | 128 px max | up to 8 |

`k64_modelcheck` flags anything over these limits. It exits with code 2 if the model is over budget, so it can be used in scripts.

**Textures**
- Use power-of-two sizes: 64, 128 or 256 px. Anything else is shrunk to the nearest power of two on load.
- Use one base-colour texture per material, saved as PNG (or JPEG, TGA, BMP).
- Paint lighting and detail into the texture in a soft, hand-painted way. Normal, metal and roughness maps are ignored. The renderer uses vertex lighting, like games of the time.
- Vertex colours are supported. They multiply the texture, which suits baked shading or ambient occlusion.

**Transparency**
- For leaves, feathers and fur cards, set the material's Blend Mode to **Alpha Clip**. This gives hard edges and costs little.
- For soft see-through parts such as wings or glows, use **Alpha Blend**. Keep these surfaces small.
- Tick **Backface Culling** off on the material for single-sided cards. The importer reads the glTF `doubleSided` flag.

## 4. Blender setup

**Scale and orientation**
- Use metres. Fenna is about 1.6 m tall, Stonehorn about 1.8 m, Magmaback about 2.2 m.
- Model the front facing **-Y** in Blender, which is what you see in Front view. The exporter turns Blender's -Y into glTF +Z, and the game turns that around to face its own forward direction. Nothing needs rotating by hand.
- Put the origin on the ground between the feet, then apply all transforms (Ctrl+A > All Transforms) before rigging.

**Rigging**
- One armature per file. Only the first skin in a file is used.
- Use up to 4 bone influences per vertex. Weights are normalised on import.
- Keep the bone count inside the budget. A simple quadruped needs about 15 to 25 bones.

**Animations**

Each Blender **Action** exports as one animation clip. Name your actions with these names, in any letter case:

| Clip | Played when |
|---|---|
| `idle` | standing still (also the fallback for anything missing) |
| `walk`, `run` | moving slowly or quickly |
| `jump`, `fall` | in the air |
| `glide` | gliding (Fenna, Galecrest) |
| `swim` | swimming or diving |
| `climb` | climbing vines |
| `dodge` or `roll` | the dodge roll |
| `charge` | Stonehorn's charge (falls back to `run`) |
| `hurt` | taking a hit |
| `attack` | basic attack; played once, stretched over the attack's length |
| `special` | special ability; played once, stretched over the ability's length |

Loops should start and end on the same pose. Linear and step keys play exactly. For cubic (Bézier) keys only the key values are used, so add keys where the curve matters, or bake the action.

**Evolution stages**

Creatures grow through three stages. To add parts that only appear after evolving, put `_stage1` or `_stage2` in the object, mesh or material name, for example `crest_stage1` or `spikes_stage2`. The game also scales creatures up a little at each stage.

## 5. Export settings (File > Export > glTF 2.0)

- **Format:** glTF Binary (.glb). This is one file with textures inside. "glTF Separate" works too: keep the `.gltf`, `.bin` and textures together.
- **Include:** Selected Objects (select the mesh and its armature).
- **Transform:** +Y Up, on (the default).
- **Data > Mesh:** Apply Modifiers, UVs and Normals on. Turn vertex colours on if you painted them.
- **Data > Armature:** Export Deformation Bones Only, on.
- **Animation:** on, exporting Actions, with "Always Sample Animations" on if you used constraints or IK.
- **Compression:** off. Draco-compressed files are not supported.

**OBJ** (static props only): File > Export > Wavefront (.obj) with Forward = -Z and Up = Y. Include UVs, normals and materials, and keep the `.mtl` file and textures next to the `.obj`. OBJ has no bones or animation.

## 6. What the importer does not support (yet)

- Morph targets / shape keys (ignored)
- More than one skin per file, and more than one UV set (only the first is used)
- Draco or meshopt compression, KTX2/Basis textures
- Cameras, lights and PBR channels other than base colour and emission

Material name tags the importer does read:
- `_stage1` / `_stage2`: the part only shows once the creature has evolved that far.
- `glow` anywhere in the name (or an emissive colour in the material): the part is drawn full-bright, unlit by the sun. Use it for eyes, magma, embers and light.

## 7. Rules for this project

- **Original designs only.** Do not trace, rip or recreate models, textures or animation from Kameo or any other game. That includes the leaked or prototype material discussed in `HISTORICAL_EVIDENCE.md`.
- Third-party assets are only allowed if their licence permits use and redistribution. Record each one in `ASSET_MANIFEST.md` with its source and licence.
- Mark new art in `ASSET_MANIFEST.md` as "original reconstruction".

## 8. The scripted Blender models (tools/blender)

Fenna and all 14 creatures shipped in `assets/models/` are built by Python scripts that drive Blender, so every model can be rebuilt, tweaked and re-exported in one command:

```
blender --background --python tools/blender/build.py -- all          # or: -- frostmaw pyrowing
python tools/blender/build.py all                                    # same, with the `bpy` pip module
```

Each run writes `assets/models/<name>.glb` (what the game loads) and `art/blender/<name>.blend` (open it in Blender to look, re-pose or hand-edit). Check a result with `k64_modelcheck assets/models/<name>.glb --kind creature --out preview.bmp [--clip walk]`.

- `tools/blender/k64blend.py` is the small toolkit: `Model.bone()` places joints in game space (metres, +Y up, facing -Z), `Model.part(bone, stage, at)` starts shapes on a bone (and gates them to an evolution stage), and `sphere`, `cyl`, `box`, `seg`, `chain` and `fin` add painted shapes. Every colour becomes a 32 px painted swatch with soft noise and a top-lit gradient in one 256 px atlas. `Model.glows(colour, ...)` marks colours as full-bright.
- Animation clips are keyframed in the scripts (`action()`), with shared sets for four-legged creatures (`quad_anims`), upright ones (`biped_anims`) and birds (`bird_anims`). Rotations are in degrees about the game's X / Y / Z axes.
- `tools/blender/models/<name>.py` holds one model each. The designs are original and match the built-in art in `src/game/models.cpp`, with more detail.

These models are scripted, not sculpted: they are built from rounded primitives and painted swatches, which suits the 2001-02 look but is not hand-made art. A hand-modelled replacement with the same file name and clip names drops straight in.

## 9. Reference samples

`assets/models/samples/` holds two tiny reference files used by the tests:
- `sprout_sample.gltf`: a skinned, textured stalk with two joints and `idle` and `run` clips. It is generated by `tools/make_sample_gltf.py`, which is a readable example of a valid skinned glTF.
- `crate_sample.obj` / `.mtl`: a static prop.

To see the pipeline in action, copy `sprout_sample.gltf` to `assets/models/mote.gltf` and run the game. The glimmer motes become swaying sprouts.

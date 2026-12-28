# Shapebloom, Godot version

Rootholm, the village where the waygates meet, and three regions round it (Whisperwood Glade, Sunfall Canyon with its cave, and Moonfall Ruins at night), in Godot 4.8 for Windows and Android. The C++ game in the repository root
is unchanged and still has the whole campaign.

```
godot --path godot                                            # play (--import once first on a fresh clone)
godot --path godot -- --touch                                 # play with the phone's touch controls on a PC
godot --headless --path godot --fixed-fps 60 --audio-driver Dummy -s tests/route.gd     # plays the whole region, 32 checks
godot --headless --path godot --fixed-fps 60 --audio-driver Dummy -s tests/mechanics.gd -- [boss pouch ...]   # each mechanic, all if none named
godot --headless --path godot --fixed-fps 60 --audio-driver Dummy -s tests/canyon.gd -- [gate burrow karst ...]  # the same for the canyon and cave
godot --headless --path godot --fixed-fps 60 --audio-driver Dummy -s tests/canyon_route.gd  # walks the canyon and cave from gate to Heartstone
godot --headless --path godot --fixed-fps 60 --audio-driver Dummy -s tests/ruins.gd -- [gate roots rods dusk ...]  # the ruins
godot --headless --path godot --fixed-fps 60 --audio-driver Dummy -s tests/ruins_route.gd  # walks the ruins from gate to Heartstone
godot --headless --path godot --fixed-fps 60 --audio-driver Dummy -s tests/village.gd -- [gates talk garden forge ...]  # the village and its quests
godot --headless --path godot --fixed-fps 60 --audio-driver Dummy -s tests/village_route.gd  # walks every road in the village
godot --headless --path godot --fixed-fps 60 --audio-driver Dummy -s tests/bonds.gd -- [bond team fusing powers ...]  # team attacks and fusions
godot --headless --path godot --fixed-fps 60 --audio-driver Dummy -s tests/story.gd -- [opening bosses stones ending ...]  # the story scenes
godot --path godot --fixed-fps 60 -s tests/story_shots.gd -- outdir [opening maw ending ...]  # a picture of every shot of a scene
godot --path godot --fixed-fps 60 -s tests/play_shots.gd -- outdir [names]              # in-game screenshots
godot --path godot --fixed-fps 24 -s tests/clip.gd -- outdir run|fight|wall|flame|swim|pouch|catch|evolve|cling|fly|bomb|boss|giants|powers|golem|guard|h_a|h_b|h_c|h_foes  # frames for a gameplay clip
godot --path godot -s tests/viewer.gd -- out.png fenna:idle:0:20 stonehorn              # character viewer
godot --headless --path godot --export-release Windows        # to build/windows
godot --headless --path godot --export-debug Android          # to build/android, needs an Android SDK and a debug keystore
```

Fenna and the villagers: `python3 tools/character/build.py fenna` (also `fenna_trail`, `fenna_dawn`, `tansy` and the others) builds the model in Blender, then `python3 tools/motion/build.py fenna` gives it its clips. `tests/gait.gd` checks that everybody's feet move the right way.

The other models are scripts too. `python3 tools/sculpt/build.py emberclaw` (needs the `bpy`, `scikit-image`, `scipy` and `pillow` packages)
builds a signed-distance clay sculpt, reduces it to a game mesh, and bakes colour, normal and gloss textures from the
sculpt. Set `TEX=512` for quick tries. `tools/sculpt/props.py` does the same for trees and rocks, `tools/worldgen.py`, `tools/canyongen.py`, `tools/ruinsgen.py` and `tools/villagegen.py` for the land. `tools/sculpt/coat.py` adds locks of fur, feathers, leaves, wing skin and blinking lids. Run `tools/motion/build.py` for the model afterwards.
What the villagers say and ask for is in `scripts/quests.gd`. The bond, the team attacks and the fusions are in `scripts/bonds.gd`, the story scenes in `scripts/story.gd`.
A fusion without a sculpt of its own is put together by `scripts/mix.gd` from the leader's model and the pieces in `assets/kits`, which `python3 tools/sculpt/kits.py` makes.

Balance lives in `scripts/elements.gd` (levels, shapes, shells) and `scripts/forms.gd` (movement, move names); what each power
does is in `scripts/powers.gd`. `tools/audio.py` prepares the music and the free sound effects.

Asset origins and licences: [ASSET_SOURCES.md](ASSET_SOURCES.md).

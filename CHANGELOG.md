# Changelog

## Godot preview 12 (2026-12-28): Creatures with human-like bodies
Thomas asked for creatures that are more human while keeping a creature feel. All designs are an original reconstruction. The detailed painted look stays.
- **All twelve creatures redesigned.** They stand upright, with muscles, arms, hands and clothes, and keep their heads, horns, claws, fins, wings and tails: Stonehorn a mountain warrior, Emberclaw a fire fox fighter, Tidefin a river guardian, Clingtail a climber in a scarf, Galecrest a winged hawk knight, Lumisprite a moth sprite, Magmaback a lava smith, Burrowfang a miner, Frostmaw a snow wrestler, Karstback an old tortoise warrior, Thornroot a stag guardian and Stormtail a storm runner.
- **Seven special fusions follow:** Blazecrest, Grovehorn, Stormfin, Forgefang, Auroramane, Briardrake and Bastionback stand like people and carry parts of both creatures.
- **Enemies too.** The four Thornling kinds are thorn goblins with arms and claws, Dustscale a lizard raider, Voltick a beetle knight with four arms, and Gloomflit a bat thief. They are fought as before.
- **Upright motions:** walking, running, punches, kicks, jumps, flying, climbing, swimming and digging, from the free KayKit and Quaternius clips and our own. Some attacks have new names, such as Stone Fists, Talon Strike, Icicle Claws and Rampart Fists.
- Camera, size, portraits and touch buttons fit the new bodies.
- Bramblemaw, the boss with three heads, is still a beast: its fight is built on the three heads.
- For developers: `tools/sculpt/hero.py` is the shared body; `hero.based_on` makes a fusion from its leader.

## Godot preview 11 (2026-12-27): Everyone remade
All designs are an original reconstruction.
- **Fenna looks human.** Natural proportions, longer hair with a braid, and wings that show only while she is in the air.
- **Three outfits:** the green Trail Coat she starts in, the blue Leaf Tunic and the Dawn Festival tunic. The Outfit button in the pause menu changes them; the choice is saved.
- **The five villagers remade in Blender** with new clothes and faces that blink, speak and show their mood.
- **Every creature, enemy, boss and special fusion re-sculpted.** Bodies are smoother, with a pass of fine detail on each surface: locks of fur, layered feathers, wing skin, leaves, bark, wrinkled hide, scales and cracked stone.
- **Creatures blink**, fusions of two or three included.

## Godot preview 10 (2026-12-27): Fenna remade, and everybody walks forward
- **Fixed: Fenna and most creatures walked backwards.** The hand-written motions swung hanging limbs the wrong way. A new test (`tests/gait.gd`) measures the feet of every character, so it cannot come back unseen.
- **Real motions for every creature.** Free (CC0) motions by Kay Lousberg and Quaternius, fitted to every skeleton by our own tools, with our own where nothing free fits. Fenna has 39: walk, run, sneak, sidesteps, steps back, rolls in four directions, attack chains, hurt, falling down and more. Feet keep pace with the ground.
- **Striking while running.** Attacks, throws and flinches play on the upper body while the legs keep going.
- **Fenna remade in Blender.** A new body, face, layered hair, woven tunic, leaf skirt, stitched boots, wings and lantern, with fine relief painted for each material. Her body starts from the free (CC0) MakeHuman figure, reshaped to our own design. She blinks, smiles, cheers and looks fierce when she strikes.
- The other characters keep their earlier sculpts for now; they follow in the same way.

## Godot preview 9 (2026-12-26): Any two, any three
Almost every creature can now fuse with any other. The creatures, names and moves are an original reconstruction.
- **Any two or three creatures fuse**, bosses included: 1,464 combinations. The one who leads gives the body, so the same three make three different creatures. Partners add horns, wings, tails, back pieces, colours, glowing veins, elements and what they can do in the world (fly, dive, burrow, light up the dark).
- **Five more fusions with a model of their own:** Forgefang (Magmaback and Burrowfang), Auroramane (Frostmaw and Lumisprite), Briardrake (Clingtail and Bramblemaw), Bastionback (Karstback and Prism Golem) and Stormwarden (Duskwarden and Stormtail). That makes eight, and every creature and boss is in one.
- **Three powers and an ultimate for everyone.** 32 new powers open at levels 5 and 8: shields, rings, rays, leaps and healing. N, or Swap on a phone, chooses which one the Power button uses.
- **Bonus powers.** A fusion has its parents' powers and one of its own that joins their elements. Two last 45 seconds, three last 40.
- **The Mix page** in the creature book shows any combination in 3D before it is made, and keeps the one Fenna likes best.
- **Add.** A third creature can join a fusion that is already standing.
- New key: N for the next power. There is no gamepad button for it yet.

## Godot preview 8 (2026-12-26): Story scenes
Short scenes played by the game's own models in the place where Fenna stands. The story, the words and the characters are an original reconstruction.
- **An opening** over the glade, the first cage and the sleeping boss, ending behind Fenna's back so the game begins without a cut.
- **Meeting a boss.** Each of the four has two shots and two lines of its own the first time, before the split-screen face-off.
- **Bosses set free.** A beaten boss comes back without its thorns and meets Fenna before it joins her. The first creature out of a cage gets a moment too.
- **Heartstones.** Fenna holds the stone up, then the camera goes to the waygate it has woken.
- **Growing.** A creature's new shape is shown up close, unless there is a fight going on.
- **An ending** at the Great Tree with everyone Fenna has freed, and a hint of what comes next.
- Jump, attack or a tap goes to the next shot; Esc or the Skip button ends the scene. What a scene changes in the game is never lost by skipping it.
- **Fixed:** a face-off that was interrupted could start a fight with a boss from another place.

## Godot preview 7 (2026-12-26): Two shapes, one heart
Team attacks and fused creatures. An original reconstruction: the three creatures, the moves and the idea of the bond are our own.
- **The bond.** Hits fill a pink bar under the hearts, faster when a creature from the pouch lands them. A full bond buys one team attack or one fusion.
- **Team attacks.** Two partners strike together, with a move for every pair of elements (21, and one more for the bosses' prism): Meteor Fall, Tempest, Firestorm, Spring Bloom and so on. The blow carries both elements, so either can break a shell. The partners are two creatures that are out, or Fenna's own form and one creature.
- **Three fused creatures.** Emberclaw and Galecrest become Blazecrest, a gryphon that flies and breathes fire. Stonehorn and Thornroot become Grovehorn, a walking hill with a grove on its back. Tidefin and Stormtail become Stormfin, a storm sea dragon. Each has its own model, four shapes, an attack, a special, a Power and an Ultimate.
- **Become or summon.** In one half's form Fenna becomes the fusion; otherwise it stands beside her, and a second press lets her step into it. It keeps what its halves could do in the world: cracked rock, seed beds, rods, diving, wind and flame. It lasts as long as the bond, 45 seconds, and glow it eats feeds its halves.
- **Olm teaches it** once the Great Tree has its three Heartstones.
- New keys: G for a team attack, H to fuse (or press and hold the left stick). Graphics quality moved to F9. On a phone the Team, Fuse, Become and Part buttons appear when they can be used.

## Godot preview 6 (2026-12-26): Rootholm, the village
A place between the regions, with people in it. An original reconstruction: the village, its people and everything they say are our own.
- **Rootholm** lies round the Great Tree in late afternoon light: cottages, a smithy, a mill on a hill, a market, a pond with a jetty. The glade's waygate now leads here, the west gate goes to the canyon and the east gate to the ruins.
- **Five people**, Olm, Tansy, Grumble, Nib and Pearl. They stroll and work, look up and wave, and talk in close-up with words that type themselves out.
- **Seven side quests** with lasting rewards: energy that comes back faster, stronger Wisp Bolts, a garden where glow gathers, an arrow to the nearest mote, a third creature out at once, and two hearts. A Tasks page in the pause menu keeps track.
- **The Great Tree** takes back each Heartstone and comes into blossom.
- **24 more glimmer motes**, a village tune, and "Rootholm" on the title screen, in a save of its own with every creature free.

## Godot preview 5 (2026-12-26): Moonfall Ruins
The third region, and the first at night. The reference video shows ruins and night scenes; the place, its creatures and its puzzles are an original reconstruction.
- **Moonfall Ruins:** a fallen city under a big moon, with stars, torches, fireflies and its own tune. A second waygate in the Glowdeep leads there once Karstback's Heartstone is found.
- **Three new forms.** Thornroot wakes seed beds and raises a pillar of roots under its own feet. Stormtail leaps from rod to rod as lightning. The Duskwarden, the new boss, steps through foes and hangs on the night air. Each has ten levels, four shapes, a Power and an Ultimate, and can be thrown from the pouch.
- **Two new foes, both catchable.** A Stillstone only moves when it is off the screen. A Voltick shocks whoever claws it while it shines.
- **New puzzles:** roots that lift a barred gate, three storm rods that must hold their charge together, and braziers to light. Companions do these jobs too.
- **Boss, the Duskwarden:** a shade that blows pass through. Three burning braziers pull it into the light for a while; then it blows them out.
- **"Moonfall Ruins" on the title screen** starts there directly, in a save of its own.
- **Fixed:** a bolt aimed at a cage could swerve to a creature close by. The creature book now has pages for the three ruins forms (missing from the first upload of this build).

## Godot preview 4 (2026-12-26): Sunfall Canyon and the Glowdeep
The second region. The reference video shows canyons and caves; the place, its creatures and its puzzles are an original reconstruction.
- **Sunfall Canyon:** stepped sandstone walls, arches, giant ribs, dry grass. The glade's waygate wakes once the Forest Heartstone is back and leads there; it works both ways, and one save covers both regions.
- **The Glowdeep:** a cave with its own ceiling and light, lit by crystals, mushrooms, a glowing pool and Fenna's lantern. Lumisprite lights a wider circle.
- **Three new forms.** Burrowfang digs, moves unseen under the ground and bursts out below foes. Frostmaw's breath freezes water into floes to walk on and shuts steam vents. Karstback, the new boss, rolls through everything. Each has ten levels, four shapes, a Power and an Ultimate, and can be thrown from the pouch.
- **Two new foes, both catchable.** Dustscales swim under the sand and burst out. Gloomflits are made of cave dark, so only light can touch them.
- **New puzzles:** a stockade to dig out, a sun gate with two plates that have to be held down together (creatures from the pouch do it), and vents to freeze. Companions do the jobs that suit them without being told.
- **Boss, Karstback:** a geode tortoise whose shell turns every blow, until its own roll takes it into a crystal pillar.
- **"Sunfall Canyon" on the title screen** starts there directly, with the glade's creatures free, in a save of its own.
- Two more tunes, for the canyon and the cave. The camera looks over Fenna's head when her back is to a wall. The rain-type ultimates now land on the ground every time.

## Godot preview 3 (2026-12-26): bosses to play as, levels, powers and music
Style and mechanics are measured against the reference video. Everything in it is an original reconstruction; nothing from the video is in the game.
- **Beaten bosses join Fenna.** The Bramblemaw and the new Prism Golem can be turned into or thrown from the pouch. Their attacks carry every element, so they get through any shell.
- **New boss, the Prism Golem.** It sleeps until the Bramblemaw is beaten. Its crystals change between fire, water and stone; the element that beats the colour cracks them and brings it to its knees.
- **New soldier, the Thornguard:** a tall armoured brute whose shield stops blows from the front.
- **Ten levels and four shapes for every creature**, by eating glow. The last shape is two and a half times the first one's size. Each shape has its own name. Fenna levels up from glimmer motes.
- **Twenty new moves.** Every form has a Power from level 3 and an Ultimate from level 6: earthquakes, tornadoes, whirlpools, falling stars and more. Creatures thrown from the pouch use theirs too.
- **Bosses are much bigger**, with mist over their arenas.
- **Animation:** Fenna has a three-blow combo, a throw, a cast, a cheer and an idle fidget. Creatures, foes and bosses roar, eat, land, get stunned and swing two ways. Heads turn to look at things, and hair and tails swing behind the movement.
- **Music:** five free tunes that fade between title, glade, high ground, fights and bosses. Sixteen new sound effects. Credits screen.
- **Catching** is now seen from behind Fenna, with the live creature on the end of the thread.
- **Creature book** (M, or in the pause menu): each form live, its level, its next shape and its four moves.
- Sunbeams through the trees. Loading is about ten times quicker (20 s to 2 s in the headless test).

## Godot preview 2 (2026-12-26): the mechanics seen in the reference video
The ideas come from watching the GameCube-era part of the prototype video. All characters, names, art and rules here are an original reconstruction.
- **Pouch summoning.** Fenna throws up to two creatures from the pouch. They follow her, fight beside her and pick foes their element can beat. One tap throws the best two, another calls them back.
- **Elements: stone, fire, water, leaf.** Three new foes wear a shell that only the right element breaks: Boulderling (stone or leaf), Cinderling (water), Rimeling (fire). An icon over each foe shows what it needs.
- **Eating and evolving.** Beaten foes drop glow, and glowing bugs live in the glade. Creatures leap at it and eat it. Five make a creature evolve, fourteen make it fully grown.
- **Catching.** Wear a wild foe down until it is dazed, aim the lantern, and steer it into the dark heart of a rainbow tunnel. A card shows what was caught, and it can then be thrown from the pouch.
- **Glade boss, the Bramblemaw.** Split-screen face-off, then three heads (stone, ember, frost) that each need their own element. A head that slams down is stuck for a moment.
- **Four more creatures, newly sculpted:** Clingtail runs up any cliff, Galecrest flies on wing beats, Magmaback lays bombs that crack any shell, Lumisprite's light parts the gloom.
- **Wind columns** lift a gliding Fenna. **Lock-on** keeps her facing a foe while she circles.
- Leaves between the camera and the player now thin out.
- Keys, gamepad and touch buttons for all of it; saves keep it. `tests/mechanics.gd` checks each mechanic by playing it.

## Godot preview 1 (2026-12-26)
- **New version of the first region in Godot 4.8** (`godot/`), for Windows and Android. The C++ game is unchanged.
- Whisperwood Glade rebuilt (original reconstruction): rolling terrain, cliffs, a lake with a drowned arch, dense grass, trees, sky, soft shadows.
- Fenna, Stonehorn, Emberclaw, Tidefin and the Thornling re-sculpted, each with colour, normal and gloss textures baked from the sculpt: hair strands, fur, woven cloth, cracked hide, painted faces and eyes.
- Playable start to finish: three cages, Thornling fights, ledges, ivy climb, cracked wall, ice wall, dive, Forest Heartstone, saving.
- Touch controls, phone graphics settings, title and pause menus.
- Free assets for the first time: five CC0 ground, rock and bark textures from Poly Haven and two OFL fonts. See `godot/ASSET_SOURCES.md`.
- `godot/tests/route.gd` plays the whole region by steering the real player (32 checks).

## 0.25.0 (2026-12-14)
- **Character lighting, GameCube-era style** (GameCube and Enhanced modes; N64 Retro keeps plain lighting): the sun wraps softly round the dark side, ambient light is brighter from the sky than from the ground, and a soft rim light outlines characters against the scene.
- **Animation cross-fades**: imported models blend between clips over 0.12 s (walk to run, run to jump, landing, attacks) instead of snapping. Used for the player's model.
- **Hit-stop**: a landed hit freezes the action for 3 to 5 frames (longer for a super-effective hit or a defeat), with a white impact flash. `hit_stop=0` in settings.ini turns it off.
- **Dust**: a ring of dust on hard landings, and kicked-up dust from heavy footsteps and fast runs.
- **Camera**: looks a little ahead of a moving character, frames a locked-on enemy as well as the player, and pulls back for bigger forms (Magmaback, Abysshell, Stonehorn).
- **Transformation pop**: the new body starts small, overshoots and settles over a third of a second.
- 79 headless tests (new: clip cross-fade maths, hit-stop on and off).

## 0.24.0 (2026-12-14)
- **Blender models for Fenna and all 14 creatures** (original reconstruction; same original designs as before, with more detail):
  - built by Python scripts that drive Blender (`tools/blender/build.py all`); each writes `assets/models/<name>.glb`, which the game loads, and an editable `art/blender/<name>.blend`
  - rigged, with 9–12 keyframed clips each (idle, walk, run, jump, fall, attack, special, hurt, dodge, plus glide, swim, climb or charge where the form uses them)
  - painted 256 px atlas, evolution parts on `_stage1` / `_stage2` materials, 1,200–3,000 triangles each, all within the creature budget in `k64_modelcheck`
  - new toolkit helpers: bendy tubes (`seg`, `chain`) and shared animation sets for four-legged, upright and bird creatures
- **Glowing parts**: a material whose name contains "glow" (or that has an emissive colour) is now drawn full-bright. Eyes, magma seams, embers, Lumisprite's light and Stormtail's charged tail use it.
- Stonehorn's charge clip now lowers its head (the sign was flipped).
- `k64_shots <dir> evo 2` renders the evolution lineup at double size.
- 77 headless tests (new: every shipped model loads with its clips, stage parts and glow parts).

## 0.23.0 (2026-12-14)
- **Full-campaign playthrough test** (`full_campaign_playthrough`): one save from New Game to the ending.
  - Every cage, puzzle, boss, Heartstone and hub gate uses real game mechanics, and the test writes nothing into the save. So each realm's needed creatures must really have been freed earlier.
  - Travel inside a realm uses teleports (each traversal route has its own test).
  - Result: 8 Heartstones, all 14 creatures, the ending, and the post-game bloom.
- **Balance pass**, based on a damage probe from that run (god mode now tallies the hits it absorbed):
  - early bosses hit much harder than late ones, so Mirefang's slam and the Prism Golem's beam drop to half a heart
  - the Clockwork Seneschal's shock ring, Veilwing's swoop and the Thornwarden's spikes rise to a full heart
- **Model upgrade, GameCube-era pass** (original designs unchanged):
  - Fenna now has a readable face (eyes with highlights, brows, cheeks, nose, mouth, ears), a layered copper bob with fringe locks, puffed sleeves, cuffs and hands, a belt with buckle and lantern pouch, a gold skirt hem, rounded boots, and veined two-tone wings. About 4,400 triangles.
  - Stonehorn has a rounded hide with layered back plates, a brow ridge, muzzle, nostrils, ears, eye highlights, hooves with toes, and a ringed horn.
- 76 headless tests.

## 0.22.0 (2026-12-14)
- **Region map** (M, right stick click or the pause menu) shows:
  - terrain shaded by height, plus walls, waygates (open or sealed), caged creatures, friends, and Fenna with her facing
  - a legend with motes, Bloom Seeds, Heartstone, guardian and side-quest status
  - glimmer motes stay hidden
- **Side quests**: eight original villagers, one per realm.
  - Tansy the forager, Grumble the mole miner, Sorrel the scholar, Nib the snow chick, Cinderwick the smith, Tick the clockwork mouse, Pearl the otter and Breeze the sky courier.
  - Each one lost a keepsake somewhere in their realm. Bring it back for 3 glowgrubs and 60 XP for every freed creature.
  - A marker floats over a villager until you have helped them.
- **Bloom Seeds**: 27 hidden collectibles, three per realm, tucked into nooks.
  - Spots come from a flood fill of the walkable ground from the realm's spawn, so every seed can be reached on foot.
  - Finding all 27 grants an extra heart.
- **Gamepad remapping**: Controls shows key and pad bindings side by side. Pick an action and press a key or a pad button. A pad button already in use swaps places with it. Saved under `[gamepad]` in settings.ini.
- **Difficulty**: Gentle (half damage, softer enemies), Normal, Fierce (1.5× damage, tougher enemies).
- **Sound pass** (new effects):
  - footsteps (heavier thuds for big forms)
  - glide, dodge and lock-on
  - waygate whoosh, boss roar and villager chatter
  - seed chime and an evolution fanfare
- Evolving bursts element-coloured sparks around the creature.
- Checked: all 14 creatures show three distinct evolution stages (size plus stage-1 and stage-2 parts).
- 75 headless tests.

## 0.21.0 (2026-12-14)
- **Windows exe verified on real Windows.** The GitHub Actions `windows-check` workflow cross-builds with MinGW, then runs on a windows-latest machine:
  - all headless tests passed
  - `shapebloom.exe --smoke-test` started a new game, visited every region, saved a screenshot and exited cleanly (renderer: Direct3D 11)
- `--smoke-test` command-line mode for the game exe (see BUILD.md).
- **Opening storybook**: four illustrated story cards before a new game (Enter steps on, Esc skips).
- **Credits** screen, reached from the title menu and from the ending.
- **Tutorial hints** the first time you move, meet an enemy, find a cage, free a second creature and enter the hub (can be turned off in Settings).
- **Original music** for every region, plus a boss theme and an ending theme.
- Accessibility:
  - "Hold jump to glide" option
  - "Tutorial hints" option
  - the final boss's ward element is spelled out on the HUD, so the fight doesn't rely on colour
- **Save files**:
  - three save files plus the autosave
  - a Load Game menu with a summary of each file (realm, Heartstones, creatures, play time, cleared)
  - Save Game from the pause menu picks a file and asks before overwriting another playthrough
  - autosaves go to the file you are playing
  - Continue loads whichever save is newest
- **Post-game**: the first visit to the hub after the Thornwarden falls brings the Great Tree into full bloom, with flowers and drifting petals. Warden Olm thanks Fenna and counts the glimmer motes still out in the realms.
- Fixed: the title menu showed four entries while six were selectable.
- 70 headless tests.

## 0.20.0 (2026-12-14)
- **Briarhold** (original final region): the Thornwarden's fortress, choked by the Hollow Bloom. Reached through the **Rootgate** on the south side of the Great Tree, which opens once all eight Heartstones are home.
- Three trials bar the way in:
  - a wall-to-wall thorn hedge (Burrowfang tunnels under it)
  - the **Thornpit** (falling in costs a heart; Lumisprite walks its phantom steps)
  - a 9 m wall with a mossy stretch (Clingtail climbs it)
- **The Thornwarden** (original final boss): a towering gardener spirit twisted by the blight.
  - Its seed-heart sits behind three wards. Each ward glows fire, water, storm or earth, and the element shifts every few seconds. Only a blow of the matching element breaks a layer, so you keep changing form.
  - With all three wards broken, the heart lies bare for a few seconds of hits.
  - It drives thorn spikes up under your feet (watch for the dark ring).
  - Three exposures beat it, and the **ending** follows: "The Great Tree blooms again!"
- A waygate in the inner ward leads home.
- 66 headless tests.

## 0.19.0 (2026-12-14)
- **Veilwing** (original boss): a great sky ray wrapped in a veil of whirling cloud, circling the Crown of the Skyreach Isles. It wakes when someone steps onto the Crown.
  - It swoops low across the Crown and hurts whoever it hits. Blows pass straight through its veil.
  - Light burns the veil away: a Lumisprite Flare, or a Radiant Pulse as it swoops past. The bare ray then tumbles onto the stones, stunned, for a few seconds of free hits.
  - It takes three unveilings to beat. Its veil wraps the Sky Heartstone until it falls.
- The title screen footer no longer runs off the screen.
- 65 headless tests.

## 0.18.0 (2026-12-14)
- **Skyreach Isles** (original region 8): rock isles standing out of a sea of cloud. It is reached through the **Skyroot door** in the Great Tree's trunk, which opens once all seven realm Heartstones are home.
  - Falling into the clouds costs a heart and a gust carries you back to your last footing.
  - Three sky beacons:
    - fire, on top of the Ember Spire (Springhop leaps it, then breathe fire)
    - storm, a dynamo on Thunderhead isle (Stormtail bolts across a chain of lightning rods)
    - wind, a vane on the Windward isle (Galecrest glides into the **Gale Spout** wind column to get there, then gusts it)
  - With all three lit, the **Sky Stair** of cloud-stone steps rises to the Crown and the **Sky Heartstone**, the eighth. It fills the empty hub pedestal.
- Wind columns carry a gliding Galecrest, as well as Pyrowing.
- **New name: Shapebloom: Fenna and the Great Tree.** "Kameo 64" was only the working title. Renamed so the game doesn't use Rare's trademark (Thomas approved). The exe is now `shapebloom.exe` and the data folder is `%APPDATA%\Shapebloom\Shapebloom\`; old saves are copied across on first start. The title screen shows the real version number.
- 64 headless tests.

## 0.17.0 (2026-12-14)
- **Gloomeel** (original boss): a huge lure-lit eel that lives in a burrow on the Tidewell basin floor, in front of the temple island. It uncoils when someone comes down into the water nearby.
  - It coils back (eyes flaring), then lunges out of its hole at swimmers and bed walkers. Its slick hide turns every blow.
  - If it bites Abysshell while Shell Guard is held, it jars its jaw on the shell and lies stunned on the bed for a few seconds of free hits.
  - It takes three stuns to beat. Its lure-light holds a glamour over the Tide Heartstone until it falls.
- All seven regions now have a boss.
- 63 headless tests.

## 0.16.0 (2026-12-14)
- **Clockwork Seneschal** (original boss): a brass automaton that guards the Clockwork Heartstone inside the Clockspire Keep hall. It steps down from its plinth when Fenna enters.
  - It stamps out shockwave rings (watch the wind-up and jump them) and plods after intruders.
  - Its plating shrugs off ordinary blows. Storm hits (Stormtail's Spark Snap and Bolt Dash) build overload; five of them short it out and it slumps, stunned, for a few seconds of free hits (earth hits hardest).
  - It takes three overloads to beat. Its brass lock grips the Heartstone until it falls.
- The keep hall now has a flagstone floor.
- 62 headless tests.

## 0.15.0 (2026-12-14)
- **Cinder Wyrm** (original boss): a serpent of molten rock that rises out of the lava beside the Ember Mesa.
  - Blows and fire glance off its glowing crust. Cool it with water or frost (Tidefin's bubbles or Frostmaw's breath) and its head slumps onto the rim, stunned, for a few seconds of free hits (earth hits hardest).
  - It spits magma globs. It takes three coolings to beat.
  - Its heat seals the Ember Heartstone. Once it falls, its cooled coils form a stair from the mesa back down to the shore, so the way home no longer needs Pyrowing.
- 61 headless tests.

## 0.14.0 (2026-12-14)
- **Abysshell** (original, Water): a squat bell-shelled deep-water walker. Select it with the \\ key. The roster is complete: all 14 creatures are playable.
  - Too heavy to float, it sinks and walks the lake bed, climbs steep underwater slopes and shrugs off currents.
  - Shell Bash (J); Shell Guard (hold K) turns blows aside.
- **Tidewell Sanctum** (original region) behind the hub's new north-east waygate, which opens once the Clockwork Heartstone is home.
  - Tidefin dives to free Abysshell from a cage on the lake bed (Tidefin can now attack while diving).
  - Abysshell presses three heavy bed plates, one at the end of the Undertow channel whose current hurls swimmers back out. Then the temple's Tide Gate opens on the **Tide Heartstone** (seven in all).
- 60 headless tests.

## 0.13.0 (2026-12-14)
- **Stormtail** (original, Storm): a sleek storm marten with a zigzag tail. Select it with the ] key.
  - **Bolt Dash** (K) snaps along a line of lightning to the nearest copper rod ahead and perches on its tip; jump to let go. With no rod in reach it streaks forward, shocking what it passes.
  - Spark Snap (J) is a crackling bite.
- **Clockspire Keep** (original region) behind the hub's new north-west waygate, which opens once the Ember Heartstone is home.
  - Burrowfang tunnels into the Old Stable to free Stormtail.
  - Stormtail bolts up the rods to charge the Lift Dynamo, which starts the Gear Lift so everyone can reach the rampart. More rods lead up the Clock Spire to the Gate Dynamo.
  - With both dynamos humming, the hall gate opens on the **Clockwork Heartstone** (six in all).
- 13 of 14 creatures playable. 59 headless tests.

## 0.12.0 (2026-12-14)
- **Burrowfang** (original, Earth): a stocky digger with a slate shovel plate, jutting lower fangs and big amber claws. It is caged on the Ember Mesa; select it with the [ key.
  - **Burrow** (K on soft ground): tunnel along as a moving hump of earth, safe from harm, and pass under stockade walls. K again pops up with a shower of earth that knocks back anything nearby.
  - **Dig spots**: glinting mounds in the hub, the glade and the Highlands. Each hides a glowgrub.
- **Ash Hollow** in the Molten Highlands: a gateless stockade with an 11th mote and a dig spot inside.
- 12 of 14 creatures playable. 57 headless tests.

## 0.11.0 (2026-12-14)
- **Pyrowing** (original, Fire): a lean ember falcon. Select it with the = key.
  - **Fire Dart** flies about 30 m and bends toward unlit braziers ahead.
  - Tap jump in the air for up to two **wing beats** (three at stage 2), then glide. Still no free flight.
  - Glide into a lava **updraft** and it carries Pyrowing high. **Ember Dive** (K in the air) plunges and bursts into flame on landing.
- **Molten Highlands** (original region) behind the hub's new south-east waygate, which opens once the Frost Heartstone is home.
  - A lava river runs wall to wall. Touching it singes you and sends you back to solid ground.
  - Light the two beacon braziers out over the lava with Fire Darts to wake the Great Vent, then ride the updrafts via the Cinder Stack onto the Ember Mesa for the **Ember Heartstone**.
- 11 of 14 creatures playable, and five Heartstones to bring home. Warden Olm has a new line.
- 56 headless tests.

## 0.10.0 (2026-12-14)
- **Hailmother** (original boss): a giant ice-shelled snow crab crouched on Frostfall's south shore.
  - She wakes when Fenna comes near, with her own face-off intro.
  - Her ice shell turns every ordinary blow. Fire melts it; when it shatters her body is exposed for a few seconds (fire hits harder), then she refreezes.
  - She calls hail down around Fenna (dark shadows mark where it lands) and sweeps her claws at anything close.
  - Her frost holds an ice lattice over the Frost Heartstone until she falls. It takes three exposures to beat her.
- 54 headless tests.

## 0.9.0 (2026-12-13)
- **Frostfall Shelf** (original region) behind the hub's west waygate. The gate opens once the Amber Heartstone is home.
  - A snowy highland under pale winter light, with wind-carved rocks and a freezing lake that is far too cold for anyone to swim.
  - The **Frost Heartstone** sits in a shrine on the lake's island. There are 10 motes, one of them on a small islet, plus 3 glowgrubs and 3 enemies.
- **Frostmaw** (original, Ice): a low, broad snow badger with a striped coat, icicle tusks and a frost-crystal mane.
  - Frost Swipe is a melee hit.
  - **Freeze Breath** (hold K) turns the water it touches into **ice floes** on a 2 m grid, so you can breathe a walkway across the lake.
  - It is caged near Frostfall's arrival point. Select it with the - key.
- 10 of 14 creatures playable, and four Heartstones to bring home. Warden Olm has new lines.
- **Magma Bomb:** Magmaback's third ability, unlocked at evolution stage 2. Dodge lays a bomb (up to two at once) that bursts after 2 s, hurting everything nearby and blasting cracked walls and obsidian.
- 52 headless tests.

## 0.8.0 (2026-12-13)
- **Lumisprite** (original, Light): a hovering moth-wisp of warm light.
  - While you are Lumisprite, **phantom crystal steps** turn solid and bright. To every other form they are faint shimmers you fall straight through.
  - Flare fires a light bolt. Radiant Pulse (K, 40 energy) heals Fenna and dazzles everything nearby.
  - It glides, and it is caged inside the Mossgate Ruins sanctum, beside the Amber Heartstone.
- **Lumen Alcove** in the Crystal Caverns: six phantom steps climb to a 10 m crystal pillar against the west wall, with 2 motes and a glowgrub on top. No jump, leap, glide or gust can reach it.
- Roster: 9 of 14 creatures playable. Number keys 1–9 and 0 cover all ten forms.
- 51 headless tests.

## 0.7.0 (2026-12-13)
- **Mirefang** (original boss): a weed-choked, three-headed serpent in the Mossgate Ruins cistern.
  - It wakes when Fenna comes near, with its own face-off intro.
  - Its necks slide round the cistern to face her; raised heads are too slick to hurt and lob water globs.
  - One head at a time rears back (its eyes glow and a marker shows where it will land), then slams down on that spot and lies dazed for 3 s.
  - Strike a dazed head while you can. Fire does double damage, and each slam can only take so much, so every head needs two slams.
  - Sink all three heads to break its curse on the sanctum seal. The seal now needs both the three braziers and Mirefang defeated, in either order.
- Saves remember Mirefang's defeat.
- 50 headless tests.

## 0.6.0 (2026-12-13)
- **Mossgate Ruins** (original region) behind the hub's north waygate. The gate opens once the Crystal Heartstone is home.
  - An overgrown courtyard city under amber late-afternoon light, with a flagstone avenue, toppled columns, a broken arcade with a walkway on top, a raised dais and a flooded cistern.
  - The **Long Wall** blocks the way north. Smash its cracked breach with Stonehorn, or climb the moss at its east end with Clingtail.
  - The **Sanctum terrace** sits behind a sheer 6.9 m retaining wall that only Springhop's Coil Leap clears.
  - Three **rune braziers**, one in the courtyard, one on the Long Wall top and one on the terrace, must all be lit with Emberclaw's fire to lift the sanctum's **rune seal**.
  - Inside the sanctum is the **Amber Heartstone**. There are 12 motes (one at the bottom of the cistern needs Tidefin), 4 glowgrubs and 4 enemies.
- Saves remember the Long Wall breach, which braziers are lit and the Amber Heartstone.
- Warden Olm has new lines for the north gate.
- 49 headless tests.

## 0.5.0 (2026-12-13)
Everything here is original reconstruction content. The research backlog (P2) only inspired the mechanics.
- **Clingtail** (original, Earth): a flat moss-gecko climber.
  - It scales **mossy walls** that nothing else can grip. Climbing now works on any wall face, not just vines facing one way.
  - Tail Whip hits all around. Tongue Snap (K) grabs motes and glowgrubs from up to 7 m away, or flicks an enemy.
  - It is caged in a new **ice-sealed grotto** in the Crystal Caverns; Emberclaw melts the way in.
- **Springhop** (original, Storm): a storm cricket.
  - Hold K to coil its legs, then release for a **Coil Leap** of about 7 m. A full coil thumps the ground on landing.
  - It is caged on top of the hub's new **Mossback Spire**, which needs Clingtail to climb.
  - The **Thunder Perch** holds a mote and a glowgrub that only a Coil Leap reaches.
- **Companion orders:** V (gamepad Back) cycles Follow, Attack and Hold.
  - Attack sends even timid companions after enemies up to 18 m away, or after your lock-on target.
  - Hold keeps them guarding a spot. A HUD label shows the current order.
- **Lock-on circle-strafe:** while locked on, left and right circle the target at a steady distance, and Fenna or the creature keeps facing it.
- **The Great Tree reacts** when you bring Heartstones home: a celebration the first time, a greener canopy, blossoms that multiply, and a new line from Warden Olm.
- Roster is now 14 creatures, 8 of them playable. The wheel has 9 slots; number keys 1–9.
- 48 headless tests.

## 0.4.0 (2026-12-13)
This build adds the research report's top-priority features. All of them are original designs based on sourced 2001 descriptions.
- **Capture vortex minigame:** steer the lantern bubble into the vortex's heart while the creature tugs it away.
- **Three quick-swap form slots** (Z/X/C, rebindable; gamepad D-pad left / Y / D-pad right). Equip them from the Creatures screen.
- **Creatures screen** reworked: pick a form, equip it, feed it, and see a status card with its next evolution.
- **Glowgrubs:** eaten on the spot by creature forms for XP, or carried (up to 9) and fed from the Creatures screen.
- **Companion temperaments:** Brave, Aggressive, Timid, Passive.
- **Boss face-off intros** (can be switched off in settings).
- **See-through morph shell** with Fenna visible inside (can be switched off in settings).
- **Prism Golem**, the Crystal Caverns boss. A Quake Slam topples it, then you hit its core. It guards the Crystal Heartstone.
- 43 headless tests.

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

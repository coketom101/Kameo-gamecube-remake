# Project Status

_Updated 2026-12-13. Prototype 0.4._

## Direction
On 2026-12-13 Thomas changed the target from N64-era to **GameCube-era design on PC**. N64 presentation remains as an optional retro mode.

## Verified working
Verified by `k64_tests`, 43/43 passing on Linux.
- Renderer: projection, culling, depth, near clipping, RGB555 dither, CRT, bilinear, three-point filter, bloom
- Movement: running, variable jump, glide (falls more than 2× slower), vine climb to the plateau
- Puzzles:
  - bolt-rescuing Stonehorn from its cage
  - Stonehorn charge breaks the cracked wall (bolts don't)
  - Emberclaw flame melts the ice (bolts don't)
  - Tidefin dives under the curtain wall (Fenna can't)
  - Stonehorn can't swim
- Locked forms are refused
- Combat and progression: element multipliers, XP, levels and stages; defeating an enemy grants creature XP
- Saves and settings round-trip
- A full frame renders with over 200 triangles
- Audio synth produces samples
- The **full level chain**, scripted from start to Heartstone, now including the boss
- Boss: bolts can't hurt armoured bulbs; a charge followed by fire defeats it; the Heartstone stays sealed until then
- Capture needs a weakened enemy; companions kill enemies, gain XP, and persist through save and load
- Thornroot vine lets Fenna climb the Sunspire (impossible without it)
- Galecrest Gust Jump reaches the sky ledge (impossible without it)
- 28/28 tests passed at 0.2
- **0.3 additions (tested):**
  - the settings menu changes values
  - waygates glade → hub → glade, hub → caverns → hub
  - the caverns gate refuses entry until the Forest Heartstone is recovered
  - region, per-region motes and caverns flags survive save and load; the glade's cracked wall stays separate from the caverns wall
  - Warden Olm's talk replaces the attack button nearby
  - caverns chain: Stonehorn breaks the gallery wall, Fenna frees Magmaback, walking into obsidian does nothing, Quake Slam shatters it, then the Crystal Heartstone is collected
  - model import: the skinned glTF sample loads with the right triangle, joint, texture and clip counts; animation moves the skinned bone and leaves the root still; clips loop; the model renders; OBJ loads with its material colour; budget warnings work
  - an imported `mote.gltf` replaces the built-in mote in the running game; a broken file falls back to built-in art; `reloadmodels` works
- **0.4 additions (tested):**
  - capture vortex: steering the bubble into the heart captures; hands off, the creature breaks free and the world stays frozen during the vortex
  - quick-swap slots fill on rescue, transform and toggle back to Fenna, can be re-equipped from the Creatures screen, and survive save and load
  - glowgrubs: pouch pickup as Fenna, instant XP as a creature, feeding from the Creatures screen, respawn on the next visit
  - temperaments: an Aggressive Thornling engages an enemy 8 m from Fenna; a Passive one does not
  - boss face-off: plays when the Matriarch wakes, freezes the world, renders, and ends by itself
  - Prism Golem: armour ignores fire; a Quake Slam topples it; one topple can't finish it; the full caverns chain now includes beating it
- Screenshots reviewed: capture vortex, Creatures screen with slots, slot HUD, morph shell (Stonehorn, Magmaback), golem intro, beam and toppled golem.
- Screenshots reviewed: hub arrival, keeper, east gate, caverns (GameCube and N64 Retro looks), Magmaback, 7-slot wheel, model-checker preview of the sample

## Built
- Linux `kameo64`: launched under Xvfb, initialised and ran until stopped. No interactive play-test was possible in this environment.
- Windows `kameo64.exe`: cross-compiled with MinGW, statically linked PE32+ GUI binary. **Not run**: Wine in the build container crashes on startup, so the Windows build is unverified at runtime.

## Not yet built
- Companion commands (follow, attack, hold)
- Creature collection menu and map
- The remaining 6 creatures
- The caverns boss, the ruins region and the other hub regions (north and west gates are dormant)
- Real hand-made models: the pipeline is ready, but no final art exists yet
- Story sequences and credits
- GPU renderer backend

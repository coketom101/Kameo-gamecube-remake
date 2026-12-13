# Project Status

_Updated 2026-12-13. Prototype 0.2._

## Direction
On 2026-12-13 Thomas changed the target from N64-era to **GameCube-era design on PC**. N64 presentation remains as an optional retro mode.

## Verified working
Verified by `k64_tests`, 22/22 passing on Linux.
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
- 28/28 tests pass

## Built
- Linux `kameo64`: launched under Xvfb, initialised and ran until stopped. No interactive play-test was possible in this environment.
- Windows `kameo64.exe`: cross-compiled with MinGW, statically linked PE32+ GUI binary. **Not run**: Wine in the build container crashes on startup, so the Windows build is unverified at runtime.

## Not yet built
- Companion commands (follow, attack, hold)
- Creature collection menu and map
- The remaining 7 creatures
- Bosses and the remaining regions
- Story sequences and credits
- In-game key rebinding UI (currently `settings.ini` only)
- In-game settings menu beyond presentation and CRT
- GPU renderer backend

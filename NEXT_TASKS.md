# Next Tasks (build order)

## Godot version, next
**Done (2026-12-28):** human-like bodies for all creatures, special fusions and enemies (`godot/tools/sculpt/hero.py`), preview 12. Get Thomas's view of the designs. Ideas left: Bramblemaw as a human-like boss (its fight depends on three heads), the parts ordinary fusions borrow (`tools/sculpt/kits.py`), jaws that open without stretching, the edge of Tidefin's strap and the shape of its shoulder shell. The next APK needs version/code 14.

Thomas said yes to this order on 2026-12-26 ("Yep go for it"), with a playable preview after each step.
1. Done: Sunfall Canyon and the Glowdeep (preview 4). Get his view of it on his phone: frame rate, how dark the cave is, how hard Karstback is.
2. Done: Moonfall Ruins (preview 5). Get his view on his phone: frame rate with the torches, how dark the night is, how hard the Duskwarden is.
3. Done: Rootholm, the hub village, with five people and seven side quests (preview 6). Get his view on his phone: frame rate, whether the quests are clear, how the talking feels.
4. Done: team attacks for every pair of elements and three fusion forms (preview 7). Get his view on his phone: whether the bond fills at the right pace, whether 45 seconds is long enough, and which pairs he wants next.
5. Done: story scenes (preview 8). Get his view: whether they are too long, and whether he wants voices or more of them.
6. Done: any two or three creatures fuse, three powers for everyone (preview 9). Get his view: which mixes look wrong, which deserve a sculpt of their own, and the balance of the new powers. Give Swap a gamepad button.
7. Done in preview 11 (get his view on his phone, frame rate too): every character remade in Blender with a skeleton, more motions and a last pass of fine detail. Done: motions for everyone and Fenna (preview 10). Villagers, creatures, enemies, bosses and special fusions followed in preview 11. Left over: the parts that ordinary fusions borrow (`godot/tools/sculpt/kits.py`) and jaws that open without stretching. Get his view of the new Fenna first where it changes the style.
8. Port the remaining three creatures (Springhop, Pyrowing, Abysshell). Re-sculpt them with `godot/tools/sculpt` (each needs surfaces, painted eyes, a look, and an entry in `Forms.POWER`).
9. Replace the synthesised sound effects that are left (`.wav` files) with free ones.

## C++ version

Done in 0.3: settings menu, Great Tree Hollow hub, waygates, Crystal Caverns first chamber, Magmaback, model import pipeline.
Done in 0.4: all seven P1 items below, and the Prism Golem (item 17).
Done in 0.5: items 8, 9, 15 and 17b, plus companion orders (Follow, Attack, Hold).
Done in 0.6: item 19 (Mossgate Ruins, without a boss yet).
Done in 0.7: items 14 and 20 (Mirefang, the ruins hydra).
Done in 0.8: item 18 (Lumisprite and the phantom steps).

Thomas asked on 2026-12-13 for the feature research report to be built into development. Source: `/mnt/project-files/kameo64/research/feature-research-2026-12-13.md`. Its sourced rows are in `HISTORICAL_EVIDENCE.md`. Every name and design stays original.

## P1: GameCube-era feel (all from 2001 previews) — done in 0.4
1. **Capture vortex minigame.** After the Spirit Lantern hits a weakened creature, steer the bubble into the vortex's centre while the creature tugs it away. A failed capture lets the creature escape.
2. **Three form slots on face buttons.** Quick-swap between three equipped forms without opening the wheel; equip them in the collection screen.
3. **Feed-to-evolve** alongside battle XP. Glowing grubs and fruit give creature XP with one button press. No hunger meter.
4. **Companion temperaments:** Brave, Aggressive, Timid, Passive. They change engage range and when a companion retreats.
5. **Status card** in the Creatures screen with the next stage's name and level. (A 3D silhouette of the next stage is still to do.)
6. **Boss face-off intro:** a 2–3 second banner, boss taunt and Fenna pose before each boss.
7. **Translucent morph shell:** the creature drawn see-through with a rim glow and Fenna visible inside. Can be switched off in settings.

## P2: next wave
8. ~~Wall-climbing form Clingtail with mossy walls~~ done in 0.5.
9. ~~High-jumper form Springhop~~ done in 0.5.
10. Tiny-critter form plus a stealth puzzle where companions distract guards.
11. ~~Bomb-laying move~~ done after 0.8 (Magmaback stage-2 Magma Bomb).
12. Capture age and trust: Young, Adult, Elder wild creatures.
13. "Clear the island" objective level with an original enemy faction.
14. ~~Lake hydra boss~~ done in 0.7 (Mirefang).
15. ~~Lock-on with circle-strafe~~ done in 0.5.
16. A third ability per form, unlocked at evolution stage 2. Magmaback's Magma Bomb is done; the other forms are still to do.

## Region and boss work
17. ~~Caverns boss (Prism Golem)~~ done in 0.4.
17b. ~~The Great Tree reacts as Heartstones come home~~ done in 0.5.
18. ~~**Lumisprite**~~ done in 0.8 (phantom steps to the Lumen Alcove). A truly dark room is still to do.
19. ~~**Ruins region** behind the north waygate~~ done in 0.6 (Mossgate Ruins, Amber Heartstone).
20. ~~**Ruins boss**~~ done in 0.7 (Mirefang guards the sanctum seal).
21. ~~**West waygate region**~~ done in 0.9 (Frostfall Shelf, Frostmaw, Frost Heartstone).
22. ~~Frostfall boss~~ done in 0.10 (Hailmother). Still to do: floes melting or persisting (they reset when you leave the region).
23. ~~Pyrowing and region 5 (Molten Highlands)~~ done in 0.11. Burrowfang done in 0.12, Stormtail and region 6 (Clockspire Keep) in 0.13. Abysshell and region 7 (Tidewell Sanctum) in 0.14. All 14 creatures are in. Region 8 (Skyreach Isles) done in 0.18. Veilwing (Skyreach boss) done in 0.19. Final region (Briarhold), the Thornwarden and the ending done in 0.20; the campaign can be finished. Still to do: and buried switches for dig spots.
24. ~~Molten Highlands boss (Cinder Wyrm) and a way back from the mesa~~ done in 0.15. Clockwork Seneschal (Keep boss) done in 0.16. Gloomeel (Sanctum boss) done in 0.17; every region has a boss. Still to do: and Magmaback walking on cooled lava crust.

## Phase 7 (polish), status after 0.21
- Done: Windows exe verified in CI, storybook opening, tutorial hints, credits, per-region music, accessibility options, save files and load menu, post-game bloom.
- Still to do:
  - buried switches for dig spots
  - Magmaback walking on cooled lava crust
  - Frostmaw floes that stay after leaving the region
  - richer sound effects
  - a map screen
  - real hand-made models through the import pipeline
  - an interactive play-test on a Windows PC

## Phase 9 status after 0.23
- Done:
  - the full-campaign playthrough test
  - a probe-driven boss damage rebalance
  - a model pass on Fenna and Stonehorn
- Still to do:
  - ~~the same model pass for the other 12 creatures~~ done in 0.24 as Blender-scripted models (`tools/blender`)
  - Blender models for the bosses, villagers and props (bramble, cage, mote, heartstone)
  - ~~visual polish: rim light, hit sparks and dust, animation blending~~ done in 0.25; still open: better terrain textures, cross-fades for enemies and companions
  - ~~game feel: hit-stop, camera framing, transformation pop~~ done in 0.25; still open: attack combos (a 3-hit string per form), knockback on bosses
  - human play-testing on Windows for feel and balance

## Phase 8 status after 0.22
- Done: map screen, villager side quests, Bloom Seeds, gamepad remapping, difficulty, SFX pass, evolution burst.
- Still to do:
  - a scripted full-campaign route test (each region is tested on its own today)
  - a balance pass from real play, tuned with the new difficulty setting
  - hand-made GameCube-quality models through the import pipeline (the current models are procedural)
  - a map fog-of-war option

## Keep limited
- No free flight: Galecrest stays at glide plus gust jump.
- Raising stays light: no hunger, cleaning or timers.

## Other
- ~~Rename the project~~ done in 0.18: "Shapebloom: Fenna and the Great Tree" (Thomas approved). The GitHub repo name is Thomas's call.

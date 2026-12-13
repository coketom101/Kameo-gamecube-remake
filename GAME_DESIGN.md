# Game Design

## Pillars
1. **Become the creature.** Transformations are the core verb for traversal, combat and puzzles.
2. **Raise a menagerie.** Capture and rescue creatures, evolve them through use, and bring two along as companions (documented GameCube-era concept).
3. **A 2001–2002 console adventure.** Readable spaces, chunky geometry, bright magic, short sessions with autosave.

## Heroine: Fenna (original)
A sprite-fairy apprentice with copper hair, a sky-blue tunic with amber trim, and dragonfly-style twin wings. These are original and deliberately different from Rare's heroine.
- Movement: walk/run (analogue), jump with variable height, glide (hold Jump while falling), surface swimming, vine climbing, dodge roll with i-frames
- Combat: Wisp Bolt (costs magic, homes on the lock-on target), lock-on
- Health: 4 hearts (8 half-hearts); +1 heart for collecting every mote in a region
- Magic: regenerates over time; refilled by motes and defeated enemies
- Creature specials use a separate elemental energy bar

## Core loop (current test level)
1. Explore the glade and collect glimmer motes.
2. Break a thorn cage to rescue a creature.
3. Use the creature to open a new path: cracked wall → ice barrier → underwater passage.
4. Recover the Forest Heartstone.

The full chain is covered by the automated test `full_puzzle_chain`.

## Combat
- Target lock, ranged and melee attacks, a charge attack (Boulder Charge), elemental damage multipliers, knockback and stagger on enemies, hurt/invulnerability frames on the player
- Enemies: Brambleblight (Plant). Weak to fire; resists water.
- Planned archetypes: armoured (needs Earth), flying (needs ranged or Pyrowing), elemental casters, mini-bosses with weak points

## GameCube-era systems
Implemented: capture vortex, two companions with temperaments, battle XP plus glowgrub feeding, three quick-swap form slots, a Creatures screen with a status card, boss face-off intros, and the see-through morph shell. See CREATURE_DESIGN.md. Raising stays light (no hunger or chores) and flight stays limited to gliding, following Rare's own reported lessons (HISTORICAL_EVIDENCE.md).

## Narrative (original, placeholder)
Our own premise, unrelated to Kameo's story: the Hollow Bloom, a creeping thorn blight, seals the realm's elemental creatures inside thorn cages. Fenna recovers a Heartstone from each region to restore the Great Tree. The final antagonist is the Thornwarden, a corrupted gardener spirit. See WORLD_DESIGN.md for regions.

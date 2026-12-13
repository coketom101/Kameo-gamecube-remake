# Technical Architecture

```
src/core      math, logging, crash handler (signals write crash.log)
src/render    Rasterizer (software, period-accurate look), procedural textures, mesh builders, bitmap font
src/audio     Synth: original chiptune/sample-free SFX and music, mixed on SDL's audio thread
src/game      World (terrain, colliders, puzzles), Player (state machine), creatures, models, Game (rules, saves, UI)
src/platform  main_sdl.cpp: SDL3 window, input, gamepad, audio stream, frame pacing, presentation
tests/        headless unit and gameplay tests (k64_tests)
tools/        k64_shots: headless screenshot renderer for visual review
recomp/       Branch A: recompilation scaffolding (no binaries)
```

## Key design decisions
- **The core has no SDL dependency.** `k64core` runs headless, so every gameplay system is tested without a window or GPU. That's why development is possible in a GPU-less build environment.
- **Software rasterizer:**
  - perspective-correct UVs, Gouraud vertex colour, near-plane clipping
  - z-buffer, alpha test, alpha and additive blending
  - linear fog
  - Texture filters: nearest, N64 three-point, or bilinear
  - Post effects: RGB555 4×4 ordered dither (N64 retro), quarter-res bloom (GameCube era), CRT scanlines and aperture mask
- **Fixed 60 Hz simulation**, decoupled from rendering. Presentation caps at 30 FPS (N64 retro), 60 (GameCube era) or a user value.
- **Detail scaling.** `gMeshDetail` and `TextureBank::generate(scale)` rebuild models and textures at 2× tessellation and resolution for GameCube-era mode.
- **Collision:** terrain heightfield, with exact triangle interpolation matching the mesh, plus AABB colliders with kinds Solid, Ledge, Vine, Ice and Cracked. The player is a vertical cylinder with a step height, plus a steep-slope limit.
- **Data-driven forms.** `FormStats` (speed, jump, gravity, size, swim/dive/glide/climb) defines each transformation. `roster()` lists all 12 planned creatures and their 3 evolution stages.

## Branch A / Branch B
- **Branch B** (this tree) is the playable reconstruction. It never requires any proprietary file.
- **Branch A** (`recomp/`) documents how an *authorised* binary would be processed (Ghidra → symbols → N64Recomp TOML → N64ModernRuntime + RT64), and the integration seam: the game-rule layer (`Game`) is kept separate from rendering and platform code, so recompiled logic or authorised assets could be bridged in later.

## Planned
- SDL3 GPU backend (Vulkan, D3D12, Metal) implementing the same draw interface, for high resolutions
- Multithreaded tile rasterization
- An asset pipeline (glTF import) for hand-made models

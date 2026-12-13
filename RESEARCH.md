# Research Archive

See HISTORICAL_EVIDENCE.md for the sourced history of the game. This file covers technology research.

## Can the original be recompiled?
**No.** Static recompilers need the original game binary:
- **N64Recomp** (MIT) statically recompiles N64 MIPS code into C. It needs the ROM, symbol metadata (currently an ELF from a decompilation project) and a TOML config. https://github.com/N64Recomp/N64Recomp
- **N64ModernRuntime** (ultramodern + librecomp) supplies the libultra/OS replacement and the glue for recompiled games. **RT64** is the matching renderer that takes N64 display lists. Zelda 64: Recompiled is the reference project using all three.
- **Ghidra** would be used to analyse an executable and recover symbols.
- MIPS R4300i, RSP and RDP knowledge only matters once a binary exists.

No Kameo N64 binary exists publicly, and no GameCube disc image is publicly available. Running these tools without a binary is pointless, as the brief itself says. `recomp/` (Branch A) keeps the scaffolding and the process for the day an **authorised** binary becomes available.

GameCube equivalents (Dolphin, decompilation-based PC ports) have the same requirement: a real disc image.

## Engine choice for the reconstruction (Branch B)
| Option | Pros | Cons |
|---|---|---|
| **C++20 + SDL3 + custom software renderer** (chosen) | Total control of the period look (3-point/bilinear filtering, RGB555 dither, fog, glow); no GPU needed, so it runs and tests headless in CI; one small static Windows .exe; structurally close to how recomp runtimes are built | We write our own tools; CPU cost rises at high resolutions |
| Godot 4 with retro shaders | Editor, scene tools, fast content iteration | Harder to match period rendering exactly; heavier runtime; less code-level control |
| raylib / bgfx + GPU renderer | Fast, GPU accelerated | Needs a GPU for testing (not available in this build environment) |

A GPU backend (SDL3 GPU API, which covers Vulkan, D3D12 and Metal) is planned behind the same draw interface for high-resolution enhanced mode. See TECHNICAL_ARCHITECTURE.md.

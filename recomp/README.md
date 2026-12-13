# Branch A: Recompilation (scaffolding only)

**There is no binary to recompile.** No N64 or GameCube build of Kameo is publicly available (see ../HISTORICAL_EVIDENCE.md). Do **not** add leaked, unauthorised or extracted proprietary files to this repository.

If an *authorised* prototype ever becomes available, for example released by the rights holder, the process would be:

1. **Identify the format.** N64: a z64/v64 ROM (MIPS R4300i, libultra). GameCube: a DOL/REL inside an ISO (PowerPC Gekko).
2. **N64 route:**
   - Ghidra with an N64 loader, then recover functions and symbols and produce an ELF via a decompilation-style split (splat)
   - Write an N64Recomp TOML: ROM path, ELF, output dir, stubs and ignored functions
   - Link the generated C against N64ModernRuntime (ultramodern + librecomp) with RT64 rendering
3. **GameCube route:** no mature static recompiler equivalent to N64Recomp is known. A decompilation (matching-build) project would be the realistic path.
4. **Integration with Branch B:** keep recompiled code behind its own runtime. Share only authorised assets through an importer, and label every recovered element "recovered" in ASSET_MANIFEST.md.

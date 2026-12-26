# CLAUDE.md: working notes for AI sessions

Read at the start of every session:
- PROJECT_STATUS.md
- NEXT_TASKS.md
- KNOWN_ISSUES.md
- CHANGELOG.md
- (as needed) TECHNICAL_ARCHITECTURE.md and HISTORICAL_EVIDENCE.md

Continue from the existing code. Never restart the project.

## Hard rules
- Never obtain, add or distribute ROMs, ISOs, leaked builds or extracted Rare/Microsoft assets.
- Never reproduce Kameo's actual characters, names, story, art or music. Use only original designs. Documented *mechanics* may inspire systems.
- Label content: "historical (sourced)" vs "original reconstruction".
- Don't claim a feature works unless a test or a run verified it. Record it in PROJECT_STATUS.md.

## Direction
GameCube-era (2001–2002) design on PC is the default. N64 Retro is an optional presentation mode.

Since 2026-12-26 new work goes into the Godot version in `godot/` (Windows and Android, free licensed assets allowed; record each in `godot/ASSET_SOURCES.md`). Read `godot/README.md`. The C++ version stays as it is.

## Commands
```
cmake -B build -DK64_BUILD_GAME=OFF && cmake --build build -j && ./build/k64_tests   # fast loop, no SDL
./build/k64_shots /tmp/shots    # then view the BMPs (convert to PNG) to check visuals
cmake -B build-win -DCMAKE_TOOLCHAIN_FILE=cmake/mingw-w64-x86_64.cmake && cmake --build build-win -j
```
Add a test in tests/test_main.cpp for each new mechanic (see the `Sim` helper).

## Conventions
- C++20, namespace k64; core stays SDL-free.
- World units are metres; +Y is up; a forward yaw of 0 faces -Z.
- Update CHANGELOG.md, PROJECT_STATUS.md and NEXT_TASKS.md at the end of each work block.

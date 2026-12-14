# Build

Requirements: CMake 3.20 or newer, a C++20 compiler, and git (SDL3 3.2.26 is fetched and linked statically).

## Windows (native, Visual Studio 2022 or newer)
```
cmake -B build -G "Visual Studio 17 2022" -A x64
cmake --build build --config Release
build\Release\shapebloom.exe
```

## Windows .exe cross-compiled from Linux (how the shipped build is produced)
```
sudo apt install mingw-w64 cmake
cmake -B build-win -DCMAKE_TOOLCHAIN_FILE=cmake/mingw-w64-x86_64.cmake -DCMAKE_BUILD_TYPE=Release
cmake --build build-win -j
```
The output `shapebloom.exe` is a single self-contained file, statically linked against SDL3 and the C++ runtime.

## Linux
```
cmake -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build -j
./build/shapebloom            # game
./build/k64_tests          # headless gameplay and renderer tests
./build/k64_shots out/     # render reference screenshots (BMP)
```
If you already have an SDL3 source checkout, add `-DFETCHCONTENT_SOURCE_DIR_SDL3=/path/to/SDL` to skip the download.
To build only the tests (no SDL needed), add `-DK64_BUILD_GAME=OFF`.

## Where files go
Settings, saves (`save0.sav` is the autosave, slots 1 to 3), `shapebloom.log` and `crash.log` are written to the SDL pref path:
- Windows: `%APPDATA%\Shapebloom\Shapebloom\`
- Linux: `~/.local/share/Shapebloom/Shapebloom/`

Saves and settings from builds before 0.18 (under `KameoReconstruction\Kameo64`) are copied into the new folder the first time the game starts.

Command-line flags: `--gamecube`, `--n64`, `--enhanced`, `--crt`, `--fullscreen`.

## Checking a build on a PC
`shapebloom.exe --smoke-test` starts a game, visits every region while rendering real frames, saves `smoke_test.bmp` to the data folder and exits with code 0. The log ends with `SMOKE TEST PASSED`.

The `windows-check` GitHub Actions workflow cross-builds the exe with MinGW exactly like the release zips, then runs `k64_tests.exe` and the smoke test on a Windows runner.

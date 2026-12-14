# Known Issues

- The Windows .exe has not been run: Wine crashes in the build container. Please report whether it starts on your PC; `crash.log` and `shapebloom.log` are in `%APPDATA%\Shapebloom\Shapebloom\`.
- The software renderer is single-threaded. Enhanced mode at high resolutions may drop below 60 FPS on slower CPUs. A GPU backend is planned.
- The camera can clip through tree canopies; canopies very close to the camera are hidden as a workaround.
- Key rebinding is only available by editing `settings.ini`.
- All art and audio are procedural placeholders.

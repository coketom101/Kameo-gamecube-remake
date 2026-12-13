# Known Issues

- The Windows .exe has not been run: Wine crashes in the build container. Please report whether it starts on your PC; `crash.log` and `kameo64.log` are in `%APPDATA%\KameoReconstruction\Kameo64\`.
- The software renderer is single-threaded. Enhanced mode at high resolutions may drop below 60 FPS on slower CPUs. A GPU backend is planned.
- The camera can clip through tree canopies; canopies very close to the camera are hidden as a workaround.
- Key rebinding is only available by editing `settings.ini`.
- All art and audio are procedural placeholders.
- The title still uses "Kameo 64", which is Rare/Microsoft's trademark. A public release must be renamed.

// SDL3 desktop frontend: window, input, audio, frame pacing, presentation modes.
#include <SDL3/SDL.h>
#include <SDL3/SDL_main.h>

#include <cstring>
#include <filesystem>
#include <string>

#include "core/log.h"
#include "game/game.h"

using namespace k64;

namespace {

struct App {
    SDL_Window* window = nullptr;
    SDL_Renderer* renderer = nullptr;
    SDL_Texture* texture = nullptr;
    int texW = 0, texH = 0;
    SDL_AudioStream* audio = nullptr;
    SDL_Gamepad* pad = nullptr;
    std::string prefPath;
};

void SDLCALL audioCallback(void* user, SDL_AudioStream* stream, int additional, int) {
    auto* game = static_cast<Game*>(user);
    static float buf[4096 * 2];
    while (additional > 0) {
        int frames = std::min(additional / int(sizeof(float) * 2), 4096);
        if (frames <= 0) break;
        game->synth().mix(buf, frames, 44100);
        SDL_PutAudioStreamData(stream, buf, frames * int(sizeof(float)) * 2);
        additional -= frames * int(sizeof(float)) * 2;
    }
}

SDL_Scancode sc(const Settings& s, const char* action) {
    auto it = s.keys.find(action);
    if (it == s.keys.end()) return SDL_SCANCODE_UNKNOWN;
    return SDL_GetScancodeFromName(it->second.c_str());
}

// Gamepad button names used in settings.ini (Xbox-style; A = bottom face button).
struct PadName { const char* name; SDL_GamepadButton button; };
const PadName kPadNames[] = {
    {"A", SDL_GAMEPAD_BUTTON_SOUTH},          {"B", SDL_GAMEPAD_BUTTON_EAST},
    {"X", SDL_GAMEPAD_BUTTON_WEST},           {"Y", SDL_GAMEPAD_BUTTON_NORTH},
    {"LB", SDL_GAMEPAD_BUTTON_LEFT_SHOULDER}, {"RB", SDL_GAMEPAD_BUTTON_RIGHT_SHOULDER},
    {"LS", SDL_GAMEPAD_BUTTON_LEFT_STICK},    {"RS", SDL_GAMEPAD_BUTTON_RIGHT_STICK},
    {"Back", SDL_GAMEPAD_BUTTON_BACK},        {"Start", SDL_GAMEPAD_BUTTON_START},
    {"DUp", SDL_GAMEPAD_BUTTON_DPAD_UP},      {"DDown", SDL_GAMEPAD_BUTTON_DPAD_DOWN},
    {"DLeft", SDL_GAMEPAD_BUTTON_DPAD_LEFT},  {"DRight", SDL_GAMEPAD_BUTTON_DPAD_RIGHT},
};
const char* padButtonName(Uint8 b) {
    for (const PadName& p : kPadNames)
        if (p.button == b) return p.name;
    return nullptr;
}

void ensureTexture(App& a, int w, int h) {
    if (a.texture && a.texW == w && a.texH == h) return;
    if (a.texture) SDL_DestroyTexture(a.texture);
    a.texture = SDL_CreateTexture(a.renderer, SDL_PIXELFORMAT_ARGB8888, SDL_TEXTUREACCESS_STREAMING, w, h);
    SDL_SetTextureScaleMode(a.texture, SDL_SCALEMODE_NEAREST);
    a.texW = w;
    a.texH = h;
}

}  // namespace

int main(int argc, char** argv) {
    App app;
    if (!SDL_Init(SDL_INIT_VIDEO | SDL_INIT_AUDIO | SDL_INIT_GAMEPAD)) {
        SDL_ShowSimpleMessageBox(SDL_MESSAGEBOX_ERROR, "Shapebloom", SDL_GetError(), nullptr);
        return 1;
    }
    char* pref = SDL_GetPrefPath("Shapebloom", "Shapebloom");
    app.prefPath = pref ? pref : "./";
    SDL_free(pref);
    // Builds before 0.18 used the working title's data folder; bring saves and settings across once.
    int migrated = 0;
    if (pref) {
        std::error_code ec;
        std::filesystem::path now(app.prefPath), old = now.parent_path().parent_path().parent_path() / "KameoReconstruction" / "Kameo64";
        if (std::filesystem::is_directory(old, ec) && !std::filesystem::exists(now / "save0.sav", ec))
            for (const auto& e : std::filesystem::directory_iterator(old, ec))
                if (e.is_regular_file(ec) && e.path().extension() != ".log" &&
                    std::filesystem::copy_file(e.path(), now / e.path().filename(), std::filesystem::copy_options::skip_existing, ec))
                    ++migrated;
    }
    logInit(app.prefPath + "shapebloom.log", app.prefPath + "crash.log");
    installCrashHandler();
    logf("Shapebloom %s (fan-made homage) starting", K64_VERSION);
    if (migrated) logf("copied %d files from the old Kameo64 data folder", migrated);
    logf("data folder: %s", app.prefPath.c_str());

    Settings settings;
    settings.setDefaultKeys();
    std::string settingsPath = app.prefPath + "settings.ini";
    if (!settings.load(settingsPath)) settings.save(settingsPath);
    // --smoke-test: start a game, visit every region while rendering and presenting real
    // frames, save a screenshot, then quit with exit code 0. Used to check a build on a PC.
    int smokeFrames = -1;
    for (int i = 1; i < argc; ++i) {
        if (!std::strcmp(argv[i], "--smoke-test")) smokeFrames = 0;
        if (!std::strcmp(argv[i], "--gamecube")) settings.presentation = 0;
        if (!std::strcmp(argv[i], "--n64")) settings.presentation = 1;
        if (!std::strcmp(argv[i], "--enhanced")) settings.presentation = 2;
        if (!std::strcmp(argv[i], "--crt")) settings.crt = true;
        if (!std::strcmp(argv[i], "--fullscreen")) settings.fullscreen = true;
    }

    app.window = SDL_CreateWindow("Shapebloom (fan-made homage)", settings.windowWidth,
                                  settings.windowHeight, SDL_WINDOW_RESIZABLE | (settings.fullscreen ? SDL_WINDOW_FULLSCREEN : 0));
    if (!app.window) {
        logf("window failed: %s", SDL_GetError());
        return 1;
    }
    app.renderer = SDL_CreateRenderer(app.window, nullptr);
    if (!app.renderer) {
        logf("renderer failed: %s", SDL_GetError());
        return 1;
    }
    SDL_SetRenderVSync(app.renderer, settings.vsync ? 1 : 0);
    logf("SDL renderer: %s", SDL_GetRendererName(app.renderer));

    Game game(settings);
    game.saveDir = app.prefPath.substr(0, app.prefPath.size() - 1);
    if (const char* base = SDL_GetBasePath()) game.assetDir = std::string(base) + "assets";
    game.init();

    SDL_AudioSpec spec{SDL_AUDIO_F32, 2, 44100};
    app.audio = SDL_OpenAudioDeviceStream(SDL_AUDIO_DEVICE_DEFAULT_PLAYBACK, &spec, audioCallback, &game);
    if (app.audio) SDL_ResumeAudioStreamDevice(app.audio);
    else logf("audio unavailable: %s", SDL_GetError());

    Rasterizer raster;
    std::vector<uint32_t> pixels;
    InputState in;
    bool prevHeld[BTN_COUNT] = {};
    bool prevLT = false, prevRT = false;
    bool running = true;
    const double simDt = 1.0 / 60.0;
    double acc = 0;
    Uint64 last = SDL_GetTicksNS();
    Uint64 lastPresent = 0;
    float mouseDX = 0, mouseDY = 0;
    int shotCounter = 0;

    if (smokeFrames >= 0) logf("smoke test: starting");
    while (running && !game.quitRequested()) {
        if (smokeFrames >= 0) {
            // One region every 60 frames, starting from a fresh game.
            int f = smokeFrames++;
            if (f == 30) {
                game.startNewGame();
                game.setMode(Mode::Playing);
            }
            if (f > 30 && (f - 30) % 60 == 0) {
                int r = (f - 30) / 60;
                if (r < REGION_COUNT) {
                    game.enterRegion(r, 0);
                    game.setMode(Mode::Playing);
                    logf("smoke test: region %d (%s) ok", r, regionName(r));
                } else {
                    std::string p = app.prefPath + "smoke_test.bmp";
                    raster.saveBMP(p, settings.useDither());
                    logf("smoke test: screenshot %s", p.c_str());
                    logf("SMOKE TEST PASSED (%d frames)", f);
                    running = false;
                }
            }
        }
        SDL_Event ev;
        while (SDL_PollEvent(&ev)) {
            switch (ev.type) {
                case SDL_EVENT_QUIT: running = false; break;
                case SDL_EVENT_MOUSE_MOTION:
                    if (SDL_GetWindowRelativeMouseMode(app.window)) {
                        mouseDX += ev.motion.xrel;
                        mouseDY += ev.motion.yrel;
                    }
                    break;
                case SDL_EVENT_GAMEPAD_ADDED:
                    if (!app.pad) {
                        app.pad = SDL_OpenGamepad(ev.gdevice.which);
                        logf("gamepad connected: %s", SDL_GetGamepadName(app.pad));
                    }
                    break;
                case SDL_EVENT_GAMEPAD_REMOVED:
                    if (app.pad && SDL_GetGamepadID(app.pad) == ev.gdevice.which) {
                        SDL_CloseGamepad(app.pad);
                        app.pad = nullptr;
                    }
                    break;
                case SDL_EVENT_GAMEPAD_BUTTON_DOWN:
                    if (const char* n = padButtonName(ev.gbutton.button)) in.padName = n;
                    break;
                case SDL_EVENT_TEXT_INPUT:
                    if (game.consoleOpen) in.text += ev.text.text;
                    break;
                case SDL_EVENT_KEY_DOWN:
                    if (ev.key.repeat && ev.key.scancode != SDL_SCANCODE_BACKSPACE) break;
                    if (ev.key.scancode == SDL_SCANCODE_BACKSPACE) in.backspace = true;
                    in.keyName = SDL_GetScancodeName(ev.key.scancode);
                    if (ev.key.scancode == SDL_SCANCODE_MINUS && !game.consoleOpen) in.formSelect = 10;  // Frostmaw
                    if (ev.key.scancode == SDL_SCANCODE_EQUALS && !game.consoleOpen) in.formSelect = 11;  // Pyrowing
                    if (ev.key.scancode == SDL_SCANCODE_LEFTBRACKET && !game.consoleOpen) in.formSelect = 12;  // Burrowfang
                    if (ev.key.scancode == SDL_SCANCODE_RIGHTBRACKET && !game.consoleOpen) in.formSelect = 13;  // Stormtail
                    if (ev.key.scancode == SDL_SCANCODE_BACKSLASH && !game.consoleOpen) in.formSelect = 14;  // Abysshell
                    if (ev.key.scancode >= SDL_SCANCODE_1 && ev.key.scancode <= SDL_SCANCODE_0 && !game.consoleOpen)
                        in.formSelect = ev.key.scancode - SDL_SCANCODE_1;
                    if (ev.key.scancode == SDL_SCANCODE_F2) settings.cyclePresentation();
                    if (ev.key.scancode == SDL_SCANCODE_F3) settings.crt = !settings.crt;
                    if (ev.key.scancode == SDL_SCANCODE_F4) settings.dither = !settings.dither;
                    if (ev.key.scancode == SDL_SCANCODE_F5) settings.threePointFilter = !settings.threePointFilter;
                    if (ev.key.scancode == SDL_SCANCODE_F11) {
                        settings.fullscreen = !settings.fullscreen;
                        SDL_SetWindowFullscreen(app.window, settings.fullscreen);
                    }
                    if (ev.key.scancode == SDL_SCANCODE_F12) {
                        std::string p = app.prefPath + "screenshot" + std::to_string(shotCounter++) + ".bmp";
                        raster.saveBMP(p, settings.useDither());
                        logf("screenshot saved: %s", p.c_str());
                    }
                    break;
                default: break;
            }
        }

        // Build held button state from keyboard, mouse and gamepad.
        const bool* ks = SDL_GetKeyboardState(nullptr);
        auto key = [&](const char* a) { SDL_Scancode s = sc(settings, a); return s != SDL_SCANCODE_UNKNOWN && ks[s]; };
        auto pb = [&](SDL_GamepadButton b) { return app.pad && SDL_GetGamepadButton(app.pad, b); };
        auto axis = [&](SDL_GamepadAxis ax) {
            if (!app.pad) return 0.f;
            float v = SDL_GetGamepadAxis(app.pad, ax) / 32767.f;
            return std::fabs(v) < 0.2f ? 0.f : (v - (v > 0 ? 0.2f : -0.2f)) / 0.8f;
        };
        // Triggers count as buttons LT/RT once pulled past half way.
        bool ltNow = axis(SDL_GAMEPAD_AXIS_LEFT_TRIGGER) > 0.5f, rtNow = axis(SDL_GAMEPAD_AXIS_RIGHT_TRIGGER) > 0.5f;
        if (ltNow && !prevLT) in.padName = "LT";
        if (rtNow && !prevRT) in.padName = "RT";
        prevLT = ltNow;
        prevRT = rtNow;
        auto padAct = [&](const char* action) {
            if (!app.pad) return false;
            auto it = settings.pad.find(action);
            if (it == settings.pad.end()) return false;
            const std::string& n = it->second;
            if (n == "LT") return ltNow;
            if (n == "RT") return rtNow;
            for (const PadName& p : kPadNames)
                if (n == p.name) return SDL_GetGamepadButton(app.pad, p.button);
            return false;
        };
        SDL_MouseButtonFlags mb = SDL_GetMouseState(nullptr, nullptr);
        bool rel = SDL_GetWindowRelativeMouseMode(app.window);
        bool held[BTN_COUNT] = {};
        if (!game.consoleOpen) {
            held[BTN_JUMP] = key("jump") || padAct("jump");
            held[BTN_ATTACK] = key("attack") || (rel && (mb & SDL_BUTTON_LMASK)) || padAct("attack");
            held[BTN_SPECIAL] = key("special") || (rel && (mb & SDL_BUTTON_RMASK)) || padAct("special");
            held[BTN_DODGE] = key("dodge") || padAct("dodge");
            held[BTN_LOCK] = key("lock_on") || (rel && (mb & SDL_BUTTON_MMASK)) || padAct("lock_on");
            held[BTN_WHEEL] = key("wheel") || padAct("wheel");
            held[BTN_WALK] = key("walk") || padAct("walk");
            held[BTN_UP] = ks[SDL_SCANCODE_UP] || key("move_forward") || pb(SDL_GAMEPAD_BUTTON_DPAD_UP);
            held[BTN_DOWN] = ks[SDL_SCANCODE_DOWN] || key("move_back") || pb(SDL_GAMEPAD_BUTTON_DPAD_DOWN);
            bool menu = game.mode() != Mode::Playing && game.mode() != Mode::Wheel;
            held[BTN_LEFT] = pb(SDL_GAMEPAD_BUTTON_DPAD_LEFT) || (menu && (ks[SDL_SCANCODE_LEFT] || key("move_left")));
            held[BTN_RIGHT] = pb(SDL_GAMEPAD_BUTTON_DPAD_RIGHT) || (menu && (ks[SDL_SCANCODE_RIGHT] || key("move_right")));
            // Quick-swap form slots: keys Z/X/C, gamepad D-pad left / Y / D-pad right by default.
            // In menus the D-pad navigates instead.
            held[BTN_SLOT1] = key("slot1") || (!menu && padAct("slot1"));
            held[BTN_SLOT2] = key("slot2") || (!menu && padAct("slot2"));
            held[BTN_SLOT3] = key("slot3") || (!menu && padAct("slot3"));
            held[BTN_COMMAND] = key("command") || padAct("command");
            held[BTN_MAP] = key("map") || padAct("map");
        }
        held[BTN_PAUSE] = key("pause") || padAct("pause");
        held[BTN_CONFIRM] = ks[SDL_SCANCODE_RETURN] || ks[SDL_SCANCODE_KP_ENTER] || pb(SDL_GAMEPAD_BUTTON_SOUTH);
        held[BTN_BACK] = ks[SDL_SCANCODE_ESCAPE] || pb(SDL_GAMEPAD_BUTTON_EAST);
        held[BTN_CONSOLE] = key("console") || ks[SDL_SCANCODE_GRAVE];
        for (int b = 0; b < BTN_COUNT; ++b) {
            if (held[b] && !prevHeld[b]) in.pressed[b] = true;
            in.held[b] = held[b];
            prevHeld[b] = held[b];
        }
        float mx = 0, my = 0;
        if (!game.consoleOpen) {
            mx = (key("move_right") ? 1.f : 0.f) - (key("move_left") ? 1.f : 0.f) + axis(SDL_GAMEPAD_AXIS_LEFTX);
            my = (key("move_forward") ? 1.f : 0.f) - (key("move_back") ? 1.f : 0.f) - axis(SDL_GAMEPAD_AXIS_LEFTY);
        }
        float ml = std::sqrt(mx * mx + my * my);
        if (ml > 1) { mx /= ml; my /= ml; }
        in.moveX = mx;
        in.moveY = my;

        // Relative mouse only while actually playing.
        bool wantRel = game.mode() == Mode::Playing && !game.consoleOpen;
        if (wantRel != rel) SDL_SetWindowRelativeMouseMode(app.window, wantRel);
        if (game.consoleOpen) SDL_StartTextInput(app.window); else SDL_StopTextInput(app.window);

        Uint64 now = SDL_GetTicksNS();
        double frame = double(now - last) / 1e9;
        last = now;
        if (frame > 0.25) frame = 0.25;
        acc += frame;
        if (smokeFrames >= 0) acc = simDt;  // one fixed step per presented frame
        // Camera input: mouse is per-frame, stick and arrow keys are rates.
        float camRateX = (ks[SDL_SCANCODE_RIGHT] ? 1.f : 0.f) - (ks[SDL_SCANCODE_LEFT] ? 1.f : 0.f) + axis(SDL_GAMEPAD_AXIS_RIGHTX);
        float camRateY = (ks[SDL_SCANCODE_DOWN] ? 1.f : 0.f) - (ks[SDL_SCANCODE_UP] ? 1.f : 0.f) + axis(SDL_GAMEPAD_AXIS_RIGHTY);
        if (game.mode() != Mode::Playing) camRateX = camRateY = 0;
        bool stepped = false;
        while (acc >= simDt) {
            in.lookX = mouseDX * 0.0035f * settings.mouseSensitivity + camRateX * 2.6f * float(simDt) * settings.stickSensitivity;
            in.lookY = mouseDY * 0.0035f * settings.mouseSensitivity + camRateY * 1.8f * float(simDt) * settings.stickSensitivity;
            mouseDX = mouseDY = 0;
            game.update(float(simDt), in);
            in.clearEdges();
            acc -= simDt;
            stepped = true;
        }
        (void)stepped;
        if (game.settingsDirty) {
            settings.save(settingsPath);
            game.settingsDirty = false;
            if (settings.fullscreen != bool(SDL_GetWindowFlags(app.window) & SDL_WINDOW_FULLSCREEN))
                SDL_SetWindowFullscreen(app.window, settings.fullscreen);
        }

        // Frame pacing: GameCube-era mode targets 60 FPS, N64 retro mode 30 FPS.
        int cap = smokeFrames >= 0 ? 0 : settings.frameCap();
        if (cap > 0) {
            Uint64 minNs = Uint64(1e9 / cap);
            Uint64 t = SDL_GetTicksNS();
            if (lastPresent && t - lastPresent < minNs) {
                SDL_DelayNS(std::min<Uint64>(minNs - (t - lastPresent), 2000000));
                continue;
            }
            lastPresent = SDL_GetTicksNS();
        }

        int iw = settings.renderWidth();
        int ih = settings.renderHeight();
        if (raster.width() != iw || raster.height() != ih) raster.resize(iw, ih);
        game.render(raster);
        bool dither = settings.useDither();
        int crtScale = 0;
        if (settings.crt) {
            crtScale = std::max(2, std::min(4, 960 / iw));
            raster.presentCRT(pixels, crtScale, dither);
        } else {
            raster.present(pixels, dither);
        }
        int ow = crtScale ? iw * crtScale : iw, oh = crtScale ? ih * crtScale : ih;
        ensureTexture(app, ow, oh);
        SDL_UpdateTexture(app.texture, nullptr, pixels.data(), ow * 4);
        SDL_SetRenderLogicalPresentation(app.renderer, ow, oh, SDL_LOGICAL_PRESENTATION_LETTERBOX);
        SDL_SetRenderDrawColor(app.renderer, 0, 0, 0, 255);
        SDL_RenderClear(app.renderer);
        SDL_RenderTexture(app.renderer, app.texture, nullptr, nullptr);
        SDL_RenderPresent(app.renderer);
    }

    settings.save(settingsPath);
    logf("shutdown");
    if (app.audio) SDL_DestroyAudioStream(app.audio);
    if (app.pad) SDL_CloseGamepad(app.pad);
    SDL_DestroyTexture(app.texture);
    SDL_DestroyRenderer(app.renderer);
    SDL_DestroyWindow(app.window);
    SDL_Quit();
    return 0;
}

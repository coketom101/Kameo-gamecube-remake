// User settings persisted to settings.ini.
#pragma once
#include <map>
#include <string>

namespace k64 {

struct Settings {
    // Presentation
    // 0 = GameCube-era (default): 640x480 4:3, 60 FPS, bilinear, glow, richer models
    // 1 = N64 retro: 320x240 4:3, 30 FPS, RGB555 dither, 3-point filter
    // 2 = Enhanced: enhancedWidth x enhancedHeight (widescreen), fpsCap, GameCube-era effects
    int presentation = 0;
    int enhancedWidth = 960;      // internal render size in enhanced mode
    int enhancedHeight = 540;
    bool crt = false;
    bool dither = true;
    bool threePointFilter = true;
    int fpsCap = 120;              // enhanced mode cap (0 = uncapped)
    bool fullscreen = false;
    int windowWidth = 1280, windowHeight = 960;
    bool vsync = true;
    // Audio
    float masterVolume = 0.8f, musicVolume = 0.6f, sfxVolume = 0.9f;
    // Controls / accessibility
    float mouseSensitivity = 1.0f;
    float stickSensitivity = 1.0f;
    bool invertY = false;
    bool autoCamera = true;
    bool screenShake = true;
    bool hitStop = true;  // freeze a few frames when an attack lands
    bool bossIntros = true;     // face-off intro before boss fights
    bool ghostShell = true;     // creature forms drawn see-through with Fenna inside
    bool largeText = false;
    bool highContrastHud = false;
    float gameSpeed = 1.0f;       // accessibility slow-mode (0.5 .. 1.0)
    bool holdToGlide = true;
    bool tutorialHints = true;  // first-time control hints
    int difficulty = 1;         // 0 Gentle, 1 Normal, 2 Fierce
    const char* difficultyName() const { return difficulty == 0 ? "Gentle" : difficulty == 2 ? "Fierce" : "Normal"; }
    float damageTakenScale() const { return difficulty == 0 ? 0.5f : difficulty == 2 ? 1.5f : 1.f; }
    float enemyHealthScale() const { return difficulty == 0 ? 0.75f : difficulty == 2 ? 1.5f : 1.f; }
    // Key bindings (action -> SDL key name), editable in settings.ini
    std::map<std::string, std::string> keys;
    // Gamepad bindings (action -> button name: A B X Y LB RB LT RT LS RS Back Start DUp DDown DLeft DRight)
    std::map<std::string, std::string> pad;

    bool retro() const { return presentation == 1; }
    int renderWidth() const { return presentation == 1 ? 320 : presentation == 0 ? 640 : enhancedWidth; }
    int renderHeight() const { return presentation == 1 ? 240 : presentation == 0 ? 480 : enhancedHeight; }
    int frameCap() const { return presentation == 1 ? 30 : presentation == 0 ? 60 : fpsCap; }
    bool useDither() const { return retro() && dither; }
    bool useBloom() const { return !retro() && bloom; }
    const char* presentationName() const {
        return presentation == 1 ? "N64 Retro" : presentation == 0 ? "GameCube Era" : "Enhanced Wide";
    }
    void cyclePresentation() { presentation = (presentation + 1) % 3; }
    bool bloom = true;

    void setDefaultKeys();
    bool load(const std::string& path);
    bool save(const std::string& path) const;
};

}  // namespace k64

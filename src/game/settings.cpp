#include "game/settings.h"

#include <algorithm>
#include <fstream>
#include <sstream>

namespace k64 {

void Settings::setDefaultKeys() {
    keys = {{"move_forward", "W"}, {"move_back", "S"},   {"move_left", "A"},     {"move_right", "D"},
            {"jump", "Space"},     {"attack", "J"},      {"special", "K"},       {"dodge", "L"},
            {"lock_on", "F"},      {"wheel", "Q"},       {"walk", "Left Ctrl"},  {"pause", "Escape"},
            {"console", "F1"},     {"cam_left", "Left"}, {"cam_right", "Right"}, {"cam_up", "Up"},
            {"cam_down", "Down"},  {"slot1", "Z"},      {"slot2", "X"},         {"slot3", "C"},
            {"command", "V"}, {"map", "M"}};
    // Gamepad layout (Xbox-style names; A = bottom face button). Menus always use A/B and the D-pad.
    pad = {{"jump", "A"},     {"attack", "X"}, {"special", "B"},  {"dodge", "LB"},   {"lock_on", "LT"},
           {"wheel", "RB"},   {"pause", "Start"}, {"slot1", "DLeft"}, {"slot2", "Y"}, {"slot3", "DRight"},
           {"command", "Back"}, {"map", "RS"},  {"walk", "LS"}};
}

bool Settings::load(const std::string& path) {
    if (keys.empty()) setDefaultKeys();
    std::ifstream f(path);
    if (!f) return false;
    std::string line;
    while (std::getline(f, line)) {
        if (line.empty() || line[0] == '#' || line[0] == '[') continue;
        auto eq = line.find('=');
        if (eq == std::string::npos) continue;
        std::string k = line.substr(0, eq), v = line.substr(eq + 1);
        auto trim = [](std::string& s) {
            while (!s.empty() && (s.back() == ' ' || s.back() == '\r')) s.pop_back();
            while (!s.empty() && s.front() == ' ') s.erase(s.begin());
        };
        trim(k);
        trim(v);
        auto b = [&] { return v == "1" || v == "true"; };
        auto fl = [&] { return std::stof(v); };
        try {
            if (k == "presentation") presentation = std::stoi(v) % 3;
            else if (k == "bloom") bloom = b();
            else if (k == "enhanced_width") enhancedWidth = std::stoi(v);
            else if (k == "enhanced_height") enhancedHeight = std::stoi(v);
            else if (k == "crt") crt = b();
            else if (k == "dither") dither = b();
            else if (k == "three_point_filter") threePointFilter = b();
            else if (k == "fps_cap") fpsCap = std::stoi(v);
            else if (k == "fullscreen") fullscreen = b();
            else if (k == "window_width") windowWidth = std::stoi(v);
            else if (k == "window_height") windowHeight = std::stoi(v);
            else if (k == "vsync") vsync = b();
            else if (k == "master_volume") masterVolume = fl();
            else if (k == "music_volume") musicVolume = fl();
            else if (k == "sfx_volume") sfxVolume = fl();
            else if (k == "mouse_sensitivity") mouseSensitivity = fl();
            else if (k == "stick_sensitivity") stickSensitivity = fl();
            else if (k == "invert_y") invertY = b();
            else if (k == "auto_camera") autoCamera = b();
            else if (k == "screen_shake") screenShake = b();
            else if (k == "hit_stop") hitStop = b();
            else if (k == "boss_intros") bossIntros = b();
            else if (k == "ghost_shell") ghostShell = b();
            else if (k == "large_text") largeText = b();
            else if (k == "high_contrast_hud") highContrastHud = b();
            else if (k == "game_speed") gameSpeed = fl();
            else if (k == "hold_to_glide") holdToGlide = b();
            else if (k == "tutorial_hints") tutorialHints = b();
            else if (k.rfind("key.", 0) == 0) keys[k.substr(4)] = v;
            else if (k.rfind("pad.", 0) == 0) pad[k.substr(4)] = v;
            else if (k == "difficulty") difficulty = std::clamp(std::stoi(v), 0, 2);
        } catch (...) {
            // ignore malformed values, keep defaults
        }
    }
    if (enhancedWidth < 160) enhancedWidth = 160;
    if (enhancedHeight < 120) enhancedHeight = 120;
    if (gameSpeed < 0.5f) gameSpeed = 0.5f;
    if (gameSpeed > 1.f) gameSpeed = 1.f;
    return true;
}

bool Settings::save(const std::string& path) const {
    std::ofstream f(path);
    if (!f) return false;
    f << "# Shapebloom settings\n[video]\n";
    f << "presentation=" << presentation << "\nbloom=" << bloom << "\nenhanced_width=" << enhancedWidth << "\nenhanced_height=" << enhancedHeight
      << "\ncrt=" << crt << "\ndither=" << dither << "\nthree_point_filter=" << threePointFilter
      << "\nfps_cap=" << fpsCap << "\nfullscreen=" << fullscreen << "\nwindow_width=" << windowWidth
      << "\nwindow_height=" << windowHeight << "\nvsync=" << vsync << "\n[audio]\nmaster_volume=" << masterVolume
      << "\nmusic_volume=" << musicVolume << "\nsfx_volume=" << sfxVolume << "\n[controls]\nmouse_sensitivity="
      << mouseSensitivity << "\nstick_sensitivity=" << stickSensitivity << "\ninvert_y=" << invertY
      << "\nauto_camera=" << autoCamera << "\ndifficulty=" << difficulty << "\nhold_to_glide=" << holdToGlide << "\ntutorial_hints=" << tutorialHints
      << "\n[accessibility]\nscreen_shake=" << screenShake << "\nhit_stop=" << hitStop << "\nlarge_text=" << largeText
      << "\nhigh_contrast_hud=" << highContrastHud << "\nboss_intros=" << bossIntros << "\nghost_shell=" << ghostShell << "\ngame_speed=" << gameSpeed << "\n[keys]\n";
    for (auto& [k, v] : keys) f << "key." << k << "=" << v << "\n";
    f << "[gamepad]\n";
    for (auto& [k, v] : pad) f << "pad." << k << "=" << v << "\n";
    return true;
}

}  // namespace k64

// In-game Settings and Controls (key rebinding) menus.
#include <cstdio>

#include "game/game.h"
#include "render/font.h"

namespace k64 {
namespace {
const char* kActions[] = {"move_forward", "move_back", "move_left", "move_right", "jump",   "attack",
                          "special",      "dodge",     "lock_on",   "wheel",      "walk",   "pause",
                          "cam_left",     "cam_right", "cam_up",    "cam_down",   "console", "slot1", "slot2", "slot3", "command", "map"};
constexpr int kActionCount = int(sizeof(kActions) / sizeof(kActions[0]));
const int kFpsOptions[] = {30, 60, 120, 144, 240, 0};

std::string pct(float v) { return std::to_string(int(std::round(v * 100))) + "%"; }
std::string onOff(bool b) { return b ? "On" : "Off"; }
}  // namespace

std::vector<std::pair<std::string, std::string>> Game::settingsRows() const {
    const Settings& s = settings_;
    char sens[16];
    std::snprintf(sens, sizeof sens, "%.2f", s.mouseSensitivity);
    return {
        {"Look", s.presentationName()},
        {"CRT filter", onOff(s.crt)},
        {"Glow (bloom)", onOff(s.bloom)},
        {"Retro dither", onOff(s.dither)},
        {"FPS cap (wide mode)", s.fpsCap ? std::to_string(s.fpsCap) : "Unlimited"},
        {"Master volume", pct(s.masterVolume)},
        {"Music volume", pct(s.musicVolume)},
        {"Effects volume", pct(s.sfxVolume)},
        {"Mouse sensitivity", sens},
        {"Invert camera Y", onOff(s.invertY)},
        {"Auto camera", onOff(s.autoCamera)},
        {"Screen shake", onOff(s.screenShake)},
        {"Large text", onOff(s.largeText)},
        {"High-contrast HUD", onOff(s.highContrastHud)},
        {"Game speed", pct(s.gameSpeed)},
        {"Boss intros", onOff(s.bossIntros)},
        {"See-through transform", onOff(s.ghostShell)},
        {"Hold jump to glide", onOff(s.holdToGlide)},
        {"Tutorial hints", onOff(s.tutorialHints)},
        {"Difficulty", s.difficultyName()},
        {"Controls...", ""},
        {"Back", ""},
    };
}

void Game::adjustSetting(int row, int dir) {
    Settings& s = settings_;
    auto vol = [&](float& v) { v = clampf(std::round((v + 0.1f * dir) * 10) / 10, 0.f, 1.f); };
    switch (row) {
        case 0: s.presentation = (s.presentation + (dir < 0 ? 2 : 1)) % 3; break;
        case 1: s.crt = !s.crt; break;
        case 2: s.bloom = !s.bloom; break;
        case 3: s.dither = !s.dither; break;
        case 4: {
            int n = int(sizeof(kFpsOptions) / sizeof(int)), i = 0;
            for (int k = 0; k < n; ++k) if (kFpsOptions[k] == s.fpsCap) i = k;
            s.fpsCap = kFpsOptions[(i + (dir < 0 ? n - 1 : 1)) % n];
            break;
        }
        case 5: vol(s.masterVolume); break;
        case 6: vol(s.musicVolume); break;
        case 7: vol(s.sfxVolume); break;
        case 8: s.mouseSensitivity = clampf(s.mouseSensitivity + 0.1f * dir, 0.2f, 3.f); break;
        case 9: s.invertY = !s.invertY; break;
        case 10: s.autoCamera = !s.autoCamera; break;
        case 11: s.screenShake = !s.screenShake; break;
        case 12: s.largeText = !s.largeText; break;
        case 13: s.highContrastHud = !s.highContrastHud; break;
        case 14: s.gameSpeed = s.gameSpeed > 0.9f ? (dir < 0 ? 0.5f : 0.75f) : s.gameSpeed > 0.6f ? (dir < 0 ? 1.f : 0.5f) : (dir < 0 ? 0.75f : 1.f); break;
        case 15: s.bossIntros = !s.bossIntros; break;
        case 16: s.ghostShell = !s.ghostShell; break;
        case 17: s.holdToGlide = !s.holdToGlide; break;
        case 18: s.tutorialHints = !s.tutorialHints; break;
        case 19: s.difficulty = (s.difficulty + (dir < 0 ? 2 : 1)) % 3; break;
        default: return;
    }
    settingsDirty = true;
    synth_.play(Sfx::MenuMove);
}

void Game::updateSettingsMenu(const InputState& in) {
    if (mode_ == Mode::Controls) {
        int n = kActionCount + 2;  // + "Reset defaults" + "Back"
        if (rebinding_ >= 0) {
            // A key rebinds the keyboard; a gamepad button rebinds the pad. Escape cancels.
            if (!in.keyName.empty()) {
                if (in.keyName != "Escape" || std::string(kActions[rebinding_]) == "pause") {
                    settings_.keys[kActions[rebinding_]] = in.keyName;
                    settingsDirty = true;
                }
                rebinding_ = -1;
                synth_.play(Sfx::MenuSelect);
            } else if (!in.padName.empty()) {
                // Swap with any action already on that button so nothing ends up doubled.
                std::string action = kActions[rebinding_];
                std::string old = settings_.pad.count(action) ? settings_.pad[action] : "";
                for (auto& [a, b] : settings_.pad)
                    if (b == in.padName && a != action) b = old;
                settings_.pad[action] = in.padName;
                settingsDirty = true;
                rebinding_ = -1;
                synth_.play(Sfx::MenuSelect);
            }
            return;
        }
        if (in.pressed[BTN_UP]) { menuIndex_ = (menuIndex_ + n - 1) % n; synth_.play(Sfx::MenuMove); }
        if (in.pressed[BTN_DOWN]) { menuIndex_ = (menuIndex_ + 1) % n; synth_.play(Sfx::MenuMove); }
        bool back = in.pressed[BTN_PAUSE] || in.pressed[BTN_BACK];
        if (in.pressed[BTN_CONFIRM]) {
            if (menuIndex_ < kActionCount) rebinding_ = menuIndex_;
            else if (menuIndex_ == kActionCount) { settings_.setDefaultKeys(); settingsDirty = true; }
            else back = true;
            synth_.play(Sfx::MenuSelect);
        }
        if (back && rebinding_ < 0) { mode_ = Mode::Settings; menuIndex_ = int(settingsRows().size()) - 2; }
        return;
    }
    int n = int(settingsRows().size());
    if (in.pressed[BTN_UP]) { menuIndex_ = (menuIndex_ + n - 1) % n; synth_.play(Sfx::MenuMove); }
    if (in.pressed[BTN_DOWN]) { menuIndex_ = (menuIndex_ + 1) % n; synth_.play(Sfx::MenuMove); }
    if (in.pressed[BTN_LEFT]) adjustSetting(menuIndex_, -1);
    if (in.pressed[BTN_RIGHT]) adjustSetting(menuIndex_, +1);
    bool back = in.pressed[BTN_PAUSE] || in.pressed[BTN_BACK];
    if (in.pressed[BTN_CONFIRM]) {
        if (menuIndex_ == n - 2) { mode_ = Mode::Controls; menuIndex_ = 0; synth_.play(Sfx::MenuSelect); return; }
        if (menuIndex_ == n - 1) back = true;
        else adjustSetting(menuIndex_, +1);
    }
    if (back) {
        mode_ = settingsReturn_;
        menuIndex_ = 0;
        synth_.play(Sfx::MenuSelect);
    }
}

void Game::renderSettings(Rasterizer& r) {
    int sc = std::max(1, r.height() / 240) + (settings_.largeText ? 1 : 0);
    int w = std::min(r.width() - 8 * sc, 260 * sc), h = std::min(r.height() - 8 * sc, 220 * sc);
    int x = (r.width() - w) / 2, y = (r.height() - h) / 2;
    drawPanel(r, x, y, w, h, 0.92f);
    const Vec3 gold{1, 0.85f, 0.35f}, white{1, 1, 1}, dim{0.65f, 0.65f, 0.75f};
    int rowH = 10 * sc;
    if (mode_ == Mode::Controls) {
        drawText(r, x + 6 * sc, y + 5 * sc, "CONTROLS", gold, sc);
        int visible = (h - 30 * sc) / rowH;
        int n = kActionCount + 2;
        int first = std::clamp(menuIndex_ - visible / 2, 0, std::max(0, n - visible));
        for (int i = first; i < std::min(n, first + visible); ++i) {
            int ly = y + 18 * sc + (i - first) * rowH;
            bool sel = i == menuIndex_;
            std::string label = i < kActionCount ? kActions[i] : (i == kActionCount ? "Reset defaults" : "Back");
            for (char& c : label) if (c == '_') c = ' ';
            drawText(r, x + 8 * sc, ly, (sel ? "> " : "  ") + label, sel ? gold : white, sc);
            if (i < kActionCount) {
                auto it = settings_.keys.find(kActions[i]);
                auto pt = settings_.pad.find(kActions[i]);
                std::string pv = pt != settings_.pad.end() && !pt->second.empty() ? pt->second : "-";
                std::string v = (rebinding_ == i) ? "press a key or button..."
                                                  : (it != settings_.keys.end() ? it->second : "-") + "  /  " + pv;
                drawText(r, x + w - textWidth(v, sc) - 8 * sc, ly, v, rebinding_ == i ? gold : dim, sc);
            }
        }
        drawText(r, x + 6 * sc, y + h - 11 * sc, "Enter/A: rebind (key or pad)  Esc: back", dim, sc);
        return;
    }
    drawText(r, x + 6 * sc, y + 5 * sc, "SETTINGS", gold, sc);
    auto rows = settingsRows();
    int visible = (h - 30 * sc) / rowH;
    int n = int(rows.size());
    int first = std::clamp(menuIndex_ - visible / 2, 0, std::max(0, n - visible));
    for (int i = first; i < std::min(n, first + visible); ++i) {
        int ly = y + 18 * sc + (i - first) * rowH;
        bool sel = i == menuIndex_;
        drawText(r, x + 8 * sc, ly, (sel ? "> " : "  ") + rows[i].first, sel ? gold : white, sc);
        if (!rows[i].second.empty()) {
            std::string v = sel ? "< " + rows[i].second + " >" : rows[i].second;
            drawText(r, x + w - textWidth(v, sc) - 8 * sc, ly, v, sel ? gold : dim, sc);
        }
    }
    drawText(r, x + 6 * sc, y + h - 11 * sc, "Left/Right: change   Esc: back", dim, sc);
}

}  // namespace k64

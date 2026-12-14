// Platform-independent input snapshot produced by the frontend each tick.
#pragma once
#include <string>

namespace k64 {

enum Button {
    BTN_JUMP, BTN_ATTACK, BTN_SPECIAL, BTN_DODGE, BTN_LOCK, BTN_WHEEL, BTN_PAUSE, BTN_CONFIRM, BTN_BACK,
    BTN_UP, BTN_DOWN, BTN_LEFT, BTN_RIGHT, BTN_WALK, BTN_CONSOLE,
    BTN_SLOT1, BTN_SLOT2, BTN_SLOT3,  // quick-swap form slots
    BTN_COMMAND,                      // cycle companion order
    BTN_MAP,                          // open the region map
    BTN_COUNT
};

struct InputState {
    float moveX = 0, moveY = 0;  // left stick / WASD, moveY +1 = forward
    float lookX = 0, lookY = 0;  // camera delta in radians for this tick
    bool held[BTN_COUNT] = {};
    bool pressed[BTN_COUNT] = {};
    int formSelect = -1;         // direct transformation hotkey (0..3), -1 none
    std::string text;            // typed characters (debug console)
    bool backspace = false;
    std::string keyName;         // name of a key pressed this tick (for rebinding)
    std::string padName;         // name of a gamepad button pressed this tick (for rebinding)

    void clearEdges() {
        for (bool& b : pressed) b = false;
        formSelect = -1;
        text.clear();
        backspace = false;
        keyName.clear();
        padName.clear();
        lookX = lookY = 0;
    }
};

}  // namespace k64

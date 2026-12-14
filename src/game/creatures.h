// Elemental creature roster and per-form movement/combat parameters.
// All creatures are ORIGINAL reconstruction content (see CREATURE_DESIGN.md);
// none are recovered from any Rare/N64 material.
#pragma once
#include <array>
#include <string>

namespace k64 {

enum class Element { Magic, Fire, Water, Earth, Plant, Air, Light, Ice, Storm };

// Playable forms currently implemented. Order matters for the save format.
enum Form : int { FORM_HEROINE = 0, FORM_STONEHORN, FORM_EMBERCLAW, FORM_TIDEFIN, FORM_THORNROOT, FORM_GALECREST, FORM_MAGMABACK, FORM_CLINGTAIL, FORM_SPRINGHOP, FORM_LUMISPRITE, FORM_FROSTMAW, FORM_PYROWING, FORM_BURROWFANG, FORM_STORMTAIL, FORM_ABYSSHELL, FORM_COUNT };

struct FormStats {
    const char* name;
    Element element;
    float walkSpeed, runSpeed, accel;
    float jumpVel, gravity;
    float radius, height;
    bool canGlide, canSwim, canDive, canClimb;
    float swimSpeed;
    const char* basicName;
    const char* specialName;
};

const FormStats& formStats(Form f);

// Damage multiplier when an attack of `attacker` element hits a target of `defender` element.
float elementMultiplier(Element attacker, Element defender);
const char* elementName(Element e);

// Full planned roster (14 creatures). `implemented` marks which are playable today.
struct RosterEntry {
    const char* name;
    Element element;
    const char* role;
    const char* traversal;
    const char* puzzle;
    const char* stages[3];
    bool implemented;
};
const std::array<RosterEntry, 14>& roster();

// Creature progression (XP -> level -> evolution stage).
struct CreatureProgress {
    int xp = 0;
    int level() const;  // 1..10
    int stage() const;  // 0..2 (evolution stage)
    static int xpForLevel(int level);
};

}  // namespace k64

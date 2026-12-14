#include "game/creatures.h"

namespace k64 {

const FormStats& formStats(Form f) {
    static const FormStats kStats[FORM_COUNT] = {
        // name, element, walk, run, accel, jump, gravity, radius, height, glide, swim, dive, climb, swimSpd
        {"Fenna", Element::Magic, 4.0f, 8.0f, 40.f, 10.5f, 28.f, 0.45f, 1.6f, true, true, false, true, 4.5f,
         "Wisp Bolt", "-"},
        {"Stonehorn", Element::Earth, 3.5f, 6.5f, 18.f, 7.0f, 34.f, 0.9f, 1.8f, false, false, false, false, 0.f,
         "Horn Swipe", "Boulder Charge"},
        {"Emberclaw", Element::Fire, 5.0f, 11.0f, 50.f, 12.5f, 30.f, 0.6f, 1.2f, false, false, false, false, 0.f,
         "Claw Flurry", "Flame Breath"},
        {"Tidefin", Element::Water, 2.5f, 4.0f, 20.f, 7.5f, 28.f, 0.6f, 1.1f, false, true, true, false, 11.f,
         "Bubble Spit", "Deep Dive"},
        {"Thornroot", Element::Plant, 3.0f, 5.5f, 20.f, 8.5f, 30.f, 0.6f, 1.5f, false, false, false, false, 0.f,
         "Thorn Lash", "Vine Sprout"},
        {"Galecrest", Element::Air, 4.5f, 9.0f, 30.f, 11.0f, 22.f, 0.55f, 1.3f, true, false, false, false, 0.f,
         "Wing Slash", "Gust Jump"},
        {"Magmaback", Element::Fire, 2.6f, 4.8f, 14.f, 6.0f, 38.f, 1.0f, 2.2f, false, false, false, false, 0.f,
         "Hammer Fist", "Quake Slam"},
        {"Clingtail", Element::Earth, 4.2f, 8.5f, 45.f, 9.0f, 28.f, 0.5f, 0.9f, false, false, false, true, 0.f,
         "Tail Whip", "Tongue Snap"},
        {"Springhop", Element::Storm, 3.8f, 7.5f, 35.f, 12.0f, 30.f, 0.5f, 1.1f, false, false, false, false, 0.f,
         "Hop Kick", "Coil Leap"},
        {"Lumisprite", Element::Light, 3.5f, 6.5f, 30.f, 9.6f, 22.f, 0.4f, 0.9f, true, false, false, false, 0.f,
         "Flare", "Radiant Pulse"},
        {"Frostmaw", Element::Ice, 3.2f, 6.0f, 25.f, 8.5f, 30.f, 0.7f, 1.3f, false, false, false, false, 0.f,
         "Frost Swipe", "Freeze Breath"},
        {"Pyrowing", Element::Fire, 3.2f, 6.0f, 30.f, 10.0f, 24.f, 0.45f, 1.0f, true, false, false, false, 0.f,
         "Fire Dart", "Ember Dive"},
        {"Burrowfang", Element::Earth, 3.4f, 6.5f, 30.f, 8.0f, 30.f, 0.6f, 1.0f, false, false, false, false, 0.f,
         "Claw Rake", "Burrow"},
        {"Stormtail", Element::Storm, 4.2f, 10.0f, 45.f, 10.5f, 30.f, 0.45f, 0.9f, false, false, false, false, 0.f,
         "Spark Snap", "Bolt Dash"},
        {"Abysshell", Element::Water, 2.4f, 4.2f, 16.f, 6.5f, 34.f, 0.85f, 1.3f, false, false, false, false, 0.f,
         "Shell Bash", "Shell Guard"},
    };
    return kStats[f];
}

float elementMultiplier(Element a, Element d) {
    if (a == Element::Fire && (d == Element::Plant || d == Element::Ice)) return 2.0f;
    if (a == Element::Water && d == Element::Fire) return 2.0f;
    if (a == Element::Earth && d == Element::Storm) return 2.0f;
    if (a == Element::Water && d == Element::Plant) return 0.5f;
    if (a == Element::Fire && d == Element::Water) return 0.5f;
    return 1.0f;
}

const char* elementName(Element e) {
    switch (e) {
        case Element::Magic: return "Magic";
        case Element::Fire: return "Fire";
        case Element::Water: return "Water";
        case Element::Earth: return "Earth";
        case Element::Plant: return "Plant";
        case Element::Air: return "Air";
        case Element::Light: return "Light";
        case Element::Ice: return "Ice";
        case Element::Storm: return "Storm";
    }
    return "?";
}

const std::array<RosterEntry, 14>& roster() {
    static const std::array<RosterEntry, 14> r = {{
        {"Emberclaw", Element::Fire, "Fast melee predator, flame breath", "Pounce jump, sprint", "Melts ice, burns brambles",
         {"Emberkit", "Emberclaw", "Infernoclaw"}, true},
        {"Magmaback", Element::Fire, "Armoured volcanic tank", "Walks on cooled lava crust", "Shatters obsidian barriers",
         {"Cinderback", "Magmaback", "Calderaback"}, true},
        {"Pyrowing", Element::Fire, "Aerial fire striker", "Short flight, updraft riding", "Lights distant braziers",
         {"Sparkwing", "Pyrowing", "Phoenixwing"}, true},
        {"Tidefin", Element::Water, "Aquatic skirmisher, water projectiles", "Fast swim, deep dive", "Submerged tunnels, fills basins",
         {"Tidepup", "Tidefin", "Tidelord"}, true},
        {"Frostmaw", Element::Ice, "Crowd control, freezing breath", "Freezes water into platforms", "Freezes enemies and fans",
         {"Frostcub", "Frostmaw", "Glaciermaw"}, true},
        {"Abysshell", Element::Water, "Armoured underwater guardian", "Walks on lake beds", "Heavy switches underwater",
         {"Shellet", "Abysshell", "Leviashell"}, true},
        {"Stonehorn", Element::Earth, "Charging bruiser", "Bulldozes through rubble", "Breaks cracked walls",
         {"Pebblehorn", "Stonehorn", "Mountainhorn"}, true},
        {"Thornroot", Element::Plant, "Snaring support", "Grows climbable vines", "Seed sockets, vine bridges",
         {"Sproutling", "Thornroot", "Elderroot"}, true},
        {"Burrowfang", Element::Earth, "Ambush digger", "Tunnels under walls", "Dig spots, buried switches",
         {"Diglet", "Burrowfang", "Quakefang"}, true},
        {"Clingtail", Element::Earth, "Nimble climber, tongue snap", "Scales mossy walls", "Reaches high alcoves, snatches items",
         {"Stickling", "Clingtail", "Cragclinger"}, true},
        {"Stormtail", Element::Storm, "Lightning dasher", "Chain-dash between rods", "Powers machinery",
         {"Zapkit", "Stormtail", "Tempesttail"}, true},
        {"Springhop", Element::Storm, "Bouncy striker, landing thump", "Coiled super-leap", "Reaches high perches",
         {"Hopling", "Springhop", "Thunderhop"}, true},
        {"Galecrest", Element::Air, "Wind manipulator", "Long glide, gust jump", "Turns windmills, clears fog",
         {"Breezling", "Galecrest", "Cyclonecrest"}, true},
        {"Lumisprite", Element::Light, "Light support, healing", "Lights dark rooms", "Reveals hidden platforms",
         {"Glimmer", "Lumisprite", "Radiance"}, true},
    }};
    return r;
}

int CreatureProgress::xpForLevel(int level) { return (level - 1) * (level - 1) * 10; }

int CreatureProgress::level() const {
    int l = 1;
    while (l < 10 && xp >= xpForLevel(l + 1)) ++l;
    return l;
}

int CreatureProgress::stage() const {
    int l = level();
    return l >= 6 ? 2 : (l >= 3 ? 1 : 0);
}

}  // namespace k64

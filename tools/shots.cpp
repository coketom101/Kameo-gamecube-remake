// Renders a set of reference screenshots headlessly (BMP) for visual review.
// Usage: k64_shots <outdir>
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <string>

#include "game/game.h"

using namespace k64;

static void step(Game& g, int frames, float moveY = 0, bool jump = false, bool special = false) {
    for (int i = 0; i < frames; ++i) {
        InputState in;
        in.moveY = moveY;
        in.held[BTN_JUMP] = jump;
        in.pressed[BTN_JUMP] = jump && i == 0;
        in.held[BTN_SPECIAL] = special;
        in.pressed[BTN_SPECIAL] = special && i == 0;
        g.update(1.f / 60.f, in);
    }
}

int main(int argc, char** argv) {
    std::string out = argc > 1 ? argv[1] : ".";
    Settings s;
    s.setDefaultKeys();
    Game g(s);
    g.saveDir = out;
    g.init();
    Rasterizer r;
    auto shot = [&](const std::string& name, int w = 320, int h = 240, bool dither = true) {
        r.resize(w, h);
        g.render(r);
        std::string p = out + "/" + name + ".bmp";
        r.saveBMP(p, dither);
        std::printf("%s (%d tris)\n", p.c_str(), r.trianglesDrawn);
    };
    if (argc > 2 && std::string(argv[2]) == "fenna") {
        // Close-ups of the heroine for model work: front three-quarter and back.
        g.startNewGame();
        g.setMode(Mode::Playing);
        g.enterRegion(REGION_HUB, 0);
        for (int k = 0; k < 2; ++k) {
            g.player().pos = {14, g.world().terrainHeight(14, 0), 0};
            g.player().vel = {};
            g.player().yaw = k == 0 ? 2.6f : 0.3f;
            g.setCameraYaw(0.f);
            g.setCameraPitch(0.12f);
            g.setCameraDistance(2.6f);
            step(g, 400);
            g.player().yaw = k == 0 ? 2.6f : 0.3f;
            step(g, 1);
            shot(k == 0 ? "fenna_front" : "fenna_back", 640, 480, false);
        }
        g.save().unlocked[FORM_STONEHORN] = true;
        g.transformTo(FORM_STONEHORN);
        s.ghostShell = false;
        g.player().yaw = 2.4f;
        g.setCameraDistance(4.f);
        step(g, 120);
        g.player().yaw = 2.4f;
        step(g, 1);
        shot("stonehorn_close", 640, 480, false);
        return 0;
    }
    if (argc > 2 && std::string(argv[2]) == "evo") {
        // Evolution lineup: every creature at stages 0, 1 and 2 (stage XP: level 1, 3 and 6).
        // `k64_shots <dir> evo 2` renders at double size.
        const int evoScale = argc > 3 ? std::max(1, std::atoi(argv[3])) : 1;
        const int xpFor[3] = {0, CreatureProgress::xpForLevel(3), CreatureProgress::xpForLevel(6)};
        g.startNewGame();
        g.setMode(Mode::Playing);
        s.ghostShell = false;
        s.bossIntros = false;
        for (int f = FORM_STONEHORN; f < FORM_COUNT; ++f) {
            g.save().unlocked[f] = true;
            for (int st = 0; st < 3; ++st) {
                g.save().progress[f].xp = xpFor[st];
                g.enterRegion(REGION_HUB, 0);
                g.player().pos = {14, g.world().terrainHeight(14, 0) + (f == FORM_LUMISPRITE ? 0.6f : 0.f), 0};
                g.player().vel = {};
                g.transformTo(Form(f));
                g.setCameraYaw(0.f);
                g.player().yaw = 2.4f;
                g.setCameraPitch(0.25f);
                step(g, 70);
                g.player().yaw = 2.4f;
                step(g, 1);
                shot("evo_" + std::to_string(f) + "_" + std::to_string(st), 200 * evoScale, 150 * evoScale, false);
            }
        }
        return 0;
    }
    step(g, 60);
    shot("01_title", 640, 480, false);
    g.startNewGame();
    g.setMode(Mode::Playing);
    step(g, 30, 1);
    shot("02_spawn_gamecube", 640, 480, false);
    s.presentation = 2;
    shot("03_spawn_enhanced", 960, 540, false);
    s.presentation = 1;
    shot("03b_spawn_n64_retro", 320, 240, true);
    s.presentation = 0;
    g.runCommand("giveall");
    g.runCommand("tp -12 1 30");
    g.setCameraYaw(0.6f);
    g.transformTo(FORM_STONEHORN);
    step(g, 40, 0.4f);
    shot("04_stonehorn", 640, 480, false);
    g.runCommand("tp -24 1 2");
    g.player().yaw = kPi / 2;
    g.setCameraYaw(kPi / 2 + 0.7f);
    step(g, 10);
    g.transformTo(FORM_EMBERCLAW);
    step(g, 25, 0, false, true);
    shot("05_emberclaw_flame", 640, 480, false);
    g.transformTo(FORM_HEROINE);
    g.runCommand("tp 34 1 10");
    g.setCameraYaw(-kPi / 2 + 0.5f);
    step(g, 30);
    g.transformTo(FORM_TIDEFIN);
    step(g, 30, 0.6f);
    shot("06_tidefin_swim", 640, 480, false);
    step(g, 50, 0.3f, false, true);
    shot("07_tidefin_dive", 640, 480, false);
    g.transformTo(FORM_HEROINE);
    g.runCommand("tp 0 3 -27.5");
    g.player().yaw = 0;
    g.setCameraYaw(0.3f);
    step(g, 120, 1);
    shot("08_climb", 640, 480, false);
    g.runCommand("tp 10 9 -45");
    g.setCameraYaw(2.4f);
    step(g, 20, 0, true);
    shot("09_plateau_glide", 640, 480, false);
    g.transformTo(FORM_EMBERCLAW);
    g.runCommand("tp 26 7 -38");
    g.player().yaw = 0;
    g.setCameraYaw(0.35f);
    step(g, 90);
    shot("12_boss", 640, 480, false);
    g.setMode(Mode::Paused);
    shot("10_pause", 640, 480, false);
    g.runCommand("tame");
    g.runCommand("tame");
    g.setMode(Mode::Collection);
    shot("13_collection", 640, 480, false);
    g.setMode(Mode::Playing);
    g.transformTo(FORM_HEROINE);
    g.runCommand("tp 0 1 30");
    g.setCameraYaw(0.8f);
    step(g, 90, 0.5f);
    shot("14_companions", 640, 480, false);
    g.transformTo(FORM_THORNROOT);
    g.runCommand("tp 30 1 47");
    g.player().yaw = 0.5f;
    g.setCameraYaw(0.9f);
    step(g, 40, 0.3f);
    shot("15_thornroot", 640, 480, false);
    g.transformTo(FORM_GALECREST);
    g.runCommand("tp 20 12 30");
    g.setCameraYaw(1.2f);
    step(g, 25, 0.5f, true);
    shot("16_galecrest_glide", 640, 480, false);
    g.setMode(Mode::Wheel);
    shot("11_wheel", 640, 480, false);
    g.setMode(Mode::Playing);
    g.transformTo(FORM_HEROINE);
    g.save().heartstone = true;
    g.enterRegion(REGION_HUB, 0);
    step(g, 40);
    shot("17_hub_arrival", 640, 480, false);
    g.runCommand("tp 7 1 17");
    g.player().yaw = 0.6f;
    g.setCameraYaw(-0.3f);
    step(g, 30);
    shot("18_hub_keeper", 640, 480, false);
    g.runCommand("tp 18 1 4");
    g.player().yaw = -2.0f;
    g.setCameraYaw(-1.9f);
    step(g, 30);
    shot("19_hub_eastgate", 640, 480, false);
    g.enterRegion(REGION_CAVERNS, 0);
    step(g, 40);
    shot("20_caverns", 640, 480, false);
    s.presentation = 1;
    shot("20b_caverns_n64_retro", 320, 240, true);
    s.presentation = 0;
    g.runCommand("giveall");
    g.runCommand("tp -36 1 -22");
    g.player().yaw = 0.4f;
    g.transformTo(FORM_MAGMABACK);
    g.setCameraYaw(0.9f);
    step(g, 40);
    shot("21_magmaback_obsidian", 640, 480, false);
    g.setMode(Mode::Wheel);
    shot("22_wheel7", 640, 480, false);
    g.setMode(Mode::Playing);
    g.enterRegion(REGION_GLADE, -1);
    g.transformTo(FORM_HEROINE);
    {
        Enemy& e = g.enemies()[0];
        e.hp = 1.f;
        Player& p = g.player();
        p.pos = {e.pos.x, e.pos.y, e.pos.z + 4.f};
        p.yaw = 0;
        g.setCameraYaw(0);
        p.magic = 100;
        step(g, 2);
        step(g, 40, 0, false, true);
        step(g, 20);
        shot("23_capture_vortex", 640, 480, false);
    }
    g.setMode(Mode::Playing);
    g.runCommand("giveall");
    g.save().obsidianBroken = true;
    g.enterRegion(REGION_CAVERNS, 0);
    g.transformTo(FORM_HEROINE);
    g.runCommand("god");
    g.runCommand("tp -38 0 -31");
    g.player().yaw = 0;
    g.setCameraYaw(0);
    step(g, 3);
    step(g, 75);
    shot("24_golem_intro", 640, 480, false);
    step(g, 140);
    g.runCommand("tp -36 0 -32");
    g.player().yaw = 0.4f;
    g.setCameraYaw(0.4f);
    g.golem().beamCd = 0;
    step(g, 100);
    shot("25_golem_beam", 640, 480, false);
    g.transformTo(FORM_MAGMABACK);
    g.golem().stunT = 4.f;
    g.golem().beamT = -1;
    step(g, 20);
    shot("26_golem_toppled", 640, 480, false);
    // Hub after both Heartstones are home: livelier canopy and blossoms.
    g.transformTo(FORM_HEROINE);
    g.save().heartstone = true;
    g.save().cavernHeartstone = true;
    g.enterRegion(REGION_HUB, 0);
    step(g, 40);
    shot("27_hub_two_heartstones", 640, 480, false);
    // Clingtail on the mossy pillar in the caverns, then on the hub spire's face.
    g.save().unlocked[FORM_CLINGTAIL] = true;
    g.enterRegion(REGION_CAVERNS, 0);
    g.runCommand("tp 28 0 23");
    g.player().yaw = kPi / 2;
    g.transformTo(FORM_CLINGTAIL);
    g.setCameraYaw(kPi / 2);
    step(g, 20);
    step(g, 75, 1.f);
    g.setCameraYaw(kPi / 2 + 0.7f);
    step(g, 10);
    shot("28_clingtail_moss_climb", 640, 480, false);
    g.runCommand("tp 39 0 22");
    g.player().yaw = kPi;
    g.setCameraYaw(kPi);
    step(g, 200);
    shot("29_caverns_grotto_ice", 640, 480, false);
    g.setMode(Mode::Wheel);
    shot("30_wheel8", 640, 480, false);
    g.setMode(Mode::Playing);
    // Springhop: caged on the hub spire, then coiling and leaping at the Thunder Perch.
    g.save().unlocked[FORM_SPRINGHOP] = false;
    g.transformTo(FORM_HEROINE);
    g.enterRegion(REGION_HUB, 0);
    g.runCommand("tp -4 0 24");
    g.player().yaw = 0.83f;
    g.setCameraYaw(0.83f);
    step(g, 60);
    shot("31_hub_mossback_spire", 640, 480, false);
    g.save().unlocked[FORM_SPRINGHOP] = true;
    g.runCommand("tp -8 0 -9");
    g.player().yaw = 0;
    g.setCameraYaw(0.5f);
    step(g, 30);
    g.transformTo(FORM_SPRINGHOP);
    step(g, 30);
    for (int i = 0; i < 30; ++i) {
        InputState in;
        in.held[BTN_SPECIAL] = true;
        in.pressed[BTN_SPECIAL] = i == 0;
        g.update(1.f / 60.f, in);
    }
    shot("32_springhop_coil", 640, 480, false);
    step(g, 12);
    shot("33_springhop_leap", 640, 480, false);
    // Mossgate Ruins: arrival, the Long Wall, a lit brazier and the sealed sanctum.
    g.transformTo(FORM_HEROINE);
    g.save().cavernHeartstone = true;
    g.save().ruinsBraziers = 1;
    g.enterRegion(REGION_RUINS, 0);
    step(g, 40);
    shot("34_ruins_arrival", 640, 480, false);
    g.runCommand("tp -2 0 33");
    g.player().yaw = -0.35f;
    g.setCameraYaw(-0.35f);
    step(g, 40);
    shot("35_ruins_brazier_wall", 640, 480, false);
    g.save().ruinsWall = true;
    g.enterRegion(REGION_RUINS, 0);
    g.runCommand("tp 0 0 -14");
    g.player().yaw = 0;
    g.setCameraYaw(0);
    step(g, 40);
    shot("36_ruins_terrace", 640, 480, false);
    g.runCommand("tp 0 8 -26");
    step(g, 40);
    shot("37_ruins_sanctum_seal", 640, 480, false);
    // Mirefang in the cistern: raised heads, then one slammed on the shore.
    g.runCommand("god");
    g.enterRegion(REGION_RUINS, 0);
    for (Enemy& e : g.enemies()) e.alive = false;
    g.runCommand("tp 17 0 -1");
    g.player().yaw = -kPi / 2;
    g.setCameraYaw(-kPi / 2 + 0.35f);
    step(g, 10);
    g.runCommand("tp 20.5 0 -1");
    g.player().yaw = -kPi / 2;
    step(g, 150);
    g.setMode(Mode::Playing);
    shot("38_mirefang_heads", 640, 480, false);
    for (int i = 0; i < 400; ++i) {
        bool slam = false;
        for (auto& h : g.hydra().heads) slam |= h.st == HydraHead::Slam && h.t > 0.3f;
        if (slam) break;
        step(g, 1);
    }
    g.runCommand("tp 16 0 -1");
    g.player().yaw = -kPi / 2;
    g.setCameraYaw(-kPi / 2 + 0.4f);
    step(g, 3);
    shot("39_mirefang_slammed_head", 640, 480, false);
    // Lumisprite and the phantom steps up to the Lumen Alcove.
    g.save().unlocked[FORM_LUMISPRITE] = true;
    g.transformTo(FORM_HEROINE);
    g.enterRegion(REGION_CAVERNS, 0);
    for (Enemy& e : g.enemies()) e.alive = false;
    g.runCommand("tp -16 0 -9");
    g.player().yaw = kPi / 2 - 0.45f;
    g.setCameraYaw(kPi / 2 - 0.45f);
    step(g, 40);
    shot("40_phantom_steps_hidden", 640, 480, false);
    g.transformTo(FORM_LUMISPRITE);
    step(g, 30);
    shot("41_lumisprite_reveals_steps", 640, 480, false);
    // Frostfall Shelf: arrival, then Frostmaw freezing a walkway across the lake.
    g.save().ruinsHeartstone = true;
    g.save().unlocked[FORM_FROSTMAW] = true;
    g.transformTo(FORM_HEROINE);
    g.enterRegion(REGION_FROSTFALL, 0);
    for (Enemy& e : g.enemies()) e.alive = false;
    step(g, 40);
    shot("42_frostfall_arrival", 640, 480, false);
    g.runCommand("tp 0 0 -2.5");
    g.player().yaw = 0;
    g.setCameraYaw(0.5f);
    step(g, 10);
    g.transformTo(FORM_FROSTMAW);
    for (int k = 0; k < 3; ++k) {
        step(g, 40, 0.f, false, true);
        for (int i = 0; i < 24; ++i) {
            InputState in;
            in.moveY = 0.5f;
            g.update(1.f / 60.f, in);
        }
    }
    for (int i = 0; i < 20; ++i) {
        InputState in;
        in.held[BTN_SPECIAL] = true;
        g.update(1.f / 60.f, in);
    }
    shot("43_frostmaw_freeze_breath", 640, 480, false);
    // Hailmother on the shore: shelled, then exposed after Emberclaw melts the ice.
    g.save().unlocked[FORM_EMBERCLAW] = true;
    g.transformTo(FORM_HEROINE);
    g.enterRegion(REGION_FROSTFALL, 0);
    for (Enemy& e : g.enemies()) e.alive = false;
    g.runCommand("tp 3 0 17");
    g.player().yaw = 0.3f;
    g.setCameraYaw(0.3f);
    step(g, 30);
    g.runCommand("tp 2.5 0 14.5");
    g.setMode(Mode::Playing);
    g.hailmother().hailCd = 0.5f;
    step(g, 200);
    g.hailmother().hailCd = 0.1f;
    step(g, 50);
    shot("44_hailmother_shelled", 640, 480, false);
    g.hailmother().armour = 0;
    g.hailmother().exposedT = Hailmother::kExposed;
    g.transformTo(FORM_EMBERCLAW);
    step(g, 20, 0.f, false, true);
    shot("45_hailmother_exposed", 640, 480, false);
    // Molten Highlands: arrival, Pyrowing riding the Ember Vent, the woken Great Vent.
    g.save().frostHeartstone = true;
    g.save().unlocked[FORM_PYROWING] = true;
    g.transformTo(FORM_HEROINE);
    g.enterRegion(REGION_HIGHLANDS, 0);
    for (Enemy& e : g.enemies()) e.alive = false;
    g.runCommand("tp 0 0 8");
    g.player().yaw = 0;
    g.setCameraYaw(0);
    step(g, 230);
    shot("46_highlands_lava_river", 640, 480, false);
    g.transformTo(FORM_PYROWING);
    g.runCommand("tp -6 0 -7.5");
    g.player().pos.y = 4.f;
    g.player().state = PState::Glide;
    g.setCameraYaw(-0.6f);
    for (int i = 0; i < 40; ++i) {
        InputState in;
        in.held[BTN_JUMP] = true;
        g.update(1.f / 60.f, in);
    }
    shot("47_pyrowing_ember_vent", 640, 480, false);
    g.save().highlandBeacons = 3;
    g.transformTo(FORM_HEROINE);
    g.enterRegion(REGION_HIGHLANDS, 0);
    for (Enemy& e : g.enemies()) e.alive = false;
    g.runCommand("tp 0 0 14");
    g.player().yaw = 0;
    g.setCameraYaw(0);
    step(g, 230);
    shot("48_beacons_and_great_vent", 640, 480, false);
    g.transformTo(FORM_PYROWING);
    g.runCommand("tp 0 0 -34");
    g.player().yaw = 0;
    g.setCameraYaw(0);
    step(g, 230);
    shot("49_ember_mesa_shrine", 640, 480, false);
    // Burrowfang: standing at Ash Hollow's stockade, then tunnelling underneath it.
    g.save().unlocked[FORM_BURROWFANG] = true;
    g.transformTo(FORM_HEROINE);
    g.runCommand("tp 31 0 11");
    g.player().yaw = kPi - 0.3f;
    g.setCameraYaw(kPi - 0.3f);
    step(g, 10);
    g.transformTo(FORM_BURROWFANG);
    step(g, 40);
    shot("50_burrowfang_stockade", 640, 480, false);
    {
        InputState in;
        in.held[BTN_SPECIAL] = in.pressed[BTN_SPECIAL] = true;
        g.update(1.f / 60.f, in);
    }
    for (int i = 0; i < 40; ++i) {
        InputState in;
        in.moveY = 1.f;
        g.update(1.f / 60.f, in);
    }
    shot("51_burrowfang_tunnelling", 640, 480, false);
    // Clockspire Keep: the courtyard and rods, Stormtail bolting up them, the spire and open hall.
    g.save().emberHeartstone = true;
    g.save().unlocked[FORM_STORMTAIL] = true;
    {
        InputState in;
        in.held[BTN_SPECIAL] = in.pressed[BTN_SPECIAL] = true;
        g.update(1.f / 60.f, in);  // surface first
    }
    step(g, 30);
    g.transformTo(FORM_HEROINE);
    g.enterRegion(REGION_KEEP, 0);
    for (Enemy& e : g.enemies()) e.alive = false;
    g.runCommand("tp 3 0 10");
    g.player().yaw = 0.1f;
    g.setCameraYaw(0.1f);
    step(g, 230);
    shot("52_keep_courtyard_rods", 640, 480, false);
    g.transformTo(FORM_STORMTAIL);
    g.runCommand("tp 0 0 0");
    g.player().yaw = 0;
    g.setCameraYaw(0.6f);
    step(g, 20);
    for (int k = 0; k < 2; ++k) {
        InputState in;
        in.held[BTN_SPECIAL] = in.pressed[BTN_SPECIAL] = true;
        g.update(1.f / 60.f, in);
        step(g, 40);
    }
    {
        InputState in;
        in.held[BTN_SPECIAL] = in.pressed[BTN_SPECIAL] = true;
        g.update(1.f / 60.f, in);
        step(g, 4);
    }
    shot("53_stormtail_bolt_dash", 640, 480, false);
    step(g, 40);  // let the dash land on its rod before changing form
    g.save().keepDynamos = 3;
    g.transformTo(FORM_HEROINE);
    g.enterRegion(REGION_KEEP, 0);
    for (Enemy& e : g.enemies()) e.alive = false;
    g.runCommand("tp 6 9 -24");
    g.player().yaw = -0.5f;
    g.setCameraYaw(-0.5f);
    step(g, 230);
    shot("54_keep_spire_and_hall", 640, 480, false);
    // Tidewell Sanctum: the drowned basin, Abysshell on the lake bed, the temple gate.
    g.save().gearHeartstone = true;
    g.save().unlocked[FORM_ABYSSHELL] = true;
    g.transformTo(FORM_HEROINE);
    g.enterRegion(REGION_SANCTUM, 0);
    for (Enemy& e : g.enemies()) e.alive = false;
    g.runCommand("tp 0 0 22");
    g.player().yaw = 0;
    g.setCameraYaw(0);
    step(g, 230);
    shot("55_sanctum_basin", 640, 480, false);
    g.transformTo(FORM_ABYSSHELL);
    g.player().pos = {12, g.world().terrainHeight(12, 2), 2};
    g.player().state = PState::Ground;
    g.player().yaw = 0;
    g.setCameraYaw(0.4f);
    step(g, 60, 0.6f);
    shot("56_abysshell_lake_bed", 640, 480, false);
    g.runCommand("tp 0 2 -18");
    g.player().yaw = 0;
    g.setCameraYaw(0);
    step(g, 60);
    shot("57_sanctum_tide_gate", 640, 480, false);
    // The Cinder Wyrm over the Ember Mesa rim: molten, then cooled and slumped.
    g.transformTo(FORM_HEROINE);
    g.enterRegion(REGION_HIGHLANDS, 0);
    for (Enemy& e : g.enemies()) e.alive = false;
    g.runCommand("tp -4 11 -37");
    g.player().yaw = kPi - 0.4f;
    g.setCameraYaw(kPi - 0.4f);
    step(g, 30);
    g.setMode(Mode::Playing);
    step(g, 220);
    shot("58_cinder_wyrm_molten", 640, 480, false);
    g.wyrm().cooledT = Wyrm::kCooled;
    step(g, 20);
    shot("59_cinder_wyrm_cooled", 640, 480, false);
    // The Clockwork Seneschal in the keep hall: awake, then overloaded and stunned.
    g.save().keepDynamos = 3;
    g.transformTo(FORM_HEROINE);
    g.enterRegion(REGION_KEEP, 0);
    for (Enemy& e : g.enemies()) e.alive = false;
    g.runCommand("tp 16 9 -37.5");
    g.player().yaw = 0;
    g.setCameraYaw(0);
    step(g, 30);
    g.setMode(Mode::Playing);
    step(g, 220);
    shot("60_clockwork_seneschal", 640, 480, false);
    g.seneschal().stunT = Seneschal::kStun;
    step(g, 20);
    shot("61_seneschal_overloaded", 640, 480, false);
    // The Gloomeel in the drowned basin: lure-lit and lunging, then jaw-jarred on the bed.
    g.save().sanctumPlates = 7;
    g.save().unlocked[FORM_ABYSSHELL] = true;
    g.transformTo(FORM_HEROINE);
    g.enterRegion(REGION_SANCTUM, 0);
    for (Enemy& e : g.enemies()) e.alive = false;
    g.runCommand("tp 0 0 22");
    step(g, 5);
    g.transformTo(FORM_ABYSSHELL);
    g.player().pos = {2.f, g.world().terrainHeight(2.f, -5) + 0.05f, -5};
    g.player().state = PState::Ground;
    g.player().yaw = 0.2f;
    g.setCameraYaw(0.2f);
    step(g, 30);
    g.setMode(Mode::Playing);
    g.gloomeel().lungeCd = 100.f;
    step(g, 260);
    shot("62_gloomeel_lurking", 640, 480, false);
    g.gloomeel().stunT = Gloomeel::kStun;
    g.gloomeel().phase = 5;
    g.gloomeel().head = g.player().pos + Vec3{-0.6f, 0.5f, -2.2f};
    step(g, 30);
    shot("63_gloomeel_stunned", 640, 480, false);
    // Skyreach Isles: the Landing over the cloud sea, Galecrest in the Gale Spout, the Sky Stair to the Crown.
    for (int f = 0; f < FORM_COUNT; ++f) g.save().unlocked[f] = true;
    g.transformTo(FORM_HEROINE);
    g.enterRegion(REGION_SKY, 0);
    for (Enemy& e : g.enemies()) e.alive = false;
    g.player().yaw = 0;
    g.setCameraYaw(0);
    step(g, 230);
    shot("64_skyreach_landing", 640, 480, false);
    g.runCommand("tp -7 7.5 -2");
    g.transformTo(FORM_GALECREST);
    g.player().pos = {-12.5f, 12.f, -2};
    g.player().state = PState::Glide;
    g.player().yaw = kPi / 2;
    g.setCameraYaw(kPi / 2 - 0.5f);
    {
        InputState in;
        in.held[BTN_JUMP] = true;
        for (int i = 0; i < 20; ++i) g.update(1.f / 60.f, in);
    }
    shot("65_galecrest_gale_spout", 640, 480, false);
    g.save().skyBeacons = 7;
    g.transformTo(FORM_HEROINE);
    g.enterRegion(REGION_SKY, 0);
    for (Enemy& e : g.enemies()) e.alive = false;
    g.runCommand("tp 0 7.5 2");
    g.player().yaw = 0;
    g.setCameraYaw(0);
    step(g, 230);
    shot("66_sky_stair_to_crown", 640, 480, false);
    g.runCommand("tp -22 11.5 -2.5");
    g.player().yaw = 0.85f;
    g.setCameraYaw(0.85f);
    step(g, 40);
    shot("67_windward_vane", 640, 480, false);
    // The Veilwing over the Crown: veiled and swooping, then bare and stunned on the stones.
    g.save().skyBeacons = 7;
    g.transformTo(FORM_HEROINE);
    g.enterRegion(REGION_SKY, 0);
    for (Enemy& e : g.enemies()) e.alive = false;
    g.runCommand("god");
    g.runCommand("tp 0 15 -20.5");
    g.player().yaw = 0;
    g.setCameraYaw(0);
    step(g, 30);
    g.setMode(Mode::Playing);
    g.veilwing().swoopCd = 100.f;
    step(g, 200);
    g.veilwing().angle = -kPi / 2 + 0.5f;
    g.veilwing().pos = g.veilwing().centre + Vec3{std::cos(g.veilwing().angle) * 9.f, 4.f, std::sin(g.veilwing().angle) * 9.f};
    step(g, 10);
    shot("68_veilwing_veiled", 640, 480, false);
    g.veilwing().phase = 2;
    g.veilwing().stunT = Veilwing::kStun;
    g.veilwing().to = g.veilwing().centre + Vec3{-1.5f, 0, 2.8f};
    step(g, 90);
    shot("69_veilwing_bare", 640, 480, false);
    g.runCommand("god");
    // Briarhold: the thorn hedge and Thornpit, then the Thornwarden with a fire ward up, then the ending.
    g.save().thornwardenDefeated = false;
    g.transformTo(FORM_HEROINE);
    g.enterRegion(REGION_CITADEL, 0);
    for (Enemy& e : g.enemies()) e.alive = false;
    g.runCommand("tp 0 0.5 34");
    g.player().yaw = 0;
    g.setCameraYaw(0);
    step(g, 230);
    shot("70_briarhold_hedge", 640, 480, false);
    g.transformTo(FORM_LUMISPRITE);
    g.runCommand("tp 0 0.5 20");
    g.player().yaw = 0;
    g.setCameraYaw(0);
    step(g, 40);
    shot("71_thornpit_phantom_steps", 640, 480, false);
    g.transformTo(FORM_HEROINE);
    g.runCommand("tp 0 9.5 -27");
    g.player().yaw = 0;
    g.setCameraYaw(0);
    step(g, 30);
    g.setMode(Mode::Playing);
    g.thornwarden().spikeCd = 100.f;
    step(g, 220);
    shot("72_thornwarden_warded", 640, 480, false);
    g.thornwarden().exposedT = Thornwarden::kExposed;
    g.thornwarden().layers = 0;
    step(g, 10);
    shot("73_thornwarden_bare_heart", 640, 480, false);
    g.thornwarden().hp = 0.5f;
    g.hitThornwarden(g.thornwarden().pos + Vec3{0, 3, 0}, 1.f, Element::Earth, 3.f);
    step(g, 300);
    shot("74_ending", 640, 480, false);
    // The opening storybook and the credits.
    g.startNewGame();
    g.setMode(Mode::Prologue);
    step(g, 60);
    shot("75_storybook", 640, 480, false);
    g.startCredits(Mode::Title);
    step(g, 900);
    shot("76_credits", 640, 480, false);
    // Save files: write two, then open the Load Game menu from the title.
    g.startNewGame();
    g.save().heartstone = g.save().cavernHeartstone = true;
    g.save().unlocked[FORM_STONEHORN] = g.save().unlocked[FORM_EMBERCLAW] = true;
    g.save().playTime = 3725;
    g.saveToSlot(1);
    g.enterRegion(REGION_HUB, 0);
    g.save().playTime = 9000;
    g.save().thornwardenDefeated = true;
    g.saveToSlot(0);
    g.setMode(Mode::Title);
    g.runCommand("noop");
    {
        InputState in;
        in.pressed[BTN_DOWN] = true;
        g.update(1.f / 60.f, in);
        g.update(1.f / 60.f, in);
        InputState c;
        c.pressed[BTN_CONFIRM] = true;
        g.update(1.f / 60.f, c);
    }
    step(g, 5);
    shot("77_load_menu", 640, 480, false);
    // Post-game: the Great Tree in full bloom.
    g.startNewGame();
    g.save().thornwardenDefeated = true;
    g.setMode(Mode::Playing);
    g.enterRegion(REGION_HUB, 0);
    g.player().pos = {0, g.world().terrainHeight(0, 22), 22};
    g.setCameraYaw(0.f);
    g.setCameraPitch(-0.25f);
    step(g, 200);
    shot("78_hub_full_bloom", 640, 480, false);
    // Region maps.
    g.startNewGame();
    g.setMode(Mode::Playing);
    g.enterRegion(REGION_GLADE, -1);
    g.setMode(Mode::Map);
    step(g, 2);
    shot("79_map_glade", 640, 480, false);
    g.setMode(Mode::Playing);
    g.enterRegion(REGION_HIGHLANDS, -1);
    g.setMode(Mode::Map);
    step(g, 2);
    shot("80_map_highlands", 640, 480, false);
    // A villager with a favour to ask, and a hidden Bloom Seed.
    g.setMode(Mode::Playing);
    g.enterRegion(REGION_GLADE, -1);
    for (const Npc& n : g.world().npcs)
        if (n.id >= 100) {
            g.player().pos = n.pos + Vec3{0, 0, 3.2f};
            g.player().yaw = 0;
            g.setCameraYaw(0.35f);
            g.setCameraPitch(0.2f);
        }
    step(g, 40);
    shot("81_villager", 640, 480, false);
    {
        Vec3 sp = g.secretSpots()[0];
        g.player().pos = {sp.x + 1.5f, g.world().terrainHeight(sp.x + 1.5f, sp.z + 3.5f), sp.z + 3.5f};
        g.player().yaw = 0.4f;
        g.setCameraYaw(-0.25f);
        g.setCameraPitch(0.45f);
        step(g, 200);
        shot("82_bloom_seed", 640, 480, false);
    }
    return 0;
}

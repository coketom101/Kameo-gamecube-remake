#include <cstdlib>
#include <csignal>
// Headless unit and gameplay tests. Run via `ctest` or directly.
#include <cstdio>
#include <filesystem>
#include <fstream>
#include <functional>
#include <string>
#include <vector>

#include "audio/synth.h"
#include "game/game.h"
#include "render/modelimport.h"
#include "render/raster.h"

using namespace k64;

namespace {
int gFailed = 0, gPassed = 0;
#define CHECK(cond)                                                                 \
    do {                                                                            \
        if (!(cond)) {                                                              \
            std::printf("    FAIL %s:%d: %s\n", __FILE__, __LINE__, #cond);         \
            ok = false;                                                             \
        }                                                                           \
    } while (0)

struct TestCase { const char* name; std::function<bool()> fn; };
std::vector<TestCase>& registry() { static std::vector<TestCase> r; return r; }
struct Reg { Reg(const char* n, std::function<bool()> f) { registry().push_back({n, std::move(f)}); } };
#define TEST(name) static bool name(); static Reg reg_##name(#name, name); static bool name()

// ---- helpers for gameplay simulation ----
struct Sim {
    Settings s;
    Game g{s};
    Sim() {
        s.setDefaultKeys();
        s.bossIntros = false;  // scripted tests skip the face-off; boss_face_off_intro covers it
        s.tutorialHints = false;  // tutorial_hints_show_once covers them
        g.saveDir = std::filesystem::temp_directory_path().string();
        g.init();
        g.startNewGame();
        g.setMode(Mode::Playing);
    }
    void run(int frames, const std::function<void(InputState&, int)>& setup = nullptr) {
        InputState prev;
        for (int i = 0; i < frames; ++i) {
            InputState in;
            if (setup) setup(in, i);
            for (int b = 0; b < BTN_COUNT; ++b) in.pressed[b] = in.held[b] && !prev.held[b];
            g.update(1.f / 60.f, in);
            prev = in;
        }
    }
    void place(float x, float z, float yaw, float yOff = 0.f) {
        Player& p = g.player();
        p.pos = {x, g.world().groundHeight(x, z, 100.f, 0.5f) + yOff, z};
        p.vel = {};
        p.yaw = yaw;
        p.state = PState::Ground;
        p.lastSafe = p.pos;
        g.setCameraYaw(yaw);
        run(2);
    }
};
}  // namespace

TEST(math_projection_centre) {
    bool ok = true;
    Mat4 v = Mat4::lookAt({0, 0, 5}, {0, 0, 0}, {0, 1, 0});
    Mat4 p = Mat4::perspective(1.0f, 4.f / 3.f, 0.1f, 100.f);
    Vec4 c = p * (v * Vec4{0, 0, 0, 1});
    CHECK(std::fabs(c.x / c.w) < 1e-5f);
    CHECK(std::fabs(c.y / c.w) < 1e-5f);
    CHECK(c.w > 0);
    return ok;
}

TEST(raster_triangle_and_culling) {
    bool ok = true;
    Rasterizer r;
    r.resize(64, 48);
    r.view = Mat4::lookAt({0, 0, 3}, {0, 0, 0}, {0, 1, 0});
    r.proj = Mat4::perspective(1.0f, 64.f / 48.f, 0.1f, 50.f);
    r.clearSky({0, 0, 0}, {0, 0, 0}, {0, 0, 0});
    Mesh m;
    Vertex a, b, c;
    a.p = {-1, -1, 0}; b.p = {1, -1, 0}; c.p = {0, 1, 0};
    a.c = b.c = c.c = {1, 0, 0};
    m.verts = {a, b, c};
    m.idx = {0, 1, 2};
    DrawParams dp;
    dp.fog = false;
    r.draw(m, dp);
    const auto& cb = r.colorBuffer();
    size_t centre = (size_t(24) * 64 + 32) * 3;
    CHECK(cb[centre] > 0.9f && cb[centre + 1] < 0.1f);
    // Reverse winding must be culled.
    r.clearSky({0, 0, 0}, {0, 0, 0}, {0, 0, 0});
    m.idx = {0, 2, 1};
    r.draw(m, dp);
    CHECK(r.colorBuffer()[centre] < 0.1f);
    // ... unless culling is disabled.
    dp.cull = false;
    r.draw(m, dp);
    CHECK(r.colorBuffer()[centre] > 0.9f);
    return ok;
}

TEST(raster_depth_and_near_clip) {
    bool ok = true;
    Rasterizer r;
    r.resize(64, 48);
    r.view = Mat4::lookAt({0, 0, 3}, {0, 0, 0}, {0, 1, 0});
    r.proj = Mat4::perspective(1.0f, 64.f / 48.f, 0.1f, 50.f);
    r.clearSky({0, 0, 0}, {0, 0, 0}, {0, 0, 0});
    auto tri = [](float z, Vec3 col) {
        Mesh m;
        Vertex a, b, c;
        a.p = {-2, -2, z}; b.p = {2, -2, z}; c.p = {0, 2, z};
        a.c = b.c = c.c = col;
        m.verts = {a, b, c};
        m.idx = {0, 1, 2};
        return m;
    };
    DrawParams dp;
    dp.fog = false;
    r.draw(tri(0.5f, {0, 1, 0}), dp);   // near
    r.draw(tri(-0.5f, {0, 0, 1}), dp);  // far, drawn second, must be hidden
    size_t centre = (size_t(24) * 64 + 32) * 3;
    CHECK(r.colorBuffer()[centre + 1] > 0.9f);
    // A triangle crossing the camera plane must not crash and must draw something.
    Mesh big;
    Vertex a, b, c;
    a.p = {-5, -1, 10}; b.p = {5, -1, 10}; c.p = {0, -1, -20};
    a.c = b.c = c.c = {1, 1, 1};
    big.verts = {a, b, c};
    big.idx = {0, 1, 2};
    r.clearSky({0, 0, 0}, {0, 0, 0}, {0, 0, 0});
    dp.cull = false;
    r.draw(big, dp);
    CHECK(r.trianglesDrawn >= 1);
    return ok;
}

TEST(dither_quantises_to_rgb555) {
    bool ok = true;
    Rasterizer r;
    r.resize(8, 8);
    r.fillRect(0, 0, 8, 8, {0.5f, 0.25f, 0.75f});
    std::vector<uint32_t> px;
    r.present(px, true);
    for (uint32_t p : px) {
        int red = (p >> 16) & 255;
        CHECK((red >> 3) == ((red & 0xF8) >> 3));  // expanded 5-bit value
        CHECK(((red & 7) == ((red >> 5) & 7)));    // low bits replicate high bits
    }
    std::vector<uint32_t> crt;
    r.presentCRT(crt, 3, true);
    CHECK(crt.size() == size_t(24 * 24));
    return ok;
}

TEST(terrain_and_spawn) {
    bool ok = true;
    Sim s;
    World& w = s.g.world();
    CHECK(std::fabs(w.playerSpawn.y - w.terrainHeight(0, 50)) < 1e-4f);
    CHECK(w.terrainHeight(0, -45) > 5.5f);   // plateau
    CHECK(w.terrainHeight(40, 10) < -2.5f);  // pond basin
    CHECK(w.inWater(40, 10));
    CHECK(!w.inWater(0, 40));
    return ok;
}

TEST(player_runs_forward) {
    bool ok = true;
    Sim s;
    Vec3 start = s.g.player().pos;
    s.run(90, [](InputState& in, int) { in.moveY = 1; });
    Vec3 end = s.g.player().pos;
    CHECK(start.z - end.z > 8.f);  // forward is -Z at camera yaw 0
    CHECK(s.g.player().state == PState::Ground);
    return ok;
}

TEST(player_jump_and_land) {
    bool ok = true;
    Sim s;
    float y0 = s.g.player().pos.y, peak = y0;
    s.run(90, [&](InputState& in, int i) {
        in.held[BTN_JUMP] = i < 20;
        peak = std::max(peak, s.g.player().pos.y);
    });
    CHECK(peak - y0 > 1.4f);
    CHECK(std::fabs(s.g.player().pos.y - y0) < 0.3f);
    CHECK(s.g.player().state == PState::Ground);
    return ok;
}

TEST(glide_slows_fall) {
    bool ok = true;
    auto fallTime = [](bool glide) {
        Sim s;
        s.place(0, 40, 0, 15.f);
        s.g.player().state = PState::Air;
        int frames = 0;
        while (s.g.player().state != PState::Ground && frames < 900) {
            s.run(1, [&](InputState& in, int) { in.held[BTN_JUMP] = glide; });
            ++frames;
        }
        return frames;
    };
    int normal = fallTime(false), glided = fallTime(true);
    CHECK(glided > normal * 2);
    return ok;
}

TEST(climb_vine_to_plateau) {
    bool ok = true;
    Sim s;
    s.place(0, -27.5f, 0);
    s.run(360, [](InputState& in, int) { in.moveY = 1; });
    CHECK(s.g.player().pos.y > 6.0f);
    CHECK(s.g.player().pos.z < -30.5f);
    return ok;
}

TEST(rescue_stonehorn_with_bolts) {
    bool ok = true;
    Sim s;
    s.place(-12, 28, 0);
    CHECK(!s.g.save().unlocked[FORM_STONEHORN]);
    s.run(240, [](InputState& in, int i) { in.held[BTN_ATTACK] = (i % 40) < 2; });
    CHECK(s.g.save().unlocked[FORM_STONEHORN]);
    CHECK(s.g.transformTo(FORM_STONEHORN));
    CHECK(s.g.player().form == FORM_STONEHORN);
    return ok;
}

TEST(stonehorn_charge_breaks_cracked_wall) {
    bool ok = true;
    Sim s;
    s.g.runCommand("giveall");
    s.place(-33.5f, -37.f, 0);
    CHECK(s.g.transformTo(FORM_STONEHORN));
    s.run(70, [](InputState& in, int i) { in.held[BTN_SPECIAL] = i < 3; });
    CHECK(s.g.save().wallBroken);
    // The heroine's bolt must NOT break it.
    Sim h;
    h.place(-33.5f, -37.f, 0);
    h.run(200, [](InputState& in, int i) { in.held[BTN_ATTACK] = (i % 30) < 2; });
    CHECK(!h.g.save().wallBroken);
    return ok;
}

TEST(emberclaw_melts_ice) {
    bool ok = true;
    Sim s;
    s.g.runCommand("giveall");
    s.place(-26.5f, 0, kPi / 2);  // face west (-X)
    CHECK(s.g.transformTo(FORM_EMBERCLAW));
    s.run(180, [](InputState& in, int) { in.held[BTN_SPECIAL] = true; });
    CHECK(s.g.save().iceMelted);
    // Heroine bolts bounce off the ice
    Sim h;
    h.place(-26.5f, 0, kPi / 2);
    h.run(200, [](InputState& in, int i) { in.held[BTN_ATTACK] = (i % 30) < 2; });
    CHECK(!h.g.save().iceMelted);
    return ok;
}

TEST(tidefin_dives_under_curtain_wall) {
    bool ok = true;
    Sim s;
    s.g.runCommand("giveall");
    s.place(38, 10, -kPi / 2);  // face east (+X)
    s.run(5);
    CHECK(s.g.player().state == PState::Swim);
    CHECK(s.g.transformTo(FORM_TIDEFIN));
    s.run(300, [](InputState& in, int i) {
        in.moveY = i > 40 ? 1.f : 0.f;
        in.held[BTN_SPECIAL] = i < 70;
    });
    CHECK(s.g.player().pos.x > 46.5f);
    // Fenna (surface swimmer) cannot pass the wall.
    Sim h;
    h.place(38, 10, -kPi / 2);
    h.run(300, [](InputState& in, int) { in.moveY = 1; });
    CHECK(h.g.player().pos.x < 44.f);
    return ok;
}

TEST(heavy_forms_cannot_swim) {
    bool ok = true;
    Sim s;
    s.g.runCommand("giveall");
    s.place(14, 10, -kPi / 2);
    CHECK(s.g.transformTo(FORM_STONEHORN));
    s.run(300, [](InputState& in, int) { in.moveY = 1; });
    CHECK(!s.g.world().inWater(s.g.player().pos.x, s.g.player().pos.z) ||
          s.g.world().terrainHeight(s.g.player().pos.x, s.g.player().pos.z) > -0.5f);
    CHECK(s.g.player().health < s.g.player().maxHealth);
    return ok;
}

TEST(transform_refused_when_locked) {
    bool ok = true;
    Sim s;
    CHECK(!s.g.transformTo(FORM_EMBERCLAW));
    CHECK(s.g.player().form == FORM_HEROINE);
    return ok;
}

TEST(elements_and_progression) {
    bool ok = true;
    CHECK(elementMultiplier(Element::Fire, Element::Plant) == 2.f);
    CHECK(elementMultiplier(Element::Water, Element::Plant) == 0.5f);
    CreatureProgress p;
    CHECK(p.level() == 1 && p.stage() == 0);
    p.xp = CreatureProgress::xpForLevel(3);
    CHECK(p.level() == 3 && p.stage() == 1);
    p.xp = CreatureProgress::xpForLevel(6);
    CHECK(p.stage() == 2);
    int implemented = 0;
    for (auto& r : roster()) implemented += r.implemented;
    CHECK(roster().size() == 14 && implemented == 14);
    return ok;
}

TEST(enemy_defeat_gives_creature_xp) {
    bool ok = true;
    Sim s;
    s.g.runCommand("giveall");
    s.g.transformTo(FORM_EMBERCLAW);
    auto& e = s.g.enemies()[0];
    s.place(e.pos.x, e.pos.z + 2.5f, 0);
    s.run(240, [](InputState& in, int i) { in.held[BTN_SPECIAL] = true; });
    CHECK(!s.g.enemies()[0].alive);
    CHECK(s.g.save().progress[FORM_EMBERCLAW].xp > 0);
    return ok;
}

TEST(hit_stop_freezes_on_landed_hits) {
    // A landed hit holds the action for a few frames (setting hit_stop, on by default).
    bool ok = true;
    for (int on = 0; on < 2; ++on) {
        Sim s;
        s.s.hitStop = on == 1;
        s.g.runCommand("giveall");
        s.g.transformTo(FORM_EMBERCLAW);
        auto& e = s.g.enemies()[0];
        s.place(e.pos.x, e.pos.z + 2.5f, 0);
        int frozen = 0;
        float last = s.g.player().animTime;
        for (int f = 0; f < 240 && s.g.enemies()[0].alive; ++f) {
            s.run(1, [](InputState& in, int) { in.held[BTN_SPECIAL] = true; });
            if (s.g.player().animTime == last) ++frozen;
            last = s.g.player().animTime;
        }
        CHECK(!s.g.enemies()[0].alive);
        if (on) CHECK(frozen >= 2);
        else CHECK(frozen == 0);
    }
    return ok;
}

TEST(save_load_roundtrip) {
    bool ok = true;
    Sim s;
    s.g.save().unlocked[FORM_TIDEFIN] = true;
    s.g.save().progress[FORM_TIDEFIN].xp = 55;
    s.g.save().motes[REGION_GLADE][3] = true;
    s.g.save().iceMelted = true;
    CHECK(s.g.saveToSlot(3));
    Sim t;
    t.g.saveDir = s.g.saveDir;
    CHECK(t.g.loadFromSlot(3));
    CHECK(t.g.save().unlocked[FORM_TIDEFIN]);
    CHECK(t.g.save().progress[FORM_TIDEFIN].xp == 55);
    CHECK(t.g.save().motes[REGION_GLADE][3]);
    bool iceGone = true;
    for (auto& b : t.g.world().boxes)
        if (b.kind == BoxKind::Ice && b.alive) iceGone = false;
    CHECK(iceGone);
    std::filesystem::remove(s.g.savePath(3));
    return ok;
}

TEST(settings_roundtrip) {
    bool ok = true;
    Settings a;
    a.setDefaultKeys();
    a.presentation = 2;
    a.fpsCap = 144;
    a.keys["jump"] = "K";
    std::string p = (std::filesystem::temp_directory_path() / "k64_settings_test.ini").string();
    CHECK(a.save(p));
    Settings b;
    CHECK(b.load(p));
    CHECK(b.presentation == 2 && b.fpsCap == 144 && b.keys["jump"] == "K");
    std::filesystem::remove(p);
    return ok;
}

TEST(full_frame_renders) {
    bool ok = true;
    Sim s;
    s.run(30, [](InputState& in, int) { in.moveY = 1; });
    Rasterizer r;
    r.resize(320, 240);
    s.g.render(r);
    CHECK(r.trianglesDrawn > 200);
    std::vector<uint32_t> px;
    r.present(px, true);
    int distinct = 0;
    for (size_t i = 1; i < px.size(); i += 97) distinct += px[i] != px[i - 1];
    CHECK(distinct > 50);
    return ok;
}

TEST(synth_produces_audio) {
    bool ok = true;
    Synth syn;
    syn.play(Sfx::Rescue);
    syn.setMusic(1);
    std::vector<float> buf(2048 * 2);
    syn.mix(buf.data(), 2048, 44100);
    float peak = 0;
    for (float f : buf) peak = std::max(peak, std::fabs(f));
    CHECK(peak > 0.01f && peak <= 1.0f);
    return ok;
}

TEST(difficulty_scales_damage_and_enemy_health) {
    bool ok = true;
    float taken[3], hp[3];
    for (int d = 0; d < 3; ++d) {
        Sim s;
        s.s.difficulty = d;
        s.g.enterRegion(REGION_GLADE, -1);
        hp[d] = s.g.enemies().empty() ? 0 : s.g.enemies()[0].hp;
        float before = s.g.player().health;
        s.g.hurtPlayerForTest(1.f);
        taken[d] = before - s.g.player().health;
    }
    CHECK(std::fabs(taken[0] - 0.5f) < 0.01f && std::fabs(taken[1] - 1.f) < 0.01f && std::fabs(taken[2] - 1.5f) < 0.01f);
    CHECK(hp[0] > 0 && hp[0] < hp[1] && hp[1] < hp[2]);
    return ok;
}

TEST(every_sound_effect_is_audible) {
    bool ok = true;
    for (int i = 0; i < int(Sfx::Count); ++i) {
        Synth syn;
        syn.setVolumes(1, 1, 1);
        syn.play(Sfx(i));
        CHECK(syn.activeVoices() > 0);
        std::vector<float> buf(4096 * 2);
        syn.mix(buf.data(), 4096, 44100);
        float peak = 0;
        for (float f : buf) peak = std::max(peak, std::fabs(f));
        if (peak <= 0.002f || peak > 1.0f) std::printf("    sfx %d peak %.4f\n", i, peak);
        CHECK(peak > 0.002f && peak <= 1.0f);
    }
    return ok;
}

// Fight loop used by boss tests: approach a bulb as Stonehorn and charge, then burn it as Emberclaw.
static void defeatBoss(Sim& s) {
    Boss& b = s.g.boss();
    s.g.runCommand("god");
    for (int round = 0; round < 12 && !b.defeated; ++round) {
        int target = -1;
        for (int i = 0; i < 3; ++i) if (!b.bulbs[i].destroyed) { target = i; break; }
        // stand outside the target bulb, facing the boss centre
        Vec3 bp = b.bulbPos(target);
        Vec3 dir = normalize(Vec3{bp.x - b.pos.x, 0, bp.z - b.pos.z});
        Vec3 stand = b.pos + dir * 6.f;
        float yaw = std::atan2(dir.x, dir.z);  // facing -dir
        s.g.transformTo(FORM_HEROINE);
        s.place(stand.x, stand.z, yaw);
        s.g.transformTo(FORM_STONEHORN);
        s.g.player().energy = 100;
        s.run(50, [](InputState& in, int i) { in.held[BTN_SPECIAL] = i < 2; });
        // burn whichever bulb is now exposed
        int exposed = -1;
        for (int i = 0; i < 3; ++i) if (!b.bulbs[i].destroyed && !b.bulbs[i].armored) exposed = i;
        if (exposed < 0) continue;
        bp = b.bulbPos(exposed);
        dir = normalize(Vec3{bp.x - b.pos.x, 0, bp.z - b.pos.z});
        stand = b.pos + dir * 3.2f;
        s.g.transformTo(FORM_HEROINE);
        s.place(stand.x, stand.z, std::atan2(dir.x, dir.z));
        s.g.transformTo(FORM_EMBERCLAW);
        s.g.player().energy = 100;
        s.run(150, [&](InputState& in, int) {
            in.held[BTN_SPECIAL] = true;
            Vec3 q = b.bulbPos(exposed);
            Vec3 dd = q - s.g.player().pos;
            s.g.player().yaw = std::atan2(-dd.x, -dd.z);
        });
    }
    s.g.runCommand("god");
}

TEST(boss_needs_charge_then_fire) {
    bool ok = true;
    Sim s;
    s.g.runCommand("giveall");
    s.g.runCommand("god");
    Boss& b = s.g.boss();
    // Bolts alone never hurt the armoured bulbs.
    s.place(b.pos.x, b.pos.z + 8, 0);
    s.run(300, [](InputState& in, int i) { in.held[BTN_ATTACK] = (i % 20) < 2; in.held[BTN_JUMP] = false; });
    CHECK(b.awake);
    CHECK(b.alive() == 3);
    s.g.runCommand("god");
    defeatBoss(s);
    CHECK(b.defeated);
    CHECK(s.g.save().bossDefeated);
    return ok;
}

TEST(heartstone_sealed_until_boss) {
    bool ok = true;
    Sim s;
    s.g.runCommand("giveall");
    s.g.transformTo(FORM_TIDEFIN);
    s.g.runCommand("tp 54 1.5 10");
    s.run(60);
    CHECK(!s.g.save().heartstone);
    s.g.save().bossDefeated = true;
    s.g.boss().defeated = true;
    s.run(60);
    CHECK(s.g.save().heartstone);
    return ok;
}

// Push the bubble toward the vortex heart until the capture resolves.
static void steerCapture(Sim& s, int maxFrames = 600) {
    for (int i = 0; i < maxFrames && s.g.mode() == Mode::Capture; ++i)
        s.run(1, [&](InputState& in, int) {
            const CaptureState& c = s.g.capture();
            float d = std::sqrt(c.bx * c.bx + c.by * c.by);
            if (d > 0.02f) { in.moveX = -c.bx / d; in.moveY = -c.by / d; }
        });
}

TEST(capture_vortex_fails_without_steering) {
    bool ok = true;
    Sim s;
    Enemy& e = s.g.enemies()[0];
    e.hp = 1.f;
    s.place(e.pos.x, e.pos.z + 4.f, 0);
    s.run(60, [](InputState& in, int i) { in.held[BTN_SPECIAL] = i < 2; });
    CHECK(s.g.mode() == Mode::Capture);
    float w = s.g.enemies()[0].pos.x;
    s.run(int(CaptureState::kTimeLimit * 60) + 30);  // hands off: the creature breaks free
    CHECK(s.g.mode() == Mode::Playing);
    CHECK(s.g.save().thornlings.empty());
    CHECK(s.g.enemies()[0].alive);
    CHECK(std::fabs(s.g.enemies()[0].pos.x - w) < 3.f);  // world was frozen during the vortex
    CHECK(s.g.lastMessage().find("broke free") != std::string::npos);
    return ok;
}

TEST(capture_requires_weakening) {
    bool ok = true;
    Sim s;
    Enemy& e = s.g.enemies()[0];
    s.place(e.pos.x, e.pos.z + 4.f, 0);
    // Healthy: the lantern bubble fails.
    s.run(60, [](InputState& in, int i) { in.held[BTN_SPECIAL] = i < 2; });
    CHECK(s.g.save().thornlings.empty());
    // Weakened: captured, and a companion appears.
    Enemy& e2 = s.g.enemies()[0];
    e2.hp = 1.f;
    s.place(e2.pos.x, e2.pos.z + 4.f, 0);
    s.g.player().magic = 100;
    s.run(60, [](InputState& in, int i) { in.held[BTN_SPECIAL] = i < 2; });
    CHECK(s.g.mode() == Mode::Capture);  // the vortex minigame opens
    steerCapture(s);
    CHECK(s.g.mode() == Mode::Playing);
    CHECK(s.g.save().thornlings.size() == 1);
    CHECK(!s.g.enemies()[0].alive);
    CHECK(s.g.companions().size() == 1);
    return ok;
}

TEST(companions_fight_and_level) {
    bool ok = true;
    Sim s;
    s.g.runCommand("god");
    s.g.runCommand("tame");
    s.g.runCommand("tame");
    s.g.runCommand("tame");
    CHECK(s.g.companions().size() == 2);  // party limit
    Enemy& e = s.g.enemies()[0];
    s.place(e.pos.x, e.pos.z + 3.f, 0);
    s.run(600);
    CHECK(!s.g.enemies()[0].alive);
    int xp = 0;
    for (auto& t : s.g.save().thornlings) xp += t.xp;
    CHECK(xp > 0);
    // companions persist through save/load
    CHECK(s.g.saveToSlot(4));
    Sim t;
    t.g.saveDir = s.g.saveDir;
    CHECK(t.g.loadFromSlot(4));
    CHECK(t.g.save().thornlings.size() == 3 && t.g.companions().size() == 2);
    std::filesystem::remove(s.g.savePath(4));
    return ok;
}

TEST(thornroot_grows_vine_for_fenna) {
    bool ok = true;
    Sim s;
    s.g.runCommand("giveall");
    // Fenna can't climb the bare pillar.
    s.place(30, 44.5f, 0);
    s.run(240, [](InputState& in, int) { in.moveY = 1; });
    CHECK(s.g.player().pos.y < 2.f);
    s.place(30, 44.5f, 0);
    CHECK(s.g.transformTo(FORM_THORNROOT));
    s.run(10, [](InputState& in, int i) { in.held[BTN_SPECIAL] = i < 2; });
    CHECK(s.g.save().vineGrown);
    s.g.transformTo(FORM_HEROINE);
    s.place(30, 44.5f, 0);
    // climb, then stop once standing on top
    s.run(360, [&](InputState& in, int) { in.moveY = s.g.player().pos.y > 8.5f && s.g.player().onGround ? 0.f : 1.f; });
    CHECK(s.g.player().pos.y > 8.5f);
    return ok;
}

TEST(galecrest_gust_reaches_sky_ledge) {
    bool ok = true;
    auto attempt = [](bool useGust) {
        Sim s;
        s.g.runCommand("giveall");
        Vec3 from{32.3f, 9, 36.7f}, to{37.5f, 13, 28.5f};
        Vec3 d = to - from;
        float yaw = std::atan2(-d.x, -d.z);
        s.g.player().pos = from;
        s.g.player().yaw = yaw;
        s.g.setCameraYaw(yaw);
        s.g.player().state = PState::Ground;
        s.run(2);
        s.g.transformTo(FORM_GALECREST);
        s.run(200, [&](InputState& in, int i) {
            in.moveY = 1;
            in.held[BTN_JUMP] = true;
            in.held[BTN_SPECIAL] = useGust && i >= 22 && i < 24;
            // steer toward the ledge
            Vec3 dd = to - s.g.player().pos;
            s.g.setCameraYaw(std::atan2(-dd.x, -dd.z));
        });
        return s.g.save().heartbloom;
    };
    CHECK(!attempt(false));
    CHECK(attempt(true));
    return ok;
}

TEST(settings_menu_changes_values) {
    bool ok = true;
    Sim s;
    s.g.setMode(Mode::Paused);
    // Pause menu: Resume, Creatures, Map, Save, Settings
    auto press = [&](Button b) { s.run(1, [&](InputState& in, int) { in.held[b] = true; }); s.run(1); };
    press(BTN_DOWN); press(BTN_DOWN); press(BTN_DOWN); press(BTN_DOWN); press(BTN_CONFIRM);
    CHECK(s.g.mode() == Mode::Settings);
    int before = s.s.presentation;
    press(BTN_RIGHT);
    CHECK(s.s.presentation == (before + 1) % 3);
    CHECK(s.g.settingsDirty);
    // master volume row (index 5) goes down by 10%
    for (int i = 0; i < 5; ++i) press(BTN_DOWN);
    float v = s.s.masterVolume;
    press(BTN_LEFT);
    CHECK(std::fabs(s.s.masterVolume - (v - 0.1f)) < 0.01f);
    // Controls: rebind jump
    for (int i = 0; i < 15; ++i) press(BTN_DOWN);  // row 20 = Controls...
    press(BTN_CONFIRM);
    CHECK(s.g.mode() == Mode::Controls);
    for (int i = 0; i < 4; ++i) press(BTN_DOWN);  // jump
    press(BTN_CONFIRM);
    s.run(1, [](InputState& in, int) { in.keyName = "H"; });
    CHECK(s.s.keys["jump"] == "H");
    press(BTN_PAUSE);
    press(BTN_PAUSE);
    CHECK(s.g.mode() == Mode::Paused);
    return ok;
}

TEST(full_puzzle_chain) {
    // Scripted progression through the whole test level using real mechanics.
    bool ok = true;
    Sim s;
    // 1. Rescue Stonehorn
    s.place(-12, 28, 0);
    s.run(240, [](InputState& in, int i) { in.held[BTN_ATTACK] = (i % 40) < 2; });
    CHECK(s.g.save().unlocked[FORM_STONEHORN]);
    // 2. Climb vine to plateau as Fenna, walk to the wall, charge as Stonehorn
    s.place(0, -27.5f, 0);
    s.run(360, [](InputState& in, int) { in.moveY = 1; });
    CHECK(s.g.player().pos.y > 6.f);
    s.place(-33.5f, -37.f, 0);
    s.g.transformTo(FORM_STONEHORN);
    s.run(70, [](InputState& in, int i) { in.held[BTN_SPECIAL] = i < 3; });
    CHECK(s.g.save().wallBroken);
    // 3. Free Emberclaw inside the cave
    s.place(-34, -46.f, 0);
    s.run(200, [](InputState& in, int i) { in.held[BTN_ATTACK] = (i % 30) < 2; });
    CHECK(s.g.save().unlocked[FORM_EMBERCLAW]);
    // 4. Melt the ice
    s.place(-26.5f, 0, kPi / 2);
    s.g.transformTo(FORM_EMBERCLAW);
    s.run(180, [](InputState& in, int) { in.held[BTN_SPECIAL] = true; });
    CHECK(s.g.save().iceMelted);
    // 5. Free Tidefin at the shrine
    s.g.transformTo(FORM_HEROINE);
    s.place(-40.5f, 0, kPi / 2);
    s.run(200, [](InputState& in, int i) { in.held[BTN_ATTACK] = (i % 30) < 2; });
    CHECK(s.g.save().unlocked[FORM_TIDEFIN]);
    // 6. Defeat the Bramble Matriarch (charge to crack bark, burn the bulb)
    defeatBoss(s);
    CHECK(s.g.save().bossDefeated);
    // 7. Dive under the curtain wall and claim the Heartstone
    s.place(38, 10, -kPi / 2);
    s.run(5);
    s.g.transformTo(FORM_TIDEFIN);
    s.run(600, [&](InputState& in, int i) {
        in.moveY = i > 40 ? 1.f : 0.f;
        in.held[BTN_SPECIAL] = i < 70;
        in.held[BTN_JUMP] = i > 200 && !s.g.save().heartstone;  // surface on the far side
        if (s.g.save().heartstone) in.moveY = 0;
    });
    CHECK(s.g.save().heartstone);
    CHECK(s.g.mode() == Mode::Complete);
    return ok;
}

// Walk forward (camera-relative) for `frames` frames.
// Stops pushing once a waygate changes the region.
static void walk(Sim& s, int frames) {
    int start = s.g.region();
    s.run(frames, [&](InputState& in, int) { in.moveY = s.g.region() == start ? 1.f : 0.f; });
}

TEST(waygate_glade_to_hub_and_back) {
    bool ok = true;
    Sim s;
    CHECK(s.g.region() == REGION_GLADE);
    s.place(-10, 51, kPi);  // facing +Z toward the waygate
    walk(s, 120);
    CHECK(s.g.region() == REGION_HUB);
    CHECK(s.g.world().npcs.size() == 1);
    CHECK(s.g.world().portals.size() == 9);
    CHECK(s.g.world().pedestals.size() == 8);
    // south gate returns to the glade
    s.place(0, 22, kPi);
    walk(s, 120);
    CHECK(s.g.region() == REGION_GLADE);
    return ok;
}

TEST(caverns_gate_needs_forest_heartstone) {
    bool ok = true;
    Sim s;
    s.g.enterRegion(REGION_HUB, 0);
    s.place(22, 0, -kPi / 2);  // facing +X toward the east gate
    walk(s, 120);
    CHECK(s.g.region() == REGION_HUB);
    CHECK(s.g.lastMessage().find("Heartstone") != std::string::npos);
    s.g.save().heartstone = true;
    s.place(22, 0, -kPi / 2);
    s.run(130);  // locked-gate message cooldown
    walk(s, 120);
    CHECK(s.g.region() == REGION_CAVERNS);
    CHECK(s.g.world().underground);
    // the caverns gate leads back to the hub's east arrival
    s.place(45, -2, -kPi / 2);
    walk(s, 120);
    CHECK(s.g.region() == REGION_HUB);
    CHECK(s.g.player().pos.x > 15.f && s.g.player().pos.x < 22.f);  // arrived facing back into the hollow
    return ok;
}

TEST(region_state_persists_in_save) {
    bool ok = true;
    Sim s;
    s.g.save().heartstone = true;
    s.g.save().motes[REGION_GLADE][2] = true;
    s.g.enterRegion(REGION_CAVERNS, 0);
    CHECK(s.g.world().motes.size() == s.g.save().motes[REGION_CAVERNS].size());
    s.g.save().motes[REGION_CAVERNS][1] = true;
    s.g.save().cavernWall = true;
    CHECK(s.g.saveToSlot(4));
    Sim t;
    t.g.saveDir = s.g.saveDir;
    CHECK(t.g.loadFromSlot(4));
    CHECK(t.g.region() == REGION_CAVERNS);
    CHECK(t.g.save().motes[REGION_CAVERNS][1]);
    CHECK(t.g.save().motes[REGION_GLADE][2]);
    CHECK(t.g.motesCollected() == 1);
    CHECK(t.g.totalMotes() == 2);
    bool wallGone = true;
    for (auto& b : t.g.world().boxes)
        if (b.kind == BoxKind::Cracked && b.alive) wallGone = false;
    CHECK(wallGone);
    // the glade wall is a separate puzzle and is still standing
    t.g.enterRegion(REGION_GLADE, 0);
    bool gladeWall = false;
    for (auto& b : t.g.world().boxes)
        if (b.kind == BoxKind::Cracked && b.alive) gladeWall = true;
    CHECK(gladeWall);
    return ok;
}

TEST(hub_keeper_talks) {
    bool ok = true;
    Sim s;
    s.g.enterRegion(REGION_HUB, 0);
    const Npc n = s.g.world().npcs[0];
    s.place(n.pos.x, n.pos.z + 1.8f, 0);
    s.run(10, [](InputState& in, int i) { in.held[BTN_ATTACK] = i < 3; });
    CHECK(s.g.lastMessage().rfind("Warden Olm", 0) == 0);
    CHECK(s.g.player().attackT < 0);  // talking replaced the attack
    return ok;
}

// Topple the golem with Quake Slam, then pound its core; repeat until it shatters.
static void defeatGolem(Sim& s) {
    Golem& g = s.g.golem();
    for (int round = 0; round < 12 && !g.defeated; ++round) {
        Vec3 gp = g.pos;
        s.g.transformTo(FORM_HEROINE);
        s.place(gp.x, gp.z + 3.2f, 0);
        s.g.transformTo(FORM_MAGMABACK);
        s.g.player().energy = 100;
        s.run(50, [](InputState& in, int i) { in.held[BTN_SPECIAL] = i > 1 && i < 4; });
        s.run(300, [&](InputState& in, int i) {
            in.held[BTN_ATTACK] = (i / 8) % 2 == 0 && g.stunT > 0;
        });
    }
}

TEST(caverns_magmaback_chain) {
    bool ok = true;
    Sim s;
    s.g.save().heartstone = true;
    s.g.save().unlocked[FORM_STONEHORN] = true;
    s.g.enterRegion(REGION_CAVERNS, 0);
    // 1. Stonehorn charges through the cracked gallery wall
    s.place(38, -9, 0);
    s.g.transformTo(FORM_STONEHORN);
    s.run(80, [](InputState& in, int i) { in.held[BTN_SPECIAL] = i > 5 && i < 9; in.moveY = 1.f; });
    CHECK(s.g.save().cavernWall);
    // 2. Fenna frees Magmaback from its cage
    s.g.transformTo(FORM_HEROINE);
    s.place(38, -23.5f, 0);
    s.run(240, [](InputState& in, int i) { in.held[BTN_ATTACK] = (i / 6) % 4 == 0; });
    CHECK(s.g.save().unlocked[FORM_MAGMABACK]);
    // 3. Quake Slam shatters the obsidian barrier; walking into it first does nothing
    s.place(-38, -25.5f, 0);
    s.run(40, [](InputState& in, int) { in.moveY = 1.f; });
    CHECK(!s.g.save().obsidianBroken);
    s.place(-38, -25.5f, 0);
    CHECK(s.g.transformTo(FORM_MAGMABACK));
    s.run(60, [](InputState& in, int i) { in.held[BTN_SPECIAL] = i > 2 && i < 6; });
    CHECK(s.g.save().obsidianBroken);
    // 4. The Prism Golem wakes when Fenna enters; the Heartstone stays sealed until it falls.
    s.g.runCommand("god");
    s.place(-38, -33, 0);
    s.run(5);
    CHECK(s.g.golem().awake);
    defeatGolem(s);
    CHECK(s.g.golem().defeated && s.g.save().golemDefeated);
    // 5. Claim the Crystal Heartstone
    s.g.transformTo(FORM_HEROINE);
    s.place(-38, -42.5f, 0);
    s.run(90, [](InputState& in, int) { in.moveY = 0.6f; });
    CHECK(s.g.save().cavernHeartstone);
    return ok;
}

// ---------------- Model import pipeline ----------------
// The sample models live in the source tree; a test run on another machine (the Windows CI
// job) finds them next to the exe instead.
static std::string samplePath(const char* f) {
    std::string src = std::string(K64_SOURCE_DIR) + "/assets/models/samples/" + f;
    if (std::filesystem::exists(src)) return src;
    return std::string("assets/models/samples/") + f;
}

static float maxAbsX(const std::vector<Mesh>& ms, float minY) {
    float best = 0;
    for (const Mesh& m : ms)
        for (const Vertex& v : m.verts)
            if (v.p.y > minY) best = std::max(best, std::fabs(v.p.x));
    return best;
}

TEST(gltf_import_skinned_sample) {
    bool ok = true;
    ImportedModel m;
    std::string err;
    CHECK(loadModel(samplePath("sprout_sample.gltf"), m, &err));
    if (!ok) return ok;
    CHECK(m.triangleCount() == 32);
    CHECK(m.joints.size() == 2);
    CHECK(m.textures.size() == 1 && m.textures[0].w == 64 && m.textures[0].h == 64);
    CHECK(m.findClip("IDLE") == 0 && m.findClip("run") == 1 && m.findClip("swim") == -1);
    CHECK(std::fabs(m.clips[0].duration - 2.f) < 1e-4f);
    CHECK(m.boundsMax.y > 1.7f && m.boundsMin.y > -0.01f);
    // Bind pose: bulb sits straight above the root.
    std::vector<Mat4> g;
    std::vector<Mesh> meshes;
    m.pose(-1, 0, g);
    m.buildMeshes(g, 0, meshes);
    CHECK(maxAbsX(meshes, 1.6f) < 0.05f);
    // "idle" at t = 0.5 s sways the top joint 0.35 rad around Z: the bulb moves sideways,
    // the base ring (joint 0 only) stays put.
    m.pose(0, 0.5f, g);
    m.buildMeshes(g, 0, meshes);
    CHECK(maxAbsX(meshes, 1.6f) > 0.35f);  // expected sin(0.35) * 1.15 = 0.39
    bool baseStill = true;
    for (const Vertex& v : meshes[0].verts)
        if (v.p.y < 0.01f && std::fabs(std::sqrt(v.p.x * v.p.x + v.p.z * v.p.z) - 0.18f) > 1e-3f) baseStill = false;
    CHECK(baseStill);
    // Looping: t = 2.5 s matches t = 0.5 s.
    std::vector<Mesh> again;
    m.pose(0, 2.5f, g);
    m.buildMeshes(g, 0, again);
    CHECK(std::fabs(maxAbsX(again, 1.6f) - maxAbsX(meshes, 1.6f)) < 1e-3f);
    // Renders without error and draws its triangles.
    Rasterizer r;
    r.resize(64, 64);
    r.proj = Mat4::perspective(1.f, 1.f, 0.1f, 50.f);
    r.view = Mat4::lookAt({0, 1, 4}, {0, 1, 0}, {0, 1, 0});
    r.clearSky({0, 0, 0}, {0, 0, 0}, {0, 0, 0});
    DrawParams dp;
    dp.dynamicLight = true;
    m.draw(r, Mat4::identity(), 0, 0.3f, 0, dp);
    CHECK(r.trianglesDrawn > 10);
    CHECK(checkBudget(m, budgetFor("creature")).empty());
    return ok;
}

TEST(obj_import_and_budget_check) {
    bool ok = true;
    ImportedModel m;
    std::string err;
    CHECK(loadModel(samplePath("crate_sample.obj"), m, &err));
    if (!ok) return ok;
    CHECK(m.triangleCount() == 12);
    CHECK(m.prims.size() == 1 && std::fabs(m.prims[0].baseColor.x - 0.8f) < 1e-4f);
    CHECK(std::fabs(m.boundsMax.y - 1.f) < 1e-4f);
    ModelBudget tiny;
    tiny.maxTriangles = 10;
    auto w = checkBudget(m, tiny);
    CHECK(w.size() == 1 && w[0].find("triangles") != std::string::npos);
    CHECK(!loadModel(samplePath("missing.glb"), m, &err));
    CHECK(!loadModel(samplePath("crate_sample.mtl"), m, &err) && err.find("unsupported") != std::string::npos);
    return ok;
}

TEST(imported_model_overrides_builtin) {
    bool ok = true;
    namespace fs = std::filesystem;
    fs::path dir = fs::temp_directory_path() / "k64_assets_test";
    fs::create_directories(dir / "models");
    fs::copy_file(samplePath("sprout_sample.gltf"), dir / "models" / "mote.gltf", fs::copy_options::overwrite_existing);
    std::ofstream(dir / "models" / "cage.obj") << "this is not a valid model\n";
    Settings st;
    st.setDefaultKeys();
    Game g(st);
    g.saveDir = fs::temp_directory_path().string();
    g.assetDir = dir.string();
    g.init();
    CHECK(g.models().hasOverride(MDL_MOTE));
    CHECK(!g.models().hasOverride(MDL_CAGE));   // bad file: built-in art stays
    CHECK(!g.models().hasOverride(MDL_FENNA));
    bool logged = false;
    for (const auto& l : g.models().overrideLog) logged |= l.rfind("FAILED", 0) == 0;
    CHECK(logged);
    // the scene still renders with the imported model in it
    g.startNewGame();
    g.setMode(Mode::Playing);
    Rasterizer r;
    r.resize(160, 120);
    g.render(r);
    CHECK(r.trianglesDrawn > 100);
    fs::remove(dir / "models" / "mote.gltf");
    CHECK(g.runCommand("reloadmodels").rfind("0 imported", 0) == 0);
    CHECK(!g.models().hasOverride(MDL_MOTE));
    fs::remove_all(dir);
    return ok;
}

TEST(blender_models_ship_complete) {
    // Every Blender-scripted model in assets/models loads, has the clips the game picks from,
    // stage-gated evolution parts (creatures) and full-bright "_glow" parts where the script asked.
    bool ok = true;
    const char* names[] = {"fenna", "stonehorn", "emberclaw", "tidefin", "thornroot", "galecrest", "magmaback", "clingtail",
                           "springhop", "lumisprite", "frostmaw", "pyrowing", "burrowfang", "stormtail", "abysshell"};
    int glowing = 0;
    for (const char* n : names) {
        std::string path = std::string(K64_SOURCE_DIR) + "/assets/models/" + n + ".glb";
        if (!std::filesystem::exists(path)) path = std::string("assets/models/") + n + ".glb";  // CI runs from a copy
        ImportedModel m;
        std::string err;
        bool loaded = loadModel(path, m, &err);
        if (!loaded) std::printf("  %s: %s\n", n, err.c_str());
        CHECK(loaded);
        if (!loaded) continue;
        for (const char* clip : {"idle", "walk", "run", "jump", "attack", "special", "hurt"}) {
            bool has = m.findClip(clip) >= 0;
            if (!has) std::printf("  %s: missing clip %s\n", n, clip);
            CHECK(has);
        }
        bool staged1 = false, staged2 = false, glow = false;
        for (const auto& p : m.prims) {
            staged1 |= p.minStage == 1;
            staged2 |= p.minStage == 2;
            glow |= p.emissive;
        }
        if (std::string(n) != "fenna") CHECK(staged1 && staged2);
        glowing += glow;
    }
    CHECK(glowing >= 8);
    return ok;
}

TEST(imported_clip_cross_fade) {
    // poseBlend is the "from" pose at w = 0, the "to" pose at w = 1, and in between halfway.
    bool ok = true;
    ImportedModel m;
    CHECK(loadModel(samplePath("sprout_sample.gltf"), m));
    int idle = m.findClip("idle"), run = m.findClip("run");
    CHECK(idle >= 0 && run >= 0);
    if (!ok) return ok;
    std::vector<Mat4> a, b, w0, w1, wh;
    m.pose(idle, 0.3f, a);
    m.pose(run, 0.2f, b);
    m.poseBlend(idle, 0.3f, run, 0.2f, 0.f, w0);
    m.poseBlend(idle, 0.3f, run, 0.2f, 1.f, w1);
    m.poseBlend(idle, 0.3f, run, 0.2f, 0.5f, wh);
    float d0 = 0, d1 = 0, dmid = 0, dab = 0;
    for (size_t i = 0; i < a.size(); ++i) {
        Vec3 pa = a[i].transformPoint({0, 1, 0}), pb = b[i].transformPoint({0, 1, 0});
        d0 += length(w0[i].transformPoint({0, 1, 0}) - pa);
        d1 += length(w1[i].transformPoint({0, 1, 0}) - pb);
        dab += length(pa - pb);
        dmid += length(wh[i].transformPoint({0, 1, 0}) - pa) - length(wh[i].transformPoint({0, 1, 0}) - pb);
    }
    CHECK(d0 < 1e-4f && d1 < 1e-4f);
    CHECK(dab > 1e-3f);                 // the two clips really differ
    CHECK(std::fabs(dmid) < dab * 0.25f);  // halfway sits between them
    // The game's player track cross-fades: a clip change starts a blend that ends after kBlendTime.
    Sim s;
    s.place(0, 40, 0);
    s.run(30, [](InputState& in, int) { in.moveY = 1; });
    s.run(30, [](InputState&, int) {});
    Rasterizer r;
    r.resize(64, 48);
    s.g.render(r);
    CHECK(r.trianglesDrawn > 50);
    return ok;
}

TEST(form_slots_quick_swap) {
    bool ok = true;
    Sim s;
    CHECK(s.g.save().slots[0] == -1);
    s.g.runCommand("giveall");  // fills the three slots in roster order
    CHECK(s.g.save().slots[0] == FORM_STONEHORN && s.g.save().slots[1] == FORM_EMBERCLAW && s.g.save().slots[2] == FORM_TIDEFIN);
    s.place(0, 40, 0);
    auto tap = [&](Button b) { s.run(3, [b](InputState& in, int i) { in.held[b] = i == 0; }); };
    tap(BTN_SLOT2);
    CHECK(s.g.player().form == FORM_EMBERCLAW);
    tap(BTN_SLOT1);
    CHECK(s.g.player().form == FORM_STONEHORN);
    tap(BTN_SLOT1);  // same slot again: back to Fenna
    CHECK(s.g.player().form == FORM_HEROINE);
    // Equip Magmaback to slot 3 from the collection screen; Tidefin drops out.
    s.g.setMode(Mode::Collection);
    s.g.setCollectionSel(FORM_MAGMABACK - FORM_STONEHORN);
    tap(BTN_SLOT3);
    CHECK(s.g.save().slots[2] == FORM_MAGMABACK);
    // Moving Magmaback to slot 1 swaps it with Stonehorn.
    tap(BTN_SLOT1);
    CHECK(s.g.save().slots[0] == FORM_MAGMABACK && s.g.save().slots[2] == FORM_STONEHORN);
    CHECK(s.g.saveToSlot(5));
    Sim t;
    t.g.saveDir = s.g.saveDir;
    CHECK(t.g.loadFromSlot(5));
    CHECK(t.g.save().slots[0] == FORM_MAGMABACK && t.g.save().slots[1] == FORM_EMBERCLAW && t.g.save().slots[2] == FORM_STONEHORN);
    std::filesystem::remove(s.g.savePath(5));
    return ok;
}

TEST(glowgrub_feeding_gives_xp) {
    bool ok = true;
    Sim s;
    s.g.runCommand("giveall");
    const Vec3 g0 = s.g.world().food[0], g1 = s.g.world().food[1];
    // As Fenna: the grub goes into the pouch.
    s.place(g0.x, g0.z + 0.3f, 0);
    s.run(5);
    CHECK(s.g.save().food == 1);
    CHECK(s.g.foodTaken()[0]);
    // As a creature: eaten on the spot for XP.
    int before = s.g.save().progress[FORM_EMBERCLAW].xp;
    s.g.transformTo(FORM_EMBERCLAW);
    s.place(g1.x, g1.z + 0.3f, 0);
    s.run(5);
    CHECK(s.g.save().progress[FORM_EMBERCLAW].xp == before + kFoodXp);
    CHECK(s.g.save().food == 1);
    // Feeding from the Creatures screen: one press, one grub.
    s.g.setMode(Mode::Collection);
    s.g.setCollectionSel(FORM_TIDEFIN - FORM_STONEHORN);
    s.run(3, [](InputState& in, int i) { in.held[BTN_SPECIAL] = i == 0; });
    CHECK(s.g.save().progress[FORM_TIDEFIN].xp == kFoodXp);
    CHECK(s.g.save().food == 0);
    // Grubs come back on the next visit to the region.
    s.g.enterRegion(REGION_GLADE, 0);
    CHECK(!s.g.foodTaken()[0]);
    return ok;
}

TEST(companion_temperaments_change_engagement) {
    bool ok = true;
    // An enemy 8 m from Fenna: an Aggressive Thornling goes for it, a Passive one stays put.
    for (int temper : {int(TEMPER_AGGRESSIVE), int(TEMPER_PASSIVE)}) {
        Sim s;
        s.g.runCommand("god");
        s.g.runCommand("tame " + std::to_string(temper));
        CHECK(s.g.save().tempers.size() == 1 && s.g.save().tempers[0] == temper);
        for (size_t i = 1; i < s.g.enemies().size(); ++i) s.g.enemies()[i].alive = false;
        Enemy& e = s.g.enemies()[0];
        s.place(e.pos.x, e.pos.z + 8.f, 0);
        s.g.companions()[0].pos = s.g.player().pos + Vec3{1, 0, 1};
        s.run(240, [&](InputState&, int) { s.g.enemies()[0].pos = s.g.enemies()[0].home; s.g.enemies()[0].vel = {}; });
        float d = length(s.g.companions()[0].pos - s.g.enemies()[0].pos);
        if (temper == TEMPER_AGGRESSIVE) CHECK(d < 3.f || !s.g.enemies()[0].alive);
        else CHECK(d > 5.f && s.g.enemies()[0].alive);
    }
    return ok;
}

TEST(boss_face_off_intro) {
    bool ok = true;
    Sim s;
    s.s.bossIntros = true;
    Boss& b = s.g.boss();
    s.place(b.pos.x, b.pos.z + 9.f, 0);
    s.run(60, [](InputState& in, int) { in.moveY = 1.f; });
    CHECK(b.awake);
    CHECK(s.g.mode() == Mode::BossIntro);
    Vec3 frozen = s.g.player().pos;
    s.run(20, [](InputState& in, int) { in.moveY = 1.f; });
    CHECK(length(s.g.player().pos - frozen) < 1e-4f);  // nobody moves during the face-off
    Rasterizer r;
    r.resize(160, 120);
    s.g.render(r);
    CHECK(r.trianglesDrawn > 50);
    s.run(200);
    CHECK(s.g.mode() == Mode::Playing);  // ends by itself
    CHECK(s.g.lastMessage().find("Matriarch") != std::string::npos);
    return ok;
}

TEST(prism_golem_armour_and_stun) {
    bool ok = true;
    Sim s;
    s.g.runCommand("giveall");
    s.g.runCommand("god");
    s.g.save().obsidianBroken = true;
    s.g.enterRegion(REGION_CAVERNS, 0);
    Golem& g = s.g.golem();
    CHECK(!g.awake && !g.defeated);
    s.place(-38, -33, 0);
    s.run(5);
    CHECK(g.awake);
    // Fire breath on its armour does nothing.
    float hp = g.hp;
    s.g.transformTo(FORM_EMBERCLAW);
    s.place(g.pos.x, g.pos.z + 2.6f, 0);
    s.run(120, [](InputState& in, int) { in.held[BTN_SPECIAL] = true; });
    CHECK(g.hp == hp);
    // A Quake Slam topples it; then hits land.
    s.g.transformTo(FORM_HEROINE);
    s.place(g.pos.x, g.pos.z + 3.2f, 0);
    s.g.transformTo(FORM_MAGMABACK);
    s.run(30, [](InputState& in, int i) { in.held[BTN_SPECIAL] = i > 1 && i < 4; });
    CHECK(g.stunT > 0);
    s.run(120, [](InputState& in, int i) { in.held[BTN_ATTACK] = (i / 8) % 2 == 0; });
    CHECK(g.hp < hp);
    CHECK(hp - g.hp <= Golem::kStunDamageCap + 1e-3f);  // one topple can't finish it
    CHECK(!g.defeated);
    return ok;
}

TEST(hub_celebrates_returned_heartstones) {
    bool ok = true;
    Sim s;
    CHECK(s.g.heartstoneCount() == 0);
    s.g.save().heartstone = true;
    s.g.enterRegion(REGION_HUB, 0);
    CHECK(s.g.lastMessage().find("Great Tree") != std::string::npos);
    CHECK(s.g.save().heartstonesHome == 1);
    CHECK(s.g.world().treeVigor > 0.2f);
    // Coming back with no new Heartstone does not repeat the celebration.
    s.g.enterRegion(REGION_GLADE, 0);
    s.g.enterRegion(REGION_HUB, 0);
    CHECK(s.g.lastMessage().find("Great Tree") == std::string::npos);
    s.g.save().cavernHeartstone = true;
    s.g.enterRegion(REGION_HUB, 0);
    CHECK(s.g.save().heartstonesHome == 2);
    CHECK(s.g.saveToSlot(7));
    Sim t;
    CHECK(t.g.loadFromSlot(7));
    CHECK(t.g.save().heartstonesHome == 2);
    CHECK(t.g.heartstoneCount() == 2);
    return ok;
}

TEST(companion_orders_follow_attack_hold) {
    bool ok = true;
    // Attack: even a Passive Thornling charges an enemy 12 m away.
    {
        Sim s;
        s.g.runCommand("god");
        s.g.runCommand("tame " + std::to_string(int(TEMPER_PASSIVE)));
        CHECK(s.g.companionOrder() == ORDER_FOLLOW);
        for (size_t i = 1; i < s.g.enemies().size(); ++i) s.g.enemies()[i].alive = false;
        Enemy& e = s.g.enemies()[0];
        s.place(e.pos.x, e.pos.z + 12.f, 0);
        s.g.companions()[0].pos = s.g.player().pos + Vec3{1, 0, 1};
        s.run(4, [](InputState& in, int i) { in.held[BTN_COMMAND] = i < 2; });
        CHECK(s.g.companionOrder() == ORDER_ATTACK);
        s.run(300, [&](InputState&, int) { s.g.enemies()[0].pos = s.g.enemies()[0].home; s.g.enemies()[0].vel = {}; });
        float d = length(s.g.companions()[0].pos - s.g.enemies()[0].pos);
        CHECK(d < 3.f || !s.g.enemies()[0].alive);
    }
    // Hold: the Thornling stays put while Fenna walks away, then Follow brings it back.
    {
        Sim s;
        s.g.runCommand("god");
        s.g.runCommand("tame " + std::to_string(int(TEMPER_BRAVE)));
        for (Enemy& e : s.g.enemies()) e.alive = false;
        Vec3 start = s.g.player().pos;
        s.g.companions()[0].pos = start + Vec3{1, 0, 1};
        s.g.setCompanionOrder(ORDER_HOLD);
        CHECK(s.g.lastMessage().find("Hold") != std::string::npos);
        s.place(start.x + 15.f, start.z, 0);
        s.run(180);
        CHECK(length(s.g.companions()[0].pos - start) < 4.f);
        s.g.setCompanionOrder(ORDER_FOLLOW);
        s.run(240);
        CHECK(length(s.g.companions()[0].pos - s.g.player().pos) < 4.f);
    }
    return ok;
}

TEST(clingtail_moss_climb_tongue_and_grotto) {
    bool ok = true;
    Sim s;
    s.g.runCommand("god");
    s.g.enterRegion(REGION_CAVERNS, 0);
    auto forward = [](InputState& in, int) { in.moveY = 1; };
    // Fenna can't grip the moss on the pillar's east face.
    s.place(28.f, 23.f, kPi / 2);
    s.run(90, forward);
    CHECK(s.g.player().state != PState::Climb);
    CHECK(s.g.lastMessage().find("moss") != std::string::npos);
    // Clingtail scales it, clambers over the top and picks up the mote there.
    s.g.save().unlocked[FORM_CLINGTAIL] = true;
    s.place(28.f, 23.f, kPi / 2);
    CHECK(s.g.transformTo(FORM_CLINGTAIL));
    bool climbed = false;
    float topY = 0;
    s.run(420, [&](InputState& in, int) {
        in.moveY = 1;
        climbed |= s.g.player().state == PState::Climb;
        topY = std::max(topY, s.g.player().pos.y);
    });
    CHECK(climbed);
    CHECK(topY > 6.9f);
    CHECK(s.g.save().motes[REGION_CAVERNS][9]);
    // Tongue Snap pulls in a glowgrub from 5 m away.
    s.place(24.f, 9.f, 0);
    s.run(10, [](InputState& in, int i) { in.held[BTN_SPECIAL] = i < 2; });
    CHECK(s.g.foodTaken()[0]);
    // The grotto's ice melts under Emberclaw's breath and is remembered for the caverns only.
    s.g.transformTo(FORM_HEROINE);
    s.g.save().unlocked[FORM_EMBERCLAW] = true;
    s.place(39.f, 28.6f, kPi);
    CHECK(s.g.transformTo(FORM_EMBERCLAW));
    s.run(300, [](InputState& in, int) { in.held[BTN_SPECIAL] = true; });
    CHECK(s.g.save().cavernIce);
    CHECK(!s.g.save().iceMelted);
    return ok;
}

TEST(springhop_coil_leap_reaches_thunder_perch) {
    bool ok = true;
    Sim s;
    s.g.runCommand("god");
    s.g.enterRegion(REGION_HUB, 0);
    // Springhop waits in a cage on top of the Mossback Spire.
    bool caged = false;
    for (const auto& cs : s.g.world().cageSpots) caged |= cs.second == FORM_SPRINGHOP && cs.first.y > 8.f;
    CHECK(caged);
    const float top = s.g.world().terrainHeight(-8, -14) + 6.3f;
    // A plain jump and Galecrest's glide + gust both fall short of the perch.
    for (Form f : {FORM_HEROINE, FORM_GALECREST}) {
        s.g.save().unlocked[f] = true;
        s.g.transformTo(FORM_HEROINE);
        s.place(-8.f, -10.6f, 0);
        s.g.transformTo(f);
        float peak = 0;
        s.run(120, [&](InputState& in, int i) {
            in.held[BTN_JUMP] = i < 40;
            in.held[BTN_SPECIAL] = i == 30 || i == 31;
            peak = std::max(peak, s.g.player().pos.y);
        });
        CHECK(peak < top);
    }
    // Springhop: a short coil gives a small hop, a full coil clears the perch.
    s.g.save().unlocked[FORM_SPRINGHOP] = true;
    s.g.transformTo(FORM_HEROINE);
    s.place(-8.f, -10.6f, 0);
    CHECK(s.g.transformTo(FORM_SPRINGHOP));
    float peak = 0;
    s.run(90, [&](InputState& in, int i) {
        in.held[BTN_SPECIAL] = i < 6;
        peak = std::max(peak, s.g.player().pos.y);
    });
    CHECK(peak > s.g.player().pos.y + 0.3f || peak < top);
    CHECK(peak < top);
    s.place(-8.f, -10.6f, 0);
    peak = 0;
    bool landedOnTop = false;
    s.run(200, [&](InputState& in, int i) {
        in.held[BTN_SPECIAL] = i < 45;                // full coil, then release
        in.moveY = (i > 72 && i < 110) ? 1.f : 0.f;  // drift forward onto the perch near the apex
        landedOnTop |= s.g.player().onGround && s.g.player().pos.y > top - 0.1f;
        peak = std::max(peak, s.g.player().pos.y);
    });
    std::printf("    springhop peak %.2f (perch top %.2f)\n", peak, top);
    CHECK(landedOnTop);
    CHECK(s.g.save().motes[REGION_HUB].back());
    return ok;
}

TEST(lock_on_circle_strafe) {
    bool ok = true;
    Sim s;
    s.g.runCommand("god");
    for (size_t i = 1; i < s.g.enemies().size(); ++i) s.g.enemies()[i].alive = false;
    Enemy& e = s.g.enemies()[0];
    e.hp = 1000;
    s.place(e.pos.x, e.pos.z + 6.f, 0);
    auto hold = [&]() { s.g.enemies()[0].pos = s.g.enemies()[0].home; s.g.enemies()[0].vel = {}; };
    s.run(4, [&](InputState& in, int i) { in.held[BTN_LOCK] = i < 2; hold(); });
    Vec3 c = s.g.enemies()[0].pos;
    Vec3 start = s.g.player().pos - c;
    float startAng = std::atan2(start.x, start.z);
    float minR = 100, maxR = 0, worstFacing = 0;
    s.run(150, [&](InputState& in, int i) {
        in.moveX = 1;
        hold();
        Vec3 d = s.g.player().pos - c;
        float r = std::sqrt(d.x * d.x + d.z * d.z);
        minR = std::min(minR, r);
        maxR = std::max(maxR, r);
        if (i > 20) {
            Vec3 toE = c - s.g.player().pos;
            worstFacing = std::max(worstFacing, std::fabs(wrapAngle(std::atan2(-toE.x, -toE.z) - s.g.player().yaw)));
        }
    });
    Vec3 end = s.g.player().pos - c;
    float swept = std::fabs(wrapAngle(std::atan2(end.x, end.z) - startAng));
    std::printf("    strafe: swept %.2f rad, radius %.2f..%.2f, worst facing %.2f\n", swept, minR, maxR, worstFacing);
    CHECK(swept > 1.0f);              // travelled a good arc round the target
    CHECK(minR > 4.f && maxR < 8.f);  // without spiralling in or out
    CHECK(worstFacing < 0.35f);       // and kept facing it
    return ok;
}

// Fight Mirefang the intended way: let a head slam down, then burn it with Emberclaw.
static bool fightMirefang(Sim& s, int maxFrames) {
    Hydra& hy = s.g.hydra();
    int frames = 0;
    while (!hy.defeated && frames < maxFrames) {
        int slam = -1;
        for (int i = 0; i < 3; ++i)
            if (hy.heads[i].st == HydraHead::Slam && hy.heads[i].t < 0.5f) slam = i;
        if (slam < 0) {
            s.run(1);
            ++frames;
            continue;
        }
        Vec3 out = hy.heads[slam].slamAt - s.g.hydraHeadBase(slam);
        out.y = 0;
        out = out / std::max(0.01f, length(out));
        Vec3 at = hy.heads[slam].slamAt + out * 2.4f;
        s.g.transformTo(FORM_HEROINE);
        s.place(at.x, at.z, std::atan2(out.x, out.z));
        s.g.transformTo(FORM_EMBERCLAW);
        s.run(150, [](InputState& in, int) { in.held[BTN_SPECIAL] = true; });
        frames += 150;
        s.g.player().energy = 100;
        // step back toward the shore so the next head has someone to lunge at
        s.g.transformTo(FORM_HEROINE);
        s.place(20.5f, -1.f, -kPi / 2);
    }
    return hy.defeated;
}

TEST(mirefang_hydra_slam_and_burn) {
    bool ok = true;
    Sim s;
    s.g.runCommand("god");
    s.g.save().cavernHeartstone = true;
    s.g.enterRegion(REGION_RUINS, 0);
    for (Enemy& e : s.g.enemies()) e.alive = false;
    s.g.save().unlocked[FORM_EMBERCLAW] = true;
    Hydra& hy = s.g.hydra();
    CHECK(!hy.awake && !hy.defeated);
    s.place(20.5f, -1.f, -kPi / 2);  // on the cistern's west shore, facing it
    s.run(30);
    CHECK(hy.awake);
    // Raised heads shrug off fire.
    float before = hy.heads[0].hp;
    CHECK(s.g.hitHydra(s.g.hydraHeadPos(0), 1.f, Element::Fire, 5.f));
    CHECK(hy.heads[0].hp == before);
    // A head lunges where Fenna stands.
    bool slammed = false;
    s.run(300, [&](InputState&, int) { for (auto& h : hy.heads) slammed |= h.st == HydraHead::Slam; });
    CHECK(slammed);
    // One slam can't finish a head; two can.
    CHECK(fightMirefang(s, 60 * 120));
    CHECK(s.g.save().hydraDefeated);
    bool sealed = false;
    for (const Box& b : s.g.world().boxes) sealed |= b.kind == BoxKind::Rune && b.alive;
    CHECK(sealed);  // the braziers still have to be lit
    return ok;
}

TEST(mossgate_ruins_chain) {
    bool ok = true;
    Sim s;
    s.g.runCommand("god");
    // The hub's north gate stays dark until the Crystal Heartstone is home.
    s.g.enterRegion(REGION_HUB, 0);
    s.place(0, -21.5f, 0);
    walk(s, 60);
    CHECK(s.g.region() == REGION_HUB);
    s.g.save().heartstone = s.g.save().cavernHeartstone = true;
    s.place(0, -21.5f, 0);
    s.run(130);  // the locked gate's 2 s cooldown
    walk(s, 90);
    CHECK(s.g.region() == REGION_RUINS);
    CHECK(s.g.world().braziers.size() == 3);
    for (Enemy& e : s.g.enemies()) e.alive = false;
    for (int f : {FORM_EMBERCLAW, FORM_CLINGTAIL, FORM_SPRINGHOP}) s.g.save().unlocked[f] = true;
    auto breathe = [&](int frames) { s.run(frames, [](InputState& in, int) { in.held[BTN_SPECIAL] = true; }); };
    auto become = [&](Form f) { s.g.transformTo(FORM_HEROINE); return s.g.transformTo(f); };
    // 1. Courtyard brazier: Emberclaw's breath.
    s.place(-6, 32.6f, 0);
    CHECK(become(FORM_EMBERCLAW));
    breathe(90);
    CHECK(s.g.save().ruinsBraziers == 1);
    // 2. Long Wall brazier: Clingtail climbs the moss, then Emberclaw lights it from the wall top.
    s.place(32, 28.5f, 0);
    CHECK(become(FORM_CLINGTAIL));
    bool climbed = false, done = false;
    s.run(300, [&](InputState& in, int) {
        bool c = s.g.player().state == PState::Climb;
        if (climbed && !c) done = true;
        climbed |= c;
        in.moveY = done ? 0.f : 1.f;
    });
    s.run(20);
    CHECK(climbed && s.g.player().pos.y > 6.8f);
    CHECK(become(FORM_EMBERCLAW));
    s.g.player().yaw = -kPi / 2;  // face east along the wall
    s.g.setCameraYaw(-kPi / 2);
    breathe(90);
    CHECK(s.g.save().ruinsBraziers == 3);
    // 3. Terrace brazier: Springhop's Coil Leap up the 6.5 m step, then fire.
    s.place(-14, -20.2f, 0);
    CHECK(become(FORM_SPRINGHOP));
    s.run(200, [&](InputState& in, int i) {
        in.held[BTN_SPECIAL] = i < 45;
        in.moveY = (i > 66 && i < 140) ? 1.f : 0.f;
    });
    std::printf("    terrace leap ended at z %.2f y %.2f\n", s.g.player().pos.z, s.g.player().pos.y);
    CHECK(s.g.player().pos.y > 6.5f);
    CHECK(become(FORM_EMBERCLAW));
    s.g.player().yaw = 0;
    breathe(90);
    CHECK(s.g.save().ruinsBraziers == Game::kAllBraziers);
    bool sealed = false;
    for (const Box& b : s.g.world().boxes) sealed |= b.kind == BoxKind::Rune && b.alive;
    CHECK(sealed);  // Mirefang's curse still holds the seal
    s.g.transformTo(FORM_HEROINE);
    s.place(20.5f, -1.f, -kPi / 2);
    s.run(30);
    CHECK(fightMirefang(s, 60 * 120));
    sealed = false;
    for (const Box& b : s.g.world().boxes) sealed |= b.kind == BoxKind::Rune && b.alive;
    CHECK(!sealed);
    // 4. Into the sanctum for the Amber Heartstone.
    s.g.transformTo(FORM_HEROINE);
    s.place(0, -26, 0);
    walk(s, 150);
    CHECK(s.g.save().ruinsHeartstone);
    CHECK(s.g.heartstoneCount() == 3);
    CHECK(s.g.saveToSlot(6));
    Sim t;
    CHECK(t.g.loadFromSlot(6));
    CHECK(t.g.region() == REGION_RUINS && t.g.save().ruinsHeartstone && t.g.save().ruinsBraziers == Game::kAllBraziers);
    sealed = false;
    for (const Box& b : t.g.world().boxes) sealed |= b.kind == BoxKind::Rune && b.alive;
    CHECK(!sealed);
    return ok;
}

TEST(lumisprite_reveals_phantom_steps) {
    bool ok = true;
    Sim s;
    s.g.runCommand("god");
    s.g.enterRegion(REGION_CAVERNS, 0);
    for (Enemy& e : s.g.enemies()) e.alive = false;
    std::vector<Box> steps;
    for (const Box& b : s.g.world().boxes)
        if (b.kind == BoxKind::Phantom) steps.push_back(b);
    CHECK(steps.size() == 6);
    if (steps.size() != 6) return ok;
    // As Fenna the steps are not there: she stands on the cave floor beneath the first one.
    Vec3 c0 = (steps[0].mn + steps[0].mx) * 0.5f;
    CHECK(s.g.world().groundHeight(c0.x, c0.z, 50.f, 0.45f) < steps[0].mx.y - 0.5f);
    // Lumisprite's glow makes them solid; it climbs them jump by jump onto the Lumen Alcove.
    s.g.save().unlocked[FORM_LUMISPRITE] = true;
    CHECK(s.g.transformTo(FORM_LUMISPRITE));
    CHECK(s.g.world().groundHeight(c0.x, c0.z, 50.f, 0.45f) > steps[0].mx.y - 0.05f);
    const float west = kPi / 2;  // facing -X
    // Run west and jump, letting go of forward when nearly over the target's centre.
    auto hop = [&](float targetX) {
        s.run(80, [&](InputState& in, int i) {
            in.moveY = s.g.player().pos.x - targetX > 1.0f ? 1.f : 0.f;
            in.held[BTN_JUMP] = i >= 8 && i < 35;
        });
    };
    s.place(steps[0].mx.x + 1.6f, -17.f, west);
    for (size_t k = 0; k < steps.size(); ++k) {
        hop((steps[k].mn.x + steps[k].mx.x) * 0.5f);
        const Vec3& pp = s.g.player().pos;
        bool on = pp.y > steps[k].mx.y - 0.05f && pp.x > steps[k].mn.x - 0.3f && pp.x < steps[k].mx.x + 0.3f;
        if (!on) std::printf("    step %zu: player at x %.2f y %.2f (top %.2f)\n", k, pp.x, pp.y, steps[k].mx.y);
        CHECK(on);
        if (!on) return ok;
        s.place(steps[k].mx.x - 0.4f, -17.f, west);  // settle at the step's east edge for the next run-up
    }
    hop(-44.5f);
    CHECK(s.g.player().pos.y > 9.9f);  // on top of the alcove pillar
    s.run(60, [](InputState& in, int) { in.moveX = -0.6f; });
    int n = int(s.g.save().motes[REGION_CAVERNS].size());
    CHECK(s.g.save().motes[REGION_CAVERNS][n - 2] || s.g.save().motes[REGION_CAVERNS][n - 1]);
    // Changing form on a step drops you straight through it.
    s.place(steps[2].mx.x - 1.0f, -17.f, west);
    s.g.transformTo(FORM_HEROINE);
    s.run(60);
    CHECK(s.g.player().pos.y < steps[2].mx.y - 1.f);
    return ok;
}

TEST(magmaback_stage2_magma_bomb) {
    bool ok = true;
    Sim s;
    s.g.runCommand("god");
    s.g.enterRegion(REGION_CAVERNS, 0);
    for (Enemy& e : s.g.enemies()) e.alive = false;
    s.g.save().unlocked[FORM_MAGMABACK] = true;
    auto dodge = [&]() { s.run(4, [](InputState& in, int i) { in.held[BTN_DODGE] = i < 2; }); };
    // Below stage 2 the Dodge button still rolls; no bomb.
    s.place(38, -11.5f, 0);
    CHECK(s.g.transformTo(FORM_MAGMABACK));
    dodge();
    CHECK(s.g.bombCount() == 0);
    // At stage 2 it lays a Magma Bomb that blasts the cracked gallery wall.
    s.g.save().progress[FORM_MAGMABACK].xp = CreatureProgress::xpForLevel(6);
    CHECK(s.g.save().progress[FORM_MAGMABACK].stage() == 2);
    s.place(38, -12.6f, kPi);  // back to the wall, so the bomb drops against it
    dodge();
    CHECK(s.g.bombCount() == 1);
    CHECK(!s.g.save().cavernWall);
    s.run(150);
    CHECK(s.g.bombCount() == 0);
    CHECK(s.g.save().cavernWall);
    return ok;
}

TEST(frostfall_frostmaw_freezes_a_path) {
    bool ok = true;
    Sim s;
    s.g.runCommand("god");
    // The hub's west gate stays dark until the Amber Heartstone is home.
    s.g.enterRegion(REGION_HUB, 0);
    s.place(-21.5f, 0, kPi / 2);
    walk(s, 60);
    CHECK(s.g.region() == REGION_HUB);
    s.g.save().heartstone = s.g.save().cavernHeartstone = s.g.save().ruinsHeartstone = true;
    s.place(-21.5f, 0, kPi / 2);
    s.run(130);
    walk(s, 90);
    CHECK(s.g.region() == REGION_FROSTFALL);
    for (Enemy& e : s.g.enemies()) e.alive = false;
    // The lake is too cold for anyone to swim.
    s.place(0, -2.f, 0);
    walk(s, 120);
    CHECK(s.g.player().state != PState::Swim);
    CHECK(s.g.lastMessage().find("cold") != std::string::npos);
    // Frostmaw breathes a walkway of floes out to the shrine island.
    s.g.save().unlocked[FORM_FROSTMAW] = true;
    s.place(0, -2.5f, 0);
    CHECK(s.g.transformTo(FORM_FROSTMAW));
    for (int k = 0; k < 30 && s.g.player().pos.z > -18.8f; ++k) {
        s.run(40, [](InputState& in, int) { in.held[BTN_SPECIAL] = true; });
        s.run(24, [](InputState& in, int) { in.moveY = 0.5f; });
    }
    int floes = 0;
    for (const Box& b : s.g.world().boxes) floes += b.kind == BoxKind::Floe;
    std::printf("    frostmaw reached z %.2f with %d floes\n", s.g.player().pos.z, floes);
    CHECK(floes >= 4);
    CHECK(s.g.player().pos.z < -18.f);
    s.g.transformTo(FORM_HEROINE);
    walk(s, 40);
    CHECK(!s.g.save().frostHeartstone);  // sealed while Hailmother lives (her fight has its own test)
    s.g.save().hailDefeated = true;
    walk(s, 90);
    CHECK(s.g.save().frostHeartstone);
    CHECK(s.g.heartstoneCount() == 4);
    return ok;
}

TEST(hailmother_melt_and_strike) {
    bool ok = true;
    Sim s;
    s.g.runCommand("god");
    s.g.save().heartstone = s.g.save().cavernHeartstone = s.g.save().ruinsHeartstone = true;
    s.g.enterRegion(REGION_FROSTFALL, 0);
    for (Enemy& e : s.g.enemies()) e.alive = false;
    s.g.save().unlocked[FORM_EMBERCLAW] = true;
    Hailmother& c = s.g.hailmother();
    CHECK(!c.awake && !c.defeated);
    s.place(0, 18.f, 0);  // walk up the shore toward her
    s.run(40, [](InputState& in, int) { in.moveY = 1.f; });
    s.run(10);
    CHECK(c.awake);
    s.run(400);  // let the boss intro play out
    // Ordinary blows bounce off the shell.
    float hp0 = c.hp;
    CHECK(s.g.hitHailmother(c.pos + Vec3{0, 1, 0}, 1.f, Element::Magic, 3.f));
    CHECK(c.hp == hp0 && c.armour == 1.f);
    int rounds = 0, exposures = 0;
    bool sawHail = false;
    while (!c.defeated && rounds < 20) {
        ++rounds;
        Vec3 f{std::sin(c.yaw), 0, std::cos(c.yaw)};  // stand in front of her face
        Vec3 at = c.pos - f * 3.6f;
        s.g.transformTo(FORM_HEROINE);
        s.place(at.x, at.z, std::atan2(at.x - c.pos.x, at.z - c.pos.z));
        s.g.transformTo(FORM_EMBERCLAW);
        for (int k = 0; k < 180 && !c.defeated; ++k) {
            s.run(1, [](InputState& in, int) { in.held[BTN_SPECIAL] = true; });
            if (c.exposedT > 0 && k > 0) ++exposures;
            sawHail |= !c.hail.empty();
        }
        s.g.player().energy = 100;
    }
    std::printf("    hailmother fell after %d rounds (%d exposed frames)\n", rounds, exposures);
    CHECK(c.defeated);
    CHECK(exposures > 0);
    CHECK(sawHail);
    CHECK(s.g.save().hailDefeated);
    // The lattice over the Frost Heartstone is gone; a fresh visit keeps her beaten.
    s.g.enterRegion(REGION_FROSTFALL, 0);
    CHECK(s.g.hailmother().defeated);
    return ok;
}

// Steer toward a point on the XZ plane with the camera held facing -Z.
static void steer(Sim& s, InputState& in, float x, float z, float slow = 0.6f) {
    s.g.setCameraYaw(0);
    Vec3 d{x - s.g.player().pos.x, 0, z - s.g.player().pos.z};
    float l = length(d);
    if (l < 0.25f) return;
    float k = std::min(1.f, l / slow);
    in.moveX = d.x / l * k;
    in.moveY = -d.z / l * k;
}

TEST(pyrowing_flaps_and_ember_dive) {
    bool ok = true;
    Sim s;
    s.g.runCommand("god");
    s.g.save().frostHeartstone = true;
    s.g.enterRegion(REGION_HIGHLANDS, 0);
    for (Enemy& e : s.g.enemies()) e.alive = false;
    s.g.save().unlocked[FORM_PYROWING] = true;
    s.place(0, 32, 0);
    CHECK(s.g.transformTo(FORM_PYROWING));
    s.run(5);
    // Jump, then three more taps in the air: only two wing beats are allowed per flight.
    float y0 = s.g.player().pos.y, peak = y0;
    int flaps = 0;
    s.run(120, [&](InputState& in, int i) {
        in.held[BTN_JUMP] = (i < 15) || (i >= 30 && i < 32) || (i >= 50 && i < 52) || (i >= 70 && i < 72);
        peak = std::max(peak, s.g.player().pos.y);
        flaps = std::max(flaps, s.g.player().flaps);
    });
    std::printf("    pyrowing peak gain %.2f m with %d flaps\n", peak - y0, flaps);
    CHECK(flaps == 2);
    CHECK(peak - y0 > 3.5f && peak - y0 < 5.f);  // well short of the Ember Mesa from the Cinder Stack
    s.run(60);
    CHECK(s.g.player().onGround && s.g.player().flaps == 0);
    // Ember Dive: plunge from the air and burst into flame on landing.
    Enemy& e = s.g.enemies()[0];
    e.alive = true;
    e.hp = 10;
    e.pos = e.home = s.g.player().pos + Vec3{0, 0, -2.5f};
    float hp0 = e.hp;
    bool dived = false;
    s.run(60, [&](InputState& in, int i) {
        in.held[BTN_JUMP] = i < 2;
        in.held[BTN_SPECIAL] = i == 18;
        dived |= s.g.player().emberDive && s.g.player().vel.y < -15.f;
    });
    CHECK(dived);
    CHECK(!s.g.player().emberDive && s.g.player().onGround);
    CHECK(e.hp < hp0);
    // On the ground K only explains itself.
    s.run(2, [](InputState& in, int) { in.held[BTN_SPECIAL] = true; });
    CHECK(s.g.lastMessage().find("Ember Dive") != std::string::npos);
    return ok;
}

TEST(molten_highlands_updraft_chain) {
    bool ok = true;
    Sim s;
    s.g.runCommand("god");
    // The hub's south-east gate stays dark until the Frost Heartstone is home.
    s.g.enterRegion(REGION_HUB, 0);
    const float toGate = -3.f * kPi / 4.f;
    s.place(15.5f, 15.5f, toGate);
    walk(s, 60);
    CHECK(s.g.region() == REGION_HUB);
    s.g.save().heartstone = s.g.save().cavernHeartstone = s.g.save().ruinsHeartstone = s.g.save().frostHeartstone = true;
    s.place(15.5f, 15.5f, toGate);
    s.run(130);
    walk(s, 90);
    CHECK(s.g.region() == REGION_HIGHLANDS);
    if (s.g.region() != REGION_HIGHLANDS) return ok;
    for (Enemy& e : s.g.enemies()) e.alive = false;
    CHECK(s.g.world().updrafts.size() == 2 && s.g.world().updrafts[0].active && !s.g.world().updrafts[1].active);
    // Lava sends anyone back to solid ground; frost just hisses away on it.
    s.place(10, 1.f, 0);
    walk(s, 120);
    CHECK(s.g.lastMessage().find("lava") != std::string::npos);
    CHECK(s.g.player().pos.z > -3.f);
    s.g.save().unlocked[FORM_FROSTMAW] = true;
    s.place(10, -1.5f, 0);
    CHECK(s.g.transformTo(FORM_FROSTMAW));
    s.run(60, [](InputState& in, int) { in.held[BTN_SPECIAL] = true; });
    int floes = 0;
    for (const Box& b : s.g.world().boxes) floes += b.kind == BoxKind::Floe;
    CHECK(floes == 0);
    s.g.transformTo(FORM_HEROINE);
    // Pyrowing's Fire Dart seeks the beacon braziers out over the lava.
    s.g.save().unlocked[FORM_PYROWING] = true;
    auto shoot = [&](float x) {
        s.g.transformTo(FORM_HEROINE);
        s.place(x + 1.5f, -1.f, 0);
        s.g.transformTo(FORM_PYROWING);
        s.run(60, [](InputState& in, int i) { in.held[BTN_ATTACK] = i % 20 < 2; });
    };
    shoot(-18.f);
    CHECK(s.g.save().highlandBeacons == 1);
    CHECK(!s.g.world().updrafts[1].active);
    shoot(18.f);
    CHECK(s.g.save().highlandBeacons == 3);
    CHECK(s.g.world().updrafts[1].active);
    // Ride the Ember Vent up out of the lava...
    const Updraft a = s.g.world().updrafts[0], b = s.g.world().updrafts[1];
    s.g.transformTo(FORM_HEROINE);
    s.place(a.base.x, -1.5f, 0);
    s.g.transformTo(FORM_PYROWING);
    float peak = 0;
    s.run(240, [&](InputState& in, int i) {
        steer(s, in, a.base.x, a.base.z, 0.3f);
        in.held[BTN_JUMP] = i >= 4;
        peak = std::max(peak, s.g.player().pos.y);
    });
    std::printf("    ember vent lifted pyrowing to %.2f m\n", peak);
    CHECK(peak > 9.f);
    // ...glide onto the Cinder Stack...
    s.run(300, [&](InputState& in, int) {
        steer(s, in, 0, -16);
        in.held[BTN_JUMP] = !s.g.player().onGround;
    });
    std::printf("    pyrowing landed at (%.2f, %.2f, %.2f)\n", s.g.player().pos.x, s.g.player().pos.y, s.g.player().pos.z);
    CHECK(s.g.player().pos.y > 5.9f);
    // ...take off into the Great Vent and ride it high above the mesa's rim...
    peak = 0;
    s.run(360, [&](InputState& in, int) {
        steer(s, in, b.base.x, b.base.z, 0.3f);
        in.held[BTN_JUMP] = true;
        peak = std::max(peak, s.g.player().pos.y);
    });
    std::printf("    great vent lifted pyrowing to %.2f m\n", peak);
    CHECK(peak > 13.f);
    // ...and glide north to the shrine. The Cinder Wyrm's heat seals the Ember Heartstone
    // (its fight has its own test).
    s.run(500, [&](InputState& in, int) {
        steer(s, in, 0, -42);
        in.held[BTN_JUMP] = !s.g.player().onGround;
    });
    CHECK(!s.g.save().emberHeartstone);
    CHECK(s.g.wyrm().awake);
    s.g.save().wyrmDefeated = true;
    s.run(60, [&](InputState& in, int) { steer(s, in, 0, -42); });
    CHECK(s.g.save().emberHeartstone);
    CHECK(s.g.heartstoneCount() == 5);
    CHECK(s.g.saveToSlot(6));
    Sim t;
    CHECK(t.g.loadFromSlot(6));
    CHECK(t.g.save().emberHeartstone && t.g.save().highlandBeacons == 3);
    CHECK(t.g.region() != REGION_HIGHLANDS || t.g.world().updrafts[1].active);
    return ok;
}

TEST(burrowfang_tunnels_under_stockade) {
    bool ok = true;
    Sim s;
    s.g.runCommand("god");
    s.g.save().frostHeartstone = true;
    s.g.enterRegion(REGION_HIGHLANDS, 0);
    for (Enemy& e : s.g.enemies()) e.alive = false;
    // Fenna can't get into Ash Hollow: the stakes are too tall and there is no gate.
    s.place(34, 14, kPi);
    s.run(90, [&](InputState& in, int) { steer(s, in, 34, 22); });
    CHECK(s.g.player().pos.z < 16.7f);
    CHECK(s.g.lastMessage().find("stockade") != std::string::npos);
    // Burrowfang digs in and tunnels underneath.
    s.g.save().unlocked[FORM_BURROWFANG] = true;
    s.place(34, 14, kPi);
    CHECK(s.g.transformTo(FORM_BURROWFANG));
    s.run(4, [](InputState& in, int i) { in.held[BTN_SPECIAL] = i < 2; });
    CHECK(s.g.player().burrowed);
    CHECK(!s.g.transformTo(FORM_HEROINE));  // must surface first
    s.run(70, [&](InputState& in, int) { steer(s, in, 34, 17.0f); });
    // Right under the stakes there's no room to come up.
    s.run(4, [](InputState& in, int i) { in.held[BTN_SPECIAL] = i < 2; });
    CHECK(s.g.player().burrowed);
    int food0 = s.g.save().food;
    s.run(120, [&](InputState& in, int) { steer(s, in, 35.5f, 23.5f, 0.3f); });
    CHECK(s.g.player().pos.z > 17.3f && s.g.player().pos.z < 26.7f);
    s.run(4, [](InputState& in, int i) { in.held[BTN_SPECIAL] = i < 2; });
    CHECK(!s.g.player().burrowed);
    CHECK(s.g.save().dug[REGION_HIGHLANDS] & 1);  // popped up on the dig spot and dug it
    CHECK(s.g.save().food == food0 + 1);
    s.run(60);
    s.run(90, [&](InputState& in, int) { steer(s, in, 33, 21, 0.2f); });
    int n = int(s.g.save().motes[REGION_HIGHLANDS].size());
    CHECK(n == 11 && s.g.save().motes[REGION_HIGHLANDS][n - 1]);
    // ...and tunnels back out again.
    s.run(4, [](InputState& in, int i) { in.held[BTN_SPECIAL] = i < 2; });
    CHECK(s.g.player().burrowed);
    s.run(200, [&](InputState& in, int) { steer(s, in, 34, 13); });
    s.run(4, [](InputState& in, int i) { in.held[BTN_SPECIAL] = i < 2; });
    s.run(60);
    CHECK(!s.g.player().burrowed && s.g.player().pos.z < 16.f);
    // Dug spots stay dug.
    CHECK(s.g.saveToSlot(6));
    Sim t;
    CHECK(t.g.loadFromSlot(6));
    CHECK(t.g.save().dug[REGION_HIGHLANDS] & 1);
    return ok;
}

TEST(clockspire_keep_rods_and_dynamos) {
    bool ok = true;
    Sim s;
    s.g.runCommand("god");
    // The hub's north-west gate stays dark until the Ember Heartstone is home.
    s.g.enterRegion(REGION_HUB, 0);
    const float toGate = kPi / 4.f;
    s.place(-15.5f, -15.5f, toGate);
    walk(s, 60);
    CHECK(s.g.region() == REGION_HUB);
    SaveData& sv = s.g.save();
    sv.heartstone = sv.cavernHeartstone = sv.ruinsHeartstone = sv.frostHeartstone = sv.emberHeartstone = true;
    s.place(-15.5f, -15.5f, toGate);
    s.run(130);
    walk(s, 90);
    CHECK(s.g.region() == REGION_KEEP);
    if (s.g.region() != REGION_KEEP) return ok;
    for (Enemy& e : s.g.enemies()) e.alive = false;
    const World& w = s.g.world();
    CHECK(w.rods.size() == 7 && w.liftBox >= 0);
    // Stormtail's cage sits inside the gateless Old Stable stockade.
    CHECK(s.g.cages().size() == 1 && s.g.cages()[0].pos.x > -34.f && s.g.cages()[0].pos.x < -26.f);
    // Fenna can't get up the rampart.
    s.place(0, 0, 0);
    walk(s, 150);
    CHECK(s.g.player().pos.y < 3.f);
    // Stormtail bolts rod to rod up the rampart and charges the Lift Dynamo.
    sv.unlocked[FORM_STORMTAIL] = true;
    s.place(0, 0, 0);
    CHECK(s.g.transformTo(FORM_STORMTAIL));
    auto bolt = [&]() {
        s.g.player().energy = 100;
        s.run(50, [](InputState& in, int i) { in.held[BTN_SPECIAL] = i < 2; });
    };
    for (int k = 0; k < 4; ++k) {
        bolt();
        if (s.g.player().perchRod != k) std::printf("    bolt %d: perched on %d at (%.1f, %.1f, %.1f)\n", k, s.g.player().perchRod,
                                                    s.g.player().pos.x, s.g.player().pos.y, s.g.player().pos.z);
        CHECK(s.g.player().perchRod == k);
    }
    CHECK(sv.keepDynamos == 1);
    bool gate = false;
    for (const Box& b : w.boxes) gate |= b.kind == BoxKind::Gate && b.alive;
    CHECK(gate);
    s.run(60, [](InputState& in, int i) { in.held[BTN_JUMP] = i < 2; });
    CHECK(s.g.player().perchRod < 0 && s.g.player().pos.y > 8.5f);
    // The Gear Lift now carries anyone between the courtyard and the rampart.
    float liftMax = 0;
    s.run(600, [&](InputState&, int) { liftMax = std::max(liftMax, w.boxes[w.liftBox].mx.y); });
    CHECK(liftMax > 9.f);
    // Up the Clock Spire to the Gate Dynamo.
    s.g.transformTo(FORM_HEROINE);
    s.place(-7, -22.5f, 0);
    s.g.transformTo(FORM_STORMTAIL);
    for (int k = 4; k < 7; ++k) {
        bolt();
        CHECK(s.g.player().perchRod == k);
    }
    CHECK(sv.keepDynamos == 3);
    gate = false;
    for (const Box& b : w.boxes) gate |= b.kind == BoxKind::Gate && b.alive;
    CHECK(!gate);
    s.run(60, [](InputState& in, int i) { in.held[BTN_JUMP] = i < 2; });
    CHECK(s.g.player().pos.y > 21.f);  // on top of the spire
    // Through the open gate. The Seneschal wakes and its lock holds the Heartstone
    // (its fight has its own test).
    s.g.transformTo(FORM_HEROINE);
    s.place(16, -30, 0);
    walk(s, 150);
    CHECK(!sv.gearHeartstone);
    CHECK(s.g.seneschal().awake);
    sv.seneschalDefeated = true;
    s.place(16, -38, 0);
    walk(s, 60);
    CHECK(sv.gearHeartstone);
    CHECK(s.g.heartstoneCount() == 6);
    CHECK(s.g.saveToSlot(6));
    Sim t;
    CHECK(t.g.loadFromSlot(6));
    CHECK(t.g.save().keepDynamos == 3 && t.g.save().gearHeartstone);
    gate = false;
    for (const Box& b : t.g.world().boxes) gate |= b.kind == BoxKind::Gate && b.alive;
    CHECK(!gate);
    return ok;
}

TEST(gear_lift_carries_fenna) {
    bool ok = true;
    Sim s;
    s.g.runCommand("god");
    s.g.save().keepDynamos = 1;
    s.g.enterRegion(REGION_KEEP, 0);
    for (Enemy& e : s.g.enemies()) e.alive = false;
    const World& w = s.g.world();
    s.place(14, -20.5f, 0);
    float top = 0;
    s.run(420, [&](InputState&, int) { top = std::max(top, s.g.player().pos.y); });
    std::printf("    gear lift carried fenna to %.2f m\n", top);
    CHECK(top > 9.f);
    // Step off at the top onto the rampart.
    for (int i = 0; i < 900 && w.boxes[w.liftBox].mx.y < 9.1f; ++i) s.run(1);
    s.run(60, [](InputState& in, int) { in.moveY = 1.f; });
    CHECK(s.g.player().pos.y > 8.5f && s.g.player().pos.z < -22.5f);
    return ok;
}

TEST(tidewell_sanctum_plates_and_undertow) {
    bool ok = true;
    Sim s;
    s.g.runCommand("god");
    SaveData& sv = s.g.save();
    sv.gloomeelDefeated = true;  // the basin boss has its own test
    // The hub's north-east gate stays dark until the Clockwork Heartstone is home.
    s.g.enterRegion(REGION_HUB, 0);
    const float toGate = std::atan2(-5.4f, -1.1f);
    s.place(13, -19.5f, toGate);
    walk(s, 60);
    CHECK(s.g.region() == REGION_HUB);
    sv.heartstone = sv.cavernHeartstone = sv.ruinsHeartstone = sv.frostHeartstone = sv.emberHeartstone = sv.gearHeartstone = true;
    s.place(13, -19.5f, toGate);
    s.run(130);
    walk(s, 90);
    CHECK(s.g.region() == REGION_SANCTUM);
    if (s.g.region() != REGION_SANCTUM) return ok;
    for (Enemy& e : s.g.enemies()) e.alive = false;
    const World& w = s.g.world();
    CHECK(w.plates.size() == 3 && w.currents.size() == 1);
    CHECK(s.g.cages().size() == 1 && s.g.cages()[0].pos.y < -4.f);  // Abysshell's cage lies on the bed
    // Tidefin dives to the cage and bubbles it open.
    sv.unlocked[FORM_TIDEFIN] = true;
    s.place(-12, 30, 0);
    CHECK(s.g.transformTo(FORM_TIDEFIN));
    Player& p = s.g.player();
    p.pos = {-12, s.g.cages()[0].pos.y + 1.0f, 15.5f};
    p.state = PState::Dive;
    p.yaw = 0;
    s.run(240, [](InputState& in, int i) {
        in.held[BTN_ATTACK] = i % 16 < 2;
        in.held[BTN_SPECIAL] = i % 4 == 0;  // keep pressing down against the buoyancy
    });
    CHECK(sv.unlocked[FORM_ABYSSHELL]);
    // Tidefin is too light for a plate...
    s.run(400);  // let the rescue message clear
    p.pos = w.plates[0] + Vec3{0, 0.2f, 0};
    p.state = PState::Dive;
    s.run(3, [](InputState& in, int) { in.held[BTN_SPECIAL] = true; });
    CHECK(sv.sanctumPlates == 0);
    CHECK(s.g.lastMessage().find("too light") != std::string::npos);
    // ...and the undertow throws it straight back out of the channel.
    p.pos = {28, s.g.world().waterLevel() - 0.7f, -14};
    p.state = PState::Swim;
    s.run(120, [&](InputState& in, int) { steer(s, in, 39, -14); });
    std::printf("    tidefin in the undertow ended at x %.2f\n", p.pos.x);
    CHECK(p.pos.x < 26.f);
    // Abysshell walks the bed and presses all three plates.
    s.place(10, 22, 0);
    s.g.transformTo(FORM_HEROINE);
    s.place(10, 22, 0);
    CHECK(s.g.transformTo(FORM_ABYSSHELL));
    float lowest = 100;
    bool swam = false;
    auto trek = [&](float x, float z, int frames) {
        s.run(frames, [&](InputState& in, int) {
            steer(s, in, x, z, 0.3f);
            lowest = std::min(lowest, p.pos.y);
            swam |= p.state == PState::Swim;
        });
    };
    trek(12, -2, 900);
    CHECK(sv.sanctumPlates & 1);
    CHECK(lowest < -4.f && !swam);
    trek(-24, -14, 1200);
    CHECK(sv.sanctumPlates & 2);
    bool gate = false;
    for (const Box& b : w.boxes) gate |= b.kind == BoxKind::Gate && b.alive;
    CHECK(gate);
    trek(20, -14, 1200);
    trek(37.5f, -14, 900);
    std::printf("    abysshell at (%.2f, %.2f, %.2f), plates %d\n", p.pos.x, p.pos.y, p.pos.z, sv.sanctumPlates);
    CHECK(sv.sanctumPlates == 7);
    gate = false;
    for (const Box& b : w.boxes) gate |= b.kind == BoxKind::Gate && b.alive;
    CHECK(!gate);
    // Out of the channel and up onto the island, into the temple for the Tide Heartstone.
    trek(20, -14, 600);
    trek(0, -21, 1200);
    trek(0, -31, 400);
    std::printf("    abysshell reached (%.2f, %.2f, %.2f)\n", p.pos.x, p.pos.y, p.pos.z);
    CHECK(sv.tideHeartstone);
    CHECK(s.g.heartstoneCount() == 7);
    CHECK(s.g.saveToSlot(6));
    Sim t;
    CHECK(t.g.loadFromSlot(6));
    CHECK(t.g.save().sanctumPlates == 7 && t.g.save().tideHeartstone);
    return ok;
}

TEST(cinder_wyrm_cool_and_crack) {
    bool ok = true;
    Sim s;
    s.g.runCommand("god");
    s.g.save().frostHeartstone = true;
    s.g.enterRegion(REGION_HIGHLANDS, 0);
    for (Enemy& e : s.g.enemies()) e.alive = false;
    Wyrm& w = s.g.wyrm();
    CHECK(!w.awake && !w.defeated);
    bool stair = false;
    for (const Box& b : s.g.world().boxes) stair |= b.kind == BoxKind::Crust && b.alive;
    CHECK(!stair);
    // Stand on the mesa facing the rim; the wyrm rises.
    s.place(-8, -35, kPi);
    s.run(30);
    CHECK(w.awake);
    s.run(300);
    // Blows and fire just glance off the molten crust.
    float hp0 = w.hp;
    s.g.hitWyrm(s.g.wyrmHead(), 1.f, Element::Earth, 3.f);
    s.run(10);
    s.g.hitWyrm(s.g.wyrmHead(), 1.f, Element::Fire, 3.f);
    CHECK(w.hp == hp0 && w.cooledT <= 0);
    // Tidefin's bubbles cool it; it slumps onto the rim and Stonehorn's horn cracks it.
    s.g.save().unlocked[FORM_TIDEFIN] = true;
    s.g.save().unlocked[FORM_STONEHORN] = true;
    int rounds = 0, cooled = 0;
    while (!w.defeated && rounds < 12) {
        ++rounds;
        s.g.transformTo(FORM_HEROINE);
        s.place(-8, -34.5f, kPi);
        s.g.transformTo(FORM_TIDEFIN);
        for (int i = 0; i < 600 && w.cooledT <= 0; ++i)
            s.run(1, [&](InputState& in, int) { in.held[BTN_ATTACK] = (i % 12) < 2; });
        if (w.cooledT <= 0) continue;
        ++cooled;
        Vec3 h = s.g.wyrmHead();
        s.g.transformTo(FORM_HEROINE);
        s.place(h.x, h.z - 2.2f, kPi);
        s.g.transformTo(FORM_STONEHORN);
        for (int i = 0; i < 300 && w.cooledT > 0 && !w.defeated; ++i)
            s.run(1, [&](InputState& in, int) { in.held[BTN_ATTACK] = (i % 24) < 2; });
    }
    std::printf("    cinder wyrm fell after %d rounds (%d coolings)\n", rounds, cooled);
    CHECK(w.defeated && s.g.save().wyrmDefeated);
    CHECK(cooled >= 3);
    stair = false;
    for (const Box& b : s.g.world().boxes) stair |= b.kind == BoxKind::Crust && b.alive;
    CHECK(stair);
    // The cooled coils make a stair from the mesa back down to the south shore.
    s.g.transformTo(FORM_HEROINE);
    s.place(-14, -33, kPi);
    s.run(600, [&](InputState& in, int i) {
        steer(s, in, -14, 2);
        in.held[BTN_JUMP] = (i % 40) < 2;
    });
    std::printf("    fenna walked the stair to (%.2f, %.2f, %.2f)\n", s.g.player().pos.x, s.g.player().pos.y, s.g.player().pos.z);
    CHECK(s.g.player().pos.z > -2.f && s.g.player().pos.y > 0.f);
    CHECK(s.g.lastMessage().find("lava") == std::string::npos);
    return ok;
}

TEST(clockwork_seneschal_overload) {
    bool ok = true;
    Sim s;
    s.g.runCommand("god");
    s.g.save().keepDynamos = 3;
    s.g.enterRegion(REGION_KEEP, 0);
    for (Enemy& e : s.g.enemies()) e.alive = false;
    Seneschal& b = s.g.seneschal();
    CHECK(!b.awake && !b.defeated);
    s.place(16, -34, 0);
    walk(s, 40);
    CHECK(b.awake);
    s.run(300);
    float hp0 = b.hp;
    s.g.hitSeneschal(b.pos + Vec3{0, 2.2f, 0}, 1.f, Element::Earth, 3.f);
    CHECK(b.hp == hp0);
    // Stormtail's sparks overload it; Stonehorn hits the open gear-core.
    s.g.save().unlocked[FORM_STORMTAIL] = true;
    s.g.save().unlocked[FORM_STONEHORN] = true;
    int rounds = 0, stuns = 0;
    bool sawRing = false;
    while (!b.defeated && rounds < 12) {
        ++rounds;
        auto faceIt = [&](float dist) {
            Vec3 f{std::sin(b.yaw), 0, std::cos(b.yaw)};
            Vec3 at = b.pos - f * dist;
            s.place(at.x, at.z, std::atan2(at.x - b.pos.x, at.z - b.pos.z));
        };
        s.g.transformTo(FORM_HEROINE);
        faceIt(2.1f);
        s.g.transformTo(FORM_STORMTAIL);
        for (int i = 0; i < 600 && b.stunT <= 0; ++i) {
            s.run(1, [&](InputState& in, int) { in.held[BTN_ATTACK] = (i % 24) < 2; });
            sawRing |= b.ringR >= 0;
        }
        if (b.stunT <= 0) continue;
        ++stuns;
        s.g.transformTo(FORM_HEROINE);
        faceIt(2.5f);
        s.g.transformTo(FORM_STONEHORN);
        for (int i = 0; i < 300 && b.stunT > 0 && !b.defeated; ++i)
            s.run(1, [&](InputState& in, int) { in.held[BTN_ATTACK] = (i % 24) < 2; });
    }
    std::printf("    seneschal fell after %d rounds (%d overloads)\n", rounds, stuns);
    CHECK(b.defeated && s.g.save().seneschalDefeated);
    CHECK(stuns >= 3 && sawRing);
    s.g.transformTo(FORM_HEROINE);
    s.place(16, -38, 0);
    walk(s, 60);
    CHECK(s.g.save().gearHeartstone);
    return ok;
}

TEST(gloomeel_bites_the_shell) {
    bool ok = true;
    Sim s;
    SaveData& sv = s.g.save();
    sv.sanctumPlates = 7;
    sv.unlocked[FORM_ABYSSHELL] = sv.unlocked[FORM_STONEHORN] = true;
    s.g.enterRegion(REGION_SANCTUM, 0);
    for (Enemy& e : s.g.enemies()) e.alive = false;
    Player& p = s.g.player();
    Gloomeel& e = s.g.gloomeel();
    CHECK(!e.awake && !e.defeated);
    // Its lure-light holds a glamour over the Heartstone.
    Vec3 hs = s.g.world().heartstone;
    s.place(hs.x, hs.z + 1.5f, 0);
    s.run(5);
    CHECK(!sv.tideHeartstone);
    CHECK(s.g.lastMessage().find("glamour") != std::string::npos);
    // Abysshell walks the bed toward its burrow and it uncoils.
    s.place(0, 22, kPi);
    CHECK(s.g.transformTo(FORM_ABYSSHELL));
    auto onBed = [&](float x, float z) {
        p.pos = {x, s.g.world().terrainHeight(x, z) + 0.05f, z};
        p.vel = {};
        p.state = PState::Ground;
        p.yaw = std::atan2(x - e.lair.x, z - e.lair.z);
        s.g.setCameraYaw(p.yaw);
    };
    onBed(0, -4);
    s.run(2);
    CHECK(e.awake);
    float hp0 = e.hp;
    s.g.hitGloomeel(e.head, 1.f, Element::Earth, 3.f);
    CHECK(e.hp == hp0);
    // An open shell gets bitten.
    float health0 = p.health;
    for (int i = 0; i < 400 && !e.bit; ++i) s.run(1);
    CHECK(e.bit && e.stunT <= 0);
    CHECK(p.health < health0);
    s.run(120);
    // A closed shell jars its jaw; then Shell Bash the stunned head.
    int rounds = 0, stuns = 0;
    while (!e.defeated && rounds < 10) {
        ++rounds;
        onBed(0, -4);
        p.energy = 100;
        for (int i = 0; i < 400 && e.stunT <= 0; ++i) s.run(1, [](InputState& in, int) { in.held[BTN_SPECIAL] = true; });
        if (e.stunT <= 0) continue;
        ++stuns;
        Vec3 d = e.head - p.pos;
        p.yaw = std::atan2(-d.x, -d.z);
        for (int i = 0; i < 300 && e.stunT > 0 && !e.defeated; ++i)
            s.run(1, [&](InputState& in, int) { in.held[BTN_ATTACK] = (i % 30) < 2; });
    }
    std::printf("    gloomeel fell after %d rounds (%d stuns), health %.1f\n", rounds, stuns, p.health);
    CHECK(e.defeated && sv.gloomeelDefeated);
    CHECK(stuns >= 3);
    s.g.transformTo(FORM_HEROINE);
    s.place(hs.x, hs.z + 1.f, 0);
    s.run(5);
    CHECK(sv.tideHeartstone);
    CHECK(s.g.saveToSlot(6));
    Sim t;
    CHECK(t.g.loadFromSlot(6));
    CHECK(t.g.save().gloomeelDefeated);
    return ok;
}

TEST(skyreach_isles_beacons_and_stair) {
    bool ok = true;
    Sim s;
    SaveData& sv = s.g.save();
    sv.veilwingDefeated = true;  // the Crown's boss has its own test
    // The Skyroot door in the Great Tree stays sealed until all seven realm Heartstones are home.
    s.g.enterRegion(REGION_HUB, 0);
    s.place(0, -8.6f, kPi);
    walk(s, 60);
    CHECK(s.g.region() == REGION_HUB);
    sv.heartstone = sv.cavernHeartstone = sv.ruinsHeartstone = sv.frostHeartstone = sv.emberHeartstone =
        sv.gearHeartstone = sv.tideHeartstone = true;
    s.place(0, -8.6f, kPi);
    s.run(130);
    walk(s, 60);
    CHECK(s.g.region() == REGION_SKY);
    if (s.g.region() != REGION_SKY) return ok;
    for (Enemy& e : s.g.enemies()) e.alive = false;
    const World& w = s.g.world();
    Player& p = s.g.player();
    for (int f = 0; f < FORM_COUNT; ++f) sv.unlocked[f] = true;
    // Walking off the Landing drops into the clouds and a gust brings Fenna back.
    s.place(0, 30, 0);
    float h0 = p.health;
    s.run(240, [&](InputState& in, int) { steer(s, in, 20, 30); });
    std::printf("    after the cloud fall: (%.1f, %.1f, %.1f) health %.1f -> %.1f\n", p.pos.x, p.pos.y, p.pos.z, h0, p.health);
    CHECK(p.health < h0 && p.pos.y > 4.f);
    s.g.runCommand("god");
    // The Sky Stair isn't there yet.
    bool stair = false;
    for (const Box& b : w.boxes) stair |= b.kind == BoxKind::Crust && b.alive;
    CHECK(!stair);
    // Galecrest glides into the Gale Spout, rides it up and glides on to the Windward isle.
    s.place(-6.5f, -2, kPi / 2);
    CHECK(s.g.transformTo(FORM_GALECREST));
    float peak = 0;
    s.run(400, [&](InputState& in, int i) {
        in.held[BTN_JUMP] = i < 2 || i > 8;
        if (p.pos.y < 15.f && i < 250) steer(s, in, -12.5f, -2, 0.3f);
        else steer(s, in, -24, -4, 0.3f);
        peak = std::max(peak, p.pos.y);
    });
    std::printf("    galecrest peaked at %.1f m, ended at (%.1f, %.1f, %.1f)\n", peak, p.pos.x, p.pos.y, p.pos.z);
    CHECK(peak > 13.f);
    CHECK(p.pos.x < -18.f && p.pos.y > 10.f);
    // A gust spins the wind vane.
    Vec3 vane = w.vanes[0];
    s.place(vane.x + 4.f, vane.z, kPi / 2);
    s.run(40, [](InputState& in, int i) { in.held[BTN_ATTACK] = i < 2; });
    CHECK(sv.skyBeacons == 4);
    // Stormtail bolts across the rod chain to the storm beacon's dynamo on Thunderhead.
    s.g.transformTo(FORM_HEROINE);
    s.place(2, -1.5f, -kPi / 2);
    CHECK(s.g.transformTo(FORM_STORMTAIL));
    for (int k = 0; k < 4; ++k) {
        p.energy = 100;
        Vec3 d = w.rods[k].tip - p.pos;
        p.yaw = std::atan2(-d.x, -d.z);
        s.run(50, [](InputState& in, int i) { in.held[BTN_SPECIAL] = i < 2; });
        if (p.perchRod != k) std::printf("    bolt %d: perched on %d at (%.1f, %.1f, %.1f)\n", k, p.perchRod, p.pos.x, p.pos.y, p.pos.z);
        CHECK(p.perchRod == k);
    }
    CHECK(sv.skyBeacons == 6);
    // Springhop leaps the Ember Spire; Emberclaw lights the fire beacon on top.
    s.g.transformTo(FORM_HEROINE);
    s.place(-1.5f, 4.5f, kPi / 2);
    CHECK(s.g.transformTo(FORM_SPRINGHOP));
    s.run(200, [&](InputState& in, int i) {
        in.held[BTN_SPECIAL] = i < 45;  // full coil, then drift onto the spire near the apex
        if (i > 72 && i < 110) steer(s, in, -4.5f, 4.5f, 1.f);
    });
    std::printf("    springhop at (%.1f, %.1f, %.1f)\n", p.pos.x, p.pos.y, p.pos.z);
    CHECK(p.pos.y > w.braziers[0].y - 0.3f);
    s.g.transformTo(FORM_EMBERCLAW);
    p.pos = w.braziers[0] + Vec3{1.2f, 0, 1.2f};
    p.yaw = std::atan2(1.2f, 1.2f);
    s.run(40, [](InputState& in, int i) { in.held[BTN_ATTACK] = i < 2; });
    CHECK(sv.skyBeacons == 7);
    stair = false;
    for (const Box& b : w.boxes) stair |= b.kind == BoxKind::Crust && b.alive;
    CHECK(stair);
    // Fenna climbs the Sky Stair to the Crown and takes the eighth Heartstone.
    s.g.transformTo(FORM_HEROINE);
    s.place(0, -4, 0);
    for (int i = 0; i < 900 && !sv.skyHeartstone; ++i)
        s.run(1, [&](InputState& in, int) {
            steer(s, in, 0, -28, 0.5f);
            in.held[BTN_JUMP] = (i % 40) < 12;
        });
    std::printf("    fenna reached (%.1f, %.1f, %.1f)\n", p.pos.x, p.pos.y, p.pos.z);
    CHECK(sv.skyHeartstone && s.g.heartstoneCount() == 8);
    CHECK(s.g.saveToSlot(6));
    Sim t;
    CHECK(t.g.loadFromSlot(6));
    CHECK(t.g.save().skyBeacons == 7 && t.g.save().skyHeartstone);
    return ok;
}

TEST(veilwing_unveiled_by_light) {
    bool ok = true;
    Sim s;
    SaveData& sv = s.g.save();
    sv.skyBeacons = 7;
    for (int f = 0; f < FORM_COUNT; ++f) sv.unlocked[f] = true;
    s.g.enterRegion(REGION_SKY, 0);
    for (Enemy& e : s.g.enemies()) e.alive = false;
    Player& p = s.g.player();
    Veilwing& v = s.g.veilwing();
    CHECK(!v.awake && !v.defeated);
    // Stepping onto the Crown wakes it; its veil wraps the Heartstone.
    Vec3 hs = s.g.world().heartstone;
    s.place(hs.x, hs.z + 1.5f, 0);
    s.run(5);
    CHECK(v.awake);
    s.run(300);  // let the wake-up message fade
    s.place(hs.x, hs.z + 1.5f, 0);
    s.run(5);
    CHECK(!sv.skyHeartstone && s.g.lastMessage().find("veil") != std::string::npos);
    // Blows pass through the veil.
    float hp0 = v.hp;
    s.g.hitVeilwing(v.pos, 1.f, Element::Earth, 3.f);
    CHECK(v.hp == hp0 && v.phase != 2);
    // Its swoops hurt.
    s.place(v.centre.x + 1.f, v.centre.z + 1.f, 0);
    float h0 = p.health;
    for (int i = 0; i < 600 && p.health >= h0; ++i) s.run(1);
    CHECK(p.health < h0);
    s.g.runCommand("god");
    // A Radiant Pulse as it swoops low burns the veil away; Stonehorn rams the bare ray.
    int rounds = 0, stuns = 0;
    while (!v.defeated && rounds < 10) {
        ++rounds;
        s.g.transformTo(FORM_HEROINE);
        s.place(v.centre.x + 1.f, v.centre.z + 1.f, 0);
        CHECK(s.g.transformTo(FORM_LUMISPRITE));
        bool pulsed = false;
        for (int i = 0; i < 900 && v.phase != 2; ++i) {
            p.energy = 100;
            bool close = v.phase == 1 && length(v.pos - p.pos) < 4.f && !pulsed;
            pulsed |= close;
            s.run(1, [&](InputState& in, int) { in.held[BTN_SPECIAL] = close; });
            if (v.phase != 1) pulsed = false;
        }
        if (v.phase != 2) continue;
        ++stuns;
        s.run(30);  // let it land
        s.g.transformTo(FORM_HEROINE);
        Vec3 f = normalize(Vec3{v.pos.x - v.centre.x, 0, v.pos.z - v.centre.z} + Vec3{0.01f, 0, 0});
        Vec3 at = v.pos - f * 2.4f;
        s.place(at.x, at.z, std::atan2(-f.x, -f.z));
        s.g.transformTo(FORM_STONEHORN);
        for (int i = 0; i < 300 && v.phase == 2 && !v.defeated; ++i)
            s.run(1, [&](InputState& in, int) { in.held[BTN_ATTACK] = (i % 24) < 2; });
    }
    std::printf("    veilwing fell after %d rounds (%d unveilings)\n", rounds, stuns);
    CHECK(v.defeated && sv.veilwingDefeated);
    CHECK(stuns >= 3);
    s.g.transformTo(FORM_HEROINE);
    s.place(hs.x, hs.z + 1.f, 0);
    s.run(5);
    CHECK(sv.skyHeartstone);
    CHECK(s.g.saveToSlot(6));
    Sim t;
    CHECK(t.g.loadFromSlot(6));
    CHECK(t.g.save().veilwingDefeated);
    return ok;
}

TEST(briarhold_trials_and_thornwarden) {
    bool ok = true;
    Sim s;
    SaveData& sv = s.g.save();
    for (int f = 0; f < FORM_COUNT; ++f) sv.unlocked[f] = true;
    // The Rootgate opens only with all eight Heartstones home.
    sv.heartstone = sv.cavernHeartstone = sv.ruinsHeartstone = sv.frostHeartstone = sv.emberHeartstone =
        sv.gearHeartstone = sv.tideHeartstone = true;
    s.g.enterRegion(REGION_HUB, 0);
    s.place(0, 8.6f, 0);
    walk(s, 60);
    CHECK(s.g.region() == REGION_HUB);
    sv.skyHeartstone = true;
    s.place(0, 8.6f, 0);
    s.run(130);
    walk(s, 60);
    CHECK(s.g.region() == REGION_CITADEL);
    if (s.g.region() != REGION_CITADEL) return ok;
    for (Enemy& e : s.g.enemies()) e.alive = false;
    Player& p = s.g.player();
    // 1. The thorn hedge stops Fenna; Burrowfang tunnels under it.
    s.place(0, 30, 0);
    walk(s, 150);
    CHECK(p.pos.z > 26.f);
    CHECK(s.g.transformTo(FORM_BURROWFANG));
    s.place(0, 29, 0);
    s.run(4, [](InputState& in, int i) { in.held[BTN_SPECIAL] = i < 2; });
    CHECK(p.burrowed);
    s.run(120, [&](InputState& in, int) { steer(s, in, 0, 21.5f); });
    s.run(4, [](InputState& in, int i) { in.held[BTN_SPECIAL] = i < 2; });
    s.run(30);
    std::printf("    burrowfang surfaced at (%.1f, %.1f, %.1f)\n", p.pos.x, p.pos.y, p.pos.z);
    CHECK(!p.burrowed && p.pos.z < 24.5f);
    // 2. Fenna drops into the Thornpit and scrambles back out, hurt.
    s.g.transformTo(FORM_HEROINE);
    s.place(0, 20.5f, 0);
    float h0 = p.health;
    s.run(150, [&](InputState& in, int) { steer(s, in, 0, 10); });
    CHECK(p.health < h0 && p.pos.z > 17.f && p.pos.y > -1.f);
    s.g.runCommand("god");
    // Lumisprite walks the phantom steps across.
    s.place(0, 20.5f, 0);
    CHECK(s.g.transformTo(FORM_LUMISPRITE));
    s.run(400, [&](InputState& in, int) { steer(s, in, 0, 1, 0.5f); });
    std::printf("    lumisprite crossed to (%.1f, %.1f, %.1f)\n", p.pos.x, p.pos.y, p.pos.z);
    CHECK(p.pos.z < 3.5f && p.pos.y > -1.f);
    // 3. Clingtail climbs the mossy stretch of the inner ward wall.
    s.g.transformTo(FORM_HEROINE);
    s.place(0, -1.5f, 0);
    CHECK(s.g.transformTo(FORM_CLINGTAIL));
    s.run(480, [&](InputState& in, int) { in.moveY = 1; });
    std::printf("    clingtail at (%.1f, %.1f, %.1f)\n", p.pos.x, p.pos.y, p.pos.z);
    CHECK(p.pos.y > 8.5f && p.pos.z < -4.f);
    // The Thornwarden: break each ward with its element, then strike the bare heart.
    Thornwarden& t = s.g.thornwarden();
    s.g.transformTo(FORM_HEROINE);
    s.place(0, -26, 0);
    s.run(5);
    CHECK(t.awake);
    float hp0 = t.hp;
    s.g.hitThornwarden(t.pos + Vec3{0, 3, 0}, 1.f, Element::Magic, 3.f);
    CHECK(t.hp == hp0 && t.layers == 3);
    auto formFor = [](Element e) {
        return e == Element::Fire ? FORM_EMBERCLAW : e == Element::Water ? FORM_ABYSSHELL : e == Element::Storm ? FORM_STORMTAIL : FORM_STONEHORN;
    };
    auto faceIt = [&](Form f) {
        s.g.transformTo(FORM_HEROINE);
        Vec3 at = t.pos + Vec3{0, 0, 2.9f};
        s.place(at.x, at.z, 0);
        s.g.transformTo(f);
        p.yaw = 0;
    };
    int breaks = 0, exposures = 0, rounds = 0;
    while (!t.defeated && rounds < 60) {
        ++rounds;
        if (t.exposedT > 0) {
            ++exposures;
            faceIt(FORM_STONEHORN);
            for (int i = 0; i < 360 && t.exposedT > 0 && !t.defeated; ++i)
                s.run(1, [&](InputState& in, int) { in.held[BTN_ATTACK] = (i % 24) < 2; });
            continue;
        }
        int layers = t.layers;
        Element want = t.wardElement();
        faceIt(formFor(want));
        for (int i = 0; i < 120 && t.layers == layers && t.exposedT <= 0 && t.wardElement() == want; ++i) {
            p.energy = 100;
            s.run(1, [&](InputState& in, int) { in.held[BTN_ATTACK] = (i % 24) < 2; });
        }
        if (t.layers < layers || t.exposedT > 0) ++breaks;
    }
    std::printf("    thornwarden fell after %d rounds: %d wards broken, %d exposures\n", rounds, breaks, exposures);
    CHECK(t.defeated && sv.thornwardenDefeated);
    CHECK(breaks >= 9 && exposures >= 3);
    s.run(300);
    CHECK(s.g.mode() == Mode::Complete);
    CHECK(s.g.saveToSlot(6));
    Sim l;
    CHECK(l.g.loadFromSlot(6));
    CHECK(l.g.save().thornwardenDefeated);
    return ok;
}

TEST(every_region_has_its_own_music) {
    bool ok = true;
    // Mix 4 s of each theme: it must play (not silent), stay finite and never clip hard.
    std::vector<int> tracks = {0, Synth::kTrackBoss, Synth::kTrackEnding};
    for (int r = 0; r < REGION_COUNT; ++r) tracks.push_back(1 + r);
    std::vector<float> buf(2 * 1024);
    double firstRms = -1;
    bool allSame = true;
    for (int t : tracks) {
        Synth sy;
        sy.setVolumes(1.f, 1.f, 1.f);
        sy.setMusic(t);
        double sum = 0, peak = 0;
        size_t n = 0;
        bool finite = true;
        for (int block = 0; block < 44100 * 4 / 1024; ++block) {
            sy.mix(buf.data(), 1024, 44100);
            for (float v : buf) {
                finite &= std::isfinite(v);
                sum += double(v) * v;
                peak = std::max(peak, double(std::fabs(v)));
                ++n;
            }
        }
        double rms = std::sqrt(sum / double(n));
        if (firstRms < 0) firstRms = rms;
        else if (std::fabs(rms - firstRms) > 1e-4) allSame = false;
        if (!(finite && rms > 0.01 && peak < 0.999)) std::printf("    track %d: rms %.3f peak %.3f\n", t, rms, peak);
        CHECK(finite && rms > 0.01 && peak < 0.999);
    }
    CHECK(!allSame);
    return ok;
}

TEST(new_game_storybook_credits_and_hints) {
    bool ok = true;
    Sim s;
    s.s.tutorialHints = true;
    auto press = [&](Button b) {
        s.run(2, [&](InputState& in, int i) { in.held[b] = i == 0; });
        s.run(30);
    };
    // New Game opens the storybook; Enter steps through its four cards into the glade.
    s.g.setMode(Mode::Title);
    press(BTN_CONFIRM);
    CHECK(s.g.mode() == Mode::Prologue && s.g.storyCard() == 0);
    for (int i = 0; i < 4 && s.g.mode() == Mode::Prologue; ++i) press(BTN_CONFIRM);
    CHECK(s.g.mode() == Mode::Playing && s.g.region() == REGION_GLADE);
    // Escape skips the whole storybook.
    s.g.setMode(Mode::Title);
    press(BTN_CONFIRM);
    CHECK(s.g.mode() == Mode::Prologue);
    press(BTN_BACK);
    CHECK(s.g.mode() == Mode::Playing);
    // The first hint (moving) shows once the opening message has faded, and only once.
    s.run(400);
    CHECK((s.g.save().hints & 1) && s.g.lastMessage().find("Move with") != std::string::npos);
    s.run(400);
    CHECK(s.g.lastMessage().find("Move with") == std::string::npos || s.g.messageTime() <= 0);
    // Credits from the title screen, and back.
    s.g.setMode(Mode::Title);
    for (int i = 0; i < 4; ++i) press(BTN_DOWN);
    press(BTN_CONFIRM);
    CHECK(s.g.mode() == Mode::Credits);
    press(BTN_BACK);
    CHECK(s.g.mode() == Mode::Title);
    return ok;
}

TEST(post_game_bloom_and_olm_thanks) {
    bool ok = true;
    Sim s;
    s.g.save().thornwardenDefeated = true;
    s.g.enterRegion(REGION_HUB, 0);
    CHECK(s.g.save().bloomed && s.g.lastMessage().find("full bloom") != std::string::npos);
    // Only once.
    s.g.enterRegion(REGION_GLADE, -1);
    s.g.enterRegion(REGION_HUB, 0);
    CHECK(s.g.lastMessage().find("full bloom") == std::string::npos);
    const Npc n = s.g.world().npcs[0];
    s.place(n.pos.x, n.pos.z + 1.8f, 0);
    bool thanks = false, motes = false;
    for (int k = 0; k < 4; ++k) {
        s.run(30, [](InputState& in, int i) { in.held[BTN_ATTACK] = i < 3; });
        thanks |= s.g.lastMessage().find("You did this, Fenna") != std::string::npos;
        motes |= s.g.lastMessage().find("limmer mote") != std::string::npos;
    }
    CHECK(thanks && motes);
    // The flag survives a save.
    CHECK(s.g.saveToSlot(6));
    Sim t;
    CHECK(t.g.loadFromSlot(6) && t.g.save().bloomed);
    return ok;
}

TEST(bloom_seeds_and_villager_quests) {
    bool ok = true;
    Sim s;
    CHECK(s.g.seedsTotal() == 27 && s.g.questsTotal() == 8);
    for (int reg = 0; reg < REGION_COUNT; ++reg) {
        if (reg == REGION_HUB) continue;
        s.g.enterRegion(reg, -1);
        std::vector<Vec3> spots = s.g.secretSpots();
        int want = Game::kSeedsPerRealm + (s.g.hasVillager(reg) ? 1 : 0);
        CHECK(int(spots.size()) == want);
        // Spots are stable between visits, sit on dry ground and are spread out.
        s.g.enterRegion(REGION_HUB, 0);
        s.g.enterRegion(reg, -1);
        for (size_t k = 0; k < spots.size() && k < s.g.secretSpots().size(); ++k)
            CHECK(lenXZ(spots[k] - s.g.secretSpots()[k]) < 0.01f);
        for (size_t a = 0; a < spots.size(); ++a) {
            CHECK(!s.g.world().inWater(spots[a].x, spots[a].z));
            for (size_t b = a + 1; b < spots.size(); ++b) CHECK(lenXZ(spots[a] - spots[b]) > 4.f);
        }
        // Walk onto each seed.
        for (int k = 0; k < Game::kSeedsPerRealm; ++k) {
            s.place(spots[k].x, spots[k].z, 0);
            s.run(3);
        }
        CHECK((s.g.save().seeds[reg] & 7) == 7);
        if (!s.g.hasVillager(reg)) continue;
        // The villager asks, the keepsake is found, and returning it pays out.
        const Npc* v = nullptr;
        for (const Npc& n : s.g.world().npcs)
            if (n.id >= 100) v = &n;
        CHECK(v != nullptr);
        if (!v) continue;
        Npc villager = *v;
        s.place(villager.pos.x, villager.pos.z + 1.6f, 0);
        s.run(30, [](InputState& in, int i) { in.held[BTN_ATTACK] = i < 3; });
        CHECK(s.g.lastMessage().rfind(s.g.villagerName(reg), 0) == 0);
        s.place(spots.back().x, spots.back().z, 0);
        s.run(3);
        CHECK(s.g.save().keepsakes & (1 << reg));
        int food = s.g.save().food, xp = s.g.save().progress[FORM_STONEHORN].xp;
        s.g.save().unlocked[FORM_STONEHORN] = true;
        s.place(villager.pos.x, villager.pos.z + 1.6f, 0);
        s.run(30, [](InputState& in, int i) { in.held[BTN_ATTACK] = i < 3; });
        CHECK(s.g.save().questsDone & (1 << reg));
        CHECK(s.g.save().food == std::min(kMaxFood, food + 3) && s.g.save().progress[FORM_STONEHORN].xp == xp + 60);
    }
    // All 27 seeds: one more heart. Everything survives a save.
    CHECK(s.g.seedsFound() == 27 && s.g.questsDone() == 8);
    CHECK(s.g.saveToSlot(6));
    Sim t;
    CHECK(t.g.loadFromSlot(6) && t.g.seedsFound() == 27 && t.g.questsDone() == 8 && t.g.save().keepsakes == s.g.save().keepsakes);
    return ok;
}

TEST(gamepad_buttons_can_be_rebound) {
    bool ok = true;
    Sim s;
    CHECK(s.s.pad["jump"] == "A" && s.s.pad["map"] == "RS");
    s.g.setMode(Mode::Controls);
    // Row 4 is "jump": start rebinding, then press the gamepad's Y button.
    for (int i = 0; i < 4; ++i) s.run(2, [](InputState& in, int k) { in.held[BTN_DOWN] = k == 0; });
    s.run(2, [](InputState& in, int k) { in.held[BTN_CONFIRM] = k == 0; });
    s.run(1, [](InputState& in, int) { in.padName = "Y"; });
    CHECK(s.s.pad["jump"] == "Y");
    CHECK(s.s.pad["slot2"] == "A");  // the old owner of Y takes jump's old button
    CHECK(s.s.keys["jump"] == "Space");  // the keyboard binding is untouched
    // Bindings survive a save and load of settings.ini.
    std::string path = (std::filesystem::temp_directory_path() / "k64_pad_test.ini").string();
    CHECK(s.s.save(path));
    Settings t;
    CHECK(t.load(path) && t.pad["jump"] == "Y" && t.pad["map"] == "RS");
    std::filesystem::remove(path);
    return ok;
}

TEST(region_map_opens_and_closes) {
    bool ok = true;
    Sim s;
    s.g.enterRegion(REGION_HUB, 0);
    s.run(2, [](InputState& in, int i) { in.held[BTN_MAP] = i == 0; });
    CHECK(s.g.mode() == Mode::Map);
    float t = s.g.save().playTime;
    s.run(30);
    CHECK(s.g.save().playTime == t);  // the world waits while the map is open
    s.run(2, [](InputState& in, int i) { in.held[BTN_MAP] = i == 0; });
    CHECK(s.g.mode() == Mode::Playing);
    // From the pause menu too, and back to it.
    s.g.setMode(Mode::Paused);
    for (int k = 0; k < 2; ++k) s.run(2, [](InputState& in, int i) { in.held[BTN_DOWN] = i == 0; });
    s.run(2, [](InputState& in, int i) { in.held[BTN_CONFIRM] = i == 0; });
    CHECK(s.g.mode() == Mode::Map);
    s.run(2, [](InputState& in, int i) { in.held[BTN_BACK] = i == 0; });
    CHECK(s.g.mode() == Mode::Paused);
    // Gate states shown on the map: the glade gate is open, the caverns gate is sealed at the start.
    int open = 0, sealed = 0;
    for (const Portal& p : s.g.world().portals) (s.g.portalOpen(p) ? open : sealed)++;
    CHECK(open >= 1 && sealed >= 1);
    return ok;
}

TEST(save_files_menu_and_continue) {
    bool ok = true;
    namespace fs = std::filesystem;
    std::string dir = (fs::temp_directory_path() / "k64_files_test").string();
    fs::remove_all(dir);
    fs::create_directories(dir);
    Sim s;
    s.g.saveDir = dir;
    auto press = [&](Button b) {
        s.run(2, [&](InputState& in, int i) { in.held[b] = i == 0; });
        s.run(3);
    };
    CHECK(s.g.newestSlot() == -1 && !s.g.peekSlot(2).exists);
    // Pause > Save game > File 2.
    s.g.save().unlocked[FORM_STONEHORN] = true;
    s.g.save().heartstone = true;
    s.g.setMode(Mode::Paused);
    for (int i = 0; i < 3; ++i) press(BTN_DOWN);
    press(BTN_CONFIRM);
    CHECK(s.g.mode() == Mode::Files && s.g.filesSaving());
    press(BTN_DOWN);
    press(BTN_CONFIRM);
    CHECK(s.g.mode() == Mode::Paused && s.g.activeFile() == 2);
    Game::SlotSummary info = s.g.peekSlot(2);
    CHECK(info.exists && info.heartstones == 1 && info.creatures == 1 && info.region == REGION_GLADE);
    // Autosaves now go to File 2 and it is the newest save.
    s.g.save().cavernHeartstone = true;
    s.g.setMode(Mode::Playing);
    s.g.runCommand("autosave");
    CHECK(s.g.peekSlot(2).heartstones == 2 && s.g.newestSlot() == 2 && !s.g.peekSlot(0).exists);
    // Saving a different game over File 2 from another playthrough asks for a second press.
    Sim o;
    o.g.saveDir = dir;
    o.g.setMode(Mode::Paused);
    auto opress = [&](Button b) {
        o.run(2, [&](InputState& in, int i) { in.held[b] = i == 0; });
        o.run(3);
    };
    for (int i = 0; i < 3; ++i) opress(BTN_DOWN);
    opress(BTN_CONFIRM);
    opress(BTN_DOWN);
    opress(BTN_CONFIRM);
    CHECK(o.g.mode() == Mode::Files && s.g.peekSlot(2).heartstones == 2);
    opress(BTN_UP);  // change of mind: moving cancels the overwrite
    opress(BTN_CONFIRM);
    CHECK(o.g.mode() == Mode::Paused && o.g.activeFile() == 1 && o.g.peekSlot(2).heartstones == 2);
    // Title > Load Game lists the autosave first; File 2 loads with its Heartstones.
    Sim t;
    t.g.saveDir = dir;
    t.g.setMode(Mode::Title);
    for (int i = 0; i < 2; ++i) { t.run(2, [&](InputState& in, int k) { in.held[BTN_DOWN] = k == 0; }); }
    t.run(2, [&](InputState& in, int k) { in.held[BTN_CONFIRM] = k == 0; });
    CHECK(t.g.mode() == Mode::Files && !t.g.filesSaving());
    t.run(2, [&](InputState& in, int k) { in.held[BTN_BACK] = k == 0; });
    CHECK(t.g.mode() == Mode::Title);
    // Continue picks the newest file (File 1 was written last by the other game).
    t.g.setMode(Mode::Title);
    t.run(2, [&](InputState& in, int k) { in.held[BTN_DOWN] = k == 0; });
    t.run(2, [&](InputState& in, int k) { in.held[BTN_CONFIRM] = k == 0; });
    CHECK(t.g.mode() == Mode::Playing && t.g.activeFile() == 1);
    CHECK(t.g.loadFromSlot(2) && t.g.heartstoneCount() == 2);
    fs::remove_all(dir);
    return ok;
}

// ---------------- Full campaign ----------------
// Free a caged creature in the current region with Fenna's bolts, from the first
// nearby footing at the cage's height.
static bool freeCage(Sim& s, Form f) {
    const Cage* cage = nullptr;
    for (const Cage& c : s.g.cages())
        if (c.creature == f) cage = &c;
    if (!cage) return false;
    Vec3 c = cage->pos;
    s.g.transformTo(FORM_HEROINE);
    for (float d : {1.4f, 2.2f, 3.0f})
        for (int k = 0; k < 8 && !s.g.save().unlocked[f]; ++k) {
            float a = k * kPi / 4;
            float x = c.x + std::sin(a) * d, z = c.z + std::cos(a) * d;
            float gh = s.g.world().groundHeight(x, z, 100.f, 0.5f);
            if (std::fabs(gh - c.y) > 1.5f) continue;
            s.place(x, z, a);  // yaw a faces back toward the cage
            s.run(240, [](InputState& in, int i) { in.held[BTN_ATTACK] = (i / 6) % 4 == 0; });
        }
    return s.g.save().unlocked[f];
}

static void clearEnemies(Sim& s) {
    for (Enemy& e : s.g.enemies()) e.alive = false;
}

// Walk from a hub approach point through a waygate. Returns true if it led to `to`.
static bool hubGate(Sim& s, float x, float z, float yaw, int to) {
    s.g.enterRegion(REGION_HUB, 0);
    s.place(x, z, yaw);
    walk(s, 120);
    return s.g.region() == to;
}

// One save from New Game to the ending. Travel inside a realm uses teleports (each
// traversal route has its own test), but every cage, puzzle, boss, Heartstone and
// hub gate is done with real mechanics and nothing is written into the save, so the
// creatures each realm needs must really have been freed earlier.
TEST(full_campaign_playthrough) {
    bool ok = true;
    Sim s;
    SaveData& sv = s.g.save();
    Player& p = s.g.player();
    s.g.runCommand("god");
    auto become = [&](Form f) { s.g.transformTo(FORM_HEROINE); return s.g.transformTo(f); };
    // Balance probe: hits god mode absorbed and game time, per realm.
    float lastHit = 0, lastTime = 0;
    auto probe = [&](const char* what) {
        std::printf("    %-20s hits worth %4.1f hearts, %4.0f s\n", what, (s.g.wouldHaveTaken() - lastHit) / 2.f, sv.playTime - lastTime);
        lastHit = s.g.wouldHaveTaken();
        lastTime = sv.playTime;
    };
    auto breathe = [&](int frames) { s.run(frames, [](InputState& in, int) { in.held[BTN_SPECIAL] = true; }); };
    // ===== 1. Whisperwood Glade =====
    clearEnemies(s);
    s.place(-12, 28, 0);
    s.run(240, [](InputState& in, int i) { in.held[BTN_ATTACK] = (i % 40) < 2; });
    CHECK(sv.unlocked[FORM_STONEHORN]);
    s.place(0, -27.5f, 0);
    s.run(360, [](InputState& in, int) { in.moveY = 1; });
    s.place(-33.5f, -37.f, 0);
    CHECK(become(FORM_STONEHORN));
    s.run(70, [](InputState& in, int i) { in.held[BTN_SPECIAL] = i < 3; });
    CHECK(sv.wallBroken);
    s.g.transformTo(FORM_HEROINE);
    s.place(-34, -46.f, 0);
    s.run(200, [](InputState& in, int i) { in.held[BTN_ATTACK] = (i % 30) < 2; });
    CHECK(sv.unlocked[FORM_EMBERCLAW]);
    s.place(-26.5f, 0, kPi / 2);
    CHECK(become(FORM_EMBERCLAW));
    s.run(180, [](InputState& in, int) { in.held[BTN_SPECIAL] = true; });
    CHECK(sv.iceMelted);
    s.g.transformTo(FORM_HEROINE);
    s.place(-40.5f, 0, kPi / 2);
    s.run(200, [](InputState& in, int i) { in.held[BTN_ATTACK] = (i % 30) < 2; });
    CHECK(sv.unlocked[FORM_TIDEFIN]);
    CHECK(freeCage(s, FORM_THORNROOT) && freeCage(s, FORM_GALECREST));
    defeatBoss(s);
    CHECK(sv.bossDefeated);
    s.place(38, 10, -kPi / 2);
    s.run(5);
    CHECK(become(FORM_TIDEFIN));
    s.run(600, [&](InputState& in, int i) {
        in.moveY = i > 40 ? 1.f : 0.f;
        in.held[BTN_SPECIAL] = i < 70;
        in.held[BTN_JUMP] = i > 200 && !sv.heartstone;
        if (sv.heartstone) in.moveY = 0;
    });
    CHECK(sv.heartstone);
    probe("heartstone");
    s.g.setMode(Mode::Playing);
    s.g.transformTo(FORM_HEROINE);
    s.place(-10, 51, kPi);
    walk(s, 120);
    CHECK(s.g.region() == REGION_HUB && s.g.heartstoneCount() == 1);
    // Springhop waits on the hub's thunder perch.
    CHECK(freeCage(s, FORM_SPRINGHOP));
    std::printf("    glade done: %d heartstones, %.0f s played\n", s.g.heartstoneCount(), sv.playTime);

    // ===== 2. Crystal Caverns (east gate) =====
    CHECK(hubGate(s, 22, 0, -kPi / 2, REGION_CAVERNS));
    clearEnemies(s);
    s.place(38, -9, 0);
    CHECK(become(FORM_STONEHORN));
    s.run(80, [](InputState& in, int i) { in.held[BTN_SPECIAL] = i > 5 && i < 9; in.moveY = 1.f; });
    CHECK(sv.cavernWall);
    CHECK(freeCage(s, FORM_MAGMABACK) && freeCage(s, FORM_CLINGTAIL));
    s.place(-38, -25.5f, 0);
    CHECK(become(FORM_MAGMABACK));
    s.run(60, [](InputState& in, int i) { in.held[BTN_SPECIAL] = i > 2 && i < 6; });
    CHECK(sv.obsidianBroken);
    s.g.transformTo(FORM_HEROINE);
    s.place(-38, -33, 0);
    s.run(5);
    defeatGolem(s);
    CHECK(sv.golemDefeated);
    s.g.transformTo(FORM_HEROINE);
    s.place(-38, -42.5f, 0);
    s.run(90, [](InputState& in, int) { in.moveY = 0.6f; });
    CHECK(sv.cavernHeartstone);
    probe("cavernHeartstone");

    // ===== 3. Mossgate Ruins (north gate) =====
    CHECK(hubGate(s, 0, -21.5f, 0, REGION_RUINS));
    clearEnemies(s);
    s.place(-6, 32.6f, 0);
    CHECK(become(FORM_EMBERCLAW));
    breathe(90);
    s.place(32, 28.5f, 0);
    CHECK(become(FORM_CLINGTAIL));
    {
        bool climbed = false, done = false;
        s.run(300, [&](InputState& in, int) {
            bool c = p.state == PState::Climb;
            if (climbed && !c) done = true;
            climbed |= c;
            in.moveY = done ? 0.f : 1.f;
        });
        s.run(20);
    }
    CHECK(become(FORM_EMBERCLAW));
    p.yaw = -kPi / 2;
    s.g.setCameraYaw(-kPi / 2);
    breathe(90);
    s.place(-14, -20.2f, 0);
    CHECK(become(FORM_SPRINGHOP));
    s.run(200, [&](InputState& in, int i) {
        in.held[BTN_SPECIAL] = i < 45;
        in.moveY = (i > 66 && i < 140) ? 1.f : 0.f;
    });
    CHECK(become(FORM_EMBERCLAW));
    p.yaw = 0;
    breathe(90);
    CHECK(sv.ruinsBraziers == Game::kAllBraziers);
    s.g.transformTo(FORM_HEROINE);
    s.place(20.5f, -1.f, -kPi / 2);
    s.run(30);
    CHECK(fightMirefang(s, 60 * 120));
    CHECK(freeCage(s, FORM_LUMISPRITE));
    s.place(0, -26, 0);
    walk(s, 150);
    CHECK(sv.ruinsHeartstone);
    probe("ruinsHeartstone");

    // ===== 4. Frostfall Shelf (west gate) =====
    CHECK(hubGate(s, -21.5f, 0, kPi / 2, REGION_FROSTFALL));
    clearEnemies(s);
    CHECK(freeCage(s, FORM_FROSTMAW));
    {
        Hailmother& c = s.g.hailmother();
        s.place(0, 18.f, 0);
        s.run(40, [](InputState& in, int) { in.moveY = 1.f; });
        s.run(60);
        for (int round = 0; round < 20 && !c.defeated; ++round) {
            Vec3 f{std::sin(c.yaw), 0, std::cos(c.yaw)};
            Vec3 at = c.pos - f * 3.6f;
            s.g.transformTo(FORM_HEROINE);
            s.place(at.x, at.z, std::atan2(at.x - c.pos.x, at.z - c.pos.z));
            CHECK(s.g.transformTo(FORM_EMBERCLAW));
            for (int k = 0; k < 180 && !c.defeated; ++k) s.run(1, [](InputState& in, int) { in.held[BTN_SPECIAL] = true; });
            p.energy = 100;
        }
        CHECK(sv.hailDefeated);
    }
    s.place(0, -2.5f, 0);
    CHECK(become(FORM_FROSTMAW));
    for (int k = 0; k < 30 && p.pos.z > -18.8f; ++k) {
        s.run(40, [](InputState& in, int) { in.held[BTN_SPECIAL] = true; });
        s.run(24, [](InputState& in, int) { in.moveY = 0.5f; });
    }
    s.g.transformTo(FORM_HEROINE);
    walk(s, 130);
    CHECK(sv.frostHeartstone);
    probe("frostHeartstone");

    // ===== 5. Molten Highlands (south-east gate) =====
    CHECK(hubGate(s, 15.5f, 15.5f, -3.f * kPi / 4.f, REGION_HIGHLANDS));
    clearEnemies(s);
    CHECK(freeCage(s, FORM_PYROWING) && freeCage(s, FORM_BURROWFANG));
    for (float x : {-18.f, 18.f}) {
        s.g.transformTo(FORM_HEROINE);
        s.place(x + 1.5f, -1.f, 0);
        CHECK(s.g.transformTo(FORM_PYROWING));
        s.run(60, [](InputState& in, int i) { in.held[BTN_ATTACK] = i % 20 < 2; });
    }
    CHECK(sv.highlandBeacons == 3);
    {
        Wyrm& w = s.g.wyrm();
        s.g.transformTo(FORM_HEROINE);
        s.place(-8, -35, kPi);
        s.run(30);
        CHECK(w.awake);
        for (int round = 0; round < 12 && !w.defeated; ++round) {
            s.g.transformTo(FORM_HEROINE);
            s.place(-8, -34.5f, kPi);
            CHECK(s.g.transformTo(FORM_TIDEFIN));
            for (int i = 0; i < 600 && w.cooledT <= 0; ++i) s.run(1, [&](InputState& in, int) { in.held[BTN_ATTACK] = (i % 12) < 2; });
            if (w.cooledT <= 0) continue;
            Vec3 h = s.g.wyrmHead();
            s.g.transformTo(FORM_HEROINE);
            s.place(h.x, h.z - 2.2f, kPi);
            s.g.transformTo(FORM_STONEHORN);
            for (int i = 0; i < 300 && w.cooledT > 0 && !w.defeated; ++i)
                s.run(1, [&](InputState& in, int) { in.held[BTN_ATTACK] = (i % 24) < 2; });
        }
        CHECK(sv.wyrmDefeated);
    }
    s.g.transformTo(FORM_HEROINE);
    s.place(0, -39, 0);
    s.run(90, [&](InputState& in, int) { steer(s, in, 0, -42); });
    CHECK(sv.emberHeartstone);
    probe("emberHeartstone");

    // ===== 6. Clockspire Keep (north-west gate) =====
    CHECK(hubGate(s, -15.5f, -15.5f, kPi / 4.f, REGION_KEEP));
    clearEnemies(s);
    CHECK(freeCage(s, FORM_STORMTAIL));
    s.place(0, 0, 0);
    CHECK(become(FORM_STORMTAIL));
    auto bolt = [&]() {
        p.energy = 100;
        s.run(50, [](InputState& in, int i) { in.held[BTN_SPECIAL] = i < 2; });
    };
    for (int k = 0; k < 4; ++k) bolt();
    s.g.transformTo(FORM_HEROINE);
    s.place(-7, -22.5f, 0);
    CHECK(s.g.transformTo(FORM_STORMTAIL));
    for (int k = 4; k < 7; ++k) bolt();
    CHECK(sv.keepDynamos == 3);
    {
        Seneschal& b = s.g.seneschal();
        s.g.transformTo(FORM_HEROINE);
        s.place(16, -34, 0);
        walk(s, 40);
        CHECK(b.awake);
        for (int round = 0; round < 12 && !b.defeated; ++round) {
            auto faceIt = [&](float dist) {
                Vec3 f{std::sin(b.yaw), 0, std::cos(b.yaw)};
                Vec3 at = b.pos - f * dist;
                s.place(at.x, at.z, std::atan2(at.x - b.pos.x, at.z - b.pos.z));
            };
            s.g.transformTo(FORM_HEROINE);
            faceIt(2.1f);
            s.g.transformTo(FORM_STORMTAIL);
            for (int i = 0; i < 600 && b.stunT <= 0; ++i) s.run(1, [&](InputState& in, int) { in.held[BTN_ATTACK] = (i % 24) < 2; });
            if (b.stunT <= 0) continue;
            s.g.transformTo(FORM_HEROINE);
            faceIt(2.5f);
            s.g.transformTo(FORM_STONEHORN);
            for (int i = 0; i < 300 && b.stunT > 0 && !b.defeated; ++i)
                s.run(1, [&](InputState& in, int) { in.held[BTN_ATTACK] = (i % 24) < 2; });
        }
        CHECK(sv.seneschalDefeated);
    }
    s.g.transformTo(FORM_HEROINE);
    s.place(16, -38, 0);
    walk(s, 60);
    CHECK(sv.gearHeartstone);
    probe("gearHeartstone");

    // ===== 7. Tidewell Sanctum (north-east gate) =====
    CHECK(hubGate(s, 13, -19.5f, std::atan2(-5.4f, -1.1f), REGION_SANCTUM));
    clearEnemies(s);
    s.place(-12, 30, 0);
    CHECK(become(FORM_TIDEFIN));
    p.pos = {-12, s.g.cages()[0].pos.y + 1.0f, 15.5f};
    p.state = PState::Dive;
    p.yaw = 0;
    s.run(240, [](InputState& in, int i) {
        in.held[BTN_ATTACK] = i % 16 < 2;
        in.held[BTN_SPECIAL] = i % 4 == 0;
    });
    CHECK(sv.unlocked[FORM_ABYSSHELL]);
    s.run(400);
    s.place(10, 22, 0);
    CHECK(become(FORM_ABYSSHELL));
    auto trek = [&](float x, float z, int frames) { s.run(frames, [&](InputState& in, int) { steer(s, in, x, z, 0.3f); }); };
    trek(12, -2, 900);
    trek(-24, -14, 1200);
    trek(20, -14, 1200);
    trek(37.5f, -14, 900);
    CHECK(sv.sanctumPlates == 7);
    {
        Gloomeel& e = s.g.gloomeel();
        auto onBed = [&](float x, float z) {
            p.pos = {x, s.g.world().terrainHeight(x, z) + 0.05f, z};
            p.vel = {};
            p.state = PState::Ground;
            p.yaw = std::atan2(x - e.lair.x, z - e.lair.z);
            s.g.setCameraYaw(p.yaw);
        };
        onBed(0, -4);
        s.run(2);
        CHECK(e.awake);
        for (int round = 0; round < 10 && !e.defeated; ++round) {
            onBed(0, -4);
            p.energy = 100;
            for (int i = 0; i < 400 && e.stunT <= 0; ++i) s.run(1, [](InputState& in, int) { in.held[BTN_SPECIAL] = true; });
            if (e.stunT <= 0) continue;
            Vec3 d = e.head - p.pos;
            p.yaw = std::atan2(-d.x, -d.z);
            for (int i = 0; i < 300 && e.stunT > 0 && !e.defeated; ++i)
                s.run(1, [&](InputState& in, int) { in.held[BTN_ATTACK] = (i % 30) < 2; });
        }
        CHECK(sv.gloomeelDefeated);
    }
    s.g.transformTo(FORM_HEROINE);
    s.place(s.g.world().heartstone.x, s.g.world().heartstone.z + 1.f, 0);
    s.run(5);
    CHECK(sv.tideHeartstone);
    probe("tideHeartstone");

    // ===== 8. Skyreach Isles (Skyroot door) =====
    CHECK(hubGate(s, 0, -8.6f, kPi, REGION_SKY));
    clearEnemies(s);
    {
        const World& w = s.g.world();
        s.place(-6.5f, -2, kPi / 2);
        CHECK(become(FORM_GALECREST));
        s.run(400, [&](InputState& in, int i) {
            in.held[BTN_JUMP] = i < 2 || i > 8;
            if (p.pos.y < 15.f && i < 250) steer(s, in, -12.5f, -2, 0.3f);
            else steer(s, in, -24, -4, 0.3f);
        });
        Vec3 vane = w.vanes[0];
        s.place(vane.x + 4.f, vane.z, kPi / 2);
        s.run(40, [](InputState& in, int i) { in.held[BTN_ATTACK] = i < 2; });
        s.g.transformTo(FORM_HEROINE);
        s.place(2, -1.5f, -kPi / 2);
        CHECK(s.g.transformTo(FORM_STORMTAIL));
        for (int k = 0; k < 4; ++k) {
            p.energy = 100;
            Vec3 d = w.rods[k].tip - p.pos;
            p.yaw = std::atan2(-d.x, -d.z);
            s.run(50, [](InputState& in, int i) { in.held[BTN_SPECIAL] = i < 2; });
        }
        s.g.transformTo(FORM_HEROINE);
        s.place(-1.5f, 4.5f, kPi / 2);
        CHECK(s.g.transformTo(FORM_SPRINGHOP));
        s.run(200, [&](InputState& in, int i) {
            in.held[BTN_SPECIAL] = i < 45;
            if (i > 72 && i < 110) steer(s, in, -4.5f, 4.5f, 1.f);
        });
        s.g.transformTo(FORM_EMBERCLAW);
        p.pos = w.braziers[0] + Vec3{1.2f, 0, 1.2f};
        p.yaw = std::atan2(1.2f, 1.2f);
        s.run(40, [](InputState& in, int i) { in.held[BTN_ATTACK] = i < 2; });
        CHECK(sv.skyBeacons == 7);
    }
    {
        Veilwing& v = s.g.veilwing();
        Vec3 hs = s.g.world().heartstone;
        s.g.transformTo(FORM_HEROINE);
        s.place(hs.x, hs.z + 1.5f, 0);
        s.run(5);
        CHECK(v.awake && !sv.skyHeartstone);
        for (int round = 0; round < 10 && !v.defeated; ++round) {
            s.g.transformTo(FORM_HEROINE);
            s.place(v.centre.x + 1.f, v.centre.z + 1.f, 0);
            CHECK(s.g.transformTo(FORM_LUMISPRITE));
            bool pulsed = false;
            for (int i = 0; i < 900 && v.phase != 2; ++i) {
                p.energy = 100;
                bool close = v.phase == 1 && length(v.pos - p.pos) < 4.f && !pulsed;
                pulsed |= close;
                s.run(1, [&](InputState& in, int) { in.held[BTN_SPECIAL] = close; });
                if (v.phase != 1) pulsed = false;
            }
            if (v.phase != 2) continue;
            s.run(30);
            s.g.transformTo(FORM_HEROINE);
            Vec3 f = normalize(Vec3{v.pos.x - v.centre.x, 0, v.pos.z - v.centre.z} + Vec3{0.01f, 0, 0});
            Vec3 at = v.pos - f * 2.4f;
            s.place(at.x, at.z, std::atan2(-f.x, -f.z));
            s.g.transformTo(FORM_STONEHORN);
            for (int i = 0; i < 300 && v.phase == 2 && !v.defeated; ++i)
                s.run(1, [&](InputState& in, int) { in.held[BTN_ATTACK] = (i % 24) < 2; });
        }
        CHECK(sv.veilwingDefeated);
        s.g.transformTo(FORM_HEROINE);
        s.place(hs.x, hs.z + 1.f, 0);
        s.run(5);
        CHECK(sv.skyHeartstone && s.g.heartstoneCount() == 8);
    probe("skyHeartstone");
    }

    // ===== 9. Briarhold (Rootgate) =====
    CHECK(hubGate(s, 0, 8.6f, 0, REGION_CITADEL));
    clearEnemies(s);
    s.place(0, 29, 0);
    CHECK(become(FORM_BURROWFANG));
    s.run(4, [](InputState& in, int i) { in.held[BTN_SPECIAL] = i < 2; });
    s.run(120, [&](InputState& in, int) { steer(s, in, 0, 21.5f); });
    s.run(4, [](InputState& in, int i) { in.held[BTN_SPECIAL] = i < 2; });
    s.run(30);
    CHECK(!p.burrowed && p.pos.z < 24.5f);
    s.place(0, 20.5f, 0);
    CHECK(become(FORM_LUMISPRITE));
    s.run(400, [&](InputState& in, int) { steer(s, in, 0, 1, 0.5f); });
    CHECK(p.pos.z < 3.5f && p.pos.y > -1.f);
    s.place(0, -1.5f, 0);
    CHECK(become(FORM_CLINGTAIL));
    s.run(480, [&](InputState& in, int) { in.moveY = 1; });
    CHECK(p.pos.y > 8.5f && p.pos.z < -4.f);
    {
        Thornwarden& t = s.g.thornwarden();
        s.g.transformTo(FORM_HEROINE);
        s.place(0, -26, 0);
        s.run(5);
        CHECK(t.awake);
        auto formFor = [](Element e) {
            return e == Element::Fire ? FORM_EMBERCLAW : e == Element::Water ? FORM_ABYSSHELL : e == Element::Storm ? FORM_STORMTAIL : FORM_STONEHORN;
        };
        auto faceIt = [&](Form f) {
            s.g.transformTo(FORM_HEROINE);
            Vec3 at = t.pos + Vec3{0, 0, 2.9f};
            s.place(at.x, at.z, 0);
            s.g.transformTo(f);
            p.yaw = 0;
        };
        for (int round = 0; round < 60 && !t.defeated; ++round) {
            if (t.exposedT > 0) {
                faceIt(FORM_STONEHORN);
                for (int i = 0; i < 360 && t.exposedT > 0 && !t.defeated; ++i)
                    s.run(1, [&](InputState& in, int) { in.held[BTN_ATTACK] = (i % 24) < 2; });
                continue;
            }
            int layers = t.layers;
            Element want = t.wardElement();
            faceIt(formFor(want));
            for (int i = 0; i < 120 && t.layers == layers && t.exposedT <= 0 && t.wardElement() == want; ++i) {
                p.energy = 100;
                s.run(1, [&](InputState& in, int) { in.held[BTN_ATTACK] = (i % 24) < 2; });
            }
        }
        CHECK(sv.thornwardenDefeated);
    probe("thornwardenDefeated");
    }
    s.run(300);
    CHECK(s.g.mode() == Mode::Complete);
    int freed = 0;
    for (int f = FORM_STONEHORN; f < FORM_COUNT; ++f) freed += sv.unlocked[f];
    std::printf("    campaign finished: %d heartstones, %d/14 creatures, %.0f s of game time\n", s.g.heartstoneCount(), freed,
                sv.playTime);
    CHECK(freed == 14 && s.g.heartstoneCount() == 8);
    // Post-game homecoming.
    s.g.setMode(Mode::Playing);
    s.g.enterRegion(REGION_HUB, 0);
    CHECK(sv.bloomed);
    return ok;
}

static const char* gCurrentTest = "";
static void onTestCrash(int sig) {
    std::fprintf(stdout, "\n*** CRASH (signal %d) in test %s\n", sig, gCurrentTest);
    std::fflush(stdout);
    std::_Exit(3);
}

int main(int argc, char** argv) {
    std::setvbuf(stdout, nullptr, _IONBF, 0);  // keep every line even if a test crashes
    std::signal(SIGSEGV, onTestCrash);
    std::signal(SIGABRT, onTestCrash);
    std::signal(SIGFPE, onTestCrash);
    std::signal(SIGILL, onTestCrash);
    std::string filter = argc > 1 ? argv[1] : "";
    bool verbose = std::getenv("K64_TEST_VERBOSE") != nullptr;
    for (auto& t : registry()) {
        if (!filter.empty() && std::string(t.name).find(filter) == std::string::npos) continue;
        gCurrentTest = t.name;
        if (verbose) std::printf("[RUN ] %s\n", t.name);
        bool ok = t.fn();
        std::printf("[%s] %s\n", ok ? "PASS" : "FAIL", t.name);
        (ok ? gPassed : gFailed)++;
    }
    std::printf("\n%d passed, %d failed\n", gPassed, gFailed);
    return gFailed ? 1 : 0;
}

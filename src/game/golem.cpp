// Prism Golem: Crystal Caverns boss (original design, see WORLD_DESIGN.md).
//
// Fight loop: the golem's crystal armour ignores all damage. A Magmaback Quake
// Slam close to it topples it for a few seconds, exposing its molten core, which
// takes damage from any attack (fire counts extra). It sweeps a prism beam (jump
// over it or stay behind the golem), drops crystal shards on marked spots and
// stomps when Fenna is close.
#include "core/log.h"
#include "game/game.h"
#include "render/meshbuild.h"

namespace k64 {
namespace {
Prim gcol(const Vec3& c, const Mat4& xf = Mat4::identity()) {
    Prim p;
    p.color = c;
    p.xf = xf;
    p.uvScale = 0;
    return p;
}
Vec3 fwdOf(float yaw) { return {-std::sin(yaw), 0, -std::cos(yaw)}; }
}  // namespace

void Game::startBossIntro(const char* name, const char* title, const Vec3& at) {
    introName_ = name;
    introTitle_ = title;
    introPos_ = at;
    introMsg_ = message_;
    synth_.play(Sfx::Roar);
    if (!settings_.bossIntros) return;
    mode_ = Mode::BossIntro;
    bossIntroT_ = 0;
    message_.clear();
    messageT_ = 0;
}

void Game::stunGolem(const Vec3& from, float radius) {
    Golem& g = golem_;
    if (region_ != REGION_CAVERNS || !g.awake || g.defeated || g.stunT > 0) return;
    if (lenXZ(g.pos - from) > radius + g.radius) return;
    g.stunT = Golem::kStunTime;
    g.stunDamage = 0;
    g.beamT = -1;
    g.stompWind = -1;
    synth_.play(Sfx::Break);
    burst(g.pos + Vec3{0, 2, 0}, {0.6f, 0.8f, 1.0f}, 40, 7.f, 0.6f, 1.0f);
    showMessage("The Prism Golem topples! Its molten core is exposed. Hit it now!", 3.f);
}

bool Game::hitGolem(const Vec3& pt, float radius, Element el, float dmg) {
    Golem& g = golem_;
    if (region_ != REGION_CAVERNS || !g.awake || g.defeated || dmg <= 0) return false;
    Vec3 core = g.pos + Vec3{0, g.stunT > 0 ? 0.9f : 2.2f, 0};
    if (length(core - pt) > radius + g.radius) return false;
    if (g.stunT <= 0) {
        if (messageT_ <= 0) showMessage("Crystal armour! Something heavy has to knock it over first.", 2.f);
        g.flash = 0.15f;
        return true;
    }
    float mul = el == Element::Fire ? 1.5f : 1.f;
    float take = std::min(dmg * mul, Golem::kStunDamageCap - g.stunDamage);
    if (take <= 0) return true;
    g.hp -= take;
    g.stunDamage += take;
    g.flash = 0.3f;
    synth_.play(Sfx::Hit);
    burst(core, {1.0f, 0.55f, 0.2f}, 10, 4.f, 0.4f, 0.4f);
    if (g.hp <= 0) {
        g.defeated = true;
        save_.golemDefeated = true;
        g.shards.clear();
        synth_.play(Sfx::Heartstone);
        if (settings_.screenShake) shake_ = 0.8f;
        burst(g.pos + Vec3{0, 2, 0}, {0.7f, 0.85f, 1.0f}, 90, 10.f, 0.8f, 1.6f);
        showMessage("The Prism Golem shatters! The Crystal Heartstone is free.", 5.f);
        autosave();
        logf("golem defeated");
    } else if (g.stunDamage >= Golem::kStunDamageCap) {
        g.stunT = std::min(g.stunT, 0.6f);  // it gets back up after a solid beating
    }
    return true;
}

void Game::updateGolem(float dt) {
    Golem& g = golem_;
    if (region_ != REGION_CAVERNS || g.defeated) return;
    g.animTime += dt;
    g.flash = std::max(0.f, g.flash - dt);
    Vec3 toP = p_.pos - g.pos;
    float d = lenXZ(toP);
    bool inArena = p_.pos.x > -46 && p_.pos.x < -30 && p_.pos.z > -48 && p_.pos.z < -30;
    if (!g.awake) {
        if (inArena && save_.obsidianBroken) {
            g.awake = true;
            showMessage("The Prism Golem wakes! Its crystal armour shrugs off every blow...", 5.f);
            synth_.play(Sfx::Break);
            if (settings_.screenShake) shake_ = 0.5f;
            startBossIntro("PRISM GOLEM", "Sleepless guardian of the deep crystal", g.pos);
        }
        return;
    }
    const FormStats& fs = formStats(p_.form);
    // Solid body
    float minD = g.radius + fs.radius;
    if (d < minD && p_.pos.y < g.pos.y + 4.f) {
        Vec3 n = d > 0.01f ? Vec3{toP.x / d, 0, toP.z / d} : Vec3{0, 0, 1};
        p_.pos.x = g.pos.x + n.x * minD;
        p_.pos.z = g.pos.z + n.z * minD;
    }
    // Falling shards (they keep falling even while it is down)
    for (Shard& s : g.shards) {
        s.t += dt;
        if (s.t >= Golem::kShardFall) {
            burst(s.pos + Vec3{0, 0.3f, 0}, {0.7f, 0.85f, 1.0f}, 14, 5.f, 0.4f, 0.5f);
            if (lenXZ(p_.pos - s.pos) < 1.4f && p_.pos.y < s.pos.y + 1.5f) hurtPlayer(1, s.pos);
        }
    }
    g.shards.erase(std::remove_if(g.shards.begin(), g.shards.end(), [](const Shard& s) { return s.t >= Golem::kShardFall; }),
                   g.shards.end());
    if (g.stunT > 0) {
        g.stunT -= dt;
        if (g.stunT <= 0) showMessage("The golem rises again.", 1.5f);
        return;
    }
    // Turn toward Fenna and lumber closer.
    float want = std::atan2(-toP.x, -toP.z);
    float turn = g.beamT >= 1.f ? 0.f : 1.2f;
    g.yaw = wrapAngle(g.yaw + std::clamp(wrapAngle(want - g.yaw), -turn * dt, turn * dt));
    if (d > 5.f && g.beamT < 0 && g.stompWind < 0) {
        Vec3 step = fwdOf(g.yaw) * (1.2f * dt);
        Vec3 np = g.pos + step;
        if (np.x > -44 && np.x < -32 && np.z > -46 && np.z < -32) g.pos = np;
        g.pos.y = world_.terrainHeight(g.pos.x, g.pos.z);
    }
    // Prism beam: wind-up glow, then a sweeping ray at waist height (jump over it).
    g.beamCd -= dt;
    if (g.beamT < 0 && g.beamCd <= 0 && g.stompWind < 0) {
        g.beamT = 0;
        g.beamAngle = g.yaw - 1.0f;
        g.flash = 1.f;
    }
    if (g.beamT >= 0) {
        g.beamT += dt;
        if (g.beamT >= 1.f) {
            g.beamAngle = g.yaw - 1.0f + (g.beamT - 1.f) / 2.5f * 2.0f;
            Vec3 dir = fwdOf(g.beamAngle);
            Vec3 rel = p_.pos - g.pos;
            float along = rel.x * dir.x + rel.z * dir.z;
            float across = std::fabs(rel.x * dir.z - rel.z * dir.x);
            float feet = p_.pos.y - g.pos.y;
            if (along > 0 && along < 16.f && across < 0.6f + fs.radius && feet < 1.0f) hurtPlayer(1, g.pos);
        }
        if (g.beamT > 3.5f) {
            g.beamT = -1;
            g.beamCd = 7.f;
        }
    }
    // Crystal shards dropped around Fenna.
    g.shardCd -= dt;
    if (g.shardCd <= 0) {
        g.shardCd = 5.f;
        static Rng rng(0x5A4D);
        for (int i = 0; i < 3; ++i) {
            Shard s;
            Vec3 at = p_.pos + (i == 0 ? Vec3{} : Vec3{rng.range(-3, 3), 0, rng.range(-3, 3)});
            s.pos = {at.x, world_.terrainHeight(at.x, at.z), at.z};
            g.shards.push_back(s);
        }
        synth_.play(Sfx::Spit);
    }
    // Stomp when close (jump to avoid).
    g.stompCd -= dt;
    if (g.stompWind >= 0) {
        g.stompWind += dt;
        if (g.stompWind > 0.8f) {
            g.stompWind = -1;
            g.stompCd = 3.5f;
            synth_.play(Sfx::Break);
            if (settings_.screenShake) shake_ = 0.35f;
            burst(g.pos + Vec3{0, 0.3f, 0}, {0.6f, 0.7f, 0.9f}, 30, 9.f, 0.7f, 0.6f);
            if (d < 5.f && p_.onGround) hurtPlayer(2, g.pos);
        }
    } else if (g.stompCd <= 0 && d < 4.f && g.beamT < 0) {
        g.stompWind = 0;
        g.flash = 0.8f;
    }
}

void Game::renderGolem(Rasterizer& r) {
    if (region_ != REGION_CAVERNS) return;
    static Mesh body, plates, core, arm, shard;
    if (body.verts.empty()) {
        const Vec3 rock{0.35f, 0.33f, 0.4f}, crystal{0.7f, 0.85f, 1.0f};
        addBox(body, {0.9f, 0.8f, 0.7f}, gcol(rock, Mat4::translate({0, 1.9f, 0})));
        addBox(body, {0.6f, 0.5f, 0.5f}, gcol(rock * 0.9f, Mat4::translate({0, 0.9f, 0})));
        addBox(body, {0.35f, 0.3f, 0.35f}, gcol(rock * 1.1f, Mat4::translate({0, 2.95f, -0.1f})));
        addSphere(body, 0.09f, 4, 3, gcol({0.4f, 0.9f, 1.0f}, Mat4::translate({-0.14f, 3.0f, -0.46f})));
        addSphere(body, 0.09f, 4, 3, gcol({0.4f, 0.9f, 1.0f}, Mat4::translate({0.14f, 3.0f, -0.46f})));
        for (int s = -1; s <= 1; s += 2) {
            addBox(body, {0.28f, 0.45f, 0.3f}, gcol(rock * 0.8f, Mat4::translate({0.45f * s, 0.45f, 0})));
            for (int i = 0; i < 3; ++i)  // crystal spines on the shoulders
                addCylinder(plates, 0.2f, 0.0f, 0.9f + 0.3f * i, 5,
                            gcol(crystal, Mat4::translate({0.75f * s, 2.5f, 0.3f - 0.3f * i}) * Mat4::rotateZ(-0.4f * s)));
        }
        addBox(plates, {0.95f, 0.6f, 0.12f}, gcol(crystal, Mat4::translate({0, 1.95f, -0.75f})));  // chest plate
        addSphere(core, 0.5f, 7, 5, gcol({1.0f, 0.55f, 0.15f}));
        addBox(arm, {0.3f, 0.75f, 0.3f}, gcol(rock, Mat4::translate({0, -0.75f, 0})));
        addCylinder(arm, 0.32f, 0.1f, 0.6f, 5, gcol(crystal, Mat4::translate({0, -1.5f, 0}) * Mat4::rotateX(kPi)));
        addCylinder(shard, 0.25f, 0.0f, 1.3f, 5, gcol(crystal));
    }
    const Golem& g = golem_;
    if (g.defeated) {  // a heap of dull crystal
        DrawParams d;
        d.dynamicLight = true;
        d.tint = {0.5f, 0.55f, 0.6f};
        d.model = Mat4::translate(g.pos) * Mat4::rotateY(g.yaw) * Mat4::rotateX(1.45f) * Mat4::translate({0, -0.6f, 0});
        r.draw(body, d);
        return;
    }
    bool down = g.stunT > 0;
    Mat4 root = Mat4::translate(g.pos) * Mat4::rotateY(g.yaw);
    if (down) root = root * Mat4::rotateX(1.2f) * Mat4::translate({0, -0.4f, 0});
    else root = root * Mat4::translate({0, std::sin(g.animTime * 1.5f) * 0.05f, 0});
    DrawParams d;
    d.dynamicLight = true;
    d.tex = tex_.get(TEX_STONE);
    d.model = root;
    d.tint = {1.5f, 1.5f, 1.65f};  // lit by its own crystals in the dark cave
    if (g.flash > 0) d.tint = lerp(d.tint, Vec3{2.2f, 2.6f, 3.0f}, g.flash);
    r.draw(body, d);
    DrawParams p = d;
    p.tex = tex_.get(TEX_CRYSTAL);
    if (down) p.model = root * Mat4::translate({0, 0.3f, 0.4f}) * Mat4::rotateX(-0.5f);  // plates pop loose
    r.draw(plates, p);
    for (int s = -1; s <= 1; s += 2) {
        float swing = down ? 0.9f : (g.stompWind >= 0 ? -2.4f * std::min(1.f, g.stompWind / 0.6f) : std::sin(g.animTime * 2 + s) * 0.2f);
        DrawParams a = d;
        a.model = root * Mat4::translate({1.15f * s, 2.4f, 0}) * Mat4::rotateX(swing);
        r.draw(arm, a);
    }
    // core glows through the chest; bright when exposed
    DrawParams c;
    c.model = root * Mat4::translate({0, 1.95f, -0.2f});
    c.tint = down ? Vec3{1.6f, 1.4f, 1.2f} : Vec3{0.6f, 0.5f, 0.5f};
    r.draw(core, c);
    if (down) r.billboard(g.pos + Vec3{0, 1.0f, 0}, 2.6f + 0.3f * std::sin(time_ * 10), {1, 0.55f, 0.2f}, 0.6f, Blend::Additive, tex_.get(TEX_SPARK));
    // prism beam
    if (g.beamT >= 0) {
        Vec3 eye = g.pos + Vec3{0, 3.0f, 0} + fwdOf(g.yaw) * 0.5f;
        if (g.beamT < 1.f) {
            r.billboard(eye, 1.f + 2.f * g.beamT, {0.6f, 0.9f, 1.0f}, 0.7f, Blend::Additive, tex_.get(TEX_SPARK));
        } else {
            Vec3 dir = fwdOf(g.beamAngle);
            for (int i = 0; i < 26; ++i) {
                float t = 0.6f * i;
                Vec3 q = g.pos + dir * (1.5f + t) + Vec3{0, 0.7f, 0};
                Vec3 hue{0.5f + 0.5f * std::sin(i * 0.5f + time_ * 8), 0.5f + 0.5f * std::sin(i * 0.5f + 2.1f), 1.0f};
                r.billboard(q, 0.9f, hue, 0.8f, Blend::Additive, tex_.get(TEX_SPARK));
            }
        }
    }
    // shard markers and falling shards
    for (const Shard& s : g.shards) {
        float k = s.t / Golem::kShardFall;
        r.billboard(s.pos + Vec3{0, 0.1f, 0}, 1.2f + k, {0.6f, 0.8f, 1.0f}, 0.25f + 0.4f * k, Blend::Additive, tex_.get(TEX_SPARK));
        DrawParams sd;
        sd.dynamicLight = true;
        sd.tex = tex_.get(TEX_CRYSTAL);
        sd.model = Mat4::translate(s.pos + Vec3{0, 9.f * (1.f - k) + 1.3f, 0}) * Mat4::rotateX(kPi);
        r.draw(shard, sd);
    }
}

}  // namespace k64

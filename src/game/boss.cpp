// Bramble Matriarch: Enchanted Forest boss (original design, see WORLD_DESIGN.md).
#include "core/log.h"
#include "game/game.h"
#include "render/meshbuild.h"

namespace k64 {
namespace {
Prim col(const Vec3& c, const Mat4& xf = Mat4::identity()) {
    Prim p;
    p.color = c;
    p.xf = xf;
    p.uvScale = 0;
    return p;
}
}  // namespace

bool Game::hitBoss(const Vec3& pt, float radius, Element el, float dmg) {
    if (boss_.defeated || !boss_.awake) return false;
    bool hit = false;
    for (int i = 0; i < 3; ++i) {
        Bulb& b = boss_.bulbs[i];
        if (b.destroyed || b.flash > 0) continue;
        if (length(boss_.bulbPos(i) - pt) > radius + 0.9f) continue;
        hit = true;
        b.flash = 0.2f;
        if (b.armored) {
            synth_.play(Sfx::Hit);
            if (messageT_ <= 0) showMessage("The bark is too thick. Something heavy could crack it open.", 2.5f);
            continue;
        }
        if (el != Element::Fire) {
            if (messageT_ <= 0) showMessage("The seed bulb shrugs that off. It looks very dry...", 2.f);
            continue;
        }
        b.hp -= dmg;
        burst(boss_.bulbPos(i), {1, 0.5f, 0.1f}, 4, 3.f, 0.4f, 0.4f);
        if (b.hp <= 0) {
            b.destroyed = true;
            synth_.play(Sfx::EnemyDie);
            burst(boss_.bulbPos(i), {0.9f, 0.4f, 0.6f}, 40, 7.f, 0.6f, 1.0f);
            boss_.flash = 0.6f;
            if (settings_.screenShake) shake_ = 0.4f;
            if (boss_.alive() > 0) {
                showMessage(std::to_string(boss_.alive()) + (boss_.alive() == 1 ? " seed bulb left!" : " seed bulbs left!"), 2.5f);
            } else {
                boss_.defeated = true;
                save_.bossDefeated = true;
                synth_.play(Sfx::Rescue);
                burst(boss_.pos + Vec3{0, 2, 0}, {0.6f, 1, 0.5f}, 120, 10.f, 0.8f, 2.f);
                for (Enemy& e : enemies_)
                    if (e.alive && length(e.pos - boss_.pos) < 25) { e.alive = false; burst(e.pos, {0.6f, 0.3f, 0.5f}, 10, 4, 0.4f, 0.6f); }
                showMessage("The Bramble Matriarch withers! The thorns sealing the Heartstone are gone.", 6.f);
                if (p_.form != FORM_HEROINE) save_.progress[p_.form].xp += 30;
                autosave();
                logf("boss defeated");
            }
        }
    }
    return hit;
}

void Game::updateBoss(float dt) {
    Boss& b = boss_;
    if (b.defeated) return;
    b.animTime += dt;
    b.flash = std::max(0.f, b.flash - dt);
    for (Bulb& bl : b.bulbs) {
        bl.flash = std::max(0.f, bl.flash - dt);
        if (!bl.armored && !bl.destroyed) {
            bl.regrow -= dt;
            if (bl.regrow <= 0) { bl.armored = true; bl.hp = 3; }
        }
    }
    const FormStats& fs = formStats(p_.form);
    Vec3 toP = p_.pos - b.pos;
    float d = lenXZ(toP);
    if (!b.awake) {
        if (d < 15.f) {
            b.awake = true;
            showMessage("The Bramble Matriarch awakens! Crack her bark, then burn the seed bulbs.", 5.f);
            if (settings_.bossIntros) {
                mode_ = Mode::BossIntro;
                bossIntroT_ = 0;
                message_.clear();
                messageT_ = 0;
            }
            synth_.play(Sfx::Break);
            if (settings_.screenShake) shake_ = 0.5f;
        }
        return;
    }
    // Solid body: push the player out.
    float minD = b.radius + fs.radius;
    if (d < minD && p_.pos.y < b.pos.y + 4.f) {
        Vec3 n = d > 0.01f ? Vec3{toP.x / d, 0, toP.z / d} : Vec3{0, 0, 1};
        p_.pos.x = b.pos.x + n.x * minD;
        p_.pos.z = b.pos.z + n.z * minD;
        if (p_.state == PState::Charge) {
            // Boulder Charge cracks the bark on the bulb facing Fenna.
            int best = -1;
            float bestD = 1e9f;
            for (int i = 0; i < 3; ++i) {
                if (b.bulbs[i].destroyed || !b.bulbs[i].armored) continue;
                float dd = lenXZ(b.bulbPos(i) - p_.pos);
                if (dd < bestD) { bestD = dd; best = i; }
            }
            synth_.play(Sfx::Break);
            if (settings_.screenShake) shake_ = 0.5f;
            if (best >= 0) {
                b.bulbs[best].armored = false;
                b.bulbs[best].regrow = 9.f;
                burst(b.bulbPos(best), {0.55f, 0.4f, 0.25f}, 30, 6.f, 0.6f, 1.0f);
                showMessage("Crack! A seed bulb is exposed. Burn it before the bark regrows!", 3.f);
            }
            b.stagger = 2.0f;
            p_.vel = n * 6.f;
            p_.vel.y = 4.f;
            p_.state = PState::Hurt;
            p_.stateT = 0;
        }
    }
    if (b.stagger > 0) {
        b.stagger -= dt;
        return;
    }
    // Slowly turn: the bulbs rotate around, so players must reposition.
    b.yaw = wrapAngle(b.yaw + dt * 0.35f);

    // Slam shockwave when Fenna is close (jump to avoid).
    b.slamCd -= dt;
    if (b.slamWind >= 0) {
        b.slamWind += dt;
        if (b.slamWind > 0.9f) {
            b.slamWind = -1;
            b.slamCd = 4.f;
            synth_.play(Sfx::Break);
            if (settings_.screenShake) shake_ = 0.35f;
            for (int i = 0; i < 24; ++i) {
                float a = i * 2 * kPi / 24;
                Particle pa;
                pa.pos = b.pos + Vec3{std::cos(a) * 2.5f, 0.3f, std::sin(a) * 2.5f};
                pa.vel = Vec3{std::cos(a) * 9, 1, std::sin(a) * 9};
                pa.color = {0.7f, 0.5f, 0.3f};
                pa.life = pa.maxLife = 0.6f;
                pa.size = 0.9f;
                particles_.push_back(pa);
            }
            if (d < 7.5f && p_.onGround) hurtPlayer(2, b.pos);
        }
    } else if (b.slamCd <= 0 && d < 6.5f) {
        b.slamWind = 0;
        b.flash = 0.9f;
    }
    // Thorn volley at range.
    b.volleyCd -= dt;
    if (b.volleyCd <= 0 && d > 5.f && d < 26.f) {
        b.volleyCd = 3.2f;
        Vec3 from = b.pos + Vec3{0, 3.2f, 0};
        Vec3 aim = normalize(p_.pos + Vec3{0, fs.height * 0.5f, 0} - from);
        Vec3 side = normalize(cross(aim, Vec3{0, 1, 0}));
        for (int i = -1; i <= 1; ++i)
            projectiles_.push_back({from, normalize(aim + side * (0.18f * i)) * 13.f, 2.5f, 1.f, 0.35f, Element::Plant, false, 3});
        synth_.play(Sfx::Spit);
    }
    // Summon a minion now and then.
    b.summonCd -= dt;
    if (b.summonCd <= 0) {
        b.summonCd = 12.f;
        int near = 0;
        for (Enemy& e : enemies_) near += e.alive && length(e.pos - b.pos) < 20;
        if (near < 2) {
            Enemy e;
            float a = b.animTime;
            e.pos = e.home = b.pos + Vec3{std::cos(a) * 4.f, 0, std::sin(a) * 4.f};
            e.pos.y = world_.terrainHeight(e.pos.x, e.pos.z);
            e.hp = 2;
            enemies_.push_back(e);
            burst(e.pos, {0.6f, 0.3f, 0.5f}, 12, 3, 0.4f, 0.6f);
        }
    }
}

void Game::renderBoss(Rasterizer& r) {
    if (!world_.hasBoss) return;
    static Mesh body, crown, bulb, bark;
    if (body.verts.empty()) {
        addCylinder(body, 2.2f, 1.6f, 3.2f, 9, col({0.42f, 0.3f, 0.22f}));
        addCylinder(body, 2.6f, 2.2f, 0.5f, 9, col({0.3f, 0.22f, 0.16f}));
        addSphere(body, 0.35f, 5, 4, col({1, 0.85f, 0.2f}, Mat4::translate({-0.6f, 2.5f, -1.75f})));
        addSphere(body, 0.35f, 5, 4, col({1, 0.85f, 0.2f}, Mat4::translate({0.6f, 2.5f, -1.75f})));
        Rng rng(31);
        for (int i = 0; i < 12; ++i) {
            float a = i * 2 * kPi / 12;
            Mat4 xf = Mat4::translate({std::cos(a) * 1.3f, 3.1f, std::sin(a) * 1.3f}) * Mat4::rotateY(-a) *
                      Mat4::rotateZ(-0.5f - rng.range(0, 0.4f));
            addCylinder(crown, 0.3f, 0.0f, rng.range(1.2f, 2.2f), 4, col({0.55f, 0.25f, 0.4f}, xf));
        }
        addSphere(crown, 0.9f, 7, 5, col({0.85f, 0.35f, 0.55f}, Mat4::translate({0, 3.6f, 0})));
        addSphere(bulb, 0.7f, 7, 5, col({1.0f, 0.75f, 0.35f}));
        addBox(bark, {0.85f, 0.8f, 0.85f}, col({0.4f, 0.28f, 0.18f}));
        for (int i = 0; i < 6; ++i)
            addCylinder(bark, 0.15f, 0.0f, 0.6f, 3, col({0.6f, 0.5f, 0.35f}, Mat4::rotateY(i * 1.05f) * Mat4::translate({0.6f, 0.3f, 0}) * Mat4::rotateZ(-1.2f)));
    }
    if (boss_.defeated) {
        DrawParams d;
        d.dynamicLight = true;
        d.tint = {0.5f, 0.5f, 0.45f};
        d.model = Mat4::translate(boss_.pos) * Mat4::scale({1, 0.35f, 1});
        r.draw(body, d);
        return;
    }
    float breathe = 1.f + 0.03f * std::sin(boss_.animTime * 2.f);
    float lean = boss_.slamWind >= 0 ? -0.25f * boss_.slamWind : (boss_.stagger > 0 ? 0.15f * std::sin(boss_.animTime * 20) : 0.f);
    Mat4 root = Mat4::translate(boss_.pos) * Mat4::rotateY(std::atan2(-(p_.pos.x - boss_.pos.x), -(p_.pos.z - boss_.pos.z))) *
                Mat4::rotateX(lean) * Mat4::scale({breathe, 1.f / breathe, breathe});
    DrawParams d;
    d.dynamicLight = true;
    if (boss_.flash > 0) d.tint = lerp(Vec3{1, 1, 1}, Vec3{2.5f, 1.5f, 1.5f}, saturate(boss_.flash * 2));
    d.model = root;
    r.draw(body, d);
    d.model = root * Mat4::rotateY(boss_.animTime * 0.2f);
    r.draw(crown, d);
    for (int i = 0; i < 3; ++i) {
        const Bulb& bl = boss_.bulbs[i];
        if (bl.destroyed) continue;
        DrawParams bd;
        bd.dynamicLight = true;
        float pulse = 1.f + 0.08f * std::sin(boss_.animTime * 5 + i);
        bd.model = Mat4::translate(boss_.bulbPos(i)) * Mat4::scale({pulse, pulse, pulse});
        if (bl.flash > 0) bd.tint = {2.5f, 2.f, 1.5f};
        if (bl.armored) {
            bd.model = bd.model * Mat4::rotateY(boss_.yaw + i * 2.f * kPi / 3.f);
            r.draw(bark, bd);
        } else {
            float burn = 1.f - bl.hp / 3.f;
            bd.tint = bd.tint * lerp(Vec3{1, 1, 1}, Vec3{1.4f, 0.5f, 0.2f}, burn);
            r.draw(bulb, bd);
            r.billboard(boss_.bulbPos(i), 1.8f, {1, 0.8f, 0.4f}, 0.25f + 0.15f * std::sin(boss_.animTime * 8), Blend::Additive,
                        tex_.get(TEX_SPARK));
        }
    }
}

}  // namespace k64

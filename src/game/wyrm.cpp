// Cinder Wyrm: Molten Highlands boss (original design, see WORLD_DESIGN.md).
//
// A long serpent of molten rock that rises out of the lava river beside the Ember Mesa and
// leans its head over the rim. Its glowing crust shrugs off blows and fire. Water or frost
// cools the crust to stone; the head then slumps onto the mesa, stunned, and any blow
// cracks it. It spits magma at Fenna. Its heat holds a seal over the Ember Heartstone.
#include "core/log.h"
#include "game/game.h"
#include "render/meshbuild.h"

namespace k64 {
namespace {
Prim wcol(const Vec3& c, const Mat4& xf = Mat4::identity()) {
    Prim p;
    p.color = c;
    p.xf = xf;
    p.uvScale = 0;
    return p;
}
}  // namespace

Vec3 Game::wyrmHead() const {
    const Wyrm& w = wyrm_;
    if (w.cooledT > 0) return {w.base.x, Wyrm::kMesaY + 0.6f, w.base.z - 6.5f};  // slumped on the rim
    float sway = std::sin(w.animTime * 0.9f) * 2.5f;
    float rise = w.awake ? 1.f : 0.f;
    return {w.base.x + sway, lerp(-1.f, Wyrm::kMesaY + 3.f + std::sin(w.animTime * 1.3f) * 0.6f, rise), w.base.z - 5.f};
}

bool Game::hitWyrm(const Vec3& pt, float radius, Element el, float dmg) {
    Wyrm& w = wyrm_;
    if (region_ != REGION_HIGHLANDS || !w.awake || w.defeated || dmg <= 0) return false;
    // Anywhere along the neck counts, from the lava up to the head.
    Vec3 a{w.base.x, 0.f, w.base.z}, b = wyrmHead();
    Vec3 ab = b - a;
    float t = saturate(dot(pt - a, ab) / std::max(0.01f, dot(ab, ab)));
    if (length(a + ab * t - pt) > radius + Wyrm::kRadius) return false;
    if (w.hitCd > 0) return true;
    w.hitCd = 0.1f;
    if (w.cooledT <= 0) {
        if (el == Element::Water || el == Element::Ice) {
            w.heat = std::max(0.f, w.heat - 0.08f);
            burst(pt, {0.85f, 0.85f, 0.9f}, 6, 3.f, 0.5f, 0.6f);  // hissing steam
            synth_.play(Sfx::Melt);
            if (w.heat <= 0) {
                w.cooledT = Wyrm::kCooled;
                w.cooledDamage = 0;
                synth_.play(Sfx::Break);
                if (settings_.screenShake) shake_ = 0.4f;
                burst(wyrmHead(), {0.6f, 0.6f, 0.65f}, 50, 6.f, 0.7f, 1.2f);
                showMessage("Its crust cools to stone and the Cinder Wyrm slumps onto the rim! Strike its head!", 3.f);
            }
        } else if (messageT_ <= 0) {
            showMessage("The molten crust shrugs it off. Cool it down with water or frost!", 2.f);
        }
        w.flash = 0.1f;
        return true;
    }
    if (el == Element::Fire) {
        if (messageT_ <= 0) showMessage("Fire only warms it back up!", 1.5f);
        return true;
    }
    float take = std::min(dmg * (el == Element::Earth ? 1.5f : 1.f), Wyrm::kCoolCap - w.cooledDamage);
    if (take <= 0) return true;
    w.hp -= take;
    w.cooledDamage += take;
    w.flash = 0.3f;
    synth_.play(Sfx::Hit);
    burst(wyrmHead(), {0.6f, 0.55f, 0.5f}, 10, 4.f, 0.5f, 0.5f);
    if (w.hp <= 0) {
        w.defeated = true;
        save_.wyrmDefeated = true;
        synth_.play(Sfx::Heartstone);
        if (settings_.screenShake) shake_ = 0.8f;
        burst(wyrmHead(), {1.0f, 0.5f, 0.2f}, 90, 10.f, 0.8f, 1.6f);
        for (Box& bx : world_.boxes)
            if (bx.kind == BoxKind::Crust) bx.alive = true;
        showMessage("The Cinder Wyrm cools for good! Its stony coils form a stair down to the shore, and the seal on the Heartstone breaks.", 6.f);
        autosave();
        logf("cinder wyrm defeated");
    }
    return true;
}

void Game::updateWyrm(float dt) {
    Wyrm& w = wyrm_;
    if (region_ != REGION_HIGHLANDS || w.defeated) return;
    w.animTime += dt;
    w.flash = std::max(0.f, w.flash - dt);
    w.hitCd = std::max(0.f, w.hitCd - dt);
    if (!w.awake) {
        // It rises when someone stands on the mesa near the rim.
        if (p_.pos.y > Wyrm::kMesaY - 1.f && lenXZ(p_.pos - Vec3{w.base.x, 0, w.base.z - 6.f}) < Wyrm::kWakeR) {
            w.awake = true;
            synth_.play(Sfx::Break);
            showMessage("The lava heaves... the Cinder Wyrm rises over the rim!", 4.f);
            startBossIntro("CINDER WYRM", "Molten serpent of the lava river", wyrmHead());
        }
        return;
    }
    if (w.cooledT > 0) {
        w.cooledT -= dt;
        if (w.cooledT <= 0 || w.cooledDamage >= Wyrm::kCoolCap) {
            w.cooledT = 0;
            w.heat = 1.f;
            showMessage("The Cinder Wyrm's crust blazes up again!", 1.5f);
            burst(wyrmHead(), {1.0f, 0.55f, 0.15f}, 30, 4.f, 0.5f, 0.6f);
        }
        return;
    }
    w.heat = std::min(1.f, w.heat + 0.04f * dt);  // slowly reheats if left alone
    // Spit magma globs at Fenna.
    w.spitCd -= dt;
    if (w.spitCd <= 0) {
        w.spitCd = 2.6f;
        Vec3 from = wyrmHead() + Vec3{0, -0.3f, 0.f};
        Vec3 to = p_.pos + Vec3{0, 0.6f, 0} - from;
        projectiles_.push_back({from, normalize(to) * 12.f, 2.5f, 1.f, 0.5f, Element::Fire, false, 1});
        synth_.play(Sfx::Spit);
    }
}

void Game::renderWyrm(Rasterizer& r) {
    if (region_ != REGION_HIGHLANDS) return;
    static Mesh seg, head;
    if (seg.verts.empty()) {
        addSphere(seg, 1.f, 8, 5, wcol({1, 1, 1}));
        const Vec3 rock{0.3f, 0.22f, 0.2f}, eye{1.0f, 0.9f, 0.4f};
        addSphere(head, 1.3f, 9, 6, wcol(rock, Mat4::scale({1.0f, 0.8f, 1.4f})));
        addCylinder(head, 0.25f, 0.0f, 1.0f, 5, wcol(rock * 0.8f, Mat4::translate({-0.6f, 0.7f, 0.5f}) * Mat4::rotateX(-0.6f)));  // horns
        addCylinder(head, 0.25f, 0.0f, 1.0f, 5, wcol(rock * 0.8f, Mat4::translate({0.6f, 0.7f, 0.5f}) * Mat4::rotateX(-0.6f)));
        addSphere(head, 0.2f, 5, 4, wcol(eye, Mat4::translate({-0.55f, 0.35f, -1.1f})));
        addSphere(head, 0.2f, 5, 4, wcol(eye, Mat4::translate({0.55f, 0.35f, -1.1f})));
        addBox(head, {0.7f, 0.08f, 0.5f}, wcol({1.0f, 0.5f, 0.15f}, Mat4::translate({0, -0.35f, -1.1f})));  // glowing jaw line
    }
    const Wyrm& w = wyrm_;
    if (w.defeated || !w.awake) return;
    Vec3 a{w.base.x, -1.f, w.base.z}, b = wyrmHead();
    // Crust colour: molten orange when hot, grey stone when cooled.
    float hot = w.cooledT > 0 ? 0.f : w.heat;
    Vec3 crust = lerp(Vec3{0.45f, 0.42f, 0.42f}, Vec3{1.0f, 0.45f, 0.12f}, hot);
    if (w.flash > 0) crust = lerp(crust, Vec3{1.6f, 1.6f, 1.6f}, w.flash * 2.f);
    for (int i = 0; i < 9; ++i) {
        float t = i / 8.f;
        // the neck arcs up out of the lava and over toward the rim
        Vec3 q = lerp(a, b, t) + Vec3{0, std::sin(t * kPi) * 2.f, std::sin(t * kPi) * 1.5f};
        float rad = lerp(1.6f, 1.0f, t);
        DrawParams d;
        d.dynamicLight = true;
        d.tint = crust;
        d.model = Mat4::translate(q) * Mat4::scale({rad, rad, rad});
        r.draw(seg, d);
        if (hot > 0.3f && (i + int(time_ * 4)) % 3 == 0)
            r.billboard(q + Vec3{0, rad * 0.8f, 0}, 0.8f, {1.0f, 0.6f, 0.2f}, 0.6f * hot, Blend::Additive, tex_.get(TEX_SPARK));
    }
    DrawParams h;
    h.dynamicLight = true;
    h.tint = lerp(Vec3{1, 1, 1}, Vec3{1.4f, 0.9f, 0.6f}, hot);
    if (w.flash > 0) h.tint = Vec3{2.f, 2.f, 2.f};
    Vec3 look = p_.pos - b;
    float yaw = std::atan2(-look.x, -look.z);
    h.model = Mat4::translate(b) * Mat4::rotateY(yaw) * Mat4::rotateX(w.cooledT > 0 ? -0.3f : 0.15f);
    r.draw(head, h);
}

}  // namespace k64

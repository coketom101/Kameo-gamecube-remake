// Veilwing: Skyreach Isles boss (original design, see WORLD_DESIGN.md).
//
// A great ray that swims through the sky around the Crown, wrapped in a veil of whirling
// cloud. Blows pass straight through the veil. Light burns it away: a Lumisprite flare,
// or a Radiant Pulse as it swoops low over the Crown, and the bare ray tumbles onto the
// stones, stunned, for a few seconds of free hits. Its veil also wraps the Sky Heartstone.
#include "core/log.h"
#include "game/game.h"
#include "render/meshbuild.h"

namespace k64 {
namespace {
Prim vcol(const Vec3& c, const Mat4& xf = Mat4::identity()) {
    Prim p;
    p.color = c;
    p.xf = xf;
    p.uvScale = 0;
    return p;
}
Vec3 ringPoint(const Veilwing& v) {
    return v.centre + Vec3{std::cos(v.angle) * Veilwing::kRing, Veilwing::kHigh, std::sin(v.angle) * Veilwing::kRing};
}
void moveToward(Vec3& p, const Vec3& to, float step) {
    Vec3 d = to - p;
    float l = length(d);
    p = l <= step ? to : p + d * (step / l);
}
}  // namespace

bool Game::hitVeilwing(const Vec3& pt, float radius, Element el, float dmg) {
    Veilwing& v = veil_;
    if (region_ != REGION_SKY || !v.awake || v.defeated || dmg <= 0) return false;
    Vec3 d = pt - v.pos;
    if (lenXZ(d) > radius + Veilwing::kRadius + 0.6f || std::fabs(d.y) > radius + 1.2f) return false;
    if (v.hitCd > 0) return true;
    v.hitCd = 0.1f;
    v.flash = 0.12f;
    if (v.phase != 2) {
        if (el != Element::Light) {
            synth_.play(Sfx::Hit);
            if (messageT_ <= 0) showMessage("It passes straight through a veil of cloud. Only light could burn the veil away.", 2.f);
            return true;
        }
        // The veil burns off and the bare ray tumbles onto the Crown.
        v.phase = 2;
        v.stunT = Veilwing::kStun;
        v.stunDamage = 0;
        Vec3 off = v.pos - v.centre;
        off.y = 0;
        float l = length(off);
        if (l > 3.2f) off = off * (3.2f / l);  // inside the ring of standing stones
        v.to = v.centre + off;
        synth_.play(Sfx::Break);
        if (settings_.screenShake) shake_ = 0.4f;
        burst(v.pos, {1.0f, 0.98f, 0.85f}, 50, 6.f, 0.6f, 1.0f);
        showMessage("The light burns its cloud veil away! The Veilwing tumbles onto the Crown. Hit it!", 3.f);
        return true;
    }
    float take = std::min(dmg * (el == Element::Earth ? 1.5f : 1.f), Veilwing::kStunCap - v.stunDamage);
    if (take <= 0) return true;
    v.hp -= take;
    v.stunDamage += take;
    v.flash = 0.3f;
    synth_.play(Sfx::Hit);
    burst(v.pos, {0.8f, 0.85f, 1.0f}, 10, 4.f, 0.4f, 0.4f);
    if (v.hp <= 0) {
        v.defeated = true;
        save_.veilwingDefeated = true;
        synth_.play(Sfx::Heartstone);
        if (settings_.screenShake) shake_ = 0.8f;
        burst(v.pos, {0.9f, 0.95f, 1.0f}, 90, 9.f, 0.8f, 1.6f);
        burst(world_.heartstone, {0.9f, 0.95f, 1.0f}, 40, 5.f, 0.6f, 1.2f);
        showMessage("The Veilwing beats away into the clouds and the whirling veil around the Heartstone blows apart.", 5.f);
        autosave();
        logf("veilwing defeated");
    }
    return true;
}

void Game::updateVeilwing(float dt) {
    Veilwing& v = veil_;
    if (region_ != REGION_SKY || v.defeated) return;
    v.animTime += dt;
    v.flash = std::max(0.f, v.flash - dt);
    v.hitCd = std::max(0.f, v.hitCd - dt);
    const FormStats& fs = formStats(p_.form);
    Vec3 pc = p_.pos + Vec3{0, 0.6f, 0};
    if (!v.awake) {
        v.angle += 0.4f * dt;
        v.pos = ringPoint(v);
        v.yaw = -v.angle;
        // It notices anyone who sets foot on the Crown.
        if (lenXZ(p_.pos - v.centre) < 8.f && p_.pos.y > v.centre.y - 1.f) {
            v.awake = true;
            v.swoopCd = 3.f;
            synth_.play(Sfx::Charge);
            showMessage("The clouds around the Crown stir... the Veilwing glides out of them!", 4.f);
            startBossIntro("VEILWING", "Cloud-veiled ray of the Crown", v.pos);
        }
        return;
    }
    v.phaseT += dt;
    switch (v.phase) {
        case 0: {  // circling high around the Crown
            v.angle += 0.6f * dt;
            moveToward(v.pos, ringPoint(v), 8.f * dt);
            v.yaw = -v.angle;  // tangent to the circle
            v.swoopCd -= dt;
            if (v.swoopCd <= 0) {
                Vec3 dir = pc - v.pos;
                dir.y = 0;
                float l = length(dir);
                dir = l > 0.1f ? dir / l : Vec3{-std::cos(v.angle), 0, -std::sin(v.angle)};
                v.from = v.pos;
                v.to = v.pos + dir * (2.f * Veilwing::kRing);
                v.to.y = v.centre.y + Veilwing::kHigh;
                v.phase = 1;
                v.phaseT = 0;
                v.bit = false;
                synth_.play(Sfx::Charge);
            }
            break;
        }
        case 1: {  // a long low swoop across the Crown
            float t = std::min(1.f, v.phaseT / Veilwing::kSwoop);
            v.pos = lerp(v.from, v.to, t);
            v.pos.y -= (Veilwing::kHigh - 1.3f) * std::sin(t * kPi);
            Vec3 d = v.to - v.from;
            v.yaw = std::atan2(-d.x, -d.z);
            if (!v.bit && length(v.pos - pc) < Veilwing::kRadius + fs.radius) {
                v.bit = true;
                hurtPlayer(1, v.pos);
            }
            if (t >= 1.f) {
                v.angle = std::atan2(v.to.z - v.centre.z, v.to.x - v.centre.x);
                v.phase = 0;
                v.phaseT = 0;
                v.swoopCd = 4.f;
            }
            break;
        }
        case 2: {  // bare and stunned on the Crown
            Vec3 ground = v.to;
            ground.y = world_.terrainHeight(v.to.x, v.to.z) + 0.5f;
            moveToward(v.pos, ground, 9.f * dt);
            v.stunT -= dt;
            if (v.stunT <= 0 || v.stunDamage >= Veilwing::kStunCap) {
                v.stunT = 0;
                v.phase = 3;
                v.phaseT = 0;
                burst(v.pos, {0.95f, 0.97f, 1.0f}, 30, 4.f, 0.6f, 1.0f);
                showMessage("Cloud gathers around the Veilwing again and it lifts back into the sky!", 1.5f);
            }
            break;
        }
        default: {  // rising back to its circle
            v.angle += 0.6f * dt;
            moveToward(v.pos, ringPoint(v), 6.f * dt);
            if (length(v.pos - ringPoint(v)) < 0.5f || v.phaseT > 3.f) {
                v.phase = 0;
                v.phaseT = 0;
                v.swoopCd = 3.5f;
            }
            break;
        }
    }
}

void Game::renderVeilwing(Rasterizer& r) {
    if (region_ != REGION_SKY) return;
    const Veilwing& v = veil_;
    if (v.defeated) return;
    static Mesh body, wing, tail;
    if (body.verts.empty()) {
        const Vec3 back{0.36f, 0.42f, 0.6f}, belly{0.88f, 0.9f, 0.95f};
        addSphere(body, 1.f, 10, 6, vcol(back, Mat4::scale({1.3f, 0.38f, 1.6f})));
        addSphere(body, 1.f, 10, 6, vcol(belly, Mat4::translate({0, -0.08f, 0.05f}) * Mat4::scale({1.15f, 0.3f, 1.45f})));
        for (int sd = -1; sd <= 1; sd += 2) {
            addSphere(body, 0.16f, 6, 4, vcol({1.0f, 0.95f, 0.6f}, Mat4::translate({0.55f * sd, 0.22f, -1.15f})));
            addBox(body, {0.08f, 0.06f, 0.35f}, vcol(back * 0.8f, Mat4::translate({0.45f * sd, -0.05f, -1.65f})));  // head fins
        }
        // A wing: a flat tapered sail from the root (x = 0) outward along +x.
        addBox(wing, {1.4f, 0.07f, 0.9f}, vcol(back, Mat4::translate({1.4f, 0, 0.2f})));
        addBox(wing, {0.8f, 0.06f, 0.5f}, vcol(back * 1.15f, Mat4::translate({3.1f, 0, 0.55f})));
        addCylinder(tail, 0.12f, 0.03f, 3.2f, 5, vcol(back, Mat4::rotateX(kPi / 2)));
    }
    bool bare = v.phase == 2;
    DrawParams d;
    d.dynamicLight = true;
    Mat4 root = Mat4::translate(v.pos) * Mat4::rotateY(v.yaw) * Mat4::rotateZ(bare ? 0.25f : 0.f) * Mat4::scale({1.4f, 1.4f, 1.4f});
    if (v.flash > 0) d.tint = {2.f, 2.f, 2.f};
    if (!bare) {  // veiled: a pale, half-seen shape
        d.blend = Blend::Alpha;
        d.alpha = 0.55f;
        d.depthWrite = false;
        d.tint = d.tint * Vec3{1.5f, 1.5f, 1.6f};
    }
    d.model = root;
    r.draw(body, d);
    float flap = bare ? -0.15f + 0.05f * std::sin(v.animTime * 3.f) : 0.35f * std::sin(v.animTime * (v.phase == 1 ? 4.f : 2.2f));
    for (int sd = -1; sd <= 1; sd += 2) {
        DrawParams w = d;
        w.model = root * Mat4::translate({0.9f * sd, 0, 0}) * Mat4::scale({float(sd), 1, 1}) * Mat4::rotateZ(flap);
        w.cull = false;
        r.draw(wing, w);
    }
    DrawParams t = d;
    t.model = root * Mat4::translate({0, 0, 1.5f}) * Mat4::rotateY(0.3f * std::sin(v.animTime * 2.f));
    r.draw(tail, t);
    if (!bare)  // the veil: drifting cloud puffs wrapped around it
        for (int i = 0; i < 10; ++i) {
            float a = i * 0.628f + v.animTime * 0.8f;
            Vec3 q = v.pos + Vec3{std::cos(a) * 2.6f, std::sin(a * 1.7f) * 0.6f, std::sin(a) * 2.2f};
            r.billboard(q, 2.2f, {1.0f, 1.0f, 1.0f}, 0.45f, Blend::Alpha, tex_.get(TEX_CLOUD));
        }
    else
        for (int i = 0; i < 3; ++i) {  // stars of a hard landing
            float a = time_ * 3.f + i * 2.1f;
            r.billboard(v.pos + Vec3{std::cos(a) * 1.2f, 1.0f, std::sin(a) * 1.2f}, 0.5f, {1.0f, 0.95f, 0.6f}, 0.9f,
                        Blend::Additive, tex_.get(TEX_SPARK));
        }
    // A soft shadow on the Crown while it swoops low.
    if (v.phase == 1 && v.pos.y < v.centre.y + 4.f)
        r.billboard({v.pos.x, v.centre.y + 0.1f, v.pos.z}, 3.f, {0.1f, 0.1f, 0.15f}, 0.35f, Blend::Alpha, tex_.get(TEX_SPARK));
}

}  // namespace k64

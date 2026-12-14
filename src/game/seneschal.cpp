// Clockwork Seneschal: Clockspire Keep boss (original design, see WORLD_DESIGN.md).
//
// A tall brass automaton left to guard the keep hall. Its armour plates have rusted
// shut, so ordinary blows ring off them. Lightning overloads it: enough Storm hits and
// it locks up with its chest hatch thrown open, and any blow to the gear-core counts.
// It stamps out shockwave rings (jump them) while it is running.
#include "core/log.h"
#include "game/game.h"
#include "render/meshbuild.h"

namespace k64 {
namespace {
Prim scol(const Vec3& c, const Mat4& xf = Mat4::identity()) {
    Prim p;
    p.color = c;
    p.xf = xf;
    p.uvScale = 0;
    return p;
}
}  // namespace

bool Game::hitSeneschal(const Vec3& pt, float radius, Element el, float dmg) {
    Seneschal& s = sene_;
    if (region_ != REGION_KEEP || !s.awake || s.defeated || dmg <= 0) return false;
    Vec3 c = s.pos + Vec3{0, 2.2f, 0};
    Vec3 d = pt - c;
    if (lenXZ(d) > radius + Seneschal::kRadius || std::fabs(d.y) > 2.6f + radius) return false;
    if (s.hitCd > 0) return true;
    s.hitCd = 0.1f;
    s.flash = 0.12f;
    if (s.stunT <= 0) {
        if (el == Element::Storm) {
            s.overload = std::min(1.f, s.overload + 0.2f);
            burst(c, {0.6f, 0.9f, 1.0f}, 10, 4.f, 0.3f, 0.4f);
            synth_.play(Sfx::Bolt);
            if (s.overload >= 1.f) {
                s.stunT = Seneschal::kStun;
                s.stunDamage = 0;
                s.overload = 0;
                s.ringR = -1;
                s.windT = -1;
                synth_.play(Sfx::Break);
                if (settings_.screenShake) shake_ = 0.4f;
                burst(c, {0.7f, 0.95f, 1.0f}, 50, 6.f, 0.6f, 1.0f);
                showMessage("Overloaded! The Seneschal locks up and its chest hatch springs open. Hit the gear-core!", 3.f);
            }
        } else if (messageT_ <= 0) {
            synth_.play(Sfx::Hit);
            showMessage("Clang! Rusted armour. A jolt of lightning might jam its works.", 2.f);
        }
        return true;
    }
    float take = std::min(dmg * (el == Element::Earth ? 1.5f : 1.f), Seneschal::kStunCap - s.stunDamage);
    if (take <= 0) return true;
    s.hp -= take;
    s.stunDamage += take;
    s.flash = 0.3f;
    synth_.play(Sfx::Hit);
    burst(c, {1.0f, 0.8f, 0.4f}, 10, 4.f, 0.4f, 0.4f);
    if (s.hp <= 0) {
        s.defeated = true;
        save_.seneschalDefeated = true;
        synth_.play(Sfx::Heartstone);
        if (settings_.screenShake) shake_ = 0.8f;
        burst(c, {1.0f, 0.8f, 0.4f}, 90, 10.f, 0.8f, 1.6f);
        burst(world_.heartstone, {0.6f, 0.85f, 1.0f}, 40, 5.f, 0.6f, 1.2f);
        showMessage("The Clockwork Seneschal winds down with a long, sad chime. Its lock on the Heartstone falls open.", 5.f);
        autosave();
        logf("seneschal defeated");
    }
    return true;
}

void Game::updateSeneschal(float dt) {
    Seneschal& s = sene_;
    if (region_ != REGION_KEEP || s.defeated) return;
    s.animTime += dt;
    s.flash = std::max(0.f, s.flash - dt);
    s.hitCd = std::max(0.f, s.hitCd - dt);
    Vec3 toP = p_.pos - s.pos;
    float d = lenXZ(toP);
    if (!s.awake) {
        // It starts up when someone steps inside the hall.
        if (p_.pos.z < -37.f && p_.pos.z > -48.f && p_.pos.x > 8.f && p_.pos.x < 24.f && p_.pos.y > 7.f) {
            s.awake = true;
            synth_.play(Sfx::Charge);
            showMessage("Gears grind... the Clockwork Seneschal steps down from its plinth!", 4.f);
            startBossIntro("CLOCKWORK SENESCHAL", "Rusted warden of the keep hall", s.pos + Vec3{0, 2.5f, 0});
        }
        return;
    }
    const FormStats& fs = formStats(p_.form);
    float minD = Seneschal::kRadius + fs.radius;  // solid
    if (d < minD && p_.pos.y < s.pos.y + 4.f) {
        Vec3 n = d > 0.01f ? Vec3{toP.x / d, 0, toP.z / d} : Vec3{0, 0, 1};
        p_.pos.x = s.pos.x + n.x * minD;
        p_.pos.z = s.pos.z + n.z * minD;
    }
    // The shockwave ring rolls outward along the floor; it only catches feet on the ground.
    if (s.ringR >= 0) {
        float before = s.ringR;
        s.ringR += 7.f * dt;
        if (p_.onGround && d > before - 0.4f && d < s.ringR + 0.4f && p_.pos.y < s.pos.y + 1.f) hurtPlayer(2, s.pos);
        if (s.ringR > 9.f) s.ringR = -1;
    }
    if (s.stunT > 0) {
        s.stunT -= dt;
        if (s.stunT <= 0 || s.stunDamage >= Seneschal::kStunCap) {
            s.stunT = 0;
            s.stompCd = 2.5f;
            showMessage("Its hatch slams shut and the Seneschal whirs back to life!", 1.5f);
        }
        return;
    }
    s.overload = std::max(0.f, s.overload - 0.05f * dt);
    float want = std::atan2(-toP.x, -toP.z);
    s.yaw = wrapAngle(s.yaw + std::clamp(wrapAngle(want - s.yaw), -1.2f * dt, 1.2f * dt));
    // Plod toward Fenna, inside the hall.
    if (d > 4.f && s.windT < 0) {
        Vec3 np = s.pos + Vec3{toP.x / d, 0, toP.z / d} * (1.2f * dt);
        if (np.x > 10.5f && np.x < 21.5f && np.z > -46.f && np.z < -38.f) s.pos = np;
    }
    s.stompCd -= dt;
    if (s.windT >= 0) {
        s.windT += dt;
        if (s.windT > 0.7f) {  // stamp!
            s.windT = -1;
            s.ringR = Seneschal::kRadius;
            synth_.play(Sfx::Break);
            if (settings_.screenShake) shake_ = std::max(shake_, 0.3f);
            burst(s.pos + Vec3{0, 0.3f, 0}, {0.8f, 0.7f, 0.5f}, 30, 6.f, 0.4f, 0.6f);
        }
    } else if (s.stompCd <= 0) {
        s.stompCd = 3.5f;
        s.windT = 0;
    }
}

void Game::renderSeneschal(Rasterizer& r) {
    if (region_ != REGION_KEEP) return;
    static Mesh body, gear, leg, arm;
    if (body.verts.empty()) {
        const Vec3 brass{0.75f, 0.58f, 0.3f}, rust{0.5f, 0.32f, 0.2f}, dark{0.25f, 0.22f, 0.2f}, eye{0.6f, 0.9f, 1.0f};
        addBox(body, {0.9f, 1.0f, 0.65f}, scol(brass, Mat4::translate({0, 2.6f, 0})));            // barrel chest
        addBox(body, {0.95f, 0.12f, 0.7f}, scol(rust, Mat4::translate({0, 3.5f, 0})));            // collar band
        addBox(body, {0.55f, 0.45f, 0.5f}, scol(brass * 1.1f, Mat4::translate({0, 4.05f, 0})));   // head box
        addBox(body, {0.4f, 0.08f, 0.05f}, scol(eye, Mat4::translate({0, 4.15f, -0.5f})));        // visor slit
        addCylinder(body, 0.08f, 0.08f, 0.6f, 5, scol(rust, Mat4::translate({0, 4.5f, 0})));      // key stem
        addBox(body, {0.35f, 0.2f, 0.05f}, scol(brass, Mat4::translate({0, 5.15f, 0})));          // wind-up key
        addBox(body, {0.6f, 0.3f, 0.5f}, scol(dark, Mat4::translate({0, 1.45f, 0})));             // hips
        addCylinder(gear, 0.45f, 0.45f, 0.12f, 10, scol({1.0f, 0.75f, 0.35f}, Mat4::rotateX(kPi / 2)));
        for (int i = 0; i < 8; ++i) {
            float a = i * kPi / 4;
            addBox(gear, {0.08f, 0.08f, 0.06f}, scol({1.0f, 0.75f, 0.35f}, Mat4::translate({std::cos(a) * 0.52f, std::sin(a) * 0.52f, 0})));
        }
        addCylinder(leg, 0.25f, 0.3f, 1.3f, 6, scol(brass * 0.9f, Mat4::rotateX(kPi)));
        addBox(leg, {0.35f, 0.12f, 0.45f}, scol(dark, Mat4::translate({0, -1.35f, -0.1f})));
        addCylinder(arm, 0.18f, 0.2f, 1.4f, 6, scol(brass * 0.9f, Mat4::rotateX(kPi)));
        addSphere(arm, 0.32f, 6, 4, scol(rust, Mat4::translate({0, -1.5f, 0})));  // a heavy fist
    }
    const Seneschal& s = sene_;
    if (s.defeated) return;
    Mat4 root = Mat4::translate(s.pos) * Mat4::rotateY(s.yaw);
    DrawParams d;
    d.dynamicLight = true;
    d.model = root;
    if (s.flash > 0) d.tint = {2.f, 2.f, 2.f};
    if (s.stunT > 0) d.tint = d.tint * Vec3{0.8f, 0.9f, 1.2f};
    r.draw(body, d);
    float lift = s.windT >= 0 ? std::min(1.f, s.windT / 0.5f) * 0.8f : 0.f;
    float walk = s.awake && s.stunT <= 0 ? std::sin(s.animTime * 3.f) * 0.2f : 0.f;
    for (int sd = -1; sd <= 1; sd += 2) {
        DrawParams l = d;
        float a = (sd < 0 ? -lift : 0.f) + walk * sd;
        l.model = root * Mat4::translate({0.4f * sd, 1.35f, 0}) * Mat4::rotateX(a);
        r.draw(leg, l);
        DrawParams ar = d;
        float sw = s.stunT > 0 ? 0.3f : -walk * sd + 0.15f * std::sin(s.animTime * 1.3f + sd);
        ar.model = root * Mat4::translate({1.1f * sd, 3.4f, 0}) * Mat4::rotateX(sw) * Mat4::rotateZ(0.15f * sd);
        r.draw(arm, ar);
    }
    // The chest gear: spins when running, stops and glows behind an open hatch when overloaded.
    DrawParams g = d;
    float open = s.stunT > 0 ? 1.f : 0.f;
    g.model = root * Mat4::translate({0, 2.6f, -0.7f - 0.05f * open}) * Mat4::rotateZ(s.stunT > 0 ? 0.f : s.animTime * 2.f);
    r.draw(gear, g);
    if (s.stunT > 0)
        r.billboard(s.pos + Vec3{-std::sin(s.yaw) * 0.9f, 2.6f, -std::cos(s.yaw) * 0.9f}, 1.6f + 0.2f * std::sin(time_ * 12.f),
                    {0.6f, 0.9f, 1.0f}, 0.7f, Blend::Additive, tex_.get(TEX_SPARK));
    else if (s.overload > 0)
        r.billboard(s.pos + Vec3{0, 2.6f + std::sin(time_ * 20.f) * 0.8f, 0}, 0.8f * s.overload + 0.3f, {0.6f, 0.9f, 1.0f}, 0.8f,
                    Blend::Additive, tex_.get(TEX_SPARK));
    if (s.ringR >= 0) {  // the shockwave ring: dust puffs around the circle
        for (int i = 0; i < 20; ++i) {
            float a = i * kPi / 10;
            Vec3 q = s.pos + Vec3{std::cos(a) * s.ringR, 0.3f, std::sin(a) * s.ringR};
            r.billboard(q, 0.9f, {0.85f, 0.75f, 0.55f}, 0.7f, Blend::Alpha, tex_.get(TEX_SPARK));
        }
    }
}

}  // namespace k64

// The Thornwarden: Briarhold's final boss (original design, see GAME_DESIGN.md).
//
// A towering gardener spirit overgrown and twisted by the Hollow Bloom. Its seed-heart is
// sealed behind three layers of ward, and each ward glows with one element: fire, water,
// storm or earth, shifting every few seconds. Only a blow of the matching element breaks a
// layer, so Fenna has to keep changing form. With all three broken the heart lies bare for
// a few seconds. Meanwhile it drives thorn spikes up through the ground under her feet.
#include "core/log.h"
#include "game/game.h"
#include "render/meshbuild.h"

namespace k64 {
namespace {
Prim tcol(const Vec3& c, const Mat4& xf = Mat4::identity()) {
    Prim p;
    p.color = c;
    p.xf = xf;
    p.uvScale = 0;
    return p;
}
const char* wardName(Element e) {
    switch (e) {
        case Element::Fire: return "fire";
        case Element::Water: return "water";
        case Element::Storm: return "storm";
        default: return "earth";
    }
}
Vec3 wardColour(Element e) {
    switch (e) {
        case Element::Fire: return {1.0f, 0.5f, 0.15f};
        case Element::Water: return {0.3f, 0.6f, 1.0f};
        case Element::Storm: return {0.75f, 0.95f, 1.0f};
        default: return {0.6f, 0.45f, 0.25f};
    }
}
}  // namespace

Element Thornwarden::wardElement() const {
    static const Element kWards[4] = {Element::Fire, Element::Water, Element::Storm, Element::Earth};
    return kWards[ward & 3];
}

bool Game::hitThornwarden(const Vec3& pt, float radius, Element el, float dmg) {
    Thornwarden& t = warden_;
    if (region_ != REGION_CITADEL || !t.awake || t.defeated || dmg <= 0) return false;
    Vec3 d = pt - t.pos;
    if (lenXZ(d) > radius + Thornwarden::kRadius || d.y < -1.f || d.y > 6.5f) return false;
    if (t.hitCd > 0) return true;
    t.hitCd = 0.12f;
    t.flash = 0.12f;
    Vec3 heart = t.pos + Vec3{0, 3.2f, 0};
    if (t.exposedT <= 0) {
        if (el != t.wardElement()) {
            synth_.play(Sfx::Hit);
            if (messageT_ <= 0)
                showMessage(std::string("Its heart-ward glows with ") + wardName(t.wardElement()) + ". Strike it with " +
                                wardName(t.wardElement()) + "!", 2.f);
            return true;
        }
        --t.layers;
        synth_.play(Sfx::Break);
        burst(heart, wardColour(el), 40, 6.f, 0.5f, 0.8f);
        if (t.layers <= 0) {
            t.exposedT = Thornwarden::kExposed;
            t.exposedDamage = 0;
            t.spikeT = -1;
            if (settings_.screenShake) shake_ = 0.4f;
            showMessage("The last ward shatters! Its seed-heart lies bare. Strike it!", 3.f);
        } else {
            showMessage(std::string("The ") + wardName(el) + " ward shatters! " + std::to_string(t.layers) +
                            (t.layers == 1 ? " layer left." : " layers left."), 2.f);
        }
        t.ward = (t.ward + 1 + t.layers) & 3;  // the next layer takes another element
        t.wardT = 0;
        return true;
    }
    float take = std::min(dmg * (el == Element::Earth ? 1.5f : 1.f), Thornwarden::kExposedCap - t.exposedDamage);
    if (take <= 0) return true;
    t.hp -= take;
    t.exposedDamage += take;
    t.flash = 0.3f;
    synth_.play(Sfx::Hit);
    burst(heart, {0.6f, 1.0f, 0.5f}, 12, 4.f, 0.4f, 0.4f);
    if (t.hp <= 0) {
        t.defeated = true;
        t.endT = 4.f;
        save_.thornwardenDefeated = true;
        synth_.play(Sfx::Heartstone);
        if (settings_.screenShake) shake_ = 1.0f;
        burst(heart, {0.6f, 1.0f, 0.6f}, 120, 12.f, 0.8f, 2.0f);
        showMessage("The Thornwarden crumbles into blossom... and the Hollow Bloom withers across the realm!", 5.f);
        autosave();
        logf("thornwarden defeated");
    }
    return true;
}

void Game::updateThornwarden(float dt) {
    Thornwarden& t = warden_;
    if (region_ != REGION_CITADEL) return;
    if (t.defeated) {
        if (t.endT > 0) {
            t.endT -= dt;
            if (t.endT <= 0 && mode_ == Mode::Playing) {
                mode_ = Mode::Complete;
                menuIndex_ = 0;
            }
        }
        return;
    }
    t.animTime += dt;
    t.flash = std::max(0.f, t.flash - dt);
    t.hitCd = std::max(0.f, t.hitCd - dt);
    t.eruptT = std::max(0.f, t.eruptT - dt);
    Vec3 toP = p_.pos - t.pos;
    float d = lenXZ(toP);
    if (!t.awake) {
        if (p_.pos.z < -24.f && p_.pos.y > 7.f) {
            t.awake = true;
            t.spikeCd = 2.5f;
            synth_.play(Sfx::Charge);
            showMessage("The Thornwarden rises from its mound. Break each heart-ward with the element it glows!", 5.f);
            startBossIntro("THE THORNWARDEN", "Heart of the Hollow Bloom", t.pos + Vec3{0, 4.f, 0});
        }
        return;
    }
    const FormStats& fs = formStats(p_.form);
    float minD = Thornwarden::kRadius + fs.radius;  // solid
    if (d < minD && p_.pos.y < t.pos.y + 6.f) {
        Vec3 n = d > 0.01f ? Vec3{toP.x / d, 0, toP.z / d} : Vec3{0, 0, 1};
        p_.pos.x = t.pos.x + n.x * minD;
        p_.pos.z = t.pos.z + n.z * minD;
    }
    float want = std::atan2(-toP.x, -toP.z);
    t.yaw = wrapAngle(t.yaw + std::clamp(wrapAngle(want - t.yaw), -1.5f * dt, 1.5f * dt));
    if (t.exposedT > 0) {
        t.exposedT -= dt;
        if (t.exposedT <= 0 || t.exposedDamage >= Thornwarden::kExposedCap) {
            t.exposedT = 0;
            t.layers = 3;
            t.wardT = 0;
            t.spikeCd = 2.f;
            showMessage("Brambles knot back over its heart: three new wards!", 2.f);
        }
        return;
    }
    // The ward shifts to the next element every few seconds.
    t.wardT += dt;
    if (t.wardT > Thornwarden::kWardCycle) {
        t.wardT = 0;
        t.ward = (t.ward + 1) & 3;
    }
    // Thorn spikes: a ring of creeping roots marks the spot, then thorns burst up through it.
    if (t.spikeT < 0) {
        t.spikeCd -= dt;
        if (t.spikeCd <= 0) {
            t.spikeT = 0;
            t.spikeAt = {p_.pos.x, world_.terrainHeight(p_.pos.x, p_.pos.z), p_.pos.z};
            synth_.play(Sfx::Charge);
        }
    } else {
        t.spikeT += dt;
        if (t.spikeT >= Thornwarden::kSpikeWarn) {
            if (lenXZ(p_.pos - t.spikeAt) < Thornwarden::kSpikeR && p_.pos.y < t.spikeAt.y + 1.5f) hurtPlayer(2, t.spikeAt);
            synth_.play(Sfx::Break);
            burst(t.spikeAt + Vec3{0, 0.5f, 0}, {0.45f, 0.3f, 0.4f}, 20, 5.f, 0.4f, 0.6f);
            t.eruptT = 0.5f;
            t.eruptAt = t.spikeAt;
            t.spikeT = -1;
            t.spikeCd = 2.2f;
        }
    }
}

void Game::renderThornwarden(Rasterizer& r) {
    if (region_ != REGION_CITADEL) return;
    const Thornwarden& t = warden_;
    static Mesh body, arm, spikes, mound;
    if (body.verts.empty()) {
        const Vec3 bark{0.32f, 0.22f, 0.28f}, bramble{0.38f, 0.3f, 0.42f}, thorn{0.75f, 0.7f, 0.6f};
        addCylinder(mound, 4.2f, 3.2f, 0.8f, 12, tcol({0.3f, 0.24f, 0.3f}));
        addCylinder(body, 1.1f, 0.8f, 4.2f, 8, tcol(bark));                                    // trunk-like body
        addSphere(body, 1.25f, 8, 6, tcol(bramble, Mat4::translate({0, 3.3f, 0})));           // bramble chest
        addSphere(body, 0.7f, 8, 5, tcol(bark * 1.1f, Mat4::translate({0, 4.9f, -0.1f})));   // head
        for (int sd = -1; sd <= 1; sd += 2) {
            addSphere(body, 0.13f, 6, 4, tcol({0.8f, 1.0f, 0.5f}, Mat4::translate({0.28f * sd, 5.0f, -0.62f})));
            // antler branches of twisted briar
            addCylinder(body, 0.1f, 0.05f, 1.4f, 5, tcol(bark, Mat4::translate({0.4f * sd, 5.3f, 0}) * Mat4::rotateZ(-0.6f * sd)));
            addCylinder(body, 0.07f, 0.03f, 0.8f, 5, tcol(bark, Mat4::translate({0.9f * sd, 6.1f, 0}) * Mat4::rotateZ(0.3f * sd)));
        }
        for (int i = 0; i < 10; ++i) {  // thorns all over the chest
            float a = i * 0.628f, y = 2.6f + 0.15f * float(i % 4);
            addCylinder(body, 0.08f, 0.0f, 0.5f, 4,
                        tcol(thorn, Mat4::translate({std::cos(a) * 1.15f, y, std::sin(a) * 1.15f}) * Mat4::rotateZ(-kPi / 2) *
                                        Mat4::rotateX(a)));
        }
        addCylinder(arm, 0.3f, 0.18f, 2.6f, 6, tcol(bark, Mat4::rotateX(kPi)));
        addSphere(arm, 0.45f, 6, 4, tcol(bramble, Mat4::translate({0, -2.7f, 0})));
        for (int i = 0; i < 7; ++i) {
            float a = i * 0.9f, rr = 0.35f + 0.5f * float(i % 3);
            addCylinder(spikes, 0.18f, 0.0f, 1.6f + 0.3f * float(i % 2), 4,
                        tcol({0.5f, 0.35f, 0.45f}, Mat4::translate({std::cos(a) * rr, 0, std::sin(a) * rr})));
        }
    }
    DrawParams m;
    m.dynamicLight = true;
    m.model = Mat4::translate(t.pos - Vec3{0, 0.4f, 0});
    r.draw(mound, m);
    if (t.defeated) {  // a blossoming tree where it fell
        for (int i = 0; i < 12; ++i) {
            float a = i * 0.52f + time_ * 0.2f;
            r.billboard(t.pos + Vec3{std::cos(a) * 1.6f, 2.5f + 0.4f * std::sin(a * 2.f), std::sin(a) * 1.6f}, 1.1f,
                        {1.0f, 0.75f, 0.85f}, 0.8f, Blend::Alpha, tex_.get(TEX_SPARK));
        }
        return;
    }
    Mat4 root = Mat4::translate(t.pos) * Mat4::rotateY(t.yaw);
    DrawParams d;
    d.dynamicLight = true;
    d.model = root;
    if (t.flash > 0) d.tint = {2.f, 2.f, 2.f};
    r.draw(body, d);
    float sway = std::sin(t.animTime * 1.4f);
    float raise = t.spikeT >= 0 ? std::min(1.f, t.spikeT / 0.4f) : 0.f;  // arms lift as it calls the thorns
    for (int sd = -1; sd <= 1; sd += 2) {
        DrawParams a = d;
        a.model = root * Mat4::translate({1.3f * sd, 3.9f, 0}) * Mat4::rotateZ((0.35f + 1.2f * raise) * sd) * Mat4::rotateX(0.2f * sway * sd);
        r.draw(arm, a);
    }
    // The seed-heart and its ward.
    Vec3 heart = t.pos + Vec3{0, 3.3f, 0} - Vec3{std::sin(t.yaw), 0, std::cos(t.yaw)} * 1.0f;
    if (t.exposedT > 0) {
        r.billboard(heart, 1.8f + 0.3f * std::sin(time_ * 8.f), {0.6f, 1.0f, 0.5f}, 0.9f, Blend::Additive, tex_.get(TEX_SPARK));
    } else {
        Vec3 c = wardColour(t.wardElement());
        r.billboard(heart, 1.0f, c, 0.9f, Blend::Additive, tex_.get(TEX_SPARK));
        for (int k = 0; k < t.layers; ++k) {  // one glowing ring of motes per layer
            float rr = 1.5f + 0.45f * k;
            for (int i = 0; i < 8; ++i) {
                float a = i * kPi / 4 + time_ * (1.2f - 0.3f * k) * (k % 2 ? -1.f : 1.f);
                Vec3 q = t.pos + Vec3{std::cos(a) * rr, 3.3f + 0.3f * std::sin(a * 2.f + k), std::sin(a) * rr};
                r.billboard(q, 0.6f, c, 0.8f, Blend::Additive, tex_.get(TEX_SPARK));
            }
        }
    }
    // Thorn spikes: a dark creeping ring as warning, then the thorns themselves.
    if (t.spikeT >= 0) {
        float k = t.spikeT / Thornwarden::kSpikeWarn;
        for (int i = 0; i < 12; ++i) {
            float a = i * kPi / 6;
            Vec3 q = t.spikeAt + Vec3{std::cos(a) * Thornwarden::kSpikeR, 0.2f, std::sin(a) * Thornwarden::kSpikeR};
            r.billboard(q, 0.7f, {0.35f, 0.15f, 0.3f}, 0.5f + 0.4f * k, Blend::Alpha, tex_.get(TEX_SPARK));
        }
    }
    if (t.eruptT > 0) {
        DrawParams s;
        s.dynamicLight = true;
        float up = std::min(1.f, (0.5f - t.eruptT) * 8.f + 0.2f);
        s.model = Mat4::translate(t.eruptAt - Vec3{0, 1.6f * (1.f - up), 0});
        r.draw(spikes, s);
    }
}

}  // namespace k64

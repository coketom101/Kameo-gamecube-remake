// Hailmother: Frostfall Shelf boss (original design, see WORLD_DESIGN.md).
//
// A giant snow crab crouched on the frozen lake shore, coated in a shell of ice.
// Blows bounce off the ice; fire melts it. Once the shell is gone her body is
// exposed for a few seconds (fire counts extra), then she refreezes. She calls
// hail down around Fenna and sweeps her claws at anything close. Her frost holds
// an ice lattice over the Frost Heartstone until she falls.
#include "core/log.h"
#include "game/game.h"
#include "render/meshbuild.h"

namespace k64 {
namespace {
Prim ccol(const Vec3& c, const Mat4& xf = Mat4::identity()) {
    Prim p;
    p.color = c;
    p.xf = xf;
    p.uvScale = 0;
    return p;
}
Vec3 cfwd(float yaw) { return {-std::sin(yaw), 0, -std::cos(yaw)}; }
}  // namespace

bool Game::hitHailmother(const Vec3& pt, float radius, Element el, float dmg) {
    Hailmother& c = hail_;
    if (region_ != REGION_FROSTFALL || !c.awake || c.defeated || dmg <= 0) return false;
    if (length(c.pos + Vec3{0, 1.0f, 0} - pt) > radius + Hailmother::kRadius) return false;
    if (c.hitCd > 0) return true;
    c.hitCd = 0.1f;
    if (c.armour > 0) {
        if (el != Element::Fire) {
            if (messageT_ <= 0) showMessage("Thick ice armour! Melt it with fire first.", 2.f);
            c.flash = 0.1f;
            return true;
        }
        c.armour = std::max(0.f, c.armour - 0.05f);
        burst(c.pos + Vec3{0, 1.6f, 0}, {0.8f, 0.9f, 1.0f}, 2, 2.f, 0.4f, 0.4f);
        if (c.armour <= 0) {
            c.exposedT = Hailmother::kExposed;
            c.exposedDamage = 0;
            synth_.play(Sfx::Break);
            burst(c.pos + Vec3{0, 1.2f, 0}, {0.8f, 0.95f, 1.0f}, 50, 7.f, 0.6f, 1.0f);
            showMessage("Her ice shell shatters! Strike now!", 2.5f);
        }
        return true;
    }
    float take = std::min(dmg * (el == Element::Fire ? 1.5f : 1.f), Hailmother::kExposeCap - c.exposedDamage);
    if (take <= 0) return true;
    c.hp -= take;
    c.exposedDamage += take;
    c.flash = 0.3f;
    synth_.play(Sfx::Hit);
    if (c.hp <= 0) {
        c.defeated = true;
        save_.hailDefeated = true;
        c.hail.clear();
        synth_.play(Sfx::Heartstone);
        if (settings_.screenShake) shake_ = 0.8f;
        burst(c.pos + Vec3{0, 1.2f, 0}, {0.8f, 0.95f, 1.0f}, 90, 10.f, 0.8f, 1.6f);
        burst(world_.heartstone, {0.8f, 0.95f, 1.0f}, 40, 5.f, 0.6f, 1.2f);
        showMessage("Hailmother scuttles into the deep! The ice over the Frost Heartstone cracks away.", 5.f);
        autosave();
        logf("hailmother defeated");
    }
    return true;
}

void Game::updateHailmother(float dt) {
    Hailmother& c = hail_;
    if (region_ != REGION_FROSTFALL || c.defeated) return;
    c.animTime += dt;
    c.flash = std::max(0.f, c.flash - dt);
    c.hitCd = std::max(0.f, c.hitCd - dt);
    Vec3 toP = p_.pos - c.pos;
    float d = lenXZ(toP);
    if (!c.awake) {
        if (d < Hailmother::kWakeR) {
            c.awake = true;
            showMessage("Hailmother rises from the snow! Her ice shell turns every blow...", 5.f);
            synth_.play(Sfx::Break);
            startBossIntro("HAILMOTHER", "Ice-shelled queen of the frozen shore", c.pos + Vec3{0, 1.5f, 0});
        }
        return;
    }
    const FormStats& fs = formStats(p_.form);
    float minD = Hailmother::kRadius + fs.radius;  // solid body
    if (d < minD && p_.pos.y < c.pos.y + 2.5f) {
        Vec3 n = d > 0.01f ? Vec3{toP.x / d, 0, toP.z / d} : Vec3{0, 0, 1};
        p_.pos.x = c.pos.x + n.x * minD;
        p_.pos.z = c.pos.z + n.z * minD;
    }
    // Hail keeps falling.
    for (Shard& s : c.hail) {
        s.t += dt;
        if (s.t >= Hailmother::kHailFall) {
            burst(s.pos + Vec3{0, 0.3f, 0}, {0.9f, 0.95f, 1.0f}, 12, 4.f, 0.4f, 0.5f);
            if (lenXZ(p_.pos - s.pos) < 1.3f && p_.pos.y < s.pos.y + 1.5f) hurtPlayer(1, s.pos);
        }
    }
    c.hail.erase(std::remove_if(c.hail.begin(), c.hail.end(), [](const Shard& s) { return s.t >= Hailmother::kHailFall; }),
                 c.hail.end());
    if (c.exposedT > 0) {
        c.exposedT -= dt;
        if (c.exposedT <= 0 || c.exposedDamage >= Hailmother::kExposeCap) {
            c.exposedT = 0;
            c.armour = 1.f;
            showMessage("Hailmother refreezes her shell!", 1.5f);
            burst(c.pos + Vec3{0, 1.4f, 0}, {0.7f, 0.85f, 1.0f}, 30, 3.f, 0.5f, 0.7f);
        }
        return;  // she cowers while exposed
    }
    // Sidle toward Fenna along the shore.
    float want = std::atan2(-toP.x, -toP.z);
    c.yaw = wrapAngle(c.yaw + std::clamp(wrapAngle(want - c.yaw), -1.5f * dt, 1.5f * dt));
    if (d > 4.6f && c.clawWind < 0) {
        Vec3 np = c.pos + Vec3{toP.x / d, 0, toP.z / d} * (1.6f * dt);
        if (np.x > -14 && np.x < 14 && np.z > 0 && np.z < 16) c.pos = np;
        c.pos.y = world_.terrainHeight(c.pos.x, c.pos.z);
    }
    // Hail around Fenna.
    c.hailCd -= dt;
    if (c.hailCd <= 0) {
        c.hailCd = 4.5f;
        static Rng rng(0x4A11);
        for (int i = 0; i < 4; ++i) {
            Vec3 at = p_.pos + (i == 0 ? Vec3{} : Vec3{rng.range(-3.5f, 3.5f), 0, rng.range(-3.5f, 3.5f)});
            c.hail.push_back({{at.x, world_.terrainHeight(at.x, at.z), at.z}, 0.f});
        }
        synth_.play(Sfx::Spit);
    }
    // Claw sweep up close (jump or back off).
    c.clawCd -= dt;
    if (c.clawWind >= 0) {
        c.clawWind += dt;
        if (c.clawWind > 0.8f) {
            c.clawWind = -1;
            c.clawCd = 3.f;
            synth_.play(Sfx::Hit);
            burst(c.pos + cfwd(c.yaw) * 3.2f + Vec3{0, 0.5f, 0}, {0.8f, 0.9f, 1.0f}, 20, 6.f, 0.4f, 0.5f);
            if (d < 4.9f && p_.onGround) hurtPlayer(2, c.pos);
        }
    } else if (c.clawCd <= 0 && d < 4.6f) {
        c.clawWind = 0;
        c.flash = 0.6f;
    }
}

void Game::renderHailmother(Rasterizer& r) {
    if (region_ != REGION_FROSTFALL) return;
    static Mesh body, leg, claw, shell;
    if (body.verts.empty()) {
        const Vec3 carapace{0.55f, 0.62f, 0.78f}, under{0.85f, 0.8f, 0.75f}, eye{0.15f, 0.15f, 0.25f};
        addSphere(body, 1.4f, 10, 6, ccol(carapace, Mat4::translate({0, 1.0f, 0}) * Mat4::scale({1.4f, 0.55f, 1.0f})));
        addSphere(body, 1.1f, 8, 4, ccol(under, Mat4::translate({0, 0.75f, 0}) * Mat4::scale({1.3f, 0.35f, 0.9f})));
        for (int s = -1; s <= 1; s += 2) {  // eyes on stalks
            addCylinder(body, 0.07f, 0.07f, 0.6f, 4, ccol(carapace, Mat4::translate({0.4f * s, 1.5f, -0.9f})));
            addSphere(body, 0.16f, 5, 4, ccol(eye, Mat4::translate({0.4f * s, 2.15f, -0.9f})));
        }
        addCylinder(leg, 0.12f, 0.06f, 1.4f, 5, ccol(carapace * 0.85f, Mat4::rotateZ(-2.2f)));
        addSphere(claw, 0.55f, 7, 5, ccol(carapace * 1.05f, Mat4::scale({0.8f, 0.6f, 1.2f})));
        addCylinder(claw, 0.22f, 0.0f, 0.8f, 5, ccol(under, Mat4::translate({0.18f, 0, -0.6f}) * Mat4::rotateX(-kPi / 2)));
        addCylinder(claw, 0.18f, 0.0f, 0.6f, 5, ccol(under, Mat4::translate({-0.2f, 0, -0.55f}) * Mat4::rotateX(-kPi / 2)));
        Prim ip = ccol({0.75f, 0.9f, 1.0f}, Mat4::translate({0, 1.15f, 0}) * Mat4::scale({1.55f, 0.75f, 1.15f}));
        ip.uvScale = 0.5f;
        addSphere(shell, 1.4f, 10, 6, ip);
    }
    const Hailmother& c = hail_;
    if (c.defeated) return;
    Mat4 root = Mat4::translate(c.pos + Vec3{0, std::sin(c.animTime * 1.7f) * 0.05f, 0}) * Mat4::rotateY(c.yaw) * Mat4::scale({1.35f, 1.35f, 1.35f});
    if (!c.awake) root = root * Mat4::translate({0, -0.6f, 0});  // buried in the snow
    DrawParams d;
    d.dynamicLight = true;
    d.model = root;
    if (c.flash > 0) d.tint = lerp(Vec3{1, 1, 1}, Vec3{2.5f, 2.5f, 2.5f}, c.flash);
    if (c.exposedT > 0) d.tint = d.tint * Vec3{1.3f, 1.0f, 1.0f};
    r.draw(body, d);
    for (int s = -1; s <= 1; s += 2) {
        for (int i = 0; i < 3; ++i) {  // six walking legs
            DrawParams l = d;
            float sw = std::sin(c.animTime * 6.f + i + (s > 0 ? kPi : 0.f)) * 0.25f;
            l.model = root * Mat4::translate({1.3f * s, 0.9f, -0.5f + 0.55f * i}) * Mat4::rotateY(sw) * Mat4::scale({float(s), 1, 1});
            r.draw(leg, l);
        }
        DrawParams k = d;
        float lift = c.clawWind >= 0 ? -1.2f * std::min(1.f, c.clawWind / 0.6f) : 0.15f * std::sin(c.animTime * 2.f + s);
        k.model = root * Mat4::translate({1.1f * s, 0.9f, -1.5f}) * Mat4::rotateX(lift) * Mat4::rotateY(0.3f * s);
        r.draw(claw, k);
    }
    if (c.armour > 0) {  // the ice shell, thinning as it melts
        DrawParams sd;
        sd.model = root;
        sd.tex = tex_.get(TEX_ICE);
        sd.blend = Blend::Alpha;
        sd.alpha = 0.25f + 0.55f * c.armour;
        sd.tint = {1.1f, 1.15f, 1.25f};
        r.draw(shell, sd);
    } else {
        r.billboard(c.pos + Vec3{0, 2.0f, 0}, 2.8f + 0.3f * std::sin(time_ * 10), {1.0f, 0.5f, 0.4f}, 0.4f, Blend::Additive,
                    tex_.get(TEX_SPARK));
    }
    for (const Shard& s : c.hail) {  // hail markers and falling hailstones
        float k = s.t / Hailmother::kHailFall;
        r.billboard(s.pos + Vec3{0, 0.1f, 0}, 1.4f + 0.6f * k, {0.15f, 0.22f, 0.4f}, 0.25f + 0.4f * k, Blend::Alpha,
                    tex_.get(TEX_SPARK));  // dark shadow reads on snow
        r.billboard(s.pos + Vec3{0, 9.f * (1.f - k) + 0.5f, 0}, 0.9f, {0.95f, 0.98f, 1.0f}, 0.9f, Blend::Alpha, tex_.get(TEX_SPARK));
    }
}

}  // namespace k64

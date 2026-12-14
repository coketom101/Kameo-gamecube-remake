// Gloomeel: Tidewell Sanctum boss (original design, see WORLD_DESIGN.md).
//
// A huge lure-lit eel that lives in a burrow on the basin floor in front of the temple
// island. It lunges out of its hole at anything that comes near, and its slick hide turns
// every blow. Its weakness is its own greed: if it bites down on Abysshell while the shell
// is pulled shut (Shell Guard), it jars its jaw and lies stunned on the bed for a few
// seconds, when any blow counts. Its lure-light holds a glamour over the Tide Heartstone.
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
Vec3 headingOf(float yaw) { return {-std::sin(yaw), 0, -std::cos(yaw)}; }
float smooth01(float t) {
    t = std::clamp(t, 0.f, 1.f);
    return t * t * (3 - 2 * t);
}
}  // namespace

Vec3 Game::gloomeelRest() const {
    const Gloomeel& g = eel_;
    float s = g.animTime;
    return g.lair + Vec3{std::sin(s * 1.3f) * 0.4f, g.awake ? 2.4f : 0.9f, std::cos(s * 0.9f) * 0.3f};
}

// Point i of n along the body, from the burrow up to the head (a quadratic curve).
Vec3 Game::gloomeelBody(float t) const {
    const Gloomeel& g = eel_;
    Vec3 p0 = g.lair - Vec3{0, 1.f, 0}, p1 = g.lair + Vec3{0, 2.5f, 0}, p2 = g.head;
    float u = 1 - t;
    return p0 * (u * u) + p1 * (2 * u * t) + p2 * (t * t);
}

bool Game::hitGloomeel(const Vec3& pt, float radius, Element el, float dmg) {
    Gloomeel& g = eel_;
    if (region_ != REGION_SANCTUM || !g.awake || g.defeated || dmg <= 0) return false;
    bool touched = false;
    for (int i = 4; i <= 12 && !touched; ++i) touched = length(gloomeelBody(i / 12.f) - pt) < radius + 0.9f;
    if (!touched) return false;
    if (g.hitCd > 0) return true;
    g.hitCd = 0.1f;
    g.flash = 0.12f;
    if (g.stunT <= 0) {
        synth_.play(Sfx::Splash);
        if (messageT_ <= 0) showMessage("The blow slides off its slick hide. Let it bite something too hard to chew.", 2.f);
        return true;
    }
    float take = std::min(dmg * (el == Element::Earth ? 1.5f : 1.f), Gloomeel::kStunCap - g.stunDamage);
    if (take <= 0) return true;
    g.hp -= take;
    g.stunDamage += take;
    g.flash = 0.3f;
    synth_.play(Sfx::Hit);
    burst(g.head, {0.5f, 0.9f, 0.85f}, 10, 4.f, 0.4f, 0.4f);
    if (g.hp <= 0) {
        g.defeated = true;
        save_.gloomeelDefeated = true;
        synth_.play(Sfx::Heartstone);
        if (settings_.screenShake) shake_ = 0.8f;
        burst(g.head, {0.4f, 1.0f, 0.9f}, 90, 8.f, 0.8f, 1.6f);
        burst(world_.heartstone, {0.4f, 0.8f, 1.0f}, 40, 5.f, 0.6f, 1.2f);
        showMessage("The Gloomeel's lure gutters out and it slides back into the dark. The glamour on the Heartstone lifts.", 5.f);
        autosave();
        logf("gloomeel defeated");
    }
    return true;
}

void Game::updateGloomeel(float dt) {
    Gloomeel& g = eel_;
    if (region_ != REGION_SANCTUM || g.defeated) return;
    g.animTime += dt;
    g.flash = std::max(0.f, g.flash - dt);
    g.hitCd = std::max(0.f, g.hitCd - dt);
    const FormStats& fs = formStats(p_.form);
    Vec3 pc = p_.pos + Vec3{0, 0.6f, 0};
    Vec3 mouth = g.lair + Vec3{0, 1.f, 0};
    Vec3 rest = gloomeelRest();
    if (!g.awake) {
        g.head = rest;
        // It stirs when someone comes down into the water near its burrow.
        if (lenXZ(p_.pos - g.lair) < Gloomeel::kWakeR && p_.pos.y < world_.waterLevel() + 0.3f) {
            g.awake = true;
            g.lungeCd = 2.5f;
            synth_.play(Sfx::Charge);
            showMessage("A lure-light blinks in the murk... the Gloomeel uncoils from its burrow!", 4.f);
            startBossIntro("GLOOMEEL", "Lurker of the drowned basin", gloomeelRest() + Vec3{0, 1.f, 0});
        }
        return;
    }
    Vec3 toP = pc - g.head;
    auto faceTo = [&](const Vec3& d, float rate) {
        float want = std::atan2(-d.x, -d.z);
        g.yaw = wrapAngle(g.yaw + std::clamp(wrapAngle(want - g.yaw), -rate * dt, rate * dt));
    };
    auto floorClamp = [&]() { g.head.y = std::max(g.head.y, world_.terrainHeight(g.head.x, g.head.z) + 0.5f); };
    if (g.stunT > 0) {
        g.stunT -= dt;
        // Jaw jarred, it lies out on the bed.
        g.head.y = approach(g.head.y, world_.terrainHeight(g.head.x, g.head.z) + 0.55f, 2.f * dt);
        if (g.stunT <= 0 || g.stunDamage >= Gloomeel::kStunCap) {
            g.stunT = 0;
            g.phase = 4;
            g.phaseT = 0;
            g.from = g.head;
            showMessage("The Gloomeel shakes its head and whips back into its burrow!", 1.5f);
        }
        return;
    }
    g.phaseT += dt;
    switch (g.phase) {
        case 0:  // lurk, lure bobbing, watching
            {
                Vec3 dv = rest - g.head;
                float l = length(dv), step = 4.f * dt;
                g.head = l <= step ? rest : g.head + dv * (step / l);
            }
            faceTo(toP, 2.f);
            g.lungeCd -= dt;
            if (g.lungeCd <= 0 && length(pc - mouth) < Gloomeel::kReach + 1.f) {
                g.phase = 1;
                g.phaseT = 0;
                g.from = g.head;
                synth_.play(Sfx::Charge);
            }
            break;
        case 1: {  // coil back, eyes flaring
            faceTo(toP, 3.f);
            Vec3 back = rest - headingOf(g.yaw) * 0.9f - Vec3{0, 0.4f, 0};
            g.head = lerp(g.from, back, smooth01(g.phaseT / 0.4f));
            if (g.phaseT >= Gloomeel::kWindUp) {
                Vec3 d = pc - mouth;
                float l = length(d);
                g.target = l > Gloomeel::kReach ? mouth + d * (Gloomeel::kReach / l) : pc;
                g.from = g.head;
                g.phase = 2;
                g.phaseT = 0;
                g.bit = false;
                synth_.play(Sfx::Splash);
            }
            break;
        }
        case 2: {  // the lunge
            g.head = lerp(g.from, g.target, smooth01(g.phaseT / 0.3f));
            floorClamp();
            if (!g.bit && length(g.head - pc) < Gloomeel::kHeadR + fs.radius) {
                g.bit = true;
                if (p_.form == FORM_ABYSSHELL && p_.specialT >= 0) {
                    // Crunch: teeth on a closed shell.
                    g.stunT = Gloomeel::kStun;
                    g.stunDamage = 0;
                    g.phase = 5;
                    synth_.play(Sfx::Break);
                    if (settings_.screenShake) shake_ = 0.4f;
                    burst(g.head, {0.9f, 0.95f, 1.0f}, 40, 5.f, 0.5f, 0.8f);
                    showMessage("CRUNCH! It bit down on Abysshell's shell and reels, stunned. Hit it now!", 3.f);
                    return;
                }
                hurtPlayer(1, g.head);
            }
            if (g.phaseT >= 0.3f) {
                g.phase = 3;
                g.phaseT = 0;
            }
            break;
        }
        case 3:  // hangs there, jaws snapping
            if (g.phaseT >= 0.45f) {
                g.phase = 4;
                g.phaseT = 0;
                g.from = g.head;
            }
            break;
        case 4:  // reel back into the burrow's mouth
            g.head = lerp(g.from, rest, smooth01(g.phaseT / 0.7f));
            if (g.phaseT >= 0.7f) {
                g.phase = 0;
                g.phaseT = 0;
                g.lungeCd = 2.f;
            }
            break;
        default: g.phase = 0; break;
    }
}

void Game::renderGloomeel(Rasterizer& r) {
    if (region_ != REGION_SANCTUM) return;
    static Mesh burrow, head, seg, fin;
    const Vec3 hide{0.42f, 0.4f, 0.22f}, belly{0.85f, 0.8f, 0.6f}, dark{0.05f, 0.06f, 0.08f};
    if (burrow.verts.empty()) {
        addCylinder(burrow, 1.4f, 1.4f, 0.08f, 12, gcol(dark));
        for (int i = 0; i < 9; ++i) {
            float a = i * 2 * kPi / 9;
            addBox(burrow, {0.45f, 0.3f + 0.12f * float(i % 3), 0.35f},
                   gcol({0.4f, 0.42f, 0.45f}, Mat4::translate({std::cos(a) * 1.7f, 0.15f, std::sin(a) * 1.7f}) * Mat4::rotateY(-a)));
        }
        // Head: long blunt skull along -Z, an underslung jaw, pale eyes, a lure stalk.
        addSphere(head, 1.f, 10, 6, gcol(hide, Mat4::scale({0.75f, 0.6f, 1.35f})));
        addBox(head, {0.55f, 0.12f, 0.9f}, gcol(belly, Mat4::translate({0, -0.45f, -0.35f})));
        for (int i = -3; i <= 3; ++i)  // teeth along the jaw line
            addBox(head, {0.04f, 0.1f, 0.04f}, gcol({0.95f, 0.95f, 0.85f}, Mat4::translate({i * 0.13f, -0.3f, -1.15f + std::abs(i) * 0.08f})));
        for (int sd = -1; sd <= 1; sd += 2)
            addSphere(head, 0.14f, 6, 4, gcol({0.95f, 0.9f, 0.6f}, Mat4::translate({0.45f * sd, 0.22f, -0.75f})));
        addCylinder(head, 0.05f, 0.04f, 1.0f, 4, gcol(hide * 1.2f, Mat4::translate({0, 0.45f, -0.3f}) * Mat4::rotateX(-0.5f)));
        addSphere(seg, 1.f, 8, 5, gcol(hide));
        addBox(seg, {0.7f, 0.1f, 0.5f}, gcol(belly, Mat4::translate({0, -0.75f, 0})));
        addBox(fin, {0.05f, 0.35f, 0.4f}, gcol({0.3f, 0.55f, 0.55f}));
    }
    const Gloomeel& g = eel_;
    DrawParams d;
    d.dynamicLight = true;
    d.model = Mat4::translate(g.lair + Vec3{0, 0.02f, 0});
    r.draw(burrow, d);
    if (g.defeated) return;
    if (g.flash > 0) d.tint = {2.f, 2.f, 2.f};
    if (g.stunT > 0) d.tint = d.tint * Vec3{0.85f, 0.9f, 1.2f};
    // Body: spheres along the curve, thinning toward the burrow.
    for (int i = 2; i <= 11; ++i) {
        float t = i / 12.f;
        Vec3 c = gloomeelBody(t);
        Vec3 ahead = gloomeelBody(std::min(1.f, t + 0.05f)) - c;
        float yaw = std::atan2(-ahead.x, -ahead.z);
        float rad = 0.45f + 0.3f * t;
        DrawParams s = d;
        s.model = Mat4::translate(c) * Mat4::rotateY(yaw) * Mat4::scale({rad, rad, rad * 1.2f});
        r.draw(seg, s);
        if (i % 2 == 0) {
            DrawParams f = d;
            f.model = Mat4::translate(c + Vec3{0, rad * 0.95f, 0}) * Mat4::rotateY(yaw) *
                      Mat4::rotateZ(0.2f * std::sin(g.animTime * 5.f + i));
            r.draw(fin, f);
        }
    }
    // Head: pitched toward where it is going.
    Vec3 dir = g.phase == 2 || g.phase == 3 ? g.target - g.from : headingOf(g.yaw);
    float pitch = g.stunT > 0 ? -0.1f : std::atan2(dir.y, std::max(0.3f, lenXZ(dir)));
    float hy = g.phase == 2 || g.phase == 3 ? std::atan2(-dir.x, -dir.z) : g.yaw;
    Mat4 hm = Mat4::translate(g.head) * Mat4::rotateY(hy) * Mat4::rotateX(pitch) *
              Mat4::rotateZ(g.stunT > 0 ? 0.5f : 0.f);
    DrawParams h = d;
    h.model = hm;
    if (g.phase == 1) h.tint = h.tint * Vec3{1.3f, 1.2f, 1.0f};
    r.draw(head, h);
    // The lure: a glowing bulb at the tip of the stalk.
    Vec3 lure = hm.transformPoint({0, 0.9f, -0.75f});
    float pulse = g.stunT > 0 ? 0.4f : 1.f + 0.2f * std::sin(time_ * 6.f);
    r.billboard(lure, 1.6f * pulse, {0.4f, 1.0f, 0.9f}, 0.9f, Blend::Additive, tex_.get(TEX_SPARK));
    if (g.stunT <= 0)  // pale eyes glint through the murk
        for (int sd = -1; sd <= 1; sd += 2)
            r.billboard(hm.transformPoint({0.45f * sd, 0.22f, -0.8f}), g.phase == 1 ? 0.7f : 0.4f, {1.0f, 0.95f, 0.6f}, 0.8f,
                        Blend::Additive, tex_.get(TEX_SPARK));
    if (g.stunT > 0)  // stars of a jarred jaw
        for (int i = 0; i < 3; ++i) {
            float a = time_ * 3.f + i * 2.1f;
            r.billboard(g.head + Vec3{std::cos(a) * 0.9f, 1.0f, std::sin(a) * 0.9f}, 0.5f, {1.0f, 0.95f, 0.6f}, 0.9f,
                        Blend::Additive, tex_.get(TEX_SPARK));
        }
}

}  // namespace k64

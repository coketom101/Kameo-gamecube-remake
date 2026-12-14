// Mirefang: Mossgate Ruins boss (original design, see WORLD_DESIGN.md).
//
// A weed-choked, three-headed serpent coiled in the flooded cistern. Its heads
// are slick and armoured while raised. Each head rears back (eyes glow), then
// slams down where Fenna stood and lies dazed on the shore for a few seconds.
// That is the moment to strike; fire burns its weeds for double damage. Raised
// heads also spit water globs. All three heads must fall to lift the curse on
// the sanctum's rune seal.
#include "core/log.h"
#include "game/game.h"
#include "render/meshbuild.h"

namespace k64 {
namespace {
Prim hcol(const Vec3& c, const Mat4& xf = Mat4::identity()) {
    Prim p;
    p.color = c;
    p.xf = xf;
    p.uvScale = 0;
    return p;
}
}  // namespace

Vec3 Game::hydraHeadBase(int i) const {
    float a = hydra_.heads[i].angle;
    return hydra_.pos + Vec3{std::cos(a) * Hydra::kBaseR, 0, std::sin(a) * Hydra::kBaseR};
}

Vec3 Game::hydraHeadPos(int i) const {
    const HydraHead& h = hydra_.heads[i];
    Vec3 base = hydraHeadBase(i);
    float wl = world_.waterLevel();
    switch (h.st) {
        case HydraHead::Slam: return h.slamAt + Vec3{0, 0.5f, 0};
        case HydraHead::Rear: {
            Vec3 away = base - hydra_.pos;
            return base + away * (0.25f * std::min(1.f, h.t / Hydra::kRear)) + Vec3{0, wl + 4.6f, 0};
        }
        case HydraHead::Sunk: return base + Vec3{0, wl - 2.f, 0};
        default: {
            float sway = std::sin(hydra_.animTime * 1.3f + i * 2.1f);
            return base + Vec3{sway * 0.6f, wl + 3.4f + 0.3f * std::sin(hydra_.animTime * 2.f + i), 0};
        }
    }
}

bool Game::hitHydra(const Vec3& pt, float radius, Element el, float dmg) {
    Hydra& hy = hydra_;
    if (region_ != REGION_RUINS || !hy.awake || hy.defeated || dmg <= 0) return false;
    bool touched = false;
    for (int i = 0; i < 3; ++i) {
        HydraHead& h = hy.heads[i];
        if (h.st == HydraHead::Sunk) continue;
        if (length(hydraHeadPos(i) - pt) > radius + 0.9f) continue;
        touched = true;
        if (h.st != HydraHead::Slam) {
            if (messageT_ <= 0) showMessage("The raised heads are too slick! Wait for one to slam down.", 2.f);
            h.flash = 0.15f;
            continue;
        }
        if (h.hitCd > 0 || h.slamDamage >= Hydra::kSlamCap) continue;
        float mul = el == Element::Fire ? 2.f : el == Element::Water ? 0.5f : 1.f;
        float take = std::min(dmg * mul, Hydra::kSlamCap - h.slamDamage);
        h.hp -= take;
        h.slamDamage += take;
        h.hitCd = Hydra::kHitGap;
        h.flash = 0.3f;
        if (h.hp > 0 && h.slamDamage >= Hydra::kSlamCap) h.t = std::max(h.t, Hydra::kStun - 0.4f);  // it yanks back
        synth_.play(Sfx::Hit);
        burst(hydraHeadPos(i), el == Element::Fire ? Vec3{1, 0.55f, 0.2f} : Vec3{0.5f, 0.8f, 0.5f}, 8, 3.f, 0.4f, 0.4f);
        if (h.hp <= 0) {
            h.st = HydraHead::Sunk;
            h.t = 0;
            synth_.play(Sfx::EnemyDie);
            burst(hydraHeadPos(i), {0.4f, 0.7f, 0.5f}, 40, 6.f, 0.6f, 1.0f);
            int left = 0;
            for (const HydraHead& o : hy.heads) left += o.st != HydraHead::Sunk;
            if (left == 0) {
                hy.defeated = true;
                save_.hydraDefeated = true;
                synth_.play(Sfx::Heartstone);
                if (settings_.screenShake) shake_ = 0.8f;
                burst(hy.pos + Vec3{0, 1, 0}, {0.5f, 0.9f, 0.7f}, 90, 10.f, 0.8f, 1.6f);
                bool seal = save_.ruinsBraziers == kAllBraziers;
                if (seal)
                    for (Box& b : world_.boxes)
                        if (b.kind == BoxKind::Rune) b.alive = false;
                showMessage(seal ? "Mirefang sinks for good! The sanctum's rune seal fades away."
                                 : "Mirefang sinks for good! Its curse on the rune seal is broken. Now light the braziers.",
                            5.f);
                autosave();
                logf("hydra defeated");
            } else {
                showMessage(std::string("A head goes under! ") + std::to_string(left) + (left == 1 ? " head left." : " heads left."), 2.5f);
            }
        }
    }
    return touched;
}

void Game::updateHydra(float dt) {
    Hydra& hy = hydra_;
    if (region_ != REGION_RUINS || hy.defeated) return;
    hy.animTime += dt;
    float d = lenXZ(p_.pos - hy.pos);
    if (!hy.awake) {
        if (d < Hydra::kWakeR) {
            hy.awake = true;
            showMessage("Mirefang rises from the cistern! Its heads are slick... wait for one to slam down.", 5.f);
            synth_.play(Sfx::Splash);
            if (settings_.screenShake) shake_ = 0.4f;
            burst(hy.pos + Vec3{0, 1, 0}, {0.6f, 0.8f, 1.0f}, 60, 7.f, 0.8f, 1.2f);
            startBossIntro("MIREFANG", "Many-headed warden of the drowned cistern", hy.pos + Vec3{0, 3, 0});
        }
        return;
    }
    bool inReach = d < Hydra::kReach + Hydra::kBaseR;
    int rearing = 0;
    for (const HydraHead& h : hy.heads) rearing += h.st == HydraHead::Rear || h.st == HydraHead::Slam;
    for (int i = 0; i < 3; ++i) {
        HydraHead& h = hy.heads[i];
        h.t += dt;
        h.flash = std::max(0.f, h.flash - dt);
        h.hitCd = std::max(0.f, h.hitCd - dt);
        if (h.st == HydraHead::Idle) {
            // idle necks slide round the cistern to face Fenna, fanned out
            Vec3 toP = p_.pos - hy.pos;
            float want = std::atan2(toP.z, toP.x) + (i - 1) * 0.55f;
            h.angle = wrapAngle(h.angle + std::clamp(wrapAngle(want - h.angle), -0.7f * dt, 0.7f * dt));
        }
        switch (h.st) {
            case HydraHead::Idle:
                // only one head lunges at a time; the others keep watch and spit
                if (inReach && rearing == 0 && h.t > 1.6f + 0.9f * i) {
                    h.st = HydraHead::Rear;
                    h.t = 0;
                    Vec3 base = hydraHeadBase(i);
                    Vec3 to = p_.pos - base;
                    to.y = 0;
                    float l = length(to);
                    if (l > Hydra::kReach) to = to * (Hydra::kReach / l);
                    h.slamAt = base + to;
                    h.slamAt.y = std::max(world_.terrainHeight(h.slamAt.x, h.slamAt.z), world_.waterLevel());
                    ++rearing;
                }
                break;
            case HydraHead::Rear:
                if (h.t > Hydra::kRear) {
                    h.st = HydraHead::Slam;
                    h.t = 0;
                    h.slamDamage = 0;
                    synth_.play(Sfx::Break);
                    if (settings_.screenShake) shake_ = std::max(shake_, 0.3f);
                    burst(h.slamAt + Vec3{0, 0.3f, 0}, {0.6f, 0.8f, 0.9f}, 24, 6.f, 0.5f, 0.6f);
                    if (lenXZ(p_.pos - h.slamAt) < 1.6f && p_.pos.y < h.slamAt.y + 1.5f) hurtPlayer(1, h.slamAt);
                }
                break;
            case HydraHead::Slam:
                if (int(h.t * 4) != int((h.t - dt) * 4))
                    burst(hydraHeadPos(i) + Vec3{0, 0.8f, 0}, {1.0f, 1.0f, 0.5f}, 2, 1.f, 0.3f, 0.3f);  // dazed sparks
                if (h.t > Hydra::kStun) {
                    h.st = HydraHead::Idle;
                    h.t = 0;
                }
                break;
            case HydraHead::Sunk: break;
        }
    }
    // Spit water globs from a watching head.
    hy.spitCd -= dt;
    if (hy.spitCd <= 0 && d < 22.f) {
        hy.spitCd = 2.6f;
        for (int i = 0; i < 3; ++i) {
            int k = (hy.spitHead + i) % 3;
            if (hy.heads[k].st != HydraHead::Idle) continue;
            hy.spitHead = k + 1;
            Vec3 from = hydraHeadPos(k);
            Vec3 aim = p_.pos + Vec3{0, 0.8f, 0} - from;
            float t = std::max(0.5f, length(aim) / 13.f);
            Vec3 v = aim / t + Vec3{0, 0.5f * 9.f * t, 0};  // lob that lands on target under 9 m/s^2
            Projectile pr{from, v, t + 0.6f, 1.f, 0.45f, Element::Water, false, 2};
            projectiles_.push_back(pr);
            synth_.play(Sfx::Spit);
            break;
        }
    }
}

void Game::renderHydra(Rasterizer& r) {
    if (region_ != REGION_RUINS) return;
    static Mesh seg, head, weed;
    if (seg.verts.empty()) {
        const Vec3 skin{0.28f, 0.45f, 0.4f}, belly{0.6f, 0.65f, 0.45f};
        addSphere(seg, 0.55f, 7, 5, hcol(skin));
        addSphere(seg, 0.35f, 5, 3, hcol(belly, Mat4::translate({0, -0.25f, -0.2f})));
        addSphere(head, 0.7f, 8, 6, hcol(skin * 1.1f, Mat4::scale({0.9f, 0.7f, 1.3f})));
        addBox(head, {0.45f, 0.12f, 0.45f}, hcol(belly, Mat4::translate({0, -0.32f, -0.55f})));  // jaw
        addSphere(head, 0.12f, 5, 4, hcol({1.0f, 0.85f, 0.2f}, Mat4::translate({-0.35f, 0.2f, -0.6f})));
        addSphere(head, 0.12f, 5, 4, hcol({1.0f, 0.85f, 0.2f}, Mat4::translate({0.35f, 0.2f, -0.6f})));
        for (int i = 0; i < 4; ++i)  // trailing weed fronds
            addFin(weed, {0, 0, 0}, {-0.25f + 0.17f * i, 0.9f, 0.6f}, {-0.1f + 0.17f * i, 0.1f, 0.8f}, hcol({0.35f, 0.6f, 0.2f}));
    }
    const Hydra& hy = hydra_;
    if (hy.defeated) return;
    DrawParams d;
    d.dynamicLight = true;
    d.tex = tex_.get(TEX_MOSS);
    float wl = world_.waterLevel();
    for (int i = 0; i < 3; ++i) {
        const HydraHead& h = hy.heads[i];
        if (h.st == HydraHead::Sunk || (!hy.awake && i > 0)) continue;
        Vec3 base = hydraHeadBase(i) + Vec3{0, wl - 1.f, 0};
        Vec3 tip = hy.awake ? hydraHeadPos(i) : base + Vec3{0, 0.9f, 0};
        // neck: a bowed chain of segments from the water to the head
        Vec3 bow = (base + tip) * 0.5f + Vec3{0, h.st == HydraHead::Slam ? 2.2f : 0.8f, 0};
        const int n = 9;
        for (int k = 0; k < n; ++k) {
            float t = float(k) / n;
            Vec3 q = lerp(lerp(base, bow, t), lerp(bow, tip, t), t);
            float s = 1.15f - 0.4f * t;
            DrawParams sd = d;
            sd.model = Mat4::translate(q) * Mat4::scale({s, s, s});
            if (h.flash > 0) sd.tint = lerp(Vec3{1, 1, 1}, Vec3{2.5f, 2.5f, 2.5f}, h.flash * 3);
            r.draw(seg, sd);
        }
        Vec3 look = h.st == HydraHead::Slam ? (h.slamAt - hydraHeadBase(i)) : (p_.pos - tip);
        float yaw = std::atan2(-look.x, -look.z);
        DrawParams hd = d;
        hd.model = Mat4::translate(tip) * Mat4::rotateY(yaw) * Mat4::rotateX(h.st == HydraHead::Slam ? 0.f : -0.2f);
        if (h.st == HydraHead::Rear) hd.tint = lerp(Vec3{1, 1, 1}, Vec3{1.8f, 1.5f, 0.8f}, std::min(1.f, h.t / Hydra::kRear));
        if (h.flash > 0) hd.tint = lerp(hd.tint, Vec3{2.5f, 2.5f, 2.5f}, h.flash * 3);
        r.draw(head, hd);
        DrawParams wd = hd;
        wd.tex = nullptr;
        wd.cull = false;
        r.draw(weed, wd);
        if (h.st == HydraHead::Rear)
            r.billboard(tip + Vec3{0, 0.3f, 0}, 1.5f + h.t, {1.0f, 0.8f, 0.3f}, 0.6f, Blend::Additive, tex_.get(TEX_SPARK));
        if (h.st == HydraHead::Rear || h.st == HydraHead::Slam)  // landing marker
            r.billboard(h.slamAt + Vec3{0, 0.15f, 0}, 2.4f, {0.5f, 0.8f, 1.0f}, h.st == HydraHead::Rear ? 0.4f : 0.15f,
                        Blend::Additive, tex_.get(TEX_SPARK));
    }
}

}  // namespace k64

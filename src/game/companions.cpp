// Capture (Spirit Lantern), tamed companions and the creature collection screen.
// The capture/companion *mechanics* follow documented GameCube-era concepts
// (see HISTORICAL_EVIDENCE.md); Thornlings and all names here are original.
#include "core/log.h"
#include "game/game.h"
#include "render/font.h"

namespace k64 {
namespace {
const Vec3 kCapGold{1.0f, 0.85f, 0.35f}, kCapWhite{1, 1, 1};
int capScale(const Rasterizer& r, bool large) { return std::max(1, r.height() / 240) + (large ? 1 : 0); }
void capCenter(Rasterizer& r, int y, const std::string& s, const Vec3& c, int sc) {
    drawText(r, (r.width() - textWidth(s, sc)) / 2, y, s, c, sc);
}
}  // namespace

const char* thornlingStageName(int stage) {
    static const char* n[3] = {"Thornling", "Briarguard", "Rosewarden"};
    return n[std::clamp(stage, 0, 2)];
}

bool Game::tryCapture(Enemy& e) {
    if (!e.alive) return false;
    if (int(save_.thornlings.size()) >= kMaxThornlings) {
        showMessage("Your Spirit Lantern is full.", 2.f);
        return false;
    }
    if (e.hp > 1.5f) {
        showMessage("Too strong to capture! Weaken it first.", 2.f);
        burst(e.pos + Vec3{0, 0.8f, 0}, {0.8f, 0.6f, 1}, 6, 2.f, 0.4f, 0.4f);
        return false;
    }
    // Start the vortex: the weaker the creature, the weaker its tug.
    static Rng rng(0xB0B);
    capture_ = CaptureState{};
    capture_.enemy = int(&e - enemies_.data());
    float a = rng.range(0, 2 * kPi);
    capture_.bx = std::cos(a) * 0.85f;
    capture_.by = std::sin(a) * 0.85f;
    capture_.tugAngle = rng.range(0, 2 * kPi);
    capture_.strength = 0.35f + 0.4f * std::clamp(e.hp / 1.5f, 0.f, 1.f);
    mode_ = Mode::Capture;
    synth_.play(Sfx::Transform);
    logf("capture vortex started (strength %.2f)", capture_.strength);
    return true;
}

void Game::updateCapture(float dt, const InputState& in) {
    CaptureState& c = capture_;
    static Rng rng(0xC0DE);
    c.time += dt;
    // The creature's will: a tug that changes direction every so often.
    c.tugT -= dt;
    if (c.tugT <= 0) {
        c.tugAngle += rng.range(1.2f, 4.f);
        c.tugT = rng.range(0.35f, 0.9f);
    }
    float tx = std::cos(c.tugAngle), ty = std::sin(c.tugAngle);
    // A gentle inward swirl helps; the stick does the rest.
    float r = std::sqrt(c.bx * c.bx + c.by * c.by);
    float swirl = 0.25f;
    float vx = in.moveX * 1.3f + tx * c.strength - c.by * swirl - c.bx * 0.08f;
    float vy = in.moveY * 1.3f + ty * c.strength + c.bx * swirl - c.by * 0.08f;
    c.bx += vx * dt;
    c.by += vy * dt;
    r = std::sqrt(c.bx * c.bx + c.by * c.by);
    if (r < CaptureState::kHeart) c.hold += dt;
    else c.hold = std::max(0.f, c.hold - dt * 0.5f);
    if (c.hold >= CaptureState::kHoldNeeded) finishCapture(true);
    else if (r > CaptureState::kEscape || c.time > CaptureState::kTimeLimit) finishCapture(false);
}

void Game::finishCapture(bool success) {
    mode_ = Mode::Playing;
    if (capture_.enemy < 0 || capture_.enemy >= int(enemies_.size())) return;
    Enemy& e = enemies_[capture_.enemy];
    capture_.enemy = -1;
    if (!success) {
        e.hurtT = 0.5f;
        e.hp = std::min(e.hp + 0.5f, 1.5f);  // it shakes off a little damage
        burst(e.pos + Vec3{0, 0.8f, 0}, {0.8f, 0.6f, 1}, 12, 4.f, 0.4f, 0.5f);
        synth_.play(Sfx::Hurt);
        showMessage("It broke free of the lantern! Weaken it and try again.", 2.5f);
        logf("capture failed");
        return;
    }
    e.alive = false;
    save_.thornlings.push_back(CreatureProgress{});
    burst(e.pos + Vec3{0, 0.8f, 0}, {0.8f, 0.6f, 1}, 40, 5.f, 0.5f, 1.0f);
    synth_.play(Sfx::Rescue);
    showMessage("Captured a wild bramble! It's now a tamed Thornling and will fight beside you.", 4.f);
    spawnCompanions();
    logf("captured thornling (%zu total)", save_.thornlings.size());
}

void Game::renderCapture(Rasterizer& r) {
    // Swirling bands of colour around a dark heart (original presentation).
    int w = r.width(), h = r.height();
    float cx = w * 0.5f, cy = h * 0.5f, R = std::min(w, h) * 0.42f;
    int step = std::max(2, h / 120);
    for (int y = 0; y < h; y += step)
        for (int x = 0; x < w; x += step) {
            float dx = (x - cx) / R, dy = (y - cy) / R;
            float d = std::sqrt(dx * dx + dy * dy);
            float a = std::atan2(dy, dx);
            float band = a * 3.f + d * 9.f - time_ * 4.f;
            Vec3 col{0.5f + 0.5f * std::sin(band), 0.5f + 0.5f * std::sin(band + 2.1f), 0.5f + 0.5f * std::sin(band + 4.2f)};
            col = lerp(col, Vec3{0.85f, 0.75f, 1.0f}, 0.35f);
            float dark = saturate((0.32f - d) / 0.32f);  // the heart
            col = lerp(col, Vec3{0.05f, 0.0f, 0.1f}, dark);
            float alpha = d > 1.25f ? 0.35f : 0.9f;
            r.fillRect(x, y, step, step, col, alpha);
        }
    // heart ring
    for (int i = 0; i < 48; ++i) {
        float a = i * 2 * kPi / 48 + time_;
        r.fillRect(int(cx + std::cos(a) * CaptureState::kHeart * R) - 1, int(cy + std::sin(a) * CaptureState::kHeart * R) - 1, 3, 3,
                   {1, 1, 0.8f});
    }
    // bubble
    const CaptureState& c = capture_;
    int bx = int(cx + c.bx * R), by = int(cy - c.by * R);
    int br = std::max(4, int(R * 0.09f));
    for (int y = -br; y <= br; ++y)
        for (int x = -br; x <= br; ++x) {
            float d = std::sqrt(float(x * x + y * y)) / br;
            if (d > 1) continue;
            Vec3 col = d > 0.75f ? Vec3{1, 1, 1} : Vec3{0.75f, 0.6f, 1.0f};
            r.putPixel(bx + x, by + y, col, d > 0.75f ? 0.9f : 0.55f);
        }
    // tug arrow
    for (int i = 0; i < 6; ++i) {
        float t = br + 2 + i * 3;
        r.fillRect(bx + int(std::cos(c.tugAngle) * t) - 1, by - int(std::sin(c.tugAngle) * t) - 1, 3, 3, {1, 0.4f, 0.3f});
    }
    int sc = capScale(r, settings_.largeText);
    capCenter(r, 10 * sc, "CAPTURE!", kCapGold, sc * 2);
    capCenter(r, 30 * sc, "Steer the lantern into the heart of the vortex", kCapWhite, sc);
    // time and hold bars
    float tl = 1.f - c.time / CaptureState::kTimeLimit;
    r.fillRect(w / 4, h - 20 * sc, w / 2, 4 * sc, {0.1f, 0.1f, 0.2f});
    r.fillRect(w / 4, h - 20 * sc, int(w / 2 * tl), 4 * sc, {0.9f, 0.5f, 0.9f});
    r.fillRect(w / 4, h - 13 * sc, int(w / 2 * c.hold / CaptureState::kHoldNeeded), 3 * sc, {1, 0.9f, 0.4f});
}

void Game::spawnCompanions() {
    std::vector<Companion> next;
    for (int i = 0; i < int(save_.thornlings.size()) && i < kMaxCompanions; ++i) {
        Companion c;
        c.index = i;
        bool found = false;
        for (const Companion& old : companions_)
            if (old.index == i) { c = old; found = true; }
        if (!found) {
            c.pos = p_.pos + Vec3{i == 0 ? -1.5f : 1.5f, 0.5f, 1.5f};
        }
        next.push_back(c);
    }
    companions_ = std::move(next);
}

void Game::updateCompanions(float dt) {
    for (size_t ci = 0; ci < companions_.size(); ++ci) {
        Companion& c = companions_[ci];
        c.animTime += dt;
        c.attackCd = std::max(0.f, c.attackCd - dt);
        CreatureProgress& prog = save_.thornlings[c.index];
        // pick a target: nearest live enemy close to Fenna
        Enemy* target = nullptr;
        float best = 10.f;
        for (Enemy& e : enemies_) {
            if (!e.alive) continue;
            float d = length(e.pos - p_.pos);
            if (d < best) { best = d; target = &e; }
        }
        Vec3 goal;
        float speed;
        if (target) {
            goal = target->pos;
            speed = 5.5f + 0.5f * prog.stage();
        } else {
            Vec3 back{std::sin(p_.yaw), 0, std::cos(p_.yaw)};
            Vec3 side{std::cos(p_.yaw), 0, -std::sin(p_.yaw)};
            goal = p_.pos + back * 2.f + side * (ci == 0 ? -1.4f : 1.4f);
            speed = 7.f;
        }
        Vec3 to = goal - c.pos;
        to.y = 0;
        float d = length(to);
        Vec3 want = d > (target ? 1.0f : 0.6f) ? to / d * std::min(speed, d * 4.f) : Vec3{0, 0, 0};
        c.vel.x = approach(c.vel.x, want.x, 30 * dt);
        c.vel.z = approach(c.vel.z, want.z, 30 * dt);
        c.vel.y -= 25 * dt;
        c.pos += c.vel * dt;
        world_.resolveCylinder(c.pos, 0.45f, 1.0f);
        float g = world_.groundHeight(c.pos.x, c.pos.z, c.pos.y, 0.45f);
        if (world_.inWater(c.pos.x, c.pos.z)) g = std::max(g, world_.waterLevel() - 0.4f);  // paddle on the surface
        if (c.pos.y <= g) { c.pos.y = g; c.vel.y = 0; }
        if (lenXZ(c.vel) > 0.3f) c.yaw = std::atan2(-c.vel.x, -c.vel.z);
        if (length(c.pos - p_.pos) > 25.f) {  // fell behind: hop back
            c.pos = p_.pos + Vec3{0, 0.5f, 0};
            c.vel = {};
        }
        if (target && d < 1.4f && c.attackCd <= 0) {
            c.attackCd = 1.0f;
            float dmg = 1.f + 0.5f * prog.stage();
            int before = prog.stage();
            damageEnemy(*target, dmg, Element::Plant, c.pos);
            if (!target->alive) {
                prog.xp += 12;
                if (prog.stage() > before) {
                    showMessage(std::string("Your Thornling evolved into a ") + thornlingStageName(prog.stage()) + "!", 3.5f);
                    synth_.play(Sfx::Transform);
                    burst(c.pos + Vec3{0, 0.6f, 0}, {0.5f, 1, 0.5f}, 30, 4.f, 0.5f, 0.8f);
                }
            }
        }
    }
}

void Game::renderCollection(Rasterizer& r) {
    int sc = std::max(1, r.height() / 240) + (settings_.largeText ? 1 : 0);
    int w = std::min(r.width() - 8 * sc, 300 * sc), h = std::min(r.height() - 8 * sc, 200 * sc);
    int x = (r.width() - w) / 2, y = (r.height() - h) / 2;
    drawPanel(r, x, y, w, h, 0.9f);
    const Vec3 gold{1, 0.85f, 0.35f}, white{1, 1, 1}, dim{0.65f, 0.65f, 0.75f};
    drawText(r, x + 6 * sc, y + 5 * sc, "CREATURES", gold, sc);
    int ly = y + 17 * sc;
    for (int f = FORM_STONEHORN; f < FORM_COUNT; ++f) {
        const FormStats& fs = formStats(Form(f));
        bool ok = save_.unlocked[f];
        const CreatureProgress& pr = save_.progress[f];
        std::string stageName = "?";
        for (const auto& re : roster())
            if (std::string(re.name) == fs.name) stageName = re.stages[pr.stage()];
        std::string line = ok ? std::string(fs.name) + "  " + elementName(fs.element) + "  LV" + std::to_string(pr.level()) +
                                    "  " + stageName
                              : "??? (not yet rescued)";
        drawText(r, x + 6 * sc, ly, line, ok ? white : dim, sc);
        ly += 9 * sc;
        if (ok) {
            drawText(r, x + 14 * sc, ly, std::string(fs.basicName) + " / " + fs.specialName, dim, sc);
            ly += 9 * sc;
            int nextXp = CreatureProgress::xpForLevel(std::min(10, pr.level() + 1));
            int bw = 100 * sc;
            r.fillRect(x + 14 * sc, ly, bw, 3 * sc, {0.1f, 0.1f, 0.2f});
            int prevXp = CreatureProgress::xpForLevel(pr.level());
            float t = pr.level() >= 10 ? 1.f : saturate(float(pr.xp - prevXp) / float(std::max(1, nextXp - prevXp)));
            r.fillRect(x + 14 * sc, ly, int(bw * t), 3 * sc, {0.4f, 0.9f, 0.5f});
            ly += 6 * sc;
        }
    }
    ly += 3 * sc;
    drawText(r, x + 6 * sc, ly, "TAMED COMPANIONS  (" + std::to_string(save_.thornlings.size()) + "/" +
                                     std::to_string(kMaxThornlings) + ")", gold, sc);
    ly += 10 * sc;
    if (save_.thornlings.empty())
        drawText(r, x + 6 * sc, ly, "Weaken a wild bramble, then press K as Fenna.", dim, sc);
    for (size_t i = 0; i < save_.thornlings.size() && ly < y + h - 20 * sc; ++i) {
        const CreatureProgress& t = save_.thornlings[i];
        std::string line = std::string(thornlingStageName(t.stage())) + " LV" + std::to_string(t.level()) +
                           (int(i) < kMaxCompanions ? "  (in party)" : "  (resting)");
        drawText(r, x + 6 * sc, ly, line, int(i) < kMaxCompanions ? white : dim, sc);
        ly += 9 * sc;
    }
    drawText(r, x + 6 * sc, y + h - 11 * sc, "Esc / Enter: back", dim, sc);
}

}  // namespace k64

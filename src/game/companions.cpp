// Capture (Spirit Lantern), tamed companions and the creature collection screen.
// The capture/companion *mechanics* follow documented GameCube-era concepts
// (see HISTORICAL_EVIDENCE.md); Thornlings and all names here are original.
#include "core/log.h"
#include "game/game.h"
#include "render/font.h"

namespace k64 {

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
    e.alive = false;
    save_.thornlings.push_back(CreatureProgress{});
    burst(e.pos + Vec3{0, 0.8f, 0}, {0.8f, 0.6f, 1}, 40, 5.f, 0.5f, 1.0f);
    synth_.play(Sfx::Rescue);
    showMessage("Captured a wild bramble! It's now a tamed Thornling and will fight beside you.", 4.f);
    spawnCompanions();
    logf("captured thornling (%zu total)", save_.thornlings.size());
    return true;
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

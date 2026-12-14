// Side quests and hidden collectibles (original reconstruction content).
// - Each realm hides three Bloom Seeds in out-of-the-way nooks.
// - Eight realms have a villager who lost a keepsake somewhere in that realm.
// Spots are chosen from the realm's own geometry: a flood fill from the spawn point
// finds the ground Fenna can walk to, and the seeds go to the furthest, most tucked-away
// corners of it. That keeps every seed reachable without hand-placing 27 points.
#include <algorithm>
#include <queue>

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

// One villager per realm (index = region). All names and designs are original.
struct Villager {
    const char* name;
    const char* item;
    const char* ask;
    const char* thanks;
    const char* after;
    Vec3 fur, accent;
    int ears;  // 0 round, 1 long, 2 tufted, 3 none
};
const Villager kVillagers[REGION_COUNT] = {
    {"Tansy", "acorn lantern",
     "Tansy: Oh! A fairy! I dropped my acorn lantern while I was foraging. It rolled off somewhere quiet... could you look?",
     "Tansy: My acorn lantern! Now I can forage after dusk again. Take these, they're the plumpest grubs I found!",
     "Tansy: The glade feels lighter since the cages broke. Thank you, Fenna.", {0.55f, 0.4f, 0.28f}, {0.85f, 0.35f, 0.3f}, 0},
    {nullptr, nullptr, nullptr, nullptr, nullptr, {}, {}, 0},  // hub: Warden Olm
    {"Grumble", "lucky pick",
     "Grumble: Hrmph. Lost my lucky pick in these tunnels. Not that I need luck. ...I do need it. Find it?",
     "Grumble: That's my pick! Still warm from the crystal-light. You're all right, wing-girl. Here, for your critters.",
     "Grumble: Mind the dark spots. And the bright ones. Mind all the spots.", {0.35f, 0.3f, 0.32f}, {0.95f, 0.8f, 0.3f}, 3},
    {"Sorrel", "rune tablet",
     "Sorrel: Ah, a visitor. I was copying the old runes when a gust took my tablet. It must be in some forgotten corner.",
     "Sorrel: My tablet, unbroken! These runes speak of creatures who shared one heart with the tree. A reward, please.",
     "Sorrel: Every stone here remembers something. I am only writing it down.", {0.5f, 0.55f, 0.4f}, {0.75f, 0.65f, 0.45f}, 3},
    {"Nib", "woolly scarf",
     "Nib: B-b-brr! The wind stole my woolly scarf! It blew off somewhere out of the wind. Please, before my beak freezes!",
     "Nib: My scarf! Toasty again! I've been saving these grubs. You have them!",
     "Nib: Snow's nicer when you're warm. Did you know that? I know that now.", {0.2f, 0.22f, 0.3f}, {0.9f, 0.3f, 0.35f}, 2},
    {"Cinderwick", "smithing tongs",
     "Cinderwick: Can't work the forge without my tongs, and I set them down... somewhere I can't recall. Find them?",
     "Cinderwick: There they are! Not a scratch. A smith pays her debts. Take this.",
     "Cinderwick: The vents sing when the beacons burn. Best music in the realm.", {0.7f, 0.3f, 0.15f}, {0.25f, 0.2f, 0.2f}, 1},
    {"Tick", "winding key",
     "Tick: Tick-tick. My winding key has gone astray. Without it I will run down by evening. Tick... please hurry.",
     "Tick: Key restored! Spring wound! Ticking at full speed! Reward dispensed, with gratitude.",
     "Tick: The old machines wake one gear at a time. So do I.", {0.75f, 0.6f, 0.3f}, {0.4f, 0.45f, 0.5f}, 0},
    {"Pearl", "shell comb",
     "Pearl: My grandmother's shell comb slipped out of my paws by the water. It's somewhere along these old halls.",
     "Pearl: You found it! Grandmother would have liked you. These are for your creatures.",
     "Pearl: The tide hums at night. Come listen sometime.", {0.45f, 0.35f, 0.3f}, {0.55f, 0.85f, 0.9f}, 0},
    {nullptr, nullptr, nullptr, nullptr, nullptr, {}, {}, 0},  // sky: filled below
    {nullptr, nullptr, nullptr, nullptr, nullptr, {}, {}, 0},  // citadel: no villager
};
const Villager kSkyVillager = {
    "Breeze", "wind compass",
    "Breeze: Lost, lost! My wind compass fell out of my satchel. Without it every isle looks the same!",
    "Breeze: My compass! It points home again. Fly well, little wing. Take these.",
    "Breeze: Up here the clouds are the sea, and the wind is the tide.", {0.95f, 0.85f, 0.6f}, {0.4f, 0.6f, 0.95f}, 1};

const Villager* villagerFor(int region) {
    if (region == REGION_SKY) return &kSkyVillager;
    if (region < 0 || region >= REGION_COUNT || !kVillagers[region].name) return nullptr;
    return &kVillagers[region];
}
}  // namespace

constexpr int kVillagerBase = 100;  // Npc::id for villagers = kVillagerBase + region

bool Game::hasVillager(int region) const { return villagerFor(region) != nullptr; }
const char* Game::villagerName(int region) const {
    const Villager* v = villagerFor(region);
    return v ? v->name : "";
}

int Game::seedsFound() const {
    int n = 0;
    for (int m : save_.seeds) n += __builtin_popcount(unsigned(m & 7));
    return n;
}

int Game::seedsTotal() const {
    int n = 0;
    for (int r = 0; r < REGION_COUNT; ++r) n += r == REGION_HUB ? 0 : kSeedsPerRealm;
    return n;
}

// Walkable-ground flood fill and spot selection. Runs on the freshly built world,
// before any save state removes walls, so the spots never move between visits.
void Game::placeSecrets() {
    secretSpots_.clear();
    if (region_ == REGION_HUB) return;
    const float g = 1.5f, lim = world_.half() - 4.f;
    const int n = int(2 * lim / g) + 1;
    auto cx = [&](int i) { return -lim + i * g; };
    std::vector<float> h(n * n);
    std::vector<char> walk(n * n, 0);
    float wl = world_.waterLevel();
    for (int j = 0; j < n; ++j)
        for (int i = 0; i < n; ++i) {
            float x = cx(i), z = cx(j);
            float hh = world_.terrainHeight(x, z);
            h[j * n + i] = hh;
            bool ok = !world_.inWater(x, z) && hh > world_.pitY + 0.5f;
            if ((world_.lava || world_.cloudSea) && hh < wl + 0.3f) ok = false;
            for (size_t b = 0; ok && b < world_.boxes.size(); ++b) {
                const Box& bx = world_.boxes[b];
                if (!bx.alive) continue;
                if (x > bx.mn.x - 0.5f && x < bx.mx.x + 0.5f && z > bx.mn.z - 0.5f && z < bx.mx.z + 0.5f &&
                    bx.mx.y > hh + 0.5f && bx.mn.y < hh + 2.f)
                    ok = false;
            }
            walk[j * n + i] = ok;
        }
    // Start from the walkable cell nearest the spawn point.
    auto cellOf = [&](const Vec3& p) {
        int i = std::clamp(int(std::round((p.x + lim) / g)), 0, n - 1), j = std::clamp(int(std::round((p.z + lim) / g)), 0, n - 1);
        return j * n + i;
    };
    int start = cellOf(world_.playerSpawn);
    if (!walk[start]) {
        float best = 1e9f;
        for (int c = 0; c < n * n; ++c)
            if (walk[c]) {
                float d = lenXZ(Vec3{cx(c % n), 0, cx(c / n)} - world_.playerSpawn);
                if (d < best) { best = d; start = c; }
            }
    }
    std::vector<int> dist(n * n, -1);
    std::queue<int> q;
    if (walk[start]) { dist[start] = 0; q.push(start); }
    while (!q.empty()) {
        int c = q.front();
        q.pop();
        int i = c % n, j = c / n;
        const int di[4] = {1, -1, 0, 0}, dj[4] = {0, 0, 1, -1};
        for (int k = 0; k < 4; ++k) {
            int ni = i + di[k], nj = j + dj[k];
            if (ni < 0 || nj < 0 || ni >= n || nj >= n) continue;
            int nc = nj * n + ni;
            if (!walk[nc] || dist[nc] >= 0 || std::fabs(h[nc] - h[c]) > 0.9f) continue;
            dist[nc] = dist[c] + 1;
            q.push(nc);
        }
    }
    auto posOf = [&](int c) { return Vec3{cx(c % n), h[c], cx(c / n)}; };
    // Things a secret shouldn't sit next to: motes, gates, cages, the spawn.
    std::vector<std::pair<Vec3, float>> avoid;
    for (const Vec3& m : world_.motes) avoid.push_back({m, 5.f});
    for (const Portal& p : world_.portals) avoid.push_back({p.pos, 8.f});
    for (const auto& c : world_.cageSpots) avoid.push_back({c.first, 5.f});
    avoid.push_back({world_.playerSpawn, 15.f});
    std::vector<int> cand;
    for (int c = 0; c < n * n; ++c) {
        if (dist[c] < 0) continue;
        Vec3 p = posOf(c);
        bool ok = true;
        for (const auto& a : avoid)
            if (lenXZ(p - a.first) < a.second) { ok = false; break; }
        if (!ok) continue;
        // A nook: some blocked ground close by (a wall, a rock, the water's edge).
        int i = c % n, j = c / n, blocked = 0;
        for (int dj = -2; dj <= 2; ++dj)
            for (int di = -2; di <= 2; ++di) {
                int ni = i + di, nj = j + dj;
                if (ni < 0 || nj < 0 || ni >= n || nj >= n || !walk[nj * n + ni]) ++blocked;
            }
        if (blocked >= 3) cand.push_back(c);
    }
    if (cand.empty())  // tiny realm: fall back to any reachable ground
        for (int c = 0; c < n * n; ++c)
            if (dist[c] > 4) cand.push_back(c);
    // Greedy far-point picks: far along the path from spawn, and spread apart.
    const int want = kSeedsPerRealm + (hasVillager(region_) ? 1 : 0);
    std::vector<int> chosen;
    for (int k = 0; k < want && !cand.empty(); ++k) {
        int best = -1;
        float bestScore = -1;
        for (int c : cand) {
            float s = dist[c] * g;
            for (int o : chosen) s = std::min(s, lenXZ(posOf(c) - posOf(o)) * 1.2f);
            if (s > bestScore) { bestScore = s; best = c; }
        }
        if (best < 0) break;
        chosen.push_back(best);
    }
    for (int c : chosen) secretSpots_.push_back(posOf(c) + Vec3{0, 0.7f, 0});
    // The villager stands a few steps from the spawn point, on open ground.
    if (const Villager* v = villagerFor(region_)) {
        int spot = -1;
        for (int c = 0; c < n * n && spot < 0; ++c) {
            if (dist[c] < 0) continue;
            float d = lenXZ(posOf(c) - world_.playerSpawn);
            if (d < 5.f || d > 8.f) continue;
            bool clear = true;
            for (const Portal& p : world_.portals) clear &= lenXZ(posOf(c) - p.pos) > 5.f;
            for (const auto& cs : world_.cageSpots) clear &= lenXZ(posOf(c) - cs.first) > 4.f;
            if (clear) spot = c;
        }
        if (spot >= 0) {
            Vec3 p = posOf(spot);
            Npc npc;
            npc.pos = p;
            npc.yaw = std::atan2(-(world_.playerSpawn.x - p.x), -(world_.playerSpawn.z - p.z));
            npc.id = kVillagerBase + region_;
            world_.npcs.push_back(npc);
            logf("villager %s at (%.1f, %.1f)", v->name, p.x, p.z);
        }
    }
    logf("secrets: %zu spots in %s", secretSpots_.size(), regionName(region_));
}

void Game::updateSecrets() {
    if (region_ == REGION_HUB) return;
    for (int k = 0; k < int(secretSpots_.size()); ++k) {
        if (lenXZ(p_.pos - secretSpots_[k]) > 1.4f || std::fabs(p_.pos.y + 0.7f - secretSpots_[k].y) > 2.f) continue;
        if (k < kSeedsPerRealm) {
            if (save_.seeds[region_] & (1 << k)) continue;
            save_.seeds[region_] |= 1 << k;
            burst(secretSpots_[k], {1.0f, 0.9f, 0.4f}, 40, 4.f, 0.4f, 1.0f);
            synth_.play(Sfx::Collect);
            int here = __builtin_popcount(unsigned(save_.seeds[region_] & 7));
            if (seedsFound() == seedsTotal()) {
                p_.maxHealth += 1;
                p_.health = p_.maxHealth;
                showMessage("Every Bloom Seed found! The Great Tree's gift: one more heart.", 5.f);
            } else {
                showMessage("Bloom Seed found! " + std::to_string(here) + " of 3 in this realm, " + std::to_string(seedsFound()) +
                                " of " + std::to_string(seedsTotal()) + " in all.",
                            3.5f);
            }
            autosave();
        } else if (!(save_.keepsakes & (1 << region_))) {
            const Villager* v = villagerFor(region_);
            if (!v) continue;
            save_.keepsakes |= 1 << region_;
            burst(secretSpots_[k], {0.9f, 0.9f, 1.0f}, 30, 3.f, 0.4f, 0.8f);
            synth_.play(Sfx::Heartstone);
            showMessage(std::string("You found ") + v->name + "'s " + v->item + "! Take it back to " + v->name + ".", 4.f);
            autosave();
        }
    }
}

bool Game::talkToVillager(const Npc& npc) {
    int region = npc.id - kVillagerBase;
    const Villager* v = villagerFor(region);
    if (!v) return false;
    bool found = save_.keepsakes & (1 << region), done = save_.questsDone & (1 << region);
    if (found && !done) {
        save_.questsDone |= 1 << region;
        // Reward: glowgrubs and a share of experience for every creature Fenna has freed.
        save_.food = std::min(kMaxFood, save_.food + 3);
        for (int f = FORM_STONEHORN; f < FORM_COUNT; ++f)
            if (save_.unlocked[f]) save_.progress[f].xp += 60;
        burst(npc.pos + Vec3{0, 1.5f, 0}, {1.0f, 0.85f, 0.5f}, 40, 3.f, 0.4f, 1.0f);
        synth_.play(Sfx::Heartstone);
        showMessage(std::string(v->thanks) + "  (+3 glowgrubs, +60 XP for every creature)", 6.f);
        autosave();
    } else {
        showMessage(done ? v->after : v->ask, 5.f);
        synth_.play(Sfx::MenuSelect);
    }
    return true;
}

int Game::questsDone() const { return __builtin_popcount(unsigned(save_.questsDone)); }
int Game::questsTotal() const {
    int n = 0;
    for (int r = 0; r < REGION_COUNT; ++r) n += hasVillager(r);
    return n;
}

void Game::renderSecrets(Rasterizer& r) {
    // Bloom Seeds: a golden seed with two leaves, bobbing and turning; the keepsake is a pale gift.
    static Mesh seed, gift;
    if (seed.verts.empty()) {
        addSphere(seed, 0.22f, 7, 5, col({1.0f, 0.8f, 0.3f}, Mat4::scale({0.85f, 1.2f, 0.85f})));
        addFin(seed, {0, 0.22f, 0}, {0.3f, 0.45f, 0.05f}, {0.05f, 0.35f, 0}, col({0.4f, 0.85f, 0.35f}));
        addFin(seed, {0, 0.22f, 0}, {-0.3f, 0.42f, -0.05f}, {-0.05f, 0.35f, 0}, col({0.4f, 0.85f, 0.35f}));
        addBox(gift, {0.25f, 0.2f, 0.25f}, col({0.85f, 0.85f, 0.95f}));
        addBox(gift, {0.27f, 0.05f, 0.08f}, col({0.9f, 0.4f, 0.5f}, Mat4::translate({0, 0.21f, 0})));
        addBox(gift, {0.08f, 0.05f, 0.27f}, col({0.9f, 0.4f, 0.5f}, Mat4::translate({0, 0.21f, 0})));
    }
    for (int k = 0; k < int(secretSpots_.size()); ++k) {
        bool isSeed = k < kSeedsPerRealm;
        if (isSeed ? (save_.seeds[region_] & (1 << k)) : (save_.keepsakes & (1 << region_)) || !hasVillager(region_)) continue;
        Vec3 p = secretSpots_[k] + Vec3{0, 0.15f * std::sin(time_ * 2.f + k), 0};
        DrawParams d;
        d.dynamicLight = true;
        d.model = Mat4::translate(p) * Mat4::rotateY(time_ * 1.5f + k);
        r.draw(isSeed ? seed : gift, d);
        if (int(time_ * 3 + k) % 3 == 0)
            r.billboard(p + Vec3{0, 0.4f, 0}, 0.5f, {1, 0.9f, 0.6f}, 0.5f, Blend::Additive, tex_.get(TEX_SPARK));
    }
    // Villagers: small original critters built from a few primitives, tinted per realm.
    for (const Npc& n : world_.npcs) {
        if (n.id < kVillagerBase) continue;
        const Villager* v = villagerFor(n.id - kVillagerBase);
        if (!v) continue;
        static Mesh meshes[REGION_COUNT];
        Mesh& m = meshes[n.id - kVillagerBase];
        if (m.verts.empty()) {
            addSphere(m, 0.42f, 8, 6, col(v->fur, Mat4::translate({0, 0.5f, 0}) * Mat4::scale({1.f, 1.1f, 0.9f})));
            addSphere(m, 0.3f, 8, 6, col(v->fur * 1.15f, Mat4::translate({0, 1.05f, -0.05f})));
            addSphere(m, 0.12f, 6, 4, col(v->fur * 1.4f, Mat4::translate({0, 0.98f, -0.32f})));  // muzzle
            addSphere(m, 0.05f, 4, 3, col({0.08f, 0.08f, 0.1f}, Mat4::translate({-0.11f, 1.12f, -0.27f})));
            addSphere(m, 0.05f, 4, 3, col({0.08f, 0.08f, 0.1f}, Mat4::translate({0.11f, 1.12f, -0.27f})));
            addCylinder(m, 0.33f, 0.3f, 0.1f, 8, col(v->accent, Mat4::translate({0, 0.8f, 0})));  // scarf/collar
            for (int s = -1; s <= 1; s += 2) {
                if (v->ears == 0) addSphere(m, 0.1f, 5, 4, col(v->fur, Mat4::translate({s * 0.2f, 1.3f, 0})));
                if (v->ears == 1)
                    addCylinder(m, 0.07f, 0.02f, 0.35f, 5, col(v->fur, Mat4::translate({s * 0.12f, 1.25f, 0}) * Mat4::rotateZ(-s * 0.25f)));
                if (v->ears == 2) addCylinder(m, 0.08f, 0.0f, 0.18f, 4, col(v->accent, Mat4::translate({s * 0.15f, 1.28f, 0})));
                addBox(m, {0.09f, 0.08f, 0.12f}, col(v->fur * 0.8f, Mat4::translate({s * 0.18f, 0.06f, -0.05f})));  // feet
            }
            bakeLighting(m, normalize(Vec3{0.4f, 1.f, 0.3f}), {1, 0.97f, 0.9f}, {0.45f, 0.45f, 0.5f});
        }
        float face = n.yaw;
        Vec3 d = p_.pos - n.pos;
        if (lenXZ(d) < 8.f) face = std::atan2(-d.x, -d.z);
        DrawParams dp;
        dp.dynamicLight = true;
        dp.model = Mat4::translate(n.pos + Vec3{0, 0.04f * std::abs(std::sin(time_ * 2.f)), 0}) * Mat4::rotateY(face);
        r.draw(m, dp);
        // A quest marker until the favour is done: "!" before, "?" while the keepsake is carried.
        int region = n.id - kVillagerBase;
        if (!(save_.questsDone & (1 << region)))
            r.billboard(n.pos + Vec3{0, 2.0f + 0.1f * std::sin(time_ * 3.f), 0}, 0.6f,
                        (save_.keepsakes & (1 << region)) ? Vec3{0.5f, 1.0f, 0.6f} : Vec3{1.0f, 0.85f, 0.3f}, 0.9f, Blend::Additive,
                        tex_.get(TEX_SPARK));
    }
}

}  // namespace k64

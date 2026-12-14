// Region travel (waygates), the hub's keeper NPC and region-specific props.
// All of it is original reconstruction content (see WORLD_DESIGN.md).
#include "core/log.h"
#include "game/game.h"
#include "render/font.h"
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

// Heartstone index for each region that owns one (pedestal slot in the hub).
bool regionHeartstone(const SaveData& s, int region) {
    if (region == REGION_GLADE) return s.heartstone;
    if (region == REGION_CAVERNS) return s.cavernHeartstone;
    if (region == REGION_RUINS) return s.ruinsHeartstone;
    if (region == REGION_FROSTFALL) return s.frostHeartstone;
    if (region == REGION_HIGHLANDS) return s.emberHeartstone;
    if (region == REGION_KEEP) return s.gearHeartstone;
    if (region == REGION_SANCTUM) return s.tideHeartstone;
    if (region == REGION_SKY) return s.skyHeartstone;
    return false;
}

enum class GateState { Open, Locked, Dormant };
GateState gateState(const Portal& p, const SaveData& s) {
    if (p.to < 0 || p.to >= REGION_COUNT) return GateState::Dormant;
    if (p.needHeartstone == kNeedAllSeven || p.needHeartstone == kNeedAllEight) {
        for (int r = 0; r < (p.needHeartstone == kNeedAllEight ? REGION_CITADEL : REGION_SKY); ++r)
            if (r != REGION_HUB && !regionHeartstone(s, r)) return GateState::Locked;
        return GateState::Open;
    }
    if (p.needHeartstone >= 0 && !regionHeartstone(s, p.needHeartstone)) return GateState::Locked;
    return GateState::Open;
}
Vec3 fwd(float yaw) { return {-std::sin(yaw), 0, -std::cos(yaw)}; }
float yawTo(const Vec3& d) { return std::atan2(-d.x, -d.z); }
}  // namespace

bool Game::portalOpen(const Portal& p) const { return gateState(p, save_) == GateState::Open; }
bool Game::heartstoneFoundIn(int region) const { return regionHeartstone(save_, region); }
bool Game::bossBeatenIn(int region) const {
    switch (region) {
        case REGION_GLADE: return save_.bossDefeated;
        case REGION_CAVERNS: return save_.golemDefeated;
        case REGION_RUINS: return save_.hydraDefeated;
        case REGION_FROSTFALL: return save_.hailDefeated;
        case REGION_HIGHLANDS: return save_.wyrmDefeated;
        case REGION_KEEP: return save_.seneschalDefeated;
        case REGION_SANCTUM: return save_.gloomeelDefeated;
        case REGION_SKY: return save_.veilwingDefeated;
        case REGION_CITADEL: return save_.thornwardenDefeated;
        default: return false;
    }
}

bool Game::hasRegionHeartstone(int region) const { return regionHeartstone(save_, region); }

// Fire near an unlit brazier lights it.
// Mossgate Ruins: all three rune braziers lift the sanctum seal.
// Molten Highlands: both beacons wake the Great Vent.
void Game::lightBraziers(const Vec3& pt, float radius) {
    int& mask = brazierMask(region_);
    for (size_t i = 0; i < world_.braziers.size(); ++i) {
        int bit = 1 << i;
        if ((mask & bit) || length(world_.braziers[i] + Vec3{0, 0.9f, 0} - pt) > radius + 1.0f) continue;
        mask |= bit;
        synth_.play(Sfx::Melt);
        burst(world_.braziers[i] + Vec3{0, 1.2f, 0}, {1.0f, 0.7f, 0.3f}, 30, 4.f, 0.6f, 0.9f);
        if (region_ == REGION_SKY) {
            mask &= ~bit;  // lightSkyBeacon sets it and reports
            lightSkyBeacon(bit);
            continue;
        }
        if (region_ == REGION_HIGHLANDS) {
            if (mask == 3) {
                for (Updraft& u : world_.updrafts) u.active = true;
                synth_.play(Sfx::Rescue);
                showMessage("Both beacons blaze! Deep in the lava, the Great Vent roars to life.", 5.f);
            } else {
                showMessage("A beacon blazes over the lava! 1 of 2 lit.", 3.f);
            }
            autosave();
            continue;
        }
        int lit = 0;
        for (int k = 0; k < 3; ++k) lit += (save_.ruinsBraziers >> k) & 1;
        if (save_.ruinsBraziers == kAllBraziers && !save_.hydraDefeated) {
            showMessage("All three braziers blaze... but Mirefang's curse still binds the seal. Defeat it in the cistern!", 5.f);
        } else if (save_.ruinsBraziers == kAllBraziers) {
            for (Box& b : world_.boxes)
                if (b.kind == BoxKind::Rune) {
                    b.alive = false;
                    burst((b.mn + b.mx) * 0.5f, {1.0f, 0.85f, 0.4f}, 60, 6.f, 0.8f, 1.5f);
                }
            synth_.play(Sfx::Rescue);
            showMessage("All three braziers blaze! The sanctum's rune seal fades away.", 5.f);
        } else {
            showMessage("A rune brazier blazes! " + std::to_string(lit) + " of 3 lit.", 3.f);
        }
        autosave();
    }
}

// Skyreach Isles: three beacons (fire, storm, wind) together raise the Sky Stair to the Crown.
void Game::lightSkyBeacon(int bit) {
    if (region_ != REGION_SKY || (save_.skyBeacons & bit)) return;
    save_.skyBeacons |= bit;
    synth_.play(Sfx::Rescue);
    int lit = 0;
    for (int k = 0; k < 3; ++k) lit += (save_.skyBeacons >> k) & 1;
    if (save_.skyBeacons == 7) {
        for (Box& b : world_.boxes)
            if (b.kind == BoxKind::Crust && !b.alive) {
                b.alive = true;
                burst((b.mn + b.mx) * 0.5f, {0.9f, 0.95f, 1.0f}, 20, 4.f, 0.6f, 1.0f);
            }
        showMessage("All three sky beacons shine! Cloud-stone steps drift together into a stair up to the Crown.", 5.f);
    } else {
        const char* what = bit == 1 ? "The fire beacon blazes" : bit == 2 ? "The storm beacon crackles" : "The wind vane spins and sings";
        showMessage(std::string(what) + "! " + std::to_string(lit) + " of 3 sky beacons lit.", 3.f);
    }
    autosave();
}

// Clockspire Keep: Stormtail perching on a dynamo's rod charges it.
void Game::chargeDynamo(int bit) {
    if (region_ == REGION_SKY) {
        if (save_.skyBeacons & (1 << bit)) {
            if (messageT_ <= 0) showMessage("The storm beacon is already crackling.", 1.5f);
        } else {
            lightSkyBeacon(1 << bit);
        }
        return;
    }
    if (region_ != REGION_KEEP || bit < 0 || bit > 1) return;
    if (save_.keepDynamos & (1 << bit)) {
        if (messageT_ <= 0) showMessage("The dynamo is already humming.", 1.5f);
        return;
    }
    save_.keepDynamos |= 1 << bit;
    synth_.play(Sfx::Rescue);
    if (save_.keepDynamos == 3) {
        for (Box& b : world_.boxes)
            if (b.kind == BoxKind::Gate && b.alive) {
                b.alive = false;
                burst((b.mn + b.mx) * 0.5f, {0.6f, 0.9f, 1.0f}, 60, 6.f, 0.7f, 1.4f);
            }
        showMessage("Both dynamos hum! Gears turn deep in the keep, and the hall's bronze gate rattles open.", 5.f);
    } else if (bit == 0) {
        showMessage("The Lift Dynamo hums! Down in the courtyard, the Gear Lift grinds into motion.", 5.f);
    } else {
        showMessage("The Gate Dynamo hums! The hall gate shudders, but it needs more power.", 5.f);
    }
    autosave();
}

// The Gear Lift rides between the courtyard and the rampart once its dynamo is charged.
void Game::updateKeep(float dt) {
    if (region_ != REGION_KEEP || world_.liftBox < 0) return;
    Box& b = world_.boxes[world_.liftBox];
    float oldTop = b.mx.y;
    if (save_.keepDynamos & 1) {
        if (liftWait_ > 0) {
            liftWait_ -= dt;
        } else {
            liftT_ += liftDir_ * 2.f * dt / std::max(1.f, world_.liftHigh - world_.liftLow);
            if (liftT_ >= 1.f || liftT_ <= 0.f) {
                liftT_ = saturate(liftT_);
                liftDir_ = -liftDir_;
                liftWait_ = 2.5f;
            }
        }
    } else {
        liftT_ = 0;
    }
    float top = lerp(world_.liftLow, world_.liftHigh, liftT_);
    b.mn.y = top - 1.2f;
    b.mx.y = top;
    // Carry whoever stands on it.
    const FormStats& fs = formStats(p_.form);
    float in = fs.radius * 0.5f;
    if (p_.pos.x > b.mn.x - in && p_.pos.x < b.mx.x + in && p_.pos.z > b.mn.z - in && p_.pos.z < b.mx.z + in &&
        std::fabs(p_.pos.y - oldTop) < 0.15f && p_.state == PState::Ground)
        p_.pos.y = top;
}

void Game::updatePortals(float dt) {
    portalCd_ = std::max(0.f, portalCd_ - dt);
    if (portalCd_ > 0) return;
    for (const Portal& pt : world_.portals) {
        if (lenXZ(p_.pos - pt.pos) > 1.8f || std::fabs(p_.pos.y - pt.pos.y) > 3.f) continue;
        switch (gateState(pt, save_)) {
            case GateState::Dormant:
                showMessage("This waygate is dormant. Its Heartstone sleeps somewhere far away.");
                portalCd_ = 2.f;
                return;
            case GateState::Locked:
                if (pt.needHeartstone == kNeedAllEight) {
                    showMessage("Roots knot shut over the Rootgate. Bring all eight Heartstones home and the Great Tree will open the way.");
                    portalCd_ = 2.f;
                    return;
                }
                if (pt.needHeartstone == kNeedAllSeven) {
                    showMessage("The Skyroot door in the trunk is sealed. It will open when all seven realm Heartstones are home.");
                    portalCd_ = 2.f;
                    return;
                }
                showMessage(std::string("The waygate is dark. It needs the light of the ") +
                            (pt.needHeartstone == REGION_GLADE ? "Forest" : "missing") + " Heartstone.");
                portalCd_ = 2.f;
                return;
            case GateState::Open: {
                int to = pt.to, arr = pt.arrival;
                synth_.play(Sfx::Transform);
                enterRegion(to, arr);
                burst(p_.pos + Vec3{0, 1, 0}, {0.5f, 0.9f, 1.0f}, 40, 6.f, 0.5f, 0.8f);
                if (message_.empty()) showMessage(regionName(to), 3.f);
                autosave();
                return;
            }
        }
    }
}

bool Game::talkToNpc() {
    for (const Npc& n : world_.npcs) {
        if (lenXZ(p_.pos - n.pos) > 2.6f) continue;
        if (n.id >= 100) return talkToVillager(n);
        // Warden Olm, keeper of the Great Tree (original character).
        std::vector<std::string> lines;
        if (save_.thornwardenDefeated) {
            // Post-game: Olm thanks Fenna, then points at what is left to find.
            lines = {"Warden Olm: Look at her bloom! You did this, Fenna. The whole Hollow thanks you, little wing.",
                     "Warden Olm: The Hollow Bloom is gone and the creatures roam free again. Rest, or wander as you like."};
            int motes = totalMotes(), allMotes = 0;
            for (const auto& v : save_.motes) allMotes += int(v.size());  // every realm has been visited by now
            if (motes < allMotes)
                lines.push_back("Warden Olm: Glimmer motes still twinkle out in the realms. " + std::to_string(allMotes - motes) +
                                " are waiting, by my count.");
            else
                lines.push_back("Warden Olm: Every glimmer mote gathered! Not even I managed that in my youth.");
            lines.push_back("Warden Olm: Raise your thornlings well. Some shapes only bloom after many battles.");
            showMessage(lines[talkLine_ % lines.size()], 5.f);
            ++talkLine_;
            synth_.play(Sfx::MenuSelect);
            return true;
        }
        lines = {
            "Warden Olm: Welcome to the Great Tree Hollow, little wing. Eight waygates ring this old tree.",
            "Warden Olm: Each realm guards a Heartstone. Set them on these pedestals and the tree will wake.",
        };
        if (!save_.heartstone)
            lines.push_back("Warden Olm: The east gate sleeps. Bring back the Forest Heartstone from the Bramble Matriarch.");
        else if (!save_.cavernHeartstone)
            lines.push_back("Warden Olm: The east gate hums again! Beyond it lie the Crystal Caverns. Mind the dark.");
        else if (!save_.ruinsHeartstone)
            lines.push_back("Warden Olm: The north gate has woken! The Mossgate Ruins lie beyond. Light their three old braziers... and beware the cistern.");
        else if (!save_.frostHeartstone)
            lines.push_back("Warden Olm: Brr, feel that? The west gate opens on Frostfall Shelf. Its lake is far too cold to swim.");
        else if (!save_.emberHeartstone)
            lines.push_back("Warden Olm: The south-east gate glows like a coal. The Molten Highlands lie beyond. Only wings of fire ride the heat there.");
        else if (!save_.gearHeartstone)
            lines.push_back("Warden Olm: The north-west gate crackles. Clockspire Keep's old machines sleep for want of lightning.");
        else if (!save_.tideHeartstone)
            lines.push_back("Warden Olm: The north-east gate smells of salt. Tidewell Sanctum lies drowned beyond it. Something heavy must walk its floor.");
        else
            lines.push_back("Warden Olm: Seven Heartstones home! The old tree is nearly awake. One realm remains.");
        if (!save_.thornlings.empty())
            lines.push_back("Warden Olm: Your thornlings look strong. Creatures raised with care grow into new shapes.");
        if (!save_.ruinsHeartstone)
            lines.push_back(save_.cavernHeartstone ? "Warden Olm: The west gate is still dormant. Its realm is not yet within reach."
                                                   : "Warden Olm: The north and west gates are still dormant. Their realms are not yet within reach.");
        showMessage(lines[talkLine_ % lines.size()], 5.f);
        ++talkLine_;
        synth_.play(Sfx::MenuSelect);
        return true;
    }
    return false;
}

void Game::renderRegionProps(Rasterizer& r) {
    static Mesh olm, gem;
    if (olm.verts.empty()) {
        // A squat, moss-shelled keeper with a lantern staff.
        addSphere(olm, 1.0f, 8, 5, col({0.45f, 0.55f, 0.3f}, Mat4::translate({0, 0.9f, 0}) * Mat4::scale({1.1f, 0.8f, 1.1f})));
        addCylinder(olm, 1.05f, 1.15f, 0.35f, 9, col({0.5f, 0.42f, 0.3f}, Mat4::translate({0, 0.45f, 0})));
        addSphere(olm, 0.45f, 6, 4, col({0.75f, 0.68f, 0.5f}, Mat4::translate({0, 1.15f, -1.0f})));
        addSphere(olm, 0.09f, 4, 3, col({0.1f, 0.1f, 0.1f}, Mat4::translate({-0.18f, 1.25f, -1.38f})));
        addSphere(olm, 0.09f, 4, 3, col({0.1f, 0.1f, 0.1f}, Mat4::translate({0.18f, 1.25f, -1.38f})));
        for (int i = 0; i < 4; ++i) {
            float x = (i % 2 ? 0.7f : -0.7f), z = (i < 2 ? -0.6f : 0.6f);
            addCylinder(olm, 0.28f, 0.25f, 0.55f, 6, col({0.7f, 0.62f, 0.45f}, Mat4::translate({x, 0, z})));
        }
        addCylinder(olm, 0.06f, 0.06f, 2.6f, 4, col({0.45f, 0.3f, 0.18f}, Mat4::translate({1.0f, 0, -0.5f})));
        addSphere(olm, 0.2f, 5, 4, col({1.0f, 0.85f, 0.4f}, Mat4::translate({1.0f, 2.7f, -0.5f})));
        addSphere(gem, 0.45f, 6, 4, col({0.5f, 1.0f, 0.6f}));
    }
    // Waygates: swirling light inside the arch.
    for (const Portal& pt : world_.portals) {
        GateState st = gateState(pt, save_);
        Vec3 c = st == GateState::Open ? Vec3{0.4f, 0.85f, 1.0f} : st == GateState::Locked ? Vec3{0.45f, 0.45f, 0.55f}
                                                                                            : Vec3{0.3f, 0.25f, 0.35f};
        float a = st == GateState::Open ? 0.55f : 0.25f;
        Vec3 mid = pt.pos + Vec3{0, 2.2f, 0};
        r.billboard(mid, 3.6f + 0.2f * std::sin(time_ * 3), c, a, Blend::Additive, tex_.get(TEX_SPARK));
        if (st == GateState::Open) {
            Vec3 side{std::cos(pt.yaw), 0, -std::sin(pt.yaw)};
            for (int i = 0; i < 6; ++i) {
                float t = time_ * 2.f + i * kPi / 3;
                Vec3 q = mid + side * (std::cos(t) * 1.4f) + Vec3{0, std::sin(t) * 1.6f, 0};
                r.billboard(q, 0.7f, {0.7f, 1.0f, 1.0f}, 0.7f, Blend::Additive, tex_.get(TEX_SPARK));
            }
        }
    }
    // Hub pedestals: recovered Heartstones float above their slot.
    for (size_t i = 0; i < world_.pedestals.size(); ++i) {
        if (!regionHeartstone(save_, i == REGION_HUB ? REGION_SKY : int(i))) continue;  // the hub's own slot waits for the sky
        DrawParams d;
        d.dynamicLight = true;
        Vec3 at = world_.pedestals[i] + Vec3{0, 0.9f + 0.15f * std::sin(time_ * 2 + i), 0};
        d.model = Mat4::translate(at) * Mat4::rotateY(time_);
        r.draw(gem, d);
        r.billboard(at, 1.6f, {0.4f, 1, 0.6f}, 0.4f, Blend::Additive, tex_.get(TEX_SPARK));
    }
    // Frostmaw's ice floes (runtime boxes).
    static Mesh floe;
    if (floe.verts.empty()) addBox(floe, {0.5f, 0.5f, 0.5f}, col({0.85f, 0.95f, 1.0f}));
    for (const Box& b : world_.boxes) {
        if (b.kind != BoxKind::Floe || !b.alive) continue;
        DrawParams d;
        d.dynamicLight = true;
        d.tex = tex_.get(TEX_ICE);
        d.model = Mat4::translate((b.mn + b.mx) * 0.5f) * Mat4::scale(b.mx - b.mn);
        r.draw(floe, d);
    }
    // Ruins braziers: embers when cold, a tall flame once lit.
    for (size_t i = 0; i < world_.braziers.size(); ++i) {
        Vec3 top = world_.braziers[i] + Vec3{0, 1.1f, 0};
        bool lit = brazierMask(region_) & (1 << i);
        float fl = 0.85f + 0.15f * std::sin(time_ * 9.f + i);
        if (lit) {
            r.billboard(top + Vec3{0, 0.5f, 0}, 2.2f * fl, {1.0f, 0.6f, 0.2f}, 0.9f, Blend::Additive, tex_.get(TEX_SPARK));
            r.billboard(top + Vec3{0, 0.9f, 0}, 1.2f * fl, {1.0f, 0.9f, 0.5f}, 0.8f, Blend::Additive, tex_.get(TEX_SPARK));
        } else {
            r.billboard(top, 0.8f, {0.6f, 0.25f, 0.1f}, 0.5f, Blend::Additive, tex_.get(TEX_SPARK));
        }
    }
    // Lava updrafts: rising embers (dormant vents only smoke a little).
    for (size_t k = 0; k < world_.updrafts.size(); ++k) {
        const Updraft& u = world_.updrafts[k];
        float h = u.top - u.base.y;
        int n = u.active ? 26 : 5;
        for (int i = 0; i < n; ++i) {
            float ph = std::fmod(time_ * (u.active ? 0.6f : 0.15f) + i * 0.618f + k * 0.3f, 1.f);
            float a = i * 2.39996f + time_ * 1.3f;
            Vec3 q = u.base + Vec3{std::cos(a) * u.radius * 0.6f, 3.f + ph * (h - 3.f), std::sin(a) * u.radius * 0.6f};
            Vec3 c = u.wind     ? Vec3{0.45f, 0.7f, 1.0f}
                     : u.active ? lerp(Vec3{1.0f, 0.75f, 0.3f}, Vec3{1.0f, 0.35f, 0.1f}, ph)
                                : Vec3{0.35f, 0.3f, 0.3f};
            r.billboard(q, u.active ? 1.2f + 1.4f * ph : 1.5f + ph, c, (1.f - ph) * (u.active ? 0.9f : 0.35f),
                        u.active && !u.wind ? Blend::Additive : Blend::Alpha, tex_.get(TEX_SPARK));
        }
        if (u.active && !u.wind)  // a faint heat column over a bright vent mouth
            for (int j = 0; j < 4; ++j)
                r.billboard(Vec3{u.base.x, 0.4f + j * h * 0.22f, u.base.z}, u.radius * (2.6f - 0.3f * j),
                            {1.0f, 0.55f, 0.2f}, j == 0 ? 0.7f : 0.18f, Blend::Additive, tex_.get(TEX_SPARK));
    }
    // Skyreach wind vanes: a mast with four sails; it spins and sings once a gust has struck it.
    static Mesh mast, sails;
    if (mast.verts.empty()) {
        addCylinder(mast, 0.18f, 0.12f, 2.4f, 6, col({0.75f, 0.68f, 0.55f}));
        for (int i = 0; i < 4; ++i)
            addBox(sails, {0.12f, 0.9f, 0.05f}, col(i % 2 ? Vec3{0.95f, 0.92f, 0.85f} : Vec3{0.55f, 0.75f, 0.95f},
                                                     Mat4::rotateZ(i * kPi / 2) * Mat4::translate({0, 0.95f, 0})));
    }
    for (const Vec3& v : world_.vanes) {
        bool spun = region_ == REGION_SKY && (save_.skyBeacons & 4);
        DrawParams d;
        d.dynamicLight = true;
        d.model = Mat4::translate(v);
        r.draw(mast, d);
        d.model = Mat4::translate(v + Vec3{0, 2.4f, 0.2f}) * Mat4::rotateZ(spun ? time_ * 6.f : 0.3f);
        r.draw(sails, d);
        if (spun)
            r.billboard(v + Vec3{0, 2.4f, 0.3f}, 1.8f + 0.2f * std::sin(time_ * 5.f), {0.7f, 0.9f, 1.0f}, 0.6f, Blend::Additive,
                        tex_.get(TEX_SPARK));
    }
    // Lightning rods: copper poles with a glowing tip; dynamo rods blaze once charged.
    static Mesh pole, housing;
    if (pole.verts.empty()) {
        addCylinder(pole, 0.12f, 0.08f, 1.f, 6, col({0.85f, 0.55f, 0.35f}));
        addCylinder(pole, 0.35f, 0.35f, 0.08f, 8, col({0.9f, 0.65f, 0.4f}, Mat4::translate({0, 0.85f, 0})));  // coil ring
        addCylinder(housing, 0.5f, 0.5f, 0.25f, 10, col({0.8f, 0.6f, 0.35f}));
        for (int i = 0; i < 8; ++i) {  // gear teeth
            float a = i * kPi / 4;
            addBox(housing, {0.12f, 0.12f, 0.08f}, col({0.75f, 0.55f, 0.3f}, Mat4::translate({std::cos(a) * 0.58f, 0.12f, std::sin(a) * 0.58f})));
        }
    }
    for (size_t i = 0; i < world_.rods.size(); ++i) {
        const Rod& rd = world_.rods[i];
        float base = rd.dynamo >= 0 ? rd.tip.y - 1.3f : world_.groundHeight(rd.tip.x, rd.tip.z, rd.tip.y - 0.5f, 0.2f);
        DrawParams d;
        d.dynamicLight = true;
        d.model = Mat4::translate({rd.tip.x, base, rd.tip.z}) * Mat4::scale({1, std::max(0.5f, rd.tip.y - base), 1});
        r.draw(pole, d);
        bool charged = rd.dynamo >= 0 && ((region_ == REGION_SKY ? save_.skyBeacons : save_.keepDynamos) & (1 << rd.dynamo));
        float pulse = 0.75f + 0.25f * std::sin(time_ * 6.f + i);
        r.billboard(rd.tip, (charged ? 1.6f : 0.9f) * pulse, {0.55f, 0.85f, 1.0f}, charged ? 0.9f : 0.6f, Blend::Additive,
                    tex_.get(TEX_SPARK));
        if (rd.dynamo >= 0) {
            DrawParams g;
            g.dynamicLight = true;
            g.model = Mat4::translate({rd.tip.x, base - 0.05f, rd.tip.z}) * Mat4::rotateY(charged ? time_ * 3.f : 0.f);
            r.draw(housing, g);
            if (charged && int(time_ * 7 + i) % 3 == 0)
                r.billboard(rd.tip + Vec3{std::sin(time_ * 31.f) * 0.5f, -0.6f, std::cos(time_ * 23.f) * 0.5f}, 0.6f,
                            {0.7f, 0.95f, 1.0f}, 0.9f, Blend::Additive, tex_.get(TEX_SPARK));
        }
    }
    if (p_.dashRod >= 0 && p_.dashRod < int(world_.rods.size())) {  // the lightning line Stormtail rides
        Vec3 a = p_.pos + Vec3{0, 0.4f, 0}, b = world_.rods[p_.dashRod].tip;
        for (int i = 0; i <= 6; ++i) {
            float t = i / 6.f;
            Vec3 q = lerp(a, b, t) + Vec3{std::sin(time_ * 40.f + i * 2.f) * 0.2f, std::cos(time_ * 33.f + i) * 0.2f, 0};
            r.billboard(q, 0.5f, {0.7f, 0.95f, 1.0f}, 0.9f, Blend::Additive, tex_.get(TEX_SPARK));
        }
    }
    // Sanctum bed plates (sunken once pressed) and the undertow's streaming bubbles.
    static Mesh plate;
    if (plate.verts.empty()) {
        addCylinder(plate, 1.1f, 1.0f, 0.35f, 10, col({0.55f, 0.62f, 0.6f}));
        addCylinder(plate, 0.5f, 0.5f, 0.38f, 8, col({0.4f, 0.75f, 0.85f}));
    }
    for (size_t i = 0; i < world_.plates.size(); ++i) {
        bool down = save_.sanctumPlates & (1 << i);
        DrawParams d;
        d.dynamicLight = true;
        d.model = Mat4::translate(world_.plates[i] + Vec3{0, down ? -0.25f : 0.f, 0});
        r.draw(plate, d);
        if (!down)
            r.billboard(world_.plates[i] + Vec3{0, 0.6f + 0.2f * std::sin(time_ * 2.f + i), 0}, 1.4f, {0.5f, 0.9f, 1.0f}, 0.4f,
                        Blend::Additive, tex_.get(TEX_SPARK));
    }
    for (const Current& cu : world_.currents) {
        Vec3 dir = normalize(cu.push), sz = cu.mx - cu.mn;
        for (int i = 0; i < 18; ++i) {
            float ph = std::fmod(time_ * 0.8f + i * 0.37f, 1.f);
            float fx = dir.x < 0 ? 1.f - ph : ph;
            Vec3 q{cu.mn.x + sz.x * fx, cu.mn.y + 1.f + std::fmod(i * 0.53f, 1.f) * (sz.y - 1.5f), cu.mn.z + sz.z * std::fmod(i * 0.71f, 1.f)};
            r.billboard(q, 0.5f, {0.8f, 0.95f, 1.0f}, 0.6f, Blend::Additive, tex_.get(TEX_SPARK));
        }
    }
    // Blossoms open on the Great Tree as Heartstones return.
    if (region_ == REGION_HUB) {
        bool full = save_.thornwardenDefeated;
        int n = full ? 160 : heartstoneCount() * 10;
        for (int i = 0; i < n; ++i) {
            float a = i * 2.39996f, rr = 4.f + float((i * 37) % 60) / 10.f;
            Vec3 q{std::cos(a) * rr, 19.f + float((i * 53) % 50) / 10.f, std::sin(a) * rr};
            float tw = 0.75f + 0.25f * std::sin(time_ * 2.f + i);
            Vec3 c = full && i % 3 == 0 ? Vec3{1.0f, 0.9f, 0.5f} : Vec3{1.0f, 0.75f, 0.85f};
            r.billboard(q, full ? 1.3f : 1.1f, c * tw, 0.7f, Blend::Additive, tex_.get(TEX_SPARK));
        }
        if (full)  // full bloom: flowers hang from the underside of the canopy, where they can be seen
            for (int i = 0; i < 120; ++i) {
                float a = i * 2.39996f, rr = 5.f + float((i * 41) % 100) / 10.f;
                Vec3 q{std::cos(a) * rr, 16.6f + float((i * 17) % 20) / 10.f - rr * 0.08f, std::sin(a) * rr};
                Vec3 c = i % 4 == 0 ? Vec3{1.0f, 0.92f, 0.55f} : Vec3{1.0f, 0.62f, 0.78f};
                r.billboard(q, 1.0f, c, 0.95f, Blend::Alpha, tex_.get(TEX_SPARK));
            }
        if (full)  // petals drift down over the hollow
            for (int i = 0; i < 40; ++i) {
                float a = i * 2.39996f, rr = 3.f + float((i * 29) % 90) / 10.f;
                float fall = std::fmod(time_ * 0.6f + i * 0.41f, 1.f);
                Vec3 q{std::cos(a + fall) * rr, 21.f - fall * 20.f, std::sin(a + fall) * rr};
                r.billboard(q, 0.35f, {1.0f, 0.8f, 0.88f}, 0.8f * (1.f - fall * 0.5f), Blend::Additive, tex_.get(TEX_SPARK));
            }
    }
    renderSecrets(r);
    // Keeper NPC
    for (const Npc& n : world_.npcs) {
        if (n.id >= 100) continue;  // villagers draw in renderSecrets
        DrawParams d;
        d.dynamicLight = true;
        float bob = 0.03f * std::sin(time_ * 1.5f);
        float face = n.yaw;
        if (lenXZ(p_.pos - n.pos) < 8.f) face = yawTo(p_.pos - n.pos);
        d.model = Mat4::translate(n.pos + Vec3{0, bob, 0}) * Mat4::rotateY(face);
        r.draw(olm, d);
        Vec3 lamp = n.pos + Vec3{0, 2.7f, 0} + Vec3{std::cos(face) * 1.0f, 0, -std::sin(face) * 1.0f} + fwd(face) * 0.5f;
        r.billboard(lamp, 1.0f + 0.1f * std::sin(time_ * 6), {1, 0.85f, 0.4f}, 0.6f, Blend::Additive, tex_.get(TEX_SPARK));
    }
}

}  // namespace k64

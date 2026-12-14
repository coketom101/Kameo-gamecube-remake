#include "game/game.h"

#include <cstdio>
#include <chrono>
#include <fstream>
#include <sstream>

#include "core/log.h"
#include "render/meshbuild.h"

namespace k64 {

Game::Game(Settings& s) : settings_(s) {}

void Game::applyPresentation() {
    if (builtPresentation_ == settings_.presentation) return;
    builtPresentation_ = settings_.presentation;
    int detail = settings_.retro() ? 1 : 2;
    tex_.generate(detail);
    gMeshDetail = detail;
    models_ = ModelBank{};
    models_.build();
    gMeshDetail = 1;
    int imported = models_.loadOverrides(assetDir + "/models");
    for (const auto& l : models_.overrideLog) logf("models: %s", l.c_str());
    if (imported) logf("models: %d imported model(s) replace built-in art", imported);
    logf("presentation: %s", settings_.presentationName());
}

void Game::init() {
    applyPresentation();
    startNewGame();
    mode_ = Mode::Title;
    synth_.setMusic(0);
    logf("game initialised: %zu boxes, %zu trees, %zu motes", world_.boxes.size(), world_.treeSpots.size(),
         world_.motes.size());
}

void Game::startNewGame() {
    save_ = SaveData{};
    p_ = Player{};
    companions_.clear();
    time_ = 0;
    enterRegion(REGION_GLADE, -1);
    showMessage("Whisperwood Glade. Free the creatures trapped in thorn cages!", 5.f);
}

// Build a region and populate it from the save state. Region layouts are original
// reconstruction content (see WORLD_DESIGN.md).
void Game::enterRegion(int region, int arrival) {
    if (region < 0 || region >= REGION_COUNT) region = REGION_GLADE;
    region_ = region;
    save_.region = region;
    world_.build(tex_, Region(region));
    placeSecrets();
    foodTaken_.assign(world_.food.size(), false);
    std::vector<bool>& mt = save_.motes[region];
    mt.resize(world_.motes.size(), false);
    if (arrival >= 0 && arrival < int(world_.arrivals.size())) {
        p_.pos = world_.arrivals[arrival].first;
        p_.yaw = world_.arrivals[arrival].second;
    } else {
        p_.pos = world_.playerSpawn;
        p_.yaw = world_.arrivals.empty() ? 0.f : world_.arrivals[0].second;
    }
    p_.vel = {};
    p_.state = PState::Ground;
    p_.burrowed = false;
    p_.perchRod = p_.dashRod = -1;
    p_.dashT = -1;
    p_.lastSafe = p_.pos;
    camYaw_ = p_.yaw;
    camPitch_ = 0.3f;
    camTarget_ = p_.pos + Vec3{0, 1.8f, 0};
    camPos_ = camTarget_ + Vec3{std::sin(camYaw_) * 7, 2, std::cos(camYaw_) * 7};
    enemies_.clear();
    for (const Vec3& sp : world_.enemySpawns) {
        Enemy e;
        e.pos = e.home = sp;
        e.hp *= settings_.enemyHealthScale();
        enemies_.push_back(e);
    }
    cages_.clear();
    for (const auto& cs : world_.cageSpots) {
        Cage c{cs.first, Form(cs.second)};
        c.open = save_.unlocked[cs.second];
        cages_.push_back(c);
    }
    for (Box& b : world_.boxes) {
        if (b.kind == BoxKind::Cracked && wallFlag(region)) b.alive = false;
        if (b.kind == BoxKind::Rune && save_.ruinsBraziers == kAllBraziers && save_.hydraDefeated) b.alive = false;
        if (b.kind == BoxKind::Ice && (region == REGION_CAVERNS ? save_.cavernIce : save_.iceMelted)) b.alive = false;
        if (b.kind == BoxKind::Obsidian && save_.obsidianBroken) b.alive = false;
        if (b.kind == BoxKind::GrownVine) b.alive = save_.vineGrown;
        if (b.kind == BoxKind::Crust) b.alive = region == REGION_SKY ? save_.skyBeacons == 7 : save_.wyrmDefeated;
    }
    projectiles_.clear();
    particles_.clear();
    bombs_.clear();
    boss_ = Boss{};
    boss_.pos = world_.bossPos;
    boss_.defeated = !world_.hasBoss || save_.bossDefeated;
    golem_ = Golem{};
    golem_.pos = world_.golemPos;
    golem_.defeated = region != REGION_CAVERNS || save_.golemDefeated;
    hydra_ = Hydra{};
    hydra_.pos = {32, 0, -1};
    for (int i = 0; i < 3; ++i) {
        hydra_.heads[i].angle = kPi * (0.85f + 0.65f * i);  // fanned toward the plaza
        hydra_.heads[i].hp = Hydra::kHeadHp;
    }
    hydra_.defeated = region != REGION_RUINS || save_.hydraDefeated;
    hail_ = Hailmother{};
    hail_.pos = {0, world_.terrainHeight(0, 8), 8};
    hail_.yaw = 0;
    hail_.defeated = region != REGION_FROSTFALL || save_.hailDefeated;
    wyrm_ = Wyrm{};
    wyrm_.base = {-8, 0, -24};
    wyrm_.defeated = region != REGION_HIGHLANDS || save_.wyrmDefeated;
    sene_ = Seneschal{};
    sene_.pos = {16, world_.groundHeight(16, -44, 50.f, 0.5f), -44};
    sene_.defeated = region != REGION_KEEP || save_.seneschalDefeated;
    eel_ = Gloomeel{};
    eel_.lair = {0, world_.terrainHeight(0, -12), -12};
    eel_.head = eel_.lair + Vec3{0, 0.9f, 0};
    eel_.defeated = region != REGION_SANCTUM || save_.gloomeelDefeated;
    veil_ = Veilwing{};
    veil_.centre = {0, world_.terrainHeight(0, -28), -28};
    veil_.pos = veil_.centre + Vec3{Veilwing::kRing, Veilwing::kHigh, 0};
    veil_.defeated = region != REGION_SKY || save_.veilwingDefeated;
    warden_ = Thornwarden{};
    warden_.pos = {0, world_.terrainHeight(0, -40), -40};
    warden_.defeated = region != REGION_CITADEL || save_.thornwardenDefeated;
    for (Updraft& u : world_.updrafts) u.active = !u.needsBeacons || save_.highlandBeacons == 3;
    for (Box& b : world_.boxes)
        if (b.kind == BoxKind::Gate)
            b.alive = region == REGION_SANCTUM ? save_.sanctumPlates != 7 : save_.keepDynamos != 3;
    liftT_ = 0;
    liftWait_ = 0;
    liftDir_ = 1;
    lockTarget_ = -1;
    portalCd_ = 0.f;  // arrivals sit 4 m from their gate, so no re-trigger
    regionBannerT_ = 3.5f;
    message_.clear();
    messageT_ = 0;
    companions_.clear();
    spawnCompanions();
    world_.treeVigor = std::min(1.f, heartstoneCount() / 4.f);
    if (region == REGION_HUB && heartstoneCount() > save_.heartstonesHome) {
        // A new Heartstone comes home: the Great Tree stirs.
        save_.heartstonesHome = heartstoneCount();
        burst(Vec3{0, 14, 0}, {0.6f, 1.0f, 0.6f}, 80, 10.f, 0.8f, 2.0f);
        synth_.play(Sfx::Heartstone);
        showMessage("The Great Tree stirs! " + std::to_string(save_.heartstonesHome) + (save_.heartstonesHome == 1 ? " of 8 Heartstones is home." : " of 8 Heartstones are home."), 5.f);
        regionBannerT_ = 0;
    }
    if (region == REGION_HUB && save_.thornwardenDefeated && !save_.bloomed) {
        // Post-game homecoming: the Great Tree flowers in full.
        save_.bloomed = true;
        burst(Vec3{0, 18, 0}, {1.0f, 0.8f, 0.9f}, 160, 12.f, 1.0f, 3.0f);
        synth_.play(Sfx::Heartstone);
        showMessage("The Great Tree is in full bloom! Warden Olm is waiting to see you.", 6.f);
        regionBannerT_ = 0;
    }
    logf("entered region %s (%zu boxes, %zu motes, %zu portals)", regionName(region), world_.boxes.size(),
         world_.motes.size(), world_.portals.size());
}

int Game::motesCollected() const {
    int n = 0;
    for (bool b : save_.motes[region_]) n += b;
    return n;
}

void Game::fillSlots() {
    for (int f = FORM_STONEHORN; f < FORM_COUNT; ++f) {
        if (!save_.unlocked[f]) continue;
        bool placed = false;
        for (int s : save_.slots) placed |= s == f;
        if (placed) continue;
        for (int& s : save_.slots)
            if (s < 0) { s = f; break; }
    }
}

void Game::giveFormXp(int form, int xp) {
    if (form <= FORM_HEROINE || form >= FORM_COUNT) return;
    CreatureProgress& pr = save_.progress[form];
    int before = pr.stage(), lv = pr.level();
    pr.xp += xp;
    const char* nm = formStats(Form(form)).name;
    if (pr.stage() > before) {
        for (const auto& r : roster())
            if (std::string(r.name) == nm) showMessage(std::string("Evolution! ") + nm + " became " + r.stages[pr.stage()] + "!", 4.f);
        if (p_.form == form) {
            p_.transformFlash = 1;
            evolveBurst();
        }
        synth_.play(Sfx::Evolve);
    } else if (pr.level() > lv) {
        showMessage(std::string(nm) + " reached level " + std::to_string(pr.level()) + "!");
    }
}

// Evolution: a ring of element-coloured sparks bursts around the creature, then a gold shower.
void Game::evolveBurst() {
    Vec3 c{1, 0.85f, 0.4f};
    switch (formStats(p_.form).element) {
        case Element::Fire: c = {1, 0.5f, 0.15f}; break;
        case Element::Water: c = {0.35f, 0.7f, 1}; break;
        case Element::Plant: c = {0.45f, 1, 0.4f}; break;
        case Element::Earth: c = {0.85f, 0.65f, 0.35f}; break;
        case Element::Air: c = {0.85f, 0.95f, 1}; break;
        case Element::Ice: c = {0.75f, 0.95f, 1}; break;
        case Element::Storm: c = {0.75f, 0.7f, 1}; break;
        default: break;
    }
    burst(p_.pos + Vec3{0, 1, 0}, c, 60, 6.f, 0.5f, 1.2f);
    burst(p_.pos + Vec3{0, 2.5f, 0}, {1, 0.9f, 0.5f}, 30, 2.f, 0.4f, 1.6f);
}

bool Game::feedCreature(int form) {
    if (form <= FORM_HEROINE || form >= FORM_COUNT || !save_.unlocked[form]) return false;
    if (save_.food <= 0) {
        showMessage("No glowgrubs in the pouch.", 1.5f);
        return false;
    }
    --save_.food;
    showMessage(std::string(formStats(Form(form)).name) + " munches a glowgrub. +" + std::to_string(kFoodXp) + " XP", 2.f);
    giveFormXp(form, kFoodXp);
    synth_.play(Sfx::Collect);
    return true;
}

void Game::equipSlot(int slot, int form) {
    if (slot < 0 || slot > 2 || form <= FORM_HEROINE || form >= FORM_COUNT || !save_.unlocked[form]) return;
    for (int k = 0; k < 3; ++k)
        if (save_.slots[k] == form) save_.slots[k] = save_.slots[slot];  // swap places
    save_.slots[slot] = form;
}

int Game::heartstoneCount() const {
    return int(save_.heartstone) + int(save_.cavernHeartstone) + int(save_.ruinsHeartstone) + int(save_.frostHeartstone) +
           int(save_.emberHeartstone) + int(save_.gearHeartstone) + int(save_.tideHeartstone) + int(save_.skyHeartstone);
}

int Game::totalMotes() const {
    int n = 0;
    for (const auto& v : save_.motes)
        for (bool b : v) n += b;
    return n;
}

void Game::showMessage(const std::string& m, float secs) {
    if (m != message_) logf("msg: %s", m.c_str());
    message_ = m;
    messageT_ = secs;
}

void Game::burst(const Vec3& at, const Vec3& color, int count, float speed, float size, float life) {
    static Rng rng(99);
    for (int i = 0; i < count && particles_.size() < 600; ++i) {
        Particle p;
        p.pos = at;
        p.vel = normalize(Vec3{rng.range(-1, 1), rng.range(-0.3f, 1), rng.range(-1, 1)}) * (speed * rng.range(0.4f, 1.f));
        p.color = color;
        p.life = p.maxLife = life * rng.range(0.6f, 1.f);
        p.size = size;
        p.gravity = 4.f;
        particles_.push_back(p);
    }
}

bool Game::bossActive() const {
    auto on = [](const auto& b) { return b.awake && !b.defeated; };
    return on(boss_) || on(golem_) || on(hydra_) || on(hail_) || on(wyrm_) || on(sene_) || on(eel_) || on(veil_) || on(warden_);
}

void Game::update(float dt, const InputState& in) {
    dt *= settings_.gameSpeed;
    time_ += dt;
    synth_.setVolumes(settings_.masterVolume, settings_.musicVolume, settings_.sfxVolume);
    // Each region has its own theme; a boss fight and the ending have theirs.
    if (mode_ == Mode::Playing || mode_ == Mode::Paused || mode_ == Mode::Wheel || mode_ == Mode::Capture ||
        mode_ == Mode::BossIntro || mode_ == Mode::Complete)
        synth_.setMusic(region_ == REGION_CITADEL && save_.thornwardenDefeated ? Synth::kTrackEnding
                        : bossActive()                                         ? Synth::kTrackBoss
                                                                               : 1 + region_);
    if (in.pressed[BTN_CONSOLE]) consoleOpen = !consoleOpen;
    if (consoleOpen) {
        updateConsole(in);
        return;
    }
    switch (mode_) {
        case Mode::Title:
        case Mode::Paused:
        case Mode::Complete:
        case Mode::Collection:
            updateMenus(in);
            break;
        case Mode::Settings:
        case Mode::Controls:
            updateSettingsMenu(in);
            if (mode_ == Mode::Title) {
                camYaw_ += dt * 0.08f;
                p_.animTime += dt;
            }
            if (mode_ == Mode::Complete) updateParticles(dt);
            break;
        case Mode::Capture:
            updateCapture(dt, in);
            break;
        case Mode::Prologue:
            updatePrologue(dt, in);
            break;
        case Mode::Credits:
            updateCredits(dt, in);
            break;
        case Mode::Map:
            if (in.pressed[BTN_MAP] || in.pressed[BTN_PAUSE] || in.pressed[BTN_BACK] || in.pressed[BTN_CONFIRM]) {
                mode_ = mapReturn_;
                if (mode_ == Mode::Paused) menuIndex_ = 2;
                synth_.play(Sfx::MenuSelect);
            }
            break;
        case Mode::Files:
            updateFiles(in);
            if (!filesSaving_) camYaw_ += dt * 0.08f;
            break;
        case Mode::BossIntro: {
            // Face-off: the world holds still while the boss shows off.
            bossIntroT_ += dt;
            boss_.animTime += dt;
            p_.animTime += dt;
            bool skip = bossIntroT_ > 0.5f && (in.pressed[BTN_CONFIRM] || in.pressed[BTN_JUMP] || in.pressed[BTN_ATTACK]);
            if (bossIntroT_ > 3.0f || skip) {
                mode_ = Mode::Playing;
                if (!introMsg_.empty()) showMessage(introMsg_, 5.f);
            }
            break;
        }
        case Mode::Wheel: {
            // Transformation wheel: time slows to a crawl while choosing.
            float slow = dt * 0.15f;
            if (std::fabs(in.moveX) + std::fabs(in.moveY) > 0.5f) {
                // six sectors clockwise from "up"
                float a = std::atan2(in.moveX, in.moveY);
                if (a < 0) a += 2 * kPi;
                const float sw = 2 * kPi / float(FORM_COUNT);
                int sector = int((a + sw / 2) / sw) % FORM_COUNT;
                wheelChoice_ = sector;  // sector order matches Form order
            }
            InputState none;
            updatePlaying(slow, none);
            if (!in.held[BTN_WHEEL]) {
                mode_ = Mode::Playing;
                if (wheelChoice_ >= 0) transformTo(Form(wheelChoice_));
            }
            break;
        }
        case Mode::Playing:
            if (in.pressed[BTN_PAUSE]) {
                mode_ = Mode::Paused;
                menuIndex_ = 0;
                synth_.play(Sfx::MenuSelect);
                break;
            }
            if (in.pressed[BTN_WHEEL]) {
                mode_ = Mode::Wheel;
                wheelChoice_ = -1;
                break;
            }
            if (in.formSelect >= 0 && in.formSelect < FORM_COUNT) transformTo(Form(in.formSelect));
            for (int k = 0; k < 3; ++k)
                if (in.pressed[BTN_SLOT1 + k] && save_.slots[k] > 0)
                    transformTo(p_.form == save_.slots[k] ? FORM_HEROINE : Form(save_.slots[k]));
            if (in.pressed[BTN_MAP]) {
                mapReturn_ = Mode::Playing;
                mode_ = Mode::Map;
                synth_.play(Sfx::MenuSelect);
                break;
            }
            if (in.pressed[BTN_COMMAND]) {
                if (companions_.empty()) showMessage("No companions yet. Capture a weakened creature with the Spirit Lantern.", 3.f);
                else setCompanionOrder(CompanionOrder((order_ + 1) % ORDER_COUNT));
            }
            if (hitStop_ > 0) {  // a landed hit freezes the action for a few frames
                hitStop_ -= dt;
                break;
            }
            updatePlaying(dt, in);
            break;
    }
}

void Game::updatePlaying(float dt, const InputState& in) {
    save_.playTime += dt;
    world_.revealPhantoms = p_.form == FORM_LUMISPRITE;
    messageT_ -= dt;
    updateSecrets();
    // Footsteps: paced by speed; heavy forms thud.
    if (p_.state == PState::Ground && !p_.burrowed && lenXZ(p_.vel) > 1.2f) {
        stepT_ -= dt * lenXZ(p_.vel) / 4.f;
        if (stepT_ <= 0) {
            stepT_ = 0.42f;
            bool heavy = p_.form == FORM_STONEHORN || p_.form == FORM_MAGMABACK || p_.form == FORM_ABYSSHELL || p_.form == FORM_FROSTMAW;
            synth_.play(heavy ? Sfx::StepHeavy : Sfx::Step);
            if ((heavy || lenXZ(p_.vel) > 6.f) && !world_.inWater(p_.pos.x, p_.pos.z))  // kicked-up dust
                burst(p_.pos + Vec3{0, 0.08f, 0}, {0.78f, 0.7f, 0.58f}, heavy ? 4 : 2, 1.2f, heavy ? 0.3f : 0.2f, 0.35f);
        }
    } else {
        stepT_ = 0.05f;
    }
    if (settings_.tutorialHints) updateHints();
    shake_ = std::max(0.f, shake_ - dt);
    if (in.pressed[BTN_LOCK]) {
        if (lockTarget_ >= 0) lockTarget_ = -1;
        else {
            float best = 18.f;
            for (size_t i = 0; i < enemies_.size(); ++i) {
                if (!enemies_[i].alive) continue;
                float d = length(enemies_[i].pos - p_.pos);
                if (d < best) {
                    best = d;
                    lockTarget_ = int(i);
                }
            }
            if (lockTarget_ >= 0) synth_.play(Sfx::LockOn);
        }
    }
    updateKeep(dt);
    if (in.pressed[BTN_ATTACK] && p_.form == FORM_HEROINE && talkToNpc()) {
        InputState in2 = in;
        in2.pressed[BTN_ATTACK] = false;
        updatePlayer(dt, in2);
    } else
        updatePlayer(dt, in);
    updatePortals(dt);
    regionBannerT_ = std::max(0.f, regionBannerT_ - dt);
    updateCamera(dt, in);
    updateEnemies(dt);
    updateProjectiles(dt);
    updateBombs(dt);
    updateParticles(dt);
    updatePickups(dt);
    updateBoss(dt);
    updateGolem(dt);
    updateHydra(dt);
    updateHailmother(dt);
    updateWyrm(dt);
    updateSeneschal(dt);
    updateGloomeel(dt);
    updateVeilwing(dt);
    updateThornwarden(dt);
    updateCompanions(dt);
    for (Cage& c : cages_) c.shake = std::max(0.f, c.shake - dt);
    if (p_.health <= 0) {
        showMessage("Fenna fainted... the forest spirits carry her back.", 4.f);
        p_.health = p_.maxHealth;
        p_.pos = world_.playerSpawn;
        p_.vel = {};
        p_.state = PState::Ground;
        p_.form = FORM_HEROINE;
    }
    autosaveT_ += dt;
    if (autosaveT_ > 90.f) autosave();
}

void Game::hurtPlayer(float dmg, const Vec3& from) {
    if (god_ && p_.invuln <= 0 && !p_.burrowed) {  // tally what would have hit (balance probes in tests)
        wouldHaveTaken_ += dmg * settings_.damageTakenScale();
        p_.invuln = 1.0f;
        return;
    }
    if (p_.invuln > 0 || god_ || p_.burrowed) return;
    if (p_.form == FORM_ABYSSHELL && p_.specialT >= 0) {  // Shell Guard turns the blow
        burst(p_.pos + Vec3{0, 0.8f, 0}, {0.6f, 0.85f, 0.9f}, 8, 3.f, 0.3f, 0.3f);
        synth_.play(Sfx::Hit);
        p_.invuln = 0.3f;
        return;
    }
    p_.health -= dmg * settings_.damageTakenScale();
    p_.invuln = 1.0f;
    Vec3 away = p_.pos - from;
    away.y = 0;
    away = normalize(away);
    if (length(away) < 0.1f) away = Vec3{0, 0, 1};
    if (p_.state != PState::Swim && p_.state != PState::Dive && p_.state != PState::Climb) {
        p_.vel = away * 6.f;
        p_.vel.y = 4.f;
        p_.state = PState::Hurt;
        p_.stateT = 0;
    }
    synth_.play(Sfx::Hurt);
    if (settings_.screenShake) shake_ = 0.25f;
}

void Game::damageEnemy(Enemy& e, float dmg, Element el, const Vec3& from) {
    if (!e.alive || e.hurtT > 0 || dmg <= 0) return;
    float mul = elementMultiplier(el, e.element);
    e.hp -= dmg * mul;
    e.hurtT = 0.35f;
    Vec3 away = e.pos - from;
    away.y = 0;
    away = normalize(away);
    e.vel = away * (8.f * (p_.state == PState::Charge ? 1.6f : 1.f));
    e.vel.y = 5.f;
    synth_.play(Sfx::Hit);
    burst(e.pos + Vec3{0, 0.8f, 0}, mul > 1 ? Vec3{1, 0.5f, 0.1f} : Vec3{1, 1, 0.7f}, mul > 1 ? 14 : 6, 4.f, 0.35f, 0.4f);
    burst(e.pos + Vec3{0, 0.8f, 0}, {1, 1, 1}, 3, 1.5f, 0.6f, 0.12f);  // white impact flash
    if (settings_.hitStop) hitStop_ = std::max(hitStop_, e.hp <= 0 ? 0.09f : mul > 1 ? 0.07f : 0.045f);
    if (mul > 1) showMessage("Super effective!", 1.0f);
    if (mul < 1) showMessage("The bramble soaks it up... try another element.", 2.f);
    if (e.hp <= 0) {
        e.alive = false;
        synth_.play(Sfx::EnemyDie);
        burst(e.pos + Vec3{0, 0.7f, 0}, {0.6f, 0.3f, 0.5f}, 24, 6.f, 0.5f, 0.8f);
        p_.magic = std::min(p_.maxMagic, p_.magic + 20);
        if (p_.form != FORM_HEROINE) {
            CreatureProgress& pr = save_.progress[p_.form];
            int before = pr.stage(), lv = pr.level();
            pr.xp += 12;
            if (pr.level() > lv) showMessage(std::string(formStats(p_.form).name) + " reached level " + std::to_string(pr.level()) + "!");
            if (pr.stage() > before) {
                for (const auto& r : roster())
                    if (std::string(r.name) == formStats(p_.form).name)
                        showMessage(std::string("Evolution! ") + formStats(p_.form).name + " became " + r.stages[pr.stage()] + "!", 4.f);
                p_.transformFlash = 1;
                evolveBurst();
                synth_.play(Sfx::Evolve);
            }
        }
    }
}

void Game::hitWorldAt(const Vec3& pt, float radius, Element el, float dmg) {
    if (dmg > 0) hitBoss(pt, radius, el, dmg);
    if (dmg > 0) hitGolem(pt, radius, el, dmg);
    if (dmg > 0) hitHydra(pt, radius, el, dmg);
    if (dmg > 0) hitHailmother(pt, radius, el, dmg);
    if (dmg > 0) hitWyrm(pt, radius, el, dmg);
    if (dmg > 0) hitSeneschal(pt, radius, el, dmg);
    if (dmg > 0) hitGloomeel(pt, radius, el, dmg);
    if (dmg > 0) hitVeilwing(pt, radius, el, dmg);
    if (dmg > 0) hitThornwarden(pt, radius, el, dmg);
    for (Enemy& e : enemies_)
        if (e.alive && length(e.pos + Vec3{0, 0.7f, 0} - pt) < radius + 0.7f) damageEnemy(e, dmg, el, p_.pos);
    for (Cage& c : cages_) {
        if (c.open || c.shake > 0 || dmg <= 0) continue;
        Vec3 cc = c.pos + Vec3{0, 1.2f, 0};
        if (length(cc - pt) < radius + 1.4f) {
            c.hp -= 1;
            c.shake = 0.25f;
            synth_.play(Sfx::Hit);
            burst(cc, {0.6f, 0.3f, 0.5f}, 8, 4.f, 0.3f, 0.4f);
            if (c.hp <= 0) {
                c.open = true;
                save_.unlocked[c.creature] = true;
                fillSlots();
                synth_.play(Sfx::Rescue);
                burst(cc, {1, 1, 0.6f}, 50, 7.f, 0.6f, 1.4f);
                const char* hint = c.creature == FORM_STONEHORN ? "Its Boulder Charge (K) smashes cracked rock."
                                   : c.creature == FORM_EMBERCLAW ? "Hold K to breathe fire and melt ice."
                                   : c.creature == FORM_MAGMABACK ? "Its Quake Slam (K) shatters obsidian."
                                   : c.creature == FORM_CLINGTAIL ? "It scales mossy walls, and its Tongue Snap (K) grabs things from afar."
                                   : c.creature == FORM_SPRINGHOP ? "Hold K to coil its legs, release for a huge Coil Leap."
                                   : c.creature == FORM_LUMISPRITE ? "Its glow makes phantom crystal steps solid. K: Radiant Pulse heals."
                                   : c.creature == FORM_FROSTMAW ? "Hold K for Freeze Breath: it turns water into ice floes you can walk on."
                                   : c.creature == FORM_ABYSSHELL ? "Too heavy to swim, it walks the lake bed instead, shrugs off currents and presses heavy plates. Hold K for Shell Guard."
                                   : c.creature == FORM_STORMTAIL ? "Its Bolt Dash (K) snaps from lightning rod to rod and perches on the tip. Jump to let go."
                                   : c.creature == FORM_BURROWFANG ? "Press K on soft ground to burrow and tunnel under stockades; K again to pop up. It digs up glinting mounds too."
                                   : c.creature == FORM_PYROWING ? "Its Fire Dart (J) flies far and seeks unlit braziers. Tap jump in the air to flap, and glide into updrafts."
                                                                  : "Tidefin swims fast. Hold K in deep water to dive.";
                showMessage(std::string("You rescued ") + formStats(c.creature).name + "! Hold Q to transform. " + hint, 6.f);
                autosave();
            }
        }
    }
    if (el == Element::Air && region_ == REGION_SKY)  // a gust spins the Windward vane
        for (const Vec3& v : world_.vanes)
            if (length(v + Vec3{0, 2.4f, 0} - pt) < radius + 1.4f) lightSkyBeacon(4);
    if (el == Element::Fire) {
        lightBraziers(pt, radius);
        for (Box& b : world_.boxes) {
            if (!b.alive || b.kind != BoxKind::Ice) continue;
            Vec3 cl{clampf(pt.x, b.mn.x, b.mx.x), clampf(pt.y, b.mn.y, b.mx.y), clampf(pt.z, b.mn.z, b.mx.z)};
            if (length(cl - pt) < radius + 0.2f) {
                b.hp -= dmg * 0.25f;
                if (int(time_ * 8) % 3 == 0) synth_.play(Sfx::Melt);
                if (particles_.size() < 500) burst(cl, {0.8f, 0.9f, 1}, 1, 2.f, 0.6f, 0.6f);
                if (b.hp <= 0) {
                    b.alive = false;
                    (region_ == REGION_CAVERNS ? save_.cavernIce : save_.iceMelted) = true;
                    showMessage("The ice barrier melts away!");
                    burst((b.mn + b.mx) * 0.5f, {0.7f, 0.9f, 1}, 40, 5.f, 0.8f, 1.2f);
                    autosave();
                }
            }
        }
    }
}

void Game::updateEnemies(float dt) {
    for (Enemy& e : enemies_) {
        if (!e.alive) continue;
        e.animTime += dt;
        e.hurtT = std::max(0.f, e.hurtT - dt);
        e.attackCd = std::max(0.f, e.attackCd - dt);
        Vec3 toP = p_.pos - e.pos;
        float d = lenXZ(toP);
        Vec3 wantV{0, 0, 0};
        if (e.hurtT <= 0) {
            if (d < 14.f && p_.state != PState::Dive) {
                wantV = normalize(Vec3{toP.x, 0, toP.z}) * 3.2f;
            } else {
                Vec3 h = e.home - e.pos;
                float wob = std::sin(e.animTime * 0.5f + e.home.x);
                if (lenXZ(h) > 4.f) wantV = normalize(Vec3{h.x, 0, h.z}) * 1.5f;
                else wantV = Vec3{std::cos(wob * 3), 0, std::sin(wob * 3)} * 1.0f;
            }
            e.vel.x = approach(e.vel.x, wantV.x, 10 * dt);
            e.vel.z = approach(e.vel.z, wantV.z, 10 * dt);
        }
        e.vel.y -= 25.f * dt;
        e.pos += e.vel * dt;
        world_.resolveCylinder(e.pos, 0.6f, 1.4f);
        // stay out of the pond
        if (world_.inWater(e.pos.x, e.pos.z) && world_.terrainHeight(e.pos.x, e.pos.z) < -0.3f) {
            e.pos -= e.vel * dt;
            e.vel.x = e.vel.z = 0;
        }
        float g = world_.groundHeight(e.pos.x, e.pos.z, e.pos.y, 0.6f);
        if (e.pos.y <= g) {
            e.pos.y = g;
            e.vel.y = 0;
        }
        if (lenXZ(e.vel) > 0.3f) e.yaw = std::atan2(-e.vel.x, -e.vel.z);
        const FormStats& fs = formStats(p_.form);
        if (d < fs.radius + 0.7f && std::fabs(toP.y) < 1.5f && e.attackCd <= 0 && e.hurtT <= 0) {
            if (p_.state == PState::Charge || p_.state == PState::Dodge) continue;
            hurtPlayer(1, e.pos);
            e.attackCd = 1.2f;
        }
    }
}

void Game::updateProjectiles(float dt) {
    for (Projectile& pr : projectiles_) {
        pr.life -= dt;
        pr.pos += pr.vel * dt;
        if (pr.kind == 2) pr.vel.y -= 6.f * dt;
        if (pr.kind == 1) pr.vel = pr.vel * std::pow(0.3f, dt);
        // Frostmaw's breath freezes the water surface it reaches.
        if (pr.fromPlayer && pr.element == Element::Ice && pr.kind == 5 && pr.pos.y < world_.waterLevel() + 0.3f &&
            world_.terrainHeight(pr.pos.x, pr.pos.z) < world_.waterLevel()) {
            freezeWaterAt(pr.pos);
            pr.life = 0;
        }
        // terrain / walls
        if (pr.pos.y < world_.terrainHeight(pr.pos.x, pr.pos.z)) pr.life = 0;
        for (const Box& b : world_.boxes) {
            if (!b.alive) continue;
            if (pr.pos.x > b.mn.x && pr.pos.x < b.mx.x && pr.pos.y > b.mn.y && pr.pos.y < b.mx.y && pr.pos.z > b.mn.z &&
                pr.pos.z < b.mx.z) {
                if (b.kind == BoxKind::Ice && pr.element == Element::Fire) hitWorldAt(pr.pos, pr.radius, pr.element, pr.damage);
                else if (b.kind == BoxKind::Ice && pr.kind == 0 && messageT_ <= 0) showMessage("The bolt bounces off the ice.", 1.5f);
                pr.life = 0;
            }
        }
        if (pr.life <= 0) {
            burst(pr.pos, pr.kind == 2 ? Vec3{0.6f, 0.8f, 1} : Vec3{1, 0.9f, 0.6f}, 4, 2.f, 0.25f, 0.3f);
            continue;
        }
        if (!pr.fromPlayer) {
            const FormStats& pf = formStats(p_.form);
            if (length(p_.pos + Vec3{0, pf.height * 0.5f, 0} - pr.pos) < pr.radius + pf.radius + 0.2f &&
                p_.state != PState::Dodge) {
                hurtPlayer(pr.damage, pr.pos - pr.vel * 0.1f);
                pr.life = 0;
            }
            continue;
        }
        if (pr.kind == 4) {  // Spirit Lantern capture bubble
            for (Enemy& e : enemies_)
                if (e.alive && pr.life > 0 && length(e.pos + Vec3{0, 0.7f, 0} - pr.pos) < pr.radius + 0.7f) {
                    tryCapture(e);
                    pr.life = 0;
                }
            continue;
        }
        if ((hitBoss(pr.pos, pr.radius, pr.element, pr.damage) || hitGolem(pr.pos, pr.radius, pr.element, pr.damage) ||
             hitHydra(pr.pos, pr.radius, pr.element, pr.damage) ||
             hitHailmother(pr.pos, pr.radius, pr.element, pr.damage) ||
             hitWyrm(pr.pos, pr.radius, pr.element, pr.damage) ||
             hitSeneschal(pr.pos, pr.radius, pr.element, pr.damage) ||
             hitGloomeel(pr.pos, pr.radius, pr.element, pr.damage) ||
             hitVeilwing(pr.pos, pr.radius, pr.element, pr.damage) ||
             hitThornwarden(pr.pos, pr.radius, pr.element, pr.damage)) && pr.kind != 1) {
            pr.life = 0;
            continue;
        }
        // enemies & cages
        for (Enemy& e : enemies_)
            if (e.alive && length(e.pos + Vec3{0, 0.7f, 0} - pr.pos) < pr.radius + 0.6f) {
                damageEnemy(e, pr.damage, pr.element, pr.pos - pr.vel * 0.1f);
                if (pr.kind != 1) pr.life = 0;
            }
        for (Cage& c : cages_)
            if (!c.open && length(c.pos + Vec3{0, 1.2f, 0} - pr.pos) < pr.radius + 1.3f) {
                hitWorldAt(pr.pos, pr.radius, pr.element, pr.damage);
                pr.life = 0;
            }
        if (pr.element == Element::Fire || pr.element == Element::Air) hitWorldAt(pr.pos, pr.radius, pr.element, 0.f);
    }
    projectiles_.erase(std::remove_if(projectiles_.begin(), projectiles_.end(), [](const Projectile& p) { return p.life <= 0; }),
                       projectiles_.end());
}

void Game::updateParticles(float dt) {
    for (Particle& p : particles_) {
        p.life -= dt;
        p.vel.y -= p.gravity * dt;
        p.pos += p.vel * dt;
    }
    particles_.erase(std::remove_if(particles_.begin(), particles_.end(), [](const Particle& p) { return p.life <= 0; }),
                     particles_.end());
}

void Game::updatePickups(float) {
    const FormStats& fs = formStats(p_.form);
    Vec3 c = p_.pos + Vec3{0, fs.height * 0.5f, 0};
    for (size_t i = 0; i < world_.motes.size(); ++i) {
        if (save_.motes[region_][i]) continue;
        if (length(world_.motes[i] - c) < 1.0f + fs.radius) {
            save_.motes[region_][i] = true;
            synth_.play(Sfx::Collect);
            burst(world_.motes[i], {1, 0.9f, 0.4f}, 10, 3.f, 0.3f, 0.5f);
            p_.magic = std::min(p_.maxMagic, p_.magic + 10);
            if (motesCollected() == int(world_.motes.size()))
                showMessage(std::string("All glimmer motes in ") + regionName(region_) + " found! Max health up!", 4.f);
            if (motesCollected() == int(world_.motes.size())) {
                p_.maxHealth += 2;
                p_.health = p_.maxHealth;
            }
        }
    }
    for (size_t i = 0; i < world_.food.size(); ++i) {
        if (foodTaken_[i] || length(world_.food[i] - c) > 1.0f + fs.radius) continue;
        if (p_.form != FORM_HEROINE) {  // a transformed creature eats it straight away
            foodTaken_[i] = true;
            giveFormXp(p_.form, kFoodXp);
            synth_.play(Sfx::Collect);
            burst(world_.food[i], {0.7f, 1, 0.4f}, 12, 3.f, 0.3f, 0.5f);
            if (messageT_ <= 0) showMessage(std::string(fs.name) + " gobbles a glowgrub! +" + std::to_string(kFoodXp) + " XP", 2.f);
        } else if (save_.food < kMaxFood) {
            foodTaken_[i] = true;
            ++save_.food;
            synth_.play(Sfx::Collect);
            burst(world_.food[i], {0.7f, 1, 0.4f}, 10, 3.f, 0.3f, 0.5f);
            if (messageT_ <= 0) showMessage("Glowgrub! Feed it to a creature from the Creatures screen.", 2.5f);
        }
    }
    if (world_.hasHeartbloom && !save_.heartbloom && length(world_.heartbloom - c) < 1.2f + fs.radius) {
        save_.heartbloom = true;
        p_.maxHealth += 2;
        p_.health = p_.maxHealth;
        synth_.play(Sfx::Heartstone);
        burst(world_.heartbloom, {1, 0.4f, 0.6f}, 40, 5.f, 0.5f, 1.f);
        showMessage("Heartbloom! Fenna's maximum health increased.", 4.f);
        autosave();
    }
    if (!world_.hasHeartstone) return;
    if (region_ == REGION_SKY) {
        if (!save_.skyHeartstone && !save_.veilwingDefeated && length(world_.heartstone - c) < 3.f + fs.radius) {
            if (messageT_ <= 0) showMessage("A veil of whirling cloud wraps the Heartstone. Something circling the Crown is spinning it.");
            return;
        }
        if (!save_.skyHeartstone && length(world_.heartstone - c) < 1.6f + fs.radius) {
            save_.skyHeartstone = true;
            synth_.play(Sfx::Heartstone);
            burst(world_.heartstone, {0.9f, 0.95f, 1.0f}, 80, 8.f, 0.7f, 2.f);
            showMessage("The Sky Heartstone, the eighth and last! Take it home to the Great Tree.", 5.f);
            autosave();
        }
        return;
    }
    if (region_ == REGION_SANCTUM) {
        if (!save_.tideHeartstone && !save_.gloomeelDefeated && length(world_.heartstone - c) < 3.f + fs.radius) {
            if (messageT_ <= 0) showMessage("A murky glamour clouds the Heartstone. Out in the basin, a lure-light keeps it there.");
            return;
        }
        if (!save_.tideHeartstone && length(world_.heartstone - c) < 1.6f + fs.radius) {
            save_.tideHeartstone = true;
            synth_.play(Sfx::Heartstone);
            burst(world_.heartstone, {0.4f, 0.8f, 1.0f}, 80, 8.f, 0.7f, 2.f);
            showMessage("The Tide Heartstone! Take it home to the Great Tree.", 5.f);
            autosave();
        }
        return;
    }
    if (region_ == REGION_KEEP) {
        if (!save_.gearHeartstone && !save_.seneschalDefeated && length(world_.heartstone - c) < 3.f + fs.radius) {
            if (messageT_ <= 0) showMessage("A brass clockwork lock grips the Heartstone. Its warden holds the key.");
            return;
        }
        if (!save_.gearHeartstone && length(world_.heartstone - c) < 1.6f + fs.radius) {
            save_.gearHeartstone = true;
            synth_.play(Sfx::Heartstone);
            burst(world_.heartstone, {0.6f, 0.85f, 1.0f}, 80, 8.f, 0.7f, 2.f);
            showMessage("The Clockwork Heartstone! Take it home to the Great Tree.", 5.f);
            autosave();
        }
        return;
    }
    if (region_ == REGION_HIGHLANDS) {
        if (!save_.emberHeartstone && !save_.wyrmDefeated && length(world_.heartstone - c) < 3.f + fs.radius) {
            if (messageT_ <= 0) showMessage("A shimmering heat seal covers the Heartstone. The Cinder Wyrm's fire feeds it.");
            return;
        }
        if (!save_.emberHeartstone && length(world_.heartstone - c) < 1.6f + fs.radius) {
            save_.emberHeartstone = true;
            synth_.play(Sfx::Heartstone);
            burst(world_.heartstone, {1.0f, 0.55f, 0.2f}, 80, 8.f, 0.7f, 2.f);
            showMessage("The Ember Heartstone! Take it home to the Great Tree.", 5.f);
            autosave();
        }
        return;
    }
    if (region_ == REGION_FROSTFALL) {
        if (!save_.frostHeartstone && !save_.hailDefeated && length(world_.heartstone - c) < 3.f + fs.radius) {
            if (messageT_ <= 0) showMessage("An ice lattice seals the Heartstone. Hailmother's frost holds it fast.");
            return;
        }
        if (!save_.frostHeartstone && length(world_.heartstone - c) < 1.6f + fs.radius) {
            save_.frostHeartstone = true;
            synth_.play(Sfx::Heartstone);
            burst(world_.heartstone, {0.7f, 0.9f, 1.0f}, 80, 8.f, 0.7f, 2.f);
            showMessage("The Frost Heartstone! Take it home to the Great Tree.", 5.f);
            autosave();
        }
        return;
    }
    if (region_ == REGION_RUINS) {
        if (!save_.ruinsHeartstone && length(world_.heartstone - c) < 1.6f + fs.radius) {
            save_.ruinsHeartstone = true;
            synth_.play(Sfx::Heartstone);
            burst(world_.heartstone, {1.0f, 0.8f, 0.4f}, 80, 8.f, 0.7f, 2.f);
            showMessage("The Amber Heartstone! Take it home to the Great Tree.", 5.f);
            autosave();
        }
        return;
    }
    if (region_ == REGION_CAVERNS) {
        if (!save_.cavernHeartstone && !save_.golemDefeated && length(world_.heartstone - c) < 3.f + fs.radius) {
            if (messageT_ <= 0) showMessage("A crystal lattice seals the Heartstone. Its guardian must fall first.");
            return;
        }
        if (!save_.cavernHeartstone && length(world_.heartstone - c) < 1.6f + fs.radius) {
            save_.cavernHeartstone = true;
            synth_.play(Sfx::Heartstone);
            burst(world_.heartstone, {0.6f, 0.7f, 1.0f}, 80, 8.f, 0.7f, 2.f);
            showMessage("The Crystal Heartstone! Take it home to the Great Tree.", 5.f);
            autosave();
        }
        return;
    }
    if (!save_.heartstone && !save_.bossDefeated && length(world_.heartstone - c) < 3.5f + fs.radius) {
        if (messageT_ <= 0) showMessage("Thorns of the Bramble Matriarch seal the Heartstone. She waits on the plateau.");
    }
    if (!save_.heartstone && save_.bossDefeated && length(world_.heartstone - c) < 1.6f + fs.radius) {
        save_.heartstone = true;
        synth_.play(Sfx::Heartstone);
        burst(world_.heartstone, {0.5f, 1, 0.6f}, 80, 8.f, 0.7f, 2.f);
        mode_ = Mode::Complete;
        menuIndex_ = 0;
        autosave();
    }
}

// ---------------- Saving ----------------
std::string Game::savePath(int slot) const { return saveDir + "/save" + std::to_string(slot) + ".sav"; }

bool Game::saveToSlot(int slot) const {
    std::ofstream f(savePath(slot));
    if (!f) return false;
    static long long lastStamp = 0;
    long long now = std::chrono::duration_cast<std::chrono::milliseconds>(std::chrono::system_clock::now().time_since_epoch()).count();
    lastStamp = std::max(now, lastStamp + 1);  // strictly increasing, so the newest file is always clear
    f << "version=1\nstamp=" << lastStamp << "\n";
    f << "unlocked=";
    for (int i = 0; i < FORM_COUNT; ++i) f << (save_.unlocked[i] ? '1' : '0');
    f << "\nxp=";
    for (int i = 0; i < FORM_COUNT; ++i) f << save_.progress[i].xp << (i + 1 < FORM_COUNT ? "," : "");
    f << "\nthornlings=";
    for (size_t i = 0; i < save_.thornlings.size(); ++i) f << save_.thornlings[i].xp << (i + 1 < save_.thornlings.size() ? "," : "");
    for (int r = 0; r < REGION_COUNT; ++r) {
        f << (r == 0 ? std::string("\nmotes=") : "\nmotes" + std::to_string(r) + "=");
        for (bool b : save_.motes[r]) f << (b ? '1' : '0');
    }
    f << "\nfood=" << save_.food << "\ntempers=";
    for (size_t i = 0; i < save_.tempers.size(); ++i) f << save_.tempers[i] << (i + 1 < save_.tempers.size() ? "," : "");
    f << "\nslots=" << save_.slots[0] << "," << save_.slots[1] << "," << save_.slots[2];
    f << "\nregion=" << region_ << "\ncavernwall=" << save_.cavernWall << "\ncavernice=" << save_.cavernIce << "\nobsidian=" << save_.obsidianBroken
      << "\ncavernheart=" << save_.cavernHeartstone << "\ngolem=" << save_.golemDefeated << "\nhome=" << save_.heartstonesHome
      << "\nruinswall=" << save_.ruinsWall << "\nbraziers=" << save_.ruinsBraziers << "\nruinsheart=" << save_.ruinsHeartstone << "\nhydra=" << save_.hydraDefeated << "\nfrostheart=" << save_.frostHeartstone << "\nhail=" << save_.hailDefeated
      << "\nbeacons=" << save_.highlandBeacons << "\nemberheart=" << save_.emberHeartstone << "\nwyrm=" << save_.wyrmDefeated << "\ndug=";
    for (int r = 0; r < REGION_COUNT; ++r) f << save_.dug[r] << (r + 1 < REGION_COUNT ? "," : "");
    f << "\ndynamos=" << save_.keepDynamos << "\ngearheart=" << save_.gearHeartstone << "\nseneschal=" << save_.seneschalDefeated << "\ngloomeel=" << save_.gloomeelDefeated << "\nplates=" << save_.sanctumPlates
      << "\ntideheart=" << save_.tideHeartstone << "\nskybeacons=" << save_.skyBeacons << "\nskyheart=" << save_.skyHeartstone << "\nveilwing=" << save_.veilwingDefeated << "\nthornwarden=" << save_.thornwardenDefeated << "\nbloomed=" << save_.bloomed << "\nkeepsakes=" << save_.keepsakes << "\nquests=" << save_.questsDone << "\nhints=" << save_.hints << "\nseeds=";
    for (int r = 0; r < REGION_COUNT; ++r) f << save_.seeds[r] << (r + 1 < REGION_COUNT ? "," : "");
    f << "\nwall=" << save_.wallBroken << "\nice=" << save_.iceMelted << "\nheartstone=" << save_.heartstone << "\nboss=" << save_.bossDefeated << "\nvine=" << save_.vineGrown
      << "\nheartbloom=" << save_.heartbloom;
    f << "\npos=" << p_.lastSafe.x << "," << p_.lastSafe.y << "," << p_.lastSafe.z;
    f << "\nhealth=" << p_.health << "\nmaxhealth=" << p_.maxHealth << "\nplaytime=" << save_.playTime << "\n";
    return bool(f);
}

bool Game::loadFromSlot(int slot) {
    std::ifstream f(savePath(slot));
    if (!f) return false;
    startNewGame();
    int savedRegion = REGION_GLADE;
    Vec3 savedPos;
    bool havePos = false;
    std::string line;
    while (std::getline(f, line)) {
        auto eq = line.find('=');
        if (eq == std::string::npos) continue;
        std::string k = line.substr(0, eq), v = line.substr(eq + 1);
        try {
            if (k == "unlocked")
                for (int i = 0; i < FORM_COUNT && i < int(v.size()); ++i) save_.unlocked[i] = v[i] == '1';
            else if (k == "xp") {
                std::stringstream ss(v);
                std::string tok;
                int i = 0;
                while (std::getline(ss, tok, ',') && i < FORM_COUNT) save_.progress[i++].xp = std::stoi(tok);
            } else if (k == "thornlings") {
                std::stringstream ss(v);
                std::string tok;
                while (std::getline(ss, tok, ',') && save_.thornlings.size() < size_t(kMaxThornlings))
                    if (!tok.empty()) save_.thornlings.push_back(CreatureProgress{std::stoi(tok)});
            } else if (k.rfind("motes", 0) == 0) {
                int r = k.size() > 5 ? std::stoi(k.substr(5)) : 0;
                if (r >= 0 && r < REGION_COUNT) {
                    save_.motes[r].assign(v.size(), false);
                    for (size_t i = 0; i < v.size(); ++i) save_.motes[r][i] = v[i] == '1';
                }
            } else if (k == "region") savedRegion = std::stoi(v);
            else if (k == "cavernwall") save_.cavernWall = v == "1";
            else if (k == "cavernice") save_.cavernIce = v == "1";
            else if (k == "ruinswall") save_.ruinsWall = v == "1";
            else if (k == "braziers") save_.ruinsBraziers = std::clamp(std::stoi(v), 0, kAllBraziers);
            else if (k == "ruinsheart") save_.ruinsHeartstone = v == "1";
            else if (k == "hydra") save_.hydraDefeated = v == "1";
            else if (k == "frostheart") save_.frostHeartstone = v == "1";
            else if (k == "hail") save_.hailDefeated = v == "1";
            else if (k == "beacons") save_.highlandBeacons = std::clamp(std::stoi(v), 0, 3);
            else if (k == "emberheart") save_.emberHeartstone = v == "1";
            else if (k == "wyrm") save_.wyrmDefeated = v == "1";
            else if (k == "dynamos") save_.keepDynamos = std::clamp(std::stoi(v), 0, 3);
            else if (k == "gearheart") save_.gearHeartstone = v == "1";
            else if (k == "seneschal") save_.seneschalDefeated = v == "1";
            else if (k == "gloomeel") save_.gloomeelDefeated = v == "1";
            else if (k == "skybeacons") save_.skyBeacons = std::clamp(std::stoi(v), 0, 7);
            else if (k == "skyheart") save_.skyHeartstone = v == "1";
            else if (k == "veilwing") save_.veilwingDefeated = v == "1";
            else if (k == "thornwarden") save_.thornwardenDefeated = v == "1";
            else if (k == "bloomed") save_.bloomed = v == "1";
            else if (k == "keepsakes") save_.keepsakes = std::stoi(v);
            else if (k == "quests") save_.questsDone = std::stoi(v);
            else if (k == "seeds") {
                std::stringstream ds(v);
                std::string tok;
                int i = 0;
                while (std::getline(ds, tok, ',') && i < REGION_COUNT) save_.seeds[i++] = std::stoi(tok);
            }
            else if (k == "hints") save_.hints = std::stoi(v);
            else if (k == "plates") save_.sanctumPlates = std::clamp(std::stoi(v), 0, 7);
            else if (k == "tideheart") save_.tideHeartstone = v == "1";
            else if (k == "dug") {
                std::stringstream ds(v);
                std::string tok;
                int i = 0;
                while (std::getline(ds, tok, ',') && i < REGION_COUNT) save_.dug[i++] = std::stoi(tok);
            }
            else if (k == "obsidian") save_.obsidianBroken = v == "1";
            else if (k == "food") save_.food = std::clamp(std::stoi(v), 0, kMaxFood);
            else if (k == "tempers") {
                std::stringstream ss(v);
                std::string tok;
                while (std::getline(ss, tok, ','))
                    if (!tok.empty()) save_.tempers.push_back(std::clamp(std::stoi(tok), 0, TEMPER_COUNT - 1));
            } else if (k == "slots") std::sscanf(v.c_str(), "%d,%d,%d", &save_.slots[0], &save_.slots[1], &save_.slots[2]);
            else if (k == "cavernheart") save_.cavernHeartstone = v == "1";
            else if (k == "golem") save_.golemDefeated = v == "1";
            else if (k == "home") save_.heartstonesHome = std::stoi(v);
            else if (k == "wall") save_.wallBroken = v == "1";
            else if (k == "ice") save_.iceMelted = v == "1";
            else if (k == "heartstone") save_.heartstone = v == "1";
            else if (k == "boss") save_.bossDefeated = v == "1";
            else if (k == "vine") save_.vineGrown = v == "1";
            else if (k == "heartbloom") save_.heartbloom = v == "1";
            else if (k == "pos") {
                float x, y, z;
                if (std::sscanf(v.c_str(), "%f,%f,%f", &x, &y, &z) == 3) { savedPos = {x, y, z}; havePos = true; }
            } else if (k == "health") p_.health = std::stof(v);
            else if (k == "maxhealth") p_.maxHealth = std::stof(v);
            else if (k == "playtime") save_.playTime = std::stof(v);
        } catch (...) {
        }
    }
    save_.unlocked[FORM_HEROINE] = true;
    save_.tempers.resize(save_.thornlings.size(), TEMPER_BRAVE);
    for (int& sl : save_.slots)
        if (sl <= 0 || sl >= FORM_COUNT || !save_.unlocked[sl]) sl = -1;
    fillSlots();
    enterRegion(savedRegion, -1);
    if (havePos) p_.pos = p_.lastSafe = savedPos;
    companions_.clear();
    spawnCompanions();
    message_.clear();
    camTarget_ = p_.pos;
    camPos_ = p_.pos + Vec3{0, 3, 7};
    logf("loaded slot %d", slot);
    return true;
}

void Game::autosave() {
    autosaveT_ = 0;
    if (saveToSlot(activeFile_)) logf("autosaved to slot %d", activeFile_);
}

Game::SlotSummary Game::peekSlot(int slot) const {
    SlotSummary out;
    std::ifstream f(savePath(slot));
    if (!f) return out;
    out.exists = true;
    static const char* kHeartKeys[] = {"heartstone", "cavernheart", "ruinsheart", "frostheart", "emberheart", "gearheart", "tideheart", "skyheart"};
    std::string line;
    while (std::getline(f, line)) {
        auto eq = line.find('=');
        if (eq == std::string::npos) continue;
        std::string k = line.substr(0, eq), v = line.substr(eq + 1);
        try {
            if (k == "stamp") out.stamp = std::stoll(v);
            else if (k == "playtime") out.playTime = std::stof(v);
            else if (k == "region") out.region = std::clamp(std::stoi(v), 0, REGION_COUNT - 1);
            else if (k == "thornwarden") out.cleared = v == "1";
            else if (k == "unlocked") {
                for (size_t i = 1; i < v.size() && int(i) < FORM_COUNT; ++i) out.creatures += v[i] == '1';
            } else
                for (const char* hk : kHeartKeys)
                    if (k == hk) out.heartstones += v == "1";
        } catch (...) {
        }
    }
    return out;
}

int Game::newestSlot() const {
    int best = -1;
    long long bestStamp = -1;
    for (int s = 0; s <= kSaveFiles; ++s) {
        SlotSummary info = peekSlot(s);
        if (info.exists && info.stamp > bestStamp) { best = s; bestStamp = info.stamp; }
    }
    return best;
}

// ---------------- Menus ----------------
void Game::updateMenus(const InputState& in) {
    std::vector<std::string> items;
    if (mode_ == Mode::Title) items = {"new", "continue", "load", "settings", "credits", "quit"};
    else if (mode_ == Mode::Paused) items = {"resume", "creatures", "map", "save", "settings", "title"};
    else if (mode_ == Mode::Collection) items = {"back"};
    else if (region_ == REGION_CITADEL && save_.thornwardenDefeated) items = {"explore", "credits", "title"};
    else items = {"explore", "title"};
    int n = int(items.size());
    if (in.pressed[BTN_UP]) { menuIndex_ = (menuIndex_ + n - 1) % n; synth_.play(Sfx::MenuMove); }
    if (in.pressed[BTN_DOWN]) { menuIndex_ = (menuIndex_ + 1) % n; synth_.play(Sfx::MenuMove); }
    if (mode_ == Mode::Paused && in.pressed[BTN_PAUSE]) { mode_ = Mode::Playing; return; }
    if (mode_ == Mode::Collection) {
        int rows = FORM_COUNT - 1;
        if (in.pressed[BTN_UP]) collectionSel_ = (collectionSel_ + rows - 1) % rows;
        if (in.pressed[BTN_DOWN]) collectionSel_ = (collectionSel_ + 1) % rows;
        for (int k = 0; k < 3; ++k)
            if (in.pressed[BTN_SLOT1 + k]) {
                int f = FORM_STONEHORN + collectionSel_;
                if (save_.unlocked[f]) { equipSlot(k, f); synth_.play(Sfx::MenuSelect); }
            }
        if (in.pressed[BTN_SPECIAL]) feedCreature(FORM_STONEHORN + collectionSel_);
        if (in.pressed[BTN_PAUSE] || in.pressed[BTN_BACK] || in.pressed[BTN_CONFIRM]) { mode_ = Mode::Paused; menuIndex_ = 1; }
        return;
    }
    if (!in.pressed[BTN_CONFIRM] && !in.pressed[BTN_JUMP]) return;
    synth_.play(Sfx::MenuSelect);
    const std::string& it = items[menuIndex_];
    if (it == "new") {
        startNewGame();
        activeFile_ = 0;
        mode_ = Mode::Prologue;
        storyCard_ = 0;
        storyT_ = 0;
        synth_.setMusic(Synth::kTrackEnding);  // the gentle theme under the storybook
    } else if (it == "credits") startCredits(mode_);
    else if (it == "continue") {
        int slot = newestSlot();
        if (slot >= 0 && loadFromSlot(slot)) { activeFile_ = slot; mode_ = Mode::Playing; synth_.setMusic(1); }
        else showMessage("No save found.", 2.f);
    } else if (it == "load") openFiles(false);
    else if (it == "presentation") settings_.cyclePresentation();
    else if (it == "crt") settings_.crt = !settings_.crt;
    else if (it == "quit") quit_ = true;
    else if (it == "resume" || it == "explore") mode_ = Mode::Playing;
    else if (it == "settings") { settingsReturn_ = mode_; mode_ = Mode::Settings; menuIndex_ = 0; }
    else if (it == "creatures") { mode_ = Mode::Collection; menuIndex_ = 0; }
    else if (it == "back") { mode_ = Mode::Paused; menuIndex_ = 1; }
    else if (it == "save") openFiles(true);
    else if (it == "map") { mapReturn_ = Mode::Paused; mode_ = Mode::Map; }
    else if (it == "title") { mode_ = Mode::Title; menuIndex_ = 0; synth_.setMusic(0); }
}

// ---------------- Save files ----------------
void Game::openFiles(bool saving) {
    filesSaving_ = saving;
    filesConfirm_ = -1;
    mode_ = Mode::Files;
    // Saving starts on the file in use; loading starts on the newest save.
    menuIndex_ = saving ? std::max(0, activeFile_ - 1) : std::max(0, newestSlot());
}

void Game::updateFiles(const InputState& in) {
    // Loading lists Autosave + File 1..3 + Back; saving lists File 1..3 + Back.
    int first = filesSaving_ ? 1 : 0;
    int n = kSaveFiles - first + 2;
    if (in.pressed[BTN_UP]) { menuIndex_ = (menuIndex_ + n - 1) % n; filesConfirm_ = -1; synth_.play(Sfx::MenuMove); }
    if (in.pressed[BTN_DOWN]) { menuIndex_ = (menuIndex_ + 1) % n; filesConfirm_ = -1; synth_.play(Sfx::MenuMove); }
    Mode back = filesSaving_ ? Mode::Paused : Mode::Title;
    bool leave = in.pressed[BTN_PAUSE] || in.pressed[BTN_BACK] ||
                 ((in.pressed[BTN_CONFIRM] || in.pressed[BTN_JUMP]) && menuIndex_ == n - 1);
    if (leave) {
        mode_ = back;
        menuIndex_ = filesSaving_ ? 3 : 2;  // back onto "Save game" / "Load game"
        synth_.play(Sfx::MenuSelect);
        return;
    }
    if (!in.pressed[BTN_CONFIRM] && !in.pressed[BTN_JUMP]) return;
    int slot = first + menuIndex_;
    SlotSummary info = peekSlot(slot);
    synth_.play(Sfx::MenuSelect);
    if (filesSaving_) {
        // Writing over a different playthrough's file needs a second press.
        if (info.exists && slot != activeFile_ && filesConfirm_ != slot) {
            filesConfirm_ = slot;
            return;
        }
        filesConfirm_ = -1;
        if (saveToSlot(slot)) {
            activeFile_ = slot;
            showMessage("Saved to File " + std::to_string(slot) + ".", 2.f);
        } else
            showMessage("Could not write save file!", 2.f);
        mode_ = Mode::Paused;
        menuIndex_ = 3;
    } else if (!info.exists) {
        showMessage("That file is empty.", 1.5f);
    } else if (loadFromSlot(slot)) {
        activeFile_ = slot;
        mode_ = Mode::Playing;
        synth_.setMusic(1);
    }
}

// ---------------- Debug console ----------------
void Game::updateConsole(const InputState& in) {
    for (char c : in.text)
        if (c != '`' && c != '~' && consoleLine_.size() < 60) consoleLine_ += c;
    if (in.backspace && !consoleLine_.empty()) consoleLine_.pop_back();
    if (in.pressed[BTN_CONFIRM] && !consoleLine_.empty()) {
        consoleOut_.push_back("> " + consoleLine_);
        consoleOut_.push_back(runCommand(consoleLine_));
        consoleLine_.clear();
        while (consoleOut_.size() > 12) consoleOut_.erase(consoleOut_.begin());
    }
}

std::string Game::runCommand(const std::string& cmd) {
    std::stringstream ss(cmd);
    std::string c;
    ss >> c;
    if (c == "help") return "help god giveall form N tp X Y Z heal xp N kill pos save load tame reloadmodels";
    if (c == "reloadmodels") {
        int n = models_.loadOverrides(assetDir + "/models");
        for (const auto& l : models_.overrideLog) logf("models: %s", l.c_str());
        return std::to_string(n) + " imported model(s) loaded";
    }
    if (c == "tame") {
        int t = TEMPER_BRAVE;
        ss >> t;
        save_.thornlings.push_back({});
        save_.tempers.push_back(std::clamp(t, 0, TEMPER_COUNT - 1));
        spawnCompanions();
        return std::string("thornling added (") + temperName(save_.tempers.back()) + ")";
    }
    if (c == "food") { int n = 1; ss >> n; save_.food = std::clamp(save_.food + n, 0, kMaxFood); return "food " + std::to_string(save_.food); }
    if (c == "god") { god_ = !god_; return god_ ? "god mode on" : "god mode off"; }
    if (c == "giveall") {
        for (int i = 0; i < FORM_COUNT; ++i) save_.unlocked[i] = true;
        for (Cage& cg : cages_) cg.open = true;
        fillSlots();
        return "all creatures unlocked";
    }
    if (c == "form") { int f = -1; ss >> f; if (f >= 0 && f < FORM_COUNT) { save_.unlocked[f] = true; transformTo(Form(f)); return "ok"; } return "form 0-14"; }
    if (c == "tp") { Vec3 v; ss >> v.x >> v.y >> v.z; p_.pos = v; p_.vel = {}; p_.state = PState::Air; return "teleported"; }
    if (c == "heal") { p_.health = p_.maxHealth; p_.magic = p_.maxMagic; p_.energy = 100; return "healed"; }
    if (c == "xp") { int n = 0; ss >> n; save_.progress[p_.form].xp += n; return "level " + std::to_string(save_.progress[p_.form].level()); }
    if (c == "kill") { for (Enemy& e : enemies_) e.alive = false; return "enemies removed"; }
    if (c == "pos") { char b[96]; std::snprintf(b, sizeof b, "%.1f %.1f %.1f", p_.pos.x, p_.pos.y, p_.pos.z); return b; }
    if (c == "save") return saveToSlot(1) ? "saved slot 1" : "save failed";
    if (c == "autosave") { autosave(); return "autosaved"; }
    if (c == "load") return loadFromSlot(1) ? "loaded slot 1" : "load failed";
    return "unknown command: " + c;
}

// ---------------- Opening storybook, credits and tutorial hints (original text) ----------------
namespace {
const char* const kStory[] = {
    "Long ago the Great Tree kept the whole realm in bloom, and elemental creatures lived freely in its shade.",
    "Then the Hollow Bloom crept in: a blight of thorns that sealed the creatures in cages and scattered the tree's eight Heartstones.",
    "Fenna, a young sprite of the Hollow, still carries a spirit lantern. It can break the thorns, and let her borrow the shapes of the creatures she frees.",
    "Free the creatures. Bring the Heartstones home. Wake the Great Tree.",
};
constexpr int kStoryCards = 4;
constexpr float kCardTime = 6.f;
}  // namespace

const char* storyCardText(int i) { return i >= 0 && i < kStoryCards ? kStory[i] : ""; }

void Game::updatePrologue(float dt, const InputState& in) {
    storyT_ += dt;
    camYaw_ += dt * 0.06f;
    p_.animTime += dt;
    bool next = storyT_ > 0.4f && (in.pressed[BTN_CONFIRM] || in.pressed[BTN_JUMP] || in.pressed[BTN_ATTACK]);
    if (storyT_ > kCardTime || next) {
        ++storyCard_;
        storyT_ = 0;
    }
    if (storyCard_ >= kStoryCards || in.pressed[BTN_BACK] || in.pressed[BTN_PAUSE]) {
        mode_ = Mode::Playing;
        showMessage("Whisperwood Glade. Free the creatures trapped in thorn cages!", 5.f);
    }
}

void Game::startCredits(Mode back) {
    creditsReturn_ = back;
    creditsT_ = 0;
    mode_ = Mode::Credits;
}

void Game::updateCredits(float dt, const InputState& in) {
    creditsT_ += dt;
    camYaw_ += dt * 0.05f;
    if ((creditsT_ > 0.5f && (in.pressed[BTN_BACK] || in.pressed[BTN_PAUSE] || in.pressed[BTN_CONFIRM])) || creditsT_ > 60.f) {
        mode_ = creditsReturn_;
        menuIndex_ = 0;
    }
}

// First-time hints, each shown once per save, never over another message.
void Game::updateHints() {
    if (messageT_ > 0 || mode_ != Mode::Playing) return;
    auto key = [&](const char* a) {
        auto it = settings_.keys.find(a);
        return it == settings_.keys.end() ? std::string("?") : it->second;
    };
    auto once = [&](int bit, const std::string& text) {
        if (save_.hints & bit) return false;
        save_.hints |= bit;
        showMessage(text, 5.f);
        return true;
    };
    if (once(1, "Move with " + key("move_forward") + key("move_left") + key("move_back") + key("move_right") +
                    " and look around with the mouse. " + key("jump") + " jumps; hold it in the air to glide."))
        return;
    for (const Enemy& e : enemies_)
        if (e.alive && length(e.pos - p_.pos) < 10.f &&
            once(2, "A thornling! Attack with " + key("attack") + ". " + key("dodge") + " dodges, " + key("lock_on") + " locks on."))
            return;
    for (const Cage& c : cages_)
        if (!c.open && length(c.pos - p_.pos) < 6.f && once(4, "A thorn cage! Hit it a few times to set the creature inside free."))
            return;
    int freed = 0;
    for (int f = FORM_STONEHORN; f < FORM_COUNT; ++f) freed += save_.unlocked[f];
    if (freed >= 2 && once(8, "Hold " + key("wheel") + " to pick a creature on the wheel, or tap " + key("slot1") + key("slot2") +
                                  key("slot3") + " for your three quick slots."))
        return;
    if (region_ == REGION_HUB && once(16, "Talk to Warden Olm with " + key("attack") + ". His advice changes as Heartstones come home."))
        return;
}

}  // namespace k64

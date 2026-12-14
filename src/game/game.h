// Core game state: player, creatures, enemies, puzzles, UI and saving.
// Independent of SDL so it can run headless in tests.
#pragma once
#include <array>
#include <string>
#include <vector>

#include "audio/synth.h"
#include "game/creatures.h"
#include "game/input.h"
#include "game/models.h"
#include "game/settings.h"
#include "game/world.h"
#include "render/raster.h"
#include "render/textures.h"

namespace k64 {

enum class PState { Ground, Air, Glide, Swim, Dive, Climb, Dodge, Charge, Hurt };

struct Player {
    Vec3 pos, vel;
    float yaw = 0;  // facing; forward = (-sin, 0, -cos)
    PState state = PState::Ground;
    Form form = FORM_HEROINE;
    float health = 8, maxHealth = 8;  // 2 units per heart
    float magic = 100, maxMagic = 100;
    float energy = 100;               // elemental energy for creature specials
    float stateT = 0;                 // time in current state
    float attackT = -1, specialT = -1;
    float invuln = 0;
    float transformFlash = 0;
    float animTime = 0;
    float speed01 = 0;
    int climbBox = -1;
    Vec3 lastSafe;
    bool jumpHeld = false;
    bool onGround = false;
    bool gustUsed = false;
    bool leapStomp = false;  // Springhop: thump the ground when a Coil Leap lands
    bool leaping = false;    // in a Coil Leap (exempt from the short-hop cut)
    int flaps = 0;           // Pyrowing: wing beats used since leaving the ground
    bool emberDive = false;  // Pyrowing: diving head first; bursts into flame on landing
    bool burrowed = false;   // Burrowfang: tunnelling underground
    int perchRod = -1;       // Stormtail: perched on this lightning rod
    int dashRod = -1;        // Stormtail: bolting toward this rod
    float dashT = -1;        // Stormtail: time left in a plain Bolt Dash
};

struct Enemy {
    Vec3 pos, vel, home;
    float yaw = 0, hp = 3, hurtT = 0, attackCd = 0, animTime = 0;
    bool alive = true;
    Element element = Element::Plant;
};

struct Projectile {
    Vec3 pos, vel;
    float life, damage, radius;
    Element element;
    bool fromPlayer = true;
    int kind = 0;  // 0 bolt, 1 flame, 2 bubble
};

struct Particle {
    Vec3 pos, vel, color;
    float life, maxLife, size;
    bool additive = true;
    float gravity = 0;
};

struct Cage {
    Vec3 pos;
    Form creature;
    float hp = 3;
    bool open = false;
    float shake = 0;
};

// Bramble Matriarch: Enchanted Forest boss (original design).
// Three seed bulbs are armoured in bark: a Stonehorn charge cracks the bark of the
// bulb facing you, then the exposed bulb must be burned with fire. Bark regrows.
struct Bulb {
    bool armored = true, destroyed = false;
    float hp = 3, regrow = 0, flash = 0;
};
struct Boss {
    Vec3 pos;
    float yaw = 0, radius = 2.2f;
    bool awake = false, defeated = false;
    Bulb bulbs[3];
    float volleyCd = 3, slamCd = 2, slamWind = -1, summonCd = 8, stagger = 0, animTime = 0, flash = 0;
    Vec3 bulbPos(int i) const {
        float a = yaw + i * 2.f * kPi / 3.f;
        return pos + Vec3{-std::sin(a) * 1.9f, 2.0f, -std::cos(a) * 1.9f};
    }
    int alive() const { int n = 0; for (auto& b : bulbs) n += !b.destroyed; return n; }
};

// Prism Golem: Crystal Caverns boss (original design). Its crystal armour shrugs off
// every attack until a Quake Slam topples it; then its molten core can be burned.
struct Shard {
    Vec3 pos;
    float t = 0;  // falls when t reaches kShardFall
};
struct Golem {
    Vec3 pos;
    float yaw = 0, radius = 1.8f;
    bool awake = false, defeated = false;
    float hp = 12, stunT = 0, stunDamage = 0, flash = 0, animTime = 0;
    float beamCd = 6, beamT = -1, beamAngle = 0;  // beamT: <0 idle, 0..1 wind-up, 1..3.5 sweep
    float shardCd = 4, stompCd = 3, stompWind = -1;
    std::vector<Shard> shards;
    static constexpr float kShardFall = 1.2f, kStunTime = 5.f, kStunDamageCap = 4.f;
};

// Mirefang, the ruins cistern hydra (original design).
struct HydraHead {
    enum State { Idle, Rear, Slam, Sunk };
    State st = Idle;
    float hp = 6, angle = 0, t = 0, flash = 0, hitCd = 0, slamDamage = 0;
    Vec3 slamAt;
};
struct Hydra {
    Vec3 pos;
    bool awake = false, defeated = false;
    HydraHead heads[3];
    float spitCd = 3, animTime = 0;
    int spitHead = 0;
    static constexpr float kBaseR = 3.5f, kReach = 9.f, kRear = 1.1f, kStun = 3.0f, kWakeR = 15.f, kHeadHp = 6.f,
                           kSlamCap = 3.f, kHitGap = 0.3f;  // each slam can take 3 damage: two slams per head
};

// Hailmother, the Frostfall shore boss (original design).
struct Hailmother {
    Vec3 pos;
    float yaw = 0;
    bool awake = false, defeated = false;
    float hp = 12, armour = 1, exposedT = 0, exposedDamage = 0, flash = 0, hitCd = 0, animTime = 0;
    float hailCd = 3, clawCd = 2, clawWind = -1;
    std::vector<Shard> hail;
    static constexpr float kRadius = 2.6f, kWakeR = 13.f, kExposed = 6.f, kExposeCap = 4.f, kHailFall = 1.2f;
};

// The Cinder Wyrm, the Molten Highlands boss (original design).
struct Wyrm {
    Vec3 base;  // where the neck leaves the lava
    bool awake = false, defeated = false;
    float hp = 12, heat = 1, cooledT = 0, cooledDamage = 0, flash = 0, hitCd = 0, animTime = 0, spitCd = 2;
    static constexpr float kRadius = 1.4f, kWakeR = 14.f, kCooled = 5.f, kCoolCap = 4.f, kMesaY = 11.f;
};

// The Clockwork Seneschal, the Clockspire Keep boss (original design).
struct Seneschal {
    Vec3 pos;
    float yaw = 0;
    bool awake = false, defeated = false;
    float hp = 12, overload = 0, stunT = 0, stunDamage = 0, flash = 0, hitCd = 0, animTime = 0;
    float stompCd = 2.5f, windT = -1, ringR = -1;
    static constexpr float kRadius = 1.4f, kStun = 5.f, kStunCap = 4.f;
};

// The Gloomeel, the Tidewell Sanctum boss (original design).
struct Gloomeel {
    Vec3 lair, head, from, target;
    float yaw = 0;
    bool awake = false, defeated = false, bit = false;
    int phase = 0;  // 0 lurk, 1 wind-up, 2 lunge, 3 hold, 4 retract, 5 stunned
    float phaseT = 0, lungeCd = 2.5f, hp = 12, stunT = 0, stunDamage = 0, flash = 0, hitCd = 0, animTime = 0;
    static constexpr float kReach = 10.f, kWakeR = 12.f, kWindUp = 0.7f, kStun = 5.f, kStunCap = 4.f, kHeadR = 1.0f;
};

// The Veilwing, the Skyreach Isles boss (original design).
struct Veilwing {
    Vec3 centre, pos, from, to;
    float angle = 0, yaw = 0;
    bool awake = false, defeated = false, bit = false;
    int phase = 0;  // 0 circling, 1 swoop, 2 bare and stunned, 3 rising
    float phaseT = 0, swoopCd = 3.f, hp = 12, stunT = 0, stunDamage = 0, flash = 0, hitCd = 0, animTime = 0;
    static constexpr float kRing = 9.f, kHigh = 6.f, kSwoop = 2.2f, kStun = 5.f, kStunCap = 4.f, kRadius = 1.8f;
};

// The Thornwarden, Briarhold's final boss (original design).
struct Thornwarden {
    Vec3 pos, spikeAt, eruptAt;
    float yaw = 0;
    bool awake = false, defeated = false;
    int ward = 0, layers = 3;  // ward: index into fire, water, storm, earth
    float wardT = 0, exposedT = 0, exposedDamage = 0, hp = 18, flash = 0, hitCd = 0, animTime = 0;
    float spikeCd = 2.5f, spikeT = -1, eruptT = 0, endT = -1;
    Element wardElement() const;
    static constexpr float kRadius = 2.2f, kExposed = 6.f, kExposedCap = 6.f, kWardCycle = 6.f, kSpikeWarn = 1.0f,
                           kSpikeR = 1.8f;
};

enum class Mode { Title, Playing, Paused, Wheel, Complete, Collection, Settings, Controls, Capture, BossIntro, Prologue, Credits, Files, Map };

// Capture vortex minigame (documented E3 2001 mechanic, original presentation):
// steer the lantern bubble into the vortex's heart while the creature tugs it away.
struct CaptureState {
    int enemy = -1;
    float bx = 0, by = 0;      // bubble position, vortex radius = 1
    float tugAngle = 0, tugT = 0, strength = 0.5f;
    float time = 0, hold = 0;
    static constexpr float kTimeLimit = 7.f, kHoldNeeded = 0.6f, kHeart = 0.16f, kEscape = 1.15f;
};

// A captured, tamed creature fighting alongside Fenna (GameCube-era companion concept).
struct Companion {
    Vec3 pos, vel;
    float yaw = 0, animTime = 0, attackCd = 0;
    int index = 0;  // into SaveData::thornlings
};
constexpr int kMaxCompanions = 2;
// Orders Fenna can give her companions (original reconstruction; 2001 previews describe
// creatures that "fight alongside" her but no command details are documented).
enum CompanionOrder { ORDER_FOLLOW = 0, ORDER_ATTACK, ORDER_HOLD, ORDER_COUNT };
const char* orderName(int o);
constexpr int kMaxThornlings = 6;
const char* thornlingStageName(int stage);
// Companion temperament (documented Aug 2001 concept; original tuning).
enum Temper { TEMPER_BRAVE = 0, TEMPER_AGGRESSIVE, TEMPER_TIMID, TEMPER_PASSIVE, TEMPER_COUNT };
const char* temperName(int t);
constexpr int kMaxFood = 9;
constexpr int kFoodXp = 15;

struct SaveData {
    bool unlocked[FORM_COUNT] = {true};
    std::array<CreatureProgress, FORM_COUNT> progress{};
    std::array<std::vector<bool>, REGION_COUNT> motes;  // per region
    int slots[3] = {-1, -1, -1};  // forms on the quick-swap buttons
    int food = 0;                  // glowgrubs carried in Fenna's pouch
    std::vector<int> tempers;      // per thornling: Temper
    int region = REGION_GLADE;
    bool cavernWall = false;  // Crystal Caverns side gallery opened
    bool cavernIce = false;   // Crystal Caverns north-east grotto thawed
    bool obsidianBroken = false, cavernHeartstone = false, golemDefeated = false;
    int heartstonesHome = 0;  // Heartstones the Great Tree has already celebrated
    bool ruinsWall = false;        // Mossgate Ruins: Long Wall breach smashed
    int ruinsBraziers = 0;         // bitmask of lit rune braziers (3 = all)
    bool ruinsHeartstone = false;
    bool hydraDefeated = false;
    bool frostHeartstone = false;
    bool hailDefeated = false;
    int highlandBeacons = 0;       // bitmask of lit beacon braziers in the Molten Highlands (3 = both)
    bool emberHeartstone = false;
    bool wyrmDefeated = false;
    std::array<int, REGION_COUNT> dug{};
    int keepDynamos = 0;           // Clockspire Keep: bitmask of charged dynamos (1 lift, 2 gate)
    bool gearHeartstone = false;
    bool seneschalDefeated = false;
    bool gloomeelDefeated = false;
    int skyBeacons = 0;           // Skyreach Isles: bit 0 fire, 1 storm, 2 wind (7 = Sky Stair raised)
    bool skyHeartstone = false;
    bool veilwingDefeated = false;
    bool thornwardenDefeated = false;
    bool bloomed = false;
    std::array<int, REGION_COUNT> seeds{};  // Bloom Seeds found, bitmask per realm
    int keepsakes = 0;   // villagers' lost keepsakes found (bit per region)
    int questsDone = 0;  // keepsakes returned (bit per region)  // post-game: the hub has celebrated the Thornwarden's fall
    int hints = 0;  // tutorial hints already shown (bitmask)
    int sanctumPlates = 0;         // Tidewell Sanctum: bitmask of pressed bed plates (7 = all)
    bool tideHeartstone = false;  // per region: bitmask of dig spots already dug up
    bool wallBroken = false, iceMelted = false, heartstone = false, bossDefeated = false, vineGrown = false, heartbloom = false;
    std::vector<CreatureProgress> thornlings;  // captured companions
    Vec3 pos;
    float playTime = 0;
};

class Game {
public:
    explicit Game(Settings& s);
    void init();
    void update(float dt, const InputState& in);
    void render(Rasterizer& r);

    Synth& synth() { return synth_; }
    bool quitRequested() const { return quit_; }
    Mode mode() const { return mode_; }

    // Exposed for tests / debug console
    Player& player() { return p_; }
    World& world() { return world_; }
    std::vector<Enemy>& enemies() { return enemies_; }
    void hurtPlayerForTest(float dmg) { p_.invuln = 0; hurtPlayer(dmg, p_.pos + Vec3{0, 0, 1}); }
    std::vector<Cage>& cages() { return cages_; }
    Boss& boss() { return boss_; }
    Golem& golem() { return golem_; }
    Hydra& hydra() { return hydra_; }
    Hailmother& hailmother() { return hail_; }
    Wyrm& wyrm() { return wyrm_; }
    Seneschal& seneschal() { return sene_; }
    Gloomeel& gloomeel() { return eel_; }
    Veilwing& veilwing() { return veil_; }
    Thornwarden& thornwarden() { return warden_; }
    bool bossActive() const;
    int storyCard() const { return storyCard_; }
    void startCredits(Mode back);
    bool hitThornwarden(const Vec3& pt, float radius, Element el, float dmg);
    bool hitVeilwing(const Vec3& pt, float radius, Element el, float dmg);
    bool hitGloomeel(const Vec3& pt, float radius, Element el, float dmg);
    bool hitSeneschal(const Vec3& pt, float radius, Element el, float dmg);
    Vec3 wyrmHead() const;
    bool hitWyrm(const Vec3& pt, float radius, Element el, float dmg);
    bool hitHailmother(const Vec3& pt, float radius, Element el, float dmg);
    size_t bombCount() const { return bombs_.size(); }
    static constexpr float kBombFuse = 2.f, kBombRadius = 3.2f;
    Vec3 hydraHeadPos(int i) const;
    Vec3 hydraHeadBase(int i) const;
    bool hitHydra(const Vec3& pt, float radius, Element el, float dmg);  // true if it struck a head
    std::vector<Companion>& companions() { return companions_; }
    CompanionOrder companionOrder() const { return order_; }
    void setCompanionOrder(CompanionOrder o);
    const CaptureState& capture() const { return capture_; }
    SaveData& save() { return save_; }
    void startNewGame();
    void fillSlots();                 // put newly rescued forms into empty slots
    void equipSlot(int slot, int form);
    bool feedCreature(int form);       // uses one glowgrub from the pouch
    std::vector<bool>& foodTaken() { return foodTaken_; }
    int collectionSel() const { return collectionSel_; }
    void setCollectionSel(int i) { collectionSel_ = i; }
    void enterRegion(int region, int arrival);  // arrival < 0: region spawn point
    int region() const { return region_; }
    int totalMotes() const;
    int heartstoneCount() const;
    bool hasRegionHeartstone(int region) const;
    static constexpr int kAllBraziers = 7;
    bool transformTo(Form f);
    std::string runCommand(const std::string& cmd);
    int motesCollected() const;
    bool saveToSlot(int slot) const;
    bool loadFromSlot(int slot);
    std::string savePath(int slot) const;
    // Save files: slot 0 is the autosave, 1..kSaveFiles are the player's files.
    static constexpr int kSaveFiles = 3;
    struct SlotSummary {
        bool exists = false;
        int heartstones = 0, creatures = 0, region = 0;
        float playTime = 0;
        bool cleared = false;
        long long stamp = 0;  // when it was written (ms since epoch); newest wins on Continue
    };
    SlotSummary peekSlot(int slot) const;
    int newestSlot() const;  // -1 when there is no save at all
    int activeFile() const { return activeFile_; }
    float wouldHaveTaken() const { return wouldHaveTaken_; }  // damage god mode absorbed (test probe)
    bool portalOpen(const Portal& p) const;
    bool heartstoneFoundIn(int region) const;
    bool bossBeatenIn(int region) const;  // false for regions without a boss
    // Side quests and hidden Bloom Seeds (quests.cpp).
    static constexpr int kSeedsPerRealm = 3;
    int seedsFound() const;
    int seedsTotal() const;
    int questsDone() const;
    int questsTotal() const;
    bool hasVillager(int region) const;
    const char* villagerName(int region) const;
    const std::vector<Vec3>& secretSpots() const { return secretSpots_; }  // seeds first, then the keepsake
    bool filesSaving() const { return filesSaving_; }
    std::string saveDir = ".";
    std::string assetDir = "assets";  // imported models live in <assetDir>/models
    ModelBank& models() { return models_; }
    bool consoleOpen = false;
    bool settingsDirty = false;  // frontend saves settings.ini when set
    std::vector<std::pair<std::string, std::string>> settingsRows() const;
    void adjustSetting(int row, int dir);
    std::string lastMessage() const { return message_; }
    void setMode(Mode m) {
        mode_ = m;
        if (m == Mode::Title) menuIndex_ = 0;
    }
    float messageTime() const { return messageT_; }
    void setCameraYaw(float y) { camYaw_ = y; }
    void setCameraPitch(float p) { camPitch_ = p; }
    void setCameraDistance(float d) { camDist_ = d; }
    float time() const { return time_; }

private:
    void updatePlaying(float dt, const InputState& in);
    void updatePlayer(float dt, const InputState& in);
    void updateCamera(float dt, const InputState& in);
    void updateEnemies(float dt);
    void updateProjectiles(float dt);
    void updateParticles(float dt);
    void updatePickups(float dt);
    void updatePortals(float dt);
    bool talkToNpc();
    void renderRegionProps(Rasterizer& r);
    void quakeSlam();
    void updateHailmother(float dt);
    void updateWyrm(float dt);
    void updateSeneschal(float dt);
    void renderSeneschal(Rasterizer& r);
    void updateGloomeel(float dt);
    void renderGloomeel(Rasterizer& r);
    void updateVeilwing(float dt);
    void renderVeilwing(Rasterizer& r);
    void updateThornwarden(float dt);
    void renderThornwarden(Rasterizer& r);
    Vec3 gloomeelRest() const;
    Vec3 gloomeelBody(float t) const;
    void renderWyrm(Rasterizer& r);
    void renderHailmother(Rasterizer& r);
    void freezeWaterAt(const Vec3& p);
    void updateBombs(float dt);
    void renderBombs(Rasterizer& r);
    void updateHydra(float dt);
    void renderHydra(Rasterizer& r);
    int& brazierMask(int region) {
        return region == REGION_HIGHLANDS ? save_.highlandBeacons : region == REGION_SKY ? save_.skyBeacons : save_.ruinsBraziers;
    }
    void lightSkyBeacon(int bit);
    int maxFlaps() const;
    bool digNear(const Vec3& at);  // Burrowfang digs up a nearby mound; true if it found one
    void surface();               // Burrowfang pops back out of the ground
    int boltTarget() const;       // Stormtail: the rod a Bolt Dash would snap to, or -1
    void chargeDynamo(int bit);
    void pressPlates();
    void updateKeep(float dt);
    float liftT_ = 0, liftWait_ = 0;
    int liftDir_ = 1;
    bool& wallFlag(int region) {
        return region == REGION_CAVERNS ? save_.cavernWall : region == REGION_RUINS ? save_.ruinsWall : save_.wallBroken;
    }
    void lightBraziers(const Vec3& pt, float radius);
    int tongueSnap();
    void updateBoss(float dt);
    void updateCompanions(float dt);
    void spawnCompanions();
    bool tryCapture(Enemy& e);
    void updateCapture(float dt, const InputState& in);
    void finishCapture(bool success);
    void renderCapture(Rasterizer& r);
    CaptureState capture_;
    float bossIntroT_ = 0;
    std::string introName_, introTitle_, introMsg_;
    Vec3 introPos_;
    void startBossIntro(const char* name, const char* title, const Vec3& at);
    Golem golem_;
    Hydra hydra_;
    Hailmother hail_;
    Wyrm wyrm_;
    Seneschal sene_;
    Gloomeel eel_;
    Veilwing veil_;
    Thornwarden warden_;
    int activeFile_ = 0;        // file the autosave writes to (0 = autosave only)
    bool filesSaving_ = false;  // Files menu: saving (from pause) or loading (from title)
    int filesConfirm_ = -1;     // file waiting for a second press before it is overwritten
    Mode mapReturn_ = Mode::Playing;
    std::vector<Vec3> secretSpots_;
    float stepT_ = 0;
    float wouldHaveTaken_ = 0;
    void placeSecrets();
    void updateSecrets();
    bool talkToVillager(const Npc& npc);
    void renderSecrets(Rasterizer& r);
    void renderMap(Rasterizer& r);
    void openFiles(bool saving);
    void updateFiles(const InputState& in);
    void renderFiles(Rasterizer& r);
    int storyCard_ = 0;
    float storyT_ = 0, creditsT_ = 0;
    Mode creditsReturn_ = Mode::Title;
    void updatePrologue(float dt, const InputState& in);
    void renderPrologue(Rasterizer& r);
    void updateCredits(float dt, const InputState& in);
    void renderCredits(Rasterizer& r);
    void updateHints();
    void updateGolem(float dt);
    bool hitGolem(const Vec3& p, float radius, Element el, float dmg);
    void stunGolem(const Vec3& from, float radius);
    void renderGolem(Rasterizer& r);
    void renderBossIntro(Rasterizer& r);
    void renderCollection(Rasterizer& r);
    void updateSettingsMenu(const InputState& in);
    void renderSettings(Rasterizer& r);
    int rebinding_ = -1;
    Mode settingsReturn_ = Mode::Title;
    bool hitBoss(const Vec3& p, float radius, Element el, float dmg);
    void renderBoss(Rasterizer& r);
    void playerAttack();
    void playerSpecial(float dt, bool pressed, bool held);
    void damageEnemy(Enemy& e, float dmg, Element el, const Vec3& from);
    void hurtPlayer(float dmg, const Vec3& from);
    void hitWorldAt(const Vec3& p, float radius, Element el, float dmg);
    void showMessage(const std::string& m, float secs = 3.5f);
    void burst(const Vec3& at, const Vec3& color, int count, float speed, float size, float life);
    void autosave();
    void evolveBurst();
    void updateMenus(const InputState& in);
    void updateConsole(const InputState& in);

    void renderHud(Rasterizer& r);
    void renderTitle(Rasterizer& r);
    void renderPause(Rasterizer& r);
    void renderWheel(Rasterizer& r);
    void renderConsole(Rasterizer& r);

    Settings& settings_;
    TextureBank tex_;
    ModelBank models_;
    World world_;
    Synth synth_;
    Player p_;
    std::vector<Enemy> enemies_;
    std::vector<Projectile> projectiles_;
    struct Bomb { Vec3 pos; float t = 0; };
    std::vector<Bomb> bombs_;  // Magmaback stage 2: Magma Bombs ticking on the ground
    std::vector<Particle> particles_;
    std::vector<Cage> cages_;
    Boss boss_;
    std::vector<Companion> companions_;
    CompanionOrder order_ = ORDER_FOLLOW;
    Vec3 holdPos_{};
    SaveData save_;
    Mode mode_ = Mode::Title;
    int menuIndex_ = 0;
    int wheelChoice_ = -1;
    float time_ = 0;
    std::string message_;
    float messageT_ = 0;
    // camera
    float camYaw_ = 0, camPitch_ = 0.35f, camDist_ = 7.f;
    Vec3 camPos_, camTarget_;
    int lockTarget_ = -1;
    float strafeR_ = 0;  // orbit radius held while circle-strafing a locked target
    float shake_ = 0;
    float hitStop_ = 0;  // brief freeze on a landed hit (game feel)
    float idleCamT_ = 0;
    bool quit_ = false;
    std::string consoleLine_;
    std::vector<std::string> consoleOut_;
    bool god_ = false;
    float flameSfxT_ = 0;
    float autosaveT_ = 0;
    int builtPresentation_ = -1;
    int region_ = REGION_GLADE;
    float portalCd_ = 0;
    float regionBannerT_ = 0;
    int talkLine_ = 0;
    int collectionSel_ = 0;  // selected creature row in the collection screen
    std::vector<bool> foodTaken_;
    void giveFormXp(int form, int xp);
    void applyPresentation();
};

}  // namespace k64

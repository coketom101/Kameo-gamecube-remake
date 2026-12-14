// Regions: terrain, colliders, puzzles, portals and static meshes.
// All layouts are original reconstruction content (see WORLD_DESIGN.md).
#pragma once
#include <vector>

#include "render/raster.h"
#include "render/textures.h"

namespace k64 {

enum class BoxKind : uint8_t { Solid, Ice, Cracked, Vine, Ledge, GrownVine, Obsidian, Moss, Rune, Phantom, Floe, Palisade, Lift, Gate, Crust };
// Moss: a thin climbable face that only Clingtail can grip. Rune: a sealed barrier lifted by a puzzle.
// Floe: an ice platform Frostmaw freezes onto water (added at runtime).
// Crust: cooled lava rock that only appears once a puzzle or boss is done (Highlands stair).
// Lift: a machine platform that moves (Clockspire Keep). Gate: bronze bars opened by machinery.
// Palisade: a stake wall sunk in soft soil; Burrowfang tunnels underneath it.
// Phantom: a crystal step that is only solid (and clearly visible) while Lumisprite glows nearby.
inline bool isVine(BoxKind k) { return k == BoxKind::Vine || k == BoxKind::GrownVine; }

struct Box {
    Vec3 mn, mx;
    BoxKind kind = BoxKind::Solid;
    bool alive = true;
    bool hidden = false;  // collider only (drawn by another mesh)
    float hp = 0;      // for Ice (melt) / Cracked (breakable)
    float maxHp = 0;
    int meshIndex = -1;  // dynamic mesh for destructibles
};

enum Region : int { REGION_GLADE = 0, REGION_HUB, REGION_CAVERNS, REGION_RUINS, REGION_FROSTFALL, REGION_HIGHLANDS, REGION_KEEP, REGION_SANCTUM, REGION_SKY, REGION_CITADEL, REGION_COUNT };
const char* regionName(int r);
constexpr int kNeedAllSeven = 100;  // Portal::needHeartstone: all seven realm Heartstones home
constexpr int kNeedAllEight = 101;  // ...and the Sky Heartstone too

// A waygate: walking into it moves Fenna to another region.
struct Portal {
    Vec3 pos;
    int to;                 // Region, or REGION_COUNT for a dormant (future) gate
    int arrival = 0;        // arrival index in the target region
    int needHeartstone = -1;  // region whose Heartstone must be recovered first
    float yaw = 0;          // gate orientation (for rendering)
};
// A column of rising hot air over lava. Only Pyrowing can ride it.
struct Updraft {
    Vec3 base;
    float radius = 2.f, top = 8.f;
    bool needsBeacons = false;  // dormant until the region's beacon braziers are lit
    bool wind = false;          // a cool wind column (Skyreach Isles): gliding Galecrest rides it too
    bool active = true;
};
// A copper lightning rod. Stormtail's Bolt Dash snaps from rod to rod and perches on the tip.
// Rods with a dynamo charge a machine when Stormtail perches on them.
struct Rod {
    Vec3 tip;
    int dynamo = -1;  // -1 none, else bit index in the region's dynamo mask
};
// An underwater current: pushes swimmers and divers along `push` (m/s). Abysshell barely feels it.
struct Current {
    Vec3 mn, mx, push;
};
struct Npc {
    Vec3 pos;
    float yaw = 0;
    int id = 0;
};

class World {
public:
    void build(const TextureBank& tex, Region r = REGION_GLADE);
    Region region = REGION_GLADE;
    float waterFactor(float x, float z) const;

    // Terrain height (matches rendered triangles).
    float terrainHeight(float x, float z) const;
    Vec3 terrainNormal(float x, float z) const;
    // Highest walkable surface under (x,z) at or below `y + step`.
    float groundHeight(float x, float z, float y, float radius, float step = 0.55f, int* boxIndex = nullptr) const;
    bool inWater(float x, float z) const;
    float waterLevel() const { return waterLevel_; }
    float half() const { return half_; }

    // Push a vertical cylinder out of solid boxes. Returns index of last box touched or -1.
    int resolveCylinder(Vec3& feet, float radius, float height, float step = 0.55f) const;
    // Ray march for camera collision; returns safe distance along dir.
    float cameraRay(const Vec3& from, const Vec3& dir, float maxDist) const;

    std::vector<Box> boxes;
    std::vector<Vec3> treeSpots;
    std::vector<Vec3> motes;          // collectible positions
    std::vector<Vec3> enemySpawns;
    Vec3 playerSpawn;
    Vec3 cageStonehorn, cageEmberclaw, cageTidefin, heartstone, bossPos;
    Vec3 cageThornroot, cageGalecrest, seedSocket, heartbloom;
    Vec3 cageMagmaback, cageClingtail, cageSpringhop, golemPos;
    std::vector<Vec3> braziers;
    std::vector<Updraft> updrafts;
    bool lava = false;  // the "water" here is molten rock
    bool cloudSea = false;  // the "water" here is a sea of cloud far below the isles
    float pitY = -1e9f;      // falling below this returns Fenna to her last safe footing
    std::vector<Vec3> vanes;  // Skyreach wind vanes: a gust of Air spins them
    bool burrowing = false;  // set each frame: Burrowfang is underground, so Palisades don't block it
    std::vector<Vec3> digSpots;  // soft mounds Burrowfang can dig up
    std::vector<Rod> rods;
    std::vector<Current> currents;
    std::vector<Vec3> plates;     // heavy pressure plates on a lake bed (only Abysshell's weight presses them)
    float bedDepth = 0;           // how far the lake bed drops below the water (for the deep sanctum basin)
    int liftBox = -1;            // index of the Lift box, if any
    float liftLow = 0, liftHigh = 0;  // its top height at rest and fully raised
    bool revealPhantoms = false;  // set each frame: Lumisprite's glow makes Phantom boxes solid  // Mossgate Ruins: rune braziers Emberclaw must light
    std::vector<Vec3> food;          // glowgrub spots (respawn on each visit)
    std::vector<std::pair<Vec3, int>> cageSpots;  // position, Form
    std::vector<Portal> portals;
    std::vector<std::pair<Vec3, float>> arrivals;  // position, yaw
    std::vector<Npc> npcs;
    std::vector<Vec3> pedestals;   // hub Heartstone pedestals
    std::vector<Vec3> crystals;    // glowing crystal clusters (caverns)
    bool hasBoss = false, hasHeartstone = false, hasHeartbloom = false;
    Vec3 skyTop{0.28f, 0.48f, 0.88f}, horizon{0.78f, 0.86f, 0.95f};
    float fogNear = 45, fogFar = 140;
    bool underground = false;
    float treeVigor = 0;  // 0..1, how awake the Great Tree is (Heartstones returned)

    void render(Rasterizer& r, const TextureBank& tex, float time) const;       // opaque + cutout
    void renderWater(Rasterizer& r, const TextureBank& tex, float time) const;  // translucent, draw last

private:
    void buildTerrain();
    void buildDecor(const TextureBank& tex);
    void buildGlade();
    void buildHub();
    void buildCaverns();
    void buildRuins();
    void buildFrostfall();
    void buildHighlands();
    void buildKeep();
    void buildSanctum();
    void buildSky();
    void buildCitadel();
    void buildBoxMeshes();
    void gladeSpots();
    void addGate(const Vec3& pos, float yaw, int to, int arrival, int needHeartstone);
    Vec3 sun_, sunCol_, amb_;
    float rawHeight(float x, float z) const;
    void addRockBox(const Vec3& mn, const Vec3& mx, BoxKind kind = BoxKind::Solid);

    int n_ = 48;             // cells per side
    float half_ = 72.f;      // world spans [-half, half]
    float cell_ = 3.f;
    std::vector<float> h_;   // (n+1)^2 grid
    float waterLevel_ = 0.f;

    Mesh terrainGrass_, terrainPath_, terrainSand_;
    Mesh rocks_, trunks_, canopies_, water_, mountains_, vines_, moss_, ledges_, grassTufts_, crystalMesh_, bigTree_, bigCanopy_;
    float waterX0_ = 20, waterX1_ = 64, waterZ0_ = -14, waterZ1_ = 34;
    std::vector<Mesh> destructibleMeshes_;
};

}  // namespace k64

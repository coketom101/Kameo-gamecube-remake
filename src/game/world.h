// The Whisperwood Glade test level: terrain, colliders, puzzles and static meshes.
#pragma once
#include <vector>

#include "render/raster.h"
#include "render/textures.h"

namespace k64 {

enum class BoxKind : uint8_t { Solid, Ice, Cracked, Vine, Ledge, GrownVine };
inline bool isVine(BoxKind k) { return k == BoxKind::Vine || k == BoxKind::GrownVine; }

struct Box {
    Vec3 mn, mx;
    BoxKind kind = BoxKind::Solid;
    bool alive = true;
    float hp = 0;      // for Ice (melt) / Cracked (breakable)
    float maxHp = 0;
    int meshIndex = -1;  // dynamic mesh for destructibles
};

struct Spawn {
    Vec3 pos;
    int kind;  // depends on list
};

class World {
public:
    void build(const TextureBank& tex);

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

    void render(Rasterizer& r, const TextureBank& tex, float time) const;       // opaque + cutout
    void renderWater(Rasterizer& r, const TextureBank& tex, float time) const;  // translucent, draw last

private:
    void buildTerrain();
    void buildDecor(const TextureBank& tex);
    float rawHeight(float x, float z) const;
    void addRockBox(const Vec3& mn, const Vec3& mx, BoxKind kind = BoxKind::Solid);

    int n_ = 48;             // cells per side
    float half_ = 72.f;      // world spans [-half, half]
    float cell_ = 3.f;
    std::vector<float> h_;   // (n+1)^2 grid
    float waterLevel_ = 0.f;

    Mesh terrainGrass_, terrainPath_, terrainSand_;
    Mesh rocks_, trunks_, canopies_, water_, mountains_, vines_, ledges_, grassTufts_;
    std::vector<Mesh> destructibleMeshes_;
};

}  // namespace k64

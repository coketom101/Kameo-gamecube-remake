// Hierarchical low-poly character models built from primitives, with procedural
// animation. All designs are original placeholder art for the reconstruction.
#pragma once
#include <vector>

#include "render/raster.h"
#include "render/textures.h"

namespace k64 {

enum ModelId { MDL_FENNA, MDL_STONEHORN, MDL_EMBERCLAW, MDL_TIDEFIN, MDL_BRAMBLE, MDL_CAGE, MDL_MOTE, MDL_HEARTSTONE, MDL_THORNROOT, MDL_GALECREST, MDL_MAGMABACK, MDL_COUNT };

enum class AnimMode { Ground, Air, Glide, Swim, Climb, Dodge, Charge, Hurt };

struct AnimState {
    float time = 0;       // running clock (seconds)
    float speed01 = 0;    // 0 idle .. 1 full run
    AnimMode mode = AnimMode::Ground;
    float attackT = -1;   // 0..1 while a basic attack plays, else <0
    float specialT = -1;  // 0..1 while a special plays
    int stage = 0;        // evolution stage 0..2
    float flash = 0;      // hurt / transform flash 0..1
};

struct Part {
    Mesh mesh;
    Vec3 pivot;  // relative to parent pivot
    int parent = -1;
    int minStage = 0;  // only drawn at or above this evolution stage
};

struct Model {
    std::vector<Part> parts;
};

class ModelBank {
public:
    void build();
    void draw(Rasterizer& r, const TextureBank& tex, ModelId id, const Mat4& root, const AnimState& a,
              const Vec3& tint = {1, 1, 1}) const;

private:
    Model models_[MDL_COUNT];
};

}  // namespace k64

// Hierarchical low-poly character models built from primitives, with procedural
// animation. All designs are original placeholder art for the reconstruction.
#pragma once
#include <memory>
#include <string>
#include <unordered_map>
#include <vector>

#include "render/raster.h"
#include "render/modelimport.h"
#include "render/textures.h"

namespace k64 {

enum ModelId { MDL_FENNA, MDL_STONEHORN, MDL_EMBERCLAW, MDL_TIDEFIN, MDL_BRAMBLE, MDL_CAGE, MDL_MOTE, MDL_HEARTSTONE, MDL_THORNROOT, MDL_GALECREST, MDL_MAGMABACK, MDL_CLINGTAIL, MDL_SPRINGHOP, MDL_LUMISPRITE, MDL_FROSTMAW, MDL_PYROWING, MDL_BURROWFANG, MDL_STORMTAIL, MDL_ABYSSHELL, MDL_COUNT };

inline bool isCreatureModel(ModelId id) {
    return id == MDL_STONEHORN || id == MDL_EMBERCLAW || id == MDL_TIDEFIN || id == MDL_THORNROOT ||
           id == MDL_GALECREST || id == MDL_MAGMABACK || id == MDL_CLINGTAIL || id == MDL_SPRINGHOP ||
           id == MDL_LUMISPRITE || id == MDL_FROSTMAW || id == MDL_PYROWING || id == MDL_BURROWFANG || id == MDL_STORMTAIL || id == MDL_ABYSSHELL;
}

enum class AnimMode { Ground, Air, Glide, Swim, Climb, Dodge, Charge, Hurt };

struct AnimState {
    float time = 0;       // running clock (seconds)
    float speed01 = 0;    // 0 idle .. 1 full run
    AnimMode mode = AnimMode::Ground;
    float attackT = -1;   // 0..1 while a basic attack plays, else <0
    float specialT = -1;  // 0..1 while a special plays
    int stage = 0;        // evolution stage 0..2
    float flash = 0;      // hurt / transform flash 0..1
    float alpha = 1;      // < 1 draws the model see-through (morph shell)
    const void* owner = nullptr;  // set for long-lived characters: imported models cross-fade between clips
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

    // Imported art: assets/models/<name>.glb|.gltf|.obj replaces the built-in model
    // with that name (see MODELING_GUIDE.md). Returns the number of models loaded.
    int loadOverrides(const std::string& dir);
    bool hasOverride(ModelId id) const { return bool(overrides_[id]); }
    static const char* fileName(ModelId id);
    std::vector<std::string> overrideLog;  // one line per file tried

private:
    Model models_[MDL_COUNT];
    std::shared_ptr<ImportedModel> overrides_[MDL_COUNT];
    void drawImported(Rasterizer& r, ModelId id, const Mat4& root, const AnimState& a, const Vec3& tint) const;
    struct BlendTrack {
        ModelId model = MDL_COUNT;
        int clip = -1, fromClip = -1;
        float lastT = 0, fromT = 0, switchAt = -1e9f, lastSeen = 0;
    };
    mutable std::unordered_map<const void*, BlendTrack> tracks_;

public:
    static constexpr float kBlendTime = 0.12f;  // seconds to cross-fade between clips
};

}  // namespace k64

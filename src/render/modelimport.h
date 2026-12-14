// Model import pipeline: glTF 2.0 (.gltf/.glb) with textures, node hierarchy,
// skinning and animation clips, plus Wavefront OBJ (+MTL) for static props.
//
// Imported models are posed and skinned on the CPU and handed to the software
// rasterizer as ordinary meshes, so they get the same fog, lighting, filtering
// and dithering as the built-in art. See MODELING_GUIDE.md for how to author
// models in Blender within the project's GameCube-era budgets.
#pragma once
#include <string>
#include <vector>

#include "render/raster.h"

namespace k64 {

struct Quat {
    float x = 0, y = 0, z = 0, w = 1;
};
Quat slerp(const Quat& a, const Quat& b, float t);
Mat4 composeTRS(const Vec3& t, const Quat& r, const Vec3& s);

struct ImportVertex {
    Vec3 p, n;
    Vec3 c{1, 1, 1};
    float u = 0, v = 0;
    uint16_t j[4] = {0, 0, 0, 0};  // indices into ImportedModel::joints
    float w[4] = {0, 0, 0, 0};
};

struct ImportPrim {
    std::vector<ImportVertex> verts;
    std::vector<uint32_t> idx;
    int texture = -1;  // into ImportedModel::textures
    Vec3 baseColor{1, 1, 1};
    float alpha = 1;
    bool alphaBlend = false, alphaMask = false, doubleSided = false;
    bool skinned = false;
    int node = -1;      // owning node (static prims follow it)
    int minStage = 0;   // evolution stage gate, from a "_stage1"/"_stage2" name suffix
    bool emissive = false;  // drawn full-bright: material named "*glow*" or with an emissive factor
};

struct ImportNode {
    std::string name;
    int parent = -1;
    Vec3 t;
    Quat r;
    Vec3 s{1, 1, 1};
};

struct AnimChannel {
    int node = -1;
    int path = 0;    // 0 translation, 1 rotation, 2 scale
    bool step = false;
    std::vector<float> times;
    std::vector<float> values;  // 3 (T/S) or 4 (R) floats per key
};

struct AnimClip {
    std::string name;
    float duration = 0;
    std::vector<AnimChannel> channels;
};

struct ImportOptions {
    int maxTextureSize = 256;  // textures are resampled to a power of two no larger than this
    float scale = 1.f;         // uniform scale applied at the root
    bool faceMinusZ = true;    // glTF/Blender fronts face +Z; the game's forward is -Z
};

class ImportedModel {
public:
    std::string source;
    std::vector<ImportNode> nodes;
    std::vector<ImportPrim> prims;
    std::vector<Texture> textures;
    std::vector<int> sourceTextureSize;  // largest side of each texture before resampling
    std::vector<int> joints;          // node index per joint
    std::vector<Mat4> inverseBind;    // per joint
    std::vector<AnimClip> clips;
    Mat4 rootFix = Mat4::identity();  // from ImportOptions (scale, facing)
    Vec3 boundsMin, boundsMax;        // bind pose, after rootFix

    int triangleCount() const;
    int findClip(const std::string& name) const;  // case-insensitive, -1 if missing
    // Global node matrices for clip `clip` at time `t` (looped). clip < 0 = bind pose.
    void pose(int clip, float t, std::vector<Mat4>& nodeGlobal) const;
    // Local node transforms for a clip (clip < 0 = bind pose).
    void sampleLocal(int clip, float t, std::vector<Vec3>& T, std::vector<Quat>& R, std::vector<Vec3>& S) const;
    void composeGlobal(const std::vector<Vec3>& T, const std::vector<Quat>& R, const std::vector<Vec3>& S,
                       std::vector<Mat4>& nodeGlobal) const;
    // Skin/transform every primitive into model space (rootFix applied).
    void buildMeshes(const std::vector<Mat4>& nodeGlobal, int stage, std::vector<Mesh>& out) const;
    // Pose, skin and draw. `base` supplies tint/lighting flags; model/texture/blend are set per primitive.
    void draw(Rasterizer& r, const Mat4& root, int clip, float t, int stage, const DrawParams& base) const;
    // Cross-fade: pose `fromClip` at `fromT` blended into `clip` at `t` with weight w (0 = all from, 1 = all to).
    void poseBlend(int fromClip, float fromT, int clip, float t, float w, std::vector<Mat4>& nodeGlobal) const;
    void drawBlend(Rasterizer& r, const Mat4& root, int fromClip, float fromT, int clip, float t, float w, int stage,
                   const DrawParams& base) const;
};

// Loads .gltf, .glb or .obj by extension. On failure returns false and fills `err`.
bool loadModel(const std::string& path, ImportedModel& out, std::string* err = nullptr, const ImportOptions& opt = {});

// Project budgets for GameCube-era style assets (see MODELING_GUIDE.md).
struct ModelBudget {
    int maxTriangles = 4000;
    int maxTextureSize = 256;
    int maxTextures = 4;
    int maxJoints = 48;
};
ModelBudget budgetFor(const std::string& kind);  // "hero", "creature", "enemy", "prop", "boss"
// Human-readable warnings; empty when the model is within budget.
std::vector<std::string> checkBudget(const ImportedModel& m, const ModelBudget& b);

}  // namespace k64

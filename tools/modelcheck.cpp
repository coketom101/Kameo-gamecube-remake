// k64_modelcheck: inspect an imported model before putting it in the game.
//
//   k64_modelcheck <model.glb|.gltf|.obj> [--kind hero|creature|enemy|prop|boss]
//                  [--out preview.bmp] [--clip name] [--time seconds]
//
// Prints triangle/texture/joint/clip stats, checks the GameCube-era budget for
// the given kind and renders a four-view preview (front, side, back, 3/4) with the
// game's own renderer. Exit code 1 if the file cannot be loaded, 2 if over budget.
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>

#include "render/font.h"
#include "render/modelimport.h"
#include "render/raster.h"

using namespace k64;

int main(int argc, char** argv) {
    if (argc < 2) {
        std::printf("usage: k64_modelcheck <model.glb|.gltf|.obj> [--kind creature] [--out preview.bmp] [--clip idle] [--time 0.5]\n");
        return 1;
    }
    std::string path = argv[1], kind = "creature", out = "preview.bmp", clipName;
    float time = 0.5f;
    for (int i = 2; i + 1 < argc; i += 2) {
        if (!std::strcmp(argv[i], "--kind")) kind = argv[i + 1];
        else if (!std::strcmp(argv[i], "--out")) out = argv[i + 1];
        else if (!std::strcmp(argv[i], "--clip")) clipName = argv[i + 1];
        else if (!std::strcmp(argv[i], "--time")) time = float(std::atof(argv[i + 1]));
    }
    ImportedModel m;
    std::string err;
    if (!loadModel(path, m, &err)) {
        std::printf("ERROR: %s: %s\n", path.c_str(), err.c_str());
        return 1;
    }
    std::printf("%s\n", path.c_str());
    std::printf("  triangles : %d\n", m.triangleCount());
    std::printf("  materials : %zu primitive(s)\n", m.prims.size());
    for (size_t i = 0; i < m.textures.size(); ++i)
        std::printf("  texture %zu : %dx%d in game (source %d px)\n", i, m.textures[i].w, m.textures[i].h, m.sourceTextureSize[i]);
    std::printf("  joints    : %zu\n", m.joints.size());
    std::printf("  size      : %.2f x %.2f x %.2f m (feet at y = %.2f)\n", m.boundsMax.x - m.boundsMin.x,
                m.boundsMax.y - m.boundsMin.y, m.boundsMax.z - m.boundsMin.z, m.boundsMin.y);
    std::printf("  clips     :");
    for (const auto& c : m.clips) std::printf(" %s(%.2fs)", c.name.c_str(), c.duration);
    std::printf("%s\n", m.clips.empty() ? " none (static)" : "");
    int stages = 0;
    for (const auto& p : m.prims) stages = std::max(stages, p.minStage);
    if (stages) std::printf("  evolution : parts for stage 1%s\n", stages > 1 ? " and 2" : "");

    ModelBudget b = budgetFor(kind);
    auto warn = checkBudget(m, b);
    std::printf("  budget (%s): %d tris, %d textures <= %d px, %d joints\n", kind.c_str(), b.maxTriangles, b.maxTextures,
                b.maxTextureSize, b.maxJoints);
    if (warn.empty()) std::printf("  OK: within budget\n");
    for (const auto& w : warn) std::printf("  OVER: %s\n", w.c_str());
    if (m.boundsMin.y < -0.05f || m.boundsMin.y > 0.05f)
        std::printf("  NOTE: feet are not at y = 0; move the origin to the ground point between the feet\n");

    int clip = clipName.empty() ? (m.findClip("idle") >= 0 ? m.findClip("idle") : (m.clips.empty() ? -1 : 0))
                                : m.findClip(clipName);
    if (!clipName.empty() && clip < 0) std::printf("  NOTE: clip '%s' not found, showing bind pose\n", clipName.c_str());

    // Four-view preview, GameCube-era look (bilinear, 640x480).
    Rasterizer r;
    r.resize(640, 480);
    r.filter = TexFilter::Bilinear;
    r.clearSky({0.25f, 0.3f, 0.45f}, {0.6f, 0.65f, 0.75f}, {0.3f, 0.3f, 0.35f});
    r.fogNear = 100;
    r.fogFar = 200;
    Vec3 c = (m.boundsMin + m.boundsMax) * 0.5f;
    float radius = std::max(0.5f, length(m.boundsMax - m.boundsMin) * 0.5f);
    const float yaws[4] = {0.f, kPi / 2, kPi, kPi / 4};  // camera behind -Z looks at the model's front
    const char* labels[4] = {"FRONT", "SIDE", "BACK", "3/4"};
    Rasterizer view;
    for (int i = 0; i < 4; ++i) {
        view.resize(320, 240);
        view.filter = TexFilter::Bilinear;
        view.clearSky({0.25f, 0.3f, 0.45f}, {0.6f, 0.65f, 0.75f}, {0.3f, 0.3f, 0.35f});
        view.fogNear = 100;
        view.fogFar = 200;
        view.proj = Mat4::perspective(0.9f, 320.f / 240.f, 0.05f, 100.f);
        float d = radius * 2.6f;
        Vec3 eye = c + Vec3{-std::sin(yaws[i]) * d, radius * 0.4f, -std::cos(yaws[i]) * d};
        view.eye = eye;
        view.view = Mat4::lookAt(eye, c, {0, 1, 0});
        DrawParams dp;
        dp.dynamicLight = true;
        m.draw(view, Mat4::identity(), clip, time, 2, dp);
        drawText(view, 6, 6, labels[i], {1, 0.85f, 0.35f}, 1);
        // copy into the quadrant
        int ox = (i % 2) * 320, oy = (i / 2) * 240;
        const std::vector<float>& px = view.colorBuffer();
        for (int y = 0; y < 240; ++y)
            for (int x = 0; x < 320; ++x) {
                const float* p = &px[(size_t(y) * 320 + x) * 3];
                r.putPixel(ox + x, oy + y, {p[0], p[1], p[2]});
            }
    }
    if (!r.saveBMP(out, false)) std::printf("  could not write %s\n", out.c_str());
    else std::printf("  preview   : %s\n", out.c_str());
    return warn.empty() ? 0 : 2;
}

// N64-style software rasterizer.
//
// The renderer deliberately imitates the look of the Nintendo 64 RDP rather than
// emulating it: low internal resolution, perspective-correct textures with the
// characteristic 3-point bilinear filter, Gouraud vertex colour, linear distance
// fog, a 16-bit (RGB555) framebuffer with ordered dithering, and optional CRT
// output. It is written from scratch; no N64 code or data is used.
#pragma once
#include <cstdint>
#include <string>
#include <vector>

#include "core/math.h"

namespace k64 {

struct Texture {
    int w = 0, h = 0;
    std::vector<float> rgba;  // w*h*4, 0..1
    Vec3 texel(int x, int y, float* a = nullptr) const {
        x &= (w - 1);
        y &= (h - 1);
        const float* p = &rgba[(size_t(y) * w + x) * 4];
        if (a) *a = p[3];
        return {p[0], p[1], p[2]};
    }
};

struct Vertex {
    Vec3 p;
    Vec3 n{0, 1, 0};
    Vec3 c{1, 1, 1};
    float a = 1;
    float u = 0, v = 0;
};

struct Mesh {
    std::vector<Vertex> verts;
    std::vector<uint32_t> idx;
    void clear() { verts.clear(); idx.clear(); }
    uint32_t base() const { return uint32_t(verts.size()); }
};

enum class Blend : uint8_t { Opaque, Alpha, Additive };

struct DrawParams {
    Mat4 model = Mat4::identity();
    const Texture* tex = nullptr;
    Blend blend = Blend::Opaque;
    bool alphaTest = false;
    bool depthWrite = true;
    bool depthTest = true;
    bool cull = true;
    bool dynamicLight = false;  // light vertices with sun at draw time (characters)
    bool fog = true;
    Vec3 tint{1, 1, 1};
    float alpha = 1;
    float uOffset = 0, vOffset = 0;
};

enum class TexFilter : uint8_t { Nearest, ThreePoint, Bilinear };

class Rasterizer {
public:
    void resize(int w, int h);
    int width() const { return w_; }
    int height() const { return h_; }

    // Scene state
    Mat4 view = Mat4::identity();
    Mat4 proj = Mat4::identity();
    Vec3 eye;
    Vec3 fogColor{0.6f, 0.7f, 0.8f};
    float fogNear = 30, fogFar = 90;
    Vec3 sunDir = normalize(Vec3{0.4f, 0.8f, 0.3f});
    Vec3 sunColor{0.85f, 0.8f, 0.7f};
    Vec3 ambient{0.45f, 0.45f, 0.55f};
    // Character lighting (dynamicLight draws). GameCube-era style: wrapped sun, sky/ground
    // ambient and a soft rim light that outlines characters against the scene. 0 = plain Lambert.
    float lightWrap = 0;    // 0..1: how far the sun wraps round the dark side
    float rimStrength = 0;  // 0..1
    Vec3 rimColor{0.95f, 0.95f, 1.0f};
    TexFilter filter = TexFilter::ThreePoint;

    void clearSky(const Vec3& top, const Vec3& horizon, const Vec3& below);
    void clearDepth();
    void draw(const Mesh& mesh, const DrawParams& p);
    void billboard(const Vec3& pos, float size, const Vec3& color, float alpha, Blend blend,
                   const Texture* tex = nullptr);

    // 2D (screen-space, no depth)
    void fillRect(int x, int y, int w, int h, const Vec3& c, float alpha = 1);
    void putPixel(int x, int y, const Vec3& c, float alpha = 1);

    // GameCube-era style glow: bright-pass, blur at quarter resolution, add back.
    void applyBloom(float threshold = 0.72f, float strength = 0.55f);

    // Post-processing into a packed 0xAARRGGBB buffer
    void present(std::vector<uint32_t>& out, bool dither16) const;
    // Integer-scaled CRT imitation (scanlines + aperture mask)
    void presentCRT(std::vector<uint32_t>& out, int scale, bool dither16) const;

    // Stats
    int trianglesDrawn = 0;
    int pixelsShaded = 0;

    const std::vector<float>& colorBuffer() const { return color_; }
    bool saveBMP(const std::string& path, bool dither16) const;

private:
    struct CV {  // clip-space vertex
        Vec4 c;
        float r, g, b, a, u, v;
    };
    void rasterTri(const CV& a, const CV& b, const CV& c, const DrawParams& p);
    void clipAndRaster(const CV* tri, const DrawParams& p);
    Vec3 sample(const Texture& t, float u, float v, float* alpha) const;

    int w_ = 0, h_ = 0;
    std::vector<float> color_;  // rgb floats
    std::vector<float> depth_;  // view-space w
    Mat4 vp_;
};

}  // namespace k64

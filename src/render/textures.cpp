#include "render/textures.h"

#include <functional>

namespace k64 {
namespace {

// Tileable value noise on an n x n lattice.
struct Noise {
    int n;
    std::vector<float> v;
    Noise(int n_, uint32_t seed) : n(n_), v(size_t(n_) * n_) {
        Rng r(seed);
        for (auto& x : v) x = r.unit();
    }
    float at(int x, int y) const { return v[size_t(((y % n) + n) % n) * n + ((x % n) + n) % n]; }
    float sample(float x, float y) const {
        int ix = int(std::floor(x)), iy = int(std::floor(y));
        float fx = x - ix, fy = y - iy;
        fx = fx * fx * (3 - 2 * fx);
        fy = fy * fy * (3 - 2 * fy);
        return lerp(lerp(at(ix, iy), at(ix + 1, iy), fx), lerp(at(ix, iy + 1), at(ix + 1, iy + 1), fx), fy);
    }
};

// Fractal noise in [0,1], tileable over the texture size.
float fbm(const Noise& n, float u, float v, int octaves) {
    float sum = 0, amp = 0.5f, freq = 1, norm = 0;
    for (int o = 0; o < octaves; ++o) {
        sum += amp * n.sample(u * n.n * freq, v * n.n * freq);
        norm += amp;
        amp *= 0.5f;
        freq *= 2;
    }
    return sum / norm;
}

int gScale = 1;
Texture make(int size, const std::function<void(float u, float v, int x, int y, float* out)>& fn) {
    Texture t;
    t.w = t.h = size;
    t.rgba.resize(size_t(size) * size * 4);
    for (int y = 0; y < size; ++y)
        for (int x = 0; x < size; ++x) {
            float* o = &t.rgba[(size_t(y) * size + x) * 4];
            o[3] = 1;
            // x/y are given in base (N64-budget) texel units so painted features keep their layout
            fn((x + 0.5f) / size, (y + 0.5f) / size, x / gScale, y / gScale, o);
        }
    return t;
}

void set(float* o, const Vec3& c) { o[0] = c.x; o[1] = c.y; o[2] = c.z; }

}  // namespace

void TextureBank::generate(int sc) {
    gScale = sc;
    Noise n8(8, 11), n4(4, 23), n16(16, 37), n8b(8, 41);

    tex_[TEX_GRASS] = make(32 * sc, [&](float u, float v, int x, int y, float* o) {
        float f = fbm(n8, u, v, 3);
        Vec3 c = lerp(Vec3{0.30f, 0.55f, 0.18f}, Vec3{0.52f, 0.78f, 0.28f}, f);
        // painted blade strokes
        if (((x * 7 + y * 3) % 11) == 0) c = c * 1.15f;
        if (((x * 5 + y * 13) % 17) == 0) c = c * 0.8f;
        set(o, c);
    });
    tex_[TEX_PATH] = make(32 * sc, [&](float u, float v, int, int, float* o) {
        float f = fbm(n8b, u, v, 3);
        Vec3 c = lerp(Vec3{0.55f, 0.42f, 0.26f}, Vec3{0.78f, 0.64f, 0.42f}, f);
        if (n16.sample(u * 16, v * 16) > 0.82f) c = Vec3{0.62f, 0.6f, 0.55f};  // pebbles
        set(o, c);
    });
    tex_[TEX_BARK] = make(32 * sc, [&](float u, float v, int, int, float* o) {
        float stripe = std::sin(u * 2 * kPi * 4 + fbm(n4, u, v, 2) * 5);
        float f = 0.5f + 0.5f * stripe;
        set(o, lerp(Vec3{0.30f, 0.19f, 0.11f}, Vec3{0.55f, 0.38f, 0.22f}, f));
    });
    tex_[TEX_LEAVES] = make(32 * sc, [&](float u, float v, int, int, float* o) {
        float f = fbm(n8, u * 1.0f, v * 1.0f, 3);
        Vec3 c = lerp(Vec3{0.12f, 0.38f, 0.14f}, Vec3{0.38f, 0.70f, 0.22f}, f);
        set(o, c);
        // leaf clusters cut out with alpha (alpha-tested at draw time)
        float hole = n16.sample(u * 16, v * 16);
        o[3] = hole > 0.78f ? 0.f : 1.f;
    });
    tex_[TEX_STONE] = make(32 * sc, [&](float u, float v, int x, int y, float* o) {
        float f = fbm(n8b, u, v, 4);
        Vec3 c = lerp(Vec3{0.42f, 0.42f, 0.48f}, Vec3{0.70f, 0.68f, 0.66f}, f);
        // block seams
        bool seam = (y % 16 == 0) || ((x + ((y / 16) % 2) * 8) % 16 == 0);
        if (seam) c = c * 0.6f;
        set(o, c);
    });
    tex_[TEX_CRACKED] = make(32 * sc, [&](float u, float v, int x, int y, float* o) {
        float f = fbm(n8b, u, v, 4);
        Vec3 c = lerp(Vec3{0.50f, 0.44f, 0.40f}, Vec3{0.74f, 0.66f, 0.58f}, f);
        // jagged crack lines
        float cx = 16 + 6 * std::sin(v * 9.0f) + 3 * std::sin(v * 23.0f);
        if (std::fabs(x - cx) < 1.0f) c = Vec3{0.15f, 0.1f, 0.08f};
        float cy = 10 + 4 * std::sin(u * 11.0f);
        if (std::fabs(y - cy) < 0.8f && x > 8) c = Vec3{0.18f, 0.12f, 0.1f};
        set(o, c);
    });
    tex_[TEX_ICE] = make(32 * sc, [&](float u, float v, int x, int y, float* o) {
        float f = fbm(n4, u, v, 3);
        Vec3 c = lerp(Vec3{0.55f, 0.78f, 0.95f}, Vec3{0.92f, 0.98f, 1.0f}, f);
        if (((x + y) % 13) == 0) c = Vec3{1, 1, 1};
        set(o, c);
        o[3] = 0.85f;
    });
    tex_[TEX_LAVA] = make(32 * sc, [&](float u, float v, int, int, float* o) {
        // molten rock: bright cracks between slowly cooling crust plates
        float f = fbm(n8, u * 1.3f, v * 1.3f, 3);
        float vein = 1.f - std::fabs(std::sin((u * 0.7f + v) * 2 * kPi * 2 + f * 7));
        Vec3 crust = lerp(Vec3{0.35f, 0.07f, 0.03f}, Vec3{0.75f, 0.2f, 0.05f}, f);
        Vec3 c = lerp(crust, Vec3{1.0f, 0.78f, 0.3f}, vein * vein * vein);
        set(o, c);
    });
    tex_[TEX_WATER] = make(32 * sc, [&](float u, float v, int, int, float* o) {
        float f = fbm(n8, u, v, 3);
        float ripple = 0.5f + 0.5f * std::sin((u + v) * 2 * kPi * 3 + f * 6);
        Vec3 c = lerp(Vec3{0.12f, 0.35f, 0.62f}, Vec3{0.45f, 0.75f, 0.92f}, ripple * 0.7f + f * 0.3f);
        set(o, c);
        o[3] = 0.7f;
    });
    tex_[TEX_THORN] = make(32 * sc, [&](float u, float v, int x, int y, float* o) {
        float f = fbm(n4, u, v, 2);
        Vec3 c = lerp(Vec3{0.25f, 0.12f, 0.20f}, Vec3{0.50f, 0.25f, 0.35f}, f);
        if ((x + y * 3) % 9 == 0) c = Vec3{0.85f, 0.8f, 0.6f};  // thorn tips
        set(o, c);
    });
    tex_[TEX_SPARK] = make(16 * sc, [&](float u, float v, int, int, float* o) {
        float dx = u - 0.5f, dy = v - 0.5f;
        float d = std::sqrt(dx * dx + dy * dy) * 2;
        float a = saturate(1 - d);
        a = a * a;
        float star = saturate(1 - std::fabs(dx) * 12) + saturate(1 - std::fabs(dy) * 12);
        a = saturate(a + star * saturate(1 - d) * 0.6f);
        set(o, {1, 1, 1});
        o[3] = a;
    });
    tex_[TEX_CLOUD] = make(32 * sc, [&](float u, float v, int, int, float* o) {
        float dx = u - 0.5f, dy = v - 0.5f;
        float d = std::sqrt(dx * dx + dy * dy * 2.5f) * 2;
        float f = fbm(n8, u, v, 3);
        set(o, {1, 1, 1});
        o[3] = saturate((1 - d) * 1.6f * (0.6f + f * 0.6f));
    });
    tex_[TEX_MOSS] = make(32 * sc, [&](float u, float v, int, int, float* o) {
        float f = fbm(n8, u, v, 4);
        set(o, lerp(Vec3{0.25f, 0.35f, 0.2f}, Vec3{0.45f, 0.6f, 0.3f}, f));
    });
    tex_[TEX_CRYSTAL] = make(32 * sc, [&](float u, float v, int, int, float* o) {
        float f = std::fabs(std::sin((u * 3 + v * 5) * kPi));
        set(o, lerp(Vec3{0.5f, 0.6f, 1.0f}, Vec3{1, 0.9f, 1}, f));
    });
    tex_[TEX_VINE] = make(32 * sc, [&](float u, float v, int x, int, float* o) {
        float f = fbm(n8b, u, v, 2);
        Vec3 c = lerp(Vec3{0.15f, 0.40f, 0.12f}, Vec3{0.35f, 0.65f, 0.2f}, f);
        bool stem = std::fabs(x - 8 - 3 * std::sin(v * 12)) < 1.5f || std::fabs(x - 24 - 3 * std::cos(v * 10)) < 1.5f;
        float leaf = n16.sample(u * 16, v * 16);
        set(o, c);
        o[3] = (stem || leaf > 0.6f) ? 1.f : 0.f;
    });
}

}  // namespace k64

#include "render/raster.h"

#include <cstdio>
#include <cstring>

namespace k64 {

void Rasterizer::resize(int w, int h) {
    w_ = w;
    h_ = h;
    color_.assign(size_t(w) * h * 3, 0.f);
    depth_.assign(size_t(w) * h, 1e30f);
}

void Rasterizer::clearDepth() { std::fill(depth_.begin(), depth_.end(), 1e30f); }

void Rasterizer::clearSky(const Vec3& top, const Vec3& horizon, const Vec3& below) {
    vp_ = proj * view;
    // Project a far point straight ahead at eye height to find the horizon row.
    Vec3 fwd{-view.at(2, 0), 0, -view.at(2, 2)};
    fwd = normalize(fwd);
    if (length(fwd) < 0.5f) fwd = {0, 0, -1};
    Vec4 hp = vp_ * Vec4{eye.x + fwd.x * 1000, eye.y, eye.z + fwd.z * 1000, 1};
    float horizonY = h_ * 0.5f;
    if (hp.w > 0.01f) horizonY = (1 - (hp.y / hp.w * 0.5f + 0.5f)) * h_;
    for (int y = 0; y < h_; ++y) {
        Vec3 c;
        if (y < horizonY) {
            float t = saturate((horizonY - y) / (h_ * 0.75f));
            c = lerp(horizon, top, std::sqrt(t));
        } else {
            float t = saturate((y - horizonY) / (h_ * 0.2f));
            c = lerp(horizon, below, t);
        }
        float* row = &color_[size_t(y) * w_ * 3];
        for (int x = 0; x < w_; ++x) {
            row[x * 3 + 0] = c.x;
            row[x * 3 + 1] = c.y;
            row[x * 3 + 2] = c.z;
        }
    }
    clearDepth();
    trianglesDrawn = 0;
    pixelsShaded = 0;
}

Vec3 Rasterizer::sample(const Texture& t, float u, float v, float* alpha) const {
    float fu = u * t.w, fv = v * t.h;
    if (filter == TexFilter::Nearest) {
        return t.texel(int(std::floor(fu)), int(std::floor(fv)), alpha);
    }
    if (filter == TexFilter::Bilinear) {
        fu -= 0.5f;
        fv -= 0.5f;
        int x0 = int(std::floor(fu)), y0 = int(std::floor(fv));
        float fx = fu - x0, fy = fv - y0;
        float a00, a10, a01, a11;
        Vec3 c00 = t.texel(x0, y0, &a00), c10 = t.texel(x0 + 1, y0, &a10);
        Vec3 c01 = t.texel(x0, y0 + 1, &a01), c11 = t.texel(x0 + 1, y0 + 1, &a11);
        if (alpha) *alpha = lerp(lerp(a00, a10, fx), lerp(a01, a11, fx), fy);
        return lerp(lerp(c00, c10, fx), lerp(c01, c11, fx), fy);
    }
    // N64-style three-point filter: blend the three texels of the triangle
    // (in texel space) containing the sample, instead of four-tap bilinear.
    fu -= 0.5f;
    fv -= 0.5f;
    int x0 = int(std::floor(fu)), y0 = int(std::floor(fv));
    float fx = fu - x0, fy = fv - y0;
    float a00, a10, a01, a11;
    if (fx + fy <= 1.f) {
        Vec3 c00 = t.texel(x0, y0, &a00), c10 = t.texel(x0 + 1, y0, &a10), c01 = t.texel(x0, y0 + 1, &a01);
        if (alpha) *alpha = a00 + fx * (a10 - a00) + fy * (a01 - a00);
        return c00 + (c10 - c00) * fx + (c01 - c00) * fy;
    }
    Vec3 c11 = t.texel(x0 + 1, y0 + 1, &a11), c10 = t.texel(x0 + 1, y0, &a10), c01 = t.texel(x0, y0 + 1, &a01);
    if (alpha) *alpha = a11 + (1 - fx) * (a01 - a11) + (1 - fy) * (a10 - a11);
    return c11 + (c01 - c11) * (1 - fx) + (c10 - c11) * (1 - fy);
}

void Rasterizer::draw(const Mesh& mesh, const DrawParams& p) {
    vp_ = proj * view;
    Mat4 mvp = vp_ * p.model;
    std::vector<CV> cv(mesh.verts.size());
    for (size_t i = 0; i < mesh.verts.size(); ++i) {
        const Vertex& v = mesh.verts[i];
        CV& o = cv[i];
        o.c = mvp * Vec4{v.p.x, v.p.y, v.p.z, 1};
        Vec3 col = v.c;
        if (p.dynamicLight) {
            Vec3 n = normalize(p.model.transformDir(v.n));
            float d = std::max(0.f, (dot(n, sunDir) + lightWrap) / (1.f + lightWrap));
            if (rimStrength > 0) {
                Vec3 amb = ambient * (0.82f + 0.18f * n.y);  // brighter from the sky, darker from the ground
                Vec3 base = col;
                col = col * (amb + sunColor * d);
                Vec3 wp = p.model.transformPoint(v.p);
                float facing = std::max(0.f, dot(n, normalize(eye - wp)));
                float rim = 1.f - facing;
                rim = rim * rim * rim * rimStrength;
                col += (rimColor * 0.55f + base * 0.45f) * rim;
            } else {
                col = col * (ambient + sunColor * d);
            }
        }
        col = col * p.tint;
        o.r = col.x; o.g = col.y; o.b = col.z;
        o.a = v.a * p.alpha;
        o.u = v.u + p.uOffset;
        o.v = v.v + p.vOffset;
    }
    for (size_t i = 0; i + 2 < mesh.idx.size(); i += 3) {
        CV tri[3] = {cv[mesh.idx[i]], cv[mesh.idx[i + 1]], cv[mesh.idx[i + 2]]};
        clipAndRaster(tri, p);
    }
}

void Rasterizer::clipAndRaster(const CV* tri, const DrawParams& p) {
    // Clip against the near plane (z > -w) in homogeneous space.
    auto dist = [](const CV& v) { return v.c.z + v.c.w - 0.001f; };
    CV out[4];
    int n = 0;
    for (int i = 0; i < 3; ++i) {
        const CV& a = tri[i];
        const CV& b = tri[(i + 1) % 3];
        float da = dist(a), db = dist(b);
        if (da >= 0) out[n++] = a;
        if ((da >= 0) != (db >= 0)) {
            float t = da / (da - db);
            CV m;
            m.c = {lerp(a.c.x, b.c.x, t), lerp(a.c.y, b.c.y, t), lerp(a.c.z, b.c.z, t), lerp(a.c.w, b.c.w, t)};
            m.r = lerp(a.r, b.r, t); m.g = lerp(a.g, b.g, t); m.b = lerp(a.b, b.b, t);
            m.a = lerp(a.a, b.a, t); m.u = lerp(a.u, b.u, t); m.v = lerp(a.v, b.v, t);
            if (n < 4) out[n++] = m;
        }
    }
    if (n < 3) return;
    rasterTri(out[0], out[1], out[2], p);
    if (n == 4) rasterTri(out[0], out[2], out[3], p);
}

void Rasterizer::rasterTri(const CV& A, const CV& B, const CV& C, const DrawParams& p) {
    struct SV { float x, y, iw, w, r, g, b, a, u, v; };
    auto toScreen = [&](const CV& v) {
        SV s;
        s.iw = 1.f / v.c.w;
        s.w = v.c.w;
        s.x = (v.c.x * s.iw * 0.5f + 0.5f) * w_;
        s.y = (1.f - (v.c.y * s.iw * 0.5f + 0.5f)) * h_;
        s.r = v.r; s.g = v.g; s.b = v.b; s.a = v.a;
        s.u = v.u * s.iw; s.v = v.v * s.iw;
        return s;
    };
    SV a = toScreen(A), b = toScreen(B), c = toScreen(C);
    float area = (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x);
    if (std::fabs(area) < 1e-8f) return;
    // Counter-clockwise (in world space) triangles end up with area < 0 in our
    // y-down screen space.
    if (area > 0) {
        if (p.cull) return;
        std::swap(b, c);
        area = -area;
    }
    float minX = std::min({a.x, b.x, c.x}), maxX = std::max({a.x, b.x, c.x});
    float minY = std::min({a.y, b.y, c.y}), maxY = std::max({a.y, b.y, c.y});
    int x0 = std::max(0, int(std::floor(minX))), x1 = std::min(w_ - 1, int(std::ceil(maxX)));
    int y0 = std::max(0, int(std::floor(minY))), y1 = std::min(h_ - 1, int(std::ceil(maxY)));
    if (x0 > x1 || y0 > y1) return;
    ++trianglesDrawn;

    float invArea = 1.f / area;
    // Edge functions: e_i(p) for edge opposite vertex i.
    auto edge = [](const SV& p0, const SV& p1, float px, float py) {
        return (p1.x - p0.x) * (py - p0.y) - (p1.y - p0.y) * (px - p0.x);
    };
    float e0dx = -(c.y - b.y), e1dx = -(a.y - c.y), e2dx = -(b.y - a.y);
    const Texture* tex = p.tex;
    const float fogSpan = std::max(0.001f, fogFar - fogNear);

    for (int y = y0; y <= y1; ++y) {
        float py = y + 0.5f, px = x0 + 0.5f;
        float e0 = edge(b, c, px, py), e1 = edge(c, a, px, py), e2 = edge(a, b, px, py);
        float* crow = &color_[size_t(y) * w_ * 3];
        float* drow = &depth_[size_t(y) * w_];
        for (int x = x0; x <= x1; ++x, e0 += e0dx, e1 += e1dx, e2 += e2dx) {
            if (e0 > 0 || e1 > 0 || e2 > 0) continue;  // outside (area is negative)
            float l0 = e0 * invArea, l1 = e1 * invArea, l2 = e2 * invArea;
            float iw = l0 * a.iw + l1 * b.iw + l2 * c.iw;
            float w = 1.f / iw;
            if (p.depthTest && w >= drow[x]) continue;
            float r = l0 * a.r + l1 * b.r + l2 * c.r;
            float g = l0 * a.g + l1 * b.g + l2 * c.g;
            float bl = l0 * a.b + l1 * b.b + l2 * c.b;
            float al = l0 * a.a + l1 * b.a + l2 * c.a;
            if (tex) {
                float u = (l0 * a.u + l1 * b.u + l2 * c.u) * w;
                float v = (l0 * a.v + l1 * b.v + l2 * c.v) * w;
                float ta;
                Vec3 t = sample(*tex, u, v, &ta);
                r *= t.x; g *= t.y; bl *= t.z; al *= ta;
            }
            if (p.alphaTest && al < 0.5f) continue;
            if (p.fog) {
                float f = saturate((w - fogNear) / fogSpan);
                r = lerp(r, fogColor.x, f);
                g = lerp(g, fogColor.y, f);
                bl = lerp(bl, fogColor.z, f);
                if (p.blend == Blend::Additive) al *= (1 - f);
            }
            float* d = &crow[x * 3];
            switch (p.blend) {
                case Blend::Opaque: d[0] = r; d[1] = g; d[2] = bl; break;
                case Blend::Alpha:
                    al = saturate(al);
                    d[0] = lerp(d[0], r, al); d[1] = lerp(d[1], g, al); d[2] = lerp(d[2], bl, al);
                    break;
                case Blend::Additive:
                    d[0] += r * al; d[1] += g * al; d[2] += bl * al;
                    break;
            }
            if (p.depthWrite) drow[x] = w;
            ++pixelsShaded;
        }
    }
}

void Rasterizer::billboard(const Vec3& pos, float size, const Vec3& color, float alpha, Blend blend,
                           const Texture* tex) {
    // Camera right/up vectors come from the view matrix rows.
    Vec3 right{view.at(0, 0), view.at(0, 1), view.at(0, 2)};
    Vec3 up{view.at(1, 0), view.at(1, 1), view.at(1, 2)};
    Mesh m;
    float h = size * 0.5f;
    Vec3 corners[4] = {pos - right * h - up * h, pos + right * h - up * h, pos + right * h + up * h,
                       pos - right * h + up * h};
    float us[4] = {0, 1, 1, 0}, vs[4] = {1, 1, 0, 0};
    for (int i = 0; i < 4; ++i) {
        Vertex v;
        v.p = corners[i];
        v.c = color;
        v.a = 1;
        v.u = us[i];
        v.v = vs[i];
        m.verts.push_back(v);
    }
    m.idx = {0, 1, 2, 0, 2, 3};
    DrawParams dp;
    dp.tex = tex;
    dp.blend = blend;
    dp.depthWrite = false;
    dp.cull = false;
    dp.alpha = alpha;
    draw(m, dp);
}

void Rasterizer::putPixel(int x, int y, const Vec3& c, float alpha) {
    if (x < 0 || y < 0 || x >= w_ || y >= h_) return;
    float* d = &color_[(size_t(y) * w_ + x) * 3];
    d[0] = lerp(d[0], c.x, alpha);
    d[1] = lerp(d[1], c.y, alpha);
    d[2] = lerp(d[2], c.z, alpha);
}

void Rasterizer::fillRect(int x, int y, int w, int h, const Vec3& c, float alpha) {
    for (int j = std::max(0, y); j < std::min(h_, y + h); ++j)
        for (int i = std::max(0, x); i < std::min(w_, x + w); ++i) putPixel(i, j, c, alpha);
}

void Rasterizer::applyBloom(float threshold, float strength) {
    const int ds = 4;
    int bw = std::max(1, w_ / ds), bh = std::max(1, h_ / ds);
    std::vector<float> a(size_t(bw) * bh * 3, 0.f), b(a.size(), 0.f);
    // bright pass + downsample
    for (int y = 0; y < bh; ++y)
        for (int x = 0; x < bw; ++x) {
            float s[3] = {0, 0, 0};
            for (int j = 0; j < ds; ++j)
                for (int i = 0; i < ds; ++i) {
                    const float* c = &color_[(size_t(y * ds + j) * w_ + (x * ds + i)) * 3];
                    float l = c[0] * 0.3f + c[1] * 0.59f + c[2] * 0.11f;
                    float k = std::max(0.f, l - threshold) / std::max(0.001f, l);
                    for (int ch = 0; ch < 3; ++ch) s[ch] += c[ch] * k;
                }
            for (int ch = 0; ch < 3; ++ch) a[(size_t(y) * bw + x) * 3 + ch] = s[ch] / (ds * ds);
        }
    // separable box blur, two passes
    const int R = 2;
    for (int pass = 0; pass < 2; ++pass) {
        for (int y = 0; y < bh; ++y)
            for (int x = 0; x < bw; ++x)
                for (int ch = 0; ch < 3; ++ch) {
                    float s = 0;
                    for (int k = -R; k <= R; ++k) s += a[(size_t(y) * bw + std::clamp(x + k, 0, bw - 1)) * 3 + ch];
                    b[(size_t(y) * bw + x) * 3 + ch] = s / (2 * R + 1);
                }
        for (int y = 0; y < bh; ++y)
            for (int x = 0; x < bw; ++x)
                for (int ch = 0; ch < 3; ++ch) {
                    float s = 0;
                    for (int k = -R; k <= R; ++k) s += b[(size_t(std::clamp(y + k, 0, bh - 1)) * bw + x) * 3 + ch];
                    a[(size_t(y) * bw + x) * 3 + ch] = s / (2 * R + 1);
                }
    }
    // bilinear upsample and add
    for (int y = 0; y < h_; ++y) {
        float fy = std::clamp((y + 0.5f) / ds - 0.5f, 0.f, float(bh - 1));
        int y0 = int(fy), y1 = std::min(bh - 1, y0 + 1);
        float ty = fy - y0;
        for (int x = 0; x < w_; ++x) {
            float fx = std::clamp((x + 0.5f) / ds - 0.5f, 0.f, float(bw - 1));
            int x0 = int(fx), x1 = std::min(bw - 1, x0 + 1);
            float tx = fx - x0;
            float* d = &color_[(size_t(y) * w_ + x) * 3];
            for (int ch = 0; ch < 3; ++ch) {
                float v = lerp(lerp(a[(size_t(y0) * bw + x0) * 3 + ch], a[(size_t(y0) * bw + x1) * 3 + ch], tx),
                               lerp(a[(size_t(y1) * bw + x0) * 3 + ch], a[(size_t(y1) * bw + x1) * 3 + ch], tx), ty);
                d[ch] += v * strength;
            }
        }
    }
}

namespace {
// 4x4 ordered dither matrix, values 0..15.
const int kBayer[4][4] = {{0, 8, 2, 10}, {12, 4, 14, 6}, {3, 11, 1, 9}, {15, 7, 13, 5}};

inline uint32_t pack(const float* c, int x, int y, bool dither16) {
    int out[3];
    for (int i = 0; i < 3; ++i) {
        float v = saturate(c[i]) * 255.f;
        if (dither16) {
            // Quantise to 5 bits per channel like the RDP's 16-bit colour buffer.
            float d = (kBayer[y & 3][x & 3] / 16.f) * 8.f;
            int q = std::min(31, int((v + d) / 8.f));
            out[i] = (q << 3) | (q >> 2);
        } else {
            out[i] = int(v + 0.5f);
        }
    }
    return 0xFF000000u | (uint32_t(out[0]) << 16) | (uint32_t(out[1]) << 8) | uint32_t(out[2]);
}
}  // namespace

void Rasterizer::present(std::vector<uint32_t>& out, bool dither16) const {
    out.resize(size_t(w_) * h_);
    for (int y = 0; y < h_; ++y)
        for (int x = 0; x < w_; ++x) out[size_t(y) * w_ + x] = pack(&color_[(size_t(y) * w_ + x) * 3], x, y, dither16);
}

void Rasterizer::presentCRT(std::vector<uint32_t>& out, int scale, bool dither16) const {
    int W = w_ * scale, H = h_ * scale;
    out.resize(size_t(W) * H);
    for (int y = 0; y < H; ++y) {
        int sy = y / scale;
        int sub = y % scale;
        float scan = (scale >= 2 && sub == scale - 1) ? 0.55f : 1.0f;
        for (int x = 0; x < W; ++x) {
            int sx = x / scale;
            uint32_t p = pack(&color_[(size_t(sy) * w_ + sx) * 3], sx, sy, dither16);
            int r = (p >> 16) & 255, g = (p >> 8) & 255, b = p & 255;
            // Aperture-grille style mask: tint each column toward R, G or B.
            int m = x % 3;
            float mr = m == 0 ? 1.0f : 0.8f, mg = m == 1 ? 1.0f : 0.8f, mb = m == 2 ? 1.0f : 0.8f;
            r = std::min(255, int(r * mr * scan * 1.12f));
            g = std::min(255, int(g * mg * scan * 1.12f));
            b = std::min(255, int(b * mb * scan * 1.12f));
            out[size_t(y) * W + x] = 0xFF000000u | (uint32_t(r) << 16) | (uint32_t(g) << 8) | uint32_t(b);
        }
    }
}

bool Rasterizer::saveBMP(const std::string& path, bool dither16) const {
    std::vector<uint32_t> px;
    present(px, dither16);
    FILE* f = std::fopen(path.c_str(), "wb");
    if (!f) return false;
    int rowBytes = (w_ * 3 + 3) & ~3;
    uint32_t dataSize = uint32_t(rowBytes) * h_;
    uint8_t hdr[54] = {'B', 'M'};
    auto put32 = [&](int off, uint32_t v) { std::memcpy(hdr + off, &v, 4); };
    auto put16 = [&](int off, uint16_t v) { std::memcpy(hdr + off, &v, 2); };
    put32(2, 54 + dataSize);
    put32(10, 54);
    put32(14, 40);
    put32(18, uint32_t(w_));
    put32(22, uint32_t(h_));
    put16(26, 1);
    put16(28, 24);
    put32(34, dataSize);
    std::fwrite(hdr, 1, 54, f);
    std::vector<uint8_t> row(rowBytes, 0);
    for (int y = h_ - 1; y >= 0; --y) {
        for (int x = 0; x < w_; ++x) {
            uint32_t p = px[size_t(y) * w_ + x];
            row[x * 3 + 0] = p & 255;
            row[x * 3 + 1] = (p >> 8) & 255;
            row[x * 3 + 2] = (p >> 16) & 255;
        }
        std::fwrite(row.data(), 1, rowBytes, f);
    }
    std::fclose(f);
    return true;
}

}  // namespace k64

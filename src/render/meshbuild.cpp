#include "render/meshbuild.h"

namespace k64 {
int gMeshDetail = 1;
namespace {
void pushV(Mesh& m, const Prim& p, const Vec3& lp, const Vec3& ln, float u, float v) {
    Vertex vx;
    vx.p = p.xf.transformPoint(lp);
    vx.n = normalize(p.xf.transformDir(ln));
    vx.c = p.color;
    vx.a = p.alpha;
    vx.u = u;
    vx.v = v;
    m.verts.push_back(vx);
}
}  // namespace

void addBox(Mesh& m, const Vec3& h, const Prim& p) {
    // face: normal, tangent axes
    struct F { Vec3 n, u, v; float hu, hv, hn; };
    const F faces[6] = {
        {{1, 0, 0}, {0, 0, -1}, {0, 1, 0}, h.z, h.y, h.x},
        {{-1, 0, 0}, {0, 0, 1}, {0, 1, 0}, h.z, h.y, h.x},
        {{0, 1, 0}, {1, 0, 0}, {0, 0, -1}, h.x, h.z, h.y},
        {{0, -1, 0}, {1, 0, 0}, {0, 0, 1}, h.x, h.z, h.y},
        {{0, 0, 1}, {1, 0, 0}, {0, 1, 0}, h.x, h.y, h.z},
        {{0, 0, -1}, {-1, 0, 0}, {0, 1, 0}, h.x, h.y, h.z},
    };
    for (const F& f : faces) {
        uint32_t b = m.base();
        float su = p.uvScale > 0 ? 2 * f.hu * p.uvScale : 1;
        float sv = p.uvScale > 0 ? 2 * f.hv * p.uvScale : 1;
        Vec3 c = f.n * f.hn;
        pushV(m, p, c - f.u * f.hu - f.v * f.hv, f.n, 0, sv);
        pushV(m, p, c + f.u * f.hu - f.v * f.hv, f.n, su, sv);
        pushV(m, p, c + f.u * f.hu + f.v * f.hv, f.n, su, 0);
        pushV(m, p, c - f.u * f.hu + f.v * f.hv, f.n, 0, 0);
        m.idx.insert(m.idx.end(), {b, b + 1, b + 2, b, b + 2, b + 3});
    }
}

void addCylinder(Mesh& m, float rb, float rt, float height, int sides, const Prim& p, bool caps) {
    sides *= gMeshDetail;
    float slope = (rb - rt) / std::max(0.001f, height);
    for (int i = 0; i < sides; ++i) {
        float a0 = 2 * kPi * i / sides, a1 = 2 * kPi * (i + 1) / sides;
        Vec3 d0{std::cos(a0), 0, std::sin(a0)}, d1{std::cos(a1), 0, std::sin(a1)};
        Vec3 n0 = normalize(Vec3{d0.x, slope, d0.z}), n1 = normalize(Vec3{d1.x, slope, d1.z});
        float u0 = float(i) / sides * (p.uvScale > 0 ? 2 * kPi * rb * p.uvScale : 1);
        float u1 = float(i + 1) / sides * (p.uvScale > 0 ? 2 * kPi * rb * p.uvScale : 1);
        float vh = p.uvScale > 0 ? height * p.uvScale : 1;
        uint32_t b = m.base();
        pushV(m, p, d0 * rb, n0, u0, vh);
        pushV(m, p, d1 * rb, n1, u1, vh);
        pushV(m, p, d1 * rt + Vec3{0, height, 0}, n1, u1, 0);
        pushV(m, p, d0 * rt + Vec3{0, height, 0}, n0, u0, 0);
        // winding: outward facing CCW seen from outside
        m.idx.insert(m.idx.end(), {b, b + 2, b + 1, b, b + 3, b + 2});
        if (caps && rt > 0.001f) {
            uint32_t c = m.base();
            pushV(m, p, {0, height, 0}, {0, 1, 0}, 0.5f, 0.5f);
            pushV(m, p, d0 * rt + Vec3{0, height, 0}, {0, 1, 0}, 0.5f + d0.x * 0.5f, 0.5f + d0.z * 0.5f);
            pushV(m, p, d1 * rt + Vec3{0, height, 0}, {0, 1, 0}, 0.5f + d1.x * 0.5f, 0.5f + d1.z * 0.5f);
            m.idx.insert(m.idx.end(), {c, c + 2, c + 1});
        }
        if (caps && rb > 0.001f) {
            uint32_t c = m.base();
            pushV(m, p, {0, 0, 0}, {0, -1, 0}, 0.5f, 0.5f);
            pushV(m, p, d0 * rb, {0, -1, 0}, 0.5f + d0.x * 0.5f, 0.5f + d0.z * 0.5f);
            pushV(m, p, d1 * rb, {0, -1, 0}, 0.5f + d1.x * 0.5f, 0.5f + d1.z * 0.5f);
            m.idx.insert(m.idx.end(), {c, c + 1, c + 2});
        }
    }
}

void addSphere(Mesh& m, float r, int slices, int stacks, const Prim& p) {
    slices *= gMeshDetail;
    stacks *= gMeshDetail;
    uint32_t b = m.base();
    for (int j = 0; j <= stacks; ++j) {
        float t = float(j) / stacks;
        float phi = t * kPi;
        for (int i = 0; i <= slices; ++i) {
            float s = float(i) / slices;
            float th = s * 2 * kPi;
            Vec3 n{std::sin(phi) * std::cos(th), std::cos(phi), std::sin(phi) * std::sin(th)};
            pushV(m, p, n * r, n, s, t);
        }
    }
    for (int j = 0; j < stacks; ++j)
        for (int i = 0; i < slices; ++i) {
            uint32_t a = b + j * (slices + 1) + i;
            uint32_t c = a + slices + 1;
            m.idx.insert(m.idx.end(), {a, a + 1, c + 1, a, c + 1, c});
        }
}

void addQuad(Mesh& m, float w, float h, const Prim& p, bool doubleSided) {
    uint32_t b = m.base();
    float hw = w * 0.5f;
    pushV(m, p, {-hw, 0, 0}, {0, 0, 1}, 0, 1);
    pushV(m, p, {hw, 0, 0}, {0, 0, 1}, 1, 1);
    pushV(m, p, {hw, h, 0}, {0, 0, 1}, 1, 0);
    pushV(m, p, {-hw, h, 0}, {0, 0, 1}, 0, 0);
    m.idx.insert(m.idx.end(), {b, b + 1, b + 2, b, b + 2, b + 3});
    if (doubleSided) m.idx.insert(m.idx.end(), {b, b + 2, b + 1, b, b + 3, b + 2});
}

void addFin(Mesh& m, const Vec3& a, const Vec3& b2, const Vec3& c, const Prim& p) {
    Vec3 n = normalize(cross(b2 - a, c - a));
    uint32_t b = m.base();
    pushV(m, p, a, n, 0, 1);
    pushV(m, p, b2, n, 1, 1);
    pushV(m, p, c, n, 0.5f, 0);
    m.idx.insert(m.idx.end(), {b, b + 1, b + 2, b, b + 2, b + 1});
}

void bakeLighting(Mesh& m, const Vec3& sunDir, const Vec3& sunColor, const Vec3& ambient) {
    for (Vertex& v : m.verts) {
        float d = std::max(0.f, dot(v.n, sunDir));
        // simple sky-light term: upward faces receive more ambient
        float sky = 0.75f + 0.25f * v.n.y;
        v.c = v.c * (ambient * sky + sunColor * d);
    }
}

void appendMesh(Mesh& dst, const Mesh& src) {
    uint32_t b = dst.base();
    dst.verts.insert(dst.verts.end(), src.verts.begin(), src.verts.end());
    for (uint32_t i : src.idx) dst.idx.push_back(b + i);
}

}  // namespace k64

#include "game/world.h"

#include "render/meshbuild.h"

namespace k64 {
namespace {
float smoothstep(float e0, float e1, float x) {
    float t = saturate((x - e0) / (e1 - e0));
    return t * t * (3 - 2 * t);
}
const Vec3 kSun = normalize(Vec3{0.45f, 0.8f, 0.35f});
const Vec3 kSunCol{0.80f, 0.74f, 0.62f};
const Vec3 kAmb{0.42f, 0.45f, 0.58f};

// Pond basin shape (shared by height and water tests).
float pondFactor(float x, float z) {
    float d = std::max(std::fabs(x - 42.f) / 20.f, std::fabs(z - 10.f) / 22.f);
    return smoothstep(1.0f, 0.72f, d);
}

Mesh gTrunk, gCanopy, gTuft;
}  // namespace

float World::rawHeight(float x, float z) const {
    float h = 0.7f + 0.45f * std::sin(x * 0.13f) * std::cos(z * 0.11f) + 0.25f * std::sin(x * 0.31f + z * 0.2f);
    // flatten the central path from spawn to the cliff
    float pathW = smoothstep(7.f, 3.f, std::fabs(x - 2.f * std::sin(z * 0.08f)));
    h = lerp(h, 0.6f, pathW * 0.8f);
    // north plateau
    float t = smoothstep(-30.f, -33.f, z);
    h = lerp(h, 6.5f + 0.25f * std::sin(x * 0.2f), t);
    // pond basin with grotto island
    float p = pondFactor(x, z);
    h = lerp(h, -3.5f, p);
    float isl = smoothstep(3.5f, 1.0f, std::sqrt((x - 54) * (x - 54) + (z - 10) * (z - 10)));
    h = lerp(h, 0.8f, isl);
    // ring of hills enclosing the glade
    float r = std::max(std::fabs(x), std::fabs(z));
    if (r > 58.f) h += std::pow(r - 58.f, 1.5f) * 0.9f;
    return h;
}

void World::buildTerrain() {
    h_.resize(size_t(n_ + 1) * (n_ + 1));
    for (int j = 0; j <= n_; ++j)
        for (int i = 0; i <= n_; ++i) h_[size_t(j) * (n_ + 1) + i] = rawHeight(-half_ + i * cell_, -half_ + j * cell_);

    auto P = [&](int i, int j) { return Vec3{-half_ + i * cell_, h_[size_t(j) * (n_ + 1) + i], -half_ + j * cell_}; };
    for (int j = 0; j < n_; ++j)
        for (int i = 0; i < n_; ++i) {
            Vec3 a = P(i, j), b = P(i + 1, j), c = P(i + 1, j + 1), d = P(i, j + 1);
            Vec3 ctr = (a + c) * 0.5f;
            float pathD = std::fabs(ctr.x - 2.f * std::sin(ctr.z * 0.08f));
            Mesh* m = &terrainGrass_;
            if (pathD < 4.f && ctr.z > -31 && ctr.z < 62) m = &terrainPath_;
            if (pondFactor(ctr.x, ctr.z) > 0.05f && ctr.y < 0.9f) m = &terrainSand_;
            // two triangles: (a, d, c) and (a, c, b) -> CCW seen from above
            Vec3 n1 = normalize(cross(d - a, c - a));
            Vec3 n2 = normalize(cross(c - a, b - a));
            uint32_t base = m->base();
            auto push = [&](const Vec3& p, const Vec3& n) {
                Vertex v;
                v.p = p;
                v.n = n;
                v.u = p.x * 0.25f;
                v.v = p.z * 0.25f;
                // painted variation: darker in hollows, lighter on tops
                float tint = 0.9f + 0.1f * std::sin(p.x * 0.7f) * std::cos(p.z * 0.5f);
                v.c = Vec3{tint, tint, tint};
                if (p.y < 0.f) v.c = v.c * Vec3{0.7f, 0.8f, 0.9f};
                m->verts.push_back(v);
            };
            push(a, n1); push(d, n1); push(c, n1);
            push(a, n2); push(c, n2); push(b, n2);
            m->idx.insert(m->idx.end(), {base, base + 1, base + 2, base + 3, base + 4, base + 5});
        }
    for (Mesh* m : {&terrainGrass_, &terrainPath_, &terrainSand_}) bakeLighting(*m, kSun, kSunCol, kAmb);
}

float World::terrainHeight(float x, float z) const {
    float fx = (x + half_) / cell_, fz = (z + half_) / cell_;
    fx = clampf(fx, 0.f, n_ - 0.001f);
    fz = clampf(fz, 0.f, n_ - 0.001f);
    int i = int(fx), j = int(fz);
    float u = fx - i, v = fz - j;
    auto H = [&](int a, int b) { return h_[size_t(b) * (n_ + 1) + a]; };
    // Split matches mesh: triangle (a,d,c) where v >= u, else (a,c,b)
    float ha = H(i, j), hb = H(i + 1, j), hc = H(i + 1, j + 1), hd = H(i, j + 1);
    if (v >= u) return ha + (hc - hd) * u + (hd - ha) * v;
    return ha + (hb - ha) * u + (hc - hb) * v;
}

Vec3 World::terrainNormal(float x, float z) const {
    float e = 0.5f;
    float hx = terrainHeight(x + e, z) - terrainHeight(x - e, z);
    float hz = terrainHeight(x, z + e) - terrainHeight(x, z - e);
    return normalize(Vec3{-hx, 2 * e, -hz});
}

bool World::inWater(float x, float z) const { return pondFactor(x, z) > 0.0f && terrainHeight(x, z) < waterLevel_; }

void World::addRockBox(const Vec3& mn, const Vec3& mx, BoxKind kind) {
    Box b;
    b.mn = mn;
    b.mx = mx;
    b.kind = kind;
    if (kind == BoxKind::Ice) b.hp = b.maxHp = 6.f;
    if (kind == BoxKind::Cracked) b.hp = b.maxHp = 1.f;
    boxes.push_back(b);
}

void World::build(const TextureBank& tex) {
    buildTerrain();
    boxes.clear();
    // --- North cliff (two segments, gap filled by the ledge stair) ---
    addRockBox({-58, -1, -33}, {28, 6.4f, -30});
    addRockBox({38, -1, -33}, {58, 6.4f, -30});
    // Ledge stair (platforming route up the east side)
    addRockBox({17, -1, -22}, {23, 1.6f, -18}, BoxKind::Ledge);
    addRockBox({23, -1, -26}, {29, 3.2f, -22}, BoxKind::Ledge);
    addRockBox({29, -1, -30}, {35, 4.8f, -26}, BoxKind::Ledge);
    addRockBox({28, -1, -34}, {38, 6.4f, -30}, BoxKind::Ledge);
    // Vine on the cliff face (climbable shortcut for the heroine)
    addRockBox({-3, 0, -30.0f}, {3, 6.4f, -29.6f}, BoxKind::Vine);
    // --- Plateau cave (Emberclaw), sealed by a cracked wall ---
    addRockBox({-46, 5, -58}, {-22, 11, -56});
    addRockBox({-46, 5, -56}, {-44, 11, -42});
    addRockBox({-24, 5, -56}, {-22, 11, -42});
    addRockBox({-46, 5, -44}, {-36, 11, -42});
    addRockBox({-31, 5, -44}, {-22, 11, -42});
    addRockBox({-36, 5.5f, -44}, {-31, 10.5f, -42}, BoxKind::Cracked);
    // hedge stopping players gliding off the plateau into the shrine
    addRockBox({-58, 5, -35}, {-29, 9.5f, -33});
    // --- West ridge with ice barrier (Tidefin shrine behind) ---
    addRockBox({-32, -1, -30}, {-29, 7, -3});
    addRockBox({-32, -1, 3}, {-29, 7, 60});
    addRockBox({-31.5f, -1, -3}, {-29.5f, 6.5f, 3}, BoxKind::Ice);
    // Sunspire pillar near spawn: Thornroot grows a vine up its south face.
    addRockBox({27, -1, 36}, {33, 9, 42});
    addRockBox({27.5f, 0, 42.0f}, {32.5f, 9, 42.4f}, BoxKind::GrownVine);
    // Sky ledge: reachable from the pillar top only with Galecrest's gust jump.
    addRockBox({35, 12.2f, 26}, {40, 13, 31}, BoxKind::Ledge);
    // Shrine pedestal
    addRockBox({-47.5f, -1, -2.5f}, {-42.5f, 1.4f, 2.5f});
    // --- Pond curtain wall with a submerged gap, grotto rims ---
    addRockBox({44, -1.5f, -12}, {46, 9, 32});
    addRockBox({44, -1, -17}, {66, 9, -12});
    addRockBox({44, -1, 32}, {66, 9, 37});

    // Meshes for static boxes / destructibles
    rocks_.clear(); ledges_.clear(); vines_.clear();
    destructibleMeshes_.clear();
    for (size_t i = 0; i < boxes.size(); ++i) {
        Box& b = boxes[i];
        Prim p;
        p.xf = Mat4::translate((b.mn + b.mx) * 0.5f);
        p.uvScale = 0.25f;
        Vec3 h = (b.mx - b.mn) * 0.5f;
        switch (b.kind) {
            case BoxKind::Solid: p.color = {0.95f, 0.9f, 0.85f}; addBox(rocks_, h, p); break;
            case BoxKind::Ledge: p.color = {0.75f, 0.6f, 0.45f}; addBox(ledges_, h, p); break;
            case BoxKind::Vine: p.uvScale = 0.3f; addBox(vines_, h, p); break;
            case BoxKind::Ice:
            case BoxKind::GrownVine:
            case BoxKind::Cracked: {
                Mesh m;
                p.xf = Mat4::identity();  // drawn with model matrix so it can shrink while melting
                addBox(m, h, p);
                bakeLighting(m, kSun, kSunCol, kAmb);
                b.meshIndex = int(destructibleMeshes_.size());
                destructibleMeshes_.push_back(std::move(m));
                break;
            }
        }
    }
    bakeLighting(rocks_, kSun, kSunCol, kAmb);
    bakeLighting(ledges_, kSun, kSunCol, kAmb);
    bakeLighting(vines_, kSun, kSunCol, kAmb);

    playerSpawn = {0, 0, 50};
    playerSpawn.y = terrainHeight(playerSpawn.x, playerSpawn.z);
    auto onGround = [&](float x, float z, float lift = 0.f) { return Vec3{x, terrainHeight(x, z) + lift, z}; };
    cageStonehorn = onGround(-12, 22);
    cageEmberclaw = onGround(-34, -50);
    cageTidefin = {-45, 1.4f, 0};
    heartstone = onGround(54, 10, 1.2f);
    bossPos = onGround(26, -48);
    cageThornroot = onGround(8, -52);
    cageGalecrest = {30, 9, 39};
    seedSocket = onGround(30, 43.5f);
    heartbloom = {37.5f, 14.f, 28.5f};
    for (Box& b : boxes)
        if (b.kind == BoxKind::GrownVine) b.alive = false;

    motes.clear();
    const float mxz[][2] = {{0, 40}, {1, 32}, {-1, 24}, {2, 14}, {0, 4}, {-2, -6}, {1, -16}};
    for (auto& m : mxz) motes.push_back(onGround(m[0], m[1], 0.8f));
    motes.push_back({20, 2.4f, -20});
    motes.push_back({26, 4.0f, -24});
    motes.push_back({32, 5.6f, -28});
    motes.push_back({0, 4.0f, -29.2f});  // halfway up the vine
    motes.push_back(onGround(-10, -40, 0.8f));
    motes.push_back(onGround(10, -48, 0.8f));
    motes.push_back(onGround(-30, -48, 0.8f));
    motes.push_back(onGround(-40, -52, 0.8f));
    motes.push_back(onGround(-50, -10, 0.8f));
    motes.push_back(onGround(-50, 12, 0.8f));
    motes.push_back(onGround(-40, 30, 0.8f));
    motes.push_back({36, -2.6f, 6});   // underwater (dive)
    motes.push_back({42, -2.6f, 16});  // underwater (dive)
    motes.push_back({45, -2.8f, 10});  // inside the submerged gap
    motes.push_back(onGround(52, 8, 0.8f));
    motes.push_back(onGround(30, 40, 0.8f));
    motes.push_back(onGround(-20, 45, 0.8f));
    motes.push_back({28.5f, 9.8f, 37.5f});  // pillar top
    motes.push_back({31.5f, 9.8f, 37.5f});
    motes.push_back({30, 5.0f, 42.9f});      // halfway up the grown vine

    enemySpawns = {onGround(8, 12), onGround(-6, -8), onGround(12, -12), onGround(-10, -45), onGround(40, -45),
                   onGround(-46, 28)};

    buildDecor(tex);
}

void World::buildDecor(const TextureBank&) {
    // Tree templates
    gTrunk.clear(); gCanopy.clear(); gTuft.clear();
    {
        Prim p;
        p.uvScale = 0.5f;
        p.color = {1, 1, 1};
        addCylinder(gTrunk, 0.45f, 0.3f, 3.2f, 6, p);
        bakeLighting(gTrunk, kSun, kSunCol, kAmb);
        Prim c;
        c.uvScale = 0;
        c.color = {1, 1, 1};
        c.xf = Mat4::translate({0, 2.2f, 0});
        addCylinder(gCanopy, 2.4f, 0.0f, 2.6f, 7, c, false);
        c.xf = Mat4::translate({0, 3.6f, 0});
        addCylinder(gCanopy, 1.9f, 0.0f, 2.3f, 7, c, false);
        c.xf = Mat4::translate({0, 4.8f, 0});
        addCylinder(gCanopy, 1.3f, 0.0f, 1.8f, 6, c, false);
        bakeLighting(gCanopy, kSun, kSunCol, kAmb * 1.1f);
        Prim t;
        t.uvScale = 0;
        t.color = {0.9f, 1.0f, 0.8f};
        addQuad(gTuft, 1.2f, 0.7f, t);
        t.xf = Mat4::rotateY(kPi / 2);
        addQuad(gTuft, 1.2f, 0.7f, t);
    }
    treeSpots.clear();
    Rng rng(0xF0E57);
    int tries = 0;
    while (treeSpots.size() < 46 && tries++ < 2000) {
        float x = rng.range(-56, 56), z = rng.range(-56, 56);
        if (std::fabs(x - 2.f * std::sin(z * 0.08f)) < 7 && z > -32) continue;  // path
        if (pondFactor(x, z) > 0) continue;
        if (x > 40 && z > -20 && z < 40) continue;
        if (std::fabs(z + 31.5f) < 4) continue;  // cliff
        if (x > 14 && x < 40 && z < -16 && z > -36) continue;  // stair
        if (x > -34 && x < -27) continue;  // ridge
        if (x < -40 && std::fabs(z) < 8) continue;  // shrine
        if (x > -48 && x < -20 && z < -40) continue;  // cave
        if (x > 22 && x < 42 && z > 22 && z < 48) continue;  // Sunspire pillar and sky ledge
        if (x > 2 && x < 14 && z < -46) continue;  // Thornroot cage
        Vec3 pos{x, terrainHeight(x, z), z};
        bool clash = false;
        for (auto& t : treeSpots)
            if (lenXZ(t - pos) < 6) clash = true;
        for (auto& e : {cageStonehorn, playerSpawn})
            if (lenXZ(e - pos) < 6) clash = true;
        if (clash) continue;
        treeSpots.push_back(pos);
        Box b;
        b.mn = pos + Vec3{-0.45f, -1, -0.45f};
        b.mx = pos + Vec3{0.45f, 4, 0.45f};
        boxes.push_back(b);
    }
    // Grass tufts
    grassTufts_.clear();
    for (int i = 0; i < 140; ++i) {
        float x = rng.range(-56, 56), z = rng.range(-56, 56);
        if (pondFactor(x, z) > 0) continue;
        Prim p;
        p.xf = Mat4::translate({x, terrainHeight(x, z) - 0.05f, z}) * Mat4::rotateY(rng.range(0, kPi));
        Mesh m = gTuft;
        for (auto& v : m.verts) {
            v.p = p.xf.transformPoint(v.p);
        }
        appendMesh(grassTufts_, m);
    }
    bakeLighting(grassTufts_, {0, 1, 0}, kSunCol * 0.5f, kAmb * 1.4f);

    // Water surface (pond region, slightly subdivided so it can wobble)
    water_.clear();
    {
        int div = 10;
        float x0 = 20, x1 = 64, z0 = -14, z1 = 34;
        for (int j = 0; j <= div; ++j)
            for (int i = 0; i <= div; ++i) {
                Vertex v;
                v.p = {lerp(x0, x1, float(i) / div), waterLevel_, lerp(z0, z1, float(j) / div)};
                v.u = v.p.x * 0.12f;
                v.v = v.p.z * 0.12f;
                v.c = {0.9f, 0.95f, 1.0f};
                v.a = 1;
                water_.verts.push_back(v);
            }
        for (int j = 0; j < div; ++j)
            for (int i = 0; i < div; ++i) {
                uint32_t a = j * (div + 1) + i, b = a + 1, c = a + div + 2, d = a + div + 1;
                water_.idx.insert(water_.idx.end(), {a, d, c, a, c, b});
            }
    }
    // Distant mountain ring (skybox layer)
    mountains_.clear();
    {
        Rng mr(77);
        int segs = 28;
        for (int i = 0; i < segs; ++i) {
            float a0 = 2 * kPi * i / segs, a1 = 2 * kPi * (i + 1) / segs, am = (a0 + a1) * 0.5f;
            float R = 260;
            float hgt = mr.range(35, 80);
            Vec3 p0{std::cos(a0) * R, -5, std::sin(a0) * R}, p1{std::cos(a1) * R, -5, std::sin(a1) * R};
            Vec3 pk{std::cos(am) * (R - 10), hgt, std::sin(am) * (R - 10)};
            uint32_t b = mountains_.base();
            Vertex v0, v1, vk;
            v0.p = p0; v1.p = p1; vk.p = pk;
            v0.c = v1.c = {0.42f, 0.52f, 0.66f};
            vk.c = hgt > 60 ? Vec3{0.95f, 0.97f, 1.0f} : Vec3{0.55f, 0.65f, 0.78f};
            mountains_.verts.insert(mountains_.verts.end(), {v0, v1, vk});
            mountains_.idx.insert(mountains_.idx.end(), {b, b + 2, b + 1, b, b + 1, b + 2});
        }
    }
}

float World::groundHeight(float x, float z, float y, float radius, float step, int* boxIndex) const {
    float g = terrainHeight(x, z);
    if (boxIndex) *boxIndex = -1;
    float inset = radius * 0.5f;
    for (size_t i = 0; i < boxes.size(); ++i) {
        const Box& b = boxes[i];
        if (!b.alive) continue;
        if (x < b.mn.x - inset || x > b.mx.x + inset || z < b.mn.z - inset || z > b.mx.z + inset) continue;
        if (b.mx.y <= y + step && b.mx.y > g) {
            g = b.mx.y;
            if (boxIndex) *boxIndex = int(i);
        }
    }
    return g;
}

int World::resolveCylinder(Vec3& feet, float radius, float height, float step) const {
    int touched = -1;
    for (int iter = 0; iter < 2; ++iter)
        for (size_t i = 0; i < boxes.size(); ++i) {
            const Box& b = boxes[i];
            if (!b.alive) continue;
            if (feet.y + height <= b.mn.y || feet.y + step >= b.mx.y) continue;  // no vertical overlap / can step up
            float cx = clampf(feet.x, b.mn.x, b.mx.x), cz = clampf(feet.z, b.mn.z, b.mx.z);
            float dx = feet.x - cx, dz = feet.z - cz;
            float d2 = dx * dx + dz * dz;
            if (d2 >= radius * radius) continue;
            touched = int(i);
            if (d2 > 1e-8f) {
                float d = std::sqrt(d2);
                feet.x = cx + dx / d * radius;
                feet.z = cz + dz / d * radius;
            } else {
                // centre inside the box: push out along the shallowest axis
                float pxm = feet.x - b.mn.x, pxp = b.mx.x - feet.x, pzm = feet.z - b.mn.z, pzp = b.mx.z - feet.z;
                float m = std::min({pxm, pxp, pzm, pzp});
                if (m == pxm) feet.x = b.mn.x - radius;
                else if (m == pxp) feet.x = b.mx.x + radius;
                else if (m == pzm) feet.z = b.mn.z - radius;
                else feet.z = b.mx.z + radius;
            }
        }
    float lim = half_ - 8.f;
    feet.x = clampf(feet.x, -lim, lim);
    feet.z = clampf(feet.z, -lim, lim);
    return touched;
}

float World::cameraRay(const Vec3& from, const Vec3& dir, float maxDist) const {
    const float stepLen = 0.25f;
    for (float t = 0.5f; t < maxDist; t += stepLen) {
        Vec3 p = from + dir * t;
        if (p.y < terrainHeight(p.x, p.z) + 0.4f) return std::max(0.8f, t - 0.5f);
        for (const Box& b : boxes) {
            if (!b.alive || isVine(b.kind)) continue;
            if (b.mx.x - b.mn.x < 1.0f) continue;  // ignore thin tree trunks
            if (p.x > b.mn.x - 0.2f && p.x < b.mx.x + 0.2f && p.y > b.mn.y - 0.2f && p.y < b.mx.y + 0.2f &&
                p.z > b.mn.z - 0.2f && p.z < b.mx.z + 0.2f)
                return std::max(0.8f, t - 0.5f);
        }
    }
    return maxDist;
}

void World::render(Rasterizer& r, const TextureBank& tex, float time) const {
    DrawParams dp;
    // Skybox layer: distant mountains, then reset depth so they never occlude.
    {
        DrawParams m;
        m.fog = false;
        m.depthWrite = false;
        m.cull = false;
        m.model = Mat4::translate({r.eye.x, 0, r.eye.z});
        r.draw(mountains_, m);
        // drifting clouds
        for (int i = 0; i < 9; ++i) {
            float a = i * 0.7f + time * 0.01f;
            Vec3 cp = r.eye + Vec3{std::cos(a) * 180, 70 + (i % 3) * 12.f, std::sin(a) * 180};
            DrawParams c;
            r.billboard(cp, 60 + (i % 4) * 12.f, {1, 1, 1}, 0.85f, Blend::Alpha, tex.get(TEX_CLOUD));
        }
    }
    dp.tex = tex.get(TEX_GRASS);
    r.draw(terrainGrass_, dp);
    dp.tex = tex.get(TEX_PATH);
    r.draw(terrainPath_, dp);
    dp.tex = tex.get(TEX_PATH);
    dp.tint = {0.95f, 0.9f, 0.8f};
    r.draw(terrainSand_, dp);
    dp.tint = {1, 1, 1};
    dp.tex = tex.get(TEX_STONE);
    r.draw(rocks_, dp);
    dp.tex = tex.get(TEX_BARK);
    r.draw(ledges_, dp);
    for (const Box& b : boxes) {
        if (!b.alive || b.meshIndex < 0) continue;
        DrawParams d;
        Vec3 c = (b.mn + b.mx) * 0.5f;
        if (b.kind == BoxKind::GrownVine) {
            d.model = Mat4::translate(c);
            d.tex = tex.get(TEX_VINE);
            d.alphaTest = true;
        } else if (b.kind == BoxKind::Ice) {
            float s = 0.35f + 0.65f * (b.hp / b.maxHp);
            d.model = Mat4::translate({c.x, b.mn.y + (b.mx.y - b.mn.y) * 0.5f * s, c.z}) * Mat4::scale({1, s, 1});
            d.tex = tex.get(TEX_ICE);
            d.blend = Blend::Alpha;
        } else {
            d.model = Mat4::translate(c);
            d.tex = tex.get(TEX_CRACKED);
        }
        r.draw(destructibleMeshes_[b.meshIndex], d);
    }
    // Trees with gently swaying canopies (simple animated foliage)
    for (size_t i = 0; i < treeSpots.size(); ++i) {
        const Vec3& t = treeSpots[i];
        float s = 0.9f + 0.25f * float((i * 37) % 7) / 7.f;
        DrawParams d;
        d.model = Mat4::translate(t) * Mat4::rotateY(float(i)) * Mat4::scale({s, s, s});
        d.tex = tex.get(TEX_BARK);
        r.draw(gTrunk, d);
        // hide canopies right next to the camera so they never fill the screen
        if (lenXZ(t - r.eye) < 3.5f && r.eye.y < t.y + 6.f) continue;
        float sway = 0.04f * std::sin(time * 1.3f + i * 0.9f);
        d.model = d.model * Mat4::rotateZ(sway) * Mat4::rotateX(sway * 0.6f);
        d.tex = tex.get(TEX_LEAVES);
        d.alphaTest = true;
        d.cull = false;
        r.draw(gCanopy, d);
    }
    DrawParams v;
    v.tex = tex.get(TEX_VINE);
    v.alphaTest = true;
    r.draw(vines_, v);
    DrawParams g;
    g.tex = tex.get(TEX_LEAVES);
    g.alphaTest = true;
    g.cull = false;
    r.draw(grassTufts_, g);
}

void World::renderWater(Rasterizer& r, const TextureBank& tex, float time) const {
    Mesh w = water_;
    for (auto& v : w.verts) v.p.y += 0.08f * std::sin(time * 1.7f + v.p.x * 0.5f + v.p.z * 0.3f);
    DrawParams d;
    d.tex = tex.get(TEX_WATER);
    d.blend = Blend::Alpha;
    d.depthWrite = false;
    d.cull = false;
    d.uOffset = time * 0.03f;
    d.vOffset = time * 0.015f;
    r.draw(w, d);
}

}  // namespace k64

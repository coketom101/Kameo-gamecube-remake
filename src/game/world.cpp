#include "game/world.h"

#include "render/meshbuild.h"

namespace k64 {
namespace {
float smoothstep(float e0, float e1, float x) {
    float t = saturate((x - e0) / (e1 - e0));
    return t * t * (3 - 2 * t);
}
#define kSun sun_
#define kSunCol sunCol_
#define kAmb amb_

// Pond basin shape (shared by height and water tests).
float pondFactor(float x, float z) {
    float d = std::max(std::fabs(x - 42.f) / 20.f, std::fabs(z - 10.f) / 22.f);
    return smoothstep(1.0f, 0.72f, d);
}

Mesh gTrunk, gCanopy, gTuft;
}  // namespace

// Skyreach Isles (original): rock isles standing out of a sea of cloud.
struct SkyIsle { float x, z, r, h; };
const SkyIsle kSkyIsles[] = {
    {0, 30, 9, 6},     // the Landing (waygate home)
    {0, 0, 8, 7},      // Galeroot isle, in the middle
    {-24, -4, 6, 11},  // Windward isle
    {24, -4, 6, 11},   // Thunderhead isle
    {0, -27, 7, 14},   // the Crown, where the Heartstone rests
};
float skyIsle(float x, float z) {
    float m = 0;
    for (const SkyIsle& s : kSkyIsles) m = std::max(m, smoothstep(s.r + 1.6f, s.r + 0.6f, std::sqrt((x - s.x) * (x - s.x) + (z - s.z) * (z - s.z))));
    if (z > 7.f && z < 23.f) m = std::max(m, smoothstep(2.6f, 1.9f, std::fabs(x)));
    return m;
}

const char* regionName(int r) {
    switch (r) {
        case REGION_GLADE: return "Whisperwood Glade";
        case REGION_HUB: return "Great Tree Hollow";
        case REGION_CAVERNS: return "Crystal Caverns";
        case REGION_RUINS: return "Mossgate Ruins";
        case REGION_FROSTFALL: return "Frostfall Shelf";
        case REGION_HIGHLANDS: return "Molten Highlands";
        case REGION_KEEP: return "Clockspire Keep";
        case REGION_SANCTUM: return "Tidewell Sanctum";
        case REGION_SKY: return "Skyreach Isles";
        case REGION_CITADEL: return "Briarhold";
        default: return "???";
    }
}

float World::waterFactor(float x, float z) const {
    switch (region) {
        case REGION_GLADE: return pondFactor(x, z);
        case REGION_HUB: {
            float d = std::sqrt((x - 14) * (x - 14) + (z + 12) * (z + 12)) / 6.f;
            return smoothstep(1.0f, 0.6f, d);
        }
        case REGION_CAVERNS: {
            float d = std::max(std::fabs(x + 30.f) / 18.f, std::fabs(z - 20.f) / 14.f);
            return smoothstep(1.0f, 0.7f, d);
        }
        case REGION_FROSTFALL: {  // the freezing lake, with the shrine island and a small islet left dry
            float d = std::max(std::fabs(x) / 22.f, std::fabs(z + 18.f) / 14.f);
            float lake = smoothstep(1.0f, 0.85f, d);
            float isl = smoothstep(4.5f, 3.0f, std::sqrt(x * x + (z + 22.f) * (z + 22.f)));
            float islet = smoothstep(2.2f, 1.2f, std::sqrt((x - 13.f) * (x - 13.f) + (z + 10.f) * (z + 10.f)));
            return lake * (1.f - std::max(isl, islet));
        }
        case REGION_HIGHLANDS: {  // a lava river running wall to wall below the Ember Mesa
            return smoothstep(1.0f, 0.85f, std::fabs(z + 14.f) / 12.f);
        }
        case REGION_SANCTUM: {  // a deep flooded basin around the temple island
            float d = std::max(std::fabs(x) / 44.f, std::fabs(z + 6.f) / 30.f);
            float lake = smoothstep(1.0f, 0.85f, d);
            float isl = smoothstep(12.f, 6.f, std::sqrt(x * x + (z + 30.f) * (z + 30.f)));
            return lake * (1.f - isl);
        }
        case REGION_SKY: return 1.f - skyIsle(x, z);  // cloud sea everywhere but the isles
        case REGION_RUINS: {  // flooded east cistern
            float d = std::max(std::fabs(x - 32.f) / 12.f, std::fabs(z + 1.f) / 11.f);
            return smoothstep(1.0f, 0.75f, d);
        }
        default: return 0.f;
    }
}

float World::rawHeight(float x, float z) const {
    if (region == REGION_HUB) {
        float r = std::sqrt(x * x + z * z);
        float h = 0.5f + 0.15f * std::sin(x * 0.3f) * std::cos(z * 0.25f);
        h = lerp(h, -2.5f, waterFactor(x, z));
        if (r > 30.f) h += std::pow(r - 30.f, 1.4f) * 1.6f;  // ring cliff around the hollow
        return h;
    }
    if (region == REGION_FROSTFALL) {
        float h = 0.6f + 0.5f * std::sin(x * 0.15f) * std::cos(z * 0.12f) + 0.2f * std::sin(x * 0.4f + z * 0.25f);
        h = lerp(h, -3.f, waterFactor(x, z));
        float isl = smoothstep(4.5f, 3.0f, std::sqrt(x * x + (z + 22.f) * (z + 22.f)));
        h = lerp(h, 0.9f, isl * smoothstep(1.0f, 0.85f, std::max(std::fabs(x) / 22.f, std::fabs(z + 18.f) / 14.f)));
        float r = std::max(std::fabs(x), std::fabs(z));
        if (r > 50.f) h += std::pow(r - 50.f, 1.5f) * 1.6f;  // snowy ridges
        return h;
    }
    if (region == REGION_HIGHLANDS) {
        float h = 0.8f + 0.35f * std::sin(x * 0.19f) * std::cos(z * 0.14f) + 0.15f * std::sin(x * 0.45f + z * 0.3f);
        h = lerp(h, -3.f, waterFactor(x, z));
        // the Ember Mesa: a sheer 11 m basalt table north of the lava
        h = lerp(h, 11.f + 0.2f * std::sin(x * 0.3f), smoothstep(-28.f, -31.f, z));
        float r = std::max(std::fabs(x), std::fabs(z));
        if (r > 52.f) h += std::pow(r - 52.f, 1.4f) * 1.8f;  // smoking crater walls
        return h;
    }
    if (region == REGION_CITADEL) {
        float h = 0.3f + 0.2f * std::sin(x * 0.25f) * std::cos(z * 0.2f);
        // the Thornpit: a chasm across the whole fortress floor
        h = lerp(h, -20.f, smoothstep(17.f, 16.f, z) * smoothstep(4.f, 5.f, z));  // (terrain grid rows at z 18 and 3 stay up)
        // the inner ward: a raised courtyard behind a 9 m wall
        h = lerp(h, 9.f, smoothstep(-4.5f, -5.5f, z));
        if (std::fabs(x) > 26.f) h += std::pow(std::fabs(x) - 26.f, 1.4f) * 2.f;
        if (z < -56.f) h += std::pow(-56.f - z, 1.4f) * 2.f;
        if (z > 46.f) h += std::pow(z - 46.f, 1.4f) * 2.f;
        return h;
    }
    if (region == REGION_SKY) {
        float h = -20.f;
        for (const SkyIsle& s : kSkyIsles) {
            float d = std::sqrt((x - s.x) * (x - s.x) + (z - s.z) * (z - s.z));
            float top = s.h + 0.25f * std::sin(x * 0.4f) * std::cos(z * 0.35f);
            h = std::max(h, lerp(-20.f, top, smoothstep(s.r + 1.6f, s.r, d)));
        }
        // the Cloudspine: a narrow rock ridge from the Landing to the Galeroot isle
        if (z > 7.f && z < 23.f) h = std::max(h, lerp(-20.f, lerp(7.f, 6.f, (z - 7.f) / 16.f), smoothstep(2.6f, 1.6f, std::fabs(x))));
        return h;
    }
    if (region == REGION_SANCTUM) {
        float h = 0.7f + 0.3f * std::sin(x * 0.2f) * std::cos(z * 0.16f);
        float lake = smoothstep(1.0f, 0.85f, std::max(std::fabs(x) / 44.f, std::fabs(z + 6.f) / 30.f));
        // a deep bed with gentle ripples, so Abysshell has somewhere to walk
        h = lerp(h, -6.f + 0.4f * std::sin(x * 0.3f + z * 0.2f), lake);
        float isl = smoothstep(12.f, 6.f, std::sqrt(x * x + (z + 30.f) * (z + 30.f)));
        h = lerp(h, 1.2f, isl);
        float r = std::max(std::fabs(x), std::fabs(z));
        if (r > 52.f) h += std::pow(r - 52.f, 1.4f) * 1.6f;
        return h;
    }
    if (region == REGION_KEEP) {
        float h = 0.5f + 0.3f * std::sin(x * 0.18f) * std::cos(z * 0.15f) + 0.1f * std::sin(x * 0.5f + z * 0.35f);
        // flagstone road from the gate to the rampart
        h = lerp(h, 0.5f, smoothstep(5.f, 3.f, std::fabs(x)) * smoothstep(-19.f, -15.f, z));
        // the keep's rampart: a sheer 9 m step along the north
        h = lerp(h, 9.f, smoothstep(-20.f, -23.f, z));
        float r = std::max(std::fabs(x), std::fabs(z));
        if (r > 52.f) h += std::pow(r - 52.f, 1.4f) * 1.6f;  // crumbling outer walls
        return h;
    }
    if (region == REGION_RUINS) {
        float h = 0.4f + 0.3f * std::sin(x * 0.21f) * std::cos(z * 0.17f) + 0.15f * std::sin(x * 0.5f + z * 0.3f);
        // flagstone avenue from the south gate to the terrace
        h = lerp(h, 0.3f, smoothstep(6.f, 3.f, std::fabs(x)) * smoothstep(-18.f, -14.f, z));
        // Sanctum terrace: a sheer 6.5 m step along the north (Springhop's Coil Leap)
        h = lerp(h, 6.9f, smoothstep(-21.f, -23.f, z));
        h = lerp(h, -3.f, waterFactor(x, z));
        float r = std::max(std::fabs(x), std::fabs(z));
        if (r > 52.f) h += std::pow(r - 52.f, 1.4f) * 1.5f;  // overgrown outer cliffs
        return h;
    }
    if (region == REGION_CAVERNS) {
        float h = 0.3f + 0.6f * std::sin(x * 0.17f) * std::sin(z * 0.13f) + 0.3f * std::cos(x * 0.41f + z * 0.07f);
        // central mining trench
        h = lerp(h, -1.0f, smoothstep(6.f, 2.f, std::fabs(z + 2.f)) * smoothstep(-10.f, 0.f, x));
        h = lerp(h, -3.f, waterFactor(x, z));
        float r = std::max(std::fabs(x), std::fabs(z));
        if (r > 50.f) h += std::pow(r - 50.f, 1.3f) * 2.0f;  // cave walls
        return h;
    }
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
            if (waterFactor(ctr.x, ctr.z) > 0.05f && ctr.y < 0.9f) m = &terrainSand_;
            if (region != REGION_GLADE) {
                m = &terrainGrass_;
                float rr = std::sqrt(ctr.x * ctr.x + ctr.z * ctr.z);
                if (region == REGION_HUB && ((rr > 10 && rr < 14) || (std::fabs(ctr.x) < 3 && rr < 30) || (std::fabs(ctr.z) < 3 && ctr.x > 0 && rr < 30)))
                    m = &terrainPath_;
                if (region == REGION_CAVERNS && std::fabs(ctr.z + 2.f) < 3.f) m = &terrainPath_;
                if (region == REGION_RUINS && std::fabs(ctr.x) < 4.f && ctr.z > -20.f) m = &terrainPath_;
                if (region == REGION_KEEP && std::fabs(ctr.x) < 4.f && ctr.z > -19.f) m = &terrainPath_;
                if (waterFactor(ctr.x, ctr.z) > 0.05f && ctr.y < 0.9f) m = &terrainSand_;
            }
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

bool World::inWater(float x, float z) const { return waterFactor(x, z) > 0.0f && terrainHeight(x, z) < waterLevel_; }

void World::addRockBox(const Vec3& mn, const Vec3& mx, BoxKind kind) {
    Box b;
    b.mn = mn;
    b.mx = mx;
    b.kind = kind;
    if (kind == BoxKind::Ice) b.hp = b.maxHp = 6.f;
    if (kind == BoxKind::Cracked || kind == BoxKind::Obsidian) b.hp = b.maxHp = 1.f;
    boxes.push_back(b);
}

void World::addGate(const Vec3& pos, float yaw, int to, int arrival, int needHeartstone) {
    Vec3 side{std::cos(yaw), 0, -std::sin(yaw)};
    float g = terrainHeight(pos.x, pos.z);
    for (int s = -1; s <= 1; s += 2) {
        Vec3 c = pos + side * (2.2f * s);
        addRockBox({c.x - 0.5f, g - 1, c.z - 0.5f}, {c.x + 0.5f, g + 4.5f, c.z + 0.5f});
    }
    Vec3 c0 = pos - side * 2.7f, c1 = pos + side * 2.7f;
    addRockBox({std::min(c0.x, c1.x) - 0.5f, g + 4.5f, std::min(c0.z, c1.z) - 0.5f},
               {std::max(c0.x, c1.x) + 0.5f, g + 5.3f, std::max(c0.z, c1.z) + 0.5f});
    Portal p;
    p.pos = {pos.x, g, pos.z};
    p.to = to;
    p.arrival = arrival;
    p.needHeartstone = needHeartstone;
    p.yaw = yaw;
    portals.push_back(p);
}

void World::build(const TextureBank& tex, Region r) {
    region = r;
    sun_ = normalize(Vec3{0.45f, 0.8f, 0.35f});
    sunCol_ = {0.80f, 0.74f, 0.62f};
    amb_ = {0.42f, 0.45f, 0.58f};
    skyTop = {0.28f, 0.48f, 0.88f};
    horizon = {0.78f, 0.86f, 0.95f};
    fogNear = 45;
    fogFar = 140;
    underground = false;
    hasBoss = hasHeartstone = hasHeartbloom = false;
    waterX0_ = 20; waterX1_ = 64; waterZ0_ = -14; waterZ1_ = 34;
    if (r == REGION_CAVERNS) {
        sun_ = normalize(Vec3{0.2f, 1.0f, 0.1f});
        sunCol_ = {0.35f, 0.3f, 0.5f};
        amb_ = {0.32f, 0.3f, 0.45f};
        skyTop = {0.02f, 0.01f, 0.05f};
        horizon = {0.10f, 0.08f, 0.20f};
        fogNear = 12;
        fogFar = 60;
        underground = true;
        waterX0_ = -50; waterX1_ = -10; waterZ0_ = 4; waterZ1_ = 36;
    } else if (r == REGION_FROSTFALL) {
        // pale winter light on a snowy highland shelf
        sun_ = normalize(Vec3{0.3f, 0.7f, -0.5f});
        sunCol_ = {0.85f, 0.88f, 0.95f};
        amb_ = {0.55f, 0.6f, 0.72f};
        skyTop = {0.45f, 0.6f, 0.85f};
        horizon = {0.88f, 0.92f, 0.98f};
        fogNear = 30;
        fogFar = 110;
        waterX0_ = -24; waterX1_ = 24; waterZ0_ = -34; waterZ1_ = -2;
    } else if (r == REGION_HIGHLANDS) {
        // smoky dusk over a volcanic upland, lit from below by the lava
        sun_ = normalize(Vec3{0.5f, 0.6f, 0.4f});
        sunCol_ = {0.95f, 0.6f, 0.4f};
        amb_ = {0.5f, 0.36f, 0.34f};
        skyTop = {0.3f, 0.16f, 0.18f};
        horizon = {0.85f, 0.45f, 0.28f};
        fogNear = 35;
        fogFar = 115;
        waterX0_ = -56; waterX1_ = 56; waterZ0_ = -27; waterZ1_ = -1;
    } else if (r == REGION_SANCTUM) {
        // cool sea light filtering through spray
        sun_ = normalize(Vec3{0.3f, 0.8f, 0.4f});
        sunCol_ = {0.7f, 0.82f, 0.85f};
        amb_ = {0.4f, 0.52f, 0.58f};
        skyTop = {0.2f, 0.45f, 0.6f};
        horizon = {0.7f, 0.85f, 0.88f};
        fogNear = 35;
        fogFar = 120;
        waterX0_ = -48; waterX1_ = 48; waterZ0_ = -38; waterZ1_ = 26;
    } else if (r == REGION_SKY) {
        // bright high-altitude sun over a sea of cloud
        sun_ = normalize(Vec3{0.35f, 0.85f, 0.4f});
        sunCol_ = {0.95f, 0.9f, 0.8f};
        amb_ = {0.5f, 0.56f, 0.7f};
        skyTop = {0.2f, 0.42f, 0.9f};
        horizon = {0.92f, 0.94f, 1.0f};
        fogNear = 50;
        fogFar = 150;
        waterX0_ = -64; waterX1_ = 64; waterZ0_ = -60; waterZ1_ = 60;
    } else if (r == REGION_CITADEL) {
        // a bruised violet dusk over the blighted fortress
        sun_ = normalize(Vec3{-0.3f, 0.6f, 0.5f});
        sunCol_ = {0.75f, 0.6f, 0.75f};
        amb_ = {0.42f, 0.34f, 0.48f};
        skyTop = {0.16f, 0.08f, 0.22f};
        horizon = {0.5f, 0.32f, 0.46f};
        fogNear = 30;
        fogFar = 110;
    } else if (r == REGION_KEEP) {
        // a grey, thundery sky over a ruined clockwork castle
        sun_ = normalize(Vec3{-0.4f, 0.75f, 0.45f});
        sunCol_ = {0.7f, 0.72f, 0.8f};
        amb_ = {0.45f, 0.47f, 0.56f};
        skyTop = {0.24f, 0.28f, 0.4f};
        horizon = {0.62f, 0.66f, 0.74f};
        fogNear = 35;
        fogFar = 120;
    } else if (r == REGION_RUINS) {
        // late-afternoon amber light over overgrown stone
        sun_ = normalize(Vec3{-0.6f, 0.55f, 0.3f});
        sunCol_ = {0.95f, 0.72f, 0.48f};
        amb_ = {0.45f, 0.42f, 0.52f};
        skyTop = {0.35f, 0.42f, 0.72f};
        horizon = {0.98f, 0.78f, 0.58f};
        fogNear = 40;
        fogFar = 120;
        waterX0_ = 18; waterX1_ = 46; waterZ0_ = -14; waterZ1_ = 12;
    } else if (r == REGION_HUB) {
        sunCol_ = {0.85f, 0.75f, 0.6f};
        horizon = {0.9f, 0.85f, 0.75f};
        waterX0_ = 6; waterX1_ = 22; waterZ0_ = -20; waterZ1_ = -4;
    }
    terrainGrass_.clear(); terrainPath_.clear(); terrainSand_.clear();
    buildTerrain();
    boxes.clear();
    portals.clear(); arrivals.clear(); npcs.clear(); pedestals.clear(); crystals.clear(); cageSpots.clear();
    motes.clear(); enemySpawns.clear(); treeSpots.clear();
    crystalMesh_.clear(); bigTree_.clear(); bigCanopy_.clear(); braziers.clear(); updrafts.clear(); digSpots.clear(); rods.clear(); currents.clear(); plates.clear(); vanes.clear();
    liftBox = -1;
    lava = r == REGION_HIGHLANDS;
    cloudSea = r == REGION_SKY;
    pitY = r == REGION_CITADEL ? -3.f : -1e9f;
    food.clear();
    if (r == REGION_HUB) buildHub();
    else if (r == REGION_CAVERNS) buildCaverns();
    else if (r == REGION_RUINS) buildRuins();
    else if (r == REGION_FROSTFALL) buildFrostfall();
    else if (r == REGION_HIGHLANDS) buildHighlands();
    else if (r == REGION_KEEP) buildKeep();
    else if (r == REGION_SANCTUM) buildSanctum();
    else if (r == REGION_SKY) buildSky();
    else if (r == REGION_CITADEL) buildCitadel();
    else buildGlade();
    buildBoxMeshes();
    buildDecor(tex);
}

void World::buildGlade() {
    hasBoss = hasHeartstone = hasHeartbloom = true;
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
    // Waygate home to the Great Tree Hollow, beside the spawn point.
    addGate({-10, 0, 56}, 0.f, REGION_HUB, 0, -1);

    playerSpawn = {0, 0, 50};
    playerSpawn.y = terrainHeight(playerSpawn.x, playerSpawn.z);
    arrivals.push_back({{-10, terrainHeight(-10, 52), 52}, 0.f});
    gladeSpots();
}

void World::buildHub() {
    // Great Tree Hollow: a ringed clearing around the Great Tree (original design).
    Prim p;
    p.uvScale = 0.25f;
    p.color = {0.95f, 0.85f, 0.7f};
    addCylinder(bigTree_, 5.f, 3.6f, 22.f, 12, p);
    for (int i = 0; i < 6; ++i) {  // roots
        float a = i * kPi / 3;
        Prim rp = p;
        rp.xf = Mat4::translate({std::cos(a) * 4.5f, 0, std::sin(a) * 4.5f}) * Mat4::rotateY(-a) * Mat4::rotateZ(-1.1f);
        addCylinder(bigTree_, 1.2f, 0.3f, 4.f, 6, rp);
    }
    // Broad canopy: overlapping leaf clumps high above the hollow.
    Rng crng(0x7EE);
    Prim lp;
    lp.uvScale = 0.2f;
    lp.color = {0.75f, 0.95f, 0.7f};
    lp.xf = Mat4::translate({0, 23.f, 0}) * Mat4::scale({1.f, 0.55f, 1.f});
    addSphere(bigCanopy_, 9.f, 10, 6, lp);
    for (int i = 0; i < 7; ++i) {
        float a = i * 2 * kPi / 7 + crng.range(0, 0.4f);
        float rr = crng.range(7.f, 10.f);
        lp.xf = Mat4::translate({std::cos(a) * rr, crng.range(19.f, 22.f), std::sin(a) * rr}) * Mat4::scale({1.f, 0.6f, 1.f});
        addSphere(bigCanopy_, crng.range(4.5f, 6.f), 8, 5, lp);
    }
    bakeLighting(bigTree_, kSun, kSunCol, kAmb);
    bakeLighting(bigCanopy_, kSun, kSunCol, kAmb);
    addRockBox({-3.9f, -1, -3.9f}, {3.9f, 22, 3.9f});  // trunk collider (the trunk mesh draws it)
    boxes.back().hidden = true;
    treeSpots.clear();
    // Heartstone pedestals in a ring around the tree.
    for (int i = 0; i < 8; ++i) {
        float a = i * kPi / 4 + kPi / 8;
        Vec3 c{std::cos(a) * 8.5f, 0, std::sin(a) * 8.5f};
        c.y = terrainHeight(c.x, c.z);
        addRockBox({c.x - 0.6f, c.y - 1, c.z - 0.6f}, {c.x + 0.6f, c.y + 1.0f, c.z + 0.6f});
        pedestals.push_back(c + Vec3{0, 1.0f, 0});
    }
    // Waygates: south = glade, east = caverns (needs the Forest Heartstone), others dormant.
    addGate({0, 0, 26}, 0.f, REGION_GLADE, 0, -1);
    addGate({26, 0, 0}, kPi / 2, REGION_CAVERNS, 0, REGION_GLADE);
    addGate({0, 0, -26}, 0.f, REGION_RUINS, 0, REGION_CAVERNS);
    addGate({-26, 0, 0}, kPi / 2, REGION_FROSTFALL, 0, REGION_RUINS);
    addGate({18.4f, 0, 18.4f}, kPi / 4, REGION_HIGHLANDS, 0, REGION_FROSTFALL);  // south-east
    addGate({-18.4f, 0, -18.4f}, kPi / 4, REGION_KEEP, 0, REGION_HIGHLANDS);      // north-west
    addGate({18.4f, 0, -18.4f}, -kPi / 4, REGION_SANCTUM, 0, REGION_KEEP);        // north-east
    addGate({0, 0, -5.2f}, 0.f, REGION_SKY, 0, kNeedAllSeven);                    // the Skyroot door in the trunk
    addGate({0, 0, 5.2f}, 0.f, REGION_CITADEL, 0, kNeedAllEight);                  // the Rootgate, south side of the trunk
    arrivals.push_back({{0, terrainHeight(0, 21), 21}, 0.f});              // from glade
    arrivals.push_back({{21, terrainHeight(21, 0), 0}, kPi / 2});          // from caverns (face west)
    arrivals.push_back({{0, terrainHeight(0, -21), -21}, kPi});            // from ruins (face south)
    arrivals.push_back({{-21, terrainHeight(-21, 0), 0}, -kPi / 2});       // from frostfall (face east)
    arrivals.push_back({{15.5f, terrainHeight(15.5f, 15.5f), 15.5f}, kPi / 4});  // from highlands (face the tree)
    arrivals.push_back({{-15.5f, terrainHeight(-15.5f, -15.5f), -15.5f}, -3 * kPi / 4});  // from the keep
    arrivals.push_back({{13, terrainHeight(13, -19.5f), -19.5f}, kPi - 0.6f});  // from the sanctum (clear of the pond)
    arrivals.push_back({{0, terrainHeight(0, -8.6f), -8.6f}, 0.f});              // from the Skyreach Isles
    arrivals.push_back({{0, terrainHeight(0, 8.6f), 8.6f}, kPi});                // from Briarhold
    playerSpawn = arrivals[0].first;
    npcs.push_back({{6, terrainHeight(6, 14), 14}, 0.6f, 0});  // Warden Olm
    motes = {{-12, terrainHeight(-12, -12) + 0.8f, -12}, {14, -1.6f, -12}, {-16, terrainHeight(-16, 10) + 0.8f, 10}};
    food = {{-18, terrainHeight(-18, -4) + 0.3f, -4}, {12, terrainHeight(12, 16) + 0.3f, 16}};
    digSpots = {{-12, terrainHeight(-12, -22), -22}, {22, terrainHeight(22, 8), 8}};
    // Mossback Spire: a rock lookout whose east face only Clingtail can scale.
    addRockBox({-20, -1, 13}, {-14, 9, 19});
    addRockBox({-14, -1, 14}, {-13.6f, 9, 18}, BoxKind::Moss);
    motes.push_back({-15.5f, 9.8f, 14.5f});
    food.push_back({-15.5f, 9.3f, 17.5f});
    cageSpringhop = {-18, 9, 16.5f};
    cageSpots = {{cageSpringhop, 8 /* FORM_SPRINGHOP */}};
    // Thunder Perch: a sheer rock column too tall for a jump or a gust; Springhop leaps it.
    float py = terrainHeight(-8, -14);
    addRockBox({-10, -1, -16}, {-6, py + 6.3f, -12});
    motes.push_back({-8, py + 7.1f, -14});
    food.push_back({-7, py + 6.6f, -13});
}

void World::buildCaverns() {
    // Crystal Caverns, first chamber (work in progress).
    playerSpawn = {44, 0, -2};
    playerSpawn.y = terrainHeight(44, -2);
    arrivals.push_back({playerSpawn, kPi / 2});
    addGate({48, 0, -2}, kPi / 2, REGION_HUB, 1, -1);
    // mine-cart rail ledges and pillars
    addRockBox({10, -1, -14}, {16, 2.4f, -8}, BoxKind::Ledge);
    addRockBox({-6, -1, -16}, {0, 4.0f, -10}, BoxKind::Ledge);
    addRockBox({-22, -1, -18}, {-16, 5.6f, -12}, BoxKind::Ledge);
    addRockBox({-2, -1, 10}, {4, 9, 16});
    addRockBox({20, -1, 20}, {26, 7, 26});
    addRockBox({26, -1, 21}, {26.4f, 7, 25}, BoxKind::Moss);  // Clingtail can scale it
    // North-east grotto sealed with ice (Emberclaw). Clingtail is caged inside.
    addRockBox({30, -1, 30}, {32, 8, 46});
    addRockBox({46, -1, 30}, {48, 8, 46});
    addRockBox({30, -1, 46}, {48, 8, 48});
    addRockBox({32, -1, 30}, {37, 8, 32});
    addRockBox({37, -1, 30}, {41, 7.5f, 32}, BoxKind::Ice);
    addRockBox({41, -1, 30}, {46, 8, 32});
    // South-east side gallery sealed by cracked rock (Stonehorn). Magmaback is caged inside.
    addRockBox({28, -1, -16}, {36, 8, -14});
    addRockBox({36, -1, -16}, {40, 7.5f, -14}, BoxKind::Cracked);
    addRockBox({40, -1, -16}, {48, 8, -14});
    addRockBox({28, -1, -36}, {30, 8, -16});
    addRockBox({46, -1, -36}, {48, 8, -16});
    addRockBox({28, -1, -38}, {48, 8, -36});
    cageMagmaback = {38, terrainHeight(38, -27), -27};
    // Lumen Alcove: a 10 m crystal pillar against the west wall, reached by phantom
    // steps that only exist while Lumisprite glows.
    addRockBox({-48, -1, -20}, {-42, 10, -14});
    for (int i = 0; i < 6; ++i) {
        float x = -26.f - 2.6f * i, top = 1.5f + 1.5f * i;
        addRockBox({x - 1, top - 0.5f, -18}, {x + 1, top, -16}, BoxKind::Phantom);
    }
    cageClingtail = {39, terrainHeight(39, 39), 39};
    cageSpots = {{cageMagmaback, 6 /* FORM_MAGMABACK */}, {cageClingtail, 7 /* FORM_CLINGTAIL */}};
    // North-west Heartstone chamber sealed by an obsidian barrier (only a Quake Slam breaks it).
    addRockBox({-48, -1, -30}, {-40, 9, -28});
    addRockBox({-40, -1, -30}, {-36, 8.5f, -28}, BoxKind::Obsidian);
    addRockBox({-36, -1, -30}, {-28, 9, -28});
    addRockBox({-30, -1, -48}, {-28, 9, -30});
    addRockBox({-48, -1, -48}, {-46, 9, -30});
    addRockBox({-48, -1, -50}, {-28, 9, -48});
    heartstone = {-38, terrainHeight(-38, -45) + 1.2f, -45};
    golemPos = {-38, terrainHeight(-38, -38), -38};
    hasHeartstone = true;
    Rng rng(0xC4A7E);
    for (int i = 0; i < 14; ++i) {
        float x = rng.range(-44, 44), z = rng.range(-44, 44);
        if (waterFactor(x, z) > 0 || std::fabs(z + 2) < 5) continue;
        crystals.push_back({x, terrainHeight(x, z) - 0.2f, z});
    }
    Prim c;
    c.uvScale = 0;
    c.color = {0.8f, 0.85f, 1.0f};
    for (int k = 0; k < 4; ++k) {
        c.xf = Mat4::rotateY(k * 1.6f) * Mat4::rotateZ(0.25f * (k % 2 ? 1 : -1)) * Mat4::translate({0.3f * k - 0.4f, 0, 0});
        addCylinder(crystalMesh_, 0.45f, 0.0f, 2.2f + 0.5f * k, 5, c, false);
    }
    auto onGround = [&](float x, float z, float lift = 0.8f) { return Vec3{x, terrainHeight(x, z) + lift, z}; };
    food = {onGround(24, 4, 0.3f), onGround(-8, 4, 0.3f), onGround(38, -30, 0.3f), onGround(-24, -8, 0.3f), {-46.5f, 10.3f, -18.5f}};
    motes = {onGround(30, -2), onGround(20, -2), onGround(5, -2), {13, 3.2f, -11}, {-3, 4.8f, -13}, {-19, 6.4f, -15},
             {1, 9.8f, 13}, onGround(32, -30), {-30, -2.0f, 20}, {23, 7.8f, 23}, onGround(43, 42), {-45, 10.8f, -17}, {-43.5f, 10.8f, -15}};
    enemySpawns = {onGround(10, 6, 0), onGround(-12, -6, 0), onGround(-20, 30, 0)};
}

void World::buildRuins() {
    // Mossgate Ruins (original): an overgrown courtyard city under amber light.
    auto onGround = [&](float x, float z, float lift = 0.f) { return Vec3{x, terrainHeight(x, z) + lift, z}; };
    playerSpawn = onGround(0, 44);
    arrivals.push_back({playerSpawn, 0.f});
    addGate({0, 0, 50}, 0.f, REGION_HUB, 2, -1);
    // Entrance courtyard: toppled columns.
    const float cols[][2] = {{-10, 40}, {10, 40}, {-10, 32}, {10, 32}, {-16, 36}, {16, 36}};
    for (int i = 0; i < 6; ++i) {
        float x = cols[i][0], z = cols[i][1], g = terrainHeight(x, z);
        float hgt = i < 4 ? 4.5f - 1.2f * (i % 3) : 1.2f;  // some whole, some broken stumps
        addRockBox({x - 0.8f, g - 1, z - 0.8f}, {x + 0.8f, g + hgt, z + 0.8f});
    }
    // The Long Wall: a cracked breach in the middle (Stonehorn), moss on the east end (Clingtail).
    addRockBox({-40, -1, 24}, {-2, 7, 26});
    addRockBox({-2, -1, 24}, {2, 6.5f, 26}, BoxKind::Cracked);
    addRockBox({2, -1, 24}, {40, 7, 26});
    addRockBox({30, -1, 26}, {34, 7, 26.4f}, BoxKind::Moss);
    // Plaza: a broken arcade and a raised dais.
    for (int i = 0; i < 4; ++i) addRockBox({-26.f + 2.f, -1, 14.f - 8.f * i}, {-24.f + 2.f, 5.f, 15.5f - 8.f * i});
    addRockBox({-24, 4.6f, -12}, {-22, 5.4f, 15.5f}, BoxKind::Ledge);  // arcade lintel walkway
    addRockBox({-8, -1, -4}, {8, 1.0f, 4}, BoxKind::Ledge);           // dais
    // Sanctum on the terrace: walls, with a rune seal over the doorway.
    float ty = terrainHeight(0, -34);
    // Retaining wall: hides the terrain step and gives a flat lip to land on.
    addRockBox({-52, -1, -24}, {52, ty, -21});
    addRockBox({-12, ty - 1, -44}, {-10, ty + 6, -30});
    addRockBox({10, ty - 1, -44}, {12, ty + 6, -30});
    addRockBox({-12, ty - 1, -46}, {12, ty + 6, -44});
    addRockBox({-10, ty - 1, -30}, {-2.5f, ty + 6, -28});
    addRockBox({2.5f, ty - 1, -30}, {10, ty + 6, -28});
    addRockBox({-2.5f, ty - 1, -29.6f}, {2.5f, ty + 5, -28.4f}, BoxKind::Rune);
    heartstone = {0, ty + 1.2f, -40};
    hasHeartstone = true;
    cageSpots = {{{-6, ty, -38}, 9 /* FORM_LUMISPRITE */}};
    // Rune braziers: courtyard (ground), Long Wall top (via moss), terrace (via Coil Leap).
    braziers = {onGround(-6, 30), {36, 7.0f, 25}, onGround(-14, -26)};
    for (const Vec3& b : braziers) addRockBox({b.x - 0.5f, b.y - 1, b.z - 0.5f}, {b.x + 0.5f, b.y + 0.9f, b.z + 0.5f});
    motes = {onGround(0, 36, 0.8f), onGround(-14, 44, 0.8f), onGround(14, 44, 0.8f), onGround(-20, 30, 0.8f),
             {20, 7.8f, 25}, {-20, 7.8f, 25},                                  // Long Wall top
             onGround(0, 0, 1.8f), {-23, 6.2f, 0}, {-23, 6.2f, -8},           // dais, lintel walkway
             {32, -2.4f, -1},                                                  // cistern floor (dive)
             onGround(-6, -26, 0.8f), onGround(14, -36, 0.8f)};               // terrace
    food = {onGround(12, 18, 0.3f), onGround(-30, -4, 0.3f), {38, 7.3f, 25}, onGround(6, -38, 0.3f)};
    enemySpawns = {onGround(8, 36), onGround(-12, 8), onGround(12, -8), onGround(-4, 14)};
}

void World::buildFrostfall() {
    // Frostfall Shelf (original): a snowy highland around a freezing lake.
    auto onGround = [&](float x, float z, float lift = 0.f) { return Vec3{x, terrainHeight(x, z) + lift, z}; };
    playerSpawn = onGround(0, 38);
    arrivals.push_back({playerSpawn, 0.f});
    addGate({0, 0, 44}, 0.f, REGION_HUB, 3, -1);
    // Wind-carved rocks and a frozen-over shrine on the island.
    const float rocks[][3] = {{-14, 24, 3.5f}, {16, 28, 2.5f}, {-24, 6, 4.5f}, {26, 2, 3.f}, {-6, 14, 1.5f}};
    for (const auto& k : rocks) {
        float g = terrainHeight(k[0], k[1]);
        addRockBox({k[0] - 1.5f, g - 1, k[1] - 1.5f}, {k[0] + 1.5f, g + k[2], k[1] + 1.5f});
    }
    float iy = terrainHeight(0, -22);
    for (int s = -1; s <= 1; s += 2) addRockBox({s * 2.2f - 0.4f, iy - 1, -24.4f}, {s * 2.2f + 0.4f, iy + 3.2f, -23.6f});
    addRockBox({-2.6f, iy + 3.2f, -24.4f}, {2.6f, iy + 3.8f, -23.6f});
    heartstone = {0, iy + 1.2f, -22};
    hasHeartstone = true;
    cageSpots = {{onGround(-14, 20), 10 /* FORM_FROSTMAW */}};
    motes = {onGround(0, 30, 0.8f), onGround(-8, 26, 0.8f), onGround(8, 22, 0.8f), onGround(20, 16, 0.8f),
             onGround(-20, 12, 0.8f), onGround(-28, -10, 0.8f), onGround(28, -14, 0.8f),
             onGround(13, -10, 0.8f),                       // the islet (floes)
             onGround(-2.5f, -20, 0.8f), onGround(2.5f, -20, 0.8f)};  // shrine island
    food = {onGround(10, 32, 0.3f), onGround(-24, 0, 0.3f), onGround(13, -10.5f, 0.3f)};
    enemySpawns = {onGround(12, 18), onGround(-12, 8), onGround(22, -6)};
}

void World::buildHighlands() {
    // Molten Highlands (original): a volcanic upland split by a river of lava. The Ember
    // Heartstone sits on the Ember Mesa beyond it, reachable only on Pyrowing's updrafts.
    hasHeartstone = true;
    auto onGround = [&](float x, float z, float lift = 0.f) { return Vec3{x, terrainHeight(x, z) + lift, z}; };
    playerSpawn = onGround(0, 38);
    arrivals.push_back({playerSpawn, 0.f});
    addGate({0, 0, 44}, 0.f, REGION_HUB, 4, -1);
    // Low basalt boulders on the south shore (kept under 2.5 m so nothing glides to the mesa).
    const float rocks[][3] = {{-16, 24, 2.2f}, {18, 26, 1.8f}, {-28, 10, 2.4f}, {30, 6, 2.f}, {8, 14, 1.2f}};
    for (const auto& k : rocks) {
        float g = terrainHeight(k[0], k[1]);
        addRockBox({k[0] - 1.4f, g - 1, k[1] - 1.4f}, {k[0] + 1.4f, g + k[2], k[1] + 1.4f});
    }
    // Two beacon columns stand in the lava; their braziers are too far for any breath.
    for (int s = -1; s <= 1; s += 2) {
        float x = 18.f * s;
        addRockBox({x - 1.2f, -4, -13.2f}, {x + 1.2f, 3.5f, -10.8f});
        braziers.push_back({x, 3.5f, -12});
    }
    // The Cinder Stack: a lone basalt pillar mid-river.
    addRockBox({-2, -4, -18}, {2, 6.f, -14});
    // Updrafts: the Ember Vent always blows; the Great Vent wakes when both beacons burn.
    updrafts.push_back({{-6, -3, -7.5f}, 2.2f, 10.f, false, true});
    updrafts.push_back({{6, -3, -21.f}, 2.4f, 15.f, true, false});
    // The Wyrm's Stair: cooled coils stepping from the mesa down to the south shore (after the boss).
    for (int i = 0; i < 11; ++i) {
        float z0 = -31.5f + i * 2.6f, top = 10.8f - i * 0.95f;
        addRockBox({-16.f, -4.f, z0}, {-12.f, top, z0 + 2.6f}, BoxKind::Crust);
    }
    // Shrine on the mesa.
    float my = terrainHeight(0, -42);
    for (int s = -1; s <= 1; s += 2) addRockBox({s * 2.4f - 0.4f, my - 1, -44.4f}, {s * 2.4f + 0.4f, my + 3.4f, -43.6f});
    addRockBox({-2.8f, my + 3.4f, -44.4f}, {2.8f, my + 4.0f, -43.6f});
    heartstone = {0, my + 1.2f, -42};
    cageSpots = {{onGround(-12, 28), 11 /* FORM_PYROWING */}, {onGround(9, -38), 12 /* FORM_BURROWFANG */}};
    // Ash Hollow: a stockade of tall stakes with no gate. Burrowfang tunnels under it.
    {
        float g = terrainHeight(34, 22) - 1.5f, t = terrainHeight(34, 22) + 8.5f;
        addRockBox({29.7f, g, 16.7f}, {38.3f, t, 17.3f}, BoxKind::Palisade);
        addRockBox({29.7f, g, 26.7f}, {38.3f, t, 27.3f}, BoxKind::Palisade);
        addRockBox({29.7f, g, 17.3f}, {30.3f, t, 26.7f}, BoxKind::Palisade);
        addRockBox({37.7f, g, 17.3f}, {38.3f, t, 26.7f}, BoxKind::Palisade);
    }
    digSpots = {onGround(35.5f, 23.5f), onGround(-34, 30)};
    motes = {onGround(0, 30, 0.8f), onGround(-8, 22, 0.8f), onGround(10, 20, 0.8f), onGround(-24, 4, 0.8f),
             onGround(26, 0, 0.8f), onGround(-40, 20, 0.8f),
             {0, 6.8f, -16},                                  // on the Cinder Stack
             {-6, 8.5f, -7.5f},                               // high in the Ember Vent
             onGround(-6, -38, 0.8f), onGround(6, -38, 0.8f),   // on the mesa
             onGround(33, 21, 0.8f)};                           // inside Ash Hollow
    food = {onGround(14, 32, 0.3f), onGround(-30, 22, 0.3f), {1, 6.3f, -15}};
    enemySpawns = {onGround(12, 18), onGround(-14, 10), onGround(20, 4)};
}

void World::buildKeep() {
    // Clockspire Keep (original): a ruined clockwork castle. Its machines are dead; Stormtail
    // carries lightning from rod to rod to wake them. See WORLD_DESIGN.md.
    hasHeartstone = true;
    auto onGround = [&](float x, float z, float lift = 0.f) { return Vec3{x, terrainHeight(x, z) + lift, z}; };
    playerSpawn = onGround(0, 38);
    arrivals.push_back({playerSpawn, 0.f});
    addGate({0, 0, 44}, 0.f, REGION_HUB, 5, -1);
    // Broken courtyard walls and fallen masonry (low, so nothing climbs the rampart from them).
    const float rubble[][4] = {{-20, 4, 3, 1.8f}, {22, 10, 2.5f, 1.4f}, {14, 28, 2, 1.2f}, {-12, 30, 2.5f, 2.f}};
    for (const auto& k : rubble) {
        float g = terrainHeight(k[0], k[1]);
        addRockBox({k[0] - k[2], g - 1, k[1] - 1.2f}, {k[0] + k[2], g + k[3], k[1] + 1.2f});
    }
    // The Old Stable: a gateless stockade. Stormtail is caged inside (Burrowfang digs in).
    {
        float g = terrainHeight(-30, 20) - 1.5f, t = terrainHeight(-30, 20) + 8.5f;
        addRockBox({-34.3f, g, 15.7f}, {-25.7f, t, 16.3f}, BoxKind::Palisade);
        addRockBox({-34.3f, g, 23.7f}, {-25.7f, t, 24.3f}, BoxKind::Palisade);
        addRockBox({-34.3f, g, 16.3f}, {-33.7f, t, 23.7f}, BoxKind::Palisade);
        addRockBox({-26.3f, g, 16.3f}, {-25.7f, t, 23.7f}, BoxKind::Palisade);
    }
    cageSpots = {{onGround(-30, 20), 13 /* FORM_STORMTAIL */}};
    // Lightning rods up the rampart to the Lift Dynamo, then up the Clock Spire to the Gate Dynamo.
    rods = {{{0, 4.f, -6}, -1}, {{0, 7.5f, -13}, -1}, {{0, 10.5f, -19}, -1}, {{0, 11.8f, -25.5f}, 0},
            {{-7, 13.f, -24.5f}, -1}, {{-7, 17.f, -26.8f}, -1}, {{-7, 22.8f, -31}, 1}};
    addRockBox({-0.8f, 8.f, -26.3f}, {0.8f, 10.6f, -24.7f});  // Lift Dynamo housing
    // The rampart's stone face, with a gap for the Gear Lift shaft and merlons along the top.
    addRockBox({-56, -1, -21.f}, {11.6f, 9.f, -20.f});
    addRockBox({16.4f, -1, -21.f}, {56, 9.f, -20.f});
    for (float x = -50; x <= 50; x += 4.f) {
        if (x > 9.f && x < 18.f) continue;
        addRockBox({x - 0.7f, 9.f, -20.5f}, {x + 0.7f, 10.2f, -20.f});
    }
    addRockBox({-9.5f, 8.f, -33.5f}, {-4.5f, 21.5f, -28.5f});  // the Clock Spire
    // The Gear Lift: rests at courtyard level until the Lift Dynamo is charged.
    liftLow = terrainHeight(14, -17) + 0.3f;
    liftHigh = 9.2f;
    addRockBox({12, liftLow - 1.2f, -22.5f}, {16, liftLow, -18.5f}, BoxKind::Lift);
    liftBox = int(boxes.size()) - 1;
    // The keep hall: 9 m walls; its bronze gate opens when both dynamos are charged.
    const float wy = 8.f, wt = 18.f;
    addRockBox({8, wy, -48.4f}, {24, wt, -47.6f});
    addRockBox({7.6f, wy, -48}, {8.4f, wt, -36}, BoxKind::Solid);
    addRockBox({23.6f, wy, -48}, {24.4f, wt, -36}, BoxKind::Solid);
    addRockBox({8, wy, -36.4f}, {14, wt, -35.6f});
    addRockBox({18, wy, -36.4f}, {24, wt, -35.6f});
    addRockBox({14, 15.f, -36.4f}, {18, wt, -35.6f});
    addRockBox({14, wy, -36.2f}, {18, 15.f, -35.8f}, BoxKind::Gate);
    const float hallFloor = terrainHeight(16, -42);  // flagstone floor inside the hall
    addRockBox({8.4f, hallFloor - 0.5f, -47.6f}, {23.6f, hallFloor + 0.06f, -36.4f});
    heartstone = {16, terrainHeight(16, -42) + 1.2f, -42};
    motes = {onGround(0, 30, 0.8f), onGround(-8, 20, 0.8f), onGround(10, 16, 0.8f), onGround(-20, 0, 0.8f),
             onGround(24, -2, 0.8f),
             {0, 8.7f, -13}, {0, 11.7f, -19},              // at the rod tips
             onGround(-6, -40, 0.8f), {-7, 22.3f, -30.f},  // keep yard, top of the spire
             onGround(-28, 22, 0.8f)};                     // inside the Old Stable
    food = {onGround(16, 32, 0.3f), onGround(-22, -8, 0.3f), onGround(4, -44, 0.3f)};
    enemySpawns = {onGround(12, 18), onGround(-14, 8), onGround(18, -6)};
    digSpots = {onGround(-31.5f, 18.5f), onGround(26, 24)};
}

void World::buildSanctum() {
    // Tidewell Sanctum (original): a drowned temple basin. Three heavy plates on the lake bed
    // open the Tide Gate; only Abysshell is heavy enough to walk the bed and press them.
    hasHeartstone = true;
    auto onGround = [&](float x, float z, float lift = 0.f) { return Vec3{x, terrainHeight(x, z) + lift, z}; };
    playerSpawn = onGround(0, 38);
    arrivals.push_back({playerSpawn, 0.f});
    addGate({0, 0, 44}, 0.f, REGION_HUB, 6, -1);
    // Drowned colonnade: broken pillars rising out of the water.
    const float cols[][2] = {{-14, 6}, {14, 6}, {-14, -12}, {14, -12}, {-26, -2}, {26, -2}};
    for (const auto& c : cols) addRockBox({c[0] - 0.8f, -7, c[1] - 0.8f}, {c[0] + 0.8f, 1.5f + 0.5f * float(int(c[0]) % 3), c[1] + 0.8f});
    // The Undertow: a walled channel to the east with a fierce current flowing out of it.
    addRockBox({24, -7, -16.6f}, {40, 3, -16}, BoxKind::Solid);
    addRockBox({24, -7, -12}, {40, 3, -11.4f}, BoxKind::Solid);
    addRockBox({40, -7, -16.6f}, {40.6f, 3, -11.4f}, BoxKind::Solid);
    currents.push_back({{24, -8, -16}, {40, 1.5f, -12}, {-16, 0, 0}});
    // Heavy plates on the bed: open water, the west hollow, the end of the Undertow.
    plates = {onGround(12, -2), onGround(-24, -14), onGround(37.5f, -14)};
    // The temple on the island: tall walls and the Tide Gate facing south.
    float iy = terrainHeight(0, -30);
    const float wy = -7.f, wt = iy + 9;  // footed on the lake bed so nothing slips underneath
    addRockBox({-6, wy, -36.4f}, {6, wt, -35.6f});
    addRockBox({-6.4f, wy, -36}, {-5.6f, wt, -26}, BoxKind::Solid);
    addRockBox({5.6f, wy, -36}, {6.4f, wt, -26}, BoxKind::Solid);
    addRockBox({-6, wy, -26.4f}, {-2, wt, -25.6f});
    addRockBox({2, wy, -26.4f}, {6, wt, -25.6f});
    addRockBox({-2, iy + 6.f, -26.4f}, {2, wt, -25.6f});
    addRockBox({-2, wy, -26.2f}, {2, iy + 6.f, -25.8f}, BoxKind::Gate);
    heartstone = {0, iy + 1.2f, -31};
    // Abysshell's cage sits on the bed in a sunken alcove; Tidefin dives down to free it.
    cageSpots = {{onGround(-12, 12), 14 /* FORM_ABYSSHELL */}};
    motes = {onGround(0, 32, 0.8f), onGround(-10, 28, 0.8f), onGround(12, 28, 0.8f), onGround(-34, 22, 0.8f),
             onGround(34, 22, 0.8f),
             onGround(0, 4, 0.8f), onGround(-20, -20, 0.8f), onGround(32, -14, 0.8f),  // on the lake bed
             onGround(-4, -22, 0.8f), onGround(4, -22, 0.8f)};                        // the island
    food = {onGround(18, 34, 0.3f), onGround(-24, 30, 0.3f), onGround(6, -20, 0.3f)};
    enemySpawns = {onGround(12, 30), onGround(-16, 32), onGround(24, 28)};
}

void World::buildSky() {
    // Skyreach Isles (original): rock isles standing out of a sea of cloud. Three sky beacons
    // (fire, storm, wind) raise the Sky Stair to the Crown, where the eighth Heartstone rests.
    hasHeartstone = true;
    auto onGround = [&](float x, float z, float lift = 0.f) { return Vec3{x, terrainHeight(x, z) + lift, z}; };
    playerSpawn = onGround(0, 33);
    arrivals.push_back({playerSpawn, 0.f});
    addGate({0, 0, 37.5f}, 0.f, REGION_HUB, 7, -1);
    // The Gale Spout: a wind column off Galeroot's west edge, up toward the Windward isle.
    Updraft spout;
    spout.base = {-12.5f, 0, -2};
    spout.radius = 2.4f;
    spout.top = 16.f;
    spout.wind = true;
    updrafts.push_back(spout);
    // Ember Spire: a sheer stack on Galeroot with the fire beacon on top (Springhop leaps it).
    const float g = terrainHeight(-4.5f, 4.5f);
    addRockBox({-6, g - 2, 3}, {-3, g + 6.3f, 6});
    braziers.push_back({-4.5f, g + 6.3f, 4.5f});
    // Lightning rods east across the gap to Thunderhead, where the storm beacon's dynamo stands.
    float sy = 10.5f;
    addRockBox({12, -20, -3}, {14, sy, -1});  // a lone stone needle in the gap
    rods.push_back({{5, terrainHeight(5, -1.5f) + 3.2f, -1.5f}, -1});
    rods.push_back({{13, sy + 2.5f, -2}, -1});
    rods.push_back({{20, terrainHeight(20, -3.5f) + 3.2f, -3.5f}, -1});
    rods.push_back({{26, terrainHeight(26, -6) + 1.4f, -6}, 1});
    // The wind beacon: a tall vane on the Windward isle. A gust of air spins it.
    vanes.push_back(onGround(-26, -6));
    // The Sky Stair: cloud-stone steps from Galeroot up to the Crown, raised by all three beacons.
    const float base = terrainHeight(0, -6);
    for (int i = 0; i < 8; ++i) {
        float z1 = -7.f - 1.75f * i, top = base + 0.85f * (i + 1);
        addRockBox({-1.6f, top - 1.f, z1 - 1.75f}, {1.6f, top, z1}, BoxKind::Crust);
    }
    // The Crown: a ring of standing stones around the Heartstone.
    float cy = terrainHeight(0, -28);
    for (int i = 0; i < 6; ++i) {
        float a = i * kPi / 3;  // leaves an opening facing the Sky Stair
        Vec3 c{std::cos(a) * 4.5f, 0, -28 + std::sin(a) * 4.5f};
        addRockBox({c.x - 0.5f, cy - 1, c.z - 0.5f}, {c.x + 0.5f, cy + 3.2f + 0.6f * float(i % 2), c.z + 0.5f});
    }
    heartstone = {0, cy + 1.2f, -28};
    motes = {onGround(-5, 30, 0.8f), onGround(5, 32, 0.8f), onGround(0, 15, 0.8f), onGround(4, 4, 0.8f),
             {-3.6f, g + 7.1f, 3.6f},                       // on top of the Ember Spire
             onGround(-22, -2, 0.8f), onGround(-27, -1, 0.8f), // Windward
             onGround(22, -1, 0.8f), onGround(23, -8, 0.8f),   // Thunderhead
             onGround(4, -27, 0.8f)};                          // the Crown
    food = {onGround(6, 27, 0.3f), onGround(-24, -8, 0.3f), onGround(24, 0, 0.3f)};
    enemySpawns = {onGround(-4, 26), onGround(3, -3), onGround(-3, -4)};
    digSpots = {onGround(-6, 34)};
}

void World::buildCitadel() {
    // Briarhold (original): the Thornwarden's fortress, choked by the Hollow Bloom. Three
    // trials bar the way to the inner ward: a thorn hedge (tunnel under it), the Thornpit
    // (phantom steps) and a mossy 9 m wall (climb it).
    auto onGround = [&](float x, float z, float lift = 0.f) { return Vec3{x, terrainHeight(x, z) + lift, z}; };
    playerSpawn = onGround(0, 40);
    arrivals.push_back({playerSpawn, 0.f});
    addGate({0, 0, 44.5f}, 0.f, REGION_HUB, 8, -1);
    // 1. The thorn hedge, wall to wall.
    addRockBox({-27, -1, 25}, {27, 8.5f, 26}, BoxKind::Palisade);
    // 2. Phantom steps across the Thornpit.
    for (int i = 0; i < 6; ++i) {
        float z = 17.f - 2.5f * i;
        addRockBox({-1, -0.2f, z - 1}, {1, 0.3f, z + 1}, BoxKind::Phantom);
    }
    // 3. The inner ward wall, with a moss-grown stretch in the middle.
    addRockBox({-27, -1, -6}, {27, 9.f, -4});
    addRockBox({-3, -1, -3.6f}, {3, 9.f, -3.2f}, BoxKind::Moss);
    // The inner ward: a ring of thorn-wrapped pillars around the Thornwarden's mound.
    for (int i = 0; i < 8; ++i) {
        float a = i * kPi / 4 + kPi / 8;
        Vec3 c{std::cos(a) * 15.f, 0, -38 + std::sin(a) * 15.f};
        float g = terrainHeight(c.x, c.z);
        addRockBox({c.x - 0.8f, g - 1, c.z - 0.8f}, {c.x + 0.8f, g + 5.f + float(i % 3), c.z + 0.8f});
    }
    addGate({0, 0, -54.f}, 0.f, REGION_HUB, 8, -1);  // the way home from the inner ward
    motes = {onGround(-10, 36, 0.8f), onGround(10, 34, 0.8f), onGround(0, 22, 0.8f), onGround(6, 0, 0.8f),
             onGround(-6, 0, 0.8f), onGround(-8, -28, 0.8f), onGround(8, -28, 0.8f)};
    food = {onGround(5, 38, 0.3f), onGround(-4, -1, 0.3f)};
    enemySpawns = {onGround(-6, 32), onGround(6, 30), onGround(0, 1)};
}

void World::buildBoxMeshes() {
    // Meshes for static boxes / destructibles
    rocks_.clear(); ledges_.clear(); vines_.clear(); moss_.clear();
    destructibleMeshes_.clear();
    for (size_t i = 0; i < boxes.size(); ++i) {
        Box& b = boxes[i];
        if (b.hidden) continue;
        Prim p;
        p.xf = Mat4::translate((b.mn + b.mx) * 0.5f);
        p.uvScale = 0.25f;
        Vec3 h = (b.mx - b.mn) * 0.5f;
        switch (b.kind) {
            case BoxKind::Solid: p.color = {0.95f, 0.9f, 0.85f}; addBox(rocks_, h, p); break;
            case BoxKind::Floe: break;  // runtime ice floes are drawn by Game
            case BoxKind::Ledge: p.color = {0.75f, 0.6f, 0.45f}; addBox(ledges_, h, p); break;
            case BoxKind::Palisade: {  // a row of sharpened timber stakes
                p.color = {0.55f, 0.42f, 0.32f};
                bool alongX = h.x > h.z;
                float len = alongX ? h.x : h.z;
                int n = std::max(1, int(len / 0.35f));
                for (int k = 0; k < n; ++k) {
                    float o = -len + (k + 0.5f) * (2 * len / n);
                    Vec3 c = (b.mn + b.mx) * 0.5f + (alongX ? Vec3{o, 0, 0} : Vec3{0, 0, o});
                    float tip = 0.35f + 0.25f * float((k * 7) % 3);
                    Prim sp = p;
                    sp.xf = Mat4::translate({c.x, b.mn.y, c.z});
                    addCylinder(ledges_, 0.32f, 0.32f, h.y * 2 - tip, 6, sp);
                    sp.xf = Mat4::translate({c.x, b.mx.y - tip, c.z});
                    addCylinder(ledges_, 0.32f, 0.02f, tip, 6, sp);
                }
                break;
            }
            case BoxKind::Vine: p.uvScale = 0.3f; addBox(vines_, h, p); break;
            case BoxKind::Moss: p.uvScale = 0.35f; p.color = {0.8f, 1.0f, 0.75f}; addBox(moss_, h, p); break;
            case BoxKind::Lift:
            case BoxKind::Gate:
            case BoxKind::Crust:
            case BoxKind::Ice:
            case BoxKind::Rune:
            case BoxKind::Phantom:
            case BoxKind::Obsidian:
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
    bakeLighting(moss_, kSun, kSunCol, kAmb);
}

void World::gladeSpots() {
    auto onGround = [&](float x, float z, float lift = 0.f) { return Vec3{x, terrainHeight(x, z) + lift, z}; };
    cageStonehorn = onGround(-12, 22);
    food = {onGround(6, 34, 0.3f), onGround(-20, 40, 0.3f), onGround(14, 12, 0.3f), onGround(-8, -14, 0.3f),
            onGround(24, -10, 0.3f), onGround(-22, 14, 0.3f)};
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
    cageSpots = {{cageStonehorn, 1}, {cageEmberclaw, 2}, {cageTidefin, 3}, {cageThornroot, 4}, {cageGalecrest, 5}};
    digSpots = {onGround(-30, 2), onGround(14, 50)};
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
    size_t wantTrees = region == REGION_GLADE ? 46 : region == REGION_HUB ? 22 : 0;
    while (treeSpots.size() < wantTrees && tries++ < 2000) {
        float x = rng.range(-56, 56), z = rng.range(-56, 56);
        if (waterFactor(x, z) > 0) continue;
        if (region == REGION_HUB) {
            float rr = std::sqrt(x * x + z * z);
            if (rr < 18 || rr > 29) continue;
            if (std::fabs(x) < 5 || (std::fabs(z) < 5 && x > 0) || std::fabs(z) < 5) continue;  // keep gate approaches clear
        } else {
        if (std::fabs(x - 2.f * std::sin(z * 0.08f)) < 7 && z > -32) continue;  // path
        if (x > 40 && z > -20 && z < 40) continue;
        if (std::fabs(z + 31.5f) < 4) continue;  // cliff
        if (x > 14 && x < 40 && z < -16 && z > -36) continue;  // stair
        if (x > -34 && x < -27) continue;  // ridge
        if (x < -40 && std::fabs(z) < 8) continue;  // shrine
        if (x > -48 && x < -20 && z < -40) continue;  // cave
        if (x > 22 && x < 42 && z > 22 && z < 48) continue;  // Sunspire pillar and sky ledge
        if (x > 2 && x < 14 && z < -46) continue;  // Thornroot cage
        if (x < -2 && x > -18 && z > 48) continue;  // waygate
        }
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
    for (int i = 0; i < (underground ? 0 : 140); ++i) {
        float x = rng.range(-56, 56), z = rng.range(-56, 56);
        if (waterFactor(x, z) > 0) continue;
        if (region == REGION_HUB && x * x + z * z < 49) continue;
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
        float x0 = waterX0_, x1 = waterX1_, z0 = waterZ0_, z1 = waterZ1_;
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
        if (!b.alive || (b.kind == BoxKind::Phantom && !revealPhantoms) || (b.kind == BoxKind::Palisade && burrowing)) continue;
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
            if (!b.alive || (b.kind == BoxKind::Phantom && !revealPhantoms) || (b.kind == BoxKind::Palisade && burrowing)) continue;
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
            if (!b.alive || isVine(b.kind) || b.kind == BoxKind::Moss || b.kind == BoxKind::Phantom) continue;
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
    if (!underground) {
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
    dp.tex = tex.get(underground ? TEX_STONE : region == REGION_HIGHLANDS || region == REGION_CITADEL ? TEX_CRACKED : region == REGION_FROSTFALL ? TEX_ICE : TEX_GRASS);
    if (underground) dp.tint = {0.75f, 0.7f, 0.85f};
    if (region == REGION_FROSTFALL) dp.tint = {1.08f, 1.12f, 1.18f};  // packed snow
    if (region == REGION_HIGHLANDS) dp.tint = {0.62f, 0.48f, 0.46f};   // cracked, ashen basalt
    if (region == REGION_CITADEL) dp.tint = {0.55f, 0.45f, 0.55f};  // blighted, bruise-dark ground
    if (region == REGION_KEEP) dp.tint = {0.82f, 0.88f, 0.8f};          // grey-green, storm-washed turf
    r.draw(terrainGrass_, dp);
    dp.tint = {1, 1, 1};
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
    if (!bigTree_.verts.empty()) {
        DrawParams t;
        t.tex = tex.get(TEX_BARK);
        r.draw(bigTree_, t);
        t.tex = tex.get(TEX_LEAVES);
        t.tint = lerp(Vec3{0.6f, 0.62f, 0.48f}, Vec3{1.1f, 1.18f, 1.0f}, treeVigor);  // greens up as it wakes
        r.draw(bigCanopy_, t);
    }
    // Glowing crystal clusters (self-lit, gently pulsing)
    for (size_t i = 0; i < crystals.size(); ++i) {
        DrawParams c;
        c.tex = tex.get(TEX_CRYSTAL);
        float pulse = 1.1f + 0.25f * std::sin(time * 2.f + i);
        c.tint = {pulse, pulse, pulse * 1.2f};
        c.model = Mat4::translate(crystals[i]) * Mat4::rotateY(float(i) * 1.3f);
        c.fog = true;
        r.draw(crystalMesh_, c);
        r.billboard(crystals[i] + Vec3{0, 1.6f, 0}, 4.f, {0.5f, 0.6f, 1.0f}, 0.25f, Blend::Additive, tex.get(TEX_SPARK));
    }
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
        } else if (b.kind == BoxKind::Phantom) {
            d.model = Mat4::translate(c);
            d.tex = tex.get(TEX_CRYSTAL);
            d.blend = Blend::Alpha;
            d.alpha = revealPhantoms ? 0.75f : 0.07f + 0.05f * std::sin(time * 2.f + c.x);
            d.tint = revealPhantoms ? Vec3{1.6f, 1.5f, 1.1f} : Vec3{0.8f, 0.9f, 1.2f};
            d.depthWrite = revealPhantoms;
        } else if (b.kind == BoxKind::Rune) {
            d.model = Mat4::translate(c);
            d.tex = tex.get(TEX_CRYSTAL);
            d.blend = Blend::Alpha;
            d.alpha = 0.6f + 0.15f * std::sin(time * 3.f);
            d.tint = {1.2f, 0.95f, 0.5f};
        } else if (b.kind == BoxKind::Crust) {
            d.model = Mat4::translate(c);
            d.tex = tex.get(region == REGION_SKY ? TEX_STONE : TEX_CRACKED);
            d.tint = region == REGION_SKY ? Vec3{1.15f, 1.15f, 1.3f} : Vec3{0.5f, 0.42f, 0.42f};  // cloud-stone or cooled basalt
        } else if (b.kind == BoxKind::Lift) {
            d.model = Mat4::translate(c);
            d.tex = tex.get(TEX_STONE);
            d.tint = {1.05f, 0.8f, 0.55f};  // copper-bound platform
        } else if (b.kind == BoxKind::Gate) {
            d.model = Mat4::translate(c);
            d.tex = tex.get(TEX_CRACKED);
            d.tint = {0.95f, 0.7f, 0.35f};  // bronze bars
        } else if (b.kind == BoxKind::Obsidian) {
            d.model = Mat4::translate(c);
            d.tex = tex.get(TEX_STONE);
            float glow = 0.9f + 0.25f * std::sin(time * 2.f);
            d.tint = {0.75f * glow, 0.55f, 0.95f};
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
    DrawParams mo;
    mo.tex = tex.get(TEX_MOSS);
    r.draw(moss_, mo);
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
    if (cloudSea) {  // a soft, slowly drifting sea of cloud far below the isles
        d.tex = tex.get(TEX_CLOUD);
        d.cull = false;
        d.uOffset = time * 0.008f;
        d.vOffset = time * 0.004f;
        d.tint = {1.15f, 1.15f, 1.2f};
        r.draw(w, d);
        return;
    }
    if (lava) {  // molten rock: opaque, slow churn, unaffected by the dusk light
        d.tex = tex.get(TEX_LAVA);
        d.cull = false;
        d.uOffset = time * 0.012f;
        d.vOffset = time * 0.02f;
        d.tint = {1.25f, 1.1f, 1.0f};
        r.draw(w, d);
        return;
    }
    d.tex = tex.get(TEX_WATER);
    d.blend = Blend::Alpha;
    d.depthWrite = false;
    d.cull = false;
    d.uOffset = time * 0.03f;
    d.vOffset = time * 0.015f;
    r.draw(w, d);
}

}  // namespace k64

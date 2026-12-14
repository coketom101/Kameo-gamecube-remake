#include "game/models.h"

#include <cstdio>

#include "render/meshbuild.h"

namespace k64 {
namespace {

// Helpers producing parts in local space.
Prim col(const Vec3& c, const Mat4& xf = Mat4::identity()) {
    Prim p;
    p.color = c;
    p.xf = xf;
    p.uvScale = 0;
    return p;
}
Mat4 T(float x, float y, float z) { return Mat4::translate({x, y, z}); }
Mat4 S(float x, float y, float z) { return Mat4::scale({x, y, z}); }

int addPart(Model& m, const Vec3& pivot, int parent, int minStage = 0) {
    Part p;
    p.pivot = pivot;
    p.parent = parent;
    p.minStage = minStage;
    m.parts.push_back(std::move(p));
    return int(m.parts.size()) - 1;
}

// ---------------- Fenna (heroine) ----------------
enum { F_HIPS, F_TORSO, F_HEAD, F_ARM_L, F_ARM_R, F_LEG_L, F_LEG_R, F_WING_L, F_WING_R, F_SKIRT };
void buildFenna(Model& m) {
    // Original design: a small forest fairy with a copper bob and a leaf sprig, a sky-blue
    // tunic with gold trim, brown boots and two pairs of clear dragonfly wings.
    // GameCube-era pass: rounder forms, a readable face, layered hair and veined wings.
    const Vec3 skin{1.0f, 0.82f, 0.68f}, tunic{0.30f, 0.62f, 0.92f}, trim{0.98f, 0.70f, 0.25f};
    const Vec3 hair{0.85f, 0.38f, 0.16f}, boots{0.45f, 0.28f, 0.18f}, wing{0.75f, 0.95f, 0.9f};
    const Vec3 leaf{0.32f, 0.78f, 0.3f}, blush{1.0f, 0.62f, 0.6f}, dark{0.08f, 0.1f, 0.18f};
    addPart(m, {0, 0.72f, 0}, -1);         // hips
    addPart(m, {0, 0.08f, 0}, F_HIPS);     // torso
    addPart(m, {0, 0.52f, 0}, F_TORSO);    // head
    addPart(m, {-0.22f, 0.42f, 0}, F_TORSO);
    addPart(m, {0.22f, 0.42f, 0}, F_TORSO);
    addPart(m, {-0.1f, 0, 0}, F_HIPS);
    addPart(m, {0.1f, 0, 0}, F_HIPS);
    addPart(m, {-0.06f, 0.36f, 0.12f}, F_TORSO);
    addPart(m, {0.06f, 0.36f, 0.12f}, F_TORSO);
    addPart(m, {0, 0.05f, 0}, F_HIPS);
    // --- torso: tunic, collar, belt, lantern pouch
    Mesh& tor = m.parts[F_TORSO].mesh;
    addCylinder(tor, 0.17f, 0.21f, 0.46f, 10, col(tunic));
    addSphere(tor, 0.21f, 10, 4, col(tunic, T(0, 0.44f, 0) * S(1.f, 0.35f, 0.85f)));  // rounded shoulders
    addCylinder(tor, 0.13f, 0.11f, 0.05f, 10, col(trim, T(0, 0.47f, 0)));             // collar
    addCylinder(tor, 0.075f, 0.07f, 0.09f, 8, col(skin, T(0, 0.5f, 0)));              // neck
    addCylinder(tor, 0.215f, 0.215f, 0.06f, 10, col(trim * 0.9f, T(0, 0.0f, 0)));      // belt
    addBox(tor, {0.045f, 0.035f, 0.02f}, col({1.0f, 0.9f, 0.5f}, T(0, 0.03f, -0.21f))); // buckle
    addBox(tor, {0.06f, 0.07f, 0.04f}, col(boots, T(0.2f, -0.02f, 0.04f)));            // lantern pouch
    addBox(tor, {0.02f, 0.2f, 0.01f}, col(trim, T(0, 0.24f, -0.2f)));                  // tunic placket
    // --- head: face, hair, leaf sprig
    Mesh& hd = m.parts[F_HEAD].mesh;
    addSphere(hd, 0.25f, 10, 8, col(skin, T(0, 0.2f, 0) * S(1.f, 1.04f, 0.97f)));
    addSphere(hd, 0.032f, 5, 4, col(skin * 0.95f, T(0, 0.15f, -0.245f)));  // nose
    for (int sd = -1; sd <= 1; sd += 2) {
        float x = sd * 0.095f;
        addSphere(hd, 0.058f, 6, 5, col({0.97f, 0.97f, 1.0f}, T(x, 0.2f, -0.205f) * S(0.85f, 1.15f, 0.5f)));  // eye white
        addSphere(hd, 0.042f, 6, 5, col({0.12f, 0.32f, 0.55f}, T(x, 0.195f, -0.228f) * S(0.85f, 1.1f, 0.45f)));  // iris
        addSphere(hd, 0.022f, 4, 3, col(dark, T(x, 0.195f, -0.243f) * S(1.f, 1.f, 0.4f)));                         // pupil
        addSphere(hd, 0.012f, 3, 3, col({1, 1, 1}, T(x + 0.014f, 0.214f, -0.25f)));                                // highlight
        addBox(hd, {0.045f, 0.01f, 0.012f}, col(hair * 0.8f, T(x, 0.275f, -0.225f) * Mat4::rotateZ(-sd * 0.15f)));  // brow
        addSphere(hd, 0.04f, 5, 4, col(blush, T(sd * 0.15f, 0.13f, -0.19f) * S(1.f, 0.6f, 0.4f)));                 // cheek
        addSphere(hd, 0.06f, 5, 4, col(skin, T(sd * 0.245f, 0.19f, 0.01f) * S(0.5f, 1.f, 0.8f)));                  // ear
    }
    addBox(hd, {0.035f, 0.008f, 0.01f}, col({0.6f, 0.25f, 0.25f}, T(0, 0.085f, -0.235f)));  // mouth
    // copper bob: a cap, a fringe of locks across the brow, side locks and a flicked-out back
    addSphere(hd, 0.28f, 12, 6, col(hair, T(0, 0.27f, 0.04f) * S(1.05f, 0.85f, 1.05f)));
    for (int k = -2; k <= 2; ++k)
        addSphere(hd, 0.075f, 6, 4, col(hair * (k % 2 ? 0.94f : 1.f), T(k * 0.07f, 0.33f - std::abs(k) * 0.01f, -0.2f) *
                                                                         Mat4::rotateZ(k * 0.25f) * S(0.8f, 1.2f, 0.6f)));
    for (int sd = -1; sd <= 1; sd += 2) {
        addSphere(hd, 0.1f, 6, 5, col(hair, T(sd * 0.23f, 0.14f, -0.03f) * S(0.55f, 1.3f, 0.9f)));   // side lock
        addSphere(hd, 0.09f, 6, 4, col(hair * 0.92f, T(sd * 0.14f, 0.06f, 0.2f) * Mat4::rotateZ(sd * 0.6f) * S(1.3f, 0.6f, 0.8f)));  // flick
    }
    addSphere(hd, 0.2f, 8, 5, col(hair, T(0, 0.14f, 0.15f) * S(1.15f, 0.9f, 0.7f)));  // back of the bob
    addCylinder(hd, 0.018f, 0.012f, 0.16f, 5, col(leaf * 0.7f, T(0.06f, 0.5f, 0.04f) * Mat4::rotateZ(-0.35f)));  // sprig stem
    addFin(hd, {0.1f, 0.64f, 0.04f}, {0.3f, 0.78f, 0.02f}, {0.22f, 0.62f, 0.06f}, col(leaf));
    addFin(hd, {0.1f, 0.64f, 0.04f}, {0.04f, 0.86f, 0.0f}, {0.15f, 0.76f, 0.06f}, col(leaf * 1.1f));
    for (int side = 0; side < 2; ++side) {
        float sx = side == 0 ? -1.f : 1.f;
        // --- arms: puffed sleeve, forearm, gold cuff, hand
        Mesh& arm = m.parts[F_ARM_L + side].mesh;
        addSphere(arm, 0.095f, 8, 6, col(tunic, T(0, -0.04f, 0) * S(1.f, 1.1f, 1.f)));
        addCylinder(arm, 0.055f, 0.065f, 0.34f, 8, col(skin, T(0, -0.06f, 0) * Mat4::rotateX(kPi)));
        addCylinder(arm, 0.072f, 0.07f, 0.06f, 8, col(trim, T(0, -0.36f, 0)));
        addSphere(arm, 0.07f, 7, 5, col(skin, T(0, -0.45f, -0.01f) * S(0.9f, 1.1f, 0.8f)));
        addSphere(arm, 0.03f, 4, 3, col(skin, T(-sx * 0.05f, -0.42f, -0.05f)));  // thumb
        // --- legs: stocking, boot with a rolled cuff and rounded toe
        Mesh& leg = m.parts[F_LEG_L + side].mesh;
        addCylinder(leg, 0.07f, 0.08f, 0.5f, 8, col(skin, Mat4::rotateX(kPi)));
        addCylinder(leg, 0.095f, 0.085f, 0.2f, 8, col(boots, T(0, -0.66f, 0)));
        addCylinder(leg, 0.105f, 0.105f, 0.05f, 8, col(boots * 1.25f, T(0, -0.47f, 0)));
        addSphere(leg, 0.1f, 8, 5, col(boots, T(0, -0.64f, -0.07f) * S(0.95f, 0.6f, 1.45f)));
        addBox(leg, {0.09f, 0.015f, 0.13f}, col(boots * 0.6f, T(0, -0.7f, -0.04f)));  // sole
        // --- dragonfly wings: a clear membrane, a darker leading edge and a few veins
        Mesh& w = m.parts[F_WING_L + side].mesh;
        Prim wp = col(wing);
        wp.alpha = 0.55f;
        Prim edge = col(wing * Vec3{0.55f, 0.85f, 0.95f});
        edge.alpha = 0.85f;
        auto wingShape = [&](float span, float lift, float droop) {
            Vec3 o{0, droop * 0.15f, 0};
            Vec3 tip{sx * span, lift, 0.05f}, lead{sx * span * 0.55f, lift * 0.85f + 0.06f, 0.06f};
            Vec3 trail{sx * span * 0.6f, lift * 0.35f - 0.04f, 0.07f}, back{sx * span * 0.9f, lift * 0.75f, 0.06f};
            addFin(w, o, lead, trail, wp);
            addFin(w, lead, tip, back, wp);
            addFin(w, lead, back, trail, wp);
            addFin(w, o, lead, lead + Vec3{0, -0.02f, 0}, edge);  // leading-edge vein
            addFin(w, lead, tip, tip + Vec3{0, -0.02f, 0}, edge);
            addFin(w, o, back, back + Vec3{0, -0.012f, 0}, edge);  // centre vein
        };
        wingShape(0.92f, 0.36f, 0.f);
        wingShape(0.72f, -0.3f, -0.3f);
    }
    // --- skirt with a gold hem
    addCylinder(m.parts[F_SKIRT].mesh, 0.32f, 0.18f, 0.26f, 12, col(tunic * 0.85f, T(0, -0.22f, 0)), false);
    addCylinder(m.parts[F_SKIRT].mesh, 0.335f, 0.325f, 0.035f, 12, col(trim, T(0, -0.235f, 0)), false);
}

// ---------------- Stonehorn ----------------
enum { S_BODY, S_HEAD, S_LEG0, S_LEG1, S_LEG2, S_LEG3, S_TAIL, S_PLATES1, S_PLATES2 };
void buildStonehorn(Model& m) {
    // Original design: a stocky rock-hided rhino-beetle grazer with one ivory horn and amber eyes.
    // GameCube-era pass: rounded hide, layered armour plates, a face with brow ridge and nostrils.
    const Vec3 hide{0.55f, 0.50f, 0.45f}, belly{0.75f, 0.68f, 0.55f}, horn{0.95f, 0.9f, 0.75f}, moss{0.35f, 0.6f, 0.25f};
    const Vec3 eye{0.95f, 0.75f, 0.2f}, dark{0.12f, 0.1f, 0.1f};
    addPart(m, {0, 0.95f, 0}, -1);
    addPart(m, {0, 0.15f, -0.85f}, S_BODY);
    const float lx[4] = {-0.45f, 0.45f, -0.45f, 0.45f}, lz[4] = {-0.55f, -0.55f, 0.55f, 0.55f};
    for (int i = 0; i < 4; ++i) addPart(m, {lx[i], -0.2f, lz[i]}, S_BODY);
    addPart(m, {0, 0.1f, 0.85f}, S_BODY);
    addPart(m, {0, 0.45f, 0}, S_BODY, 1);
    addPart(m, {0, 0.55f, 0}, S_BODY, 2);
    Mesh& body = m.parts[S_BODY].mesh;
    addSphere(body, 0.62f, 12, 8, col(hide, S(1.0f, 0.78f, 1.45f)));
    addSphere(body, 0.5f, 10, 6, col(belly, T(0, -0.2f, 0) * S(0.95f, 0.55f, 1.35f)));
    for (int k = 0; k < 4; ++k)  // overlapping back plates, darker toward the rump
        addSphere(body, 0.36f, 8, 5, col(hide * (0.92f - k * 0.05f), T(0, 0.33f, -0.55f + k * 0.38f) * S(1.3f, 0.45f, 0.75f)));
    Mesh& hd = m.parts[S_HEAD].mesh;
    addSphere(hd, 0.36f, 10, 7, col(hide, T(0, 0, -0.18f) * S(1.f, 0.9f, 1.15f)));
    addSphere(hd, 0.22f, 8, 6, col(belly * 0.95f, T(0, -0.1f, -0.48f) * S(1.1f, 0.85f, 0.9f)));  // muzzle
    addSphere(hd, 0.3f, 8, 4, col(hide * 0.85f, T(0, 0.17f, -0.25f) * S(1.15f, 0.35f, 0.7f)));    // brow ridge
    addCylinder(hd, 0.16f, 0.0f, 0.65f, 10, col(horn, T(0, 0.1f, -0.55f) * Mat4::rotateX(-1.2f)));
    addCylinder(hd, 0.17f, 0.16f, 0.06f, 10, col(horn * 0.8f, T(0, 0.08f, -0.53f) * Mat4::rotateX(-1.2f)));  // horn base ring
    for (int sd = -1; sd <= 1; sd += 2) {
        float x = sd * 0.24f;
        addSphere(hd, 0.07f, 6, 5, col(eye, T(x, 0.1f, -0.42f)));
        addSphere(hd, 0.035f, 4, 3, col(dark, T(x * 1.02f, 0.1f, -0.48f)));
        addSphere(hd, 0.015f, 3, 3, col({1, 1, 1}, T(x + 0.02f, 0.13f, -0.49f)));
        addSphere(hd, 0.035f, 4, 3, col(dark, T(sd * 0.08f, -0.08f, -0.68f) * S(1.f, 0.6f, 0.5f)));  // nostril
        addSphere(hd, 0.09f, 6, 4, col(hide * 0.9f, T(sd * 0.3f, 0.2f, -0.05f) * S(0.6f, 1.f, 0.5f)));  // ear
    }
    for (int i = 0; i < 4; ++i) {
        Mesh& leg = m.parts[S_LEG0 + i].mesh;
        addCylinder(leg, 0.17f, 0.15f, 0.55f, 8, col(hide * 0.85f, T(0, 0.05f, 0) * Mat4::rotateX(kPi)));
        addSphere(leg, 0.2f, 8, 5, col(hide * 0.85f, T(0, 0.0f, 0) * S(1.f, 0.9f, 1.f)));  // shoulder/haunch
        addSphere(leg, 0.17f, 8, 4, col(horn * 0.7f, T(0, -0.62f, -0.03f) * S(1.1f, 0.5f, 1.2f)));  // hoof
        for (int t = -1; t <= 1; t += 2) addBox(leg, {0.015f, 0.05f, 0.02f}, col(dark, T(t * 0.05f, -0.62f, -0.2f)));
    }
    addCylinder(m.parts[S_TAIL].mesh, 0.1f, 0.03f, 0.6f, 6, col(hide, Mat4::rotateX(1.9f)));
    addSphere(m.parts[S_TAIL].mesh, 0.07f, 5, 4, col(hide * 0.8f, T(0, -0.2f, 0.57f)));
    // evolution: mossy rock plates, then a crystal ridge
    for (int i = 0; i < 3; ++i) {
        addBox(m.parts[S_PLATES1].mesh, {0.32f, 0.12f, 0.2f}, col(moss, T(0, 0, -0.5f + i * 0.5f) * Mat4::rotateX(0.2f)));
        addSphere(m.parts[S_PLATES1].mesh, 0.12f, 6, 4, col(moss * 1.2f, T(0.18f, 0.08f, -0.45f + i * 0.5f)));
    }
    for (int i = 0; i < 3; ++i)
        addCylinder(m.parts[S_PLATES2].mesh, 0.16f, 0.0f, 0.55f, 6, col({0.6f, 0.75f, 1.0f}, T(0, 0, -0.5f + i * 0.5f)));
}

// ---------------- Emberclaw ----------------
enum { E_BODY, E_HEAD, E_LEG0, E_LEG1, E_LEG2, E_LEG3, E_TAIL, E_MANE1, E_MANE2 };
void buildEmberclaw(Model& m) {
    // Original design: a lean ember lynx with ember-orange fur, a pale chest, soot-tipped ears,
    // a smouldering mane that grows with each stage and a flame-tipped tail.
    // GameCube-era pass: rounded fur forms, a muzzle and cheek tufts, paws, glowing eyes.
    const Vec3 fur{0.92f, 0.35f, 0.12f}, dark{0.45f, 0.12f, 0.08f}, bright{1.0f, 0.82f, 0.3f};
    const Vec3 soot{0.18f, 0.08f, 0.06f}, glow{1.0f, 0.95f, 0.35f};
    addPart(m, {0, 0.7f, 0}, -1);
    addPart(m, {0, 0.2f, -0.6f}, E_BODY);
    const float lx[4] = {-0.25f, 0.25f, -0.25f, 0.25f}, lz[4] = {-0.4f, -0.4f, 0.4f, 0.4f};
    for (int i = 0; i < 4; ++i) addPart(m, {lx[i], -0.1f, lz[i]}, E_BODY);
    addPart(m, {0, 0.1f, 0.55f}, E_BODY);
    addPart(m, {0, 0.22f, -0.3f}, E_BODY, 1);
    addPart(m, {0, 0.25f, 0.1f}, E_BODY, 2);
    Mesh& b = m.parts[E_BODY].mesh;
    addSphere(b, 0.34f, 12, 8, col(fur, T(0, 0, -0.05f) * S(0.95f, 0.85f, 1.9f)));
    addSphere(b, 0.27f, 10, 6, col(bright, T(0, -0.12f, -0.2f) * S(0.85f, 0.6f, 1.5f)));  // pale chest and belly
    addSphere(b, 0.3f, 10, 6, col(fur * 0.95f, T(0, 0.04f, 0.38f) * S(1.f, 0.9f, 0.9f)));   // haunches
    for (int k = 0; k < 3; ++k)  // darker flank stripes
        addBox(b, {0.31f, 0.03f, 0.03f}, col(dark, T(0, 0.12f, -0.25f + k * 0.22f) * Mat4::rotateX(0.3f)));
    Mesh& h = m.parts[E_HEAD].mesh;
    addSphere(h, 0.25f, 10, 8, col(fur, S(1.f, 0.9f, 1.05f)));
    addSphere(h, 0.14f, 8, 6, col(bright, T(0, -0.08f, -0.22f) * S(1.f, 0.75f, 1.1f)));  // muzzle
    addSphere(h, 0.04f, 5, 4, col(soot, T(0, -0.02f, -0.36f)));                         // nose
    for (int sd = -1; sd <= 1; sd += 2) {
        float x = sd * 0.11f;
        addCylinder(h, 0.09f, 0.0f, 0.28f, 6, col(fur, T(sd * 0.14f, 0.15f, 0.02f) * Mat4::rotateZ(-sd * 0.3f)));
        addCylinder(h, 0.035f, 0.0f, 0.1f, 5, col(soot, T(sd * 0.21f, 0.39f, 0.02f) * Mat4::rotateZ(-sd * 0.3f)));  // ear tip
        addSphere(h, 0.055f, 6, 5, col(glow, T(x, 0.06f, -0.2f) * S(1.1f, 0.8f, 0.6f)));
        addSphere(h, 0.025f, 4, 3, col(soot, T(x, 0.06f, -0.235f) * S(0.5f, 1.2f, 0.5f)));  // slit pupil
        addSphere(h, 0.012f, 3, 3, col({1, 1, 1}, T(x + 0.015f, 0.08f, -0.24f)));
        addCylinder(h, 0.07f, 0.0f, 0.16f, 5, col(bright, T(sd * 0.2f, -0.06f, -0.04f) * Mat4::rotateZ(sd * 1.9f)));  // cheek tuft
    }
    for (int i = 0; i < 4; ++i) {
        Mesh& leg = m.parts[E_LEG0 + i].mesh;
        addSphere(leg, 0.12f, 8, 5, col(fur, T(0, 0.0f, 0) * S(1.f, 1.2f, 1.1f)));
        addCylinder(leg, 0.075f, 0.065f, 0.45f, 8, col(fur * 0.85f, Mat4::rotateX(kPi)));
        addSphere(leg, 0.09f, 8, 5, col(dark, T(0, -0.5f, -0.04f) * S(1.f, 0.6f, 1.35f)));  // paw
        for (int t = -1; t <= 1; ++t) addSphere(leg, 0.025f, 3, 3, col(soot, T(t * 0.045f, -0.5f, -0.15f)));
    }
    Mesh& tl = m.parts[E_TAIL].mesh;
    addCylinder(tl, 0.09f, 0.05f, 0.75f, 8, col(fur, Mat4::rotateX(1.3f)));
    addSphere(tl, 0.1f, 6, 5, col(glow, T(0, 0.2f, 0.72f) * S(1.f, 1.f, 1.6f)));  // flame tip
    addCylinder(tl, 0.07f, 0.0f, 0.25f, 5, col({1, 0.55f, 0.15f}, T(0, 0.24f, 0.78f) * Mat4::rotateX(0.6f)));
    for (int i = 0; i < 5; ++i)
        addCylinder(m.parts[E_MANE1].mesh, 0.08f, 0.0f, 0.28f + 0.04f * (i % 2), 6,
                    col(i % 2 ? Vec3{1, 0.55f, 0.15f} : bright, T(0, 0, i * 0.14f) * Mat4::rotateX(0.5f)));
    for (int i = 0; i < 2; ++i) {
        float sx = i ? 1.f : -1.f;
        addFin(m.parts[E_MANE2].mesh, {0, 0, 0}, {sx * 0.7f, 0.25f, 0.3f}, {0, 0.05f, 0.5f}, col({1, 0.55f, 0.15f}));
        addFin(m.parts[E_MANE2].mesh, {0, 0.02f, 0.05f}, {sx * 0.5f, 0.32f, 0.25f}, {0, 0.06f, 0.4f}, col(glow));
    }
}

// ---------------- Tidefin ----------------
enum { T_BODY, T_HEAD, T_FLIP_L, T_FLIP_R, T_TAIL, T_CREST1, T_CREST2 };
void buildTidefin(Model& m) {
    // Original design: a round, seal-like river swimmer with a white belly, teal fins,
    // big dark eyes and freckle spots; its crest fins grow taller with each stage.
    // GameCube-era pass: smoother body, whiskered snout, glossy eyes, ribbed fins.
    const Vec3 skin{0.25f, 0.62f, 0.85f}, belly{0.85f, 0.95f, 1.0f}, fin{0.2f, 0.85f, 0.75f};
    const Vec3 dark{0.05f, 0.05f, 0.1f}, spot{0.4f, 0.78f, 0.95f};
    addPart(m, {0, 0.5f, 0}, -1);
    addPart(m, {0, 0.15f, -0.55f}, T_BODY);
    addPart(m, {-0.4f, -0.15f, -0.15f}, T_BODY);
    addPart(m, {0.4f, -0.15f, -0.15f}, T_BODY);
    addPart(m, {0, 0, 0.6f}, T_BODY);
    addPart(m, {0, 0.4f, -0.1f}, T_BODY, 1);
    addPart(m, {0, 0.42f, 0.3f}, T_BODY, 2);
    Mesh& b = m.parts[T_BODY].mesh;
    addSphere(b, 0.5f, 12, 9, col(skin, S(0.8f, 0.75f, 1.25f)));
    addSphere(b, 0.4f, 10, 7, col(belly, T(0, -0.12f, -0.05f) * S(0.75f, 0.6f, 1.1f)));
    for (int k = 0; k < 7; ++k) {  // freckles along the back
        float a = k * 2.4f;
        addSphere(b, 0.04f, 4, 3, col(spot, T(std::sin(a) * 0.22f, 0.34f - 0.02f * (k % 3), -0.3f + k * 0.1f) * S(1.f, 0.4f, 1.f)));
    }
    Mesh& h = m.parts[T_HEAD].mesh;
    addSphere(h, 0.32f, 10, 8, col(skin, S(1, 0.9f, 1.1f)));
    addSphere(h, 0.15f, 8, 6, col(belly, T(0, -0.08f, -0.28f) * S(1.1f, 0.8f, 0.9f)));  // snout
    addSphere(h, 0.04f, 5, 4, col(dark, T(0, -0.02f, -0.41f)));                         // nose
    for (int sd = -1; sd <= 1; sd += 2) {
        addSphere(h, 0.085f, 7, 6, col(dark, T(sd * 0.16f, 0.08f, -0.24f) * S(1.f, 1.1f, 0.7f)));
        addSphere(h, 0.025f, 4, 3, col({1, 1, 1}, T(sd * 0.16f + 0.03f, 0.12f, -0.3f)));
        addSphere(h, 0.012f, 3, 3, col({1, 1, 1}, T(sd * 0.16f - 0.02f, 0.06f, -0.3f)));
        for (int w = 0; w < 2; ++w)  // whiskers
            addBox(h, {0.12f, 0.006f, 0.006f}, col(belly, T(sd * 0.17f, -0.07f - w * 0.035f, -0.34f) * Mat4::rotateZ(sd * (0.15f - w * 0.25f))));
    }
    auto ribbedFin = [&](Mesh& mm, const Vec3& a, const Vec3& b2, const Vec3& c) {
        addFin(mm, a, b2, c, col(fin));
        addFin(mm, a, b2, b2 + Vec3{0, 0.02f, 0}, col(fin * 0.7f));                 // leading edge
        addFin(mm, a, (b2 + c) * 0.5f, (b2 + c) * 0.5f + Vec3{0, 0.015f, 0}, col(fin * 0.75f));  // rib
    };
    ribbedFin(m.parts[T_FLIP_L].mesh, {0, 0, 0}, {-0.55f, -0.1f, 0.15f}, {-0.2f, -0.05f, 0.35f});
    ribbedFin(m.parts[T_FLIP_R].mesh, {0, 0, 0}, {0.55f, -0.1f, 0.15f}, {0.2f, -0.05f, 0.35f});
    addSphere(m.parts[T_TAIL].mesh, 0.16f, 8, 6, col(skin, T(0, 0, 0.12f) * S(0.8f, 0.7f, 1.4f)));
    ribbedFin(m.parts[T_TAIL].mesh, {0, 0, 0.2f}, {-0.5f, 0.15f, 0.55f}, {0, 0, 0.35f});
    ribbedFin(m.parts[T_TAIL].mesh, {0, 0, 0.2f}, {0.5f, 0.15f, 0.55f}, {0, 0, 0.35f});
    ribbedFin(m.parts[T_CREST1].mesh, {0, 0, -0.2f}, {0, 0.35f, 0.15f}, {0, 0, 0.3f});
    addFin(m.parts[T_CREST2].mesh, {0, 0, -0.2f}, {0, 0.5f, 0.3f}, {0, 0, 0.45f}, col({0.4f, 1.0f, 0.9f}));
    addFin(m.parts[T_CREST2].mesh, {0, 0, -0.1f}, {0, 0.38f, 0.32f}, {0, 0.36f, 0.3f}, col({0.85f, 1.0f, 1.0f}));
}

// ---------------- Brambleblight (enemy) ----------------
void buildBramble(Model& m) {
    addPart(m, {0, 0.75f, 0}, -1);
    addPart(m, {-0.25f, -0.4f, 0}, 0);
    addPart(m, {0.25f, -0.4f, 0}, 0);
    Mesh& b = m.parts[0].mesh;
    addSphere(b, 0.55f, 6, 4, col({0.45f, 0.25f, 0.35f}));
    Rng r(9);
    for (int i = 0; i < 10; ++i) {
        float a = r.range(0, 2 * kPi), e = r.range(-0.6f, 1.2f);
        Mat4 rot = Mat4::rotateY(a) * Mat4::rotateZ(-(kPi / 2 - e));
        addCylinder(b, 0.1f, 0.0f, 0.45f, 3, col({0.9f, 0.85f, 0.6f}, rot * T(0, 0.45f, 0)));
    }
    addSphere(b, 0.09f, 4, 3, col({1.0f, 0.9f, 0.2f}, T(-0.18f, 0.12f, -0.48f)));
    addSphere(b, 0.09f, 4, 3, col({1.0f, 0.9f, 0.2f}, T(0.18f, 0.12f, -0.48f)));
    for (int i = 1; i <= 2; ++i) addBox(m.parts[i].mesh, {0.1f, 0.2f, 0.12f}, col({0.3f, 0.2f, 0.15f}, T(0, -0.1f, 0)));
}

void buildCage(Model& m) {
    addPart(m, {0, 0, 0}, -1);
    Mesh& c = m.parts[0].mesh;
    for (int i = 0; i < 8; ++i) {
        float a = i * kPi / 4;
        addCylinder(c, 0.1f, 0.06f, 2.4f, 4, col({0.5f, 0.3f, 0.4f}, T(std::cos(a) * 1.2f, 0, std::sin(a) * 1.2f) * Mat4::rotateZ(0.08f * ((i % 2) ? 1 : -1))));
    }
    addCylinder(c, 1.4f, 0.1f, 0.9f, 8, col({0.45f, 0.25f, 0.35f}, T(0, 2.3f, 0)));
    addCylinder(c, 1.4f, 1.4f, 0.2f, 8, col({0.35f, 0.25f, 0.2f}));
}

void buildMote(Model& m) {
    addPart(m, {0, 0, 0}, -1);
    addSphere(m.parts[0].mesh, 0.22f, 4, 2, col({1.0f, 0.9f, 0.35f}));
}

void buildHeartstone(Model& m) {
    addPart(m, {0, 0, 0}, -1);
    addCylinder(m.parts[0].mesh, 0.5f, 0.0f, 0.8f, 6, col({0.4f, 1.0f, 0.6f}));
    addCylinder(m.parts[0].mesh, 0.5f, 0.0f, 0.8f, 6, col({0.3f, 0.85f, 0.5f}, Mat4::rotateX(kPi)));
}

// ---------------- Thornroot (walking sapling, original) ----------------
enum { R_BODY, R_CROWN, R_LEG_L, R_LEG_R, R_ARM_L, R_ARM_R, R_BLOOM, R_CROWN2 };
void buildThornroot(Model& m) {
    const Vec3 bark{0.5f, 0.35f, 0.22f}, leaf{0.35f, 0.72f, 0.25f}, glow{1.0f, 0.8f, 0.3f};
    addPart(m, {0, 0.55f, 0}, -1);
    addPart(m, {0, 0.95f, 0}, R_BODY);
    addPart(m, {-0.2f, 0.05f, 0}, R_BODY);
    addPart(m, {0.2f, 0.05f, 0}, R_BODY);
    addPart(m, {-0.38f, 0.7f, 0}, R_BODY);
    addPart(m, {0.38f, 0.7f, 0}, R_BODY);
    addPart(m, {0, 1.2f, 0}, R_BODY, 1);
    addPart(m, {0, 1.0f, 0}, R_BODY, 2);
    addCylinder(m.parts[R_BODY].mesh, 0.38f, 0.28f, 1.0f, 7, col(bark));
    addSphere(m.parts[R_BODY].mesh, 0.07f, 4, 3, col(glow, T(-0.12f, 0.72f, -0.3f)));
    addSphere(m.parts[R_BODY].mesh, 0.07f, 4, 3, col(glow, T(0.12f, 0.72f, -0.3f)));
    addCylinder(m.parts[R_CROWN].mesh, 0.6f, 0.0f, 0.8f, 7, col(leaf));
    addSphere(m.parts[R_CROWN].mesh, 0.45f, 6, 4, col(leaf * 1.1f, T(0, 0.05f, 0) * S(1, 0.6f, 1)));
    for (int s = 0; s < 2; ++s) {
        addCylinder(m.parts[R_LEG_L + s].mesh, 0.12f, 0.09f, 0.55f, 5, col(bark * 0.8f, Mat4::rotateX(kPi)));
        addBox(m.parts[R_LEG_L + s].mesh, {0.16f, 0.06f, 0.2f}, col(bark * 0.7f, T(0, -0.58f, -0.04f)));
        float sx = s ? 1.f : -1.f;
        addCylinder(m.parts[R_ARM_L + s].mesh, 0.08f, 0.04f, 0.6f, 4, col(bark, Mat4::rotateZ(sx * -2.3f)));
        addSphere(m.parts[R_ARM_L + s].mesh, 0.14f, 4, 3, col(leaf, T(sx * 0.45f, -0.4f, 0)));
    }
    for (int i = 0; i < 5; ++i) {
        float a = i * 2 * kPi / 5;
        addFin(m.parts[R_BLOOM].mesh, {0, 0, 0}, {std::cos(a) * 0.35f, 0.15f, std::sin(a) * 0.35f},
               {std::cos(a + 0.6f) * 0.3f, 0.1f, std::sin(a + 0.6f) * 0.3f}, col({1.0f, 0.55f, 0.7f}));
    }
    addCylinder(m.parts[R_CROWN2].mesh, 0.85f, 0.0f, 1.1f, 7, col(leaf * 0.85f));
}

// ---------------- Galecrest (wind bird, original) ----------------
enum { G_BODY, G_HEAD, G_WING_L, G_WING_R, G_TAIL, G_LEG_L, G_LEG_R, G_CREST, G_TAIL2 };
void buildGalecrest(Model& m) {
    const Vec3 down{0.88f, 0.94f, 1.0f}, blue{0.45f, 0.7f, 0.95f}, beak{1.0f, 0.75f, 0.3f};
    addPart(m, {0, 0.8f, 0}, -1);
    addPart(m, {0, 0.35f, -0.4f}, G_BODY);
    addPart(m, {-0.25f, 0.15f, 0}, G_BODY);
    addPart(m, {0.25f, 0.15f, 0}, G_BODY);
    addPart(m, {0, 0.05f, 0.45f}, G_BODY);
    addPart(m, {-0.15f, -0.3f, 0}, G_BODY);
    addPart(m, {0.15f, -0.3f, 0}, G_BODY);
    addPart(m, {0, 0.25f, 0}, G_HEAD, 1);
    addPart(m, {0, 0.0f, 0.55f}, G_BODY, 2);
    addSphere(m.parts[G_BODY].mesh, 0.42f, 7, 5, col(down, S(0.85f, 0.8f, 1.15f)));
    addSphere(m.parts[G_BODY].mesh, 0.3f, 6, 4, col(blue, T(0, 0.12f, 0.1f) * S(0.9f, 0.7f, 1.2f)));
    addSphere(m.parts[G_HEAD].mesh, 0.25f, 6, 5, col(down));
    addCylinder(m.parts[G_HEAD].mesh, 0.08f, 0.0f, 0.3f, 4, col(beak, T(0, -0.02f, -0.2f) * Mat4::rotateX(-kPi / 2)));
    addSphere(m.parts[G_HEAD].mesh, 0.045f, 4, 3, col({0.1f, 0.1f, 0.2f}, T(-0.12f, 0.06f, -0.17f)));
    addSphere(m.parts[G_HEAD].mesh, 0.045f, 4, 3, col({0.1f, 0.1f, 0.2f}, T(0.12f, 0.06f, -0.17f)));
    addFin(m.parts[G_WING_L].mesh, {0, 0, -0.2f}, {-1.0f, 0.1f, 0.1f}, {-0.2f, 0, 0.35f}, col(blue));
    addFin(m.parts[G_WING_R].mesh, {0, 0, -0.2f}, {1.0f, 0.1f, 0.1f}, {0.2f, 0, 0.35f}, col(blue));
    addFin(m.parts[G_TAIL].mesh, {0, 0, 0}, {-0.3f, 0.05f, 0.5f}, {0.3f, 0.05f, 0.5f}, col(blue * 0.9f));
    for (int s = 0; s < 2; ++s)
        addCylinder(m.parts[G_LEG_L + s].mesh, 0.04f, 0.04f, 0.3f, 4, col(beak, Mat4::rotateX(kPi)));
    addFin(m.parts[G_CREST].mesh, {0, 0, 0}, {0, 0.35f, 0.25f}, {0, 0.05f, 0.3f}, col({0.4f, 0.85f, 1.0f}));
    addFin(m.parts[G_TAIL2].mesh, {0, 0, 0}, {-0.2f, 0.1f, 0.9f}, {0.2f, 0.1f, 0.9f}, col({0.6f, 0.9f, 1.0f}));
}


// ---------------- Magmaback (heavy brute, original design) ----------------
// A hunched, knuckle-walking basalt beast with glowing magma seams.
enum { M_BODY, M_HEAD, M_ARM_L, M_ARM_R, M_LEG_L, M_LEG_R, M_PLATES1, M_PLATES2 };
void buildMagmaback(Model& m) {
    const Vec3 rock{0.30f, 0.27f, 0.28f}, seam{1.0f, 0.55f, 0.12f}, belly{0.45f, 0.36f, 0.32f}, eye{1.0f, 0.85f, 0.3f};
    addPart(m, {0, 1.25f, 0}, -1);                 // body (chest)
    addPart(m, {0, 0.35f, -0.75f}, M_BODY);        // head
    addPart(m, {-0.85f, 0.35f, -0.35f}, M_BODY);   // arms
    addPart(m, {0.85f, 0.35f, -0.35f}, M_BODY);
    addPart(m, {-0.45f, -0.45f, 0.45f}, M_BODY);   // legs
    addPart(m, {0.45f, -0.45f, 0.45f}, M_BODY);
    addPart(m, {0, 0.55f, 0}, M_BODY, 1);
    addPart(m, {0, 0.75f, 0.1f}, M_BODY, 2);
    Mesh& b = m.parts[M_BODY].mesh;
    addSphere(b, 0.85f, 8, 6, col(rock, S(1.15f, 0.85f, 1.1f) * Mat4::rotateX(0.3f)));
    addBox(b, {0.45f, 0.35f, 0.08f}, col(belly, T(0, -0.15f, -0.78f) * Mat4::rotateX(0.3f)));
    for (int i = 0; i < 3; ++i)  // glowing magma seams across the back
        addBox(b, {0.6f - 0.1f * i, 0.04f, 0.05f}, col(seam, T(0, 0.55f - 0.12f * i, 0.25f + 0.25f * i) * Mat4::rotateX(0.6f)));
    Mesh& h = m.parts[M_HEAD].mesh;
    addBox(h, {0.32f, 0.26f, 0.3f}, col(rock * 1.15f, T(0, 0, -0.15f)));
    addBox(h, {0.36f, 0.08f, 0.12f}, col(rock * 0.8f, T(0, 0.16f, -0.38f)));  // heavy brow
    addSphere(h, 0.06f, 4, 3, col(eye, T(-0.14f, 0.06f, -0.45f)));
    addSphere(h, 0.06f, 4, 3, col(eye, T(0.14f, 0.06f, -0.45f)));
    for (int side = 0; side < 2; ++side) {
        Mesh& arm = m.parts[M_ARM_L + side].mesh;
        addCylinder(arm, 0.28f, 0.34f, 1.0f, 6, col(rock, Mat4::rotateX(kPi)));
        addSphere(arm, 0.4f, 6, 4, col(rock * 0.85f, T(0, -1.1f, 0)));  // huge fists
        addBox(arm, {0.25f, 0.04f, 0.25f}, col(seam, T(0, -0.85f, 0)));
        Mesh& leg = m.parts[M_LEG_L + side].mesh;
        addCylinder(leg, 0.22f, 0.26f, 0.45f, 6, col(rock, Mat4::rotateX(kPi)));
        addBox(leg, {0.25f, 0.1f, 0.3f}, col(rock * 0.8f, T(0, -0.5f, -0.05f)));
    }
    // evolution: basalt shoulder slabs, then erupting magma spires
    addBox(m.parts[M_PLATES1].mesh, {0.95f, 0.1f, 0.35f}, col(rock * 0.7f, Mat4::rotateX(0.2f)));
    for (int i = 0; i < 4; ++i)
        addCylinder(m.parts[M_PLATES2].mesh, 0.14f, 0.0f, 0.55f, 4,
                    col(i % 2 ? seam : rock * 0.6f, T(-0.45f + 0.3f * i, 0, 0.1f * (i % 2)) * Mat4::rotateZ(0.25f * (i - 1.5f))));
}

// ---------------- Clingtail (moss gecko climber, original design) ----------------
// A low, flat-bodied cave gecko: mottled moss-green hide, amber toe pads,
// a curled tail and a leafy frill that grows with each evolution stage.
enum { C_BODY, C_HEAD, C_LEG_FL, C_LEG_FR, C_LEG_BL, C_LEG_BR, C_TAIL, C_FRILL1, C_FRILL2 };
void buildClingtail(Model& m) {
    const Vec3 hide{0.42f, 0.58f, 0.36f}, belly{0.78f, 0.8f, 0.55f}, pad{1.0f, 0.65f, 0.2f}, eye{0.95f, 0.85f, 0.2f};
    addPart(m, {0, 0.32f, 0}, -1);
    addPart(m, {0, 0.06f, -0.62f}, C_BODY);
    addPart(m, {-0.3f, -0.02f, -0.3f}, C_BODY);
    addPart(m, {0.3f, -0.02f, -0.3f}, C_BODY);
    addPart(m, {-0.3f, -0.02f, 0.3f}, C_BODY);
    addPart(m, {0.3f, -0.02f, 0.3f}, C_BODY);
    addPart(m, {0, 0.02f, 0.5f}, C_BODY);
    addPart(m, {0, 0.2f, 0.0f}, C_BODY, 1);
    addPart(m, {0, 0.12f, -0.1f}, C_HEAD, 2);
    Mesh& b = m.parts[C_BODY].mesh;
    addSphere(b, 0.42f, 8, 5, col(hide, S(0.75f, 0.42f, 1.3f)));
    addSphere(b, 0.3f, 6, 4, col(belly, T(0, -0.08f, 0) * S(0.8f, 0.3f, 1.2f)));
    for (int i = 0; i < 4; ++i)  // darker mottling along the back
        addSphere(b, 0.09f, 4, 3, col(hide * 0.65f, T(i % 2 ? 0.12f : -0.12f, 0.15f, -0.3f + 0.2f * i) * S(1, 0.4f, 1)));
    Mesh& h = m.parts[C_HEAD].mesh;
    addSphere(h, 0.26f, 7, 5, col(hide * 1.08f, S(1.0f, 0.6f, 1.15f)));
    addSphere(h, 0.09f, 5, 4, col(eye, T(-0.17f, 0.1f, -0.05f)));
    addSphere(h, 0.09f, 5, 4, col(eye, T(0.17f, 0.1f, -0.05f)));
    addSphere(h, 0.04f, 4, 3, col({0.08f, 0.08f, 0.1f}, T(-0.2f, 0.12f, -0.11f)));
    addSphere(h, 0.04f, 4, 3, col({0.08f, 0.08f, 0.1f}, T(0.2f, 0.12f, -0.11f)));
    for (int i = 0; i < 4; ++i) {
        float sx = (i % 2) ? 1.f : -1.f;
        Mesh& leg = m.parts[C_LEG_FL + i].mesh;
        addCylinder(leg, 0.07f, 0.06f, 0.32f, 5, col(hide, Mat4::rotateZ(sx * -1.9f)));
        addSphere(leg, 0.1f, 5, 3, col(pad, T(sx * 0.3f, -0.12f, 0) * S(1, 0.4f, 1)));  // sticky toe pad
    }
    Mesh& tl = m.parts[C_TAIL].mesh;
    for (int i = 0; i < 5; ++i) {  // tapering tail that curls up at the tip
        float k = i / 4.f;
        addSphere(tl, 0.16f * (1.f - 0.7f * k), 5, 4, col(i % 2 ? hide : hide * 0.75f, T(0, 0.1f * k * k * 3.f, 0.22f * i)));
    }
    for (int i = 0; i < 3; ++i)  // stage 1: a ridge of leafy frills down the back
        addFin(m.parts[C_FRILL1].mesh, {0, 0, -0.3f + 0.3f * i}, {0, 0.22f, -0.2f + 0.3f * i}, {0, 0, -0.1f + 0.3f * i},
               col({0.55f, 0.85f, 0.35f}));
    addFin(m.parts[C_FRILL2].mesh, {-0.15f, 0, 0}, {-0.45f, 0.25f, 0.15f}, {-0.1f, 0.05f, 0.2f}, col({0.85f, 0.7f, 0.3f}));
    addFin(m.parts[C_FRILL2].mesh, {0.15f, 0, 0}, {0.45f, 0.25f, 0.15f}, {0.1f, 0.05f, 0.2f}, col({0.85f, 0.7f, 0.3f}));
}

// ---------------- Springhop (storm cricket, original design) ----------------
// A round slate-blue cricket with huge folded hind legs, a yellow zig-zag
// stripe and spark-tipped feelers. Stage 1 adds wing cases, stage 2 a crest.
enum { H_BODY, H_HEAD, H_HIND_L, H_HIND_R, H_SHIN_L, H_SHIN_R, H_FRONT_L, H_FRONT_R, H_WINGS, H_CREST };
void buildSpringhop(Model& m) {
    const Vec3 shell{0.42f, 0.5f, 0.68f}, belly{0.75f, 0.8f, 0.9f}, bolt{1.0f, 0.88f, 0.25f}, eye{0.2f, 0.95f, 1.0f};
    addPart(m, {0, 0.6f, 0}, -1);
    addPart(m, {0, 0.18f, -0.45f}, H_BODY);
    addPart(m, {-0.32f, 0.05f, 0.15f}, H_BODY);
    addPart(m, {0.32f, 0.05f, 0.15f}, H_BODY);
    addPart(m, {0, 0.35f, 0.42f}, H_HIND_L);   // knee: shin hangs from the raised thigh
    addPart(m, {0, 0.35f, 0.42f}, H_HIND_R);
    addPart(m, {-0.2f, -0.15f, -0.3f}, H_BODY);
    addPart(m, {0.2f, -0.15f, -0.3f}, H_BODY);
    addPart(m, {0, 0.25f, 0.1f}, H_BODY, 1);
    addPart(m, {0, 0.2f, -0.05f}, H_HEAD, 2);
    Mesh& b = m.parts[H_BODY].mesh;
    addSphere(b, 0.4f, 8, 6, col(shell, S(0.85f, 0.75f, 1.1f)));
    addSphere(b, 0.3f, 6, 4, col(belly, T(0, -0.12f, -0.05f) * S(0.85f, 0.6f, 1.1f)));
    for (int i = 0; i < 3; ++i)  // zig-zag stripe down the back
        addBox(b, {0.05f, 0.03f, 0.12f}, col(bolt, T(i % 2 ? 0.07f : -0.07f, 0.29f, -0.22f + 0.2f * i) * Mat4::rotateY(i % 2 ? 0.6f : -0.6f)));
    Mesh& h = m.parts[H_HEAD].mesh;
    addSphere(h, 0.24f, 7, 5, col(shell * 1.1f));
    addSphere(h, 0.08f, 5, 4, col(eye, T(-0.15f, 0.06f, -0.14f)));
    addSphere(h, 0.08f, 5, 4, col(eye, T(0.15f, 0.06f, -0.14f)));
    for (int s = 0; s < 2; ++s) {
        float sx = s ? 1.f : -1.f;
        addCylinder(h, 0.02f, 0.015f, 0.6f, 3, col(shell * 0.7f, T(sx * 0.08f, 0.18f, -0.1f) * Mat4::rotateX(-0.5f) * Mat4::rotateZ(sx * -0.35f)));
        addSphere(h, 0.05f, 4, 3, col(bolt, T(sx * 0.3f, 0.7f, -0.38f)));  // spark tips
        Mesh& thigh = m.parts[H_HIND_L + s].mesh;
        addSphere(thigh, 0.17f, 6, 4, col(shell * 0.9f, T(0, 0.18f, 0.2f) * S(0.7f, 1.0f, 1.9f) * Mat4::rotateX(0.5f)));
        Mesh& shin = m.parts[H_SHIN_L + s].mesh;
        addCylinder(shin, 0.06f, 0.05f, 0.75f, 5, col(shell * 0.75f, Mat4::rotateX(kPi - 0.35f)));
        addBox(shin, {0.08f, 0.04f, 0.16f}, col(bolt, T(0, -0.72f, 0.2f)));
        Mesh& fr = m.parts[H_FRONT_L + s].mesh;
        addCylinder(fr, 0.04f, 0.035f, 0.45f, 4, col(shell * 0.8f, Mat4::rotateX(kPi)));
    }
    addFin(m.parts[H_WINGS].mesh, {-0.05f, 0, -0.2f}, {-0.35f, 0.02f, 0.55f}, {-0.02f, 0, 0.5f}, col({0.6f, 0.75f, 0.95f}));
    addFin(m.parts[H_WINGS].mesh, {0.05f, 0, -0.2f}, {0.35f, 0.02f, 0.55f}, {0.02f, 0, 0.5f}, col({0.6f, 0.75f, 0.95f}));
    addFin(m.parts[H_CREST].mesh, {0, 0, 0.05f}, {0, 0.3f, 0.15f}, {0, 0.02f, 0.25f}, col(bolt));
}

// ---------------- Lumisprite (light moth-wisp, original design) ----------------
// A hovering orb of warm light with four pale moth wings, feathered antennae and
// a trailing wisp tail. Stage 1 adds a halo ring, stage 2 a second wing pair.
enum { L_BODY, L_WING_FL, L_WING_FR, L_WING_BL, L_WING_BR, L_TAIL, L_HALO, L_WING2 };
void buildLumisprite(Model& m) {
    const Vec3 glow{1.0f, 0.95f, 0.7f}, core{1.0f, 0.85f, 0.45f}, wing{0.95f, 0.9f, 1.0f}, dusk{0.7f, 0.6f, 0.9f};
    addPart(m, {0, 0.75f, 0}, -1);
    addPart(m, {-0.12f, 0.1f, -0.05f}, L_BODY);
    addPart(m, {0.12f, 0.1f, -0.05f}, L_BODY);
    addPart(m, {-0.1f, -0.05f, 0.1f}, L_BODY);
    addPart(m, {0.1f, -0.05f, 0.1f}, L_BODY);
    addPart(m, {0, -0.15f, 0.2f}, L_BODY);
    addPart(m, {0, 0.42f, 0}, L_BODY, 1);
    addPart(m, {0, 0.05f, 0.05f}, L_BODY, 2);
    Mesh& b = m.parts[L_BODY].mesh;
    addSphere(b, 0.28f, 8, 6, col(glow));
    addSphere(b, 0.18f, 6, 4, col(core, T(0, -0.05f, 0.05f)));
    addSphere(b, 0.06f, 4, 3, col({0.25f, 0.2f, 0.45f}, T(-0.1f, 0.06f, -0.24f)));
    addSphere(b, 0.06f, 4, 3, col({0.25f, 0.2f, 0.45f}, T(0.1f, 0.06f, -0.24f)));
    for (int s = 0; s < 2; ++s) {  // feathered antennae
        float sx = s ? 1.f : -1.f;
        addFin(b, {sx * 0.08f, 0.22f, -0.15f}, {sx * 0.3f, 0.55f, -0.35f}, {sx * 0.18f, 0.4f, -0.2f}, col(dusk));
    }
    addFin(m.parts[L_WING_FL].mesh, {0, 0, 0}, {-0.75f, 0.25f, -0.25f}, {-0.6f, -0.05f, 0.15f}, col(wing));
    addFin(m.parts[L_WING_FR].mesh, {0, 0, 0}, {0.75f, 0.25f, -0.25f}, {0.6f, -0.05f, 0.15f}, col(wing));
    addFin(m.parts[L_WING_BL].mesh, {0, 0, 0}, {-0.5f, -0.05f, 0.35f}, {-0.2f, -0.1f, 0.45f}, col(dusk));
    addFin(m.parts[L_WING_BR].mesh, {0, 0, 0}, {0.5f, -0.05f, 0.35f}, {0.2f, -0.1f, 0.45f}, col(dusk));
    for (int i = 0; i < 3; ++i)  // wisp tail, fading
        addSphere(m.parts[L_TAIL].mesh, 0.1f - 0.025f * i, 5, 3, col(glow * (0.9f - 0.2f * i), T(0, -0.05f * i, 0.18f * i)));
    for (int i = 0; i < 8; ++i) {  // halo ring of motes
        float a = i * kPi / 4;
        addSphere(m.parts[L_HALO].mesh, 0.05f, 4, 3, col(core, T(std::cos(a) * 0.3f, 0, std::sin(a) * 0.3f)));
    }
    addFin(m.parts[L_WING2].mesh, {-0.1f, 0, 0}, {-0.95f, 0.5f, 0.05f}, {-0.55f, 0.3f, 0.3f}, col(core));
    addFin(m.parts[L_WING2].mesh, {0.1f, 0, 0}, {0.95f, 0.5f, 0.05f}, {0.55f, 0.3f, 0.3f}, col(core));
}

// ---------------- Frostmaw (snow badger, original design) ----------------
// A low, broad snow badger: white-and-slate striped coat, a short blunt snout,
// two icicle tusks and a mane of frost crystals that grows with each stage.
enum { W_BODY, W_HEAD, W_LEG_FL, W_LEG_FR, W_LEG_BL, W_LEG_BR, W_MANE1, W_MANE2 };
void buildFrostmaw(Model& m) {
    const Vec3 fur{0.92f, 0.94f, 0.98f}, slate{0.38f, 0.42f, 0.52f}, ice{0.65f, 0.85f, 1.0f}, nose{0.2f, 0.2f, 0.28f};
    addPart(m, {0, 0.62f, 0}, -1);
    addPart(m, {0, 0.1f, -0.75f}, W_BODY);
    addPart(m, {-0.38f, -0.22f, -0.4f}, W_BODY);
    addPart(m, {0.38f, -0.22f, -0.4f}, W_BODY);
    addPart(m, {-0.38f, -0.22f, 0.4f}, W_BODY);
    addPart(m, {0.38f, -0.22f, 0.4f}, W_BODY);
    addPart(m, {0, 0.35f, -0.2f}, W_BODY, 1);
    addPart(m, {0, 0.45f, 0.1f}, W_BODY, 2);
    Mesh& b = m.parts[W_BODY].mesh;
    addSphere(b, 0.6f, 8, 6, col(fur, S(0.95f, 0.65f, 1.25f)));
    addBox(b, {0.12f, 0.04f, 0.6f}, col(slate, T(0, 0.38f, 0)));  // slate back stripe
    addSphere(b, 0.2f, 5, 4, col(fur * 0.9f, T(0, 0.05f, 0.75f)));  // stubby tail
    Mesh& h = m.parts[W_HEAD].mesh;
    addSphere(h, 0.34f, 7, 5, col(fur, S(1.05f, 0.85f, 1.0f)));
    addBox(h, {0.06f, 0.2f, 0.3f}, col(slate, T(-0.17f, 0.12f, -0.05f)));  // face stripes
    addBox(h, {0.06f, 0.2f, 0.3f}, col(slate, T(0.17f, 0.12f, -0.05f)));
    addSphere(h, 0.16f, 5, 4, col(fur * 0.95f, T(0, -0.06f, -0.32f)));  // snout
    addSphere(h, 0.06f, 4, 3, col(nose, T(0, -0.02f, -0.47f)));
    addSphere(h, 0.05f, 4, 3, col(nose, T(-0.13f, 0.1f, -0.3f)));
    addSphere(h, 0.05f, 4, 3, col(nose, T(0.13f, 0.1f, -0.3f)));
    for (int s = 0; s < 2; ++s) {
        float sx = s ? 1.f : -1.f;
        addCylinder(h, 0.05f, 0.0f, 0.3f, 4, col(ice, T(sx * 0.1f, -0.15f, -0.4f) * Mat4::rotateX(kPi)));  // icicle tusks
    }
    for (int i = 0; i < 4; ++i) {
        addCylinder(m.parts[W_LEG_FL + i].mesh, 0.13f, 0.12f, 0.32f, 5, col(slate, Mat4::rotateX(kPi)));
        addBox(m.parts[W_LEG_FL + i].mesh, {0.14f, 0.05f, 0.17f}, col(fur * 0.85f, T(0, -0.34f, -0.04f)));
    }
    for (int i = 0; i < 5; ++i)  // frost crystal mane
        addCylinder(m.parts[W_MANE1].mesh, 0.09f, 0.0f, 0.35f + 0.08f * (i % 2), 4,
                    col(ice, T(-0.3f + 0.15f * i, 0, 0) * Mat4::rotateZ(0.5f - 0.25f * i)));
    for (int i = 0; i < 4; ++i)
        addCylinder(m.parts[W_MANE2].mesh, 0.12f, 0.0f, 0.55f, 4, col(ice * 1.05f, T(-0.25f + 0.17f * i, 0, 0.2f * (i % 2)) * Mat4::rotateX(0.4f)));
}

// ---------------- Pyrowing (aerial fire striker, original design) ----------------
// A lean ember falcon: charcoal back, glowing orange breast, soot-black wingtips,
// a three-plume crest that smoulders like a wick and a forked tail with hot tips.
enum { P_BODY, P_HEAD, P_WING_L, P_WING_R, P_TAIL, P_LEG_L, P_LEG_R, P_CREST, P_TAIL2 };
void buildPyrowing(Model& m) {
    const Vec3 coal{0.28f, 0.2f, 0.2f}, ember{1.0f, 0.5f, 0.15f}, glow{1.0f, 0.82f, 0.35f}, soot{0.12f, 0.1f, 0.1f},
        beak{0.95f, 0.85f, 0.55f};
    addPart(m, {0, 0.62f, 0}, -1);
    addPart(m, {0, 0.28f, -0.32f}, P_BODY);
    addPart(m, {-0.2f, 0.12f, -0.02f}, P_BODY);
    addPart(m, {0.2f, 0.12f, -0.02f}, P_BODY);
    addPart(m, {0, 0.02f, 0.36f}, P_BODY);
    addPart(m, {-0.12f, -0.25f, 0}, P_BODY);
    addPart(m, {0.12f, -0.25f, 0}, P_BODY);
    addPart(m, {0, 0.2f, 0.02f}, P_HEAD, 1);
    addPart(m, {0, 0.0f, 0.45f}, P_BODY, 2);
    Mesh& b = m.parts[P_BODY].mesh;
    addSphere(b, 0.32f, 7, 5, col(coal, S(0.8f, 0.8f, 1.25f)));
    addSphere(b, 0.24f, 6, 4, col(ember, T(0, -0.06f, -0.12f) * S(0.85f, 0.85f, 1.1f)));  // glowing breast
    Mesh& h = m.parts[P_HEAD].mesh;
    addSphere(h, 0.2f, 6, 5, col(coal));
    addSphere(h, 0.12f, 5, 4, col(ember, T(0, -0.06f, -0.08f)));  // throat
    addCylinder(h, 0.06f, 0.0f, 0.2f, 4, col(beak, T(0, -0.02f, -0.16f) * Mat4::rotateX(-kPi / 2 - 0.35f)));  // hooked beak
    addSphere(h, 0.04f, 4, 3, col(glow, T(-0.1f, 0.05f, -0.13f)));
    addSphere(h, 0.04f, 4, 3, col(glow, T(0.1f, 0.05f, -0.13f)));
    for (int s = 0; s < 2; ++s) {
        float sx = s ? 1.f : -1.f;
        Mesh& w = m.parts[P_WING_L + s].mesh;
        addFin(w, {0, 0, -0.15f}, {sx * 0.75f, 0.05f, 0.0f}, {sx * 0.15f, 0, 0.3f}, col(coal * 1.2f));
        addFin(w, {sx * 0.55f, 0.01f, -0.05f}, {sx * 1.05f, 0.04f, 0.12f}, {sx * 0.6f, 0.01f, 0.25f}, col(soot));  // sooty tip
        addFin(w, {sx * 0.1f, -0.01f, -0.05f}, {sx * 0.6f, 0.0f, 0.05f}, {sx * 0.2f, -0.01f, 0.2f}, col(ember));  // ember lining
        addCylinder(m.parts[P_LEG_L + s].mesh, 0.035f, 0.03f, 0.26f, 4, col(beak, Mat4::rotateX(kPi)));
    }
    addFin(m.parts[P_TAIL].mesh, {0, 0, 0}, {-0.22f, 0.04f, 0.45f}, {0.0f, 0.03f, 0.3f}, col(coal));
    addFin(m.parts[P_TAIL].mesh, {0, 0, 0}, {0.22f, 0.04f, 0.45f}, {0.0f, 0.03f, 0.3f}, col(coal));
    addSphere(m.parts[P_TAIL].mesh, 0.05f, 4, 3, col(glow, T(-0.22f, 0.04f, 0.47f)));
    addSphere(m.parts[P_TAIL].mesh, 0.05f, 4, 3, col(glow, T(0.22f, 0.04f, 0.47f)));
    for (int i = 0; i < 3; ++i)  // smouldering crest plumes
        addFin(m.parts[P_CREST].mesh, {0, 0, 0.0f}, {(i - 1) * 0.08f, 0.32f - 0.06f * std::abs(i - 1), 0.12f},
               {(i - 1) * 0.04f, 0.04f, 0.2f}, col(i == 1 ? glow : ember));
    addFin(m.parts[P_TAIL2].mesh, {0, 0, 0}, {-0.3f, 0.06f, 0.75f}, {0.3f, 0.06f, 0.75f}, col(ember));
}

// ---------------- Burrowfang (ambush digger, original design) ----------------
// A stocky, low-slung digger with dusty ochre fur, a slate shovel plate over its snout,
// two jutting lower fangs, small bright eyes and huge amber digging claws on its forelegs.
enum { D_BODY, D_HEAD, D_LEG_FL, D_LEG_FR, D_LEG_BL, D_LEG_BR, D_RIDGE1, D_RIDGE2 };
void buildBurrowfang(Model& m) {
    const Vec3 fur{0.72f, 0.56f, 0.34f}, dark{0.45f, 0.34f, 0.22f}, slate{0.42f, 0.44f, 0.48f}, claw{0.95f, 0.7f, 0.3f},
        fang{0.95f, 0.92f, 0.85f}, eye{0.95f, 0.85f, 0.3f};
    addPart(m, {0, 0.5f, 0}, -1);
    addPart(m, {0, 0.05f, -0.72f}, D_BODY);
    addPart(m, {-0.42f, -0.15f, -0.42f}, D_BODY);
    addPart(m, {0.42f, -0.15f, -0.42f}, D_BODY);
    addPart(m, {-0.38f, -0.15f, 0.42f}, D_BODY);
    addPart(m, {0.38f, -0.15f, 0.42f}, D_BODY);
    addPart(m, {0, 0.38f, -0.1f}, D_BODY, 1);
    addPart(m, {0, 0.42f, 0.25f}, D_BODY, 2);
    Mesh& b = m.parts[D_BODY].mesh;
    addSphere(b, 0.55f, 8, 6, col(fur, S(1.0f, 0.7f, 1.3f)));
    addSphere(b, 0.4f, 6, 4, col(dark, T(0, 0.18f, 0.1f) * S(0.9f, 0.5f, 1.2f)));  // darker saddle
    addCylinder(b, 0.12f, 0.03f, 0.35f, 5, col(dark, T(0, 0.0f, 0.68f) * Mat4::rotateX(kPi / 2 + 0.3f)));  // stubby tail
    Mesh& h = m.parts[D_HEAD].mesh;
    addSphere(h, 0.3f, 7, 5, col(fur, S(1.1f, 0.8f, 1.1f)));
    addBox(h, {0.24f, 0.04f, 0.26f}, col(slate, T(0, 0.17f, -0.12f) * Mat4::rotateX(0.25f)));  // shovel plate
    addBox(h, {0.2f, 0.03f, 0.06f}, col(slate * 0.9f, T(0, 0.08f, -0.38f)));                  // plate lip
    addSphere(h, 0.06f, 4, 3, col({0.15f, 0.12f, 0.12f}, T(0, -0.02f, -0.36f)));               // nose
    addSphere(h, 0.045f, 4, 3, col(eye, T(-0.15f, 0.08f, -0.22f)));
    addSphere(h, 0.045f, 4, 3, col(eye, T(0.15f, 0.08f, -0.22f)));
    for (int s = 0; s < 2; ++s) {
        float sx = s ? 1.f : -1.f;
        addCylinder(h, 0.045f, 0.0f, 0.2f, 4, col(fang, T(sx * 0.09f, -0.14f, -0.3f)));  // jutting lower fangs
    }
    for (int i = 0; i < 4; ++i) {
        Mesh& l = m.parts[D_LEG_FL + i].mesh;
        bool front = i < 2;
        addCylinder(l, front ? 0.16f : 0.13f, front ? 0.14f : 0.12f, 0.3f, 5, col(dark, Mat4::rotateX(kPi)));
        if (front)
            for (int c = -1; c <= 1; ++c)  // big amber digging claws
                addCylinder(l, 0.05f, 0.0f, 0.26f, 4,
                            col(claw, T(c * 0.07f, -0.32f, -0.08f) * Mat4::rotateX(-kPi / 2 - 0.5f)));
        else
            addBox(l, {0.12f, 0.04f, 0.14f}, col(dark * 0.9f, T(0, -0.32f, -0.03f)));
    }
    for (int i = 0; i < 3; ++i)  // a ridge of stiff dark bristles, growing with evolution
        addCylinder(m.parts[D_RIDGE1].mesh, 0.07f, 0.0f, 0.22f, 4, col(dark, T(0, 0, -0.2f + 0.2f * i)));
    for (int i = 0; i < 3; ++i)
        addBox(m.parts[D_RIDGE2].mesh, {0.16f, 0.05f, 0.1f}, col(slate, T(0, 0.02f, -0.15f + 0.15f * i)));  // stone back plates
}

// ---------------- Stormtail (lightning dasher, original design) ----------------
// A sleek, long-bodied storm marten: slate-blue fur, a pale belly, copper-tipped ear tufts
// and a jagged zigzag tail whose tips glow like charged wire.
enum { K_BODY, K_HEAD, K_LEG_FL, K_LEG_FR, K_LEG_BL, K_LEG_BR, K_TAIL, K_TUFTS, K_TAILTIP };
void buildStormtail(Model& m) {
    const Vec3 fur{0.36f, 0.45f, 0.62f}, belly{0.82f, 0.85f, 0.9f}, copper{0.9f, 0.6f, 0.35f}, glow{0.55f, 0.9f, 1.0f},
        eye{0.7f, 0.95f, 1.0f};
    addPart(m, {0, 0.42f, 0}, -1);
    addPart(m, {0, 0.12f, -0.55f}, K_BODY);
    addPart(m, {-0.18f, -0.12f, -0.32f}, K_BODY);
    addPart(m, {0.18f, -0.12f, -0.32f}, K_BODY);
    addPart(m, {-0.18f, -0.12f, 0.32f}, K_BODY);
    addPart(m, {0.18f, -0.12f, 0.32f}, K_BODY);
    addPart(m, {0, 0.06f, 0.45f}, K_BODY);
    addPart(m, {0, 0.16f, 0.0f}, K_HEAD, 1);
    addPart(m, {0, 0.2f, 0.9f}, K_TAIL, 2);
    Mesh& b = m.parts[K_BODY].mesh;
    addSphere(b, 0.3f, 7, 5, col(fur, S(0.75f, 0.7f, 1.7f)));
    addSphere(b, 0.22f, 6, 4, col(belly, T(0, -0.08f, -0.05f) * S(0.7f, 0.5f, 1.5f)));
    Mesh& h = m.parts[K_HEAD].mesh;
    addSphere(h, 0.2f, 6, 5, col(fur, S(0.95f, 0.85f, 1.2f)));
    addSphere(h, 0.1f, 5, 4, col(belly, T(0, -0.05f, -0.17f)));  // muzzle
    addSphere(h, 0.04f, 4, 3, col({0.1f, 0.1f, 0.15f}, T(0, -0.02f, -0.27f)));
    addSphere(h, 0.045f, 4, 3, col(eye, T(-0.1f, 0.05f, -0.15f)));
    addSphere(h, 0.045f, 4, 3, col(eye, T(0.1f, 0.05f, -0.15f)));
    for (int s = 0; s < 2; ++s) {
        float sx = s ? 1.f : -1.f;
        addCylinder(h, 0.06f, 0.02f, 0.16f, 4, col(fur, T(sx * 0.12f, 0.14f, 0.02f) * Mat4::rotateZ(-sx * 0.3f)));  // ears
        addCylinder(m.parts[K_TUFTS].mesh, 0.03f, 0.0f, 0.18f, 4, col(copper, T(sx * 0.16f, 0.12f, 0.02f) * Mat4::rotateZ(-sx * 0.5f)));
    }
    for (int i = 0; i < 4; ++i) {
        addCylinder(m.parts[K_LEG_FL + i].mesh, 0.07f, 0.06f, 0.3f, 5, col(fur * 0.85f, Mat4::rotateX(kPi)));
        addSphere(m.parts[K_LEG_FL + i].mesh, 0.07f, 4, 3, col(belly, T(0, -0.31f, -0.03f)));
    }
    // Zigzag tail: alternating angled segments, tips glowing like charged wire.
    Mesh& t = m.parts[K_TAIL].mesh;
    Vec3 p{0, 0, 0};
    for (int i = 0; i < 4; ++i) {
        Vec3 q = p + Vec3{(i % 2 ? -0.16f : 0.16f), 0.08f, 0.2f};
        Vec3 d = q - p;
        float len = length(d);
        Mat4 xf = Mat4::translate(p) * Mat4::rotateY(std::atan2(d.x, d.z)) * Mat4::rotateX(kPi / 2 - std::asin(d.y / len));
        addCylinder(t, 0.08f - 0.012f * i, 0.07f - 0.012f * i, len, 5, col(i == 3 ? glow : fur, xf));
        addSphere(t, 0.07f - 0.012f * i, 4, 3, col(i % 2 ? glow : fur, Mat4::translate(q)));
        p = q;
    }
    addCylinder(m.parts[K_TAILTIP].mesh, 0.07f, 0.0f, 0.3f, 4, col(glow, Mat4::rotateX(kPi / 2 + 0.4f)));
}

// ---------------- Abysshell (armoured underwater guardian, original design) ----------------
// A squat deep-water walker under a heavy bell-shaped dome of teal shell, ridged like cast
// bronze and freckled with pale glowing spots, on four stubby pillar legs with a hooked beak.
enum { A_BODY, A_HEAD, A_LEG_FL, A_LEG_FR, A_LEG_BL, A_LEG_BR, A_SPOTS, A_CREST };
void buildAbysshell(Model& m) {
    const Vec3 shell{0.2f, 0.42f, 0.45f}, rim{0.6f, 0.5f, 0.32f}, skin{0.55f, 0.6f, 0.52f}, glow{0.75f, 1.0f, 0.95f},
        beak{0.35f, 0.32f, 0.28f};
    addPart(m, {0, 0.55f, 0}, -1);
    addPart(m, {0, 0.05f, -0.85f}, A_BODY);
    addPart(m, {-0.55f, -0.2f, -0.45f}, A_BODY);
    addPart(m, {0.55f, -0.2f, -0.45f}, A_BODY);
    addPart(m, {-0.55f, -0.2f, 0.45f}, A_BODY);
    addPart(m, {0.55f, -0.2f, 0.45f}, A_BODY);
    addPart(m, {0, 0.0f, 0}, A_BODY, 1);
    addPart(m, {0, 0.75f, 0}, A_BODY, 2);
    Mesh& b = m.parts[A_BODY].mesh;
    addSphere(b, 0.85f, 10, 6, col(shell, T(0, 0.1f, 0) * S(1.0f, 0.75f, 1.05f)));  // the bell dome
    addCylinder(b, 0.92f, 0.95f, 0.18f, 12, col(rim, T(0, -0.12f, 0)));               // bronze-coloured rim
    for (int i = 0; i < 6; ++i) {                                                    // ridges down the dome
        float a = i * kPi / 3;
        addBox(b, {0.05f, 0.3f, 0.06f}, col(shell * 0.8f, T(std::cos(a) * 0.72f, 0.3f, std::sin(a) * 0.72f) *
                                                              Mat4::rotateY(-a) * Mat4::rotateZ(0.6f)));
    }
    addSphere(b, 0.6f, 7, 4, col(skin, T(0, -0.2f, 0) * S(1.1f, 0.4f, 1.1f)));  // underside
    Mesh& h = m.parts[A_HEAD].mesh;
    addSphere(h, 0.3f, 7, 5, col(skin, S(1.0f, 0.85f, 1.1f)));
    addCylinder(h, 0.13f, 0.0f, 0.22f, 5, col(beak, T(0, -0.06f, -0.28f) * Mat4::rotateX(-kPi / 2 - 0.5f)));  // hooked beak
    addSphere(h, 0.06f, 4, 3, col(glow, T(-0.16f, 0.1f, -0.2f)));
    addSphere(h, 0.06f, 4, 3, col(glow, T(0.16f, 0.1f, -0.2f)));
    for (int i = 0; i < 4; ++i) {
        addCylinder(m.parts[A_LEG_FL + i].mesh, 0.2f, 0.22f, 0.35f, 6, col(skin, Mat4::rotateX(kPi)));  // pillar legs
        addCylinder(m.parts[A_LEG_FL + i].mesh, 0.24f, 0.24f, 0.06f, 6, col(beak, T(0, -0.38f, 0)));
    }
    for (int i = 0; i < 9; ++i) {  // pale glowing spots, which multiply as it evolves
        float a = i * 2.39996f, rr = 0.35f + 0.05f * (i % 3);
        addSphere(m.parts[A_SPOTS].mesh, 0.07f, 4, 3, col(glow, T(std::cos(a) * rr, 0.62f + 0.04f * (i % 2), std::sin(a) * rr)));
    }
    for (int i = 0; i < 3; ++i)  // a crown of short spines on top of the dome
        addCylinder(m.parts[A_CREST].mesh, 0.08f, 0.0f, 0.3f, 4, col(rim, T((i - 1) * 0.22f, 0, 0) * Mat4::rotateZ((1 - i) * 0.3f)));
}

// Gait helper: leg swing for quadrupeds.
float gait(float t, float phase, float amount) { return std::sin(t + phase) * amount; }

}  // namespace

void ModelBank::build() {
    buildFenna(models_[MDL_FENNA]);
    buildStonehorn(models_[MDL_STONEHORN]);
    buildEmberclaw(models_[MDL_EMBERCLAW]);
    buildTidefin(models_[MDL_TIDEFIN]);
    buildBramble(models_[MDL_BRAMBLE]);
    buildCage(models_[MDL_CAGE]);
    buildMote(models_[MDL_MOTE]);
    buildHeartstone(models_[MDL_HEARTSTONE]);
    buildThornroot(models_[MDL_THORNROOT]);
    buildGalecrest(models_[MDL_GALECREST]);
    buildMagmaback(models_[MDL_MAGMABACK]);
    buildClingtail(models_[MDL_CLINGTAIL]);
    buildSpringhop(models_[MDL_SPRINGHOP]);
    buildLumisprite(models_[MDL_LUMISPRITE]);
    buildFrostmaw(models_[MDL_FROSTMAW]);
    buildPyrowing(models_[MDL_PYROWING]);
    buildBurrowfang(models_[MDL_BURROWFANG]);
    buildStormtail(models_[MDL_STORMTAIL]);
    buildAbysshell(models_[MDL_ABYSSHELL]);
}

const char* ModelBank::fileName(ModelId id) {
    static const char* kNames[MDL_COUNT] = {"fenna", "stonehorn", "emberclaw", "tidefin", "bramble", "cage",
                                            "mote", "heartstone", "thornroot", "galecrest", "magmaback", "clingtail", "springhop", "lumisprite", "frostmaw", "pyrowing", "burrowfang", "stormtail", "abysshell"};
    return kNames[id];
}

int ModelBank::loadOverrides(const std::string& dir) {
    int n = 0;
    overrideLog.clear();
    for (int i = 0; i < MDL_COUNT; ++i) {
        overrides_[i].reset();
        for (const char* ext : {".glb", ".gltf", ".obj"}) {
            std::string path = dir + "/" + fileName(ModelId(i)) + ext;
            if (FILE* f = std::fopen(path.c_str(), "rb")) std::fclose(f);
            else continue;
            auto m = std::make_shared<ImportedModel>();
            std::string err;
            if (loadModel(path, *m, &err)) {
                overrideLog.push_back("loaded " + path + " (" + std::to_string(m->triangleCount()) + " tris, " +
                                      std::to_string(m->clips.size()) + " clips)");
                overrides_[i] = m;
                ++n;
            } else {
                overrideLog.push_back("FAILED " + path + ": " + err);
            }
            break;
        }
    }
    return n;
}

// Clip names an imported model can provide (first match wins).
static int pickClip(const ImportedModel& m, const AnimState& a, float& t) {
    auto first = [&](std::initializer_list<const char*> names) {
        for (const char* n : names) {
            int c = m.findClip(n);
            if (c >= 0) return c;
        }
        return -1;
    };
    t = a.time;
    if (a.specialT >= 0) {
        int c = first({"special"});
        if (c >= 0) { t = std::min(a.specialT, 0.999f) * m.clips[c].duration; return c; }
    }
    if (a.attackT >= 0) {
        int c = first({"attack"});
        if (c >= 0) { t = std::min(a.attackT, 0.999f) * m.clips[c].duration; return c; }
    }
    int c = -1;
    switch (a.mode) {
        case AnimMode::Air: c = first({"jump", "fall"}); break;
        case AnimMode::Glide: c = first({"glide", "jump"}); break;
        case AnimMode::Swim: c = first({"swim"}); break;
        case AnimMode::Climb: c = first({"climb"}); break;
        case AnimMode::Dodge: c = first({"dodge", "roll"}); break;
        case AnimMode::Charge: c = first({"charge", "run"}); break;
        case AnimMode::Hurt: c = first({"hurt"}); break;
        default: break;
    }
    if (c < 0 && a.speed01 > 0.6f) c = first({"run", "walk"});
    if (c < 0 && a.speed01 > 0.1f) c = first({"walk", "run"});
    if (c < 0) c = first({"idle"});
    return c;  // -1 = bind pose
}

void ModelBank::drawImported(Rasterizer& r, ModelId id, const Mat4& root, const AnimState& a, const Vec3& tint) const {
    const ImportedModel& m = *overrides_[id];
    float t;
    int clip = pickClip(m, a, t);
    bool creature = isCreatureModel(id);
    float s = creature ? 0.8f + 0.2f * a.stage : 1.f;
    DrawParams dp;
    dp.dynamicLight = true;
    dp.tint = a.flash > 0 ? lerp(tint, Vec3{3, 3, 3}, a.flash) : tint;
    dp.alpha = a.alpha;
    if (a.owner) {  // cross-fade when the clip changes (track time on the owner's own clock)
        BlendTrack& tr = tracks_[a.owner];
        if (tr.model != id || a.time < tr.lastSeen) tr = BlendTrack{id, clip, -1, t, 0, -1e9f, a.time};
        if (clip != tr.clip) {
            tr.fromClip = tr.clip;
            tr.fromT = tr.lastT;
            tr.clip = clip;
            tr.switchAt = a.time;
        }
        tr.lastT = t;
        tr.lastSeen = a.time;
        float w = (a.time - tr.switchAt) / kBlendTime;
        if (tr.fromClip != clip && w < 1.f) {
            m.drawBlend(r, root * Mat4::scale({s, s, s}), tr.fromClip, tr.fromT, clip, t, w, a.stage, dp);
            return;
        }
    }
    m.draw(r, root * Mat4::scale({s, s, s}), clip, t, a.stage, dp);
}

void ModelBank::draw(Rasterizer& r, const TextureBank&, ModelId id, const Mat4& root, const AnimState& a,
                     const Vec3& tint) const {
    if (overrides_[id]) {
        drawImported(r, id, root, a, tint);
        return;
    }
    const Model& m = models_[id];
    std::vector<Mat4> local(m.parts.size(), Mat4::identity());
    const float t = a.time;
    const float sp = a.speed01;
    const float cyc = t * (6.f + 8.f * sp);
    Vec3 rootOffset{0, 0, 0};
    float rootPitch = 0, rootRoll = 0;

    switch (id) {
        case MDL_FENNA: {
            float swing = (a.mode == AnimMode::Ground) ? 0.9f * sp : 0.f;
            float bob = (a.mode == AnimMode::Ground) ? std::fabs(std::sin(cyc)) * 0.06f * sp : 0.f;
            float breath = std::sin(t * 2.2f) * 0.02f;
            rootOffset.y = bob + breath;
            local[F_LEG_L] = Mat4::rotateX(std::sin(cyc) * swing);
            local[F_LEG_R] = Mat4::rotateX(-std::sin(cyc) * swing);
            local[F_ARM_L] = Mat4::rotateX(-std::sin(cyc) * swing * 0.8f) * Mat4::rotateZ(-0.15f);
            local[F_ARM_R] = Mat4::rotateX(std::sin(cyc) * swing * 0.8f) * Mat4::rotateZ(0.15f);
            local[F_TORSO] = Mat4::rotateX(-0.15f * sp);
            float flap = 0.25f + 0.2f * std::sin(t * 9.f);
            switch (a.mode) {
                case AnimMode::Air:
                    local[F_LEG_L] = Mat4::rotateX(-0.6f);
                    local[F_LEG_R] = Mat4::rotateX(0.3f);
                    local[F_ARM_L] = Mat4::rotateZ(-1.2f);
                    local[F_ARM_R] = Mat4::rotateZ(1.2f);
                    flap = 0.4f + 0.5f * std::sin(t * 20.f);
                    break;
                case AnimMode::Glide:
                    local[F_ARM_L] = Mat4::rotateZ(-1.4f);
                    local[F_ARM_R] = Mat4::rotateZ(1.4f);
                    local[F_TORSO] = Mat4::rotateX(-0.5f);
                    flap = 0.15f + 0.15f * std::sin(t * 30.f);
                    break;
                case AnimMode::Swim:
                    rootPitch = -0.9f;
                    local[F_LEG_L] = Mat4::rotateX(std::sin(t * 8) * 0.5f);
                    local[F_LEG_R] = Mat4::rotateX(-std::sin(t * 8) * 0.5f);
                    local[F_ARM_L] = Mat4::rotateX(-1.5f + std::sin(t * 4) * 0.8f);
                    local[F_ARM_R] = Mat4::rotateX(-1.5f + std::sin(t * 4 + kPi) * 0.8f);
                    flap = 0.05f;
                    break;
                case AnimMode::Climb: {
                    float c = std::sin(t * 7.f) * sp;
                    local[F_ARM_L] = Mat4::rotateX(-2.6f + c * 0.5f);
                    local[F_ARM_R] = Mat4::rotateX(-2.6f - c * 0.5f);
                    local[F_LEG_L] = Mat4::rotateX(-0.6f - c * 0.4f);
                    local[F_LEG_R] = Mat4::rotateX(-0.6f + c * 0.4f);
                    flap = 0.05f;
                    break;
                }
                case AnimMode::Dodge:
                    rootPitch = -t * 0;  // set by caller via root matrix
                    local[F_LEG_L] = local[F_LEG_R] = Mat4::rotateX(-1.2f);
                    local[F_ARM_L] = local[F_ARM_R] = Mat4::rotateX(-1.0f);
                    break;
                case AnimMode::Hurt:
                    local[F_TORSO] = Mat4::rotateX(0.4f);
                    break;
                default: break;
            }
            if (a.attackT >= 0) {
                float k = std::sin(a.attackT * kPi);
                local[F_ARM_R] = Mat4::rotateX(-1.6f * k) * Mat4::rotateZ(0.2f);
            }
            local[F_WING_L] = Mat4::rotateY(flap);
            local[F_WING_R] = Mat4::rotateY(-flap);
            break;
        }
        case MDL_STONEHORN:
        case MDL_EMBERCLAW: {
            float amt = (a.mode == AnimMode::Ground || a.mode == AnimMode::Charge) ? 0.8f * sp : 0.f;
            if (a.mode == AnimMode::Air) {
                for (int i = 0; i < 4; ++i) local[2 + i] = Mat4::rotateX(i < 2 ? -0.7f : 0.7f);
            } else {
                local[2] = Mat4::rotateX(gait(cyc, 0, amt));
                local[3] = Mat4::rotateX(gait(cyc, kPi, amt));
                local[4] = Mat4::rotateX(gait(cyc, kPi, amt));
                local[5] = Mat4::rotateX(gait(cyc, 0, amt));
            }
            rootOffset.y = std::fabs(std::sin(cyc)) * 0.05f * sp + std::sin(t * 2) * 0.015f;
            local[6] = Mat4::rotateY(std::sin(t * 3.f) * 0.3f);
            if (a.mode == AnimMode::Charge) {
                rootPitch = 0.15f;
                local[1] = Mat4::rotateX(0.35f);
            }
            if (a.attackT >= 0) local[1] = Mat4::rotateX(-0.6f * std::sin(a.attackT * kPi)) * Mat4::rotateY(0.4f * std::sin(a.attackT * 2 * kPi));
            if (id == MDL_EMBERCLAW && a.specialT >= 0) local[1] = Mat4::rotateX(-0.35f);
            break;
        }
        case MDL_TIDEFIN: {
            bool swim = a.mode == AnimMode::Swim;
            float w = swim ? 10.f : 5.f;
            local[T_TAIL] = Mat4::rotateY(std::sin(t * w) * (swim ? 0.6f : 0.25f));
            local[T_FLIP_L] = Mat4::rotateZ(std::sin(t * w * 0.7f) * 0.5f);
            local[T_FLIP_R] = Mat4::rotateZ(-std::sin(t * w * 0.7f) * 0.5f);
            if (!swim) rootOffset.y = std::fabs(std::sin(cyc * 0.8f)) * 0.25f * sp;  // land hop
            rootRoll = swim ? std::sin(t * 3.f) * 0.15f : 0.f;
            if (a.attackT >= 0) local[T_HEAD] = Mat4::rotateX(-0.4f * std::sin(a.attackT * kPi));
            break;
        }
        case MDL_BRAMBLE: {
            local[1] = Mat4::rotateX(std::sin(cyc) * 0.7f * sp);
            local[2] = Mat4::rotateX(-std::sin(cyc) * 0.7f * sp);
            rootOffset.y = std::fabs(std::sin(cyc)) * 0.12f * sp + std::sin(t * 3) * 0.04f;
            rootRoll = std::sin(cyc * 0.5f) * 0.12f * sp;
            break;
        }
        case MDL_THORNROOT: {
            float amt = a.mode == AnimMode::Ground ? 0.7f * sp : 0.f;
            local[R_LEG_L] = Mat4::rotateX(std::sin(cyc * 0.7f) * amt);
            local[R_LEG_R] = Mat4::rotateX(-std::sin(cyc * 0.7f) * amt);
            local[R_ARM_L] = Mat4::rotateX(-std::sin(cyc * 0.7f) * amt * 0.6f);
            local[R_ARM_R] = Mat4::rotateX(std::sin(cyc * 0.7f) * amt * 0.6f);
            local[R_CROWN] = Mat4::rotateZ(std::sin(t * 1.7f) * 0.08f);
            rootRoll = std::sin(cyc * 0.35f) * 0.08f * sp;
            if (a.attackT >= 0) local[R_ARM_R] = Mat4::rotateX(-2.0f * std::sin(a.attackT * kPi));
            break;
        }
        case MDL_GALECREST: {
            bool air = a.mode == AnimMode::Air || a.mode == AnimMode::Glide;
            float flap = air ? (a.mode == AnimMode::Glide ? 0.1f * std::sin(t * 6) : 0.7f * std::sin(t * 18))
                             : 0.15f + 0.1f * std::sin(t * 2);
            local[G_WING_L] = Mat4::rotateZ(air ? flap : -0.9f);
            local[G_WING_R] = Mat4::rotateZ(air ? -flap : 0.9f);
            local[G_LEG_L] = Mat4::rotateX(air ? 0.6f : std::sin(cyc) * 0.6f * sp);
            local[G_LEG_R] = Mat4::rotateX(air ? 0.6f : -std::sin(cyc) * 0.6f * sp);
            local[G_HEAD] = Mat4::rotateX(std::sin(cyc * 0.5f) * 0.1f * sp);
            rootOffset.y = air ? 0 : std::fabs(std::sin(cyc)) * 0.06f * sp;
            if (a.attackT >= 0) local[G_WING_R] = Mat4::rotateY(-1.2f * std::sin(a.attackT * kPi));
            break;
        }
        case MDL_MAGMABACK: {
            // knuckle-walk: arms and legs swing in opposite pairs, body rolls
            float amt = a.mode == AnimMode::Ground ? 0.7f * sp : 0.f;
            local[M_ARM_L] = Mat4::rotateX(std::sin(cyc * 0.6f) * amt) * Mat4::rotateZ(-0.12f);
            local[M_ARM_R] = Mat4::rotateX(-std::sin(cyc * 0.6f) * amt) * Mat4::rotateZ(0.12f);
            local[M_LEG_L] = Mat4::rotateX(-std::sin(cyc * 0.6f) * amt * 0.8f);
            local[M_LEG_R] = Mat4::rotateX(std::sin(cyc * 0.6f) * amt * 0.8f);
            rootRoll = std::sin(cyc * 0.6f) * 0.07f * sp;
            rootOffset.y = std::sin(t * 1.6f) * 0.03f;
            local[M_HEAD] = Mat4::rotateY(std::sin(t * 0.9f) * 0.15f);
            if (a.mode == AnimMode::Air) {
                local[M_ARM_L] = Mat4::rotateX(-2.4f) * Mat4::rotateZ(-0.3f);
                local[M_ARM_R] = Mat4::rotateX(-2.4f) * Mat4::rotateZ(0.3f);
            }
            if (a.specialT >= 0) {  // Quake Slam: both fists overhead then down
                float k = a.specialT;
                float lift = k < 0.5f ? -2.6f * (k / 0.5f) : -2.6f * (1.f - (k - 0.5f) / 0.5f);
                local[M_ARM_L] = local[M_ARM_R] = Mat4::rotateX(lift);
                rootPitch = k < 0.5f ? -0.2f : 0.25f;
            }
            if (a.attackT >= 0) local[M_ARM_R] = Mat4::rotateX(-1.8f * std::sin(a.attackT * kPi));
            break;
        }
        case MDL_CLINGTAIL: {
            // skittering diagonal gait; on a wall the root pitches up so the belly hugs it
            bool wall = a.mode == AnimMode::Climb;
            float amt = (a.mode == AnimMode::Ground || wall) ? 0.8f * std::max(sp, wall ? 0.4f : 0.f) : 0.2f;
            float sw = std::sin(cyc * 0.9f) * amt;
            local[C_LEG_FL] = local[C_LEG_BR] = Mat4::rotateY(sw);
            local[C_LEG_FR] = local[C_LEG_BL] = Mat4::rotateY(-sw);
            local[C_TAIL] = Mat4::rotateY(std::sin(cyc * 0.45f) * 0.35f * (0.3f + sp)) * Mat4::rotateX(wall ? 0.4f : 0.f);
            local[C_HEAD] = Mat4::rotateY(std::sin(t * 1.3f) * 0.2f);
            rootRoll = std::sin(cyc * 0.9f) * 0.08f * sp;
            if (wall) {
                rootPitch = kPi / 2;  // nose up, belly against the wall (model forward is -Z)
                rootOffset = {0, 0.6f, -0.3f};
            }
            if (a.attackT >= 0) local[C_TAIL] = Mat4::rotateY(2.2f * std::sin(a.attackT * kPi));
            if (a.specialT >= 0) local[C_HEAD] = Mat4::rotateX(-0.35f * std::sin(a.specialT * kPi));
            break;
        }
        case MDL_SPRINGHOP: {
            // hops along; coiling squats the body and folds the shins; airborne legs trail straight
            bool air = a.mode == AnimMode::Air || a.mode == AnimMode::Glide;
            float coil = a.specialT >= 0 ? a.specialT : 0.f;
            float hop = a.mode == AnimMode::Ground ? std::fabs(std::sin(cyc * 0.5f)) * sp : 0.f;
            float knee = air ? 0.9f : -0.3f - 0.6f * coil + 0.5f * hop;
            local[H_HIND_L] = local[H_HIND_R] = Mat4::rotateX(air ? -0.4f : 0.2f * coil);
            local[H_SHIN_L] = local[H_SHIN_R] = Mat4::rotateX(knee);
            local[H_FRONT_L] = Mat4::rotateX(std::sin(cyc) * 0.4f * sp + (air ? -0.6f : 0.f));
            local[H_FRONT_R] = Mat4::rotateX(-std::sin(cyc) * 0.4f * sp + (air ? -0.6f : 0.f));
            local[H_HEAD] = Mat4::rotateY(std::sin(t * 1.1f) * 0.15f);
            rootOffset.y = 0.35f * hop - 0.22f * coil + std::sin(t * 2.f) * 0.02f;
            rootPitch = air ? 0.25f : -0.15f * coil;
            if (a.attackT >= 0) local[H_HIND_L] = local[H_HIND_R] = Mat4::rotateX(-1.6f * std::sin(a.attackT * kPi));
            break;
        }
        case MDL_FROSTMAW: {
            // waddling trot; the head dips forward while breathing frost
            float amt = a.mode == AnimMode::Ground ? 0.6f * sp : 0.f;
            local[W_LEG_FL] = local[W_LEG_BR] = Mat4::rotateX(std::sin(cyc * 0.8f) * amt);
            local[W_LEG_FR] = local[W_LEG_BL] = Mat4::rotateX(-std::sin(cyc * 0.8f) * amt);
            rootRoll = std::sin(cyc * 0.8f) * 0.08f * sp;
            rootOffset.y = std::fabs(std::sin(cyc * 0.8f)) * 0.05f * sp;
            local[W_HEAD] = Mat4::rotateY(std::sin(t * 1.1f) * 0.12f);
            if (a.specialT >= 0) local[W_HEAD] = Mat4::rotateX(0.25f);
            if (a.attackT >= 0) local[W_LEG_FR] = Mat4::rotateX(-1.6f * std::sin(a.attackT * kPi));
            break;
        }
        case MDL_ABYSSHELL: {
            // slow, heavy plod; Shell Guard pulls the head and legs in under the dome
            float amt = a.mode == AnimMode::Ground ? 0.45f * sp : 0.f;
            local[A_LEG_FL] = local[A_LEG_BR] = Mat4::rotateX(std::sin(cyc * 0.6f) * amt);
            local[A_LEG_FR] = local[A_LEG_BL] = Mat4::rotateX(-std::sin(cyc * 0.6f) * amt);
            rootRoll = std::sin(cyc * 0.6f) * 0.05f * sp;
            local[A_HEAD] = Mat4::rotateY(std::sin(t * 0.8f) * 0.15f);
            if (a.attackT >= 0) rootPitch = -0.35f * std::sin(a.attackT * kPi);
            if (a.specialT >= 0) {
                local[A_HEAD] = Mat4::translate({0, -0.1f, 0.45f}) * Mat4::scale({0.6f, 0.6f, 0.6f});
                for (int i = 0; i < 4; ++i) local[A_LEG_FL + i] = Mat4::translate({0, 0.25f, 0});
                rootOffset.y = -0.25f;
            }
            break;
        }
        case MDL_STORMTAIL: {
            // a quick bounding lope; stretched flat while dashing, curled up when perched
            bool air = a.mode == AnimMode::Air;
            float amt = a.mode == AnimMode::Ground ? 0.9f * sp : 0.f;
            local[K_LEG_FL] = local[K_LEG_FR] = Mat4::rotateX(std::sin(cyc * 1.2f) * amt + (air ? -0.8f * sp : 0.f));
            local[K_LEG_BL] = local[K_LEG_BR] = Mat4::rotateX(-std::sin(cyc * 1.2f) * amt + (air ? 0.8f * sp : 0.f));
            rootPitch = std::cos(cyc * 1.2f) * 0.12f * sp;
            rootOffset.y = std::fabs(std::sin(cyc * 1.2f)) * 0.1f * sp;
            local[K_TAIL] = Mat4::rotateY(std::sin(t * 3.f) * 0.3f) * Mat4::rotateX(air && sp < 0.1f ? 0.8f : 0.f);
            local[K_HEAD] = Mat4::rotateY(std::sin(t * 1.4f) * 0.15f);
            if (a.attackT >= 0) local[K_HEAD] = Mat4::rotateX(0.5f * std::sin(a.attackT * kPi));
            break;
        }
        case MDL_BURROWFANG: {
            // a low scurry; the forelegs scoop while digging (attack) and the head ducks
            float amt = a.mode == AnimMode::Ground ? 0.7f * sp : 0.f;
            local[D_LEG_FL] = local[D_LEG_BR] = Mat4::rotateX(std::sin(cyc * 0.9f) * amt);
            local[D_LEG_FR] = local[D_LEG_BL] = Mat4::rotateX(-std::sin(cyc * 0.9f) * amt);
            rootRoll = std::sin(cyc * 0.9f) * 0.06f * sp;
            rootOffset.y = std::fabs(std::sin(cyc * 0.9f)) * 0.04f * sp;
            local[D_HEAD] = Mat4::rotateX(-0.1f + std::sin(t * 1.3f) * 0.05f);
            if (a.attackT >= 0) {
                float k = std::sin(a.attackT * kPi);
                local[D_LEG_FL] = Mat4::rotateX(-1.4f * k);
                local[D_LEG_FR] = Mat4::rotateX(-1.4f * std::sin(std::min(1.f, a.attackT * 1.4f) * kPi));
                local[D_HEAD] = Mat4::rotateX(0.3f * k);
            }
            break;
        }
        case MDL_PYROWING: {
            // hops on the ground with wings folded; beats hard in the air and holds them wide in a glide
            bool air = a.mode == AnimMode::Air || a.mode == AnimMode::Glide;
            float flap = air ? (a.mode == AnimMode::Glide ? 0.12f * std::sin(t * 5) : 0.8f * std::sin(t * 16))
                             : 0.1f * std::sin(t * 2);
            local[P_WING_L] = air ? Mat4::rotateZ(flap) : Mat4::rotateZ(-1.0f) * Mat4::rotateY(0.3f);
            local[P_WING_R] = air ? Mat4::rotateZ(-flap) : Mat4::rotateZ(1.0f) * Mat4::rotateY(-0.3f);
            local[P_LEG_L] = Mat4::rotateX(air ? 0.7f : std::sin(cyc) * 0.5f * sp);
            local[P_LEG_R] = Mat4::rotateX(air ? 0.7f : -std::sin(cyc) * 0.5f * sp);
            local[P_CREST] = Mat4::rotateX(-0.2f + 0.08f * std::sin(t * 7.f));
            local[P_TAIL] = Mat4::rotateY(std::sin(t * 1.7f) * 0.15f);
            rootOffset.y = air ? 0 : std::fabs(std::sin(cyc)) * 0.08f * sp;
            if (a.attackT >= 0) local[P_HEAD] = Mat4::rotateX(0.5f * std::sin(a.attackT * kPi));
            if (a.specialT >= 0) rootPitch = -0.9f;  // Ember Dive: head first
            break;
        }
        case MDL_LUMISPRITE: {
            // always hovering: fast wing flutter, gentle bob, the tail trails behind
            float flap = std::sin(t * (a.mode == AnimMode::Glide ? 6.f : 22.f)) * (a.mode == AnimMode::Glide ? 0.15f : 0.55f);
            local[L_WING_FL] = Mat4::rotateZ(flap);
            local[L_WING_FR] = Mat4::rotateZ(-flap);
            local[L_WING_BL] = Mat4::rotateZ(flap * 0.7f);
            local[L_WING_BR] = Mat4::rotateZ(-flap * 0.7f);
            local[L_WING2] = Mat4::rotateZ(std::sin(t * 9.f) * 0.2f);
            local[L_TAIL] = Mat4::rotateY(std::sin(t * 2.5f) * 0.4f) * Mat4::rotateX(0.3f * sp);
            local[L_HALO] = Mat4::rotateY(t * 1.5f);
            rootOffset.y = 0.12f * std::sin(t * 3.f);
            rootPitch = -0.25f * sp;
            if (a.attackT >= 0) rootPitch -= 0.4f * std::sin(a.attackT * kPi);
            break;
        }
        case MDL_MOTE: case MDL_HEARTSTONE:
            local[0] = Mat4::rotateY(t * 2.5f);
            rootOffset.y = std::sin(t * 3.f) * 0.12f;
            break;
        default: break;
    }

    // Evolution stage visibly scales the creature.
    bool creature = isCreatureModel(id);
    float stageScale = creature ? 0.8f + 0.2f * a.stage : 1.f;
    Mat4 base = root * Mat4::translate(rootOffset) * Mat4::scale({stageScale, stageScale, stageScale}) *
                Mat4::rotateX(rootPitch) * Mat4::rotateZ(rootRoll);
    std::vector<Mat4> world(m.parts.size());
    DrawParams dp;
    dp.dynamicLight = true;
    dp.tint = tint;
    if (a.flash > 0) dp.tint = lerp(tint, Vec3{3, 3, 3}, a.flash);
    for (size_t i = 0; i < m.parts.size(); ++i) {
        const Part& p = m.parts[i];
        Mat4 parent = p.parent < 0 ? base : world[p.parent];
        world[i] = parent * Mat4::translate(p.pivot) * local[i];
        if (p.minStage > a.stage) continue;
        dp.model = world[i];
        bool thin = (id == MDL_FENNA && (i == F_WING_L || i == F_WING_R)) ||
                    (id == MDL_TIDEFIN && i != T_BODY && i != T_HEAD) || (id == MDL_EMBERCLAW && i == E_MANE2) ||
                    (id == MDL_GALECREST && (i == G_WING_L || i == G_WING_R || i == G_TAIL || i == G_CREST || i == G_TAIL2)) ||
                    (id == MDL_THORNROOT && i == R_BLOOM) || (id == MDL_CLINGTAIL && (i == C_FRILL1 || i == C_FRILL2)) ||
                    (id == MDL_SPRINGHOP && (i == H_WINGS || i == H_CREST)) ||
                    (id == MDL_LUMISPRITE && i != L_BODY && i != L_TAIL && i != L_HALO);
        dp.cull = !thin;
        dp.blend = ((id == MDL_FENNA || id == MDL_LUMISPRITE) && thin) ? Blend::Alpha : Blend::Opaque;
        dp.depthWrite = dp.blend == Blend::Opaque;
        if (a.alpha < 0.99f) {  // see-through shell: blend, but keep depth so it self-occludes
            dp.blend = Blend::Alpha;
            dp.alpha = a.alpha;
        }
        r.draw(p.mesh, dp);
    }
}

}  // namespace k64

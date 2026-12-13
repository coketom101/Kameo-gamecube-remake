// Builders for chunky low-polygon primitives, plus baked vertex lighting.
#pragma once
#include "render/raster.h"

namespace k64 {

// Tessellation multiplier for curved primitives (1 = N64 budget, 2 = GameCube-era).
extern int gMeshDetail;

struct Prim {
    Mat4 xf = Mat4::identity();
    Vec3 color{1, 1, 1};
    float alpha = 1;
    float uvScale = 1;  // texture repeats per world unit (0 = fit once)
};

// Axis-aligned box centred at origin with half extents h (then transformed by xf).
void addBox(Mesh& m, const Vec3& h, const Prim& p);
// Cylinder / truncated cone along +Y from y=0 to y=height.
void addCylinder(Mesh& m, float rBottom, float rTop, float height, int sides, const Prim& p, bool caps = true);
// Low-poly sphere (lat-long) of radius r.
void addSphere(Mesh& m, float r, int slices, int stacks, const Prim& p);
// Double-sided flat quad in local XY plane (width w, height h), anchored at its bottom centre.
void addQuad(Mesh& m, float w, float h, const Prim& p, bool doubleSided = true);
// A triangle "wing" / fin shape in local XY plane.
void addFin(Mesh& m, const Vec3& a, const Vec3& b, const Vec3& c, const Prim& p);

// Bake sun + ambient + optional ambient occlusion-by-height into vertex colours.
void bakeLighting(Mesh& m, const Vec3& sunDir, const Vec3& sunColor, const Vec3& ambient);

void appendMesh(Mesh& dst, const Mesh& src);

}  // namespace k64

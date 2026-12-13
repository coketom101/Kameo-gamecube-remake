// Original 5x7 bitmap font and small 2D UI helpers drawn at internal resolution.
#pragma once
#include <string>

#include "render/raster.h"

namespace k64 {

// Draws text; returns width in pixels. Lowercase is rendered as uppercase.
int drawText(Rasterizer& r, int x, int y, const std::string& s, const Vec3& color, int scale = 1,
             bool shadow = true);
int textWidth(const std::string& s, int scale = 1);
void drawPanel(Rasterizer& r, int x, int y, int w, int h, float alpha = 0.75f);
void drawHeart(Rasterizer& r, int x, int y, float fill, int scale = 1);  // fill 0..1

}  // namespace k64

// Procedurally generated low-resolution "hand-painted" textures.
// These are original placeholder art (see ASSET_MANIFEST.md); final textures
// will be painted to the same 32x32 / 64x64 budgets.
#pragma once
#include "render/raster.h"

namespace k64 {

enum TexId {
    TEX_GRASS, TEX_PATH, TEX_BARK, TEX_LEAVES, TEX_STONE, TEX_CRACKED, TEX_ICE, TEX_WATER,
    TEX_THORN, TEX_SPARK, TEX_CLOUD, TEX_MOSS, TEX_CRYSTAL, TEX_VINE, TEX_LAVA, TEX_COUNT
};

class TextureBank {
public:
    void generate(int scale = 1);  // 1 = 32x32 N64 budget, 2 = 64x64 GameCube-era
    const Texture* get(TexId id) const { return &tex_[id]; }

private:
    Texture tex_[TEX_COUNT];
};

}  // namespace k64

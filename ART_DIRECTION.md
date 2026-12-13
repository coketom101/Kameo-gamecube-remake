# Art Direction

Target: a colourful fantasy adventure as it would have shipped on a 2001–2002 console. The default is the GameCube era, with an optional N64-era fallback.

| | GameCube Era (default) | N64 Retro (optional) |
|---|---|---|
| Resolution | 640×480 4:3 (Enhanced: widescreen) | 320×240 4:3 |
| Frame rate | 60 | 30 |
| Textures | 64×64 painted, bilinear | 32×32 painted, 3-point filter |
| Models | 2× tessellation (characters about 1–2k tris) | about 300–800 tris |
| Colour | 24-bit + glow (bloom) | RGB555 + ordered dither |
| Fog | Long, soft | Shorter |

Common rules:
- Gouraud vertex lighting baked for the world and dynamic for characters
- Blob drop shadows
- Additive sparkles for magic
- Translucent, scrolling, gently wobbling water
- Swaying canopies
- Distant mountain-ring skybox with drifting cloud billboards

Palette: saturated greens and sky blues for the forest. Fire is orange and gold; water is teal and cyan; earth is warm grey with moss.

Avoid: photorealism, realistic humans, film grain or chromatic aberration, Rare's actual character designs.

All current art is **procedural placeholder** (see ASSET_MANIFEST.md). Final art should keep the same budgets.

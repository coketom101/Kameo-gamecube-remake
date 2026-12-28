"""Turns free photo textures (Poly Haven, CC0) into the game's painted look: the photo's cracks, grain and relief are
kept, its colours are swapped for the game's palette and softened so nothing looks like a photograph.
  python3 tools/free_textures.py <folder with <asset>_diff.jpg files>"""
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "textures", "free")
# name: photo, dark / mid / light colour of the game palette, contrast, how much of the photo's own hue survives
SETS = {
    "grass": ("leafy_grass", (50, 74, 28), (86, 112, 46), (134, 150, 74), 0.75, 0.12),
    "path": ("forrest_sand_01", (92, 64, 42), (150, 113, 74), (196, 160, 112), 0.9, 0.2),
    "rock": ("marble_cliff_01", (52, 47, 50), (122, 114, 108), (172, 162, 146), 1.0, 0.22),
    "sand": ("coast_sand_01", (140, 118, 78), (184, 162, 114), (222, 204, 156), 0.8, 0.15),
    "canyon_rock": ("cliff_side", (112, 52, 28), (190, 108, 58), (236, 172, 104), 0.95, 0.30),
    "canyon_ground": ("mud_cracked_dry_03", (150, 96, 54), (206, 150, 92), (232, 186, 126), 0.55, 0.12),
    "canyon_path": ("worn_rock_natural_01", (168, 110, 64), (216, 162, 102), (240, 200, 142), 0.6, 0.10),
    "ruin_floor": ("monastery_stone_floor", (58, 62, 74), (118, 122, 130), (176, 178, 178), 0.9, 0.12),
    "cave_rock": ("dry_riverbed_rock", (28, 40, 52), (72, 94, 108), (124, 150, 156), 1.0, 0.10),
    "bark": ("tree_bark_03", (92, 80, 70), (180, 170, 156), (232, 224, 206), 1.0, 0.10),
}


def main(src):
    os.makedirs(OUT, exist_ok=True)
    only = sys.argv[2:]
    for name, (photo, dark, mid, light, contrast, hue) in SETS.items():
        if only and name not in only:
            continue
        im = Image.open(os.path.join(src, photo + "_diff.jpg")).convert("RGB").resize((1024, 1024), Image.LANCZOS)
        im = im.filter(ImageFilter.MedianFilter(5))                    # brushy, no photo noise
        a = np.asarray(im, np.float32) / 255
        y = a @ np.array([0.3, 0.59, 0.11], np.float32)
        big = np.fft.irfft2(np.fft.rfft2(y) * np.exp(-0.5 * ((np.fft.fftfreq(1024)[:, None] ** 2 + np.fft.rfftfreq(1024)[None] ** 2) * (2 * np.pi * 70) ** 2)), s=(1024, 1024))
        d = y - big * 0.85                                             # even out large light and dark patches, still tiles
        t = np.clip(0.5 + (d - d.mean()) / d.std() * 0.21 * contrast, 0, 1)[..., None]
        c = np.where(t < 0.5, np.array(dark) + (np.array(mid) - dark) * t * 2, np.array(mid) + (np.array(light) - mid) * (t * 2 - 1)) / 255
        tint = a / np.maximum(y[..., None], 0.05)
        tint /= tint.mean((0, 1))
        c = c * (1 + (tint - 1) * hue * 2)
        Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, name + ".png"))
        print(name)


main(sys.argv[1])

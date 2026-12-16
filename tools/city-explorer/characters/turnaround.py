"""Pack front/oblique and rear/profile paintovers in camera order."""

import subprocess
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt


def foreground(image, blue_skin=False):
    rgb = np.array(image.convert("RGB"))
    # Remove the blue studio background and bleed the nearest paint into
    # the gutter so mipmaps don't leave blue outlines on moving limbs.
    r, g, b = rgb.astype(float).transpose(2, 0, 1)
    background = (b - r > 15) & (b - g > 6) & (abs(g - 64) < 18)
    if blue_skin:
        background &= (g - r > 7) & (b - g < 30)
    distance, (y, x) = distance_transform_edt(background, return_indices=True)
    alpha = np.clip((12 - distance) / 9, 0, 1)
    return np.dstack((rgb[y, x], (255 * alpha).astype("u1")))


def register(sheet, keys):
    # Recenter each generated painting on the neutral rig rather than assuming
    # the artist preserved the grid exactly, especially for the thin worms.
    script = """import {portraitTriangles} from './site/studies.js';
    for(const angle of [0,45,180,90])process.stdout.write(Buffer.from(portraitTriangles(process.argv[1],angle).buffer));"""
    sheet = sheet.resize((2048, 512 * len(keys)))
    for row, key in enumerate(keys):
        model = key + "1" if key in ("chrys", "mwegg") else key
        raw = subprocess.check_output(
            ["node", "--input-type=module", "-e", script, model]
        )
        points = np.frombuffer(raw, "<f4").reshape(4, -1, 2) * 512 / 464
        tiles = []
        for i, p in enumerate(points):
            x, y = i * 512, row * 512
            tile = foreground(sheet.crop((x, y, x + 512, y + 512)), True)
            yy, xx = np.where(tile[:, :, 3] == 255)
            box = (xx.min(), yy.min(), xx.max() + 1, yy.max() + 1)
            lo = p.min(axis=0).round().astype(int)
            hi = p.max(axis=0).round().astype(int)
            fitted = Image.new("RGBA", (512, 512))
            fitted.paste(
                Image.fromarray(tile).crop(box).resize(tuple(hi - lo)), tuple(lo)
            )
            tiles.append(np.asarray(fitted))
        Image.fromarray(np.hstack(tiles)).save(f"site/{key}-turn.webp", quality=97)


front, rear, suits, creatures, backs, upper, lower, city = (
    Image.open(path) for path in sys.argv[1:]
)
city = np.asarray(city.resize((1024, 1024)))
register(Image.fromarray(np.hstack(np.vsplit(city, 2))), ["over"])
register(upper, ["mega", "psi", "spitr", "popper", "queen"])
register(lower, ["multi", "hypr", "micro", "mwegg", "chrys"])
# The rear guide covers 40 × 50 units. Reflect it into the PCX's front UVs
# at eight pixels per unit, padding the cropped margins with edge colours.
backs = backs.resize((2000, 1000))
for i, key in enumerate(
    [
        "mega",
        "psi",
        "spitr",
        "popper",
        "chrys",
        "queen",
        "multi",
        "hypr",
        "micro",
        "mwegg",
    ]
):
    x, y = i % 5 * 400, i // 5 * 500
    tile = foreground(backs.crop((x, y, x + 400, y + 500)), True)[:, ::-1, :3]
    tile = np.pad(tile, ((11, 11), (6, 6), (0, 0)), mode="edge")
    Image.fromarray(tile).save(f"site/{key}-back.webp", quality=97)

creatures = creatures.resize((2048, 1024))
for y, key in [(0, "antrp"), (512, "bsk")]:
    image = creatures.crop((0, y, 2048, y + 512))
    Image.fromarray(foreground(image, True)).save(f"site/{key}-turn.webp", quality=97)

suits = suits.resize((2048, 1536))
for y, key in [(0, "xcom3"), (768, "xcom4")]:
    image = suits.crop((0, y, 2048, y + 768))
    image.save(f"site/{key}-turn.webp", quality=96)

for offset, key in [(0, "xcom2"), (1024, "skel")]:
    tiles = []
    for sheet in (front, rear):
        for left in (offset, offset + 512):
            tiles.append(foreground(sheet.crop((left, 0, left + 512, 768))))
    Image.fromarray(np.hstack(tiles)).save(f"site/{key}-turn.webp", quality=96)

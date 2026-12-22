"""Extract the articulated study plates and sample tileable surface maps."""

import io
import subprocess

import numpy as np
from assemble import cd, out
from encyclopedia import plates, segment
from PIL import Image, ImageDraw
from restore import illustration, predict, video
from scipy.interpolate import RBFInterpolator
from scipy.ndimage import (
    distance_transform_edt,
    gaussian_filter,
    label,
    map_coordinates,
)

# Corresponding landmarks in pixels: unregistered portrait pose (464² at
# eight pixels per unit), then the original PCX crop. Off-frame anchors
# continue the cropped limbs instead of folding them back into the frame.
anchors = {
    "over": [
        (140, 73, 40, 21),
        (165, 76, 71, 34),
        (200, 55, 108, 10),
        (294, 49, 186, 15),
        (330, 62, 197, 32),
        (355, 57, 217, 46),
        (235, 183, 150, 129),
        (184, 182, 95, 98),
        (202, 233, 101, 174),
        (370, 169, 298, 120),
        (368, 249, 258, 196),
        (237, 357, 144, 309),
        (153, 419, 51, 385),
        (225, 425, 119, 394),
        (340, 415, 261, 392),
    ],
    "mega": [
        (30, 160, 10, 115),
        (28, 205, 20, 166),
        (148, 78, 115, 52),
        (225, 85, 202, 30),
        (377, 133, 343, 93),
        (337, 392, 312, 390),
        (159, 407, 116, 389),
        (199, 279, 135, 236),
    ],
    "psi": [
        (230, 96, 189, 50),
        (68, 225, 14, 229),
        (394, 237, 337, 197),
        (214, 174, 165, 149),
        (152, 374, 106, 352),
        (291, 374, 254, 341),
        (229, 315, 171, 269),
    ],
    "spitr": [
        (271, 52, 247, 41),
        (220, 112, 166, 86),
        (132, 270, 50, 265),
        (346, 259, 333, 230),
        (216, 250, 162, 217),
        (185, 424, 72, 390),
        (305, 414, 246, 393),
    ],
    "popper": [
        (242, 127, 155, 54),
        (157, 208, 40, 178),
        (357, 225, 257, 191),
        (340, 278, 249, 250),
        (188, 373, 44, 340),
        (290, 361, 299, 326),
        (276, 180, 199, 134),
    ],
    "queen": [
        (21, 174, 14, 227),
        (13, 255, 5, 281),
        (42, 351, 90, 342),
        (235, 231, 240, 202),
        (336, 168, 346, 138),
        (431, 230, 455, 190),
        (228, 300, 199, 298),
    ],
    "multi": [
        (68, 223, 12, 212),
        (124, 160, 59, 167),
        (130, 276, 62, 280),
        (241, 148, 182, 143),
        (372, 247, 331, 251),
        (361, 177, 320, 174),
    ],
    "hypr": [
        (134, 100, 28, 1),
        (222, 184, 115, 103),
        (319, 268, 208, 198),
        (345, 348, 238, 347),
        (370, 300, 311, 284),
        (281, 332, 175, 298),
    ],
    "micro": [
        (51, 282, 0, 266),
        (216, 201, 171, 181),
        (395, 265, 330, 244),
        (260, 372, 199, 335),
        (97, 342, 43, 325),
    ],
    "mwegg": [
        (113, 222, 50, 159),
        (277, 184, 202, 98),
        (252, 211, 159, 142),
        (113, 280, 25, 241),
        (258, 346, 192, 332),
        (394, 278, 332, 244),
    ],
    "chrys": [
        (159, 159, 84, 87),
        (99, 206, 48, 150),
        (81, 328, 30, 303),
        (217, 236, 143, 209),
        (307, 220, 251, 199),
        (381, 279, 330, 253),
        (263, 350, 202, 321),
    ],
    "antrp": [
        (243, 33, 201, 18),
        (180, 78, 130, 61),
        (301, 71, 252, 56),
        (225, 84, 183, 57),
        (290, 82, 252, 61),
        (265, 107, 220, 81),
        (230, 128, 185, 108),
        (295, 129, 257, 115),
        (144, 140, 97, 121),
        (330, 134, 286, 116),
        (109, 212, 70, 196),
        (92, 284, 47, 283),
        (76, 325, 14, 316),
        (89, 327, 34, 332),
        (369, 280, 323, 283),
        (392, 314, 343, 322),
        (230, 281, 186, 266),
        (180, 339, 139, 320),
        (275, 334, 231, 310),
        (198, 431, 148, 405),
        (278, 421, 244, 392),
        (142, 399, 88, 374),
        (330, 398, 293, 373),
    ],
    "bsk": [
        (235, 58, 167, 49),
        (115, 130, 48, 124),
        (349, 120, 264, 112),
        (205, 196, 107, 154),
        (255, 195, 156, 154),
        (212, 350, 142, 293),
        (90, 253, 47, 207),
        (165, 263, 80, 241),
        (90, 405, 67, 404),
        (115, 345, 40, 358),
        (295, 257, 222, 221),
        (329, 413, 223, 361),
        (352, 211, 275, 185),
        (421, 364, 307, 377),
    ],
    "xcom3": [
        (231, 20, 228, 0),
        (198, 52, 193, 33),
        (264, 52, 260, 33),
        (178, 48, 178, 17),
        (286, 48, 292, 19),
        (226, 92, 220, 68),
        (166, 97, 166, 55),
        (299, 96, 303, 63),
        (147, 160, 136, 119),
        (181, 217, 184, 175),
        (307, 178, 309, 143),
        (297, 224, 306, 187),
        (228, 137, 228, 105),
        (229, 232, 230, 187),
        (176, 269, 180, 229),
        (215, 296, 225, 260),
        (255, 290, 252, 257),
        (297, 298, 299, 247),
        (180, 355, 193, 319),
        (280, 358, 285, 314),
        (140, 423, 156, 390),
        (202, 424, 206, 391),
        (270, 429, 290, 382),
        (319, 431, 326, 369),
    ],
    "xcom4": [
        (227, 20, 224, 11),
        (190, 61, 198, 38),
        (259, 58, 255, 34),
        (220, 102, 213, 79),
        (171, 96, 189, 59),
        (289, 94, 284, 72),
        (116, 165, 148, 144),
        (77, 177, 140, 149),
        (118, 88, 129, 87),
        (107, 109, 120, 104),
        (132, 107, 144, 105),
        (131, 134, 158, 119),
        (194, 184, 190, 137),
        (321, 157, 300, 135),
        (363, 187, 318, 145),
        (274, 229, 265, 171),
        (231, 246, 223, 198),
        (142, 288, 165, 245),
        (109, 317, 145, 273),
        (263, 293, 254, 255),
        (310, 315, 292, 278),
        (120, 360, 159, 312),
        (65, 383, 95, 360),
        (130, 404, 148, 345),
        (290, 385, 267, 319),
        (301, 425, 274, 353),
        (340, 425, 302, 359),
    ],
    "xcom2": [
        (203, 9, 177, 1),
        (256, 12, 225, 4),
        (218, 20, 193, 4),
        (184, 46, 169, 34),
        (190, 60, 172, 47),
        (209, 60, 183, 47),
        (261, 64, 230, 46),
        (202, 105, 178, 83),
        (236, 100, 211, 73),
        (143, 79, 139, 61),
        (307, 72, 288, 73),
        (162, 109, 157, 81),
        (291, 100, 266, 92),
        (153, 123, 140, 110),
        (288, 120, 274, 118),
        (196, 131, 177, 109),
        (254, 131, 233, 111),
        (226, 150, 205, 127),
        (226, 184, 206, 155),
        (199, 203, 176, 175),
        (264, 206, 242, 178),
        (230, 220, 208, 191),
        (224, 260, 219, 221),
        (184, 230, 166, 198),
        (272, 226, 253, 202),
        (128, 165, 117, 132),
        (114, 191, 99, 148),
        (159, 180, 136, 141),
        (169, 211, 149, 167),
        (192, 212, 166, 164),
        (317, 165, 288, 148),
        (338, 216, 315, 187),
        (333, 246, 310, 215),
        (314, 211, 294, 188),
        (164, 260, 177, 225),
        (194, 278, 201, 244),
        (289, 263, 256, 237),
        (128, 302, 161, 279),
        (120, 291, 147, 270),
        (168, 311, 187, 288),
        (302, 321, 276, 286),
        (275, 314, 251, 282),
        (335, 322, 303, 283),
        (147, 348, 171, 324),
        (129, 381, 152, 362),
        (171, 381, 188, 359),
        (109, 404, 136, 386),
        (173, 408, 185, 378),
        (342, 368, 314, 334),
        (353, 403, 338, 375),
    ],
    "skel": [
        (248, 50, 198, 18),
        (214, 82, 169, 57),
        (263, 92, 221, 51),
        (301, 84, 257, 51),
        (294, 137, 249, 114),
        (276, 161, 229, 144),
        (316, 133, 273, 118),
        (225, 158, 173, 132),
        (202, 121, 132, 85),
        (184, 120, 114, 31),
        (162, 143, 82, 72),
        (186, 164, 114, 100),
        (209, 94, 158, 25),
        (145, 197, 57, 151),
        (134, 229, 37, 198),
        (121, 258, 8, 239),
        (144, 255, 52, 225),
        (126, 280, 22, 264),
        (314, 173, 283, 126),
        (335, 201, 319, 150),
        (357, 238, 363, 185),
        (200, 192, 105, 157),
        (190, 234, 95, 210),
        (236, 215, 157, 183),
        (274, 236, 218, 199),
        (232, 260, 158, 204),
        (191, 265, 100, 225),
        (211, 289, 121, 241),
        (206, 318, 139, 261),
        (225, 318, 164, 258),
        (189, 324, 107, 262),
        (285, 316, 230, 256),
        (270, 312, 208, 250),
        (302, 317, 248, 251),
        (195, 357, 126, 309),
        (178, 363, 95, 314),
        (213, 364, 150, 314),
        (188, 402, 121, 353),
        (167, 430, 109, 386),
        (190, 431, 142, 394),
        (218, 432, 175, 378),
        (288, 396, 234, 343),
        (275, 415, 217, 350),
        (343, 424, 299, 363),
        (312, 429, 269, 379),
    ],
}


def align(key, mask, offset):
    script = """import {portraitTriangles} from './site/studies.js';
        process.stdout.write(Buffer.from(portraitTriangles(process.argv[1]).buffer));"""
    model = key + "1" if key in ("mwegg", "chrys") else key
    raw = subprocess.check_output(["node", "--input-type=module", "-e", script, model])
    points, indices = np.unique(
        np.frombuffer(raw, "<f4").reshape(-1, 2), axis=0, return_inverse=True
    )
    marks = np.array(anchors[key])
    warp = RBFInterpolator(
        marks[:, :2], marks[:, 2:] + offset - marks[:, :2], smoothing=92
    )
    y, x = np.mgrid[:465:4, :465:4]
    grid = np.stack((x, y), axis=-1)
    delta = warp(grid.reshape(-1, 2)).reshape(grid.shape)
    left, top = offset
    area = np.s_[top : top + mask.shape[0], left : left + mask.shape[1]]
    # Move the mesh boundary along its normals, not the texture. Smooth the
    # displacement into the interior and ignore limbs cropped by the PCX.
    for sigma in [10, 9, 8, 7, 6, 5, 4, 4, 3, 3, 2, 2, 2]:
        pos = points + np.stack(
            [
                map_coordinates(d, points.T[::-1] / 4, order=1)
                for d in delta.transpose(2, 0, 1)
            ],
            axis=1,
        )
        image = Image.new("1", (928, 928))
        draw = ImageDraw.Draw(image)
        for triangle in (pos[indices] * 2).astype(int).reshape(-1, 6).tolist():
            draw.polygon(triangle, fill=1)
        rendered = np.asarray(image).reshape(464, 2, 464, 2).mean(axis=(1, 3)) > 0.5
        target = rendered.copy()
        target[area] = mask
        error = target.astype(float) - rendered
        error[:, left + mask.shape[1] - 4 :] = 0
        gy, gx = np.gradient(gaussian_filter(rendered.astype(float), sigma))
        diff = gaussian_filter(error, sigma)
        step = -0.85 * diff / (gx**2 + gy**2 + (diff / sigma) ** 2 + 0.00009)
        coords = (grid + delta).transpose(2, 0, 1)[::-1]
        for j, gradient in enumerate((gx, gy)):
            delta[:, :, j] += map_coordinates(
                gaussian_filter(step * gradient, sigma * 0.48), coords, order=1
            )
    delta.astype("<f4").tofile(out / f"{key}-fit.bin")


def transfer(key, crop):
    # Keep the original fine grain while recovering smoother panel edges.
    rgb = np.array(crop)
    detail = predict(video, rgb[None])[0]
    restored = 0.64 * detail + 0.36 * np.asarray(crop.resize((1316, 1668))) / 255
    r, g, b = rgb.astype(float).transpose(2, 0, 1)
    if key in plates:
        mask = segment(rgb, plates[key][1], key)
    elif key == "over":
        mask = gaussian_filter(g - b, 1) > 1
        # The lit foreground rocks touch both shins in the original crop.
        y, x = np.indices(mask.shape)
        mask[(y > 235) & (y < 363) & (x > 202)] = False
        mask[(y > 260) & (x < 47)] = False
        mask[y > 401] = False
    elif key == "skel":
        mask = gaussian_filter(g - b, 1.5) > 7
    else:
        mask = ~((r < 55) & (g > 75) & (b > 135) & (g > r + 52))
        if key == "xcom2":
            mask = b - r < 32
    regions, _ = label(mask)
    mask = regions == np.bincount(regions.ravel())[1:].argmax() + 1
    opacity = np.clip(distance_transform_edt(mask) / 3, 0, 1)
    opacity[:, -22:] *= np.linspace(1, 0, 22)
    offset = np.array(
        {
            "xcom2": [26, 38],
            "skel": [75, 40],
            "xcom3": [12, 30],
            "xcom4": [52, 38],
            "antrp": [45, 18],
            "bsk": [68, 10],
        }.get(key, [67, 23])
    )
    align(key, mask, offset)
    coords = np.mgrid[0:464:1024j, 0:464:1024j] - offset[::-1, None, None]
    channels = [
        map_coordinates(c, coords * 4, order=1) for c in restored.transpose(2, 0, 1)
    ]
    channels.append(map_coordinates(opacity, coords, order=1))
    Image.fromarray((np.dstack(channels) * 255).astype("u1")).save(
        out / f"{key}-paint.webp", quality=96
    )


def plate(key, name):
    source = io.BytesIO()
    cd.get_file_from_iso_fp(source, iso_path=f"/XCOM3/UFOPAEDI/{name}.PCX;1")
    image = Image.open(source).convert("RGB")
    crop = image.crop((2, 62, 331, 479))
    crop.save(out / f"{key}-art.png")
    transfer(key, crop)
    return image


def swatch(image, name, x, y, size, contrast):
    # Remove the illustration's broad lighting gradients before relighting in 3D.
    patch = np.asarray(image.crop((x, y, x + size, y + size)))
    batch = np.pad(patch, ((8, 8), (8, 8), (0, 0)), mode="reflect")[None]
    detail = 0.56 * predict(illustration, batch) + 0.44 * predict(video, batch)
    value = detail[0, 32:-32, 32:-32].mean(axis=2)
    relief = value - gaussian_filter(value, 12)
    tile = np.clip(211 + contrast * relief, 80, 255).astype("u1")
    Image.fromarray(tile).save(out / f"{name}.png")


plate("over", "08VRSPWN")
for key, params in plates.items():
    if key not in ("antrp", "bsk"):
        plate(key, params[0])

for key, texture, x, y in [("antrp", "dermis", 161, 233), ("bsk", "chitin", 117, 241)]:
    art = plate(key, plates[key][0])
    swatch(art, texture, x, y, 34, 350)

plate("xcom3", "ARMOUR2")
plate("xcom4", "ARMOUR3")
armour = plate("xcom2", "ARMOUR1")
alien = plate("skel", "12SKELTD")
swatch(armour, "alloy", 187, 87, 22, 135)
swatch(armour, "weave", 197, 132, 18, 580)
swatch(alien, "hide", 107, 209, 54, 485)

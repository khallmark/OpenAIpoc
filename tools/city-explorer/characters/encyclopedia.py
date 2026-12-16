"""Fit a closed illustration-pose mesh to each UFOpaedia plate."""

import io

import cv2
import numpy as np
from assemble import cd, out
from PIL import Image
from restore import predict, video
from scipy import ndimage as nd
from skimage.measure import marching_cubes

# Traces and depth landmarks use a 197 x 250 proof of the 329 x 417 PCX crop.
# Each ellipsoid is (centre x, y, z, horizontal, vertical, depth radii).
plates = {
    "mega": (
        "06MGTRON",
        "4,71 20,53 69,36 87,16 180,10 178,48 196,61 196,151 179,183 188,234 46,235 46,217 63,191 61,145 10,131 8,100 38,95 35,80",
        [
            (96, 102, 0, 83, 64, 53),
            (89, 51, 25, 34, 28, 22),
            (83, 177, 5, 28, 53, 30),
            (145, 178, 10, 32, 58, 32),
        ],
    ),
    "spitr": (
        "13SPTTER",
        "40,175 59,135 63,93 48,110 39,175 22,149 25,98 48,55 89,40 150,6 166,21 138,58 196,140 196,160 129,102 125,149 139,178 136,218 160,242 117,238 105,184 91,155 56,193 58,239 30,234 32,198",
        [
            (114, 44, 23, 32, 26, 20),
            (97, 100, 0, 35, 49, 28),
            (50, 190, 12, 16, 42, 19),
            (121, 192, -8, 16, 44, 15),
        ],
    ),
    "psi": (
        "10PSMRPH",
        "10,139 21,103 41,94 76,52 117,28 154,39 196,79 196,125 166,112 190,205 44,216 64,136 47,161",
        [
            (112, 86, 0, 61, 54, 47),
            (85, 163, 12, 29, 44, 31),
            (149, 151, -10, 27, 52, 32),
        ],
    ),
    "popper": (
        "09POPPER",
        "7,162 17,80 37,71 66,49 118,32 127,26 170,51 196,110 196,187 177,170 120,161 92,172 40,168 31,205 19,205",
        [
            (72, 110, -17, 56, 57, 44),
            (148, 119, 31, 44, 52, 42),
            (24, 151, -10, 16, 56, 16),
        ],
    ),
    "bsk": (
        "02BRSUCK",
        "8,171 33,121 32,72 76,32 135,31 165,91 153,115 178,107 196,216 181,227 161,156 149,161 131,215 122,156 84,178 52,158 44,239 32,219 22,212",
        [
            (95, 82, 0, 60, 48, 43),
            (82, 132, 31, 25, 41, 23),
            (34, 176, 9, 18, 52, 14),
            (173, 160, -4, 14, 48, 14),
        ],
    ),
    "multi": (
        "07MLTWRM",
        "5,100 120,86 196,105 196,151 96,169 11,169",
        [(49, 131, 28, 47, 37, 38), (129, 125, -17, 66, 41, 31)],
    ),
    "hypr": (
        "04HPWORM",
        "6,0 46,0 92,37 155,83 196,122 196,221 155,216 111,181 57,112",
        [
            (47, 34, -29, 40, 40, 31),
            (96, 100, 0, 42, 54, 33),
            (165, 159, 39, 48, 49, 53),
        ],
    ),
    "micro": (
        "14MICRON",
        "0,133 112,107 196,132 196,190 150,201 94,199 7,197 21,174",
        [(105, 156, 0, 90, 44, 14)],
    ),
    "queen": (
        "11QNSPWN",
        "7,137 24,122 62,124 113,111 125,87 160,76 196,101 196,167 171,164 151,217 137,210 159,178 138,133 114,206 65,198 50,206 44,183 3,173 5,164 45,176 38,151 82,132",
        [(156, 123, -9, 49, 44, 36), (80, 144, 7, 50, 17, 14)],
    ),
    "mwegg": (
        "05WRMEGG",
        "2,138 45,76 120,58 94,83 53,91 32,120 99,97 196,134 196,199 66,197",
        [(106, 153, 0, 83, 39, 42), (75, 85, 18, 40, 12, 14)],
    ),
    "chrys": (
        "03CHRYSL",
        "5,37 55,20 91,34 117,79 187,119 196,187 140,201 54,155 83,217 20,169 40,95 39,81 13,70",
        [(44, 57, 16, 41, 34, 31), (120, 145, 0, 72, 48, 39)],
    ),
    "antrp": (
        "01ANTHPD",
        "8,192 37,111 56,59 75,39 99,14 136,11 151,24 155,40 180,69 196,128 196,189 154,128 160,182 178,233 130,232 112,163 106,239 72,244 51,226 72,131 45,178 23,200 29,183",
        [
            (124, 49, 18, 32, 36, 31),
            (109, 89, 0, 58, 53, 43),
            (44, 122, 0, 20, 55, 24),
            (177, 107, -12, 20, 49, 19),
            (86, 183, 10, 23, 56, 22),
            (143, 179, -9, 21, 53, 21),
        ],
    ),
}


def segment(rgb, trace, key):
    contour = np.array([p.split(",") for p in trace.split()], float) * [
        329 / 197,
        417 / 250,
    ]
    seed = cv2.fillPoly(np.zeros(rgb.shape[:2], "u1"), [contour.round().astype("i")], 1)
    dist = nd.distance_transform_edt(seed) - nd.distance_transform_edt(1 - seed)
    labels = np.select([dist > 13, dist < -14, dist > 0], [1, 0, 3], 2).astype("u1")
    cv2.setRNGSeed(17)
    cv2.grabCut(rgb, labels, None, None, None, 5, cv2.GC_INIT_WITH_MASK)
    # Native crop coordinates for fine details that share background colours.
    if key == "antrp":
        cv2.fillPoly(
            labels,
            [
                np.array([(23, 283), (14, 316), (37, 294)]),
                np.array([(50, 301), (34, 331), (48, 325), (66, 306)]),
            ],
            1,
        )
    if key == "mwegg":
        cv2.fillPoly(
            labels,
            [
                np.array(
                    [
                        (8, 215),
                        (33, 165),
                        (91, 119),
                        (122, 106),
                        (172, 98),
                        (204, 97),
                        (196, 110),
                        (172, 134),
                        (155, 142),
                        (108, 144),
                        (65, 159),
                        (43, 185),
                        (31, 225),
                    ]
                )
            ],
            1,
        )
    if key == "queen":
        y, x = np.indices(labels.shape)
        gap = (y > 207) & (y < 320) & (x > 80) & (x < 205)
        labels[gap & (rgb[:, :, 0].astype(int) > rgb[:, :, 1].astype(int) + 18)] = 0
    regions, _ = nd.label(labels % 2)
    return regions == np.bincount(regions.ravel())[1:].argmax() + 1


def sculpt(rgb, mask, parts):
    y, x = np.mgrid[:417, :329] * 0.6
    distance = nd.distance_transform_edt(mask)
    center = np.zeros_like(distance)
    total = np.full_like(distance, 0.08)
    bulge = np.zeros_like(distance)
    for cx, cy, z, w, h, r in parts:
        d = ((x - cx) / w) ** 2 + ((y - cy) / h) ** 2
        influence = np.exp(-d * 1.7)
        center += z * influence
        total += influence
        bulge = np.maximum(bulge, r * np.sqrt(np.maximum(0, 1 - d)))
    center = nd.gaussian_filter(center / total, 5) / 0.6
    # Taper the inferred volume towards narrow limbs.
    radius = nd.maximum_filter(distance, 41)
    thickness = np.sqrt(np.maximum(0, distance * (2 * radius - distance)))
    thickness = nd.gaussian_filter(0.73 * thickness + 0.56 * bulge, 3)
    light = rgb.mean(axis=2) / 255
    relief = nd.gaussian_filter(light, 1.6) - nd.gaussian_filter(light, 11)
    front = center + thickness + relief * 13
    back = center - thickness * 0.89
    silhouette = nd.gaussian_filter(distance - nd.distance_transform_edt(~mask), 1.1)
    z = np.arange(-150, 153, 3, dtype="f")

    def field(v):
        return v[::2, ::2, None].astype("f")

    volume = np.minimum(field(front) - z, z - field(back))
    volume = np.minimum(volume, field(silhouette))
    volume = np.pad(volume, 1, constant_values=-2)
    vertices, faces, _, _ = marching_cubes(volume, 0, allow_degenerate=False)
    y, x, z = ((vertices - 1) * [2, 2, 3] - [0, 0, 150]).T
    pos = np.column_stack((x - 164, 208 - y, z)) / 8
    uv = np.column_stack(((x + 0.5) / 329, (y + 0.5) / 417)).clip(0.001, 0.999)
    return pos, faces[:, ::-1], uv


def bake(key, name, trace, parts):
    stream = io.BytesIO()
    cd.get_file_from_iso_fp(stream, iso_path=f"/XCOM3/UFOPAEDI/{name}.PCX;1")
    art = Image.open(stream).convert("RGB").crop((2, 62, 331, 479))
    art.save(out / f"{key}-art.png")
    rgb = np.array(art)
    mask = segment(rgb, trace, key)
    pos, faces, uv = sculpt(rgb, mask, parts)
    nearest = nd.distance_transform_edt(
        ~mask, return_distances=False, return_indices=True
    )
    clean = rgb[tuple(nearest)]
    detail = predict(video, clean[None])[0]
    restored = detail * 0.66 + np.asarray(
        Image.fromarray(clean).resize((1316, 1668))
    ) * (0.34 / 255)
    Image.fromarray(np.clip(255 * restored, 0, 255).astype("u1")).save(
        out / f"{key}-plate.webp", quality=96
    )
    with (out / f"{key}-plate.bin").open("wb") as file:
        np.array([len(pos)], "<u4").tofile(file)
        np.hstack([pos, uv]).astype("<f4").tofile(file)
        faces.astype("<u4").tofile(file)
    assert np.linalg.det(pos[faces]).sum() > 0
    print(key, len(faces), flush=True)


if __name__ == "__main__":
    for key, params in plates.items():
        bake(key, *params)

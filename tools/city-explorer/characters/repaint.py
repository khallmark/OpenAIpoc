"""Build private sprite guides and register their painted replacements."""

import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from skimage.measure import marching_cubes

site = Path("site")
poses = {
    u["key"]: u["poses"]["Idle"]
    for u in json.loads((site / "catalog.json").read_text())
}
groups = [
    "xcom1 xcom3 xcom4 polic sec scntst grey",
    "antrp mega spitr psi popper",
    "bsk multi hypr micro queen",
    "mwegg1 mwegg2 chrys1 chrys2 gun",
    "cult cultl gang gang2 gangl robo1 robo2",
    "nm1 nm2 nm3 nw1 nw2 nw3 robo3",
    "rm1 rm2 rm3 rw1 rw2 rw3 robo4",
    "sm1 sm2 sm3 sw1 sw2 sw3",
]


def sprite(key, angle):
    pose = poses[key]
    ids = pose["ids"]
    slot = ids.index(angle) if angle in ids else 0
    path = site / pose["path"]
    original = Image.open(path.with_suffix(".png"))
    large = Image.open(str(path) + "-neural.webp").convert("RGBA")
    large.putalpha(original.getchannel("A").resize(large.size))
    d = large.height
    return large.crop((slot * d, 0, (slot + 1) * d, d))


def guides():
    for group, row in enumerate(groups):
        keys = row.split()
        w, h = (384, 384) if len(keys) == 5 else (256, 448)
        sheet = Image.new("RGB", (w * len(keys), h * 3), "#304253")
        for i, key in enumerate(keys):
            for j, angle in enumerate([0, 2, 4]):
                im = sprite(key, angle)
                im = im.crop(im.getbbox())
                scale = min((w - 26) / im.width, (h - 40) / im.height)
                im = im.resize((round(im.width * scale), round(im.height * scale)))
                sheet.paste(
                    im, (i * w + (w - im.width) // 2, j * h + (h - im.height) // 2), im
                )
        sheet.save(f"guide-{group}.png")


def cutout(image):
    rgb = np.array(image.convert("RGB"))
    bg = np.median(rgb[:6], axis=(0, 1))
    mask = np.linalg.norm(rgb - bg, axis=2) > 22
    regions, _n = nd.label(mask)
    keep = np.bincount(regions.ravel()) > 60
    keep[0] = False
    mask = keep[regions]
    y, x = np.where(mask)
    box = np.s_[y.min() : y.max() + 1, x.min() : x.max() + 1]
    nearest = nd.distance_transform_edt(
        ~mask, return_distances=False, return_indices=True
    )
    return rgb[tuple(nearest)][box], mask[box]


def humanoid(images, height):
    # Reconcile front and rear before carving with the left profile. Round
    # the intersection and limit limb depth independently of torso depth.
    side = 224
    tiles = []
    masks = []
    for rgb, mask in images:
        w = round(208 * mask.shape[1] / mask.shape[0])
        left = (side - w) // 2
        tile = cv2.resize(rgb, (w * 2, 416), interpolation=cv2.INTER_CUBIC)
        tiles.append(
            np.pad(
                tile, ((16, 16), (2 * left, 2 * (side - w - left)), (0, 0)), mode="edge"
            )
        )
        masks.append(
            np.pad(
                cv2.resize(mask.astype("u1"), (w, 208)),
                ((8, 8), (left, side - w - left)),
            )
        )

    def sdf(m):
        return nd.gaussian_filter(
            nd.distance_transform_edt(m) - nd.distance_transform_edt(1 - m), 1.35
        )

    front, profile, back = map(sdf, masks)
    cross = 0.78 * front + 0.22 * back[:, ::-1]
    cross = 0.68 * cross + 0.32 * cross[:, ::-1]
    # Each continuous span in a row becomes its own rounded cross-section.
    # The side view bounds their shared depth, but a hand is much thinner
    # than the torso behind it. Preserve the length of shoes and hat brims.
    volume = np.full((144, 224, 96), -5, dtype="f")
    x, z = np.ogrid[-71.5:72, -47.5:48]
    for row, line in enumerate(cross):
        side_pixels = np.flatnonzero(profile[row] > 0)
        if not side_pixels.size:
            continue
        mid = 111.5 - (side_pixels[0] + side_pixels[-1]) * 0.5
        depth = (side_pixels[-1] - side_pixels[0] + 1) * 0.5
        spans = np.flatnonzero(np.diff((line > 0).astype(int))).reshape(-1, 2)
        for left, right in spans:
            radius = (right - left) * 0.5
            center = left + radius - 111
            d = depth
            if 45 < row < 195 and len(spans) > 1:
                d = min(depth, 1.22 * radius + 2)
            field = 1 - np.hypot((x - center) / radius, (z - mid) / d)
            np.maximum(volume[:, row], field * min(d, radius), out=volume[:, row])
    volume = nd.gaussian_filter(volume, 1.35)
    pos, faces, _, _ = marching_cubes(volume, 0, step_size=2, allow_degenerate=False)
    pos = (pos - [71.5, 111.5, 47.5]) * [1, -1, 1] * height / 208
    return pos, faces, tiles, height * 224 / 208


def register(images, key):
    # Non-human sprites already include foreshortening. Fit paint to each
    # original silhouette, retaining the multi-angle tactical geometry.
    tiles = []
    for (rgb, mask), angle in zip(images, [0, 2, 4]):
        target = sprite(key, angle).resize((448, 448))
        l, t, r, b = target.getbbox()
        size = (r - l, b - t)
        goal = np.asarray(target.getchannel("A"))[t:b, l:r]
        source = cv2.resize(mask.astype("u1") * 255, size)
        flow = cv2.calcOpticalFlowFarneback(
            goal, source, None, 0.5, 4, 41, 5, 7, 1.5, 0
        )
        xy = np.indices(goal.shape, dtype="f")[::-1].transpose(1, 2, 0)
        paint = cv2.remap(
            cv2.resize(rgb, size),
            xy + flow,
            None,
            cv2.INTER_LINEAR,
            borderMode=cv2.BORDER_REPLICATE,
        )
        tile = np.pad(paint, ((t, 448 - b), (l, 448 - r), (0, 0)), mode="edge")
        tiles.append(tile)
    return tiles


def bake(key, images, human):
    pose = poses[key]
    file = site / (pose["path"] + ".bin")
    pos = np.fromfile(file, "<f4", pose["count"] * 3).reshape(-1, 3)
    faces = np.fromfile(file, "<u4", offset=pos.nbytes).reshape(-1, 3)[:, ::-1]
    pos = pos[:, [0, 2, 1]] * [2**0.5, 2.30940108, 2**0.5] + [0, pose["base"], 0]
    if human:
        pos, faces, tiles, span = humanoid(images, np.ptp(pos[:, 1]))
    else:
        tiles = register(images, key)
        span = 2 * pose["size"]
    Image.fromarray(np.hstack(tiles)).save(site / f"{key}-painted.webp", quality=96)
    # Save bind-space visibility and UVs. Mirroring only the profile keeps
    # asymmetrical outfits intact without requiring an invented fourth view.
    tri = pos[faces]
    normal = np.zeros_like(pos)
    area = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    for col in faces.T:
        np.add.at(normal, col, area)
    normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-8)
    weights = []
    coords = []
    single = len(pose["ids"]) == 1
    for i, slot in enumerate([0, 1, 2, 1]):
        angle = pose["ids"][0] if single else i * 2
        if key == "queen" and angle == 4:
            angle = 0
        s, c = np.sin(angle * np.pi / 4), np.cos(angle * np.pi / 4)
        pitch = 0 if human else np.pi / 6
        q, h = np.sin(pitch), np.cos(pitch)
        ray = np.array([s * h, q, c * h])
        uv = pos @ np.array([[c, 0, -s], [q * s, -h, q * c]]).T
        if not human:
            uv += pose["offsets"][angle]
        if i == 3 and not single:
            uv[:, 0] *= -1
        uv = np.clip(0.5 + uv / span, 0.002, 0.998)
        depth = pos @ ray
        pixels = tuple((uv * 200).astype(int).T)
        surface = np.full((200, 200), -span)
        np.maximum.at(surface, pixels, depth)
        delta = nd.maximum_filter(surface, 5)[pixels] - depth
        confidence = np.exp(-np.maximum(0, delta / span - 0.015) * 65)
        weight = (np.maximum(0, normal @ ray) ** 4 + 0.002) * confidence
        weights.append(weight)
        uv[:, 0] = (uv[:, 0] + slot) / 3
        coords.append(uv)
    weights = np.stack(weights, axis=1)
    weights /= weights.sum(axis=1, keepdims=True)
    assert np.isfinite(weights).all()
    with (site / f"{key}-painted.bin").open("wb") as out:
        np.array([len(pos)], "<u4").tofile(out)
        np.hstack([pos, weights, *coords]).astype("<f4").tofile(out)
        faces.astype("<u4").tofile(out)


if __name__ == "__main__":
    if "--guides" in sys.argv:
        guides()
    else:
        for filename, row in zip(sys.argv[1:], groups, strict=True):
            sheet = Image.open(filename)
            keys = row.split()
            w, h = sheet.width / len(keys), sheet.height / 3
            for i, key in enumerate(keys):
                print(key, flush=True)
                images = [
                    cutout(sheet.crop((i * w, j * h, (i + 1) * w, (j + 1) * h)))
                    for j in range(3)
                ]
                bake(key, images, len(keys) != 5)

import hashlib
import json
from pathlib import Path

import numpy as np
from assemble import collision_heights, colors, compose, out, poses, roster
from PIL import Image
from scipy import ndimage as nd
from skimage.measure import marching_cubes

# Orthographic 30 degree pitch. Work in projected pixel units, then export
# in ground/renderer.js units (24 x 24 x 20 cells per tactical tile).
angle = np.arange(8) * np.pi / 4
s, c = np.sin(angle), np.cos(angle)
projection = np.array(
    [[c, 0 * s, -s], [s * 0.5, -0.8660254 + 0 * s, c * 0.5]]
).transpose(2, 0, 1)


def scale2x(a):
    b, h = np.roll(a, 1, 0), np.roll(a, -1, 0)
    d, f = np.roll(a, 1, 1), np.roll(a, -1, 1)
    corners = (b != h) & (d != f)
    result = np.empty(np.multiply(a.shape, 2), "u1")
    for i, v in enumerate([b, h]):
        for j, u in enumerate([d, f]):
            result[i::2, j::2] = np.where(corners & (u == v), u, a)
    return result


def center(view):
    y, x = np.nonzero(view)
    return np.array([x.mean(), y.mean()])


def fit(ids, points):
    return np.linalg.lstsq(
        projection[ids].reshape(-1, 3), np.ravel(points), rcond=None
    )[0]


def hull(masks, origins, inset=0, split=0):
    ids = list(masks)
    means = np.array([center(v) for v in masks.values()])
    pivot = fit(ids, means - origins[ids])
    offsets = 0.55 * means + 0.45 * (projection[ids] @ pivot + origins[ids])
    width, height = np.max(
        [[np.ptp(x), np.ptp(y)] for y, x in map(np.nonzero, masks.values())], axis=0
    )
    step = max(0.65, width / 86, height / 92)
    r = width * 0.65 + 5
    t = height * 0.8 + r * 0.45 + 4
    x, y, z = np.ogrid[-r:r:step, -t:t:step, -r:r:step]
    x, y, z = [a.astype("f") for a in (x, y, z)]
    fields = []
    for i, offset in zip(ids, offsets):
        mask = masks[i]
        dist = (
            nd.distance_transform_edt(mask) - nd.distance_transform_edt(~mask)
        ).astype("f")
        u = x * c[i] - z * s[i]
        depth = x * s[i] + z * c[i]
        v = depth * 0.5 - y * 0.8660254
        a, b = np.broadcast_arrays(v + offset[1], u + offset[0])
        field = nd.map_coordinates(dist, [a, b], order=1, cval=-50)
        if len(ids) == 1:
            # A single drawing constrains the outline but not the reverse.
            field = np.minimum(
                field, 1.3 + field * 0.82 - np.abs(0.8660254 * depth + 0.5 * y)
            )
        fields.append(field)
    # Keep gaps visible from both front and rear, especially between legs.
    if len(ids) == 8:
        opposed = np.maximum(fields[ids.index(0)], fields[ids.index(4)])
    # A strict intersection loses fingers and toes when drawings disagree.
    # Weight the most restrictive views more heavily for broad shapes.
    fields = np.sort(fields, axis=0)
    if len(ids) >= 5:
        field = (
            0.32 * fields[0]
            + 0.35 * fields[1]
            + 0.23 * fields[2]
            + 0.1 * fields[3]
            + 0.15
        )
        if field.max() < 3 or len(ids) < 8:
            field = (
                0.12 * fields[0]
                + 0.24 * fields[1]
                + 0.34 * fields[2]
                + 0.3 * fields[3]
                + 0.36
            )
    else:
        field = fields.mean(axis=0)
    if len(ids) == 8:
        field = np.minimum(field, opposed + 0.12)
    field = nd.gaussian_filter(field, 0.86) - inset
    if field.max() < 1:
        # Very thin, inconsistent appendages need a wider tolerance.
        field += 1 - field.max()
    if split:
        # The side views overlap both legs. Keep space between the two shins
        # so a moving foot never drags triangles from the opposite ankle.
        ys = y.ravel()[np.any(field > 0, axis=(0, 2))]
        hip = ys.min() + np.ptp(ys) * split
        gap = np.abs(x) - step * 1.05
        field = np.minimum(field, np.maximum(gap, y - hip))
    field = np.pad(field, 1, constant_values=-4)
    vertices, faces, _, _ = marching_cubes(field, 0, gradient_direction="descent")
    return (vertices - 1) * step - [r, t, r] + pivot, faces


def sculpt(pos, faces, ids, offsets, tiles):
    # Fit rim vertices to the restored mattes. Interior brightness varies with
    # both paint and lighting, so limit the relief to a fraction of a pixel.
    a, b, corners = pos[faces].transpose(1, 0, 2)
    n = np.zeros_like(pos)
    # Triangle winding targets the exported Z-up coordinate system.
    normal = np.cross(corners - a, b - a)
    for j in range(3):
        np.add.at(n, faces[:, j], normal)
    n /= np.maximum(1e-7, np.linalg.norm(n, axis=1, keepdims=True))
    delta = np.zeros(len(pos))
    weight = np.ones(len(pos)) * 0.25
    for i, tile in zip(ids, tiles):
        matte = tile[:, :, 3] > 128
        dist = (
            nd.distance_transform_edt(matte) - nd.distance_transform_edt(~matte)
        ) / 4
        light = tile[:, :, :3].mean(axis=2) / 255
        relief = nd.gaussian_filter(light, 1.5) - nd.gaussian_filter(light, 6)
        uv = (pos @ projection[i].T + offsets[i]) * 4 + len(tile) / 2 - 0.5
        coords = uv[:, ::-1].T
        edge = nd.map_coordinates(dist, coords, order=1, mode="nearest")
        detail = nd.map_coordinates(relief, coords, order=1, mode="nearest")
        facing = n @ np.array([0.8660254 * s[i], 0.5, 0.8660254 * c[i]])
        rim = np.exp(-((facing / 0.33) ** 2)) * (np.abs(edge) < 2)
        front = np.maximum(facing, 0) ** 4
        delta += rim * np.clip(edge, -0.7, 0.5) + front * np.clip(
            detail * 0.68, -0.16, 0.16
        )
        weight += rim + front
    displacement = delta / weight
    adjacent = np.bincount(faces.ravel(), minlength=len(pos))
    for _ in range(2):
        avg = np.repeat(displacement[faces].mean(axis=1), 3)
        displacement = np.bincount(
            faces.ravel(), weights=avg, minlength=len(pos)
        ) / np.maximum(adjacent, 1)
    return pos + n * displacement[:, None]


def bake(path, views, masks, biped, palette):
    ids = sorted(views)
    unique = len({v.tobytes() for v in views.values()})
    if unique == 1:
        ids = ids[:1]
    means = np.array([center(views[i]) for i in ids])
    origins = np.zeros((8, 2))
    origins[ids] = means
    # Preserve relative motion between parts; correct the drawing's global drift.
    points = []
    indices = []
    count = 0
    # The separate drawings end at the visible joint. An inset whole-body
    # hull bridges the waist and shoulders behind those surfaces.
    if len(masks) >= 4:
        v, f = hull(
            {i: views[i] != 0 for i in ids},
            origins,
            inset=1.4,
            split=0.41 if biped else 0,
        )
        points.append(v)
        indices.append(f)
        count = len(v)
    for name, part in masks.items():
        if not part:
            continue
        separate = 0
        if biped and name == "Legs":
            separate = 0.76
        if biped and name == "Body" and "Legs" not in masks:
            separate = 0.41
        v, f = hull({i: part[i] for i in ids if i in part}, origins, split=separate)
        points.append(v)
        indices.append(f + count)
        count += len(v)
    pos = np.concatenate(points)
    faces = np.concatenate(indices)
    assert (
        np.isfinite(pos).all() and faces.max() < count and np.ptp(pos, axis=0).min() > 1
    )
    extent = (
        np.ceil(
            np.max(
                [
                    np.abs(np.array(np.where(views[i]))[::-1].T - origins[i]).max(
                        axis=0
                    )
                    for i in ids
                ],
                axis=0,
            )
        ).astype(int)
        + 4
    )
    size = int(extent.max())
    atlas = []
    refs = []
    for i in ids:
        x, y = np.rint(origins[i]).astype(int)
        img = np.pad(views[i], size)[y : y + 2 * size, x : x + 2 * size]
        refs.append(img)
        origins[i] += np.array([0.5 - x, 0.5 - y])
        large = scale2x(scale2x(img))
        near = nd.distance_transform_edt(
            large == 0, return_distances=False, return_indices=True
        )
        atlas.append(large[tuple(near)])
    Image.fromarray(palette[np.hstack(refs)]).save(out / (path + ".png"))
    Image.fromarray(palette[np.hstack(atlas)]).save(out / (path + "-4.png"))
    cells = palette[np.stack(refs)]
    cache = Path("restored") / (hashlib.sha256(cells.tobytes()).hexdigest() + ".png")
    if not cache.exists():
        from restore import upscale

        cache.parent.mkdir(exist_ok=True)
        Image.fromarray(upscale(cells)).save(cache)
    neural = np.asarray(Image.open(cache))
    tiles = np.hsplit(neural, len(ids))
    pos = sculpt(pos, faces, ids, origins, tiles)
    Image.fromarray(neural[:, :, :3]).save(out / (path + "-neural.webp"), quality=96)
    ground = pos[:, [0, 2, 1]] / [2**0.5, 2**0.5, 2.30940108]
    ground[:, 2] -= ground[:, 2].min()
    with open(out / (path + ".bin"), "wb") as file:
        ground.astype("<f4").tofile(file)
        faces.astype("<u4").tofile(file)
    return {
        "path": path,
        "ids": ids,
        "unique": unique,
        "offsets": origins.tolist(),
        "size": size,
        "extent": extent.tolist(),
        "count": count,
        "triangles": len(faces),
        "base": float(pos[:, 1].min()),
    }


catalog = []
heights = collision_heights()
for group, key, name, anim, parts in roster():
    variants = {}
    seen = set()
    for label, e, step in poses(anim):
        views, masks = compose(e, parts, step)
        signature = tuple(v.tobytes() for v in views.values())
        if signature in seen:
            continue
        seen.add(signature)
        print(key, label, flush=True)
        biped = anim in ("unit", "civ", "spitr", "mega", "over") and label == "Idle"
        variants[label] = bake(key + "-" + label, views, masks, biped, colors(key))
    catalog.append(
        {
            "group": group,
            "key": key,
            "name": name,
            "parts": list(parts.values()),
            "collisionHeight": heights.get(key),
            "poses": variants,
        }
    )
(out / "catalog.json").write_text(json.dumps(catalog))

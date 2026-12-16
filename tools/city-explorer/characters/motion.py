"""Measure cyclic motion in the original directional animation packs."""

import json

import numpy as np
from assemble import colors, compose, out, poses, roster
from PIL import Image


def pixels(view):
    return np.argwhere(view)[:, ::-1]


def cycle(key, anim, parts, idle):
    entries = list(poses(anim))
    rest = compose(entries[0][1], parts, 0)[0]
    entry = next((e for name, e, _ in entries if name == "Stride"), entries[0][1])
    length = (
        8
        if anim == "over"
        else max(len(d.findall("value/frames/entry")) for d in entry[1])
    )
    if length < 2:
        return None
    frames = [compose(entry, parts, t)[0] for t in range(length)]
    ids = idle["ids"]
    lengths = [sum(i in frame for frame in frames) for i in ids]
    origins = {i: np.rint(pixels(rest[i]).mean(axis=0)).astype(int) for i in ids}
    extent = (
        np.max(
            [
                np.abs(pixels(f[i]) - origins[i]).max(axis=0)
                for f in frames
                for i in ids
                if i in f
            ],
            axis=0,
        )
        + 5
    )
    r = int(extent.max())
    sheet = np.empty((length, 2 * r, len(ids), 2 * r), "u1")
    for j, i in enumerate(ids):
        x, y = origins[i]
        for t, frame in enumerate(frames[: lengths[j]]):
            sheet[t, :, j, :] = np.pad(frame[i], r)[y : y + 2 * r, x : x + 2 * r]
        # Readers without facingLengths must never show a blank at the seam.
        sheet[lengths[j] :, :, j, :] = sheet[lengths[j] - 1, :, j, :]
    Image.fromarray(colors(key)[sheet.reshape(length * 2 * r, -1)]).save(
        out / (key + "-cycle.png")
    )
    clip = {"length": length, "size": r, "extent": extent.tolist()}
    if min(lengths) != length:
        clip["facingLengths"] = lengths
    if anim in ("unit", "mega", "civ", "spitr", "over"):
        # The lower quarter of a side view isolates the boot span. Fit the
        # amplitude of both steps, excluding the width of a resting boot.
        def span(frame):
            x, y = pixels(frame[2]).T
            return np.ptp(x[y > y.max() - 0.25 * np.ptp(y)])

        spread = max(span(f) for f in frames) - span(rest)
        height = np.ptp(pixels(rest[0])[:, 1])
        clip["swing"] = float(np.clip(spread / (height * 0.94), 0.28, 0.83))
        clip["heavy"] = anim in ("mega", "over")
    else:
        # Map silhouette quantiles in each view back to a 3D deformation
        # lattice. Reuse the same vertex connectivity over the whole cycle.
        angles = np.array(ids) * np.pi / 4
        s, c = np.sin(angles), np.cos(angles)
        rows = np.stack(
            [c, 0 * c, -s, 0.5 * s, -0.8660254 + 0 * c, 0.5 * c], axis=1
        ).reshape(-1, 3)
        solve = np.linalg.pinv(rows)
        grid = np.array(list(np.ndindex(3, 3, 3))) - 1
        scale = idle["size"] * 0.75
        targets = rows @ grid.T * scale
        base = np.stack(
            [
                np.quantile(
                    pixels(rest[i]) - origins[i], np.linspace(0, 1, 101), axis=0
                ).T
                for i in ids
            ]
        ).reshape(-1, 101)
        clip["grid"] = []
        for t in range(length):
            matches = []
            for j, i in enumerate(ids):
                # Sample each direction at the same cycle phase for the 3D fit.
                f = frames[int(t * lengths[j] / length + 0.5) % lengths[j]]
                observed = np.quantile(
                    pixels(f[i]) - origins[i], np.linspace(0, 1, 101), axis=0
                ).T
                for axis in range(2):
                    k = j * 2 + axis
                    matches.append(
                        np.interp(targets[k], base[k], observed[axis] - base[k])
                    )
            clip["grid"].append(
                np.clip((solve @ matches).T, -scale * 0.32, scale * 0.32)
                .round(3)
                .tolist()
            )
    return clip


catalog = json.loads((out / "catalog.json").read_text())
for item, (_, key, _, anim, parts) in zip(catalog, roster(), strict=True):
    assert item["key"] == key
    item["clip"] = cycle(key, anim, parts, item["poses"]["Idle"])
(out / "catalog.json").write_text(json.dumps(catalog))

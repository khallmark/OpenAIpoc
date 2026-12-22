"""Compare finished models with the original sprites, facing by facing.

python compare.py REFERENCE OUTPUT [--old] [id ...]

REFERENCE is the private folder described in characters/README.md (cd.iso and
data/), plus the output of `python vehicles/assemble.py cd.iso --output
REFERENCE/vehicles`. OUTPUT receives contact sheets that contain original
art: keep both folders out of Git, pull requests and Pages.

Every facing of one model shares one scale. One whole-pixel offset is fitted
for a pose, never per facing, so a facing that does not match shows up. The
held weapon is the exception: each of its sprites is placed by its own hand
position, so each view is fitted alone and only the shape is compared.

--old measures the models that today's viewers draw instead, standing only, so
the two can be judged by the same sprites. It needs the art in README.md.
"""

import importlib.util
import itertools
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from struct import unpack_from

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
K = 4  # render oversampling
# Vehicle sprites use sqrt(2) pixels per city unit. Unit sprites are drawn
# 1.39 times larger than the models, which have the game's own height; see README.md.
CITY, UNIT = 2**0.5, 2**0.5 * 1.39


def characters():
    spec = importlib.util.spec_from_file_location("sprites", HERE.parent / "characters/assemble.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def undither(image):
    """Remove the one-pixel checkerboard used for ground shadows."""
    solid = image[..., 3] > 0
    p = np.pad(solid, 1)
    near = sum(p[1 + y:p.shape[0] - 1 + y, 1 + x:p.shape[1] - 1 + x].astype(int) for x, y in ((0, 1), (1, 0), (0, -1), (-1, 0)))
    dark = image[..., :3].max(-1) < 60
    image = image.copy()
    image[solid & dark & (near < 2)] = 0
    return image


def unit(a, key, wanted):
    group = next(r for r in a.roster() if r[1] == key)
    palette = a.colors(key)
    for name, entry, step in a.poses(group[3]):
        if name in wanted:
            views, _ = a.compose(entry, group[4], step)
            for d, image in sorted(views.items()):
                yield name, d, undither(palette[image])


def held(a, item):
    """TACDATA/UNIT/EQUIP: eight 38 x 38 views of one held item."""
    data, tab = a.read("equip.pck", "TACDATA/UNIT"), np.frombuffer(a.read("equip.tab", "TACDATA/UNIT"), "<u4")
    step = 1 if int(tab[-1]) * 4 >= len(data) else 4
    palette = a.colors("xcom1")
    for k in range(8):
        p = int(tab[8 * item + k]) * step
        mode, _, _, w, _, h = unpack_from("<6H", data, p)
        if not w * h:
            continue
        p, image = p + 12, np.zeros((h, w), "u1")
        if mode != 3:
            raise ValueError(f"Unexpected PCK mode {mode}")
        # Mode 3: runs copied out of the shared pixel block.
        while data[p] != 255:
            runs, y, x = data[p], data[p + 3], 0
            p += 4
            for _ in range(runs):
                x, n = x + data[p], data[p + 1]
                image[y, x:x + n] = np.frombuffer(a.blk, "u1", n, int.from_bytes(data[p + 2:p + 5], "little"))
                x, p = x + n, p + 5
        yield k, palette[image]


def built():
    """Yield (id, scene extras, clip names) of every base model."""
    shared = json.loads((HERE / "spec.json").read_text())["clips"]
    for file in sorted((HERE / "glb").glob("*.glb")):
        data = file.read_bytes()
        gltf = json.loads(data[20:20 + unpack_from("<I", data, 12)[0]])
        info = gltf["scenes"][0]["extras"]["openapoc"]
        if "variantOf" not in info and info["kind"] != "clips":
            yield file.stem, info, set(shared.get(info.get("rig"), [])) or {c["name"] for c in gltf.get("animations", [])}


def jobs(a, wanted):
    """Yield (id, job, scale, [(pose, label, sprite, view)]) from each model's own data.

    extras.art names the original look when a game entry has several, and
    extras.facing turns a saucer, whose sprites show one direction only."""
    rows = {r["key"]: r for r in json.loads((HERE / "checklist.json").read_text())}
    catalog = json.loads(Path("vehicles/catalog.json").read_text())
    vehicles, items = {v["name"]: v for v in catalog["vehicles"]}, {i["id"]: i["name"] for i in catalog["items"]}
    looks = {r[1] for r in a.roster()}
    turn = lambda d: {"facing": -45 * d}
    clips = {"Idle": "idle", "Kneeling": "kneel", "Prone": "prone", "Stride": "walk", "Jumping": "jump"}
    models = list(built())
    pods = {c: name for name, info, _ in models if info["kind"] == "pod" for c in info["covers"]}
    for name, info, have in models:
        if wanted and name not in wanted:
            continue
        row = rows[info["covers"][0]]
        art = info.get("art") or ("over" if row["key"] == "CITY_OVERSPAWN" else row.get("art", ""))
        if info["kind"] in ("craft", "ufo"):
            v = vehicles[row["name"]]
            read = lambda f: np.array(Image.open(Path("vehicles") / f).convert("RGBA"))
            if info["kind"] == "ufo":
                # The frames animate one facing, with the face turned to the viewer's right.
                yield name, {}, CITY, [("flat", "frame 0", read(v["sprites"][0]), {"facing": info.get("facing", 31)})]
                continue
            keys = {r["name"]: r["key"] for r in rows.values() if r["group"] == "vehicle equipment"}
            fitted = {s: pods.get(keys.get(items.get(v["slots"][int(s[5:])]["item"]))) for s in info.get("slots", {})}
            job = {"attach": [[s, pod, "mount"] for s, pod in fitted.items() if pod and s not in info.get("hidden", [])]}
            yield name, job, CITY, [("flat", f"frame {k}", read(f), turn((k - 3) % 8)) for k, f in enumerate(v["sprites"])]
        elif info["kind"] in ("weapon", "item") and art.startswith("item"):
            yield name, {}, UNIT, [("held", f"held {k}", s, {"facing": k}) for k, s in held(a, int(art[4:]))]
        elif info["kind"] in ("agent", "alien", "turret"):
            key = re.sub(r"^(xcom\d)[a-e]$", r"\1", art)
            key = key if key in looks else f"{key}1"
            if key not in looks:
                print(f"{name}: no original look {art}")
                continue
            if "swing_0" in have:  # The body never turns; each facing is a clip.
                yield name, {}, UNIT, [("Idle", f"swing {d}", s, {"facing": -45, "clip": f"swing_{d}", "time": 0}) for _, d, s in unit(a, key, ["Idle"])]
                continue
            used = [p for p, c in clips.items() if c in have or not have and p == "Idle"]
            yield name, {}, CITY if key == "over" else UNIT, [(pose, f"{pose} {d}", s, {**turn(d), **({"clip": clips[pose], "time": 1 / 16 if pose == "Stride" else 0} if have else {})}) for pose, d, s in unit(a, key, used)]


def overlap(a, b):
    return (a & b).sum() / max(1, (a | b).sum())


def place(masks, models, reach=60):
    """Best shared offset by summed cross-correlation, refined on IoU."""
    total = 0
    for s, m in zip(masks, models):
        total = total + np.fft.irfft2(np.fft.rfft2(s.astype(float)) * np.conj(np.fft.rfft2(m.astype(float))), s.shape)
    y, x = np.unravel_index(np.argmax(total), total.shape)
    return max(((y + j, x + i) for j in range(-3, 4) for i in range(-3, 4)),
               key=lambda o: np.mean([overlap(s, np.roll(m, o, (0, 1))) for s, m in zip(masks, models)]))


def lab(rgb):
    c = np.asarray(rgb, float) / 255
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    x = c @ np.array([[0.4124, 0.2126, 0.0193], [0.3576, 0.7152, 0.1192], [0.1805, 0.0722, 0.9505]]) / [0.9505, 1, 1.089]
    f = np.where(x > 0.008856, np.cbrt(x), 7.787 * x + 16 / 116)
    return np.array([116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])])


def main():
    old = "--old" in sys.argv
    reference, output, *wanted = [a for a in sys.argv[1:] if a != "--old"]
    output = Path(output).resolve()
    if HERE.parents[2] in (output, *output.parents):
        raise SystemExit("Write comparisons outside the repository; they contain original art")
    output.mkdir(parents=True, exist_ok=True)
    os.chdir(reference)
    size, work, todo, loose = 256, [], [], set()
    for name, job, scale, views in jobs(characters(), wanted):
        if old:
            job["old"], views = True, [v for v in views if v[0] in ("Idle", "flat", "held")]
        if not views:
            print(f"{name}: no sprites to compare")
            continue
        if views[0][0] == "held":
            loose.add(name)
            # The order of the held sprites is not documented; try all eight.
            views = [(p, l, s, turned) for (p, l, s, _), turned in zip(views, ({"facing": -45 * d} for d in range(8)))]
        rows = []
        for i, (pose, label, sprite, view) in enumerate(views):
            canvas = np.zeros((size, size, 4), "u1")
            canvas[:sprite.shape[0], :sprite.shape[1]] = sprite
            file = f"{name}-{i:02}.png"
            rows.append((pose, label, canvas, file))
            work_view = {"file": file, "yaw": 0, "pitch": 30, "size": [size * K, size * K], "scale": scale * K, "center": [0, 8, 0], **view}
            job.setdefault("views", []).append(work_view)
        todo.append({"model": name, **job})
        work.append((name, rows))

    def capture(k):
        (output / f"jobs-{k}.json").write_text(json.dumps([todo[k]]))
        return subprocess.run(["node", str(HERE / "capture.mjs"), str(output / f"jobs-{k}.json"), str(output)], stdout=subprocess.DEVNULL).returncode

    # One browser for every two cores: without a GPU they compete for the CPU.
    with ThreadPoolExecutor(max(1, (os.cpu_count() or 2) // 2)) as pool:
        if any(pool.map(capture, range(len(todo)))):
            raise SystemExit("Capture failed")
    report = {}
    for name, rows in work:
        renders = []
        for *_, file in rows:
            big = np.asarray(Image.open(output / file).convert("RGBA")).astype(float)
            a = big[..., 3:] / 255
            small = (big[..., :3] * a).reshape(size, K, size, K, 3).mean((1, 3))
            cover = a.reshape(size, K, size, K).mean((1, 3))
            renders.append((np.where(cover[..., None] > 0, small / np.maximum(cover, 1e-6)[..., None], 0), cover > 0.45))
        results = []
        for pose, group in itertools.groupby(range(len(rows)), key=lambda i: rows[i][0]):
            group = list(group)
            masks = [rows[i][2][..., 3] > 0 for i in group]
            order = group
            if name in loose:
                best = max(((r, f) for r in range(8) for f in (1, -1)), key=lambda rf: _fit(masks, [renders[(rf[0] + rf[1] * i) % 8][1] for i in group]))
                order = [(best[0] + best[1] * i) % 8 for i in group]
                print(f"{name}: held sprite k shows facing ({best[0]} {'+' if best[1] > 0 else '-'} k) mod 8")
            models = [renders[i][1] for i in order]
            shift = place(masks, models)
            for i, o, mask, model in zip(group, order, masks, models):
                if name in loose:
                    shift = place([mask], [model])
                moved, colour = np.roll(model, shift, (0, 1)), np.roll(renders[o][0], shift, (0, 1))
                both = mask & moved
                ours, theirs = (c[both].mean(0) if both.any() else np.zeros(3) for c in (colour, rows[i][2][..., :3].astype(float)))
                results.append((rows[i][1], overlap(mask, moved), float(np.linalg.norm(lab(ours) - lab(theirs))), ours, theirs, rows[i][2], colour, moved, mask))
        report[name] = [{"view": r[0], "iou": round(float(r[1]), 3), "deltaE": round(r[2], 1),
                         "model": [round(float(c)) for c in r[3]], "sprite": [round(float(c)) for c in r[4]]} for r in results]
        for r in report[name]:
            print(f"{name:22} {r['view']:14} IoU {r['iou']:.3f}  dE {r['deltaE']:5.1f}  model {r['model']} sprite {r['sprite']}")
        print(f"{name:22} mean IoU {np.mean([r['iou'] for r in report[name]]):.3f}")
        # Sheet: sprite, model at sprite resolution, outline difference.
        used = np.any([r[8] | r[7] for r in results], 0)
        y, x = np.nonzero(used)
        crop = np.s_[max(0, y.min() - 3):y.max() + 4, max(0, x.min() - 3):x.max() + 4]
        cells, back = [], np.array([70, 80, 90])
        for r in results:
            sprite = np.where(r[8][..., None], r[5][..., :3], back)
            model = np.where(r[7][..., None], r[6], back)
            both = np.stack([r[8] * 235 + 20, (r[8] & r[7]) * 235 + 20, r[7] * 235 + 20], -1)
            cells.append(np.vstack([c[crop] for c in (sprite, model, both)]))
        lines = [np.hstack(cells[i:i + 8] + [np.zeros_like(cells[0])] * (len(cells[i:i + 8]) < 8 and len(cells) > 8) * (8 - len(cells[i:i + 8]))) for i in range(0, len(cells), 8)]
        sheet = Image.fromarray(np.vstack(lines).astype("u1"))
        zoom = max(1, min(4, 2200 // sheet.width))
        sheet.resize((sheet.width * zoom, sheet.height * zoom), 0).save(output / f"compare-{name}.png")
    (output / "report.json").write_text(json.dumps(report, indent=1))


def _fit(masks, models):
    return np.mean([overlap(s, np.roll(m, place([s], [m]), (0, 1))) for s, m in zip(masks, models)])


if __name__ == "__main__":
    main()

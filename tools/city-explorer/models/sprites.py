"""Cut the original sprites and UFOpaedia pictures of the whole catalog into one file.

python sprites.py REFERENCE OUTPUT

REFERENCE is the folder compare.py uses, plus data/mods/base from an OpenApoc
extraction. OUTPUT is the file the model page asks for. It contains original
art, so keep it out of Git and pull requests. The public site takes it from the
viewer-originals-v1 release. In a build without it, save it as
models/sprites.json or choose it in the Sprite view; the browser keeps it and
never sends it anywhere.
"""

import base64
import io
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from collections import defaultdict
from pathlib import Path

import numpy as np
from PIL import Image

import compare

LABELS = {"Idle": "Standing", "Kneeling": "Kneeling", "Prone": "Prone", "Stride": "Walking", "Jumping": "Jumping", "flat": "City map", "held": "In the hand"}
# Pixels per library unit on the vehicle equipment screen: 16 to a cell.
ICON = 16 / 1.46
# Plates on the disc that the game's UFOpaedia never lists. The models' sources
# name them; the Debugger Cannon and the ForceWeb look alike there.
UNLISTED = {"tracker-gun-clip": "W28", "megapol-tracker-gun": "W29", "multi-tracker": "W30", "psi-grenade": "W31", "debugger-cannon": "W32", "forceweb": "W32", "mind-shield": "W38", "alien-detector": "W40", "dimension-force-field": "W53", "energy-pod": "W54"}


def picture(image):
    out = io.BytesIO()
    Image.fromarray(image).save(out, "WEBP", lossless=True, exact=False)
    return "data:image/webp;base64," + base64.b64encode(out.getvalue()).decode()


def view(label, columns, **more):
    """One sheet: a column for each angle, a row for each frame.

    `at` is the middle of what each column draws, so that it lands on the
    middle of the model."""
    columns = [(key, [f for f in frames if f[..., 3].any()]) for key, frames in columns]
    columns = [(key, frames) for key, frames in columns if frames]
    size = np.max([f.shape[:2] for _, frames in columns for f in frames], 0)
    solid = np.zeros(size, bool)
    for _, frames in columns:
        for f in frames:
            solid[:f.shape[0], :f.shape[1]] |= f[..., 3] > 0
    ys, xs = np.nonzero(solid)
    top, left, h, w = ys.min(), xs.min(), int(np.ptp(ys)) + 1, int(np.ptp(xs)) + 1
    sheet = np.zeros((h * max(len(f) for _, f in columns), w * len(columns), 4), "u1")
    at = []
    for i, (_, frames) in enumerate(columns):
        used = np.zeros((h, w), bool)
        for k, f in enumerate(frames):
            cell = f[top:top + h, left:left + w]
            sheet[k * h:k * h + cell.shape[0], i * w:i * w + cell.shape[1]] = cell
            used[:cell.shape[0], :cell.shape[1]] |= cell[..., 3] > 0
        y, x = np.nonzero(used)
        at.append([(int(x.min()) + int(x.max()) + 1) / 2, (int(y.min()) + int(y.max()) + 1) / 2])
    return {"label": label, "sheet": picture(sheet), "cell": [w, h], "angles": [key for key, _ in columns], "frames": [len(f) for _, f in columns], "at": at, **more}


def walk(a, key):
    """Every frame of the walk; some directions are shorter than others."""
    group = next(r for r in a.roster() if r[1] == key)
    palette, found = a.colors(key), defaultdict(list)
    for name, entry, _ in a.poses(group[3]):
        if name == "Stride":
            for step in range(64):
                views, _ = a.compose(entry, group[4], step)
                if not views:
                    break
                for d, image in views.items():
                    found[d].append(compare.undither(palette[image]))
            break
    return [(45 * d, frames) for d, frames in sorted(found.items())]


def standing(a, key):
    poses = defaultdict(list)
    for name, d, image in compare.unit(a, key, ["Idle", "Kneeling", "Prone", "Jumping"]):
        poses[name].append((45 * d, [image]))
    return poses


def vehicles():
    spec = compare.importlib.util.spec_from_file_location("vehicles", compare.HERE.parent / "vehicles/assemble.py")
    module = compare.importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def plates(rows):
    """The UFOpaedia's painting of every model that has one, by model."""
    disc, gamestate = vehicles().Disc("cd.iso"), zipfile.ZipFile("data/mods/base/base_gamestate")
    files, titled = {}, {}
    for e in ET.fromstring(gamestate.read("gamestate/ufopaedia_entries.xml")).findall("entry"):
        file = e.findtext("value/background").upper()
        files[e.findtext("value/data_id") or ""] = file
        titled[e.findtext("key").strip().removeprefix("PAEDIAENTRY_")] = file
    # The living Overspawn is on the second page of its autopsy.
    titled["OVERSPAWN"] = titled["OVERSPAWN_AUTOPSY_1"]
    found = {name: f"XCOM3/UFOPAEDI/{file}.PCX" for name, file in UNLISTED.items()}
    for r in rows:
        file = files.get(r["key"]) or titled.get(re.sub(r"^([AV]EQUIPMENT|VEHICLE|AGENT)TYPE_|^CITY_", "", r["key"]).replace("-", "_"))
        if file:
            for name in r.get("looks") or [r.get("model")]:
                found.setdefault(name, file)
    found.pop(None, None)
    for name, file in found.items():
        # The painting, without the buttons and the empty text page beside it.
        image, out = Image.open(io.BytesIO(disc.read(f"/{file}"))).convert("RGB").crop((0, 60, 420, 480)), io.BytesIO()
        image.save(out, "WEBP", quality=88)
        yield name, "data:image/webp;base64," + base64.b64encode(out.getvalue()).decode()


def screens(a):
    """The equipment screen's picture of every hand-held item, by game key."""
    module = vehicles()
    palette, pictures = a.colors("xcom1"), list(module.pck(module.Disc("cd.iso"), "PEQUIP"))
    archive = zipfile.ZipFile("data/mods/base/base_gamestate")
    for e in ET.fromstring(archive.read("gamestate/agent_equipment.xml")).findall("entry"):
        index = re.search(r"pequip\.tab:(\d+)", e.findtext("value/equipscreen_sprite") or "")
        if index:
            yield e.findtext("key").strip(), palette[pictures[int(index[1])]]


def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    output = Path(sys.argv[2]).resolve()
    if output.name != "sprites.json" and compare.HERE.parents[2] in output.parents:
        raise SystemExit("Inside the repository only a sprites.json is ignored by Git")
    os.chdir(sys.argv[1])
    a, rows = compare.characters(), json.loads((compare.HERE / "checklist.json").read_text())
    looks, models = {r[1] for r in a.roster()}, {}

    def person(key, scale):
        for name, columns in standing(a, key).items():
            yield view(LABELS[name], columns, px=scale, pitch=30)
        if columns := walk(a, key):
            yield view(LABELS["Stride"], columns, px=scale, pitch=30)

    for name, _, scale, views in compare.jobs(a, []):
        poses = defaultdict(list)
        for pose, _, sprite, angle in views:
            # A creature that never turns its body has a clip for each direction.
            key = angle["clip"] if angle.get("clip", "").startswith("swing_") else -angle["facing"] % 360
            if pose == "held":
                # Sprite k is drawn from one step further round; compare.py finds this fit.
                key = 45 * (angle["facing"] + 1) % 360
            poses[pose].append((key, [sprite]))
        out = models[name] = [view(LABELS[p], c, px=scale, pitch=30) for p, c in poses.items() if p != "Stride"]
        if "Stride" in poses:
            info = next(i for n, i, _ in compare.built() if n == name)
            art = info.get("art") or next(r for r in rows if r["key"] == info["covers"][0]).get("art", "")
            key = re.sub(r"^(xcom\d)[a-e]$", r"\1", art)
            out.append(view(LABELS["Stride"], walk(a, key if key in looks else f"{key}1"), px=scale, pitch=30))

    # Entries that have no model yet are listed by the page under their name.
    for r in rows:
        if r["state"] == "missing" and r.get("art") in looks:
            models[re.sub(r"\W+", "-", r["name"].lower())] = list(person(r["art"], compare.UNIT))

    by_key = {key: name for name, info, _ in compare.built() for key in info["covers"]}
    read = lambda f: np.array(Image.open(Path("vehicles") / f).convert("RGBA"))
    for key, image in screens(a):
        name = by_key.get(key)
        # Armour has its own pictures there, one for each part of the suit.
        if name and next(r for r in rows if r["key"] == key).get("kind") in ("weapon", "item"):
            models.setdefault(name, []).append(view("Equipment screen", [(0, [image])], fit=True))
    catalog, named = json.loads(Path("vehicles/catalog.json").read_text()), {r["name"]: r.get("model") for r in rows if r["group"] in ("X-COM craft", "alien ships", "other vehicles", "vehicle equipment")}
    for item in catalog["items"]:
        if item["icon"]:
            models.setdefault(named[item["name"]], []).append(view("Equipment screen", [(180, [read(item["icon"])])], px=ICON, pitch=90))
    for v in catalog["vehicles"]:
        if v.get("equip"):
            models[named[v["name"]]].append(view("Equipment screen", [(0, [read(v["equip"])])], fit=True))
    paintings = dict(plates(rows))
    output.write_text(json.dumps({"format": 1, "models": models, "plates": paintings}, separators=(",", ":")))
    print(f"{len(models)} models, {sum(map(len, models.values()))} views, {len(paintings)} UFOpaedia pictures, {output.stat().st_size / 1e6:.1f} MB in {output} (contains original game art; keep out of Git)")


if __name__ == "__main__":
    main()

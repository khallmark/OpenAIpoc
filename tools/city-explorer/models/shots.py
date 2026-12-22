"""Take the picture of every model that shots/ and the gallery show.

python shots.py
python shots.py --level N OUTPUT ID ...

Draws each GLB with capture.mjs and saves shots/ID.webp. shots/shots.json keeps
the hash of the file each picture shows, so only changed models are redrawn.
The pictures show the new models only, never original art.

--level draws the named models at one level of detail, 0 being the closest, and
saves OUTPUT/ID-N.png. It leaves shots/ alone.
"""

import argparse
import hashlib
import json
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
SHOTS = HERE / "shots"
SIZE = 480


def read(file):
    data = file.read_bytes()
    gltf = json.loads(data[20:20 + struct.unpack_from("<I", data, 12)[0]])
    return data, gltf, gltf["scenes"][0]["extras"]["openapoc"]


def view(info, file):
    look = {"file": file, "yaw": 32, "pitch": 22, "size": [SIZE, SIZE], "background": 0x3B444E}
    return {**look, "clip": "idle"} if info["kind"] in ("agent", "alien") else look


def capture(jobs, output):
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "jobs.json").write_text(json.dumps(jobs))
        subprocess.run(["node", str(HERE / "capture.mjs"), f"{tmp}/jobs.json", str(output)], check=True)


def draw_level(level, output, models):
    jobs = []
    for name in models:
        _, gltf, info = read(HERE / "glb" / f"{name}.glb")
        if level and not any(n.get("name", "").endswith(f"_lod{level}") for n in gltf["nodes"]):
            raise SystemExit(f"{name} has no level {level}")
        jobs.append({"model": name, "level": level, "views": [view(info, f"{name}-{level}.png")]})
    capture(jobs, output)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--level", type=int)
    parser.add_argument("output", nargs="?")
    parser.add_argument("models", nargs="*")
    args = parser.parse_args()
    if args.output if args.level is None else not args.models:
        parser.error("--level, OUTPUT and ID go together")
    if args.models:
        return draw_level(args.level, args.output, args.models)
    SHOTS.mkdir(exist_ok=True)
    index = SHOTS / "shots.json"
    taken = json.loads(index.read_text()) if index.exists() else {}
    wanted, jobs = {}, []
    for file in sorted((HERE / "glb").glob("*.glb")):
        data, _, info = read(file)
        if info["kind"] == "clips":
            continue
        # People play shared clips, but their own file decides when they look different.
        wanted[file.stem] = hashlib.sha256(data).hexdigest()[:16]
        if taken.get(file.stem) == wanted[file.stem] and (SHOTS / f"{file.stem}.webp").exists():
            continue
        jobs.append({"model": file.stem, "views": [view(info, f"{file.stem}.png")]})
    for old in SHOTS.glob("*.webp"):
        if old.stem not in wanted:
            old.unlink()
    # In small batches, so that a stopped run keeps what it has.
    for i in range(0, len(jobs), 12):
        with tempfile.TemporaryDirectory() as tmp:
            batch = jobs[i:i + 12]
            capture(batch, tmp)
            for job in batch:
                Image.open(f"{tmp}/{job['model']}.png").convert("RGB").save(SHOTS / f"{job['model']}.webp", quality=82, method=6)
                taken[job["model"]] = wanted[job["model"]]
        index.write_text(json.dumps({k: taken[k] for k in sorted(wanted) if k in taken}, indent=1) + "\n")
    index.write_text(json.dumps({k: taken[k] for k in sorted(wanted)}, indent=1) + "\n")
    print(f"{len(jobs)} new pictures, {len(wanted)} in total")


if __name__ == "__main__":
    sys.exit(main())

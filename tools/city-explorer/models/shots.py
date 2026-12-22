"""Take the picture of every model that shots/ and the gallery show.

python shots.py

Draws each GLB with capture.mjs and saves shots/ID.webp. shots/shots.json keeps
the hash of the file each picture shows, so only changed models are redrawn.
The pictures show the new models only, never original art.
"""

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


def main():
    SHOTS.mkdir(exist_ok=True)
    index = SHOTS / "shots.json"
    taken = json.loads(index.read_text()) if index.exists() else {}
    wanted, jobs = {}, []
    for file in sorted((HERE / "glb").glob("*.glb")):
        data = file.read_bytes()
        info = json.loads(data[20:20 + struct.unpack_from("<I", data, 12)[0]])["scenes"][0]["extras"]["openapoc"]
        if info["kind"] == "clips":
            continue
        # People play shared clips, but their own file decides when they look different.
        wanted[file.stem] = hashlib.sha256(data).hexdigest()[:16]
        if taken.get(file.stem) == wanted[file.stem] and (SHOTS / f"{file.stem}.webp").exists():
            continue
        view = {"file": f"{file.stem}.png", "yaw": 32, "pitch": 22, "size": [SIZE, SIZE], "background": 0x3B444E}
        if info["kind"] in ("agent", "alien"):
            view["clip"] = "idle"
        jobs.append({"model": file.stem, "views": [view]})
    for old in SHOTS.glob("*.webp"):
        if old.stem not in wanted:
            old.unlink()
    # In small batches, so that a stopped run keeps what it has.
    for i in range(0, len(jobs), 12):
        with tempfile.TemporaryDirectory() as tmp:
            batch = jobs[i:i + 12]
            (Path(tmp) / "jobs.json").write_text(json.dumps(batch))
            subprocess.run(["node", str(HERE / "capture.mjs"), f"{tmp}/jobs.json", tmp], check=True)
            for job in batch:
                Image.open(f"{tmp}/{job['model']}.png").convert("RGB").save(SHOTS / f"{job['model']}.webp", quality=82, method=6)
                taken[job["model"]] = wanted[job["model"]]
        index.write_text(json.dumps({k: taken[k] for k in sorted(wanted) if k in taken}, indent=1) + "\n")
    index.write_text(json.dumps({k: taken[k] for k in sorted(wanted)}, indent=1) + "\n")
    print(f"{len(jobs)} new pictures, {len(wanted)} in total")


if __name__ == "__main__":
    sys.exit(main())

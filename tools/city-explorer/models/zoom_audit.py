"""Compare adjacent silhouettes at the last zoom-out threshold, in eight directions."""

import argparse
import csv
import subprocess
from pathlib import Path

from PIL import Image, ImageChops, ImageStat

from shots import HERE, capture, read


def coverage(image):
    # Keep the fractional coverage of antialiased edges and thin parts.
    return ImageStat.Stat(image).sum[0] / 255


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("models", nargs="+")
    args = parser.parse_args()
    models = list(dict.fromkeys(args.models))
    limit = float(subprocess.check_output([
        "node", "--input-type=module", "-e",
        'import { VISIBLE, HOLD } from "./tiers.js"; console.log(VISIBLE / HOLD)',
    ], cwd=HERE))
    rows = []
    for start in range(0, len(models), 16):
        jobs, pairs = [], []
        for name in models[start:start + 16]:
            _, _, info = read(HERE / "glb" / f"{name}.glb")
            errors = info["levels"]["errors"]
            if not errors:
                raise SystemExit(f"{name} has no simpler level")
            scale = limit / errors[-1]
            level = len(errors)
            pose = {"clip": "idle"} if info["kind"] in ("agent", "alien") else {}
            before, after = [], []
            for yaw in range(0, 360, 45):
                view = dict(yaw=yaw, pitch=22, size=[256, 256], scale=scale, **pose)
                before.append(dict(view, file=f"{name}-{yaw}-before.png"))
                after.append(dict(view, file=f"{name}-{yaw}-after.png"))
                pairs.append((name, level, yaw, scale, before[-1]["file"], after[-1]["file"]))
            jobs.append(dict(model=name, level=level - 1, views=before))
            jobs.append(dict(model=name, level=level, views=after))
        capture(jobs, args.output)
        for name, level, yaw, scale, left, right in pairs:
            a, b = [Image.open(args.output / file).getchannel("A") for file in (left, right)]
            for image in (a, b):
                box = image.getbbox()
                if not box or 0 in box or image.width in box:
                    raise SystemExit(f"{name} at {yaw} degrees: empty or clipped capture")
            area = coverage(a)
            lost = coverage(ImageChops.subtract(a, b))
            added = coverage(ImageChops.subtract(b, a))
            rows.append((name, level - 1, level, yaw, round(scale, 4), round(area, 2),
                         round(lost, 2), round(added, 2), round(100 * (lost + added) / area, 2)))

    with (args.output / "zoom-out.csv").open("w", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["model", "previous", "next", "yaw", "px_per_unit", "coverage", "lost", "added", "difference_pct"])
        writer.writerows(sorted(rows, key=lambda row: -row[-1]))


if __name__ == "__main__":
    main()

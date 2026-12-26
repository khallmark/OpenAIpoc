#!/usr/bin/env python3
"""Prepare private game data and launch the installed game from the player's ISO."""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys


def city_stamp(library):
    """Cover every GLB the city baker visits, including variants and equipment."""
    digest = hashlib.sha256(Path(__file__).with_name("bake_live3d.py").read_bytes())
    for path in [library.parent / "effects.glb", library.parent / "curtain.glb",
                 *sorted(library.glob("*.glb"))]:
        digest.update(path.name.encode() + b"\0")
        digest.update(hashlib.sha256(path.read_bytes()).digest())
    return b"OAL3-stamp:" + digest.digest()


def kit_stamp(tools):
    """Cover every script and model that the battle bakers may read."""
    digest = hashlib.sha256()
    for path in sorted(tools.rglob("*")):
        if path.is_file():
            digest.update(path.relative_to(tools).as_posix().encode() + b"\0")
            digest.update(hashlib.sha256(path.read_bytes()).digest())
    return digest.hexdigest()


def current(pack, stamp):
    if not pack.is_file() or pack.stat().st_size < len(stamp) + 5:
        return False
    with pack.open("rb") as stream:
        if stream.readline(5) != b"OAL3\n":
            return False
        stream.seek(-len(stamp), os.SEEK_END)
        return stream.read() == stamp


def launch(public, iso, home, rebuild=False):
    # The extractor also opens data/*_patch relative to its working directory.
    data = home / "data"
    tools = public / "kit/tools"
    if public.parent.name == "Resources":
        binaries = public.parents[1] / "MacOS"
    else:
        binaries = public.parents[1] / "bin"
    suffix = ".exe" if sys.platform == "win32" else ""
    live = any((public / "mods/live3d" / name).is_file()
               for name in ("tiles.so", "tiles.dll", "tiles.dylib"))
    shutil.copytree(public, data, dirs_exist_ok=True, ignore=shutil.ignore_patterns("kit"))
    options = [f"--Framework.Data={data}", f"--Framework.CD={iso}", f"--Game.ModPath={data / 'mods'}"]
    base = data / "mods/base"
    source = home / "source.txt"
    image = f"{iso}\n{iso.stat().st_size} {iso.stat().st_mtime_ns}"
    rebuild = rebuild or not source.exists() or source.read_text() != image
    if rebuild or not (base / "base_gamestate").exists() or not (base / "modinfo.xml").exists():
        source.unlink(missing_ok=True)
        subprocess.run([binaries / ("OpenApoc_DataExtractor" + suffix), *options,
                        f"--Extractor.output={data}", "--Extractor.extract=all",
                        "--Config.Read=false", "--Config.Save=false"], check=True, cwd=home)
        if not (base / "base_gamestate").exists() or not (base / "modinfo.xml").exists():
            raise SystemExit("Base extraction failed. Check the CD image.")

    if live:
        mod = data / "mods/live3d"
        battle = mod / "battle"
        city = mod / "models.dat"
        stamp = city_stamp(tools / "city-explorer/models/glb")
        kit = home / "kit.txt"
        update = kit_stamp(tools)
        stale = rebuild or not kit.exists() or kit.read_text() != update

        def bake(script, *args):
            subprocess.run(["uv", "run", tools / script, *args], check=True, cwd=home,
                           env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))

        if rebuild or not current(city, stamp):
            if city.exists():
                print("Refreshing outdated Live 3D city models.")
            bake("bake_live3d.py", city)
            if not current(city, stamp):
                raise SystemExit("Live 3D city models do not match the installed library.")
        if stale or not (battle / "props.dat").exists() or not any(battle.glob("*.bin")):
            source.unlink(missing_ok=True)
            bake("bake_battle3d.py", iso, battle)
        if stale or not (battle / "models.dat").exists():
            source.unlink(missing_ok=True)
            bake("bake_battle_models.py", battle / "models.dat")
        if not ((battle / "props.dat").is_file() and (battle / "models.dat").is_file()
                and any(battle.glob("*.bin"))):
            raise SystemExit("Incomplete Live 3D battle packs. Check the CD image and try --rebuild.")
        kit.write_text(update)
        options += ["--Game.Mods=base:live3d", "--Game.TileRenderer=live3d"]
    else:
        print("Live 3D unavailable. Starting Classic.")
        options += ["--Game.Mods=base"]
    source.write_text(image)
    subprocess.run([binaries / ("OpenApoc" + suffix), *options], check=True, cwd=home)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("iso", type=Path)
    parser.add_argument("--rebuild", action="store_true", help="Repeat extraction and all bakes")
    args = parser.parse_args()
    script = Path(__file__).resolve()
    if script.parents[1].name != "kit":
        parser.error("Run the installed copy under kit/tools in the application data directory.")
    if not args.iso.is_file():
        parser.error("Supply a full CD image file.")
    launch(script.parents[2], args.iso.resolve(strict=True),
           Path.home() / ".openapoc/private", args.rebuild)

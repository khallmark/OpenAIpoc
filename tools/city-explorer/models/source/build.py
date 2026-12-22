"""blender --background --factory-startup --python-exit-code 1 --python source/build.py -- [id ...]"""

import importlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
import bpy  # noqa: E402
import kit  # noqa: E402

SKIP = {"build", "kit"}
if bpy.app.version_string.split()[0] != "5.3.0":
    raise SystemExit(f"Models are pinned to Blender 5.3.0, not {bpy.app.version_string}")
wanted = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
seen = set()
for file in sorted(HERE.glob("*.py")):
    if file.stem in SKIP or file.stem.endswith("_parts"):
        continue
    module = importlib.import_module(file.stem)
    for name, (build, extras) in module.MODELS.items():
        seen.add(name)
        if wanted and name not in wanted:
            continue
        kit.reset()
        kit.PAINT.clear()
        build()
        kit.export(name, extras, [file.name, *getattr(module, "USES", [])])
        # A model may add to its finished file, such as the motion of a skirt.
        if finish := getattr(build, "finish", None):
            finish(kit.ROOT / "glb" / f"{name}.glb")
if set(wanted) - seen:
    raise SystemExit(f"Unknown models: {sorted(set(wanted) - seen)}")

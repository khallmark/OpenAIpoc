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
# These recipes now have their own modules. Keep the family files intact:
# their other models' source digests cover the entire file.
MOVED = {
    "hand_devices": {"mind-shield"},
    "stick_grenades": {"megapol-smoke-grenade", "megapol-stun-grenade"},
}
if bpy.app.version_string.split()[0] != "5.3.0":
    raise SystemExit(f"Models are pinned to Blender 5.3.0, not {bpy.app.version_string}")
wanted = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
models = {}
for file in sorted(HERE.glob("*.py")):
    if file.stem in SKIP or file.stem.endswith("_parts"):
        continue
    module = importlib.import_module(file.stem)
    sources = [file.name, *getattr(module, "USES", [])]
    for name, recipe in module.MODELS.items():
        if name in MOVED.get(file.stem, ()):
            continue
        # A recipe of its own can build on its family without changing the family's source
        # digest for all the models that still use it. It wins; otherwise the later file does.
        if name in models and file.name in models[name][1]:
            continue
        models[name] = recipe, sources

for name, ((build, extras), sources) in models.items():
    if wanted and name not in wanted:
        continue
    sources = [*sources]
    # Keep the family's registration and metadata, but only the denim
    # civilian depends on the fitted sling and pouch recipe.
    if name == "civilian-male-1":
        from denim_parts import denim
        build = denim(name)
        sources.append("denim_parts.py")
    kit.reset()
    kit.PAINT.clear()
    build()
    # A fit belongs to one member of a family, not to its siblings' digests.
    fit = HERE / (name.replace("-", "_") + "_fit_parts.py")
    tailor = importlib.import_module(fit.stem) if fit.is_file() else None
    if tailor:
        tailor.apply()
        sources.extend([fit.name, *getattr(tailor, "USES", [])])
        extras = {**extras, **getattr(tailor, "EXTRAS", {})}
    kit.export(name, extras, sources)
    # A model may add to its finished file, such as the motion of a skirt.
    for step in (build, tailor):
        if finish := getattr(step, "finish", None):
            finish(kit.ROOT / "glb" / f"{name}.glb")
if set(wanted) - models.keys():
    raise SystemExit(f"Unknown models: {sorted(set(wanted) - models.keys())}")

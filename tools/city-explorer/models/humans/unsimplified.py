"""Build suits that levels() never touched, to compare the simpler levels with.

levels() thins a suit twice on its way to a person: once in the shared suit and
once in the fitted one. Leave it out of both, in this order:

blender --background --factory-startup --python-exit-code 1 --python unsimplified.py -- shared SUIT ...
blender --background --factory-startup --python-exit-code 1 --python unsimplified.py -- fitted DATA WORK PERSON.SUIT ...

The first overwrites ../glb/SUIT.glb and the second glb/PERSON.SUIT.glb, so run
both in a copy of the model library."""

import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "source"
sys.path[:0] = [str(HERE), str(SOURCE)]
sys.dont_write_bytecode = True

import level_parts


def untouched(parts, seam=None, **_):
    for o in parts:
        if seam:
            o.vertex_groups.remove(o.vertex_groups[seam])


level_parts.levels = untouched
step = sys.argv.pop(sys.argv.index("--") + 1)
script = {"shared": SOURCE / "build.py", "fitted": HERE / "export.py"}[step]
runpy.run_path(str(script), run_name="__main__")

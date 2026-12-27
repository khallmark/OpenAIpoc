"""The twin instrument tower at the size of its sprites. This takes the place of
the one in machine_plant.py, which is 4 pixels too tall and 2.4 too wide, because
build.py builds the later file last. That file stays as it is, so the thirteen
other machines built from it do too."""

from machine_plant import *

USES = ["machine_consoles.py", "machine_plant.py", "machine_prop_parts.py"]


def fitted():
    instrument_tower()
    for ob in bpy.context.scene.objects:
        ob.data.transform(Matrix.Diagonal((0.93, 0.93, 0.885, 1)))


MODELS = {"twin-instrument-tower": (fitted, prop(["04F83", "04F84"], "back and far side"))}

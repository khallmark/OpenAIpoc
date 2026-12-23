"""Red car parked in the shops. It is the Stormdog's body, longer and taller to
fit the 7 by 2 tiles that the maps give it. Only the middle is stretched, so the
lamps, bumpers and tail keep their proportions."""

from importlib.util import module_from_spec, spec_from_file_location

from kit import *

R = "parked-red-car"
LENGTH, WIDTH = 160, 43.6  # of the original art, in ground units


def stormdog():
    """A private copy, so that the Stormdog itself keeps its own measurements."""
    spec = spec_from_file_location("parked_stormdog", Path(__file__).with_name("stormdog.py"))
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def build():
    car = stormdog()
    nose, tail = 0.9, 11.9  # the stretch lies between these stations
    grow = 1 + (LENGTH / WIDTH * 5.2 - 13.1) / (tail - nose)
    car.R = R
    car.RED, car.CHROME, car.DARK, car.VISOR = (f"{R}.{s}" for s in ("paint", "trim", "dark", "visor"))
    car.F = lambda u: -(u + (min(max(u, nose), tail) - nose) * (grow - 1))
    car.Z = lambda z: 1.32 * z
    car.build()

    # Ground units, standing on the floor in the middle of its tiles. A parked
    # car carries no equipment.
    for ob in list(bpy.context.scene.objects):
        if ob.type == "EMPTY":
            bpy.data.objects.remove(ob)
    ob = next(o for o in bpy.context.scene.objects if o.type == "MESH")
    low, high = ([f(v.co[k] for v in ob.data.vertices) for k in range(3)] for f in (min, max))
    size = WIDTH / (high[0] - low[0])
    ob.data.transform(Matrix.Scale(size, 4) @ Matrix.Translation((0, -(low[1] + high[1]) / 2, -low[2])))
    print(R, [round((b - a) * size, 2) for a, b in zip(low, high)])


MODELS = {R: (build, {"kind": "prop", "space": "ground", "status": "pilot", "covers": [f"12F{n}" for n in range(156, 184)],
                      "inferred": ["underside", "centre of the front grille"]})}
USES = ["stormdog.py", "xcom_craft_parts.py"]

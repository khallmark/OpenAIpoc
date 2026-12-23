"""Teal sheet-metal housings at the ends of the air ducts: a louvred air unit,
its blank twin, and a packing-line machine with one open side.

Each fills one tile. The origin is the middle of the tile on the floor; -Y is
the side with the grille, or the open side of the machine."""

from freight_crates import RISE, Shell
from kit import *

USES = ["freight_crates.py"]
R = 11.7  # half the width


def housing(m, p, height, holes, ledge="edge"):
    """A cabinet on a low foot. holes maps a turn in degrees to an opening:
    (left, right, bottom, top, depth, what fills it). ledge colors the foot."""
    foot, edge, brow = 1.2, 0.5, height - 0.5
    side, dark = f"{p}.side.paint", f"{p}.inside.dark"

    def ring(r, z):
        return [(-r, -r, z), (r, -r, z), (r, r, z), (-r, r, z)]
    m.face(ring(R + 0.2, 0), (0, 0, -1), side)
    m.band(ring(R + 0.2, 0), ring(R + 0.2, foot - 0.2), side)
    m.band(ring(R + 0.2, foot - 0.2), ring(R, foot), f"{p}.{ledge}.paint")
    m.band(ring(R, brow), ring(R - edge, height), f"{p}.edge.paint")
    m.face(ring(R - edge, height), (0, 0, 1), f"{p}.top.paint")
    for turn in (0, 90, 180, 270):
        m.xf = Matrix.Rotation(math.radians(turn), 4, "Z")
        front = (0, -1, 0)

        def frame(x0, x1, z0, z1, y):
            return [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]
        wall = frame(-R, R, foot, brow, -R)
        if turn not in holes:
            m.face(wall, front, side)
            continue
        x0, x1, z0, z1, depth, fill = holes[turn]
        rim, back = frame(x0, x1, z0, z1, -R), frame(x0, x1, z0, z1, depth - R)
        middle = Vector(((x0 + x1) / 2, 0, (z0 + z1) / 2))
        for i in range(4):
            j = (i + 1) % 4
            m.face([wall[i], wall[j], rim[j], rim[i]], front, side)
            half = (Vector(rim[i]) + Vector(rim[j])) / 2
            m.face([rim[i], rim[j], back[j], back[i]], Vector((middle.x - half.x, 0, middle.z - half.z)), dark)
        m.face(back, front, dark)
        fill(m, x0, x1, z0, z1)
    m.xf = Matrix()


def louvre(p, count):
    """Sloping blades, each with a turned-down front edge."""
    def fill(m, x0, x1, z0, z1):
        step = (z1 - z0) / count
        for i in range(count):
            z = z0 + i * step + 0.15
            m.prism([(-R + 0.35, z), (-R + 0.35, z + step * 0.25), (-R + 1.9, z + step * 0.98), (-R + 1.9, z + step * 0.78)],
                    x0, x1, f"{p}.blade.trim", axis="x", bevel=0)
    return fill


def enamel(p, **colors):
    for part, color in colors.items():
        material(f"{p}.{part}.paint", color, 0.42, 0.1, bevel=0.3)


def air_unit(p, blank):
    enamel(p, side=0x38AA9A, top=0x38AA9A, edge=0x65C3AA)
    m = Shell("unit")
    if not blank:
        material(f"{p}.blade.trim", 0x8C939C, 0.4, 0.4, bevel=0.1)
        material(f"{p}.inside.dark", 0x101010, 0.8, 0.0, bevel=0)
    housing(m, p, 19.5 * RISE, {} if blank else {0: (-9.8, 9.8, 2.5, 13.6 * RISE, 3, louvre(p, 8))})
    bake([m.object()], 512, occlusion=4)


def works(p):
    """The sprite shows a jumble of rusty works on the open side. A tank, a boxed
    drive, a finned motor and a pipe stand at the places of its main patches."""
    tank, rust, motor, steel = f"{p}.tank.paint", f"{p}.drive.paint", f"{p}.motor.paint", f"{p}.pipe.trim"

    def fill(m, *_):
        m.box((-9.9, -10.6, 0.8), (9.2, -5, 2), rust, 0.2)
        m.lathe([(2, 2.7), (2.8, 3.1), (13.4, 3.1), (13.6, 3.35), (14.6, 3.35), (14.8, 3.1), (17, 3.1), (18.2, 2.3), (18.6, 1.3)],
                tank, axis="z", at=(-7, -7.8, 0), sides=12)
        m.tube([(-7, -7.8, 18.2), (-7, -7.8, 21), (-6.7, -7.8, 22.6), (-5.6, -7.8, 23.7), (-4, -7.8, 24), (-2, -7.8, 24)], 1.2, steel, sides=8)
        m.lathe([(-3.1, 1.9), (-2.2, 1.9)], steel, axis="x", at=(0, -7.8, 24), sides=8)
        m.box((-2.2, -10.6, 15.8), (9.1, -5, 26.6), rust, 0.45)
        m.box((0.6, -11, 18.6), (6.4, -10.5, 23.8), steel, 0.12)
        for x in (1.3, 5.7):
            for z in (19.3, 23.1):
                m.lathe([(-11.3, 0.4), (-10.9, 0.4)], steel, axis="y", at=(x, 0, z), sides=4)
        fins = [(-1.4 + 1.05 * i, 2.9 if i % 2 else 2.3) for i in range(1, 8)]
        m.lathe([(-1.4, 1.9), *fins, (7, 1.9)], motor, axis="x", at=(0, -7.4, 12.3), sides=12, flow=1)
        m.lathe([(6.8, 1), (9.2, 1)], steel, axis="x", at=(0, -7.4, 12.3), sides=6)
        m.lathe([(-3.2, 2.3), (-2.4, 2.3), (-2.4, 1.8), (9.2, 1.8)], steel, axis="x", at=(0, -8.2, 5.2), sides=10)
    return fill


def packing_machine(p):
    enamel(p, side=0x20614D, top=0x38AA9A, edge=0x38AA9A, tank=0x966949, drive=0x4E2E1C, motor=0x1F6647)
    material(f"{p}.blade.trim", 0x747A7E, 0.45, 0.4, bevel=0.1)
    material(f"{p}.pipe.trim", 0xA0A0A0, 0.38, 0.4, bevel=0.1)
    material(f"{p}.inside.dark", 0x1C1814, 0.8, 0.0, bevel=0)
    m = Shell("machine")
    housing(m, p, 17.5 * RISE, {0: (-10.9, 9.5, 1.3, 27.3, 7, works(p)), 90: (-10, 10, 1.6, 12.2 * RISE, 2, louvre(p, 5))}, ledge="side")
    bake([m.object()], 512, occlusion=4)


def entry(name, build, tag, *inferred):
    return name, (build, dict(kind="prop", space="ground", status="pilot", covers=[tag], inferred=["rear", *inferred, "underside"]))


MODELS = dict([
    entry("louvred-air-unit", lambda: air_unit("louvred-air-unit", False), "26F110", "left side"),
    entry("blank-air-unit", lambda: air_unit("blank-air-unit", True), "26F111", "left side"),
    entry("packing-line-machine", lambda: packing_machine("packing-line-machine"), "21F129", "left side", "shapes of the works"),
])

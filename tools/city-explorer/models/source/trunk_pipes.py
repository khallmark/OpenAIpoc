"""The wide trunk pipes of the works and factories, laid tile by tile.

Three finishes share the shapes: sooty iron in the sewage works and slums, teal
enamel in the water works, bright steel in the factories. A pipe is open at both
ends, and every end is the same ring: 7 units in radius, on the middle of a tile
face at 11 of 20 height steps, or on the middle of the tile's floor and ceiling. So
any two pieces meet exactly, whichever way they are turned."""

from types import SimpleNamespace

from vat_parts import *

USES = ["vat_parts.py"]

R, WALL, AXIS = 7, 1, 11
SIDES = 24  # a multiple of four, so that a turned ring has the same corners
STUB = 0.5  # straight ends keep the shading of a bend in line with its neighbor
LEVEL = 20 * TALL


class Pipe(Plan):
    """Rings along a path. Points are x, y and height in natural units, from the
    low corner of the tile."""

    def __init__(self, name):
        super().__init__(name, (1, 1))

    def rings(self, rows, inside, mat, joints=(), smooth=True):
        spots = [[self.spot((x, y, h / TALL)) for x, y, h in row] for row in rows]
        x, y, h = inside
        flip = not self._away([spots[0][0], spots[0][1], spots[1][1], spots[1][0]], (x, y, h / TALL))
        ids = [[self.v(p, mask=1.0 if k in joints else 0.0) for p in row] for k, row in enumerate(spots)]
        self.grid(ids, mat, wrap=True, smooth=smooth, flip=flip)

    def hollow(self, path, shell, bore, rim):
        """A tube along [(point, side, up), ...], with a wall and two open ends.
        side and up span the ring at that point."""
        def ring(k, r):
            p, side, up = map(Vector, path[k])
            return [tuple(p + (side * cos(i * TAU / SIDES) + up * sin(i * TAU / SIDES)) * r) for i in range(SIDES)]
        n, start, end = len(path), Vector(path[0][0]), Vector(path[-1][0])
        self.rings([ring(k, R) for k in range(n)], start, shell, (0, n - 1))
        # Nobody sees the curve of the bore as well as that of the shell.
        inner = [0, *range(2, n - 2, 2), n - 1]
        self.rings([ring(k, R - WALL) for k in inner], ring(0, 3 * R)[0], bore)
        for k, inward in ((0, Vector(path[1][0]) - start), (n - 1, Vector(path[-2][0]) - end)):
            self.rings([ring(k, R), ring(k, R - WALL)], Vector(path[k][0]) + inward, rim, smooth=False)


# ------------------------------------------------------------------- shapes


def straight(a, b, side, up):
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized() * STUB
    return [(p, side, up) for p in (a, a + d, b - d, b)]


def elbow(place, turn, side, length, steps=8):
    """Comes in level, turns within the tile and leaves after `length`. place(u, v)
    is the point u along the way in and v along the way out, and turn(u, v) the same
    for a direction. side is square to both."""
    r = 12 - STUB
    out = [(place(0, 0), side, turn(0, 1))]
    for i in range(steps + 1):
        a = i / steps * pi / 2
        out.append((place(STUB + r * sin(a), r - r * cos(a)), side, turn(-sin(a), cos(a))))
    if length - STUB > r + STUB:
        out.append((place(12, length - STUB), side, turn(-1, 0)))
    return [*out, (place(12, length), side, turn(-1, 0))]


MID = AXIS * TALL


def run(m, f):
    """A level length on a thin black post."""
    m.hollow(straight((12, 0, MID), (12, 24, MID), (1, 0, 0), (0, 0, 1)), f.shell, f.bore, f.rim)
    # The post stands on the storey's own zero, and its head ends inside the wall.
    foot, neck, head = high(0), high(5.4), high(7.1)
    m.lathe([(foot, 0.75), (neck, 0.75), (head, 1.9)], f.post, axis="z", sides=8)


def turn(m, f):
    """A level quarter turn between the +x and +y sides."""
    path = elbow(lambda u, v: (24 - u, 12 + v, MID), lambda u, v: (-u, v, 0), (0, 0, 1), 12)
    m.hollow(path, f.shell, f.bore, f.rim)


def rise(m, f):
    """From the +y side up to the ceiling."""
    path = elbow(lambda u, v: (12, 24 - u, MID + v), lambda u, v: (0, -u, v), (1, 0, 0), LEVEL - MID)
    m.hollow(path, f.shell, f.bore, f.rim)


def drop(m, f):
    """From the +y side down to the floor."""
    path = elbow(lambda u, v: (12, 24 - u, MID - v), lambda u, v: (0, -u, -v), (1, 0, 0), MID)
    m.hollow(path, f.shell, f.bore, f.rim)


def stack(m, f):
    m.hollow(straight((12, 12, 0), (12, 12, LEVEL), (1, 0, 0), (0, 1, 0)), f.shell, f.bore, f.rim)


def boot(m, f):
    """A riser in a heavy flared boot on the floor slab. Lugs clamp its shoulder to the pipe."""
    z = high
    m.hollow(straight((12, 12, 2 * TALL), (12, 12, LEVEL), (1, 0, 0), (0, 1, 0)), f.shell, f.bore, f.rim)
    m.lathe([(z(2), 11.9), (z(3.6), 11.85), (z(5.4), 11.0), (z(10.8), 10.55)], f.boot, axis="z", sides=SIDES, caps=False, flow=1)
    m.lathe([(z(10.8), 10.55), (z(11.7), 9.9), (z(12.4), 8.4)], f.boot, axis="z", sides=SIDES, caps=False, flow=1)
    m.lathe([(z(12.4), 8.4), (z(12.5), 7.85), (z(14), 7.75), (z(14.4), R - 0.05)], f.collar, axis="z", sides=SIDES, caps=False, flow=1)
    for i in range(8):
        old = m.xf
        m.xf = Matrix.Rotation((i + 0.5) * TAU / 8, 4, "Z")
        m.box((7.2, -1.15, z(10.6)), (10.2, 1.15, z(12.9)), f.collar, 0.25, taper=lambda p: (p.x, p.y, p.z - (1.3 if p.x > 9 and p.z > z(12) else 0)))
        m.xf = old


# ----------------------------------------------------------------- finishes


def weld(n, c, amount):
    """A narrow dark line where two pieces meet."""
    return n.mix(n.math("MULTIPLY", n.ramp(n.attr(), 0.35, 1.0), amount), c, n.mix(1.0, c, (0.30, 0.30, 0.31), "MULTIPLY"))


def iron(n, c, r):
    """Brown-gray casting with soot, and scuffs down to bright metal."""
    soot = n.ramp(n.noise(0.16, 5, rough=0.62), 0.44, 0.64)
    c = n.mix(n.math("MULTIPLY", soot, 0.75), c, rgb(0x29282B))
    c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(0.55, 4), 0.52, 0.7), 0.5), c, rgb(0x5C514B))
    s = n.math("MULTIPLY", n.ramp(n.noise(0.23, 6, rough=0.7, distort=0.8), 0.65, 0.74), 0.7)
    c = n.mix(s, c, rgb(0xA6A8A2))
    pits = n.noise(1.6, 4)
    r = n.math("SUBTRACT", n.math("ADD", r, n.math("MULTIPLY", n.math("SUBTRACT", pits, 0.5), 0.3)), n.math("MULTIPLY", s, 0.2))
    return weld(n, c, 0.7), r, (pits, 0.12)


def enamel(n, c, r):
    """Teal paint with the paler mottling of the sprites."""
    c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(0.9, 5, rough=0.75), 0.46, 0.62), 0.4), c, rgb(0x65C3AA))
    c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(0.13, 4), 0.55, 0.75), 0.45), c, rgb(0x20806E))
    return weld(n, c, 0.6), r, (n.noise(0.8, 3), 0.05)


def brushed(n, c, r):
    fine = n.noise(1.4, 4, rough=0.7)
    c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(0.12, 4), 0.42, 0.68), 0.5), c, rgb(0x8A9296))
    c = n.mix(n.math("MULTIPLY", n.ramp(fine, 0.5, 0.75), 0.2), c, rgb(0xC7CBC7))
    return weld(n, c, 0.6), n.math("ADD", r, n.math("MULTIPLY", n.math("SUBTRACT", fine, 0.5), 0.2)), None


def scraped(n, c, r):
    """The boot has lost its paint in pale streaks."""
    c, r, h = iron(n, c, r)
    bare = n.ramp(n.noise(1.0, 6, n.scaled((0.30, 0.30, 0.09)), 0.72, 0.4), 0.50, 0.64)
    c = n.mix(n.math("MULTIPLY", bare, 0.55), c, n.mix(n.ramp(n.noise(0.8, 3), 0.4, 0.6), rgb(0x5C626A), rgb(0x969C9C)))
    return c, r, h


FINISHES = {
    # shell: slot, color, roughness, metal, pattern
    "iron": ("plate", 0x47413F, 0.66, 0.35, iron),
    "teal": ("paint", 0x38AA9A, 0.42, 0.05, enamel),
    "steel": ("plate", 0xB0B8B8, 0.36, 0.55, brushed),
    "fitting": ("plate", 0x8E9698, 0.4, 0.5, brushed),  # bends are duller than the lengths between them
}


def finish(name, kind):
    slot, color, rough, metal, pattern = FINISHES[kind]
    look = SimpleNamespace(shell=f"{name}.shell.{slot}", bore=f"{name}.bore.dark", rim=f"{name}.rim.trim", post=f"{name}.post.dark",
                           boot=f"{name}.boot.plate", collar=f"{name}.collar.plate")
    material(look.shell, color, rough, metal, custom=pattern, bevel=0)
    material(look.bore, 0x201F1F, 0.85, 0.1, vary=(0x3A3534, 0.3, 0.7), bevel=0)
    material(look.rim, 0x5C5E5E, 0.5, 0.5, bevel=0)
    material(look.post, 0x141416, 0.6, 0.3, bevel=0)
    material(look.boot, 0x332F2E, rough, metal, custom=scraped, bevel=0.2)
    material(look.collar, 0x2E2B2B, 0.65, 0.35, custom=iron, wear=(0x7C7E7A, 0.4), bevel=0.2)
    return look


def piece(name, kind, shape, size):
    def build():
        m = Pipe("pipe")
        shape(m, finish(name, "fitting" if kind == "steel" and shape is not run else kind))
        bake([m.object()], size, occlusion=4, margin=4)
    return build


GUESSES = ["sides away from the camera", "the joint line where two pieces meet"]
MODELS = {f"trunk-pipe-{kind}-{shape.__name__}": (piece(f"trunk-pipe-{kind}-{shape.__name__}", kind, shape, size), prop(tags.split(), *GUESSES)) for kind, shape, size, tags in (
    ("iron", run, 256, "19F90 19F91"),
    ("iron", turn, 256, "28F79"),
    ("iron", rise, 256, "28F85"),
    ("iron", boot, 512, "19F87"),
    ("iron", stack, 256, "19F88"),
    ("teal", turn, 256, "20F76 20F77 20F79"),
    ("teal", rise, 256, "20F82 20F85"),
    ("teal", drop, 256, "20F83 20F84"),
    ("steel", run, 256, "21F136 22F50"),
    ("steel", turn, 256, "22F48 23F160"),
    ("steel", rise, 256, "22F51"),
)}

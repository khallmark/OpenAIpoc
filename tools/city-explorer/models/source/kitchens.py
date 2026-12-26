"""The charcoal kitchen units of the public buildings: a fridge with a bowed white
door and a double oven, lit or cold.

Sprites 01F183 to 01F185, 02F78 to 02F79, 03F190, 04F151, 23F128 to 23F129, 26F87 to
26F89, 27F87 to 27F88, 50F63 and 50F66. The front is -y. An oven is a little wider
than a fridge, and both stay inside their tile."""

import household_parts
from household_parts import *

USES = household_parts.USES
CASE, WHITE = 0x333C34, 0xECECEA
HIGH = 28.7


def shell(m, look, w, front, back):
    """The case on a dark plinth, with a plain panel on its back."""
    case_ = look.new("case.paint", CASE, 0.5)
    dark = look.new("plinth.dark", 0x17181A, 0.7, bevel=0)
    mid, d = (front + back) / 2, (back - front) / 2
    with moved(m, (0, mid, 0)):
        m.box((0.8 - w, 0.8 - d, 0), (w - 0.8, d - 0.6, 1.3), dark, 0)
        case(m, case_, w, d, 1.1, HIGH, 1.1, 0.9)
    return case_, dark


def fridge():
    look = Home("kitchen-unit-fridge")
    w, front, back = 9.8, -6.6, 9.6
    m = Mesh("fridge")
    _, dark = shell(m, look, w, front, back)
    white = look.new("door.paint", WHITE, 0.3)
    # A dark gasket shows round the door, which bows out between its edges.
    # It is narrower than the case, whose rounded corners would let it show behind.
    m.box((1.0 - w, front - 0.5, 2.2), (w - 1.0, front + 0.1, HIGH - 1.0), dark, 0)
    bow = lambda x: front - 0.9 - 2.2 * (1 - (x / (w - 0.9)) ** 2)
    def ring(z, i):
        x = w - 0.9 - i
        return [(x, front - 0.4, z), (-x, front - 0.4, z), *[(-x + 2 * x * k / 8, bow(-x + 2 * x * k / 8) + i, z) for k in range(9)]]
    skin(m, [(ring(2.5, 0.5), white), (ring(2.75, 0.12), white), (ring(3.0, 0), white), (ring(HIGH - 1.5, 0), white),
             (ring(HIGH - 1.25, 0.12), white), (ring(HIGH - 1.1, 0.5), white)])
    # A chrome D-handle near the edge that opens, and the maker's badge.
    x = -6.6
    handle(m, look.chrome, (x, 13.0), (x, 19.0), bow(x) - 0.1, 1.5, 0.45, 6)
    m.box((4.2, bow(5.4) - 0.25, 24.6), (6.9, bow(5.4) + 0.4, 25.6), look.chrome, 0)
    # The condenser coil on the back.
    coil = look.new("coil.dark", 0x55585E, 0.6, 0.2, custom=bars(2, 1.9, 0, 0.5, 0x25272B))
    pane(m, coil, -7.4, 7.4, 5, 23, back + 0.04, back=True)
    finish(m.object())


def oven_door(m, frame, glass, x0, x1, z0, z1, y, window):
    """A slab with a broad chamfer and a window sunk into it."""
    a, b, c, d = window
    at = lambda box, i, out: [m.v((x, y - out, z)) for x, z in ((box[0] + i, box[2] + i), (box[1] - i, box[2] + i), (box[1] - i, box[3] - i), (box[0] + i, box[3] - i))]
    outer, inner = (x0, x1, z0, z1), (a, b, c, d)
    rings = [at(outer, 0, 0), at(outer, 0, 0.75), at(outer, 0.45, 1.2), at(inner, -0.35, 1.2), at(inner, 0, 0.95), at(inner, 0.15, 0.45)]
    for p, q in zip(rings, rings[1:]):
        m.grid([p, q], frame, wrap=True, smooth=False)
    m.f(at(inner, 0.15, 0.45), glass, False)


def oven(name, lit):
    def build():
        look = Home(name)
        w, front, back = 10.3, -6.9, 10.0
        m = Mesh("oven")
        _, dark = shell(m, look, w, front, back)
        white = look.new("door.paint", WHITE, 0.3)
        chrome = look.chrome
        # The glass of a working oven glows from the element behind it. The viewer
        # draws a glow called blink as a lamp, which also lights the room. It takes the
        # nearest palette color, so this is one: the dark red of the sprites, ink 166.
        glass = look.glow("blink-glass", 0x551C14, 0.8) if lit else look.new("glass.visor", 0x0B0C0E, 0.22, bevel=0)
        knob = look.new("knob.dark", 0x202224, 0.5)
        lamps = [look.new(f"{n}.paint", c, 0.3, bevel=0) for n, c in (("lamp-red", 0xD23A22), ("lamp-green", 0x38B48A), ("lamp-blue", 0x2F56D6))]
        for z0, z1, knobs in ((11.9, 27.3, 2), (2.3, 10.9, 1)):
            x0, x1 = 0.5 - w, 5.3
            sill = 3.6 if knobs == 2 else 2.9
            oven_door(m, white, glass, x0, x1, z0, z1, front, (x0 + 1.7, x1 - 1.7, z0 + sill, z1 - 1.6))
            # Two racks show through the glass.
            for k in (0.36, 0.68):
                z = lerp(z0 + sill, z1 - 1.6, k)
                m.box((x0 + 1.9, front - 0.62, z - 0.09), (x1 - 1.9, front - 0.5, z + 0.09), knob, 0)
            # A pull bar along the bottom of the door.
            handle(m, chrome, (x0 + 1.6, z0 + sill - 1.6), (x1 - 1.6, z0 + sill - 1.6), front - 1.2, 1.15, 0.36, 6)
            # The controls beside it: pilot lights over the knobs.
            p0, p1 = 6.0, w - 0.6
            m.box((p0, front - 0.7, z0 + 0.4), (p1, front + 0.1, z1 - 0.4), white, 0.2)
            mid = (p0 + p1) / 2
            for i, lamp in enumerate(lamps):
                m.box((mid - 0.45, front - 0.95, z1 - 2.1 - i * 1.15), (mid + 0.45, front - 0.6, z1 - 1.4 - i * 1.15), lamp, 0)
            for i in range(knobs):
                m.lathe([(front - 0.6, 1.0), (front - 0.95, 1.0), (front - 1.6, 0.7), (front - 1.7, 0)], knob, axis="y", at=(mid, 0, z0 + 2.0 + i * 3.2), sides=8, caps=False, flow=-1)
        finish(m.object())
    return build


MODELS = {
    "kitchen-unit-fridge": prop(fridge, "01F183 02F78 04F151 23F128 26F87 27F87 50F63", "back"),
    "kitchen-unit-oven": prop(oven("kitchen-unit-oven", True), "01F184 03F190 23F129 26F88", "back", "inside of the oven"),
    "kitchen-unit-oven-cold": prop(oven("kitchen-unit-oven-cold", False), "01F185 02F79 26F89 27F88 50F66", "back"),
}

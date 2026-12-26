"""Gilded wall sconces, alone or in front of a black hoop on a rod. The wall
keeps its own paint, with the light thrown past the shade and the rails that
run on into the next walls. The face of the wall is at x=0 and the room lies
toward +x; z=0 is the middle of the shade, or of the hoop. Everything beside
the middle is drawn for a left wall. A right wall mirrors the hoop, but only turns the
lone sconce, whose staves climb to the right on both."""

from desk_plinth_parts import *

USES = ["desk_plinth_parts.py"]

# Upright staves, stepped back from the middle: where each starts and ends across,
# how far it stands out, and its foot and tip as shares of the height.
STAVES = [(-1.0, 1.0, 2.9, -0.5, 0.5), (0.9, 2.1, 2.1, -0.43, 0.4), (2.0, 2.95, 1.3, -0.32, 0.27)]


def sconce(m, name, tall, at=(0, 0), lean=0, wide=2.95):
    """A shade of gilded staves on a dark foot, open to the light behind it. `lean` lifts
    the staves on the right, and lowers those on the left, by that share of the height."""
    def tone(n, c, r):
        # Paler toward the tip, where the lamp behind it warms the gilding.
        c = n.mix(n.ramp(n.attr(), 0.25, 1.0), c, rgb(0xE6C08C))
        return c, r, (n.noise(1.0, 4, n.scaled((3, 3, 0.35))), 0.06)

    gilt = material(f"{name}.shade.paint", 0xC08E58, 0.42, vary=(0xA87844, 0.5, 0.4),
                    grime=(0x6A4726, 0.6), wear=(0xF0D9AE, 0.5), custom=tone, bevel=0.12, grime_size=1.0).name
    foot = material(f"{name}.foot.dark", 0x2E2A27, 0.45, metal=0.3, bevel=0).name
    y, up = at
    for k, (lo, hi, out, base, tip) in enumerate(STAVES):
        for side in (1, -1) if k else (1,):
            a, b = sorted((side * lo, side * (wide if k == 2 else hi)))
            up = at[1] + (side * lean * tall if k else 0)
            first = len(m.verts)
            m.box((0, y + a, up + base * tall), (out, y + b, up + tip * tall), gilt, bevel=0.32)
            for i in range(first, len(m.verts)):
                m.masks[i] = (m.verts[i].z - at[1]) / tall + 0.5
    up = at[1]
    m.box((0, y - 1.25, up - 0.5 * tall - 0.9), (2.3, y + 1.25, up - 0.5 * tall + 0.15), foot, bevel=0.35)


def single():
    m = Mesh("sconce")
    sconce(m, "wall-relief-sconce", 10.4, lean=0.16, wide=3.6)
    bake([m.object()], 128, margin=3)


HOOP, WIDE, DEEP = 9.6, 1.15, 0.9
ROD, REACH = 3.9, 0.75
MIDDLE = 11.8  # Of the hoop, in the map's steps


def hooped():
    name = "wall-relief-hoop"
    iron = material(f"{name}.hoop.trim", 0x2B3032, 0.5, metal=0.25, vary=(0x1F2426, 0.7, 0.5),
                    wear=(0x5E6465, 0.3), bevel=0.12).name
    m = Mesh("hoop")
    # Half an oval in section, flat side to the wall.
    around, across = 56, 6
    rows = []
    for i in range(around):
        a = i * TAU / around
        row = []
        for k in range(across + 1):
            b = pi * k / across
            r = HOOP - WIDE * cos(b)
            row.append(m.v((DEEP * sin(b) ** 0.8, r * sin(a), r * cos(a))))
        rows.append(row)
    m.grid(rows + rows[:1], iron, flip=True)
    # The rod runs from the floor to just under the next storey, and stops at the
    # hoop on both sides.
    meet = math.sqrt(HOOP**2 - ROD**2)
    for lo, hi in ((z(2 - MIDDLE), -meet), (meet, z(19.95 - MIDDLE))):
        m.box((0, ROD - 0.75, lo), (REACH, ROD + 0.75, hi), iron, bevel=0.18)
    sconce(m, name, 12, (-5.3, z(14.85 - MIDDLE)))
    bake([m.object()], 128, margin=3)


GUESSES = ["sides away from the camera", "the back of the shade, which faces the wall"]
MODELS = {
    "wall-relief-sconce": prop(single, ["15L13", "15R13"], GUESSES),
    "wall-relief-hoop": prop(hooped, ["15L12", "15R12"], GUESSES),
}

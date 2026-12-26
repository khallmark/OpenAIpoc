"""The stadium scoreboard: a lamp display four tiles wide and two storeys high, hung on
eight wall sprites. It is one model that the maps cut at the tile edges. The eight
sections are closed boxes that touch, so a gap in the wall shows a solid end. A bar of
the lattice lies on each upright joint. The wall's face is at x=0 and the room toward
+x. Across the board, u runs from the left as the room sees it; heights are map steps."""

from desk_plinth_parts import *

USES = ["desk_plinth_parts.py"]

TILE, STEPS = 24, 20
CELL, ROW, BAR = 4, 2.5, 0.4  # a well of 2 x 2 lamps, and half the bar between two wells
FACE, LAMP, FRONT = 1.55, 1.85, 1.95  # how far the panel, the lamps and the lattice stand out
LINES = (26.75, 4.75)  # the foot of each line of text
TOP = 39.98  # The next storey starts at 40.
# The ends of a section lie just inside its tile. In one plane with the next they would
# flicker where that wall is gone. The fronts still meet.
INSET = 0.01
# The sections stand apart while they are baked, or the joints would come out black.
# Both shifts keep the 2 x 1.25 pattern of the lamps in step.
APART, LIFT = 8, 5.5

FONT = {
    "X": ("XX...XX", "XX...XX", ".XX.XX.", ".XXXXX.", "..XXX..", "..XXX..", ".XXXXX.", ".XX.XX.", "XX...XX", "XX...XX"),
    "-": ("....", "....", "....", "....", "XXXX", "XXXX", "....", "....", "....", "...."),
    "C": (".XXXX.", "XXXXXX", "XX..XX", "XX....", "XX....", "XX....", "XX....", "XX..XX", "XXXXXX", ".XXXX."),
    "O": (".XXXX.", "XXXXXX", "XX..XX", "XX..XX", "XX..XX", "XX..XX", "XX..XX", "XX..XX", "XXXXXX", ".XXXX."),
    "M": ("XX....XX", "XXX..XXX", "XXXXXXXX", "XXXXXXXX", "XX.XX.XX", "XX.XX.XX", "XX....XX", "XX....XX", "XX....XX", "XX....XX"),
    "1": ("..XX..", ".XXX..", "XXXX..", "..XX..", "..XX..", "..XX..", "..XX..", "..XX..", "XXXXXX", "XXXXXX"),
    "A": ("..XXX..", ".XXXXX.", "XX...XX", "XX...XX", "XX...XX", "XXXXXXX", "XXXXXXX", "XX...XX", "XX...XX", "XX...XX"),
    "L": ("XX...", "XX...", "XX...", "XX...", "XX...", "XX...", "XX...", "XX...", "XXXXX", "XXXXX"),
    "I": ("XXXX", ".XX.", ".XX.", ".XX.", ".XX.", ".XX.", ".XX.", ".XX.", ".XX.", "XXXX"),
    "E": ("XXXXXX", "XXXXXX", "XX....", "XX....", "XXXXX.", "XXXXX.", "XX....", "XX....", "XXXXXX", "XXXXXX"),
    "N": ("XX...XX", "XXX..XX", "XXX..XX", "XXXX.XX", "XX.X.XX", "XX.X.XX", "XX.XXXX", "XX..XXX", "XX..XXX", "XX...XX"),
}
FONT["0"] = FONT["O"]


def lit(name, score):
    """The lamps that are on in one line, as (column, row) from the top left of 48 x 10."""
    out, at = set(), 1
    for letter, start in [*((c, None) for c in name), (score, 40)]:
        at = start or at
        out |= {(at + i, j) for j, row in enumerate(FONT[letter]) for i, c in enumerate(row) if c == "X"}
        at += len(FONT[letter][0]) + 1
    return out


TEXT = (lit("X-COM", "1"), lit("ALIEN", "0"))


def lamps(n, color, rough):
    """The lamps that are off: four dark lenses on the floor of each well."""
    x, y, h = n.new("SeparateXYZ", {0: n.pos}).outputs
    ups = n.math("DIVIDE", n.math("SUBTRACT", h, z(LINES[1])), z(ROW / 2))
    near = [n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", v), 0.5)) for v in (n.math("DIVIDE", y, 2), ups)]
    dome = n.math("SUBTRACT", 1, n.ramp(n.math("MAXIMUM", *near), 0.24, 0.4))
    return n.mix(dome, color, rgb(0x070F09)), n.math("SUBTRACT", rough, n.math("MULTIPLY", dome, 0.3)), (dome, 0.25)


def section(m, lens, k, storey, case, grid, floor, light):
    """One tile. k counts tiles from the left, and storey 0 is the lower one."""
    shift = Vector((0, k * APART, storey * z(LIFT)))
    v = lambda x, u, h: Vector((x, u, z(h))) + shift
    quad = lambda mesh, points, mat: face(mesh, [v(*p) for p in points], mat)
    # Wound so that +x is outside for a rectangle given as (u0, u1, h0, h1).
    flat = lambda mesh, x, u0, u1, h0, h1, mat: quad(mesh, [(x, u0, h0), (x, u1, h0), (x, u1, h1), (x, u0, h1)], mat)

    def slope(mesh, x0, a, x1, b, mat):
        """The four sides from rectangle a at x0 to rectangle b at x1."""
        ring = lambda x, r: [(x, r[0], r[2]), (x, r[1], r[2]), (x, r[1], r[3]), (x, r[0], r[3])]
        p, q = ring(x0, a), ring(x1, b)
        for i in range(4):
            j = (i + 1) % 4
            quad(mesh, [p[i], p[j], q[j], q[i]], mat)

    u0, u1 = k * TILE, (k + 1) * TILE
    h0, h1 = storey * STEPS, min((storey + 1) * STEPS, TOP)
    low = LINES[1 - storey]
    high = low + 5 * ROW
    bar = BAR / RISE
    a, b = low - bar, high + bar
    # The panel above and below the lattice, and the four ends of the box. The top
    # of the board is bare metal, like the top of the wall.
    flat(m, FACE, u0, u1, h0, a, case)
    flat(m, FACE, u0, u1, b, h1, case)
    for h, up in ((h0 + INSET * storey, False), (h1 - INSET * (1 - storey), True)):
        p = [(0, u0, h), (FACE, u0, h), (FACE, u1, h), (0, u1, h)]
        quad(m, p if up else p[::-1], grid if up and storey else case)
    for u, right in ((u0 + INSET * (k > 0), False), (u1 - INSET * (k < 3), True)):
        p = [(0, u, h0), (FACE, u, h0), (FACE, u, a), (FRONT, u, a), (FRONT, u, b), (FACE, u, b), (FACE, u, h1), (0, u, h1)]
        for part in ((0, 1, 6, 7), (2, 3, 4, 5)):
            q = [p[i] for i in part]
            quad(m, q[::-1] if right else q, case)
    # The lattice, a sheet with a well for each cell.
    quad(m, [(FACE, u0, a), (FACE, u1, a), (FRONT, u1, a), (FRONT, u0, a)], grid)
    quad(m, [(FRONT, u0, b), (FRONT, u1, b), (FACE, u1, b), (FACE, u0, b)], grid)
    us = [u0] + [e for i in range(6) for e in (u0 + CELL * i + BAR, u0 + CELL * (i + 1) - BAR)] + [u1]
    hs = [a] + [e for j in range(5) for e in (low + ROW * j + bar, low + ROW * (j + 1) - bar)] + [b]
    for i in range(0, 13, 2):
        flat(m, FRONT, us[i], us[i + 1], a, b, grid)
    for i in range(1, 12, 2):
        for j in range(0, 11, 2):
            flat(m, FRONT, us[i], us[i + 1], hs[j], hs[j + 1], grid)
        for j in range(1, 10, 2):
            rim = (us[i], us[i + 1], hs[j], hs[j + 1])
            foot = (rim[0] + 0.1, rim[1] - 0.1, rim[2] + 0.1 / RISE, rim[3] - 0.1 / RISE)
            slope(m, FRONT, rim, FACE, foot, case)
            flat(m, FACE, *foot, floor)
    # The lamps that are on stand in their wells.
    for i, j in TEXT[1 - storey]:
        if not k * 12 <= i < (k + 1) * 12:
            continue
        # Two lamps share a well, so each keeps to its half.
        c = 2 * i + (1.25 if i % 2 == 0 else 0.75)
        h = high - ROW / 2 * j - (1.25 if j % 2 == 0 else 0.75) * ROW / 4
        ring = lambda r: (c - r, c + r, h - r / RISE, h + r / RISE)
        slope(lens, FACE, ring(0.74), LAMP, ring(0.62), light)
        flat(lens, LAMP, *ring(0.62), light)


def scoreboard():
    case = material("wall-scoreboard.case.dark", 0x0A0B0B, 0.6, bevel=0).name
    grid = material("wall-scoreboard.lattice.plate", 0x515555, 0.5, 0.2, bevel=0).name
    floor = material("wall-scoreboard.lamp.dark", 0x060807, 0.55, bevel=0, custom=lamps).name
    light = material("wall-scoreboard.lit.glow", 0x18CF18, glow=0.75).name
    board, lens = Mesh("board"), Mesh("lamps")
    # The middle of the board's foot is the origin. Left is the map's +y, which is
    # Blender's -Y, so u runs along +Y.
    for m in (board, lens):
        m.xf = Matrix.Translation((0, -2 * TILE, 0))
    for storey in (0, 1):
        for k in range(4):
            section(board, lens, k, storey, case, grid, floor, light)
    parts = [board.object(), lens.object()]
    bake(parts[:1], 1024, margin=3)
    publish(bpy.data.materials[light], PAINT[light], {})
    for ob in parts:
        for v in ob.data.vertices:
            k = min(3, int((v.co.y + 2 * TILE + 0.001) // (TILE + APART)))
            upper = v.co.z > z(STEPS + LIFT) - 0.001
            v.co -= Vector((0, k * APART, z(LIFT) if upper else 0))


MODELS = {
    "wall-scoreboard": prop(scoreboard, [f"10L{n}" for n in range(82, 90)],
                            ["depth of the case, the lattice and the lamps", "ends, underside and joints"]),
}

"""The free-standing racks of the police armory: pistols in two holster strips,
and breathing sets on an open stand. The maps keep them among the walls. Each
fills its tile from end to end, so a row of them meets. x=0 is the tile's edge,
the front looks toward +x, and heights are the map's steps with the floor at 2.
The maps mirror them for the other walls."""

from desk_plinth_parts import *

USES = ["desk_plinth_parts.py"]
END = 12.0


def h(steps):
    return z(steps - 2)


def steel(name, color, edge):
    """Blue enamel, worn pale along the edges, with darker clouds."""
    return material(name, color, 0.5, 0.0, vary=(0x2C68AC, 0.35, 0.6), wear=(edge, 0.85), grime=(0x1C4066, 0.4), bevel=0.16).name


def foot(m, side, reach, top, wide, mat, inset=0.0):
    """A brace from the end of the rack out to the floor in front."""
    a, b = sorted((side * (END - inset), side * (END - inset - wide)))
    m.prism([(1.6, h(2)), (reach, h(2)), (reach, h(2.5)), (3.0, h(top)), (1.6, h(top))], a, b, mat, axis="y", bevel=0.15)


def pistols():
    p = "pistol-rack"
    blue = steel(f"{p}.panel.paint", 0x5596BE, 0xB4D4F4)
    rail = material(f"{p}.rail.trim", 0xC4DAF2, 0.4, 0.1, wear=(0xFFFFFF, 0.6), grime=(0x5C7FA6, 0.4), bevel=0.14).name
    wood = material(f"{p}.holsters.paint", 0xB0866A, 0.6, vary=(0x8A6248, 0.6, 0.6), wear=(0xD0A888, 0.6), grime=(0x5A3E2C, 0.55), bevel=0.16).name
    feet = material(f"{p}.feet.paint", 0xC49C74, 0.6, vary=(0x8F6A4C, 0.5, 0.5), wear=(0xE7DDB0, 0.9), grime=(0x5A4230, 0.4), bevel=0.2).name
    gun = material(f"{p}.pistols.dark", 0x26282C, 0.4, 0.5, wear=(0x8FA3B8, 0.7), bevel=0.06).name
    plate = material(f"{p}.grips.claw", 0xA89C88, 0.5, grime=(0x5A5048, 0.4), bevel=0).name
    slot = material(f"{p}.slot.dark", 0x3A3A3C, 0.8, bevel=0).name

    m = Mesh("rack")
    m.box((0.9, -END, h(2)), (2.3, END, h(17.9)), blue, 0.12)
    m.box((0.5, -END, h(17.7)), (2.9, END, h(18.6)), rail, 0.18)
    for y in (-8, 0, 8):  # ribs on the back
        m.box((0.3, y - 0.6, h(2.4)), (1.0, y + 0.6, h(17.7)), blue, 0.1)
    for side in (-1, 1):
        m.box((2.2, side * 11.35 - 0.65, h(2)), (2.75, side * 11.35 + 0.65, h(17.7)), blue, 0.12)
        foot(m, side, 8.8, 6.4, 1.7, feet, 1.2)
    for low, line in ((11.0, 16.6), (4.2, 3.2)):
        m.box((2.25, -9.6, h(line)), (2.45, 9.6, h(line + 0.45)), slot, 0.03)
        # The strip leans out a little, with a pocket for each pistol.
        m.prism([(2.2, h(low)), (3.5, h(low)), (4.2, h(low + 3.5)), (2.2, h(low + 3.5))], -10.7, 10.7, wood, axis="y", bevel=0.14)
        for i in range(5):
            y = (i - 2) * 4.3
            m.box((3.4, y - 0.95, h(low + 0.35)), (4.75, y + 0.95, h(low + 2.5)), wood, 0.18)
            # The slide stands in the pocket, muzzle down, and the grip lies to the side.
            m.box((3.55, y - 0.3, h(low + 1.6)), (4.65, y + 0.8, h(low + 4.9)), gun, 0.12)
            grip = [(y, h(low + 4.8)), (y, h(low + 3.7)), (y - 2.3, h(low + 4.0)), (y - 2.5, h(low + 5.0))]
            m.prism(grip, 3.65, 4.55, gun, bevel=0.12)
            m.prism([(lerp(y - 1.35, q, 0.62), lerp(h(low + 4.4), r, 0.55)) for q, r in grip], 4.5, 4.66, plate, bevel=0.03)
            m.prism([(y, h(low + 3.75)), (y, h(low + 2.85)), (y - 1.15, h(low + 3.1)), (y - 1.15, h(low + 3.85))], 3.95, 4.25, gun, bevel=0.04)
    bake([m.object()], 512, margin=4)


def breathing():
    p = "breathing-set-rack"
    blue = steel(f"{p}.frame.paint", 0x5596C0, 0xF0F6FC)
    rim = material(f"{p}.rim.trim", 0xC4DAF2, 0.4, 0.1, wear=(0xFFFFFF, 0.6), grime=(0x5C7FA6, 0.4), bevel=0.12).name
    tank = material(f"{p}.tank.plate", 0xA4B8D2, 0.34, 0.2, wear=(0xD8E8FC, 0.5), grime=(0x44566A, 0.45), bevel=0.08).name
    collar = material(f"{p}.collar.paint", 0xEFBE30, 0.45, grime=(0x9A5C20, 0.6), bevel=0.05).name
    white = material(f"{p}.shoulder.claw", 0xE4E4E0, 0.4, grime=(0x8A8E94, 0.4), bevel=0.06).name
    hose = material(f"{p}.hose.grip", 0x17171A, 0.6, bevel=0).name
    strap = material(f"{p}.harness.suit", 0x2C1C16, 0.85, vary=(0x141012, 0.8, 0.8), wear=(0x63422A, 0.6), bevel=0.1).name
    clip = material(f"{p}.clips.claw", 0xCC2418, 0.4, bevel=0.05).name

    m = Mesh("rack")
    # Two posts, three rails, and a head plate cut in a wave.
    for side in (-1, 1):
        m.box((0.7, side * 11.1 - 0.9, h(2)), (2.5, side * 11.1 + 0.9, h(17.0)), blue, 0.16)
        foot(m, side, 6.6, 7.0, 1.5, blue)
    wave = [(-END, 19.5), (-9.5, 19.75), (-6.0, 19.2), (-2.0, 18.4), (2.0, 18.4), (6.0, 19.2), (9.5, 19.75), (END, 19.5)]
    m.prism([(-END, h(16.0))] + [(y, h(s)) for y, s in wave] + [(END, h(16.0))], 0.9, 2.3, blue, bevel=0.16)
    m.prism([(y, h(s - 0.35)) for y, s in wave] + [(y, h(s + 0.1)) for y, s in wave[::-1]], 0.6, 2.6, rim, bevel=0.1)
    for low in (2.0, 9.2):
        m.box((0.8, -10.4, h(low)), (6.6, 10.4, h(low + 0.6)), blue, 0.14)
        m.box((6.2, -10.4, h(low + 0.3)), (6.7, 10.4, h(low + 1.1)), blue, 0.12)
        for y in (-3.1, 7.9):
            at, up = (3.75, y, 0), low + 0.6
            r = 2.35
            m.lathe([(h(up), r - 0.25, tank), (h(up) + 0.3, r, tank), (h(up + 3.3), r, tank), (h(up + 3.3), r + 0.18, collar), (h(up + 4.1), r + 0.18, collar),
                     (h(up + 4.1), r - 0.05, white), (h(up + 4.7), r - 0.25, white), (h(up + 5.2), 1.3, white), (h(up + 5.35), 0.7, white)], tank, axis="z", at=at, sides=16)
            # The hose loops over the shoulder from the valve to the harness.
            m.tube([(3.75 + 0.5 * sin(a), y + 0.3 - 1.75 * cos(a), h(up + 4.75) + 2.0 * sin(a)) for a in (i * pi / 7 for i in range(8))], 0.42, hose, sides=6)
            # The harness hangs beside the bottle, on the side that the sprites show.
            m.box((1.8, y - 5.1, h(up)), (3.9, y - 2.5, h(up + 5.0)), strap, 0.35)
            m.box((3.7, y - 4.7, h(up + 0.2)), (4.4, y - 3.3, h(up + 4.6)), hose, 0.2)
            m.box((3.4, y - 5.2, h(up + 4.3)), (4.8, y - 2.7, h(up + 4.95)), clip, 0.12)
            m.box((3.8, y - 3.4, h(up + 0.9)), (4.8, y - 2.4, h(up + 1.9)), clip, 0.12)
    bake([m.object()], 512, margin=4)


GUESSES = ["the back of the rack", "what the shapes on it are: the sprites give a few pixels to each"]
MODELS = {
    "pistol-rack": prop(pistols, ["02L46", "02R46"], GUESSES),
    "breathing-set-rack": prop(breathing, ["02L47", "02R47"], GUESSES),
}

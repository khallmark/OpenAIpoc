"""Chairs, armchairs and one footstool."""

from chair_parts import *

USES = ["chair_parts.py"]
OPEN = (False, False)


def ladder(k):
    """A very tall ladder-back with a rush seat."""
    w, d, seat = 3, 3, 7
    for s in SIDES:
        k.stick([(s * w, d, 0), (s * w, d, seat)], 1, 1, "wood")
        k.stick([(s * w, -d, 0), (s * w, -d, 19.7)], 1, 1, "wood")
        k.turned([(0.5, 19.7), (0.62, 19.95), (0.4, 20.2), (0, 20.25)], "wood", 5, (s * w, -d), (False, False))
        for z in (2, 4.2):
            k.stick([(s * w, -d, z), (s * w, d, z)], 0.5, 0.5, "slat", OPEN)
    for y, z in ((d, 2.6), (-d, 3.2)):
        k.stick([(-w, y, z), (w, y, z)], 0.5, 0.5, "slat", OPEN)
    # Eight slats bow back between the posts.
    for i in range(8):
        z = 9 + i * 1.42
        k.stick([(x, -d - bow, z) for x, bow in ((-w, 0), (-1.4, 0.55), (1.4, 0.55), (w, 0))], 0.4, 0.64 * TALL, "slat", OPEN)
    # Rush wrapped round four rails meets along the diagonals: each panel is
    # wound the other way to its neighbours.
    rim = oval(16, w + 0.55, d + 0.55, 0.2)
    rings = [(0.9, seat - 0.65), (1, seat - 0.45), (1, seat - 0.1), (0.9, seat + 0.15), (0, seat - 0.05)]
    k.pad(rim, rings, lambda band, i: "rush" if band == 3 and (i + 2 >> 2) % 2 else "weave")


def lattice(k):
    """A wooden armchair with a tall lattice back and a pale cushion."""
    w, d, seat, arm, top = 4.2, 4.2, 3.7, 6.2, 12.3
    lean = lambda z: -d - max(0, z - seat) * 0.08
    for s in SIDES:
        x = s * w
        k.stick([(x, d, 0), (x, d, arm)], 0.95, 0.95, "wood", (True, False))
        k.stick([(x, -d, 0), (x, -d, seat), (x, lean(top), top)], 0.95, 0.95, "dark", (True, False))
        # The arm dips a little toward the back.
        k.stick([(x, lean(arm), arm - 0.5), (x, 0, arm - 0.1), (x, d + 0.7, arm + 0.15)], 1.1, 0.6, "wood")
        k.stick([(x, -d, seat - 0.9), (x, d, seat - 0.9)], 0.6, 1.3, "wood", OPEN)
        k.stick([(x * 0.34, lean(seat), seat), (x * 0.34, lean(top), top)], 0.7, 0.45, "dark", OPEN)
    for y in (-d, d):
        k.stick([(-w, y, seat - 0.9), (w, y, seat - 0.9)], 0.6, 1.3, "wood", OPEN)
    k.stick([(-w - 0.5, lean(top), top), (w + 0.5, lean(top), top)], 0.8, 0.9, "dark")
    for z in (5.4, 7, 8.6, 10.2):
        k.stick([(-w, lean(z), z), (w, lean(z), z)], 0.4, 0.6, "wood", OPEN)
    k.pad(oval(20, w - 0.1, d - 0.1, 0.3), [(0.95, seat - 0.4), (1, seat), (0.98, seat + 0.4), (0.88, seat + 0.7), (0.6, seat + 0.85)], "pad", (0, 0.2))


def bar_armchair(k):
    """A blue wooden armchair with a high seat and yellow cushions."""
    w, d, seat, arm, top = 4.5, 4.2, 6.3, 9.2, 11.8
    for s in SIDES:
        x = s * w
        k.stick([(x, d, 0), (x, d, arm)], 0.85, 0.85, "frame", (True, False))
        k.stick([(x, -d, 0), (x, -d, top)], 0.85, 0.85, "frame")
        k.stick([(x, -d, arm), (x, d + 1, arm)], 1, 0.6, "frame")
        for z in (2.6, seat - 0.35):
            k.stick([(x, -d, z), (x, d, z)], 0.55, 0.6, "frame", OPEN)
    for y in (-d, d):
        for z in (1.8, seat - 0.35):
            k.stick([(-w, y, z), (w, y, z)], 0.55, 0.6, "frame", OPEN)
    for z in (7.9, top - 0.4):
        k.stick([(-w, -d, z), (w, -d, z)], 0.55, 0.7, "frame", OPEN)
    k.pad(oval(16, w - 0.3, d - 0.2, 0.25), [(0.97, seat - 0.25), (1, seat + 0.15), (0.97, seat + 0.5), (0.82, seat + 0.72)], "pad")
    # The back cushion fills the frame between its rails.
    rim = oval(16, w - 0.35, 1.75, 0.3)
    k.skin([[(x * s, y - d, z * s + 9.65) for x, z in rim] for s, y in ((0.85, -0.55), (1, -0.2), (1, 0.35), (0.82, 0.75))], "pad")


def wire_bar(k):
    """A high round seat on four thin rods. The back pair carry a curved rest."""
    w, d, seat, top = 2.8, 2.8, 9.2, 13.9
    for s in SIDES:
        k.tube([(s * w, d, 0), (s * w, d, seat - 0.5)], 0.36, "rod", 4, (True, False))
        k.tube([(s * w, -d, 0), (s * w, -d, top - 0.8)], 0.36, "rod", 4, (True, False))
    k.turned([(3.9, seat - 0.6), (4.25, seat - 0.35), (4.25, seat - 0.1), (3.9, seat + 0.12), (0, seat + 0.2)], "pad", 14)
    # The rest curves round the sitter, outside the rods.
    rings = []
    for t in (-1, -0.7, -0.35, 0, 0.35, 0.7, 1):
        x, y, h = t * 3.9, -d - 0.1 - 1.1 * (1 - t * t), 0.75 if abs(t) == 1 else 1.05
        section = ((-0.42, -h * 0.7), (0.42, -h * 0.7), (0.45, 0), (0.36, h * 0.8), (0, h), (-0.36, h * 0.8), (-0.45, 0))
        rings.append([(x, y + u, top - 1 + z) for u, z in section])
    k.skin(rings, "pad")


def z_chair(k):
    """A moulded seat and back on one chrome tube bent like a Z."""
    # The foot is under the back of the seat; the tube leans forward to the
    # front edge, returns beneath the seat and climbs behind the back pad.
    k.tube([(0, y, z) for y, z in ((-0.4, 0.45), (0.6, 0.7), (7, 4.4), (7.7, 4.95), (7.2, 5.35), (-1, 5.6), (-1.8, 6), (-2.1, 6.8), (-2.5, 11.4))],
           0.55, "chrome", 5)
    k.pad(oval(12, 1.6, 2.3, 0.6), [(0.75, 0), (1, 0.12), (1, 0.3), (0.6, 0.62), (0, 0.68)], "chrome", (0, -0.4))
    # Both pads are dished and roll over at the rim.
    rings = [(0, -0.3), (0.9, -0.3), (1, 0), (0.93, 0.3), (0.5, 0.26), (0, 0.24)]
    seat = lambda x, y, h: (x, y + 4.6, 5.95 + h + 0.02 * x * x - 0.012 * y * (-y if y < 0 else 2 * y))
    back = lambda x, z, h: (x, -2 - 0.12 * z + 0.04 * x * x + h * 1.3, z + 11)
    for rim, bend in ((oval(18, 5, 4.9, 0.55), seat), (oval(18, 4.9, 2.05, 0.5), back)):
        k.skin([[bend(a * s, b * s, h) for a, b in rim] for s, h in rings], "pad")


def directors(k):
    """A folding film director's chair: crossed legs, level arms and canvas."""
    w, d, seat, arm, top = 6, 5.6, 6.2, 10.4, 16.3
    # Legs cross in front and behind, one ahead of the other.
    for y in (-d, d):
        for s in SIDES:
            k.stick([(-s * w, y + s * 0.35, 0.4), (s * w, y + s * 0.35, seat)], 0.6, 1, "wood", OPEN)
    for s in SIDES:
        x = s * w
        for z in (0.35, seat):
            k.stick([(x, -d - 0.8, z), (x, d + 0.8, z)], 1, 0.9, "wood")
        k.stick([(x, d - 0.3, seat), (x, d - 0.3, arm)], 0.6, 0.9, "post", OPEN)
        k.stick([(x, -d, seat), (x, -d - 0.3, top)], 0.7, 1, "wood", (False, True))
        k.stick([(x, -d - 0.2, arm), (x, d + 1.6, arm)], 1.5, 0.65, "wood")
        # Canvas wraps each back post.
        k.stick([(x, -d - 0.25, top - 4), (x, -d - 0.25, top - 0.3)], 1.24, 1.4, "canvas")
    # Slung cloth sags between its two rails.
    across = [(t * w, 1 - t * t) for t in (-1, -0.6, -0.2, 0.2, 0.6, 1)]
    rest = ((0, top - 4), (0.35, top - 4), (0.35, top - 0.3), (0, top - 0.3))
    k.skin([[(x, y, seat + 0.35 - sag * 0.7 + z) for y, z in ((-d + 0.2, 0), (d - 0.2, 0), (d - 0.2, -0.2), (-d + 0.2, -0.2))] for x, sag in across], "canvas", False, OPEN)
    k.skin([[(x, -d - 0.4 - sag * 0.7 + y, z) for y, z in rest] for x, sag in across], "canvas", False, OPEN)


def footstool(k):
    """A low arched seat in charcoal leather with a silver edge round both
    sides. The front stands on the floor and the back floats over a rail."""
    w = 5.9
    arch = [(6, 4), (5.9, 5.4), (5.2, 6.6), (3.8, 7.3), (1.6, 7.6), (-1.2, 7.6), (-4, 7.4), (-6.8, 7.1)]
    # The upholstery sits inside the silver edge; channels cross the front.
    skin = [(5.35, 0), (5.35, 1.3), (4.95, 1.55), (5.35, 1.8), (5.35, 3.1), (4.95, 3.35), (5.35, 3.6), (5.3, 4.9), (4.6, 6.05), (3.4, 6.7), (1.5, 7),
            (-1.2, 7), (-3.9, 6.8), (-6.4, 6.6), (-5.6, 6), (-3.2, 4.4), (-0.4, 2.6), (1.6, 0.9), (2.2, 0)]
    k.skin([[(x, y, z) for y, z in skin] for x in (-w, w)], lambda band, i: "side" if i < 0 else "hide",
           lambda band, i: 6 <= i <= 12 or 14 <= i <= 17)
    for s in SIDES:
        k.tube([(s * w, y, z) for y, z in ((-2.6, 0.35), (5.4, 0.35), (6, 1), *arch)], [0.5, 0.6, 0.75, *[0.8] * 7, 0.6], "edge", 4)


WOOD = "paint"
CHROME = ("trim", "chrome", 0xB6B6B6)

MODELS = {
    "tall-ladder-chair": model("tall-ladder-chair", ladder, {
        "wood": (WOOD, "wood", 0x966949), "slat": (WOOD, "wood", 0x9A5D2C), "rush": ("suit", "fabric", 0x924134), "weave": ("suit", "fabric", 0xBA6128)},
        "06F18 06F19", ["underside"], 0.88),
    "lattice-armchair": model("lattice-armchair", lattice, {
        "wood": (WOOD, "wood", 0x866138), "dark": (WOOD, "wood", 0x283030), "pad": ("suit", "fabric", 0x828E82)}, "15F160 15F161", ["back", "underside"]),
    "blue-bar-armchair": model("blue-bar-armchair", bar_armchair, {
        "frame": ("paint", "paint", 0x305D92), "pad": ("suit", "fabric", 0xCBAA2C)}, "12F121 12F122", ["back", "underside"]),
    "wire-bar-chair": model("wire-bar-chair", wire_bar, {
        "pad": ("paint", "plastic", 0x38AA9A), "rod": ("dark", "steel", 0x283030)}, "15F35 15F37 15F38 15F39", ["underside"]),
    "cantilever-z-chair": model("cantilever-z-chair", z_chair, {
        "pad": ("paint", "plastic", 0xBE8651), "chrome": CHROME}, "08F122 08F123 08F124", ["underside"]),
    "cantilever-z-chair-small": model("cantilever-z-chair-small", z_chair, {
        "pad": ("paint", "plastic", 0xBB894D), "chrome": ("trim", "chrome", 0xB3B3B2)}, "35F19 35F20", ["underside"], 0.9),
    "directors-chair": model("directors-chair", directors, {
        "wood": (WOOD, "wood", 0x967159), "post": (WOOD, "wood", 0x654934), "canvas": ("suit", "fabric", 0x041CBA)}, "50F234", ["back", "underside"]),
    "arched-footstool": model("arched-footstool", footstool, {
        "hide": ("suit", "leather", 0x494949), "side": ("suit", "leather", 0x303034), "edge": ("trim", "chrome", 0xBEBEBE)}, "07F56 07F57", ["back", "underside", "purpose"]),
}

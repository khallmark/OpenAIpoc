"""Lamps that throw their light up a wall: the small cup light of the vault doors
and the wide half bowls. The wall keeps its own paint. The mount's face is at x=0
and the room lies toward +x. z=0 is the middle of the cup light's backplate and
the rim of a bowl."""

from desk_plinth_parts import *

USES = ["desk_plinth_parts.py"]


def lit(name, colors):
    """Materials that only shine. They have no picture, so no bake finishes them."""
    for part, color in colors.items():
        slot = material(f"{name}.{part}.glow", color, 0.3, glow=1).name
        publish(bpy.data.materials[slot], PAINT[slot], {})


def vault_light():
    name = "vault-door-light"
    out = 2.15  # How far the cup stands from the wall
    steel = material(f"{name}.cup.plate", 0xB9BEC0, 0.36, 0.55, vary=(0x8E9698, 1.4, 0.5), grime=(0x4A4C4C, 0.5)).name
    base = material(f"{name}.mount.plate", 0x5C6365, 0.5, 0.4, vary=(0x4A5052, 1.1, 0.5), wear=(0x8E9698, 0.4)).name
    dark = material(f"{name}.foot.dark", 0x2B2A28, 0.5).name
    m = Mesh("mount")
    # The plate covers the painted lamp, which would show from the side.
    m.lathe([(0, 2.8), (0.2, 2.8), (0.2, 2.8), (0.4, 2.5), (0.4, 2.5), (0.4, 0)], base, axis="x", sides=20, caps=False, squash=(1.28, 1))
    m.tube([(0.3, 0, -0.7), (1.2, 0, -0.8)], 0.5, base, sides=8)
    # An egg cup, open at the top so that its lip stands clear of the bulb.
    m.lathe([(-2.2, 0.0), (-2.2, 0.55), (-1.75, 0.75), (-1.35, 1.3), (-0.5, 1.95), (0.5, 2.1), (0.5, 2.1), (0.62, 1.85), (0.62, 1.85), (0.1, 1.4), (0.1, 0)],
            steel, axis="z", at=(out, 0, 0), sides=16, caps=False, flow=1)
    m.lathe([(-2.65, 0), (-2.65, 0.4), (-2.2, 0.62), (-2.2, 0)], dark, axis="z", at=(out, 0, 0), sides=10, caps=False, flow=1)
    bake([m.object()], 128, margin=4)
    lit(name, {"bulb": 0xEDC22E, "tip": 0xF8EA8E})
    g = Mesh("bulb")
    g.lathe([(0.1, 1.2), (0.9, 1.35), (1.6, 1.25), (2.2, 0.85)], f"{name}.bulb.glow", axis="z", at=(out, 0, 0), sides=14, caps=False)
    g.lathe([(2.2, 0.85), (2.55, 0.45), (2.65, 0)], f"{name}.tip.glow", axis="z", at=(out, 0, 0), sides=14, caps=False, flow=1)
    g.object()


def bowl(name, shell, lip, lining, colors, half, reach, depth, straps=None):
    """Half a dish against the wall, `half` wide to each side and `reach` deep."""
    def build():
        out = material(f"{name}.bowl.paint", shell[0], 0.42, vary=(shell[1], 0.5, 0.6), grime=(shell[2], 0.4), bevel=0.1).name
        rim = material(f"{name}.rim.trim", lip, 0.4, 0.2, bevel=0).name
        inside = material(f"{name}.lining.paint", lining[0], 0.5, vary=(lining[1], 0.7, 0.7), bevel=0).name
        sides = 20

        def ring(r, h):
            return [(reach * r * cos(a), half * r * sin(a), h) for a in ((k / sides - 0.5) * pi for k in range(sides + 1))]

        def shells(m, profile, mats):
            for (a, b), mat in zip(zip(profile, profile[1:]), mats):
                m.grid([[m.v(p) for p in ring(*a)], [m.v(p) for p in ring(*b)]], mat, flip=False)

        m = Mesh("bowl")
        # The belly in one smooth sheet, then the lip and the lining inside it.
        belly = [(sin(t), -depth * cos(t)) for t in (k / 7 * pi / 2 for k in range(8))]
        belly[0] = (0.02, -depth)
        m.grid([[m.v(p) for p in ring(*s)] for s in belly], out)
        shells(m, [(1, 0), (1.0, 0.3), (0.93, 0.3), (0.84, -0.45)], [rim, rim, inside])
        strap = straps and material(f"{name}.strap.dark", 0x1B1A19, 0.5, bevel=0).name
        for a in straps or ():
            path = [(reach * sin(t) * cos(a) * 1.02, half * sin(t) * sin(a) * 1.02, -depth * cos(t) * 1.02) for t in (0.45, 0.8, 1.1, 1.35, 1.57)]
            m.tube(path, 0.32, strap, sides=6)
        bake([m.object()], 256, margin=4)
        lit(name, colors)
        g = Mesh("light")
        zones = [(0.84, -0.45), (0.66, -0.2), (0.42, 0.0), (0.02, 0.1)]
        shells(g, zones, [f"{name}.{part}.glow" for part in colors])
        g.object()
    return build


GUESSES = ["mount and arm: the sprites show only the cup and its bulb", "sides away from the camera"]
MODELS = {
    "vault-door-light": prop(vault_light, ["06L26", "06R28"], GUESSES),
    "wall-bowl-uplighter": prop(
        bowl("wall-bowl-uplighter", (0x51483F, 0x413629, 0x231D18), 0x6B4030, (0xC77A2C, 0x8A4A22),
             {"edge": 0xE9B84A, "middle": 0xF5DC6A, "core": 0xF3F79A}, 9, 6, 5.6, straps=(-0.62, 0.62)),
        ["22L1", "22R1"], ["underside of the bowl", "sides away from the camera"]),
    "wall-bowl-uplighter-amber": prop(
        bowl("wall-bowl-uplighter-amber", (0xE8B35A, 0xD39A45, 0xA6752F), 0xF3B24C, (0xF6C766, 0xE8A640),
             {"edge": 0xF8CE72, "middle": 0xFADB8C, "core": 0xFFEBB8}, 8.2, 4.8, 2.2),
        ["35R26"], ["underside of the bowl", "sides away from the camera"]),
}

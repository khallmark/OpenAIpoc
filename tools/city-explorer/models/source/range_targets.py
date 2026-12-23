"""Pop-up targets from the police shooting range: a painted gunman under an arch and
a bullseye on a pole. Both sprites stand taller than a storey, so these are a little
smaller. The gunman wears the wide hat and long jacket of the gang in gangster.py."""

from arcade_gym_parts import *

USES = ["arcade_gym_parts.py"]


def foot(m, r, mat):
    m.lathe([(0, r - 0.15), (0.15, r), (1.0, r), (1.6, r * 0.9), (1.9, r * 0.6)], mat, axis="z", sides=20)


def cutout(m, line, y, t, mat):
    """Flat board cut to an outline of (x, z), its face at y."""
    m.prism(line, y, y + t, mat, axis="y", bevel=0)


def gunman():
    mat = surface("gunman-target")
    wood = mat("base", "paint", 0x795130, 0.45, custom=grain(0x5C3A20, (0.5, 2.4, 2.4)), bevel=0.15)
    arch = mat("arch", "paint", 0xD2AC82, 0.45, custom=grain(0xB48C60, (2.4, 2.4, 0.2)))
    coat = mat("coat", "paint", 0x456DCF, 0.5, bevel=0.12)
    dark = mat("cloth", "paint", 0x0A22AE, 0.5, bevel=0.1)
    pale = mat("pale", "paint", 0xE7E3B6, 0.5, bevel=0.08)
    face = mat("face", "paint", 0xDBB68E, 0.55, bevel=0.08)
    gun = mat("gun", "dark", 0x2A2A2C, 0.4, 0.3, bevel=0.06)
    red = mat("mark", "paint", 0xCB1C0C, 0.4, bevel=0)
    m = Mesh("gunman-target")
    m.xf = Matrix.Scale(0.9, 4)  # a storey leaves 29.4 units above its floor
    foot(m, 5.9, wood)
    r, top = 4.5, 26.6
    m.tube([(-r, 0.3, 1.7), *((r * cos(pi * (1 - i / 10)), 0.3, top + 5.35 * sin(pi * i / 10)) for i in range(11)), (r, 0.3, 1.7)], 0.56, arch, sides=7)
    # One board shaped like the whole man, with thinner boards for what he wears.
    for s in (-1, 1):
        cutout(m, [(s * 0.1, 13), (s * 0.5, 3), (s * 1.0, 2.4), (s * 2.8, 2.4), (s * 2.9, 13)][::s], 0, 0.6, dark)
        cutout(m, [(s * 0.7, 1.7), (s * 3.5, 1.7), (s * 3.4, 2.7), (s * 2.7, 3.3), (s * 0.8, 3.3)][::s], -0.35, 1.0, pale)
    cutout(m, [(-3.0, 10.4), (3.0, 10.4), (2.6, 15.2), (3.4, 21.2), (2.9, 22.7), (1.1, 23.5), (-1.1, 23.5), (-2.9, 22.7), (-3.4, 21.2), (-2.6, 15.2)], -0.25, 0.9, coat)
    cutout(m, [(0, 16.6), (1.0, 23.5), (-1.0, 23.5)], -0.42, 0.3, pale)
    cutout(m, [(0, 17.2), (0.4, 18.4), (0.25, 22.4), (-0.25, 22.4), (-0.4, 18.4)], -0.56, 0.2, dark)
    cutout(m, [(-0.9, 23.2), (0.9, 23.2), (1.4, 24.4), (1.45, 27.4), (-1.45, 27.4), (-1.4, 24.4)], -0.2, 0.8, face)
    # The wide hat, tipped to one side.
    cutout(m, [(-3.3, 26.6), (-1.2, 27.1), (3.1, 27.4), (3.2, 28.0), (1.75, 28.0), (1.45, 30.0), (0.2, 29.7), (-1.0, 30.2), (-1.65, 27.9), (-3.4, 27.3)], -0.45, 1.3, dark)
    # Both hands hold a pistol across the chest.
    m.tube([(-3.0, -0.1, 21.4), (-3.7, -0.5, 17.6), (-1.0, -1.0, 17.4)], lambda t: 0.85 - 0.25 * t, coat, sides=6)
    m.tube([(3.0, -0.1, 21.4), (3.4, -0.5, 18.4), (0.6, -1.0, 17.9)], lambda t: 0.85 - 0.25 * t, coat, sides=6)
    m.ball((-0.3, -1.1, 17.7), (0.95, 0.6, 0.7), face, sides=8, rings=4)
    cutout(m, [(0.1, 16.6), (0.8, 16.6), (1.0, 17.8), (3.1, 18.1), (3.1, 18.9), (0.0, 18.7)], -1.75, 0.45, gun)
    # The aiming mark sits on the head.
    with moved(m, Matrix.Translation((0, -0.2, 25.6)) @ Matrix.Rotation(pi / 2, 4, "X")):
        disc(m, (0, 0), 1.05, pale, 14, 0.06)
        disc(m, (0, 0), 0.6, red, 12, 0.12)
    finish(m)


def bullseye():
    mat = surface("bullseye-target")
    wood = mat("base", "paint", 0x795130, 0.45, custom=grain(0x5C3A20, (0.5, 2.4, 2.4)), bevel=0.15)
    pole = mat("pole", "trim", 0x8AAEDB, 0.3, 0.5)
    back = mat("back", "paint", 0x59829A, 0.5, bevel=0.15)
    yellow = mat("face", "paint", 0xEBD718, 0.45, bevel=0)
    white = mat("ring", "paint", 0xEFEFEF, 0.45, bevel=0)
    red = mat("mark", "paint", 0xCB1C0C, 0.4, bevel=0)
    m = Mesh("bullseye-target")
    foot(m, 4.6, wood)
    m.lathe([(1.7, 1.1), (2.4, 0.72), (14.6, 0.72)], pole, axis="z", sides=10, caps=False)
    line = [(-5, 13.1), (5, 13.1), (5, 25.8), (4.6, 27.6), (3.6, 28.7), (2.4, 29.2), (-2.4, 29.2), (-3.6, 28.7), (-4.6, 27.6), (-5, 25.8)]
    cutout(m, line, -0.5, 1.0, back)
    inset = [(x * 0.93, 21.2 + (z - 21.2) * 0.95) for x, z in line]
    cutout(m, inset, -0.62, 0.2, yellow)
    slab(m, (-1.3, 0.4, 13.8), (1.3, 0.9, 17.4), pole)
    with moved(m, Matrix.Translation((0, -0.62, 20.6)) @ Matrix.Rotation(pi / 2, 4, "X")):
        for i, (r, k) in enumerate(((4.05, white), (2.85, red), (1.0, yellow))):
            disc(m, (0, 0), r, k, 24, 0.05 * (i + 1), 1.35)
    finish(m)


MODELS = {
    "gunman-target": entry(gunman, ["02F106", "02F107"], "back", "pose, hat and pistol"),
    "bullseye-target": entry(bullseye, ["02F108"], "back"),
}

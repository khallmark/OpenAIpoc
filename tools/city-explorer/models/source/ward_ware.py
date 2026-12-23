"""A white tub with a deep collar, and the hospital's drip stands."""

from small_room_parts import *


def tub():
    look = Look("white-tub")
    glaze = look.new("glaze.paint", 0xE8E8E8, 0.18, bevel=0.15)
    m = Mesh("tub")
    outside = [(7.1, 0), (7.7, .3), (7.8, 8.1), (7.2, 8.45), (7.2, 9.05), (9.7, 9.15), (10.3, 9.6), (10.4, 13), (10.1, 13.6), (9.6, 13.8), (9, 13.55), (8.5, 12.6), (6, 7)]
    m.lathe(tall(outside), glaze, axis="z", sides=24)
    finish(m)


def stand(name, feet):
    """`feet` turns the four feet against the line, which hangs towards +X."""
    def build():
        look = Look(name)
        pole = look.new("pole.trim", 0xD0D0D4, 0.28, 0.6, bevel=0)
        bottle = look.new("bottle.paint", 0xA8683A, 0.2, vary=(0x8A5022, 0.4, 0.5), bevel=0)
        cap = look.new("cap.dark", 0x4A3020, 0.4, bevel=0)
        m = Mesh("stand")
        m.lathe([(1.5, 0.9), (3.4, 1.0), (4.0, 0.5), (28.2, 0.45)], pole, axis="z", sides=8)
        for i in range(4):
            with moved(m, (0, 0, 0), (i * 90 + feet, "Z")):
                m.tube([(0.4, 0, 2.9), (2.4, 0, 3.1), (4.1, 0, 2.1), (5.0, 0, 0.45)], lambda t: 0.46 - 0.06 * t, pole, sides=6)
        m.lathe([(17.6, 0.7), (18.1, 1.1), (18.8, 1.25), (25.5, 1.25), (26.4, 1.0), (26.9, 0.7)], bottle, axis="z", sides=10)
        m.lathe([(26.8, 0.8), (27.5, 0.8)], cap, axis="z", sides=8)
        m.tube([(0, 0, 27.4), (0.35, 0, 28.6), (1.6, 0, 28.95), (4.9, 0, 28.3), (6.3, 0, 27.4), (6.7, 0, 25.8), (6.7, 0, 18.2), (6.4, 0, 17.3), (5.7, 0, 17.5)], 0.33, pole, sides=6)
        finish(m)
    return build


MODELS = {
    "white-tub": entry(tub, ["01F186", "50F67", "03F225"], "inside: empty", "underside"),
    "drip-stand": entry(stand("drip-stand", 0), ["03F227", "03F228"], "brown part: read as a bottle", "thin pipe: read as a line"),
    "drip-stand-square": entry(stand("drip-stand-square", 45), ["03F229"], "brown part: read as a bottle", "thin pipe: read as a line"),
}

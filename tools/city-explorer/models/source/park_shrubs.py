"""The shrubs of the parks, malls, schools and senate gardens: 17 shapes in five
leaf colors. They grow like the bushes in garden_bushes.py, which follow the same
outlines. Each stands on the middle of its tile, and ground/props/plants.js moves
it to where its sprite stands."""

from garden_bushes import FORMS, bush, prop

USES = ["garden_bushes.py", "garden_parts.py", "item_parts.py"]
FORMS.update({
    "ball": dict(h=15.4, r=11.6, line=[(.03, .45), (.22, .88), (.5, 1), (.8, .86), (1, .34)]),
    "bush": dict(h=12.8, r=9.6, line=[(0, .5), (.2, .9), (.5, 1), (.8, .86), (1, .34)]),
    "vase": dict(h=19.9, r=11.2, trunk=True, line=[(.13, .22), (.35, .62), (.62, .93), (.85, 1), (1, .5)]),
    "cone": dict(h=14.5, r=10.2, line=[(0, .82), (.14, 1), (.45, .72), (.75, .42), (1, .1)]),
    "sprig": dict(h=10.8, r=5.6, line=[(0, .8), (.15, 1), (.5, .68), (.8, .36), (1, .08)]),
    "column": dict(h=19.9, r=6, wall=True, line=[(0, .88), (.25, 1), (.55, .92), (.94, .98), (1, .3)]),
})
# Dark, middle and light leaves, from the thirds of each sprite's colors. They are
# a fifth lighter, because the baked shade between the leaves darkens them again.
LEAVES = {
    "teal": (0x1A4742, 0x207E6B, 0x37A080),
    "rust": (0x643A20, 0x98602F, 0xB88C52),
    "green": (0x16463F, 0x2A7E2A, 0x348846),
    "deep": (0x0F2F28, 0x1E6258, 0x267055),
    "olive": (0x2C3720, 0x3B7022, 0x5A8033),
}
# color: {shape and seed: sprites}
PLANTS = {
    "teal": {"vase 1": "01F211", "cone 2": "01F212", "column 5": "01F213", "sprig 4": "01F214", "ball 7": "01F215 01F217",
             "bush 9": "01F216", "mound 11": "01F218"},
    "rust": {"ball 7": "01F219", "mound 11": "01F220", "small 10": "01F221", "bush 9": "01F222"},
    "green": {"crown 13": "04F105 04F113 07F194 11F125 12F245 28F118", "spire 3": "04F106 04F114 28F119", "cone 2": "04F116",
              "ball 8": "04F119 07F200 07F208 11F131 11F139 12F243 28F132", "column 5": "07F190 07F198 11F129",
              "sprig 4": "07F191 07F199", "hedge 14": "04F122 07F203 11F134 18F214", "hedge 15": "07F202 11F133",
              "hedge 16": "07F204 11F135 28F128", "hedge 17": "07F205 11F136 18F216 28F129"},
    "deep": {"vase 1": "04F107 04F115 12F241", "cone 2": "04F108 12F242", "bush 9": "07F193 07F201 11F124 11F132 28F125",
             "mound 12": "07F209 11F140 18F220 28F133", "small 10": "07F210 11F141 12F244 28F134"},
    "olive": {"ball 7": "11F166", "column 6": "07F206 07F207 11F137 11F138"},
}


def entry(color, plant, sprites):
    form, seed = plant.split()
    name = f"shrub-{color}-{form}" + (f"-{int(seed) - 13}" if form == "hedge" else "")
    return name, prop(bush(name, form, int(seed), (12, 12), LEAVES[color]), sprites.split(), inferred=["far side"])


MODELS = dict(entry(color, *row) for color, rows in PLANTS.items() for row in rows.items())

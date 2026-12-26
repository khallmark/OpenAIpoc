"""The small bushes of the crash sites, in the lighter brown of their sprites.

They replace the two of the same names in garden_bushes.py, which build.py reads
first. That file stays as it is, so that the other bushes built from it stay too."""

from garden_bushes import bush, prop

USES = ["garden_bushes.py", "garden_parts.py", "item_parts.py"]
BROWN = (0x211B12, 0x3E3820, 0x54502C)
MODELS = {name: prop(bush(name, "small", 10, (13, 13), BROWN), [sprite], inferred=["far side"])
          for name, sprite in (("infested-bush-small", "51F79"), ("blighted-bush-small", "57F62"))}

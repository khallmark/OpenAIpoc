"""The turned wood table with a phone and a picture. This takes the place of the
one in small_tables.py, whose frame is a quarter too narrow and too low, because
build.py builds the later file last. That file stays as it is, so the other tables
built from it do too."""

import small_tables
from small_tables import *

USES = ["small_tables.py", "tabletop_parts.py"]


def raised_frame(k, f, *_):
    """A broad frame of orange wood on a block, as high as the sprite's."""
    wood = f.wood("frame", 0xBE8651, "z")
    k.block((-1.7, -0.9, 0), (1.7, 0.3, 2.9), wood)
    with k.at((0, 0, 2.7)):
        picture_frame(k, f, 3.5, 7.2, 0.2)


def build():
    small_tables.picture_frame = raised_frame
    try:
        turned_table("turned-wood-table-picture", *OAK, "picture")()
    finally:
        small_tables.picture_frame = picture_frame


MODELS = {"turned-wood-table-picture": entry(build, "04F198", HIDDEN, "what the frame shows")}

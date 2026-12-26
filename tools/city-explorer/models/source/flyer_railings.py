"""Green railings of the Flyer Factory: the deck railing of railings.py in other colors.

Sprites 25L33 to 25L39 and 25R33 repeat 02L8 to 02L14 and 02R7 pixel for pixel. Only
the palette differs: each blue of the lattice has its own green, and the light side
of the handrail is gray instead of tan."""

import railings
from tabletop_parts import *

USES = ["railings.py", "tabletop_parts.py"]

GREEN = {
    "handrail": (0xCFA92B, dict(vary=(0xAA9A86, 0.35, 0.35), grime=(0x4A3A18, 0.35))),
    "frame": (0x418B72, dict(vary=(0x20614D, 0.45, 0.45), grime=(0x0C3C28, 0.5))),
    "lattice": (0x398468, dict(vary=(0x1A5650, 0.45, 0.45), grime=(0x0C3C28, 0.5))),
}


class Green(Finish):
    def paint(self, name, color, rough=0.36, **more):
        color, look = GREEN[name]
        return super().paint(name, color, rough, **{**more, **look})


def green(name, *size):
    build = railings.railing(name, *size)

    def painted():
        # The blue models are built in the same run, so they get their own finish back.
        blue, railings.Finish = railings.Finish, Green
        try:
            build()
        finally:
            railings.Finish = blue
    return painted


UP = railings.UP
MODELS = {name: entry(green(name, *size), tags, "far side", "how the bars cross") for name, size, tags in (
    ("flyer-railing", (0,), "25L33 25R33"),
    ("flyer-railing-stairs", (5, 10, 0, UP), "25L37 25L38"),
    ("flyer-railing-stairs-below", (15, 10, 0, UP), "25L36 25L39"),
    ("flyer-railing-stairs-above", (-5, 10, 0, UP), "25L34 25L35"),
)}

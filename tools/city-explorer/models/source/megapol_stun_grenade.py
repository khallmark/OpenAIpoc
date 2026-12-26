"""Megapol Stun Grenade (W02), measured from the foot of the handle."""

from item_parts import *
from stick_grenades import handle

USES = ["item_parts.py", "stick_grenades.py"]


def stun():
    look = Look("megapol-stun-grenade")
    m = begin("body", 0.0142, (0, 0, 50))
    handle(m, look, 106)
    yellow = look.yellow
    m.lathe([(96, 17), (99, 22), (112, 57), (117, 58), (123, 55), (150, 42), (173, 33), (173, 33), (176, 36), (180, 36), (186, 33), (205, 25), (238, 16),
             (280, 11.5), (315, 11.5), (340, 13.5), (350, 11), (354, 5), (355, 0)], yellow, axis="z", sides=22)
    # Release lever: a flared paddle that curves down from the bell.
    path = [(24, 138), (38, 128), (52, 116), (68, 102), (88, 87), (114, 76)]
    with moved(m, (20, "Z")):
        strap(m, yellow, [(0, -y, z) for y, z in path], (1, 0, 0), lambda t: 30 + 28 * t * t, 10)
    done(m.object())


MODELS = {
    "megapol-stun-grenade": entry(stun, "MEGAPOL_STUN_GRENADE", "inside of the bell"),
}

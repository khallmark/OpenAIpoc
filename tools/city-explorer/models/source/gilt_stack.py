"""Two gilt dining chairs put away seat to seat, one upside down on the other."""

from lobby_chairs import *

USES = ["chair_parts.py", "lobby_chairs.py"]


def stack(k):
    """The upper chair is the lower one turned over about the middle of the
    cushions. It leans 4 degrees, so its crest hangs just clear of the floor."""
    gilt(k)
    m, base, middle = k.m, k.m.xf.copy(), Matrix.Translation((0, -1, 7.56 * TALL))
    m.xf = base @ middle @ Matrix.Rotation(math.radians(176), 4, "X") @ middle.inverted()
    gilt(k)
    # Turned up, the seat shows the cloth panel under its frame.
    k.sheet([(x, y + 0.2, 5.26) for x, y in oval(16, 3.5, 3.3, 0.72)], (0, 0, -1), "panel")
    m.xf = base


MODELS = {
    "gilt-chair-stack": model("gilt-chair-stack", stack, {
        "gold": ("trim", "gilt", 0xCFAA5D), "cloth": ("suit", "fabric", 0x309EFF), "rear": ("suit", "fabric", 0x4D8ADB),
        "panel": ("suit", "fabric", 0x4D69A6)},
        "15F192", UNDER, 0.93),
}

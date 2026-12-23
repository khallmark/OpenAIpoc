"""On the walls of the People Tubes stations: security cameras (35F138-140)
and the cue racks beside the pool tables (35F179-180)."""

from shop_parts import *

USES = ["shop_parts.py"]


def camera(x, y, turn, length=1.0):
    """Looks along +y and down; its arm reaches back to the wall."""
    def build(m):
        body, hood, edge, nose, knob = ink(200, "lacquer"), ink(199, "lacquer"), ink(99, "lacquer"), ink(233, "glaze"), ink(249)
        tip = math.radians(-11)
        with stood(m, x - 12, y - 12, turn=turn):
            with framed(m, Matrix.Translation((0, 0, 4)) @ TRUE), framed(m, Matrix.Rotation(tip, 4, "X") @ Matrix.Diagonal((1, length, 1, 1))):
                # Rings across the barrel: x, up, along.
                with framed(m, Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))):
                    shell = lambda d, w, h: [(u, v, d) for u, v in ((-w, -h), (w, -h), (w + 0.3, 0.6 - h), (w + 0.3, h - 0.7), (w - 0.5, h), (0.5 - w, h), (-w - 0.3, h - 0.7), (-w - 0.3, 0.6 - h))]
                    skin(m, [shell(0, 2.2, 1.6), shell(0.5, 2.6, 1.9), shell(10, 2.6, 1.9)], body, smooth=False)
                    skin(m, [shell(10, 2.3, 1.6), shell(11, 2.1, 1.4), shell(14.6, 1.7, 1)], nose, smooth=False, caps=(False, True))
                    turned(m, [(1.05, 14.5), (1.05, 14.9), (0.8, 14.95), (0, 14.7)], lambda i: edge if i < 2 else ink(244, "glaze"), 12)
                    plate(m, [(-3.3, 0.9), (-3, 0.9), (-3, 2.1), (3, 2.1), (3, 0.9), (3.3, 0.9), (3.3, 2.5), (-3.3, 2.5)], -0.6, 11, hood)
                turned(m, [(0.6, 2.5), (0.6, 3.1), (0, 3.2)], knob, 8, at=(0, 2))
            bar(m, [(0, 4, 2.4), (1.6, 3.4, 1.7), (3, 1.6, 1.3), (3, 0.5, 1.3)], 0.55, body, 7)
            with framed(m, wall((1, 0), (0, 1), (3, 0, 1.3))):
                turned(m, [(0, 0), (1.5, 0), (1.5, 0.5), (1, 0.9), (0, 0.9)], knob, 12)
    return build


def cue_rack(m):
    """Six cues of different lengths in a notched rail over a slotted foot."""
    w, rail, felt = 7.6, ink(233, "lacquer"), ink(126, "cloth")
    with stood(m, -0.3, -6.4):
        block(m, -w, -1.7, w, 1.7, 0, 0.9, rail)
        block(m, -w, -1.7, w, 1.2, 7.6, 8.7, rail, True)
        for s in (-1, 1):
            block(m, s * (w - 0.5) - 0.45, -0.5, s * (w - 0.5) + 0.45, 0.5, 0.7, 7.8, rail)
        block(m, 1 - w, -1.65, w - 1, -1.35, 0.9, 7.6, felt)
        for i, z in enumerate((11.9, 15.2, 12.8, 14.4, 13.6, 12.4)):
            turned(m, [(0.5, 0.9), (0.46, 5.2), (0.42, 5.4), (0.24, z - 0.4), (0.22, z), (0, z)], lambda i: (ink(128, "wood"), ink(230), ink(120, "wood"), ink(102), ink(102))[i], 7, at=(-5.5 + i * 2.2, 0.2))


def prop(build, name, covers, *inferred):
    def make():
        m = begin(name)
        build(m)
        finished(m)

    return make, {"kind": "prop", "space": "ground", "status": "pilot", "covers": covers, "inferred": list(inferred)}


MODELS = {
    "wall-security-camera": prop(camera(3, 12.2, -76), "wall-security-camera", ["35F138", "35F139"], "back", "bracket"),
    "wall-security-camera-short": prop(camera(5.4, 5.4, -45, 0.72), "wall-security-camera-short", ["35F140"], "back", "bracket"),
    "pool-cue-rack": prop(cue_rack, "pool-cue-rack", ["35F179", "35F180"], "back"),
}

"""The security cameras of the People Tubes whose arm is on the other side: 35F138
mirrors 35F139, which tube_fittings.py models, and 35F140 is shorter and looks
further round. This `wall-security-camera-short` takes the place of the one in
tube_fittings.py, because build.py builds the later file last. That file stays as
it is, so the camera and the cue rack built from it do too."""

from tube_fittings import *

USES = ["shop_parts.py", "tube_fittings.py"]
ACROSS = Matrix(((0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))  # trades the two walls


def mirrored(x, y, turn, length=1.0, back=False):
    """camera() with x and y traded, so it looks along +x. Its arm ends in the open,
    where the sprites show it. A strut goes on from there to the side of the ramp on
    the left, or from under the camera to the wall at the back, out of sight."""
    def build(m):
        body, brass = ink(200, "lacquer"), ink(249)
        with framed(m, ACROSS):
            camera(x, y, turn, length)(m)
            if back:
                start, end, mount = (x - 12, y - 12, 1.7), (-8.8, y - 12, 1.3), wall((0, 1), (1, 0), (-9, y - 12, 1.3))
            else:
                a = math.radians(turn)
                across = x - 12 + 3 * math.cos(a)
                start, end, mount = (across, y - 11.7 + 3 * math.sin(a), 1.3), (across, -11.7, 1.3), wall((1, 0), (0, 1), (across, -11.9, 1.3))
            bar(m, [start, end], 0.55, body, 7)
            with framed(m, mount):
                turned(m, [(0, 0), (1.5, 0), (1.5, 0.5), (1, 0.9), (0, 0.9)], brass, 12)
    return build


MODELS = {
    "wall-security-camera-mirrored": prop(mirrored(13.4, 5.1, -1), "wall-security-camera-mirrored", ["35F138"], "back", "bracket"),
    "wall-security-camera-short": prop(mirrored(11.7, 8.5, -10, 0.72, back=True), "wall-security-camera-short", ["35F140"], "back", "bracket"),
}

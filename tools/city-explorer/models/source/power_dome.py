"""A Power Station reactor: a half dome whose flat side steps inward through
ribbed arches to a lit core. It is three Ground tiles wide and two deep. The
sprites that show it from behind fill one tile of depth, so they have a shallow
version. Its arches face a wall and repeat the ones that can be seen."""

from vat_parts import *

USES = ["vat_parts.py"]
X, FACE, LOW, SIDES = 36, 40, 2, 16
RIBS = [(1.0, 0.92, 0.80), (0.80, 0.735, 0.62), (0.62, 0.56, 0.46), (0.46, 0.405, 0.31)]


def arc(f, y):
    return [(X + 35.4 * f * cos(a), y, LOW + 31.8 * f * sin(a)) for a in (pi * i / SIDES for i in range(SIDES + 1))]


class Dome(Plan):
    """The arches face up the map's y axis; shallow turns and flattens them."""
    shallow = False

    def spot(self, p):
        x, y, z = p
        return super().spot((x, 1 + (FACE - y) * 22 / 36, z) if self.shallow else p)


def satin(n, c, r):
    return n.mix(n.ramp(n.noise(0.06, 2), 0.35, 0.65), c, rgb(0xB2ADA9)), r, None


def dome(p, shallow):
    m = Dome("dome", (3, 1 if shallow else 2))
    m.shallow = shallow
    look = lambda slot, *a, **k: coat(f"{p}.{slot}", *a, **k)
    shell = look("paint", 0xBDB8B3, 0.26, 0.2, bevel=0.5, pattern=satin)
    recess = look("recess.dark", 0x37322F, 0.6, 0.1)
    # The back swells out from the front edge.
    rows = []
    for t in (0, 0.12, 0.28, 0.44, 0.60, 0.75, 0.88, 0.96, 1):
        v = t * pi / 2
        rows.append(arc(max(0.004, cos(v)) ** 0.8, FACE - 36 * sin(v)))
    m.sheet(rows, (X, 24, LOW + 5), shell, test=(3, SIDES // 2))
    y = FACE
    for out, lip, inner in RIBS:
        m.sheet([arc(out, y), arc(lip, y)], (X, y - 5, LOW), shell)
        # Each wall runs back from its lip and looks toward the core.
        m.sheet([arc(lip, y), arc(lip, y - 3.4)], (X, y - 1.7, LOW + 60), recess, test=(0, SIDES // 2))
        y -= 3.4
        m.sheet([arc(lip, y), arc(inner, y)], (X, y - 5, LOW), recess)
    m.face(arc(0.32, y - 0.01), (X, y - 5, LOW), look("core.visor", 0x5C96BC, 0.15, 0.1, bevel=0))
    light = f"{p}.glow"
    material(light, 0xE4F2FA, glow=1.6)
    for z in (3.4, 6.6, 9.3):
        m.face([(X - 6, y + 0.2, z), (X + 6, y + 0.2, z), (X + 6, y + 0.2, z + 1.1), (X - 6, y + 0.2, z + 1.1)], (X, y - 5, z), light)
    if not shallow:
        # The maps also place each half alone, so the cut between them is closed.
        for way in (-1, 1):
            m.face(arc(0.896, 24 - way * 0.05), (X, 24 - way, LOW), shell)
    bake([m.object()], 1024, occlusion=5)


MODELS = {
    "power-dome": (lambda: dome("power-dome", False), prop(["32F150-173"], "back")),
    "power-dome-shallow": (lambda: dome("power-dome-shallow", True), prop(["32F141-143", "32F147-149", "32F175", "32F177", "32F179", "32F181", "32F183", "32F185"], "arches")),
}

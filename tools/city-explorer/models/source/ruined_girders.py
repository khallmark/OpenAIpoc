"""Steel I-beams from ruined buildings: rust brown in the Slums, green with moss
around crashed UFOs. A beam fills one tile from edge to edge and a post one
floor from bottom to top, so a run of either has no gaps."""

from functools import partial

from kit import *

HALF = 7.0  # half the width of a flange
FLOOR = 32.66
#        steel, its lighter patches, web, ribs
LOOKS = {"rust": (0x7A5F3D, 0x86714C, 0x67503A, 0x958463), "moss": (0x5C6233, 0x6E7044, 0x4A4F28, 0x84845F)}


def steel(name, base, patch, along, reach):
    """Weathered metal with broad, soft patches that fade out at the joints."""
    def paint(n, c, r):
        at = n.new("SeparateXYZ", {0: n.pos}).outputs[along]
        middle = 0.0 if along == 0 else reach
        away = n.math("ABSOLUTE", n.math("SUBTRACT", at, middle))
        inside = n.math("SUBTRACT", 1.0, n.ramp(away, reach - 4.0, reach - 0.3))
        k = n.math("MULTIPLY", n.ramp(n.noise(0.16, 2), 0.3, 0.75), inside)
        return n.mix(n.math("MULTIPLY", k, 0.8), c, rgb(patch)), n.math("SUBTRACT", r, n.math("MULTIPLY", k, 0.12)), None
    material(name, base, 0.68, 0.35, custom=paint, bevel=0.12)
    return name


def beam(name, look, upright):
    base, patch, web, rib = LOOKS[look]
    along, reach = (2, FLOOR / 2) if upright else (0, 12.0)
    metal = steel(f"{name}.flange.plate", base, patch, along, reach)
    inner = steel(f"{name}.web.plate", web, base, along, reach)
    ribs = steel(f"{name}.rib.trim", rib, patch, along, reach)
    m = Mesh(name)
    # The section is drawn as [across, up]; a post stands the beam on its end.
    if upright:
        deep, thick, half, count = HALF, 1.9, HALF - 0.2, 6
        place = lambda a, b, c: (c, b, a + reach)
    else:
        deep, thick, half, count = 6.94, 1.9, HALF, 5
        place = lambda a, b, c: (a, b, c + deep)
    end, core = reach - 0.005, 1.1
    # A street covers the lowest part of a beam, so its foot is thick enough to show.
    low, high = thick - deep + (0 if upright else 1.7), deep - thick
    outline = [(-half, -deep), (half, -deep), (half, low), (core, low), (core, high), (half, high),
               (half, deep), (-half, deep), (-half, high), (-core, high), (-core, low), (-half, low)]
    turn = -1 if upright else 1  # standing it up mirrors the section
    m.mirror = turn < 0
    for i in range(12):
        (b, c), (B, C) = outline[i], outline[(i + 1) % 12]
        m.f([m.v(place(*p)) for p in ((-end, b, c), (end, b, c), (end, B, C), (-end, B, C))][::-1], inner if i in (3, 9) else metal, smooth=False)
    for s in (-1, 1):
        for b, c, B, C in ((-half, -deep, half, low), (-core, low, core, high), (-half, high, half, deep)):
            ring = [m.v(place(s * end, *p)) for p in ((b, c), (B, c), (B, C), (b, C))]
            m.f(ring if s > 0 else ring[::-1], metal, smooth=False)
    # Shallow ribs pressed into the web, well inside the flanges.
    for k in range(count):
        a = (k + 0.5) * 2 * reach / count - reach
        for s in (-1, 1):
            for p, q in (((a - 1.1, core), (a - 0.5, core + 1.3)), ((a - 0.5, core + 1.3), (a + 0.5, core + 1.3)), ((a + 0.5, core + 1.3), (a + 1.1, core))):
                ring = [m.v(place(x, s * y, z)) for (x, y), z in ((p, low), (q, low), (q, high), (p, high))]
                m.f(ring[::-1] if s > 0 else ring, ribs, smooth=False)
    bake([m.object()], 512, occlusion=5)


def prop(*covers):
    return {"kind": "prop", "space": "ground", "status": "pilot", "covers": list(covers), "inferred": ["side away from the camera", "underside"]}


MODELS = {
    "ruined-girder": (partial(beam, "ruined-girder", "rust", False), prop("28F1", "28F2")),
    "ruined-girder-post": (partial(beam, "ruined-girder-post", "rust", True), prop("28F3", "28F4")),
    "mossy-girder": (partial(beam, "mossy-girder", "moss", False), prop("51F110", "52F109", "55F110")),
    "mossy-girder-post": (partial(beam, "mossy-girder-post", "moss", True), prop("52F111")),
}

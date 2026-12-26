"""The turned table foot left when the top breaks off. The two dark beads
and the bell of the foot follow the intact table in small_tables.py."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]


def build():
    f = Finish("broken-pedestal", bevel=0.045)
    wood = f.wood("foot", 0x706045, "z", 0.45, wear=(0xD2B578, 0.65))
    band = f.wood("bead", 0x392E25, "z", 0.35)
    char = f.new("break.dark", 0x202D29, 0.89, vary=(0x101716, 1.6, 0.8))
    split = f.wood("split", 0xAE8053, "z", 0.7)
    m = Mesh("pedestal")
    # Keep the torn rim and its sloping end grain joined to the last bead.
    tears = (0.1, 0.35, -0.12, 0.65, 0.1, -0.24, 0.2, 0.08, -0.4, 0.45,
             -0.1, 0.1, 0.56, -0.28, 0.05, -0.05, 0.34, -0.35, 0.28, -0.1)

    angles = [TAU * i / len(tears) for i in range(len(tears))]

    def ring(radius, height, torn=0):
        return [m.v((radius * cos(a), radius * sin(a), height + torn * tear))
                for a, tear in zip(angles, tears)]

    row = ring(4.15, -0.25)
    m.cap(row, band, flip=True)
    for radius, height, finish in [
        (4.2, 0.38, band), (4.05, 0.72, wood), (3.65, 1.02, wood),
        (2.6, 1.55, wood), (1.82, 2.3, wood), (1.65, 2.95, wood),
        (2.02, 3.18, band), (2.12, 3.52, wood), (1.92, 3.85, wood),
        (1.55, 4.05, band), (1.52, 4.65, band), (2.2, 5.15, wood),
        (2.45, 5.55, wood), (2.46, 6.15, band), (2.22, 6.45, band),
    ]:
        next_row = ring(radius, height)
        m.grid([row, next_row], finish, wrap=True)
        row = next_row
    rim = ring(2.22, 7.53, 1)
    inner = ring(1.75, 7.26, 0.7)
    core = ring(0.68, 7.04, 0.25)
    for i, tear in enumerate(tears):
        j = (i + 1) % len(tears)
        m.f([row[i], row[j], rim[j], rim[i]], split if tear > 0.5 else band, False)
    m.grid([rim, inner, core], char, wrap=True, smooth=False)
    m.cap(core, char)
    bake([m.object()], 256, margin=4)


MODELS = {
    "broken-pedestal": entry(build, "05F16 07F52 10F37 11F16 14F15 22F64 26F37",
                             "fracture and grain on the far side"),
}

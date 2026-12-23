"""The Space Port's seating island: an oval red seat round a narrow double back.

The maps join it in many lengths, from a middle section and two rounded ends.
Each section is one row; the row behind it is the same section turned round."""

from seat_parts import *

USES = ["seat_parts.py"]
PROFILE = [(4.2, 4.5, "seat"), (13.5, 4.25, "seat"), (15.8, 3.85, "seat"), (16.6, 3.2, "rim"), (16.4, 2.6, "hull"), (14.2, 1.2, "hull"), (10.6, 0, "hull")]
FOOT, CROWN, BASE, HIGH = 4.2, 1.7, 4.4, 11.4


def section(name, kind):
    s = -1 if kind == "left" else 1

    def build():
        k = Seat()
        ink = {
            "seat": leather(f"{name}.seat", 0x9E180C, section=True),
            "rim": flat(f"{name}.rim", 0xEFEFEF, "paint", 0.4),
            "hull": flat(f"{name}.hull", 0xC3DBEB, "paint", 0.4),
            "frame": flat(f"{name}.frame", 0xEFEFEF, "paint", 0.4),
            "panel": leather(f"{name}.panel", 0x8AAEDB, section=True),
        }
        joint, y = 12 if kind == "middle" else -12 * s, lambda d: d - 12
        for i, ((d, z, mat), (D, Z, _)) in enumerate(zip(PROFILE, PROFILE[1:])):
            under = mat == "hull"
            if kind == "middle":
                k.face([(-12, y(d), z), (12, y(d), z), (12, y(D), Z), (-12, y(D), Z)], (0, y((d + D) / 2) - (2 if z - Z > 0.5 else 0.1), (z + Z) / 2 + (1 if under else -1)), ink[mat])
                continue
            steps, start = 8, d if i else 0
            # The seat keeps its slope to the centre, so that it meets the middle section.
            z = z if i else z + d * (z - Z) / (D - d)
            at = lambda r, h, j: (joint + s * r * sin(j / steps * pi / 2), y(r * cos(j / steps * pi / 2)), h)
            for j in range(steps):
                inside = at((d + D) / 2 - 2, (z + Z) / 2 + (1 if under else -2), j + 0.5)
                a, b, c, e = at(start, z, j), at(start, z, j + 1), at(D, Z, j + 1), at(D, Z, j)
                k.face([a, b, c, e] if start else [a, c, e], inside, ink[mat])
        lean = lambda h: lerp(FOOT, CROWN, (h - BASE) / (HIGH - BASE))
        if kind == "middle":
            at = lambda x, h, out=0: (x, y(lean(h) + out), h)
            ring = lambda x, z, Z, out: [at(-x, z, out), at(x, z, out), at(x, Z, out), at(-x, Z, out)]
            edge, hole, pad = ring(12, BASE, HIGH, 0), ring(11.6, BASE + 0.75, HIGH - 0.75, 0), ring(11.1, BASE + 1, HIGH - 1, 0.55)
            for i in range(4):
                n = (i + 1) % 4
                k.face([edge[i], edge[n], hole[n], hole[i]], (0, -14, 8), ink["frame"])
                k.face([hole[i], hole[n], pad[n], pad[i]], (0, y(lean(8)), 8), ink["panel"])
            k.face(pad, (0, -14, 8), ink["panel"])
            k.face([(-12, -12, HIGH), (12, -12, HIGH), at(12, HIGH), at(-12, HIGH)], (0, -13, 0), ink["frame"])
        else:
            end = lambda h: 4.4 - 2.2 * (h - BASE) / (HIGH - BASE)
            at, c = lambda u, d, h: (joint + s * u, y(d), h), 0.7
            inside = at(-1, 0, 8)
            low, top = [(0, lean(BASE)), (end(BASE) - c, lean(BASE)), (end(BASE), lean(BASE) - c), (end(BASE), 0)], [(0, CROWN), (end(HIGH) - c, CROWN), (end(HIGH), CROWN - c), (end(HIGH), 0)]
            for i in range(3):
                k.face([at(*low[i], BASE), at(*low[i + 1], BASE), at(*top[i + 1], HIGH), at(*top[i], HIGH)], inside, ink["frame"])
            k.face([at(0, 0, HIGH), *(at(*p, HIGH) for p in top[::-1])], at(0, 0, 0), ink["frame"])
        k.finish()
    return build


MODELS = {
    f"port-seating-{kind}": entry(section(f"port-seating-{kind}", kind), *tags, guessed=["hull below the rim"])
    for kind, tags in {
        "left": ("08F66", "08F63", "08F68", "08F73"),
        "middle": ("08F64", "08F65", "08F69", "08F72"),
        "right": ("08F62", "08F67", "08F70", "08F71"),
    }.items()
}

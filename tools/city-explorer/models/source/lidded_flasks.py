"""The Procreation Park's flasks: dark metal bands and a black stopper round a
coloured body. Eight sprites are three sizes in different colours."""

from statue_parts import *

# [radius, map height]; body marks the bands that take the colour.
SIZES = {
    "wide": (20, (4, 5, 8, 9, 10), [(6, 0), (7.6, 0.7), (8.1, 1.8), (8.1, 3.1), (7.55, 3.6), (7.5, 3.8), (7.5, 8.6), (7.9, 9), (8.1, 10.3), (7.4, 11.9), (5.6, 13), (4.3, 13.4)], (3.9, 4.7, 13.3, 16.2)),
    "tall": (18, (4, 5, 8, 9, 10), [(4.9, 0), (6, 0.7), (6.4, 1.8), (6.4, 3.1), (5.95, 3.6), (5.9, 3.9), (5.9, 9.6), (6.35, 10), (6.35, 10.9), (6.2, 12.4), (5.3, 13.9), (3.4, 14.8)], (3, 3.6, 14.7, 17.6)),
    "small": (16, (4, 5, 6, 7, 8), [(3.7, 0), (5, 0.7), (5.45, 1.7), (5.45, 2.5), (5.05, 2.9), (5.05, 3.1), (5.45, 4.4), (5.3, 6.2), (4.2, 7.7), (2.9, 8.2)], (2.7, 3.5, 8.1, 10.6)),
}


def flask(name, size, at, color, shade):
    def build():
        sides, body, rows, (n, r, z, top) = SIZES[size]
        glaze = lacquer(f"{name}.body.paint", color, 0.14, shade)
        band = lacquer(f"{name}.band.plate", 0x3E4840, 0.42, 0x202420)
        black = lacquer(f"{name}.stopper.dark", 0x202020, 0.3)
        m = Prop()
        with m.at((at[0] - 12, at[1] - 12, 0)):
            m.turned([(q, h * T) for q, h in rows], lambda k: glaze if k in body else band, sides)
            m.turned([(q, h * T) for q, h in ((n, z), (n, z + 0.6), (r, z + 0.8), (r, top - 0.5), (r - 0.5, top))], black, sides)
        finish(m, angle=50)
    return build


USES = ["statue_parts.py"]
MODELS = {name: prop(flask(name, *look), [tag], ["back"]) for tag, name, *look in (
    ("11F158", "lidded-flask-wide-olive", "wide", (14.1, 9.9), 0x757945, 0x384120),
    ("11F161", "lidded-flask-wide-rose", "wide", (12, 12), 0x8E6674, 0x4D4138),
    ("11F159", "lidded-flask-tall-grey", "tall", (7, 17.4), 0x6E7C78, 0x283A38),
    ("11F160", "lidded-flask-tall-blue", "tall", (13, 11), 0x567A80, 0x283A38),
    ("11F162", "lidded-flask-tall-copper", "tall", (12, 12), 0x96705C, 0x4A3A36),
    ("11F163", "lidded-flask-small-gold", "small", (17.3, 6.7), 0x86742C, 0x384120),
    ("11F164", "lidded-flask-small-teal", "small", (10.2, 13.8), 0x107E78, 0x1C2828),
    ("11F165", "lidded-flask-small-grey", "small", (10, 14), 0x797969, 0x283030),
)}

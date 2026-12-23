"""Billiard tables two tiles long, and the cue rack that hangs beside them."""

from arcade_gym_parts import *

USES = ["arcade_gym_parts.py"]
W, L, CLOTH = 11.6, 19.9, 6.95 * H
# Balls read from the sprites: (across, along, colour).
GAMES = {
    "break": [(-1.3, -9.3, "white"), (-2.8, 1.2, "red"), (2.7, 15, "red")],
    "frame": [(8.6, 17.2, "red"), (3.4, 17, "yellow"), (8.4, 9.4, "white"), (-2.6, 6.9, "red"), (2.4, 1.9, "yellow"), (4.4, -4.1, "red"), (8.4, -4.1, "yellow"),
              (4.9, -8.6, "yellow"), (1.4, -9.1, "red"), (0.9, -4.6, "black"), (-2.1, -11.6, "yellow"), (8.8, -12.1, "red")],
}
GREEN = dict(cloth=0x0C9E38, weave=0x0A9032, line=0x9CC468, apron=0x456DCF, trim=0x8A989A, rail=0x966949, dark=0x7A5236)
BROWN = dict(cloth=0x9A5D2C, weave=0x8E5426, line=0xB4875C, apron=0x305D92, trim=0xC3D4E0, rail=0xBE8651, dark=0x9C6A3A)


def table(name, look, game=None, runners=False):
    def build():
        mat = surface(name)
        cloth = mat("cloth", "suit", look["cloth"], 0.85, vary=(look["weave"], 0.25, 0.4), bevel=0)
        line = mat("line", "paint", look["line"], 0.8, bevel=0)
        apron = mat("apron", "paint", look["apron"], 0.4, bevel=0.12)
        trim = mat("trim", "trim", look["trim"], 0.35, 0.5, bevel=0.08)
        rail = mat("rail", "paint", look["rail"], 0.38, custom=grain(look["dark"], (0.6, 0.6, 2.4)), bevel=0.15)
        pocket = mat("pocket", "dark", 0x0E0E10, 0.7, bevel=0)
        leg = mat("leg", "trim", 0xB6BCC0, 0.25, 0.85)
        m = Mesh(name)
        ring = lambda i, z: rect(W - i, L - i, z)
        bands = [(0.35, 7.5), (0.2, 7.7), (0.2, 9.6), (0, 9.7), (0, 11.2), (0.12, 12.05), (1.3, 12.15), (2.0, CLOTH)]
        # One skin from the underside over the cushions to the cloth.
        loft(m, [ring(*b) for b in bands], lambda b: apron if b < 2 else trim if b < 4 else rail if b < 6 else cloth)
        for s in (-1, 1):
            for t in (-1, 0, 1):
                x, y = (s * (W - 1.45), t * (L - 1.45)) if t else (s * (W - 1.05), 0)
                m.lathe([(CLOTH, 1.35), (12.25, 1.35)], pocket, axis="z", at=(x, y, 0), sides=12, caps=False)
                disc(m, (x, y), 1.35, pocket, 12, 12.25)
        # Baulk line with a half circle behind it.
        z, y, r, t = CLOTH + 0.05, 10.4, 4, 0.17
        quad(m, -9.5, y - t, 9.5, y + t, line, z)
        n = 10
        for i in range(n):
            a, b = i * pi / n, (i + 1) * pi / n
            m.f([m.v((q * cos(c), y + q * sin(c), z)) for q, c in ((r - t, a), (r + t, a), (r + t, b), (r - t, b))], line, False)
        inks = dict(white=0xEFEFEF, red=0xCB1C0C, yellow=0xE7CF3D, black=0x181818)
        balls = GAMES.get(game, [])
        made = {k: mat(f"{k}-ball", "paint", inks[k], 0.12) for k in sorted({b[2] for b in balls})}
        for x, y, k in balls:
            m.ball((x, y, CLOTH + 0.76), 0.78, made[k], sides=6, rings=4)
        for s in (-1, 1):
            path = [(-1, 7.6), (-1, 1.5), (-0.93, 0.75), (0.93, 0.75), (1, 1.5), (1, 7.6)]
            m.tube([(s * 9.6, u * 17, q) if runners else (u * 9.6, s * 17, q) for u, q in path], 0.7, leg, sides=7, caps=False)
        finish(m, 1024, 4.0)
    return build


def cue_rack():
    mat = surface("cue-rack")
    back = mat("back", "paint", 0x5D2C34, 0.6, bevel=0.1)
    wood = mat("frame", "paint", 0x7A5232, 0.42, custom=grain(0x5E3C22, (0.25, 2.4, 2.4)), bevel=0.12)
    butt = mat("butt", "paint", 0x967159, 0.3, bevel=0.05)
    shaft = mat("shaft", "paint", 0xC2A070, 0.3, custom=grain(0xA68452, (2.6, 2.6, 0.16)))
    tip = mat("tip", "grip", 0x758ECF, 0.8)
    m = Mesh("cue-rack")
    # The back stands against the wall.
    slab(m, (-5.0, 1.0, 1.1), (5.0, 1.42, 26.8), back)
    slab(m, (-5.8, -1.3, 0), (5.8, 1.5, 1.1), wood)
    slab(m, (-5.8, -1.7, 0), (5.8, -1.2, 2.4), wood)
    slab(m, (-5.4, -1.0, 26.8), (5.4, 1.5, 28.2), wood)
    slab(m, (-5.2, -0.75, 15.2), (5.2, 1.0, 16.5), wood)
    for i in range(4):
        x = -3.9 + 2.6 * i
        m.lathe([(1.1, 0.92), (10, 0.76)], butt, axis="z", at=(x, -0.1, 0), sides=8, caps=False)
        m.lathe([(10, 0.76), (28.4, 0.46)], shaft, axis="z", at=(x, -0.1, 0), sides=8, caps=False)
        m.lathe([(28.4, 0.46), (28.9, 0.44), (29.1, 0.3)], tip, axis="z", at=(x, -0.1, 0), sides=8)
    finish(m)


MODELS = {
    "pool-table": entry(table("pool-table", GREEN, "break"), ["05F150", "05F151", "10F200", "10F201"], "underside", "far side", "places of the balls"),
    "pool-table-full-frame": entry(table("pool-table-full-frame", GREEN, "frame"), ["05F152", "05F153", "08F182", "08F183", "10F202", "10F203"], "underside", "far side", "places of the balls"),
    "brown-pool-table": entry(table("brown-pool-table", BROWN), ["35F182", "35F183"], "underside", "far side"),
    "brown-pool-table-runners": entry(table("brown-pool-table-runners", BROWN, runners=True), ["35F184", "35F185"], "underside", "far side"),
    "cue-rack": entry(cue_rack, ["05F154", "05F155", "10F204"], "back"),
}

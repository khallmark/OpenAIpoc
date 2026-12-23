"""Slot machines in wooden cases, with three big buttons and a lever on the
player's right. One facing has a white door below and the other a dark grille; the
People Tubes have both in maroon."""

from arcade_gym_parts import *

USES = ["arcade_gym_parts.py"]
W = 7.5
LOOK = dict(case=0x641508, streak=0x460D06, console=0xC7CBC7, inset=0xD7D7DB, bezel=0xB6B6B6, button=0xBE8651, screen=0x647CC4, bright=0xDDE4F2, dim=0x4A4F6A, sign=0xE7CF5D)
MAROON = dict(case=0x580402, streak=0x3E0201)


def machine(name, grille=False, **change):
    look = LOOK | change

    def build():
        mat = surface(name)
        case = mat("case", "paint", look["case"], 0.62, custom=grain(look["streak"], (2.4, 2.4, 0.14), 0.7), bevel=0.2)
        trim = mat("trim", "paint", 0xBE8651, 0.38, custom=grain(0x9C6A3A, (0.3, 2.4, 0.3)), bevel=0.12)
        console = mat("console", "paint", look["console"], 0.35, bevel=0.2)
        bezel = mat("bezel", "trim", look["bezel"], 0.35, 0.4, bevel=0.06)
        button = mat("button", "paint", look["button"], 0.25)
        panel = mat("panel", "dark", 0x1C1810, 0.6, bevel=0)
        arm = mat("arm", "trim", 0x2C7080, 0.28, 0.7, bevel=0.06)
        red = mat("knob", "paint", 0xCB1C0C, 0.2)
        inks = {k: mat(f"{key}", "glow", look[key], glow=g) for k, key, g in (("b", "screen", 0.8), ("w", "bright", 1.0), ("d", "dim", 0.6))}
        inks["y"] = mat("sign", "glow", look["sign"], glow=1.0)
        m = Mesh(name)
        m.prism([(6.8, 0), (-5, 0), (-5, 28.1), (-4.4, 28.9), (6.4, 28.9), (6.8, 28.1)], -W, W, case, axis="x", bevel=0)
        slab(m, (-W, -6.2, 0), (W, -4.9, 9.1), trim)
        m.prism([(-4.8, 9), (-6.2, 9), (-8, 10.3), (-8, 12.9), (-5.4, 16.3), (-4.8, 16.3)], -W - 0.25, W + 0.25, console, axis="x", bevel=0)
        xf, n = slope((-6.2, 0.25), (-6.2, 8.8))
        with moved(m, xf):
            if grille:
                dark, slat = mat("grille", "dark", 0x202020, 0.6, bevel=0), mat("slat", "plate", 0x7C8084, 0.4, 0.5, bevel=0.06)
                quad(m, 1.3 - W, 1 - n, W - 1.3, n - 1, dark, 0.05)
                for i in range(5):
                    y = 1.6 - n + 1.3 * i
                    slab(m, (-5.4, y, 0), (5.4, y + 0.6, 0.3), slat)
            else:
                door, inset = mat("door", "paint", 0xE8E8E6, 0.35, bevel=0.08), mat("inset", "paint", look["inset"], 0.4, bevel=0)
                slab(m, (1.3 - W, 1 - n, 0), (W - 1.3, n - 1, 0.3), door)
                quad(m, -4.6, 1.8 - n, 4.6, n - 1.8, inset, 0.36)
        xf, n = slope((-8, 12.9), (-5.4, 16.3))
        with moved(m, xf):
            for x in (-4.4, 0, 4.4):
                slab(m, (x - 1.7, -1.5, 0), (x + 1.7, 1.5, 0.22), bezel)
                m.lathe([(0.2, 1.25), (0.55, 1.2), (0.85, 0.7)], button, axis="z", at=(x, 0, 0), sides=10)
        xf, n = slope((-5, 16.5), (-5, 27.9))
        with moved(m, xf):
            rim(m, W - 0.1, n - 0.1, 1.1, 0.7, trim)
            picture(m, 6.3, n - 1.1, ["bbwbbb", "bwwbyb", "bdbbwb", "dbybbd"], inks, 0.2)
        # The lever runs in a dark panel.
        with moved(m, Matrix(((0, 0, 1, W), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))):
            quad(m, -4.2, 3, 6, 26.5, panel, 0.06)
        slab(m, (W, -1.6, 10.3), (W + 0.75, 1, 13.4), arm)
        m.tube([(W + 0.95, -0.3, 11.8), (W + 1.1, -0.5, 21.2)], 0.42, arm, sides=7)
        m.ball((W + 1.1, -0.5, 21.9), 1.2, red, sides=10, rings=7)
        finish(m)
    return build


MODELS = {
    "slot-machine": entry(machine("slot-machine"), ["08F190", "10F210", "28F164"], "back", "left side"),
    "slot-machine-grille": entry(machine("slot-machine-grille", True, console=0x969696, button=0xCB1C0C), ["05F149", "08F191", "28F165"], "back", "right side"),
    "maroon-slot-machine": entry(machine("maroon-slot-machine", inset=0xDBC7B6, **MAROON), ["35F188"], "back", "left side"),
    "maroon-slot-machine-grille": entry(machine("maroon-slot-machine-grille", True, console=0x305D92, bezel=0x344171, button=0xCB1C0C, screen=0x24283A, bright=0x6E7080, dim=0x14161E, sign=0x8A7A44, **MAROON), ["35F189"], "back", "right side"),
}

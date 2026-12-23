"""Long, low cabinets: the painted sideboard (05F128 to 05F131), the one with
sliding doors (14F68 and 15F139 to 15F142) and the plank sideboard (14F120 to
14F123), with its wrecked copy in the slums (28F175 to 28F178)."""

from cabinet_parts import *

USES = ["cabinet_parts.py"]


def button(p, x, d, z, r, mat):
    """A round knob, domed by its baked normals."""
    p.loft([[(a, y, b) for a, b in ring(7, q * r, x, z)] for q, y in ((1, d), (0.6, d + 1.05 * r))], mat, (False, True), True)


def painted(p, M, name):
    """Two doors and a bank of drawers between wooden ends."""
    M.paintwork("top", 0x8AAEDB, 0x6E92C4, 0.35)
    M.paintwork("front", 0x4D8ADB, 0x3A70C0, 0.35)
    M.paintwork("line", 0x2861D3, 0x1C479E, 0.4)
    M.timber("wood", 0x8A6440, 0x5E4026, "h")
    M.steel("knob", 0xDBDFE7, 0.2)
    D = 14
    p.board((-23.9, 0, 10.2), (23.9, D + 0.9, 11), M.top)
    p.board((-22, 0.4, 0.9), (22, D - 0.8, 10.2), M.line, "lrbt")
    for s in (-1, 1):
        for y in (0.6, D - 0.5):
            x = s * 22.5
            p.board((x - 0.6, y - 0.6, 0), (x + 0.6, y + 0.6, 10.2), M.wood, "bt")
        a, b = sorted((s * 22, s * 22.7))
        p.board((a, 1.2, 0.9), (b, D - 1.1, 10.2), M.wood, "kfbt" + ("r" if s < 0 else "l"))
        a, b = sorted((s * 8, s * 21.8))
        p.front(a, 1.3, b, 9.9, D - 0.8, M.front, 0.55, 0.3)
        button(p, s * 10, D - 0.4, 5.4, 0.9, M.knob)
    for z in (1.3, 4.25, 7.2):
        p.front(-7.6, z, 7.6, z + 2.7, D - 0.8, M.front, 0.5)
        button(p, 0.9, D - 0.3, z + 1.35, 0.85, M.knob)


def sliding(p, M, name):
    """Two gray doors in two tracks leave one end open."""
    L, D = 17.5, 13.4
    M.own("top", "claw", 0x59829A, 0.22, 0.0, custom=marble(0xC3DBEB, 0x3F667E))
    M.timber("wood", 0xD3AE86, 0xA98260)
    M.timber("leg", 0x654934, 0x452F20, "h")
    M.paintwork("door", 0x929292, 0x7C7E80, 0.45)
    M.own("rail", "dark", 0x515555, 0.5, 0.3)
    M.steel("handle", 0x9DB6D6, 0.25)
    M.hollow("inside", 0x3A2216)
    for x in (-L + 0.7, L - 0.7):
        for y in (1, D - 0.7):
            p.board((x - 0.55, y - 0.55, 0), (x + 0.55, y + 0.55, 1.9), M.leg, "bt")
    p.casing((-L, 0, 1.9), (L, D, 8.9), M.wood, M.inside, [(-L + 0.9, 2.7, L - 0.9, 8.6, 12.6)])
    p.board((-L - 0.9, 0, 8.9), (L + 0.9, D + 1.1, 9.6), M.top)
    # One door runs behind the other.
    for x, X, y, at in ((-9.6, 6, D - 1.2, -8.2), (5.4, L - 0.95, D - 0.7, L - 2)):
        p.board((x, y, 2.75), (X, y + 0.45, 8.55), M.door, "btk" if x > 0 else "bt")
        p.board((x, y + 0.45, 2.75), (x + 0.5, y + 0.6, 8.55), M.rail, "kbt")
        p.board((at - 0.45, y + 0.45, 4.9), (at + 0.45, y + 0.8, 6.3), M.handle, "k")


def plank(gap=None):
    """Boards edged in white, and two sliding doors; `gap` is the open bay's
    right end. Without it the sideboard is wrecked: planks are missing and one
    leans in the bay."""
    def draw(p, M, name):
        L, D, H, worn = 22, 14.8, 9.3, gap is None
        light, pale, dark, trim, inside = (0xA0612F, 0x82573A, 0x4E311E, 0x9A7F68, 0x1C1D15) if worn else (0xCDA862, 0xDDBB93, 0x9C7540, 0xEDEBE6, 0x553C2A)
        custom = lambda across, along, start: planks(pale, dark, 3.8, across, along, start)
        M.own("top", "paint", light, 0.6, 0.0, custom=custom("d", "x", -7.4))
        M.own("end", "paint", light, 0.6, 0.0, custom=custom("d", "h", -7.4))
        M.own("door", "paint", light, 0.6, 0.0, custom=planks(pale, dark, 3.4, "x", "h", 0.4))
        M.timber("back", 0x71593C if worn else 0xBA9669, dark)
        M.own("trim", "white.paint", trim, 0.5, 0.0, bevel=0.1, **(dict(custom=chipped(0x5A4030, 0.4)) if worn else {}))
        M.hollow("inside", inside)
        left = -15 if worn else gap
        p.casing((-L, 0.1, 0), (L, D, H - 0.1), M.back, M.inside, [(-L + 0.7, 0.8, L - 0.7, H - 0.9, D - 1)], "tlr")
        p.board((-L, 0, H - 0.1), (L, D + 0.4, H), M.top, "lrb")
        for s, hide in ((-1, "rkfbt"), (1, "lkfbt")):
            a, b = sorted((s * L, s * (L + 0.05)))
            p.board((a, 0, 0), (b, D, H), M.end, hide)
            for y in (0, D):
                p.board((s * L - 0.45, y, 0), (s * L + 0.45, y + 0.6, H + 0.06), M.trim, "b")
            for z in (0, H - 0.45):
                p.board((s * L - 0.45, 0.6, z), (s * L + 0.45, D, z + 0.51), M.trim, "kfb")
        for z in (0.2, H - 0.45):
            p.board((-L + 0.45, D, z), (L - 0.45, D + 0.5, z + 0.5), M.trim, "lrk")
        seam = 1.2 if worn else gap + 11
        for x, X, y, lost in ((left, seam, D - 1, 1), (seam, L - 0.7, D - 0.5, 3)):
            if not worn:
                p.board((x, y, 0.8), (X, y + 0.4, H - 0.9), M.door, "btkr" if X > seam else "btr")
                continue
            count = round((X - x) / 3.4)
            w = (X - x) / count
            for i in range(count):
                if i != lost:
                    p.board((x + i * w + 0.05, y, 0.8), (x + (i + 1) * w - 0.05, y + 0.4, H - 0.9), M.door, "bt")
        if worn:
            p.slice([(-19.8, 0.8), (-18.6, 0.8), (-16, 6.4), (-17, 6.7)], D - 1.6, D - 1.2, M.door)
            return
        M.own("knob", "claw", 0xE0702C, 0.3, 0.0, bevel=0)
        p.board((gap - 0.4, D - 0.6, 0.7), (gap + 0.3, D + 0.3, H - 0.45), M.trim, "kbt")
        for x, y in ((gap + 1.8, D - 0.6), (L - 2.4, D - 0.1)):
            button(p, x, y, 6.1, 1, M.knob)
    return draw


MODELS = models({
    "painted-sideboard": prop(painted, ["05F128", "05F129", "05F130", "05F131", "14F35", "50F100", "50F101"], ["back"]),
    "sliding-door-sideboard": prop(sliding, ["15F141", "15F142"], ["back"]),
    "sliding-door-sideboard-mirrored": prop(sliding, ["14F68", "14F69", "15F139", "15F140"], ["back"], True),
    "plank-sideboard": prop(plank(-6), ["14F120", "14F121"], ["back"]),
    "plank-sideboard-left-bay": prop(plank(-15.5), ["14F122", "14F123"], ["back"]),
    "plank-sideboard-wrecked": prop(plank(), ["28F175", "28F176", "28F177", "28F178"], ["back"]),
})

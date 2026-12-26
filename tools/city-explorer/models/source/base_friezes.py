"""The stone trim of the X-COM base halls: cornices with a framed panel under each
end, and friezes of steps and ramps with a lantern or a pilaster between them.

Sprites 37R53 and 37R55 to 37R61. The pieces join in a row: 57 rises to a post that
53 comes down from, and the pilaster of 56 runs on into the frames of 59 and 61."""

from base_wall_parts import *

USES = NEEDS

STEP, SILL = 1.1, 1.5  # how far the steps and their sill stand out
SHAFT = (12.3, 17)  # the pilaster, and the frame posts above it


def post(k, a, A, H):
    k.bar(a, A, 0, H, STEP, "stone", side="groove")


def sill(k):
    k.bar(L, R, 0, 3.8, SILL, "stone")


def falling(k, _):
    """A post at the left edge, two lower ones and a ramp."""
    k.bar(L, 7.9, 0, 18.2, 0.25, "groove")
    k.bar(7.5, 18.6, 0, 10.4, 0.25, "groove")
    post(k, 0.5, 6.2, TOP)
    post(k, 7.8, 11.7, 18.4)
    post(k, 13.3, 17, 11.2)
    k.panel([(18.5, 0), (R, 0), (R, 5), (20.2, 10.3), (18.5, 10.8)], STEP, "stone")
    sill(k)


def rising(k, _):
    k.panel([(2.5, 0), (9.6, 0), (9.6, 10.8), (8.4, 10.4), (2.5, 4.4)], STEP, "stone")
    k.bar(9, 16, 0, 10.4, 0.25, "groove")
    k.bar(19, R, 0, 18.2, 0.25, "groove")
    post(k, 11, 14.4, 11.2)
    post(k, 16, 19.7, 18.4)
    post(k, 21, 23.6, TOP)
    sill(k)


def pilaster(k, _):
    k.bar(10, 18, 0, 18.6, 0.25, "groove")
    k.panel([(2.6, 0), (10.9, 0), (10.9, 18.9), (9.7, 18.3), (2.6, 4.4)], STEP, "stone")
    k.panel([(17.6, 0), (R, 0), (R, 5), (18.9, 18.3), (17.6, 18.9)], STEP, "stone")
    sill(k)
    k.bar(*SHAFT, 0, TOP, 1.9, "sand", side="shade")


def lantern(k, light):
    """Two shades, one up and one down, on a steel collar with dark vents."""
    k.panel([(2.6, 0), (R, 0), (R, 4.6), (18.4, 10), (9, 10), (2.6, 4.4)], 0.9, "stone")
    sill(k)
    half = [(-5.1, 0), (-3.3, 2.8), (3.3, 2.8), (5.1, 0)]
    ring = lambda by, h: [(13.9 + a * by, d * by, h) for a, d in half]
    k.loft([ring(0.8, 9.6), ring(0.8, 12.6)], "steel")
    for a in (11.9, 13.9, 15.9):
        k.quad(a - 0.6, a + 0.6, 10.3, 11.9, 2.28, "vent")
    for way, foot, tip in ((1, 12, 16.7), (-1, 10, 4.1)):
        k.loft([ring(1.04, foot), ring(1.04, foot + way * 0.5)], "rim")
        light.loft([ring(1, foot + way * 0.5), ring(0.08, tip)], lambda band, j: "shade" if j == 1 else "shade-side", (False, True))


def courses(k, upper, lower):
    """The two courses of the cornice; the upper one stands out further."""
    k.panel(upper, 1.7, "stone")
    k.panel(lower, 1.3, "stone")


UPPER, LOWER = (16.5, 19.9), (11.5, 15.3)


def middle(k, _):
    """The last stone of the upper course is a paler one."""
    courses(k, [(L, UPPER[0]), (19.5, UPPER[0]), (19.5, UPPER[1]), (L, UPPER[1])], [(L, LOWER[0]), (R, LOWER[0]), (R, LOWER[1]), (L, LOWER[1])])
    k.bar(19.5, R, *UPPER, 1.7, "cap")
    k.bar(L, 6.5, 0, 7.6, STEP, "stone")


def frame(k, a, A):
    """A sand-colored strip along the floor and a post up from it, with pale corners."""
    k.bar(a, A, 0, 4, 1.0, "sand", side="shade")
    k.bar(*SHAFT, 0, 10.4, 1.0, "sand", side="shade")
    k.bar(*SHAFT, 0, 4.2, 1.35, "cream")


def left_end(k, _):
    courses(k, [(7.4, UPPER[0]), (R, UPPER[0]), (R, UPPER[1]), (7.4, UPPER[1])],
            [(13, 12.4), (14, LOWER[0]), (R, LOWER[0]), (R, LOWER[1]), (13, LOWER[1])])
    k.panel([(3.2, 17.7), (4.6, UPPER[0]), (7.4, UPPER[0]), (7.4, UPPER[1]), (3.2, UPPER[1])], 1.7, "cap")
    frame(k, SHAFT[0], R)
    k.bar(22.4, R, 0, 4.2, 1.35, "cream")


def right_end(k, _):
    courses(k, [(L, UPPER[0]), (19.1, UPPER[0]), (19.1, UPPER[1]), (L, UPPER[1])],
            [(L, LOWER[0]), (13, LOWER[0]), (14, 12.4), (14, LOWER[1]), (L, LOWER[1])])
    k.panel([(19.1, UPPER[0]), (21.9, UPPER[0]), (23.3, 17.7), (23.3, UPPER[1]), (19.1, UPPER[1])], 1.7, "cap")
    frame(k, L, SHAFT[1])
    k.bar(L, 5.2, 0, 4.2, 1.35, "cream")


STONE = {"stone": ("paint", 0x9B9C94, stone)}
STEPS = {**STONE, "groove": ("dark", 0x26292A, "case")}
SAND = {"sand": ("paint", 0xBFA68E, "case"), "shade": ("paint", 0x928669, "case")}
CAP = {**STONE, "cap": ("paint", 0xC2B4A3, "case")}
FRAME = {**CAP, **SAND, "cream": ("paint", 0xE2DDB8, "case")}
LAMP = {**STONE, "steel": ("plate", 0x8E8E88, "case"), "rim": ("trim", 0xC4B7A2, "case"), "vent": ("dark", 0x2A2C2C, "case"), "shade": ("glow", 0xFBFBF8, 1), "shade-side": ("glow", 0xD3CFC6, 1)}
SIDES = ["how far the stone stands out from the wall"]
MODELS = library(
    base_frieze_falling=fitting("37R53", falling, STEPS, guesses=SIDES),
    base_frieze_rising=fitting("37R57", rising, STEPS, guesses=SIDES),
    base_frieze_pilaster=fitting("37R56", pilaster, {**STEPS, **SAND}, guesses=SIDES),
    base_frieze_lantern=fitting("37R55", lantern, LAMP, guesses=[*SIDES, "the back of the lantern"]),
    base_cornice=fitting("37R58", middle, CAP, guesses=SIDES),
    base_cornice_end_left=fitting("37R61", left_end, FRAME, guesses=SIDES),
    base_cornice_end_right=fitting("37R59", right_end, FRAME, guesses=SIDES),
)

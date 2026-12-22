"""Paint one face: complexion, makeup, brows and lips.

The picture is a front view of the unshaped head, so brow and lip positions
here follow every face shape. `shape.py` sets its
edges."""

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from shape import HIGH, LEFT, LOW, RIGHT

SCALE = 1000
W, H = int((RIGHT - LEFT) * SCALE), int((HIGH - LOW) * SCALE)
X, Y = np.meshgrid(LEFT + (np.arange(W) + 0.5) / SCALE, HIGH - (np.arange(H) + 0.5) / SCALE)
AX = np.abs(X)  # Faces are painted symmetric, then broken up with noise.


def rgb(h):
    return np.array([h >> 16 & 255, h >> 8 & 255, h & 255], float) / 255


def step(a, b, v):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def spot(x, y, rx, ry, turn=0.0):
    """A soft oval, 1 in the middle, on both sides of the face."""
    c, s = np.cos(np.radians(turn)), np.sin(np.radians(turn))
    u, v = AX - x, Y - y
    return np.exp(-(((u * c + v * s) / rx) ** 2 + ((-u * s + v * c) / ry) ** 2))


def curve(points, x):
    """A smooth curve through (x, y) points."""
    p = np.array(points, float)
    t = np.clip(np.searchsorted(p[:, 0], x) - 1, 0, len(p) - 2)
    slope = np.gradient(p[:, 1], p[:, 0])
    h = p[t + 1, 0] - p[t, 0]
    u = np.clip((x - p[t, 0]) / h, 0, 1)
    return (2 * u**3 - 3 * u**2 + 1) * p[t, 1] + (u**3 - 2 * u**2 + u) * h * slope[t] + (3 * u**2 - 2 * u**3) * p[t + 1, 1] + (u**3 - u**2) * h * slope[t + 1]


def noise(seed, size):
    """Smooth noise from 0 to 1; `size` is the blob size in decimetres."""
    r = np.random.default_rng(seed)
    n = max(2, int(1.9 / size))
    im = Image.fromarray((r.random((n, max(2, int(n * W / H)))) * 255).astype("u1")).resize((W, H), Image.BICUBIC)
    return np.asarray(im, float) / 255


LIP_TOP = [(0, 6.697), (0.035, 6.708), (0.075, 6.722), (0.12, 6.704), (0.18, 6.662), (0.225, 6.630), (0.256, 6.608)]
LIP_LOW = [(0, 6.492), (0.06, 6.494), (0.12, 6.510), (0.18, 6.545), (0.225, 6.582), (0.256, 6.608)]
LID_TOP = [(0.20, 7.272), (0.23, 7.303), (0.27, 7.324), (0.32, 7.331), (0.37, 7.325), (0.41, 7.309), (0.437, 7.286)]
LID_LOW = [(0.20, 7.272), (0.24, 7.252), (0.29, 7.242), (0.34, 7.240), (0.39, 7.250), (0.42, 7.266), (0.437, 7.286)]


def brows(look, seed):
    """Draw each brow hair as its own stroke, four times enlarged."""
    r = np.random.default_rng(seed)
    im = Image.new("L", (W * 2, H * 2), 0)
    d = ImageDraw.Draw(im)
    x0, x1 = look.get("from", 0.115), look.get("to", 0.475)
    y0, arch, y1 = look.get("y", (7.455, 7.525, 7.475))
    peak = look.get("peak", 0.66)
    wide = look.get("wide", 0.040)
    at = lambda x: ((x - LEFT) * SCALE * 2)
    for side in (-1, 1):
        for _ in range(int(520 * look.get("full", 1))):
            t = r.beta(1.05, 1.15)
            mid = curve([(0, y0), (peak * 0.5, y0 + (arch - y0) * 0.62), (peak, arch), (1, y1)], np.array([t]))[0]
            half = wide * (0.62 + 0.55 * np.sin(np.pi * min(1, t * 1.35 + 0.12)) - 0.62 * t**2.2)
            v = r.uniform(-1, 1)
            x, y = x0 + (x1 - x0) * t, mid + v * half * 0.5
            # Hairs stand up at the nose and lie along the brow at the temple.
            lean = np.radians(np.interp(t, [0, 0.18, 0.5, 1], [78, 52, 22, -24]) - v * 16 + r.normal(0, 6))
            n = r.uniform(0.026, 0.044)
            p = [(at(side * (x + n * k * np.cos(lean - 0.25 * k))), (HIGH - y - n * k * np.sin(lean - 0.25 * k)) * SCALE * 2) for k in (0, 0.5, 1)]
            shade = int(255 * r.uniform(0.45, 0.95) * min(1, 0.35 + 3.2 * t))
            d.line(p[:2], fill=shade, width=4)
            d.line(p[1:], fill=shade, width=2)
    fine = np.asarray(im.resize((W, H), Image.LANCZOS), float) / 255
    soft = np.asarray(im.resize((W, H)).filter(ImageFilter.GaussianBlur(9)), float) / 255
    return np.clip(fine + 0.55 * soft, 0, 1)


def face(skin, look):
    """Return colour (sRGB) and roughness pictures for one person."""
    base, deep = rgb(skin["base"]), rgb(skin["deep"])
    c = np.broadcast_to(base, (H, W, 3)).copy()
    rough = np.full((H, W), skin.get("rough", 0.46))

    def lay(color, mask):
        nonlocal c
        c += (np.asarray(color) - c) * np.clip(mask, 0, 1)[..., None]

    seed = look.get("seed", 1)
    lay(deep, 0.10 * noise(seed, 0.05) + 0.07 * noise(seed + 1, 0.014) - 0.03)
    # Blood under thin skin: cheeks, nose tip, lids, chin.
    flush = rgb(skin["flush"])
    lay(flush, look.get("blush", 0.34) * spot(0.47, 7.02, 0.20, 0.11, 24))
    lay(flush, 0.22 * np.exp(-((X / 0.11) ** 2 + ((Y - 6.92) / 0.07) ** 2)) + 0.10 * np.exp(-((X / 0.13) ** 2 + ((Y - 6.27) / 0.07) ** 2)))
    lay(flush, 0.18 * spot(0.32, 7.30, 0.17, 0.09))
    lay(deep, 0.20 * spot(0.18, 6.88, 0.022, 0.05, 20))
    if look.get("freckles"):
        r = np.random.default_rng(seed + 9)
        im = Image.new("L", (W, H), 0)
        d = ImageDraw.Draw(im)
        for _ in range(int(520 * look["freckles"])):
            x, y = r.normal(0, 0.30), r.normal(7.05, 0.105)
            s = r.uniform(1.2, 4.2)
            q, p = (x - LEFT) * SCALE, (HIGH - y) * SCALE
            d.ellipse((q - s, p - s * 0.85, q + s, p + s * 0.85), fill=int(r.uniform(60, 190)))
        lay(rgb(skin["freckle"]), 0.62 * np.asarray(im.filter(ImageFilter.GaussianBlur(1.0)), float) / 255)
    if look.get("lines"):
        lay(0.7 * deep, 0.55 * look["lines"] * wrinkles())
    if look.get("stubble"):
        lay(rgb(look["brow_color"]) * 0.8 + 0.2 * deep, look["stubble"] * shadow(seed + 7))
    # Makeup.
    top, low = curve(LID_TOP, AX), curve(LID_LOW, AX)
    span = step(0.17, 0.24, AX) * step(0.53, 0.44, AX)
    if "shadow" in look:
        k = look.get("shadow_strength", 0.45)
        lay(rgb(look["shadow"]), k * span * step(0.105, 0.015, Y - top) * step(-0.02, 0.0, Y - top) * (0.55 + 0.45 * step(0.25, 0.42, AX)))
        lay(rgb(look["shadow"]), 0.35 * k * span * step(-0.035, -0.004, Y - low) * step(0.02, 0.0, Y - low) * step(0.26, 0.40, AX))
    liner, wing = look.get("liner", 0.010), look.get("wing", 0.0)
    ink = rgb(look.get("ink", 0x1B1412))
    lay(ink, 0.95 * step(0.196, 0.24, AX) * step(0.447, 0.436, AX) * step(liner * 1.5, liner * 0.6, Y - top - liner * 0.5 * step(0.25, 0.42, AX)) * step(-0.05, -0.02, Y - top))
    lay(ink, 0.42 * step(0.27, 0.40, AX) * step(0.445, 0.43, AX) * step(-0.012, -0.002, Y - low) * step(0.03, 0.01, Y - low))
    if wing:
        t = (AX - 0.425) / wing
        lay(ink, 0.95 * step(0, 0.08, t) * step(1.0, 0.92, t) * step(1.0, 0.6, np.abs(Y - 7.297 - 0.52 * (AX - 0.425)) / np.maximum(1e-4, 0.013 * (1 - t))))
    hair = np.clip(look.get("brow_strength", 0.85) * brows(look.get("brow", {}), seed + 5), 0, 1)
    lay(rgb(look["brow_color"]), hair)
    # Lips: lit on the lower lip, darker in the corners and along the parting.
    a, b = curve(LIP_TOP, AX), curve(LIP_LOW, AX)
    edge = look.get("lip_edge", 0.007)
    lip = step(-edge, edge, a - Y) * step(-edge, edge, Y - b) * step(0.262, 0.245, AX)
    tint = rgb(look["lips"])
    part = 6.607
    shade = tint * (1 - 0.16 * step(part + 0.05, part, Y) * step(part - 0.02, part, Y))[..., None] + 0.05 * np.exp(-(((Y - 6.545) / 0.022) ** 2 + (X / 0.12) ** 2))[..., None]
    lines = 0.05 * (noise(seed + 3, 0.012) - 0.5)[..., None]
    c += (np.clip(shade + lines, 0, 1) - c) * (look.get("lip_strength", 0.8) * lip)[..., None]
    c *= (1 - 0.55 * np.exp(-((Y - part) / 0.0045) ** 2) * step(0.262, 0.24, AX))[..., None]
    rough += (look.get("lip_rough", 0.3) - rough) * lip
    rough -= 0.08 * np.exp(-((X / 0.10) ** 2 + ((Y - 7.0) / 0.30) ** 2)) + 0.05 * np.exp(-((X / 0.30) ** 2 + ((Y - 7.65) / 0.15) ** 2))
    rough += (0.75 - rough) * hair * 0.6
    return np.clip(c, 0, 1), np.clip(rough, 0.05, 1)


def shadow(seed):
    """Shaved beard: fine dots over the jaw, the same area as `hair.jaw`."""
    line = np.interp(AX, [0, 0.10, 0.24, 0.33, 0.48, 0.60, 0.75], [6.80, 6.83, 6.80, 6.72, 6.76, 6.95, 7.15])
    mouth = np.hypot(AX / 0.285, (Y - 6.605) / 0.118)
    area = step(-0.02, 0.10, line - Y) * step(1.0, 1.25, mouth)
    dots = np.random.default_rng(seed).random((H // 5, W // 5))
    dots = np.asarray(Image.fromarray((dots * 255).astype("u1")).resize((W, H), Image.BICUBIC), float) / 255
    return area * (0.45 + 0.75 * step(0.55, 0.85, dots))


WRINKLES = [
    # Forehead, frown, crow's feet, under the eye, nose to mouth, mouth corner.
    [(0.0, 7.76), (0.20, 7.775), (0.38, 7.75)],
    [(0.0, 7.67), (0.22, 7.685), (0.42, 7.655)],
    [(0.0, 7.59), (0.18, 7.60), (0.34, 7.595)],
    [(0.055, 7.43), (0.050, 7.52)],
    [(0.47, 7.31), (0.56, 7.36)],
    [(0.48, 7.28), (0.58, 7.285)],
    [(0.47, 7.25), (0.56, 7.21)],
    [(0.20, 7.20), (0.28, 7.155), (0.38, 7.165)],
    [(0.18, 6.90), (0.27, 6.78), (0.32, 6.62)],
    [(0.27, 6.59), (0.29, 6.48)],
]


def wrinkles():
    im = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(im)
    for row in WRINKLES:
        for s in (-1, 1):
            d.line([((s * x - LEFT) * SCALE, (HIGH - y) * SCALE) for x, y in row], fill=255, width=7, joint="curve")
    soft = np.asarray(im.filter(ImageFilter.GaussianBlur(5)), float) / 255
    return soft + 0.6 * np.asarray(im.filter(ImageFilter.GaussianBlur(16)), float) / 255


def save(skin, look, stem):
    color, rough = face(skin, look)
    Image.fromarray((color * 255).round().astype("u1")).save(f"{stem}-face.png")
    Image.fromarray((rough * 255).round().astype("u1")).save(f"{stem}-rough.png")

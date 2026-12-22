"""Draw muscle, bone and tendon relief for the whole body.

Two height pictures, front and back, on the unshaped mesh. Like the face
paint, one drawing fits every build; `cut` in `people.py` sets how much of it
shows. Rows are (kind, height, width, points) for one side; both sides match."""

import numpy as np
from PIL import Image

from shape import BODY

SCALE = 110
W, H = int((BODY[1] - BODY[0]) * SCALE), int((BODY[3] - BODY[2]) * SCALE)
X, Y = np.meshgrid(BODY[0] + (np.arange(W) + 0.5) / SCALE, BODY[3] - (np.arange(H) + 0.5) / SCALE)
AX = np.abs(X)

FRONT = [
    # Belly: midline, outer borders, three cross bands, pads between them.
    ("line", -1.0, 0.055, [(0, 3.5), (0, 0.6)]),
    ("line", -0.75, 0.085, [(0.60, 3.35), (0.66, 2.6), (0.62, 1.9), (0.42, 1.0)]),
    ("line", -0.55, 0.05, [(0.05, 2.97), (0.55, 3.03)]),
    ("line", -0.55, 0.05, [(0.05, 2.50), (0.57, 2.53)]),
    ("line", -0.45, 0.05, [(0.05, 2.06), (0.55, 2.06)]),
    ("spot", 0.45, (0.20, 0.17), [(0.32, 3.22)]),
    ("spot", 0.50, (0.20, 0.17), [(0.32, 2.74)]),
    ("spot", 0.45, (0.20, 0.17), [(0.32, 2.28)]),
    ("spot", 0.30, (0.20, 0.35), [(0.28, 1.50)]),
    ("line", -0.40, 0.07, [(0.12, 3.50), (0.60, 3.18), (1.02, 2.72)]),
    ("line", -0.35, 0.05, [(0.92, 3.42), (1.20, 3.22)]),
    ("line", -0.35, 0.05, [(0.90, 3.10), (1.18, 2.92)]),
    ("line", -0.70, 0.08, [(1.28, 1.55), (0.80, 0.80), (0.35, 0.15)]),
    ("line", 0.40, 0.10, [(1.05, 1.95), (1.35, 1.62)]),
    # Collarbones, the notch between them, breastbone, chest and shoulder.
    ("line", 0.85, 0.055, [(0.14, 5.40), (0.60, 5.50), (1.10, 5.62), (1.50, 5.70)]),
    ("line", -0.55, 0.08, [(0.35, 5.64), (0.80, 5.72)]),
    ("line", -0.35, 0.08, [(0.35, 5.33), (1.10, 5.46)]),
    ("spot", -0.80, (0.09, 0.10), [(0, 5.50)]),
    ("line", -0.45, 0.08, [(0, 5.20), (0, 3.80)]),
    ("line", -0.60, 0.08, [(1.32, 5.48), (1.48, 5.05), (1.55, 4.70)]),
    ("line", 0.55, 0.05, [(0.12, 5.50), (0.34, 6.00)]),
    # Arm: shoulder point, biceps, forearm.
    ("line", -0.50, 0.06, [(2.02, 5.30), (2.36, 4.66)]),
    ("line", -0.45, 0.06, [(1.72, 4.98), (2.36, 4.66)]),
    ("line", 0.60, 0.15, [(2.15, 4.78), (2.68, 4.18)]),
    ("line", -0.50, 0.06, [(1.98, 4.62), (2.76, 3.88)]),
    ("line", 0.45, 0.12, [(2.86, 4.02), (3.50, 3.22)]),
    ("line", -0.35, 0.05, [(2.86, 3.80), (3.62, 2.92)]),
    # Thigh: three heads, the crossing tailor's muscle, knee cap.
    ("line", 0.50, 0.24, [(1.36, -0.60), (1.55, -2.40)]),
    ("spot", 0.90, (0.17, 0.34), [(1.24, -2.95)]),
    ("spot", 0.60, (0.15, 0.55), [(1.84, -2.55)]),
    ("line", -0.55, 0.07, [(1.18, -1.20), (1.42, -2.95)]),
    ("line", -0.50, 0.07, [(1.70, -1.10), (1.68, -3.05)]),
    ("line", -0.35, 0.07, [(1.20, 0.40), (0.82, -1.20), (1.00, -2.80)]),
    ("spot", 0.65, (0.18, 0.22), [(1.55, -3.55)]),
    ("line", -0.50, 0.07, [(1.30, -3.35), (1.32, -3.80)]),
    ("line", -0.50, 0.07, [(1.80, -3.35), (1.82, -3.80)]),
    ("line", 0.45, 0.06, [(1.62, -3.85), (1.68, -4.20), (2.10, -6.80)]),
    ("line", -0.40, 0.07, [(1.86, -4.20), (2.24, -6.40)]),
    ("spot", 0.50, (0.14, 0.50), [(1.46, -4.90)]),
]
BACK = [
    ("line", -1.0, 0.09, [(0, 5.30), (0, 1.60)]),
    ("line", 0.55, 0.15, [(0.27, 3.70), (0.25, 1.95)]),
    ("line", -0.50, 0.09, [(0.52, 5.00), (0.60, 4.25), (0.95, 3.95)]),
    ("line", 0.45, 0.08, [(0.60, 4.95), (1.50, 5.32)]),
    ("line", -0.45, 0.09, [(1.18, 3.65), (0.78, 2.55), (0.32, 1.90)]),
    ("spot", -0.90, (0.08, 0.09), [(0.36, 1.78)]),
    ("line", 0.50, 0.16, [(1.90, 5.05), (2.50, 4.50)]),
    ("line", -0.50, 0.06, [(2.12, 4.72), (2.58, 4.22)]),
    ("line", -0.35, 0.05, [(3.05, 3.80), (3.70, 2.95)]),
    ("line", -0.45, 0.08, [(1.36, -1.00), (1.50, -3.05)]),
    ("line", 0.45, 0.10, [(1.18, -2.60), (1.25, -3.50)]),
    ("line", 0.45, 0.10, [(1.82, -2.60), (1.84, -3.50)]),
    ("spot", -0.55, (0.18, 0.22), [(1.55, -3.60)]),
    ("line", -0.70, 0.06, [(1.80, -4.05), (1.92, -5.25)]),
    ("spot", 0.75, (0.17, 0.52), [(1.60, -4.70)]),
    ("spot", 0.65, (0.16, 0.48), [(2.10, -4.60)]),
    ("line", -0.40, 0.07, [(1.55, -5.42), (1.92, -5.24), (2.24, -5.20)]),
    ("line", 0.40, 0.07, [(2.02, -5.80), (2.12, -7.20)]),
]


def draw(rows):
    out = np.zeros((H, W))
    for kind, height, size, points in rows:
        if kind == "spot":
            x, y = points[0]
            out += height * np.exp(-(((AX - x) / size[0]) ** 2 + ((Y - y) / size[1]) ** 2))
            continue
        near, fade = np.full((H, W), 9.0), np.ones((H, W))
        lengths = [np.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(points, points[1:])]
        run, total = 0, sum(lengths)
        for a, b, n in zip(points, points[1:], lengths):
            t = np.clip(((AX - a[0]) * (b[0] - a[0]) + (Y - a[1]) * (b[1] - a[1])) / n**2, 0, 1)
            d = np.hypot(AX - a[0] - t * (b[0] - a[0]), Y - a[1] - t * (b[1] - a[1]))
            along = (run + t * n) / total
            closer = d < near
            near = np.where(closer, d, near)
            # Every stroke swells and dies away, so none ends in a step.
            fade = np.where(closer, np.sin(np.pi * np.clip(0.12 + 0.76 * along, 0, 1)), fade)
            run += n
        out += height * fade * np.exp(-((near / size / 1.3) ** 2))
    return out


def save(stem):
    for name, rows in (("front", FRONT), ("back", BACK)):
        Image.fromarray(np.clip((draw(rows) * 0.2 + 0.5) * 65535, 0, 65535).astype("<u2")).save(f"{stem}-{name}.png")

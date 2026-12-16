# /// script
# dependencies = ["opencv-python-headless", "numpy"]
# ///
"""Locate a native DOS terrain crop in source sectors, without the viewer renderer."""
import argparse
import base64
import gzip
import json
from pathlib import Path

import cv2
import numpy as np


def composite(pack, sector, floor, palette):
    w, h, _ = sector['size']
    art = np.frombuffer(base64.b64decode(pack['art']), np.uint8).reshape(-1, 65, 49)
    records = np.frombuffer(base64.b64decode(sector['records']), '<u4')
    canvas = np.zeros(((w+h)*12+40*floor+65, (w+h)*24+49), np.uint8)
    for record in sorted(records.tolist()):
        z, cell = divmod(record >> 10, w*h)
        if z >= floor:
            break
        y, x = divmod(cell, w)
        u, v = (x-y+h)*24, (x+y)*12+(floor-z)*40
        sprite = art[pack['parts'][str(record & 1023)][0]]
        np.copyto(canvas[v:v+65, u:u+49], sprite, where=sprite != 0)
    return palette[canvas]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pack', type=Path)
    parser.add_argument('frame')
    parser.add_argument('floor', type=int)
    parser.add_argument('crop', nargs=4, type=int, metavar=('X','Y','W','H'))
    args = parser.parse_args()
    with gzip.open(args.pack) as f:
        pack = json.load(f)
    colors = pack.get('palette') or json.loads(args.pack.with_name('catalog.json').read_text())['palette']
    palette = np.array(colors, np.uint8).reshape(-1, 3)[:, ::-1]
    frame = cv2.imread(args.frame)
    assert frame.shape == (480, 640, 3)
    x, y, w, h = args.crop
    assert 0 <= x < x+w <= 640 and 0 <= y < y+h <= 354
    crop = frame[y:y+h, x:x+w]
    results = []
    for key, sector in pack['sectors'].items():
        if args.floor < 1 or args.floor > sector['size'][2]:
            continue
        image = composite(pack, sector, args.floor, palette)
        if h > len(image) or w > image.shape[1]:
            continue
        scores = cv2.matchTemplate(image, crop, cv2.TM_CCOEFF_NORMED)
        _, peak, _, (u, v) = cv2.minMaxLoc(scores)
        # Screen position of the top left of the sprite at (0,0,0).
        origin = (x-u+sector['size'][1]*24, y-v+args.floor*40)
        results.append((peak, key, origin))
    for score, key, origin in sorted(results, reverse=True):
        print(f'{key} {score:.5f} origin={origin}')


if __name__ == '__main__':
    main()

# /// script
# dependencies = ["opencv-python-headless", "numpy"]
# ///
"""Review gate for the two openings between Cityclean Two's three posts."""
import sys

import cv2
import numpy as np


def check(strip):
    if strip is None or strip.shape != (360, 1920, 3):
        raise ValueError('Expected a native cityclean1.png four-panel strip')
    reference, _, projection, final = np.split(strip, 4, axis=1)
    failed = False
    for x in (95, 116):
        def bright(image):
            return image[174:199, x:x+13].mean(axis=2) > 145

        target = bright(reference)
        if not 0 < target.sum() < target.size:
            raise ValueError('No reference brace or opening, check camera and sprite')
        for name, image in [('projection', projection), ('final', final)]:
            actual = bright(image)
            # A featureless bright panel must fail just like missing diagonals.
            overlap = (actual & target).sum() / (actual | target).sum()
            print(f'{name} x={x}: {actual.sum()} bright vs {target.sum()}, IoU {overlap:.3f}')
            failed |= overlap < 0.25
    return not failed


if __name__ == '__main__':
    if not check(cv2.imread(sys.argv[1])):
        sys.exit('Review 02F221 at Sewage Works 19 (1,23), floor 1')

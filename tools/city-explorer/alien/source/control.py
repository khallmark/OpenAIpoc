"""The Control Chamber of the Alien Dimension city.

    blender -b --python-exit-code 1 -P alien/source/control.py

A wide, thin-lipped shell of wrinkled crimson flesh over a squat body, with
nine arched tentacles and a skirt of roots. The UFOpaedia picture gives the
colours, the grain and the blue flesh round the dark cells under the shell. The
city sprite gives the shape and the places of the ten breathing holes. All
paint is made here; none of it is copied from the game.

Craft collide with every drawn face, so the model stays inside the shape it
replaced. The tables below are that shape's limits. In particular the picture
shows an open gap between shell and body. The old model closed it, so here the
cells, posts and shadow of the gap are a shallow relief on a closed surface.

The scene file stores the paint under every quad as its own padded rectangle,
and shares equal rectangles. So all quads here cover whole cells of 12 or 4
texels in height, a cell with a raised middle still uses one rectangle, and the
underside and limbs repeat their paint.

Coordinates are those of the map: x, y on the ground and h up, in map units.
"""

import math
import struct
import tempfile
import zlib
from pathlib import Path

import bpy
import numpy as np

OUT = Path(__file__).resolve().parent.parent / "models" / "control.glb"
TAU = 2 * math.pi

# Shell radius every 5 degrees.
RIM = [
    101.3, 100.7, 100.0, 100.2, 100.5, 100.2, 99.2, 98.8, 98.8, 98.5, 97.5, 96.8, 97.1, 97.2, 97.1, 96.2, 95.5, 95.4,
    95.6, 95.4, 95.0, 94.9, 94.8, 94.5, 94.5, 94.5, 94.3, 94.3, 94.7, 94.5, 94.6, 94.6, 95.2, 95.1, 95.4, 95.3,
    95.6, 96.1, 96.2, 96.7, 96.7, 97.4, 96.8, 98.2, 98.3, 98.2, 98.7, 98.7, 99.7, 99.7, 99.5, 99.9, 100.7, 100.9,
    101.9, 101.4, 101.5, 101.8, 102.3, 102.6, 102.8, 102.2, 102.8, 102.5, 102.0, 102.3, 102.0, 102.5, 102.5, 102.1, 102.0, 101.5,
]
# Highest top and lowest underside, every 7.5 degrees, at these shares of the
# shell's radius.
SHARES = [0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.94, 0.98]
CEILING = [
    [62.3, 62.2, 62.1, 61.7, 61.1, 60.1, 59.8, 59.1, 56.8, 54.1, 54.8, 53.9, 52.8, 51.2, 49.4, 47.5, 45.5, 43.5, 41.6, 39.9, 38.4],
    [62.3, 62.2, 62.1, 61.8, 61.1, 60.2, 59.6, 58.6, 57.2, 53.4, 54.1, 54.0, 53.0, 51.0, 48.9, 47.1, 46.1, 44.0, 41.9, 39.9, 38.3],
    [62.3, 62.1, 61.9, 61.6, 61.2, 60.4, 59.7, 58.8, 57.9, 56.7, 55.1, 53.2, 51.6, 51.3, 49.5, 46.9, 44.8, 44.4, 42.5, 40.0, 38.2],
    [62.3, 62.1, 61.8, 61.5, 60.9, 60.3, 59.5, 58.6, 57.7, 55.9, 54.5, 50.8, 48.9, 50.3, 48.9, 47.2, 44.8, 43.0, 40.8, 39.3, 37.9],
    [62.3, 62.1, 61.8, 61.4, 60.9, 60.2, 59.6, 58.8, 57.9, 56.9, 55.4, 54.4, 52.1, 50.5, 49.2, 46.8, 42.2, 41.8, 41.5, 39.8, 38.3],
    [62.3, 62.0, 61.8, 61.4, 60.8, 60.1, 59.3, 58.7, 57.6, 56.6, 55.3, 53.7, 52.3, 50.6, 49.1, 47.2, 44.1, 42.4, 40.7, 39.9, 38.1],
    [62.3, 62.0, 61.7, 61.2, 60.6, 60.0, 59.3, 58.6, 57.7, 56.5, 55.2, 53.5, 52.2, 50.0, 48.3, 46.8, 45.1, 43.6, 41.5, 39.9, 37.9],
    [62.3, 62.0, 61.7, 61.2, 60.9, 60.2, 59.3, 58.3, 57.2, 56.3, 54.9, 54.3, 52.0, 49.9, 49.0, 47.8, 45.3, 43.4, 41.3, 40.1, 39.0],
    [62.3, 62.0, 61.6, 61.2, 60.7, 59.9, 58.8, 57.7, 57.0, 56.7, 55.6, 53.3, 52.1, 50.4, 48.3, 45.8, 44.6, 43.7, 41.3, 39.7, 39.2],
    [62.3, 61.9, 61.5, 61.1, 60.6, 59.9, 59.2, 54.6, 54.9, 56.4, 54.9, 53.2, 51.6, 49.6, 48.4, 46.0, 43.9, 42.8, 40.7, 40.2, 38.4],
    [62.3, 61.9, 61.5, 61.2, 60.6, 59.9, 59.3, 56.1, 54.8, 56.5, 54.7, 53.3, 52.2, 50.2, 48.4, 46.8, 45.4, 43.4, 41.7, 39.8, 39.1],
    [62.3, 61.9, 61.5, 61.1, 60.6, 59.8, 59.2, 58.4, 57.2, 56.0, 55.4, 53.1, 51.3, 48.9, 46.7, 46.6, 44.8, 43.2, 40.8, 40.2, 39.0],
    [62.3, 61.9, 61.5, 61.1, 60.5, 59.9, 59.2, 58.3, 57.1, 55.8, 54.8, 53.1, 51.6, 45.8, 45.0, 46.7, 44.2, 42.5, 41.0, 39.7, 38.6],
    [62.3, 61.9, 61.5, 61.1, 60.4, 59.7, 59.0, 58.2, 57.5, 56.1, 54.6, 52.9, 51.6, 50.0, 48.2, 46.4, 44.9, 43.4, 41.7, 40.1, 38.5],
    [62.3, 62.0, 61.4, 61.0, 60.5, 59.7, 59.2, 58.0, 57.0, 56.6, 54.3, 53.1, 51.6, 50.3, 49.2, 47.3, 45.1, 43.3, 41.5, 40.1, 38.4],
    [62.3, 62.0, 61.4, 61.0, 60.4, 59.9, 59.2, 58.0, 57.3, 56.0, 54.6, 53.3, 51.6, 49.8, 48.3, 46.9, 44.7, 43.0, 41.3, 40.2, 38.5],
    [62.3, 62.1, 61.4, 60.9, 60.3, 59.8, 59.1, 58.4, 57.6, 56.4, 55.0, 53.3, 51.9, 50.0, 48.5, 47.1, 44.9, 43.4, 41.6, 39.7, 38.6],
    [62.3, 62.1, 61.3, 60.9, 60.4, 59.7, 58.9, 58.2, 57.5, 56.4, 54.9, 53.3, 51.9, 50.3, 48.7, 47.2, 45.2, 43.3, 41.6, 39.9, 38.1],
    [62.3, 62.0, 61.4, 60.9, 60.3, 59.8, 59.0, 58.4, 57.6, 56.5, 54.9, 53.3, 52.0, 50.3, 48.6, 47.1, 45.4, 43.5, 41.3, 39.8, 38.2],
    [62.3, 62.0, 61.4, 60.9, 60.3, 59.9, 59.1, 58.3, 57.5, 56.2, 54.9, 53.2, 51.8, 49.9, 48.5, 46.9, 44.7, 43.3, 41.3, 39.8, 38.4],
    [62.3, 62.0, 61.4, 61.0, 60.4, 59.9, 59.1, 58.0, 57.4, 55.8, 54.8, 53.5, 51.5, 49.9, 48.1, 47.0, 45.0, 43.0, 41.3, 40.1, 38.5],
    [62.3, 61.9, 61.4, 61.0, 60.5, 59.8, 59.2, 58.0, 57.2, 56.2, 54.3, 53.2, 51.6, 50.0, 48.5, 46.8, 45.1, 43.4, 41.7, 39.8, 38.6],
    [62.3, 61.9, 61.4, 61.0, 60.5, 59.7, 59.1, 58.0, 57.0, 56.5, 54.3, 53.1, 51.5, 50.2, 49.1, 47.3, 45.1, 43.4, 41.5, 39.7, 38.2],
    [62.3, 61.9, 61.5, 61.1, 60.5, 59.7, 59.1, 58.1, 57.3, 56.2, 54.5, 53.0, 51.7, 50.5, 48.9, 46.8, 44.8, 43.1, 41.4, 40.1, 38.9],
    [62.3, 61.9, 61.5, 61.2, 60.5, 59.8, 59.1, 58.2, 57.4, 56.2, 54.8, 53.1, 51.8, 49.5, 48.0, 46.3, 44.8, 43.6, 41.8, 39.9, 38.1],
    [62.3, 61.9, 61.6, 61.2, 60.6, 59.9, 59.2, 58.3, 57.4, 56.0, 54.7, 53.1, 51.6, 48.0, 46.9, 46.6, 45.0, 43.4, 41.3, 39.7, 38.6],
    [62.3, 61.9, 61.5, 61.2, 60.6, 59.9, 59.2, 58.5, 57.2, 56.1, 55.0, 53.0, 51.8, 46.6, 45.8, 47.3, 44.5, 42.7, 41.0, 40.3, 38.2],
    [62.3, 61.9, 61.5, 61.2, 60.6, 59.8, 59.2, 58.5, 57.6, 56.2, 55.3, 52.9, 51.7, 50.9, 48.2, 46.6, 45.0, 42.9, 41.1, 39.6, 38.5],
    [62.3, 62.0, 61.6, 61.3, 60.7, 59.7, 59.5, 58.3, 57.0, 56.5, 55.3, 53.6, 52.0, 51.1, 48.7, 46.6, 45.3, 43.9, 41.4, 40.0, 38.6],
    [62.3, 62.0, 61.6, 61.3, 60.9, 59.8, 59.5, 55.5, 54.8, 56.4, 55.2, 53.5, 52.3, 50.5, 49.0, 46.9, 45.0, 43.4, 41.7, 39.9, 38.7],
    [62.3, 62.0, 61.7, 61.2, 60.8, 59.9, 59.6, 55.4, 54.8, 56.5, 55.5, 53.8, 51.8, 49.9, 48.7, 47.3, 45.4, 43.3, 41.2, 39.8, 38.6],
    [62.3, 62.1, 61.8, 61.3, 60.8, 59.8, 59.2, 56.8, 55.8, 57.0, 55.4, 53.4, 52.4, 50.6, 49.4, 46.6, 44.6, 43.5, 41.3, 39.7, 39.4],
    [62.3, 62.1, 61.8, 61.3, 61.0, 60.3, 59.4, 58.5, 57.5, 56.9, 55.7, 53.9, 52.2, 50.3, 48.4, 45.9, 44.6, 43.2, 41.8, 39.6, 38.6],
    [62.3, 62.1, 61.8, 61.4, 61.1, 60.6, 59.6, 58.7, 57.6, 56.5, 55.3, 54.3, 52.2, 50.2, 49.4, 48.8, 45.6, 44.1, 41.4, 40.3, 38.9],
    [62.3, 62.1, 61.9, 61.4, 60.7, 60.4, 59.6, 58.8, 57.7, 56.7, 55.5, 54.7, 52.6, 50.2, 49.0, 47.8, 45.1, 43.3, 41.2, 39.5, 39.2],
    [62.3, 62.2, 61.9, 61.5, 60.9, 60.3, 59.6, 59.0, 58.1, 56.9, 55.5, 54.1, 52.8, 50.6, 48.9, 47.2, 45.5, 43.3, 42.1, 40.2, 38.5],
    [62.3, 62.2, 62.0, 61.6, 61.1, 60.4, 59.6, 58.8, 57.8, 56.9, 55.4, 53.8, 52.2, 50.8, 48.9, 46.8, 45.7, 44.0, 41.5, 39.8, 38.0],
    [62.3, 62.2, 62.0, 61.7, 61.2, 60.5, 59.7, 59.0, 58.0, 57.1, 56.3, 54.8, 52.7, 51.2, 49.4, 47.6, 45.4, 43.8, 41.3, 39.9, 38.3],
    [62.3, 62.3, 62.0, 61.8, 61.1, 60.5, 59.8, 59.2, 58.2, 57.5, 56.5, 54.8, 52.9, 51.2, 49.3, 47.3, 42.2, 41.1, 41.4, 39.8, 38.3],
    [62.3, 62.3, 62.1, 61.9, 61.2, 60.6, 59.9, 58.9, 58.0, 56.8, 55.2, 54.2, 51.9, 50.5, 49.4, 47.1, 43.8, 43.0, 41.1, 40.0, 38.1],
    [62.3, 62.3, 62.1, 61.9, 61.4, 60.7, 59.9, 59.1, 58.1, 56.4, 55.1, 51.3, 49.4, 49.8, 49.6, 47.6, 45.4, 43.6, 41.2, 39.3, 38.1],
    [62.3, 62.3, 62.2, 62.0, 61.4, 60.6, 60.0, 59.1, 58.1, 56.8, 55.4, 53.3, 51.0, 51.0, 50.2, 47.9, 44.8, 44.0, 41.5, 40.1, 38.4],
    [62.3, 62.3, 62.1, 61.9, 61.2, 60.3, 59.8, 58.8, 57.7, 57.0, 55.7, 54.2, 52.6, 51.4, 49.4, 46.8, 45.0, 44.6, 42.5, 39.7, 38.3],
    [62.3, 62.3, 62.1, 61.9, 61.4, 60.3, 59.7, 58.9, 57.7, 53.6, 54.6, 54.5, 53.0, 51.2, 49.1, 47.3, 46.2, 44.3, 41.8, 40.2, 38.3],
    [62.3, 62.3, 62.0, 61.9, 61.4, 60.3, 60.0, 59.1, 57.2, 54.0, 54.3, 54.4, 53.2, 51.5, 49.7, 47.7, 45.7, 43.8, 41.7, 39.7, 37.9],
    [62.3, 62.3, 62.0, 61.9, 61.1, 60.2, 59.8, 59.1, 57.9, 55.8, 55.4, 54.2, 52.7, 51.2, 49.4, 47.8, 45.6, 43.6, 41.6, 39.9, 38.4],
    [62.3, 62.3, 62.0, 61.9, 61.0, 60.1, 59.7, 58.9, 58.2, 57.1, 55.9, 54.2, 52.7, 51.2, 49.4, 47.8, 45.6, 43.8, 42.1, 40.1, 38.2],
    [62.3, 62.2, 62.0, 61.8, 61.0, 60.2, 59.7, 58.9, 58.1, 57.0, 55.8, 54.0, 52.4, 51.2, 49.3, 47.5, 45.7, 44.1, 42.1, 40.2, 38.2],
]
FLOOR = [
    [4.0, 4.0, 4.0, 4.0, 5.6, 7.3, 7.8, 9.2, 11.0, 13.5, 16.2, 18.5, 20.9, 23.2, 25.8, 27.9, 30.1, 31.2, 32.4, 33.2, 34.7],
    [4.1, 4.1, 4.1, 4.1, 5.5, 6.3, 7.6, 8.9, 11.1, 13.0, 16.4, 19.1, 21.5, 24.5, 26.2, 28.3, 30.1, 31.1, 32.1, 33.8, 35.0],
    [3.9, 3.9, 3.9, 3.9, 5.2, 6.9, 8.3, 9.8, 11.1, 13.1, 15.4, 18.8, 21.7, 24.7, 26.7, 28.2, 29.6, 31.1, 32.1, 33.2, 34.9],
    [4.2, 4.2, 4.2, 4.2, 5.2, 6.4, 8.0, 10.0, 12.2, 14.1, 16.4, 18.8, 21.6, 24.4, 26.5, 28.5, 30.0, 31.1, 32.1, 33.8, 35.1],
    [4.1, 4.1, 4.1, 4.1, 5.4, 6.8, 8.3, 10.1, 12.2, 14.5, 16.7, 19.0, 21.9, 24.7, 26.0, 27.6, 29.3, 31.0, 32.0, 33.3, 34.8],
    [3.2, 3.2, 3.2, 3.2, 4.4, 6.2, 8.3, 10.0, 12.1, 14.6, 17.0, 19.6, 22.3, 24.9, 26.7, 28.3, 29.5, 31.2, 32.3, 33.4, 34.8],
    [4.5, 4.5, 4.5, 4.5, 5.2, 6.5, 8.1, 9.9, 11.7, 13.8, 16.2, 18.2, 21.5, 24.2, 26.1, 28.1, 29.9, 31.0, 31.8, 33.2, 34.8],
    [5.2, 5.2, 5.2, 5.2, 5.6, 6.5, 7.8, 9.7, 11.2, 13.4, 16.0, 18.8, 22.0, 24.7, 26.7, 28.4, 29.2, 30.4, 31.8, 33.7, 35.2],
    [4.9, 4.9, 4.9, 4.9, 5.7, 7.0, 8.7, 10.8, 13.0, 15.8, 18.3, 20.7, 23.4, 25.3, 26.2, 28.3, 29.6, 30.7, 31.5, 33.4, 35.2],
    [4.2, 4.2, 4.2, 4.2, 5.5, 7.8, 9.7, 11.6, 13.4, 15.3, 17.4, 19.6, 23.0, 26.3, 27.2, 29.0, 30.0, 30.6, 31.6, 33.3, 35.1],
    [4.6, 4.6, 4.6, 4.6, 6.7, 8.0, 8.6, 9.8, 12.1, 14.6, 17.3, 20.4, 23.5, 25.3, 26.6, 27.9, 29.4, 30.5, 31.6, 33.1, 35.1],
    [5.5, 5.5, 5.5, 5.5, 6.3, 6.5, 7.2, 10.1, 12.8, 14.7, 17.4, 20.4, 22.9, 25.0, 27.0, 28.2, 29.9, 30.5, 31.7, 32.5, 34.6],
    [5.5, 5.5, 5.5, 5.5, 5.6, 5.8, 8.2, 11.1, 12.4, 15.3, 18.2, 20.4, 22.8, 25.0, 26.9, 28.7, 30.0, 30.8, 31.8, 32.6, 34.9],
    [5.5, 5.5, 5.5, 5.5, 5.3, 5.9, 9.0, 10.5, 13.1, 15.1, 17.1, 20.0, 22.7, 25.7, 27.4, 29.0, 30.4, 31.4, 32.3, 32.6, 34.5],
    [5.5, 5.5, 5.5, 5.5, 5.1, 7.3, 9.6, 10.6, 13.2, 15.0, 17.3, 19.9, 23.0, 26.5, 27.0, 28.6, 30.5, 31.6, 32.5, 32.7, 34.6],
    [5.1, 5.1, 5.1, 5.1, 5.2, 8.3, 9.6, 11.3, 12.7, 14.9, 17.2, 20.2, 24.1, 25.7, 27.1, 28.6, 30.2, 31.5, 32.4, 32.8, 34.0],
    [4.5, 4.5, 4.5, 4.5, 5.8, 8.8, 8.9, 11.0, 13.1, 15.0, 17.8, 20.9, 23.1, 24.9, 27.0, 29.0, 30.1, 31.2, 32.3, 32.9, 34.3],
    [4.3, 4.3, 4.3, 4.3, 6.8, 8.9, 8.5, 10.5, 13.3, 15.6, 17.9, 21.0, 23.0, 25.5, 27.3, 28.7, 30.4, 31.9, 32.4, 32.9, 34.1],
    [4.5, 4.5, 4.5, 4.5, 6.0, 8.8, 8.8, 10.9, 13.1, 15.2, 18.0, 20.8, 23.2, 25.3, 27.4, 29.0, 30.2, 31.5, 32.2, 32.6, 33.8],
    [4.7, 4.7, 4.7, 4.7, 5.9, 8.7, 9.2, 11.1, 13.0, 14.9, 17.1, 20.5, 23.1, 25.3, 27.2, 29.1, 30.1, 31.0, 32.3, 33.2, 34.5],
    [5.1, 5.1, 5.1, 5.1, 5.3, 8.2, 9.3, 11.1, 12.6, 14.8, 17.3, 20.5, 23.5, 25.1, 26.4, 28.6, 30.2, 31.3, 32.5, 32.5, 34.2],
    [5.3, 5.3, 5.3, 5.3, 5.1, 7.8, 9.8, 11.0, 13.1, 14.8, 17.5, 20.0, 24.3, 26.1, 27.3, 28.5, 29.9, 31.3, 31.9, 33.1, 34.3],
    [5.6, 5.6, 5.6, 5.6, 5.0, 7.2, 9.7, 10.6, 13.2, 14.9, 17.3, 20.3, 23.3, 26.4, 26.8, 29.2, 30.7, 31.4, 32.0, 32.8, 34.6],
    [5.5, 5.5, 5.5, 5.5, 5.2, 6.8, 9.2, 10.0, 13.0, 14.7, 17.3, 19.8, 22.3, 26.0, 27.2, 28.8, 30.7, 31.7, 32.1, 32.7, 34.3],
    [5.4, 5.4, 5.4, 5.4, 5.3, 6.2, 9.0, 10.8, 12.7, 15.3, 16.8, 20.0, 22.8, 25.1, 27.1, 29.1, 30.3, 31.1, 31.8, 32.6, 34.8],
    [5.1, 5.1, 5.1, 5.1, 5.7, 5.9, 8.5, 10.9, 12.0, 15.1, 17.3, 19.6, 22.8, 25.2, 27.1, 28.8, 30.1, 31.0, 32.3, 32.5, 34.5],
    [5.3, 5.3, 5.3, 5.3, 6.2, 6.1, 7.6, 10.7, 12.3, 14.1, 17.8, 20.3, 22.5, 24.5, 26.8, 28.9, 30.1, 30.8, 31.5, 32.4, 35.2],
    [5.0, 5.0, 5.0, 5.0, 6.2, 6.8, 7.3, 9.8, 12.7, 14.6, 16.7, 20.1, 23.3, 25.1, 26.7, 28.5, 29.9, 30.7, 32.1, 33.2, 35.0],
    [4.4, 4.4, 4.4, 4.4, 6.3, 7.7, 7.5, 9.4, 12.1, 14.4, 17.1, 19.5, 22.5, 25.1, 26.4, 28.0, 29.2, 30.2, 31.2, 32.6, 34.9],
    [4.3, 4.3, 4.3, 4.3, 5.7, 7.7, 9.0, 10.1, 12.1, 13.9, 17.1, 19.9, 23.0, 25.1, 26.2, 27.9, 29.7, 30.7, 32.0, 32.9, 35.1],
    [4.7, 4.7, 4.7, 4.7, 5.2, 7.2, 9.2, 11.0, 12.5, 14.7, 16.4, 18.6, 22.6, 25.7, 27.4, 28.1, 29.3, 30.6, 31.4, 33.0, 34.8],
    [5.0, 5.0, 5.0, 5.0, 5.6, 6.7, 8.3, 10.5, 12.9, 15.3, 17.8, 19.6, 21.9, 24.4, 26.8, 28.3, 29.2, 30.6, 31.5, 33.1, 34.9],
    [4.7, 4.7, 4.7, 4.7, 5.4, 6.7, 7.9, 9.8, 12.3, 14.7, 17.3, 20.1, 23.0, 25.4, 26.3, 27.8, 29.3, 30.6, 31.4, 33.2, 35.2],
    [4.5, 4.5, 4.5, 4.5, 5.3, 6.1, 7.3, 9.1, 11.2, 13.4, 16.0, 18.7, 22.0, 24.9, 26.4, 27.4, 28.3, 30.0, 32.1, 33.5, 35.4],
    [4.1, 4.1, 4.1, 4.1, 5.0, 6.2, 7.8, 9.2, 11.1, 12.8, 14.9, 17.9, 20.6, 23.7, 26.3, 28.2, 29.4, 30.4, 31.8, 33.6, 35.1],
    [3.5, 3.5, 3.5, 3.5, 4.2, 5.5, 7.5, 9.1, 11.0, 13.0, 15.2, 17.9, 20.6, 23.3, 25.5, 27.7, 29.6, 30.9, 31.6, 33.1, 34.8],
    [3.2, 3.2, 3.2, 3.2, 4.1, 5.4, 7.4, 9.4, 11.4, 13.9, 16.3, 18.7, 21.5, 24.3, 26.3, 28.0, 29.7, 31.1, 31.9, 33.2, 34.7],
    [3.4, 3.4, 3.4, 3.4, 4.7, 6.2, 7.7, 9.2, 11.3, 13.7, 16.3, 18.8, 21.6, 24.5, 26.4, 27.7, 29.3, 30.9, 32.1, 33.7, 34.8],
    [3.3, 3.3, 3.3, 3.3, 4.8, 6.2, 7.5, 9.5, 11.5, 13.7, 15.9, 18.4, 20.8, 23.7, 25.7, 27.3, 29.4, 31.2, 32.1, 33.3, 34.7],
    [3.3, 3.3, 3.3, 3.3, 4.6, 5.7, 7.0, 9.0, 11.2, 13.3, 15.7, 18.4, 21.4, 24.1, 26.1, 27.8, 29.5, 30.9, 31.9, 33.4, 35.0],
    [3.4, 3.4, 3.4, 3.4, 4.8, 6.0, 7.8, 9.4, 11.3, 13.5, 16.0, 18.3, 20.6, 23.2, 25.6, 27.8, 29.5, 30.8, 31.7, 33.0, 34.3],
    [3.5, 3.5, 3.5, 3.5, 5.0, 6.5, 7.6, 9.2, 10.7, 12.5, 14.7, 17.5, 21.1, 24.7, 26.7, 28.4, 29.7, 31.0, 32.5, 33.4, 35.0],
    [3.7, 3.7, 3.7, 3.7, 5.0, 6.0, 7.4, 8.5, 10.1, 12.4, 15.3, 18.6, 21.9, 24.6, 25.9, 27.3, 28.9, 30.8, 31.7, 32.8, 34.6],
    [3.7, 3.7, 3.7, 3.7, 4.5, 5.9, 7.2, 8.5, 10.8, 12.8, 15.6, 18.2, 21.0, 24.0, 26.0, 27.8, 29.6, 31.2, 32.3, 33.5, 34.9],
    [3.6, 3.6, 3.6, 3.6, 5.3, 7.8, 7.6, 8.9, 10.5, 12.9, 15.7, 18.5, 21.2, 23.9, 25.7, 28.0, 29.8, 31.2, 32.1, 33.4, 35.0],
    [3.5, 3.5, 3.5, 3.5, 7.0, 8.8, 7.5, 8.5, 10.6, 13.3, 16.0, 18.4, 20.6, 23.2, 25.9, 27.7, 30.1, 31.3, 32.6, 33.3, 34.9],
    [4.9, 4.9, 4.9, 4.9, 7.6, 7.9, 6.9, 8.7, 10.9, 13.4, 15.5, 17.3, 20.2, 23.6, 26.4, 28.3, 29.9, 31.3, 31.9, 32.8, 34.6],
    [4.0, 4.0, 4.0, 4.0, 7.2, 8.8, 7.4, 8.9, 11.1, 13.4, 15.3, 17.6, 20.8, 24.0, 26.1, 28.1, 30.0, 31.1, 31.9, 33.0, 34.8],
]
LIP = 36.5  # height of the shell's edge
HOLLOW = 15.2  # the underside starts here, just above the ground

# Tentacles, forks and roots: middle x, y, h and radius along each one. The
# first two repeat every 40 degrees.
ARM = [(-63.3, 9.5, 19.6, 4.7), (-65.1, 9.4, 18.8, 4.3), (-67.6, 9.2, 17.6, 4.0), (-70.3, 8.9, 16.2, 3.7), (-72.5, 8.7, 14.7, 3.5), (-73.9, 8.4, 13.0, 3.3), (-74.9, 8.2, 11.1, 3.2),
       (-75.7, 8.0, 9.2, 3.0), (-76.6, 7.6, 7.3, 2.8), (-77.8, 7.1, 5.4, 2.4), (-79.0, 6.5, 3.5, 2.1), (-80.1, 6.0, 1.7, 1.7), (-80.8, 5.6, 0.5, 1.4)]
ARM_TURN = math.radians(171.5)  # direction of the first one
FORK = [(-71.2, 10.7, 14.7, 2.6), (-73.0, 13.0, 13.9, 2.4), (-75.6, 16.1, 12.6, 2.2), (-77.7, 18.9, 10.6, 2.1), (-79.0, 21.0, 7.3, 1.8), (-79.9, 22.8, 3.3, 1.4), (-80.5, 23.9, 0.5, 1.0)]
ROOT_HEIGHTS = [21.2, 18.2, 13.9, 9.8, 6.2, 2.8, 0.5]
ROOT_RADII = [6.4, 5.6, 4.8, 3.9, 3.0, 2.2, 1.3]
# Direction in degrees, then the distance from the middle at each height.
ROOTS = [
    (3.8, 31.7, 32.9, 34.7, 36.5, 38.4, 40.4, 41.8), (12.4, 46.4, 48.2, 50.7, 53.5, 56.4, 59.6, 61.9),
    (23.8, 31.5, 32.5, 34.0, 36.2, 39.8, 44.1, 47.3), (32.5, 30.9, 32.0, 33.5, 35.6, 38.8, 42.4, 45.1),
    (44.8, 44.7, 46.4, 48.9, 51.5, 54.2, 57.0, 59.0), (58.8, 31.7, 32.8, 34.5, 36.5, 39.1, 42.0, 44.1),
    (68.5, 45.3, 47.2, 49.7, 52.2, 54.4, 56.5, 58.0), (76.3, 32.5, 33.8, 35.5, 37.4, 39.3, 41.3, 42.6),
    (89.1, 30.3, 31.3, 32.8, 34.8, 38.0, 41.8, 44.6), (96.2, 46.7, 48.5, 51.2, 53.7, 55.9, 58.1, 59.5),
    (110.4, 47.0, 48.9, 51.4, 54.1, 56.5, 59.1, 60.9), (116.9, 28.5, 29.6, 31.3, 32.7, 34.0, 35.1, 35.8),
    (130.6, 33.5, 34.8, 36.6, 38.5, 40.7, 43.0, 44.5), (142.6, 39.5, 40.9, 42.9, 45.4, 49.1, 53.1, 56.1),
    (153.9, 28.2, 29.3, 30.9, 32.4, 34.0, 35.6, 36.7), (160.7, 31.7, 32.9, 34.4, 36.5, 39.1, 42.0, 44.1),
    (174.5, 28.2, 29.2, 30.6, 32.4, 35.0, 37.7, 39.7), (183.0, 32.3, 33.3, 34.9, 37.2, 40.9, 45.2, 48.3),
    (193.3, 40.1, 41.5, 43.7, 46.1, 49.0, 52.3, 54.6), (204.4, 37.1, 38.4, 40.2, 42.7, 46.5, 50.9, 54.1),
    (213.9, 40.4, 42.0, 44.3, 46.5, 48.3, 50.0, 51.2), (227.2, 41.7, 43.2, 45.4, 48.0, 51.4, 55.3, 58.0),
    (234.6, 41.1, 42.7, 45.0, 47.3, 49.3, 51.4, 52.9), (245.9, 43.8, 45.6, 48.1, 50.4, 52.5, 54.3, 55.6),
    (258.5, 31.5, 32.6, 34.1, 36.3, 39.8, 44.0, 47.0), (266.6, 37.6, 39.1, 41.2, 43.2, 45.0, 46.7, 47.9),
    (275.4, 28.5, 29.4, 30.8, 32.8, 36.2, 40.1, 42.9), (290.4, 37.3, 38.9, 41.0, 43.0, 44.6, 45.9, 46.9),
    (302.8, 39.4, 40.9, 43.1, 45.3, 47.4, 49.4, 50.9), (309.9, 41.3, 42.9, 45.1, 47.5, 50.2, 52.9, 54.9),
    (318.3, 30.8, 31.9, 33.6, 35.4, 37.6, 39.9, 41.7), (330.1, 33.1, 34.4, 36.3, 38.0, 39.6, 41.0, 42.1),
    (339.9, 41.0, 42.5, 44.7, 47.1, 49.8, 52.6, 54.6), (354.5, 42.7, 44.2, 46.4, 49.1, 52.5, 56.4, 59.1),
]

# Breathing holes, read from the sprite: x, y and radius.
PITS = [(2.9, 63.1, 3.6), (-61.9, -15.9, 3.6), (12.1, 33.6, 3.2), (69.9, 41.9, 3.4), (-28.1, -24.1, 3.2), (37.4, -25.9, 3.2), (43.6, 5.1, 3.6), (53.9, 21.1, 3.3), (26.1, -80.4, 3.2), (31.1, -55.4, 3.0)]
# Low mounds that the grain flows round: x, y, radius and height.
WARTS = [(17.6, -73, 8, 1.4), (62.5, 47, 7, 1.0), (-52, -30, 8, 1.0), (10, 72, 9, 1.0), (47.4, 70, 7, 1.1), (69.4, 24.6, 7, 1.0), (43.1, -62.9, 8, 1.0), (-34.1, -80, 8, 1.0), (-27.9, -62, 8, 1.0),
         (30, 45, 8, .7), (-57, 32, 9, .7), (-34, 52, 10, .7), (-72, 6, 8, .7), (-20, 14, 9, .7), (68, -28, 9, .7), (8, -38, 9, .7)]
CELLS = 20  # dark cells in each of the two rows
POSTS = 20  # posts across the shadow under the shell
TURNS = 4  # the underside's paint repeats this often

SHEET = 1024
VIEW, SCALE = 960, 4.6  # working picture of the top: size and texels per unit
SEGMENTS = 128  # sides of the shell


def rgb(h):
    return np.array([h >> 16, h >> 8 & 255, h & 255], float)


FLESH, PALE, DEEP = rgb(0xA62A34), rgb(0xF49C9E), rgb(0x3A0C16)
VIOLET, BRUISE, INSIDE, GLINT = rgb(0x7C3A72), rgb(0x1D3538), rgb(0x081210), rgb(0x6DB45C)
BLUE, SKY = rgb(0x3F68E0), rgb(0x9CBCFF)


def noise(x, y, z, seed=0):
    """Gradient noise, about -1 to 1."""
    p = np.stack(np.broadcast_arrays(x, y, z)).astype(float)
    cell = np.floor(p).astype(np.int64)
    f = p - cell
    u = f * f * f * (f * (f * 6 - 15) + 10)
    total = 0
    for i in range(8):
        o = (i & 1, i >> 1 & 1, i >> 2)
        h = seed * 0x9E3779B1
        for k in range(3):
            h = ((h ^ (cell[k] + o[k])) * 0x85EBCA6B) & 0xFFFFFFFF
            h = h ^ h >> 13
        h = (h * 0xC2B2AE35 & 0xFFFFFFFF) >> 8
        turn, up = (h & 1023) * TAU / 1024, (h >> 10 & 1023) / 511.5 - 1
        flat = np.sqrt(np.maximum(0, 1 - up * up))
        d = [f[k] - o[k] for k in range(3)]
        w = np.prod([u[k] if o[k] else 1 - u[k] for k in range(3)], axis=0)
        total = total + w * (flat * np.cos(turn) * d[0] + flat * np.sin(turn) * d[1] + up * d[2])
    return total * 1.6


def cloud(x, y, z, seed=0, octaves=3):
    return sum(noise(x * 2**i, y * 2**i, z * 2**i, seed + i) / 2**i for i in range(octaves)) / (2 - 2**(1 - octaves))


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    return a + (b - a) * np.clip(t, 0, 1)[..., None]


def spline(rows, x):
    """Smooth lines through the columns of rows at x, which counts columns."""
    i = np.clip(np.floor(x).astype(int), 0, rows.shape[-1] - 2)
    f = x - i
    p = [np.take_along_axis(rows, np.clip(i + k, 0, rows.shape[-1] - 1)[..., None], -1)[..., 0] for k in (-1, 0, 1, 2)]
    return p[1] + .5 * f * (p[2] - p[0] + f * (2 * p[0] - 5 * p[1] + 4 * p[2] - p[3] + f * (3 * (p[1] - p[2]) + p[3] - p[0])))


def around(table, turn):
    """The rows of a table for each direction, in radians."""
    table = np.asarray(table, float)
    n = len(table)
    x = np.mod(turn, TAU) / TAU * n
    i = np.floor(x).astype(int)
    f = (x - i).reshape(x.shape + (1,) * (table.ndim - 1))
    f = f * f * (3 - 2 * f)
    return table[i % n] * (1 - f) + table[(i + 1) % n] * f


def rim(turn):
    return around(RIM, turn)


def limit(table, turn, t):
    rows = np.concatenate([around(table, turn), np.full(np.shape(turn) + (1,), LIP)], -1)
    return spline(rows, np.interp(t, SHARES + [1.0], range(len(SHARES) + 1)))


def grain(x, y):
    """Coordinates that run with the wrinkles: round the shell, bent by the
    holes and mounds."""
    turn, r = np.arctan2(y, x), np.hypot(x, y)
    r = r + 5 * cloud(x / 30, y / 30, 0, 11) + 9 * (1 - step(8, 48, r)) * cloud(x / 15, y / 15, 0, 12)
    for a, b, size, *_ in PITS + WARTS:
        r = r + 6 * np.exp(-((x - a)**2 + (y - b)**2) / (2.2 * size)**2)
    return turn, r


def ridges(turn, r, count, width, seed):
    """Long wrinkles, 1 on their backs and 0 in the folds between them."""
    return 1 - np.clip(np.abs(noise(np.cos(turn) * count, np.sin(turn) * count, r / width, seed)) * 2.2, 0, 1)


def strands(x, y, q, length, width, seed):
    """Wrinkles of one length that run round the shell."""
    return 1 - np.clip(np.abs(noise(x / length, y / length, q / width, seed)) * 2.2, 0, 1)


def slit(x, y, pit):
    """Distance from a hole in its own size, and the direction from it. The
    holes are ovals that lie along the grain."""
    px, py, size = pit
    turn = math.atan2(py, px)
    out_, along = (x - px) * math.cos(turn) + (y - py) * math.sin(turn), (y - py) * math.cos(turn) - (x - px) * math.sin(turn)
    return np.hypot(out_ / .82, along / 1.22) / size, np.arctan2(out_ / .82, along / 1.22)


def ragged(d, way, pit):
    return d * (1 + .10 * np.cos(3 * way + pit[0]) + .05 * np.cos(7 * way + pit[1]))


def shell(x, y):
    """Height of the shell's top. Ridges, mounds and the lips of the holes
    reach the limit; everything else is cut in between them."""
    turn, r = np.arctan2(y, x), np.hypot(x, y)
    t = r / rim(turn)
    _, q = grain(x, y)
    relief = -.8 * (1 - strands(x, y, q, 26, 14, 21))**2
    for px, py, size, high in WARTS:
        d = np.hypot(x - px, y - py) / size
        relief = relief + high * (.8 * np.exp(-d * d * 1.6) * (1 + .2 * noise(x / 3, y / 3, px)) - np.exp(-d * d * .6))
    for pit in PITS:
        d = ragged(*slit(x, y, pit), pit)
        relief = relief * step(1.2, 2.6, d) - .35 * np.exp(-((d - 2.15) / .5)**2) - 3.6 * (1 - step(.35, 1.2, d))
    return limit(CEILING, turn, t) + relief * (1 - step(.90, .99, t))


def cells(turn, t):
    """Distance from the nearest dark cell, in cell radii, and which it is."""
    best, which = np.full(np.shape(t), 9.0), np.zeros(np.shape(t))
    for row, (share, size) in enumerate(((.475, 4.7), (.565, 4.3))):
        k = np.round(turn / TAU * CELLS - row / 2)
        off = (turn / TAU * CELLS - row / 2 - k) * TAU / CELLS * share * 99
        d = np.hypot(off + .8 * np.sin(k * TAU * .4), (t - share) * 108 - .7 * np.cos(k * TAU * .6)) / (size * (1 + .12 * np.sin(k * TAU * .2)))
        which, best = np.where(d < best, k + 40 * row, which), np.minimum(best, d)
    return best, which


def gap(turn, t):
    """The shadow between body and shell, 0 on the posts that cross it."""
    k = turn / TAU * POSTS + .12 * np.sin(TURNS * turn)
    post = 1 - step(.10, .22, np.abs(k - np.round(k)))
    return step(.605, .640, t) * (1 - step(.700, .745, t)), post


def gills(turn, t):
    wave = np.sin(64 * turn + 2.2 * noise(np.cos(TURNS * turn), np.sin(TURNS * turn), t * 5, 31))
    return step(.72, .78, t) * (1 - step(.93, .99, t)), .5 + .5 * wave


def under(turn, t):
    """Height of the underside. All relief goes up into the solid body."""
    d, _ = cells(turn, t)
    dark, post = gap(turn, t)
    zone, wave = gills(turn, t)
    body = 1 - step(.36, .42, t)
    up = 2.6 * (1 - step(.35, 1.0, d)) * (1 - dark) + 2.4 * dark * (1 - post) + 1.2 * zone * (1 - wave)
    # The tentacles start under the posts, where the surface stays low.
    beside = (np.mod(turn - ARM_TURN + TAU / 18, TAU / 9) - TAU / 18) * t * 99
    up = up * step(4, 8, np.hypot(beside, (t - .645) * 99))
    up = up + .9 * body * (1 - ridges(TURNS * turn, t * 100, 1, 5, 33))
    return limit(FLOOR, turn, t) + up * (1 - step(.95, 1, t))


class Sheet:
    """The texture. Each cell of a grid gets its own rectangle of texels."""

    def __init__(self):
        self.pixels = np.zeros((SHEET, SHEET, 3)) + DEEP
        self.x, self.y, self.low = 2, 2, 2

    def place(self, across, wide, highs, color):
        """Paint a grid of cells. color takes grid coordinates. Returns the
        first texel of every cell."""
        first = np.empty((len(highs), across, 2), int)
        most = (SHEET - 4) // wide
        for start in range(0, across, most):
            n = min(most, across - start)
            for j, high in enumerate(highs):
                if self.x + n * wide > SHEET - 2:
                    self.x, self.y = 2, self.low
                if self.y + high > SHEET - 2:
                    raise ValueError("The sheet is full")
                v, u = np.mgrid[:high, :n * wide] + .5
                self.pixels[self.y:self.y + high, self.x:self.x + n * wide] = color(start + u / wide, j + v / high)
                first[j, start:start + n] = np.stack([self.x + np.arange(n) * wide, np.full(n, self.y)], -1)
                self.low = max(self.low, self.y + high)
                self.x += n * wide
        return first


class Build:
    """Triangles in pairs that share the edge from corner 0 to corner 2."""

    def __init__(self):
        self.points, self.pixels, self.triangles, self.count = [], [], [], 0

    def add(self, points, pixels, faces, outward):
        """faces index points; outward says for a middle which way is out."""
        points = np.array(points, float) * (1, -1, 1)  # Blender's y runs against the map's
        a, b, c = (points[[f[k] for f in faces]] for k in range(3))
        if np.sum(np.cross(b - a, c - a) * (np.array(outward(a * (1, -1, 1)), float) * (1, -1, 1))) < 0:
            faces = [(f[0], *f[:0:-1]) for f in faces]
        for f in faces:
            self.triangles += [[self.count + f[0], self.count + f[k], self.count + f[k + 1]] for k in range(1, len(f) - 1)]
        self.points.append(points)
        self.pixels.append(np.array(pixels, float))
        self.count += len(points)

    def grid(self, points, first, wide, highs, outward, middles=None, keep=None, split=False):
        """Cells between rows of points. split adds a point to the last row,
        where a finer grid follows."""
        P, U, F = [], [], []
        rows, across = len(points) - 1, len(points[0]) - 1
        for j in range(rows):
            for i in range(across):
                if keep is not None and not keep[j, i]:
                    continue
                n = len(P)
                x, y = first[j, i % first.shape[1]]
                P += [points[j][i], points[j][i + 1], points[j + 1][i + 1], points[j + 1][i]]
                U += [(x, y), (x + wide, y), (x + wide, y + highs[j]), (x, y + highs[j])]
                if middles is None:
                    F.append((n, n + 1, n + 2, n + 3))
                    continue
                P.append(middles[j][i])
                U.append((x + wide / 2, y + highs[j] / 2))
                F.append((n + 1, n + 2, n + 4, n))
                if split is not False and j == rows - 1:
                    P.append(split[i])
                    U.append((x + wide / 2, y + highs[j]))
                    F += [(n, n + 4, n + 5, n + 3), (n + 2, n + 5, n + 4)]
                else:
                    F.append((n + 3, n, n + 4, n + 2))
        self.add(P, U, F, outward)


def sample(picture, u, v):
    """Read a picture between its texels. Columns wrap round."""
    u, v = u - .5, np.clip(v - .5, 0, len(picture) - 1.001)
    i, j = np.floor(u).astype(int), np.floor(v).astype(int)
    f, g = (u - i)[..., None], (v - j)[..., None]
    n = picture.shape[1]
    return (picture[j, i % n] * (1 - f) + picture[j, (i + 1) % n] * f) * (1 - g) + (picture[j + 1, i % n] * (1 - f) + picture[j + 1, (i + 1) % n] * f) * g


def between(grid, u, v):
    """Points inside a grid's cells, as the renderer spreads the texture."""
    i, j = (np.minimum(np.floor(a).astype(int), n - 2) for a, n in ((u, grid.shape[1]), (v, grid.shape[0])))
    f, g = (u - i)[..., None], (v - j)[..., None]
    return (grid[j, i] * (1 - f) + grid[j, i + 1] * f) * (1 - g) + (grid[j + 1, i] * (1 - f) + grid[j + 1, i + 1] * f) * g


UP, DOWN = (lambda p: (0, 0, 1)), (lambda p: (0, 0, -1))


def lift(flat):
    """Put points on the shell. Its edge is the edge of the underside."""
    x, y = flat[..., 0], flat[..., 1]
    edge = np.hypot(x, y) > rim(np.arctan2(y, x)) - .02
    return np.concatenate([flat, np.where(edge, LIP, shell(x, y))[..., None]], -1)


def top(out, sheet):
    """The shell from above: rings of cells, with a round patch at each hole."""
    picture = paint_top()
    color = lambda flat: sample(picture, flat[..., 0] * SCALE + VIEW / 2, flat[..., 1] * SCALE + VIEW / 2)
    left = list(PITS)
    zones = [(SEGMENTS // 4, np.linspace(.03, .26, 8)), (SEGMENTS // 2, np.linspace(.26, .515, 11)), (SEGMENTS, np.append(np.linspace(.515, .965, 16), 1))]
    for k, (sides, shares) in enumerate(zones):
        a, t = np.meshgrid(np.arange(sides + 1) * TAU / sides, shares)
        r = t * rim(a)
        flat = np.stack([r * np.cos(a), r * np.sin(a)], -1)
        middle = (flat[1:, 1:] + flat[1:, :-1] + flat[:-1, 1:] + flat[:-1, :-1]) / 4
        keep = np.ones(middle.shape[:2], bool)
        b = (np.arange(sides) + .5) * TAU / sides
        halves = np.stack([np.cos(b), np.sin(b)], 1) * (shares[-1] * rim(b))[:, None]  # corners of the next, finer ring
        for pit in list(left):
            x, y, size = pit
            way, share = math.atan2(y, x) % TAU, math.hypot(x, y) / rim(np.array(math.atan2(y, x)))
            if not shares[0] < share < shares[-1]:
                continue
            left.remove(pit)
            high = 6
            wide = 2 * math.ceil(8.4 / (math.hypot(x, y) * TAU / sides))
            j = min(max(0, round(np.interp(share, shares, range(len(shares)))) - high // 2), len(shares) - 1 - high - (k == 2))
            i = round(way / TAU * sides) - wide // 2
            columns = np.arange(i, i + wide) % sides
            if not keep[j:j + high, columns].all():
                raise ValueError(f"The hole at {x}, {y} meets another")
            keep[j:j + high, columns] = False
            loop = [(j, i + n) for n in range(wide)] + [(j + n, i + wide) for n in range(high)] + [(j + high, i + wide - n) for n in np.arange(0, wide, .5 if k < 2 and j + high == len(middle) else 1)] + [(j + high - n, i) for n in range(high)]
            corners = np.array([flat[b, int(c) % sides] if c % 1 == 0 else halves[math.floor(c) % sides] for b, c in loop])
            hole(out, sheet, color, corners, np.append(0, np.cumsum(np.abs(np.diff(loop, axis=0)).sum(1))) / (2 * (wide + high)), pit)
        first = sheet.place(sides, 12, [12] * len(middle), lambda u, v: color(between(flat, u, v)))
        raised, centers = lift(flat), lift(middle)
        if k == 2:  # flat cells at the edge catch the light evenly
            centers[-1] = (raised[-1, 1:] + raised[-1, :-1] + raised[-2, 1:] + raised[-2, :-1]) / 4
        out.grid(raised, first, 12, [12] * len(middle), UP, centers, keep, lift(halves) if k < 2 else False)
        if k == 0:
            hub = np.stack([flat[0] * 0, flat[0]])
            first = sheet.place(sides, 4, [4], lambda u, v: color(between(hub, u, v)))[0]
            points = lift(hub)
            for i in range(sides):
                x, y = first[i]
                out.add([points[0, 0], points[1, i], points[1, i + 1]], [(x, y), (x, y + 4), (x + 4, y + 4)], [(0, 1, 2)], UP)
    if left:
        raise ValueError(f"No room for the holes {left}")


def hole(out, sheet, color, loop, shares, pit):
    """Fill the loop with rings round a breathing hole. shares says how far
    along the loop each corner is."""
    x, y, size = pit
    way = np.unwrap(slit(loop[:, 0], loop[:, 1], pit)[1])
    turn = math.atan2(y, x)
    even = way[0] + shares * math.copysign(TAU, way[-1] - way[0])
    way = way * .5 + (even + np.mean(way - even)) * .5
    c, s = math.cos(turn), math.sin(turn)
    oval = lambda r: np.stack([x + r * (.82 * np.sin(way) * c - 1.22 * np.cos(way) * s), y + r * (.82 * np.sin(way) * s + 1.22 * np.cos(way) * c)], 1)
    rings = [loop, (loop + oval(1.62 * size)) / 2] + [oval(d * size) for d in (1.62, 1.35, 1.05, .75, .40, .001)]
    flat = np.array([np.concatenate([ring, ring[:1]]) for ring in rings])
    highs = [12, 4, 4, 4, 4, 4, 4]
    first = sheet.place(len(loop), 8, highs, lambda u, v: color(between(flat, u, v)))
    raised = lift(flat)
    raised[1, :, 2] = (raised[0, :, 2] + raised[2, :, 2]) / 2  # an even slope catches the light evenly
    out.grid(raised, first, 8, highs, UP)


def underside(out, sheet):
    shares = np.concatenate([np.linspace(.158, .405, 5), np.linspace(.44, .75, 10), np.linspace(.80, .95, 4), [1]])
    a, t = np.meshgrid(np.arange(SEGMENTS + 1) * TAU / SEGMENTS, shares)
    raised = lambda a, t: np.stack([t * rim(a) * np.cos(a), t * rim(a) * np.sin(a), np.where(t > .999, LIP, under(a, t))], -1)
    mean = lambda g: (g[1:, 1:] + g[1:, :-1] + g[:-1, 1:] + g[:-1, :-1]) / 4
    picture = paint_under()
    highs, n = [12] * (len(shares) - 1), SEGMENTS // TURNS
    turn = lambda u, v: sample(picture, u / n * picture.shape[1], (np.interp(v, range(len(shares)), shares) - .1) / .9 * len(picture))
    out.grid(raised(a, t), sheet.place(n, 20, highs, turn), 20, highs, DOWN, raised(mean(a), mean(t)))


def limb(out, path, first, cell, fit, wrinkle, swirl=None):
    """A tapering limb inside the old one: path holds x, y, h and radius."""
    path = np.array(path, float)
    rings, sides = first.shape[0] + 1, first.shape[1]
    s = np.concatenate([[0, .12], np.linspace(.5, len(path) - 1, rings - 2)])
    c = spline(np.repeat(path.T[:, None], rings, 1), np.repeat(s[None], 4, 0)).T
    c, wide = c[:, :3].copy(), c[:, 3]
    way = np.gradient(c, axis=0)
    way /= np.linalg.norm(way, axis=1)[:, None]
    ahead = (path[-1, :3] - path[0, :3]) * (1, 1, 0)
    ref = ahead / np.linalg.norm(ahead) + (0, 0, 1)
    front = ref - (way @ ref)[:, None] * way
    front /= np.linalg.norm(front, axis=1)[:, None]
    side = np.cross(way, front)
    share = s / s[-1]
    if swirl is not None:
        turn = swirl + share * 3.4
        c += (front * np.cos(turn)[:, None] + side * np.sin(turn)[:, None]) * (wide * .43 * (1 - .75 * share**2))[:, None]
    a = np.linspace(0, TAU, sides + 1)
    bump = 1 - wrinkle * (.5 + .5 * np.cos(np.arange(rings)[:, None] * np.pi)) * (.75 + .25 * np.cos(a))
    radius = (wide * fit * (1 - .2 * step(.85, 1, share)))[:, None] * bump
    radius[0], radius[1], radius[-1] = .01, radius[1] * .45, .01
    points = c[:, None] + radius[..., None] * (np.cos(a)[None, :, None] * front[:, None] + np.sin(a)[None, :, None] * side[:, None])
    points[..., 2] = np.maximum(points[..., 2], .05)
    out.grid(points, first, cell, [12] * (rings - 1), lambda p: p - c[np.argmin(np.linalg.norm(p[:, None] - c[None], axis=2), axis=1)])


def blur(a, size, wrap=False):
    """Two box blurs. Rows may continue round the shell."""
    for _ in range(2):
        for axis in (0, 1):
            n = a.shape[axis]
            pad = [(size + 1, size) if k == axis else (0, 0) for k in (0, 1)]
            total = np.cumsum(np.pad(a, pad, mode="wrap" if wrap and axis else "edge"), axis=axis)
            span = 2 * size + 1
            a = (np.take(total, np.arange(span, span + n), axis) - np.take(total, np.arange(n), axis)) / span
    return a


def shade(color, h, wrap=False, strength=1.0, light=PALE):
    """Darken the folds of a height picture and lighten its ridges."""
    fine, wide = h - blur(h, 2, wrap), blur(h, 1, wrap) - blur(h, 9, wrap)
    low = np.clip(-(fine * 1.5 + wide * .55) * strength, 0, 1)
    high = np.clip((fine * 1.5 + wide * .40) * strength, 0, 1)
    return mix(mix(color, DEEP, low * .85), light, high * .8)


def paint_top():
    v, u = np.mgrid[:VIEW, :VIEW] + .5
    x, y = (u - VIEW / 2) / SCALE, (v - VIEW / 2) / SCALE
    r = np.hypot(x, y)
    inward = np.minimum(1, rim(np.arctan2(y, x)) / np.maximum(r, 1e-6))
    x, y = x * inward, y * inward
    _, q = grain(x, y)
    fold, line, hair = strands(x, y, q, 14, 4.5, 22), strands(x, y, q, 7, 1.7, 41), strands(x, y, q, 3.6, .9, 42)
    patch, tint, warm = cloud(x / 24, y / 24, 3, 51, 4), cloud(x / 34, y / 34, 9, 61), cloud(x / 30, y / 30, 5, 65)
    speck = cloud(x / 1.6, y / 1.6, 1, 71, 2)
    h = shell(x, y) + .5 * fold + .45 * line + .55 * hair + .45 * speck
    for px, py, size, high in WARTS:
        d, way = np.hypot(x - px, y - py) / size, np.arctan2(y - py, x - px)
        # Creases run down the outer slope, as on the big mound in the picture.
        down = step(-.2, .8, np.cos(way - math.atan2(py, px)))
        crease = noise(np.cos(way) * 4.5, np.sin(way) * 4.5, d * .8 + px, 72)
        h = h + high * 1.5 * np.exp(-((d - .7) / .7)**2) * down * crease
    color = mix(np.broadcast_to(FLESH, x.shape + (3,)), rgb(0xB63A2A), step(-.1, .4, warm) * .6)
    color = mix(color, VIOLET, step(.02, .5, tint + .25 * (1 - line) - .1) * .65)
    color = mix(color, rgb(0xE8545A), step(-.05, .40, patch) * (.55 + .3 * line))
    color = mix(color, BRUISE, step(.12, .42, -patch + .25 * (1 - fold) - .1) * (.45 + .45 * (1 - line)))
    color = shade(color, h - blur(h, 24), strength=1.1, light=rgb(0xF46A70))
    for px, py, size, high in WARTS:
        d = np.hypot(x - px, y - py) / size
        color = mix(color, PALE, np.exp(-(d / .9)**2) * high * (.12 + .4 * line))
    for pit in PITS:
        d, way = slit(x, y, pit)
        d = ragged(d, way, pit)
        color = mix(color, BRUISE, (1 - step(1.5, 2.9, d + .9 * patch + .5 * (1 - line))) * .7)
        color = mix(color, PALE, np.exp(-((d - 1.32) / .24)**2) * (.42 + .38 * np.cos(way - pit[1])) * (.5 + .5 * line))
        color = mix(color, INSIDE, 1 - step(.70, 1.10, d))
        color = mix(color, GLINT, np.exp(-((d - .60) / .20)**2) * step(-.3, .8, np.cos(way - pit[0])) * .9)
    return color


def paint_under():
    """One turn's share of the underside, from the middle to the edge."""
    v, u = np.mgrid[:360, :640] + .5
    a, t = u / 640 * TAU / TURNS, v / 360 * .9 + .1
    b = a * TURNS
    r = t * 99
    line, hair = ridges(b, r, 2.2, 2.6, 81), ridges(b, r, 5, 1.3, 82)
    spread = cloud(np.cos(b) * .8, np.sin(b) * .8, r / 24, 83)
    d, which = cells(a, t)
    dark, post = gap(a, t)
    zone, wave = gills(a, t)
    h = under(a, t)
    h = -(h - limit(FLOOR, a, t)) + .6 * line * (1 - zone) + .35 * hair
    color = mix(np.broadcast_to(FLESH * .92, t.shape + (3,)), VIOLET, step(0, .6, spread) * .5)
    glow = step(.33, .44, t + .05 * spread) * (1 - step(.60, .66, t))
    color = mix(color, BLUE, glow * (.88 + .3 * spread))
    color = mix(color, SKY, glow * step(-.1, .5, spread) * .5)
    color = shade(color, h, True)
    color = mix(color, SKY, glow * np.exp(-((d - 1.14) / .24)**2) * .9)
    color = mix(color, rgb(0x070A1A), 1 - step(.55, .98, d))
    color = mix(color, SKY, np.exp(-((d - .62) / .12)**2) * step(.3, 1, np.sin(which * TAU * .4)) * .35)
    color = mix(color, rgb(0x12060C), dark * (1 - post) * .9)
    color = mix(color, PALE, dark * post * np.clip(line, 0, 1) * .35)
    color = mix(color, DEEP, zone * (1 - wave) * .75)
    color = mix(color, rgb(0x200A10), (1 - step(.10, .26, t)) * .8)
    return color


def paint_limb(kind, seed):
    """A limb unrolled: round it to the right, towards its tip downwards."""
    around_, along = {"arm": (4.6, 48), "fork": (2.6, 30), "root": (2.0, 20)}[kind]
    v, u = np.mgrid[:256, :96] + .5
    a, s = u / 96 * TAU, v / 256
    x, y, z = np.cos(a), np.sin(a), s * along
    bend = z + 1.2 * noise(x, y, z / 5, seed)
    ring = 1 - np.clip(np.abs(noise(x * .7, y * .7, bend / 1.5, seed + 1)) * 2.2, 0, 1)
    cord = 1 - np.clip(np.abs(noise(x * 2.2, y * 2.2, z / 9, seed + 2)) * 2.2, 0, 1)
    speck = cloud(x * around_, y * around_, z, seed + 3)
    tall = (.8 * ring + .7 * cord if kind != "root" else .3 * ring + 1.0 * cord) + .3 * speck
    color = mix(np.broadcast_to(FLESH, u.shape + (3,)), VIOLET, step(.1, .7, noise(x, y, z / 8, seed + 5)) * .5)
    color = shade(color * (.86 + .22 * x)[..., None], tall, True)
    color = mix(color, PALE, step(.45, .95, x + .25 * speck) * (.40 if kind != "root" else .2))
    color = mix(color, PALE, step(.72, 1, s) * .35)
    return mix(color, DEEP, (1 - step(.0, .22, s)) * .6)


def png(sheet):
    """An 8-bit RGB PNG with the 16 levels per colour that the scene keeps."""
    grit = np.random.default_rng(3).uniform(-3, 3, sheet.shape[:2])[..., None]
    data = np.uint8(np.clip(np.round((sheet + grit) / 17), 0, 15) * 17)
    rows = np.concatenate([np.zeros((len(data), 1), np.uint8), data.reshape(len(data), -1)], 1).tobytes()
    chunk = lambda kind, body: struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", SHEET, SHEET, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(rows, 9)) + chunk(b"IEND", b"")


def shapes(sheet):
    out = Build()
    top(out, sheet)
    underside(out, sheet)
    cells = {}
    for kind, sides, rings, wide, count in (("arm", 10, 21, 8, 3), ("fork", 8, 13, 8, 2), ("root", 5, 7, 8, 4)):
        for i in range(count):
            picture = paint_limb(kind, 100 + 10 * i + ord(kind[0]))
            cells[kind, i] = sheet.place(sides, wide, [12] * rings, lambda u, v: sample(picture, u / sides * 96, v / rings * 256))
    for i in range(9):
        c, s = math.cos(i * TAU / 9), math.sin(i * TAU / 9)
        turned = lambda path: [(x * c - y * s, x * s + y * c, h, r) for x, y, h, r in path]
        limb(out, turned(ARM), cells["arm", i % 3], 8, .91, .07)
        limb(out, turned(FORK), cells["fork", i % 2], 8, .88, .07)
    for i, (way, *far) in enumerate(ROOTS):
        c, s = math.cos(math.radians(way)), math.sin(math.radians(way))
        # A root starts just inside the body, so its hidden end is short.
        first = 1 if far[2] > 42 else 2
        path = [(r * c, r * s, h, w) for r, h, w in zip(far, ROOT_HEIGHTS, ROOT_RADII)][first:]
        for k in range(3):
            limb(out, path, cells["root", (i + k) % 4], 8, .46, .08, swirl=i * 1.3 + k * TAU / 3)
    return out


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sheet = Sheet()
    built = shapes(sheet)
    points, pixels = np.concatenate(built.points), np.concatenate(built.pixels)
    mesh = bpy.data.meshes.new("control")
    mesh.from_pydata(points.tolist(), [], built.triangles)
    where = np.empty(len(mesh.loops), np.int64)
    mesh.loops.foreach_get("vertex_index", where)
    uv = pixels[where] / SHEET
    mesh.uv_layers.new(name="UVMap").data.foreach_set("uv", np.column_stack([uv[:, 0], 1 - uv[:, 1]]).ravel())
    with tempfile.TemporaryDirectory() as folder:
        file = Path(folder) / "paint.png"
        file.write_bytes(png(sheet.pixels))
        image = bpy.data.images.load(str(file))
        image.pack()
    material = bpy.data.materials.new("flesh")
    nodes = material.node_tree.nodes
    look = nodes["Principled BSDF"]
    look.inputs["Roughness"].default_value = .55
    look.inputs["Metallic"].default_value = 0
    texture = nodes.new("ShaderNodeTexImage")
    texture.image = image
    texture.interpolation, texture.extension = "Closest", "EXTEND"
    material.node_tree.links.new(texture.outputs["Color"], look.inputs["Base Color"])
    mesh.materials.append(material)
    thing = bpy.data.objects.new("control", mesh)
    thing.location = (103, -269, 0)  # its place beside the other organisms
    bpy.context.collection.objects.link(thing)
    bpy.context.view_layer.objects.active = thing
    thing.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(OUT), export_format="GLB", export_normals=False, export_apply=True)
    print(f"control: {len(mesh.polygons)} triangles, texture filled to row {sheet.low}, {OUT.stat().st_size} bytes")


main()

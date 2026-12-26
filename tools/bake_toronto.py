#!/usr/bin/env python3
# /// script
# dependencies = ["numpy", "pillow", "pyproj", "pyshp", "scipy", "shapely"]
# ///
"""Pack what is left of Toronto around Mega-Primus for the live3d mod.

  uv run tools/bake_toronto.py CENTRELINE.gpkg MASSING.shp tools/city-explorer/scenes/toronto.bin [preview.png]

Both inputs are City of Toronto Open Data, under the Open Government Licence - Toronto:
"Toronto Centreline (TCL)" version 2 in EPSG:2952, and the "3D Massing" shapefile.

The map keeps true directions and distances. One unit of the city is 0.6 m, so that a road of
one tile is 19 m wide. The old street grid leans 17 degrees west of north. It is turned upright,
which lines it up with the roads of Mega-Primus.

The file is one zlib stream. All values are little endian:

  "TOR1", int32 side of the map, half its width in units, count of buildings, count of decks
  side * side * 3 bytes: the shore, the streets and the foundations, one plane each
  per building: uint16 height in units, uint16 count, then count * int16 x, y in half units
  per deck: uint16 half width, uint16 count, then count * int16 x, y in half units

The shore is 128 at the water's edge and falls by one for each 4 units into the lake. Streets
hold the distance to the nearest edge of one, 128 at the edge and lower inside.
"""

import sqlite3
import struct
import sys
import zlib

import numpy as np
import pyproj
import shapefile
from PIL import Image, ImageDraw
from scipy import ndimage
from shapely.geometry import LineString, Polygon
from shapely.ops import linemerge

METRES = 0.6
HALF, SIDE = 8192, 2048
CITY = 3200
# City Hall ends up eight tiles below the middle. That leaves room for the CN Tower between the
# wall and the lake.
HALL = (-79.3839, 43.6525)
SOUTH = 8 * 32
# Half widths in units.
STREETS = {"Expressway": 17, "Major Arterial": 13, "Minor Arterial": 11, "Collector": 9,
           "Local": 7, "Expressway Ramp": 6}


def lines(blob):
    """The lines of a GeoPackage geometry."""

    def read(at):
        end = "<" if blob[at] else ">"
        kind, count = struct.unpack_from(end + "II", blob, at + 1)
        at += 9
        if kind % 1000 == 2:
            size = 2 + (0, 1, 1, 2)[kind // 1000]
            points = np.frombuffer(blob, end + "f8", count * size, at).reshape(count, size)
            return [points[:, :2]], at + 8 * count * size
        found = []
        for _ in range(count):
            more, at = read(at)
            found += more
        return found, at

    return read(8 + (0, 32, 48, 48, 64)[(blob[3] >> 1) & 7])[0]


def main(centreline, massing, out, preview=None):
    base = sqlite3.connect(f"file:{centreline}?mode=ro", uri=True)
    table = base.execute("select table_name from gpkg_contents").fetchone()[0]
    features = [(kind, name, line) for kind, name, blob in base.execute(
        f'select FEATURE_CODE_DESC, LINEAR_NAME_FULL, geom from "{table}"') if blob
        for line in lines(blob)]

    hall = np.array(pyproj.Transformer.from_crs(4326, 2952, always_xy=True).transform(*HALL))
    way = np.zeros(2)
    for _, name, line in features:
        if name == "Yonge St" and np.abs(line.mean(0) - hall).max() < 1500:
            step = line[-1] - line[0]
            way += step * np.sign(step[1])
    north = way / np.hypot(*way)
    east = np.array([north[1], -north[0]])

    def place(points):
        d = np.asarray(points) - hall
        return np.stack([d @ east, -(d @ north)], -1) / METRES + [CITY / 2, CITY / 2 + SOUTH]

    def texel(points):
        return [tuple(p) for p in (points - CITY / 2 + HALF) * SIDE / (2 * HALF)]

    def near(points, spare=0):
        return (np.abs(points - CITY / 2) < HALF + spare).all(1).any()

    placed = [(kind, name, place(line)) for kind, name, line in features]
    placed = [f for f in placed if near(f[2], 400)]
    unit = 2 * HALF / SIDE

    def drawn(wanted, width):
        mask = Image.new("1", (SIDE, SIDE))
        pen = ImageDraw.Draw(mask)
        for kind, _, line in placed:
            if kind == wanted:
                pen.line(texel(line), 1, width)
        return np.array(mask)

    # Everything that the lake reaches without crossing the shore is water. The shore is open where
    # the Don comes in, with small gaps, and a spit parts the lake at the end of the map.
    wall = ndimage.binary_dilation(drawn("Major Shoreline", 3) | drawn("River", 3), iterations=2)
    parts, _ = ndimage.label(~wall)
    lake = np.isin(parts, [parts[SIDE - 2, SIDE // 2], parts[SIDE - 2, SIDE - 2]])
    if lake[: SIDE // 2].any():
        sys.exit("The lake runs into the city: the shore has a gap")
    lake = ndimage.binary_dilation(lake, iterations=3) | drawn("River", 5)
    shore = (ndimage.distance_transform_edt(~lake) - ndimage.distance_transform_edt(lake)) * unit

    # Distance to the middle of each kind of street, less half its width.
    edge = np.min([ndimage.distance_transform_edt(~drawn(kind, 1)) * unit - half
                   for kind, half in STREETS.items()], axis=0)

    reader = shapefile.Reader(massing)
    with open(massing[:-3] + "prj") as file:
        crs = pyproj.CRS.from_wkt(file.read())
    back = pyproj.Transformer.from_crs(2952, crs, always_xy=True)
    to = pyproj.Transformer.from_crs(crs, 2952, always_xy=True)
    reach = HALF * METRES * 1.45
    box = [*back.transform(*(hall - reach)), *back.transform(*(hall + reach))]
    cover = Image.new("L", (SIDE, SIDE), 0)
    pen = ImageDraw.Draw(cover)
    buildings = []
    for item in reader.iterShapeRecords(bbox=box):
        if not item.shape.points:
            continue
        ends = [*item.shape.parts[1:], len(item.shape.points)]
        ring = np.array(item.shape.points[:ends[0]])[:, :2]
        ring = place(np.stack(to.transform(ring[:, 0], ring[:, 1]), -1))
        if not near(ring) or len(ring) < 4:
            continue
        pen.polygon(texel(ring), 255)
        record = item.record.as_dict()
        height = float(record["AVG_HEIGHT"] or record["MAX_HEIGHT"] or 0) / METRES
        shape = Polygon(ring).buffer(0)
        if shape.geom_type != "Polygon" or shape.area < 250:
            continue
        # Houses leave only their foundations, see `cover`.
        if height < 15 and shape.area < 2500:
            continue
        left, top, right, bottom = shape.bounds
        # Nothing stands close to the wall. The city wants to see who comes.
        if right > -96 and bottom > -96 and left < CITY + 96 and top < CITY + 96:
            continue
        shape = shape.simplify(2.5)
        points = np.array(shape.exterior.coords)[:-1]
        if shape.exterior.is_ccw:
            points = points[::-1]
        if (np.abs(points - CITY / 2) < HALF).all() and len(points) < 60:
            buildings.append((min(int(height), 65535), points))

    # The Gardiner stands on pillars along the lake.
    merged = linemerge([LineString(line) for kind, name, line in placed
                        if kind == "Expressway" and "Gardiner" in (name or "")])
    decks = []
    for line in getattr(merged, "geoms", [merged]):
        points = np.array(line.simplify(1).coords)
        points = points[(np.abs(points - CITY / 2) < HALF).all(1)]
        if len(points) > 1:
            decks.append((9, points))

    planes = [np.clip(128 + shore / 4, 0, 255), np.clip(128 + edge, 0, 255), np.array(cover)]
    planes = [np.round(p).astype(np.uint8) for p in planes]
    data = [b"TOR1", struct.pack("<4i", SIDE, HALF, len(buildings), len(decks))]
    data += [p.tobytes() for p in planes]
    for size, points in buildings + decks:
        data.append(struct.pack("<2H", size, len(points)))
        data.append(np.round(points * 2).astype("<i2").tobytes())
    packed = zlib.compress(b"".join(data), 9)
    with open(out, "wb") as file:
        file.write(packed)
    print(f"{len(buildings)} buildings, {sum(len(p) for _, p in buildings)} corners, "
          f"{len(decks)} decks, {len(packed) / 1e6:.2f} MB")
    if preview:
        Image.fromarray(np.stack(planes, -1)).save(preview)


if __name__ == "__main__":
    if len(sys.argv) not in (4, 5):
        sys.exit(__doc__)
    main(*sys.argv[1:])

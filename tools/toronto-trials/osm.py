# /// script
# dependencies = ["osmium"]
# ///
"""The answer Overpass would give to QUERY in tools/bake_toronto.py, from a Geofabrik extract.
uv run osm.py ontario.osm.pbf transport.json"""
import json, sys, osmium
S, W, N, E = 43.600, -79.465, 43.705, -79.305
ROADS = {"motorway", "motorway_link", "trunk", "trunk_link"}
RAILS = {"rail", "light_rail", "subway", "tram", "disused", "abandoned", "platform", "station"}
found = []
class H(osmium.SimpleHandler):
    def way(self, w):
        t = w.tags
        if not (t.get("highway") in ROADS or t.get("railway") in RAILS or
                ("bridge" in t and "railway" in t) or t.get("building") == "train_station"):
            return
        try:
            g = [{"lat": n.lat, "lon": n.lon} for n in w.nodes]
        except osmium.InvalidLocationError:
            return
        # Overpass keeps a way when one of its nodes or segments is in the box.
        lat, lon = [p["lat"] for p in g], [p["lon"] for p in g]
        if max(lat) < S or min(lat) > N or max(lon) < W or min(lon) > E:
            return
        found.append({"type": "way", "id": w.id, "tags": dict((k.k, k.v) for k in t), "geometry": g})
H().apply_file(sys.argv[1], locations=True, idx="sparse_file_array,/tmp/nodes.idx")
found.sort(key=lambda e: e["id"])
json.dump({"elements": found}, open(sys.argv[2], "w"))
print(len(found), "ways")

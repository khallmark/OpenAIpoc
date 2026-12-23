"""The simpler levels of detail inside a GLB, for the tools that need the file without them.

tiers.py puts them there with the extension MSFT_lod. A node that has simpler
levels names one more node for each. Those nodes are in no scene, so a reader
that walks the scene sees only the full model. Their meshes use the vertices,
materials and textures of the full one and bring only their own triangles; a
material that a level does not need is missing. `scenes[0].extras.openapoc.levels` has:

  errors   the largest distance of each level to the full model, in model units
  only     why the model has no simpler level, if `errors` is empty
  own      how many nodes, meshes, accessors and bufferViews the full model has
  bytes    the length of its buffer
  bin      SHA-256 of that buffer; other geometry makes the levels stale

Blender's Python runs this too, so it uses only the standard library.
"""

import hashlib
import json
import struct


def unpack(data):
    size = struct.unpack_from("<I", data, 12)[0]
    return json.loads(data[20 : 20 + size]), data[28 + size :]


def pack(doc, body):
    text = json.dumps(doc, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    body = bytes(body) + bytes(-len(body) % 4)
    return struct.pack("<5I", 0x46546C67, 2, 28 + len(text) + len(body), len(text), 0x4E4F534A) + text + struct.pack("<2I", len(body), 0x004E4942) + body


def without(data):
    """The file as it was before tiers.py, to the byte."""
    doc, body = unpack(data)
    made = doc["scenes"][0]["extras"]["openapoc"].pop("levels", None)
    if not made:
        return data
    if made["errors"]:
        for kind, count in made["own"].items():
            del doc[kind][count:]
        for node in doc["nodes"]:
            if node.get("extensions", {}).pop("MSFT_lod", None) and not node["extensions"]:
                del node["extensions"]
        doc["extensionsUsed"].remove("MSFT_lod")
        if not doc["extensionsUsed"]:
            del doc["extensionsUsed"]
        doc["buffers"][0]["byteLength"] = made["bytes"]
    return pack(doc, body[: made["bytes"]])


def add(data, levels, only=""):
    """`data` with these levels: [{error, nodes: {name: [indices of each primitive]}}].
    A node that a level leaves out has not changed since the level before."""
    doc, body = unpack(data)
    size = doc["buffers"][0]["byteLength"]
    made = {"errors": [x["error"] for x in levels]}
    if not levels:
        made["only"] = only
    made |= {"own": {k: len(doc[k]) for k in ("nodes", "meshes", "accessors", "bufferViews")}, "bytes": size, "bin": hashlib.sha256(body[:size]).hexdigest()}
    out = bytearray(body[:size])
    out += bytes(-len(out) % 4)
    start = len(out)
    for name in sorted({n for x in levels for n in x["nodes"]}):
        node = next(n for n in doc["nodes"][: made["own"]["nodes"]] if n.get("name") == name)
        mesh, ids = doc["meshes"][node["mesh"]], []
        now = [p["indices"] for p in mesh["primitives"]]
        for k, level in enumerate(levels, 1):
            for i, part in enumerate(level["nodes"].get(name, ())):
                now[i] = None
                if len(part):
                    out += bytes(-len(out) % 4)
                    now[i] = len(doc["accessors"])
                    doc["accessors"].append({"bufferView": len(doc["bufferViews"]), "byteOffset": len(out) - start, "componentType": {2: 5123, 4: 5125}[part.itemsize], "count": len(part), "type": "SCALAR"})
                    out += part.tobytes()
            ids.append(len(doc["nodes"]))
            doc["nodes"].append({"mesh": len(doc["meshes"]), "name": f"{name}_lod{k}", **{f: node[f] for f in ("skin", "matrix", "translation", "rotation", "scale") if f in node}})
            doc["meshes"].append({"name": f"{mesh['name']}_lod{k}", "primitives": [{**p, "indices": i} for p, i in zip(mesh["primitives"], now) if i is not None]})
        node.setdefault("extensions", {})["MSFT_lod"] = {"ids": ids}
    if levels:
        doc["bufferViews"].append({"buffer": 0, "byteLength": len(out) - start, "byteOffset": start, "target": 34963})
        doc.setdefault("extensionsUsed", []).append("MSFT_lod")
        doc["buffers"][0]["byteLength"] = len(out)
    doc["scenes"][0]["extras"]["openapoc"]["levels"] = made
    new = pack(doc, out if levels else body)
    if without(new) != data:
        raise ValueError("the full model did not survive; its file is not as Blender or export.py writes it")
    return new


def identity(data):
    """What the full model is, whatever its levels: its sources and its buffer. validate.mjs has the same."""
    doc, body = unpack(data)
    info = doc["scenes"][0]["extras"]["openapoc"]
    size = info.get("levels", {}).get("bytes", doc["buffers"][0]["byteLength"])
    return hashlib.sha256(info["digest"].encode() + body[:size]).hexdigest()

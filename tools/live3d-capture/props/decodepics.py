# decodepics.py GLBDIR MODELS.json OUT: raw RGBA of each prop picture, named by the SHA-1 of its JPEG.
import hashlib, io, json, struct, sys
from pathlib import Path
from PIL import Image
out = Path(sys.argv[3]); out.mkdir(parents=True, exist_ok=True)
for m in json.load(open(sys.argv[2])):
    b = Path(sys.argv[1], m + '.glb').read_bytes(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20+n])
    for i in j.get('images', []):
        v = j['bufferViews'][i['bufferView']]; o = 28+n+v.get('byteOffset', 0); d = b[o:o+v['byteLength']]
        f = out / (hashlib.sha1(d).hexdigest() + '.rgba')
        if not f.exists(): f.write_bytes(Image.open(io.BytesIO(d)).convert('RGBA').tobytes())

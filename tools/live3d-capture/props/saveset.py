# saveset.py SAVE...: which tilesets a save's current battle uses (reads only the start of the text).
import os, re, sys, zipfile
for f in sys.argv[1:]:
    try:
        with zipfile.ZipFile(f) as z: d = b''.join(z.open(n).read(3 << 20) for n in z.namelist()[:6])
    except zipfile.BadZipFile: d = open(f, 'rb').read(3 << 20)
    print(os.path.basename(f), sorted({m.decode() for m in re.findall(rb'(?:BATTLEMAP_|maps/|tileset[^<]{0,20})(\d\d[A-Za-z]+)', d)})[:5], flush=True)

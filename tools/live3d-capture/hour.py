"""hour.py IN OUT HOUR: private fixture for pictures only. Move the clock of a paused save to this hour."""
import re, sys, zipfile
src, dst, hour = sys.argv[1:]
with zipfile.ZipFile(src) as a, zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED) as b:
    for n in a.namelist():
        d = a.read(n)
        if n.endswith('gamestate.xml'):
            t = d.decode()
            m = re.search(r'(<gameTime>.*?<ticks>)(\d+)(</ticks>)', t, re.S)
            day = 144 * 86400
            new = int(m[2]) // day * day + int(float(hour) * 144 * 3600)
            print(m[2], '->', new); d = (t[:m.start(2)] + str(new) + t[m.end(2):]).encode()
        b.writestr(n, d)

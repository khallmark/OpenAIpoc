"""nightsave.py IN OUT HOURS: copy a private save with its clock moved on by HOURS."""
import re, sys, zipfile
a, b, h = sys.argv[1], sys.argv[2], int(sys.argv[3])
with zipfile.ZipFile(a) as i, zipfile.ZipFile(b, 'w', zipfile.ZIP_DEFLATED) as o:
    for n in i.namelist():
        d = i.read(n)
        if n == 'gamestate.xml':
            s = d.decode(); m = re.search(r'<gameTime>.*?</gameTime>', s, re.S); print(m.group(0) if m else 'no gameTime')
            t = re.sub(r'(<ticks>)(\d+)', lambda k: k[1] + str(int(k[2]) + h * 3600 * 144), m.group(0), count=1)
            d = s.replace(m.group(0), t).encode()
        o.writestr(n, d)

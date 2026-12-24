"""park.py IN OUT X Y Z FACING: private fixture. Put the Stormdog somewhere in a copy of a paused save."""
import re, sys, zipfile
src, dst, x, y, z, face = sys.argv[1:]
with zipfile.ZipFile(src) as a, zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED) as b:
    for n in a.namelist():
        d = a.read(n)
        if n == 'gamestate/vehicles.xml':
            t = d.decode(); i = t.index('<key>VEHICLE_1</key>'); j = t.index('<key>VEHICLE_', i+10); v = t[i:j]
            for k in ('position', 'goalPosition'):
                v, c = re.subn(rf'<{k}>\s*<x>.*?</{k}>', f'<{k}><x>{x}</x><y>{y}</y><z>{z}</z></{k}>', v, count=1, flags=re.S); assert c == 1, k
            for k in ('facing', 'goalFacing'): v = re.sub(rf'<{k}>[^<]*</{k}>', f'<{k}>{face}</{k}>', v, count=1)
            v = re.sub(r'<velocity>.*?</velocity>', '<velocity><x>0</x><y>0</y><z>0</z></velocity>', v, count=1, flags=re.S)
            d = (t[:i]+v+t[j:]).encode()
        b.writestr(n, d)

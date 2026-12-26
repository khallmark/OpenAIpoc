"""refit.py IN OUT none|TYPE: private fixture. Change the Stormdog's weapon in a copy of a save."""
import re, sys, zipfile
src, dst, item = sys.argv[1:]
with zipfile.ZipFile(src) as a, zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED) as b:
    for n in a.namelist():
        d = a.read(n)
        if n == 'gamestate/vehicles.xml':
            t = d.decode(); i = t.index('<key>VEHICLE_1</key>'); j = t.index('<key>VEHICLE_', i + 10)
            v = t[i:j]; k = v.index('VEQUIPMENTTYPE_AIRGUARD'); s = v.rindex('<entry>', 0, k); e = v.index('</entry>', k) + 8
            print(re.sub(r'\s+', ' ', v[s:e])); print(re.sub(r'\s+', ' ', v[max(0,s-160):s]))
            v = v[:s] + ('' if item == 'none' else v[s:e].replace('VEQUIPMENTTYPE_AIRGUARD_ANTI-AIR_CANNON', item)) + v[e:]
            if item == 'none':
                m = re.search(r'(<equipment>.*?<sizeHint>)(\d+)(</sizeHint>)', v, re.S)
                if m: v = v[:m.start(2)] + str(int(m[2]) - 1) + v[m.end(2):]
            d = (t[:i] + v + t[j:]).encode()
        b.writestr(n, d)

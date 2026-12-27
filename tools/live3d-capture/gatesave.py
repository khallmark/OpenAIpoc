"""gatesave.py IN OUT: a private test save whose Valkyrie may cross dimension gates."""
import sys,zipfile
a=zipfile.ZipFile(sys.argv[1]); b=zipfile.ZipFile(sys.argv[2],'w',zipfile.ZIP_DEFLATED)
for n in a.namelist():
    s=a.read(n)
    if n=='gamestate/vehicle_types.xml':
        t=s.decode(); i=t.index('<entry><key>VEHICLETYPE_VALKYRIE_INTERCEPTOR</key>'); j=t.index('\n    </value>',i)
        assert 'canEnterDimensionGate' not in t[i:j]
        t=t[:j]+'\n      <canEnterDimensionGate>true</canEnterDimensionGate>'+t[j:]; s=t.encode()
    b.writestr(n,s)
b.close()

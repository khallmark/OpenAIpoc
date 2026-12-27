"""gatereturn.py IN OUT: turn a save with the Valkyrie between dimensions around, so it comes
out of a gate over the human city."""
import sys,zipfile,re
a=zipfile.ZipFile(sys.argv[1]); b=zipfile.ZipFile(sys.argv[2],'w',zipfile.ZIP_DEFLATED)
for n in a.namelist():
    s=a.read(n)
    if n=='gamestate/vehicles.xml':
        t=s.decode(); i=t.index('<entry><key>VEHICLE_0</key>'); j=t.index('<key>VEHICLE_1</key>',i); v=t[i:j]
        print(re.findall(r'<(?:city|betweenDimensions|timeToSnooze|destinationPortalIndex|type|missionCounter)>[^<]*',v)[:20])
        assert '<city>CITYMAP_ALIEN' in v; v=v.replace('<city>CITYMAP_ALIEN','<city>CITYMAP_HUMAN'); s=(t[:i]+v+t[j:]).encode()
    b.writestr(n,s)
b.close()

"""aliensave.py IN OUT: move the player's three fliers from their hangar to the air of the Alien Dimension and show it."""
import zipfile,re,sys
src,dst=sys.argv[1:3]
spots={'VEHICLE_0':(74.5,70.5,11.5),'VEHICLE_2':(77.5,72.5,11.5),'VEHICLE_3':(72.5,74.5,11.5)}
a=zipfile.ZipFile(src);b=zipfile.ZipFile(dst,'w',zipfile.ZIP_DEFLATED)
for i in a.infolist():
    d=a.read(i)
    if i.filename=='gamestate.xml': d=d.replace(b'<current_city>CITYMAP_HUMAN<',b'<current_city>CITYMAP_ALIEN<')
    if i.filename=='gamestate/vehicles.xml':
        t=d.decode()
        for k,(x,y,z) in spots.items():
            s=t.index(f'<entry><key>{k}</key>');e=t.find('<entry><key>VEHICLE_',s+10);v=t[s:e]
            v=v.replace('<city>CITYMAP_HUMAN<','<city>CITYMAP_ALIEN<')
            v=re.sub(r'\s*<currentBuilding>.*?</currentBuilding>','',v)
            v=re.sub(r'<position>.*?</position>',f'<position><x>{x}</x><y>{y}</y><z>{z}</z></position>',v,flags=re.S)
            v=re.sub(r'\s*<goalPosition>.*?</goalPosition>','',v,flags=re.S)
            v=v.replace('</position>',f'</position><goalPosition><x>{x}</x><y>{y}</y><z>{z}</z></goalPosition>',1) # as Vehicle::leaveBuilding() does
            t=t[:s]+v+t[e:]
        d=t.encode()
    if i.filename=='gamestate/buildings.xml':
        t=d.decode()
        for k in spots: t=re.sub(rf'<entry>{k}</entry>\s*','',t)
        d=t.encode()
    b.writestr(i.filename,d)
b.close()

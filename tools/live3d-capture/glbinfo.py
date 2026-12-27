import json,struct,sys
from pathlib import Path
for n in sys.argv[1:]:
    b=Path('tools/city-explorer/models/glb',n+'.glb').read_bytes()
    l=struct.unpack_from('<I',b,12)[0]; g=json.loads(b[20:20+l]); binv=b[20+l+8:]
    tris=sum(g['accessors'][p['indices']]['count']//3 for m in g['meshes'] for p in m['primitives'])
    lo=[1e9]*3;hi=[-1e9]*3
    for m in g['meshes']:
        for p in m['primitives']:
            a=g['accessors'][p['attributes']['POSITION']]
            lo=[min(x,y) for x,y in zip(lo,a['min'])]; hi=[max(x,y) for x,y in zip(hi,a['max'])]
    dims=[]
    for im in g.get('images',[]):
        v=g['bufferViews'][im['bufferView']]; d=binv[v.get('byteOffset',0):][:v['byteLength']]
        i=2
        while d[i+1] not in (0xC0,0xC1,0xC2): i+=2+struct.unpack_from('>H',d,i+2)[0]
        dims.append((im['mimeType'],im.get('name'),)+struct.unpack_from('>HH',d,i+5))
    print(n,'tris',tris,'nodes',[(x.get('name'),x.get('translation'),x.get('rotation'),x.get('scale'),x.get('mesh'),x.get('extras')) for x in g['nodes']][:14],'\n  bounds(mesh)',[round(x,2) for x in lo+hi],dims)
    print('  mats',[ (m.get('name'),list(m.keys()),m.get('alphaMode'),{k:v for k,v in m.get('pbrMetallicRoughness',{}).items()},m.get('emissiveTexture'),m.get('emissiveFactor')) for m in g['materials']], g.get('extensionsUsed'))

import json,struct,collections
from pathlib import Path
k=collections.defaultdict(list)
for p in sorted(Path('tools/city-explorer/models/glb').glob('*.glb')):
    d=p.read_bytes(); n=struct.unpack_from('<I',d,12)[0]; g=json.loads(d[20:20+n])
    i=g["scenes"][0].get("extras",{}).get("openapoc",{})
    k[i.get('kind')].append((p.stem,len(i.get('covers') or []),i.get('variantOf')))
used=('craft','ufo','pod','agent','alien','turret','weapon','item')
for a,b in sorted(k.items(),key=lambda x:str(x[0])): print(a,len(b),'in game' if a in used else 'NOT READ','no covers:',[x for x,c,_ in b if not c][:12],'variants',sum(bool(v) for *_,v in b))

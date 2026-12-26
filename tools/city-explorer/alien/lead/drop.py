"""drop.py PACK.glb NAME... : remove these nodes and the data only they used. Deletes an empty pack."""
import json,os,struct,sys
path,*names=sys.argv[1:]
b=open(path,'rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);data=b[28+n:]
have={x['name'] for x in j['nodes']}
if set(names)-have:sys.exit(f'not in {path}: {sorted(set(names)-have)}')
j['nodes']=[x for x in j['nodes'] if x['name'] not in names]
if not j['nodes']:os.remove(path);sys.exit(f'{path}: empty, removed')
if any('children' in x for x in j['nodes']):sys.exit('nested nodes are not supported')
j['scenes']=[{**j['scenes'][0],'nodes':list(range(len(j['nodes'])))}]
def keep(kind,used):
    order=sorted(used);j[kind]=[j[kind][i] for i in order];return {o:i for i,o in enumerate(order)}
m=keep('meshes',{x['mesh'] for x in j['nodes']})
for x in j['nodes']:x['mesh']=m[x['mesh']]
prims=[p for x in j['meshes'] for p in x['primitives']]
a=keep('accessors',{v for p in prims for v in [p['indices'],*p['attributes'].values()]})
for p in prims:p['indices']=a[p['indices']];p['attributes']={k:a[v] for k,v in p['attributes'].items()}
owners=j['accessors']+j.get('images',[])
views=j['bufferViews'];v=keep('bufferViews',{o['bufferView'] for o in owners})
for o in owners:o['bufferView']=v[o['bufferView']]
out=b''
for w in j['bufferViews']:
    s=w.get('byteOffset',0);out+=b'\0'*(-len(out)%4);w['byteOffset'],chunk=len(out),data[s:s+w['byteLength']];out+=chunk
out+=b'\0'*(-len(out)%4);j['buffers']=[{'byteLength':len(out)}]
t=json.dumps(j,separators=(',',':')).encode();t+=b' '*(-len(t)%4)
open(path,'wb').write(struct.pack('<III',0x46546c67,2,28+len(t)+len(out))+struct.pack('<II',len(t),0x4e4f534a)+t+struct.pack('<II',len(out),0x004e4942)+out)
print(path,len(b),'->',28+len(t)+len(out),len(j['nodes']),'models left')

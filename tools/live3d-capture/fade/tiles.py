"""tiles.py: the types of the city's tiles and where they stand, to decide what fades."""
import zipfile,os,re,collections,pickle
z=zipfile.ZipFile(os.path.expanduser('~/private/ref/corner.save')); rd=lambda n:z.read('gamestate/'+n).decode()
s=rd('scenery_tile_types.xml'); T={}
for b in s.split('<entry><key>CITYTILE_CITYMAP_')[1:]:
    g=lambda k,d='':(re.search(rf'<{k}>(.*?)</{k}>',b) or [0,d])[1]
    T[int(b.split('<')[0])]=(g('tile_type','General'),int(g('value','0')),g('walk_mode'),g('basement'))
print(len(T),collections.Counter(v[0] for v in T.values()))
t=rd('cities/CITYMAP_HUMAN/initial_tiles.xml'); print(t[:300])
C={}
for m in re.finditer(r'<x>(\d+)</x>\s*<y>(\d+)</y>(?:\s*<z>(\d+)</z>)?\s*</key>\s*<value>CITYTILE_CITYMAP_(\d+)',t): C[int(m[1])-20,int(m[2])-20,int(m[3] or 0)-1]=int(m[4])
pickle.dump((T,C),open('/tmp/tiles.pkl','wb')); print(len(C))
by=collections.defaultdict(collections.Counter)
for (x,y,q),i in C.items():
    if 0<=x<100 and 0<=y<100: by[(T[i][0],T[i][1]>0,q)][i]+=1
for k in sorted(by): print(k,sum(by[k].values()),by[k].most_common(14))
print([ (i,T[i]) for i in (88,89,90,209,210,203)])

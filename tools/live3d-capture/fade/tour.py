"""tour.py: put the car on roads behind many different buildings, for agree.py with FOLLOW=1. What stays solid of a faded model shows as a wrong click."""
import pickle, random, subprocess, os
T,C=pickle.load(open('/tmp/tiles.pkl','rb')); R=os.path.expanduser('~/private/ref/'); B='/home/user/workspace/repo/.amp/in/orb-backup/'
b=lambda i:bool(i) and T[i][0]=='General' and T[i][1]>0
spots=[(81,34),(84,16)]; seen=set()
road=[(x,y) for (x,y,z),i in C.items() if z==1 and i in(14,15) and 5<x<92 and 5<y<92 and not C.get((x,y,2))]
def around(x,y): return {C[k] for d in(1,2,3) for k in((x+d,y+d,q) for q in range(1,6)) if b(C.get(k))}
for _ in range(8):
    best=max(road,key=lambda p:(len(around(*p)-seen),-p[0])); spots.append(best); seen|=around(*best); road=[p for p in road if abs(p[0]-best[0])+abs(p[1]-best[1])>12]
for n,(x,y) in enumerate(spots):
    subprocess.check_call(['python3',B+'park.py',R+'corner.save',R+f't-{n}.save',str(x+20.5),str(y+20.5),'2','1.5708']); print(n,(x,y),sorted(around(x,y)))

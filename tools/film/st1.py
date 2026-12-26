import sys,re; sys.path.insert(0,'.amp/in'); import battles; from battles import *
W['office']='battle 48 42.5'
def stage(n,port,r=3.2):
    g=start(n,port,2,5,0,'ANTHROPOD 1'); g.grid('st-pin',[(0,0,14,45,20,40,12)],['cast a0 alien 0'],follow='pin')
    m=[l for l in open(g.log,errors='replace') if 'cast a0' in l][-1].split(); x,y,z=map(float,m[-3:]); g.at=(int(x)+.5,int(y)+.5,int(z)); g.r=r; return g
def ev(g,*poses): x,y,z=g.at; return [(-1,f'stage {x} {y} {z} {g.r}')]+[(-1,p) for p in poses]+[(-1,'top 0')]
if __name__=='__main__':
    g=stage('office',18001); x,y,z=g.at; print(g.at)
    S=['megapol','marsec','xcom','none']; K=['X-COM_AGENT_HUMAN','X-COM_AGENT_HYBRID','X-COM_AGENT_ANDROID','X-COM_AGENT_HUMAN']
    e=[f'pose p{i} {K[i]} {x-1.5+i} {y} suit={S[i]} face={i} facing={180} item=MARSEC_M4000_MACHINE_GUN hand=0' for i in range(4)]+[f'thing t{i} {n} {x-1.5+i} {y+1}' for i,n in enumerate(['DEVASTATOR_CANNON','MEGAPOL_AUTO_CANNON','BOOMEROID','POWER_SWORD'])]
    top=[f'stage {x} {y} {z} {g.r}','top '+str(z+1)]+e
    g.grid('st1',[(0,0,14,-90,10,34,12),(0,0,14,-45,20,34,12),(0,0,14,0,20,34,12),(0,0,14,90,20,34,12),(-36,0,16,-90,5,90,12),(-12,0,16,-90,5,90,12),(12,0,16,-90,5,90,12),(0,24,2,-90,30,60,12)],top)
    print(open(g.log,errors='replace').read()[-900:]); g.stop()

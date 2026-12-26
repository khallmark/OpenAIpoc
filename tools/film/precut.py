import sys,subprocess; sys.path.insert(0,'.amp/in'); import edit; from edit import *
def M(x,y,s): return ((1920-(y-1600)*.68)/3840,(1080+(x-1600)*.68)/2160,s)
BOOT=['MEGA-PRIMUS SECURITY NETWORK','SWEEP 121            15:00 HOURS','ZONE A               SECTORS 1-6','CAMERAS              ONLINE']
def boot(im,t,n,o):
    k=int(max(0,t-.5)*34)
    for i,s in enumerate(BOOT):
        c=s[:max(0,k)]; k-=len(s)+14
        if c: mono(im,c,110,420+i*46,30)
    if int(t*2.5)%2==0: line(im,110,420+4*46,132,420+4*46,YEL,1,26)
A,L,C=FB,FL,FM
def title(big,small=None,size=170,tr=26): return [(big,FB,size,tr,None,540-size*.56-(20 if small else 0),255)]+([(small,FL,44,9,None,632,215)] if small else [])
S=[dict(len=9,over=boot),
 dict(clip='o1',len=10.2,grade='feed',watch=dict(cam='CAM 1',blocks=.6,map=(M(960,832,.16),M(960,1100,.16)),text=['SECTOR 1','TRAFFIC      HEAVY','STATUS       NORMAL'],clock=0)),
 dict(clip='o2',len=6.5,grade='feed',watch=dict(cam='CAM 2',blocks=.5,map=(M(290,790,.2),M(290,790,.16)),text=['SECTOR 2','STATUS       NORMAL'],clock=10,zoom=(5.0,6.5,1250,720,220))),
 dict(clip='o3',len=3.5,grade='feed',watch=dict(cam='CAM 3',blocks=.5,map=(M(1024,768,.07),M(1024,768,.07)),text=['CAMERA 3','TRACKING'],clock=17)),
 dict(clip='o4',len=11.8,grade='feed',watch=dict(cam='CAM 4',blocks=.4,map=(M(560,1440,.14),M(128,1600,.1)),text=['CAMERA 4','PAN LEFT'],clock=20,track=(8.2,10.6,960,540,70,'UNKNOWN OBJECT'),zoom=(10.4,11.8,960,540,210))),
 dict(clip='o5',len=4,grade='feed',watch=dict(cam='CAM 4',map=(M(128,1600,.07),M(128,1600,.05)),text=['INCREASING RESOLUTION','OBJECT       UNKNOWN'],red=1,clock=32)),
 dict(clip='o6',len=9.2,grade='feed',watch=dict(cam='CAM 4',flash=0.,static=(0,5.5),map=(M(300,1500,.2),M(500,1300,.25)),text=['SIGNAL LOST','MULTIPLE CONTACTS'],ink=(255,96,70),red=1,clock=36,delay=1.6)),
 dict(clip='o7',len=9.8,grade='feed',watch=dict(cam='CAM 1',blocks=.3,map=(M(1100,800,.2),M(1100,800,.12)),text=['SECTOR 1','UNDER ATTACK'],ink=(255,96,70),red=1,clock=45)),
 dict(len=2.5,card=title('MEGA-PRIMUS','REBUILT',210,40)),
 dict(clip='x1',len=5,grade='gold',wipe=dict(at=1.1,dur=2.1)),
 dict(clip='r1',len=2.5,off=.4,grade='gold'),
 dict(clip='t1',len=2.5,grade='gold',kick=.5,cap='TORONTO, 2084',sub='THE RUINS OF THE REAL CITY, OUTSIDE THE WALLS'),
 dict(clip='t5',len=2.5,off=.6,grade='gold'),dict(clip='r2',len=2.5,off=2,grade='gold'),dict(clip='f1',len=2.5,off=1,grade='gold',fade=(0,.3)),
 dict(len=2.5,card=title('EVERY FRAME','RENDERED IN THE GAME ENGINE',190,30)),
 dict(clip='x2',len=5,grade='night',kick=1,wipe=dict(at=.5,dur=1.7)),
 dict(clip='v1',len=1.25,off=.5,grade='gold',kick=.6),dict(clip='v3',len=1.25,off=.5,grade='gold',kick=.3),
 dict(clip='c4',len=2.5,off=1,grade='gold',kick=.3),dict(clip='g1',len=2.5,off=1.4,grade='gold',kick=.6,cap='THE GATES OPEN'),
 dict(clip='w1',len=2.5,off=2,grade='gold',kick=.3),dict(clip='w3',len=1.25,off=.4,grade='gold',kick=.6),dict(clip='a2',len=1.25,off=1.5,grade='alien',kick=.3),
 dict(clip='w4',len=2.5,off=3.4,grade='gold',kick=.6),dict(clip='x3',len=2.5,off=.9,grade='battle',kick=.4,wipe=dict(at=.35,dur=1.2)),
 *[dict(clip=f'm{d}',len=.625,off=1,kick=.8) for d in(2,3,4,5)],
 dict(clip='d1',len=8.5,speed=.85,grade='gold',kick=1,dim=.62,fade=(0,1.8),card=title('OPENAPOC','LIVE 3D    ROUGH CUT',230,60),**{'in':.4,'out':1.6})]
if __name__=='__main__':
    R=edit.REEL; subprocess.run([sys.executable,'.amp/in/score.py',R+'/score.wav'],check=True,stdout=subprocess.DEVNULL)
    subprocess.run([FF,'-y','-loglevel','error','-ss','21','-t','64','-i',HERE+'/fmv/intro.wav','-i',R+'/score.wav','-filter_complex','[0:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-17,aresample=48000,apad=whole_dur=64,atrim=0:64[a];[1:a]aformat=channel_layouts=stereo,loudnorm=I=-14,aresample=48000[b];[a][b]concat=n=2:v=0:a=1',R+'/pre.wav'],check=True)
    print(sum(s['len'] for s in S)); edit.build(S,R+'/pre.wav',R+'/preview.mp4',1080,30,workers=10)

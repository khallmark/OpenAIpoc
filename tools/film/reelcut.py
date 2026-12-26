import sys; sys.path.insert(0,'.amp/in'); import edit,subprocess,os; from edit import *
G='gold'
S=[dict(clip='h-k1',len=6,off=.8,fade=(.5,0)),dict(clip='h-x1',len=5,grade=G,wipe=dict(at=.8,dur=2.1)),
 dict(clip='h-k2',len=3.5,off=2.5,grade=G),dict(clip='h-c4',len=3,off=1,grade=G),dict(clip='h-c1',len=2.5,off=2),dict(clip='h-k4',len=4,off=2,grade=G),dict(clip='h-t5',len=3,off=1,grade=G),dict(clip='h-f1',len=4,off=1,grade=G),
 dict(clip='h-d1',len=5,off=1.5),dict(clip='h-k3',len=4,off=2,grade='night'),
 dict(clip='h-g1',len=3.5,off=1,grade=G),dict(clip='h-i1',len=3,off=1,grade=G),dict(clip='h-w1',len=4,off=2,grade=G),dict(clip='h-w3',len=2.2,off=.3,grade=G),dict(clip='h-v4',len=2,off=.3,grade=G),dict(clip='h-v1',len=2,off=.3,grade=G),dict(clip='h-u1',len=2,off=.3,grade=G),dict(clip='h-w4',len=4,off=3.2,grade=G),dict(clip='h-z1',len=4,off=.2,grade=G),
 dict(clip='h-a2',len=3,off=.4,grade='alien'),dict(clip='h-a3',len=3,off=.4,grade='alien'),
 dict(clip='h-x3',len=4.4,grade='battle',wipe=dict(at=.6,dur=1.5))]+[dict(clip=f'b{i}',len=3.6,off=1.4,grade='battle') for i in(9,1,7,0,5,8,4,3)]+[dict(clip=f'h-m{d}',len=1,off=1) for d in(2,3,4,5)]+[dict(clip='h-r2',len=5,grade=G,fade=(0,1.5))]
S=[s for s in S if os.path.exists(f'{edit.REEL}/{s["clip"]}.mov')]
if __name__=='__main__':
    n=sum(s['len'] for s in S); print(n,len(S)); subprocess.run([FF,'-y','-loglevel','error','-f','lavfi','-i','anullsrc=r=48000:cl=stereo','-t',str(n+1),'/tmp/sil.wav']); edit.build(S,'/tmp/sil.wav',edit.REEL+'/reel.mp4',1080,30,workers=7)

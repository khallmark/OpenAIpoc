# film.py DIFFICULTY [preview] [shot...]: film the shots of one city with the temporary film mode
import subprocess,sys,time,os,math
R=os.getcwd(); S='.amp/in/shoot.sh'; D=int(sys.argv[1]); pre='preview' in sys.argv; only=[a for a in sys.argv[2:] if a!='preview']
FF='/Users/khallmark/.cache/uv/archive-v0/hP7M2VuzJ4puJQnWy_o7r/lib/python3.13/site-packages/imageio_ffmpeg/binaries/ffmpeg-macos-aarch64-v9.0'
F=f'{R}/.amp/in/film'; os.makedirs(F,exist_ok=True); CAM=F+'/cam.txt'; env=dict(os.environ,OA_FILM=CAM,OA_W='1920')
h=lambda *a:subprocess.run([S,*a],capture_output=True,text=True,env=env).stdout
CN=(647,3485); FPS=30
# seconds, then keys of x y z yaw pitch scale hour
SHOTS={1:{
 'lake':(5.2,[(250,4450,60,45,11,.62,16.7),(720,3600,190,33,13,1.05,17.0)]),
 'tracks':(2.6,[(-620,3335,0,187,12,2.0,7.7),(-440,3337,0,186,12,2.3,7.8)]),
 'gold':(2.6,[(-560,2960,0,28,16,3.4,17),(-430,3010,0,20,15,3.8,17)]),
 'gardiner':(2.6,[(-250,3985,0,190,17,2.7,7.7),(-60,3990,0,186,16,3.1,7.8)]),
 'stadium':(2.6,[(300,3600,20,10,52,1.5,10),(300,3600,20,55,34,1.9,10)]),
 'downtown':(2.6,[(650,2850,40,120,16,2.4,8),(800,2700,60,105,18,2.7,8)]),
 'rubble':(2.6,[(560,3000,10,38,24,4.2,16.6),(660,2960,10,30,22,5.0,16.7)]),
 'reveal':(5.2,[(820,3300,60,45,14,2.4,10),(1250,2450,40,45,27,.95,10.5)]),
 'city':(2.6,[(1500,1700,0,45,30,.62,15.4),(1500,1700,0,60,34,.72,15.6)]),
 'night':(5.2,[(900,3250,170,30,15,1.0,16.6),(1050,3050,120,58,17,.9,19.6)]),
 'q1':(1,[(647,3485,560,10,12,4.2,17.1),(647,3485,560,24,12,4.6,17.1)]),
 'q2':(1,[(1500,3300,0,80,20,2.6,8.5),(1560,3300,0,84,20,2.8,8.5)]),
 'q3':(1,[(-300,4000,0,30,12,1.6,17.5),(-240,3960,0,32,12,1.7,17.5)]),
 'q4':(1,[(1250,2950,30,225,18,2.6,10),(1250,2900,30,222,18,2.8,10)]),
 'end':(6,[(1250,2500,100,32,16,.56,19.2),(1250,2400,100,50,20,.47,19.2)]),
}}
for d,k in((2,40),(3,130),(4,215),(5,300)): SHOTS[d]={'city':(2.6,[(1600,1600,0,k,28,.60,15.4),(1600,1600,0,k+16,33,.72,15.6)]),'edge':(1.4,[(1600,2700,30,k+20,16,1.5,9),(1600,2620,30,k+26,17,1.7,9)])}
def cams(keys,n):
    out=[]
    for i in range(n):
        t=i/max(1,n-1); e=t*t*(3-2*t)*.5+t*.5; a,b=keys; out.append([p*(q/p)**e if j==5 else p+(q-p)*e for j,(p,q) in enumerate(zip(a,b))])
    return out
if subprocess.run([S,'status'],capture_output=True).returncode: 
    print(h('start',str(D)).strip())
    for _ in range(14): h('scroll','960','540','-1')
    h('control','BUTTON_SPEED1','click'); time.sleep(1.5)
for name,(sec,keys) in SHOTS[D].items():
    if only and name not in only: continue
    n=3 if pre else round(sec*FPS); out=f'{F}/{D}-{name}'
    cmd=f'{FF} -y -loglevel error -f rawvideo -pix_fmt rgba -s 1920x1080 -r {FPS} -i - '+(f'-vf scale=960:-1,tile=3x1 -frames:v 1 {out}.png' if pre else f'-c:v libx264 -preset fast -crf 12 -pix_fmt yuv420p {out}.mp4')
    open(CAM+'.new','w').write(cmd+'\n'+'\n'.join(' '.join(f'{v:.4f}' for v in k) for k in cams(keys,n))); os.rename(CAM+'.new',CAM)
    t=time.time()
    while os.path.exists(CAM) and time.time()-t<240: time.sleep(.05)
    print(name,'%.1f s'%(time.time()-t),os.path.exists(CAM) and 'STUCK' or '',flush=True)

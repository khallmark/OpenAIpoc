# edit.py: the cutting room. A cut file calls build(SHOTS, audio, out, height, fps).
# Each shot is graded and titled by its own worker, then all are joined without another encode.
import subprocess,sys,os,math,numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image,ImageDraw,ImageFont,ImageFilter
HERE='/Users/khallmark/Desktop/Code/OpenSource/OpenApoc/.amp/in/gamepr/.amp/in'; REEL=HERE+'/reel'
FF='/Users/khallmark/.cache/uv/archive-v0/hP7M2VuzJ4puJQnWy_o7r/lib/python3.13/site-packages/imageio_ffmpeg/binaries/ffmpeg-macos-aarch64-v9.0'
H=1080; W=1920; FPS=30; U=1.0
def setup(h,fps):
    global H,W,FPS,U; H=h; W=h*16//9; FPS=fps; U=h/1080
FB='/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf'; FL='/System/Library/Fonts/Avenir Next Condensed.ttc'; FM='/System/Library/Fonts/Menlo.ttc'
_f={}
def font(p,s):
    k=(p,round(s*U))
    if k not in _f: _f[k]=ImageFont.truetype(p,k[1])
    return _f[k]
def width(s,f,tr): return sum(f.getlength(c)+tr*U for c in s)-tr*U
def layer(lines,box):
    """Lines of (text, font, size, tracking, x, y, shade) in a box of 1080p units; x None centres."""
    x0,y0,x1,y1=[round(v*U) for v in box]; im=Image.new('L',(max(1,x1-x0),max(1,y1-y0))); d=ImageDraw.Draw(im)
    for s,p,size,tr,x,y,sh in lines:
        f=font(p,size); X=(W-width(s,f,tr))/2 if x is None else x*U
        for c in s: d.text((X-x0,y*U-y0),c,sh,f); X+=f.getlength(c)+tr*U
    return np.asarray(im,'f4')/255,(x0,y0)
def glow(a,r=24): return np.asarray(Image.fromarray((a*255).astype('u1')).filter(ImageFilter.GaussianBlur(r*U)),'f4')/255
def ss(a,b,t): u=min(1,max(0,(t-a)/(b-a))); return u*u*(3-2*u)
def lay(im,a,at,k,col=(247,242,230)):
    if k<=.003: return
    x,y=at; r=im[y:y+a.shape[0],x:x+a.shape[1]]; a=a[:r.shape[0],:r.shape[1]]; m=(a*k)[...,None]; r[:]=(r+(np.array(col,'f4')-r)*m).clip(0,255)
def add(im,a,at,k,col):
    if k<=.003: return
    x,y=at; r=im[y:y+a.shape[0],x:x+a.shape[1]]; a=a[:r.shape[0],:r.shape[1]]; r[:]=(r+(a*k)[...,None]*np.array(col,'f4')).clip(0,255)
def dim(im,k): im[:]=(im*k).astype('u1')
def line(im,x0,y0,x1,y1,col,k=1.,t=1):
    t=max(1,round(t*U)); x0,x1=sorted((max(0,round(x0*U)),max(0,round(x1*U)))); y0,y1=sorted((max(0,round(y0*U)),max(0,round(y1*U))))
    r=im[y0:max(y1,y0+t),x0:max(x1,x0+t)]; r[:]=(r*(1-k)+np.array(col)*k).astype('u1')
def box(im,x0,y0,x1,y1,col,k=1.,t=2):
    line(im,x0,y0,x1,y0,col,k,t); line(im,x0,y1,x1,y1,col,k,t); line(im,x0,y0,x0,y1,col,k,t); line(im,x1,y0,x1,y1,col,k,t)
YEL=(240,226,96); WHITE=(235,238,240)
def pixelate(im,n):
    n=max(1,round(n*U))
    if n<2: return
    s=im[n//2::n,n//2::n]; b=np.repeat(np.repeat(s,n,0),n,1)[:H,:W]; im[:b.shape[0],:b.shape[1]]=b
_map={}
def satellite():
    if 'm' not in _map: _map['m']=np.asarray(Image.open(REEL+'/satellite.jpg').convert('L'),'f4')
    return _map['m']
def mono(im,s,x,y,size=15,col=YEL,k=1.):
    a,at=layer([(s,FM,size,0,x,y,255)],(x-2,y-2,min(1920,x+len(s)*size*.62+8),y+size*1.4)); lay(im,a,at,k,col)
# The surveillance picture of the original intro: an inset map, a tracking box, scan lines, camera cuts.
def watch(im,t,n,o):
    rng=np.random.default_rng(int(t*24)*7+o.get('seed',0)); cut=o.get('blocks',0)
    if cut and t<cut: pixelate(im,[64,40,26,16,8][min(4,int(t/cut*5))])
    z=o.get('zoom')
    if z and z[0]<=t<z[1]: # lines close in on what the operator picked, then the picture fills with it
        u=ss(z[0],z[1]-.25,t); cx,cy=z[2],z[3]; hw,hh=960*(1-u)+z[4]*u,540*(1-u)+z[4]*.5625*u
        for X in(cx-hw,cx+hw):
            if 0<X<1918: line(im,X,0,X,1080,WHITE,.8,1.5)
        for Y in(cy-hh,cy+hh):
            if 0<Y<1078: line(im,0,Y,1920,Y,WHITE,.8,1.5)
        if t>z[1]-.25:
            r=im[max(0,round((cy-hh)*U)):round((cy+hh)*U),max(0,round((cx-hw)*U)):round((cx+hw)*U)]; r[:]=(r*.6+90).clip(0,255)
    p=max(2,round(3*U)); im[::p]=(im[::p]*.86).astype('u1')
    x0,y0,w,h=36,768,440,276; X0,Y0,WW,HH=[round(v*U) for v in(x0,y0,w,h)]; static=o.get('static',(9e9,9e9)); lost=static[0]<=t<static[1]
    if lost:
        g=np.repeat(np.repeat(rng.integers(20,190,(HH//3+1,WW//3+1)),3,0),3,1)[:HH,:WW].astype('f4'); band=int((t*2%1)*HH); g[band:band+round(30*U)]*=.25
    else:
        m=satellite(); mh,mw=m.shape; a,b=o.get('map',((.5,.5,.3),(.5,.5,.3))); u=ss(0,n,t); cx,cy,s=[p+(q-p)*u for p,q in zip(a,b)]
        ys=np.clip((np.arange(HH)/HH-.5)*s*HH/WW*mw+cy*mh,0,mh-1).astype(int); xs=np.clip((np.arange(WW)/WW-.5)*s*mw+cx*mw,0,mw-1).astype(int); g=m[ys][:,xs]*1.15+rng.normal(0,7,(HH,WW))
    im[Y0:Y0+HH,X0:X0+WW]=g.clip(0,255)[...,None]*np.array([.9,1,.94])
    box(im,x0,y0,x0+w,y0+h,(150,158,150),.9,2)
    if not lost:
        px,py=x0+w/2+8*math.sin(t),y0+h/2+5*math.cos(t*.7); box(im,px-26,py-17,px+26,py+17,(255,70,60) if o.get('red') else WHITE,.95,2)
        line(im,px,y0,px,py-17,WHITE,.4); line(im,px,py+17,px,y0+h,WHITE,.4); line(im,x0,py,px-26,py,WHITE,.4); line(im,px+26,py,x0+w,py,WHITE,.4)
    shown=int(max(0,t-o.get('delay',.3))*46)
    for i,s in enumerate(o.get('text',[])):
        c=s[:max(0,shown)]; shown-=len(s)
        if c: mono(im,c,x0+w+18,y0+4+i*23,16,o.get('ink',YEL))
    if int(t*2)%2==0:
        r=round(7*U); cy,cx=round(60*U),round(52*U); yy,xx=np.mgrid[-r:r+1,-r:r+1]; im[cy-r:cy+r+1,cx-r:cx+r+1][xx**2+yy**2<=r*r]=(230,40,36)
    c=o.get('clock',0)+int(t); mono(im,o.get('cam','CAM 1')+'   15:%02d:%02d:%02d'%(c//60%60,c%60,int(t%1*30)),74,50,18,WHITE)
    b=o.get('track')
    if b and b[0]<=t<b[1]:
        k=ss(b[0],b[0]+.5,t); hw=b[4]*(3-2*k); q=.95 if t>b[0]+.5 or int(t*14)%2 else .3; x,y=b[2],b[3]; e=hw*.35
        for sx in(-1,1):
            for sy in(-1,1): line(im,x+sx*hw,y+sy*hw*.75,x+sx*(hw-e),y+sy*hw*.75,YEL,q,3); line(im,x+sx*hw,y+sy*hw*.75,x+sx*hw,y+sy*(hw*.75-e),YEL,q,3)
        if k>=1: mono(im,b[5],x+hw+14,y-hw*.75,18)
    f=o.get('flash')
    if f is not None and f<=t<f+1.8:
        u=t-f; k=math.exp(-u/.45); yy,xx=np.mgrid[0:H,0:W].astype('f4'); dx,dy=xx-W*.5,yy-H*.5; an=np.arctan2(dy,dx); r=np.hypot(dx,dy)/H
        ray=.55+.45*np.sin(an*30+u*9)*np.sin(an*17-u*5); a=(k*(1.25-.55*r*ray)).clip(0,1)[...,None]; core=np.exp(-r*4)[...,None]
        im[:]=(im*(1-a)+a*(np.array([214,150,255],'f4')*(1-core)+np.array([90,96,230],'f4')*core+60*ray[...,None])).clip(0,255)
def caption(im,t,n,o):
    k=ss(.12,.45,t)*(1-ss(n-.4,n-.08,t)); y=o.get('y',846); sub=o.get('sub'); w=1250
    if '_a' not in o:
        o['_a']=layer(([(sub,FL,33,3,98,y+88,215)] if sub else [])+[(o['cap'],FB,92,9,94,y-14,255)],(80,y-20,1800,min(1078,y+150)))
        o['_s']=(np.clip(1-np.arange(round(w*U))/(w*U),0,1)[None]*np.clip(np.arange(round((1080-y+90)*U))/(120*U),0,1)[:,None]).astype('f4')**1.1
    yy=round((y-90)*U); r=im[yy:yy+o['_s'].shape[0],:o['_s'].shape[1]]; r[:]=(r*(1-.66*k*o['_s'][:r.shape[0],:,None])).astype('u1')
    s=round((1-ss(.12,.6,t))*-34*U); A,at=o['_a']; lay(im,A,(max(0,at[0]+s),at[1]),k); line(im,94,y-30,94+150*ss(.1,.7,t),y-30,(232,104,52),k,5)
def card(im,t,n,o):
    a0=o.get('in',.1); k=ss(a0,a0+.5,t)*(1-ss(n-o.get('out',.5),n-.05,t))
    if '_c' not in o: a,at=layer(o['card'],(0,0,1920,1080)); o['_c']=(a,at,glow(a,26))
    a,at,g=o['_c']; lay(im,a,at,k); add(im,g,at,k*.5,(235,110,52))
# The old graphics give way to the new, one isometric tile at a time, along a diagonal front.
_w={}
def flow(im,old,t,o):
    a,d=o['at'],o['dur']
    if 'F' not in _w:
        yy,xx=np.mgrid[0:H,0:W].astype('f4'); xx/=U; yy/=U; cw=o.get('cell',96.); u=xx/cw+yy/(cw/2); v=xx/cw-yy/(cw/2); iu,iv=np.floor(u),np.floor(v)
        cx=(iu+iv+1)*cw/2; cy=(iu-iv)*cw/4; h=np.sin(iu*127.1+iv*311.7)*43758.5453; h-=np.floor(h)
        g=lambda x,y:(x+(1080-y)*1.15)/(1920+1080*1.15)
        _w['F']=(g(cx,cy)+.018*np.sin(cy/90)+(h-.5)*.075).astype('f4'); fu,fv=u-iu,v-iv; _w['E']=(np.minimum(np.minimum(fu,1-fu),np.minimum(fv,1-fv))<.035).astype('f4'); _w['G']=g(xx,yy).astype('f4')
    p=(t-a)/d; p=-.12+1.42*(p if p<0 else p*p*(3-2*p) if p<1 else 1)
    if t<a: im[:]=old; return
    if t>a+d+.6: return
    D=p-_w['F']; new=(D>0)[...,None]; r=np.where(new,im,old).astype('f4')
    flash=np.where(D>0,np.exp(-D/.022),0); wire=_w['E']*np.where(D>0,np.exp(-D/.07),np.exp(D/.05)); beam=np.exp(-((p-_w['G'])/.05)**2)*.16
    r+=(flash*.75)[...,None]*np.array([255,196,120],'f4')+(wire*.95)[...,None]*np.array([255,120,40],'f4')+beam[...,None]*np.array([255,150,80],'f4'); im[:]=r.clip(0,255)
    
GRADE={None:'','std':'eq=contrast=1.08:brightness=0.012:saturation=1.10:gamma=1.10,',
 'gold':'eq=contrast=1.10:brightness=0.02:saturation=1.10:gamma=1.26,colorbalance=rs=.03:bs=-.03:rh=.03:bh=-.04,',
 'night':'eq=contrast=1.05:brightness=0.02:saturation=1.08:gamma=1.38,',
 'alien':'eq=contrast=1.14:brightness=0.03:saturation=1.34:gamma=1.55,',
 'feed':'eq=contrast=1.12:brightness=-0.01:saturation=.80:gamma=1.04,',
 'battle':'eq=contrast=1.09:brightness=0.02:saturation=1.10:gamma=1.16,'}
def render(job):
    _w.clear()
    i,s,h,fps,count=job; setup(h,fps); name,off,o=s.get('clip'),s.get('off',0),dict(s); n=count/fps; out=f'{REEL}/seg/{h}-{i:03d}.mov'
    enc=subprocess.Popen([FF,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-c:v','hevc_videotoolbox','-profile:v','main10','-pix_fmt','p010le','-b:v','170M' if h>1080 else '40M','-tag:v','hvc1','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-video_track_timescale','15360',out],stdin=subprocess.PIPE)
    src=None; last=None; kick=s.get('kick',0)
    if name:
        vf=(f'setpts=PTS/{s["speed"]},' if 'speed' in s else '')+f'fps={fps},scale={W}:{H}:flags=lanczos,'+GRADE[s.get('grade','std')]+('vignette=angle=PI/5.2,' if s.get('vig',1) else '')+'format=rgb24'
        src=subprocess.Popen([FF,'-loglevel','error','-ss',f'{off:.4f}','-i',f'{REEL}/{name}.mov','-vf',vf,'-f','rawvideo','-'],stdout=subprocess.PIPE)
    was=lastw=None
    if 'wipe' in s: was=subprocess.Popen([FF,'-loglevel','error','-ss',f'{off:.4f}','-i',f'{REEL}/{name}-old.mov','-vf',f'fps={fps},scale={W}:{H}:flags=neighbor,format=rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE)
    for f in range(count):
        t=f/fps; im=np.zeros((H,W,3),'u1')
        if src:
            b=src.stdout.read(W*H*3)
            if len(b)==W*H*3: last=b
            if last: im=np.frombuffer(last,'u1').reshape(H,W,3).copy()
        if was:
            b=was.stdout.read(W*H*3)
            if len(b)==W*H*3: lastw=np.frombuffer(b,'u1').reshape(H,W,3)
            flow(im,lastw,t,s['wipe'])
            if s['wipe'].get('years',1):
                for txt,k in(('1997',ss(.15,.45,t)*(1-ss(s['wipe']['at']+.15,s['wipe']['at']+.45,t))),('NOW',ss(s['wipe']['at']+.5,s['wipe']['at']+.9,t)*(1-ss(n-.35,n-.05,t)))):
                    if txt not in _w: _w[txt]=layer([(txt,FB,170,14,92,822,255)],(60,800,900,1060)); _w[txt]+=(glow(_w[txt][0],22),)
                    A,at,G=_w[txt]
                    if k>0: y0,x0=at[1],at[0]; r=im[y0:y0+G.shape[0],x0:x0+G.shape[1]]; r[:]=(r*(1-.55*k*G[...,None])).astype('u1')
                    lay(im,A,at,k)
        if 'over' in o: o['over'](im,t,n,o)
        if s.get('dim'): dim(im,s['dim'])
        q=math.exp(-t/.12)*kick
        if q>.02: im[:]=(im+255*q*.55).clip(0,255)
        a,b=s.get('fade',(0,0)); k=(ss(0,a,t) if a else 1)*(1-ss(n-b,n,t) if b else 1)
        if k<1: dim(im,k)
        if 'watch' in o: watch(im,t,n,o['watch'])
        if 'cap' in o: caption(im,t,n,o)
        if 'card' in o: card(im,t,n,o)
        enc.stdin.write(im.tobytes())
    enc.stdin.close(); enc.wait()
    if was: was.stdout.close(); was.terminate(); was.wait()
    if src: src.stdout.close(); src.terminate(); src.wait()
    return out
def build(SHOTS,audio,out,h=1080,fps=30,workers=8,only=None):
    os.makedirs(REEL+'/seg',exist_ok=True); jobs=[]; t=0.
    for i,s in enumerate(SHOTS):
        jobs.append((i,s,h,fps,round((t+s['len'])*fps)-round(t*fps))); t+=s['len']
        if s.get('clip') and not os.path.exists(f'{REEL}/{s["clip"]}.mov'): print('MISSING CLIP',s['clip'])
    with ProcessPoolExecutor(workers) as ex: list(ex.map(render,[j for j in jobs if only is None or j[0] in only]))
    lst=f'{REEL}/seg/{h}.txt'; open(lst,'w').write(''.join(f"file '{REEL}/seg/{h}-{j[0]:03d}.mov'\n" for j in jobs))
    v=['-c:v','copy','-tag:v','hvc1'] if h>1080 else ['-vf','format=yuv420p','-c:v','h264_videotoolbox','-b:v','22M']
    subprocess.run([FF,'-y','-loglevel','error','-f','concat','-safe','0','-i',lst,'-i',audio,'-map','0:v','-map','1:a',*v,'-c:a','aac_at','-b:a','320k','-t',f'{t:.3f}','-movflags','+faststart',out],check=True)
    print(out,f'{t:.1f} s',os.path.getsize(out)//10**6,'MB')

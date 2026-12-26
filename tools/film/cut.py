# Cut the trailer to the score: 96 bpm, bars of 2.5 s
import subprocess,sys,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
FF='/Users/khallmark/.cache/uv/archive-v0/hP7M2VuzJ4puJQnWy_o7r/lib/python3.13/site-packages/imageio_ffmpeg/binaries/ffmpeg-macos-aarch64-v9.0'
F='.amp/in/film/'; W,H,FPS=1920,1080,30; BAR=2.5; rng=np.random.default_rng(3)
def read(n):
    p=subprocess.run([FF,'-loglevel','error','-i',f'{F}{n}.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout; return np.frombuffer(p,'u1').reshape(-1,H,W,3)
font=lambda s,b=1:ImageFont.truetype('/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf' if b else '/System/Library/Fonts/Avenir Next Condensed.ttc',s)
def text(lines):
    """[(string, size, bold, tracking, y, shade)] -> alpha layer"""
    im=Image.new('L',(W,H)); d=ImageDraw.Draw(im)
    for s,size,b,tr,y,sh,*x in lines:
        f=font(size,b); w=sum(d.textlength(c,f)+tr for c in s)-tr; X=x[0] if x else (W-w)/2
        for c in s: d.text((X,y),c,sh,f); X+=d.textlength(c,f)+tr
    return np.asarray(im,'f4')/255
glow=lambda a:np.asarray(Image.fromarray((a*255).astype('u1')).filter(ImageFilter.GaussianBlur(26)),'f4')/255
def card(s,size=150,tr=34): a=text([(s,size,1,tr,H/2-size*.52,255)]); return a,glow(a)
C={k:card(*v) for k,v in dict(toronto=('TORONTO',190,70),year=('THE YEAR IS 2084',130,34),stands=('ONE CITY STILL STANDS',130,30)).items()}
end=text([('MEGA-PRIMUS',250,1,52,H/2-190,255),('BUILT ON THE BONES OF TORONTO',54,1,22,H/2+62,225)]); endg=glow(end)
cred=text([('OPENAPOC  LIVE 3D',44,1,16,H-245,230),('All footage from the running game. Ruins from City of Toronto 3D Massing (Open Government Licence – Toronto)',25,0,1,H-182,170),('Roads and rails © OpenStreetMap contributors, ODbL',25,0,1,H-148,170)])
names=['NOVICE','EASY','MEDIUM','HARD','SUPERHUMAN']; low=[text([(f'CITY {i+1} OF 5',44,1,9,H-276,255,150),(n,92,1,16,H-226,255,150)]) for i,n in enumerate(names)]
# start bar, bars, clip, offset, caption, grade gain
E=[(1,2,'1-lake',0),(4,1,'1-tracks',0),(5,1,'1-gardiner',0),(6,.5,'1-stadium',20),(6.5,.5,'1-rubble',20),(7,1,'1-gold',0),(9,2,'1-reveal',0),(11,1,'1-city',0)]
for d in(2,3,4,5): E+=[(9.5+d+.5,.6,f'{d}-city',4),(10+d+.6,.4,f'{d}-edge',4)]
E+=[(16,2,'1-night',0)]+[(18+i/4,.25,f'1-q{i+1}',3) for i in range(4)]+[(19,2.4,'1-end',0)]
y,x=np.mgrid[0:H,0:W].astype('f4'); vig=1-.38*np.clip(((x/W-.5)**2*1.5+(y/H-.5)**2*1.7)*2,0,1)[...,None]; bar=132
smooth=lambda a,b,t:(lambda u:u*u*(3-2*u))(np.clip((t-a)/(b-a),0,1))
def grade(im,gain):
    c=im.astype('f4')/255*gain; l=c.mean(2,keepdims=True); c=l+(c-l)*1.1; c=c*(1+.32*(1-c)*np.clip(c*4,0,1)); return c+(1-np.clip(l*2.2,0,1))*np.array([-.006,0,.012],'f4')
shade=(np.clip(1-x/950,0,1)*np.clip((y-H*.62)/(H*.18),0,1))[...,None]; total=round(56*FPS); preview=len(sys.argv)>1 and sys.argv[1]=='sheet'; frames=range(0,total,42) if preview else range(total)
out=None if preview else subprocess.Popen([FF,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',F+'score.wav','-c:v','libx264','-preset','slow','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',F+'master.mp4'],stdin=subprocess.PIPE)
cache={}; sheet=[]
def show(c,a,k,gl=.5): return c*(1-a[0][...,None]*k)+a[0][...,None]*k*np.array([.96,.94,.9],'f4')+a[1][...,None]*k*gl*np.array([.9,.42,.2],'f4')
for i in frames:
    t=i/FPS; b=t/BAR+1e-6; c=np.zeros((H,W,3),'f4')
    for s,n,name,off in E:
        if s<=b<s+n:
            if name not in cache: cache={k:v for k,v in cache.items() if k.split('-')[0]==name.split('-')[0]} if len(cache)<4 else {}; cache[name]=read(name)
            v=cache[name]; k=min(len(v)-1,off+round((b-s)*BAR*FPS)); im=v[k]
            hit=np.exp(-(b-s)*BAR/.13) if s>=4 else 0
            if hit>.02 and s>=9: # a small kick on each cut
                z=1+.035*hit; w,h=int(W/z),int(H/z); dx,dy=(rng.normal(size=2)*7*hit).astype(int); X=np.clip((W-w)//2+dx,0,W-w); Y=np.clip((H-h)//2+dy,0,H-h); im=np.asarray(Image.fromarray(im[Y:Y+h,X:X+w]).resize((W,H),Image.BILINEAR))
            c=grade(im,1.75 if name=='1-end' else 1.25+.75*smooth(.35,.8,(b-s)/n) if name=='1-night' else 1.42 if s<9 or name[-2]=='q' else 1.22)*vig
            c+=hit*(.55 if s in(9,19) else .16 if s>=9 else .05)
    if 1<=b<3: c*=smooth(1,1.5,b)*(1-smooth(2.85,3,b))
    if 7.9<b<8: c*=1-smooth(7.9,8,b)
    if 19<=b: c*=1-.42*smooth(19.2,19.9,b)
    if b>=21: c*=1-smooth(21,21.4,b)
    c[:bar]=0; c[H-bar:]=0
    if b<1: c=show(c,C['toronto'],smooth(.15,.45,b)*(1-smooth(.85,.98,b)))
    if 3<=b<4: c=show(c,C['year'],smooth(3.03,3.25,b)*(1-smooth(3.86,3.98,b)))
    if 8<=b<9: c=show(c,C['stands'],smooth(8.05,8.3,b)*(1-smooth(8.92,8.99,b)),.5+.5*(b-8))
    if 11<=b<16: q=b%1; a=low[int(b)-11]; k=smooth(0,.1,q)*(1-smooth(.9,1,q)); c=c*(1-.62*shade*k); c=c*(1-a[...,None]*k)+a[...,None]*k*np.array([.97,.95,.9],'f4')
    if b>=19.15: c=show(c,(end,endg),smooth(19.15,19.45,b)*(1-smooth(21.9,22.3,b)),.45); k=smooth(20.1,20.5,b)*(1-smooth(21.9,22.3,b)); c=c+cred[...,None]*k*.85
    f=(np.clip(c+rng.normal(size=(H,W,1),scale=.004).astype('f4'),0,1)*255).astype('u1')
    if preview: sheet.append(Image.fromarray(f).resize((384,216)))
    else: out.stdin.write(f.tobytes())
if preview:
    s=Image.new('RGB',(5*384,216*((len(sheet)+4)//5)))
    for k,im in enumerate(sheet): s.paste(im,(k%5*384,k//5*216))
    s.save(F+'cut.jpg',quality=85)
else: out.stdin.close(); print(out.wait())

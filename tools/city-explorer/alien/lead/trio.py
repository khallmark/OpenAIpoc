"""trio.py OUT.jpg OLD_SITE NEW_SITE LABEL=x,y,z,scale ... : original, old, new, new from behind."""
import subprocess,sys,time,threading,http.server,functools,os
out,old,new,*views=sys.argv[1:]
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
def serve(d):
    s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=d));threading.Thread(target=s.serve_forever,daemon=True).start();return s.server_port
P={'old':serve(old),'new':serve(new)}
def ab(*a):
    r=subprocess.run(['agent-browser','--session','trio',*a],capture_output=True,text=True);return (r.stdout+r.stderr).strip()
ab('open','about:blank');ab('set','viewport','700','620','1')
args=[]
for i,v in enumerate(views):
    label,q=v.split('=');x,y,z,s=q.split(',')
    for name,site,mode,angle,tilt in [('original','old','sprites',.7854,.5236),('old','old','models',.7854,.5236),('new','new','models',.7854,.5236),('new, behind','new','models',3.927,.35)]:
        ab('open','about:blank');ab('open',f'http://127.0.0.1:{P[site]}/?map=alien&lighting=0&mode={mode}&view={x},{y},{z},{angle},{tilt},{s}')
        for _ in range(60):
            if 'true' in ab('eval',"document.title.startsWith('Alien')&&document.querySelector('#loading')?.hidden&&!!document.querySelector('#xy').textContent"):break
            time.sleep(.5)
        time.sleep(2)
        ab('eval',"for(const e of document.body.querySelectorAll('*'))if(!e.querySelector('canvas')&&e.tagName!='CANVAS'&&!e.closest('canvas'))e.style.visibility='hidden'")
        f=f'/tmp/trio-{i}-{name[:3]}{len(name)}.png';ab('screenshot',f);args+=['-label',f'{label}: {name}',f]
ab('close')
subprocess.run(['magick','montage',*args,'-tile','4x','-geometry','480x+3+3','-quality','88',out],check=True);print(out)

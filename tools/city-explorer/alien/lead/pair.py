"""pair.py OUT.jpg OLD_SITE NEW_SITE LABEL=x,y,z,zoom (up to 18) ... : before and after with the viewer's normal fog and light."""
import subprocess,sys,time,threading,http.server,functools
out,old,new,*views=sys.argv[1:]
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
def serve(d):
    s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=d));threading.Thread(target=s.serve_forever,daemon=True).start();return s.server_port
P={'before':serve(old),'after':serve(new)}
def ab(*a):
    r=subprocess.run(['agent-browser','--session','pair',*a],capture_output=True,text=True);return (r.stdout+r.stderr).strip()
ab('open','about:blank');ab('set','viewport','1000','600','1')
args=[]
for i,v in enumerate(views):
    label,q=v.split('=');x,y,z,s=q.split(',')
    for name in P:
        ab('open','about:blank');ab('open',f'http://127.0.0.1:{P[name]}/?map=alien&mode=models&view={x},{y},{z},.7854,.5236,{s}')
        ok=False
        for _ in range(60):
            if 'true' in ab('eval',"document.title.startsWith('Alien')&&document.querySelector('#loading')?.hidden&&!!document.querySelector('#xy').textContent"):ok=True;break
            time.sleep(.5)
        print(label,name,'loaded' if ok else 'NOT LOADED',flush=True);time.sleep(2)
        ab('eval',"for(const e of document.body.querySelectorAll('*'))if(!e.querySelector('canvas')&&e.tagName!='CANVAS'&&!e.closest('canvas'))e.style.visibility='hidden'")
        f=f'/tmp/pair-{i}-{name}.png';ab('screenshot',f);args+=['-label',f'{label}: {name}',f]
print(ab('errors'));ab('close')
subprocess.run(['magick','montage',*args,'-tile','2x','-geometry','900x+3+3','-quality','86',out],check=True);print(out)

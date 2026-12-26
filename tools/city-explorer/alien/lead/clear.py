"""clear.py SITE_DIR OUT.png "x,y,z,angle,tilt,scale" ... : unlit views without fog, one sheet.
Site hashes such as s3 work as well."""
import subprocess,sys,time,threading,http.server,functools,os
site,out,*views=sys.argv[1:]
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=site))
threading.Thread(target=s.serve_forever,daemon=True).start()
def ab(*a):
    r=subprocess.run(['agent-browser','--session','clear',*a],capture_output=True,text=True);return (r.stdout+r.stderr).strip()
ab('open','about:blank');ab('set','viewport','900','640','1')
files=[]
for i,v in enumerate(views):
    q=f'&view={v}' if ',' in v else f'#{v}'
    for mode in ('sprites','models'):
        url=f'http://127.0.0.1:{s.server_port}/?map=alien&lighting=0&mode={mode}{q}'
        ab('open','about:blank');ab('open',url)
        for _ in range(60):
            if 'true' in ab('eval',"document.title.startsWith('Alien')&&document.querySelector('#loading')?.hidden&&!!document.querySelector('#xy').textContent"):break
            time.sleep(1)
        time.sleep(3)
        ab('eval',"for(const e of document.body.querySelectorAll('*'))if(!e.querySelector('canvas')&&e.tagName!='CANVAS'&&!e.closest('canvas'))e.style.visibility='hidden'")
        f=f'/tmp/clear-{i}-{mode}.png';ab('screenshot',f);files.append(f)
ab('close')
subprocess.run(['magick','montage',*files,'-tile','2x','-geometry','640x+4+4',out],check=True)
print(out)

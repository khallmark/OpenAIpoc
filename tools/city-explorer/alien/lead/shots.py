"""shots.py SITE_DIR OUT_DIR hash... : each view as original sprites, plain model and Enhanced."""
import subprocess,sys,time,threading,http.server,functools,os
site,out,*views=sys.argv[1:]
os.makedirs(out,exist_ok=True)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=site))
threading.Thread(target=s.serve_forever,daemon=True).start()
def ab(*a):
    r=subprocess.run(['agent-browser','--session','shots',*a],capture_output=True,text=True);return (r.stdout+r.stderr).strip()
ab('open','about:blank');ab('set','viewport','900','640','1')
for v in views:
    for name,q in [('sprites','&mode=sprites'),('models',''),('enhanced','&look=enhanced')]:
        ab('open','about:blank')
        ab('open',f'http://127.0.0.1:{s.server_port}/?map=alien{q}#{v}')
        for i in range(60):
            if 'true' in ab('eval',"document.title.startsWith('Alien')&&document.querySelector('#loading')?.hidden&&!!document.querySelector('#xy').textContent"):break
            time.sleep(1)
        else:print('timeout',v,name)
        time.sleep(3)
        ab('screenshot',os.path.abspath(f'{out}/{v}-{name}.png'))
    print(v,flush=True)
ab('close')

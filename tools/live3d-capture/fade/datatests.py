"""datatests.py: rerun the ctests that failed for want of game data, against the private data and ISO."""
import json, os, resource, subprocess
resource.setrlimit(resource.RLIMIT_AS, (2300<<20, 2300<<20))
H=os.path.expanduser('~'); R='/home/user/workspace/repo/data'; P=H+'/private/ref'
fails={l.split(':',1)[1] for l in open(H+'/oa-build/Testing/Temporary/LastTestsFailed.log').read().split()}
bad=0; SKIP={'test_images','test_starting_base'}  # the second needs more memory than the orb has
for t in json.loads(subprocess.check_output(['ctest','--test-dir',H+'/oa-build','--show-only=json-v1']))['tests']:
    if t['name'] not in fails or t['name'] in SKIP: continue
    cmd=[a.replace(R+'/cd.iso',P+'/cd.iso').replace(R,P+'/data') for a in t['command']]
    env=dict(os.environ); cwd=H+'/oa-build/tests'
    for p in t.get('properties',[]):
        if p['name']=='ENVIRONMENT': env.update(v.split('=',1) for v in p['value'])
        if p['name']=='WORKING_DIRECTORY': cwd=p['value']
    try: r=subprocess.run(cmd,cwd=cwd,env=env,capture_output=True,text=True,timeout=600); c=r.returncode; o=(r.stdout+r.stderr)[-500:]
    except Exception as e: c,o='error',str(e)[-500:]
    print(t['name'],'ok' if c==0 else f'FAILED {c}\n{o}',flush=True); bad+=c!=0
print(len(fails),'run,',bad,'failed')

"""land.py DEVELOP: build linear commits for develop from steps of the joined city, in ~/wt3.
Each step is a commit of trial-city/rehearse. Its tree is merged with DEVELOP as if the step already held #556,
because it holds the same models under other commits. Prints conflicts, or the new head (branch `land`)."""
import subprocess,sys,os,re
W=os.path.expanduser('~/wt3'); new=sys.argv[1]; P556='refs/pr/556'
def g(*a,ok=False):
    r=subprocess.run(['git','-C',W,*a],capture_output=True,text=True)
    if r.returncode and not ok: sys.exit(f'{a}: {r.stdout[-1500:]} {r.stderr[-800:]}')
    return r.stdout.strip() if not ok else r
def commit(tree,parents,msg): return g('commit-tree',tree,*sum((['-p',p] for p in parents),[]),'-m',msg)
STEPS=[l.rstrip('\n').split('|',1) for l in open(os.path.join(os.path.dirname(__file__),'land-steps.txt')) if l.strip()]
head=g('rev-parse',new)
for step,msg in STEPS:
    msg=msg.replace('\\n','\n')
    d0=g('merge-base',step,'origin/develop')              # the newest develop that the step holds
    held=subprocess.run(['git','-C',W,'merge-base','--is-ancestor',P556,step]).returncode==0
    if held: d0=g('merge-base',step,new)
    r=g('merge-tree','--write-tree',d0,P556,ok=True)
    if r.returncode: sys.exit(f'base of {step}: {r.stdout}')
    base=commit(r.stdout.split()[0],[],'base')
    r=g('merge-tree','--write-tree','--name-only','--merge-base='+base,step,new,ok=True)
    tree=r.stdout.split()[0]
    # The recipe check only fits develop's newest checker in the tested version.
    files=['tools/check_model_sources.py']+(r.stdout.split('\n\n')[0].split('\n')[1:] if r.returncode else [])
    if files:
        print(step,'conflicts:',files)
        # A real conflict takes the tested answer of the rehearsal, when the step has the same code there.
        env=dict(os.environ,GIT_INDEX_FILE=W+'-land.index'); run=lambda *a: subprocess.run(['git','-C',W,*a],env=env,check=True,capture_output=True,text=True).stdout.strip()
        run('read-tree',tree)
        for f in filter(None,files):
            # Toronto's files are develop's own: export them again to check them, never take an old one.
            src=new if '/models/toronto/' in f or f.endswith('toronto.bin') else 'rehearse'
            # The rehearsal's answer only counts while develop's side is the one it answered (tag `rehearsed`).
            if src=='rehearse' and g('rev-parse',f'{new}:{f}')!=g('rev-parse',f'rehearsed:{f}'): sys.exit(f'{f} changed on develop since the rehearsal: merge it by hand')
            e=g('ls-tree',src,'--',f).split()
            run('update-index','--cacheinfo',f'{e[0]},{e[2]},{f}')
        tree=run('write-tree')
    head=commit(tree,[head],msg); print(step[:9],head[:9],msg.split('\n')[0], g('diff','--shortstat',head+'^',head))
g('branch','-f','land',head); print('land',head)

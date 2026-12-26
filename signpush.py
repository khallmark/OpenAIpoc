"""signpush.py BRANCH: recreate local commits since origin/develop on GitHub, each signed by
GitHub, then move the local branch to them. Never force-pushes: refuses if the branch exists
and is not an ancestor of what we add."""
import base64, json, subprocess, sys, tempfile
R='khallmark/OpenAIpoc'; branch=sys.argv[1]
git=lambda *a: subprocess.run(['git',*a],check=True,capture_output=True).stdout
def api(body):
    with tempfile.NamedTemporaryFile('w',suffix='.json') as f:
        json.dump(body,f); f.flush()
        r=subprocess.run(['gh','api','graphql','--input',f.name],capture_output=True,text=True)
    d=json.loads(r.stdout or '{}')
    if r.returncode or d.get('errors'): sys.exit(f'failed: {r.stderr} {d.get("errors")}')
    return d['data']
rem=git('ls-remote','origin',f'refs/heads/{branch}').decode().split()
if rem:
    git('fetch','origin',branch); head=rem[0]
    subprocess.run(['git','merge-base','--is-ancestor',head,'HEAD'],check=True)
else:
    head=git('merge-base','HEAD','origin/develop').decode().strip()
    subprocess.run(['gh','api',f'repos/{R}/git/refs','-f',f'ref=refs/heads/{branch}','-f',f'sha={head}'],check=True,capture_output=True)
for c in git('rev-list','--reverse',f'{head}..HEAD').decode().split():
    add,rm=[],[]
    for l in git('diff-tree','-r','--no-renames','--no-commit-id',c).decode().splitlines():
        meta,path=l.split('\t',1); old,new,_,_,st=meta.lstrip(':').split()
        if st=='D': rm.append({'path':path}); continue
        if new!='100644' and old!=new: sys.exit(f'{path} has mode {new}, which this cannot set')
        add.append({'path':path,'contents':base64.b64encode(git('show',f'{c}:{path}')).decode()})
    msg=git('log','-1','--format=%B',c).decode().strip(); h,_,b=msg.partition('\n')
    head=api({'query':'mutation($i:CreateCommitOnBranchInput!){createCommitOnBranch(input:$i){commit{oid}}}','variables':{'i':{'branch':{'repositoryNameWithOwner':R,'branchName':branch},'expectedHeadOid':head,'message':{'headline':h,'body':b.strip()},'fileChanges':{'additions':add,'deletions':rm}}}})['createCommitOnBranch']['commit']['oid']
    print(c[:8],'->',head,h)
git('fetch','origin',branch)
if git('rev-parse','HEAD^{tree}')!=git('rev-parse',f'{head}^{{tree}}'): sys.exit('trees differ; local branch kept')
git('reset','--soft',head); print('local branch now at',head)

"""Resolve the source conflicts of merging PR 535 into develop + #528. Run in the merge's worktree."""
import re,subprocess
def res(path,*choices):
    s=open(path,newline='').read();c=iter(choices)
    def f(m):
        o,t=m[1],m[2];k=next(c);return {'ours':o,'theirs':t,'both':o+t}.get(k,k) if isinstance(k,str) else k(o,t)
    s=re.sub(r'<<<<<<< [^\n]*\n(.*?)=======\n(.*?)>>>>>>> [^\n]*\n',f,s,flags=re.S)
    assert '<<<<<<<' not in s and next(c,None) is None,path
    open(path,'w',newline='').write(s);subprocess.check_call(['git','add',path])
T='tools/city-explorer/'
res(T+'assemble.py','theirs',lambda o,t:t.replace('"transit",','"transit", "cityscenery",'))
res(T+'modules.js',lambda o,t:o+'}\n'+t[t.index('// Add a part to a shape'):])
res(T+'validate.mjs','theirs')
def table(o,t):
    return o.split('\n')[0]+'\n'+t
def intro(o,t):
    return t
def notes(o,t):
    keep=[]
    items=re.split(r'(?m)^(?=- )',o)[1:]
    for i in items:
        if 'port-wall-484' in i or 'COLOR_0' in i:continue
        keep.append(i)
    return t+''.join(keep)
res(T+'models/README.md',table,intro,notes)
res('game/ui/CMakeLists.txt','theirs')
res('game/ui/tileview/citymodel.h',lambda o,t:o+t[t.index('// Add a part to a shape'):])
res('game/ui/tileview/citymodel.cpp',lambda o,t:o+'}\n\n'+t)
res('game/ui/tileview/citymodules.cpp','ours')

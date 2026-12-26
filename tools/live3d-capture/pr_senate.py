import sys
p=sys.argv[1]; s=open(p).read()
U="https://ampcode.com/user-content/artifacts/b5f7b510716ae54dacb129e2abda54f0e4a23c49f54055118f1aa19774beced3-mac-senate-collapse.png"
a="**Dusk and rain on the Mac**"
assert s.count(a)==1 and U not in s
s=s.replace(a,f"**The same collapse on the current build**, f577719c7, on the M2 Max Mac\n\n![Senate collapse at f577719c7, four moments]({U})\n\n"+a)
open(p,"w").write(s)

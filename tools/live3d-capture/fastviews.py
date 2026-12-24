"""fastviews.py TAG [old]: street views from the cut-*.save files, with the camera set by keys."""
import subprocess,sys,time
from pathlib import Path
R=Path('/home/user/workspace/repo'); src=(R/'.amp/in/orb-backup/cutviews.py').read_text()
tag=sys.argv[1]; which=sys.argv[2] if len(sys.argv)>2 else 'new'
views={6229000:[(20,20,1.6),(200,14,2.5)],6231500:[(20,20,1.6),(110,14,2.5)],6234000:[(20,20,1.6),(200,16,2.5)],6236500:[(20,20,1.6),(110,12,2.5)],6238500:[(290,25,1.6),(110,14,2.5)]}
only=[int(x) for x in sys.argv[3:]]
import re
for tick,v in views.items():
    if only and tick not in only: continue
    s=re.sub(r"enumerate\(\[.*?\]\)",'enumerate(%r)'%[(tick,)+x for x in v],src,flags=re.S)
    s=s.replace("'demo-6223218.save'",f"'cut-{tick}.save'").replace("{tag}-{n}.png","{tag}-%d-{n}.png"%tick).replace("if int(f(h('gs time'))['ticks'])<tick:","if 0:")
    subprocess.run([sys.executable,'-c',s.replace('from oa_harness','from oa_harness',1),tag,which],check=True)
print('FASTDONE')

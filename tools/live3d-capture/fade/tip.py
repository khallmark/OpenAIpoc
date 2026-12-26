"""tip.py SAVE [scenery]: click the tail tip of the followed car (484,298) and its neighbours, optionally after a scenery click."""
import sys; sys.path.insert(0,'/home/user/workspace/repo/.amp/in/orb-backup')
import live
from live import *
def click(x,y):
    h('control BUTTON_GOTO_LOCATION click'); at=LOG.stat().st_size; h(f'click {x} {y}'); h('key F1'); h('key F1')
    with open(LOG,errors='replace') as g: g.seek(at); s=g.read()
    return 'CAR' if re.search(r'CLICK\w* (ON )?VEHICLE',s) else (re.findall(r'CLICKED \w+ SCENERY (\S+) at \D*(\d+)\D+(\d+)\D+(\d+)',s) or ['nothing'])[0]
p=live.start(sys.argv[1],1)
try:
    h('click 345 568'); time.sleep(.4); h('keydown l'); h('keyup l'); aim(45,15,6); h('control BUTTON_FOLLOW_VEHICLE toggle'); time.sleep(12)
    print(h('gs view3d'),h('gs camera'),flush=True)
    for _ in range(3): print('tip',click(484,298),flush=True)
    print({(x,y):click(x,y) for y in (296,297,298,299,300) for x in (483,484,485)},flush=True)
    for q in ((40,30),(896,453)): print('scenery',q,click(*q),'then tip',click(484,298),click(484,298),h('gs camera'),flush=True)
finally:
    try: h('quit',False)
    except OSError: pass
    time.sleep(1); p.kill()

"""Save the Stormdog on both ramps: ramp-up.save and ramp-down.save, in Classic."""
s=open('/home/user/workspace/repo/.amp/in/orb-backup/ramp.py').read().split("t0=6238800;")[0]
import sys; sys.argv=['x','77.5','78.5','2.25']; exec(s)
for name,t in [('up',6249456),('down',6250608)]:
    h(f'gs fence {t}'); h('control BUTTON_SPEED4 click'); last=None
    while True:
        time.sleep(.5); n=int(re.search(r'ticks=(\d+)',h('gs time'))[1])
        if n>=t and n==last: break
        last=n
    h(f'save {O}/ramp-{name}.save'); print(name,n,flush=True)

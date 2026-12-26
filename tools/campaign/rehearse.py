"""rehearse.py <port> <row> <out> [seconds] [alien=n ...]: raid a skirmish map with explosives, then hold the game open on HOLD=1."""
import sys,os,time; sys.path.insert(0,str(__import__('pathlib').Path(__file__).resolve().parents[1]))
import oa_play, oa_skirmish as sk
from oa_play import *
port,row,out=int(sys.argv[1]),int(sys.argv[2]),Path(sys.argv[3]); out.mkdir(parents=True,exist_ok=True)
budget=float(sys.argv[4]) if len(sys.argv)>4 else 600
aliens=sk.parse_alien_specs(sys.argv[5:] or ['anthropod=8','spitter=4','skeletoid=3'])
R=Path(__file__).resolve().parents[2]
g=GameProcess(R,port,out/'game.log',seed=int(os.environ.get('SEED','5'))); g.start(wait_s=240)
d=Driver(Harness(port=port),R/'data/forms',shots=out/'shots',verbose=True); d.checks={}
real=d.click_id
def click(cid,st=None,*a,**k):
    st=st or d.status()
    if cid=='BUTTON_OK' and st.stage=='Skirmish':
        for name in ('NUM_HUMANS','PLAYER_TECH','ARMOR'):
            if name in os.environ: d.h.control(name+'_SLIDER','set',os.environ[name])
    if cid=='BUTTON_OK' and st.stage=='AEquipScreen':
        d.h.ok('control BUTTON_SHOW_WEAPONS click'); time.sleep(1)
        items=d.h.gs('aequip_items').get('detail','')
        print('stock',[ (i.split(':')[0],i.split('count=')[-1]) for i in items.split('|')][:40])
        launchers=int(os.environ.get('LAUNCHERS','0'))
        for a_ in d.h.gs('aequip_agents').get('detail','').split('|'):
            aid=a_.split(':')[1]
            d.h.send(f'action aequip_select {aid}')
            for n in ('AEQUIPMENTTYPE_MEGAPOL_AP_GRENADE','AEQUIPMENTTYPE_MEGAPOL_AP_GRENADE'):
                d.h.send(f'action aequip_unequip {n}')
            items=d.h.gs('aequip_items').get('detail','')
            if launchers and 'MARSEC_HEAVY_LAUNCHER' in items:
                launchers-=1
                for item in [f for i_ in items.split('|') for f in i_.split(':') if f.startswith('id=')]:
                    while d.h.send('action aequip_unequip '+item[3:]).startswith('OK'): pass
                r=[d.h.send('action aequip_equip AEQUIPMENTTYPE_'+n) for n in ['MARSEC_HEAVY_LAUNCHER']+['HEAVY_LAUNCHER_HE_MISSILE']*4]
                print('launcher',r); continue
            r=[d.h.send('action aequip_equip AEQUIPMENTTYPE_MARSEC_HIGH_EXPLOSIVE') for _ in range(int(os.environ.get('CHARGES','2')))]
        print('HE',r)
    return real(cid,st,*a,**k)
d.click_id=click
if os.environ.get('HOLD'):
    oa_play.win_battle=sk.win_battle=lambda *a,**k: (time.sleep(10**6))
print(sk.run_one(d,aliens,map_row=row,budget_s=budget))
if d.status().stage=='BattleView': print(d.h.gs('battle'))
while os.environ.get("HOLD") and g.proc.poll() is None: time.sleep(1)
g.stop()

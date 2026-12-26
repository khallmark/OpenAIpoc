import sys; sys.path.insert(0,'.amp/in'); from studio import *
from concurrent.futures import ThreadPoolExecutor
A='ANTHROPOD 6 SKELETOID 5 POPPER 3 SPITTER 3 HYPERWORM 3 MEGASPAWN 1 PSIMORPH 1 MULTIWORM 3'
W={'senate':'battle 52.5 71','mall':'battle 41.5 34.5','slum':'battle 62 100','temple':'battle 32 69','police':'battle 48 85','park':'battle 28 60','ufo':'ufo ALIEN_BATTLESHIP','astro':'battle 42 79','apt':'battle 32 32'}
def start(n,port,soldiers=12,tech=9,civ=8,aliens=A):
    g=Game('easy',port=port); g.shoot('x-'+n,[(1600,1600,0,45,30,2,12)]*2,.1,[(-1,f'{W[n]} {soldiers} 3 {tech} {civ} {aliens}')],preview=1,wait=60)
    for _ in range(40):
        time.sleep(.5)
        if 'BattleView' in g.h('status'): break
    time.sleep(1); g.h('control','BUTTON_SPEED0','click'); return g
if __name__=='__main__':
    def one(a):
        i,n=a; g=start(n,17950+i)
        for k in(0,3,6,9): g.shoot(f'{n}{k}',[(0,0,16,30,26,15,12),(0,0,16,75,30,13,12)],4,[(-1,f'cast s xcom {k}'),(0,'units')],follow='s',preview=4,wait=60)
        g.shoot(f'{n}-a',[(0,0,16,30,26,15,12),(0,0,16,75,30,13,12)],4,[(-1,'cast s alien 5')],follow='s',preview=4,wait=60)
        g.stop(); return n+'\n'+'\n'.join(l for l in open(g.log,errors='replace').read().splitlines() if 'cast' in l or 'cannot' in l or 'lost' in l)
    with ThreadPoolExecutor(3) as ex:
        for o in ex.map(one,enumerate(W)): print(o)

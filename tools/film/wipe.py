# wipe.py [hd] [x1...]: shots drawn twice from the same instant, old graphics and new
import sys; sys.path.insert(0,'.amp/in'); from battles import *
q=2**.5; hd='hd' in sys.argv; only=[a for a in sys.argv[1:] if a[0]=='x']; size=(1920,1080) if hd else (3840,2160)
def S(g,n,a,b,sec,ev=(),z=4,h=(12,12),always=0,**k):
    if only and n not in only and not always: return
    g.shoot(n,[(*a,45,30,z*q,h[0]),(*b,45,30,z*q,h[1])],sec,ev,classic=z//2 if hd else z,size=size,**k)
def city():
    g=Game('easy',port=17921)
    g.shoot('sat',[(1600,1600,0,0,89.9,.68,12)]*2,.05,[(-1,'traffic 330'),(-1,'gate 0 12 12 12'),(-1,'gate 1 128 12 12'),(-1,'gate 2 128 128 12')],warm=2500)
    S(g,'x1',(900,760,20),(1120,860,20),6.4,h=(16.6,16.9))
    S(g,'x2',(1130,740,40),(1130,800,40),6.4,[(-1,'spawn b1 ALIEN_BATTLESHIP a 50 46 9 90'),(-1,'spawn b2 ALIEN_BOMBER a 60 50 9 300'),(-1,'spawn b3 ALIEN_DESTROYER a 62 40 9 270'),(-1,'bomb b1 55.5 43.5'),(-1,'bomb b2 55.5 43.5'),(-1,'bomb b3 55.5 43.5')],h=(18.3,18.4))
    g.stop()
def battle():
    g=start('astro',17922); X=[0,1,10,11,2]; A=[12,13,14,21,19]
    ev=[(-1,f'cast x{i} xcom {i}') for i in range(6)]+[(-1,f'cast a{i} alien {i}') for i in range(6)]
    ev+=[(-1,f'move x{i} {6+i*2} {15+i%2} 1 0 -1') for i in range(6)]+[(-1,f'move a{i} {7+i*2} {8-i%2} 1 0 1') for i in range(6)]+[(-1,f'health x{i} 900') for i in range(6)]+[(-1,f'health a{i} 900') for i in range(6)]
    ev+=[(0,f'attack x{i} a{i}') for i in range(6)]+[(0,f'attack a{i} x{i}') for i in range(6)]
    # the map differs on every start: gather both sides around the first alien, wherever it is
    ev=[(-1,f'cast x{i} xcom {i}') for i in range(6)]+[(-1,f'cast a{i} alien {i}') for i in range(6)]+[(-1,f'near x{i} a0 {o[0]} {o[1]}') for i,o in enumerate([(-5,-2),(-5,0),(-5,2),(-6,-1),(-6,1),(-6,3)])]
    ev+=[(-1,f'near a{i} a0 {i%2} {i-2}') for i in range(1,6)]+[(-1,f'health {c}{i} 900') for c in 'xa' for i in range(6)]+[(-1,'move a0 -1 -1 -1')][:0]
    ev+=[(.1,f'attack x{i} a{i}') for i in range(6)]+[(.1,f'attack a{i} x{i}') for i in range(6)]
    S(g,'x3',(-60,0,10),(-50,-10,10),5.2,ev,z=6,follow='pin'); print('\n'.join(l for l in open(g.log,errors='replace').read().splitlines() if 'cannot' in l or 'cast' in l)); g.stop()
if __name__=='__main__':
    import threading; T=[threading.Thread(target=f) for f in([battle] if only==['x3'] else [city,battle])]; [t.start() for t in T]; [t.join() for t in T]

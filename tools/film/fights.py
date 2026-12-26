# fights.py [preview] [name...]: staged firefights in different buildings, each filmed by a circling camera
import sys; sys.path.insert(0,'.amp/in'); from battles import *; from concurrent.futures import ThreadPoolExecutor
W['office']='battle 48 42.5'; W['water']='battle 41 70'; W['rescue']='battle 76 76'; W['ware']='battle 107 50'
pre='preview' in sys.argv; hd='hd' in sys.argv; only=[a for a in sys.argv[1:] if a not in('preview','hd')]
# name: place, yaw from-to, pitch from-to, scale from-to, extra events, alien mix, hazards
K={'b1':('temple',(20,70),(34,30),(13,17),['ANTHROPOD 8 SKELETOID 4']),
 'b2':('mall',(200,250),(30,34),(18,14),['ANTHROPOD 4 SKELETOID 4 SPITTER 4']),
 'b3':('police',(110,160),(34,30),(13,18),['SKELETOID 8 ANTHROPOD 4']),
 'b4':('apt',(30,-20),(36,32),(15,20),['HYPERWORM 6 SPITTER 6']),
 'b5':('office',(60,110),(32,36),(18,13),['ANTHROPOD 6 MEGASPAWN 2 SKELETOID 2']),
 'b6':('slum',(140,190),(34,34),(14,19),['MULTIWORM 6 CHRYSALIS 4 SPITTER 3']),
 'b7':('ufo',(20,75),(40,34),(13,17),['ANTHROPOD 6 SKELETOID 4 PSIMORPH 2']),
 'b8':('astro',(300,350),(34,30),(14,18),['MEGASPAWN 4 ANTHROPOD 6']),
 'b9':('rescue',(0,50),(34,32),(13,18),['POPPER 5 ANTHROPOD 5']),
 'b0':('senate',(70,20),(36,32),(13,18),['QUEENSPAWN 1 ANTHROPOD 8'])}
def film(a):
    i,n=a; place,yaw,pitch,scale,x=K[n]; g=start(place,17950+i,aliens=x[0])
    ev=[(-1,f'cast {c}{j} {t} {j}') for c,t in(('x','xcom'),('a','alien')) for j in range(8)]
    ev+=[(-1,f'near x{j} a0 {dx} {dy}') for j,(dx,dy) in enumerate([(5,-3),(5,-1),(5,1),(5,3),(6,-2),(6,0),(6,2),(7,1)])]+[(-1,f'near a{j} a0 {dx} {dy}') for j,(dx,dy) in enumerate([(0,-2),(0,2),(-1,-3),(-1,3),(-2,-1),(-2,1),(-1,0)],1)]
    ev+=[(-1,f'health {c}{j} 700') for c in 'xa' for j in range(8)]+[(-1,'top 0')]
    ev+=[(.05+.03*j,f'attack x{j} a{(j*3)%8}') for j in range(8)]+[(.1+.03*j,f'attack a{j} x{(j*5)%8}') for j in range(8)]+[(2.4,f'attack x{j} a{(j+k)%8}') for j in range(8) for k in(1,)]
    g.shoot(n,[(60,0,14,yaw[0],pitch[0],scale[0],12),(60,0,14,yaw[1],pitch[1],scale[1],12)],5.4,ev,follow='pin',preview=4 if pre else 0,size=(1920,1080) if hd else (3840,2160))
    o=[l for l in open(g.log,errors='replace').read().splitlines() if 'cannot' in l or 'no floor' in l or 'lost' in l or 'cast a0' in l or 'battle in' in l]; g.stop(); return n+': '+' | '.join(o)
if __name__=='__main__':
    with ThreadPoolExecutor(3) as ex:
        for o in ex.map(film,[(i,n) for i,n in enumerate(K) if not only or n in only]): print(o[:400])

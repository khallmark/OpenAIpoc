import numpy as np
d=open('/home/user/private/runs/city.bin','rb').read(); lay=np.frombuffer(d,np.int32,100000,3840000+10240000).reshape(10,100,100)
for z in range(1,6):
    print('game z',z+1); print('      '+' '.join(f'{x:4d}' for x in range(66,80)))
    for y in range(74,86): print(f'{y:4d}  '+' '.join(f'{lay[z][y-20][x-20]:4d}' for x in range(66,80)))

// Freestanding baths over two tiles: a clawfoot tub, a red tub with rolled
// sides and a gray tub with a gilt rim. Lengths run along x from the tap end.
// The red tub's tap is the finished washbasin's mixer.
import {lean, plan, quad, rod, skin, slab, spin} from './bath-kit.js';
import {mixer} from './washbasin.js';

const mirror=draw=>[-1,1].forEach(draw);

// One skin up the outside, over the rim and down to the floor of the tub.
// Each row is [inset, height, ink]; the corners differ at the two ends.
function tub(k,{l,w,near,far},outside,inside) {
    const ring=([i,z,ink])=>[plan(l-i,w-i,[far,near,near,far].map(([r,n])=>[Math.max(r-i,.5),n])),z,ink];
    const core=m=>[Math.max(w-l,Math.min(l-w,m[0])),0,m[2]];
    skin(k,outside.map(ring),core);
    // Inside, the solid lies outward and below.
    const bowl=inside.map(ring), [floor,z,ink]=bowl.at(-1);
    skin(k,bowl,m=>{ const c=core(m); return [m[0]*2-c[0],m[1]*2-c[1],m[2]-4]; });
    k.face(floor.map(p=>[...p,z]),[0,0,z-3],ink);
}

// A pillar tap with a cross head and a short spout toward the far end.
function pillar(k,[x,y,z],ink) {
    spin(k,[[1.1,z],[.6,z+.6],[.6,z+2.4]],ink,{at:[x,y],sides:6});
    for (const [a,b] of [[1.6,.4],[.4,1.6]]) slab(k,[x-a,y-b,z+2.4],[x+a,y+b,z+2.9],ink,{under:false});
    rod(k,[[x+.2,y,z+1.3],[x+1.9,y,z+1.6],[x+2.7,y,z+.9]],[.5,.45,.42],ink);
}

function claw(k) {
    tub(k,{l:20.5,w:8.4,near:[8,3],far:[8,3]},
        [[3.6,1.9,'tub'],[1.7,3.8,'tub'],[1,6.4,'tub'],[0,6.7,'rim'],[.1,7.2,'rim'],[.8,7.35,'rim']],
        [[.8,7.35,'rim'],[1.6,7,'rim'],[2.5,4.4,'inner'],[5.4,2.5,'inner']]);
    // Each foot splays out from under the hull to a toe on the floor.
    mirror(a=>mirror(b=>rod(k,[[a*13.2,b*4.6,3],[a*15.4,b*6.6,1.8],[a*16,b*7.3,.5],[a*16.9,b*8,.35]],[1.1,.8,.6,.55],'foot')));
    slab(k,[-19.6,-4.4,7],[-16.4,4.4,7.6],'rim');
    mirror(b=>pillar(k,[-18,b*2.7,7.6],'tap'));
}

function red(k) {
    tub(k,{l:23,w:8,near:[6.5,3],far:[7.5,3]},
        [[1.6,0,'band'],[.2,1.3,'band'],[.2,3.7,'side'],[1.5,5.2,'band'],[.2,6.5,'band'],[.2,9,'side'],[.05,10.6,'band'],[.05,11.4,'side']],
        [[.05,11.4,'side'],[1.2,11.4,'side'],[2.4,4,'inner'],[4.8,2.6,'inner']]);
    // The washbasin's mixer, larger and turned to face down the tub.
    k.within(([x,y,z])=>[(y+5.9)*1.7-20.2,-x*1.7,(z-8.88)*1.45+11.4],()=>{
        slab(k,[-1.5,-7.3,8.4],[1.5,-4.9,8.95],'inner');
        mixer(lean(k,{round:5,slack:.2}));
    });
}

function gilt(k) {
    tub(k,{l:23,w:8,near:[1.6,1],far:[7.6,3]},
        [[1.4,0,'side'],[1,1.7,'side'],[1.7,3.2,'side'],[.7,5,'side'],[.8,8.6,'side'],[0,9,'gilt'],[.1,9.7,'gilt']],
        [[.1,9.7,'gilt'],[1.5,9.8,'gilt'],[2.6,5,'inner'],[4.6,2.2,'inner']]);
    // A gilt deck across the tap end with a boss under each tap.
    slab(k,[-22.4,-6.6,9.2],[-17.6,6.6,10],'gilt',{under:false});
    quad(k,[[-17.6,-6.6,9.2],[-17.6,6.6,9.2],[-21,6.6,9.2],[-21,-6.6,9.2]],'gilt',[-19,0,10]);
    mirror(b=>{
        spin(k,[[2.1,10],[1.6,10.6],[.6,11]],'gilt',{at:[-20,b*3.7],sides:6});
        pillar(k,[-20,b*3.7,10.6],'chrome');
    });
}

const long=(a,b)=>({[a]:[0,0,0],[b]:[1,0,0]}), deep=(a,b)=>({[a]:[0,0,0],[b]:[0,1,0]});
const enamel={tub:230,rim:230,inner:230,foot:17,tap:95};
const lacquer={side:163,band:15,inner:230,chrome:200}, gray={side:221,inner:221,gilt:169,chrome:234};
const surface=key=>({gilt:'gold',chrome:'chrome',tap:'chrome'})[key] ?? 'glaze';

export const clawBath={name:'Clawfoot bath',placed:3,look:enamel,surface,build:claw,copies:[{cells:deep('14F29','14F28'),yaw:90,at:[14.5,27.4]}]};
export const redBath={name:'Red bath',placed:7,look:lacquer,surface,build:red,
    copies:[{cells:long('14F72','14F90'),at:[24,12]},{cells:long('15F129','15F130'),at:[25,15.9]}]};
export const giltBath={name:'Gilt bath',placed:17,look:gray,surface,build:gilt,
    copies:[{cells:deep('14F92','14F91'),yaw:90,at:[12.5,24.9]},{cells:deep('15F132','15F131'),yaw:90,at:[8.5,23.1]},{cells:long('14F93','14F94'),yaw:180,at:[24.5,15.5]}]};

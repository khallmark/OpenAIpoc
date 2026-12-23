// A small basin on a column. The mixer is the finished washbasin's. The slum
// one is chipped, stained and has lost its lever.
import washbasin, {mixer} from './washbasin.js';
import {lean, slab, spin} from './bath-kit.js';

const N=20;

function pedestal(k,shape) {
    spin(k,[[3.35,0],[3.3,.4],[2.75,1.6],[2.75,5],[3.5,7.1]],'column',{sides:16});
    // One skin runs up the outside, over the lip and down into the bowl.
    // Chips lower the lip over a few steps of the ring.
    const chip=j=>shape?.broken ? [0,0,1.2,1.9,1,0,0,0,0,0,.7,1.6,.5,0,0,0,0,0,0,0][j%N] : 0;
    const ring=([r,z,keep])=>Array.from({length:N},(_,j)=>{
        const a=j*2*Math.PI/N, s=Math.sin(a);
        return [r*1.08*Math.cos(a),(s<0 ? .86 : 1)*r*s,z-(keep ? 0 : chip(j)*(z-7.5)/2.5)];
    });
    const out=[[3.2,6.7,1],[5.7,8.1],[6.6,9.7],[6.35,10.05]], into=[[5.75,10],[4.7,8.7],[.8,7.6,1]];
    const skin=(low,high,ink,inside)=>low.forEach((p,j)=>{
        const n=(j+1)%N, q=[p,low[n],high[n],high[j]], m=[0,1,2].map(i=>(q[0][i]+q[1][i]+q[2][i]+q[3][i])/4);
        k.face(q,inside(m),ink);
    });
    const rings=[...out,...into].map(ring);
    for (let i=1;i<rings.length;i++) skin(rings[i-1],rings[i],'basin',i<out.length ? m=>[0,0,m[2]] : m=>[m[0]*1.4,m[1]*1.4,m[2]-3]);
    k.face(rings.at(-1),[0,0,5],242);
    // A shelf at the back carries the tap.
    slab(k,[-3.6,-7,8.7],[3.6,-4.9,10.1],'basin');
    if (shape?.broken) {
        k.tube([[0,-6,9.9],[0,-5.8,11.6],[.4,-4.6,12.3],[.9,-3.2,12]],[.45,.42,.4,.36],'chrome',5);
        return;
    }
    k.within(([x,y,z])=>[x*1.15,(y+5.9)*1.15-6,(z-8.88)*1.15+10.1],()=>mixer(lean(k,{round:6})));
}

const copy=(tag,at,look,shape)=>({cells:{[tag]:[0,0,0]},at,look,shape});
const blue={column:98,basin:230,chrome:221};

export default {
    name:'Pedestal basin',
    placed:22,
    copies:[copy('14F60',[16,15],blue),copy('15F113',[14.5,9.5],blue),copy('28F196',[8.5,17.3],{column:19,basin:22,chrome:172},{broken:true})],
    surface:(key,ink)=>washbasin.surface(key,ink),
    build:pedestal,
};

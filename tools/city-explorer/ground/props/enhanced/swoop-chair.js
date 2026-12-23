// Seats whose back sweeps down into the seat in one curve, piped in dark red. The
// armchair stands on the floor. The sofa has a striped fringe, and the Posh
// Apartments cover it in a purple and blue check.
import {each, pipe} from './sofa-parts.js';

// Back to front: [y, z, share of the half width].
const sweep=[[-6.2,9.9,.55],[-5.7,9.3,.82],[-4.9,8.2,.95],[-3.8,6.9,1],[-2.2,5.7,1],[.4,4.8,1],[5.2,4.2,1],[6.1,3.7,1],[6.3,2.4,1]];
const rear=-6.9;

function swoop(k,shape='chair') {
    const chair=shape==='chair', half=chair ? 7.6 : 15.9, check=shape==='check', low=chair ? .3 : 1.5;
    const edge=sweep.map(([y,z,w],i)=>[chair ? half*w : half-(1-w)*7.6,y,z+(i<7 ? .35 : 0)]);
    const cols=check ? Array.from({length:15},(_,i)=>i/7-1) : [-1,-.72,.72,1];
    const at=(i,u)=>[edge[i][0]*u,edge[i][1],edge[i][2]-(Math.abs(u)<.9 && i<7 ? .35 : 0)];
    for (let i=1;i<sweep.length;i++) for (let j=1;j<cols.length;j++) {
        const q=[at(i-1,cols[j-1]),at(i-1,cols[j]),at(i,cols[j]),at(i,cols[j-1])];
        k.face(q,[(q[0][0]+q[1][0])/2,q[0][1]-3,q[0][2]-3],check && (i+j)%2 ? 'second' : 'cloth');
    }
    each(s=>{
        const x=(i,y,z)=>[s*edge[i][0],y,z], out=[s*2,0,4];
        // The rounded shoulders run straight back; below them the side is one flat panel.
        for (let i=1;i<=3;i++) k.face([x(i-1,edge[i-1][1],edge[i-1][2]),x(i,edge[i][1],edge[i][2]),x(i,rear,edge[i][2]),x(i-1,rear,edge[i-1][2])],[0,-6,3],'piping');
        for (let i=3;i<sweep.length;i++) {
            const a=i===3 ? [rear,edge[3][2]] : edge[i-1].slice(1), b=edge[i].slice(1);
            k.face([[s*half,a[0],low],[s*half,b[0],low],[s*half,...b],[s*half,...a]],out,'side');
        }
    });
    k.face([...[0,1,2,3].map(i=>[edge[i][0],rear,edge[i][2]]),[half,rear,low],[-half,rear,low],...[3,2,1,0].map(i=>[-edge[i][0],rear,edge[i][2]])],[0,0,5],'side');
    k.face([[-edge[0][0],rear,edge[0][2]],[edge[0][0],rear,edge[0][2]],edge[0],[-edge[0][0],...edge[0].slice(1)]],[0,-6,3],'piping');
    k.face([[-half,6.3,low],[half,6.3,low],[half,6.3,2.5],[-half,6.3,2.5]],[0,0,2],'piping');
    pipe(k,[...edge.slice().reverse().map(([x,y,z])=>[-x,y,z]),...edge],.44,'piping',4);
    if (chair) return;
    const strip=(from,to,n)=>{
        for (let i=0;i<n;i++) {
            const p=t=>from.map((v,j)=>v+(to[j]-v)*t), [a,b]=[p(i/n),p((i+1)/n)];
            k.face([[...a,.1],[...b,.1],[...b,1.6],[...a,1.6]],[0,0,1],i%2 ? 'fringe' : 'gap');
        }
    };
    const f=6.4, w=half+.05;
    strip([-w,f],[w,f],21);
    strip([-w,rear],[w,rear],21);
    each(s=>strip([s*w,rear],[s*w,f],9));
}
const plain={cloth:4,second:4,piping:165,side:167,fringe:89,gap:208};
export default {
    name:'Swoop chair',
    placed:28,
    copies:[
        {cells:{'12F94':[0,0,0]},yaw:270,at:[14.5,12.5],shape:'chair'},
        {cells:{'12F125':[0,0,0]},yaw:0,at:[13.5,15.5],shape:'chair'},
        {cells:{'14F77':[0,0,0],'14F78':[1,0,0]},yaw:0,at:[25,17],shape:'sofa'},
        {cells:{'15F147':[0,0,0],'15F148':[1,0,0]},yaw:0,at:[25,9],shape:'check',look:{...plain,cloth:109,second:111}},
    ],
    look:plain,
    surface:()=>'fabric',
    build:swoop,
};

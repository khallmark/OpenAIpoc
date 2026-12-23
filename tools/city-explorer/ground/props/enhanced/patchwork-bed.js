// A steel bedstead with ball finials and a patchwork quilt, over four cells. The
// sprite shows the foot and one long side. The headboard behind the pillows and
// the far side are inferred.
import {bar, cover, dome, knob, lean, mirror, plank} from './bed-parts.js';
import {pillow} from './four-poster-bed.js';

const W=10.5, L=16.4;

// [from, to, colors from the far hem to the near one]
const patches=[
    [-10.6,-9,['brown','brown','brown']],
    [-9,-3.4,['red','yellow','green']],
    [-3.4,3,['blue','blue','blue']],
    [3,7.4,['pink','pink','pink']],
    [7.4,12,['sky','sky','orange']],
    [12,14.6,['brown','brown','brown']],
];

function rail(k,y,z,r=.42) {
    k.tube([[-W,y,z],[W,y,z]],r,'steel',3);
}
function lattice(k,y,low,high,n) {
    for (let i=0;i<n;i++) {
        const x=-W+i*2*W/n, X=x+2*W/n;
        k.tube([[x,y,low],[X,y,high]],.15,'wire',3);
        k.tube([[x,y,high],[X,y,low]],.15,'wire',3);
        knob(k,[(x+X)/2,y,(low+high)/2],.5,'rose',{sides:4,rows:2});
    }
}

function bed(k) {
    for (const [y,tall,short] of [[-L,12.6,10.4],[L,10.4,8.7]]) {
        mirror(s=>{
            bar(k,[s*W,y,0],tall,.85,'steel',8);
            knob(k,[s*W,y,tall+.55],1.45,'steel',{sides:8,rows:4});
        });
        for (const x of [-W/2,0,W/2]) {
            bar(k,[x,y,2.6],short,.62,'steel');
            knob(k,[x,y,short+.45],1.3,'steel',{sides:7,rows:4});
        }
        rail(k,y,2.6);
        rail(k,y,6.3);
        lattice(k,y,2.6,6.3,2);
    }
    mirror(s=>plank(k,[s*(W-.3)-.35,-L,2.6],[s*(W-.3)+.35,L,4],'steel'));
    k.box([-W+.7,-L+.8,2.8],[W-.7,L-.8,5.8],'sheet',.5);

    // Every row of patches swells between its seams.
    for (const [from,to,colors] of patches) {
        const rows=[[0,0],[.5,.4],[1,0]].map(([t,out])=>[from+(to-from)*t,dome(W+.45+out,2,8.8+out)]);
        cover(k,rows,(_,j)=>colors[Math.floor(j*.3)]);
    }
    for (const [y,s,ink] of [[-10.6,1,'brown'],[14.6,-1,'brown']])
        k.face(dome(W+.45,2,8.8).map(([x,z])=>[x,y,z]),[0,y+3*s,3],ink);
    mirror(s=>lean(k,[s*5,-12.9,7.9],24,()=>pillow(k,[4.8,3.1,1.05],{sides:12,rows:4,trim:null,ink:(x,y,z)=>
        z<-.2 ? (s*x>0 ? 'pink' : 'blue') : x<-.6 ? 'red' : x<.2 ? 'yellow' : 'green'})));
}

export default {
    name:'Patchwork bed',
    placed:22,
    copies:[{cells:{'05F135':[0,0,0],'05F137':[1,0,0],'05F134':[0,1,0],'05F136':[1,1,0]},swaps:{'14F41':'05F135'},at:[28,27.5]}],
    look:{steel:223,wire:221,rose:113,sheet:222,brown:182,red:163,yellow:245,green:12,blue:202,pink:191,sky:99,orange:249},
    surface:key=>key==='steel' || key==='wire' ? 'chrome' : key==='rose' ? 'glaze' : 'fabric',
    build:bed,
};

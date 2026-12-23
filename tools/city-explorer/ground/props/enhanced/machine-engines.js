// The vehicle engines in the warehouse. Two come from the model library; the
// broad one with two boosters is not in it, so it is drawn here.
import {turned, up} from '../machines.js';
import {clip} from '../../shapes.js';
import {library} from './library.js';
import {pick} from './surface.js';
import {circle} from './parts.js';
import {barrel, mirror, SIDE} from './machine-parts.js';
import powergravData from './library/metro-powergrav.js';
import turboData from './library/sd-turbo.js';

const powergrav=library(powergravData), turbo=library(turboData);
// The sprites are bare dark steel, without the library's brass and bright casing.
const tints={'steel.casing.plate/0':39,'worn.trim/0':24,'brass.plate/0':53,'works.dark/0':41,'glow/0':243,'plate/0':72,'rust.trim/0':58};
const steel=look=>Object.fromEntries(Object.entries({...look,...tints,cut:243,core:70,spinner:241}).filter(([part])=>part in look || !part.includes('/')));
const finish=model=>key=>({cut:'matte',core:'matte',spinner:'steel'})[key] ?? model.surface(key);

// The smallest convex outline round flat points.
function hull(points) {
    const sorted=[...points].sort((a,b)=>a[0]-b[0] || a[1]-b[1]), half=list=>{
        const out=[];
        for (const p of list) {
            while (out.length>1 && (out.at(-1)[0]-out.at(-2)[0])*(p[1]-out.at(-2)[1])<=(out.at(-1)[1]-out.at(-2)[1])*(p[0]-out.at(-2)[0])) out.pop();
            out.push(p);
        }
        return out.slice(0,-1);
    };
    return [...half(sorted),...half([...sorted].reverse())];
}
// Draw a library engine through a transform, keeping what lies between two heights.
// The gearboxes on its sides are closed where a cut at `seam` opens them.
function drawn(k,model,scale,move,[low,high]=[-99,99],seam) {
    const open=[];
    model.draw({tall:k.tall,face(points,inside,ink) {
        const above=clip(points.map(move),2,low,1), kept=above.length ? clip(above,2,high,-1) : above;
        if (kept.length<3) return;
        k.face(kept,move(inside),ink);
        if (ink==='dark/0') open.push(...kept.filter(p=>Math.abs(p[2]-seam)<1e-6));
    }},scale);
    if (seam) mirror(s=>{ const edge=hull(open.filter(([x])=>x*s>0)); if (edge.length>2) k.face(edge,[edge[0][0],edge[0][1],seam-1],'dark/0'); });
}
const disc=(k,r,z,ink)=>k.face(circle(12,a=>[r*Math.cos(a),r*Math.sin(a),z]),[0,0,z-1],ink);
// What shows through the cage and down the bell: a dark core and the spinner on it.
function inner(k,[low,high],r,R,sides,spin=true) {
    k.loft([low,high].map(z=>circle(sides,a=>[r*Math.cos(a),r*Math.sin(a),z])),'core',{caps:false});
    disc(k,R,high,'cut');
    if (spin) k.lathe([[R*.42,high],[R*.3,high+1.1],[0,high+1.7]],'spinner',{sides:2});
}

function lyingEngine(k) {
    drawn(k,powergrav,7.8,([x,y,z])=>[x,y+1,z+4.5]);
    k.within(([x,y,z])=>[x,z*k.tall+1,4.5+up(y)],()=>inner(k,[up(-.7*7.8),up(1.5*7.8)],.55*7.8,.72*7.8,10));
}

// The same engine on end is two floors tall. The maps also stand its top half on
// the floor alone, so each half is an object of its own, closed where they meet.
const SPLIT=17.96;
function standingEngine(k,{half}) {
    const lower=half==='lower', S=9.1, base=up(S*3.03)-(lower ? 0 : SPLIT), along=t=>base+up(t*S);
    drawn(k,powergrav,S,([x,y,z])=>[x,-z*k.tall,up(y)+base],lower ? [0,SPLIT] : [0,99],lower ? SPLIT : undefined);
    if (lower) { inner(k,[along(-.7),SPLIT-.05],.55*S,.76*S,10,false); disc(k,.3*S,SPLIT-.03,'worn.trim/0'); }
    else inner(k,[0,along(1.5)],.55*S,.72*S,10);
}

function uprightTurbine(k) {
    const wide=1.12, S=5.16, along=t=>up((t+2.975)*S);
    drawn(k,turbo,S,([x,y,z])=>[x*wide,-z*k.tall*wide,up(y+2.975*S)]);
    inner(k,[along(-.7),along(1.45)],.86*S*wide,S*wide,12);
}

function boosterEngine(k) {
    const z=7;
    // A broad drum at the back, a ribbed middle, and a narrow bell that opens forward.
    barrel(k,[0,z],[[7.4,-21],[9.2,-19],[9.4,-9.4],[8.4,-7.6]],'drum',14);
    barrel(k,[0,z],[[7,-7.6],[7,6.4]],'works',10);
    for (const y of [-4.6,.8]) barrel(k,[0,z],[[8,y],[8.3,y+.8],[8,y+2]],'band',10);
    turned(k,[0,5.6,z],[[6,0],[7.2,1.4],[8,13.6],[7.4,14],[2.4,3.6],[0,3.4]],b=>b<2 ? 'bell' : b===2 ? 'lip' : 'throat',5);
    for (let i=0;i<4;i++) { const a=i*Math.PI/2+Math.PI/4, x=7.4*Math.cos(a), h=z+up(7.4*Math.sin(a)); k.prism([[x-1.2,h-.7],[x+1.2,h-.7],[x+1.2,h+.7],[x-1.2,h+.7]],'y',-7.4,6,'band'); }
    mirror(s=>{
        const h=z+s*up(9);
        barrel(k,[0,h],[[1.4,-23],[2.3,-18],[2.3,-6],[1.7,2.6]],'pod',8);
        barrel(k,[0,h],[[2.7,-11.4],[2.7,-9.4]],'band',8);
    });
}

const one=(tag,yaw,rest)=>({cells:{[tag]:[0,0,0]},at:[12,12],yaw,...rest});
export default [
    {
        name:'Slim engine',placed:68,
        copies:[{cells:{'30F102':[0,0,0],'30F104':[1,0,0]},yaw:SIDE}],
        look:steel(powergrav.look),surface:finish(powergrav),build:lyingEngine,
    },
    {
        name:'Slim engine tail',placed:33,copies:[one('30F106',-45,{shape:{half:'lower'}})],
        look:steel(powergrav.look),surface:finish(powergrav),build:standingEngine,
    },
    {
        name:'Slim engine bell',placed:61,copies:[one('30F107',-45,{at:[12,12,0],shape:{half:'upper'}})],
        look:steel(powergrav.look),surface:finish(powergrav),build:standingEngine,
    },
    {
        name:'Upright turbine',placed:110,copies:[one('30F100',45)],
        look:steel(turbo.look),surface:finish(turbo),build:uprightTurbine,
    },
    {
        name:'Booster engine',placed:59,
        copies:[{cells:{'30F103':[0,0,0],'30F105':[1,0,0]},yaw:SIDE}],
        look:{drum:52,works:243,band:39,bell:30,lip:24,throat:70,pod:72},
        surface:pick({works:'matte',throat:'matte',bell:'chrome',lip:'chrome'},'steel'),build:boosterEngine,
    },
];

// Blue-topped bar tables on wooden bases that splay toward the outer side.
// The corner tables stand free: the sprites leave a gap on both sides of them.
import {plate, snug} from './counter-runs.js';

const under=8.4, half=6;
const bands=[[.35,under],[0,under+.2],[0,under+.65],[0,under+1.05],[0,under+1.6],[.25,under+1.8]];
const rim=(band,j)=>j<0 ? (band ? 'top' : 'wood') : ['low','low','inlay','high','high'][band];

function table(k,shape='run') {
    if (shape==='run') {
        plate(k,{box:[-12,-half,12,half],free:'ns'},bands,rim);
        const slab=(x,X,out,ink)=>k.prism([[-9-out,0],[4+out,0],[4+out,under],[-4.8-out,under]],'x',x,X,ink);
        slab(-8.5,8.5,0,'wood');
        for (const x of [-7.2,5.9]) slab(x,x+1.3,.25,'strip');
        return;
    }
    plate(k,{box:[-half,-half,half,half],round:'nw',r:9,steps:5},bands,rim);
    // Both ridges on the diagonal carry a blue strip.
    const ring=(a,b,z)=>[[a,a+.9],[a+.9,a],[3.6,b],[3.6,2.8],[2.8,3.6],[b,3.6]].map(p=>[...p,z]);
    k.loft([ring(-7,-5.2,0),ring(-3,-3.4,under)],(_,j)=>j===0 || j===3 ? 'strip' : 'wood');
}

const pieces=(set,look,tags)=>tags.map(([n,yaw,shape])=>({cells:{[set+n]:[0,0,0]},yaw,look,...(shape && {shape})}));
const look={top:199,low:110,inlay:114,high:98,wood:114,strip:100};
export default {
    name:'Splayed bar table',
    placed:195,
    copies:[
        ...pieces('12F',look,[[45,0],[47,90],[48,180],[43,270],[44,0,'corner'],[46,90,'corner'],[49,180,'corner'],[42,270,'corner']]),
        ...pieces('35F',{...look,top:100},[[4,0],[6,90],[7,180],[2,270],[3,0,'corner'],[5,90,'corner'],[8,180,'corner'],[1,270,'corner']]),
    ],
    look,
    surface:key=>key==='wood' || key==='inlay' ? 'wood' : key==='top' ? 'stone' : 'paint',
    build:snug(table),
};

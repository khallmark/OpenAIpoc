// A half-tile-deep white bar with a dark top. A chrome foot rail runs in the
// recess along its front, and quarter-round corners end or turn a run.
import {bar, cap, section, snug, sweep} from './counter-runs.js';

function whiteBar(k,shape='run') {
    // The front faces north, or north-west round a corner. The back is on the tile's edge.
    const stations=shape==='corner' ? Array.from({length:7},(_,i)=>{
        const a=Math.PI*(1+i/12), o=[Math.cos(a),Math.sin(a)];
        return {p:o.map(v=>12+12*v),o,q:[12,12],i:o.map(v=>-v)};
    }) : [-12,12].map(x=>({p:[x,0],o:[0,-1],q:[x,12],i:[0,1]}));
    const body=['base','base','base','recess','recess','body','edge','edge','edge','top','body'];
    bar(k,stations,[[0,0,1],[-.4,0],[-.4,.95],[-1.5,.95],[-1.5,2.85],[-.4,2.85],[-.4,8.2],[0,8.2],[0,8.7],[-.2,8.9],[0,8.9,1]],j=>body[j],'body');
    const rail=section(stations,Array.from({length:6},(_,i)=>{
        const a=-i*Math.PI/3;
        return [-.75+.35*Math.cos(a),1.9-.35*Math.sin(a)/k.tall];
    }));
    sweep(k,rail,'rail');
    cap(k,rail[0],shape==='corner' ? [0,1] : [-1,0],'rail');
    cap(k,rail.at(-1),[1,0],'rail');
    if (shape!=='drinks') return;
    for (const [x,y] of [[2.4,4],[-.4,2.2]])
        k.lathe([[.85,8.9],[.85,11],[.35,11.6],[.35,12.3],[0,12.3]],'bottle',{at:[x,y],sides:6});
    k.lathe([[.5,8.9],[.7,10.1],[.55,10.1],[.4,9.1],[0,9.1]],'glass',{at:[5.2,2.4],sides:6});
}

const pieces=(set,look,tags)=>tags.map(([n,yaw,shape])=>({cells:{[set+n]:[0,0,0]},yaw,look,...(shape && {shape})}));
const look={body:232,base:232,top:241,edge:240,recess:240,rail:236,bottle:100,glass:223};
export default {
    name:'White bar',
    placed:115,
    copies:[
        ...pieces('06F',look,[[187,0],[186,90],[185,180],[188,270],[191,0,'corner'],[192,90,'corner'],[189,180,'corner'],[190,270,'corner']]),
        ...pieces('15F',{...look,body:17,base:17,top:52},
            [[47,0],[46,90],[45,180],[48,270],[51,0,'corner'],[52,90,'corner'],[49,180,'corner'],[50,270,'corner'],[57,90,'drinks']]),
    ],
    look,
    surface:key=>({rail:'chrome',recess:'matte',bottle:'glass',glass:'glass',top:'stone',edge:'stone'})[key] ?? 'plastic',
    build:snug(whiteBar),
};

// Small raspberry tables with blue edges, set out in rows that fan round a stage.
// Every one stands alone, so nothing has to meet.
import {outline, snug} from './counter-runs.js';

const under=9.1, top=10;

function table(k,{crop,row}={row:true}) {
    // Tables in a row are wider on the outer side.
    const lid=d=>row ? [[-9.4+d,-6.8+d],[9.4-d,-6.8+d],[7.4-d,6.8-d],[-7.4+d,6.8-d]] : outline({box:[-6.8,-6.8,6.8,6.8],round:crop,r:3},d);
    k.loft([[.5,under],[0,under+.25],[0,top-.15],[.35,top]].map(([d,z])=>lid(d).map(p=>[...p,z])),(band,j)=>j<0 && band ? 'top' : 'edge');
    const ring=(x,y,c,z)=>[[c-x,-y],[x-c,-y],[x,c-y],[x,y-c],[x-c,y],[c-x,y],[-x,y-c],[-x,c-y]].map(p=>[...p,z]);
    k.loft([row ? ring(4.6,3.2,.9,0) : ring(2.6,2.6,.9,0),row ? ring(6.2,4.8,1.1,under) : ring(4.8,4.8,1.1,under)],
        (_,j)=>j<0 ? 'panel' : j%2 ? 'strip' : 'panel');
}

const at=(n,yaw,shape)=>({cells:{['50F'+n]:[0,0,0]},yaw,shape});
export default {
    name:'Club table',
    placed:638,
    copies:[at(12,0,{row:true}),at(15,90,{row:true}),at(14,270,{row:true}),
        at(11,0,{crop:'nw'}),at(13,0,{crop:'ne'}),at(16,0,{crop:'sw'}),at(18,0,{})],
    look:{top:193,edge:99,panel:103,strip:99},
    surface:key=>key==='panel' ? 'paint' : 'plastic',
    build:snug(table),
};

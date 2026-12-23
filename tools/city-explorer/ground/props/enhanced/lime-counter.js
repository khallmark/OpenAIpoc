// Lime tops on mauve panels with gray ribs. The corner tables stand free of the runs.
import {plate, snug} from './counter-runs.js';

const under=8, top=9.1;

function counter(k,shape='run') {
    const run=shape==='run', w=run ? 8.5 : 3.5;
    plate(k,run ? {box:[-12,-6,12,6],free:'ns'} : {box:[-6,-6,6,6],round:'nw',r:5},[[0,under],[0,top-.2],[.2,top]],(band,j)=>j<0 && band ? 'top' : 'edge');
    plate(k,{box:[-w,-3.5,w,3.5]},[[0,0],[0,under]],'panel');
    if (run) for (const x of [-7,5.8]) plate(k,{box:[x,-3.8,x+1.2,3.8]},[[0,0],[0,under]],'rib');
    else {
        plate(k,{box:[-.7,-3.8,.7,3.8]},[[0,0],[0,under]],'rib');
        plate(k,{box:[-3.8,-.7,3.8,.7]},[[0,0],[0,under]],'rib');
    }
}

const at=(n,yaw,shape)=>({cells:{['10F'+n]:[0,0,0]},yaw,...(shape && {shape})});
export default {
    name:'Lime counter',
    placed:38,
    copies:[at(52,0),at(55,90),at(57,180),at(54,270),at(56,0,'corner'),at(58,90,'corner'),at(53,180,'corner'),at(51,270,'corner')],
    look:{top:140,edge:203,panel:108,rib:41},
    surface:key=>key==='rib' ? 'steel' : 'plastic',
    build:snug(counter),
};

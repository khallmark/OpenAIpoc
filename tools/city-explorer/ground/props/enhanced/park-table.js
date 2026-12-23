// Narrow stone-topped park tables on wooden slabs. One has a grooved slab and a
// second, shorter leg.
import {plate, snug} from './counter-runs.js';

function table(k,shape='plain') {
    const wide=shape==='grooved' ? 5 : 3.5;
    k.box([-5,-9.5,8.1],[wide,8.8,9.2],'top');
    if (shape==='plain') return k.box([-3.6,-8,0],[2.6,7.4,8.1],'wood');
    k.box([-4,-8,0],[-.6,8,8.1],'wood');
    k.box([-.6,-7.4,0],[.2,7.4,8.1],'groove');
    k.box([.2,-8,0],[1.6,8,8.1],'wood');
    k.box([1.6,0,0],[4.4,4,6],'wood');
}

export default {
    name:'Stone-topped park table',
    placed:6,
    copies:[{cells:{'11F39':[0,0,0]},shape:'plain'},{cells:{'11F42':[0,0,0]},shape:'grooved'}],
    look:{top:22,wood:170,groove:65},
    surface:key=>key==='top' ? 'stone' : key==='groove' ? 'matte' : 'wood',
    build:snug(table),
};

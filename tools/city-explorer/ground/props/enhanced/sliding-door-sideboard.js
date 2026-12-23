// A low sideboard on short legs. Two gray sliding doors leave one end open, and
// a blue marbled top hangs over the front. The back is plain.
import {board, casing, cover, east, slab, south} from './cabinet-parts.js';

const L=17.5, D=13.4;

function sideboard(k,{mirror}) {
    k.within(([x,y,z])=>[mirror ? -x : x,y,z],()=>{
        for (const x of [-L+.7,L-.7]) for (const y of [1,D-.7]) board(k,[x-.55,y-.55,0],[x+.55,y+.55,2],'leg','bt');
        casing(k,[-L,0,1.9],[L,D,8.9],'wood','inside',[[-L+.9,2.7,L-.9,8.6]]);
        cover(k,[-L-.9,0,8.9],[L+.9,D+1.1,9.6],'top');
        // The doors run in two tracks, one behind the other.
        slab(k,[-9.6,2.75],[6,8.55],D-1.1,'door',.4);
        slab(k,[5.4,2.75],[L-.95,8.55],D-.65,'door',.4);
        k.box([-9.6,D-1.1,2.75],[-9.1,D-.55,8.55],'edge');
        k.box([5.4,D-.65,2.75],[5.9,D-.1,8.55],'edge');
        for (const [x,y] of [[-8.2,D-.75],[L-2,D-.3]]) k.box([x-.45,y,5],[x+.45,y+.3,6.2],'handle');
    });
}

export default {
    name:'Sliding-door sideboard',
    placed:16,
    copies:[
        {cells:{'14F68':[0,1,0],'14F69':[0,0,0]},shape:{mirror:true},...east(27)},
        {cells:{'15F139':[0,1,0],'15F140':[0,0,0]},shape:{mirror:true},...east(24.5)},
        {cells:{'15F141':[0,0,0],'15F142':[1,0,0]},shape:{mirror:false},...south(25)},
    ],
    look:{top:102,wood:95,inside:168,door:220,edge:240,handle:98,leg:180},
    surface:key=>key==='top' ? 'marble' : key==='wood' || key==='leg' ? 'wood' : key==='inside' ? 'matte' : key==='handle' ? 'chrome' : 'plastic',
    build:sideboard,
};

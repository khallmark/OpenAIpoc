// A small bedside cabinet with a frosted window above an open shelf. A clock
// stands in for the red blur in the shelf. The slum copy is the same, but worn.
import {casing, cover, south} from './cabinet-parts.js';
import {circle} from './parts.js';

function cabinet(k) {
    const W=5.9, D=11.6;
    casing(k,[-W,0,0],[W,D,9.5],'wood','inside',[[-W+1,5.2,W-1,8.8,.5],[-W+1,.9,W-1,4.3,8]]);
    cover(k,[-W-.05,0,9.5],[W+.05,D+.3,10.2],'top',.15);
    k.box([-W+1.1,D-.5,5.3],[W-1.1,D-.25,8.7],'pane');
    k.box([-W,D,4.4],[W,D+.25,5],'top');
    // The clock sits on two feet.
    k.loft([[1.8,0],[1.9,1.3],[1.6,1.6]].map(([r,y])=>circle(10,a=>[r*Math.cos(a),D-3.6+y,2.5+r*Math.sin(a)/k.tall])),(b,j)=>j<0 && b ? 'dial' : 'clock');
    for (const x of [-1.2,1.2]) k.box([x-.3,D-3.4,.9],[x+.3,D-2.4,1.7],'clock');
}

const worn={wood:117,top:174,inside:77,pane:230,clock:119,dial:19};
export default {
    name:'Bedside cabinet',
    placed:32,
    copies:[
        {cells:{'14F107':[0,0,0]},...south(17.9,12)},{cells:{'50F125':[0,0,0]},...south(13,7)},
        {cells:{'28F199':[0,0,0]},...south(14.5),look:worn},
    ],
    look:{wood:95,top:169,inside:181,pane:221,clock:163,dial:230},
    surface:key=>({pane:'glass',clock:'paint',dial:'paper',inside:'matte'})[key] ?? 'wood',
    build:cabinet,
};

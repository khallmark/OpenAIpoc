// A wooden armchair with a tall lattice back and a pale cushion.
import {ring} from '../seating.js';
import {pair, stick} from './chair-parts.js';
import {pick} from './surface.js';

const w=4.2, d=4.2, seat=3.7, arm=6.2, top=12.3;
function chair(k) {
    const lean=z=>-d-Math.max(0,z-seat)*.08;
    pair(s=>{
        stick(k,[[s*w,d,0],[s*w,d,arm]],.95,.95,'wood');
        stick(k,[[s*w,-d,0],[s*w,-d,seat],[s*w,lean(top),top]],.95,.95,'dark');
        // The arm dips a little toward the back.
        stick(k,[[s*w,lean(arm),arm-.5],[s*w,0,arm-.1],[s*w,d+.7,arm+.15]],1.1,.6,'wood');
        stick(k,[[s*w,-d,seat-.9],[s*w,d,seat-.9]],.6,1.3,'wood');
        stick(k,[[s*w*.34,lean(seat),seat],[s*w*.34,lean(top),top]],.7,.45,'dark');
    });
    for (const y of [-d,d]) stick(k,[[-w,y,seat-.9],[w,y,seat-.9]],.6,1.3,'wood');
    stick(k,[[-w-.5,lean(top),top],[w+.5,lean(top),top]],.8,.9,'dark');
    for (const z of [5.4,7,8.6,10.2]) stick(k,[[-w,lean(z),z],[w,lean(z),z]],.4,.6,'wood');
    const pad=(size,z)=>ring(20,(w-.1)*size,(d-.1)*size,.3).map(([x,y])=>[x,y+.2,z]);
    k.loft([[.95,seat-.4],[1,seat],[.98,seat+.4],[.88,seat+.7],[.5,seat+.85]].map(p=>pad(...p)),'pad');
}

export default {
    name:'Lattice armchair',
    placed:16,
    copies:[{cells:{'15F160':[0,0,0]},at:[19,9]},{cells:{'15F161':[0,0,0]},at:[9,19],yaw:-90}],
    look:{wood:117,dark:70,pad:124},
    surface:pick({pad:'fabric'},'wood'),
    build:chair,
};

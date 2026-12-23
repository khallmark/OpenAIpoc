// A blue wooden armchair with a high seat and yellow cushions.
import {ring} from '../seating.js';
import {pair, stick} from './chair-parts.js';
import {pick} from './surface.js';

const w=4.5, d=4.2, seat=6.3, arm=9.2, top=11.8;
function chair(k) {
    pair(s=>{
        stick(k,[[s*w,d,0],[s*w,d,arm]],.85,.85,'frame');
        stick(k,[[s*w,-d,0],[s*w,-d,top]],.85,.85,'frame');
        stick(k,[[s*w,-d,arm],[s*w,d+1,arm]],1,.6,'frame');
        for (const z of [2.6,seat-.35]) stick(k,[[s*w,-d,z],[s*w,d,z]],.55,.6,'frame');
    });
    for (const y of [-d,d]) for (const z of [1.8,seat-.35]) stick(k,[[-w,y,z],[w,y,z]],.55,.6,'frame');
    for (const z of [7.9,top-.4]) stick(k,[[-w,-d,z],[w,-d,z]],.55,.7,'frame');
    const pad=(size,z)=>ring(16,(w-.3)*size,(d-.2)*size,.25).map(([x,y])=>[x,y,z]);
    k.loft([[.97,seat-.25],[1,seat+.15],[.97,seat+.5],[.8,seat+.72]].map(p=>pad(...p)),'pad');
    // The back cushion fills the frame between its rails.
    const back=(size,y)=>ring(16,(w-.35)*size,1.75*size,.3).map(([x,z])=>[x,y-d,z+9.65]);
    k.loft([[.85,-.55],[1,-.2],[1,.35],[.82,.75]].map(p=>back(...p)),'pad');
}

export default {
    name:'Blue bar armchair',
    placed:69,
    copies:[{cells:{'12F121':[0,0,0]},at:[16.5,16.5]},{cells:{'12F122':[0,0,0]},at:[15.25,18.75],yaw:-90}],
    look:{frame:105,pad:159},
    surface:pick({pad:'fabric'},'paint'),
    build:chair,
};

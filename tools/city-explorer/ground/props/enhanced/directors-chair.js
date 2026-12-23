// A folding film director's chair: crossed wooden legs, level arms and canvas.
import {pair, stick} from './chair-parts.js';
import {pick} from './surface.js';

const w=6, d=5.6, seat=6.2, arm=10.4, top=16.3;
function chair(k) {
    // Legs cross in front and behind, one ahead of the other.
    for (const y of [-d,d]) pair(s=>stick(k,[[-s*w,y+s*.35,.4],[s*w,y+s*.35,seat]],.6,1,'wood'));
    pair(s=>{
        for (const z of [.35,seat]) stick(k,[[s*w,-d-.8,z],[s*w,d+.8,z]],1,.9,'wood');
        stick(k,[[s*w,d-.3,seat],[s*w,d-.3,arm]],.6,.9,'post');
        stick(k,[[s*w,-d,seat],[s*w,-d-.3,top]],.7,1,'wood');
        stick(k,[[s*w,-d-.2,arm],[s*w,d+1.6,arm]],1.5,.65,'wood');
        // Canvas wraps each back post.
        k.box([s*w-.62,-d-.95,top-4],[s*w+.62,-d+.45,top-.3],'canvas',.2);
    });
    // Slung cloth sags between its two rails.
    const sling=(at,thick)=>k.loft([-1,-.6,-.2,.2,.6,1].map(t=>at(t*w,1-t*t,thick)),'canvas',{caps:false});
    sling((x,sag,t)=>[[-d+.2,0],[d-.2,0],[d-.2,-t],[-d+.2,-t]].map(([y,z])=>[x,y,seat+.35-sag*.7+z]),.2);
    sling((x,sag,t)=>[[0,top-4],[t,top-4],[t,top-.3],[0,top-.3]].map(([y,z])=>[x,-d-.4-sag*.7+y,z]),.35);
}

export default {
    name:"Director's chair",
    placed:8,
    copies:[{cells:{'50F234':[0,0,0]},at:[10.75,16.25]}],
    look:{wood:173,post:180,canvas:202},
    surface:pick({canvas:'fabric'},'wood'),
    build:chair,
};

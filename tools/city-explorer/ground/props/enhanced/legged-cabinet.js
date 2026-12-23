// A shallow two-door cabinet on a thin frame, with a shelf slung near the floor.
// Against the west wall its right door is missing. The slum copy has a broken
// top and a snapped shelf.
import {board, casing, cover, east, knob, slab, south} from './cabinet-parts.js';

const L=13.6, D=9.6;

function cabinet(k,{open,broken}) {
    for (const x of [-L+.35,L-.35]) {
        for (const y of [.35,D-.35]) board(k,[x-.35,y-.35,0],[x+.35,y+.35,10.4],'frame','bt');
        board(k,[x-.3,.7,.2],[x+.3,D-.7,.65],'frame','kf');
    }
    const holes=open ? [[.3,5.4,L-1.1,10,7.5]] : broken ? [[2.9,5.4,L-1.1,10,7.5]] : [];
    casing(k,[-L+.6,.3,5],[L-.6,D-.5,10.4],'wood','inside',holes);
    const door=(x,X,at)=>{
        slab(k,[x,5.4],[X,10],D-.5,'door',.4);
        knob(k,at,D-.1,8.2,.95,'knob');
    };
    door(-L+1,open || !broken ? -.1 : 2.6,-L+2.7);
    if (!open && !broken) door(.1,L-1,6.6);
    if (broken) {
        // The front board is whole. The one behind it has lost a piece.
        board(k,[-L,D/2,10.4],[L,D+.2,11],'top');
        board(k,[-L,0,10.4],[3.2,D/2-.05,11],'top');
        board(k,[8.6,0,10.4],[L,D/2-.05,11],'top');
        k.prism([[3.2,0],[3.2,D/2-.05],[4.4,D/2-.05],[5.6,1.2],[5,0]],'z',10.4,11,'top');
        const half=points=>k.prism(points,'y',.8,D-.6,'shelf');
        half([[-L+.7,2.9],[-L+.7,2.4],[-3.4,.05],[-2.2,.1],[-3,.6]]);
        half([[L-.7,2.9],[L-.7,2.4],[2,.05],[.8,.1],[1.8,.6]]);
        // The loose right door hangs from one hinge.
        k.at([L-1.2,D-.4],194,()=>k.box([0,-.4,4.2],[8.6,0,8.8],'door'));
    } else {
        cover(k,[-L,0,10.4],[L,D+.2,11],'top',.15);
        board(k,[-L+.6,.5,2.3],[L-.6,D-.4,2.85],'shelf');
    }
}

export default {
    name:'Legged cabinet',
    placed:36,
    copies:[
        {cells:{'14F118':[0,0,0],'14F119':[1,0,0]},shape:{},...south(24.4,7)},
        {cells:{'14F116':[0,1,0],'14F117':[0,0,0]},shape:{open:true},...east(26.4,8)},
        {cells:{'28F187':[0,0,0],'28F188':[1,0,0]},shape:{broken:true},...south(24.4,7),
            look:{frame:180,wood:117,top:117,shelf:174,door:240,inside:77,knob:221}},
    ],
    look:{frame:180,wood:170,top:95,shelf:95,door:170,inside:68,knob:162},
    surface:(key,ink)=>key==='knob' ? 'glaze' : key==='inside' || ink===240 ? 'matte' : 'wood',
    build:cabinet,
};

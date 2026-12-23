// The eyed consoles and pod chairs of the UFO crew, the dark eggs in the bone
// racks, and burning wreckage.
import {circle} from './parts.js';
import {bone} from './ufo-parts.js';

// A stalk on a domed foot bends back, then forward to a glowing eye over two
// feelers. It faces +x. The sprites show two feelers from different sides.
function console(k) {
    k.loft([[10.5,0],[10.5,.7],[9.2,1.9],[6.6,3],[4,4.2]].map(([r,z])=>circle(16,a=>[r*Math.cos(a),r*Math.sin(a),z])),'hide');
    bone(k,[[0,0,3,4.2],[-1.6,0,5.4,3],[-3,0,8.6,2.7],[-1.8,0,11.6,2.7],[2,0,12.8,3]],'hide',{sides:4,steps:2,round:false});
    // The eye, ringed from its pupil outward.
    const ink=['core','amber','ember','ember','lid','lid','hide'], [c,s]=[Math.cos(.35),Math.sin(.35)];
    const ring=t=>circle(12,a=>{
        const [f,u,v]=[4.3*Math.cos(t),4.3*Math.sin(t)*Math.cos(a),4.3*Math.sin(t)*Math.sin(a)];
        return [5+c*f-s*v,u,12.7+(s*f+c*v)/k.tall];
    });
    k.loft([.02,.35,.65,1,1.35,1.75,2.2,2.7].map(ring),band=>ink[band]);
    for (const m of [-1,1]) {
        bone(k,[[-2.4,m*1.6,8,1.5],[2.6,m*4.6,6.6,1.25],[7.4,m*6.6,6.6,1.2],[9.4,m*7.3,8,1]],'hide');
        k.ball([9.8,m*7.5,8.9],[1.3,1.3,.85],'tip',{sides:8,rows:5});
    }
}

// Ropes of hide curl from a hood over the sitter down to the lip of the seat. It faces +x.
function chair(k) {
    const rope=(knots,steps=2)=>bone(k,knots.map(p=>p.length<4 ? [...p,1.55] : p),'hide',{sides:3,steps});
    for (const m of [-1,1]) {
        rope([[3.4,m*.8,16.4],[-3,m*4.8,15.4],[-8.6,m*8.8,10.6],[-9.2,m*9.4,6],[-5,m*9.2,2.6],[3,m*8.6,1.6],[9.4,m*5.6,1.4],[10.4,0,1.4]]);
        rope([[-9,m*9.3,7],[-1.6,m*8.2,8.6],[2.6,m*6.2,5.6],[6.4,m*6.6,2]]);
        rope([[-6,m*9,3,1.6],[-8,m*9.2,1.4,1.9],[-9.4,m*9.6,.9,1.6]],1);
    }
    rope([[3.4,0,16.4],[-5,0,14.6],[-10,0,8],[-6.6,0,3],[1,0,2.4],[10.2,0,1.4]]);
    rope([[-8.8,-9,9.6],[-10.2,0,9],[-8.8,9,9.6]]);
    rope([[-3,-9,2.4],[-3.6,0,2.6],[-3,9,2.4]],1);
}

// Bright at the crown and black below, like a coal seen through smoked glass.
const bands=[[.27,'core'],[.5,'amber'],[.68,'glow'],[.88,'ember'],[1.1,'lid'],[1.4,'shade'],[1.75,'black'],[2.2,'black']];
function egg(k) {
    const ring=t=>circle(14,a=>[10.7*Math.sin(t)*Math.cos(a),10.7*Math.sin(t)*Math.sin(a),Math.max(0,5.5+8.4*Math.cos(t))]);
    k.loft([ring(.01),...bands.map(([t])=>ring(t))],band=>bands[band][1]);
}

// A lump still burning, with flames that lean one way.
function fire(k) {
    const lump=(x,y,z,r,h,seed,ink)=>k.loft([.15,.6,1.05,1.5,2].map(t=>circle(8,a=>{
        const d=r*(1+.16*Math.sin(3*a+seed+t*4));
        return [x+d*Math.sin(t)*Math.cos(a),y+d*Math.sin(t)*Math.sin(a),Math.max(0,z+h*Math.cos(t))];
    })),ink);
    lump(3,-1.5,2.6,7.6,4.4,0,'flame');
    lump(-3.5,3,1.8,5,3,2,'flame');
    lump(5.5,-3.5,5,4,3.2,4,'amber');
    for (const [x,y,h,r,lean,ink] of [[5,-3,12.6,3.6,-4,'flame'],[.6,1,12,3.1,-4.6,'violet'],[-3.6,4,9.4,2.7,-3.6,'violet'],[7,-6,9.4,2.5,-2.4,'amber'],[1,-5,10.4,2.6,-3.4,'flame']])
        bone(k,[[x,y,2,r],[x+.6,y,h*.42,r],[x+lean*.4,y,h*.7,r*.62],[x+lean,y+lean*.2,h,.25]],ink,{steps:2,round:false});
}

const each=(tags,yaw)=>tags.map(tag=>({cells:{[tag]:[0,0,0]},yaw}));
const glow={core:213,amber:214,glow:161,ember:90,lid:166,shade:133,black:244};

export default [
    {name:'Eyed console',placed:132,build:console,soft:true,look:{...glow,hide:73,tip:217},
        surface:key=>key==='hide' ? 'leather' : 'glaze',
        copies:[...each(['51F163','52F163'],0),...each(['51F166','52F166'],90),...each(['51F164','52F164'],180),...each(['51F165','52F165'],270)]},
    {name:'Alien pod chair',placed:106,build:chair,soft:true,look:{hide:73},surface:()=>'leather',
        copies:[...each(['51F159'],0),...each(['51F161'],90),...each(['51F162'],180),...each(['51F160'],270)]},
    {name:'Smoked egg',placed:258,build:egg,soft:true,look:glow,surface:()=>'glaze',copies:each(['51F190','52F190','53F192','54F192'],0)},
    {name:'Burning wreckage',placed:89,build:fire,soft:true,look:{flame:215,amber:214,violet:190},surface:()=>'matte',copies:each(['51F25'],0)},
];

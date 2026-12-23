// Home electrics on the shop floor. The sprites don't say what the smaller ones
// are, so their inner parts are read off the shapes.
import {player} from './shop-goods.js';

const slab=(k,[x,y,z],[X,Y,Z],ink)=>k.prism([[x,y],[X,y],[X,Y],[x,Y]],'z',z,Z,ink);

// A flat glass screen standing on a long green cabinet.
function television(k,{louvre}) {
    k.box([-11.4,-6.3,.4],[11.4,6.2,8.4],'cabinet',.35);
    slab(k,[-10.8,-5.7,0],[10.8,5.6,.4],'foot');
    k.box([-11.7,-6.6,8.4],[11.7,6.5,9.2],'lip',.3);
    // A groove all the way round, then two doors.
    for (const [yaw,w,d] of [[0,11.42,6.22],[180,11.42,6.32],[90,6.32,11.42],[270,6.22,11.42]]) k.at([0,0],yaw,()=>
        k.face([[.3-w,d,6.4],[w-.3,d,6.4],[w-.3,d,6.85],[.3-w,d,6.85]],[0,0,6],'groove'));
    for (const x of [-10.6,.15]) k.box([x,6.1,1],[x+10.45,6.42,5.9],'cabinet');
    for (const x of [-1.2,.8]) k.box([x,6.4,3.6],[x+.4,6.75,4.9],'trim');
    for (const x of [-6,6]) k.box([x-2.2,-1.5,9.2],[x+2.2,2.1,9.55],'frame');
    k.box([-11,-.5,9.5],[11,1.1,17.85],'frame',.3);
    // Glass over a hilly picture. The back is a plain vented panel.
    const top=louvre ? 14.8 : 17, front=(points,o,ink)=>k.face(points.map(([x,z])=>[x,1.1+o,z]),[0,-5,13],ink);
    front([[-10,10.2],[10,10.2],[10,top],[-10,top]],.05,'glass');
    const hill=louvre ? [[-10,12.4],[-7,13.4],[-3.5,13.7],[2,13],[10,11.6]] : [[-10,12.8],[-7.5,13.9],[-5,13],[-1,13.4],[4,12.5],[10,12.9]];
    for (let i=1;i<hill.length;i++) front([[hill[i-1][0],10.2],[hill[i][0],10.2],hill[i],hill[i-1]],.1,'scene');
    for (const [x,X,z,Z] of [[-10.4,10.4,9.9,10.3],[-10.4,10.4,top-.1,top+.3],[-10.4,-9.8,9.9,top+.3],[9.8,10.4,9.9,top+.3]]) k.box([x,1,z],[X,1.45,Z],'trim');
    if (louvre) for (let i=0;i<3;i++) k.box([-10.2,1,15.5+i*.75],[10.2,1.5,15.9+i*.75],'trim');
    for (let i=0;i<4;i++) k.box([-7,-.75,12+i],[7,-.45,12.35+i],'foot');
}

// A sloped worktop with four bars in a lit tray, and controls on the low side.
function griddle(k) {
    const w=6.4, d=6.7, z=y=>8.1-y*.2, plate=(e,o)=>[[e-w,e-d],[w-e,e-d],[w-e,d-e],[e-w,d-e]].map(([x,y])=>[x,y,z(y)+o]);
    const flat=(e,h)=>[[e-w,e-d,h],[w-e,e-d,h],[w-e,d-e,h],[e-w,d-e,h]];
    slab(k,[-w+.5,-d+.5,0],[w-.5,d-.5,.5],'foot');
    k.loft([flat(.15,.5),flat(.15,5)],'case',{caps:false});
    k.loft([flat(.15,5),flat(0,5),plate(0,-.2),plate(.2,0)],band=>band===2 ? 'rim' : 'shell',{caps:false});
    const edge=plate(.2,0), top=plate(1.3,.12), bed=plate(1.5,-.8), out=[[0,-9,7],[9,0,7],[0,9,7],[-9,0,7]];
    for (let i=0;i<4;i++) { const n=(i+1)%4; k.face([edge[i],edge[n],top[n],top[i]],[0,0,-60],'rim'); k.face([top[i],top[n],bed[n],bed[i]],out[i].map((v,j)=>j<2 ? v*3 : v),'shell'); }
    k.face(bed,[0,0,0],'tray');
    for (let i=0;i<4;i++) { const x=-3.6+i*2.4; k.tube([[x,-4.9,z(-4.9)-.25],[x,4.9,z(4.9)-.25]],.62,i%2 ? 'bar' : 'warm',4); }
    // Vents and three knobs.
    for (let i=0;i<6;i++) k.box([-5.4+i*1.15,d-.2,1],[-4.8+i*1.15,d+.1,4.3],'vent');
    for (const h of [1.6,2.8,4]) k.within(([x,y,q])=>[3.6+x,d-.15+q,h+y/k.tall],()=>k.lathe([[.6,0],[.55,.45],[0,.5]],'knob',{sides:3}));
}

// An upright cabinet whose raked front is glass over five dark rods.
function heater(k) {
    const w=6.1, back=-3.9, foot=3.9, top=13.6, base=4.2, y=q=>foot-.2-(q-base)/(top-base)*5.6;
    k.box([-w,back,0],[w,foot,base],'base',.25);
    k.loft([[[-w+.3,back+.2,base],[-w+.3,y(base),base],[-w+.3,y(top),top],[-w+.3,back+.2,top]],
        [[w-.3,back+.2,base],[w-.3,y(base),base],[w-.3,y(top),top],[w-.3,back+.2,top]]],'shell');
    const front=(a,b,p,q,o)=>[[a,y(p)+o,p],[b,y(p)+o,p],[b,y(q)+o,q],[a,y(q)+o,q]];
    k.face(front(-5,5,base+.5,top-.6,.05),[0,-9,8],'tray');
    for (const [a,b,p,q] of [[-5.8,-4.9,base,top],[4.9,5.8,base,top],[-4.9,4.9,base,base+.6],[-4.9,4.9,top-.6,top]]) k.loft([front(a,b,p,q,0),front(a,b,p,q,.55)],'rim');
    for (let i=0;i<5;i++) { const x=-3.8+i*1.9; k.tube([[x,y(base+.7)+.45,base+.7],[x,y(top-.8)+.45,top-.8]],.5,i%2 ? 'warm' : 'bar',4); }
    for (const s of [-1,1]) k.face([[s*(w-.28),back+1,base+.9],[s*(w-.28),y(base+.9)-.8,base+.9],[s*(w-.28),y(top-1.4)-.8,top-1.4],[s*(w-.28),back+1,top-1.4]],[0,-1,8],'pane');
    for (let i=0;i<4;i++) k.box([-4,back-.12,1+i*.7],[4,back+.1,1.3+i*.7],'vent');
}

const at=(tag,spot,more={})=>({cells:{[tag]:[0,0,0]},at:spot,...more});
const material=key=>({glass:'glass',pane:'glass',scene:'glaze',trim:'steel',rim:'steel',bar:'steel',warm:'glaze',knob:'chrome',vent:'matte',foot:'matte',tray:'matte'})[key];

export default [
    {
        name:'Shop television',
        placed:12,
        // The slum one is the same set with a stained cabinet; the stains are left out.
        copies:[at('12F103',[12,17.1],{shape:{}}),at('12F104',[12,17.1],{shape:{louvre:true}}),at('28F159',[12,17.1],{shape:{}})],
        look:{cabinet:103,lip:128,groove:107,frame:126,glass:98,scene:102,trim:239,foot:132},
        surface:key=>material(key) ?? 'paint',
        build:television,
    },
    {
        name:'Shop record player',
        placed:6,
        copies:[at('12F102',[14.2,17]),at('12F105',[16,16.6])],
        surface:ink=>[232,234].includes(ink) ? 'chrome' : ink===98 ? 'glass' : 'plastic',
        build:player,
    },
    {
        name:'Sloped shop griddle',
        placed:15,
        copies:[at('12F101',[13.8,16.8]),at('12F106',[15.8,15.2],{yaw:-90})],
        look:{foot:244,case:241,shell:14,rim:98,tray:243,bar:236,warm:226,vent:244,knob:234},
        surface:key=>material(key) ?? 'plastic',
        build:griddle,
    },
    {
        name:'Slanted shop heater',
        placed:6,
        copies:[at('12F107',[16.2,19.4]),at('28F147',[13.9,17.5])],
        look:{base:83,shell:14,rim:98,tray:243,bar:239,warm:226,pane:104,vent:244},
        surface:key=>material(key) ?? 'plastic',
        build:heater,
    },
];

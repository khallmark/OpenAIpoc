// A long two-slot toaster on a dark base. x runs along it, with the lever at +x.
// The base reaches 2 units below the floor line, so it also rests on a belt.
import {oblong} from '../machines.js';

const L=8.2, W=3.1, H=5.6, slots=[[-1.95,-.35],[.35,1.95]], end=6.3, deep=2.4;

function toaster(k) {
    const ring=(w,d,r,z)=>oblong(w,d,r,3).map(([a,b])=>[a,b,z]);
    k.loft([ring(L+.4,W+.4,1.6,-2),ring(L+.4,W+.4,1.6,.9),ring(L+.1,W+.1,1.4,1.3)],'base');
    k.loft([ring(L,W,1.4,1.3),ring(L,W,1.4,4.7),ring(L-.2,W-.2,1.3,5.2)],'steel',{caps:false});
    k.loft([ring(L-.2,W-.2,1.3,5.2),ring(L-.5,W-.4,1,5.5),ring(L-.8,W-.6,.02,H)],'top',{caps:false});
    // The lid is laid round the two slots, so they are real openings.
    const x=L-.8, y=W-.6, lid=(a,b,c,d)=>k.face([[a,b,H],[c,b,H],[c,d,H],[a,d,H]],[0,0,0],'top');
    lid(-x,-y,-end,y);
    lid(end,-y,x,y);
    for (const [a,b] of [[-y,slots[0][0]],[slots[0][1],slots[1][0]],[slots[1][1],y]]) lid(-end,a,end,b);
    for (const [a,b] of slots) {
        const wall=(p,q,out)=>k.face([[...p,H],[...q,H],[...q,H-deep],[...p,H-deep]],[...out,H],'slot');
        wall([-end,a],[end,a],[0,a-1]);
        wall([-end,b],[end,b],[0,b+1]);
        wall([-end,a],[-end,b],[-end-1,(a+b)/2]);
        wall([end,a],[end,b],[end+1,(a+b)/2]);
        k.face([[-end,a,H-deep],[end,a,H-deep],[end,b,H-deep],[-end,b,H-deep]],[0,0,0],'slot');
        // Bright guide wires along each slot.
        for (const e of [a,b]) k.tube([[-end,e,H+.05],[end,e,H+.05]],.14,'wire',4);
    }
    // Lever in its track, and a browning dial.
    k.box([L-.1,-.45,2],[L+.12,.45,4.9],'slot');
    k.box([L,-1.1,3.9],[L+1.3,1.1,4.6],'base',.2);
    k.tube([[L-.1,1.9,2.2],[L+.35,1.9,2.2]],.6,'base',8);
}

export default {
    name:'Slot toaster',
    placed:26,
    copies:[
        {cells:{'21F165':[0,0,0]},at:[9,13],yaw:300},
        {cells:{'21F166':[0,0,0]},at:[9,13],yaw:62},
        {cells:{'21F167':[0,0,0]},at:[9,11],yaw:0},
        {cells:{'21F168':[0,0,0]},at:[9.5,12.5],yaw:270},
    ],
    look:{base:85,steel:221,top:132,slot:68,wire:234},
    surface:key=>({base:'plastic',steel:'steel',top:'paint',slot:'matte',wire:'chrome'})[key],
    build:toaster,
};

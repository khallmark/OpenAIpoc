// A marble cabinet with sliding glass doors in a teal frame, left open at one
// end. Cabinets meet end to end in rows. The glass is not see-through, because
// the props have no clear material.
import {casing, cover, east, south} from './cabinet-parts.js';

const L=11.6, D=14.2;

function cabinet(k,{mirror,short=0}) {
    k.within(([x,y,z])=>[mirror ? -x : x,y,z],()=>{
        // Short copies stop before the wall beside them.
        const R=L-short;
        casing(k,[-L,0,0],[R,D,8],'marble','inside',[[-L+.8,.9,R-.8,7.5]]);
        cover(k,[-L,0,8],[R,D+.3,8.8],'marble',.15);
        for (const [z,Z] of [[.35,.95],[7.4,8]]) k.box([-L+.1,D-.2,z],[R-.1,D+.25,Z],'frame');
        for (const x of [-L+.1,R-.8]) k.box([x,D-.2,.95],[x+.7,D+.25,7.4],'frame');
        const open=R-4.4, half=(-L+.8+open)/2;
        for (const [x,X,y] of [[-L+.8,half+.4,D-.5],[half-.4,open,D-1]]) {
            k.box([x,y-.3,.95],[X,y,7.4],'glass');
            k.box([X-.5,y,.95],[X,y+.15,7.4],'stile');
        }
        k.box([-L+.8,.5,4],[R-.8,D-2,4.3],'shelf');
    });
}

const plain={mirror:false}, turned={mirror:true};
export default {
    name:'Glass-front cabinet',
    placed:32,
    copies:[
        {cells:{'14F88':[0,0,0]},shape:plain,...south(12)},{cells:{'15F158':[0,0,0]},shape:plain,...south(12)},
        {cells:{'14F87':[0,0,0]},shape:{mirror:true,short:3},...south(12)},{cells:{'15F157':[0,0,0]},shape:turned,...south(12)},
        {cells:{'14F89':[0,0,0]},shape:turned,...east(12)},
    ],
    look:{marble:234,inside:70,frame:225,glass:99,stile:152,shelf:221},
    surface:key=>({marble:'marble',inside:'matte',glass:'glass'})[key] ?? 'paint',
    build:cabinet,
};

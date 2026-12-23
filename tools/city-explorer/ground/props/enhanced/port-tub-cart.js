// An open blue tub on two white runners, left in crowds outside the spaceports.
// Each runner has a round hub at the front and a raised fin at the back. One
// port section holds 91, so hidden faces are left out and the count stays low.
import {ring} from '../seating.js';
import {circle} from './parts.js';
import {pair} from './chair-parts.js';
import {pick} from './surface.js';

function tub(k) {
    const at=(half,z,power=.36)=>ring(12,half,half,power).map(([x,y])=>[x,y,z]);
    // Up the outside, over the lip and down into the hollow.
    k.loft([at(6.9,.35),at(7.1,6.5),at(8.6,7.3)],'tub',{caps:false});
    const bowl=[at(8.6,7.3),at(7.3,7.9),at(5.8,1.4)];
    bowl.slice(1).forEach((r,i)=>r.forEach((p,j)=>{
        const n=(j+1)%r.length, middle=(p[0]+r[n][0])/2, across=(p[1]+r[n][1])/2;
        k.face([bowl[i][j],bowl[i][n],r[n],p],i ? [middle*2,across*2,0] : [middle,across,0],i ? 'tub' : 'lip');
    }));
    k.face(bowl[2],[0,0,0],'tub');
}

function runner(k,s) {
    const heart=[s*7.6,0,1.2], flat=(x,outline,inside)=>k.face(outline.map(([y,z])=>[s*x,y,z]),[s*inside,outline[0][0],outline[0][1]],'runner');
    const edge=(x,X,[y,z],[Y,Z],inside)=>k.face([[s*x,y,z],[s*X,y,z],[s*X,Y,Z],[s*x,Y,Z]],[s*(x+X)/2,...inside],'runner');
    flat(8.1,[[-3.5,.1],[5,.1],[5,1.6],[-3.5,2.2]],7);
    edge(7,8.1,[-3.5,2.2],[5,1.6],[0,.5]);
    const fin=[[-8.1,.5],[-3.4,.1],[-3.4,3.6],[-8.1,4.8]];
    flat(8.3,fin,7);
    flat(7,fin,8);
    edge(7,8.3,fin[2],fin[3],[-5,1]);
    edge(7,8.3,fin[3],fin[0],[-5,1]);
    edge(7,8.3,fin[1],fin[2],[-5,1]);
    // The hub, without the part of its rim that rests on the floor.
    const hub=(x,r)=>circle(8,a=>[s*x,6.2+r*Math.cos(a+Math.PI/8),1.5+r*Math.sin(a+Math.PI/8)/k.tall]);
    const [near,far]=[hub(8.3,2.3),hub(6.9,2.3)];
    k.face(near,heart,'runner');
    k.face(far,[s*8,6.2,1.5],'runner');
    for (let j=0;j<8;j++) if (j<4 || j===7) k.face([near[j],near[(j+1)%8],far[(j+1)%8],far[j]],[s*7.6,6.2,1.5],'runner');
    if (s>0) k.face(hub(8.36,1.25).filter((_,j)=>j%2),heart,'lens');
}

export default {
    name:'Port tub cart',
    placed:166,
    copies:[
        {cells:{'08F46':[0,0,0]},at:[12,12],yaw:45},{cells:{'08F47':[0,0,0]},at:[8.75,10.25],yaw:90},
        {cells:{'08F48':[0,0,0]},at:[12,12],yaw:315},{cells:{'08F49':[0,0,0]},at:[8.75,10.25],yaw:0},
        {cells:{'08F50':[0,0,0]},at:[11.75,12.25],yaw:225},{cells:{'08F51':[0,0,0]},at:[8.75,10.25],yaw:270},
        {cells:{'08F52':[0,0,0]},at:[12,12],yaw:135},{cells:{'08F53':[0,0,0]},at:[8.75,10.25],yaw:180},
    ],
    look:{tub:99,lip:98,runner:230,lens:226},
    surface:pick({},'plastic'),
    soft:true,
    build:k=>{
        tub(k);
        pair(s=>runner(k,s));
    },
};

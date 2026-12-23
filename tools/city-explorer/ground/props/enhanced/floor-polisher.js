// A floor polisher: a green shoe with white ribs, a twin stem and a loop
// handle. The nose points to +y. The shoe reaches down to a belt.
import {circle} from './parts.js';

function polisher(k) {
    const ring=(w,y,Y,z)=>[[-w+1,y],[w-1,y],[w,y+1],[w,Y-1.6],[w-1.6,Y],[-w+1.6,Y],[-w,Y-1.6],[-w,y+1]].map(([a,b])=>[a,b,z]);
    k.loft([ring(5.4,-6.4,7.2,-2),ring(5.4,-6.4,7.2,.6),ring(5.1,-6.1,6.9,.8)],'sole');
    // The cowling falls from the heel to the nose.
    const roof=y=>1.4+(6.4-y)*.13;
    const slice=(y,w,e)=>[[-w,y,.75],[-w,y,roof(y)-e],[-w+.9,y,roof(y)],[w-.9,y,roof(y)],[w,y,roof(y)-e],[w,y,.75]];
    k.loft([slice(-5.7,4.5,.5),slice(-5,4.8,.4),slice(3.6,4.8,.4),slice(6.4,3.6,.4)],'body');
    for (const x of [-3.5,-1.75,1.75,3.5]) k.tube([-4.6,-1,2.4,x*x>9 ? 4.6 : 5.6].map(y=>[x,y,roof(y)+.02]),.42,'trim',3);
    k.loft([[-3.6,.1],[1,.1],[5.9,.12]].map(([y,h])=>[[-.8,y,roof(y)-.3],[.8,y,roof(y)-.3],[.8,y,roof(y)+h],[-.8,y,roof(y)+h]]),'trim');
    // Hinge, stems and the loop.
    k.tube([[-3.2,-4.5,2.8],[3.2,-4.5,2.8]],.75,'trim',4);
    for (const s of [-1,1]) k.tube([[s*.9,-4.5,2.8],[s*.9,-5.2,5.9]],.42,'trim',3);
    const n=18, loop=circle(n,a=>[5.1*Math.sign(Math.cos(a))*Math.abs(Math.cos(a))**.8,-5.4-.25*Math.sin(a),7.7+1.9*Math.sin(a)]);
    k.tube([...loop,loop[0]],.5,'trim',3);
}

export default {
    name:'Floor polisher',
    placed:16,
    copies:[
        {cells:{'21F211':[0,0,0]},at:[13.5,14.5],yaw:0},
        {cells:{'21F212':[0,0,0]},at:[16,14],yaw:270},
        {cells:{'21F213':[0,0,0]},at:[14,14],yaw:320},
        {cells:{'21F214':[0,0,0]},at:[14,12],yaw:258},
    ],
    look:{sole:84,body:84,trim:233},
    surface:key=>key==='trim' ? 'chrome' : 'paint',
    build:polisher,
};

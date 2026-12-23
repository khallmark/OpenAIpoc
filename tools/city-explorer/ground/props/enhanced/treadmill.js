// A running machine. The belt climbs between two solid black walls to a blue
// hoop, which the runner faces. The runner gets on at +y.
import {block, mirror} from './gym-parts.js';

function treadmill(k) {
    block(k,[-6.1,-11.6,0],[6.1,11.6,.5],'base');
    // The belt runs over a roller at each end.
    k.prism([[11,.9],[11.3,1.5],[10.9,2.1],[-9.6,3.7],[-10.2,3.2],[-10,.9]],'x',-3.6,3.6,'red');
    k.prism([[11,.9],[11.45,1.5],[10.95,2.2],[-9.6,3.8],[-10.35,3.2],[-10,.9]],'x',-2.6,2.6,'belt');
    mirror(s=>{
        const [x,X]=[s*3.6,s*6].sort((a,b)=>a-b);
        k.prism([[11.2,.5],[11.2,3.5],[9.8,4.5],[-6.4,5.3],[-9.2,6.4],[-11.2,6.2],[-11.2,.5]],'x',x,X,'wall');
        k.tube([[s*4.8,11,3.6],[s*4.8,9.8,4.6],[s*4.8,-6.4,5.4]],.42,'trim',3);
        block(k,[x-.12,10.9,.7],[X+.12,11.75,1.5],'trim');
        for (const [z,ink] of [[1.5,'yellow'],[2.5,'red']]) block(k,[x+.25,10.9,z],[X-.25,11.6,z+1],ink);
        // A grip stands on the far end of each wall.
        k.box([x,-10.9,6.1],[X,-8.4,8],'trim',.4);
        block(k,[x+.4,-8.45,6.5],[X-.4,-8.1,7.3],'yellow');
    });
    k.tube([[-3.3,-7,3],[-3.3,-7,13],[-2.7,-7,14],[-1.4,-7,14.45],[1.4,-7,14.45],[2.7,-7,14],[3.3,-7,13],[3.3,-7,3]],.62,'hoop',4);
}

export default {
    name:'Treadmill',
    placed:52,
    copies:[{cells:{'03F183':[0,0,0]},at:[8.7,12]},{cells:{'03F182':[0,0,0]},at:[12,10.8],yaw:90}],
    look:{base:240,belt:190,wall:208,trim:202,yellow:245,red:216,hoop:100},
    surface:key=>({belt:'fabric',wall:'paint',hoop:'paint',base:'steel'})[key] ?? 'plastic',
    build:treadmill,
};

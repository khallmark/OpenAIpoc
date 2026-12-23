// A blue golf bag on its folding legs, with the heads of the clubs showing.
import {circle} from './parts.js';

function bag(k) {
    const ring=(r,z)=>circle(14,a=>[r*Math.cos(a),r*Math.sin(a),z]);
    k.loft([[2.4,1],[2.75,1.15],[2.75,1.9]].map(p=>ring(...p)),'trim');
    k.loft([[2.6,1.9],[2.7,2.1],[2.7,8.2],[2.6,8.4]].map(p=>ring(...p)),'cloth');
    k.loft([[2.75,8.35],[2.95,8.5],[2.95,9.3],[2.75,9.45]].map(p=>ring(...p)),'trim');
    // Side pocket, a carrying strap and three legs.
    k.box([-1.5,2,2.6],[1.5,3.7,6.2],'pocket',.4);
    k.tube([[2.6,-.4,8.4],[3.4,-.6,7.2],[3.45,-.6,5.2],[2.6,-.4,3.8]],.28,'trim',5);
    for (const a of [.5,2.6,4.7]) k.tube([[2.2*Math.cos(a),2.2*Math.sin(a),2.2],[4.4*Math.cos(a),4.4*Math.sin(a),.15]],.24,'steel',4);
    // Clubs: a shaft and an angled head each, two of them woods.
    [[-1.4,-.9,12,20],[.3,-1.6,12.6,75],[1.5,-.2,12.1,140],[-.2,.3,13,200],[-1.5,1,12.2,260],[1,1.4,11.8,320]].forEach(([x,y,z,yaw],i)=>{
        k.tube([[x*.7,y*.7,9],[x,y,z]],.17,'steel',4);
        k.at([x,y,z],yaw,()=>i%3===1 ? k.ball([.5,0,.1],[1.2,.9,.55],'wood',{sides:8,rows:5}) : k.box([-.35,-.3,-.45],[1.6,.3,.6],'steel',.12));
    });
}

export default {
    name:'Golf bag',
    placed:2,
    copies:[{cells:{'06F5':[0,0,0]},at:[13,11.5]}],
    look:{cloth:199,pocket:201,trim:204,steel:232,wood:243},
    surface:key=>key==='steel' ? 'chrome' : key==='wood' ? 'paint' : 'leather',
    build:bag,
};

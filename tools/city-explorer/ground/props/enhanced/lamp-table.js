// A pink side table bent from one sheet, open to one side, with a blue reading
// lamp on it.
import {turned} from '../machines.js';

function table(k) {
    k.box([-5.75,-5.5,0],[5.75,5.5,1.05],'pink');
    k.box([-5.75,-5.5,7],[5.75,5.5,8.05],'pink');
    k.box([-5.75,-5.5,.8],[-4.65,5.5,7.25],'pink');
    const inner=(points,from)=>k.face(points,from,'inner');
    inner([[-4.6,-5.3,1.08],[5.55,-5.3,1.08],[5.55,5.3,1.08],[-4.6,5.3,1.08]],[0,0,0]);
    inner([[-4.6,-5.3,6.97],[5.55,-5.3,6.97],[5.55,5.3,6.97],[-4.6,5.3,6.97]],[0,0,9]);
    inner([[-4.61,-5.3,1.08],[-4.61,5.3,1.08],[-4.61,5.3,6.97],[-4.61,-5.3,6.97]],[-6,0,4]);
    k.lathe([[2.4,8.05],[2.5,8.3],[2.1,8.7],[1,9],[0,9.05]],'foot',{at:[1.2,-1.8],sides:8});
    k.tube([[1.2,-1.8,8.8],[1.1,-1.7,10],[.2,-.9,11.4],[-1.2,.4,12.4],[-1.8,1,13.2]],[.7,.6,.6,.65,.9],'stem',5);
    // The shade lies on its side and opens away from the stem's foot.
    k.at([-1.8,1],-104,()=>{
        turned(k,[0,0,14.9],[[0,-4.6],[1.8,-4.4],[3.2,-3.5],[4.1,-1.9],[4.4,0],[4.4,3],[4.15,3.15],[3.95,2.9],[3.9,0],[2.6,-2.5],[0,-3.2]],
            band=>band<6 ? 'shade' : 'liner',10);
        k.ball([0,.6,14.9],[1.5,1.7,1.5/k.tall],'bulb',{sides:10,rows:6});
        k.tube([[0,-1,14.9],[0,-3,14.9]],.7,'stem',5);
    });
}

export default {
    name:'Lamp table',
    placed:2,
    copies:[{cells:{'06F6':[0,0,0]},at:[9.6,18.1]}],
    look:{pink:187,inner:192,foot:232,stem:208,shade:98,liner:114,bulb:232},
    surface:key=>({foot:'chrome',stem:'matte',liner:'paint',bulb:'glaze'})[key] ?? 'plastic',
    build:table,
};

// A small gilt robot at one end of a sled, tending a pink couch at the other.
// The two sprites show it from opposite ends. Lengths run from the robot, at the
// low end of x, to the couch. The far side of the couch is inferred.
import {arm, bead, claw, onSide} from './robot-parts.js';

function sled(k) {
    const outline=(inset,z)=>[[-10.8,-3.4],[-9.6,-4.6],[9.6,-4.6],[10.8,-3.4],[10.8,3.4],[9.6,4.6],[-9.6,4.6],[-10.8,3.4]].map(([x,y])=>[x-Math.sign(x)*inset,y-Math.sign(y)*inset,z]);
    k.loft([outline(.5,0),outline(0,.4),outline(0,1.1),outline(.5,1.5),outline(1.1,1.5),outline(1.15,1.55)],(band,side)=>side<0 && band ? 'well' : 'gilt');
    k.lathe([[2.6,.9],[2.6,1.4],[1.9,1.9],[1,2.1],[1,2.6],[.4,2.65]],'gilt',{at:[6.2,0],sides:10});
    k.tube([[6.2,0,2.3],[6.2,0,5.8]],.75,'post',5);
    k.tube([[6,0,2.4],[2.6,0,5.8]],.45,'post',4);
}

function couch(k) {
    k.box([1.9,-3.9,5.7],[10.6,3.9,6.2],'under',.2);
    k.box([1.8,-4,6.2],[10.7,4,7],'pad',.4);
    // The lower pad leans back toward the robot.
    k.within(([u,v,w])=>[-1.2-w*.75,v,1.9+w*.6+u*.4],()=>{
        k.box([-.75,-3.1,0],[-.15,3.1,4.6],'under',.12);
        k.box([-.15,-3.2,0],[.9,3.2,4.7],'pad',.3);
    });
    k.tube([[-4.3,0,1.2],[-3.7,0,3.2]],.6,'post',4);
}

function robot(k) {
    k.at([-7.4,0],0,()=>{
        for (const s of [-1,1]) {
            k.box([-1.2,s*1.1-.8,1],[1.8,s*1.1+.8,1.8],'gilt',.25);
            k.tube([[0,s*1.1,1.6],[.1,s*1.1,4],[0,s*.9,6]],[.75,.8,1],'leg',5);
            bead(k,[.15,s*1.1,3.9],.95,'gilt');
        }
        k.lathe([[1.3,5.5],[1.9,5.8],[2,6.3],[1.4,6.7],[1.5,7.4],[2.2,8.6],[2.3,9.4],[1.7,10],[.7,10.2],[.7,10.8]],'gilt',{sides:10,squash:[.8,1]});
        k.lathe([[0,10.4],[.9,10.5],[1.35,11.2],[1.4,11.9]],'gilt',{sides:5});
        k.lathe([[1.55,11.6],[1.6,12],[1.2,12.7],[.6,13],[0,13.05]],'cap',{sides:5});
        onSide(k,[1.15,0,11.4],'x',1,()=>k.lathe([[.8,0],[.7,.18],[0,.2]],'under',{sides:4}));
        for (const s of [-1,1]) bead(k,[0,s*2.4,9.4],.95,'gilt');
        arm(k,[[0,2.5,9.4],[2.6,3.3,8.2],[6.8,2.4,7.6]],.45,'gilt','leg');
        claw(k,[6.8,2.4,7.6],[1,0],1.7,'gilt');
        arm(k,[[0,-2.5,9.4],[1.4,-3.4,7.4],[4.2,-2.6,6.3]],.45,'gilt','leg');
        claw(k,[4.2,-2.6,6.3],[1,0],1.5,'gilt');
    });
}

export default {
    name:'Treatment robot',
    placed:41,
    copies:[{cells:{'03F102':[0,0,0]},at:[12,13.6]},{cells:{'03F101':[0,0,0]},at:[12,13.6],yaw:180}],
    look:{gilt:158,well:65,post:199,under:205,pad:189,leg:199,cap:98},
    surface:key=>({gilt:'gold',post:'paint',pad:'leather',leg:'paint',cap:'paint',well:'matte'})[key] ?? 'plastic',
    build:k=>{ sled(k); couch(k); robot(k); },
};

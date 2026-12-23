// An android cleaner on one leg, with a tank on her back and a hose down to the
// foot. The sprites face one way only, so the straps behind are inferred.
import {arm, bead, block, claw} from './robot-parts.js';

function cleaner(k) {
    k.within(([x,y,z])=>[x,y,z*.99],()=>{
        const foot=(z,w,back,front)=>[[-w+.4,back,z],[w-.4,back,z],[w,back+.4,z],[w*.85,front,z],[-w*.85,front,z],[-w,back+.4,z]];
        k.loft([foot(0,3.9,-3.4,4.6),foot(.8,3.9,-3.4,4.5),foot(1.9,2.9,-2.7,2.8),foot(3,1.9,-1.9,1.7)],'foot');
        k.lathe([[1.9,2.8],[1.9,3.3],[1.6,3.4],[1.6,8.9]],'leg',{sides:4});
        k.lathe([[1.6,8.8],[2.3,9.2],[2.2,10],[1.7,10.8],[1,10.85]],'joint',{sides:5});
        k.lathe([[1.6,10.6],[2.8,12.5],[2.8,13.4],[.9,14.4]],'torso',{sides:5,squash:[1,.8]});
        for (const s of [-1,1]) {
            bead(k,[s*1.15,1.45,12.7],1.35,'torso');
            bead(k,[s*2.9,0,13.4],1,'torso');
        }
        k.lathe([[.8,14.2],[.75,15.2]],'skin',{sides:4});
        k.lathe([[0,14.9],[.9,15.1],[1.45,15.8],[1.6,16.6],[1.3,17.4],[0,17.8]],'skin',{sides:5,squash:[1,1.1]});
        k.loft([[15,1.45,-.3],[15.8,1.9,-.2],[16.7,2,.3],[17.4,1.7,2],[17.9,1,1.2]].map(([z,r,f])=>Array.from({length:10},(_,i)=>{
            const a=i*Math.PI/5;
            return [r*Math.cos(a),Math.min(r*1.05*Math.sin(a),f),z];
        })),'hair');
        for (const s of [-1,1]) bead(k,[s*.6,1.55,16.2],.27,'joint');
        // Tank with a white cap, on two brackets.
        k.lathe([[0,8.6],[1.5,8.7],[2.1,9.2],[2.1,15.2]],'tank',{at:[.6,-5],sides:5});
        k.lathe([[2.1,15.2],[2.25,15.3],[2.1,16.4],[1.3,17.4],[0,17.75]],'torso',{at:[.6,-5],sides:5});
        for (const z of [10.3,13.2]) block(k,[-.6,-3.6,z],[1.4,-1.1,z+.6],'joint');
        arm(k,[[-3,0,13.3],[-3.9,.6,10.8],[-6,5.2,10.1]],.45,'sleeve','joint');
        claw(k,[-6,5.2,10.1],[-.35,.94],2.6,'skin');
        arm(k,[[3,0,13.3],[4,-.2,10.9],[3.3,1.8,9.2]],.45,'sleeve','joint');
        claw(k,[3.3,1.8,9.2],[0,1],1.5,'skin');
        k.tube([[.9,-5,8.9],[1.6,-5.4,7.4],[2,-5.4,5],[1.8,-4.3,2.9],[1.2,-2.5,1.8]],.5,'hose',3);
    });
}

const copy=(tag,at,look)=>({cells:{[tag]:[0,0,0]},at,look});
const plain={foot:230,leg:120,joint:39,torso:230,skin:95,hair:90,tank:120,sleeve:99,hose:106};
export default {
    name:'Tank cleaner',
    placed:16,
    copies:[copy('14F97',[17.4,15.4],plain),copy('15F108',[15.4,11.4],{...plain,sleeve:102,hose:104}),copy('50F119',[16.5,14.5],{...plain,foot:233,leg:184,tank:184,torso:233,skin:113})],
    surface:key=>({joint:'steel',hose:'leather',hair:'leather',skin:'plastic',tank:'glaze',leg:'glaze'})[key] ?? 'paint',
    build:cleaner,
};

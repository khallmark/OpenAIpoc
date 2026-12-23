// A thin robot in mid-step with a ribless barrel chest and red lamps for ears.
// The sprite is three floors' worth of pixels tall for its tile, so like the
// factory robot it is scaled to stand under the next floor. The arm on its far
// side is hidden and hangs down here.
import {arm, bead, claw, onSide} from './robot-parts.js';

function robot(k) {
    k.within(([x,y,z])=>[x*.62,y*.62,z*.62],()=>{
        k.lathe([[0,22.3],[1.4,22.5],[2.5,25],[2.4,26.5],[1.7,27.8],[.7,28.35],[0,28.4]],'shell',{sides:10,squash:[1,1.15]});
        k.box([-1.5,1.9,24.6],[1.5,2.95,25.5],'joint',.25);
        k.lathe([[1,20],[1,22.6]],'joint',{sides:4});
        for (const s of [-1,1]) onSide(k,[s*2.3,.3,25],'x',s,()=>{
            k.lathe([[.6,0],[.6,.5]],'joint',{sides:4});
            k.lathe([[.5,.45],[1.5,.5],[1.5,1],[.7,1.3]],'lamp',{sides:5});
            k.lathe([[.7,1.3],[0,1.4]],'spark',{sides:5});
        });
        // Shoulder yoke over the chest, a bare spine, and the pelvis.
        k.lathe([[1.4,15.4],[2.8,16.2],[3.7,17.6],[3.8,18.9],[3,20],[1.6,20.6],[0,20.8]],'shell',{sides:10,squash:[1,.85]});
        k.tube([[-4.4,0,19.6],[4.4,0,19.6]],1.5,'shell',5);
        k.tube([[0,-.3,13],[0,-.6,15.8]],.8,'joint',5);
        for (const z of [13.9,14.7,15.5]) k.lathe([[.8,z-.2],[1.35,z-.1],[1.35,z+.1],[.8,z+.2]],'shell',{at:[0,-.5],sides:4});
        k.lathe([[0,11.4],[2.6,11.6],[3.9,12.3],[3.9,13.1],[2.6,13.7],[0,13.8]],'shell',{sides:10,squash:[1,.8]});
        // The leg on the robot's left leads.
        for (const [hip,knee,ankle] of [[[-2.4,.3,12],[-2.6,2.4,6.9],[-2.6,3.2,1.8]],[[2.4,-.3,12],[2.8,-1.6,7],[2.9,-5,2]]]) {
            k.tube([hip,knee,ankle],.85,'shell',5);
            bead(k,hip,1.5,'joint');
            k.lathe([[.5,knee[2]-1],[1.75,knee[2]-.8],[1.75,knee[2]+.6],[.5,knee[2]+.9]],'shell',{at:knee,sides:5});
            k.loft([[-2.2,1,1],[-.8,1.6,2],[1,1.7,2.2],[3.4,1.8,1.2],[5,1.3,.7]].map(([y,w,h])=>[[-w,0],[w,0],[w,h*.45],[w*.55,h],[-w*.55,h],[-w,h*.45]].map(([x,z])=>[ankle[0]+x,ankle[1]+y,z])),'shell');
        }
        for (const s of [-1,1]) bead(k,[s*4.8,0,19.5],1.75,'shell');
        arm(k,[[-5,0,19.3],[-5.4,-.4,13.9],[-5.2,8,12.6]],.8,'shell','joint');
        claw(k,[-5.2,8,12.6],[0,1],4,'shell');
        arm(k,[[5,0,19.3],[5.6,-.8,14],[5.4,1.6,9.6]],.8,'shell','joint');
        claw(k,[5.4,1.6,9.6],[0,1],2.4,'shell');
    });
}

export default {
    name:'Strut robot',
    placed:1,
    copies:[{cells:{'33F214':[0,0,0]},at:[12,12]}],
    look:{shell:221,joint:239,lamp:216,spark:213},
    surface:key=>({shell:'chrome',joint:'steel'})[key] ?? 'glaze',
    build:robot,
};

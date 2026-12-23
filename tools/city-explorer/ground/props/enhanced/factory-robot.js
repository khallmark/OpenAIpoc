// A worker robot made of polished balls, one arm held out to its side. The sprite
// is taller than a storey, so it is scaled down to stand under the next floor.
// It hides the back and the left arm, which here rests behind the waist.
import {circle} from './parts.js';

const mirror=draw=>[-1,1].forEach(draw);

function robot(k) {
    // 18 balls make most of the figure, so each uses only as many sides as its size needs.
    const ball=(x,y,z,r,ink='shell',[a,b,c]=[r,r,r])=>{
        const [sides,rows]=r>1.2 ? [14,8] : [10,5];
        k.loft(Array.from({length:rows-1},(_,i)=>{
            const t=((i+1)/rows-.5)*Math.PI;
            return circle(sides,u=>[x+a*Math.cos(t)*Math.cos(u),y+b*Math.cos(t)*Math.sin(u),z+c*Math.sin(t)/k.tall]);
        }),ink);
    };
    // Bullet head with a seam above the jaw.
    k.lathe([[0,14.75],[1.35,14.8],[2.05,15.1],[2.38,15.5],[2.4,15.62]],'shell',{sides:21});
    k.lathe([[2.4,15.62],[2.26,15.65],[2.26,15.74],[2.4,15.77]],'joint',{sides:21});
    k.lathe([[2.4,15.77],[2.32,16.15],[2.02,16.65],[1.5,17.1],[.8,17.45],[0,17.61]],'shell',{sides:21});
    k.lathe([[1.1,13.9],[1.1,14.8]],'joint',{sides:7});
    // Barrel chest over a segmented waist and a lit belt.
    k.lathe([[2.35,11.15],[2.5,11.25],[2.95,11.8],[3.25,12.6],[3.2,13.3],[2.7,13.95],[1.7,14.32],[0,14.4]],'shell',{sides:21,squash:[1,.86]});
    k.lathe([[2.15,10.2],[2.4,10.4],[2.15,10.6],[2.4,10.8],[2.15,11],[2.35,11.15]],'joint',{sides:21,squash:[1,.86]});
    k.lathe([[1.8,9.3],[2.7,9.5],[2.85,9.7],[2.85,10],[2.75,10.2],[2.15,10.25]],'trim',{sides:21,squash:[1,.9]});
    for (let i=0;i<8;i++) {
        const a=(i+.5)*Math.PI/4;
        k.within(([u,v,w])=>[(2.8+w)*Math.cos(a)-u*Math.sin(a),(2.5+w)*Math.sin(a)+u*Math.cos(a),9.85+v/k.tall],
            ()=>k.loft([[.42,-.1],[.34,.2],[.12,.32]].map(([r,h])=>circle(6,a=>[r*Math.cos(a),r*Math.sin(a),h])),'lamp'));
    }
    // A chest plate seam, and a pack where the sprite shows a dark back.
    k.box([-1.5,-3.7,11.5],[1.5,-2.3,13.8],'trim',.3);
    for (const z of [12.1,12.7,13.3]) k.box([-1.1,-3.85,z],[1.1,-3.6,z+.2],'joint');

    k.tube([[-3.1,0,8.9],[3.1,0,8.9]],1.05,'joint',12);
    k.lathe([[0,7.9],[1.7,8.2],[2.5,9],[2.3,9.35],[0,9.4]],'shell',{sides:21,squash:[1,.85]});
    mirror(s=>{
        k.tube([[s*2.4,0,13.7],[s*3.6,0,13.9]],.9,'joint',10);
        ball(s*3.75,0,13.85,1.95);
    });
    // Each leg is four balls on a dark rod. The left one steps forward.
    for (const [x,joints,foot] of [[-3.2,[[0,8.6,1.95],[1.1,6.4,1.85],[2.4,4.3,1.8],[3.6,2.3,1.75]],4.6],
                                   [3.2,[[0,8.6,1.95],[-.2,6.3,1.85],[-.5,4.1,1.8],[-.9,2.1,1.75]],.1]]) {
        const [,,,[ay,az]]=joints;
        k.tube([...joints.map(([y,z])=>[x,y,z]),[x,ay,.7]],.75,'joint',10);
        for (const [y,z,r] of joints) ball(x,y,z,r);
        k.within(([u,v,w])=>[u,v,Math.max(0,w)],()=>ball(x,foot+.5,.35,1.6,'shell',[1.6,2.9,1.7]));
        k.loft([1,1.35].map(z=>circle(12,a=>[x+1.25*Math.cos(a),ay+1.25*Math.sin(a),z])),'joint');
    }
    // Thin jointed arms.
    const arm=path=>{
        k.tube(path,.42,'shell',10);
        for (const [x,y,z] of path.slice(1,-1)) ball(x,y,z,.68,'joint');
    };
    arm([[4.6,0,13.3],[7,.1,11.9],[9.9,.3,11.9],[12.6,.4,12.6]]);
    ball(13,.4,12.75,1);
    for (const [y,z] of [[-.45,.35],[.45,.35],[0,-.35]]) k.tube([[13.5,.4+y,12.75+z*.6],[14.5,.4+y*1.4,12.95+z],[15.1,.4+y*.8,13+z*.6]],.24,'joint',6);
    arm([[-4.6,-.3,13.2],[-5.1,-2.4,11.4],[-3.4,-4.3,10.5],[-1.4,-4.1,10.3]]);
    ball(-1.1,-4,10.3,.9);
}

export default {
    name:'Factory robot',
    placed:47,
    copies:[{cells:{'27F108':[0,0,0]},at:[8,11]}],
    look:{shell:231,trim:24,joint:240,lamp:216},
    surface:key=>key==='lamp' ? 'plastic' : key==='shell' ? 'chrome' : 'steel',
    soft:true,
    build:robot,
};

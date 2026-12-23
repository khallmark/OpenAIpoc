// The Astrodrome's goal: three rings, one behind the other, between two uprights
// on a single leg. The two sets of sprites show it from the front and the back.
// The sprites show nothing holding the rings, so they float here too.
import {circle} from './parts.js';

const lean=22*Math.PI/180;

// A ring around the goal's axis, `out` along it from the uprights.
function hoop(k,r,thick,out,ink,[around,sides]) {
    const place=(across,up,along)=>[along*Math.cos(lean)-up*Math.sin(lean),across,10.6+(up*Math.cos(lean)+along*Math.sin(lean))/k.tall];
    const at=(i,j)=>{
        const a=i*2*Math.PI/around, b=j*2*Math.PI/sides, s=r+thick*Math.cos(b);
        return place(s*Math.cos(a),s*Math.sin(a),out+thick*Math.sin(b));
    };
    for (let i=0;i<around;i++) {
        const a=(i+.5)*2*Math.PI/around, middle=place(r*Math.cos(a),r*Math.sin(a),out);
        for (let j=0;j<sides;j++) k.face([at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1)],middle,ink);
    }
}

function goal(k) {
    const w=19.2, bend=[[w,2.1],[w-.4,1.25],[w-1.3,.8]];
    k.tube([[0,-w,16.6],...bend.map(([y,z])=>[0,-y,z]),...bend.reverse().map(([y,z])=>[0,y,z]),[0,w,16.6]],.95,'post',4);
    for (const y of [-w,w]) {
        k.lathe([[.95,16.2],[1.2,16.6],[1.2,17],[.8,17.5],[0,17.65]],'knob',{at:[0,y],sides:5});
        k.lathe([[.9,5],[1.4,5.1],[1.4,6.7],[.9,6.8]],'joint',{at:[0,y],sides:5});
    }
    k.lathe([[1.6,0],[1.6,1.5],[.6,1.7]],'joint',{sides:5});
    hoop(k,15.3,.8,0,'outer',[32,6]);
    hoop(k,8.2,.8,4.6,'middle',[22,6]);
    hoop(k,3.9,1,9,'inner',[16,6]);
}

function leg(k) {
    k.lathe([[2,0],[2,7.3],[1.75,7.6],[1.25,7.7],[1.25,18.6],[1.7,18.7],[1.7,19.99],[0,19.99]],j=>j<3 ? 'foot' : j>4 ? 'joint' : 'post',{sides:6});
}

const look={post:51,knob:4,joint:244,foot:240,outer:169,middle:193,inner:202};
const surface=key=>key==='outer' ? 'gold' : key==='middle' || key==='inner' ? 'chrome' : key==='foot' ? 'steel' : 'paint';
export const ringGoal={
    name:'Ring goal',
    placed:21,
    hangs:true,
    soft:true,
    copies:[{cells:{'10F242':[0,0,0],'10F241':[0,1,0]},at:[9,27,0]},{cells:{'10F247':[0,0,0],'10F246':[0,1,0]},at:[11,26.2,0],yaw:180}],
    look, surface,
    build:goal,
};
export const goalLeg={
    name:'Ring goal leg',
    placed:15,
    copies:[{cells:{'10F243':[0,0,0]},at:[9,3,0]},{cells:{'10F248':[0,0,0]},at:[11,2.2,0]}],
    look, surface,
    build:leg,
};

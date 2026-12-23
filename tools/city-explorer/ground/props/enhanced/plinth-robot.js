// A robot's upper body on a cabinet that flares toward the front, holding out a
// baton. The sprites facing x hold the baton up and have a tan beam across the
// lap; those facing y hold it level and have none. The rear is inferred.
import {arm, bead, block, facing, onSide} from './robot-parts.js';

// Cabinet outline at a height share: back, front and half width.
const outline=t=>[-4.7,4.7-3*t,6-1.3*t], top=8.3;
const ring=(t,out=0)=>{ const [b,f,w]=outline(t); return [[-w-out,b-out],[w+out,b-out],[w+out,f+out],[-w-out,f+out]].map(([x,y])=>[x,y,.7+(top-.7)*t]); };

function cabinet(k) {
    block(k,[-6.3,-5,0],[6.3,5,.8],'trim');
    k.loft([0,1].map(t=>ring(t)),'cabinet');
    k.loft([[1,.25],[1.06,.25],[1.09,-.2]].map(([t,out])=>ring(t,out)),'edge');
    // A pale shelf splits the front into two framed panels.
    const front=(x,t,out)=>{ const [,f]=outline(t); return [x,f+out,.7+(top-.7)*t]; };
    const slab=([x,t],[X,T],out,ink)=>{
        const at=o=>[front(x,t,o),front(X,t,o),front(X,T,o),front(x,T,o)];
        k.loft([at(-.1),at(out)],ink,{caps:false});
        k.face(at(out),[0,0,4],ink);
    };
    slab([-5.2,.4],[5.2,.52],.75,'edge');
    for (const [t,T,w] of [[.07,.33,4.6],[.59,.94,3.5]]) {
        slab([-w,t],[w,T],.2,'edge');
        slab([-w+.45,t+.035],[w-.45,T-.035],.36,'panel');
        onSide(k,front(0,(t+T)/2,.3),'y',1,()=>k.lathe([[1.1,0],[.95,.25],[0,.3]],'edge',{sides:4}));
    }
}

function robot(k,{mirrored,tip,beam}) {
    facing(k,mirrored,()=>k.within(([x,y,z])=>[x,y,z*.885],()=>{
        cabinet(k);
        k.at([0,-1.3],0,()=>{
            k.lathe([[2.9,8.7],[3.1,9.3],[2,9.85]],'trim',{sides:5,squash:[1,.85]});
            k.lathe([[2,9.5],[2,10.8],[3.3,13.6],[3.1,14.6],[1,15.5],[.9,16.4]],'body',{sides:5,squash:[1,.75]});
            block(k,[-1.1,1.6,11.7],[1.1,2.5,13.2],'panel');
            // Head with a brow, dark eyes and round ears.
            k.lathe([[0,15.9],[1.3,16],[2,17.4],[1.95,18.5],[1.4,19.5],[.6,19.9],[0,19.95]],'body',{sides:5,squash:[1,1.1]});
            block(k,[-1.4,1.3,17.6],[1.4,2.25,18.1],'panel');
            for (const s of [-1,1]) {
                onSide(k,[s*1.85,0,17.7],'x',s,()=>k.lathe([[.95,0],[.85,.35],[0,.42]],'edge',{sides:4}));
                bead(k,[s*3.8,0,14.1],1.35,'body');
            }
            // One hand rests on the cabinet, the other holds the baton.
            arm(k,[[3.9,0,14],[5,-.3,11.8],[4.2,1.6,9.4]],.62,'body','edge');
            bead(k,[4,1.9,9.3],.85,'trim');
            arm(k,[[-3.9,0,14],[-5.3,.3,12.2],[-4.6,2.6,11.2]],.62,'body','edge');
            bead(k,[-4.6,2.7,11.2],.95,'trim');
        });
        const hand=[-4.6,1.4,11.2], along=t=>hand.map((v,i)=>v+(tip[i]-v)*t);
        k.tube([along(-.12),along(.27),along(.32),along(.86),along(1)],[.45,.45,.8,.95,.5],'wood',4);
        k.tube([along(.84),along(.9)],[1.05,1.05],'band',4);
        if (beam) block(k,[-8,2,9.4],[3.4,3.7,10.9],'beam');
    }));
}

const level={tip:[-12,5.4,12.3]}, raised={mirrored:true,tip:[-10.2,5,17.2],beam:true};
export default {
    name:'Plinth robot',
    placed:113,
    copies:[
        {cells:{'03F151':[0,0,0]}},{cells:{'04F94':[0,0,0]}},{cells:{'06F133':[0,0,0]}},{cells:{'08F198':[0,0,0]}},{cells:{'50F56':[0,0,0]}},
    ].map(c=>({...c,at:[13.8,6.9],shape:level})).concat([
        {cells:{'04F93':[0,0,0]}},{cells:{'32F85':[0,0,0]}},{cells:{'50F55':[0,0,0]}},
    ].map(c=>({...c,at:[7.5,13.3],shape:raised})),[
        {cells:{'35F10':[0,0,0]},at:[9,16.6],shape:raised,look:{cabinet:102,panel:105,edge:98,body:102,trim:216,wood:172,band:249,beam:172}}]),
    look:{cabinet:101,panel:105,edge:98,body:98,trim:162,wood:173,band:199,beam:94},
    surface:key=>({trim:'gold',wood:'wood',beam:'wood',band:'plastic',edge:'steel'})[key] ?? 'paint',
    build:robot,
};

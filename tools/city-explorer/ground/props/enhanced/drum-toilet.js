// The base's old bronze toilet. The pan, seat, lid and chain are the finished
// toilet's; a strapped steel drum hangs above it, and spare rolls stand beside.
import finished, {pan, pullChain} from './toilet.js';
import {lean} from './bath-kit.js';

// Turn a [radius, distance] profile about a line along x.
const across=(k,[x,y,z],profile,ink,sides)=>k.within(([a,b,c])=>[x+c*k.tall,y+a,z+b/k.tall],()=>
    k.lathe(profile.map(([r,d])=>[r,d/k.tall]),ink,{sides}));

function roll(k,[x,y],r,z,Z) {
    k.lathe([[r,z],[r,Z],[r*.35,Z],[r*.35,Z-.7]],'paper',{at:[x,y],sides:6});
    k.lathe([[r*.35,Z-.7],[0,Z-.7]],'core',{at:[x,y],sides:6});
}

function drumToilet(whole,shape) {
    const k=lean(whole,{round:12,bar:5,slack:.1});
    k.within(([x,y,z])=>[x*1.35,y*1.35+.6,z*1.25],()=>pan(k));
    const c=[0,-4.4,15.1], R=3.4;
    across(k,c,[[0,-10],[1.9,-9.9],[2.9,-9.5],[R,-8.8],[R,8.8],[2.9,9.5],[1.9,9.9],[0,10]],'drum',9);
    for (const x of [-8.4,-2.9,2.9,8.4]) across(k,c,[[R,x-.55],[R+.22,x-.45],[R+.22,x+.45],[R,x+.55]],'strap',9);
    // Two flush pipes drop behind the lid to the pan.
    for (const x of [-1.6,1.6]) k.tube([[x,-6.2,13.4],[x,-6.2,5.2],[x*.6,-5.2,4]],.42,'pipe',4);
    // The two sprites are mirror images, and only one shows a chain.
    k.within(([x,y,z])=>[-shape.side*x,y,z],()=>{
        if (shape.chain) k.within(([x,y,z])=>[x+1.9,y+1.3,z-2.1],()=>pullChain(k));
        roll(k,[8.4,5.4],1.7,0,3);
        k.within(([x,y,z])=>[6.1+z*k.tall,8.6+x,1.35+y/k.tall],()=>{
            k.lathe([[.55,-.9],[1.9,-.9],[1.9,.9],[.55,.9]],'paper',{sides:6});
            k.lathe([[.55,.9],[.55,-.9]],'core',{sides:6});
        });
    });
}

export default {
    name:'Drum toilet',
    placed:7,
    copies:[
        {cells:{'37F192':[0,0,0]},at:[8.2,12],yaw:270,shape:{side:1,chain:true}},
        {cells:{'37F193':[0,0,0]},at:[12,8.2],shape:{side:-1}},
    ],
    look:{bowl:46,water:58,seat:228,tank:240,cap:240,metal:238,chain:36,handle:19,pipe:36,drum:102,strap:19,paper:120,core:58},
    surface:key=>({paper:'paper',core:'matte',drum:'steel',strap:'steel',pipe:'steel',bowl:'steel'})[key] ?? finished.surface(key),
    build:drumToilet,
};

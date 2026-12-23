// A salon chair under a glossy blue hood. The sitter faces +y; one bent tube
// makes the foot and the post behind the back.
import {soft} from '../machines.js';

function dryerChair(k) {
    // Foot plate, foot bar and post.
    k.tube([[0,4.6,.5],[0,-4.6,.5],[0,-5.6,1],[0,-5.9,2],[0,-5.9,9],[0,-5.6,10.6],[0,-5,11.6]],.75,'post',4);
    soft(k,[-3.6,1.8,0],[3.6,5,.9],.8,'plate',{e:.3,n:1});
    k.prism([[-3.2,-6.4],[3.2,-6.4],[3.2,-4.5],[-3.2,-4.5]],'z',0,.7,'plate');
    k.lathe([[1.6,.8],[.9,1.3],[.8,3.6],[2.2,4]],'plate',{at:[0,.4],sides:4});
    // Seat, back and a rolled neck rest.
    soft(k,[-4.7,-3.4,3.7],[4.7,5,5],1,'seat',{e:.5,n:1});
    k.tube([[-4.4,4.95,3.85],[4.4,4.95,3.85]],.35,'piping',3);
    k.loft([[-2.6,4.4],[-3.3,6.4],[-3.9,8.8],[-4,9.2]].map(([y,z],i)=>[[-4.4,y-.9,z],[4.4,y-.9,z],[4.6,y-.2,z],[4.1,y+.6,z],[-4.1,y+.6,z],[-4.6,y-.2,z]].map(([a,b,c])=>[a*(i===3 ? .95 : 1),b,c])),'seat');
    k.tube([[-4.6,-3.1,8.7],[-4.2,-3.1,8.7],[4.2,-3.1,8.7],[4.6,-3.1,8.7]],[.8,1.15,1.15,.8],'neck',5);
    k.tube([[0,-5.9,7.6],[0,-4.2,7.6]],.5,'post',3);
    // Hood: an egg open at the bottom, its motor behind and a cap on top.
    const c=4.1, at={at:[0,-.6],sides:7}, z=13.5, egg=(r,t)=>[4.35*r*Math.cos(t),z+c*r*Math.sin(t)];
    const arc=[-.95,-.6,-.2,.2,.6,1,1.35];
    k.lathe([...arc.map(t=>egg(1,t)),[0,z+c]],'hood',at);
    k.lathe([[egg(1,-.95)[0],egg(1,-.95)[1]],egg(.9,-.95),egg(.9,0),[0,z+c*.7]],'inner',at);
    k.lathe([[1,z+c-.12],[.9,z+c+.2],[0,z+c+.25]],'motor',{at:[0,-.6],sides:3});
    k.tube([[0,-3.6,12.6],[0,-6.5,12.6],[0,-7,12.6]],[2.5,2.6,2],'motor',4);
}

const blue={neck:105,piping:106}, teal={neck:225,piping:225};

export default {
    name:'Hood dryer chair',
    placed:17,
    copies:[
        {cells:{'21F207':[0,0,0]},at:[15.5,14.5],yaw:0,look:blue},
        {cells:{'21F208':[0,0,0]},at:[17.5,14.5],yaw:270,look:blue},
        {cells:{'21F209':[0,0,0]},at:[15.5,12.5],yaw:318,look:teal},
        {cells:{'21F210':[0,0,0]},at:[15,11],yaw:225,look:blue},
    ].map(copy=>({...copy,look:{post:199,plate:233,seat:229,hood:98,inner:52,motor:236,...copy.look}})),
    surface:key=>({post:'paint',plate:'chrome',hood:'glaze',inner:'matte',motor:'steel'})[key] ?? 'leather',
    build:dryerChair,
};

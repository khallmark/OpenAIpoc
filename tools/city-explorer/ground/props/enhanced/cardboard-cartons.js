// Taped cardboard cartons, alone or stacked in twos. The maps hold over ten
// thousand and one Appliances section has 982 on few other triangles, so every
// triangle counts. A plain stack takes 26. Undersides are never seen.
import {circle} from './parts.js';

const size=20.4, high=9.95;

function carton(k,{at:[x,y]=[0,0],yaw=0,s=size,mark,torn},level,last) {
    const h=s/2, H=high, middle=[0,0,H/2];
    k.at([x,y,level*H],yaw,()=>{
        const side=turn=>k.at([0,0],turn,()=>k.face([[-h,h,0],[h,h,0],[h,h,H],[-h,h,H]],middle,shade(turn)));
        for (const turn of torn ? [90,180,270] : [0,90,180,270]) side(turn);
        if (torn) tear(k,h,middle);
        k.face([[-h,-h,H],[h,-h,H],[h,h,H],[-h,h,H]],middle,'lid');
        if (mark!==undefined) k.at([0,0],mark,()=>stamp(k,h,shade(mark)));
        if (last) tape(k,h);
    });
}

// Two sides are a shade darker, or the upright edges vanish in flat light.
const shade=turn=>turn%180 ? 'shaded' : 'card';

// One strip seals the lid flaps and laps over both ends.
function tape(k,h) {
    const w=.75, o=h+.05, top=high+.05, lap=high-1.6;
    k.face([[-o,-w,top],[o,-w,top],[o,w,top],[-o,w,top]],[0,0,0],'tape');
    for (const e of [-o,o]) k.face([[e,-w,lap],[e,w,lap],[e,w,top],[e,-w,top]],[0,0,lap],'tape');
}

// The printed mark: a ring lined in gray, broken at the foot by a notched wedge.
function stamp(k,h,card) {
    const print=(points,layer,ink)=>k.face(points.map(([x,z])=>[x,h+.05*layer,z]),[0,0,4.6],ink);
    const disc=(a,b)=>circle(8,t=>[a*Math.cos(t+Math.PI/8),4.6+b*Math.sin(t+Math.PI/8)]);
    print(disc(8,4),1,'ring');
    print(disc(5.7,2.85),2,'lining');
    for (const e of [-1,1]) print([[e*4.6,6.5],[0,5],[0,.35]],3,card);
    print([[-.9,3.9],[.9,3.9],[0,.5]],4,'stem');
}

// The lower front is ripped out, with one flap left hanging. Two panels that
// meet inside stand for the dark interior.
function tear(k,h,middle) {
    const H=high, s=2*h, on=(x,z,y=h)=>[x*s,y,z*H];
    const [a,b,left,A,B,C,D,right]=[on(-.5,1),on(.5,1),on(-.5,.35),on(-.31,.6),on(-.23,.81),on(.165,.8),on(.2,.49),on(.5,.2)];
    for (const piece of [[a,left,A],[a,A,B],[a,B,C],[a,C,b],[b,C,D],[b,D,right]]) k.face(piece,middle,'card');
    for (const e of [-h,h]) k.face([[e,h,0],[0,h-9,0],[0,h-9,H-.1],[e,h,H-.1]],[e,-h,H/2],'inside');
    k.face([on(-.12,.81),C,on(.1,.36,h+.5)],middle,'lid');
}

// Boxes run from the floor up. `mark` turns the printed side from the y axis.
const stack=(name,placed,tags,...boxes)=>({
    name,placed,
    copies:tags.map(tag=>({cells:{[tag]:[0,0,0]},at:[12,12,0]})),
    look:{card:173,shaded:118,lid:174,tape:180,ring:169,lining:93,stem:167,inside:181},
    surface:key=>key==='tape' ? 'plastic' : 'paper',
    build:k=>boxes.forEach((box,i)=>carton(k,box,i,i===boxes.length-1)),
});

// The art turns the top of the last two stacks 30 degrees. That would leave the
// tile, so they turn 20 and shrink a little.
const askew={yaw:9.8}, twisted={at:[.05,.05],yaw:-20,s:18.6};
export default [
    stack('Carton',328,['21F16','22F163'],{at:[.6,.6]}),
    stack('Marked carton',619,['21F17','23F212','22F164'],{...askew,mark:-90}),
    stack('Cartons with turned marked base',1393,['21F1','23F196','26F216'],{...askew,mark:0},{at:[1.4,.25]}),
    stack('Cartons with marked top',1463,['21F2','22F167'],{at:[-.2,.6]},{at:[.75,1.45],mark:0}),
    stack('Cartons with top set left',771,['21F3','23F198'],{at:[-.1,.95]},{at:[-1.65,.55]}),
    stack('Cartons with marked base',780,['21F4'],{at:[-.2,1],mark:0},{at:[-.3,.35]}),
    stack('Cartons with top set back',971,['21F7','22F172'],{at:[.3,1.65]},{at:[1.65,-.2]}),
    stack('Cartons with top set back left',981,['21F8','22F168'],{at:[.5,.6]},{at:[-1.65,0]}),
    stack('Cartons with base set right',866,['21F9','22F156'],{at:[1.65,.35]},{at:[.4,.4]}),
    stack('Cartons with side mark',773,['21F10','22F157','23F205','26F225'],{...askew,mark:-90},{at:[-1,-.6]}),
    stack('Cartons with twisted top',1371,['21F6','22F171'],askew,twisted),
    stack('Cartons with torn top',465,['21F5'],askew,{...twisted,torn:true}),
];

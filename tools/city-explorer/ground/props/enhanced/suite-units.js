// Fridges, cookers and sink units of the two flat kitchens, one blue and one
// in pale wood. A small flat holds a dozen, so each keeps to about 200
// triangles. The sinks use the finished washbasin's mixer.
import {grip, lean, panel, plan, plate, polygon, quad, skin, slab, spin} from './bath-kit.js';
import {mixer} from './washbasin.js';

const upright=(k,x,z,X,Z,y,ink,back=false)=>quad(k,[[x,y,z],[X,y,z],[X,y,Z],[x,y,Z]],ink,[(x+X)/2,back ? y+1 : y-1,(z+Z)/2]);

// A tall case with rounded corners and a crown that rolls over. The compressor
// and the bars of the condenser are flat on the back.
function tall(k,W,D,z,H) {
    const ring=(i,h)=>plan(W-i,D-i,[[1.1,1]]).map(p=>[...p,h]);
    k.loft([ring(0,z),ring(0,H-.8),ring(.9,H)],'case');
    upright(k,1.2-W,z+.4,W-1.2,z+3.4,-D-.05,'coil',true);
    for (let i=0;i<4;i++) upright(k,1.4-W,z+4.8+i*2.4,W-1.4,z+5.1+i*2.4,-D-.05,'coil',true);
}

function blueFridge(k) {
    const W=5, D=7.6;
    // The foot of the case slopes in.
    const foot=(z,i)=>plan(W-i,D-i,[[1.1,1]]).map(p=>[...p,z]);
    k.loft([foot(0,1),foot(2.7,0)],'trim',{caps:false});
    tall(k,W,D,2.6,16);
    // The door stands in a teal frame.
    slab(k,[-4.5,D-.5,3],[4.5,D+.15,14.8],'frame');
    panel(k,[-3.9,3.6],[3.9,14.2],D,D+.7,'door');
    grip(k,[-2.9,7],[-2.9,11.8],D+.6,1.1,.5,'handle');
    slab(k,[.2,D+.6,12.2],[3.2,D+1,13.3],'handle',{under:false});
}

function woodFridge(k) {
    const W=7, D=5.6;
    for (const x of [.3-W,W-1.9]) for (const y of [.3-D,D-1.9]) k.loft([0,1.9].map(z=>[[x,y,z],[x+1.6,y,z],[x+1.6,y+1.6,z],[x,y+1.6,z]]),'case',{caps:false});
    tall(k,W,D,1.8,17);
    upright(k,1.2-W,9.7,W-1.2,10.4,D+.03,'under');
    panel(k,[.2-W,2],[W-.2,9.8],D-1.2,D+.8,'door',.5);
    panel(k,[.2-W,10.3],[W-.2,16.1],D-1.2,D+.8,'door',.5);
    grip(k,[-5.3,5.6],[-5.3,9.1],D+.7,1,.38,'chrome');
    grip(k,[-5.3,12.2],[-5.3,15.4],D+.7,1,.38,'chrome');
    for (const x of [.4,3.1]) k.within(([a,b,c])=>[x+a,D+.75+c*k.tall,13.4+b/k.tall],()=>spin(k,[[.8,0],[.65,.22],[0,.26]],'chrome',{sides:6}));
}

const burners=(at,draw)=>{ for (const x of [-at,at]) for (const y of [-at,at]) draw([x,y*.95]); };
// The body of a cooker, over a dark plinth and under a raised rim.
function range(k,W,D,H,foot,ink,rim) {
    slab(k,[.6-W,.6-D,0],[W-.6,D-.6,foot+.1],ink,{under:false});
    slab(k,[-W,-D,foot],[W,D,H-.6],'case',{under:false});
    slab(k,[-W-.1,-D-.1,H-.7],[W+.1,D+.1,H-.1],rim,{under:false});
    plate(k,[[.5-W,.5-D],[W-.5,.5-D],[W-.5,D-.5],[.5-W,D-.5]],H,'hob');
}

function blueCooker(k) {
    const W=7, D=6.2, H=9;
    range(k,W,D,H,1.1,'foot','trim');
    burners(3.1,p=>plate(k,polygon(p,2.2,12),H+.08,'heat'));
    // A strip of four knobs over the oven door.
    upright(k,.5-W,H-2.1,W-.5,H-.9,D+.05,'trim');
    for (let i=0;i<4;i++) slab(k,[-5+i*2.95,D,H-1.85],[-3.85+i*2.95,D+.5,H-1.15],'heat',{under:false});
    panel(k,[.5-W,1.7],[W-.5,H-2.4],D,D+.45,'door',.25);
    grip(k,[-5.4,5.4],[-1.4,5.4],D+.4,.9,.36,'heat');
}

function woodCooker(k) {
    const W=7.3, D=6.7, H=8.8;
    range(k,W,D,H,.6,'under','rim');
    // A ring and a hub for each burner on the blue glass.
    burners(3.3,p=>{
        const a=polygon(p,2.4,8), b=polygon(p,1.75,8);
        a.forEach((_,i)=>{ const j=(i+1)%8; plate(k,[a[i],a[j],b[j],b[i]],H+.08,'chrome'); });
        plate(k,polygon(p,.75,6),H+.08,'chrome');
    });
    // Air slots over a door that stands proud.
    for (let i=0;i<8;i++) upright(k,.9-W+i*1.72,H-2.5,1.9-W+i*1.72,H-1.1,D+.04,'slot');
    panel(k,[.2-W,.9],[W-.2,H-2.9],D,D+.7,'door',.45);
    grip(k,[-5.3,2],[-5.3,5.2],D+.6,1,.38,'chrome');
}

// The two shelves are real openings.
function sinkUnit(k) {
    const W=8, D=7.5, H=9.8, back=1-D, x=1-W, X=W-1;
    for (const s of [-1,1]) {
        quad(k,[[s*W,-D,0],[s*W,D,0],[s*W,D,H-.8],[s*W,-D,H-.8]],'case');
        upright(k,Math.min(s*W,s*X),0,Math.max(s*W,s*X),H-.8,D,'case');
    }
    upright(k,-W,0,W,H-.8,-D,'case',true);
    for (const [z,Z] of [[0,1],[3.9,4.7],[7.1,H-.8]]) upright(k,x,z,X,Z,D,'case');
    for (const [z,Z] of [[1,3.9],[4.7,7.1]]) {
        const mid=(z+Z)/2;
        upright(k,x,z,X,Z,back,'inside');
        quad(k,[[x,back,z],[X,back,z],[X,D,z],[x,D,z]],'inside',[0,0,z-1]);
        quad(k,[[x,back,Z],[X,back,Z],[X,D,Z],[x,D,Z]],'inside',[0,0,Z+1]);
        for (const s of [-1,1]) quad(k,[[s*X,back,z],[s*X,D,z],[s*X,D,Z],[s*X,back,Z]],'inside',[s*W,0,mid]);
        upright(k,x,z,X,z+.45,D-.1,'lip');
    }
    // The top is one skin, from the edge over the rim into a square bowl.
    const ring=(w,d,r,z,y=0)=>[plan(w,d,[[r,1]],[0,y]),z,'top'], edge=ring(W+.2,D+.2,.5,H);
    skin(k,[ring(W+.25,D+.25,.4,H-.8),edge],m=>[0,0,m[2]]);
    const bowl=[edge,ring(5.9,4.5,1.3,H-.05,1.3),ring(5.3,3.9,1.2,H-2,1.3),ring(3.6,2.4,.9,H-2.4,1.3)], [floor,z]=bowl.at(-1);
    skin(k,bowl,m=>[m[0]*1.5,(m[1]-1.3)*1.5+1.3,m[2]-3]);
    plate(k,floor,z,'top');
    plate(k,polygon([0,1.3],.9,6),z+.05,'chrome');
    k.within(([x,y,z])=>[x*1.2,(y+5.9)*1.2-5.6,(z-8.88)*1.1+H],()=>mixer(lean(k,{round:5,bar:3,slack:.25})));
}

const blue={case:98,coil:241,trim:99,frame:104,door:106,handle:162,foot:208,hob:230,heat:162,chrome:234};
const lit={case:98,inside:233,lip:99,top:230,chrome:99}, dark={...lit,inside:241,chrome:234};
const wood={case:169,coil:41,door:169,under:182,slot:182,hob:99,rim:230,chrome:221};
const surface=key=>({chrome:'chrome',under:'matte',foot:'matte',slot:'matte',coil:'matte',hob:'glaze',top:'glaze',heat:'steel',rim:'steel',inside:'matte'})[key] ?? 'paint';
// Each kind lists its copies as tag, middle and look. Doors face +y, or +x when turned.
const copies=(...list)=>list.map(([tag,x,y,turned,look])=>({cells:{[tag]:[0,0,0]},at:[x,y],yaw:turned ? 270 : 0,look}));
const kind=(name,placed,build,...list)=>({name,placed,surface,build,copies:copies(...list)});

export default [
    kind('Blue fridge',20,blueFridge,['14F53',8.2,14,1,blue],['15F120',14.1,16,1,blue],['50F115',11.5,18,1,blue]),
    kind('Wood fridge',14,woodFridge,['14F102',8,15,1,wood],['14F103',16.9,12.5,0,wood],['15F104',16,15,1,wood],['15F105',15.5,14.5,0,wood]),
    kind('Blue cooker',27,blueCooker,['14F54',13.5,15.5,1,{...blue,door:98}],['14F55',16.8,12,0,{...blue,door:98}],['15F121',15.5,14.5,1,{...blue,door:98}],['15F122',15,15,0,{...blue,door:98}]),
    kind('Wood cooker',11,woodCooker,['14F104',16,13,0,wood],['14F105',14,16,1,wood],['15F106',14,15.2,0,wood]),
    kind('Blue sink unit',44,sinkUnit,['14F56',15.5,12.5,0,lit],['14F57',12,15.7,1,dark],['15F123',15.5,15.7,0,lit],['15F124',14.5,13.5,1,dark]),
];

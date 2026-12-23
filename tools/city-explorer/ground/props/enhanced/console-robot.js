// A robot on a long keel with a tray in front. A white hood rises from the tray
// to a black knob under the robot's hand. The layout follows the assembly-line
// robots in scenery.js, which show the same machines. One kind has a domed
// helmet, the other the head and hair of a woman. The rear is inferred.
import {arm, bead, block, facing} from './robot-parts.js';
import {dome} from './helmet-cleaner.js';

function machine(k) {
    // Keel from the turned-up tail to the toe under the tray.
    const keel=[[-7.6,.5,2.3,3],[-6.2,1,1.2,2.7],[-4,1.9,0,2.6],[2.5,2,0,2.4],[6,1.3,0,1.9],[8.5,1.1,0,1.7]];
    k.loft(keel.map(([y,w,z,Z])=>[[-w,y,z],[w,y,z],[w,y,Z-.4],[w-.35,y,Z],[-w+.35,y,Z],[-w,y,Z-.4]]),'keel');
    k.loft([[7.4,1.2,1.7],[8.8,2.1,1.9],[11.5,2.5,1.4],[13.6,2,.8],[14.2,1.2,.5]].map(([y,w,Z])=>[[-w,y,0],[w,y,0],[w,y,Z*.5],[w*.6,y,Z],[-w*.6,y,Z],[-w,y,Z*.5]]),'toe');
    k.loft([[1.3,1.4,8,1],[1,1.1,8.2,2.4],[1.5,1.5,8.4,3.4],[4,2.6,8.4,3.9]].map(([w,d,y,z])=>[[-w,y-d,z],[w,y-d,z],[w,y+d,z],[-w,y+d,z]]),'keel');
    k.box([-9.9,4.7,3.7],[9.9,12,5.4],'tray',.35);
    // The hood, with its controls on the face away from the robot.
    const hood=[[5.4,9.4,5.2,11.5],[12.2,.9,8.2,9.8],[12.6,.6,8.5,9.5]];
    k.loft(hood.map(([z,w,y,Y])=>[[-w,y,z],[w,y,z],[w,Y,z],[-w,Y,z]]),'hood');
    const face=(x,z,out)=>[x,11.5-(z-5.4)*.25+out,z], slab=(x,z,X,Z,squeeze,out,ink)=>
        k.loft([-.1,out].map(o=>[face(x,z,o),face(X,z,o),face(X-squeeze,Z,o),face(x+squeeze,Z,o)]),ink);
    slab(-5,6.2,5,8.6,1.5,.12,'panel');
    for (const [z,n] of [[6.55,3],[7.55,2]]) for (let i=0;i<n;i++) {
        const x=(i-(n-1)/2)*2.2;
        slab(x-.7,z,x+.7,z+.6,0,.4,(i+n)%4 ? 'key' : 'light');
    }
    k.tube([[0,9,12.4],[0,9,13.4]],.45,'knob',3);
    bead(k,[0,9,14],1.45,'knob');
}

function robot(k,{mirrored,human}) {
    facing(k,mirrored,()=>k.within(([x,y,z])=>[x,y,z*(human ? .94 : .93)],()=>{
        machine(k);
        // Skirt, torso and the plates across its front.
        k.lathe([[3.1,2.3],[3.3,2.8],[2.6,7.6]],'skirt',{sides:5,squash:[1,.85]});
        k.lathe([[2.5,7.4],[3.1,7.7],[2.1,8.2]],'trim',{sides:5,squash:[1,.85]});
        if (human) {
            k.lathe([[2.3,8],[2,9.2],[3,12],[2.9,13],[.9,14]],'torso',{sides:5,squash:[1,.75]});
            for (const s of [-1,1]) bead(k,[s*1.2,1.5,12],1.3,'torso');
            k.lathe([[.85,13.8],[.8,15]],'skin',{sides:4});
            k.lathe([[0,14.7],[.9,14.9],[1.45,15.7],[1.6,16.6],[1.3,17.5],[0,18]],'skin',{sides:5,squash:[1,1.1]});
            // Hair cut round the face, with a bun.
            k.loft([[14.9,1.5,-.2],[15.8,1.95,-.1],[16.9,2.05,.4],[17.7,1.7,.4],[18.3,1,.1]].map(([z,r,f])=>Array.from({length:10},(_,i)=>{
                const a=i*Math.PI/5;
                return [r*Math.cos(a),Math.min(r*1.05*Math.sin(a),z<16.5 ? f : 9),z];
            })),'hair');
            bead(k,[0,-1.9,17],1.1,'hair');
            for (const s of [-1,1]) bead(k,[s*.6,1.55,16.3],.27,'panel');
        } else {
            k.lathe([[2.6,8],[3.4,9],[3.6,11],[3.2,12.7],[2.3,13.4]],'torso',{sides:5,squash:[1,.85]});
            for (const z of [8.9,10]) block(k,[-2.1,2,z],[2.1,3.4,z+.65],'plate');
            block(k,[-1.6,2,11.1],[1.6,3.3,12.3],'panel');
            dome(k,13.3);
        }
        const [x,h]=human ? [2.9,12.7] : [3.5,12.3];
        for (const s of [-1,1]) bead(k,[s*x,0,h],1.2,'sleeve');
        arm(k,[[-x,0,h],[-x-1.6,2.6,h-1],[-1.6,7.4,13.6]],.62,'sleeve','joint');
        bead(k,[-1.3,8,13.9],.8,'skin');
        arm(k,[[x,0,h],[x+1.7,.6,h-3],[x+.7,3.4,h-4.4]],.62,'sleeve','joint');
        bead(k,[x+.6,3.8,h-4.5],.8,'skin');
    }));
}

const copy=(tag,at,mirrored)=>({cells:{[tag]:[0,0,0]},at,shape:{mirrored}});
const surface=key=>({knob:'plastic',panel:'plastic',key:'plastic',light:'glaze',hood:'paint',hair:'leather',skin:'plastic',trim:'steel',joint:'steel',glass:'glaze',probe:'glaze',collar:'steel'})[key] ?? 'paint';
export const domed={
    name:'Domed console robot',
    placed:28,
    copies:[copy('14F62',[10.4,8.2],false),copy('15F115',[10.4,8.2],false),copy('14F63',[8.2,11.2],true)],
    look:{keel:99,toe:230,tray:99,hood:230,panel:106,key:98,light:186,knob:208,skirt:101,trim:98,torso:99,plate:233,sleeve:98,joint:101,skin:230,glass:221,collar:108,face:95,probe:110},
    surface,
    build:(k,shape)=>robot(k,{...shape,human:false}),
};
export const human={
    name:'Android at a console',
    placed:4,
    copies:[copy('14F99',[13,8.7],false),copy('14F106',[8.7,13.2],true),copy('15F109',[8.7,10.6],true)],
    look:{keel:19,toe:230,tray:99,hood:230,panel:180,key:169,light:114,knob:78,skirt:172,trim:169,torso:230,sleeve:234,joint:227,skin:95,hair:90},
    surface,
    build:(k,shape)=>robot(k,{...shape,human:true}),
};

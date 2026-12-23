// The bed from the X-COM living quarters. It fills two cells between a pair of
// slatted A-frames. The head has shelves and the foot a plain panel, each with a
// reading lamp. Both facings show the same long side, so the other is inferred.
import {mirror, plank} from './bed-parts.js';

// Both sprites show the bed nearer one side of its frames than the other.
const W=11.7, FAR=-7, TOP=14.2, PEAK=1.9, half=z=>W-(W-PEAK)*z/TOP;

// A band of the triangle between two heights.
const band=(k,z,Z,y,Y,ink,inset=0)=>
    k.prism([[-half(z)+inset,z],[half(z)-inset,z],[half(Z)-inset,Z],[-half(Z)+inset,Z]],'y',Math.min(y,Y),Math.max(y,Y),ink);

function frame(k,t) {
    const outer=t*23.8, inner=t*21;
    mirror(s=>k.prism([[s*W,0],[s*(W-2.1),0],[s*(PEAK-.9),TOP],[s*PEAK,TOP]],'y',Math.min(outer,inner),Math.max(outer,inner),'frame'));
    band(k,0,TOP,t*22.1,t*22.6,'back',1);
    // Louvers on the outside, each tipped out at the bottom.
    for (const [z,Z] of [[0,2.3],[3.7,5.6],[6.9,8.6],[9.8,11.2]]) {
        const w=half(z)-2.1, v=half(Z)-2.1;
        const ring=(x,y,z)=>[[-x,y,z],[x,y,z]];
        const [a,b]=[ring(w,t*23.6,z),ring(v,t*22.9,Z)], [c,d]=[ring(w,t*22.5,z),ring(v,t*22.5,Z)];
        k.loft([[...a,...c.reverse()],[...b,...d.reverse()]],'slat');
    }
    k.box([-1.3,t*22.4-1.3,TOP-.3],[1.3,t*22.4+1.3,17.2],'post');
    k.box([-1.7,t*22.4-1.5,17.1],[1.7,t*22.4+1.5,17.7],'cap');
}

function bed(k) {
    mirror(t=>frame(k,t));
    plank(k,[FAR+.5,-21.1,0],[W-.5,21.1,1.1],'plinth');
    plank(k,[FAR+1,-21.1,1],[W-1,21.1,6.2],'recess');
    for (const [side,s] of [[W,1],[FAR,-1]]) {
        for (let i=0;i<7;i++) k.prism([[-19.2+i*6-.95,.8],[-19.2+i*6+.95,.8],[-19.2+i*6+.95,5.9],[-19.2+i*6-.95,5.9]],'x',side-s*.7-.5,side-s*.7+.5,'upright');
        plank(k,[side-s*.6-.6,-21.1,5.7],[side-s*.6+.6,21.1,7],'rail');
    }
    k.box([FAR+.9,-21,6],[W-.9,21,7.6],'mattress',.5);

    // Shelves at the head, with folded bedding and a yellow cloth.
    for (const [z,ink] of [[8.6,'shelf'],[11.4,'shelf']]) plank(k,[-half(z)+1.6,-22.2,z-.35],[half(z)-1.6,-20.1,z],ink);
    k.box([-half(8.7)+2.8,-22,8.6],[half(8.7)-3,-20.5,10.4],'linen',.3);
    k.box([-2.6,-22,11.4],[2.6,-20.6,11.95],'cloth',.15);
    k.box([-1.7,-22,11.95],[1.7,-20.8,13],'linen',.2);
    // A red blanket folded over the corner.
    k.box([.6,-20.4,6.4],[W-.7,-13.2,7.95],'blanket',.35);
    k.box([.5,-13.7,6.4],[W-.6,-12.9,8],'trim',.2);

    // One lamp over the foot and one under the lower shelf.
    plank(k,[-1.5,20.2,10.4],[1.5,22.2,11],'cap');
    k.moving({kind:'lamp'},()=>{
        k.box([-1.2,20.35,9.7],[1.2,21.6,10.38],'lamp',.2);
        k.box([-1.2,-21.6,7.62],[1.2,-20.35,8.22],'lamp',.2);
    });
}

export default {
    name:'Quarters bed',
    placed:25,
    copies:[
        {cells:{'37F152':[0,0,0],'37F154':[0,1,0]}},
        {cells:{'37F155':[0,0,0],'37F153':[1,0,0]},yaw:90},
    ],
    look:{frame:19,back:45,slat:21,post:237,cap:132,plinth:167,recess:69,upright:19,rail:102,mattress:21,
        shelf:118,linen:102,cloth:249,blanket:15,trim:118,lamp:158},
    surface:key=>({mattress:'fabric',linen:'fabric',cloth:'fabric',blanket:'fabric',trim:'fabric',recess:'matte',plinth:'matte',
        post:'steel',shelf:'wood',lamp:'glaze'})[key] ?? 'paint',
    build:bed,
};

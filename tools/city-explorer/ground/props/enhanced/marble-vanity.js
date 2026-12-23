// A marble dressing table with a mosaic pedestal, a knee hole under the rounded
// end, a three-part arched mirror and a lamp at each end. The two facings are
// mirror images. The back is plain wood.
import {board, east, south} from './cabinet-parts.js';
import {circle} from './parts.js';

const D=13.6;
const plan=(e=0)=>[[-20.6+e,0],[-20.6+e,D-4],[-19.6+e,D-1.4],[-17+e,D-e],[12.5,D-e],
    ...[18,36,54,72,90].map(a=>{ const t=a*Math.PI/180; return [12.5+(10-e)*Math.sin(t),(D-e)*Math.cos(t)]; })];
const deck=(k,z,Z,e,ink,caps=true)=>k.loft([z,Z].map(h=>plan(e).map(p=>[...p,h])),ink,{caps});

// An inlaid square: a gilt frame, a diamond and a cross.
function tile(k,x,X,z,Z) {
    const y=D-1, u=(x+X)/2, v=(z+Z)/2, rx=(X-x)/2-.9, rz=(Z-z)/2-.5;
    const flat=(points,ink,out)=>k.face(points.map(([a,b])=>[a,y+out,b]),[u,0,v],ink);
    flat([[x,z],[X,z],[X,Z],[x,Z]],'gilt',.02);
    flat([[x+.6,z+.35],[X-.6,z+.35],[X-.6,Z-.35],[x+.6,Z-.35]],'blue',.06);
    flat([[u-rx,v],[u,v-rz],[u+rx,v],[u,v+rz]],'gilt',.1);
    flat([[u-rx+1.1,v],[u,v-rz+.65],[u+rx-1.1,v],[u,v+rz-.65]],'pale',.14);
    flat([[u-1.3,v],[u,v-.8],[u+1.3,v],[u,v+.8]],'blue',.18);
}

function vanity(k,{mirror}) {
    k.within(([x,y,z])=>[mirror ? -x : x,y,z],()=>{
        deck(k,0,.9,.5,'dark',false);
        deck(k,.9,1.3,.2,'marble');
        board(k,[-15,.6,1.3],[12.4,D-1,7.7],'case','btf');
        tile(k,-15,-1.3,1.3,7.7);
        tile(k,-1.3,12.4,1.3,7.7);
        board(k,[12.4,.6,1.3],[21.4,1.2,7.7],'dark','lbt');
        deck(k,7.7,8.1,.5,'dark',false);
        deck(k,8.1,8.6,0,'marble');
        // The mirror stands on the marble against the wall.
        const rise=x=>11.4+5.7*Math.sqrt(Math.max(0,1-(x/20.5)**2)), n=10;
        const arch=Array.from({length:n+1},(_,i)=>{ const x=-20.2*Math.cos(Math.PI*i/n); return [x,rise(x)]; });
        const outline=[[-20.2,8.6],...arch,[20.2,8.6]];
        k.face(outline.map(([x,z])=>[x,1,z]),[0,0,12],'glass');
        k.face(outline.map(([x,z])=>[x,.2,z]),[0,1,12],'case');
        k.tube([[-20.2,.85,8.6],...arch.map(([x,z])=>[x,.85,z]),[20.2,.85,8.6]],.55,'gilt',4);
        for (const x of [-7.5,7.5]) board(k,[x-.45,.6,8.6],[x+.45,1.6,rise(x)],'gilt','kbt');
        for (const x of [-21.6,21.6]) {
            board(k,[x-.35,1.05,0],[x+.35,1.75,14.6],'case','bt');
            k.loft([[.6,14.4],[1.35,14.8],[1.35,15.6],[1,16]].map(([r,z])=>circle(6,a=>[x+r*Math.cos(a),1.4+r*Math.sin(a),z])),b=>b ? 'lamp' : 'gilt');
        }
    });
}

export default {
    name:'Marble vanity',
    placed:6,
    copies:[
        {cells:{'14F81':[0,0,0],'14F82':[1,0,0]},shape:{mirror:false},...south(24.6)},
        {cells:{'15F149':[0,1,0],'15F150':[0,0,0]},shape:{mirror:true},...east(24.6)},
    ],
    look:{marble:222,dark:70,case:180,gilt:169,blue:200,pale:19,glass:223,lamp:230},
    surface:key=>({marble:'marble',case:'wood',gilt:'gold',blue:'glaze',pale:'glaze',glass:'chrome',lamp:'glaze'})[key] ?? 'matte',
    build:vanity,
};

// A steel mixing drum on a stand, tipped to pour into a trough. It covers three
// tiles by two, and two floors. The sprite shows the feet on one side only, so
// the far side mirrors them.
import {circle} from './parts.js';

const LEAN=19.3*Math.PI/180, C=Math.cos(LEAN), S=Math.sin(LEAN);
// Turned a little, so no wall of a tooth lies along the edge of a tile.
const PHASE=.1;
// Along the drum from its back end, out from its axis, and round it.
const spot=(k,u,r,a)=>[8+u*C+r*S*Math.sin(a),24+r*Math.cos(a),23.2+(r*C*Math.sin(a)-u*S)/k.tall];

function drum(k) {
    const shell=[[-4.3,4],[-3.9,8],[-2.6,13],[-.6,16.4],[3,18.2],[8,19.4],[15,20.1],[23,20.1],[30,19.5],[36,18],[40,15.4],[44,11.8],[47.5,8.8],[50,7.7],[53,7.4]];
    const turn=(profile,sides,ink)=>{
        for (let i=1;i<profile.length;i++) for (let j=0;j<sides;j++) {
            const [[u,r],[U,R]]=[profile[i-1],profile[i]], a=j*2*Math.PI/sides, b=a+2*Math.PI/sides, way=Math.hypot(U-u,R-r);
            k.face([spot(k,u,r,a),spot(k,u,r,b),spot(k,U,R,b),spot(k,U,R,a)],
                spot(k,(u+U)/2+(R-r)/way,(r+R)/2*Math.cos(Math.PI/sides)-(U-u)/way,(a+b)/2),ink(i));
        }
    };
    turn([[-4.3,0],...shell],36,()=>'steel');
    // A rolled lip round a dark mouth.
    const lip=[[52.6,7.4],[53,8.5],[55,8.5],[55.4,7.8],[55,7],[49,6.6]];
    turn(lip,24,i=>i<5 ? 'steel' : 'mouth');
    k.face(circle(24,a=>spot(k,49,6.6,a)),spot(k,40,0,0),'mouth');
    // Four toothed drive rings.
    for (const [u,r] of [[2.2,17.9],[13,20],[24.5,20.1],[36,18.1]]) {
        const teeth=20, ring=(v,inner)=>Array.from({length:teeth*4},(_,i)=>{
            const tooth=Math.floor(i/4), step=i%4, a=(tooth+PHASE+[0,.5,.5,1][step])*2*Math.PI/teeth;
            return spot(k,v,inner ? r-2.4 : r+(step<2 ? .95 : .4),a);
        });
        const rows=[[-2.3,true],[-2.3,false],[2.3,false],[2.3,true]].map(([v,inner])=>ring(u+v,inner));
        for (let b=1;b<rows.length;b++) for (let i=0;i<teeth*4;i++) {
            const n=(i+1)%(teeth*4), a=(Math.floor(i/4)+PHASE+[.25,.5,.75,1][i%4])*2*Math.PI/teeth;
            // The walls between teeth face away from the tooth beside them.
            const inside=b!==2 ? spot(k,u,r,a) : i%2 ? spot(k,u,r+.6,a-(i%4===1 ? .05 : -.05)) : spot(k,u,r-3,a);
            k.face([rows[b-1][i],rows[b-1][n],rows[b][n],rows[b][i]],inside,i%4===0 && b===2 ? 'ring' : 'gear');
        }
    }
}

function stand(k) {
    for (const [x,top] of [[10,12.6],[23,9.2]]) {
        for (const y of [15,33]) {
            k.box([x-3.6,y-2.8,0],[x+3.6,y+2.8,.8],'foot',.3);
            k.box([x-1.3,y-1.3,.8],[x+1.3,y+1.3,top-1],'post');
            k.box([x-1.9,y-2,top-1.8],[x+1.9,y+2,top],'gear',.3);
        }
        k.box([x-.8,15,3.4],[x+.8,33,4.4],'post');
    }
    for (const y of [15,33]) k.box([10,y-.8,3.4],[23,y+.8,4.4],'post');
}

function trough(k) {
    const ring=(x,X,y,Y,z)=>[[x,y,z],[X,y,z],[X,Y,z],[x,Y,z]];
    const outside=[ring(51.5,64.5,18,31,0),ring(46.3,70.2,12.3,36.7,7.4)], rim=ring(47.3,69.2,13.3,35.7,7.4), bed=ring(49.6,66.7,15.7,33.2,3.4);
    k.loft(outside,'trough',{caps:false});
    k.face(outside[0],[58,24,1],'trough');
    for (let i=0;i<4;i++) {
        const n=(i+1)%4;
        k.face([outside[1][i],outside[1][n],rim[n],rim[i]],[58,24,0],'edge');
        k.face([rim[i],rim[n],bed[n],bed[i]],[58+(rim[i][0]+rim[n][0]-116)*2,24+(rim[i][1]+rim[n][1]-48)*2,3],'trough');
    }
    // Wet cement heaps up under the mouth.
    const heap=[bed,ring(52,64,18.5,30.5,4.6),ring(55,61,21.5,27.5,5.2)];
    k.loft(heap,'cement',{caps:false});
    k.face(heap[2],[58,24,3],'cement');
    k.loft([[60.3,10.6,3.4],[60.8,8,2.9],[60,5,3.2]].map(([x,z,r])=>circle(10,a=>[x+r*.55*Math.cos(a),24+r*Math.sin(a),z])),'cement');
}

export default {
    name:'Cement mixer',
    placed:12,
    copies:[{cells:{
        '27F151':[0,0,0],'27F153':[1,0,0],'27F99':[2,0,0],'27F150':[0,1,0],'27F152':[1,1,0],'27F98':[2,1,0],
        '27F149':[0,0,1],'27F147':[1,0,1],'27F145':[2,0,1],'27F148':[0,1,1],'27F146':[1,1,1],'27F144':[2,1,1],
    }}],
    look:{steel:233,mouth:244,ring:159,gear:176,post:238,foot:173,trough:247,edge:249,cement:235},
    surface:key=>({steel:'steel',ring:'paint',gear:'paint',post:'steel',trough:'paint',edge:'paint'})[key] ?? 'matte',
    build:k=>k.within(([x,y,z])=>[x-36,y-24,z],()=>{ drum(k); stand(k); trough(k); }),
};

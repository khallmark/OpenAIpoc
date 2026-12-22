import {pieces} from '../decor.js';

const sub=(a,b)=>a.map((v,i)=>v-b[i]), dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
const unit=v=>{ const n=Math.hypot(...v)||1; return v.map(c=>c/n); };
const cross=([a,b,c],[d,e,f])=>[b*f-c*e,c*d-a*f,a*e-b*d];

// One smooth limb through the same knots as vanilla. The curve is sampled
// finely, then cut into rings at even steps of length and swell, so tight
// bends and sudden bulges get as many rings as they need.
function limb(k,joints,count,ink) {
    const knots=joints.map(([right,down,near,r])=>[right/Math.SQRT2,near,(near/Math.SQRT2-down)/2*k.tall,r/Math.SQRT2]);
    const fine=[];
    for (let i=0;i<knots.length-1;i++) {
        const [a,b,c,d]=[-1,0,1,2].map(o=>knots[Math.max(0,Math.min(knots.length-1,i+o))]);
        for (let s=0;s<24;s++) {
            const t=s/24;
            fine.push(b.map((v,j)=>v+t/2*(c[j]-a[j]+t*(2*a[j]-5*v+4*c[j]-d[j]+t*(3*v-a[j]-3*c[j]+d[j])))));
        }
    }
    fine.push(knots.at(-1));
    const run=[0];
    for (let i=1;i<fine.length;i++) {
        const step=sub(fine[i],fine[i-1]);
        run.push(run[i-1]+Math.hypot(step[0],step[1],step[2])+Math.abs(step[3])*1.5);
    }
    const path=[];
    for (let n=0,i=1;n<count;n++) {
        const want=run.at(-1)*n/(count-1);
        while (i<run.length-1 && run[i]<want) i++;
        const t=(want-run[i-1])/((run[i]-run[i-1])||1);
        path.push(fine[i-1].map((v,j)=>v+(fine[i][j]-v)*t));
    }
    // Each point is a ball; the skin wraps them, so a quick swell reads as a
    // round bulb rather than a cone.
    const stations=path.map((p,i)=>{
        const d=sub(path[Math.min(i+1,path.length-1)],path[Math.max(i-1,0)]), way=unit(d.slice(0,3));
        const slope=Math.max(-.9,Math.min(.9,d[3]/(Math.hypot(d[0],d[1],d[2])||1)));
        return {at:p.slice(0,3).map((v,j)=>v-p[3]*slope*way[j]),r:p[3]*Math.sqrt(1-slope*slope),way,slope};
    });
    // The ends close over the rest of their ball.
    const cap=(p,{way,slope},turn)=>{
        const start=Math.asin(-slope*turn), w=way.map(v=>v*turn);
        return [.3,.55,.75,.9].map(f=>{
            const a=start+(Math.PI/2-start)*f;
            return {at:p.slice(0,3).map((v,j)=>v+w[j]*p[3]*Math.sin(a)),r:p[3]*Math.cos(a),way};
        });
    };
    const all=[...cap(path[0],stations[0],-1).reverse(),...stations,...cap(path.at(-1),stations.at(-1),1)];
    // Carry the cross frame along without twisting it.
    const sides=20;
    let side=null;
    const rings=all.map(({at,r,way})=>{
        side=unit(side ? side.map((v,j)=>v-dot(side,way)*way[j]) : cross(way,Math.abs(way[1])>.9 ? [1,0,0] : [0,1,0]));
        const up=cross(way,side);
        return Array.from({length:sides},(_,j)=>{
            const a=j*2*Math.PI/sides;
            return side.map((v,n)=>at[n]+r*(Math.cos(a)*v+Math.sin(a)*up[n])).map((v,n)=>n===2 ? v/k.tall : v);
        });
    });
    k.loft(rings,ink);
}

// A plinth with rounded corners and softly rolled edges over a recessed foot.
function plinth(k,x,y,h) {
    const ring=([inset,z])=>{
        const r=.7-inset*.5;
        return [[1,1],[-1,1],[-1,-1],[1,-1]].flatMap(([u,v],c)=>[0,1,2].map(i=>{
            const a=(c+i/2)*Math.PI/2;
            return [u*(x-inset-r)+r*Math.cos(a),v*(y-inset-r)+r*Math.sin(a),z];
        }));
    };
    k.loft([[.45,0],[.4,.08],[.4,.4]].map(ring),132);
    const profile=[[.36,.25],[.14,.29],[.04,.36],[0,.48],[0,h-.3],[.04,h-.17],[.13,h-.07],[.26,h-.015],[.36,h]];
    k.loft(profile.map(ring),(band,side)=>side<0 ? (band ? 'top' : 'edge') : band===3 ? 'side' : 'edge');
}

function sculpture(k,{piece,finish}) {
    const {plinth:[x,y,h],limbs}=pieces[piece], ink=finish==='bronze' ? 176 : 242;
    plinth(k,x,y,h);
    // As in vanilla, the limbs lie across the diagonal the art looks along.
    const length=limbs.reduce((n,v)=>n+v.length-1,0);
    k.at([0,0,0],-45,()=>limbs.forEach(joints=>limb(k,joints,Math.round(86*(joints.length-1)/length)+4,ink)));
}

export default {
    name:'Sculpture',
    surface:(key,ink)=>typeof key==='string' || ink===132 ? 'marble' : [169,249,176,203,182].includes(ink) ? ['gold',176] : ['chrome',241],
    build:sculpture,
};

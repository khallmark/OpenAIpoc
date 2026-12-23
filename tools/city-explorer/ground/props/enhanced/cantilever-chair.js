import {tall} from '../../shapes.js';
import {pick} from './surface.js';

// The measures of the vanilla chair in chairs.js.
const w=6, d=5.5, h=6, rise=5.25, rake=.13;
const top=h+rise, bottom=h+1.15, back=z=>d-.7+(z-h)*rake;
const side=w+.18, front=-d+.65, rear=d-.65, rail=h-1.72, arm=h+3;

// Round each corner of a path with an arc that starts r true units before it.
export function bend(path,n=3) {
    const real=path.map(([x,y,z,r])=>[x,y,z*tall,r]), out=[real[0]];
    for (let i=1;i<real.length-1;i++) {
        const [a,b,c]=real.slice(i-1,i+2);
        const ends=[a,c].map(p=>{
            const l=Math.hypot(p[0]-b[0],p[1]-b[1],p[2]-b[2]), t=Math.min(b[3],l/2)/l;
            return [0,1,2].map(k=>b[k]+(p[k]-b[k])*t);
        });
        for (let j=0;j<=n;j++) {
            const t=j/n;
            out.push([0,1,2].map(k=>(1-t)**2*ends[0][k]+2*t*(1-t)*b[k]+t*t*ends[1][k]));
        }
    }
    out.push(real.at(-1));
    return out.map(([x,y,z])=>[x,y,z/tall]);
}

// A grid over the cushion, finer at the corners, walked round its edge.
const S=Array.from({length:17},(_,i)=>i/8-1), T=[-1,-.85,-.5,0,.5,.85,1], E=2/.36, R=.94;
const edge=[...S.map(s=>[s,-1]),...T.slice(1).map(t=>[1,t]),...S.slice(0,-1).reverse().map(s=>[s,1]),
    ...T.slice(1,-1).reverse().map(t=>[-1,t])];
// The square grid stretched onto the rounded rectangle of the vanilla cushion.
const squircle=(s,t,size)=>{
    const m=Math.max(Math.abs(s),Math.abs(t)), n=(Math.abs(s)**E+Math.abs(t)**E)**(1/E) || 1;
    return [s*m/n*size,t*m/n*size];
};
// The crown falls to the welt; four stitched channels puff between the seams.
const height=(s,t)=>{
    const m=Math.max(Math.abs(s),Math.abs(t)), f=(s+1)*2%1-.5;
    return 1-.33*Math.max(0,(m*R-.6)/(R-.6))**2.4+(.36*Math.sqrt(1-4*f*f)-.24)*(1-m**6);
};

// The vanilla pad mapping, with a piped welt round the top and a channeled top.
function pad(k,surface) {
    const ring=(size,z)=>edge.map(([s,t])=>surface(...squircle(s,t,size),z));
    const rings=[[.94,-1],[.985,-.6],[.985,-.12],[1,0],[1,.12],[.98,.22],[.955,.36]].map(p=>ring(...p));
    const point=(s,t)=>surface(...squircle(s,t,R),height(s,t));
    k.loft([...rings,edge.map(p=>point(...p))],band=>band>=2 && band<=4 ? 'trim' : 'cloth',{caps:false});
    k.face(rings[0],surface(0,0,0),'cloth');
    for (let i=0;i<S.length-1;i++) for (let j=0;j<T.length-1;j++) {
        const [a,b,c,e]=[[i,j],[i+1,j],[i+1,j+1],[i,j+1]].map(([u,v])=>point(S[u],T[v]));
        // Each face is told its side from the cushion just beneath it.
        const inside=surface(...squircle((S[i]+S[i+1])/2,(T[j]+T[j+1])/2,R),-.5);
        k.face([a,b,c],inside,'cloth');
        k.face([a,c,e],inside,'cloth');
    }
}

// A domed screw head pointing along x.
const screw=(k,x,y,z,way)=>k.tube([[x,y,z],[x+way*.12,y,z],[x+way*.2,y,z]],[.24,.22,.1],234,3);

function chair(k) {
    pad(k,(x,y,z)=>[x*w,y*d,h-.8+.8*z+.28*x*x-.18*y]);
    pad(k,(x,y,z)=>{
        const level=bottom+(top-bottom)*(y+1)/2;
        return [x*w*(.97+.03*y),back(level)-.8*z-.7*x*x-.2*(1-y*y),level];
    });

    // One tube bent round the whole frame: uprights, seat rails, legs, runners
    // and the rear floor bar. Each point carries its bend radius. The ends
    // meet inside a glide.
    const right=[[side,back(top),top,1],[side,rear,rail,1.1],[side,front,rail,1],[side,front,.3,1]];
    const left=[...right].reverse().map(([x,...p])=>[-x,...p]), start=[side,front+1.5,.3];
    k.tube(bend([start,[side,rear,.3,.9],[-side,rear,.3,.9],...left,...right,start]),.49,234,5);
    const upright=z=>rear+(z-rail)*(back(top)-rear)/(top-rail);

    for (const s of [-1,1]) {
        const x=s*side;
        // The arm rises from the front leg and runs back into the upright.
        k.tube(bend([[x,front,rail-.6],[x,front,arm,1],[x,upright(arm),arm]]),.4,234,5);
        // A molded pad on the arm, rounded at both ends.
        k.loft([[front+.3,.5],[front+.42,.88],[front+.7,1],[3,1],[3.3,.88],[3.42,.5]].map(([y,size])=>
            Array.from({length:12},(_,i)=>{
                const a=(i+.5)*Math.PI/6, c=Math.cos(a), n=Math.sin(a);
                return [x+.58*size*Math.sign(c)*Math.abs(c)**.6,y,arm+(.24+.4*size*Math.sign(n)*Math.abs(n)**.6)/tall];
            })),123);
        // Rubber glides clip round the runners.
        for (const y of [front+1.5,rear-1.2])
            k.tube([[x,y-.66,.34],[x,y-.56,.34],[x,y+.56,.34],[x,y+.66,.34]],[.4,.56,.56,.4],41,4);
        // Screws hold the seat rails and the back.
        for (const y of [front+1.4,rear-1.2]) screw(k,x+s*.42,y,rail,s);
        for (const z of [7.9,10.3]) screw(k,x+s*.42,upright(z),z,s);
    }
    for (const y of [front+1.4,rear-1.2]) k.tube([[-side,y,rail],[side,y,rail]],.5,31,5);
    // The lumbar bar bends forward into the uprights.
    const z=bottom+.55, y=back(z)+.56;
    k.tube(bend([[-side,upright(z),z],[1-side,y,z,.7],[side-1,y,z,.7],[side,upright(z),z]],2),.45,123,5);
}

export default {
    name:'Cantilever chair',
    surface:pick({cloth:'leather',trim:'leather',41:'matte',123:'plastic'},'chrome'),
    build:chair,
};

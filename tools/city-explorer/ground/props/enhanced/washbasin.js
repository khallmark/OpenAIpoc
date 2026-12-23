import {circle} from './parts.js';
import {pick} from './surface.js';

// A tiled vanity: cushion-edged tiles, a bullnosed counter and a deep oval bowl.
// A light one has half the steps round the bowl and on each tile.
export function vanity(k,shape) {
    const X=11.7, Y=7.7, H=7.9, rows=3, gap=.2;
    // The grout core has no top: it would show through the bowl.
    const core=[[-X,-Y],[X,-Y],[X,Y],[-X,Y]];
    k.loft([0,H].map(z=>core.map(([x,y])=>[x,y,z])),'grout',{caps:false});
    // Each wall is laid flat, then folded up around the core. Tiles round off in two steps.
    const wall=(width,columns,put)=>{
        const w=2*width/columns, h=H/rows;
        for (let i=0;i<columns;i++) for (let j=0;j<rows;j++) {
            const ring=(e,out)=>[[0,0],[1,0],[1,1],[0,1]].map(([a,b])=>
                put(-width+(i+a)*w+(a ? -e : e),(j+b)*h+(b ? -e : e)/k.tall,out));
            const steps=shape?.light ? [ring(gap,0),ring(gap+.18,.24)] : [ring(gap,0),ring(gap+.04,.16),ring(gap+.18,.24)], inside=put(-width+(i+.5)*w,(j+.5)*h,-1);
            k.face(steps.at(-1),inside,'tile');
            for (let s=1;s<steps.length;s++) for (let n=0;n<4;n++) k.face([steps[s-1][n],steps[s-1][(n+1)%4],steps[s][(n+1)%4],steps[s][n]],inside,'tile');
        }
    };
    wall(X,3,(u,z,out)=>[u,Y+out,z]);
    wall(X,3,(u,z,out)=>[u,-Y-out,z]);
    wall(Y,2,(u,z,out)=>[X+out,u,z]);
    wall(Y,2,(u,z,out)=>[-X-out,u,z]);

    // Counter and bowl are one skin, so the hole is real. Every ring walks the same angles.
    const corner=Math.atan2(8,12), angles=[];
    for (const [a,b,n] of [[-corner,corner,6],[corner,Math.PI-corner,10],[Math.PI-corner,Math.PI+corner,6],[Math.PI+corner,2*Math.PI-corner,10]])
        for (let i=0,m=shape?.light ? n/2 : n;i<m;i++) angles.push(a+(b-a)*i/m);
    // Only the front edge is bullnosed: the ends stay square to meet the next basin, the back meets the wall.
    const slab=(front,z)=>angles.map(a=>{
        const r=1/Math.max(Math.abs(Math.cos(a))/12,Math.abs(Math.sin(a))/8), y=r*Math.sin(a);
        return [r*Math.cos(a)*11.97/12,y>0 ? y*(8-front)/8 : y*7.97/8,z];
    });
    const hole=(x,y,z)=>angles.map(a=>[x*Math.cos(a),1.3+y*Math.sin(a),z]);
    const skin=(low,high,ink,inside)=>low.forEach((p,i)=>{
        const j=(i+1)%low.length, q=[p,low[j],high[j],high[i]];
        k.face(q,inside(q),ink);
    });
    const middle=()=>[0,0,4], under=q=>[(q[0][0]+q[2][0])/2,(q[0][1]+q[2][1])/2,0];
    const nose=[[.4,7.8],[.1,7.95],[0,8.32],[.1,8.7],[.4,8.85]].map(([e,z])=>slab(e,z));
    for (let i=1;i<nose.length;i++) skin(nose[i-1],nose[i],'counter',middle);
    skin(nose.at(-1),slab(.6,8.88),'counter',middle);
    // The bowl rolls over a rounded lip and falls in a smooth curve to the drain.
    const lip=[[8.75,5.42,8.88],[8.55,5.26,8.84],[8.3,5.06,8.66]], deep=[[7.7,4.6,8.15],[6.7,3.95,7.55],[5.2,3.05,7.05],[3.4,2,6.72],[1.6,1.1,6.54],[.95,.95,6.5]];
    const bowl=shape?.water ? [...lip,[7.7,4.6,7.9]] : [...lip,...deep];
    const rings=[slab(.6,8.88),...bowl.map(p=>hole(...p))];
    skin(rings[0],rings[1],'counter',under);
    for (let i=2;i<rings.length;i++) skin(rings[i-1],rings[i],'basin',under);
    if (shape?.water) {
        skin(hole(7.75,4.65,7.95),hole(5.6,3.2,7.95),'shine',under);
        k.face(hole(5.6,3.2,7.95),[0,1.3,0],'water');
    } else {
        // A chrome drain with a cross in the dark.
        k.lathe([[1.05,6.5],[.95,6.6],[.7,6.6],[.6,6.52]],'chrome',{at:[0,1.3],sides:10});
        k.lathe([[.62,6.5],[0,6.5]],242,{at:[0,1.3],sides:10});
        k.box([-.62,1.23,6.5],[.62,1.37,6.56],'chrome');
        k.box([-.07,.68,6.5],[.07,1.92,6.56],'chrome');
    }
    // The overflow is a dark slot under the back of the lip.
    k.face([[-.9,-3.37,8.28],[.9,-3.37,8.28],[.9,-3.49,8.42],[-.9,-3.49,8.42]],[0,-6,8.4],242);
}

// A mixer: flanged base, tapered body, a swan neck with an aerator and a paddle lever.
export function mixer(k) {
    k.lathe([[1.15,8.88],[1.15,8.98],[1,9.12],[.62,9.2],[.55,9.4],[.6,10.3],[.5,10.55],[0,10.6]],'chrome',{at:[0,-5.9],sides:10});
    k.tube([[0,-5.9,9.7],[0,-5.3,10.45],[0,-4.4,10.85],[0,-3.4,10.85],[0,-2.65,10.55],[0,-2.3,10.15]],[.48,.46,.42,.38,.36,.34],'chrome',8);
    k.lathe([[.42,9.9],[.42,10.18],[.36,10.22]],'chrome',{at:[0,-2.3],sides:10});
    k.prism([[-5.6,10.35],[-6.2,10.35],[-6.9,11.25],[-6.8,11.45],[-6.55,11.45],[-5.75,10.75]],'x',-.22,.22,'chrome');
}

// The soap globe sits in a chrome cup on a short stem.
export function soapGlobe(k) {
    k.lathe([[1.2,8.88],[1.15,9.02],[.55,9.15],[.4,9.3],[.4,9.85],[.9,9.92],[1.2,10.05]],'chrome',{at:[-9,-5.4],sides:10});
    k.ball([-9,-5.4,10.8],[1.7,1.7,1.05],'soap',{sides:14,rows:8});
    k.tube(circle(14,a=>[-9+1.45*Math.cos(a),-5.4+1.45*Math.sin(a),10.28]).concat([[-9+1.45,-5.4,10.28]]),.09,'chrome',4);
}

function basin(k,shape) {
    vanity(k,shape);
    mixer(k);
    soapGlobe(k);
}

export default {
    name:'Washbasin',
    surface:pick({grout:'matte',242:'matte',chrome:'chrome',water:'glass',shine:'glass'},'glaze'),
    build:basin,
};

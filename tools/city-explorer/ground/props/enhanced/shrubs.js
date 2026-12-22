import {forms, painted, random} from '../plants.js';
import {pick} from './surface.js';

const mix=(a,b,t)=>a+(b-a)*t, turned=Math.PI*(3-Math.sqrt(5));
const cross=([a,b,c],[d,e,f])=>[b*f-c*e,c*d-a*f,a*e-b*d];

// A shaded core with branches, under many small overlapping leaf clumps.
function shrub(k,{form,seed,leaf,dark}) {
    const {h,r,line,trunk}=forms[form], rnd=random(seed*7919+17), patch=painted(leaf,rnd), T=k.tall;
    // Hedges and columns stack and meet their neighbours, so they stay full.
    const wall=form==='hedge' || form==='column';
    const wide=z=>{
        const i=Math.max(1,line.findIndex(([v])=>v>=z)), [y,q]=line[i-1], [v,w]=line[i];
        return r*mix(q,w,Math.max(0,Math.min(1,(z-y)/(v-y))));
    };
    const deep=z=>h*mix(.02,.95,z);

    // The core shows between the clumps, painted with the same leaves.
    const sides=10, core=wall ? .9 : .62;
    const rings=line.map(([z,w],i)=>Array.from({length:sides},(_,j)=>{
        const a=(j+i*.5)*2*Math.PI/sides, d=r*w*core*mix(.85,1,rnd());
        return [Math.cos(a)*d,Math.sin(a)*d,deep(z)];
    }));
    for (let i=1;i<rings.length;i++) for (let j=0;j<sides;j++) {
        const n=(j+1)%sides, inside=[0,0,deep((line[i][0]+line[i-1][0])/2)];
        k.face([rings[i-1][j],rings[i-1][n],rings[i][n],rings[i][j]],inside,i<2 && !wall ? dark : patch([[0,1],[1,1],[1,0],[0,0]],7));
    }
    k.face(rings.at(-1),[0,0,0],patch(rings[0].map((_,j)=>[.5+.5*Math.cos(j*2*Math.PI/sides),.5+.5*Math.sin(j*2*Math.PI/sides)]),7));

    // Keep every point inside the sprite's outline and the plant's height,
    // and clear of a bare trunk.
    const floor=trunk ? deep(line[0][0])*.8/h : 0;
    const hold=([x,y,z])=>{
        const s=Math.max(floor,Math.min(1,z/h)), far=Math.hypot(x,y), pull=Math.min(1,r*.99/far,(wide(s)*1.1+.4)/far);
        return [x*pull,y*pull,s*h];
    };
    const bands=line.slice(1).map(([z,w],i)=>{
        const [y,q]=line[i];
        return (q+w)*r*Math.hypot((z-y)*h*T,(w-q)*r);
    });
    const whole=bands.reduce((a,b)=>a+b), count=wall ? 62 : trunk ? 52 : 58, size=Math.sqrt(whole/count)*1.75;
    const tips=[];
    for (let n=0;n<count;n++) {
        let s=(n+.5)/count*whole, i=0;
        while (s>bands[i]) s-=bands[i++];
        const [y,q]=line[i], [z,w]=line[i+1], t=s/bands[i];
        const a=n*turned+rnd()*.7, c=Math.cos(a), e=Math.sin(a);
        const rise=(z-y)*h*T, run=(w-q)*r, slope=Math.hypot(rise,run);
        const normal=[c*rise/slope,e*rise/slope,-run/slope];
        const depth=mix(.76,.92,rnd()), radial=mix(q,w,t)*r*depth, high=deep(mix(y,z,t))*T;
        const middle=[c*radial,e*radial,high], across=[-e,c,0], along=cross(normal,across);
        const l=size*mix(.8,1.1,rnd())*(Math.abs(normal[2])>.8 && !wall ? .75 : 1);
        // A clump: a rosette of folded leaves that tilt out of the bush and droop.
        const at=(u,v,o)=>hold([0,1,2].map(m=>middle[m]+(across[m]*u+along[m]*v+normal[m]*o)*l-(m===2 ? Math.hypot(u,v)*l*.25 : 0)).map((v,m)=>m===2 ? v/T : v));
        const leaves=5, turn=rnd()*6;
        for (let j=0;j<leaves;j++) {
            const b=turn+(j+rnd()*.5)*2*Math.PI/leaves, u=Math.cos(b), v=Math.sin(b), g=mix(.8,1.1,rnd()), w=mix(.28,.38,rnd()), tilt=mix(.15,.6,rnd());
            const root=at(-u*.15,-v*.15,.05), tip=at(u*g,v*g,tilt*g);
            const left=at(u*.45*g-v*w,v*.45*g+u*w,tilt*g*.45-.1), right=at(u*.45*g+v*w,v*.45*g-u*w,tilt*g*.45-.1), under=at(u*.4,v*.4,-1);
            k.face([root,left,tip],under,patch([[.5,0],[0,.5],[.5,1]],5));
            k.face([root,tip,right],under,patch([[.5,0],[.5,1],[1,.5]],5));
            k.face([left,tip,right],at(u*.4,v*.4,2),dark);
        }
        if (n%5===2 && mix(y,z,t)<.75) tips.push([middle[0]*.95,middle[1]*.95,middle[2]/T]);
    }

    // A trunk forks into branches that reach in under the clumps.
    if (wall) return;
    const base=trunk ? [.4,.2,h*.3] : [0,0,h*.03];
    if (trunk) k.tube([[0,0,0],[0,0,h*.1],base],[1.3,1,.8],117,5);
    for (const [x,y,z] of tips) {
        const bend=[mix(base[0],x,.5),mix(base[1],y,.5),mix(base[2],z,.35)];
        k.tube([base,bend,[x,y,z]],[trunk ? .55 : .4,.3,.12],117,3);
    }
}

export default {
    name:'Shrubs',
    surface:pick({117:'wood'},'leaf'),
    soft:true,
    build:shrub,
};

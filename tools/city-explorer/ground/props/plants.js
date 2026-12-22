// Shrubs, hedges, pines, planter boxes and table ferns.

// Repeatable scatter. The same seed always grows the same plant.
export const random=seed=>()=>{
    seed=(seed*1103515245+12345)%2147483648;
    return seed/2147483648;
};
const mix=(a,b,t)=>a+(b-a)*t;
const turned=Math.PI*(3-Math.sqrt(5));

// Paint a face with a small random patch of the sprite's own leaves. The box
// holds only opaque pixels.
export const painted=([u0,v0,u1,v1],rnd)=>(corners,size)=>{
    const w=Math.min(size,u1-u0), d=Math.min(size,v1-v0);
    const u=mix(u0+.2,u1+.45-w,rnd()), v=mix(v0+.2,v1+.45-d,rnd());
    return {uv:corners.map(([a,b])=>[u+a*w,v+b*d])};
};

// Turned parts as capped rings of [radius,height]. The kit's lathe can turn the
// faces of a wide shape with few sides inside out.
const turning=(k,profile,ink,sides)=>k.loft(profile.map(([r,z])=>
    Array.from({length:sides},(_,j)=>[r*Math.cos((j+.5)*2*Math.PI/sides),r*Math.sin((j+.5)*2*Math.PI/sides),z])),ink);

// Outlines from the ground up as [height,radius] shares of the whole plant.
// The last number is how many boughs cover it.
export const forms={
    ball:   {h:15.4,r:11.6,line:[[.03,.45],[.22,.88],[.5,1],[.8,.86],[1,.34]]},
    bush:   {h:12.8,r:9.6,line:[[0,.5],[.2,.9],[.5,1],[.8,.86],[1,.34]]},
    small:  {h:9.6,r:7.6,line:[[0,.55],[.2,.92],[.5,1],[.8,.85],[1,.32]]},
    mound:  {h:9.8,r:11,line:[[0,.8],[.18,1],[.5,.9],[.8,.6],[1,.15]]},
    vase:   {h:19.9,r:11.2,trunk:5,line:[[.13,.22],[.35,.62],[.62,.93],[.85,1],[1,.5]]},
    crown:  {h:19.9,r:11.7,trunk:5,line:[[.13,.5],[.27,1],[.55,.86],[.74,.74],[.92,.8],[1,.3]]},
    // These two are stacked into taller hedges, so they stay wide to the top.
    hedge:  {h:19.9,r:11.7,line:[[0,.9],[.2,1],[.55,.94],[.94,.97],[1,.3]]},
    column: {h:19.9,r:6,line:[[0,.88],[.25,1],[.55,.92],[.94,.98],[1,.3]]},
    spire:  {h:19.9,r:9.6,line:[[0,.8],[.12,1],[.4,.66],[.7,.38],[1,.06]]},
    cone:   {h:14.5,r:10.2,line:[[0,.82],[.14,1],[.45,.72],[.75,.42],[1,.1]]},
    sprig:  {h:10.8,r:5.6,line:[[0,.8],[.15,1],[.5,.68],[.8,.36],[1,.08]]},
};

function shrub(k,{form,seed,leaf,dark}) {
    const {h,r,line,trunk}=forms[form], rnd=random(seed*7919+17);
    const patch=painted(leaf,rnd);
    const sides=8, bump=Array.from({length:sides*line.length},()=>mix(.6,.92,rnd()));
    if (trunk) k.tube([[0,0,0],[0,0,h*.1],[.4,.2,h*.3]],[1.3,1,.8],117,trunk);

    // An uneven mass inside, leafy itself so that no gap looks bare.
    const deep=z=>h*mix(.02,.95,z);
    const rings=line.map(([z,w],i)=>Array.from({length:sides},(_,j)=>{
        const a=(j+i*.5)*2*Math.PI/sides, d=r*w*bump[i*sides+j];
        return [Math.cos(a)*d,Math.sin(a)*d,deep(z)+(i && i<line.length-1 ? (bump[i*sides+j]-.75)*h*.25 : 0)];
    }));
    for (let i=1;i<rings.length;i++) for (let j=0;j<sides;j++) {
        const n=(j+1)%sides, inside=[0,0,deep((line[i][0]+line[i-1][0])/2)];
        // Leaning the split with the half turn between rings folds each quad.
        k.face([rings[i-1][j],rings[i-1][n],rings[i][j]],inside,patch([[0,1],[1,1],[.5,0]],7));
        k.face([rings[i-1][n],rings[i][n],rings[i][j]],inside,i<3 ? dark : patch([[.5,1],[1,0],[0,0]],7));
    }
    k.face(rings[0],[0,0,h],dark);
    k.face(rings.at(-1),[0,0,0],patch(rings[0].map((_,j)=>[.5+.5*Math.cos(j*Math.PI/4),.5+.5*Math.sin(j*Math.PI/4)]),7));

    // Boughs lie over the mass like shingles: the root is buried, the tip
    // hangs outward. Equal areas get equal numbers.
    const bands=line.slice(1).map(([z,w],i)=>{
        const [y,q]=line[i];
        return (q+w)*r*Math.hypot((z-y)*h*k.tall,(w-q)*r);
    });
    const whole=bands.reduce((a,b)=>a+b), count=trunk ? 37 : 44;
    const length=Math.sqrt(whole*Math.PI/count)*1.4;
    // The outline at a height, and where its shoulder starts.
    const wide=z=>{
        const i=Math.max(1,line.findIndex(([v])=>v>=z)), [y,q]=line[i-1], [v,w]=line[i];
        return r*mix(q,w,Math.max(0,Math.min(1,(z-y)/(v-y))));
    };
    const waist=line.findLast(([,w])=>w>=.97)[0];
    for (let n=0;n<count;n++) {
        let s=(n+.5)/count*whole, i=0;
        while (s>bands[i]) s-=bands[i++];
        const [y,q]=line[i], [z,w]=line[i+1], t=s/bands[i];
        const a=n*turned+rnd()*.7, c=Math.cos(a), e=Math.sin(a);
        const rise=(z-y)*h*k.tall, run=(w-q)*r, size=Math.hypot(rise,run);
        const out=rise/size, up=-run/size;
        const at=[mix(q,w,t)*r*.78,deep(mix(y,z,t))*k.tall];
        // Flat tops get short leaves or the crown turns into a mop.
        const l=length*mix(.7,1.15,rnd())*mix(.62,1,out), half=l*mix(.3,.44,rnd()), lift=mix(.25,.8,rnd()), sway=half*(rnd()*1.6-.8);
        const loose=mix(1.02,1.24,rnd());
        // Along the slope, then away from it. Leaves that would shoot past
        // the outline hang down over a shoulder or tuck in under the belly.
        const point=(down,off,side)=>{
            const d=at[0]+down*up+off*out, x=c*d-e*side, v=e*d+c*side, far=Math.hypot(x,v);
            let z=Math.max(0,Math.min(1,(at[1]-down*out+off*up)/k.tall/h));
            for (let i=0;i<8 && z>waist && wide(z)*loose<far;i++) z=Math.max(waist,z-l*.045/k.tall/h);
            const pull=Math.min(1,r*1.02/far,z<waist ? wide(z)*loose/far : 1);
            return [x*pull,v*pull,z*h];
        };
        // A folded leaf: two faces over a ridge and one shaded face below.
        const root=point(-l*.45,l*.05,0), tip=point(l*.55,l*lift,sway);
        const left=point(l*.05,l*.08,-half), right=point(0,l*.08,half);
        const under=point(0,-l,0), above=point(0,l*2,0);
        k.face([root,left,tip],under,patch([[.5,0],[0,.5],[.5,1]],6));
        k.face([root,tip,right],under,patch([[.5,0],[.5,1],[1,.5]],6));
        k.face([left,tip,right],above,dark);
    }
}

// Form, seed, position, painted leaf box and shade ink. The same bush in
// another tileset keeps its form and seed.
const shrubs={
    '01F211':['vase',1,11.43,12.6,[11,10,28,38],14],
    '01F212':['cone',2,10.5,13.5,[14,32,28,55],14],
    '01F213':['column',5,7.5,10.5,[17,11,26,40],14],
    '01F214':['sprig',4,12,14,[17,38,26,54],14],
    '01F215':['ball',7,12,12,[12,20,33,48],14],
    '01F216':['bush',9,9.51,10.5,[16,25,31,47],14],
    '01F217':['ball',7,11.62,12.18,[12,20,34,45],14],
    '01F218':['mound',11,11,12,[16,30,33,48],14],
    '01F219':['ball',7,11.62,12.18,[13,26,34,49],182],
    '01F220':['mound',11,11,12.76,[16,34,31,52],182],
    '01F221':['small',10,14,14,[16,37,29,51],182],
    '01F222':['bush',9,12,12,[16,29,31,51],119],
    '04F105':['crown',13,11.95,12.05,[11,24,32,38],84],
    '04F106':['spire',3,12.5,13.5,[20,16,26,45],84],
    '04F107':['vase',1,11.43,12.6,[12,12,24,41],84],
    '04F108':['cone',2,10.5,13.5,[13,30,20,39],84],
    '04F113':['crown',13,11.95,12.05,[12,8,32,19],84],
    '04F114':['spire',3,14.49,13.5,[16,39,30,58],84],
    '04F115':['vase',1,11.5,11.5,[15,9,28,38],84],
    '04F116':['cone',2,11.5,13.5,[16,30,24,40],84],
    '04F119':['ball',8,11.9,12.41,[11,23,25,39],84],
    '04F122':['hedge',14,11.94,12.08,[13,10,25,39],84],
    '07F190':['column',5,11,9,[22,12,29,41],85],
    '07F191':['sprig',4,11,11,[20,46,27,55],85],
    '07F193':['bush',9,10.5,9.72,[20,24,27,37],14],
    '07F194':['crown',13,12.12,11.95,[16,8,36,19],84],
    '07F198':['column',5,7.5,10.5,[19,24,25,49],85],
    '07F199':['sprig',4,10,12,[18,47,26,53],85],
    '07F200':['ball',8,12.08,11.84,[18,19,29,32],84],
    '07F201':['bush',9,11.5,9.72,[19,25,29,43],14],
    '07F202':['hedge',15,12.05,11.95,[20,21,28,50],84],
    '07F203':['hedge',14,12.08,11.92,[16,10,28,39],84],
    '07F204':['hedge',16,12.12,11.95,[16,13,30,42],84],
    '07F205':['hedge',17,12.1,11.95,[15,9,30,38],84],
    '07F206':['column',6,10,8,[24,24,30,52],75],
    '07F207':['column',6,11.5,8.5,[21,27,30,45],75],
    '07F208':['ball',8,11.9,12.41,[8,23,25,32],84],
    '07F209':['mound',12,12.76,11.24,[21,29,29,48],84],
    '07F210':['small',10,10.5,7.77,[21,33,27,42],84],
    '11F124':['bush',9,9.51,12.5,[16,24,23,37],14],
    '11F125':['crown',13,11.95,12.05,[12,12,32,23],84],
    '11F129':['column',5,9,11,[18,12,25,41],85],
    '11F131':['ball',8,11.9,12.41,[11,27,25,43],84],
    '11F132':['bush',9,10.5,11.5,[16,29,26,47],14],
    '11F133':['hedge',15,12,12,[16,25,24,54],84],
    '11F134':['hedge',14,12,12,[14,13,26,42],84],
    '11F135':['hedge',16,12,12,[13,17,27,46],84],
    '11F136':['hedge',17,11.94,12.08,[11,11,26,40],84],
    '11F137':['column',6,12,14,[20,28,26,56],75],
    '11F138':['column',6,13.5,14.5,[17,31,26,49],75],
    '11F139':['ball',8,11.9,12.41,[15,22,26,35],84],
    '11F140':['mound',12,11,13,[17,33,25,52],84],
    '11F141':['small',10,13,13,[18,37,24,46],84],
    '11F166':['ball',7,11.62,12.18,[9,26,32,52],85],
    '12F241':['vase',1,11.43,12.6,[12,16,24,45],84],
    '12F242':['cone',2,10.5,13.5,[13,34,20,43],84],
    '12F243':['ball',8,11.9,12.41,[8,27,25,36],84],
    '12F244':['small',10,12.5,13.5,[17,37,23,46],84],
    '12F245':['crown',13,11.95,12.05,[11,28,32,42],84],
    '18F214':['hedge',14,11.94,12.08,[13,14,25,43],84],
    '18F216':['hedge',17,11.94,12.08,[12,13,27,42],84],
    '18F220':['mound',12,11,13,[17,33,25,52],84],
    '28F118':['crown',13,11.95,12.05,[12,8,32,19],84],
    '28F119':['spire',3,14.49,13.5,[16,39,30,58],84],
    '28F125':['bush',9,9.51,10.5,[16,25,26,43],14],
    '28F128':['hedge',16,12,12,[13,13,27,42],84],
    '28F129':['hedge',17,11.94,12.08,[12,9,27,38],84],
    '28F132':['ball',8,11.9,12.41,[15,18,26,31],84],
    '28F133':['mound',12,11,13,[17,29,25,48],84],
    '28F134':['small',10,9,11,[17,33,23,42],84],
};

function pine(k,{leaf}) {
    const rnd=random(4711), patch=painted(leaf,rnd), h=17.9;
    turning(k,[[2.8,0],[2.9,.5],[2.2,.8],[1.5,1],[1.3,3.4]],'trunk',8);
    // The core only shows between the boughs.
    turning(k,[[2,2.2],[7.4,2.8],[4.4,9],[.3,16.6]],85,9);
    const tiers=[[2.9,11.8,12],[5.3,10.2,11],[7.7,8.5,10],[10,6.7,9],[12.2,5,8],[14.2,3.4,6]];
    tiers.forEach(([z,r,n],i)=>{
        for (let j=0;j<n;j++) {
            const a=(j+i*.43+rnd()*.35)*2*Math.PI/n, c=Math.cos(a), s=Math.sin(a);
            const l=r*mix(.86,1,rnd()), w=r*Math.PI/n*mix(.85,1.1,rnd()), low=z-mix(.4,1.3,rnd());
            const p=(d,side,q)=>[c*d-s*side,s*d+c*side,Math.max(.6,q)];
            // Each bough rises from the trunk, folds over a ridge and droops.
            const root=p(r*.12,0,z+3.3), ridge=p(l*.62,0,z+1.75), tip=p(l*.99,0,low);
            const left=p(l*.74,-w,z+.35), right=p(l*.74,w,z+.35), under=p(l*.5,0,z-6), above=p(l*.5,0,z+12);
            k.face([root,left,ridge],under,patch([[.5,0],[0,1],[.5,.8]],7));
            k.face([root,ridge,right],under,patch([[.5,0],[.5,.8],[1,1]],7));
            k.face([left,tip,ridge],under,patch([[0,.3],[.5,1],[.5,0]],5));
            k.face([ridge,tip,right],under,patch([[.5,0],[.5,1],[1,.3]],5));
            k.face([left,tip,right,root],above,85);
        }
    });
    // The leader and its last few upright sprays.
    for (let j=0;j<5;j++) {
        const a=j*2*Math.PI/5, b=a+2*Math.PI/5, ring=(t,r,z)=>[Math.cos(t)*r,Math.sin(t)*r,z];
        k.face([ring(a,1.9,14.6),ring(b,1.9,14.6),[0,0,h]],[0,0,14],patch([[0,1],[1,1],[.5,0]],5));
    }
}

// A leaf folded along its middle, growing from p. Rise and lengths are real,
// not in the taller vertical unit.
function leaf(k,[x,y,z],turn,rise,l,w,ink,sag=.25) {
    const c=Math.cos(turn), s=Math.sin(turn), a=Math.cos(rise), b=Math.sin(rise);
    const p=(d,side,up)=>[x+c*(d*a-up*b)-s*side,y+s*(d*a-up*b)+c*side,z+(d*b+up*a)/k.tall];
    const root=[x,y,z], tip=p(l,0,-l*sag);
    if (w<1.6) {
        k.sheet([root,p(l*.45,-w,w*.4),tip],ink);
        k.sheet([root,tip,p(l*.45,w,w*.4)],ink);
        return;
    }
    // Broad leaves also bend along their length.
    const mid=p(l*.55,0,-w*.1);
    for (const side of [-w,w]) {
        k.sheet([root,p(l*.3,side*.85,w*.3),p(l*.65,side*.8,w*.15),mid],ink);
        k.sheet([mid,p(l*.65,side*.8,w*.15),tip],ink);
    }
}

function planter(k) {
    const s=4.7;
    k.box([-s,-s,.8],[s,s,5.5],'panel');
    for (const x of [-1,1]) for (const y of [-1,1]) {
        // The posts reach the floor and lift the box off it.
        const post=(z,r)=>[[-r,-r],[r,-r],[r,r],[-r,r]].map(([u,v])=>[x*4.75+u,y*4.75+v,z]);
        k.loft([post(0,.7),post(6.2,.8),post(6.45,.5)],'post');
    }
    for (const n of [0,90,180,270]) k.at([0,0],n,()=>{
        k.box([-3.9,4.2,5.2],[3.9,5.35,6.2],'rim');
        k.box([-3.2,4.6,1.5],[3.2,5,4.7],'panel');
    });
    turning(k,[[5.7,5.45],[2.6,5.9],[.8,6.05]],'soil',8);
}

const greens=['leaf','leaf','young','shade'];
export const plants={
    // A bushy ficus on a clean trunk.
    ficus(k,rnd) {
        k.tube([[0,0,5.6],[.3,.2,7.6],[-.2,.1,9.6],[0,0,14]],[.5,.42,.36,.15],'stem',5);
        for (let i=0;i<100;i++) {
            const t=(i+.5)/100, z=mix(8.2,16.6,t), r=4.7*Math.sin(Math.PI*Math.min(1,.2+t*.78))*mix(.35,1,rnd());
            const a=i*turned;
            leaf(k,[Math.cos(a)*r,Math.sin(a)*r,z],a+rnd()-.5,mix(-.7,.5,t)+rnd()*.4,mix(2.2,3,rnd()),mix(.65,.95,rnd()),greens[i%4]);
        }
        for (let i=0;i<7;i++) leaf(k,[0,0,6.6],i*turned,.5,2.6,.8,greens[i%4]);
    },
    // A tall climber, dense from the soil to the tip.
    leafy(k,rnd) {
        k.tube([[0,0,5.6],[.5,-.3,9],[-.3,.3,12.5],[.1,0,17.2]],[.6,.5,.4,.12],'stem',5);
        for (let i=0;i<84;i++) {
            const t=(i+.5)/84, a=i*turned, r=mix(3,.4,t)*mix(.3,1,rnd());
            leaf(k,[Math.cos(a)*r,Math.sin(a)*r,mix(7,17,t)],a,mix(-.3,.2,rnd()),mix(3.8,2.4,t)*mix(.8,1.1,rnd()),mix(1.3,.85,t),i%7===3 ? 'pale' : greens[i%4],.35);
        }
        for (const a of [2.2,3.1,5.4]) leaf(k,[Math.cos(a),Math.sin(a),9],a,.3,5,1.8,'pale',.4);
    },
    // One thin cane with a few long leaves on their own stalks.
    sparse(k,rnd) {
        k.tube([[0,0,5.6],[.4,.2,9],[-.2,-.1,13],[.1,0,17.4]],[.36,.32,.24,.1],'stem',5);
        for (let i=0;i<26;i++) {
            const t=(i+.5)/26, a=i*turned+rnd()*.5, z=mix(7,16.6,t), r=mix(2.4,.7,t)*mix(.6,1.1,rnd());
            const end=[Math.cos(a)*r,Math.sin(a)*r,z+r*.35];
            k.tube([[0,0,z-.3],end],.1,'stem',3);
            leaf(k,end,a,mix(-.7,.1,rnd()),mix(3.8,2.3,t),mix(1.25,.7,t),i%5===1 ? 'pale' : greens[i%4],.3);
        }
        for (const a of [.8,2.6,4.4]) leaf(k,[Math.cos(a)*.3,Math.sin(a)*.3,7],a,.5,4,1.6,'leaf',.5);
    },
    // Fine drooping leaves close to a supporting cane.
    slim(k,rnd) {
        k.tube([[0,0,5.6],[.1,0,17.8]],.2,'cane',5);
        k.tube([[.7,.4,5.6],[-.4,.5,8.5],[.4,-.4,11.5],[-.2,.2,15.5]],[.28,.24,.18,.08],'stem',4);
        for (let i=0;i<86;i++) {
            const t=(i+.5)/86, a=i*turned, r=mix(2.9,.2,t)*mix(.15,1,rnd());
            leaf(k,[Math.cos(a)*r,Math.sin(a)*r,mix(6.8,16.8,t)],a,mix(-1.1,-.1,rnd()),mix(1.7,2.5,rnd()),mix(.4,.6,rnd()),i%9===4 ? 'pale' : greens[i%4],.2);
        }
    },
    // A dying plant: a stake, bare forked twigs and a few curled leaves.
    twigs(k,rnd) {
        k.tube([[0,0,5.6],[0,0,12],[.1,0,17.8]],[.34,.3,.22],'cane',5);
        k.tube([[1.4,.9,5.6],[.6,.5,9],[.4,.1,13],[-.3,.3,16.6]],[.3,.26,.18,.08],'stem',4);
        for (let i=0;i<20;i++) {
            const t=(i+.5)/20, a=i*turned+rnd()*.6, z=mix(6.6,15.6,t), r=mix(4,1.6,t)*mix(.7,1.1,rnd());
            const p=q=>[Math.cos(a+q*.25)*r*q,Math.sin(a+q*.25)*r*q,z+r*(q*.62-q*q*.25)];
            k.tube([p(0),p(.55),p(1)],[.14,.1,.05],i%3 ? 'stem' : 'cane',3);
            leaf(k,p(1),a+.4,-1,1.9,.5,greens[i%4],.5);
            if (i%2) leaf(k,p(.55),a-.7,-.8,1.7,.45,i%4===1 ? 'pale' : 'shade',.5);
        }
    },
    // Big pale leaves above one white flower.
    flower(k,rnd) {
        k.tube([[0,0,5.6],[-.4,.3,9],[.4,-.2,13],[.1,0,17.6]],[.45,.4,.3,.12],'stem',5);
        for (let i=0;i<13;i++) {
            const t=(i+.5)/13, a=i*turned+.6, z=mix(9.6,16.2,t), r=mix(1.7,.6,t);
            const end=[Math.cos(a)*r,Math.sin(a)*r,z+.5];
            k.tube([[0,0,z-.4],end],.13,'stem',3);
            leaf(k,end,a,mix(-.1,.35,rnd()),mix(5.4,3.1,t),mix(2.3,1.25,t),i%3===1 ? 'leaf' : 'pale',.45);
        }
        for (let i=0;i<22;i++) {
            const t=(i+.5)/22, a=i*turned;
            leaf(k,[Math.cos(a)*.7,Math.sin(a)*.7,mix(7.4,16.4,t)],a,mix(-.5,.3,rnd()),mix(3.4,2.2,t),.8,greens[i%4],.3);
        }
        const bloom=[2.1,2.3,7.7];
        k.tube([[.4,.4,5.7],[1.5,1.5,6.9],bloom],.16,'leaf',4);
        for (let i=0;i<7;i++) leaf(k,bloom,i*2*Math.PI/7,.55,2.7,1.15,'petal',.15);
        k.ball([bloom[0],bloom[1],bloom[2]+.35],[.45,.45,.4],'heart',{sides:6,rows:3});
    },
};

function potted(k,kind) {
    planter(k);
    plants[kind](k,random(kind.length*991+kind.charCodeAt(0)));
}

const terracotta={panel:173,post:172,rim:119,soil:66}, mustard={panel:247,post:115,rim:160,soil:66};
const green={panel:103,post:152,rim:107,soil:66}, teal={panel:225,post:226,rim:103,soil:64}, olive={panel:141,post:142,rim:116,soil:64};
const dusky={leaf:84,young:156,shade:59,pale:127,stem:135,cane:116}, fresh={leaf:155,young:156,shade:85,pale:127,stem:135,cane:116};

// The pedestal stands on three scrolled feet.
function fern(k) {
    turning(k,[[6.9,8.1],[7.7,8.45],[7.75,8.85],[7.3,9.15]],(i,j)=>j<0 && !i ? 118 : [119,118,117][i],16);
    turning(k,[[.6,3.9],[1.5,4.2],[1.75,5.2],[1.25,6.2],[1.7,7.3],[3.4,8.12]],118,8);
    for (const a of [20,140,260]) k.at([0,0],a,()=>
        k.tube([[.8,0,5.4],[2.9,0,5.2],[4.1,0,3.6],[4.6,0,1.5],[5.9,0,.5],[6.9,0,.65]],[.95,.95,.85,.7,.72,.45],i=>i<2 ? 116 : i<4 ? 172 : 170,5));
    turning(k,[[1.7,9.14],[3,10],[3.25,10.9],[2.8,11.9],[2.1,12.35],[2.45,12.7]],(i,j)=>j<0 ? 66 : [126,125,124,123,126][i],10);
    const rnd=random(77), inks=[152,153,151,13,152,154];
    for (let i=0;i<16;i++) {
        // The outer fronds arch over the rim and the inner ones stand up.
        const t=i/15, a=i*turned, l=mix(7.4,4.4,t)*mix(.9,1.08,rnd()), w=mix(1.3,1.05,t), high=mix(2.1,4.4,t);
        const c=Math.cos(a), s=Math.sin(a), drop=mix(3.6,1.1,t);
        const p=(q,side,up=0)=>{ const d=.5+l*q*mix(1,.72,t); return [c*d-s*side,s*d+c*side,Math.min(17.9,12.3+high*2.1*q-(high*1.1+drop)*q*q+up)]; };
        for (const side of [-w,w]) {
            k.sheet([p(0,0),p(.4,side,.2),p(.45,0)],inks[i%6]);
            k.sheet([p(.45,0),p(.4,side,.2),p(.72,side*.75,.12),p(1,0)],inks[i%6]);
        }
    }
}

export default [
    {name:'Shrubs',build:shrub,tags:Object.fromEntries(Object.entries(shrubs).map(([tag,[form,seed,x,y,leaf,dark]])=>
        // Full-height pieces run from storey to storey, so stacks leave no gap.
        [tag,{at:forms[form].h>18 ? [x,y,0] : [x,y],shape:{form,seed,leaf,dark}}]))},
    {name:'Pines',build:pine,tags:{
        '18F230':{at:[11.95,11.95],look:{trunk:165},shape:{leaf:[15,20,34,41]}},
        '18F231':{at:[11.95,11.95],look:{trunk:165},shape:{leaf:[12,28,35,39]}},
        '18F232':{at:[11.95,11.95],look:{trunk:176},shape:{leaf:[12,31,35,43]}},
        '18F233':{at:[11.95,11.95],look:{trunk:165},shape:{leaf:[15,19,30,44]}},
    }},
    {name:'Planters',build:potted,tags:{
        '06F176':{at:[15,16],yaw:30,scale:0.93,shape:'ficus',look:{...terracotta,...dusky}},
        '30F112':{at:[15,16],yaw:30,scale:0.93,shape:'ficus',look:{...terracotta,...fresh}},
        '06F177':{at:[13.5,14.5],yaw:60,shape:'leafy',look:{...terracotta,...dusky}},
        '30F113':{at:[13.5,14.5],yaw:60,shape:'leafy',look:{...terracotta,...fresh}},
        '06F178':{at:[15,15],yaw:0,shape:'sparse',look:{...terracotta,...dusky,leaf:127,pale:123}},
        '06F181':{at:[14,14],yaw:0,scale:0.83,shape:'sparse',look:{...green,...dusky,leaf:127,pale:122}},
        '30F118':{at:[14,14],yaw:0,scale:0.83,shape:'sparse',look:{...green,...dusky,leaf:127,pale:122}},
        '30F115':{at:[13.5,14.5],yaw:0,shape:'sparse',look:{...teal,...fresh,pale:122}},
        '06F179':{at:[15,15],yaw:75,shape:'slim',look:{...terracotta,rim:160,...dusky,leaf:145,young:155,shade:59,cane:173}},
        '30F116':{at:[12.5,13.5],yaw:0,scale:0.83,shape:'slim',look:{...olive,...fresh,pale:122}},
        '06F180':{at:[15,15],yaw:0,shape:'twigs',look:{...mustard,...dusky,leaf:59,young:84,shade:80,pale:238}},
        '30F117':{at:[15,15],yaw:0,shape:'twigs',look:{...mustard,...fresh,pale:238}},
        '06F182':{at:[13,13],yaw:60,shape:'flower',look:{...green,...dusky,pale:122,petal:230,heart:161}},
        '30F119':{at:[13,13],yaw:60,shape:'flower',look:{...green,...fresh,pale:122,petal:230,heart:161}},
    }},
    {name:'Table ferns',build:fern,tags:{
        '06F1':{at:[8.5,9.5],yaw:45},'07F23':{at:[9.5,10.5],yaw:45},
    }},
];

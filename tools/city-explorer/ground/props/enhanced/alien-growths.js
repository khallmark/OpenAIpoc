// The larger alien growths. Several stand in two or more tiles and floors: their
// shapes use the corner of the first tile as the origin and `piece` cuts out the
// share of each one. The sprites show only the sides that face the camera, so the
// far sides repeat what can be seen.
import {ball, circle, clamp, corner, finish, growth, inside, limb, mix, net, panel, piece, radius, random, reach, rib, roots, skin, turned} from './alien-parts.js';

const TAU=2*Math.PI, lamp=(k,draw)=>k.moving({kind:'lamp'},draw);

// A flesh core between two smooth shells, two tiles wide and two floors high.
function bulb(k) {
    const at=[24,24], grain=(a,i)=>1+.012*Math.sin(9*a+i*2.1)+.01*Math.sin(4*a-i);
    growth(k,[[0,17],[1.6,19],[3.6,21],[6,22.3],[8.4,22.4],[10.4,21.2],[12,18.8],[12.8,15.6],[13,13.5]],32,'shell',{at,lobes:grain,ends:[true,false]});
    growth(k,[[12.4,15],[14.5,15.2],[17,14.6],[20,14.6],[22.6,15.2],[23.6,15]],24,'flesh',{at,lobes:(a,i)=>1+.03*Math.sin(7*a+i*2)+.02*Math.sin(3*a-i),ends:[false,false]});
    net(k,[[12.4,15.1],[23.6,15.1]],[12.8,23.2],{around:13,levels:4,ink:'seam',width:.5,height:.45,seed:6,at});
    growth(k,[[23.3,13.4],[22.6,16],[22.7,18],[23.6,18.8],[26,18.7],[28.6,17.4],[31,15],[33,11.6],[34.8,7.4],[35.9,3.4],[36.3,.4]],32,'shell',{at,lobes:grain,ends:[false,true]});
    // The shells are wound from bands that show as shallow ridges.
    for (const [z,r,tilt] of [[4.4,21.7,.5],[8,22.55,-.4],[25.2,18.95,.4],[28.4,17.6,-.5],[31.6,14.3,.5]]) {
        const ring=Array.from({length:29},(_,i)=>i*TAU/28), up=z>26 ? (z-22)*.05 : 0;
        rib(k,ring.map(a=>[24+r*Math.cos(a),24+r*Math.sin(a),z+tilt*Math.sin(2*a+z)*(z<9 ? 1 : .3)]),ring.map(a=>[Math.cos(a),Math.sin(a),up]),.8,.35,'ridge');
    }
}

// A wrinkled egg on legs. The egg starts below the ceiling of the first floor.
const bumps=(a,i)=>1+.028*Math.sin(6*a+i*1.9)+.022*Math.sin(11*a-i*2.7);
function egg(k) {
    const at=[24,24];
    growth(k,[[14.6,2],[15.2,7],[16.6,12],[18.6,15.8],[21.5,18.6],[25,19.7],[28.6,18.9],[32,16.2],[35,12.2],[37.2,7.8],[38.6,3.6],[39,.5]],32,'egg',{at,lobes:bumps});
    const rnd=random(12);
    for (let i=0;i<26;i++) {
        const a=rnd()*TAU, z=mix(18.5,35,rnd()), bend=(rnd()-.5)*.7, rows=[[14.6,2],[16.6,12],[18.6,15.8],[21.5,18.6],[25,19.7],[28.6,18.9],[32,16.2],[35,12.2],[37.2,7.8],[38.6,3.6]];
        const p=[0,.33,.66,1].map(t=>{ const h=z+(t-.5)*3.4, b=a+bend*t, r=radius(rows,h); return {p:[24+r*Math.cos(b),24+r*Math.sin(b),h],o:[Math.cos(b)*.92,Math.sin(b)*.92,h>27 ? .4 : 0]}; });
        rib(k,p.map(q=>q.p),p.map(q=>q.o),[.2,.8,.8,.2],[.1,.6,.6,.1],'fold');
    }
}
// Legs swell at the knee: [foot, knee, hip].
const legs={
    stand:[[18.5,39.5],[34,34],[39.5,18.5]],
    high:[[29,42],[40.5,30.5],[40,18]],
};
function stand(k,{legs:which}) {
    egg(k);
    for (const [x,y] of legs[which]) {
        const d=Math.hypot(x-24,y-24), u=[(x-24)/d,(y-24)/d], p=(q,z,r)=>[24+u[0]*q,24+u[1]*q,z,r], low=which==='high' ? 0 : 1.6;
        limb(k,[p(d-.6,low,3.3),p(d+.1,3,3.1),p(d+.7,6,3.4),p(d+.8,8.5,4),p(d+.3,11,3.6),p(d-.8,14.4,3.3),p(d-2,18,3.4),p(d-3.6,22.5,2.9),p(d-6.5,26,1.4)],12,'leg');
    }
}
// The three legs run on into one trunk on the floor below.
function wishbone(k) {
    const foot=[10,30];
    growth(k,[[1.6,7.2],[2.2,7],[4,6.2],[7,5.6]],16,'leg',{at:foot,ends:[false,true]});
    for (const [x,y] of [[5,18],[16.5,6.5],[16,-6]].map(([a,b])=>[a,b+24])) {
        const m=(t,z,r)=>[mix(foot[0],x,t),mix(foot[1],y,t),z,r];
        limb(k,[m(.05,3,4.6),m(.22,6.5,4.9),m(.5,10.4,4.4),m(.78,14.6,3.8),m(.95,18,3.4),m(1,20.5,3.3)],12,(b,j)=>'leg');
    }
}

// A ribbed worm rooted to the floor. It arches over to a forked snout, and a
// cord runs up its back on pegs. It covers two tiles, facing up the x axis.
function worm(k) {
    const T=k.tall, spine=[[9.5,1.6,6.1],[9.4,4.6,5.7],[10.2,7.6,5.5],[12.2,10.3,5.3],[15.4,12.4,5],[19.2,13.5,4.6],[23,13.7,4.1],[26.6,13.2,3.5]];
    const rings=[];
    for (let i=0;i<spine.length-1;i++) for (const [t,s] of [[0,.86],[.28,1.06],[.72,1.06]]) rings.push([...spine[i].map((v,j)=>mix(v,spine[i+1][j],t)*(j===2 ? s : 1))]);
    limb(k,rings.map(([x,z,r])=>[x,12,z,r]),11,(b,j)=>b%3===2 || b%3===0 && b===0 ? 'crease' : 'worm',{ends:[false,true]});
    // Its foot is torn into short roots.
    for (let i=0;i<14;i++) {
        const a=i*TAU/14, p=(r,t,z)=>[9.5+r*Math.cos(t),12+r*Math.sin(t),z], far=i%2 ? 8.9 : 7.6;
        panel(k,[p(5.7,a-.24,2.04),p(Math.min(far,9.3/Math.max(.01,-Math.cos(a))),a,2.04),p(5.7,a+.24,2.04)],'worm',true);
        panel(k,[p(5.5,a-.24,4),p(5.9,a-.24,2.05),p(Math.min(far,9.3/Math.max(.01,-Math.cos(a))),a,2.05)],'worm');
        panel(k,[p(5.5,a-.24,4),p(Math.min(far,9.3/Math.max(.01,-Math.cos(a))),a,2.05),p(5.9,a+.24,2.05)],'crease');
        panel(k,[p(5.5,a-.24,4),p(5.9,a+.24,2.05),p(5.5,a+.24,4)],'worm');
    }
    growth(k,[[13-3.3/T,.6],[13-2.4/T,2.6],[13,3.7],[13+2.2/T,3],[13+3.5/T,.6]],14,'head',{at:[29,12]});
    limb(k,[[31.4,12,12.6,2.4],[33.4,12,12.3,2],[34.6,12,12.1,2.1]],10,'snout');
    for (const s of [-1,1]) limb(k,[[34,12+s*.9,12.2,1.2],[36.4,12+s*1.9,12.2,1.1],[38.8,12+s*2.1,11.9,.9],[41,12+s*1.7,11.4,.25]],8,'snout');
    ball(k,[34.6,12,12.1],1.1,'mouth',{sides:8,rows:5});
    const cord=[[1.4,1.8],[1.5,6],[2.6,10.5],[5.4,14.8],[9.6,17.9],[14.6,19.3],[19.6,19.3],[24,18],[27.6,15.9],[29.4,14.6]];
    limb(k,cord.map(([x,z],i)=>[x,12,z,i>7 ? .55 : .7]),6,b=>b<2 ? 'stem' : b<5 ? 'cord' : b<7 ? 'glint' : 'cord');
    for (const [x,z,X,Z] of [[5.2,6.4,2,8.4],[7.4,11,4.4,13.3],[11.6,14.4,9.4,17.3],[17.4,16,16.8,19],[23.2,15.6,23,17.9]])
        limb(k,[[mix(x,X,-.4),12,mix(z,Z,-.4),1.7],[mix(x,X,.35),12,mix(z,Z,.35),1.35],[X,12,Z,1.1]],8,'peg');
}

// A pocked grey ball on a cream stem. The tall one passes through the ceiling.
function goblet(k,{tall}) {
    const rows=tall ? [[1.6,7],[2.3,7.2],[3.8,6.6],[5.6,5.4],[7.8,3.9],[10.6,2.6],[14,1.8],[19,1.4],[23,1.6],[25,2.8]] : [[1.6,4.4],[2.2,4.6],[3.2,4.1],[4.4,3.1],[6,2],[8,1.3],[10,1.2],[11.4,1.9]];
    const fine=rows.flatMap((r,i)=>i && i<(tall ? 6 : 5) ? [[mix(rows[i-1][0],r[0],.5),mix(rows[i-1][1],r[1],.5)*1.07],r] : [r]);
    growth(k,fine,14,(b,j)=>fine[b][0]>(tall ? 13 : 7.5) ? 'neck' : 'cream',{ends:[false,true]});
    // The ball is turned so that its hollow faces up and to one side.
    const r=tall ? 11.7 : 7.4, z=tall ? 31.4 : 15.2, rings=[], way=[.45,-.35,.82], n=Math.hypot(...way), w=way.map(v=>v/n);
    const s=[w[1],-w[0],0].map(v=>v/Math.hypot(w[0],w[1])), u=[w[1]*s[2]-w[2]*s[1],w[2]*s[0]-w[0]*s[2],w[0]*s[1]-w[1]*s[0]];
    const rnd=random(33), put=(q,h,a)=>[12+q*(Math.cos(a)*s[0]+Math.sin(a)*u[0])+h*w[0],12+q*(Math.cos(a)*s[1]+Math.sin(a)*u[1])+h*w[1],z+(q*Math.sin(a)*u[2]+q*Math.cos(a)*s[2]+h*w[2])/k.tall];
    for (let i=0;i<=9;i++) {
        const t=(i/9*.88-.5)*Math.PI;
        rings.push(circle(16,a=>put(r*Math.cos(t)*(1-.018*rnd()),r*Math.sin(t)*(1-.018*rnd()),a)));
    }
    const edge=r*Math.cos(.38*Math.PI);
    rings.push(circle(16,a=>put(edge*.86,r*.86,a)),circle(16,a=>put(edge*.4,r*.72,a)));
    skin(k,rings,(b,j)=>b>8 || j<0 ? 'hollow' : 'moon',{ends:[false,true]});
}

// A bullet-shaped pod with lit windows on a scalloped foot.
function pod(k) {
    growth(k,[[1.6,9.4],[2.4,9.6],[3.6,9],[4.6,8.4]],20,'foot',{lobes:(a,i)=>1+(i<2 ? .05*Math.cos(10*a) : 0),ends:[false,false]});
    growth(k,[[4.4,8.4],[5,9.6],[6,11],[8.5,11.6],[13,11.6],[15,11],[16.8,9.2],[18.2,6.6],[19.1,3.6],[19.5,.5]],16,b=>b>4 ? 'gilt' : 'pod',{ends:[false,true]});
    for (let i=0;i<8;i++) {
        const a=(i+.5)*TAU/8, c=Math.cos(a), s=Math.sin(a), put=(r,h,o)=>circle(9,t=>[12+(r+o)*c-s*h[0]*Math.cos(t),12+(r+o)*s+c*h[0]*Math.cos(t),9.9+h[1]*Math.sin(t)]);
        skin(k,[put(10.9,[2.5,4.3],0),put(11.5,[2.4,4.2],.28),put(11.5,[1.75,3.6],.3)],'rim',{ends:[false,false]});
        lamp(k,()=>skin(k,[put(11.5,[1.75,3.6],.2),put(11.5,[1.2,2.9],.32)],'lamp',{ends:[false,true]}));
        const b=i*TAU/8;
        ball(k,[12+8.5*Math.cos(b),12+8.5*Math.sin(b),4],1.15,'hollow',{sides:6,rows:3});
    }
}

// Speckled eggs in a cup of thick green lobes.
function cup(k,{big}) {
    const s=big ? 1 : .84, h=z=>big ? z : z*.93;
    growth(k,[[7,8.2*s],[10,8.9*s],[13,8.2*s],[15.8,6.3*s],[18,3.8*s],[19.3,1.6*s],[19.7,.3]].map(([z,r])=>[h(z),r]),20,'egg',{ends:[false,true]});
    growth(k,[[0,4],[1.4,4.6],[2.4,5.6],[4,8.4],[6.4,10.4],[8.8,10.7],[10.8,10],[11.4,8.6]].map(([z,r])=>[h(z),r*s]),24,'cup',{lobes:(a,i)=>1+(i>2 ? .07 : 0)*Math.abs(Math.sin(2.5*a+.4))+(i>5 ? .03*Math.sin(5*a) : 0),ends:[true,false]});
    for (let i=0;i<5;i++) {
        // Each lobe folds over the edge at its own height.
        const a=(i+.35)*TAU/5, r=9.2*s;
        k.within(([x,y,z])=>[12+Math.cos(a)*(r+x)-Math.sin(a)*y,12+Math.sin(a)*(r+x)+Math.cos(a)*y,h(9.6+(i%2)*1.1)+z],()=>
            skin(k,[[-1.9,1.6],[-1,2.7],[.4,3],[1.5,2.3],[2.1,.6]].map(([z,q])=>circle(10,t=>[q*.62*Math.cos(t),q*1.35*Math.sin(t),z])),'cup'));
    }
}
// A tall barrel of the same egg that comes through the ceiling.
function barrel(k) {
    const rows=[[1.6,8.4],[4,10],[8,11.2],[12,11.4],[16,10.6],[20,8.9],[22.6,6.6],[24.2,3.8],[25,.6]];
    growth(k,rows,24,'egg',{lobes:(a,i)=>1+.012*Math.sin(5*a+i)});
    net(k,rows,[4,19],{around:9,levels:6,width:.35,height:.3,ink:'seam',seed:15,skip:.45});
    for (let i=0;i<9;i++) {
        const a=i*TAU/9, r=9.3;
        ball(k,[12+r*Math.cos(a),12+r*Math.sin(a),2.9],2.5,'cup',{sides:9,rows:6,h:2.4+(i%3)*.5});
    }
}
function bell(k) {
    growth(k,[[1.6,10.6],[2.3,11.4],[3.2,11.4],[4.4,10.2],[6.4,8.3],[9.4,6.8],[13,5.9],[17,5.6],[19.99,5.7]],22,(b,j)=>j<0 ? 'cut' : 'cup',{lobes:(a,i)=>i>7 ? 1 : 1+.02*Math.sin(4*a+i),ends:[false,true]});
}
// Glossy knobs: a low foot, or a ball on a waisted stem.
function knob(k,{size}) {
    const foot=[[1.6,7.4],[2.2,7.9],[2.9,7.6],[3.7,6]], lobes=a=>1+.035*Math.cos(3*a);
    if (!size) return growth(k,[...foot,[4.8,4.4],[6.2,3.6],[7.4,2.4],[8.1,.4]],20,'gloss',{lobes});
    const [r,z,h]=size===2 ? [8.4,14.5,5.2] : [7.2,13.2,4.6];
    growth(k,[...foot,[5,3.9],[6.4,2.9],[z-h+.8,2.6]],20,'gloss',{lobes,ends:[false,false]});
    ball(k,[12,12,z],r,'gloss',{sides:20,rows:11,h:h*k.tall});
}

// The great dome, five tiles across. Its edge stays inside the 21 tiles that
// carry it, so it is a little flat toward the corners.
function dome(k) {
    const rows=[[1.6,55.5],[2.6,57.6],[4.4,58.4],[6.6,57],[9,53],[11.4,46.5],[13.6,37.5],[15.4,26.5],[16.6,14.5],[17.1,.6]];
    const hold=(a,r)=>Math.min(r,35.9/Math.min(Math.abs(Math.cos(a)),Math.abs(Math.sin(a)))), n=48;
    const at=(a,z,r)=>[60+hold(a,r)*Math.cos(a),60+hold(a,r)*Math.sin(a),z];
    skin(k,rows.map(([z,r])=>circle(n,a=>at(a,z,r))),b=>b<2 ? 'edge' : 'dome',{ends:[false,true]});
    // Swollen orange channels between the green plates.
    const rnd=random(4), rings=[[4.6,14],[8.6,14],[11.8,11],[14.4,8],[16.2,5]].map(([z,m],l)=>Array.from({length:m},(_,i)=>{
        const a=(i+(l%2)/2+(rnd()-.5)*.5)*TAU/m;
        return {a,z:z+(rnd()-.5)*.9};
    }));
    const lift=[.55,.72,.8,.9,.97], spot=(a,z)=>at(a,z,radius(rows,z));
    const run=(p,q,l)=>{
        let turn=q.a-p.a;
        turn-=Math.round(turn/TAU)*TAU;
        const ts=[0,.2,.4,.6,.8,1], w=ts.map(t=>1.5+.7*Math.sin(t*5+p.a*9)), up=mix(lift[l],lift[Math.min(4,l+1)],.5), flat=Math.sqrt(1-up*up);
        rib(k,ts.map(t=>spot(p.a+turn*t,mix(p.z,q.z,t))),ts.map(t=>[Math.cos(p.a+turn*t)*flat,Math.sin(p.a+turn*t)*flat,up]),w,.8,'channel');
    };
    rings.forEach((ring,l)=>ring.forEach((p,i)=>{
        if (rnd()<.75) run(p,ring[(i+1)%ring.length],l);
        if (l<4) run(p,[...rings[l+1]].sort((u,v)=>Math.cos(v.a-p.a)-Math.cos(u.a-p.a))[0],l);
    }));
}

// Pale crusted blocks and a stump.
function crust(k,{form}) {
    const rnd=random(form.length*37), T=k.tall;
    if (form==='stump') {
        const rows=[[1.6,10.6],[2.6,9.8],[4,8.9],[7,8.6],[9.4,8.9],[10.6,8.2],[11,6.6]], lobes=(a,i)=>1+(i<3 ? .09 : .03)*Math.cos(9*a)+.02*Math.sin(4*a);
        growth(k,rows,27,'crust',{lobes});
        growth(k,[[11,3.4],[11.1,2.2],[11.06,.2]].map(([z,r])=>[z,r,-2,-2]),12,b=>b ? 'hollow' : 'seam',{lobes:a=>1+.35*Math.cos(2*a+.8),ends:[false,false]});
        return net(k,rows,[3.4,10.4],{around:5,levels:2,ink:'seam',width:.3,height:.25,skip:.3,seed:3,lobes:a=>lobes(a,4)});
    }
    const high=form==='high' ? 13.6 : 9.6, square=(a,r)=>r*Math.min(1.28,1/Math.max(Math.abs(Math.cos(a)),Math.abs(Math.sin(a))));
    const rows=[[1.6,10.8],[3,11.3],[5,11.4],[high-1.4,11.2],[high-.5,10.6],[high,9.4]], at=(a,z)=>{ const r=square(a,radius(rows,z)); return [12+r*Math.cos(a),12+r*Math.sin(a),z]; };
    skin(k,rows.map(([z])=>circle(20,a=>at(a+TAU/40,z))),'crust',{ends:[false,true]});
    // Shallow seams wander over the top and down the sides.
    for (let i=0;i<5;i++) {
        const a=(i+rnd()*.6)*TAU/5, side=[high-.7,mix(high,2,.4),mix(high,2,.8)].map((z,j)=>{ const b=a+(rnd()-.5)*.3*j; return {p:at(b,z),o:[Math.cos(b),Math.sin(b),0]}; });
        rib(k,side.map(q=>q.p),side.map(q=>q.o),[.3,.4,.05],[.22,.25,.02],'seam');
        const top=[.86,.6,.3].map((t,j)=>{ const [x,y]=at(a+(rnd()-.5)*.5*j,high); return [mix(12,x,t),mix(12,y,t),high]; });
        rib(k,top,top.map(()=>[0,0,1]),[.35,.4,.05],[.2,.25,.02],'seam');
    }
    // A fringe of stubby feet.
    for (let i=0;i<8;i++) {
        const a=(i+.5)*TAU/8, [x,y]=at(a,3), o=[Math.cos(a),Math.sin(a)], r=mix(.6,1,rnd());
        limb(k,[[x-o[0]*.7,y-o[1]*.7,4.2,.75*r],[x+o[0]*.2,y+o[1]*.2,2.6,.6*r],[x+o[0]*.6,y+o[1]*.6,2.03,.2]].map(([a,b,c,d])=>[clamp(a,d,24-d),clamp(b,d,24-d),c,d]),4,i%3 ? 'crust' : 'horn',{ends:[false,true]});
    }
}

// A grey tusk on a buttressed base. It bends over on the floor above.
function tusk(k,{high,lumps}) {
    const top=high ? 39 : 35;
    growth(k,[[1.6,7.4],[2.4,6.2],[4,4.9],[6.5,3.6],[9.5,2.6],[13,2.1],[16.4,2],[17.4,3.2],[18.8,3.7],[20.2,3.1],[21.2,2.4]],10,'bone',{lobes:(a,i)=>1+(i<4 ? .16 : i<7 ? .06 : .03)*Math.cos(4*a+.5)});
    limb(k,[[12,12,20.6,2.4],[12,12.3,23,1.95],[12,13.1,26,1.6],[12,14.6,mix(26,top,.4),1.25],[12,17,mix(26,top,.7),.85],[12,20,mix(26,top,.9),.5],[12,22.8,top,.1]],7,'bone',{ends:[false,true]});
    for (let i=0;i<4;i++) {
        const a=(i*90-7)*Math.PI/180, far=lumps ? 11 : 9.6, p=(r,z)=>[12+r*Math.cos(a),12+r*Math.sin(a),z];
        limb(k,[[...p(2,10),1],[...p(4.6,5.4),1.3],[...p(7.6,2.9),1.3],[...p(far-.4,2.2),.5]],5,'bone',{ends:[false,true]});
    }
    if (lumps) for (const [x,y,z,r] of [[20,14,3,1.9],[21.8,11,2.8,1.3],[17,19.6,3,1.7],[4,17,3.2,2],[13.4,20.6,2.9,1.5],[18.4,9,5.4,1.2],[5.4,6.4,2.9,1.5]])
        ball(k,[clamp(x,r,24-r),clamp(y,r,24-r),z],r,'lump',{sides:7,rows:4});
}

// A great eye on a segmented stalk, looking up the x axis.
function eye(k) {
    const rings=[5.2,4.9,4.6,4.5,4.6].flatMap((r,i)=>[[1.6+i*1.65,r*.78],[1.9+i*1.65,r],[2.9+i*1.65,r*.94]]);
    growth(k,rings,10,b=>b%3===2 ? 'joint' : 'stalk');
    const z=14.6;
    ball(k,[12,12,z],7.4,'eye',{sides:13,rows:7,h:8.3});
    k.within(([x,y,h])=>[12+h*k.tall,12+x,z+.3+y/k.tall],()=>{
        skin(k,[[5.6,5.3],[6.2,5.6],[6.6,5.2]].map(([h,r])=>circle(14,a=>[r*Math.cos(a),r*Math.sin(a),h/k.tall])),'rim',{ends:[false,false]});
        skin(k,[[6,5.2],[7.4,4.7],[8.6,3.2],[9.3,.3]].map(([h,r])=>circle(14,a=>[r*Math.cos(a),r*Math.sin(a),h/k.tall])),'iris',{ends:[false,true]});
    });
    for (const s of [-1,1]) for (const [x,y,h,r] of [[1.2,7.4,-2.6,2.5],[2.6,6.6,-3.8,1.9]]) ball(k,[12+x,12+s*y,z+h],r,'lobe',{sides:8,rows:4});
}

// Jointed arms that end in a spike. Each stands in its own tile: where the arm
// starts, and where it bends down.
const arms={
    'x-':[[24,21],[5.4,21]],'y-':[[21,24],[21,5.4]],'x+':[[0,3],[18.6,3]],'y+':[[3,0],[3,18.6]],
    'x-y-':[[24,24],[5.6,5.6]],'x+y+':[[0,0],[18.4,18.4]],'x+y-':[[0,24],[18.4,5.6]],'x-y+':[[24,0],[5.6,18.4]],
};
export function arm(k,{way,low=1}) {
    const [[a,b],[c,d]]=arms[way], n=Math.hypot(c-a,d-b), u=[(c-a)/n,(d-b)/n], p=(t,z,r)=>[a+(c-a)*t,b+(d-b)*t,z,r], q=(o,z,r)=>[c+u[0]*o,d+u[1]*o,z,r];
    limb(k,[p(.06,14.8,1.15),p(.12,15.1,1.5),p(.5,16.2,1.2),p(.82,17.7,1.25),p(.93,18.3,1.6)],10,b=>b<2 ? 'arm' : 'pale',{ends:[true,true]});
    limb(k,[p(.88,18,1.3),p(.96,18.6,1.85),q(.7,17.8,1.75),q(1.6,14.5,1.35),q(2,10,1.05),q(2,5.4,.7),q(1.6,low,.08)],10,b=>b<4 ? 'claw' : 'point');
    // Three dark hooks hold it to whatever it grows from.
    for (const s of [-1,0,1]) limb(k,[p(.14,14.9,.7),[a+(c-a)*.05-u[1]*s*1.6,b+(d-b)*.05+u[0]*s*1.6,13.4-(s ? 0 : 1.4),.6],[a+(c-a)*.03-u[1]*s*2.2,b+(d-b)*.03+u[0]*s*2.2,11.2-(s ? 0 : 1.6),.1]].map(([x,y,z,r])=>[clamp(x,r,24-r),clamp(y,r,24-r),z,r]),6,'hook');
}

const builds={bulb,stand,wishbone,worm,goblet,pod,cup,barrel,bell,knob,dome,crust,tusk,eye,arm,egg};
const surface=finish({shell:'glaze',ridge:'glaze',egg:'plastic',fold:'plastic',moon:'stone',cream:'plastic',neck:'plastic',lamp:'glaze',gilt:'glaze',gloss:'glaze',cup:'leaf',channel:'leather',crust:'stone',seam:'matte',
    bone:'stone',lump:'stone',eye:'glaze',iris:'glaze',lobe:'glaze',stalk:'leaf',arm:'glaze',pale:'glaze',claw:'plastic',point:'plastic',hook:'plastic',cord:'plastic',glint:'plastic',hollow:'matte',mouth:'matte',crease:'leather'});
const kind=(name,placed,build,look,copies,size)=>({name,placed,look,surface,soft:true,copies,build:(k,shape)=>shape?.piece ? piece(k,shape.piece,part=>builds[build](part,shape)) : inside(k,k=>builds[build](k,shape ?? {}),size)});
const one=(tag,shape,extra)=>({cells:{[tag]:corner},at:corner,shape,...extra});
// Tiles that each cut their share from one body.
const parts=(list,shape={})=>Object.entries(list).map(([tag,at])=>one(tag,{...shape,piece:at}));
const spine=(head,foot,yaw)=>{
    const flip=yaw>=180, along=yaw%180 ? [0,1,0] : [1,0,0];
    return {cells:{[flip ? head : foot]:corner,[flip ? foot : head]:along},yaw,at:{0:[0,0,0],90:[24,0,0],180:[48,24,0],270:[0,48,0]}[yaw]};
};
const domeTiles={};
for (const [first,x,y] of [[158,0,1],[155,1,0],[150,2,0],[145,3,0],[140,4,1]]) for (let i=0;i<(x%4 ? 5 : 3);i++) domeTiles[`44F${x===0 ? 158-i : x===1 ? 155-i : first-i}`]=[x,y+i,0];
const flesh={egg:218,cup:145,seam:170,cut:187};

export default [
    kind('Alien shelled bulb',111,'bulb',{shell:125,ridge:22,flesh:218,seam:90},parts({'39F146':[0,0,0],'39F142':[0,0,1],'39F145':[0,1,0],'39F141':[0,1,1],'39F144':[1,0,0],'39F140':[1,0,1],'39F143':[1,1,0],'39F139':[1,1,1]})),
    kind('Alien egg stand',98,'stand',{egg:219,fold:187,leg:117},[
        ...parts({'42F218':[1,0,0],'42F219':[0,1,0],'42F217':[1,1,0]},{legs:'stand'}),...parts({'42F228':[1,0,0],'42F227':[1,1,0]},{legs:'high'})]),
    kind('Alien leg egg',76,'stand',{egg:219,fold:187,leg:117},parts({'42F226':[0,0,1],'42F225':[0,1,1],'42F224':[1,0,1],'42F223':[1,1,1]},{legs:'high'})),
    kind('Alien wishbone trunk',24,'wishbone',{leg:117},parts({'42F230':[0,0,0],'42F229':[0,1,0]})),
    kind('Alien cord worm',26,'worm',{worm:218,crease:90,head:172,snout:219,mouth:64,cord:213,glint:187,stem:145,peg:170},[spine('42F151','42F152',0),spine('42F153','42F154',90),spine('42F148','42F147',180),spine('42F150','42F149',270)],[2,1,1]),
    kind('Alien moon goblet',2,'goblet',{moon:235,hollow:52,cream:19,neck:90},[{cells:{'40F156':[0,0,0],'40F155':[0,0,1]},at:corner,shape:{tall:true}}],[1,1,2]),
    kind('Alien small goblet',2,'goblet',{moon:235,hollow:52,cream:19,neck:90},[one('40F157')]),
    kind('Alien window pod',8,'pod',{pod:171,foot:169,gilt:158,rim:151,lamp:158,hollow:134},[one('39F208'),one('40F208')]),
    kind('Alien cupped egg',26,'cup',flesh,[one('44F135',{}),one('44F179',{big:true})]),
    kind('Alien barrel egg',15,'barrel',flesh,[{cells:{'44F178':[0,0,0],'44F177':[0,0,1]},at:corner}],[1,1,2]),
    kind('Alien bell stump',51,'bell',flesh,[one('44F137')]),
    kind('Alien gloss knob',112,'knob',{gloss:142},[one('44F206',{}),one('44F204',{size:1}),one('44F205',{size:2})]),
    kind('Alien great dome',210,'dome',{dome:142,edge:164,channel:162},parts(domeTiles)),
    kind('Alien crust',44,'crust',{crust:17,seam:121,horn:19,hollow:58},[one('45F180',{form:'stump'}),one('45F181',{form:'low'}),one('45F182',{form:'high'})]),
    kind('Alien tusk',16,'tusk',{bone:25,lump:31},[['147','153',0,1,180],['148','152',0,1,90],['149','151',1,0,90],['150','154',1,0,180]].map(([a,b,high,lumps,yaw])=>({cells:{[`46F${a}`]:[0,0,0],[`46F${b}`]:[0,0,1]},...turned(yaw),shape:{high,lumps}})),[1,1,2]),
    kind('Alien stalked eye',32,'eye',{stalk:154,joint:14,eye:219,rim:191,iris:187,lobe:190},[one('46F158',{},turned(0)),one('46F157',{},turned(90)),one('46F155',{},turned(180)),one('46F156',{},turned(270))]),
    kind('Alien jointed arm',68,'arm',{arm:219,pale:187,claw:19,point:230,hook:41},Object.keys(arms).map((way,i)=>one(`45F${208+i}`,{way,low:2.2}))),
];

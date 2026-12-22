// Office and kitchen machines, fans, floodlights and arcade cabinets.
import {tall} from '../shapes.js';

const mean=points=>[0,1,2].map(i=>points.reduce((n,p)=>n+p[i],0)/points.length);
export const up=v=>v/tall;

// A rounded rectangle about the origin, n steps per corner.
export const oblong=(w,d,r,n=2)=>[[1,1],[-1,1],[-1,-1],[1,-1]].flatMap(([a,b],q)=>Array.from({length:n+1},(_,i)=>{
    const t=(q+i/n)*Math.PI/2;
    return [a*(w-r)+r*Math.cos(t),b*(d-r)+r*Math.sin(t)];
}));
export const circle=(r,n)=>Array.from({length:n},(_,i)=>[r*Math.cos(i*2*Math.PI/n),r*Math.sin(i*2*Math.PI/n)]);

// A box with rounded corners in plan and a beveled top and bottom.
export function soft(k,[x,y,z],[X,Y,Z],r,ink,{e=.4,n=2}={}) {
    const ring=(h,i)=>oblong((X-x)/2-i,(Y-y)/2-i,Math.max(r-i,.05),n).map(([a,b])=>[(x+X)/2+a,(y+Y)/2+b,h]);
    k.loft([ring(z,e),ring(z+up(e),0),ring(Z-up(e),0),ring(Z,e)],ink);
}

// Join closed loops into a frame with a hole. The loops go round its section.
export function rim(k,loops,ink) {
    const pick=typeof ink==='function' ? ink : ()=>ink, n=loops[0].length;
    for (let j=0;j<n;j++) {
        const i=(j+1)%n, inside=mean(loops.flatMap(l=>[l[j],l[i]]));
        for (let b=1;b<loops.length;b++) k.face([loops[b-1][j],loops[b-1][i],loops[b][i],loops[b][j]],inside,pick(b-1));
    }
}

// Draw on a wall or slope. Local x runs right as seen from outside, y runs up
// in cell units and z stands off the surface in height units.
export function on(k,[x,y,z],U,V,draw) {
    const N=[V[1]*U[2]-V[2]*U[1],V[2]*U[0]-V[0]*U[2],V[0]*U[1]-V[1]*U[0]];
    k.within(([a,b,c])=>{
        const p=U.map((u,i)=>a*u+b*V[i]+c*tall*N[i]);
        return [x+p[0],y+p[1],z+up(p[2])];
    },draw);
}
export const right=[0,-1,0], left=[0,1,0], over=[1,0,0], above=[0,0,1];
// The strip between two (y,z) points of a side profile, seen from the front.
export function slope(k,[y,z],[Y,Z],draw) {
    const a=Y-y, b=(Z-z)*tall, n=Math.hypot(a,b);
    on(k,[0,(y+Y)/2,(z+Z)/2],over,[0,a/n,b/n],()=>draw(n/2));
}
// Things to put on such a surface.
export const flat=(k,points,ink,h=.06)=>k.face(points.map(([x,y])=>[x,y,up(h)]),[points[0][0],points[0][1],-1],ink);
export const quad=(k,x,y,X,Y,ink,h)=>flat(k,[[x,y],[X,y],[X,Y],[x,Y]],ink,h);
export const frame=(k,w,h,r,t,d,ink,n=1)=>rim(k,[[0,0],[.15,d],[t,d],[t+.1,0]].map(([i,e])=>oblong(w-i,h-i,Math.max(r-i,.1),n).map(([a,b])=>[a,b,up(e)])),ink);
export function picture(k,w,h,rows,inks,lift=.1) {
    const dy=2*h/rows.length, dx=2*w/rows[0].length;
    rows.forEach((row,i)=>[...row].forEach((c,j)=>quad(k,j*dx-w,h-(i+1)*dy,(j+1)*dx-w,h-i*dy,inks[c],lift)));
}
const button=(k,x,y,r,ink,h=.35,sides=5)=>k.lathe([[r,0],[r*.85,up(h)],[0,up(h)]],ink,{at:[x,y],sides});
// A square key without the hidden underside.
export function key(k,x,y,r,ink,h) {
    const ring=(r,z)=>[[-r,-r],[r,-r],[r,r],[-r,r]].map(([a,b])=>[x+a,y+b,up(z)]);
    k.loft([ring(r,0),ring(r*.85,h)],ink,{caps:false});
    quad(k,x-r*.85,y-r*.85,x+r*.85,y+r*.85,ink,h);
}
function joystick(k,x,y,ink) {
    k.lathe([[.95,0],[.25,.25],[.18,1.1]],134,{at:[x,y],sides:6});
    k.ball([x,y,1.4],[.65,.65,up(.65)],ink,{sides:7,rows:4});
}
// Turn a [radius,forward] profile about a line running to the front.
export const turned=(k,[x,y,z],profile,ink,sides=12)=>k.within(([a,b,c])=>[x+a,y+c*tall,z+up(b)],()=>
    k.lathe(profile.map(([r,f])=>[r,up(f)]),ink,{sides}));
// Tip the front up about a line across the prop, in degrees.
export function tip(k,[y,z],angle,draw) {
    const a=angle*Math.PI/180, c=Math.cos(a), s=Math.sin(a);
    k.within(([u,v,w])=>[u,y+v*c-w*tall*s,z+w*c+up(v*s)],draw);
}

// Extrude a side profile of (y,z) points that may have notches. The edge has
// a raised bead, like the plastic molding round a cabinet side.
function profile(k,line,x,X,ink,edge,bead=.18) {
    const real=line.map(([y,z])=>[y,z*tall]), n=line.length;
    const area=real.reduce((s,[a,b],i)=>{ const [c,d]=real[(i+1)%n]; return s+a*d-b*c; },0);
    const w=Math.sign(area), pick=typeof edge==='function' ? edge : ()=>edge;
    const out=real.map((p,i)=>{
        const q=real[(i+1)%n], l=Math.hypot(q[0]-p[0],q[1]-p[1]);
        return [w*(q[1]-p[1])/l,-w*(q[0]-p[0])/l];
    });
    const ridge=real.map(([y,z],i)=>{
        const a=out[(i+n-1)%n], b=out[i], s=bead/Math.max(.4,1+a[0]*b[0]+a[1]*b[1]);
        return [y+(a[0]+b[0])*s,up(z+(a[1]+b[1])*s)];
    });
    const middle=(x+X)/2;
    for (let i=0;i<n;i++) {
        const j=(i+1)%n, [a,b]=[line[i],line[j]], tint=pick(i);
        const inside=[middle,(a[0]+b[0])/2-out[i][0],(a[1]+b[1])/2-up(out[i][1])];
        if (!bead) { k.face([[x,...a],[X,...a],[X,...b],[x,...b]],inside,tint); continue; }
        k.face([[x,...a],[middle,...ridge[i]],[middle,...ridge[j]],[x,...b]],inside,tint);
        k.face([[X,...a],[middle,...ridge[i]],[middle,...ridge[j]],[X,...b]],inside,tint);
    }
    if (ink===null) return;
    // Clip ears for the two flat sides.
    const turn=(a,b,c)=>w*((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]));
    const rest=line.map((_,i)=>i);
    while (rest.length>2) {
        const i=rest.findIndex((v,i)=>{
            const a=line[rest.at(i-1)], b=line[v], c=line[rest[(i+1)%rest.length]];
            return turn(a,b,c)>1e-9 && !rest.some(j=>{
                const p=line[j];
                return p!==a && p!==b && p!==c && turn(a,b,p)>=0 && turn(b,c,p)>=0 && turn(c,a,p)>=0;
            });
        });
        const ear=[rest.at(i-1),rest[i],rest[(i+1)%rest.length]].map(j=>line[j]);
        k.face(ear.map(p=>[x,...p]),[middle,...ear[0]],ink);
        k.face(ear.map(p=>[X,...p]),[middle,...ear[0]],ink);
        rest.splice(i,1);
    }
}

// The body fills most of the tile, so the trays at each end are short.
const office=k=>k.within(([x,y,z])=>[x*1.15,Math.sign(y)*(Math.min(Math.abs(y),7.4)*1.28+Math.max(Math.abs(y)-7.4,0)*.55),z],()=>copier(k));
function copier(k) {
    for (const x of [-6.4,6.4]) for (const y of [-5.3,5.3])
        k.lathe([[0,0],[1,0],[1,.45],[.75,.55],[.95,5]],b=>b<2 ? 52 : 233,{at:[x,y],sides:5});
    soft(k,[-8.7,-7.4,4.6],[8.7,7.4,7.8],1.8,231);
    k.box([-7.8,-6.7,7.7],[7.8,6.7,8.3],134);
    soft(k,[-8.1,-7.3,8.1],[8.1,7.3,9.9],1.8,230);
    k.box([-7.5,-6.7,9.8],[7.5,6.7,10.2],52);
    soft(k,[-8,-7.2,10.1],[8,7.2,11.2],1.9,230,{e:.6});
    // Trim strips, a grip and hinges on the lid.
    for (const x of [-4.3,4.3]) k.face([[x-.35,-6.2,11.26],[x+.35,-6.2,11.26],[x+.35,6.2,11.26],[x-.35,6.2,11.26]],[x,0,0],232);
    // The lid lifts from the operator's side.
    k.box([7.8,-2.2,10.4],[8.4,2.2,10.75],233);
    for (const y of [-4.5,4.5]) k.box([-8.4,y-.9,9.5],[-7.8,y+.9,10.6],24);
    // The operator stands at +x.
    k.prism([[7.5,7.7],[9.5,7.7],[9.5,8.2],[7.8,9.7]],'y',-5.6,5.6,233);
    const a=1.7, b=1.5*tall, n=Math.hypot(a,b);
    on(k,[8.65,0,8.95],right,[-a/n,0,b/n],()=>{
        k.box([-5.2,-1.25,0],[5.2,1.25,up(.12)],41);
        k.box([-4.8,-.95,0],[-1.2,.95,up(.25)],134);
        k.moving({kind:'screen'},()=>picture(k,1.5,.7,['aab','bcc'],{a:224,b:225,c:7},.35));
        for (let i=0;i<6;i++) key(k,.9+i%3*1.5,i<3 ? .55 : -.55,.42,[230,230,151,230,230,216][i],.45);
    });
    // Paper drawer under the console, vents on the far side.
    on(k,[8.7,0,6.1],right,above,()=>{
        quad(k,-5.8,-1.7,5.8,1.7,41,.06);
        quad(k,-5.65,-1.55,5.65,1.55,232,.12);
        k.box([-1.7,.3,0],[1.7,.95,up(.45)],41);
    });
    on(k,[-8.7,0,6.2],left,above,()=>{ for (let i=0;i<4;i++) quad(k,-4,-1.4+i*.85,4,-1+i*.85,52); });
    // Copies slide out of the front into a dark tray.
    k.box([-5.2,7,6.1],[5.2,7.5,9.2],134);
    on(k,[0,7.35,7.65],over,above,()=>frame(k,5.8,2.9,.9,.6,.5,232));
    for (const z of [7.3,8.4]) k.tube([[-5,7.5,z],[5,7.5,z]],.35,24,5);
    slope(k,[11.6,7.3],[7.2,6.1],n=>{
        k.box([-4.7,-n,up(-.35)],[4.7,n,0],129);
        for (const s of [-1,1]) k.box([s*4.5-.2,-n,0],[s*4.5+.2,n,up(.5)],129);
        k.box([-3.8,-n+.5,0],[3.8,n,up(.3)],230);
        quad(k,-3.4,-n+.9,3.6,n,17,.36);
    });
    // Originals wait in the raised tray behind.
    slope(k,[-6.6,10.7],[-11.4,13.6],n=>{
        k.box([-4.6,-n,up(-.15)],[4.6,n,up(.15)],36);
        k.box([-3.8,-n,up(-.4)],[3.8,n-.8,up(-.15)],230);
        for (const s of [-1,1]) k.box([s*4.3-.2,-n,up(-.8)],[s*4.3+.2,n*.3,up(-.15)],24);
    });
}

// Ovens are wider than refrigerators, and some stand cold with black glass.
const appliance=(k,front)=>{
    const wide=front==='fridge' ? 1.16 : 1.22;
    k.within(([x,y,z])=>[x*wide,y*wide,z],()=>kitchen(k,front));
};
function kitchen(k,front) {
    for (const x of [-7,7]) for (const y of [-7,4]) k.lathe([[0,0],[.9,0],[.7,.6]],134,{at:[x,y],sides:6});
    soft(k,[-8.7,-8.3,.5],[8.7,5.6,17.6],1,b=>b===2 ? 130 : 132,{e:.6,n:1});
    // Compressor and condenser coil on the back.
    k.box([-6.4,-8.75,.9],[6.4,-8.2,4],134);
    k.tube(Array.from({length:12},(_,i)=>[(i>>1&1)^(i&1) ? 6.2 : -6.2,-8.6,5.3+(i>>1)*2]),.17,41,3);
    if (front==='fridge') {
        const face=x=>6.7+1.8*(1-(x/8.5)**2);
        const ring=(z,i)=>[[8.5-i,6],...Array.from({length:9},(_,j)=>{ const x=(8.5-i)*(1-j/4); return [x,face(x)-i]; }),[-8.5+i,6]].map(p=>[...p,z]);
        k.box([-8.2,5.4,1.5],[8.2,6.1,17.2],134);
        k.loft([ring(1.3,.35),ring(1.6,0),ring(17.2,0),ring(17.5,.35)],(b,j)=>j===1 || j===0 ? 223 : 230);
        k.box([-7.6,5.4,.5],[7.6,6.3,1.1],240);
        // Hinge pins at the right, a chunky cranked handle at the left.
        for (const z of [.8,17.3]) k.lathe([[0,z],[.6,z],[.6,z+.45],[0,z+.45]],234,{at:[7.8,6.4],sides:8});
        const x=-5.6, y=face(x);
        k.tube([[x,y-.3,11.6],[x,y+1.1,11.5],[x+.1,y+1.5,11],[x+.1,y+1.5,8.6],[x,y+1.1,8.1],[x,y-.3,8]],[.62,.62,.6,.55,.55,.55],235,8);
        for (const z of [8,11.6]) k.box([x-.9,y-.5,z-.55],[x+.9,y+.25,z+.55],234,.2);
        k.box([3.6,face(4.6)-.3,15.4],[6,face(4.6)+.2,15.9],234);
        return;
    }
    k.box([-8.3,5.4,.9],[8.3,6,17.2],134);
    for (const [z,h] of [[12.5,7.2],[4.5,5.2]]) {
        on(k,[-1.9,6,z],over,above,()=>{
            k.box([-6.1,-h,0],[6.1,h,up(.5)],41);
            frame(k,6.3,h+.1,1.7,1.7,1.5,230,2);
            frame(k,4.7,h-1.5,.5,.35,1,234);
            if (front==='cold') quad(k,-4.4,1.8-h,4.4,h-1.8,244,.6);
            else k.moving({kind:'lamp'},()=>{
                quad(k,-4.4,1.8-h,4.4,h-1.8,165,.6);
                for (const s of [-1,1]) for (const i of [0,.55]) {
                    const y=s*(h-2.5-i);
                    quad(k,-3.7,y-.1,3.7,y+.1,162,.72);
                }
            });
            k.box([-4.3,-.1,up(.75)],[4.3,.1,up(.9)],236);
            // Pull bar along the bottom of the door.
            const y=.75-h;
            k.tube([[-3.9,y,up(1.3)],[-3.9,y,up(2.4)],[3.9,y,up(2.4)],[3.9,y,up(1.3)]],.36,235,5);
        });
        on(k,[6.5,6,z],over,above,()=>{
            const n=h===7.2 ? 2 : 1, H=n===2 ? 4.4 : 3.1;
            k.box([-1.45,-H,0],[1.45,H,up(.8)],231);
            k.box([-.95,H-1.7,up(.8)],[.95,H-.7,up(.95)],134);
            for (const [i,ink] of [216,150,10].entries()) quad(k,i*.6-.8,H-1.5,i*.6-.4,H-.9,ink,1.02);
            for (let i=0;i<n;i++) {
                k.lathe([[.85,up(.8)],[.75,up(1.5)],[0,up(1.5)]],41,{at:[0,H-3.2-i*2.6],sides:7});
                quad(k,-.1,H-3.2-i*2.6,.1,H-2.55-i*2.6,230,1.57);
            }
        });
    }
}

// The gray model has a broader head and base on the same pole.
const pedestal=(k,shape)=>{
    if (shape!=='broad') return fan(k);
    k.within(([x,y,z])=>[x*1.3,y*1.3,z>9.5 ? 13.2+(z-14)*1.27 : z*.79],()=>fan(k));
};
function fan(k) {
    for (let i=0;i<5;i++) k.at([0,0],i*72+18,()=>{
        k.tube([[.4,0,1.7],[3.2,0,1.6],[5.2,0,1.15],[5.9,0,.6]],[.55,.47,.4,.36],'metal',4);
        k.box([5.4,-.35,0],[6.4,.35,.65],134);
    });
    k.lathe([[1.1,1.1],[1.1,1.9],[.6,2.3],[.48,2.5],[.48,7.2],[.75,7.3],[.75,8],[.33,8.1],[.33,12.5]],b=>b===5 || b===4 ? 41 : 'metal',{sides:7});
    // The pole ends in a clamp behind the guard, below the motor.
    k.box([-.6,-.8,12],[.6,.6,13.3],134);
    tip(k,[0,14],9,()=>{
        turned(k,[0,0,0],[[0,-2.7],[1,-2.6],[1.1,-1.5],[1.55,-1.4],[1.6,1.2],[1.1,1.5]],b=>b<2 ? 'metal' : 134,10);
        const hoop=[[5.65,1.7],[5.75,2.6],[5.6,3.4],[5.1,3.4],[5.1,1.7],[5.65,1.7]];
        rim(k,hoop.map(([r,y])=>circle(r,18).map(([a,b])=>[a,y,up(b)])),'metal');
        const spoke=(a,...path)=>k.tube(path.map(([r,y])=>[r*Math.cos(a),y,up(r*Math.sin(a))]),.09,'metal',3);
        for (let i=0;i<12;i++) spoke((i+.5)*Math.PI/6,[5.2,3.3],[3.7,4.3],[1,4.6]);
        for (let i=0;i<8;i++) spoke(i*Math.PI/4,[5.3,1.7],[3.6,1.1],[1.4,.9]);
        const wire=[[3.62,4.3],[3.8,4.4],[3.8,4.22],[3.62,4.3]];
        rim(k,wire.map(([r,y])=>circle(r,12).map(([a,b])=>[a,y,up(b)])),'metal');
        turned(k,[0,0,0],[[1.15,4.45],[1.1,4.8],[0,4.9]],'badge',10);
        turned(k,[0,0,0],[[0,4.4],[1.15,4.45]],'metal',10);
        k.moving({kind:'spin',pivot:[0,2.6,0],axis:[0,1,0],rate:1.6},()=>{
            turned(k,[0,0,0],[[0,1.7],[.95,1.7],[.95,3],[.6,3.6],[0,3.75]],41,8);
            for (let i=0;i<5;i++) {
                const edge=s=>[[.8,.32,.45],[2.2,.42,.65],[3.7,.44,.6],[4.8,.2,.25]].map(([r,w,p])=>{
                    const a=i*Math.PI*.4+s*w+r*.06;
                    return [r*Math.cos(a),2.55+s*p,up(r*Math.sin(a))];
                });
                const [a,b]=[edge(-1),edge(1)];
                for (let j=1;j<4;j++) k.sheet([a[j-1],b[j-1],b[j],a[j]],'blade');
            }
        });
    });
}

function floodlight(k) {
    k.lathe([[0,0],[3.7,0],[3.7,.35],[3.2,.7],[1.8,.9]],132,{sides:12});
    k.lathe([[1.75,.7],[1.85,1.1],[1.85,3.7],[1.6,4],[1.1,4]],b=>b===2 || b===0 ? 101 : 'blue',{sides:8});
    k.lathe([[1.1,3.9],[1.1,11.3],[1.5,11.4],[1.5,11.9],[0,11.9]],b=>b<1 ? 133 : 52,{sides:8});
    k.tube([[-5,0,14.7],[-5,0,12.5],[-4.4,0,11.9],[4.4,0,11.9],[5,0,12.5],[5,0,14.7]],.42,134,5);
    for (const s of [-1,1]) k.within(([x,y,z])=>[s*(4.3+z*tall),y,14.6+up(x)],()=>
        k.lathe([[1.1,0],[1.1,.65],[.8,.85],[0,.85]],134,{sides:6}));
    tip(k,[0,14.6],-8,()=>{
        const ring=([y,w,h,r])=>oblong(w,h,r,2).map(([a,b])=>[a,y,up(b)]);
        k.loft([[-4.5,1.9,1.7,1.2],[-4.1,3,2.7,1.5],[-3,3.9,3.6,1.6],[-1,4.3,4,1.4],[2.4,4.3,4,1.1]].map(ring),230);
        turned(k,[0,0,0],[[0,-5],[1.5,-4.9],[1.8,-4.3]],233,10);
        // Cooling slots across the top.
        for (let i=0;i<4;i++) k.face([[-2.8,-1.1+i*.9],[2.8,-1.1+i*.9],[2.8,-.65+i*.9],[-2.8,-.65+i*.9]].map(p=>[...p,2.52]),[0,0,0],52);
        rim(k,[[2.3,4.4,4.1,1],[2.6,4.7,4.4,1],[4.3,4.8,4.5,1],[4.3,4.1,3.8,.7],[3.2,3.9,3.6,.6]].map(ring),'blue');
        k.box([-4,2.2,up(-3.7)],[4,3.1,up(3.7)],101);
        k.moving({kind:'lamp'},()=>on(k,[0,3.2,0],over,above,()=>flat(k,oblong(3.9,3.6,.6),6,.05)));
        for (let i=-2;i<=2;i++) k.box([-4.1,3.7,up(i*1.35)-.09],[4.1,4.15,up(i*1.35)+.09],'blue');
        for (const x of [-1.35,1.35]) k.box([x-.13,3.75,up(-3.8)],[x+.13,4.1,up(3.8)],101);
        k.moving({kind:'beam'},()=>{
            const [a,b]=[[4.45,3.5],[9.4,4.7]].map(([y,r])=>circle(r,12).map(([u,v])=>[u,y,up(v)]));
            a.forEach((p,i)=>{ const j=(i+1)%12; k.face([p,a[j],b[j],b[i]],[0,7,0],6,true); });
        });
    });
}

const coins=(k,y)=>{
    k.box([-2.1,y-1.7,0],[2.1,y+1.7,up(.3)],240);
    for (const x of [-1,1]) {
        k.box([x-.5,y-.1,up(.3)],[x+.5,y+1,up(.5)],216);
        quad(k,x-.1,y+.15,x+.1,y+.75,134,.55);
        quad(k,x-.5,y-1.2,x+.5,y-.6,134,.36);
    }
};
// Service door and air slots on the back.
const rear=(k,y,w,top)=>on(k,[0,y,0],[-1,0,0],above,()=>{
    k.box([-w,1.5,0],[w,top,up(.2)],240);
    for (let i=0;i<5;i++) quad(k,-w*.6,top-3.6+i*.6,w*.6,top-3.3+i*.6,134,.25);
    k.box([w-1.2,top/2,up(.2)],[w-.6,top/2+1.2,up(.4)],234);
});
const sides=(k,x,draw)=>{ for (const [s,u] of [[1,right],[-1,left]]) on(k,[s*x,0,0],u,above,()=>draw(-s)); };

export function upright(k) {
    const line=[[-7.4,.3],[7,.3],[7,7.7],[8,8.2],[8,9],[4.3,10.4],[3.1,15],[4.9,15.5],[4.9,17.2],[4.2,17.6],[-6.6,17.6],[-7.4,17]];
    for (const s of [-1,1]) profile(k,line,s*7.2,s*8.1,235,234);
    const inner=[[-7,.6],[6.5,.6],[6.5,7.8],[7.6,8.3],[7.6,8.9],[4,10.2],[2.8,14.9],[4.6,15.5],[4.6,17.1],[4,17.3],[-6.5,17.3],[-7,17]];
    profile(k,inner,-7.3,7.3,null,i=>[41,41,234,234,134,240,41,41,226,226,226,240][i],0);
    k.box([-7.6,-7,0],[7.6,6.4,.6],134);
    slope(k,inner[1],inner[2],n=>{
        picture(k,6,n-.8,['gkggkg','kgkkgk','ggkkgg'],{g:159,k:119},.06);
        for (const x of [-2.9,2.9]) for (const [y,r,ink,h] of [[0,1.9,117,.1],[1.3,1.1,191,.14]])
            flat(k,circle(r,10).map(([a,b])=>[x+a*1.1,y+.4+b*(ink===117 ? 2.4 : 1.3)]),ink,h);
        frame(k,7,n-.1,.6,.9,.35,232);
        coins(k,-3.1);
    });
    slope(k,inner[4],inner[5],n=>{
        k.box([-7,-n+.15,0],[7,n-.2,up(.12)],134);
        joystick(k,-4.9,-.1,191);
        for (let i=0;i<8;i++) button(k,-1.9+(i>>1)*2.2,i%2 ? .75 : -.75,.55,[158,230][(i>>1)%2],.45);
    });
    slope(k,inner[5],inner[6],n=>{
        k.box([-6.4,-n+.4,0],[6.4,n-.3,up(.2)],134);
        frame(k,6.6,n-.2,1.2,.9,.7,216,2);
        k.moving({kind:'screen'},()=>picture(k,5.6,n-1.15,['ssswss','stssgs','pptsgg','pmttmg','mmbmmb'],{s:8,w:223,t:224,g:225,p:192,m:93,b:114},.3));
    });
    slope(k,inner[7],inner[8],n=>k.moving({kind:'lamp'},()=>picture(k,7,n-.15,['rrrrrrr','ryoyoyr'],{r:216,y:158,o:214},.1)));
    sides(k,8.1,f=>{
        // A dark kick panel, speaker louvers and a carrying grip.
        const [a,b]=[-6.4*f,5.8*f].sort((a,b)=>a-b);
        k.box([a,1.4,0],[b,11.4,up(.2)],52);
        k.box([a+.5,1.9,up(.2)],[b-.5,10.9,up(.28)],135);
        const [c,d]=[-5.4*f,1.4*f].sort((a,b)=>a-b);
        k.box([c,20.6,0],[d,25.8,up(.2)],236);
        for (let i=0;i<5;i++) quad(k,c+.6,21.2+i*.9,d-.6,21.65+i*.9,134,.26);
    });
    rear(k,-7.05,6.2,25);
}

export function deck(k) {
    const line=[[-6.2,.3],[5.4,.3],[5.4,8.3],[6.2,8.7],[6.2,9.3],[2.4,10.7],[1.2,15],[6,15.7],[6.5,16.1],[6.5,17],[5.8,17.6],[-5.6,17.6],[-6.2,17.2]];
    for (const s of [-1,1]) profile(k,line,s*10.4,s*11.4,110,9);
    const inner=[[-5.9,.5],[5,.5],[5,8.4],[5.8,8.8],[5.8,9.2],[2.1,10.6],[.9,14.9],[5.8,15.7],[6.3,16.1],[6.3,16.9],[5.7,17.4],[-5.5,17.4],[-5.9,17.1]];
    profile(k,inner,-10.5,10.5,null,i=>[41,41,9,9,226,41,9,9,9,8,8,8,102][i],0);
    k.box([-10.7,-5.8,0],[10.7,4.8,.6],134);
    slope(k,inner[1],inner[2],n=>{
        // Speaker cloth behind a diamond mesh.
        const w=9.4, h=n-.6;
        quad(k,-w,-h,w,h,135,.06);
        const line=(d,s,lift,ink)=>{
            const from=Math.max(-w,d-h), to=Math.min(w,d+h), t=.17;
            if (to-from<.5) return;
            flat(k,[[from,s*(from-d)-t],[to,s*(to-d)-t],[to,s*(to-d)+t],[from,s*(from-d)+t]],ink,lift);
        };
        for (let d=-14;d<=14;d+=2) { line(d,1,.12,39); line(d,-1,.18,27); }
        frame(k,w+.8,n-.05,.7,1,.45,234);
    });
    slope(k,inner[4],inner[5],n=>{
        k.box([-10.3,-n+.2,0],[10.3,n-.2,up(.12)],227);
        joystick(k,-8.6,-.1,216);
        const pad=(x,inks)=>{
            quad(k,x-1.75,-1.3,x+1.75,1.3,134,.2);
            for (let i=0;i<6;i++) key(k,x+(i%3-1)*1.1,(i>2 ? .58 : -.58),.44,inks[i%2],.5);
        };
        pad(-4.9,[190,187]); pad(-.6,[158,240]); pad(3.7,[187,102]);
        for (let i=0;i<4;i++) button(k,7+i%2*2,i>1 ? .85 : -.85,.7,[216,214][i%2],.45);
    });
    slope(k,inner[5],inner[6],n=>{
        const show=(x,w,rows,inks,edge)=>k.within(([a,b,c])=>[a+x,b,c],()=>{
            quad(k,-w,-n+.3,w,n-.3,134,.2);
            k.moving({kind:'screen'},()=>picture(k,w-.7,n-1,rows,inks,.32));
            frame(k,w,n-.25,.6,.8,.6,edge);
        });
        show(-5.1,5,['kokrkp','kpkokr','kokpko','krkykr'],{k:134,o:213,p:187,r:216,y:158},240);
        show(5.1,5,['ttgttd','tgddgt','gdttdg','tgtrgd','dtggtt'],{t:226,g:151,d:154,r:216},93);
    });
    slope(k,inner[8],inner[9],n=>k.moving({kind:'lamp'},()=>quad(k,-10.2,-n+.1,10.2,n-.1,6,.1)));
    sides(k,11.4,f=>[216,158,150,199].forEach((ink,i)=>{
        const [a,b]=[-3.6*f,2.8*f].sort((a,b)=>a-b);
        quad(k,a,25.6-i*.75,b,26.1-i*.75,ink,.08);
    }));
    rear(k,-5.95,8.6,25);
}

export function hooded(k) {
    const line=[[-7.6,.2],[7,.2],[7.2,7.4],[6.4,8.4],[2.4,9.9],[1.2,10.8],[1.2,13.3],[3.4,14],[4,14.6],[4,16.3],[3.4,17],[-6.8,17],[-7.6,16.3]];
    for (const s of [-1,1]) profile(k,line,s*5.9,s*7.1,99,98,.25);
    // Between the sides: a sloped deck, a recessed tube and a rolled hood.
    const inner=[[-7.2,.4],[6.2,.4],[6.4,7.3],[5.7,8.1],[1.7,9.5],[.3,9.9],[-1.6,14.2],[1.5,14.4],[3.3,14.6],[3.3,15.9],[2.6,16.5],[-6.8,16.5],[-7.2,16.2]];
    profile(k,inner,-6,6,null,i=>[41,41,99,98,101,134,134,134,98,103,117,117,101][i],0);
    k.box([-6.3,-7.2,0],[6.3,6,.5],134);
    slope(k,inner[1],inner[2],n=>{
        picture(k,4.5,n-1,['bobbob','bryyrb','boryob','brorrb','rrbbrr'],{b:101,o:249,y:158,r:216},.06);
        frame(k,5.7,n-.2,.8,1.1,.4,98);
        coins(k,-3.2);
    });
    slope(k,inner[3],inner[4],n=>{
        k.box([-5.8,-n+.2,0],[5.8,n-.1,up(.14)],102);
        joystick(k,-3.5,0,216);
        for (let i=0;i<6;i++) button(k,.1+(i>>1)*2,i%2 ? 1 : -1,.68,[6,216,158][i>>1],.45);
    });
    slope(k,inner[5],inner[6],n=>{
        k.box([-5.8,-n+.2,0],[5.8,n-.2,up(.2)],134);
        frame(k,5.8,n-.1,1.3,1,.8,234);
        k.moving({kind:'screen'},()=>picture(k,4.8,n-1,['kkwkkk','kckkrk','kkkykk','gkkkkg','ggkggg'],{k:204,w:6,c:7,r:216,y:158,g:151},.3));
    });
    // Rolled hood front with the lit name plate, between two padded bars.
    const arc=Array.from({length:6},(_,i)=>{ const t=(i/5-.5)*Math.PI; return [2.7+1.8*Math.cos(t),15.6+up(2.2*Math.sin(t))]; });
    k.prism([[1.2,15.6-up(2.2)],...arc,[1.2,15.6+up(2.2)]],'x',-5.9,5.9,233);
    k.moving({kind:'lamp'},()=>slope(k,[4.42,15.18],[4.42,16.02],n=>picture(k,5,n,['oooyooo','yoyoyoy'],{o:214,y:158},.12)));
    for (const [y,z] of [[2.5,16.9],[-6.6,16.8]]) k.tube([[-7.35,y,z],[7.35,y,z]],.95,100,7);
    on(k,[0,-2,16.5],over,[0,-1,0],()=>{
        picture(k,5.7,4,['bnbnnb','nkbkkn','nbnnbn'],{b:117,n:179,k:135},.08);
    });
    sides(k,7.1,f=>{
        const disc=(x,y,r,ink,lift)=>flat(k,circle(r,8).map(([a,b])=>[f*x+a,y+b*1.15]),ink,lift);
        disc(-3.9,21.4,2.3,249,.05); disc(-3.9,21.4,1.9,158,.1);
        for (const x of [-4.6,-3.2]) quad(k,f*x-.25,21.7,f*x+.25,22.6,134,.15);
        quad(k,f*-3.9-.8,20.2,f*-3.9+.8,20.55,216,.15);
        // Two lines of blocky lettering.
        for (const [y,widths] of [[13.2,[1.5,1.1,1.5,1.3,1.1]],[10.1,[1.2,1.6,1.1,1.5]]]) {
            let u=-widths.reduce((a,b)=>a+b+.45,-.45)/2;
            for (const w of widths) {
                const t=w>1.2 ? .35 : 0;
                flat(k,[[u-.1,y],[u+w,y+t],[u+w-t,y+2.3],[u+.1,y+2.3-t]],249,.06);
                u+=w+.45;
            }
        }
        disc(2.4,5,1.9,151,.05); disc(2.4,5,1.3,150,.1);
    });
    rear(k,-7.25,5.2,24);
}

const arcade=(k,shape)=>({upright,deck,hooded:()=>k.within(p=>p.map(v=>v*.95),()=>hooded(k))})[shape](k);
const cream={metal:20,blade:173,badge:165}, gray={metal:232,blade:173,badge:165};
const blue={blue:100};

export default [
    {name:'Photocopier',build:office,tags:{
        '01F151':{at:[11.3,11.8],yaw:0}, '04F82':{at:[11,12],yaw:0,scale:0.75}, '06F7':{at:[11.3,10.8],yaw:0,scale:0.85},
        '06F8':{at:[11.5,11.5],yaw:315,scale:0.87}, '06F9':{at:[10,12],yaw:0,scale:0.85}, '06F10':{at:[12.4,11.7],yaw:45,scale:0.9},
        '08F167':{at:[11.3,11.8],yaw:0}, '11F63':{at:[11.3,11.8],yaw:0},
    }},
    {name:'Kitchen',build:appliance,tags:{
        '01F183':{at:[10.2,11.4],yaw:0,shape:'fridge'}, '02F78':{at:[10.2,10.4],yaw:0,shape:'fridge'}, '04F151':{at:[11.7,12.3],yaw:270,shape:'fridge'},
        '23F128':{at:[11.3,12.5],yaw:0,shape:'fridge'}, '26F87':{at:[11.4,12.6],yaw:0,shape:'fridge'}, '27F87':{at:[10.4,11.6],yaw:0,shape:'fridge'},
        '50F63':{at:[12.5,12.1],yaw:270,shape:'fridge'},
        '01F184':{at:[11,10.8],yaw:0,shape:'oven'}, '01F185':{at:[10.7,13.3],yaw:270,shape:'cold'}, '02F79':{at:[10.7,13.3],yaw:270,shape:'cold'},
        '03F190':{at:[11,10.8],yaw:0,shape:'oven'}, '23F129':{at:[12.1,11.9],yaw:0,shape:'oven'}, '26F88':{at:[11,10.8],yaw:0,shape:'oven'},
        '26F89':{at:[10.7,13.3],yaw:270,shape:'cold'}, '27F88':{at:[10.7,13.3],yaw:270,shape:'cold'}, '50F66':{at:[10.7,13.3],yaw:270,shape:'cold'},
    }},
    {name:'Pedestal fan',build:pedestal,tags:{
        '03F234':{at:[11.5,13.5],yaw:330,look:cream}, '03F235':{at:[13.5,11.5],yaw:0,look:cream}, '03F236':{at:[13.5,13.5],yaw:270,look:cream},
        '03F237':{at:[12,13],yaw:225,look:cream}, '06F143':{at:[9.5,7.5],yaw:330,look:cream}, '06F144':{at:[11.5,5.5],yaw:0,look:cream},
        '06F145':{at:[11.5,7.5],yaw:270,look:cream}, '06F146':{at:[10,7],yaw:225,look:cream}, '50F223':{at:[8.6,9.9],yaw:330,shape:'broad',look:gray},
        '50F224':{at:[9.5,15.5],yaw:0,shape:'broad',look:gray},
    }},
    // Kept near the middle of the cell so that every beam fits.
    {name:'Floodlight',build:floodlight,tags:{
        '08F206':{at:[11.65,11.15],yaw:90,look:blue}, '08F207':{at:[13.4,11.4],yaw:180,look:blue}, '08F208':{at:[12.65,8.15],yaw:0,look:blue},
        '08F209':{at:[12.15,10.65],yaw:270,look:blue}, '18F238':{at:[11.65,11.15],yaw:90,look:blue}, '18F239':{at:[13.4,11.4],yaw:180,look:blue},
        '18F240':{at:[12.65,8.15],yaw:0,look:blue}, '18F241':{at:[12.15,10.65],yaw:270,look:blue}, '20F45':{at:[10,13.5],yaw:90,look:blue},
        '20F46':{at:[11.15,13.65],yaw:180,look:blue}, '20F47':{at:[10.65,10.15],yaw:0,look:blue}, '20F48':{at:[11.15,13.65],yaw:270,look:blue},
        '32F74':{at:[11.65,11.15],yaw:90,look:blue}, '32F75':{at:[13.4,11.4],yaw:180,look:blue}, '32F76':{at:[12.65,8.15],yaw:0,look:blue},
        '32F77':{at:[12.15,10.65],yaw:270,look:blue}, '50F80':{at:[11.65,11.15],yaw:90,look:blue}, '50F81':{at:[13.4,11.4],yaw:180,look:blue},
        '50F82':{at:[12.65,8.15],yaw:0,look:blue}, '50F83':{at:[12.15,10.65],yaw:270,look:blue},
    }},
    {name:'Arcade',build:arcade,tags:{
        '03F162':{at:[7.6,13.5],yaw:270,shape:'upright'}, '03F163':{at:[12.5,7.6],yaw:0,shape:'upright'}, '11F197':{at:[12.5,7.6],yaw:0,shape:'upright'},
        '33F4':{at:[12.5,7.6],yaw:0,shape:'upright'},
        '03F168':{at:[6.4,12.5],yaw:270,shape:'deck'}, '03F169':{at:[12.5,7.5],yaw:0,shape:'deck'},
        '08F186':{at:[14.5,16.5],yaw:270,shape:'hooded'}, '08F187':{at:[14.5,16.5],yaw:0,shape:'hooded'}, '10F206':{at:[13,15],yaw:270,shape:'hooded'},
        '10F207':{at:[13,15],yaw:0,shape:'hooded'}, '28F166':{at:[14.5,16.5],yaw:270,shape:'hooded'}, '28F167':{at:[14.5,16.5],yaw:0,shape:'hooded'},
    }},
];

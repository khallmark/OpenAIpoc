// Light building blocks for the kitchen and bath props. Small flats hold a
// dozen of these, so each piece draws only the faces that can be seen.
const sub=(a,b)=>a.map((v,i)=>v-b[i]), unit=v=>{ const n=Math.hypot(...v)||1; return v.map(c=>c/n); };
const cross=([a,b,c],[d,e,f])=>[b*f-c*e,c*d-a*f,a*e-b*d];
const middle=points=>[0,1,2].map(i=>points.reduce((n,p)=>n+p[i],0)/points.length);

// Drop the points of a curve that lie within `slack` of a straighter one.
function thin(points,slack) {
    if (points.length<3) return points;
    const a=points[0], b=points.at(-1), line=sub(b,a), size=Math.hypot(...line);
    let far=0, at=0;
    points.forEach((p,i)=>{
        const d=sub(p,a), t=size ? Math.max(0,Math.min(1,d.reduce((s,v,j)=>s+v*line[j],0)/size**2)) : 0;
        const off=Math.hypot(...d.map((v,j)=>v-t*line[j]));
        if (off>far) [far,at]=[off,i];
    });
    return far<=slack ? [a,b] : [...thin(points.slice(0,at+1),slack).slice(0,-1),...thin(points.slice(at),slack)];
}

// Like k.lathe, with exactly the sides asked for.
export function spin(k,profile,ink,{at=[0,0],sides=8,squash=[1,1]}={}) {
    const point=(r,z,j)=>{
        const a=(j+.5)*2*Math.PI/sides;
        return [at[0]+r*squash[0]*Math.cos(a),at[1]+r*squash[1]*Math.sin(a),z];
    };
    const pick=typeof ink==='function' ? ink : ()=>ink;
    for (let i=1;i<profile.length;i++) {
        const [r,z]=profile[i-1], [R,Z]=profile[i], length=Math.hypot(R-r,(Z-z)*k.tall)||1, flat=(r+R)/2*Math.cos(Math.PI/sides);
        for (let j=0;j<sides;j++) k.face([point(r,z,j),point(r,z,j+1),point(R,Z,j+1),point(R,Z,j)],
            point(flat-(Z-z)*k.tall/length*.1,(z+Z)/2+(R-r)/length*.1/k.tall,j+.5),pick(i-1));
    }
}

// Like k.tube, with exactly the sides asked for.
export function rod(k,path,radius,ink,sides=4,caps=true) {
    const real=path.map(([x,y,z])=>[x,y,z*k.tall]);
    let side;
    k.loft(real.map((p,i)=>{
        const way=unit(sub(real[Math.min(i+1,real.length-1)],real[Math.max(i-1,0)]));
        const along=side ? side.reduce((s,v,j)=>s+v*way[j],0) : 0;
        side=unit(side ? side.map((v,j)=>v-along*way[j]) : cross(way,Math.abs(way[2])>.9 ? [1,0,0] : [0,0,1]));
        const up=cross(way,side), r=Array.isArray(radius) ? radius[i] : radius;
        return Array.from({length:sides},(_,j)=>{
            const a=(j+.5)*2*Math.PI/sides;
            const q=p.map((v,n)=>v+r*(Math.cos(a)*side[n]+Math.sin(a)*up[n]));
            return [q[0],q[1],q[2]/k.tall];
        });
    }),ink,{caps});
}

// Draws a finished model from the same curves with fewer sides and points.
export const lean=(k,{round=10,bar=4,slack=.12}={})=>({...k,
    lathe:(profile,ink,{phase,...rest}={})=>spin(k,typeof ink==='function' ? profile : thin(profile.map(([r,z])=>[r,z*k.tall]),slack).map(([r,z])=>[r,z/k.tall]),ink,{...rest,sides:round}),
    tube:(path,radius,ink)=>{
        const each=path.map(([x,y,z],i)=>[x,y,z*k.tall,Array.isArray(radius) ? radius[i] : radius]), kept=thin(each,slack);
        rod(k,kept.map(([x,y,z])=>[x,y,z/k.tall]),kept.map(p=>p[3]),ink,bar);
    },
    box:([x,y,z],[X,Y,Z],ink)=>slab(k,[x,y,z],[X,Y,Z],ink),
    ball:(at,size,ink)=>k.loft([-.97,-.6,0,.6,.97].map(t=>Array.from({length:round},(_,j)=>{
        const a=j*2*Math.PI/round, c=Math.sqrt(1-t*t);
        return [at[0]+size[0]*c*Math.cos(a),at[1]+size[1]*c*Math.sin(a),at[2]+size[2]*t];
    })),ink),
});

export function slab(k,[x,y,z],[X,Y,Z],ink,{under=true}={}) {
    const ring=h=>[[x,y,h],[X,y,h],[X,Y,h],[x,Y,h]];
    k.loft([ring(z),ring(Z)],ink,{caps:under});
    if (!under) k.face(ring(Z),[(x+X)/2,(y+Y)/2,z],ink);
}
export const quad=(k,points,ink,inside)=>k.face(points,inside ?? [0,0,5],ink);
// A flat plate on top of something, given as [x, y] corners.
export const plate=(k,points,z,ink)=>k.face(points.map(([x,y])=>[x,y,z]),[...middle(points.map(p=>[...p,0])).slice(0,2),z-1],ink);
export const polygon=([x,y],r,n)=>Array.from({length:n},(_,i)=>{
    const a=(i+.5)*2*Math.PI/n;
    return [x+r*Math.cos(a),y+r*Math.sin(a)];
});

// A panel that stands out of the front from y to Y, with a chamfered edge.
export function panel(k,[x,z],[X,Z],y,Y,ink,cut=.35) {
    const ring=(i,d)=>[[x+i,d,z+i/k.tall],[X-i,d,z+i/k.tall],[X-i,d,Z-i/k.tall],[x+i,d,Z-i/k.tall]], c=[(x+X)/2,y-9,(z+Z)/2];
    k.loft([ring(0,y),ring(0,Y-cut)],ink,{caps:false});
    const [a,b]=[ring(0,Y-cut),ring(cut,Y)];
    for (let i=0;i<4;i++) k.face([a[i],a[(i+1)%4],b[(i+1)%4],b[i]],c,ink);
    k.face(b,c,ink);
}
// A bar handle on the front at y: a square bar bent out from both ends.
export const grip=(k,[x,z],[X,Z],y,out,r,ink)=>{
    const p=(t,d)=>[x+(X-x)*t,y+d,z+(Z-z)*t];
    rod(k,[p(0,0),p(.1,out),p(.9,out),p(1,0)],r,ink,4,false);
};

// A rounded rectangle in plan: half sizes, a corner radius and steps for each corner.
export const plan=(w,d,corners,[x,y]=[0,0])=>[[1,1],[-1,1],[-1,-1],[1,-1]].flatMap(([a,b],q)=>{
    const [r,steps]=corners[q%corners.length];
    return Array.from({length:steps+1},(_,i)=>{
        const t=(q+i/steps)*Math.PI/2;
        return [x+a*(w-r)+r*Math.cos(t),y+b*(d-r)+r*Math.sin(t)];
    });
});
// Join rings of [points, height, ink] into a skin. `inside` gives a point
// behind each face from the middle of that face.
export function skin(k,rings,inside) {
    for (let i=1;i<rings.length;i++) rings[i][0].forEach((p,j)=>{
        const n=(j+1)%rings[i][0].length, [a,z]=rings[i-1], [b,Z,ink]=rings[i];
        const q=[[...a[j],z],[...a[n],z],[...b[n],Z],[...b[j],Z]];
        k.face(q,inside(middle(q)),ink);
    });
}

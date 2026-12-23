// Pieces shared by the tables. Heights count from the floor.
const cross=(a,b)=>a[0]*b[1]-a[1]*b[0];

// Move every edge of a counterclockwise outline inward, except the joints,
// which stay on the tile border so that the next piece meets them.
function inset(poly, by, joints) {
    const n=poly.length, lines=poly.map((p,i)=>{
        const q=poly[(i+1)%n], d=[q[0]-p[0],q[1]-p[1]], s=Math.hypot(...d), e=joints.includes(i) ? 0 : by;
        return {p:[p[0]-d[1]/s*e,p[1]+d[0]/s*e],d};
    });
    return poly.map((_,i)=>{
        const a=lines[(i+n-1)%n], b=lines[i], c=cross(a.d,b.d);
        if (Math.abs(c)<1e-9) return b.p;
        const t=cross([b.p[0]-a.p[0],b.p[1]-a.p[1]],b.d)/c;
        return [a.p[0]+a.d[0]*t,a.p[1]+a.d[1]*t];
    });
}

// Run a molding of [inset, height] steps round an outline, from the bottom up.
// An outline with a notch must start at the notch, so its flat faces fill in.
export function molding(k, poly, steps, ink, {joints=[],top,bottom}={}) {
    const pick=typeof ink==='function' ? ink : ()=>ink, rings=steps.map(([e])=>inset(poly,e,joints)), n=poly.length;
    for (let s=1;s<steps.length;s++) {
        const [[e,z],[E,Z]]=[steps[s-1],steps[s]], up=(Z-z)*k.tall, size=Math.hypot(up,E-e);
        for (let i=0;i<n;i++) {
            const j=(i+1)%n, [p,q]=[poly[i],poly[j]], side=Math.hypot(q[0]-p[0],q[1]-p[1]);
            if (joints.includes(i) && up===0) continue;
            const ring=[[...rings[s-1][i],z],[...rings[s-1][j],z],[...rings[s][j],Z],[...rings[s][i],Z]];
            const m=[0,1,2].map(a=>ring.reduce((v,r)=>v+r[a]/4,0)), out=joints.includes(i) ? [1,0] : [up/size,(E-e)/size];
            const way=[(q[1]-p[1])/side,-(q[0]-p[0])/side];
            k.face(ring,[m[0]-way[0]*out[0]*.1,m[1]-way[1]*out[0]*.1,m[2]-out[1]*.1],pick(s-1));
        }
    }
    const lid=(s,ink,way)=>ink && k.face(rings[s].map(p=>[...p,steps[s][1]]),[...rings[s][0],steps[s][1]-way],ink);
    lid(steps.length-1,top,1);
    lid(0,bottom,-1);
}

export const rect=([x,y],[X,Y],c=0)=>c ? [[x+c,y],[X-c,y],[X,y+c],[X,Y-c],[X-c,Y],[x+c,Y],[x,Y-c],[x,y+c]] : [[x,y],[X,y],[X,Y],[x,Y]];

// A table top with an eased edge.
export function board(k, a, b, [z,Z], ink, {corner=0,ease=.25,edge=ink}={}) {
    molding(k,rect(a,b,corner),[[ease,z],[0,z+ease/k.tall],[0,Z-ease/k.tall],[ease,Z]],edge,{top:ink,bottom:edge});
}

// A plain block costs 12 triangles, a fifth of an eased box.
export function block(k, [x,y,z], [X,Y,Z], ink, taper=0) {
    const ring=(h,t)=>[[x+t,y+t,h],[X-t,y+t,h],[X-t,Y-t,h],[x+t,Y-t,h]];
    k.loft([ring(z,taper),ring(Z,0)],ink);
}
export const corners=(x,y,draw)=>[[-x,-y],[x,-y],[x,y],[-x,y]].forEach(draw);

// Half an oval in the tile, from the joint at y=-12 round the end and back.
export function oval(half, long, n, square=2) {
    const p=v=>Math.sign(v)*Math.abs(v)**(2/square);
    return Array.from({length:n+1},(_,i)=>{ const a=i*Math.PI/n; return [half*p(Math.cos(a)),-12+long*p(Math.sin(a))]; });
}

// A round top laid in strips, so that the wood grain runs one way across it.
export function disc(k, r, z, n, ink) {
    const at=i=>{ const a=i*2*Math.PI/n; return [r*Math.cos(a),r*Math.sin(a)]; };
    for (let i=0;i<n/4;i++) for (const s of [-1,1]) {
        const [[x,y],[X,Y]]=[at(i),at(i+1)];
        k.face([[-x,s*y,z],[x,s*y,z],[X,s*Y,z],[-X,s*Y,z]],[0,s*(y+Y)/2,z-1],ink);
    }
}

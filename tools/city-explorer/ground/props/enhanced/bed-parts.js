// Shapes shared by the beds. A bed stands around the origin with its head at -y.
export const mirror=draw=>[-1,1].forEach(draw);
export const span=(n,make)=>Array.from({length:n},(_,i)=>make(i/(n-1),i));

// A sharp-edged box, at a quarter of the triangles of a rounded one.
export const plank=(k,[x,y,z],[X,Y,Z],ink)=>k.prism([[x,y],[X,y],[X,Y],[x,Y]],'z',z,Z,ink);

// A straight round bar with open ends, for the many posts and spindles whose
// ends sit inside something else.
export function bar(k,[x,y,z],top,r,ink,sides=6) {
    const ring=h=>Array.from({length:sides},(_,i)=>{ const a=(i+.5)*2*Math.PI/sides; return [x+r*Math.cos(a),y+r*Math.sin(a),h]; });
    k.loft([ring(z),ring(top)],ink,{caps:false});
}
export function knob(k,[x,y,z],r,ink,{sides=8,rows=4}={}) {
    k.loft(span(rows+1,t=>Array.from({length:sides},(_,i)=>{
        const a=i*2*Math.PI/sides, b=(t-.5)*Math.PI;
        return [x+r*Math.cos(b)*Math.cos(a),y+r*Math.cos(b)*Math.sin(a),z+r*Math.sin(b)/k.tall];
    })),ink,{caps:false});
}

// The bow of a head or foot board: a square-cut rail along x.
export const bow=(w,low,high)=>x=>low+(high-low)*Math.sqrt(Math.max(0,1-(x/w)**2));
export function bowed(k,[w,low,high],y,[deep,thick],ink,n=11) {
    const at=t=>[-w*Math.cos(t*Math.PI),low+(high-low)*Math.sin(t*Math.PI)];
    k.loft(span(n,t=>{
        const [x,z]=at(t), a=Math.atan2(w*Math.sin(t*Math.PI),(high-low)*k.tall*Math.cos(t*Math.PI));
        // Across the rail, away from the middle of the bow.
        const [u,v]=[-Math.cos(a)*thick/2,Math.sin(a)*thick/2/k.tall];
        return [[x-u,y-deep/2,z-v],[x-u,y+deep/2,z-v],[x+u,y+deep/2,z+v],[x+u,y-deep/2,z+v]];
    }),ink);
}

// Half the outline of a blanket over a bed, from one hem across to the other.
export const dome=(w,low,high,n=11,[a,b]=[.6,.8])=>span(n,t=>{
    const c=-Math.cos(t*Math.PI);
    return [w*Math.sign(c)*Math.abs(c)**a,low+(high-low)*Math.sin(t*Math.PI)**b];
});
// Bedding laid over a bed. Each row is [y, outline]; `ends` closes both ends.
export function cover(k,rows,ink,ends) {
    const rings=rows.map(([y,line])=>line.map(([x,z])=>[x,y,z]));
    k.loft(rings,ink,{caps:false,open:true});
    if (ends) for (const [ring,s] of [[rings[0],1],[rings.at(-1),-1]]) k.face(ring,[0,ring[0][1]+s*3,1],ends);
}

// Lean what is drawn inside back against the headboard, then move it.
export const lean=(k,[x,y,z],degrees,draw)=>{
    const a=degrees*Math.PI/180;
    k.within(([u,v,w])=>{
        const h=w*k.tall;
        return [x+u,y+v*Math.cos(a)+h*Math.sin(a),z+(h*Math.cos(a)-v*Math.sin(a))/k.tall];
    },draw);
};

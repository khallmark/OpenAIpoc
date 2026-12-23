// Details shared by the enhanced shapes.
export const circle=(n,make)=>Array.from({length:n},(_,i)=>make(i*2*Math.PI/n,i));

// A pressed panel in the y direction: rectangles set in by `inset` at depth y,
// closed by the last one. The first two make its edge.
export function relief(k,[x,z],[X,Z],steps,ink) {
    const ring=([i,y])=>[[x+i,y,z+i/k.tall],[X-i,y,z+i/k.tall],[X-i,y,Z-i/k.tall],[x+i,y,Z-i/k.tall]];
    const middle=[(x+X)/2,-60,(z+Z)/2], rings=steps.map(ring);
    k.loft(rings.slice(0,2),ink,{caps:false});
    for (let i=2;i<rings.length;i++) rings[i].forEach((p,j)=>{
        const n=(j+1)%4;
        k.face([rings[i-1][j],rings[i-1][n],rings[i][n],p],middle,ink);
    });
    k.face(rings.at(-1),middle,ink);
}
// A handle bent from one bar.
export const pull=(k,x,X,y,z,out,r,ink)=>k.tube([[x,y,z],[x,y+out*.7,z],[x+.35,y+out,z],[X-.35,y+out,z],[X,y+out*.7,z],[X,y,z]],r,ink,8);

// A turned pedestal and the ribbed chrome band of a diner table or stool.
export function foot(k,r,h,neck) {
    k.lathe([[0,0],[r,0],[r,.22],[r*.96,.38],[r*.8,.55],[r*.52,.85],[neck*1.9,1.35],[neck*1.25,1.9],[neck,2.6],[neck,h-1.1],
        [neck*1.35,h-1],[neck*1.35,h-.75],[neck*1.05,h-.65],[neck*2.4,h]],234,{sides:28});
}
export const ribs=(r,z,Z,n)=>Array.from({length:n*2+1},(_,i)=>[r-(i%2 ? 0 : .24),z+(Z-z)*i/(n*2)]);

const sub=(a,b)=>a.map((v,i)=>v-b[i]), dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
const unit=v=>{ const n=Math.hypot(...v)||1; return v.map(c=>c/n); };
const cross=([a,b,c],[d,e,f])=>[b*f-c*e,c*d-a*f,a*e-b*d];

// One smooth limb through knots of [x, y, height, radius], where heights are true
// lengths like the rest. The curve is sampled
// finely, then cut into rings at even steps of length and swell, so tight
// bends and sudden bulges get as many rings as they need.
export function limb(k,knots,count,ink,sides=20) {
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

// The row of a table at v, on a smooth curve through its rows. Column 0 is v.
export function smooth(table,v) {
    const n=table.length-1, next=table.findIndex(r=>r[0]>v), i=next<0 ? n : Math.max(1,next);
    const [a,b,c,d]=[i-2,i-1,i,i+1].map(j=>table[Math.max(0,Math.min(n,j))]), t=Math.max(0,Math.min(1,(v-b[0])/(c[0]-b[0])));
    return b.map((x,k)=>x+t/2*(c[k]-a[k]+t*(2*a[k]-5*x+4*c[k]-d[k]+t*(3*x-a[k]-3*c[k]+d[k]))));
}

// The `cells` of an object drawn as a plan: one text for each floor, with the
// sprite numbers of a row side by side and a dot where the maps have none.
export function grid(prefix, ...floors) {
    const cells={};
    floors.forEach((floor,z)=>floor.trim().split('\n').forEach((row,y)=>row.trim().split(/\s+/).forEach((n,x)=>{
        if (n!=='.') (cells[prefix+n]??=[]).push([x,y,z]);
    })));
    return cells;
}

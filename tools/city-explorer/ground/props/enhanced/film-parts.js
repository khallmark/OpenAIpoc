// Light pieces for the film studio sets. Some rooms hold over a hundred of these
// props, so round parts here have only the sides they ask for and plain boxes
// have no beveled edges.
const less=(a,b)=>a.map((v,i)=>v-b[i]);
const unit=v=>{ const n=Math.hypot(...v)||1; return v.map(c=>c/n); };
const cross=([a,b,c],[d,e,f])=>[b*f-c*e,c*d-a*f,a*e-b*d];

// A bar through a path, square unless it asks for more sides. Its ends are open unless capped.
export function rod(k,path,radius,ink,sides=4,caps=false) {
    const real=path.map(([x,y,z])=>[x,y,z*k.tall]);
    let side=null;
    k.loft(real.map((p,i)=>{
        const way=unit(less(real[Math.min(i+1,real.length-1)],real[Math.max(i-1,0)]));
        side=side ?? unit(cross(way,Math.abs(way[2])>.9 ? [1,0,0] : [0,0,1]));
        const along=side.reduce((n,v,j)=>n+v*way[j],0);
        side=unit(side.map((v,j)=>v-along*way[j]));
        const up=cross(way,side), r=Array.isArray(radius) ? radius[i] : radius;
        return Array.from({length:sides},(_,j)=>{
            const a=(j+.5)*2*Math.PI/sides;
            return p.map((v,n)=>(v+r*(Math.cos(a)*side[n]+Math.sin(a)*up[n]))/(n===2 ? k.tall : 1));
        });
    }),ink,{caps});
}

export const plain=(k,[x,y,z],[X,Y,Z],ink)=>k.loft([z,Z].map(h=>[[x,y,h],[X,y,h],[X,Y,h],[x,Y,h]]),ink);

// A rounded bead. The radii run along x, y and z, in cell units.
export function bead(k,[x,y,z],[a,b,c],ink,sides=8) {
    k.loft([-68,-24,24,68].map(t=>{
        const s=Math.sin(t*Math.PI/180), r=Math.cos(t*Math.PI/180);
        return Array.from({length:sides},(_,j)=>{ const u=j*2*Math.PI/sides; return [x+a*r*Math.cos(u),y+b*r*Math.sin(u),z+c*s/k.tall]; });
    }),ink);
}

// A steel pole on four splayed legs with castors, for the studio lamps and the wind
// machine. The legs run along the axes unless `turn` says otherwise.
export function stand(k,{reach,hub,top,turn=0}) {
    for (let i=0;i<4;i++) k.at([0,0],turn+i*90,()=>{
        rod(k,[[0,0,hub],[reach*.55,0,hub-.45],[reach,0,1.2]],[.7,.6,.45],'metal');
        rod(k,[[reach,-.45,.62],[reach,.45,.62]],1,'rubber',5,true);
    });
    k.lathe([[1,hub-.6],[1.1,hub+.4],[.55,hub+.7]],'metal',{sides:3});
    rod(k,[[0,0,hub],[0,0,top]],.6,'metal',5,true);
}

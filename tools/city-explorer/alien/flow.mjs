// Where the lava runs. The baker traces every channel once, so that the browser
// and the game move the same currents along the same banks.
import {material} from './shapes.mjs';

const size=3200,cell=4,n=size/cell,none=1e9;
/** Lava reaches this far past the bright paint, over the sprite's thin red cracks. */
const shore=2;

/** The bright paint and its height, straight from above in map units. */
function molten(instances,surface,width) {
    const paint=new Uint8Array(size*size),height=new Float32Array(n*n);
    for (const {shape:{vertices:v},x,y,z,k} of instances) for (let i=0;i<v.length;i+=24) {
        if (v[i+7]!==material.lava) continue;
        const [a,b,c]=[i,i+8,i+16].map(j=>{const [p,q]=[[v[j],v[j+1]],[-v[j+1],v[j]]][k];return [x+p,y+q,z+v[j+2],v[j+4],v[j+5]]});
        const det=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]);
        if (Math.abs(det)<1e-3) continue;
        for (let q=Math.floor(Math.min(a[1],b[1],c[1]));q<Math.max(a[1],b[1],c[1]);q++) for (let p=Math.floor(Math.min(a[0],b[0],c[0]));p<Math.max(a[0],b[0],c[0]);p++) {
            const X=p+.5-a[0],Y=q+.5-a[1],f=(X*(c[1]-a[1])-Y*(c[0]-a[0]))/det,g=((b[0]-a[0])*Y-(b[1]-a[1])*X)/det;
            if (f<0||g<0||f+g>1||p<0||q<0||p>=size||q>=size) continue;
            const mixed=j=>a[j]+(b[j]-a[j])*f+(c[j]-a[j])*g;
            const color=surface[Math.floor(mixed(4))*width+Math.floor(mixed(3))]>>12;
            // Every hot ink has a full red. The cracks beside a stream are darker.
            paint[q*size+p]=(color>>8)>=14&&(color&15)<9?1:0;
            const at=Math.floor(q/cell)*n+Math.floor(p/cell);
            height[at]=Math.max(height[at],mixed(2));
        }
    }
    return {paint,height};
}

/** Distance to the nearest cell where `inside` differs from `value`, by two sweeps. */
function distance(inside,value) {
    const d=new Float32Array(size*size);
    for (let i=0;i<d.length;i++) d[i]=inside[i]===value?none:0;
    const near=(i,j,w)=>{if (d[j]+w<d[i]) d[i]=d[j]+w};
    for (let y=1;y<size-1;y++) for (let x=1,i=y*size+1;x<size-1;x++,i++) if (d[i]) {near(i,i-1,1);near(i,i-size,1);near(i,i-size-1,Math.SQRT2);near(i,i-size+1,Math.SQRT2)}
    for (let y=size-2;y>0;y--) for (let x=size-2,i=y*size+x;x>0;x--,i--) if (d[i]) {near(i,i+1,1);near(i,i+size,1);near(i,i+size+1,Math.SQRT2);near(i,i+size-1,Math.SQRT2)}
    return d;
}

/**
 * Hexadecimal digits: per 32-unit tile its column and row, then for 8 by 8 cells
 * the depth behind the bank (128 is the bank, 8 a unit), the way from the source
 * (8 units a step), and the crust's own map: 16 bits along the current and 16
 * across it, 16 a unit. Crust that slides along that map follows every bend, and
 * what the map squeezes or stretches is where it piles up or tears.
 */
export function lavaFlow(instances,surface,width) {
    const {paint,height}=molten(instances,surface,width);
    // Close the dark specks inside a pool and the holes in a stream's knots.
    const gap=distance(paint,0),wide=new Uint8Array(size*size);
    for (let i=0;i<wide.length;i++) wide[i]=gap[i]<=3?1:0;
    const depth=distance(wide,1),out=distance(wide,0),bank=new Float32Array(n*n);
    for (let y=0;y<n;y++) for (let x=0;x<n;x++) {
        let sum=0;
        for (let j=0;j<cell;j++) for (let i=0;i<cell;i++) {const p=(y*cell+j)*size+x*cell+i;sum+=depth[p]-out[p]}
        bank[y*n+x]=sum/cell**2-3+shore;
    }
    // Walk downstream from the highest lava of every channel.
    const along=new Float32Array(n*n).fill(none),wet=[];
    for (let i=0;i<n*n;i++) if (bank[i]>-1.5&&height[i]>0) wet.push(i);
    wet.sort((a,b)=>Math.round((height[b]-height[a])/8)||bank[b]-bank[a]);
    const steps=[[1,0],[-1,0],[0,1],[0,-1],[1,1],[1,-1],[-1,1],[-1,-1]];
    const isWet=new Uint8Array(n*n);
    for (const i of wet) isWet[i]=1;
    for (const source of wet) {
        if (along[source]<none) continue;
        along[source]=0;
        for (let front=[source];front.length;) {
            const next=[];
            for (const i of front) for (const [dx,dy] of steps) {
                const x=i%n+dx,y=Math.floor(i/n)+dy,j=y*n+x,far=along[i]+Math.hypot(dx,dy);
                if (x<0||y<0||x>=n||y>=n||!isWet[j]||height[j]>height[i]+6||far>=along[j]-1e-3) continue;
                // Never take over a channel that an earlier, higher source feeds.
                along[j]=far;next.push(j);
            }
            front=next;
        }
    }
    // Crust thickens on its way. A fall breaks it up and bares younger melt.
    const age=new Float32Array(n*n).fill(255);
    for (const i of [...wet].sort((a,b)=>along[a]-along[b])) {
        let from=-1;
        for (const [dx,dy] of steps) {const j=i+dy*n+dx;if (along[j]<along[i]&&height[j]>=height[i]-6&&(from<0||along[j]<along[from])) from=j}
        age[i]=from<0?0:age[from]*(height[from]-height[i]>12?.4:1)+(along[i]-along[from])/2;
    }
    let fx=new Float32Array(n*n),fy=new Float32Array(n*n);
    for (const i of wet) for (const [dx,dy] of steps) {
        const j=i+dy*n+dx;
        if (!isWet[j]) continue;
        const rise=Math.max(-1.5,Math.min(1.5,along[j]-along[i]))/Math.hypot(dx,dy);
        fx[i]+=dx*rise;fy[i]+=dy*rise;
    }
    for (let pass=0;pass<3;pass++) {
        const gx=new Float32Array(n*n),gy=new Float32Array(n*n);
        // The dry cells beside a stream take its direction, for blending at the bank.
        for (let y=1;y<n-1;y++) for (let x=1;x<n-1;x++) for (let b=-1;b<2;b++) for (let a=-1;a<2;a++) {
            const i=y*n+x,j=i+b*n+a;
            gx[i]+=fx[j]*(a||b?1:2);gy[i]+=fy[j]*(a||b?1:2);
        }
        for (let i=n+1;i<n*n-n-1;i++) {
            // Nothing runs across a bank, so keep only the way along it there.
            const ex=bank[i+1]-bank[i-1],ey=bank[i+n]-bank[i-n],e=Math.hypot(ex,ey);
            const across=e>1?(gx[i]*ex+gy[i]*ey)/e**2*Math.max(0,Math.min(1,(3.5-bank[i])/2)):0;
            gx[i]-=across*ex;gy[i]-=across*ey;
            const l=Math.hypot(gx[i],gy[i])||1;gx[i]/=l;gy[i]/=l;
        }
        fx=gx;fy=gy;
    }
    // A pool drifts as one, toward the stream that drains it.
    const pool=new Int32Array(n*n);
    let pools=0;
    for (const i of wet) {
        if (bank[i]<9||pool[i]) continue;
        pool[i]=++pools;
        let front=[i],sum=[0,0];
        const own=[i];
        for (let ring=0;front.length;) {
            const next=[];
            for (const c of front) for (const [dx,dy] of steps) {
                const j=c+dy*n+dx;
                if (pool[j]||!isWet[j]||(ring?false:bank[j]<9)) continue;
                pool[j]=pools;next.push(j);own.push(j);
            }
            // The last three rings are its shallows. What lies past them is a stream.
            if (!next.length&&!ring) {front=own.slice();ring=1;continue}
            if (ring&&++ring>4) {for (const j of next) {sum[0]+=fx[j];sum[1]+=fy[j];pool[j]=0;own.pop()} break}
            front=next;
        }
        const l=Math.hypot(...sum);
        for (const j of own) {fx[j]=l?sum[0]/l:1;fy[j]=l?sum[1]/l:0}
    }
    for (let pass=0;pass<4;pass++) {
        const gx=fx.slice(),gy=fy.slice();
        for (const i of wet) {
            gx[i]=gy[i]=0;
            for (const [dx,dy] of [[0,0],...steps]) {const j=i+dy*n+dx;if (isWet[j]) {gx[i]+=fx[j];gy[i]+=fy[j]}}
            const l=Math.hypot(gx[i],gy[i])||1;gx[i]/=l;gy[i]/=l;
        }
        fx=gx;fy=gy;
    }
    // Over a cliff there is only one way: straight down its face.
    const over=[];
    for (const i of wet) {
        let x=0,y=0;
        for (let b=-2;b<3;b++) for (let a=-2;a<3;a++) {const j=i+b*n+a;if (isWet[j]) {const rise=Math.abs(height[j]-height[i])>12?Math.sign(height[i]-height[j]):0;x+=a*rise;y+=b*rise}}
        if (x||y) over.push([i,x/Math.hypot(x,y),y/Math.hypot(x,y)]);
    }
    for (const [i,x,y] of over) {fx[i]=x;fy[i]=y}
    const {u,v}=sheet(fx,fy,bank,pool);
    const hex=(v,digits=2)=>Math.max(0,Math.min(16**digits-1,Math.round(v))).toString(16).padStart(digits,'0');
    let text='';
    for (let row=0;row<n/8;row++) for (let column=0;column<n/8;column++) {
        let tile='',near=false;
        for (let y=0;y<8;y++) for (let x=0;x<8;x++) {
            const i=(row*8+y)*n+column*8+x;
            near||=bank[i]>-8;
            tile+=hex(128+8*bank[i])+hex(old(i))+hex(16*u[i],4)+hex(16*v[i],4);
        }
        if (near) text+=hex(column)+hex(row)+tile;
    }
    return text;

    function old(i) {
        let sum=0,count=0;
        for (let b=-2;b<3;b++) for (let a=-2;a<3;a++) {const j=i+b*n+a;if (isWet[j]) {sum+=age[j];count++}}
        return count?sum/count:255;
    }
}

/**
 * Lay a flat sheet over all lava: `u` grows along the current and `v` across it,
 * a unit per unit, or more in a pool, where the same sheet then slides slower.
 * No sheet fits every bend and fork, so take the closest in least squares.
 */
function sheet(fx,fy,bank,pool) {
    const cells=[],index=new Int32Array(n*n).fill(-1);
    for (let y=1;y<n-1;y++) for (let x=1;x<n-1;x++) {const i=y*n+x;if (bank[i]>-9) {index[i]=cells.length;cells.push(i)}}
    // Beside a stream the sheet goes on the way it is, so that nothing turns at the bank.
    const dx=fx.slice(),dy=fy.slice();
    let edge=new Set(cells.filter(i=>!dx[i]&&!dy[i]));
    while (edge.size) {
        const found=[];
        for (const i of edge) {
            let a=0,b=0;
            for (const j of [i-1,i+1,i-n,i+n]) {a+=dx[j];b+=dy[j]}
            const l=Math.hypot(a,b);
            if (l>1e-3) found.push([i,a/l,b/l]);
        }
        if (!found.length) break;
        for (const [i,a,b] of found) {dx[i]=a;dy[i]=b;edge.delete(i)}
    }
    const scale=cells.map(i=>pool[i]?1.6:1),links=[];
    for (let c=0;c<cells.length;c++) for (const [x,y] of [[1,0],[0,1]]) {
        const o=index[cells[c]+y*n+x];
        if (o<0) continue;
        const i=cells[c],j=cells[o],size=(scale[c]+scale[o])*cell/2,a=(dx[i]+dx[j])/2,b=(dy[i]+dy[j])/2;
        links.push([c,o,Math.min(bank[i],bank[j])>0?1:.05,size*(a*x+b*y),size*(a*y-b*x)]);
    }
    // Conjugate gradients on the normal equations of all neighbor differences.
    const solve=k=>{
        const m=cells.length,x=new Float64Array(m),r=new Float64Array(m),p=new Float64Array(m),q=new Float64Array(m);
        for (const l of links) {r[l[1]]+=l[2]*l[k];r[l[0]]-=l[2]*l[k]}
        p.set(r);
        let rr=r.reduce((a,b)=>a+b*b,0);
        const goal=rr*1e-10;
        for (let step=0;step<6000&&rr>goal;step++) {
            q.fill(0);
            for (const [a,b,w] of links) {const d=w*(p[b]-p[a]);q[b]+=d;q[a]-=d}
            let pq=0;
            for (let i=0;i<m;i++) pq+=p[i]*q[i];
            const t=rr/pq,old=rr;
            rr=0;
            for (let i=0;i<m;i++) {x[i]+=t*p[i];r[i]-=t*q[i];rr+=r[i]*r[i]}
            for (let i=0;i<m;i++) p[i]=r[i]+rr/old*p[i];
        }
        // Every separate patch starts at zero.
        const low=new Float64Array(m).fill(none),patch=new Int32Array(m).fill(-1),out=new Float32Array(n*n);
        for (let s=0;s<m;s++) {
            if (patch[s]>=0) continue;
            patch[s]=s;
            for (const stack=[s];stack.length;) {
                const c=stack.pop();
                low[s]=Math.min(low[s],x[c]);
                for (const step of [1,-1,n,-n]) {const o=index[cells[c]+step];if (o>=0&&patch[o]<0) {patch[o]=s;stack.push(o)}}
            }
        }
        for (let i=0;i<m;i++) out[cells[i]]=x[i]-low[patch[i]];
        return out;
    };
    const u=solve(3),v=solve(4);
    // The outermost cells only serve to blend. Repeat their neighbor.
    for (let pass=0;pass<8;pass++) for (let i=n;i<n*n-n;i++) if (index[i]<0) {
        const j=[i-1,i+1,i-n,i+n].find(j=>index[j]>=0);
        if (j!==undefined) {u[i]=u[j];v[i]=v[j]}
    }
    return {u,v};
}

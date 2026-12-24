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
 * Hexadecimal digits: per 32-unit tile its column and row, then 8 by 8 cells of
 * direction (0 is still, 1 to 255 once around) and depth behind the bank (128 is
 * the bank, 8 a unit).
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
    // Lava wells up around a source instead of leaving it from a single point.
    for (const i of wet) if (along[i]<3) fx[i]=fy[i]=0;
    const hex=v=>v.toString(16).padStart(2,'0');
    let text='';
    for (let row=0;row<n/8;row++) for (let column=0;column<n/8;column++) {
        let tile='',near=false;
        for (let y=0;y<8;y++) for (let x=0;x<8;x++) {
            const i=(row*8+y)*n+column*8+x,turn=Math.atan2(fy[i],fx[i])/(2*Math.PI);
            near||=bank[i]>-8;
            tile+=hex(fx[i]||fy[i]?1+Math.round((turn+1)%1*254):0)+hex(Math.max(0,Math.min(255,Math.round(128+8*bank[i]))));
        }
        if (near) text+=hex(column)+hex(row)+tile;
    }
    return text;
}

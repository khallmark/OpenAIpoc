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

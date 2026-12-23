// Shared by the tanks, tunnels, trays and engines, which the maps join from
// repeated one-tile pieces.
import {build, clip, tall} from '../../shapes.js';

// Draw one tile of a larger object, or a few, standing at the first one's corner. `draw` works
// in the object's own units. Cuts that fall in the middle of a facet keep the
// shading of a round surface even from tile to tile.
const wholes=new Map();
export function piece(k, name, draw, tile, size=[1,1,1]) {
    if (!wholes.has(name)) wholes.set(name,build(draw,null,true)[0].faces);
    for (const {points,normal,ink} of wholes.get(name)) {
        let poly=points;
        for (let axis=0;axis<3 && poly.length;axis++) {
            const step=axis===2 ? 20 : 24, low=tile[axis]*step;
            poly=clip(poly,axis,low,1);
            if (poly.length) poly=clip(poly,axis,low+size[axis]*step,-1);
        }
        // The top edge stays just under the next floor.
        // Drop the slivers left where a face only touches the tile.
        poly=poly.map(([x,y,z])=>[x-24*tile[0],y-24*tile[1],Math.min(z-20*tile[2],20*size[2]-.0005)])
            .filter((p,i,all)=>Math.hypot(...p.map((v,j)=>v-all.at(i-1)[j]))>1e-6);
        if (poly.length<3 || surface(poly)<1e-5) continue;
        const middle=[0,1,2].map(i=>poly.reduce((sum,p)=>sum+p[i],0)/poly.length);
        k.face(poly,[middle[0]-normal[0],middle[1]-normal[1],middle[2]-normal[2]/tall],ink);
    }
}
function surface(poly) {
    let sum=0;
    for (let i=2;i<poly.length;i++) {
        const [a,b]=[poly[i-1],poly[i]].map(p=>p.map((v,j)=>v-poly[0][j]));
        sum+=Math.hypot(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]);
    }
    return sum;
}

// One copy for each one-tile piece: `tags` maps a tag to the shape that draws it.
export const pieces=(tags,look)=>Object.entries(tags).map(([tag,shape])=>({cells:{[tag]:[0,0,0]},at:[0,0,0],shape,...(look && {look})}));

// A plain box with sharp edges and no unseen underside.
export function block(k,[x,y,z],[X,Y,Z],ink) {
    const ring=h=>[[x,y,h],[X,y,h],[X,Y,h],[x,Y,h]];
    k.loft([ring(z),ring(Z)],ink,{caps:false});
    k.face(ring(Z),[(x+X)/2,(y+Y)/2,z-1],ink);
}
export const mirror=draw=>[-1,1].forEach(draw);

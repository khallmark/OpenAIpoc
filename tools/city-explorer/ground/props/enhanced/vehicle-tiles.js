// The maps also scatter single tiles of some vehicles, so those are listed one
// tile at a time. Each piece is cut from the same finished body, drawn in map
// units from the corner of its first tile.
import {build, clip, tall} from '../../shapes.js';

export function pieces(draw) {
    let body;
    return (k,[column,row])=>{
        body ??= build(draw,null,true)[0].faces;
        for (const {points,normal,ink} of body) {
            let part=points;
            for (const [axis,low] of [[0,24*column],[1,24*row]]) for (const [limit,side] of [[low,1],[low+24,-1]])
                if (part.length) part=clip(part,axis,limit,side);
            if (part.length<3) continue;
            part=part.map(([x,y,z])=>[x-24*column-12,y-24*row-12,z]);
            const middle=[0,1,2].map(i=>part.reduce((sum,p)=>sum+p[i],0)/part.length);
            k.face(part,[middle[0]-normal[0],middle[1]-normal[1],middle[2]-normal[2]/tall],ink);
        }
    };
}

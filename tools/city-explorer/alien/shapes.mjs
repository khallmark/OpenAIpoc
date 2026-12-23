// The renderer reads these from the shadow receiver of each surface.
export const material = {rock:0, lava:3, crystal:4, flesh:5, flora:6};

/** A shape in local map units, in the vertex layout of the city's models. */
export function model(kind = material.rock) {
    const vertices = [];
    function quad(a,b,c,d,paint,of = kind) {
        const corners=[a,b,c,d];
        for (const i of [0,1,2,0,2,3]) {
            const [u,v]=Array.isArray(paint)?paint[i]:paint(...corners[i]);
            vertices.push(...corners[i],1,u,v,0,of);
        }
    }
    return {vertices,quad};
}

/** Repeatable noise from whole numbers, 0 to 1. */
export function hash(...values) {
    let h=0x9e3779b1;
    for (const v of values) {h=Math.imul(h^(v|0),0x85ebca6b);h^=h>>>13;h=Math.imul(h,0xc2b2ae35);h^=h>>>16}
    return (h>>>0)/4294967296;
}

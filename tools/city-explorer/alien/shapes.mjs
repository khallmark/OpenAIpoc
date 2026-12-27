// The renderer reads these from the shadow receiver of each surface. Only the cuts of the live game are tissue.
export const material = {rock:0, lava:3, crystal:4, flesh:5, flora:6, tissue:7};

/** Repeatable noise from whole numbers, 0 to 1. */
export function hash(...values) {
    let h=0x9e3779b1;
    for (const v of values) {h=Math.imul(h^(v|0),0x85ebca6b);h^=h>>>13;h=Math.imul(h,0xc2b2ae35);h^=h>>>16}
    return (h>>>0)/4294967296;
}

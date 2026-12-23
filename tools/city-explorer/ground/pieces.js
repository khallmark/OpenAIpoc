// Reads the broken pieces and the ball of a shield for effects.js out of the model library.
import {load, openGLB} from '../models/stage.js';

/** The versions of every piece as triangles, stretched to fill -1 to 1, with a
 *  corner's place, normal, spot on the pictures and how bare it is. */
export async function openPieces() {
    const {root} = await load('debris', '../models/glb/'), shapes = new Map();
    let pictures;
    root.updateMatrixWorld(true);
    root.traverse(node => {
        const {half} = node.userData;
        if (!half) return;
        const out = [];
        node.traverse(({isMesh, geometry, material}) => {
            if (!isMesh) return;
            pictures ??= [material.map.image, material.aoMap.image];
            const {index, attributes: {position: p, normal: n, uv, uv1}} = geometry;
            // The library has y up and z ahead. Pieces have z up.
            for (const i of index.array) out.push(p.getX(i)/half[0], -p.getZ(i)/half[1], p.getY(i)/half[2],
                n.getX(i)*half[0], -n.getZ(i)*half[1], n.getY(i)*half[2], uv.getX(i), uv.getY(i), uv1.getX(i));
        });
        shapes.set(node.name, out);
    });
    return {shapes, pictures};
}
/** The ball that shields and the lens of a cloak are drawn on. */
export async function openShell() {
    const {scene} = await openGLB('effects', '../models/');
    return scene.getObjectByName('shield').geometry;
}

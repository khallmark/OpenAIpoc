// Export the sectioned car bodies from ground/vehicles.js as plain quads so
// carve.py can reuse them for the matching city vehicles. Positions stay in
// tactical voxels; carve.py rescales them to the city sprite silhouettes.
// Usage: node bodies.js > bodies.json (Node 22.7+ detects the module syntax)
import { readFileSync } from 'node:fs';

const source = readFileSync(new URL('../ground/vehicles.js', import.meta.url), 'utf8')
    .replace(/import \{face\} from '\.\/scenery\.js';/, `function face(out, points) {
        for (const i of [0,1,2,0,2,3]) out.push(...points[i], 0, 0, 0, 0, 0);
    }`).replace(/import \{clip\} from '\.\/shapes\.js';/, '') + '\nexport {interceptor, patrol, coupe, flyer, autotrans};\n';
const ground = await import('data:text/javascript,' + encodeURIComponent(source));

// Ground design → city vehicle, as identified in ground/README.md.
const designs = {
    interceptor: ['police-hovercar', false],
    patrol: ['police-car', false],
    coupe: ['phoenix-hovercar', false],
    flyer: ['airtaxi', true],
    autotrans: ['autotrans', true],
};
const out = {};
for (const [name, [key, swap]] of Object.entries(designs)) {
    const body = { quads: [], strip: 0, shiftU: 0, shiftV: 0 };
    ground[name](body);
    // Local axes: lateral (starboard), longitudinal (nose = larger), up.
    out[key] = body.quads.map(q => q.map(([a, b, c]) => {
        const [x, y] = swap ? [a - 48, b] : [b - 48, a];
        return [+x.toFixed(3), +y.toFixed(3), +c.toFixed(3)];
    }));
}
process.stdout.write(JSON.stringify(out));

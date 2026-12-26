// Extract only static art, palette cues and GLSL from the trusted viewer checkout.
// The native preview stages the scene against the selected map at runtime.
import { readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { nearbyGLSL } from './city-explorer/scene-light.js';
import { flameGLSL } from './city-explorer/ground/burning.js';

export function groundEffects(root, art) {
    const read = (name) => readFileSync(join(root, name + '.js'), 'utf8');
    const local = (src) => src.replace(/^import .*$/gm, '').replace(/^export /gm, '');
    const constants = (source, names) => Function('nearbyGLSL', 'flameGLSL', local(source) + `\nreturn {${names}}`)(nearbyGLSL, flameGLSL);
    const { weapons, suits, program, RISE } = constants(read('battle'), 'weapons,suits,program,RISE');
    const { kinds, named, sets, strengthsOf } = constants(read('strengths'), 'kinds,named,sets,strengthsOf');
    const { arms, figure } = constants(read('arms'), 'arms,figure');
    const fx = constants(
        read('effects'),
        'sceneFx,boxVertex,boxFragment,beamVertex,beamFragment,spriteVertex,spriteFragment,cube',
    );
    const blocks = (rows) =>
        '{' +
        rows
            .map(([x, y, z, u, v, w, c, g = 0]) => `{{${x},${y},${z}},{${u},${v},${w}},{${c}},${g}}`)
            .join(',') +
        '}';
    const cues = program.map(([name, index]) => {
        const { color, burst, gap, speed, power, radius = 0, ...weapon } = weapons[name];
        // The native firefight has kinds of its own for these two.
        const kind = weapon.throw ? 'grenade' : weapon.implode ? 'dimension' : weapon.kind;
        const {tracer = 0, width = 0, casing = 0, size = 1, flame = 0, charge = 0,
            tip = [0,0,0], exhaust = [0,0,0], core = [1,.95,.8], burn = [1,.55,.18], brisk = 1, fume = 1} = weapon;
        return `{${index},Kind::${kind},{${color}},${burst},${gap},${speed},${power},${radius},${blocks(arms[name])},
            ${tracer},${width},${casing},${size},${flame},${charge},{${tip}},{${exhaust}},{${core}},{${burn}},${brisk},${fume},${weapon.hit === 'fire' ? weapon.spread : 0}}`;
    });
    const rows = Object.keys(sets).flatMap((set) =>
        [...strengthsOf(set)].map(([code, kind]) => `{${+set},${code},${named.indexOf(kind)}}`));
    writeFileSync(
        art,
        `constexpr double rise=${RISE};\nconst std::vector<Block> figures[]={${suits.map((s) => blocks(figure(s)))}};\nconst Cue cues[]={${cues}};
        constexpr Strength kinds[]={${kinds.map((k) => `{${k}}`)}};
        constexpr int partKinds[][3]={${rows}};\n`,
    );
    return fx;
}

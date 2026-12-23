// Evaluate shader declarations from the trusted viewer checkout, without a
// DOM, a GL context or game data. Keep desktop, fixed-light rendering here.
import { readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { pathToFileURL } from 'node:url';
import { groundEffects } from './bake_ground_fx.mjs';
import { nearbyGLSL } from './city-explorer/scene-light.js';
import * as surfaceLight from './city-explorer/surface-light.js';
import { casinoGLSL, GAME_CODES } from './city-explorer/ground/casino.js';

const [, , renderer, header, mode, art] = process.argv;
const ground = mode === 'ground';
const root = dirname(renderer);
const study = join(ground ? dirname(root) : root, 'study.js');
const source = readFileSync(renderer, 'utf8');
const window = { touchGPU: false };
if (/(window|globalThis)\.relief/.test(source)) {
    window.relief = readFileSync(study, 'utf8').match(/window\.relief\s*=\s*`([^`]*)`/)?.[1];
    if (!window.relief) throw Error(`Missing relief shader in ${study}`);
}
const shaders = {};
let extra = '';
if (ground) {
    const { sceneFx, cube, ...passes } = art ? groundEffects(root, art) : {};
    const lamps = await import(pathToFileURL(join(root, 'lamps.js')));
    const {lampGLSL, haloVertex, haloFragment, haloSlices, lampSprites, glowTable} = lamps;
    const declarations = source
        .split(/export function renderer\s*\(/)[0]
        .replace(/^import .*$/gm, '')
        .replace(/^export /gm, '');
    Object.assign(
        shaders,
        Function(
            'window',
            'globalThis',
            'sceneFx',
            'nearbyGLSL',
            'lampGLSL',
            'casinoGLSL',
            'GAME_CODES',
            ...Object.keys(surfaceLight),
            declarations +
                `
        return {groundVertex:vertex, groundShadow:shadowFragment, groundFragment:fragment,
            fullScreen:typeof fullScreen==='undefined'?'':fullScreen,
            compositeFragment:typeof compositeFragment==='undefined'?'':compositeFragment,
            fluxVertex:typeof fluxVertex==='undefined'?'':fluxVertex,
            fluxFragment:typeof fluxFragment==='undefined'?'':fluxFragment}`,
        )(window, window, sceneFx, nearbyGLSL, lampGLSL, casinoGLSL, GAME_CODES, ...Object.values(surfaceLight)),
        {haloVertex, haloFragment},
        passes,
    );
    if (art) {
        if (!(shaders.compositeFragment || shaders.groundFragment).includes('fxSurface('))
            throw Error('Missing Ground FX surface hook');
        extra += `constexpr float fxCube[]={${cube}};\n`;
    }
    if (shaders.compositeFragment) {
        const {lights, windowSprites, carpetSprites, shells, curvedShell} = Function(
            'window',
            'globalThis',
            'sceneFx',
            'nearbyGLSL',
            'lampGLSL',
            'casinoGLSL',
            'GAME_CODES',
            ...Object.keys(surfaceLight),
            declarations + '\nreturn {lights:profiles.map(name => rigs[name]),windowSprites,carpetSprites,shells,curvedShell}',
        )(window, window, sceneFx, nearbyGLSL, lampGLSL, casinoGLSL, GAME_CODES, ...Object.values(surfaceLight));
        const sources = [];
        for (let id = 1; id <= 58; id++) {
            const set = String(id).padStart(2,'0'), table = glowTable(set);
            for (const [sprite, l] of lampSprites(set)) {
                sources.push(`{${id},${sprite},${l.height},${l.reach*24},${l.power},${l.halo ?? .34},{${l.color}},{${l.at ?? [0,0]}},{${l.aim ?? [0,0,0]}},${l.aim ? Math.cos(l.cone*Math.PI/180) : -2},{${table.slice(sprite*4,sprite*4+4)}}}`);
            }
        }
        const curves = Object.keys(shells).flatMap(key => Array.from({length:shells[key].last+1}, (_,i) => {
            const shell = curvedShell(key,i<<3);
            return shell && `{${parseInt(key)},${i},{${shell}}}`;
        }).filter(Boolean));
        extra += `constexpr struct Shell { int set,sprite; float shape[3]; } curves[]={${curves}};
            constexpr int haloSlices=${haloSlices};
            constexpr struct LampType { int set,sprite; double height,radius,power,halo,color[3],at[2],aim[3],edge; unsigned char glow[4]; } lampTypes[]={${sources}};
            constexpr int paneIds[][2]={${Object.entries(windowSprites).flatMap(([key,ids])=>ids.map(i=>`{${parseInt(key)},${i}}`))}};
            constexpr int carpets[][5]={${Object.entries(carpetSprites).map(([key,ids])=>`{${parseInt(key)},${[0,1,2,3].map(i=>(ids[i]??-1)+1)}}`)}};\n`;
        const rows = lights.map(
            ({ sky, room, key, night, fog, haze, skyColor, bio = [0, 0, 0] }) =>
                `{{${sky}},{${room}},{${key}},${night},{${fog}},{${haze}},{${skyColor}},{${bio}}}`,
        );
        extra += `#define GROUND_COMPOSITE\nconstexpr struct GroundRig {
            float sky[3], room[3], key[3], night, fog[3], haze[2], skyColor[3], bio[3];
        } groundRigs[]={${rows}};\n`;
    }
    extra += `constexpr bool liftSeams=${/walls\s*\?\s*8\s*:\s*0/.test(source)};\n`;
    extra += `constexpr bool opaqueBeforeGlass=${source.includes('fx.opaque(')};\n`;
} else {
    const declarations = source.split(/^function link\s*\(|^const program\s*=/m)[0];
    const { vs, fs } = Function('window', 'nearbyGLSL', declarations + '\nreturn {vs,fs}')(window, nearbyGLSL);
    shaders.cityVertex = vs;
    shaders.cityFragment = typeof fs === 'function' ? fs(false) : fs;
    if (mode === 'layers') {
        // Encode the nearest surface's draw floor for the live painter pass.
        if (!shaders.cityFragment.includes('void main()')) throw Error('Missing city fragment entry point');
        shaders.cityFragment =
            shaders.cityFragment.replace('void main()', 'void shadeCity()') +
            '\nvoid main(){shadeCity();color.a=clamp(ceil(world.z/16.),1.,10.)/255.;}\n';
    }
}
writeFileSync(
    header,
    Object.entries(shaders)
        .map(([name, glsl]) => {
            if (typeof glsl !== 'string' || /\$\{|\bundefined\b/.test(glsl))
                throw Error(`Unresolved ${name} in ${renderer}`);
            return `constexpr char ${name}[] = R"GLSL(${glsl})GLSL";\n`;
        })
        .join('') + extra,
);

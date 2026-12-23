// Evaluate shader declarations from the trusted viewer checkout, without a
// DOM, a GL context or game data. Keep desktop, fixed-light rendering here.
import { readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { pathToFileURL } from 'node:url';
import { groundEffects } from './bake_ground_fx.mjs';
import { nearbyGLSL } from './city-explorer/scene-light.js';
import * as surfaceLight from './city-explorer/surface-light.js';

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
            ...Object.keys(surfaceLight),
            declarations +
                `
        return {groundVertex:vertex, groundShadow:shadowFragment, groundFragment:fragment,
            fullScreen:typeof fullScreen==='undefined'?'':fullScreen,
            compositeFragment:typeof compositeFragment==='undefined'?'':compositeFragment,
            fluxVertex:typeof fluxVertex==='undefined'?'':fluxVertex,
            fluxFragment:typeof fluxFragment==='undefined'?'':fluxFragment}`,
        )(window, window, sceneFx, nearbyGLSL, lampGLSL, ...Object.values(surfaceLight)),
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
            ...Object.keys(surfaceLight),
            declarations + '\nreturn {lights:profiles.map(name => rigs[name]),windowSprites,carpetSprites,shells,curvedShell}',
        )(window, window, sceneFx, nearbyGLSL, lampGLSL, ...Object.values(surfaceLight));
        const sources = [];
        for (let id = 1; id <= 58; id++) {
            const set = String(id).padStart(2,'0'), table = glowTable(set);
            for (const [sprite, l] of lampSprites(set)) {
                sources.push(`{${id},${sprite},${l.height},${l.reach*24},${l.power},${l.halo ?? .34},{${l.color}},{${table.slice(sprite*4,sprite*4+4)}}}`);
            }
        }
        const curves = Object.keys(shells).flatMap(key => Array.from({length:shells[key].last+1}, (_,i) => {
            const shell = curvedShell(key,i<<3);
            return shell && `{${parseInt(key)},${i},{${shell}}}`;
        }).filter(Boolean));
        extra += `constexpr struct Shell { int set,sprite; float shape[3]; } curves[]={${curves}};
            constexpr int haloSlices=${haloSlices};
            constexpr struct LampType { int set,sprite,height; double radius,power,halo,color[3]; unsigned char glow[4]; } lampTypes[]={${sources}};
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
    // Only the Alien Dimension has a list of sites. The native renderer draws the city.
    const { vs, fs, project } = Function('window', 'nearbyGLSL', 'sites', declarations + '\nreturn {vs,fs,project:sunlight+projection}')(window, nearbyGLSL);
    if (mode === 'models') {
        // The model library's own surface shader, lit by the city's sun map.
        const models = readFileSync(join(root, 'models/live.js'), 'utf8')
            .split(/export function createPen/)[0]
            .replace(/^import .*$/gm, '');
        const { vertex, fragment } = Function('nearbyGLSL', models + '\nreturn {vertex,fragment}')(nearbyGLSL);
        shaders.modelVertex = vertex(project);
        shaders.modelFragment = fragment(
            'uniform bool dusk;\nvec3 finish(vec3 rgb,vec3 n,vec3 world){return dusk?rgb*vec3(1.,.81,.79):rgb;}',
            `${project.split('uniform vec3 center')[0]}
uniform highp sampler2DShadow sunDepth;
vec3 shelter(vec3 world,vec3 normal,out float outside){
 outside=1.;
 return vec3(mix(.6,1.,texture(sunDepth,lightSpace(world+normal*2.)-vec3(0.,0.,.008))));
}`,
        );
        // Flat helpers share the projection: sprites and planar shadows.
        shaders.flatVertex = `#version 300 es
${project}
layout(location=0) in vec3 position;
uniform mat4 place;
uniform vec4 quad; // sprite rectangle around the projected origin, in clip space
uniform float ground;
uniform bool sprite;
out vec2 st;
void main(){
 if(sprite){
  vec2 q=vec2(gl_VertexID&1,(gl_VertexID>>1)&1);
  st=q;
  // Stand a little toward the camera, clear of the road it is painted on.
  gl_Position=project(place[3].xyz)+vec4(quad.xy+q*quad.zw,-.004,0.);
  return;
 }
 vec3 p=(place*vec4(position,1.)).xyz;
 float drop=max(0.,p.z-ground);
 st=vec2(0.);
 gl_Position=project(vec3(p.xy-drop*toSun.xy,ground+.4));
}`;
        shaders.flatFragment = `#version 300 es
precision highp float;
uniform sampler2D picture;
uniform vec4 tint;
uniform bool sprite;
in vec2 st;
out vec4 color;
void main(){
 color=tint;
 if(sprite)color*=texture(picture,st);
 if(color.a<.02)discard;
}`;
    } else {
        shaders.cityVertex = vs;
        shaders.cityFragment = typeof fs === 'function' ? fs(false) : fs;
    }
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

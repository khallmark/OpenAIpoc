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
            `uniform bool dusk;
uniform float night;
uniform vec4 angle;
uniform vec3 focus;
vec3 finish(vec3 rgb,vec3 n,vec3 world){
 if(evening<0.)return dusk?rgb*vec3(1.,.81,.79):rgb;
 // The city's haze, see relight() in renderer.js.
 float away=max(0.,125.+dot(focus-world,normalize(vec3(angle.xy*angle.w,angle.z))));
 float fog=1.-exp(-max(0.,away-75.)*.00021*(1.+wet*1.45));
 return mix(rgb,mix(vec3(.67,.78,.86),vec3(.105,.17,.29),night),fog);
}`,
            `${project.split('uniform vec3 center')[0]}
uniform highp sampler2DShadow sunDepth;
vec3 shelter(vec3 world,vec3 normal,out float outside){
 outside=1.;
 return vec3(mix(.6,1.,texture(sunDepth,lightSpace(world+normal*2.)-vec3(0.,0.,.008))));
}`,
        );
        // The passes after the scene: reflections with rain and lightning, then the glow.
        const pass = (file, name) => {
            const text = readFileSync(join(root, file), 'utf8');
            const found = text.match(new RegExp(`const ${name}=link\\((\`[^\`]*\`),\\s*(\`[^\`]*\`)\\);`));
            if (!found) throw Error(`Missing ${name} in ${file}`);
            // The view helpers that several passes share.
            const shared = text.match(/^const viewGLSL=`[^`]*`;/m)?.[0] ?? '';
            return found.slice(1).map((glsl) => Function('window', `${shared}\nreturn ${glsl}`)(window));
        };
        [shaders.screenVertex, shaders.mirrorFragment] = pass('reflections.js', 'mirrors');
        [, shaders.glowFragment] = pass('renderer.js', 'glowProgram');
        // Rain and lightning, as lines in pixels from the top left.
        shaders.lineVertex = `#version 300 es
layout(location=0) in vec2 position;
layout(location=1) in vec2 edge; // across the line, and its strength
uniform vec2 size;
out vec2 side;
void main(){
 side=edge;
 gl_Position=vec4(vec2(2.,-2.)*position/size+vec2(-1.,1.),0.,1.);
}`;
        shaders.lineFragment = `#version 300 es
precision highp float;
uniform vec3 color;
in vec2 side;
out vec4 result;
void main(){
 float x=1.-abs(side.x);
 result=vec4(color,side.y*x*x*(3.-2.*x));
}`;
        // Flat helpers share the projection: sprites and planar shadows.
        shaders.flatVertex = `#version 300 es
${project}
layout(location=0) in vec3 position;
uniform mat4 place;
uniform vec4 quad; // sprite rectangle around the projected origin, in clip space
uniform vec3 ground; // slopes along X and Y, and the height at the origin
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
 float drop=max(0.,(p.z-dot(ground.xy,p.xy)-ground.z)/max(.2,1.-dot(ground.xy,toSun.xy)));
 st=vec2(0.);
 vec2 foot=p.xy-drop*toSun.xy;
 gl_Position=project(vec3(foot,dot(ground.xy,foot)+ground.z+.4));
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
    // The live view moves the camera's center to where the cutaway meets the middle of the
    // screen. Its haze and street lamps still belong around the point the player looks at.
    if (mode === 'live') {
        const edit = (name, from, to) => {
            if (!shaders[name].includes(from)) throw Error(`Missing ${from} in ${name}`);
            shaders[name] = shaders[name].replaceAll(from, to);
        };
        shaders.cityFragment = shaders.cityFragment.replace(/\bcenter\b/g, 'focus');
        // Lower what stands in front of that point to the street, and let it rise again behind
        // it. Each tile keeps its own roof, and all tiles of a building end at one height, so it
        // never shows its inside. TileView::shown() follows the same heights.
        // For a part of a falling building the center moves up by `drop`, see State::fall(). The cut
        // stays where it was, so the part sinks behind it with its roof on.
        const surface = `
uniform float drop;
uniform highp sampler2D tops; // see OASceneFrame::tops
float level(){float z=center.z-drop;return clamp(z,24.,60.)+4.*max(0.,z-200.)+drop;}
float slope(vec2 p){return center.z-4.*(dot(p-center.xy,angle.xy)+48.);}
float building(vec2 p){return texelFetch(tops,clamp(ivec2(floor(p/32.)),ivec2(0),ivec2(99)),0).r;}
float top(vec2 p){
 float own=building(p);
 return own>0.?own+drop:max(level(),slope(p));
}`;
        edit('cityVertex', 'gl_Position=project(world);', 'gl_Position=lowered(world);');
        edit('cityVertex', 'void main(){', `out float sunk; // how far below its own height this is drawn
// The middle of a tile, and 1 for its own model, 3 for a wider one of its building, 2 for
// terrain or 0 for the rest.
flat out vec3 column;${surface}
flat out float base; // where a model starts, or far below
bool upright=false;
vec4 lowered(vec3 p){
 // Walls end at that height instead. Lowering one would squeeze its windows. Hills are lowered
 // point by point, or neighbours would come apart: they have no walls in between.
 float most=column.z==2.?max(level(),slope(p.xy)):top(column.z>0.?column.xy:p.xy);
 sunk=casting||upright?0.:max(0.,p.z-most);
 vec4 at=project(vec3(p.xy,p.z-sunk));
 // What was highest stays on top.
 at.z-=sunk*8e-7;
 return at;
}
void main(){
 column=vec3(0.);base=-1e3;`);
        edit('cityVertex', 'vertex=modelData(index);', `vertex=modelData(index);base=pose.z;
   int corner=index-gl_VertexID%3*2;
   vec3 a=modelData(corner).xyz,b=modelData(corner+2).xyz,c=modelData(corner+4).xyz,n=cross(b-a,c-a);
   upright=abs(n.z)<.2*length(n);
   vec2 reach=max(max(abs(a.xy),abs(b.xy)),abs(c.xy)),middle=floor(pose.xy/32.)*32.+16.;
   // Up to a voxel past the tile, like the fins of tile 889 in citybuildings.cpp.
   if(max(reach.x,reach.y)<17.5 && distance(pose.xy,middle)<.1)column=vec3(middle,1.);
   else if(building(pose.xy)>0.)column=vec3(middle,3.);
   // The banks of the hills in citymodules.cpp, by their size and their grass or soil.
   vec2 page=floor(modelData(index+1).xy/vec2(80.,64.));
   if(reach==vec2(16.) && (page==vec2(2.,0.)||page==vec2(28.,1.)||page==vec2(29.,1.))){column.z=2.;upright=false;}`);
        edit('cityVertex', 'int dir=int(cell.w)&7;', `int dir=int(cell.w)&7;
 column=vec3(cell.xy*32.+16.,2.);`);
        const inputs = `in vec3 world;
in float sunk;
flat in vec3 column;
flat in float base;
uniform vec3 center;`;
        // Everything the cutaway leaves out is decided here. Shadows keep the whole building.
        // Only the depth passes need to know: the city then lights the pixels that are left.
        const cutaway = `#version 300 es
precision highp float;
precision highp sampler3D;
precision highp usampler3D;
${inputs}
uniform vec4 angle;
uniform sampler3D voxels;
uniform vec3 toward;${surface}
float shown(){return top(column.z>0.?column.xy:world.xy);}
uvec2 cell(usampler3D cells,vec3 at){return texelFetch(cells,clamp(ivec3(floor(at/vec3(32,32,16))),ivec3(0),ivec3(99,99,9)),0).rg;}
// The value of the part that this surface belongs to. That is the cell just behind it, or the one
// in front when seen from inside. A model within one tile asks that tile, or its far wall would pass
// for the road behind it, and an underside must not pass for the roof below. The second value counts
// where the cutaway lowers a building, see closed() in citygl.cpp.
// Looks some voxels \`inward\` from the surface of a wide model.
uint part(usampler3D cells,float inward){
 bool low=shown()-drop<160.;
 vec3 back=world-.5*toward,front=world+.5*toward;
 if(column.z==1.){back=vec3(column.xy,world.z-.5);front=vec3(column.xy,world.z+.5);}
 if(column.z==3.)back.xy+=clamp(column.xy-back.xy,-inward,inward);
 back.z=max(back.z,base+.01);
 uvec2 value=cell(cells,back);
 if((low?value.g:value.r)==0u)value=cell(cells,front);
 return low?value.g:value.r;
}
// The same for what fades, whose values start at \`least\`. A wide model fades as one, but its walls
// and awnings may lie in the cells of the road or grass beside it, up to 21 voxels from its parts.
uint hazy(usampler3D cells,uint least){
 uint value=part(cells,4.);
 for(float inward=8.;column.z==3. && value<least && inward<=32.;inward*=2.)value=part(cells,inward);
 return value;
}
bool leftOut(){
 if(column.z==2.)return false;
 if(sunk==0.)return world.z>shown()+.01;
 // Halls and domes are hollow, and keep their roofs.
 if(building(column.z>0.?column.xy:world.xy)>0.)return false;
 // A tube, a tree or a lamp over open ground would only cover the street. Low walls
 // around the lots reach up to 30 and have nothing below them.
 return world.z>30.1 && textureLod(voxels,vec3(world.xy/3200.,2.5/24.),0.).r>.5 &&
        textureLod(voxels,vec3(world.xy/3200.,3.5/24.),0.).r<.25;
}`;
        shaders.cityDepth = `${cutaway}
uniform usampler3D gone;
uniform bool pierced;
void main(){
 if(pierced && (part(gone,0.)==2u || hazy(gone,3u)==3u))discard; // gone, or faded and drawn later
 if(leftOut())discard;
}`;
        // The parts that fall together, by the same rule.
        shaders.cityFallen = `${cutaway}
uniform usampler3D cells;
uniform uint wanted;
void main(){
 if((drop==0.?hazy(cells,2u):part(cells,0.))!=wanted || leftOut())discard; // see haze() and fall()
}`;
        edit('cityFragment', 'in vec3 world;', `${inputs}${surface}`);
        // A faded model no longer covers what stands beside it. Without this the end of a wall next
        // to a faded gate stays as dark as if the gate were still against it.
        edit('cityFragment', 'vec3 relight(', `uniform highp usampler3D gone;
uniform bool pierced;
float stands(vec3 q){
 return pierced && texelFetch(gone,clamp(ivec3(q*vec3(100,100,12)),ivec3(0),ivec3(99,99,9)),0).r==3u?0.:1.;
}
vec3 relight(`);
        edit('cityFragment', 'texture(voxels,q).r', 'texture(voxels,q).r*stands(q)');
        edit('cityFragment', 'textureLod(voxels,q+vec3(0,0,.075),1.).r', '$&*stands(q+vec3(0,0,.075))');
        // A wide model meets the slope in one plain face with a line for each storey.
        edit('cityFragment', ' color=vec4(rgb,1.);', ` if(sunk>0. && column.z==0. && slope(world.xy)>level()){
  float storey=abs(fract((world.z-sunk)/16.)-.5)*16.;
  rgb=(vec3(.29,.30,.33)+.07*smoothstep(7.,7.6,storey))*(1.-.6*night);
  surfaceInfo=vec4(0.);
 }
 color=vec4(rgb,1.);`);
        extra += '#define CITY_DEPTH\n';
        // What the live view never changes. A constant lets the compiler drop the code behind it.
        const fix = (glsl, constants) => {
            for (const [name, value] of Object.entries(constants)) {
                const line = new RegExp(`^uniform (\\w+) ([\\w,]*\\b${name}\\b[\\w,]*);$`, 'm');
                if (!line.test(glsl)) throw Error(`Missing uniform ${name}`);
                glsl = glsl.replace(line, (_, type, names) => {
                    const rest = names.split(',').filter((other) => other !== name);
                    return `const ${type} ${name}=${value};` + (rest.length ? `\nuniform ${type} ${rest};` : '');
                });
            }
            return glsl;
        };
        const constants = { style: 0, flight: false, traffic: false };
        shaders.cityVertex = fix(
            shaders.cityVertex.replace('#version 300 es', '$&\ninvariant gl_Position;'),
            constants,
        );
        shaders.cityFragment = fix(shaders.cityFragment, {
            ...constants,
            lighting: true,
            upscale: true,
            unpainted: false,
            passView: 0,
            blastCount: 0,
            beacon: 'vec2(-1e6)',
        });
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

// Write the four craft and the cockpit of the native City as C++ at build time.
// The hulls come from legacy-craft.glb and their paint from old-craft.js.
import {readFileSync, writeFileSync} from 'node:fs';
import {join} from 'node:path';
import {paint} from './city-explorer/models/old-craft.js';
import {parse} from './city-explorer/models/validate.mjs';

const [, , root, output, controls] = process.argv;
const read = name => readFileSync(join(root, name), 'utf8');
const renderer = read('renderer.js');
const part = name => renderer.match(new RegExp('const '+name+'\\s*=\\s*`([^`]*)`'))[1];
const sunlight = part('sunlight'), projection = part('projection');
// The fog of the city. The Alien Dimension, which has sites, is drawn only on the web.
const {haze} = Function('sites', renderer.match(/^const haze=.*$/m)[0]+'\nreturn {haze}')();
const vertexShader = `#version 300 es
 ${sunlight}
 ${projection}
 layout(location=0) in vec4 vertex;
 layout(location=1) in vec3 normal;
 uniform mat3 pose;
 uniform vec3 origin;
 out vec3 p,n,eye,world;
 flat out int material;
 void main(){
  p=vertex.xyz;material=int(vertex.w);
  n=pose*normal;
  world=origin+pose*p*vec3(1.,1.,sqrt(1.5));
  eye=flight?(center-world)*vec3(1.,1.,sqrt(2./3.)):vec3(angle.xy*angle.w,angle.z)*100.;
  gl_Position=project(world);
 }`;

const {json, bin} = parse(readFileSync(join(root, 'models/legacy-craft.glb')));
const values = (i, type, width) => {
 const {bufferView, count} = json.accessors[i], start = bin.byteOffset+json.bufferViews[bufferView].byteOffset;
 return new type(bin.buffer.slice(start, start+count*width*type.BYTES_PER_ELEMENT));
};
// Each range is the first corner and corner count of the full hull, then the
// first index and index count of its shorter list for slow devices.
const names = ['bike','valk','hawk','scout'], fleet = {}, corners = [], short = [];
for (const name of names) {
 const {mesh, extensions} = json.nodes.find(n=>n.name===name);
 const {attributes: a, indices} = json.meshes[mesh].primitives[0];
 const at = values(a.POSITION, Float32Array, 3), normal = values(a.NORMAL, Float32Array, 3), finish = values(a._FINISH, Float32Array, 1);
 const first = corners.length/7, offset = short.length, full = values(indices, Uint16Array, 1);
 for (const i of full) corners.push(...at.subarray(i*3,i*3+3), finish[i], ...normal.subarray(i*3,i*3+3));
 const less = json.meshes[json.nodes[extensions.MSFT_lod.ids[0]].mesh].primitives[0].indices;
 for (const i of values(less, Uint16Array, 1)) short.push(first+full.indexOf(i));
 fleet[name] = [first, full.length, offset, short.length-offset];
}
const literal = data => data.toString('hex').match(/.{1,128}/g).map(row=>'"'+row.replace(/../g,'\\x$&')+'"').join('\n');
writeFileSync(output, `constexpr char fleetVertex[] = R"GLSL(${vertexShader})GLSL";
constexpr char fleetFragment[] = R"GLSL(#version 300 es
${paint})GLSL";
constexpr char movingFragment[] = R"GLSL(${part('movingFS').replaceAll('${sunlight}',sunlight).replaceAll('${haze}',haze)})GLSL";
constexpr int models[][4] = {${names.map(n=>`{${fleet[n]}}`)}};
constexpr char vertices[] = ${literal(Buffer.from(new Float32Array(corners).buffer))};
constexpr char indices[] = ${literal(Buffer.from(new Uint32Array(short).buffer))};\n`);

const template = read('explore.template');
const svg = template.match(/id="cockpit"[^>]*>\s*(<svg[^]*?<\/svg>)/)[1]
 .replace('<svg ', '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" ')
 .replace(/(<g id="handles">[^]*?<\/g>)([^]*?)<\/svg>/, '$1<g id="console">$2</g></svg>')
 .replaceAll('<use href=', '<use xlink:href=');
if (!svg.includes('id="console"')) throw Error('Unknown cockpit layers');
const places = [...template.match(/id="go"[^>]*>([^]*?)<\/select>/)[1].matchAll(/<option value="([^"]+)">([^<]+)/g)];
const portraits=Function('return '+read('flight.js').match(/const portraits=(\{[^]*?\});/)[1])();
writeFileSync(controls, `constexpr char cockpitSVG[]=R"SVG(${svg})SVG";
constexpr std::pair<const char*,const char*> places[]={${places.map(([,k,v])=>`{"${k}",${JSON.stringify(v)}}`)}};
constexpr Portrait portraits[]={${names.map(n=>`{${JSON.stringify(portraits[n]).slice(1,-1)}}`)}};\n`);

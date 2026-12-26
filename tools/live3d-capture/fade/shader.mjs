// Print a baked shader: node shader.mjs HEADER NAME
import {readFileSync} from 'node:fs';
const t=readFileSync(process.argv[2],'utf8');
const m=t.match(new RegExp('char '+process.argv[3]+'\\[\\] = R"GLSL\\(([\\s\\S]*?)\\)GLSL"'));
console.log(m?m[1]:'none');

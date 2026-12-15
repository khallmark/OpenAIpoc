// Run the model portion of a trusted, locally assembled explorer against the native port.
// Pipe the private fixture and expected results directly to the test; never write game data.
import { loadModel } from './city-explorer/model.mjs';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const [, , htmlPath, test = 'build/bin/test_city_explorer'] = process.argv;
if (!htmlPath) throw Error('usage: node tools/check_city_explorer.mjs path/to/index.html [test_city_explorer]');
const load=loadModel(htmlPath);
function fixture({count,lots,layout,buf,rectangles,detailData,atlasWidth,atlasHeight,paint,instances,
                  detailHeight,height,shade,referenceShadows},number){
 const indices = new Uint8Array(768);
 for(let i=0;i<256;i++) indices[i*3]=i;
 const pixels=paint(indices);
 const rays=[];
 for(const {x,y} of instances.filter((_,i)=>i%97===0)){
  for(const [dx,dy] of [[0,0],[.5,-.25]]) rays.push(x,y,dx,dy,detailHeight(x,y,dx,dy));
 }
 const header=new Uint32Array([count,lots.length,rectangles.length/8,detailData.length/24,atlasWidth,atlasHeight,rays.length/5,number]);
 return [header,new Uint16Array(lots.flat()),layout,new Uint8Array(buf),rectangles,detailData,
         pixels.filter((_,i)=>i%4===0),height,shade,referenceShadows(),new Float64Array(rays)];
}
for(let number=1;number<=5;number++){
 console.log(`CITYMAP${number}`);
 const arrays=fixture(await load(number),number);
 const input=Buffer.concat(arrays.map(a=>Buffer.from(a.buffer,a.byteOffset,a.byteLength)));
 const result=spawnSync(test,['--compare-js'],{input,stdio:['pipe','inherit','inherit']});
 if(result.error)throw result.error;
 if(result.status!==0)process.exitCode=1;
}
if(!process.exitCode && process.env.CITY_CHROME_HEADLESS_SHELL){
 const result=spawnSync(process.execPath,[fileURLToPath(new URL('./check_city_pixels.mjs',import.meta.url)),
  htmlPath,test,process.env.CITY_CHROME_HEADLESS_SHELL],{stdio:'inherit'});
 if(result.error) throw result.error;
 process.exitCode=result.status ?? 1;
}

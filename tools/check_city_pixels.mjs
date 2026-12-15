// Compare the actual WebGL drawing buffer with native frames, before either UI
// composites its controls or background. Only use a trusted local private build.
import { mkdtempSync, readFileSync, rmSync, symlinkSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { dirname, resolve } from 'node:path';
import { createRequire } from 'node:module';

const puppeteer = createRequire(import.meta.url)('puppeteer-core');

const [, , htmlPath, executable, chrome, ...maps] = process.argv;
if (!chrome) throw Error('usage: node tools/check_city_pixels.mjs index.html test_city_explorer chrome-headless-shell [map ...]');
const html = readFileSync(htmlPath, 'utf8');
const ready = "$('loading').hidden=true;";
if (!html.includes(ready) || !html.includes('const [packed,lots]=')) throw Error('Expected the private five-map explorer');

// Run inside start() so that draw() and the WebGL state are the real viewer's.
function capture() {
 const encode = bytes => {
  let data = '';
  for (let i=0; i<bytes.length; i+=32768) data+=String.fromCharCode(...bytes.subarray(i,i+32768));
  return btoa(data);
 };
 window.fixture = () => ({number,count,lots,layout:encode(new Uint8Array(layout.buffer)),catalog:encode(new Uint8Array(buf))});
 window.frame = ([place,mode,dusk,lit]) => {
  if (place==='reverse') {
   fit=false; X=2630; Y=478; Z=60; angle=226.8*rad; tilt=28.98*rad; s=innerHeight/226*1.45**2;
  } else jump(place);
  clearTimeout(settle);
  setMode(mode);
  for (const [id,on] of [['dusk',dusk],['lighting',lit]])
   if (($(id).getAttribute('aria-pressed')==='true')!==on) $(id).click();
  clearTimeout(settle);
  draw();
  const pixels=new Uint8Array(city.width*city.height*4);
  gl.readPixels(0,0,city.width,city.height,gl.RGBA,gl.UNSIGNED_BYTE,pixels);
  if(gl.getError()!==gl.NO_ERROR || gl.isContextLost()) throw Error('WebGL readback failed');
  return {camera:[X,Y,Z,angle/rad,tilt/rad,s*devicePixelRatio,mode,+dusk,+lit],pixels:encode(pixels)};
 };
}

// Linux binaries link the versioned system names. Resolve them to the same
// ANGLE and SwiftShader build as Chrome for this process only.
function render(input, length) {
 const libs=dirname(resolve(chrome));
 const aliases=mkdtempSync(resolve(dirname(executable),'city-angle-'));
 try {
  for(const [lib,version] of [['libEGL.so',1],['libGLESv2.so',2]])
   symlinkSync(resolve(libs,lib),resolve(aliases,`${lib}.${version}`));
  // ANGLE also opens its companion libraries relative to the loaded EGL path.
  for(const lib of ['libGLESv2.so','libvk_swiftshader.so','libvulkan.so.1','vk_swiftshader_icd.json'])
   symlinkSync(resolve(libs,lib),resolve(aliases,lib));
  const result=spawnSync(executable,['--render-js'],{input,maxBuffer:length,
   stdio:['pipe','pipe','inherit'],env:{...process.env,ANGLE_DEFAULT_PLATFORM:'swiftshader',
    LD_LIBRARY_PATH:[aliases,libs,process.env.LD_LIBRARY_PATH].filter(Boolean).join(':')}});
  if(result.error)throw result.error;
  if(result.status!==0 || result.stdout.length!==length)throw Error('Native readback failed');
  return result.stdout;
 } finally {rmSync(aliases,{recursive:true,force:true})}
}

const width=1280, height=720, bytes=width*height*4;
for(const number of maps.length ? maps.map(Number) : [1,2,3,4,5]) {
 if(!Number.isInteger(number)||number<1||number>5)throw Error('Expected CITYMAP number 1 through 5');
 const cases=[['center',0,false,true],['terminal',0,true,true]];
 if(number===1) cases.push(...[1,2,3,4].map(i=>['center',i,false,true]),
  ['57',0,false,true],['reverse',0,false,true],['reverse',0,true,true],
  ['ramp',0,false,true],['ramp',0,false,false],['ramp',1,true,false],['all',0,false,true]);
 const browser=await puppeteer.launch({executablePath:resolve(chrome),headless:'shell',pipe:true,
  defaultViewport:{width:width/2,height:height/2,deviceScaleFactor:2},
  args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 const frames=[], cameras=[];
 let fixture;
 try {
  const page=await browser.newPage();
  await page.setContent(html.replace('start(+district.value)',`start(${number})`)
   .replace(ready,()=>`${ready} (${capture})();`));
  await page.waitForFunction('window.frame!==undefined',{timeout:90000});
  fixture=await page.evaluate(()=>window.fixture());
  if(fixture.number!==number)throw Error('Map selection changed');
  for(const settings of cases){
   const {camera,pixels}=await page.evaluate(settings=>window.frame(settings),settings);
   const data=Buffer.from(pixels,'base64');
   if(data.length!==bytes || !data.some(Boolean)) throw Error('Invalid browser frame');
   cameras.push(...camera);
   frames.push(data);
  }
 } finally {await browser.close()}
 const {count,lots,layout,catalog}=fixture;
 const input=Buffer.concat([new Uint32Array([count,lots.length,cases.length,width,height]),
  new Uint16Array(lots.flat()),Buffer.from(layout,'base64'),Buffer.from(catalog,'base64'),
  new Float64Array(cameras)].map(a=>Buffer.from(a.buffer,a.byteOffset,a.byteLength)));
 const output=render(input,bytes*cases.length);
 for(const [i,reference] of frames.entries()){
  const actual=output.subarray(i*bytes,(i+1)*bytes);
  let wrong=0,total=0,peak=0;
  for(let y=0;y<height;y++)for(let x=0;x<width;x++){
   const a=4*(y*width+x), b=4*((height-1-y)*width+x);
   let delta=0;
   for(let c=0;c<4;c++){
    const d=Math.abs(actual[a+c]-reference[b+c]);
    total+=d;delta=Math.max(delta,d);
   }
   if(delta){
    if(!wrong)console.error(`First difference at (${x},${y}): JS ${[...reference.subarray(b,b+4)]}, C++ ${[...actual.subarray(a,a+4)]}`);
    wrong++;
   }
   peak=Math.max(peak,delta);
  }
  console.log(`CITYMAP${number} ${cases[i].join('/')} ${wrong}/${width*height} different, max ${peak}, total ${total}`);
  if(wrong)process.exitCode=1;
 }
}

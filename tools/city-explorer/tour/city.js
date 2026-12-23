// The tour on the city page. Another city is another page.
import {mountTour} from './tour.js';

const rad=Math.PI/180;

/** `host` is what the page lends: its number, landmarks, camera and settings. */
export function mountCityTour(host){
 const {url}=host,seconds=(shot,tick)=>(shot.stage.fromTick+tick)/144,still=matchMedia('(prefers-reduced-motion: reduce)');
 // The camera depends on the shot, the tick and the window size alone.
 /** A key as [x, y, z, yaw, pitch, width, height]. The whole city has no width. */
 function look({whole,landmark,zoom=1}){
  if(whole)return [1600,1600,26,30,27];
  const [x,y,z,w,h,yaw,pitch]=host.views[landmark];
  return [x,y,z,yaw,pitch,w/zoom,h/zoom];
 }
 const frame=([x,y,z,yaw,pitch,w,h])=>[x,y,z,yaw*rad,pitch*rad,w?Math.min(innerWidth/w,innerHeight/h):host.fitScale(yaw*rad,pitch*rad)];
 const paths=new Map();
 /** One smooth line through the keys, measured so that the speed stays even. */
 function path(scene){
  if(paths.has(scene))return paths.get(scene);
  const keys=scene.camera.keys.map(look),place=[],angle=[],size=[],steps=64;
  for(let i=1;i<keys.length;i++)for(const k of [3,4])keys[i][k]=keys[i-1][k]+((keys[i][k]-keys[i-1][k]+540)%360+360)%360-180;
  for(let i=0;i<keys.length-1;i++)for(let j=i?1:0;j<=steps;j++){
   const u=j/steps,[a,b,c,d]=[-1,0,1,2].map(n=>keys[Math.max(0,Math.min(keys.length-1,i+n))]);
   const at=(k,f=v=>v)=>{
    const [p,q,r,t]=[a,b,c,d].map(key=>f(key[k]));
    return .5*(2*q+(r-p)*u+(2*p-5*q+4*r-t)*u*u+(3*q-p-3*r+t)*u*u*u);
   };
   place.push(at(0),at(1),at(2));angle.push(at(3),at(4),0);
   size.push(Math.exp(at(5,Math.log)),Math.exp(at(6,Math.log)),0);
  }
  const {d,length}=host.trace(place);
  const line=u=>[...host.along({points:place,d},u*length),...host.along({points:angle,d},u*length).slice(0,2),...host.along({points:size,d},u*length).slice(0,2)];
  paths.set(scene,line);
  return line;
 }
 const framed=new Map();
 /** One of the battle's own views, worked out once for each window size. */
 function battleView(name){
  const key=`${name} ${innerWidth} ${innerHeight}`;
  if(!framed.has(key))framed.set(key,host.battleView(name));
  return framed.get(key);
 }
 function camera(scene,tick){
  if(scene.stage)return battleView(scene.camera.keys.findLast(key=>key.tick<=tick).battle);
  const {move,keys,turn=0}=scene.camera,u=Math.min(1,tick/scene.ticks);
  // Cuts replace movement for a viewer who asked for less of it.
  if(still.matches)return frame(look(keys[Math.min(keys.length-1,Math.floor(u*keys.length))]));
  if(move==='even')return frame(path(scene)(u));
  const key=look(keys[0]);
  key[3]+=turn*(u-.5);
  return frame(key);
 }
 return mountTour({
  view:'city',root:'./',params:url.searchParams,button:host.button,takeover:'#district',
  carry:host.carry,camera,place:host.place,pose:host.pose,busy:host.busy,clear:host.clear,
  write(){url.hash='';history.replaceState(null,'',url)},
  caption:shot=>`${host.name(shot.map)} · ${shot.title}`,
  here:shot=>shot.view==='city'&&shot.map===host.number,
  async open(shot){
   const missing=shot.camera.keys.find(key=>key.landmark&&!host.views[key.landmark]);
   if(missing)return `there is no landmark ${missing.landmark} on this map`;
   // Sprites arrive after the page when the viewer has chosen them.
   while(!host.ready())await new Promise(requestAnimationFrame);
   framed.clear();
   if(!shot.stage){host.stage(null);return 'ready'}
   if(host.locked())return 'Sprites and Compare cannot show a battle';
   return await host.stage(shot.stage.seed)?'ready':'the craft could not be loaded';
  },
  show(shot,tick){if(shot.stage)host.seek(seconds(shot,tick))},
  state:(shot,tick)=>shot.stage?host.battleState(seconds(shot,tick)):{},
  home:()=>({view:'city',map:host.number,pose:host.pose(),fit:host.fit()}),
  back:home=>host.place(home.pose,home.fit)
 });
}

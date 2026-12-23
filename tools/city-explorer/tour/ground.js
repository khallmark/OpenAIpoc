// The tour on the battle map page. Every map loads into this one page.
import {mountTour} from './tour.js';

const rad=Math.PI/180,TILE=24,FLOOR=20;
// 'battle' is the game's own camera: a tile 48 pixels wide, from 30 degrees up.
const FRAMES={wide:{pitch:30},close:{zoom:2.4,pitch:28},battle:{zoom:1,pitch:30}};

/** `host` is what the viewer lends: its map, camera, loader and settings. */
export function mountGroundTour(host){
 const {canvas,view}=host,still=matchMedia('(prefers-reduced-motion: reduce)');
 let entry=0;

 /** The part of the canvas above the playback strip: its height and centre. */
 function clear(){
  const area=canvas.getBoundingClientRect(),strip=document.getElementById('tour').getBoundingClientRect();
  const height=Math.max(80,(strip.height?strip.top-10:area.bottom)-area.top);
  return {height,shift:(height-area.height)/2};
 }
 /** The map's middle on this floor, or a tile, in the map's own units. */
 function point({at},level){
  const [w,h]=host.map().size,[x,y]=at??[w/2,h/2];
  return [x*TILE,y*TILE,(level-(at?1:.5))*FLOOR+(at?9:0)];
 }
 // The camera depends on the shot, the tick, the map and the window size alone.
 function camera(shot,tick){
  const {keys,turn=0}=shot.camera,k=Math.max(0,keys.findLastIndex(key=>(key.tick??0)<=tick)),key=keys[k];
  const from=key.tick??0,until=keys[k+1]?.tick??shot.ticks,u=Math.min(1,(tick-from)/(until-from));
  const {zoom,pitch}=FRAMES[key.frame],[w,h]=host.map().size,{height,shift}=clear();
  const wide=()=>Math.min((canvas.clientWidth-(canvas.clientWidth>770?180:24))/((w+h)*TILE),(height-40)/((w+h)*TILE/2+shot.floor*40));
  const pose=host.aim(point(key,shot.floor),zoom??wide(),(45+(still.matches?0:turn*(u-.5)))*rad,pitch*rad);
  pose.y+=shift;
  return [pose.yaw,pose.pitch,pose.x,pose.y,pose.zoom];
 }
 return mountTour({
  view:'battle',root:'../',params:host.params,button:host.button,takeover:'#tileset,#layout,#prev,#next',
  carry:host.carry,write:host.write,camera,busy:()=>false,clear:host.clear,
  place([yaw,pitch,x,y,zoom]){host.look({yaw,pitch,x,y,zoom})},
  // The viewer rescales pan and zoom together when the window changes size.
  pose:()=>[view.yaw,view.pitch,view.x/view.zoom,view.y/view.zoom,view.level],
  caption:shot=>`${host.set(shot.map)?.title ?? shot.map}${shot.title ? ` · ${shot.title}` : ''}`,
  note:()=>host.params.get('mode')==='filled'?'Battle maps have no Filled style, so this is 3D.':'',
  here:shot=>shot.view==='battle',
  async open(shot){
   const mine=++entry,set=host.set(shot.map);
   if(!set)return 'this site does not have the map';
   if(host.set().id!==set.id||host.layout()!==shot.layout){
    // Loading ends the same way whether the map arrived, failed or was cancelled.
    await host.load(set,shot.layout,shot.floor);
    if(mine!==entry)return 'another shot came first';
    if(host.set().id!==set.id||host.layout()!==shot.layout)return 'the map did not load';
   }
   const map=host.map();
   if(shot.expect&&String(map.size)!==String(shot.expect.size))return `the map is ${map.size.join(' × ')} tiles, not ${shot.expect.size.join(' × ')}`;
   if(!map.occupied.has(shot.floor))return `floor ${shot.floor} is empty`;
   if(view.level!==shot.floor)host.floor(shot.floor);
   return 'ready';
  },
  show(){},
  state:()=>({map:host.set().id,floor:view.level}),
  prefetch(shot){const set=host.set(shot.map);if(set&&set.id!==host.set().id)fetch(host.file(set)).then(r=>r.arrayBuffer()).catch(()=>{})},
  home:()=>({view:'battle',map:host.set().id,layout:host.layout(),floor:view.level,pose:{yaw:view.yaw,pitch:view.pitch,...host.framing()}}),
  async back({map,layout,floor,pose}){
   const mine=++entry,set=host.set(map);
   if(host.set().id!==set.id||host.layout()!==layout)await host.load(set,layout,floor);
   if(mine!==entry)return;
   if(view.level!==floor)host.floor(floor);
   host.reframe(pose);
  }
 });
}

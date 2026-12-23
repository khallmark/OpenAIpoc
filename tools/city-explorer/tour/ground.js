// The tour on the battle map page. Every map loads into this one page.
import {mountTour} from './tour.js';

const rad=Math.PI/180,TILE=24,FLOOR=20;
// 'battle' is the game's own camera: a tile 48 pixels wide, from 30 degrees up.
const FRAMES={wide:{pitch:30},close:{zoom:2.4,pitch:28},battle:{zoom:1,pitch:30}};

/** `host` is what the viewer lends: its map, camera, loader and settings. */
export function mountGroundTour(host){
 const {canvas,view}=host,still=matchMedia('(prefers-reduced-motion: reduce)');
 const seconds=(shot,tick)=>(shot.stage.fromTick+tick)/144;
 let entry=0;

 /** The part of the canvas above the playback strip: its height and centre. */
 function clear(){
  const area=canvas.getBoundingClientRect(),strip=document.getElementById('tour').getBoundingClientRect();
  const height=Math.max(80,(strip.height?strip.top-10:area.bottom)-area.top);
  return {height,shift:(height-area.height)/2};
 }
 /** The map's middle on this floor, a tile, a soldier or a blast, in the map's own units. */
 function point({at},level){
  const battle=host.timeline();
  if(at?.actor!==undefined)return battle.units[at.actor].at;
  if(at?.blast!==undefined)return battle.blasts[at.blast].at;
  const [w,h]=host.map().size,[x,y]=at??[w/2,h/2];
  return [x*TILE,y*TILE,(level-(at?1:.5))*FLOOR+(at?9:0)];
 }
 // The camera depends on the shot, the tick, the map and the window size alone.
 function camera(shot,tick){
  const {keys,turn=0}=shot.camera,k=Math.max(0,keys.findLastIndex(key=>(key.tick??0)<=tick)),key=keys[k];
  const from=key.tick??0,until=keys[k+1]?.tick??shot.ticks,u=Math.min(1,(tick-from)/(until-from));
  const {zoom,pitch}=FRAMES[key.frame],[w,h]=host.map().size,{height,shift}=clear();
  const wide=()=>Math.min((canvas.clientWidth-(canvas.clientWidth>770?180:24))/((w+h)*TILE),(height-40)/((w+h)*TILE/2+shot.floor*40));
  const pose=host.aim(point(key,shot.floor),key.zoom??zoom??wide(),(45+(still.matches?0:turn*(u-.5)))*rad,pitch*rad);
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
   if(!shot.stage){host.stage(null);return 'ready'}
   if(['classic','compare'].includes(view.mode))return 'Sprites and Compare cannot show a battle';
   // The models arrive after the map, and shots leave from their weapons.
   // Without them the page shows only the intact map.
   const models=await host.figures();
   if(mine!==entry)return 'another shot came first';
   if(!models)return 'the soldiers could not be loaded';
   if(!host.stage(shot.stage.seed))return 'this floor has no room for a battle';
   const last=Math.max(...shot.camera.keys.map(({at})=>at?.blast??-1));
   return last<host.timeline().blasts.length?'ready':`the battle has no blast ${last}`;
  },
  show(shot,tick){if(shot.stage)host.seek(seconds(shot,tick))},
  state(shot,tick){
   const place={map:host.set().id,floor:view.level};
   if(!shot.stage)return place;
   const t=seconds(shot,tick),battle=host.timeline(),now=host.sample(t);
   return {...place,events:battle.shots.filter(s=>s.fire<=t).map(s=>`${s.weapon} by ${s.unit} at ${s.fire.toFixed(3)}`),blasts:battle.blasts.filter(b=>b.t<=t).length,
    removed:[...now.removed],actors:now.units.map(({at,aim,weapon,recoil,swing})=>({at,aim,weapon,recoil,swing})),
    effects:['sprites','beams','boxes','items','lights','scorch'].map(kind=>now[kind].length)};
  },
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

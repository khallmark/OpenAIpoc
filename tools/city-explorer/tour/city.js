// The Demo button opens this. It plays the tour's city shots with the page's
// own camera and never touches the viewer's settings. Another city is another
// page, so the address names the shot and this tab remembers the way back.
import {createPlayer} from './player.js';

const rad=Math.PI/180, KEPT='tour';
const icon=path=>`<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" stroke="none" d="${path}"/></svg>`;
const markup=`<style>
#tour{position:fixed;z-index:9;left:50%;bottom:var(--edge);transform:translateX(-50%);display:grid;grid-template-columns:auto auto auto minmax(190px,1fr) auto auto;align-items:center;gap:2px;width:620px;max-width:calc(100% - 20px);white-space:nowrap}
#tour[hidden]{display:none}
#tour button{padding:0 11px}#tour .icon{width:38px;padding:0;display:grid;place-items:center}#tour svg{width:18px;height:18px;margin:0}
#tour #tourPlay{min-width:88px;background:var(--ice);color:#0d2535}
#tour div{min-width:0;padding:0 10px}#tour p{display:flex;justify-content:space-between;gap:10px;margin:0 0 5px;font-size:13px}#tour p span{overflow:hidden;text-overflow:ellipsis}#tour p small{font-size:12px;color:#a9c0d1}
#tour progress{display:block;width:100%;height:4px;appearance:none;border:0;border-radius:2px;overflow:hidden;background:#24415a}#tour progress::-webkit-progress-bar{background:#24415a}#tour progress::-webkit-progress-value{background:var(--ice)}#tour progress::-moz-progress-bar{background:var(--ice)}
#tour.ended :is(#tourSkip,#tourReplay){visibility:hidden}
:is(.fighting,.airborne) #tour,.touring :is(#hint,#weapons){display:none}
@media(max-width:1040px){.touring footer{display:none}}
@media(max-width:600px){#tour{grid-template-columns:auto auto auto 1fr auto}#tour div{grid-area:1/1/2/-1;padding:5px 6px}#tour #tourReplay{justify-self:end}#tour button{min-height:42px}}
</style>
<button id="tourBack" class="icon" aria-label="Previous shot" title="Previous shot (←)">${icon('M5 5h3v14H5zM20 5v14L9 12z')}</button
><button id="tourPlay" title="Play or pause (Space)">Play</button
><button id="tourSkip" class="icon" aria-label="Next shot" title="Next shot (→)">${icon('M16 5h3v14h-3zM4 5l11 7L4 19z')}</button
><div><p><span role="status"></span><small></small></p><progress max="1" value="0" aria-label="Tour progress"></progress></div
><button id="tourReplay" title="Start the tour again with your settings">Replay</button
><button id="tourLeave" title="Go back to where you were (Esc)">Leave</button>`;

/**
 * `city` is this page: its number, landmarks, camera and settings.
 * Returns {start, tour, player, camera, report}.
 */
export async function mountTour(city){
 const response=await fetch(new URL('showcase.json',import.meta.url));
 if(!response.ok)throw Error('The tour could not be loaded.');
 const tour=await response.json(),player=createPlayer(tour),report=[];
 const {url}=city,search=url.searchParams,still=matchMedia('(prefers-reduced-motion: reduce)');
 const length=tour.scenes.reduce((sum,scene)=>sum+scene.ticks,0);
 const strip=Object.assign(document.createElement('div'),{id:'tour',className:'bar',hidden:true,innerHTML:markup});
 strip.setAttribute('role','group');strip.setAttribute('aria-label','Demo tour');
 const find=name=>strip.querySelector(name),play=find('#tourPlay'),label=find('span'),count=find('small'),bar=find('progress');
 let open=false,home=null,shown=null,last=0,looping=false;

 // --- Camera: a pure function of the shot, the tick and the window size.
 /** A key as [x, y, z, yaw, pitch, width, height]. The whole city has no width. */
 function look({whole,landmark,zoom=1}){
  if(whole)return [1600,1600,26,30,27];
  const [x,y,z,w,h,yaw,pitch]=city.views[landmark];
  return [x,y,z,yaw,pitch,w/zoom,h/zoom];
 }
 const frame=([x,y,z,yaw,pitch,w,h])=>[x,y,z,yaw*rad,pitch*rad,w?Math.min(innerWidth/w,innerHeight/h):city.fitScale(yaw*rad,pitch*rad)];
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
  const {d,length}=city.trace(place);
  const line=u=>[...city.along({points:place,d},u*length),...city.along({points:angle,d},u*length).slice(0,2),...city.along({points:size,d},u*length).slice(0,2)];
  paths.set(scene,line);
  return line;
 }
 function camera(scene,tick){
  const {move,keys,turn=0}=scene.camera,u=Math.min(1,tick/scene.ticks);
  // Cuts replace movement for a viewer who asked for less of it.
  if(still.matches)return frame(look(keys[Math.min(keys.length-1,Math.floor(u*keys.length))]));
  if(move==='even')return frame(path(scene)(u));
  const key=look(keys[0]);
  key[3]+=turn*(u-.5);
  return frame(key);
 }

 // --- Playback
 const moved=()=>city.busy()||!shown||city.pose().some((v,i)=>Math.abs(v-shown[i])>1e-6);
 function show(){
  city.place(camera(player.scene,player.tick));
  shown=city.pose();
 }
 function paint(){
  const before=tour.scenes.slice(0,player.index).reduce((sum,scene)=>sum+scene.ticks,0);
  strip.classList.toggle('ended',player.ended);
  play.textContent=player.ended?'Play again':player.playing?'Pause':'Play';
  const text=player.ended?'End of the tour':`${city.name(player.scene.map)} · ${player.scene.title}`;
  if(label.textContent!==text)label.textContent=text;
  count.textContent=player.ended?'':`${player.index+1} of ${tour.scenes.length}`;
  bar.value=(before+player.tick)/length;
 }
 const keep=()=>sessionStorage.setItem(KEPT,JSON.stringify({home,playing:player.playing}));
 /** Show the player's current shot, in another city if need be. */
 function enter(){
  const {scene}=player;
  city.carry(search);
  for(const key of ['view','fit'])search.delete(key);
  url.hash='';search.set('tour',scene.id);
  if(scene.map!==city.number){
   keep();search.set('map',scene.map);
   // Replacing the page also lets the browser free the last city.
   location.replace(url);
   return;
  }
  history.replaceState(null,'',url);
  const missing=scene.camera.keys.find(key=>key.landmark&&!city.views[key.landmark]);
  report.push({id:scene.id,result:missing?'missing':'shown'});
  if(missing){
   console.warn(`Tour: ${scene.title} is not available. No landmark ${missing.landmark} on this map.`);
   player.skip();
   if(!player.ended)enter();else paint();
   return;
  }
  show();paint();
 }
 function loop(now){
  looping=false;
  if(!open||!player.playing)return;
  if(player.ready&&moved()){pause();return}
  const {index}=player;
  // The first frame of a shot is tick 0, however long its map took.
  if(player.ready)player.step((now-last)/1000);
  else player.ready=city.ready();
  last=now;
  if(player.index!==index)enter();
  else{show();paint()}
  run();
 }
 function run(){if(!looping&&open&&player.playing){looping=true;requestAnimationFrame(loop)}}
 function pause(){player.playing=false;paint()}
 function resume(){
  if(player.ended)player.open(0);
  city.clear();player.playing=true;last=performance.now();
  if(player.tick)show();else enter();
  paint();run();
 }
 /** Back and Skip keep playing, or stay paused, as they were. */
 function go(move){
  if(player.ended)player.playing=true;
  move();city.clear();
  if(player.ended){show();paint()}else enter();
  last=performance.now();run();
 }
 function start(id){
  if(open)return leave();
  open=true;
  const kept=id!==undefined&&JSON.parse(sessionStorage.getItem(KEPT)??'null');
  city.clear();
  // A tour opened from a link has no earlier view to go back to.
  home=kept?kept.home:id===undefined?{map:city.number,view:city.pose(),fit:city.fit()}:null;
  strip.hidden=false;document.body.classList.add('touring');city.button.setAttribute('aria-pressed','true');
  player.open(Math.max(0,tour.scenes.findIndex(scene=>scene.id===id)));
  player.playing=kept?kept.playing:true;
  enter();paint();run();play.focus({preventScroll:true});
 }
 /** Close the tour where it stands. */
 function release(){
  open=player.playing=false;
  strip.hidden=true;document.body.classList.remove('touring');city.button.setAttribute('aria-pressed','false');
  sessionStorage.removeItem(KEPT);search.delete('tour');history.replaceState(null,'',url);
 }
 function leave(){
  const back=home;
  city.clear();release();
  if(!back)return;
  if(back.map===city.number){city.place(back.view,back.fit);city.button.focus({preventScroll:true});return}
  city.carry(search);search.set('map',back.map);search.set('view',back.view.join(','));
  if(back.fit)search.set('fit','1');
  location.replace(url);
 }

 play.onclick=()=>player.playing?pause():resume();
 find('#tourBack').onclick=()=>go(player.back);
 find('#tourSkip').onclick=()=>go(player.skip);
 find('#tourReplay').onclick=()=>{player.playing=true;go(()=>player.open(0))};
 find('#tourLeave').onclick=leave;
 addEventListener('keydown',e=>{
  if(!open||city.busy()||e.altKey||e.ctrlKey||e.metaKey||e.target.closest?.('select,input,#divider'))return;
  if(e.key===' '&&e.target.closest?.('button,a,summary'))return;
  const act={' ':play.onclick,ArrowLeft:find('#tourBack').onclick,ArrowRight:find('#tourSkip').onclick,Escape:leave}[e.key];
  if(!act)return;
  e.preventDefault();e.stopImmediatePropagation();
  if(!e.repeat)act();
 },true);
 addEventListener('resize',()=>{if(open&&!player.playing&&shown&&!moved())show()});
 // Pan and Orbit hand the camera over. Any other change to it is seen in loop().
 document.addEventListener('click',e=>{
  if(!open)return;
  if(e.target.closest('#pan,#orbit'))pause();
  const link=e.target.closest('#places a');
  if(link&&!link.hasAttribute('aria-current')&&!(e.ctrlKey||e.metaKey||e.shiftKey))release();
 },true);
 document.body.append(strip);
 return {start,tour,player,camera,report};
}

// Draw the model library's craft in the city, the flight and the hangar, with the
// fittings the hangar names. Until they have loaded, or if they cannot, nothing is drawn.
function makeFleet(){
 const parts=Object.fromEntries(Object.keys(REMASTERED).map(key=>[key,{}]));
 const placed=[];
 return {...parts,placed,
  // Set the camera and light of every craft. `sceneLight` is a frame of
  // scene-light.js; without one, craft keep the light of the hangar.
  view:values=>remastered?.view(values),
  // `who` is the craft itself: it keeps its level of detail between frames.
  place(part,[x,y,z,a],roll,pitch,size=1,who=part){
   const model=remastered?.models.get(part);
   if(!model)return;
   if(hangar.hidden)placed.push({x,y,z});
   const u=Math.cos(a),v=Math.sin(a),c=Math.cos(roll),s=Math.sin(roll),b=Math.cos(pitch),t=Math.sin(pitch);
   remastered.draw(model,[x,y,z],[u*c-v*s*t,v*c+u*s*t,-s*b,-v*b,u*b,t,u*s+v*c*t,v*s-u*c*t,c*b].map(v=>v*size),who);
  }};
}
// The city multiplies its paint by a frame's colours as they are shown on the
// screen. The library's models add light in linear colours, so convert the
// shaded and the sunlit level. After dark, street lamps light them from below.
function craftLight(frame){
 const linear=c=>c**2.2,sky=frame.sky.map(linear);
 return {...frame,sky,sunColor:frame.sunColor.map((c,i)=>linear(frame.sky[i]+c)-sky[i]),
  ground:sky.map((c,i)=>c*.38+frame.night*[.075,.058,.036][i])};
}
let remastered,arriving=false;
const REMASTERED={bike:'Hoverbike',valk:'Valkyrie Interceptor',hawk:'Hawk Air Warrior',scout:'Alien Scout'};
async function remaster(fleet){
 const restore=()=>gl.useProgram(activeProgram);
 const [{T:{Box3,Matrix4,Vector3},load,attach},{createPen},{openEffects,devices},{perspective},rows]=await Promise.all([import('./models/stage.js'),import('./models/live.js'),import('./models/effects.js'),import('./models/tiers.js'),
  fetch('models/checklist.json').then(r=>r.json())]);
 const createEffects=await openEffects(e=>console.warn('Craft fly without flames, flashes and shields.',e));
 const finished=rows.filter(r=>r.model&&r.state!=='blockout'),named=new Map(finished.map(r=>[r.name,r.model])),models=new Map();
 const pen=createPen(gl,{project:sunlight+projection,finish:`
 uniform float moonlight;
 uniform bool dusk,flight;
 uniform vec3 center;
 vec3 finish(vec3 rgb,vec3 n,vec3 world){
  // The scene's own light already carries the hour.
  if(!staged){
   if(dusk)rgb*=vec3(1.,.81,.79);
   // Moonlight tints what it falls on, not what shines by itself.
   rgb=mix(rgb,rgb*vec3(.64,.77,.94),moonlight*(1.-min(1.,max(glow.r,glow.g))));
  }
  vec3 mist=mix(${haze},${nightHaze},moonlight);
  float far=flight?length((center-world)*vec3(1.,1.,sqrt(2./3.))):0.;
  return mix(rgb,mist,smoothstep(230.,820.,far));
 }`});
 async function fitted(name,pods=[]){
  const open=n=>load(named.get(n),'models/glb/');
  const craft=await open(name),left=await Promise.all(pods.filter(p=>named.has(p)).map(open)),carried=[...left];
  for(const [slot,fits] of Object.entries(craft.info.slots??{})){
   const k=left.findIndex(p=>p.info.fits===fits);
   if(k>=0){const [pod]=left.splice(k,1);if(!craft.info.hidden?.includes(slot))attach(craft,slot,pod,'mount')}
  }
  const size=new Box3().setFromObject(craft.root).getSize(new Vector3());
  // Where the first item fires from, in this file's axes.
  const tip=carried[0]?.root.parent&&carried[0].root.getObjectByName('muzzle')?.getWorldPosition(new Vector3());
  const effects=createEffects(craft,carried);
  return {...pen.upload(craft.root),radius:size.length()*.56,effects,muzzle:tip&&[-tip.x,tip.z,tip.y]};
 }
 // `device` is one more item for every craft, such as a cloak. A craft that
 // cannot be loaded keeps what it had and does not hold back the others.
 let fitting=0;
 async function outfit(device){
  const mine=++fitting,next=await Promise.all(Object.entries(REMASTERED).map(async([key,name])=>
   [fleet[key],await fitted(name,[...portraits[key][3].split(' · '),...device?[device]:[]]).catch(e=>console.warn(`${name} could not be loaded.`,e))]));
  for(const [part,craft] of next){
   if(!craft)continue;
   const old=mine===fitting?models.get(part):craft;
   if(mine===fitting)models.set(part,craft);
   if(old)pen.release(old);
  }
 }
 await outfit();
 // Lend a craft other equipment. Returns the model once it has loaded, and
 // calls `ready` when it does. Without a craft, everything goes back.
 let loan,own;
 function lend(key,name,pods,ready){
  if(own){const [part,model]=own;model?models.set(part,model):models.delete(part);own=null}
  if(!key)return;
  const id=[name,...pods].join();
  if(loan?.id!==id){
   if(loan)loan.model?pen.release(loan.model):loan.stale=true;
   const mine=loan={id};
   fitted(name,pods).then(model=>{if(mine.stale)return pen.release(model);mine.model=model;ready()},
    e=>{mine.error=e;ready()});
  }
  if(loan.error)throw Error(`${pods[0]} could not be loaded.`);
  if(!loan.model)return;
  fleet[key]??={};
  own=[fleet[key],models.get(fleet[key])];
  models.set(fleet[key],loan.model);
  return loan.model;
 }
 // Device pixels per unit at a craft's nearest point.
 let pixels=()=>Infinity;
 const held=new WeakMap();
 remastered={models,fitted,outfit,lend,upload:pen.upload,release:pen.release,
  devices:rows.filter(r=>devices.includes(r.model)).map(r=>r.name),
  others:finished.filter(r=>/craft|ships|vehicles$/.test(r.group)&&!Object.values(REMASTERED).includes(r.name)).map(r=>r.name),
  view({center,angle,flight,studio=false,sceneLight,scale,...rest}){
   const [a,b,t,c]=angle,k=Math.sqrt(2/3),half=scale[1]*gl.drawingBufferHeight/2;
   pixels=([x,y,z],radius)=>flight?perspective(half,-((x-center[0])*a+(y-center[1])*b)*c-(z-center[2])*k*t-radius):half;
   pen.use({...rest,scale,night:rest.moonlight,sceneLight:sceneLight?craftLight(sceneLight):null,center,angle,flight,squash:[1,1,k],ortho:!flight,
    eye:flight?[center[0],center[1],center[2]*k]:[a*c,b*c,t],
    sun:[-.539,.27,.798],sunColor:studio?[1.5,1.46,1.38]:[1.8,1.7,1.55],
    sky:studio?[.4,.43,.49]:[.34,.4,.48],ground:studio?[.17,.165,.165]:[.12,.115,.11]});
   restore();
  },
  // Shields mirror the city with these rays; see fields.js. Null stops it.
  trace:pen.fields.trace,
  // Move the fans, fire and lights of a craft; see models/effects.js.
  effects:part=>models.get(part)?.effects,
  // Library axes are X to port, Y up and the nose along Z.
  draw(model,at,p,who){
   if(!held.has(who))held.set(who,new WeakMap());
   // The pose also carries the size: ships grow as they leave the dimension gate.
   const r=Math.sqrt(1.5),[x,y,z]=at,size=Math.hypot(p[3],p[4],p[5]);
   pen.use({});
   pen.draw(model,new Matrix4().set(p[0],p[6],p[3],x, p[1],p[7],p[4],y, p[2]*r,p[8]*r,p[5]*r,z, 0,0,0,1),pixels(at,model.radius*size)*size,held.get(who),model.effects.cloak);
   restore();
  }};
}

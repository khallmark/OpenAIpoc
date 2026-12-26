// Old Toronto around Mega-Primus: the ruins from models/toronto/, their shadows and the ground.
// The game draws the same scenery in Live3D. Both paint it with wasteland.js.
function torontoShaders({wastelandGLSL,outsidePaint,hidingGLSL}){
 // Corners come in quarter units from the middle of the city, see toronto-bake.mjs.
 const place=`#version 300 es
${sunlight}
${projection}
layout(location=0) in vec3 corner;
layout(location=1) in vec2 land;
layout(location=2) in vec2 track;
uniform int outside;
out vec3 world,reach;
out vec2 uv;
out float open;
flat out vec4 tile;
void main(){
 world=outside==1?corner:vec3(1600.,1600.,16.)+corner*.25;
 uv=track/16.;open=land.x/255.;tile=vec4(0.,-3.,land.y,0.);
 if(outside==3){
  // Along the light, for ruinDepth.
  float high=corner.z*.25;
  gl_Position=vec4((world.xy-high*toSun.xy-1600.)/4096.,1.-high/500.,1.);
  return;
 }
 reach=world-center;gl_Position=project(world);
 // The land reaches further than the depth range of the city. Squeeze what is near its ends.
 float z=abs(gl_Position.z);
 if(!flight&&z>.9)gl_Position.z=sign(gl_Position.z)*(.9+.0999*(1.-exp((.9-z)*10.)));
}`;
 // What relight() in renderer.js does to a matte surface without windows.
 const light=`precision highp float;
precision highp int;
${sunlight}
uniform vec3 sceneSky,sceneKey,sceneSun,center;
uniform vec4 angle;
uniform highp sampler2DShadow sunDepth;
uniform highp sampler2D street;
uniform float night,wet;
uniform bool flight,dusk;
uniform vec3 horizon; // where the sky of a flight begins
in vec3 world;
in vec2 uv;
flat in vec4 tile;
layout(location=0) out vec4 color;
layout(location=1) out vec4 surfaceInfo;
${wastelandGLSL}
vec3 shade(vec3 paint,vec3 n,float ao){
 vec3 N=normalize(n+vec3(slope,0.)),p=lightSpace(world);
 float visible=.25*(textureOffset(sunDepth,p,ivec2(-1,0))+textureOffset(sunDepth,p,ivec2(1,0))+
                    textureOffset(sunDepth,p,ivec2(0,-1))+textureOffset(sunDepth,p,ivec2(0,1)));
 visible=sunlit(p,visible);
 vec3 eye=flight?normalize(center-world):normalize(vec3(angle.xy*angle.w,angle.z));
 vec3 sky=sceneSky+.09*N.z*(1.-night);
 float leaf=smoothstep(.015,.12,paint.g-max(paint.r,paint.b));
 float road=smoothstep(.68,.96,n.z)*(1.-smoothstep(20.,25.,world.z))*(1.-leaf);
 float metal=max(smoothstep(.45,.85,min(paint.r,paint.b)),smoothstep(.24,.52,paint.r-paint.b))*(1.-road)*(1.-leaf);
 float fresnel=pow(1.-clamp(dot(eye,N),0.,1.),3.),gloss=.68*metal;
 float shine=pow(max(0.,dot(N,normalize(eye+sceneSun))),mix(10.,56.,gloss));
 vec3 ray=reflect(-eye,N),horizon=mix(sky,vec3(.13,.19,.34),night);
 horizon+=sceneKey*(1.-night)*visible*pow(max(0.,dot(ray,sceneSun)),12.)*.35;
 vec3 rgb=paint*sky*ao+sceneKey*visible*(paint*max(0.,dot(N,sceneSun))+shine*(1.-night)*(.06+.55*gloss));
 rgb+=horizon*gloss*(.06+.46*fresnel)*(.65+.55*smoothstep(-.25,.32,ray.z));
 surfaceInfo=vec4(N*.5+.5,0.);
 return rgb;
}
vec3 fog(vec3 rgb){
 vec3 eye=normalize(vec3(angle.xy*angle.w,angle.z));
 float far=flight?length(center-world):max(0.,125.+dot(center-world,eye));
 float mist=1.-exp(-max(0.,far-75.)*(flight?.00166:.00021)*(1.+wet*1.45));
 vec3 haze=mix(dusk?vec3(.99,.66,.49):vec3(.67,.78,.86),${nightHaze},night);
 return mix(rgb,flight?mix(haze,horizon,smoothstep(600.,2600.,far)):haze,mist);
}`;
 const land=`#version 300 es
${light}
in float open;
in vec3 reach; // from the camera, where the numbers are small enough for an exact normal
void main(){
 vec3 normal=outside==1?vec3(0.,0.,1.):normalize(cross(dFdy(reach),dFdx(reach)));
 float pixel=length(fwidth(world.xy))*.7;
 // The windows of a wall sit at its direction times its place on the map, so round off the noise.
 vec3 paint=outside==1?wasteland(world.xy,pixel):ruin(round(normal*128.)/128.,max(length(fwidth(world))*.6,.001))*(tile.z<1.5?1.42:tile.z<3.5?1.18:1.);
 if(dusk)paint*=vec3(.68,.6,.82);
 color=vec4(fog(shade(paint,normal,outside==2&&tile.z<3.5?mix(.55,1.5,open):1.)),1.);
}`;
 // `thin` picks the parts that hide the city, or the others.
 const split=`uniform bool thin;
${hidingGLSL}
void main(){
 float hidden=hiding(world);
 if((hidden>.004)!=thin)discard;`;
 return {
  land:[place,land],
  veil:[place,land.replace('void main(){',split).replace(/1\.\);\n}$/,'thin?faint(hidden):1.);\n}')],
  veilDepth:[place,`#version 300 es
precision highp float;
in vec3 world;
uniform vec4 angle;
uniform sampler2D dryness;
${split}
}`],
  shadow:[place,`#version 300 es
void main(){}`],
  // Bare land inside the walls gets the same ground, and grass dries out next to it. This is laid
  // over the finished city from the city's own corners, so the city's shader stays as it is.
  dry:[vs,`#version 300 es
${light}
uniform highp sampler2D atlas;
void main(){
 vec3 normal=normalize(cross(dFdy(world),dFdx(world)));
 vec4 sampleColor=texture(atlas,uv/vec2(textureSize(atlas,0))),spot=vec4(0.,-2.,0.,0.);
 vec3 before=sampleColor.rgb;
 bool flat16=abs(world.z-16.)<.6&&normal.z>.9;
 if(flat16&&texelFetch(dryness,clamp(ivec2(world.xy/32.),ivec2(0),ivec2(99)),0).g>.5)spot.y=169.;
${outsidePaint.replaceAll('tile.','spot.').replace('if(outside>=2)','if(false)')}
 float change=plain?1.:smoothstep(.0,.05,distance(before,sampleColor.rgb));
 if(change<=0.)discard;
 if(plain&&dusk)sampleColor.rgb*=vec3(.68,.6,.82);
 vec3 rgb=shade(sampleColor.rgb,normal,1.);
 // The lamps along the roads, as in relight().
 ivec2 cell=ivec2(world.xy/8.);
 int lamps=textureSize(street,0).x/400;
 for(int i=0;i<lamps&&night>0.;i++){
  vec4 lamp=texelFetch(street,ivec2(cell.x*lamps+i,cell.y),0)*255.;
  if(lamp.w==0.)break;
  vec3 delta=vec3(vec2(cell)*8.+4.+(lamp.xy-128.)*.5,lamp.z)-world;
  float dist=length(delta),beam=smoothstep(.34,.95,delta.z/max(.01,dist));
  rgb+=night*vec3(1.,.66,.29)*(sampleColor.rgb+.07)*(1.-smoothstep(12.,35.,dist))*beam*(.13+.81*max(0.,dot(normal,normalize(delta))));
 }
 color=vec4(fog(rgb),change);
}`]};
}

// One GLB of toronto-bake.mjs: its corners, triangles and groups, unpacked.
async function readToronto(path,decoder){
 const response=await fetch(path);
 if(!response.ok)throw Error(`${path}: ${response.status}`);
 const data=await response.arrayBuffer(),length=new DataView(data).getUint32(12,true);
 const file=JSON.parse(new TextDecoder().decode(new Uint8Array(data,20,length))),start=28+length;
 const views=file.bufferViews.map(view=>{
  const packed=view.extensions?.EXT_meshopt_compression;
  if(!packed)return new Uint8Array(data,start+view.byteOffset,view.byteLength);
  const {count,byteStride,mode,byteOffset,byteLength}=packed,out=new Uint8Array(count*byteStride);
  decoder.decodeGltfBuffer(out,count,byteStride,new Uint8Array(data,start+byteOffset,byteLength),mode);
  return out;
 });
 const picture=file.images?.[0];
 const image=picture&&await createImageBitmap(new Blob([views[picture.bufferView]],{type:picture.mimeType}),{colorSpaceConversion:'none',premultiplyAlpha:'none'});
 const layers=new Map();
 for(const {primitives,extras} of file.meshes){
  const spot=file.accessors[primitives[0].attributes.POSITION],index=file.accessors[primitives[0].indices];
  let layer=layers.get(spot.bufferView);
  if(!layer){
   const indices=views[index.bufferView];
   layers.set(spot.bufferView,layer={corners:views[spot.bufferView],stride:file.bufferViews[spot.bufferView].byteStride,
    indices:new Uint32Array(indices.buffer,0,indices.length/4),groups:[]});
  }
  const parts=primitives.map(p=>({part:p.extras.part,first:(file.accessors[p.indices].byteOffset??0)/4,n:file.accessors[p.indices].count}));
  const [x,y,radius,high]=extras?.area??[0,0,1e5,1e3];
  layer.groups.push({x:1600+x,y:1600+y,radius,high:16+high,first:parts[0].first,n:parts.reduce((n,p)=>n+p.n,0),parts});
 }
 return {layers:[...layers.values()],image};
}

// Everything that stops a craft, for physics.js. Tracks and streets lie on the ground.
async function torontoSolids(layers){
 const solids=[];
 let start=performance.now();
 function add(part,{corners,stride,indices},first,n){
  const from=indices.subarray(first,first+n),seen=new Map(),points=[],own=new Uint32Array(n);
  const raw=new Int16Array(corners.buffer),step=stride/2,low=[1e9,1e9,1e9],high=[-1e9,-1e9,-1e9];
  for(let i=0;i<n;i++){
   let id=seen.get(from[i]);
   if(id===undefined){
    id=seen.size;seen.set(from[i],id);
    for(let j=0;j<3;j++){
     const v=raw[from[i]*step+j],at=[1600,1600,16][j]+v*.25;
     points.push(v);low[j]=Math.min(low[j],at);high[j]=Math.max(high[j],at);
    }
   }
   own[i]=id;
  }
  solids.push({part,low,high,positions:Int16Array.from(points),indices:own,origin:[1600,1600,16],scale:.25});
 }
 for(const layer of layers)for(const {parts} of layer.groups)for(const {part,first,n} of parts){
  if(performance.now()-start>=4){
   if(globalThis.scheduler?.yield)await scheduler.yield();
   else await new Promise(resolve=>setTimeout(resolve,0));
   start=performance.now();
  }
  if(part==='ruin'||part==='rubble'){add(part,layer,first,n);continue}
  const name={road:'deck',concrete:'support',train:'train'}[part];
  if(!name)continue;
  // These run across the whole land. Split them, so that each has useful bounds.
  const raw=new Int16Array(layer.corners.buffer),step=layer.stride/2,cells=new Map();
  for(let i=first;i<first+n;i+=6){
   const v=layer.indices[i]*step,quad=layer.indices.subarray(i,i+6);
   if(name==='deck'&&Math.max(...quad.map(q=>raw[q*step+2]))<=4)continue;
   const key=(raw[v]>>11)*64+(raw[v+1]>>11);
   (cells.get(key)??cells.set(key,[]).get(key)).push(...quad);
  }
  for(const indices of cells.values())add(name,{...layer,indices:Uint32Array.from(indices)},0,indices.length);
 }
 return solids;
}

async function loadToronto(){
 const [{MeshoptDecoder:decoder},paint]=await Promise.all([import('./models/vendor/meshopt_decoder.js'),import('./wasteland.js')]);
 await decoder.ready;
 const packs=await Promise.all(['shared',`map-${number}`].map(name=>readToronto(`models/toronto/${name}.glb`,decoder)));
 const layers=packs.flatMap(pack=>pack.layers),{image}=packs[0];
 const [land,veil,veilDepth,shadow,dry]=Object.values(torontoShaders(paint)).map(([vertex,fragment])=>{
  const shader=link(vertex,fragment),places=new Map();
  return {shader,at:name=>places.has(name)?places.get(name):places.set(name,gl.getUniformLocation(shader,name)).get(name)};
 });
 const unit=gl.getParameter(gl.ACTIVE_TEXTURE);
 for(const layer of layers){
  layer.vao=gl.createVertexArray();gl.bindVertexArray(layer.vao);
  gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,layer.corners,gl.STATIC_DRAW);
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,layer.indices,gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,3,gl.SHORT,false,layer.stride,0);
  gl.enableVertexAttribArray(1);gl.vertexAttribPointer(1,2,gl.UNSIGNED_BYTE,false,layer.stride,6);
  if(layer.stride>8){gl.enableVertexAttribArray(2);gl.vertexAttribPointer(2,2,gl.SHORT,false,layer.stride,8)}
 }
 // The ground goes on far past the last ruin. The city has its own, but a flight cannot see all
 // of it, so ground lies under the city too, at the end of the list.
 const line=[-60000,-30000,-15000,-9000,...Array.from({length:17},(_,i)=>i*512-8192),...Array.from({length:7},(_,i)=>i*400+400),
  ...Array.from({length:17},(_,i)=>3200+i*512),12200,18200,33200,63200],cells=[],under=[];
 for(let j=1;j<line.length;j++)for(let i=1;i<line.length;i++){
  const [x,X1,y,Y1]=[line[i-1],line[i],line[j-1],line[j]];
  const inside=x>=0&&X1<=3200&&y>=0&&Y1<=3200;
  for(const [a,b] of [[x,y],[X1,y],[X1,Y1],[x,y],[X1,Y1],[x,Y1]])(inside?under:cells).push(a,b,inside?14:16);
 }
 const around=cells.length/3;cells.push(...under);
 const ground=gl.createVertexArray();gl.bindVertexArray(ground);
 gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(cells),gl.STATIC_DRAW);
 gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,3,gl.FLOAT,false,0,0);
 gl.bindVertexArray(null);

 const oldMap=texture(8);
 gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB8,gl.RGB,gl.UNSIGNED_BYTE,image);image.close();
 gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.generateMipmap(gl.TEXTURE_2D);
 // How near each tile is to bare land, up to 4 tiles away, whether it is bare itself, and how high
 // the city reaches there, as hiding() in wasteland.js reads it.
 const near=new Uint8Array(30000),top=Array.from(outside,bare=>bare?0:32);
 for(let i=0;i<solids.length;i++)if(solids[i]||occupancy[i]){
  // Some of the city stands on bare land, whose own surface is in the third level.
  const at=(i%160000/1600|0)*100+(i%400>>2),level=i/160000|0;
  if(level>2)top[at]=Math.max(top[at],level*8+24);
 }
 for(let y=0;y<100;y++)for(let x=0;x<100;x++){
  let best=Math.min(x+1,y+1,100-x,100-y);
  for(let j=Math.max(0,y-4);j<=Math.min(99,y+4);j++)for(let i=Math.max(0,x-4);i<=Math.min(99,x+4);i++)
   if(outside[j*100+i])best=Math.min(best,Math.hypot(i-x,j-y));
  near.set([255*clamp(1-best/4,0,1),outside[y*100+x]*255,top[y*100+x]],3*(y*100+x));
 }
 const dryness=texture(8);
 gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB8,100,100,0,gl.RGB,gl.UNSIGNED_BYTE,near);
 // The city's shadow map covers little more than the city. The ruins stand still, so theirs
 // only follows the sun.
 const size=window.touchGPU?2048:4096,ruinDepth=texture(8),frame=gl.createFramebuffer();
 gl.texStorage2D(gl.TEXTURE_2D,1,gl.DEPTH_COMPONENT24,size,size);
 gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_COMPARE_MODE,gl.COMPARE_REF_TO_TEXTURE);
 gl.bindFramebuffer(gl.FRAMEBUFFER,frame);
 gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,ruinDepth,0);
 gl.drawBuffers([gl.NONE]);gl.readBuffer(gl.NONE);
 const complete=gl.checkFramebufferStatus(gl.FRAMEBUFFER)===gl.FRAMEBUFFER_COMPLETE;
 gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.activeTexture(unit);
 if(!complete)throw Error('Cannot create the shadow map of the ruins.');

 // Units that others bind again before each use, and 3, which only the offline page needs.
 const units=[[8,oldMap,'toronto'],[15,dryness,'dryness'],[3,ruinDepth,'ruinDepth']];
 for(const {shader,at} of [land,veil,veilDepth,dry]){
  gl.useProgram(shader);
  for(const [i,,name] of units)gl.uniform1i(at(name),i);
  gl.uniform1i(at('sunDepth'),2);gl.uniform1i(at('street'),7);gl.uniform1i(at('models'),4);
  gl.uniform1i(at('surrounded'),1);
 }
 gl.uniform1i(dry.at('atlas'),0);gl.uniform1i(dry.at('sharedShapes'),1);gl.uniform1i(dry.at('detail'),1);
 gl.useProgram(program);
 const dried=new Set(instances.filter(({x,y,low})=>{
  const i=clamp(x>>5,0,99),j=clamp(y>>5,0,99);
  return low<48&&near[3*(j*100+i)];
 }));

 function drawGroups(shown){
  let triangles=0;
  for(const {vao,groups} of layers){
   gl.bindVertexArray(vao);
   let first=-1,end;
   const flush=()=>{if(first>=0){gl.drawElements(gl.TRIANGLES,end-first,gl.UNSIGNED_INT,first*4);triangles+=(end-first)/3}first=-1};
   for(const group of groups){
    if(!shown(group)){flush();continue}
    if(first<0)first=group.first;
    end=group.first+group.n;
   }
   flush();
  }
  return triangles;
 }
 // The groups that may have some of the city behind them, seen from this direction.
 let hiders,hidingFrom;
 function findHiders([a,b,t,c]){
  if(String([a,b,t,c])===hidingFrom)return;
  hidingFrom=String([a,b,t,c]);hiders=new Set();
  const tile=v=>clamp(Math.floor(v/32),0,99);
  for(const {groups} of layers)search:for(const group of groups){
   const run=(group.high-16)*c/t,reach=group.radius+48;
   for(let y=tile(group.y-Math.max(0,run*b)-reach);y<=tile(group.y+Math.max(0,-run*b)+reach);y++)
    for(let x=tile(group.x-Math.max(0,run*a)-reach);x<=tile(group.x+Math.max(0,-run*a)+reach);x++){
     if(!top[y*100+x])continue;
     const i=group.x-x*32-16,j=group.y-y*32-16,along=clamp(i*a+j*b,0,run);
     if(Math.hypot(i-along*a,j-along*b)<reach){hiders.add(group);continue search}
    }
  }
 }
 // The depth of the picture without the ruins that fade.
 const behind=gl.createFramebuffer(),behindDepth=gl.createRenderbuffer(),behindSize=[0,0];
 function keepDepth(from,to,w,h){
  gl.bindFramebuffer(gl.READ_FRAMEBUFFER,from);gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER,to);
  gl.blitFramebuffer(0,0,w,h,0,0,w,h,gl.DEPTH_BUFFER_BIT,gl.NEAREST);
 }
 let cast;
 function castRuins(toSun){
  if(String(toSun)===cast)return;
  cast=String(toSun);
  const target=gl.getParameter(gl.FRAMEBUFFER_BINDING),area=gl.getParameter(gl.VIEWPORT);
  gl.activeTexture(gl.TEXTURE3);gl.bindTexture(gl.TEXTURE_2D,null);
  gl.bindFramebuffer(gl.FRAMEBUFFER,frame);gl.viewport(0,0,size,size);gl.clear(gl.DEPTH_BUFFER_BIT);
  gl.enable(gl.POLYGON_OFFSET_FILL);gl.polygonOffset(1.5,4);
  gl.useProgram(shadow.shader);gl.uniform3fv(shadow.at('toSun'),toSun);gl.uniform1i(shadow.at('outside'),3);
  drawGroups(()=>true);
  gl.disable(gl.POLYGON_OFFSET_FILL);gl.bindFramebuffer(gl.FRAMEBUFFER,target);gl.viewport(...area);
 }
 // Publish the drawing and collision geometry together. Flight may already
 // be running, so keep mesh preparation out of the first motion step.
 const solidsForFlight=await torontoSolids(layers);
 return {
  solids:solidsForFlight,drawn:0,
  /** Draw the land into the picture of the city. `view` has the camera and what drawCity() can see. */
  draw({basis,scale,visible,inView,runs,dusk}){
   // As drawPatrol() and stormSky() paint it.
   const {night}=sceneLight,horizon=waterTime>=0?[.61-.44*night,.69-.46*night,.76-.42*night]:sunHour>=18?[.106,.169,.29]:dusk?[.988,.659,.49]:[.769,.89,.961];
   gl.disable(gl.CULL_FACE);
   castRuins(sceneLight.toSun);
   for(const [i,texture] of units){gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(gl.TEXTURE_2D,texture)}
   gl.activeTexture(gl.TEXTURE0);
   for(const {shader,at} of [dry,veil,veilDepth,land]){
    gl.useProgram(shader);
    gl.uniform3f(at('center'),X,Y,Z);gl.uniform4fv(at('angle'),basis);gl.uniform2fv(at('scale'),scale);
    gl.uniform1i(at('flight'),flying);gl.uniform1i(at('dusk'),dusk);
    gl.uniform3fv(at('toSun'),sunView.toSun);gl.uniform1f(at('evening'),sunView.evening);gl.uniform3fv(at('localShadow'),sunView.localShadow);
    gl.uniform3fv(at('sceneSky'),sceneLight.sky);gl.uniform3fv(at('sceneKey'),sceneLight.sunColor);gl.uniform3fv(at('sceneSun'),sceneLight.sun);
    gl.uniform1f(at('night'),sceneLight.night);gl.uniform1f(at('wet'),raining?1:0);
    gl.uniform3fv(at('horizon'),horizon);
   }
   for(const {shader,at} of [veil,veilDepth,land]){gl.useProgram(shader);gl.uniform1i(at('outside'),2)}
   // In flight the haze has closed at this distance.
   const shown=({x,y,radius,high})=>flying?visible(x-X,y-Y,radius,16,high,2600):visible(x-X,y-Y,radius,16,high);
   // Depth first, as the city does. Each pixel is then lit once.
   gl.colorMask(false,false,false,false);gl.enable(gl.POLYGON_OFFSET_FILL);gl.polygonOffset(1,4);
   // A pilot looks along the streets, so there nothing fades.
   if(flying)hiders=hidingFrom=undefined;else findHiders(basis);
   const plain=group=>!hiders?.has(group)&&shown(group);
   this.faint=hiders?.size?group=>hiders.has(group)&&shown(group):null;
   drawGroups(plain);
   if(this.faint){gl.useProgram(veilDepth.shader);gl.uniform1i(veilDepth.at('thin'),0);drawGroups(this.faint)}
   gl.colorMask(true,true,true,true);gl.disable(gl.POLYGON_OFFSET_FILL);
   if(this.faint){gl.useProgram(veil.shader);gl.uniform1i(veil.at('thin'),0);this.drawn=drawGroups(this.faint)}else this.drawn=0;
   gl.useProgram(land.shader);
   this.drawn+=drawGroups(plain);
   gl.uniform1i(land.at('outside'),1);
   gl.bindVertexArray(ground);gl.drawArrays(gl.TRIANGLES,0,flying?cells.length/3:around);
   gl.useProgram(dry.shader);gl.bindVertexArray(detailVAO);
   gl.enable(gl.POLYGON_OFFSET_FILL);gl.polygonOffset(-1,-2);
   gl.enable(gl.BLEND);gl.blendFuncSeparate(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ZERO,gl.ONE);gl.depthMask(false);
   const list=runs(instances,item=>dried.has(item)&&inView(item));
   for(let i=0;i<list.length;i+=2)gl.drawArrays(gl.TRIANGLES,list[i],list[i+1]-list[i]);
   gl.depthMask(true);gl.disable(gl.BLEND);gl.disable(gl.POLYGON_OFFSET_FILL);
   gl.bindVertexArray(null);gl.enable(gl.CULL_FACE);
   if(surfaceLook?.numbers){gl.activeTexture(gl.TEXTURE15);gl.bindTexture(gl.TEXTURE_2D,surfaceLook.numbers);gl.activeTexture(gl.TEXTURE0)}
   gl.useProgram(activeProgram);
  },
  /** Lay the ruins that hide the city over the finished scene, each pixel once. `buffer` is where
   *  the reflections read it, and its depth stays that of what lies behind. */
  drawFaint(buffer,w,h){
   if(!this.faint)return;
   if(buffer){
    if(String(behindSize)!==String([w,h])){
     gl.bindFramebuffer(gl.FRAMEBUFFER,behind);gl.bindRenderbuffer(gl.RENDERBUFFER,behindDepth);
     gl.renderbufferStorage(gl.RENDERBUFFER,gl.DEPTH_COMPONENT24,w,h);
     gl.framebufferRenderbuffer(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.RENDERBUFFER,behindDepth);
     behindSize.splice(0,2,w,h);
    }
    keepDepth(buffer,behind,w,h);
    gl.bindFramebuffer(gl.FRAMEBUFFER,buffer);gl.drawBuffers([gl.COLOR_ATTACHMENT0]);
   }
   for(const [i,texture] of units){gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(gl.TEXTURE_2D,texture)}
   gl.activeTexture(gl.TEXTURE0);gl.disable(gl.CULL_FACE);
   gl.useProgram(veilDepth.shader);gl.uniform1i(veilDepth.at('thin'),1);
   gl.colorMask(false,false,false,false);gl.enable(gl.POLYGON_OFFSET_FILL);gl.polygonOffset(1,4);
   drawGroups(this.faint);
   gl.colorMask(true,true,true,true);gl.disable(gl.POLYGON_OFFSET_FILL);
   gl.useProgram(veil.shader);gl.uniform1i(veil.at('thin'),1);
   gl.enable(gl.BLEND);gl.blendFuncSeparate(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ZERO,gl.ONE);
   drawGroups(this.faint);
   gl.disable(gl.BLEND);gl.bindVertexArray(null);gl.enable(gl.CULL_FACE);
   if(buffer){keepDepth(behind,buffer,w,h);gl.bindFramebuffer(gl.FRAMEBUFFER,buffer)}
   if(surfaceLook?.numbers){gl.activeTexture(gl.TEXTURE15);gl.bindTexture(gl.TEXTURE_2D,surfaceLook.numbers);gl.activeTexture(gl.TEXTURE0)}
   gl.useProgram(activeProgram);
  }
 };
}
// Null until it has loaded, in the Alien Dimension and when it cannot load.
let scenery=null;
const sceneryLoaded=sites?Promise.resolve():loadToronto().then(land=>{
 scenery=land;
 const credit=document.createElement('small');credit.id='credit';
 credit.innerHTML='Ruins contain information licensed under the <a href="https://open.toronto.ca/open-data-license/">Open Government Licence – Toronto</a>. Tracks and highway © <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>.';
 document.querySelector('footer aside').after(credit);
 if(!flying)update();
})
 .catch(e=>{console.warn('Old Toronto could not be loaded.',e);gl.useProgram(program)});

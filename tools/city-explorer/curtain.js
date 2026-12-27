// The wall carries a sheet of light, never a surface in the city. Live3D
// bakes these same shaders and draws the same two meshes from curtain.glb.
function curtainShaders(project){
 return [`#version 300 es
${project}
layout(location=0) in vec3 position;
layout(location=2) in vec2 uv;
layout(location=3) in vec4 section;
layout(location=4) in vec3 craft;
out vec2 st;
out vec3 delta;
out float rangeToEye;
flat out float emitter;
void main(){
 vec2 p=position.xz;
 int k=int(section.w);
 if((k&1)!=0)p=vec2(-p.y,p.x);
 if((k&2)!=0)p=-p;
 vec3 world=section.xyz+vec3(p,position.y*sqrt(1.5));
 gl_Position=project(world);
 st=uv;
 emitter=float(k>>2);
 delta=(world-craft)*vec3(1.,1.,sqrt(2./3.));
 rangeToEye=flight?length(center-world):0.;
}`,`#version 300 es
precision highp float;
uniform sampler2D base;
in vec2 st;
in vec3 delta;
in float rangeToEye;
flat in float emitter;
out vec4 color;
void main(){
 float height=1.-st.y;
 vec3 thread=pow(texture(base,st).rgb,vec3(1./2.2));
 float foot=exp(-height*36.);
 float beam=emitter*exp(-abs(st.x-.5)*19.);
 // A hull cuts concentric rings out of a spherical wave. Movement alone
 // changes their radius, so pausing or seeking needs no separate clock.
 float d=length(delta);
 float ripple=(1.-smoothstep(6.,27.,d))*(.18+.82*pow(.5+.5*cos(d*1.25),5.));
 float fade=(1.-smoothstep(.02,1.,height))*(1.-smoothstep(230.,820.,rangeToEye));
 float alpha=fade*(.41*thread.b+.58*foot+.21*beam+.48*ripple);
 color=vec4(mix(thread*3.2,vec3(.68,1.,1.),min(1.,foot+ripple)),alpha);
}`];
}

// Four outer bends meeting at one corner form a tower, not a run of wall.
function curtainEmitters(instances){
 const corners=new Map(),walls=[];
 instances.forEach(({shape:{wall},x,y,z,k},id)=>{
  if(!wall)return;
  const cap={id,x,y,z,k,bend:wall==='bent'||wall==='outer',vent:wall==='vent'};
  if(wall==='outer'){
   const [dx,dy]=turnXY(-16,-16,k),key=`${x+dx},${y+dy},${z}`;
   if(!corners.has(key))corners.set(key,[]);
   corners.get(key).push(cap);
  }else walls.push(cap);
 });
 for(const group of corners.values())if(group.length!==4)walls.push(...group);
 return walls;
}

// Also used by the offline, single-file City, which has no module loader.
async function loadCurtain(){
 if(new URLSearchParams(location.search).get('energy')==='dome')return energyDome();
 const response=await fetch('CURTAIN_FILE');
 if(!response.ok)throw Error(`curtain.glb: ${response.status}`);
 const data=await response.arrayBuffer(),size=new DataView(data).getUint32(12,true);
 const file=JSON.parse(new TextDecoder().decode(new Uint8Array(data,20,size)));
 function bytes(index){
  const view=file.bufferViews[index];
  return new Uint8Array(data,28+size+(view.byteOffset??0),view.byteLength);
 }
 const paint=file.materials[0].pbrMetallicRoughness.baseColorTexture;
 const image=file.images[file.textures[paint.index].source];
 const bitmap=await createImageBitmap(new Blob([bytes(image.bufferView)],{type:image.mimeType}));
 const texture=gl.createTexture();
 gl.activeTexture(gl.TEXTURE11);gl.bindTexture(gl.TEXTURE_2D,texture);
 gl.texImage2D(gl.TEXTURE_2D,0,gl.SRGB8_ALPHA8,gl.RGBA,gl.UNSIGNED_BYTE,bitmap);
 bitmap.close();gl.generateMipmap(gl.TEXTURE_2D);gl.activeTexture(gl.TEXTURE0);
 const shader=link(...curtainShaders(sunlight+projection));
 const loc=name=>gl.getUniformLocation(shader,name);
 const emitters=curtainEmitters(instances);
 const groups=file.meshes.map(({name,primitives:[{attributes,indices}]})=>{
  const vao=gl.createVertexArray(),buffer=gl.createBuffer();
  gl.bindVertexArray(vao);
  for(const [slot,index,width] of [[0,attributes.POSITION,3],[2,attributes.TEXCOORD_0,2],[-1,indices,1]]){
   const a=file.accessors[index],target=slot<0?gl.ELEMENT_ARRAY_BUFFER:gl.ARRAY_BUFFER;
   gl.bindBuffer(target,gl.createBuffer());gl.bufferData(target,bytes(a.bufferView),gl.STATIC_DRAW);
   if(slot>=0){gl.enableVertexAttribArray(slot);gl.vertexAttribPointer(slot,width,a.componentType,false,0,a.byteOffset??0)}
  }
  gl.bindBuffer(gl.ARRAY_BUFFER,buffer);
  for(const slot of [3,4]){
   gl.enableVertexAttribArray(slot);gl.vertexAttribDivisor(slot,1);
   gl.vertexAttribPointer(slot,slot===3?4:3,gl.FLOAT,false,28,slot===3?0:16);
  }
  gl.bindVertexArray(null);
  const walls=[];
  for(const {id,x,y,z,k,bend,vent} of emitters)
   if(bend===(name==='bend'))walls.push({id,x,y,z:z+14,k:k+(vent?4:0)});
  return {walls,vao,buffer,index:file.accessors[indices],rows:new Float32Array(walls.length*7)};
 });
 return (basis,scale,crafts)=>{
  gl.useProgram(shader);gl.uniform3f(loc('center'),X,Y,Z);gl.uniform4fv(loc('angle'),basis);
  gl.uniform2fv(loc('scale'),scale);gl.uniform1i(loc('flight'),flying);
  gl.activeTexture(gl.TEXTURE11);gl.bindTexture(gl.TEXTURE_2D,texture);gl.activeTexture(gl.TEXTURE0);
  gl.uniform1i(loc('base'),11);
  gl.disable(gl.CULL_FACE);gl.enable(gl.BLEND);gl.depthMask(false);
  gl.blendFuncSeparate(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ONE,gl.ONE_MINUS_SRC_ALPHA);
  for(const {walls,vao,buffer,index,rows} of groups){
   let n=0;
   for(const {id,x,y,z,k} of walls){
    if(battleOn&&!intact&&scene.ruin.get(id)?.fall<=battleT)continue;
    let near=Infinity,ship;
    for(const v of crafts){
     const d=(x-v.x)**2+(y-v.y)**2+(z+24-v.z)**2;
     if(d<near){near=d;ship=v}
    }
    rows.set([x,y,z,k,ship?.x??0,ship?.y??0,ship?.z??-1000],n++*7);
   }
   gl.bindVertexArray(vao);gl.bindBuffer(gl.ARRAY_BUFFER,buffer);
   gl.bufferData(gl.ARRAY_BUFFER,rows,gl.STREAM_DRAW);
   gl.drawElementsInstanced(gl.TRIANGLES,index.count,index.componentType,index.byteOffset??0,n);
  }
  gl.bindVertexArray(null);gl.depthMask(true);gl.disable(gl.BLEND);gl.enable(gl.CULL_FACE);gl.useProgram(activeProgram);
 };
}

// Inflate the city side of the wall, keeping the emitters fixed. Solve for
// squared height so the field rises steeply at the rim and rounds at the top.
function domeMesh(instances,outside){
 const stride=102,wall=new Map(),lift=new Float32Array(stride*stride),cells=[];
 for(const {x,y,z,k,bend} of curtainEmitters(instances)){
  const i=(y-16)/32*stride+(x-16)/32+stride+1;
  if(!wall.has(i)||z+14>wall.get(i).z)wall.set(i,{k,z:z+14,bend});
 }
 // The ground mask alone includes roads beyond the city. Diffuse its sign
 // between fixed wall tiles, so a road cannot pull the roof into the ruins.
 for(let y=0;y<100;y++)for(let x=0;x<100;x++){
  const i=(y+1)*stride+x+1;
  if(!wall.has(i))cells.push([i,outside[y*100+x]?-1:1]);
 }
 function relax(){
  for(let pass=0;pass<160;pass++)for(const [i,pressure] of cells){
   const mean=(lift[i-1]+lift[i+1]+lift[i-stride]+lift[i+stride]+pressure)/4;
   lift[i]+=1.8*(mean-lift[i]);
  }
 }
 relax();
 // Some cities also have walls between districts. Only the walls within two
 // tiles of the ruins hold the field down; it passes over the others.
 const near=(i,d)=>[-d,0,d].some(v=>[-d,0,d].some(u=>{
  const j=i+v*stride+u;
  return !wall.has(j)&&!(lift[j]>0);
 }));
 const inner=[...wall.keys()].filter(i=>!near(i,1)&&!near(i,2));
 for(const i of inner){wall.delete(i);cells.push([i,1])}
 if(inner.length)relax();
 // A verge outside a wall may count as city ground. Leave such scraps bare.
 const seen=new Set();
 for(const [start] of cells){
  if(lift[start]<=0||seen.has(start))continue;
  const patch=[start];
  seen.add(start);
  for(const i of patch)for(const j of [i-1,i+1,i-stride,i+stride]){
   if(lift[j]>0&&!seen.has(j)){seen.add(j);patch.push(j)}
  }
  if(patch.length<20)for(const i of patch)lift[i]=0;
 }
 const peak=Math.max(1,...lift),vertices=[],seams=new Map();
 // Smooth across wall indentations without moving the rim or changing
 // which side of a bend is covered. Keep the original lift for topology.
 let roof=lift.map(v=>Math.max(0,v)),next=new Float32Array(lift.length);
 for(let pass=0;pass<96;pass++){
  for(let y=1;y<=100;y++)for(let i=y*stride+1;i<=y*stride+100;i++){
   next[i]=(4*roof[i]+roof[i-1]+roof[i+1]+roof[i-stride]+roof[i+stride])/8;
  }
  [roof,next]=[next,roof];
 }
 const top=Math.max(1,...roof);
 const tri=(a,b,c)=>vertices.push(a[0],a[1],a[2],a[3],b[0],b[1],b[2],b[3],c[0],c[1],c[2],c[3]);
 // At a step the emitters sit at different heights. At a break one
 // section can extend to the tile edge. Stitch both to the roof corner.
 function join(corner,end){
  const key=[corner[0],corner[1],Math.sign(end[0]-corner[0]),Math.sign(end[1]-corner[1])].join();
  const other=seams.get(key);
  if(other&&other.some((v,j)=>v!==end[j]))tri(corner,other,end);
  seams.set(key,end);
 }
 function side(a,b){
  if(a[3]&&!b[3])join(a,b);
  if(b[3]&&!a[3])join(b,a);
 }
 const corners=[0,1,stride+1,stride];
 for(let y=0;y<100;y++)for(let x=0;x<100;x++){
  const i=(y+1)*stride+x+1,cap=wall.get(i);
  if(!cap&&lift[i]<=0)continue;
  const points=corners.map((offset,j)=>{
   const p=i+offset;
   // Come down to the rim where a road leaves through a gap in the wall.
   const around=[p,p-1,p-stride,p-stride-1],walls=around.filter(q=>wall.has(q)).length;
   const open=walls<2&&around.some(q=>!wall.has(q)&&lift[q]<=0);
   const height=open?0:around.reduce((sum,q)=>sum+Math.max(0,lift[q]),0);
   const raw=Math.sqrt(height/(4*peak));
   const smooth=Math.sqrt((roof[p]+roof[p-1]+roof[p-stride]+roof[p-stride-1])/(4*top));
   const h=raw+(smooth-raw)*Math.min(1,raw*3);
   return [(x+Number(j===1||j===2))*32,(y+Number(j>=2))*32,64+760*h,h,raw];
  });
  if(!cap){
   tri(points[0],points[1],points[2]);tri(points[2],points[3],points[0]);
   continue;
  }
  // Local coordinates match curtain.glb: a straight centreline or a
  // twelve-segment quarter circle about the north-west corner.
  const {k,z,bend}=cap,[a,b,c,d]=points.map((_,j)=>points[(j+k)%4]);
  const rim=(u,v)=>[a[0]+u*(b[0]-a[0])+v*(d[0]-a[0]),a[1]+u*(b[1]-a[1])+v*(d[1]-a[1]),z,0];
  const start=rim(.5,0);
  if(!bend){
   const end=rim(.5,1),west=a[4]+d[4],east=b[4]+c[4];
   // Some walls stand between two domed districts.
   for(const [first,last,lit] of [[a,d,west||!east],[b,c,east]]){
    if(!lit)continue;
    tri(first,start,end);tri(first,end,last);
    join(first,start);join(last,end);
    side(first,last);
   }
  }else{
   const inner=a[4]>c[4],hub=inner?a:c;
   let prev=start;
   for(let j=1;j<=12;j++){
    const t=j*Math.PI/24,next=j===12?rim(0,.5):rim(.5*Math.cos(t),.5*Math.sin(t));
    tri(hub,prev,next);prev=next;
   }
   if(!inner){tri(c,b,start);tri(c,prev,d);side(b,c);side(c,d)}
   join(inner?a:b,start);join(inner?a:d,prev);
  }
 }
 return new Float32Array(vertices);
}

function energyDome(){
 const mesh=domeMesh(instances,outside),vao=gl.createVertexArray();
 gl.bindVertexArray(vao);gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());
 gl.bufferData(gl.ARRAY_BUFFER,mesh,gl.STATIC_DRAW);
 gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,4,gl.FLOAT,false,0,0);
 gl.bindVertexArray(null);
 const shader=link(`#version 300 es
${sunlight+projection}
layout(location=0) in vec4 point;
out vec3 world;
out vec2 grid;
out float h;
void main(){
 world=point.xyz;
 h=point.w;
 grid=world.xy/96.;
 gl_Position=project(world);
}`,`#version 300 es
precision highp float;
in vec3 world;
in vec2 grid;
in float h;
uniform vec3 pilot;
uniform vec4 angle;
uniform bool flight;
uniform float phase;
out vec4 color;
void main(){
 vec3 n=normalize(cross(dFdx(world),dFdy(world)));
 vec3 eye=normalize(flight?pilot-world:vec3(angle.xy*angle.w,angle.z));
 float rim=pow(max(0.,1.-abs(dot(n,eye))),3.)*smoothstep(.04,.42,h);
 vec2 d=abs(fract(grid+.5)-.5)/max(fwidth(grid),vec2(.0001));
 float lines=(1.-smoothstep(.1,1.1,min(d.x,d.y)))*(1.-smoothstep(.73,1.,h));
 float foot=exp(-h*65.);
 float wave=pow(.5+.5*cos(22.*h-phase),14.);
 float r=length(world-pilot);
 float ripple=(1.-smoothstep(5.,42.,r))*(.6+.4*cos(r*.8));
 float glow=.58*rim+.67*foot+.12*lines+.06*wave+.6*ripple;
 color=vec4(mix(vec3(.04,.48,1.),vec3(.47,1.,1.),min(1.,glow*2.)),.067+glow);
}`);
 const loc=name=>gl.getUniformLocation(shader,name);
 return (basis,scale)=>{
  gl.useProgram(shader);gl.uniform3f(loc('center'),X,Y,Z);gl.uniform4fv(loc('angle'),basis);
  gl.uniform2fv(loc('scale'),scale);gl.uniform1i(loc('flight'),flying);
  gl.uniform3f(loc('pilot'),X,Y,flying?Z:-1000);
  gl.uniform1f(loc('phase'),performance.now()*.001);
  gl.bindVertexArray(vao);gl.disable(gl.CULL_FACE);gl.enable(gl.BLEND);gl.depthMask(false);
  gl.blendFuncSeparate(gl.SRC_ALPHA,gl.ONE,gl.ZERO,gl.ONE);
  gl.drawArrays(gl.TRIANGLES,0,mesh.length/4);gl.bindVertexArray(null);
  gl.depthMask(true);gl.disable(gl.BLEND);gl.enable(gl.CULL_FACE);gl.useProgram(activeProgram);
 };
}
const drawCurtain=!sites&&await loadCurtain().catch(e=>console.warn('City wall unlit.',e));

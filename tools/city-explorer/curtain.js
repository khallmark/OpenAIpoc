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

// Also used by the offline, single-file City, which has no module loader.
async function loadCurtain(){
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
  instances.forEach(({shape:{wall},x,y,z,k},id)=>{
   if(wall&&(wall==='bent')===(name==='bend'))walls.push({id,x,y,z:z+14,k:k+(wall==='vent'?4:0)});
  });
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
const drawCurtain=!sites&&await loadCurtain().catch(e=>console.warn('City wall unlit.',e));

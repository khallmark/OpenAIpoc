// Map-space centers, not array indices: a new week can replace every gate.
function portalFrame(seconds,positions,transits){
 const time=seconds%12;
 return positions.map(position=>{
  const waves=[];
  let surge=0;
  for(const {gate,direction,age,radius} of transits){
   if(age<0||age>=.5||!position.every((v,i)=>v===gate[i]))continue;
   const strength=(1-age*2)*Math.min(1,radius/12);
   waves.push([direction>0?age*2:1-age*2,strength]);
   surge+=strength;
  }
  const pulse=.5+.5*Math.sin(time*Math.PI/2+position[0]*.03);
  const light={position,radius:88,color:[.21,.54,1],intensity:.32+.17*pulse+.52*Math.min(1,surge)};
  return {position,time,pulse,waves,light};
 });
}

// Same orthographic basis as renderer.js project(), with nearer Z positive.
function projectPortals(frame,[X,Y,Z],[a,b,t,c],[sx,sy]){
 const visible=[];
 for(const gate of frame){
  const [x,y,z]=gate.position,along=(x-X)*a+(y-Y)*b;
  const u=((x-X)*b-(y-Y)*a)*sx,v=((z-Z)*c-along*t)*sy;
  if(Math.abs(u)>1+28*sx||Math.abs(v)>1+28*sy)continue;
  visible.push({...gate,origin:[u,v],depth:along*c+(z-Z)*t});
 }
 return visible.sort((a,b)=>a.depth-b.depth);
}

// The game's gate: a red four-sided pyramid spinning in a cloud of blue and
// white sparks, in the thin bubble of its UFOpaedia picture. Every shape, paint
// and glow comes from models/glb/dimension-gate.glb. This adds what moves: the
// spin, the paths of the sparks, bent light and the wave of a crossing.
// `model` is the file uploaded by the pen of models/live.js.
function portalRenderer(gl,link,model){
 const sparks=420,stars=70;
 const shared=`#version 300 es
 precision highp float;
 precision highp int;
 uniform highp sampler2D image,depthMap;
 uniform sampler2D base;
 uniform vec4 basis;
 uniform vec3 tint;
 uniform vec2 origin,scale,waves[4];
 uniform float depth,seconds,pulse,strength,middle;
 uniform int count;
 const float rise=.81649658; // equal axes per map unit of height
 float clipDepth(float near){return .5-(depth+near)*.0001;}
 float pixel(){return 2./(float(textureSize(image,0).x)*scale.x);}
 `;
 // Files are Y up. The city is Z up and mirrored, as for the craft.
 const place=`
 layout(location=0) in vec3 position;
 layout(location=1) in vec3 normal;
 layout(location=2) in vec2 uv;
 vec2 flatten(vec3 p){return vec2(p.x*basis.y-p.y*basis.x,p.z*basis.w/rise-dot(p.xy,basis.xy)*basis.z);}
 float toward(vec3 p){return dot(p.xy,basis.xy)*basis.w+p.z*basis.z/rise;}
 vec4 clip(vec2 at,float near){return vec4(origin+at*scale,2.*clipDepth(near)-1.,1.);}
 `;
 const solid=shared+place+`
 uniform float turn,grow,swell;
 out vec3 n;
 out vec2 st;
 out float near;
 void main(){
  mat2 spin=mat2(cos(turn),sin(turn),-sin(turn),cos(turn));
  vec3 p=position.xzy,center=vec3(0.,0.,middle);
  n=normal.xzy;p.xy=spin*p.xy;n.xy=spin*n.xy;
  p=center+(p-center)*grow+n*swell*pixel();
  st=uv;near=toward(p);
  gl_Position=clip(flatten(p),near);
 }`;
 const surface=shared+`
 in vec3 n;
 in vec2 st;
 in float near;
 out vec4 color;
 vec3 eye(){return vec3(basis.xy*basis.w/rise,basis.z);}
 void hide(){if(texelFetch(depthMap,ivec2(gl_FragCoord.xy),0).r<clipDepth(near))discard;}
 vec3 paint(){return pow(texture(base,st).rgb,vec3(1./2.2));}
 vec2 across(vec3 N){return vec2(dot(N.xy,vec2(basis.y,-basis.x)),N.z*basis.w/rise-dot(N.xy,basis.xy)*basis.z);}
 vec2 screen(){return gl_FragCoord.xy/vec2(textureSize(image,0));}
 float surge(){float v=0.;for(int i=0;i<4;i++)if(i<count)v+=waves[i].y;return min(1.,v);}
 `;
 const glass=link(solid,surface+`
 void main(){
  vec3 N=normalize(n),V=eye();
  if(dot(N,V)<=0.)discard;
  hide();
  // The sprite is lit from screen left, with a deep red shadow side.
  vec3 left=normalize(vec3(-basis.y,basis.x,0.)*.8+vec3(0.,0.,.45)+V*.35);
  float lit=.5+.5*dot(N,left);
  vec3 body=paint();
  body=mix(body*body*vec3(.62,.3,.3),body,smoothstep(.3,.75,lit));
  body=mix(body,vec3(.98,.34,.1),smoothstep(.78,1.,lit)*.45);
  // Bend the city behind the glass, never a nearer roof.
  vec2 through=clamp(screen()-across(N)*scale*2.5,vec2(0.),vec2(1.));
  vec3 behind=texture(depthMap,through).r>=clipDepth(near)?texture(image,through).rgb:body*.4;
  vec3 rgb=mix(behind*vec3(1.,.42,.42),body*(1.05+.14*pulse),strength);
  rgb+=vec3(1.,.7,.55)*.28*pow(max(0.,dot(N,normalize(left+V))),40.);
  color=vec4(min(rgb+vec3(.5,.7,1.)*.25*surge(),vec3(1.)),1.);
 }`);
 // Round bars fade towards their outline, which also smooths the pyramid's.
 const bars=link(solid,surface+`
 void main(){
  float facing=dot(normalize(n),eye());
  if(facing<=0.)discard;
  hide();
  float a=smoothstep(0.,.75,facing)*strength;
  color=vec4(tint*a*(.92+.08*pulse),a*.85);
 }`);
 const bubble=link(solid,surface+`
 uniform float ring;
 void main(){
  vec3 N=normalize(n),V=eye();
  float facing=dot(N,V);
  if(facing<=0.)discard;
  hide();
  float off=sqrt(max(0.,1.-facing*facing)),edge=1.-smoothstep(1.-fwidth(off)*1.5,1.,off);
  if(ring>0.){
   color=vec4(.45,.8,1.,.5)*pow(off,26.)*edge*ring*.8;
   return;
  }
  float rim=pow(off,7.),phase=seconds*.52359878;
  float swirl=sin(N.x*5.+phase*2.+2.*sin(N.z*4.-phase))+sin(N.y*6.-phase*3.+2.*sin(N.x*3.+phase));
  vec2 bent=clamp(screen()-across(N)*scale*2.5*rim,vec2(0.),vec2(1.));
  vec4 back=texture(image,bent);
  float lens=texture(depthMap,bent).r>=clipDepth(near)?edge*smoothstep(.3,1.,rim)*.7*back.a:0.;
  float sheen=edge*strength*(.12+2.*rim+3.5*surge()*rim)*(1.+.2*swirl);
  color=vec4(paint()*sheen*1.15,sheen*.55)+vec4(back.rgb,1.)*lens*(1.-sheen*.55);
 }`);
 const cloud=link(shared+place+`
 uniform int first,sort; // 0 star, 1 ember, 2 halo
 out vec3 n;
 out vec2 st;
 flat out vec4 shade;
 flat out float near;
 float rnd(int i,int j){
  uint x=uint(i)*1973u+uint(j)*9277u+26699u;
  x^=x>>16;x*=0x7feb352du;x^=x>>15;x*=0x846ca68bu;x^=x>>16;
  return float(x>>8)/16777216.;
 }
 vec3 path(int seed,float life,float push){
  float z=2.*rnd(seed,1)-1.,a=6.2831853*rnd(seed,2)-life*(.25+.5*rnd(seed,4));
  float r=(6.5+15.*pow(rnd(seed,3),1.8))*(.86+.22*life)+push;
  return vec3(vec2(cos(a),sin(a))*sqrt(1.-z*z),z)*r+vec3(0.,0.,3.3);
 }
 void main(){
  int i=first+gl_InstanceID;
  bool star=i<${stars};
  // A whole number of lives per 12 seconds, so the loop has no seam.
  float lives=16.+floor(24.*rnd(i,11)),run=seconds/12.*lives+rnd(i,12),life=fract(run);
  int seed=i*64+int(mod(floor(run),lives));
  float push=0.,surge=0.;
  for(int j=0;j<4;j++)if(j<count){push+=5.*waves[j].x*waves[j].y;surge+=waves[j].y;}
  float blink=.6+.4*sin(6.2831853*(life*(2.+2.*rnd(seed,6))+rnd(seed,7)));
  float shine=smoothstep(0.,.12,life)*(1.-smoothstep(.7,1.,life))*blink;
  shade=vec4(tint,min(1.,shine*(1.+surge)));
  // A quarter of the embers are white, which gives the sprite's mixture.
  if(sort==1&&rnd(seed,5)<.25)shade.rgb=vec3(1.);
  n=normal;st=uv;
  if(shade.a<.02){gl_Position=vec4(2.,2.,2.,1.);return;}
  vec3 p=path(seed,life,push);
  vec2 at=flatten(p),way=vec2(1.,0.);
  // Stars open and close as they blink. Embers trail along their path.
  vec2 size=vec2(star?.6+1.2*shade.a*rnd(seed,9):.45+1.1*rnd(seed,9));
  if(!star){
   way=flatten(path(seed,life+.05,push))-at;way/=max(length(way),1e-4);
   size.y=.8+.7*rnd(seed,8);
  }
  float px=pixel();
  if(sort==2)size=star?vec2(1.)*(.7*size.x+.3):vec2(size.x+.35,.75);
  size=max(size,px*(sort==2?vec2(2.):star?vec2(2.2):vec2(1.3,4.)));
  vec2 q=position.xy*size;
  at+=way*q.x+vec2(-way.y,way.x)*q.y;
  near=toward(p);gl_Position=clip(at,near);
 }`,shared+`
 uniform int sort;
 in vec3 n;
 in vec2 st;
 flat in vec4 shade;
 flat in float near;
 out vec4 color;
 void main(){
  if(texelFetch(depthMap,ivec2(gl_FragCoord.xy),0).r<clipDepth(near))discard;
  float facing=max(0.,normalize(n).z);
  if(sort==2){color=vec4(pow(texture(base,st).rgb,vec3(1./2.2))*facing*facing*strength*2.4*shade.a,0.);return;}
  float a=smoothstep(0.,.5,facing);
  color=vec4(mix(shade.rgb,vec3(1.),.35*a),1.)*a*shade.a;
 }`);
 const locations=new Map();
 function at(shader,name){
  const key=locations.get(shader)??locations.set(shader,{}).get(shader);
  return key[name]??=gl.getUniformLocation(shader,name);
 }
 const shown=c=>c.toArray().map(v=>v<.0031308?12.92*v:1.055*v**(1/2.4)-.055);
 const part=Object.fromEntries(model.parts.map(p=>[p.mesh.name,{...p,...p.levels[0],tint:shown(p.material.emissive),opacity:p.material.opacity}]));
 const box=part.bubble.mesh.geometry;box.computeBoundingBox();
 const middle=(box.boundingBox.min.y+box.boundingBox.max.y)/2,radius=box.boundingBox.max.x;
 function use(shader,piece,{origin,depth,time,pulse,waves},basis,scale,values){
  gl.useProgram(shader);gl.bindVertexArray(piece.vao);
  gl.activeTexture(gl.TEXTURE11);gl.bindTexture(gl.TEXTURE_2D,piece.base);gl.activeTexture(gl.TEXTURE0);
  gl.uniform1i(at(shader,'image'),10);gl.uniform1i(at(shader,'depthMap'),12);gl.uniform1i(at(shader,'base'),11);
  gl.uniform4fv(at(shader,'basis'),basis);gl.uniform2fv(at(shader,'scale'),scale);gl.uniform2fv(at(shader,'origin'),origin);
  gl.uniform3fv(at(shader,'tint'),piece.tint);
  gl.uniform1i(at(shader,'count'),Math.min(4,waves.length));
  if(waves.length)gl.uniform2fv(at(shader,'waves[0]'),waves.slice(0,4).flat());
  for(const [name,v] of Object.entries({depth,seconds:time,pulse,middle,strength:piece.opacity,turn:0,grow:1,swell:0,ring:0,...values}))gl.uniform1f(at(shader,name),v);
 }
 const draw=piece=>gl.drawElements(gl.TRIANGLES,piece.count,gl.UNSIGNED_INT,0);
 return (gates,basis,scale)=>{
  // The scene's depth is in a texture, so this buffer is free to sort a gate.
  gl.depthMask(true);gl.clear(gl.DEPTH_BUFFER_BIT);
  gl.disable(gl.CULL_FACE);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);
  for(const gate of gates){
   // One turn in 32 frames of 1/18 second, clockwise as in the sprite.
   const turn=-.115-gate.time*3.53429174;
   gl.disable(gl.DEPTH_TEST);
   use(bubble,part.bubble,gate,basis,scale);draw(part.bubble);
   for(const [out,ring] of gate.waves){
    use(bubble,part.bubble,gate,basis,scale,{ring,grow:(9+17*out)/radius});draw(part.bubble);
   }
   gl.enable(gl.DEPTH_TEST);gl.depthMask(true);
   use(glass,part.pyramid,gate,basis,scale,{turn});draw(part.pyramid);
   // The far edges show faintly through the glass.
   gl.depthMask(false);gl.disable(gl.DEPTH_TEST);
   use(bars,part.edges,gate,basis,scale,{turn,swell:.4,strength:.22});draw(part.edges);
   gl.enable(gl.DEPTH_TEST);
   gl.uniform1f(at(bars,'strength'),.8);draw(part.edges);
   for(const [sort,name,first,n] of [[2,'halo',0,sparks],[1,'ember',stars,sparks-stars],[0,'star',0,stars]]){
    use(cloud,part[name],gate,basis,scale);
    gl.uniform1i(at(cloud,'sort'),sort);gl.uniform1i(at(cloud,'first'),first);
    gl.drawElementsInstanced(gl.TRIANGLES,part[name].count,gl.UNSIGNED_INT,0,n);
   }
  }
  gl.depthMask(true);gl.bindVertexArray(null);
  gl.disable(gl.BLEND);gl.enable(gl.CULL_FACE);
 };
}

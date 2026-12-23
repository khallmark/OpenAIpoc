// Eight turns of the pyramid and sixteen bursts of sparks. A turn is 32 sprite
// frames of 1/18 second and a burst is 16, so the loop has no seam.
const portalLoop=128/9;
// Map-space centers, not array indices: a new week can replace every gate.
function portalFrame(seconds,positions,transits){
 const time=seconds*9%128/9;
 return positions.map(position=>{
  const waves=[];
  let surge=0;
  for(const {gate,direction,age,radius} of transits){
   if(age<0||age>=.5||!position.every((v,i)=>v===gate[i]))continue;
   const strength=(1-age*2)*Math.min(1,radius/12);
   waves.push([direction>0?age*2:1-age*2,strength]);
   surge+=strength;
  }
  const pulse=.5+.5*Math.sin(time*Math.PI*8/portalLoop+position[0]*.03);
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

// The game's gate: a dusty red four-sided pyramid that throws bursts of blue and
// white sparks, in the marbled ball of its UFOpaedia picture. Every shape, paint
// and glow comes from models/glb/dimension-gate.glb. This adds what moves: the
// turns, the paths of the sparks, bent light and the wave of a crossing.
// `model` is the file uploaded by the pen of models/live.js.
function portalRenderer(gl,link,model){
 const sparks=720;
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
 uniform float turn,grow,swell,side; // side 1 faces the eye, -1 is the far wall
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
 uniform float side;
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
  vec3 N=normalize(n)*side,V=eye();
  if(dot(N,V)<=0.)discard;
  hide();
  vec3 body=paint();
  float clear=smoothstep(.3,.6,body.g);
  // The sprite's light comes from screen left: orange there, blood red opposite.
  float right=dot(N,vec3(basis.y,-basis.x,0.))*side;
  body=mix(body,vec3(.91,.32,.12),smoothstep(.25,.75,-right)*.5*(1.-clear));
  body=mix(body,vec3(.47,.03,.03)*(.55+body.r*.7),smoothstep(.2,.62,right)*(1.-.5*clear));
  float glint=pow(max(0.,dot(N,normalize(vec3(-basis.y,basis.x,0.)*.7+vec3(0.,0.,.5)+V))),60.);
  body+=vec3(1.,.8,.7)*.12*glint+vec3(.5,.7,1.)*.25*surge();
  if(side<0.){color=vec4(body*.6,1.)*.6;return;}
  // Bend the city behind the clear foot, never a nearer roof.
  vec2 through=clamp(screen()-across(N)*scale*2.5,vec2(0.),vec2(1.));
  if(texture(depthMap,through).r<clipDepth(near))through=screen();
  float a=strength-.3*clear,bend=.35*clear;
  color=vec4(min(body*(1.+.1*pulse),vec3(1.))*a+texture(image,through).rgb*(1.-a)*bend,a+(1.-a)*bend);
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
  vec3 N=normalize(n)*side,V=eye();
  float facing=dot(N,V);
  if(facing<=0.)discard;
  hide();
  float off=sqrt(max(0.,1.-facing*facing)),edge=1.-smoothstep(1.-fwidth(off)*1.5,1.,off);
  if(ring>0.){
   color=vec4(.45,.8,1.,.5)*pow(off,26.)*edge*ring*.8;
   return;
  }
  vec3 marble=paint();
  float rim=pow(off,5.),pale=smoothstep(.62,.85,marble.r);
  // The far wall carries the marble. The near one stays thin over the pyramid.
  // At city scale it steps back, as the sprite shows only pyramid and sparks.
  float a=edge*strength*mix(1.,.55,smoothstep(.1,.35,pixel()))*(side<0.?.8+.4*rim:.04+.1*pale+.8*rim)*(1.+.5*surge());
  color=vec4(marble*(1.+.25*rim),1.)*min(a,1.);
  if(side>0.)return;
  vec2 bent=clamp(screen()+across(N)*scale*2.5*rim,vec2(0.),vec2(1.));
  float lens=texture(depthMap,bent).r>=clipDepth(near)?edge*smoothstep(.2,.9,rim)*.8:0.;
  color+=vec4(texture(image,bent).rgb,1.)*lens*(1.-color.a);
 }`);
 const cloud=link(shared+place+`
 uniform float kind; // 0 the white rod, 1 the blue one
 out vec3 n;
 flat out float near,shade;
 float rnd(int i,int j){
  uint x=uint(i)*1973u+uint(j)*9277u+26699u;
  x^=x>>16;x*=0x7feb352du;x^=x>>15;x*=0x846ca68bu;x^=x>>16;
  return float(x>>8)/16777216.;
 }
 void main(){
  int i=gl_InstanceID;
  // Half the sparks belong to a burst: they appear through its 16 frames and go
  // out together. The rest come and go at any time.
  bool burst=i%2==0;
  float run=seconds*1.125+(burst?0.:rnd(i,12));
  int seed=i*64+int(mod(floor(run),16.));
  float birth=burst?.8*rnd(seed,10):0.,life=(fract(run)-birth)/(1.-birth);
  float out1=0.,surge=0.;
  for(int j=0;j<4;j++)if(j<count){out1+=5.*waves[j].x*waves[j].y;surge+=waves[j].y;}
  // Straight out from the pyramid, white near it and blue farther away.
  float z=2.*rnd(seed,1)-1.,a=6.2831853*rnd(seed,2),far=pow(rnd(seed,3),1.3);
  vec3 way=vec3(vec2(cos(a),sin(a))*sqrt(1.-z*z),z);
  float r=7.5+9.5*far+(1.+4.*far)*life;
  bool blue=r+7.*rnd(seed,5)>15.5;
  // They flicker, as the sprite's pixels do from frame to frame.
  float flick=smoothstep(-.75,-.35,sin(6.2831853*(floor(3.+5.*rnd(seed,6))*life+rnd(seed,11))));
  float shine=smoothstep(0.,.06,life)*(1.-smoothstep(.86,1.,life))*flick;
  gl_Position=vec4(2.,2.,2.,1.);
  if(life<0.||shine<.02||blue!=(kind>.5))return;
  vec3 p=way*(r+out1)+vec3(0.,0.,3.2);
  // Keep the pyramid's face clear, as the sprite does.
  float beside=length(flatten(p-vec3(0.,0.,middle)));
  if(toward(p)>0.&&beside<7.&&rnd(seed,7)>.15)return;
  // A rod is drawn as a flat bar along its projected path.
  float px=pixel(),wide=max(1.5+.8*rnd(seed,8),4.5*px),reach=max(.4+1.7*pow(rnd(seed,9),3.)+.4*surge,1.2*px);
  vec2 along=flatten(way+.9*(vec3(rnd(seed,13),rnd(seed,14),rnd(seed,15))-.5));float seen=length(along);
  along=seen>.05?along/seen:vec2(1.,0.);
  vec2 q=vec2(position.x*max(wide*.29,reach*seen),position.y*wide);
  n=normal;shade=shine;near=toward(p);
  gl_Position=clip(flatten(p)+along*q.x+vec2(-along.y,along.x)*q.y,near);
 }`,shared+`
 in vec3 n;
 flat in float near,shade;
 out vec4 color;
 void main(){
  if(texelFetch(depthMap,ivec2(gl_FragCoord.xy),0).r<clipDepth(near)||n.z<0.)discard;
  // A crisp bar in a narrow glow, all from the turn of the round rod.
  float core=smoothstep(.74,.86,n.z);
  color=vec4(mix(tint,vec3(1.),.2*core),1.)*max(core,.4*n.z*n.z)*shade;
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
  for(const [name,v] of Object.entries({depth,seconds:time,pulse,middle,strength:piece.opacity,turn:0,grow:1,swell:0,ring:0,side:1,...values}))gl.uniform1f(at(shader,name),v);
 }
 const draw=piece=>gl.drawElements(gl.TRIANGLES,piece.count,gl.UNSIGNED_INT,0);
 return (gates,basis,scale)=>{
  // The scene's depth is in a texture, so this buffer is free to sort a gate.
  gl.depthMask(true);gl.clear(gl.DEPTH_BUFFER_BIT);
  gl.disable(gl.CULL_FACE);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);
  for(const gate of gates){
   // One turn in 32 frames of 1/18 second, clockwise as in the sprite. The
   // marble turns the other way, once in a loop.
   const turn=-.11-gate.time*3.53429174,drift=gate.time*Math.PI*2/portalLoop;
   gl.disable(gl.DEPTH_TEST);
   use(bubble,part.bubble,gate,basis,scale,{turn:drift,side:-1});draw(part.bubble);
   use(glass,part.pyramid,gate,basis,scale,{turn,side:-1});draw(part.pyramid);
   use(bars,part.edges,gate,basis,scale,{turn,swell:.4,strength:.25});draw(part.edges);
   gl.enable(gl.DEPTH_TEST);gl.depthMask(true);
   use(glass,part.pyramid,gate,basis,scale,{turn});draw(part.pyramid);
   gl.depthMask(false);
   use(bars,part.edges,gate,basis,scale,{turn,swell:.3,strength:.3});draw(part.edges);
   for(const [kind,rod] of [part.cool,part.hot].entries()){
    use(cloud,rod,gate,basis,scale,{kind:1-kind});
    gl.drawElementsInstanced(gl.TRIANGLES,rod.count,gl.UNSIGNED_INT,0,sparks);
   }
   gl.disable(gl.DEPTH_TEST);
   use(bubble,part.bubble,gate,basis,scale,{turn:drift});draw(part.bubble);
   for(const [out,ring] of gate.waves){
    use(bubble,part.bubble,gate,basis,scale,{ring,grow:(9+17*out)/radius});draw(part.bubble);
   }
  }
  gl.depthMask(true);gl.bindVertexArray(null);
  gl.disable(gl.BLEND);gl.enable(gl.CULL_FACE);gl.enable(gl.DEPTH_TEST);
 };
}

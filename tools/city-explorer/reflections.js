// Bake seamless turbulence once. Both cloud layers sample this single R8 tile.
function cloudTile(){
 const size=512,pixels=new Uint8Array(size*size);
 let seed=177;
 for(let cells=4,weight=103;cells<=256;cells*=2,weight*=.6){
  const grid=Float32Array.from({length:cells*cells},()=>{
   seed=(Math.imul(seed,1664525)+1013904223)>>>0;
   return seed/4294967296;
  });
  const fade=x=>x*x*(3-2*x);
  for(let y=0;y<size;y++){
   const v=y*cells/size,j=Math.floor(v),t=fade(v-j),a=j*cells,b=(j+1)%cells*cells;
   for(let x=0;x<size;x++){
    const u=x*cells/size,i=Math.floor(u),k=(i+1)%cells,s=fade(u-i);
    const top=grid[a+i]*(1-s)+grid[a+k]*s,bottom=grid[b+i]*(1-s)+grid[b+k]*s;
    pixels[y*size+x]+=Math.round(weight*(top*(1-t)+bottom*t));
   }
  }
 }
 const tile=gl.createTexture();
 gl.activeTexture(gl.TEXTURE13);gl.bindTexture(gl.TEXTURE_2D,tile);
 gl.texImage2D(gl.TEXTURE_2D,0,gl.R8,size,size,0,gl.RED,gl.UNSIGNED_BYTE,pixels);
 // The clouds read the full size, and the fog of the Alien Dimension softer copies.
 gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.generateMipmap(gl.TEXTURE_2D);
 gl.activeTexture(gl.TEXTURE0);
 return tile;
}
let clouds;
// Where a pixel of the finished scene lies in the world. Needs the uniforms of view().
const viewGLSL=`float depth(vec2 uv){
 float z=texture(depthMap,uv).r;
 return flight?.5/max(1e-6,1.-z):(z-.5)*10000.;
}
// Invert project() for both the overview and perspective camera. The city
// compresses vertical distances before (flight) or during (overview) rotation.
vec3 worldPoint(vec2 uv,float d){
 vec2 xy=(2.*uv-1.)/scale*(flight?d:1.);
 float c=basis.w*(flight?1.:sqrt(2./3.)),t=basis.z;
 vec2 plane=vec2(-t*xy.y-c*d,c*xy.y-t*d)/(t*t+c*c);
 return camera+vec3(vec2(basis.y,-basis.x)*xy.x+basis.xy*plane.x,plane.y*(flight?sqrt(1.5):1.));
}
`;
// Trace in camera space against the same depth buffer used to hide the fleet.
const mirrors=link(`#version 300 es
out vec2 st;
void main(){st=vec2(gl_VertexID&1,gl_VertexID>>1)*2.;gl_Position=vec4(st*2.-1.,0.,1.);}`,
`#version 300 es
precision highp float;
uniform highp sampler2D image,normals,depthMap,cloudMap;
uniform vec2 scale;
uniform vec4 basis;
uniform vec3 camera,impact;
uniform float flash,waterTime,night;
uniform bool flight,debugHits,inMotion;
in vec2 st;
out vec4 color;
${viewGLSL}vec3 stormSky(vec3 ray){
 // A curved ceiling rolls into the haze instead of stretching at the horizon.
 float h=max(0.,ray.z);
 vec2 p=camera.xy+ray.xy*(295.-camera.z)/sqrt(h*h+.055);
 vec2 wind=vec2(13.,-5.)*waterTime;
 vec2 uv=(p-wind)/1320.;
 float high=textureLod(cloudMap,(p*.64-wind*1.35)/940.+.37,0.).r;
 float low=textureLod(cloudMap,uv,0.).r;
 float detail=textureLod(cloudMap,uv*3.7+high*.08,0.).r;
 float body=smoothstep(.31,.73,low+.43*(high-.5)+.32*(detail-.5));
 float edge=textureLod(cloudMap,uv+vec2(.009,-.016),0.).r-low;
 vec3 haze=mix(vec3(.61,.69,.76),vec3(.17,.23,.34),night);
 vec3 light=mix(vec3(.74,.81,.87),vec3(.24,.33,.5),night);
 vec3 dark=mix(vec3(.12,.17,.25),vec3(.014,.022,.062),night);
 vec3 sky=mix(light,dark,clamp(.16+.81*body+.32*(high-.5)-edge,0.,1.));
 vec2 delta=p-impact.xy;
 float glow=1./(1.+dot(delta,delta)/125000.);
 float charge=flash*(.32+.54*glow)*(.32+high*.65+.34*(1.-body));
 return mix(mix(haze,sky,smoothstep(-.025,.175,ray.z)),vec3(.68,.8,1.),min(.88,charge));
}
uniform vec3 sunWay,sunTint;
vec3 clearSky(vec3 ray){
 float h=clamp(ray.z,0.,1.);
 vec3 haze=mix(vec3(.67,.78,.86),vec3(.105,.17,.29),night),high=mix(vec3(.2,.42,.72),vec3(.012,.022,.065),night);
 float near=max(0.,dot(ray,sunWay)),low=1.-smoothstep(.05,.5,sunWay.z);
 vec3 sky=mix(haze,high,pow(h,.42));
 sky=mix(sky,vec3(1.,.56,.3),low*(1.-.75*night)*.75*pow(near,3.)*exp(-h*3.5));
 sky+=sunTint*(.35*pow(near,48.)+1.2*smoothstep(.9994,.9998,near))*(1.-night);
 vec3 c=floor(ray*230.);
 float star=fract(sin(dot(c,vec3(12.9898,78.233,37.719)))*43758.5453);
 vec3 f=fract(ray*230.)-.5;
 sky+=night*smoothstep(.02,.25,h)*smoothstep(.9965,1.,star)*(1.-smoothstep(.05,.3,length(f)));
 return sky;
}
vec4 illuminate(vec4 base,vec4 m,vec3 world){
 // The shield and other glass let the sky through.
 if(base.a<.999 && flight && waterTime<0.)return vec4(base.rgb+(1.-base.a)*clearSky(normalize((world-camera)*vec3(1.,1.,.8165))),1.);
 if(base.a==0. && flight && waterTime>=0.)return vec4(stormSky(normalize(world-camera)),1.);
 if(flash<=0.)return base;
 vec3 tint=vec3(.64,.79,1.);
 if(base.a==0.)return base;
 vec3 delta=impact+vec3(0.,0.,7.)-world;
 float falloff=1./(1.+dot(delta,delta)*.0014);
 vec3 normal=m.rgb*2.-1.;
 float local=falloff*(.32+1.7*max(0.,dot(normal,normalize(delta))));
 float sky=.24+.39*max(normal.z,0.);
 vec3 light=(sky+local)*(.07+1.36*base.rgb+.23*m.a);
 base.rgb+=(1.-base.rgb)*min(vec3(.97),light*tint*flash);
 return base;
}
// Each patch of asphalt has its own drop clock. The crest deflects the
// reflection ray as well as catching the light from the sky.
void water(vec3 p,bool road,inout vec3 n,inout vec3 rgb){
 float pixels=scale.x*float(textureSize(image,0).x)*.5;
 if(flight)pixels/=max(1.,length(camera-p));
 if(pixels<.85)return;
 float glint=0.;
 if(road){
  vec2 cell=floor(p.xy/13.);
  float clock=waterTime*1.22+fract(dot(cell,vec2(.438,.769)));
  vec3 hash=fract(vec3(cell,floor(clock))*.1031);
  hash+=dot(hash,hash.yzx+33.33);
  vec2 center=.31+.38*fract((hash.xx+hash.yz)*hash.zy);
  vec2 r=p.xy-13.*(cell+center);
  float age=fract(clock),radius=length(r),wave=radius-age*4.;
  float envelope=(1.-age)*smoothstep(0.,.08,age);
  float ridge=(1.-smoothstep(.08,.36,abs(wave)))*envelope;
  glint=ridge+.5*(1.-smoothstep(.06,.27,abs(wave+.78)))*envelope;
  n.xy+=r/max(.1,radius)*.19*ridge;
 }else if(abs(n.z)<.24 && p.z>3. && p.z<170.){
  float u=abs(n.x)>abs(n.y)?p.y:p.x;
  float lane=floor(u/6.),seed=fract(lane*.61803);
  float flow=fract(p.z/21.+waterTime*(.6+.5*seed)+seed*13.);
  float track=mod(u,6.)-1.-seed*4.+.19*sin(p.z*.45+seed*8.);
  glint=(1.-smoothstep(.05,.28,abs(track)))*(1.-smoothstep(.01,.54,flow));
  n.z-=.06*glint;
 }
 rgb+=vec3(.42,.73,1.)*glint*(road?.29:.14)*smoothstep(.85,2.,pixels)*(1.+flash);
}
void main(){
 vec4 base=texture(image,st),m=texture(normals,st);
 bool road=m.a>.5;
 if(road)m.a-=.5;
 float d=depth(st);
 vec3 world=worldPoint(st,d);
 color=debugHits?vec4(0.,0.,0.,1.):illuminate(base,m,world);
 if(base.a==0.)return;
 vec3 n=normalize(2.*m.rgb-1.);
 if(waterTime>=0. && !debugHits && !inMotion)water(world,road,n,color.rgb);
 if(m.a<.08)return;
 if(inMotion && (!road || (flight && d>180.)))return;
 vec2 xy=(2.*st-1.)/scale;
 vec3 pos=vec3(xy*(flight?d:1.),d);
 float forward=dot(n.xy,basis.xy);
 vec3 viewNormal=normalize(vec3(dot(n.xy,vec2(basis.y,-basis.x)),n.z*basis.w-forward*basis.z,-forward*basis.w-n.z*basis.z));
 vec3 dir=reflect(flight?normalize(pos):vec3(0.,0.,1.),viewNormal);
 float previous=0.,last=0.;
 // The steps grow with the distance. A long one jumps over the head of a street lamp and
 // breaks its reflection into flecks, so a still view caps them. Phones and moving views
 // cannot afford that many.
 float pace=inMotion?4.4:${window.touchGPU?'2.':'1.'},reach=pace>1.?100.:1.8;
 for(float i=pace;last<98.;i+=pace){
  float t=min(last+reach,i*(.74+.17*i));
  vec3 p=pos+t*dir;
  if(flight && p.z<.5)break;
  vec2 uv=.5+.5*scale*p.xy/(flight?p.z:1.);
  vec2 edge=min(uv,1.-uv);
  if(min(edge.x,edge.y)<=0.)break;
  float diff=p.z-depth(uv);
  if(diff>=0. && previous<0.){
   float lo=last,hi=t;
   for(int j=0;j<4;j++){
    float mid=(hi+lo)*.5;
    vec3 test=pos+dir*mid;
    vec2 probe=.5+.5*scale*test.xy/(flight?test.z:1.);
    if(test.z>=depth(probe)){hi=mid;uv=probe;}else lo=mid;
   }
   // The picture holds only the near side of things. A ray far behind it passes by,
   // and between the two the hit fades, or ripples would cut it into flecks.
   float solid=1.-smoothstep(3.,9.,pos.z+dir.z*hi-depth(uv));
   if(solid<=0.){previous=diff;last=t;continue;}
   vec3 hit=illuminate(texture(image,uv),texture(normals,uv),worldPoint(uv,depth(uv))).rgb;
   float weight=m.a*solid*smoothstep(0.,.08,min(edge.x,edge.y))*(1.-smoothstep(56.,100.,t));
   color.rgb=debugHits?hit:mix(color.rgb,hit,weight);
   break;
  }
  previous=diff;last=t;
 }
}`);
const sceneFrame=gl.createFramebuffer(),targets=[gl.createTexture(),gl.createTexture(),gl.createTexture()];
let targetW,targetH;
function beginReflections(w,h){
 gl.bindFramebuffer(gl.FRAMEBUFFER,sceneFrame);
 // The battle pass narrows the draw buffers. Restore normals even without a resize.
 gl.drawBuffers([gl.COLOR_ATTACHMENT0,gl.COLOR_ATTACHMENT1]);
 if(w===targetW && h===targetH)return;
 for(const [i,texture] of targets.entries()){
  const depth=i===2;
  gl.activeTexture(gl.TEXTURE10+i);gl.bindTexture(gl.TEXTURE_2D,texture);
  gl.texImage2D(gl.TEXTURE_2D,0,depth?gl.DEPTH_COMPONENT24:gl.RGBA8,w,h,0,depth?gl.DEPTH_COMPONENT:gl.RGBA,depth?gl.UNSIGNED_INT:gl.UNSIGNED_BYTE,null);
  for(const name of [gl.TEXTURE_MIN_FILTER,gl.TEXTURE_MAG_FILTER])gl.texParameteri(gl.TEXTURE_2D,name,i?gl.NEAREST:gl.LINEAR);
  gl.framebufferTexture2D(gl.FRAMEBUFFER,depth?gl.DEPTH_ATTACHMENT:gl.COLOR_ATTACHMENT0+i,gl.TEXTURE_2D,texture,0);
 }
 if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw Error('Reflection buffer unavailable');
 gl.activeTexture(gl.TEXTURE0);targetW=w;targetH=h;
}
function view(loc){
 const zoom=flying?flightZoom:s;
 gl.uniform1i(loc('flight'),flying);gl.uniform3f(loc('camera'),X,Y,Z);
 gl.uniform4f(loc('basis'),Math.cos(angle),Math.sin(angle),Math.sin(tilt),Math.cos(tilt));
 gl.uniform2f(loc('scale'),zoom*2/innerWidth,zoom*2/innerHeight);
}
function reflectScene(moving=false){
 gl.bindFramebuffer(gl.FRAMEBUFFER,null);
 gl.useProgram(mirrors);
 const loc=name=>gl.getUniformLocation(mirrors,name);
 // Craft bind their own textures on some of these units; see models/live.js.
 for(const [i,name] of ['image','normals','depthMap'].entries()){
  gl.activeTexture(gl.TEXTURE10+i);gl.bindTexture(gl.TEXTURE_2D,targets[i]);
  gl.uniform1i(loc(name),10+i);
 }
 gl.activeTexture(gl.TEXTURE0);
 if(flying && waterTime>=0.)clouds??=cloudTile();
 gl.uniform1i(loc('cloudMap'),13);gl.uniform1f(loc('night'),clamp((sunHour-16)/3,0,1));
 gl.uniform1i(loc('debugHits'),lightingPass===8);
 gl.uniform1i(loc('inMotion'),moving && !lightingPass);
 gl.uniform3fv(loc('impact'),impact??[0,0,-10000]);
 gl.uniform1f(loc('flash'),flash);gl.uniform1f(loc('waterTime'),waterTime);
 view(loc);
 gl.disable(gl.CULL_FACE);gl.disable(gl.DEPTH_TEST);gl.drawArrays(gl.TRIANGLES,0,3);
 if(flying && flash && impact && !lightingPass){
  const distance=Math.hypot(impact[0]-X,impact[1]-Y);
  if(distance<385){
   drawBolt??=flightBolt();drawBolt(flash*clamp((385-distance)/60,0,1));
  }
 }
 gl.enable(gl.CULL_FACE);gl.enable(gl.DEPTH_TEST);gl.useProgram(program);
 drawMurk(moving);
 if(!moving && sunHour>17 && !lightingPass)bloom(Math.min(1,(sunHour-17)/2)*(1.-flash*.72));
}

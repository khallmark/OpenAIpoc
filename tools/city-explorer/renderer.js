// WebGL renderer
// Project along the skyline sweep's sun direction onto z=0. Leave room at
// the edges for shadows from the highest buildings and their rooftop trim.
const sunlight=`
uniform bool casting;
uniform vec3 toSun;
uniform float evening;
uniform vec3 localShadow; // world origin and texture size, zero for city-wide
vec3 lightSpace(vec3 point){
 vec2 ground=point.xy-point.z*toSun.xy;
 if(localShadow.z>0.)return vec3((ground+48.*toSun.xy-localShadow.xy)/1024.,(168.-point.z)/192.);
 if(evening>=0.)return vec3((ground+8.+160.*max(toSun.xy,vec2(0.)))/(3216.+160.*abs(toSun.xy)),(168.-point.z)/192.);
 return vec3((ground+vec2(8.,88.))/3376.,(168.-point.z)/192.);
}`;
const projection=`
uniform vec3 center;
uniform vec2 scale;
uniform vec4 angle;
uniform bool flight;
vec4 project(vec3 point){
 if(casting)return vec4(lightSpace(point)*2.-1.,1.);
 vec3 p=point-center;
 float depth=dot(p.xy,angle.xy);
 if(flight){
  p.z*=sqrt(2./3.);
  float forward=-depth*angle.w-p.z*angle.z;
  vec2 screen=vec2(dot(p.xy,vec2(angle.y,-angle.x)),p.z*angle.w-depth*angle.z);
  // Near plane at half a unit; distant geometry disappears into haze.
  return vec4(screen*scale,forward-1.,forward);
 }
 return vec4(vec2(dot(p.xy,vec2(angle.y,-angle.x)),p.z*angle.w-depth*angle.z)*scale,
             -(depth*angle.w+p.z*angle.z)/5000.,1.);
}`;
const vs=`#version 300 es
${sunlight}
${projection}
layout(location=0) in vec4 cell;
layout(location=1) in vec4 rect;
// What the City's GLB models say about the ground: a corner in its tile and the light of
// the face, or no light for any other rectangle, then the corner's place in the sprite.
layout(location=2) in vec4 side;
layout(location=3) in vec2 skin;
uniform int style;
uniform bool detail;
uniform bool sharedShapes,traffic;
uniform highp sampler2D models;
vec4 modelData(int index){return texelFetch(models,ivec2(index%2048,index/2048),0);}
out vec3 world;
out vec2 uv;
out vec2 glazing;
flat out vec4 tile;
flat out float shade;
// Battle damage per placement: soot, collapse progress and a seed. A falling
// building leans away from its seed direction and settles into a rubble heap.
flat out vec3 harm;
vec3 collapse(vec3 v,vec3 h){
 float c=h.y,above=max(v.z,0.);
 float n=fract(sin(dot(floor(v.xy*.3)+h.z*31.,vec2(12.9898,78.233)))*43758.545);
 float rubble=min(above,2.+6.*n+.06*above);
 vec2 lean=vec2(cos(h.z*6.2832),sin(h.z*6.2832));
 v.xy+=lean*above*(.22*sin(3.1416*min(1.,c*1.3))+.1*c);
 v.z=mix(v.z,rubble,c*step(0.,v.z));
 return v;
}
void main(){
 glazing=vec2(-1.);
 harm=vec3(0.);shade=1.;
 if(detail){
  vec4 vertex=cell,material=rect;
  if(sharedShapes&&!traffic){
   int id=int(cell.x)*2;
   vec4 pose=modelData(id);
   vec4 state=modelData(id+1);harm=state.yzw;
   int index=(gl_VertexID+int(state.x))*2;
   vertex=modelData(index);material=modelData(index+1);
   if(pose.w==1.)vertex.xy=vec2(-vertex.y,vertex.x);
   if(pose.w==2.)vertex.xy=-vertex.xy;
   if(pose.w==3.)vertex.xy=vec2(vertex.y,-vertex.x);
   if(material.w<0.)glazing.y=vertex.z;
   if(harm.y>0.)vertex.xyz=collapse(vertex.xyz,harm);
   vertex.xyz+=pose.xyz;
   if(material.z<0.){
    glazing=vec2(-material.z-1.,material.w)+floor(pose.xy/32.)+vec2(0.,pose.z/8.);
    material.zw=vec2(0.);
   }
  }
  world=vertex.xyz;uv=material.xy;tile=vec4(vertex.w,-2.,material.zw);
  gl_Position=project(world);return;
 }
 int dir=int(cell.w)&7;
 vec2 q=vec2(gl_VertexID&1,(gl_VertexID>>1)&1);
 vec2 xy=vec2(mod(rect.x,32.),floor(rect.x/32.))+vec2(mod(rect.y,64.),floor(rect.y/64.))*q;
 float d=floor(cell.w/8.);
 vec3 local=dir<2?vec3(d,xy):dir<4?vec3(xy.x,d,xy.y):vec3(xy,d);
 shade=dir==4?1.:dir==0?.68:dir==1?.92:dir==2?.87:.74;
 bool authored=style==0&&side.w>0.;
 if(authored){local=side.xyz;shade=side.w;}
 if((cell.z>=32.&&style!=0)||(cell.z>=16.&&cell.z<32.&&style==0)){
  gl_Position=vec4(2.,2.,2.,1.);return;
 }
 world=vec3(cell.xy,mod(cell.z,16.))*vec3(32.,32.,16.)+local;
 gl_Position=project(world);
 float plane=style==0?1.+mod(floor(rect.w/1024.),32.):32.-d;
 if(style==0 && rect.w>=32768.)local.xy=32.-local.xy;
 if(dir==1)local.x=plane;
 if(dir==3)local.y=plane;
 uv=authored?skin:vec2(32.+local.x-local.y,16.+(local.x+local.y)*.5-local.z);
 float id=mod(rect.w,1024.);
 tile=vec4(rect.z,id,float(dir),dir==4&&id>=941.&&id<=946.?2.:1.);
}`;
// Far ground fades into the sky of its own world.
const haze=sites?'vec3(.45,.42,.52)':'dusk?vec3(.99,.66,.49):vec3(.77,.89,.96)',nightHaze=sites?'vec3(.10,.08,.17)':'vec3(.105,.17,.29)';
// Enhanced compiles its own copy with `named` holding surface-light.js. Without
// it, the text of this shader stays the same.
const fs=(moving,named=null)=>`#version 300 es
precision highp float;
precision highp int;
${sunlight}
#define NEARBY_BLOCKS
${nearbyGLSL}
uniform vec3 sceneSky, sceneKey, sceneSun;
uniform highp sampler2DShadow sunDepth;
uniform vec4 angle;
uniform vec3 center;
uniform bool lighting,dusk,flight,traffic;
in vec3 world;
in vec2 uv;
in vec2 glazing;
flat in vec4 tile;
flat in float shade;
uniform int style;
uniform bool upscale,unpainted;
const bool inMotion=${moving};
uniform sampler2D atlas,shadows;
${window.relief}
uniform highp sampler3D voxels;
uniform highp sampler2D street;
uniform float night;
uniform float wet;
uniform highp sampler3D bounce;
uniform vec2 beacon;
${moving?'const int passView=0;':'uniform int passView;'}
layout(location=0) out vec4 color;
layout(location=1) out vec4 surfaceInfo;
flat in vec3 harm;
// Battle scars (center, radius), their bounds, and short-lived explosion lights.
uniform vec4 blasts[64],blastBox;
// Up to eight scar indices + 1 per 32-voxel city cell, in two RGBA texels.
uniform sampler2D scarCells;
uniform int blastCount;
uniform float battleTime;
// Towers that broke open or fell: middle, radius and foot. Light passes them.
uniform vec4 opened[8];
uniform int openedCount;
// How much of a light gets past the buildings, from the solid cells in green.
float nearbyPath(vec3 from,vec3 to){
 // Cells are coarse, so skip what is right at the light or at this surface.
 vec3 way=to-from;
 float far=length(way),reach=far-20.;
 if(reach<=0.)return 1.;
 int count=int(${window.touchGPU?'min(12.,ceil(reach/20.))':'min(24.,ceil(reach/10.))'});
 float open=1.;
 for(int i=0;i<count;i++){
  vec3 p=from+way*(8.+(float(i)+.5)*reach/float(count))/far;
  if(any(lessThan(p.xy,vec2(0.)))||any(greaterThan(p.xy,vec2(3200.)))||p.z>192.)continue;
  float solid=textureLod(voxels,p/vec3(3200.,3200.,192.),0.).g;
  if(solid<.3)continue;
  bool gone=false;
  for(int j=0;j<openedCount;j++)if(length(p.xy-opened[j].xy)<opened[j].z&&p.z>opened[j].w)gone=true;
  if(!gone)open=min(open,1.-smoothstep(.3,.7,solid));
  if(open<.02)return 0.;
 }
 return open;
}
float hash2(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float noise2(vec2 p){
 vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
 return mix(mix(hash2(i),hash2(i+vec2(1,0)),f.x),mix(hash2(i+vec2(0,1)),hash2(i+1.),f.x),f.y);
}
vec2 lookup(float id){return vec2(mod(id,32.)*80.,floor(id/32.)*64.)+8.+clamp(uv,vec2(0.),vec2(64.,48.));}
// Reconstruct between texel centers in sprite space. Favor the diagonal whose
// endpoints agree, falling back to bilinear on flat areas or ambiguous dithering.
${named?'vec4 blend=vec4(0.);\n':''}vec3 reconstruct(vec2 coord){
 vec2 p=coord-.5, f=fract(p);
 ivec2 i=ivec2(floor(p));
 vec3 a=texelFetch(atlas,i,0).rgb, b=texelFetchOffset(atlas,i,0,ivec2(1,0)).rgb;
 vec3 c=texelFetchOffset(atlas,i,0,ivec2(0,1)).rgb, d=texelFetchOffset(atlas,i,0,ivec2(1,1)).rgb;
 float ad=length(a-d), bc=length(b-c);
 float edge=(bc-ad)/(ad+bc+.08);
 float w=mix(f.x*f.y,edge>0.?min(f.x,f.y):max(f.x+f.y-1.,0.),abs(edge));
 vec4 weights=vec4(1.-f.x-f.y+w,f.x-w,f.y-w,w);
 // The original isometric trim advances two columns per row. If both
 // continuations agree, interpolate across the run in half-row increments.
 vec3 tl=texelFetchOffset(atlas,i,0,ivec2(-1,0)).rgb, tr=texelFetchOffset(atlas,i,0,ivec2(2,0)).rgb;
 vec3 bl=texelFetchOffset(atlas,i,0,ivec2(-1,1)).rgb, br=texelFetchOffset(atlas,i,0,ivec2(2,1)).rgb;
 float down=mix(length(tl-d),length(a-br),f.x), up=mix(length(bl-b),length(c-tr),f.x);
 float slope=(up-down)/(up+down+.025);
 float t=2.*f.y-(slope>0.?f.x:1.-f.x);
 vec4 run=max(vec4(0.),1.-abs(t-vec4(0.,-1.,2.,1.)));
 weights=mix(weights,slope>0.?run:run.yxwz,smoothstep(.4,.95,abs(slope)));
 mat4x3 taps=mat4x3(a,b,c,d);
 // Tighten transitions by reducing the weight of colors far from the estimate.
 // Reweight whole colors, not channels, to avoid false hues on neon trim.
 vec3 v=taps*weights;
 vec4 dist=vec4(dot(a-v,a-v),dot(b-v,b-v),dot(c-v,c-v),dot(d-v,d-v));
 weights/=.002+dist+.32*dot(weights,dist);
${named?' blend=weights;\n':''} return taps*weights/dot(weights,vec4(1.));
}
vec4 surfaceSample(vec2 coord,vec2 size){
 // The solid strips on custom meshes use a single palette entry, never its neighbors.
 if(tile.y==-2.&&tile.z==1.)return texelFetch(atlas,ivec2(coord),0);
 // Curved glass blends along the palette row, never into neighboring sprites.
 if(coord.y>size.y-1.)return textureLod(atlas,coord/size,0.);
 vec2 dx=dFdx(coord),dy=dFdy(coord);
 if(!upscale || inMotion)return textureGrad(atlas,coord/size,dx/size,dy/size);
 float footprint=sqrt(max(dot(dx,dx),dot(dy,dy)));
 // Fade into the existing mip chain before a screen pixel covers a whole texel.
 if(footprint<=.4)return vec4(reconstruct(coord),texelFetch(atlas,ivec2(coord),0).a);
 vec4 filtered=textureLod(atlas,coord/size,log2(footprint)-.22);
 if(footprint<1.)filtered.rgb=mix(reconstruct(coord),filtered.rgb,smoothstep(.4,1.,footprint));
 return filtered;
}
// Compare heights before filtering to avoid stair steps along cast shadows.
vec4 shadowWeights(float f){
 vec4 d=vec4(-1.,0.,1.,2.)-f;
 vec4 w=1.-.25*d*d;
 w*=w;
 return w/dot(w,vec4(1.));
}
float shadowCoverage(float receiver){
 ivec2 size=textureSize(shadows,0);
 vec2 p=world.xy-.5;
 ivec2 base=ivec2(floor(p))-1;
 ivec4 cols=clamp(base.x+ivec4(0,1,2,3),0,size.x-1);
 vec4 wx=shadowWeights(fract(p.x)),wy=shadowWeights(fract(p.y));
 float coverage=0.;
 for(int y=0;y<4;y++){
  int row=clamp(base.y+y,0,size.y-1);
  vec4 ceiling=255.*vec4(texelFetch(shadows,ivec2(cols.x,row),0).r,
                         texelFetch(shadows,ivec2(cols.y,row),0).r,
                         texelFetch(shadows,ivec2(cols.z,row),0).r,
                         texelFetch(shadows,ivec2(cols.w,row),0).r);
  coverage+=wy[y]*dot(wx,smoothstep(1.,3.,ceiling-receiver));
 }
 return coverage;
}
// The Alien Dimension names its materials: 3 lava, 4 crystal, 5 flesh, 6 flora.
// The city infers glass, leaves, metal and wet road from its paint instead.
const bool alien=${!!sites};
${sites?lavaGLSL+lavaTerrainGLSL:''}
float made(float kind){return alien && tile.w==kind?1.:0.;}
float molten(vec3 paint){return made(3.)*smoothstep(.3,.6,paint.r-paint.b);}
float localGlass=0.;${named?`
// The material number of this texel, see citysurfaces.mjs. Zero is unknown, and
// keeps the color rules below. The top bit marks a texel painted in a plain ink.
uniform highp usampler2D surfaceNumbers;
uniform float lampOn;
int known=0;
${sites?`// Its models name their surfaces, so the Alien Dimension needs no file of numbers. Seven is
// the tissue in the cuts of the live game.
int alienMaterial(){return tile.w==3.?19:tile.w==4.?20:tile.w==5.?21:tile.w==6.?22:tile.w==7.?24:18;}
`:''}#define grain2 noise2
${named.finishGLSL}${named.detailGLSL}${named.sheenGLSL}${named.nearbySheenGLSL}${named.chartGLSL}
// Two numbers have no average. Far away, whole blocks of texels share one, so it
// stays put on the building instead of flickering with the camera.
int numberAt(vec2 coord){
 vec2 dx=dFdx(coord),dy=dFdy(coord);
 float texels=exp2(clamp(ceil(log2(max(.001,sqrt(max(dot(dx,dx),dot(dy,dy)))))),0.,3.));
 return int(texelFetch(surfaceNumbers,ivec2((floor(coord/texels)+.5)*texels),0).r);
}
// The share of glass here, and in 'coat' the finish of the rest. Up close both blend
// between texels exactly as the paint did, or lamp light would end in steps where
// two materials meet. Unnamed neighbors don't count.
vec4 coat=vec4(0.);
float glassAt(vec2 coord){
 float share=0.,total=0.,solid=0.;
 coat=vec4(0.);
 ivec2 i=ivec2(floor(coord-.5));
 for(int k=0;k<4;k++){
  int number=int(texelFetch(surfaceNumbers,i+ivec2(k&1,k>>1),0).r)&127;
  if(number>0){total+=blend[k];
   if(number==10)share+=blend[k];else if(number!=17){solid+=blend[k];coat+=blend[k]*finishes[number-1];}
  }
 }
 coat=solid>0.?coat/solid:finishes[known-1];
 return total>0.?clamp(share/total,0.,1.):known==10?1.:0.;
}
// Light of a named material, added up in linear light. The even and the direct
// light keep the strength that a matte surface has in Vanilla.
vec3 surfaceLight(vec3 paint,vec3 n,vec3 sky,vec3 key,float visibility,float mirrorNight,vec3 horizon){
 vec4 m=known==10?finishes[9]:coat;
 // Highlights need equal axes. The city squeezes its heights.
 vec3 even=vec3(1.,1.,.81649658),N=normalize(n/even),eye=flight?normalize((center-world)*even):normalize(vec3(angle.xy*angle.w/even.z,angle.z));
 materialDetail(known,world,N,1.-smoothstep(.2,1.,length(fwidth(world))),paint,m);
 vec3 base=toLinear(paint),dim=toLinear(sky),sun1=toLinear(sky+key)-dim;
 vec3 body=base*(dim+sun1*max(0.,dot(n,sceneSun))*visibility);
 float facing=max(.001,dot(N,eye)),rim=pow(1.-min(1.,facing),5.);
 vec3 tint=mix(vec3(1.),base/max(.02,max(base.r,max(base.g,base.b))),known==13?m.z:.4*m.z);
 vec3 mirror=m.y*tint+(1.-m.x)*(1.-m.y)*rim;
 vec3 ray=reflect(-eye,N);
 // Rough surfaces see a blur of the whole sky, and smooth ones its horizon.
 vec3 seen=horizon*(.35+.65*smoothstep(-.25-m.x,.32+m.x,ray.z));
 vec3 mirrored=.8*toLinear(seen);
 // The painter already put a reflection on every pane, brighter than the glass, so
 // a dark street in it must not turn the pane darker than its art.
 if(known==10)mirrored=max(mirrored,1.3*body);
 vec3 rgb=body*(1.-mirror)+mirrored*mirror;
 rgb+=sun1*visibility*mirrorNight*sheenOf(N,eye,sceneSun,m.x)*mirror;
 rgb+=body*m.w*pow(1.-min(1.,facing),2.5);
 rgb=toDisplay(rgb);
 return rgb-.6*max(rgb-.94,vec3(0.));
}`:''}
vec3 relight(vec3 paint,vec3 n,vec2 coord,vec2 size){
${named?sites?' int mark=0;known=alienMaterial();coat=finishes[known-1];\n':' int mark=numberAt(coord);known=mark&63;\n':''} vec4 m=texture(materials,coord/size);
 bool flatColor=tile.z==1. || coord.y>size.y-1.;
 // The alien paint is already evened out, so keep closer to its palette.
 vec3 albedo=flatColor?paint:paint*(alien?mix(1.,m.b*1.992,.3):m.b*1.992);
 // Noon in the original leaves the palette as it is, so take out the city's warm sun.
 if(alien)albedo*=vec3(.8,.84,.9);
 vec3 N=inMotion?n:mappedNormal(n,world,coord,flatColor?vec2(0.):(m.rg-.502)*1.5);
${named?` if(known>0){
  // The artist's dither says nothing about the shape of a named surface.
  if(mark>127)albedo=paint;
  N=n;
 }
 if(passView==7)return chartOf(known)*(.62+.38*abs(dot(n,normalize(vec3(.35,.55,.8)))));
`:''} if(passView==1)return albedo;
 if(passView==2)return N*.5+.5;
 if(passView==5)return paint;
 vec3 q=(world+9.*n+vec3(0,0,3))/vec3(3200,3200,192);
 float ao=.85;
 if(!inMotion){
  float nearShade=texture(voxels,q).r;
  float overhead=textureLod(voxels,q+vec3(0,0,.075),1.).r;
  ao=clamp(1.-.38*nearShade-.58*overhead,.38,1.);
 }
 if(passView==3)return vec3(ao);
 vec3 eye=flight?normalize(center-world):normalize(vec3(angle.xy*angle.w,angle.z));
 vec3 indirect=texture(bounce,q).rgb;
 if(passView==6)return indirect;
 vec3 sun=sceneSun;
 vec3 p=lightSpace(world);
 float visibility=${moving || window.touchGPU?'texture(sunDepth,p)':`.25*(textureOffset(sunDepth,p,ivec2(-1,0))+textureOffset(sunDepth,p,ivec2(1,0))+
                       textureOffset(sunDepth,p,ivec2(0,-1))+textureOffset(sunDepth,p,ivec2(0,1)))`};
 // Sample along the longer pixel axis on steep receivers. Keep roof trim sharp.
 if(localShadow.z>0.){
  vec3 dx=dFdx(p),dy=dFdy(p);
  vec3 axis=dot(dx.xy,dx.xy)>dot(dy.xy,dy.xy)?dx:dy;
  float width=length(axis.xy)*localShadow.z;
  if(abs(n.z)<.999 && width>.55){
   vec3 offset=axis*.36;
   float sides=texture(sunDepth,p-offset)+texture(sunDepth,p+offset);
   visibility=mix(visibility,(visibility+sides)/3.,smoothstep(.55,1.,width));
  }
 }
 float glass=alien?.8*made(4.):smoothstep(.14,.43,paint.b-paint.r)*smoothstep(.26,.64,paint.b);
${named&&!sites?` // Paint that marks no glass must not shine like it, whatever its color.
 if(known>0)glass=glassAt(coord);
`:''} localGlass=glass;
 float leaf=alien?made(6.):smoothstep(.015,.12,paint.g-max(paint.r,paint.b));
 float road=alien?0.:smoothstep(.68,.96,n.z)*(1.-smoothstep(20.,25.,world.z))*(1.-leaf)*(1.-glass);
 float metal=alien?.4*made(5.):max(smoothstep(.45,.85,min(paint.r,paint.b)),smoothstep(.24,.52,paint.r-paint.b))*(1.-road)*(1.-leaf)*(1.-glass);
${named&&!sites?` if(known>0){
  leaf=known==16?1.:0.;
  road=known==11||known==2?smoothstep(.68,.96,n.z)*(1.-smoothstep(20.,25.,world.z)):0.;
  // A rough metal shows no sharp picture of the street.
  metal=finishes[known-1].z*step(finishes[known-1].x,.3);
 }
`:''} // Water drains off ramps. They catch a long highlight, but only level
 // paving carries the ripple flag in the reflection buffer.
 float film=wet*road;
 float puddles=film*step(.96,n.z)*(inMotion?.81:.81+.12*sin(world.x*.72+sin(world.y*.6))+.07*sin(world.y*2.7));
 albedo*=1.-.09*film-.12*puddles;
 N=normalize(mix(N,n,.68*puddles));
 if(passView==7)return vec3(metal+road*.6,leaf,glass+road*.6);
 // Reserve the upper half of alpha for wet paving, leaving roofs and vegetation dry.
 float fresnel=pow(1.-clamp(dot(eye,N),0.,1.),3.);
 float mirror=max(glass*(.17+.26*fresnel+.05*wet),max(.14*metal,.18*film));
 surfaceInfo=vec4(N*.5+.5,puddles>0.?.5+.38*puddles:mirror);
 float gloss=max(glass,max(.68*metal,.76*film));
 vec3 sky=sceneSky+.09*N.z*(1.-night);
 // No windows or lamps light this map at night, so its sky keeps a violet glow.
 if(alien)sky+=night*vec3(.30,.22,.34);
 vec3 key=sceneKey;
${sites?` // Little of the day gets through the murk.
 sky*=vec3(.66,.61,.74);key*=vec3(.66,.52,.6);
`:''} vec3 halfWay=normalize(eye+sun);
 float shine=inMotion?0.:pow(max(0.,dot(N,halfWay)),mix(10.,56.,gloss));
 vec3 lit=albedo*sky*ao+key*visibility*(albedo*max(0.,dot(N,sun))+shine*(1.-night)*(.06+.55*gloss));
 // Where a reflected ray leaves the screen, the horizon still follows
 // the sun and the weather instead of staying daylight blue at night.
 vec3 ray=reflect(-eye,N);
 vec3 horizon=mix(sky,vec3(.13,.19,.34),night);
 horizon=mix(horizon,vec3(.42,.49,.58)*(1.-.65*night),wet*.6);
 horizon+=key*(1.-night)*visibility*pow(max(0.,dot(ray,sun)),12.)*.35;
 vec3 rgb=lit+horizon*gloss*(.06+.46*fresnel)*(.65+.55*smoothstep(-.25,.32,ray.z));
${named?` if(known>0&&known!=17){
  // A wet road still mirrors the sky through its film of water.
  vec3 water=horizon*film*.76*(.06+.46*fresnel)*(.65+.55*smoothstep(-.25,.32,ray.z));
  rgb=surfaceLight(albedo,n,sky*ao,key,visibility,1.-night,horizon)+water;
 }
`:''} rgb+=(alien?.35+1.5*night:night)*indirect*(.14+.46*albedo)*ao;
 // Only use the warm dusk ramp on vertical glazing. Break up large continuous panes by floor.
 float u=abs(n.x)>abs(n.y)?world.y:world.x;
 vec2 pane=glazing.x<0.?vec2(u/5.,world.z/6.):glazing;
 vec2 edge=abs(fract(pane)-.5);
 float mask=(1.-smoothstep(.33,.46,edge.x))*(1.-smoothstep(.25,.38,edge.y));
 float seed=fract(sin(dot(floor(pane),vec2(17.37,35.2)))*413.7);
 float panes=mix(mask*step(.38,seed),.21,smoothstep(.25,.9,length(fwidth(pane))));
 float windowLight=max(m.a,glass*.8)*panes*(1.-smoothstep(.08,.35,abs(n.z)))*step(21.,world.z);
 if(alien)windowLight=0.;
 vec3 emission=mix(vec3(1.,.38,.06),vec3(1.,.81,.37),seed)*windowLight*1.12;
 if(alien)emission=paint*.5*made(4.);
 else if(tile.w<0.){
  emission=glass*paint*vec3(.16,.38,.29);
  if(tile.w<=-2.){
   // Fold the four identical corners and hoods into one local fixture.
   vec2 offset=abs(mod(world.xy,32.)-16.);
   float z=glazing.y;
   float d;
   if(tile.w==-3.){
    // Pendant at the foot of the glass and a matching light under the crown.
    d=length(vec3(offset-10.75,min(abs(z-6.5),abs(z-42.))));
   }else{
    // A short recessed strip along the upper rail of each tube entrance.
    d=length(vec3(max(0.,min(offset.x,offset.y)-4.),max(offset.x,offset.y)-9.4,z-13.9));
   }
   float core=1.-smoothstep(.55,1.25,d);
   float spill=1.-smoothstep(0.,6.,d);
   emission+=vec3(1.,.62,.23)*(1.45*core+.45*spill*spill);
  }
 }else rgb*=1.-.8*night*windowLight;
 ivec2 cell=ivec2(world.xy/8.);
 int lampSlots=textureSize(street,0).x/400;
 if(!alien)for(int i=0;i<lampSlots;i++){
  vec4 lamp=texelFetch(street,ivec2(cell.x*lampSlots+i,cell.y),0)*255.;
  if(lamp.w==0.)break;
  vec3 delta=vec3(vec2(cell)*8.+4.+(lamp.xy-128.)*.5,lamp.z)-world;
  float dist=length(delta),spot=1.-smoothstep(12.,35.,dist);
  float beam=smoothstep(.34,.95,delta.z/max(.01,dist));
  float head=(1.-smoothstep(2.9,4.,length(delta.xy)))*(1.-smoothstep(.8,1.3,abs(delta.z)));
  vec3 warm=vec3(1.,.66,.29);
  emission+=warm*head*1.2;
  rgb+=night*warm*(albedo+.07)*spot*beam*(.13+.81*max(0.,dot(N,normalize(delta))));
  float shineRoad=max(0.,dot(reflect(-normalize(delta),N),eye));
  rgb+=night*warm*puddles*pow(shineRoad,14.)*spot;
 }
${sites?` vec3 at=vec3(0.);
 float grain=length(fwidth(world))*.6,hot=made(3.)>0.?lavaMask(paint,world,n,at):0.;
 vec3 melt=hot>0.?magma(world,n,at,vec4(eye,grain)):vec3(0.);
 if(passView==4)return emission+melt*hot;
 vec3 blaze=lavaLight(world,n,eye);
 // Beside so much orange the eye no longer sees the violet of the sky.
 rgb=mix(rgb*mix(vec3(1.),vec3(.95,.62,.38),min(1.,1.2*blaze.r))+blaze*(.04+1.15*albedo),melt,hot);
`:''} if(passView==4)return emission;
 rgb+=(alien?max(night,.4):night)*emission;
${named?` // A lamp shows its own paint, whatever light falls on it. The only ones here are
 // the guide lights of the landing pads, which the evening palette turns red. At
 // night they blink and light the pad, see lampGlow.
 vec3 red=vec3(1.,.19,.19);
 if(known==17)rgb=night<.5?paint:red*mix(.3,1.,lampOn);
 else if((mark&64)!=0 && night>=.5)rgb+=vec3(.75,.05,.04)*lampOn*m.a*(.25+.75*albedo);
`:''} float distanceToEye=flight?length(center-world):max(0.,125.+dot(center-world,eye));
 float fog=1.-exp(-max(0.,distanceToEye-75.)*(flight?.00166:.00021)*(1.+wet*1.45));
 rgb=mix(rgb,mix(${sites?haze:'vec3(.67,.78,.86)'},${nightHaze},night),fog);
 // Integrate the last stretch of the viewing ray up to the visible surface.
 if(!alien && !inMotion && night>0. && world.z<20.){
  float scatter=0.;
  const int samples=${window.touchGPU?5:12};
  float stride=min(32.,distanceToEye)/float(samples);
  for(int i=0;i<samples;i++){
   vec3 pos=world+eye*(float(i)+.5)*stride;
   ivec2 index=ivec2(pos.xy/8.);
   for(int j=0;j<lampSlots;j++){
    vec4 l=texelFetch(street,ivec2(index.x*lampSlots+j,index.y),0)*255.;
    // Lamps are sorted by distance, and a cone is at most 13.3 units wide.
    if(l.w<155.)break;
    float h=l.z-pos.z;
    if(h<=0. || h>=15.)continue;
    vec2 off=vec2(index)*8.+4.+(l.xy-128.)*.5-pos.xy;
    scatter+=(1.-smoothstep(.1,1.,length(off)/(2.+h*.75)))*(1.-h/16.);
   }
  }
  rgb+=night*vec3(1.,.76,.42)*scatter*stride*(.006+wet*.012);
 }
 if(night>0. && distance(world.xy,beacon)<300.){
  // Nearest approach of this camera ray to the searchlight above the landmark.
  vec3 axis=normalize(vec3(.48,-.25,1.)),origin=vec3(beacon,80.);
  vec3 side=cross(eye,axis),rel=origin-world;
  float along=clamp(dot(cross(rel,axis),side)/max(.001,dot(side,side)),0.,distanceToEye);
  vec3 hit=eye*along-rel;
  float height=dot(hit,axis);
  float shaft=(1.-smoothstep(.1,1.,length(hit-height*axis)/(3.+.1*max(height,0.))))*step(0.,height)*(1.-smoothstep(0.,130.,height));
  rgb+=night*shaft*vec3(.33,.56,.84);
 }
 return rgb;
}
vec3 lightSurface(vec3 paint,vec3 n){
 vec3 eye=flight?normalize(center-world):normalize(vec3(angle.xy*angle.w,angle.z));
 vec3 sun=normalize(toSun);
 vec3 p=lightSpace(world);
 float visible=.25*(textureOffset(sunDepth,p,ivec2(-1,0))+textureOffset(sunDepth,p,ivec2(1,0))+
                    textureOffset(sunDepth,p,ivec2(0,-1))+textureOffset(sunDepth,p,ivec2(0,1)));
 float direct=max(0.,dot(n,sun))*visible;

 // The palette already contains local contrast. Replace the old light
 // multiplier and attenuate broad shadows less on pre-painted surfaces.
 bool flatPaint=tile.y==-2.&&tile.z==1.;
 float strength=(flatPaint?1.:.72)*(dusk?.66:1.);
 vec3 ambient=vec3(.67,.72,.80)+.08*n.z;
 // A horizontal surface in open daylight should retain its palette color.
 vec3 key=dusk?vec3(.48,.29,.13):vec3(.375,.30,.18);
 vec3 rgb=paint*mix(vec3(1.),ambient+key*direct,strength);

 // No material IDs survive projection. Use soft palette families, so
 // blended texels and the same colors on a model respond alike.
 float glass=alien?made(4.):smoothstep(.16,.44,paint.b-paint.r)*smoothstep(.25,.6,paint.b);
 localGlass=glass;
 float brass=smoothstep(.25,.58,paint.r-paint.b)*smoothstep(.07,.31,paint.g-paint.b);
 float chroma=max(abs(paint.b-paint.r),abs(paint.b-paint.g));
 float steel=(1.-smoothstep(.12,.25,chroma))*smoothstep(.28,.64,paint.b);
 float shine=pow(max(0.,dot(n,normalize(sun+eye))),24.)*visible;
 float rim=pow(1.-clamp(dot(n,eye),0.,1.),3.);
 vec3 sky=dusk?vec3(.92,.56,.59):vec3(.65,.89,1.);
 float horizon=1.-smoothstep(0.,.32,abs(reflect(-eye,n).z-.16));
 vec3 reflection=sky*glass*(.04+.25*rim+.26*shine+.20*horizon);
 reflection+=(steel*vec3(.86,.92,1.)+brass*vec3(1.,.79,.39))*(.32*shine+.08*rim+.10*horizon);
 rgb+=(1.-rgb)*reflection*(dusk?.62:1.);
 // Preserve the yellow lamp ramp, including illuminated dusk windows.
 float lamp=smoothstep(.83,.97,min(paint.r,paint.g))*(dusk?1.:1.-smoothstep(.72,.87,paint.b));
 return mix(rgb,paint,alien?molten(paint):lamp);
}
void main(){
 if(casting)return;
 surfaceInfo=vec4(0.);
 float light=shade;
 // The camera basis is left-handed. This order faces the viewer even on
 // two-sided panels, independently of the model's triangle winding.
 vec3 normal=normalize(cross(dFdy(world),dFdx(world)));
 // Scorch marks follow the surface: walls use height, roofs use the plan.
 float scorch=0.,grain=0.;
 if(blastCount>0&&all(greaterThan(world.xy,blastBox.xy))&&all(lessThan(world.xy,blastBox.zw))){
  // Test only the scars binned into this city cell; the noise shifts edges by 0.225.
  ivec2 cell=clamp(ivec2(world.xy/32.),ivec2(0),ivec2(99));
  vec4 lo=texelFetch(scarCells,ivec2(cell.x*2,cell.y),0)*255.+.5,hi=texelFetch(scarCells,ivec2(cell.x*2+1,cell.y),0)*255.+.5;
  int near[8]=int[8](int(lo.x)-1,int(lo.y)-1,int(lo.z)-1,int(lo.w)-1,int(hi.x)-1,int(hi.y)-1,int(hi.z)-1,int(hi.w)-1);
  float nearest=2.;
  for(int i=0;i<8;i++){
   if(near[i]<0)break;
   nearest=min(nearest,length(world-blasts[near[i]].xyz)/blasts[near[i]].w);
  }
  if(nearest<1.23){
  vec2 q=abs(normal.z)>.7?world.xy:vec2(world.x+world.y,world.z);
  grain=.6*noise2(q*.45)+.4*noise2(q*1.7);
  for(int i=0;i<8;i++){
   if(near[i]<0)break;
   vec4 b=blasts[near[i]];
   vec3 d=world-b.xyz;
   float r=length(d)/b.w+.45*(grain-.5);
   if(r>1.)continue;
   scorch=max(scorch,1.-smoothstep(.3,1.,r));
   // Large hits punch through walls. Detail meshes are hollow shells.
   if(tile.y==-2.&&b.w>=7.&&abs(normal.z)<.6&&world.z>6.&&r<.3)discard;
  }
  }
 }
 vec3 rgb;
 if(traffic){
  rgb=vec3(tile.x,uv);
 }else if(!inMotion && unpainted){
  rgb=vec3(.78,.87,.96)*(.7+.32*dot(normal,normalize(vec3(-.7,.45,1.))));
 }else if(inMotion || style==0){
  vec2 size=vec2(textureSize(atlas,0));
  vec2 coord=tile.y==-2.?uv:lookup(tile.y);
  vec4 sampleColor=surfaceSample(coord,size);
  // Quiet the repeating wasteland pattern outside the walls. Leave the
  // diagnostic projection, roads and every structure on top untouched.
  if(!alien&&tile.y>=169.&&tile.y<=174.)
   sampleColor.rgb=mix(dusk?vec3(.16,.16,.22):vec3(.24,.30,.29),sampleColor.rgb,.09);
  if(inMotion || evening>=0.)rgb=relight(sampleColor.rgb,normal,coord,size);
  else if(lighting)rgb=lightSurface(sampleColor.rgb,normal);
  else{
   // Only the legacy skyline treats paved lots as raised sidewalks.
   bool paving=tile.w==2.;
   float brightness=tile.y==-2.?tile.x:paving?1.:.56+.46*light;
   if(tile.w>0.){
    float receiver=world.z+(paving?2.:0.);
    // Cancel the skyline's top-face bias on the vertical trim and piers.
    bool wall=tile.y==-2.&&abs(normal.z)<.01;
    brightness*=1.-.26*shadowCoverage(receiver-(wall?2.:0.));
   }
   rgb=sampleColor.rgb*brightness;
   if(sampleColor.r>.88&&sampleColor.g>.88&&sampleColor.b<.74)rgb=sampleColor.rgb;
  }
 }else{
  float h=texture(shadows,world.xy/3200.).r*255.;
  rgb=vec3(.78,.87,.96)*light*(1.-.26*smoothstep(1.,3.,h-world.z));
  if(style==1){
   vec4 old=texelFetch(atlas,ivec2(lookup(tile.x)),0);
   if(old.a>.5)rgb=old.rgb;
  }
 }
 if(harm.x>0.){
  float soot=noise2(vec2((world.x+world.y)*.3,world.z*.04+harm.z*9.));
  rgb*=1.-harm.x*(.18+.45*soot)-.5*harm.y;
 }
 if(scorch>0.){
  rgb*=1.-.88*scorch;
  float ember=smoothstep(.6,.95,grain)*pow(scorch,3.);
  rgb+=vec3(1.,.36,.07)*ember*(.55+.45*sin(battleTime*6.+world.x*.7+world.z));
 }
 if(passView==0){
  // The painted color shapes the light a surface throws back.
  vec3 n=normalize(normal/vec3(1.,1.,.81649658)), local=nearbyLight(world,n)*(.3+.7*min(rgb,1.));
${named?`  if(known>0&&known!=17&&localGlass<1.&&nearbyCount>0){
   vec3 eye=flight?normalize((center-world)*vec3(1.,1.,nearbyRise)):normalize(vec3(angle.xy*angle.w/nearbyRise,angle.z));
   local=toDisplay(toLinear(local)+(1.-localGlass)*nearbySheen(world,n,eye,toLinear(min(rgb,1.)),coat));
  }
`:''}  if(localGlass>0. && nearbyCount>0){
   vec3 eye=flight?normalize((center-world)*vec3(1.,1.,nearbyRise)):normalize(vec3(angle.xy*angle.w/nearbyRise,angle.z));
   local=max(local,localGlass*glassLight(world,n,eye));
  }
  rgb+=local;
 }
 if(flight && evening<0.){
  vec3 mist=${haze};
  rgb=mix(rgb,mist,smoothstep(60.,880.,length(world-center)));
 }
 color=vec4(rgb,1.);
}`;
// Keep the reconstruction filter and reflection calculations out of the
// moving shader. Even a uniform branch can still run both paths on tiles.
const movingFS=`#version 300 es
precision highp float;
${sunlight}
uniform highp sampler2DShadow sunDepth;
uniform sampler2D atlas;
uniform vec3 center;
uniform float visibility;
uniform bool lighting,dusk,traffic;
in vec3 world;
in vec2 uv;
flat in vec4 tile;
out vec4 color;
void main(){
 vec3 paint;
 if(traffic)paint=vec3(tile.x,uv);
 else{
  vec2 size=vec2(textureSize(atlas,0));
  vec2 coord=tile.y<0.?uv:vec2(mod(tile.y,32.)*80.,floor(tile.y/32.)*64.)+8.+clamp(uv,vec2(0.),vec2(64.,48.));
  paint=tile.y<0.&&tile.z==1.?texelFetch(atlas,ivec2(coord),0).rgb:texture(atlas,coord/size).rgb;
  if(tile.y>=169.&&tile.y<=174.)paint=mix(dusk?vec3(.16,.16,.22):vec3(.24,.30,.29),paint,.09);
  if(lighting){
   vec3 n=normalize(cross(dFdy(world),dFdx(world)));
   float sun=max(0.,dot(n,normalize(toSun)))*texture(sunDepth,lightSpace(world));
   vec3 light=vec3(.72,.77,.83)+.06*n.z+(dusk?vec3(.39,.22,.09):vec3(.34,.26,.17))*sun;
   paint*=mix(light,vec3(1.),smoothstep(.8,.97,min(paint.r,paint.g)));
  }else if(tile.y<0.)paint*=tile.x;
 }
 vec3 mist=${haze};
 color=vec4(mix(paint,mist,smoothstep(visibility*.44,visibility,length(world.xy-center.xy))),1.);
}`;
function link(vertex,fragment){
 const result=gl.createProgram();
 for(const [kind,src] of [[gl.VERTEX_SHADER,vertex],[gl.FRAGMENT_SHADER,fragment]]){
  const shader=gl.createShader(kind);gl.shaderSource(shader,src);gl.compileShader(shader);
  if(!gl.getShaderParameter(shader,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(shader));
  gl.attachShader(result,shader);gl.deleteShader(shader);
 }
 gl.linkProgram(result);if(!gl.getProgramParameter(result,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(result));
 return result;
}
// Flat materials agree across each triangle. Metal can skip rewriting indices.
const provoking=gl.getExtension('WEBGL_provoking_vertex');
if(provoking)provoking.provokingVertexWEBGL(provoking.FIRST_VERTEX_CONVENTION_WEBGL);
// A searchlight stands on the Senate. The Alien Dimension has none.
const searchlight=sites?[-9999,-9999]:views[1];
let program=link(vs,fs(false)),travelProgram=link(vs,fs(true));
const movingProgram=link(vs,movingFS);
// Keep material shading out of the depth pass, including on tile renderers.
const depthProgram=link(vs,`#version 300 es
void main(){}`);
gl.useProgram(depthProgram);
gl.uniform1i(gl.getUniformLocation(depthProgram,'casting'),1);
gl.useProgram(travelProgram);
for(const [name,unit] of Object.entries({sunDepth:2,materials:5,voxels:6,street:7,bounce:9}))
 gl.uniform1i(gl.getUniformLocation(travelProgram,name),unit);
gl.uniform2f(gl.getUniformLocation(travelProgram,'beacon'),searchlight[0],searchlight[1]);
gl.useProgram(movingProgram);
gl.uniform1i(gl.getUniformLocation(movingProgram,'sunDepth'),2);
gl.useProgram(program);gl.enable(gl.DEPTH_TEST);
gl.enable(gl.CULL_FACE);
// Public scenes keep geometry but no tile IDs. Recognize transit.js's shapes by corners
// that only they have, in any order: the transfer wall, the square junction base with its
// hood, or the central tube hoop.
function tubeMaterial(v){
 if(sites)return 0;
 const has=(...corner)=>{
  for(let i=0;i<v.length;i+=8)if(corner.every((c,k)=>Math.abs(v[i+k]-c)<.02))return true;
  return false;
 };
 if(has(-8,-13.5,0)&&has(8,-13.5,43))return -3;
 if(has(-5.5,-5.5,0)&&has(5.5,5.5,0)&&has(-7,-12.1,11.5))return -2;
 if(v.length===280*48&&has(0,0,13.25))return -1;
 return 0;
}
// The baked gallery has six profile quads per strip and two end sections.
// Fit whole panes between its gold ribs, including across the 45-degree seam.
function galleryWindows(v){
 if(sites)return;
 // The panes come first, then their gold frame.
 const stride=6*48,steps=v.length<26*stride?3:24;
 if(v.length<(steps+2)*stride)return;
 const plinth=v[3*48+2]===13,wall=plinth?3:4,top=plinth?13:12;
 for(let i=wall*48;i<steps*stride;i+=stride){
  if(v[i+2]!==top||v[i+10]!==top||v[i+18]!==top-10||v[i+42]!==top-10||v[i+6]||v[i+7])return;
 }
 const width=(steps===24?9:6)/(steps-2);
 for(let s=1;s<steps-1;s++){
  const start=s*stride+wall*48;
  // Reuse the two zero flags in the GPU copy only. Negative U marks a window.
  for(let j=0;j<6;j++){
   const i=start+j*8;
   // Pin the rounded lip to a pane boundary so it can't show a partial third row.
   if(!plinth)v[i-48+6]=-1;
   v[i+6]=-1-width*(s-1+(j===1||j===2||j===4?1:0));
   v[i+7]=(v[i+2]-top+10)/5;
  }
 }
}
let modelTexture;
function uploadMesh(){
 const vertices=new Uint16Array(rectangles.length*4),indices=new Uint32Array(rectangles.length/8*6);
 const sides=new Float32Array(rectangles.length*3);
 for(let i=0;i<rectangles.length/8;i++){
  const dir=rectangles[8*i+3]&7,base=i*4;
  const forward=dir===0||dir===3||dir===4;
  for(let j=0;j<32;j++)vertices[i*32+j]=rectangles[i*8+(j&7)];
  const cut=ground(8*i);
  if(cut)[0,1,3,2].forEach((k,j)=>sides.set([...cut.corners[k],cut.light,...cut.uv[k]],i*24+j*6));
  const a=forward?base+1:base+2,b=forward?base+2:base+1;
  indices.set([base,a,b,b,a,base+3],i*6);
 }
 gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,vertices,gl.STATIC_DRAW);
 gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,indices,gl.STATIC_DRAW);
 for(let i=0;i<2;i++){
  gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,4,gl.UNSIGNED_SHORT,false,16,i*8);
 }
 gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,sides,gl.STATIC_DRAW);
 for(let i=0;i<2;i++){
  gl.enableVertexAttribArray(2+i);gl.vertexAttribPointer(2+i,4-2*i,gl.FLOAT,false,24,i*16);
 }
}
uploadMesh();
const detailVAO=gl.createVertexArray();gl.bindVertexArray(detailVAO);
gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());
if(sharedShapes){
 // A single expanded city buffer costs up to 224 MB on both sides of the
 // WebGL boundary. Keep one copy per shape and only a placement ID per vertex.
 const ids=new Uint16Array(vertexCount),shapes=new Map();
 let count=instances.length;
 for(const {shape,n} of instances)if(!shapes.has(shape)){shapes.set(shape,count);count+=n}
 const rows=Math.ceil(count/1024);
 if(instances.length>65536||rows>gl.getParameter(gl.MAX_TEXTURE_SIZE))throw Error('City exceeds model limits');
 const data=new Float32Array(rows*1024*8);
 for(const [shape,start] of shapes){
  const target=data.subarray(start*8,start*8+shape.vertices.length);
  target.set(shape.vertices);
  const transit=tubeMaterial(target);
  if(transit){
   // Negative values still skip legacy skyline shadows like the original zero.
   for(let i=7;i<target.length;i+=8)target[i]=transit;
  }else galleryWindows(target);
 }
 for(const [id,{shape,first,n,x,y,z,k}] of instances.entries()){
  ids.fill(id,first,first+n);
  // gl_VertexID stays absolute even when the camera skips hidden ranges.
  instances[id].offset=shapes.get(shape)-first;
  data.set([x,y,z,k,instances[id].offset],id*8);
 }
 gl.bufferData(gl.ARRAY_BUFFER,ids,gl.STATIC_DRAW);
 gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,1,gl.UNSIGNED_SHORT,false,0,0);
 modelTexture=gl.createTexture();
 gl.activeTexture(gl.TEXTURE4);gl.bindTexture(gl.TEXTURE_2D,modelTexture);
 gl.texStorage2D(gl.TEXTURE_2D,1,gl.RGBA32F,2048,rows);
 window.uploadRows(gl,2048,rows,gl.RGBA,gl.FLOAT,data);
 gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.NEAREST);
 gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.NEAREST);
 for(const p of [depthProgram,movingProgram,travelProgram,program]){
  gl.useProgram(p);
  gl.uniform1i(gl.getUniformLocation(p,'models'),4);
  gl.uniform1i(gl.getUniformLocation(p,'sharedShapes'),1);
 }
}else{
 gl.bufferData(gl.ARRAY_BUFFER,detailData,gl.STATIC_DRAW);
 for(let i=0;i<2;i++){
  gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,4,gl.FLOAT,false,32,i*16);
 }
}
gl.bindVertexArray(null);
let activeProgram=program;
const uniform=name=>gl.getUniformLocation(activeProgram,name);
function texture(unit){
 const result=gl.createTexture();
 gl.activeTexture(gl.TEXTURE0+unit);gl.bindTexture(gl.TEXTURE_2D,result);
 gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,unit?gl.LINEAR:gl.NEAREST);
 gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,unit?gl.LINEAR:gl.LINEAR_MIPMAP_LINEAR);
 for(const axis of [gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,axis,gl.CLAMP_TO_EDGE);
 return result;
}
const atlas=texture(0);
gl.texStorage2D(gl.TEXTURE_2D,4,sharedShapes?gl.RGBA4:gl.RGBA8,atlasWidth,atlasHeight);
gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAX_LEVEL,3);
function repaint(palette){
 gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,atlas);
 const pixels=uploadPaint(palette);
 gl.generateMipmap(gl.TEXTURE_2D);
 return pixels;
}
function uploadShadow(unit,bytes){
 const result=texture(unit);
 gl.texStorage2D(gl.TEXTURE_2D,1,gl.R8,3200,3200);
 window.uploadRows(gl,3200,3200,gl.RED,gl.UNSIGNED_BYTE,bytes);
 return result;
}
// Enhanced has its own programs and one number per texel, from materials-N.bin.
// It loads on the first press. Vanilla and the ray tracer never read either.
let surfaceMarks=null,surfaceLook=null;
const surfacePrograms={plain:[program,travelProgram]};
// The outgoing program knows the current light, camera and settings.
function hand(from,to){
 gl.useProgram(to);
 const set={[gl.FLOAT]:'1f',[gl.FLOAT_VEC2]:'2fv',[gl.FLOAT_VEC3]:'3fv',[gl.FLOAT_VEC4]:'4fv'};
 for(let i=0;i<gl.getProgramParameter(from,gl.ACTIVE_UNIFORMS);i++){
  const {name,type,size}=gl.getActiveUniform(from,i);
  for(let j=0;j<size;j++){
   const each=name.replace('[0]',`[${j}]`),at=gl.getUniformLocation(to,each);
   if(at)gl[`uniform${set[type]??'1i'}`](at,gl.getUniform(from,gl.getUniformLocation(from,each)));
  }
 }
}
// The light that City lamps throw on the flat shapes they are painted on. It goes
// into the alpha of the relief map, which marks lit windows and is never read on a
// level surface. Bit 64 of a surface number says that it is there. Returns where
// those shapes stand.
function lampGlow(numbers){
 const lit=[],quads=[],lamps=new Map(),reach=9,places=[];
 numbers.forEach((n,i)=>{if((n&63)===17)lit.push([i%atlasWidth,Math.floor(i/atlasWidth)])});
 if(!lit.length)return places;
 const top=lit[0][1],bottom=lit.at(-1)[1],found=new Map();
 for(const {shape,x,y,z} of instances){
  if(!found.has(shape)){
   const v=shape.vertices,own=[];found.set(shape,own);
   for(let i=0;i<v.length;i+=48){
    if(v[i+5]>bottom+1||v[i+21]<top||v[i+2]!==v[i+10]||v[i+2]!==v[i+18]||v[i+2]!==v[i+42])continue;
    const u=[0,8,16,40].map(j=>v[i+j+4]),t=[0,8,16,40].map(j=>v[i+j+5]);
    const box=[Math.min(...u),Math.min(...t),Math.max(...u),Math.max(...t)];
    const inside=lit.filter(([a,b])=>a>=box[0]&&a<box[2]&&b>=box[1]&&b<box[3]);
    if(!inside.length)continue;
    // Pads keep the game's projection: one step in X or Y is a texel aside and half a texel down.
    const at=(a,b)=>[v[i]+(a-v[i+4])/2+b-v[i+5],v[i+1]-(a-v[i+4])/2+b-v[i+5]];
    own.push({box,inside,at,z:v[i+2]});
   }
  }
  for(const quad of found.get(shape)){
   const height=z+quad.z,level=lamps.get(height)??lamps.set(height,[]).get(height);
   for(const [a,b] of quad.inside){const [p,q]=quad.at(a+.5,b+.5);level.push([x+p,y+q])}
   if(!quad.place){quad.place=[x,y,height];quads.push(quad)}
   places.push([x+16,y+16]);
  }
 }
 const unit=gl.getParameter(gl.ACTIVE_TEXTURE),frame=gl.createFramebuffer();
 gl.activeTexture(gl.TEXTURE5);const bound=gl.getParameter(gl.TEXTURE_BINDING_2D);
 gl.bindTexture(gl.TEXTURE_2D,reliefMap);gl.bindFramebuffer(gl.FRAMEBUFFER,frame);
 gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,reliefMap,0);
 for(const {box,at,place:[x,y,height]} of quads){
  // Include the two spare texels around each picture, for filtering.
  const left=box[0]-2,up=box[1]-2,w=box[2]-left+2,h=box[3]-up+2,pixels=new Uint8Array(4*w*h);
  const near=lamps.get(height).filter(([p,q])=>Math.abs(p-x-16)<16+reach&&Math.abs(q-y-16)<16+reach);
  gl.readPixels(left,up,w,h,gl.RGBA,gl.UNSIGNED_BYTE,pixels);
  for(let j=0;j<h;j++)for(let i=0;i<w;i++){
   const [p,q]=at(left+i+.5,up+j+.5);let sum=0;
   for(const [a,b] of near)sum+=Math.max(0,1-Math.hypot(a-x-p,b-y-q)/reach)**3;
   pixels[4*(j*w+i)+3]=255*(1-Math.exp(-.3*sum));
   numbers[(up+j)*atlasWidth+left+i]|=64;
  }
  gl.texSubImage2D(gl.TEXTURE_2D,0,left,up,w,h,gl.RGBA,gl.UNSIGNED_BYTE,pixels);
 }
 gl.generateMipmap(gl.TEXTURE_2D);
 gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.deleteFramebuffer(frame);
 gl.bindTexture(gl.TEXTURE_2D,bound);gl.activeTexture(unit);
 return places;
}
// One number per texel, and new paint for some: the plain ink of metal and glass.
function numbers(packed){
 const [magic,count,area]=new Uint32Array(packed,0,3),table=new Uint32Array(packed,12,count);
 if(magic!==0x314d504d||area!==atlasWidth*atlasHeight||packed.byteLength!==12+4*count+area)throw Error('Invalid surface materials');
 const marks=new Uint8Array(packed,12+4*count),found=Uint8Array.from(marks,i=>table[i]>>>24),lamps=lampGlow(found);
 const result=gl.createTexture();
 gl.activeTexture(gl.TEXTURE15);gl.bindTexture(gl.TEXTURE_2D,result);
 gl.texStorage2D(gl.TEXTURE_2D,1,gl.R8UI,atlasWidth,atlasHeight);
 window.uploadRows(gl,atlasWidth,atlasHeight,gl.RED_INTEGER,gl.UNSIGNED_BYTE,found);
 for(const side of [gl.TEXTURE_MIN_FILTER,gl.TEXTURE_MAG_FILTER])gl.texParameteri(gl.TEXTURE_2D,side,gl.NEAREST);
 gl.activeTexture(gl.TEXTURE0);
 return {numbers:result,marks,lamps,paint:table.map(entry=>entry>>>31?entry&0xffffff:0xffffffff)};
}
async function loadSurfaces(){
 const [light,packed]=await Promise.all([import('./surface-light.js'),sites?null:fetchScene('materials')]);
 const numbered=packed&&numbers(packed);
 surfacePrograms.named=[link(vs,fs(false,light)),link(vs,fs(true,light))];
 for(const each of surfacePrograms.named){gl.useProgram(each);gl.uniform1i(gl.getUniformLocation(each,'surfaceNumbers'),15)}
 gl.useProgram(program);
 return numbered??{};
}
// The caller repaints and draws.
async function useSurfaces(on){
 if(on)surfaceMarks??=await loadSurfaces();
 if(on===!!surfaceLook)return;
 const next=on?surfacePrograms.named:surfacePrograms.plain;
 hand(program,next[0]);hand(travelProgram,next[1]);
 [program,travelProgram]=next;
 surfaceLook=on?surfaceMarks:null;
 activeProgram=program;gl.useProgram(program);
}
window.materialMap(gl,atlasWidth,atlasHeight,repaint(colors),sharedShapes?surface:null);
gl.uniform1i(uniform('materials'),5);
// Craft borrow this unit later, so note the city's own map for the lab.
gl.activeTexture(gl.TEXTURE5);const reliefMap=gl.getParameter(gl.TEXTURE_BINDING_2D);
gl.activeTexture(gl.TEXTURE6);gl.bindTexture(gl.TEXTURE_3D,gl.createTexture());
const cells3d=new Uint8Array(occupancy.length*2);
for(let i=0;i<occupancy.length;i++){cells3d[2*i]=occupancy[i];cells3d[2*i+1]=solids[i]}
gl.texImage3D(gl.TEXTURE_3D,0,gl.RG8,400,400,24,0,gl.RG,gl.UNSIGNED_BYTE,cells3d);
gl.texParameteri(gl.TEXTURE_3D,gl.TEXTURE_MAX_LEVEL,1);
// The default picks the nearest texel in the coarse level, leaving hard-edged blocks.
gl.texParameteri(gl.TEXTURE_3D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);
for(const axis of [gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T,gl.TEXTURE_WRAP_R])gl.texParameteri(gl.TEXTURE_3D,axis,gl.CLAMP_TO_EDGE);
gl.generateMipmap(gl.TEXTURE_3D);gl.uniform1i(uniform('voxels'),6);
gl.activeTexture(gl.TEXTURE9);gl.bindTexture(gl.TEXTURE_3D,gl.createTexture());
gl.texImage3D(gl.TEXTURE_3D,0,gl.RGBA8,200,200,12,0,gl.RGBA,gl.UNSIGNED_BYTE,radiance);
gl.texParameteri(gl.TEXTURE_3D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);
for(const axis of [gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T,gl.TEXTURE_WRAP_R])gl.texParameteri(gl.TEXTURE_3D,axis,gl.CLAMP_TO_EDGE);
gl.uniform1i(uniform('bounce'),9);
gl.uniform2f(uniform('beacon'),searchlight[0],searchlight[1]);
gl.activeTexture(gl.TEXTURE7);gl.bindTexture(gl.TEXTURE_2D,gl.createTexture());
gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,400*lampSlots,400,0,gl.RGBA,gl.UNSIGNED_BYTE,lights);
gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.NEAREST);gl.uniform1i(uniform('street'),7);
let cityShade,comparisonShade;
// Where the sun stood for the shadow map in use. toronto.js reads the same map.
const sunView={toSun:[0,0,1],evening:-1,localShadow:[0,0,0]};
function createSun(){
 const size=window.touchGPU?2048:3376,depth=gl.createTexture(),frame=gl.createFramebuffer();
 gl.activeTexture(gl.TEXTURE2);gl.bindTexture(gl.TEXTURE_2D,depth);
 gl.texStorage2D(gl.TEXTURE_2D,1,gl.DEPTH_COMPONENT16,size,size);
 gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_COMPARE_MODE,gl.COMPARE_REF_TO_TEXTURE);
 gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);
 gl.bindFramebuffer(gl.FRAMEBUFFER,frame);
 gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,depth,0);
 gl.drawBuffers([gl.NONE]);gl.readBuffer(gl.NONE);
 if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw Error('Cannot create the sun shadow map.');
 gl.bindTexture(gl.TEXTURE_2D,null);gl.uniform1i(uniform('sunDepth'),2);
 gl.bindFramebuffer(gl.FRAMEBUFFER,null);
 // The depth projection clips at 168. Some rooftop details exceed the 160-unit skyline.
 const ceiling=168,span=1024;
 let box,damage,wasLocal,lastDirection;
 return ({toSun:sun,direction},collapseStep)=>{
 const corners=[];
 if(flying)corners.push([X-880,Y-880],[X+880,Y+880]);
 else for(const x of [-.5,.5])for(const y of [-.5,.5])for(const z of [0,ceiling])corners.push(plane(x*innerWidth,y*innerHeight,z));
 const xs=corners.map(p=>p[0]),ys=corners.map(p=>p[1]);
 const left=Math.min(...xs)-100,right=Math.max(...xs)+100,top=Math.min(...ys)-100,bottom=Math.max(...ys)+100;
 // Fit the cached region at every sun angle, with room for snapping and filtering.
 const local=direction!==null && right-left+ceiling*2.1<span-4 && bottom-top+ceiling*.53<span-4;
 const covered=box && wasLocal===local && damage===collapseStep && corners.every(([x,y])=>x>=box.left&&x<=box.right&&y>=box.top&&y<=box.bottom);
 // Dusk changes emission while the shadow direction holds steady.
 if(covered && direction===lastDirection)return;
 sunView.toSun=sun;sunView.evening=direction===null?-1:direction*direction;
 for(const p of [depthProgram,travelProgram,program]){
  gl.useProgram(p);
  gl.uniform3fv(gl.getUniformLocation(p,'toSun'),sun);
  gl.uniform1f(gl.getUniformLocation(p,'evening'),direction===null?-1:direction*direction);
 }
 // The map always covers more than the view. Fill it, so that panning inside it
 // needs no new one: the whole city, or all that fits around a close view.
 // A building on its way down needs a new map every step, so keep those small.
 const falling=damage!==undefined&&damage!==collapseStep;
 const spareX=(span-4-ceiling*2.1-(right-left))/2,spareY=(span-4-ceiling*.53-(bottom-top))/2;
 box=falling?{left,right,top,bottom}:local?{left:left-spareX,right:right+spareX,top:top-spareY,bottom:bottom+spareY}:
  {left:-Infinity,right:Infinity,top:-Infinity,bottom:Infinity};
 lastDirection=direction;damage=collapseStep;wasLocal=local;
 // Center the projected height range, snapping in the z=48 plane used by lightSpace.
 // The origin must describe the depth map in use, so move it only with a new one.
 const snap=(center,slope)=>Math.round((center-(ceiling/2-48)*slope-span/2)*size/span)*span/size;
 const origin=local?[snap((left+right)/2,sun[0]),snap((top+bottom)/2,sun[1]),size]:[0,0,0];
 sunView.localShadow=origin;
 for(const p of [travelProgram,program,depthProgram]){
  gl.useProgram(p);
  gl.uniform3fv(gl.getUniformLocation(p,'localShadow'),origin);
 }
 gl.activeTexture(gl.TEXTURE2);gl.bindTexture(gl.TEXTURE_2D,null);
 gl.bindFramebuffer(gl.FRAMEBUFFER,frame);
 gl.viewport(0,0,size,size);gl.clear(gl.DEPTH_BUFFER_BIT);
 gl.disable(gl.CULL_FACE);gl.enable(gl.POLYGON_OFFSET_FILL);gl.polygonOffset(1.25,6);
 activeProgram=depthProgram;
 gl.uniform1i(uniform('style'),style);
 gl.drawElements(gl.TRIANGLES,rectangles.length/8*6,gl.UNSIGNED_INT,0);
 gl.bindVertexArray(detailVAO);gl.uniform1i(uniform('detail'),1);
 // Include offscreen casters up to the maximum projected building height.
 let first=-1,end;
 function flush(){if(first>=0)gl.drawArrays(gl.TRIANGLES,first,end-first);first=-1}
 for(const {x,y,radius,first:start,n} of instances){
  const r=radius+4,dx=ceiling*sun[0],dy=ceiling*sun[1];
  if(x+r<box.left+Math.min(dx,0)||x-r>box.right+Math.max(dx,0)||
     y+r<box.top+Math.min(dy,0)||y-r>box.bottom+Math.max(dy,0)){flush();continue}
  if(first<0)first=start;
  end=start+n;
 }
 flush();
 gl.bindVertexArray(null);gl.uniform1i(uniform('detail'),0);
 activeProgram=program;gl.useProgram(program);
 gl.enable(gl.CULL_FACE);gl.disable(gl.POLYGON_OFFSET_FILL);
 gl.bindFramebuffer(gl.FRAMEBUFFER,null);
 gl.bindTexture(gl.TEXTURE_2D,depth);
 gl.activeTexture(gl.TEXTURE0);
 };
}
const bakeSun=createSun();

// Half-resolution light bleed. Reuse the same mip chain while orbiting.
const glowProgram=link(`#version 300 es
out vec2 st;
void main(){st=vec2(gl_VertexID&1,gl_VertexID>>1)*2.;gl_Position=vec4(st*2.-1.,0.,1.);}`,
`#version 300 es
precision highp float;
uniform sampler2D image;
uniform float strength,heat; // of lamps at night, and of lava
uniform vec4 embers; // the picture's corner in map units, pixels a unit, and seconds
in vec2 st;
out vec4 color;
void main(){
 vec3 a=textureLod(image,st,1.6).rgb,b=textureLod(image,st,3.3).rgb;
 vec3 halo=a*smoothstep(.32,.8,a.r)*.23+b*smoothstep(.16,.55,b.r)*.41;
 halo*=strength;
 if(heat>0.){
  vec3 c=textureLod(image,st,4.).rgb;
  halo+=heat*vec3(1.,.62,.3)*(a*smoothstep(.4,.8,a.r-a.b)*.16+b*smoothstep(.2,.6,b.r-b.b)*.26+c*smoothstep(.1,.45,c.r-c.b)*.3);
  // Embers rise on the hot air above it, sway, flicker and burn out.
  float near=smoothstep(.13,.42,c.r-c.b);
  if(near>0.&&embers.z>0.)for(int i=0;i<2;i++){
   float k=float(i);
   vec2 p=gl_FragCoord.xy/embers.z+embers.xy+k*vec2(41.3,17.9);
   float lane=floor(p.x/8.),h=fract(sin(lane*12.99+k*4.1)*4375.85),y=p.y-embers.w*(5.+6.*h)+h*200.,row=floor(y/21.);
   vec3 r=fract(sin(vec3(1.,2.3,3.7)*(lane*7.13+row*3.71+k*1.7))*vec3(4375.85,2175.41,9463.17));
   vec2 at=vec2(lane*8.+4.+3.*(r.x-.5)+1.4*sin(p.y*.21+6.3*r.y),row*21.+4.+13.*r.y);
   float size=max(.22+.3*r.z*r.z,.9/embers.z),d=length((vec2(p.x,y)-at)*vec2(1.,.6))/size;
   halo+=vec3(1.6,.75,.2)*near*(r.x<.8?1.:0.)*(.6+.4*sin(embers.w*(5.+9.*r.z)+r.y*40.))*exp(-d*d);
  }
 }
 color=vec4(halo,0.);
}`);
const glowTexture=gl.createTexture(),glowFrame=gl.createFramebuffer();
let glowW,glowH;
function bloom(strength,heat=0){
 const divisor=window.touchGPU?4:2;
 const w=Math.ceil(city.width/divisor),h=Math.ceil(city.height/divisor);
 gl.activeTexture(gl.TEXTURE8);gl.bindTexture(gl.TEXTURE_2D,glowTexture);
 gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER,glowFrame);
 if(w!==glowW || h!==glowH){
  glowW=w;glowH=h;
  gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,w,h,0,gl.RGBA,gl.UNSIGNED_BYTE,null);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAX_LEVEL,4);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);
  for(const axis of [gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,axis,gl.CLAMP_TO_EDGE);
  gl.framebufferTexture2D(gl.DRAW_FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,glowTexture,0);
 }
 gl.blitFramebuffer(0,0,city.width,city.height,0,0,w,h,gl.COLOR_BUFFER_BIT,gl.LINEAR);
 gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER,null);gl.generateMipmap(gl.TEXTURE_2D);
 gl.useProgram(glowProgram);
 gl.uniform1i(gl.getUniformLocation(glowProgram,'image'),8);
 gl.uniform1f(gl.getUniformLocation(glowProgram,'strength'),strength);
 gl.uniform1f(gl.getUniformLocation(glowProgram,'heat'),heat);
 if(heat){
  const a=Math.cos(angle),b=Math.sin(angle),t=Math.sin(tilt),zoom=s*city.width/innerWidth;
  gl.uniform4f(gl.getUniformLocation(glowProgram,'embers'),X*b-Y*a-city.width/2/zoom,Z*vertical(tilt)-(X*a+Y*b)*t-city.height/2/zoom,flying?0:zoom,lavaClock());
 }
 gl.disable(gl.CULL_FACE);gl.disable(gl.DEPTH_TEST);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE_MINUS_DST_COLOR,gl.ONE);
 gl.drawArrays(gl.TRIANGLES,0,3);
 gl.disable(gl.BLEND);gl.enable(gl.DEPTH_TEST);gl.enable(gl.CULL_FACE);
 gl.useProgram(program);gl.activeTexture(gl.TEXTURE0);
}

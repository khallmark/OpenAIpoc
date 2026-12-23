// The paint of the four hulls that the city drew before the model library, for the
// comparison page only. legacy-craft.glb has their shapes.
import { nearbyGLSL } from "../scene-light.js";

export const paint = `precision highp float;
precision highp int;
in vec3 p,n,eye,world;
flat in int material;
layout(location=0) out vec4 color;
layout(location=1) out vec4 surfaceInfo;
uniform float moonlight;
uniform bool dusk,studio;
uniform float time;
${nearbyGLSL}
float grain(vec3 v){
 v=fract(floor(v)*vec3(.1031,.11369,.13787));
 v+=dot(v,v.yzx+19.19);
 return fract((v.x+v.y)*v.z);
}
float noise2(vec2 p){
 vec2 t=smoothstep(vec2(0.),vec2(1.),fract(p));
 vec3 q=vec3(floor(p),0.);
 return mix(mix(grain(q),grain(q+vec3(1,0,0)),t.x),
            mix(grain(q+vec3(0,1,0)),grain(q+vec3(1,1,0)),t.x),t.y);
}
void main(){
 vec3 N=normalize(n),V=normalize(eye);
 if(dot(N,V)<0.)N=-N;
 surfaceInfo=vec4(N*.5+.5,material==8?.32:material==1?.17:0.);
 vec3 L=normalize(vec3(-1.,.5,1.2));
 vec3 paint=vec3(.9,.014,.023),spec=vec3(1.,.67,.63);
 if(material==0){
  float row=atan(p.z,p.x)*4.45634;
  vec2 panel=vec2(row,p.y*.57+.5*mod(floor(row),2.));
  vec2 border=abs(fract(panel)-.5);
  float edge=max(border.x,border.y);
  paint*=.84+.14*grain(vec3(panel,0.));
  paint*=1.-.2*smoothstep(.45,.5,edge)+.07*smoothstep(.405,.44,edge);
 }else if(material==1){
  paint=vec3(.87,.9,.94);spec=vec3(1.);
 }else if(material==2){
  paint=vec3(.09,.092,.116);spec=vec3(.26);
 }else if(material==3){
  color=vec4(vec3(.35,.77,1.)*(.92+.08*sin(time*29.)),1.);return;
 }else if(material==4){
  // Break up the lower carapace independently of the sculpted upper ribs.
  float a=atan(p.y,p.x),z=p.z;
  vec2 q=p.xy+vec2(.73,-.59)*z;
  float fleck=grain(p*13.),mottle=noise2(q*.83),coarse=noise2(q*.3);
  paint=vec3(.85,.53,.065)*(.34+.45*fleck+.43*mottle+.36*coarse);
  spec=vec3(1.,.88,.67)*(.18+fleck*fleck*1.48);
  N=normalize(N+.19*vec3(fleck-.5,grain(p*6.)-.5,mottle-.5));
  if(z<1.8){
   float warp=(mottle-.5)*1.7+.45*noise2(q*2.9);
   float fork=abs(sin(3.*a+.1*warp+.065*z+.38*coarse));
   float seam=abs(z+4.6+3.5*sin(6.*a+.28)+sin(15.*a)+1.2*warp);
   float d=min(seam,15.*fork+.25*abs(z+5.)-1.1);
   if(d<.58)paint=mix(vec3(.46,.008,.08),vec3(1.,.54,.22),smoothstep(.05,.58,d));
   if(d<.16&&d>-.05)paint*=.21;
  }
 }else if(material==5){paint=vec3(.55,.016,.077);spec=vec3(1.,.68,.69);}
 else if(material==6){paint=vec3(.38,.39,.43);spec=vec3(.78,.81,.91);}
 else if(material==7){paint=vec3(1.,.73,.065);spec=vec3(1.,.91,.48);}
 else if(material==8){paint=vec3(.024,.035,.085);spec=vec3(.44,.59,.88);}
 else if(material==9){color=vec4(.32,.93,.21,1.);return;}
 else if(material==10){paint=vec3(.095,.005,.024);spec=vec3(.41,.21,.26);}
 else if(material==12){
  vec2 panel=fract(vec2(abs(p.x)*.72,p.y*.63));
  float edge=max(abs(panel.x-.5),abs(panel.y-.5));
  paint*=mix(.54,.9,smoothstep(2.4,6.,abs(p.x)))*(1.-.12*smoothstep(.46,.5,edge));
 }
 float shine=max(0.,dot(N,normalize(L+V)));
 float rim=pow(1.-clamp(dot(N,V),0.,1.),3.);
 vec3 rgb=paint*(.41+.15*N.z+.57*max(0.,dot(N,L)));
 if(studio){
  vec3 fill=normalize(vec3(.45,-.72,-1.));
  rgb+=paint*.57*max(0.,dot(N,fill))+.44*spec*pow(max(0.,dot(N,normalize(fill+V))),54.);
 }
 float sky=reflect(-V,N).z;
 float strip=.19*exp(-180.*(sky-.48)*(sky-.48));
 if(material==1||material==6||material==8)rgb*=.65+.48*smoothstep(-.15,.05,sky)+.32*abs(sky);
 rgb+=spec*(.14*pow(shine,16.)+.88*pow(shine,115.)+strip)+vec3(.23,.27,.33)*rim;
 if(dusk)rgb*=vec3(1.,.81,.79);
 rgb=mix(rgb,rgb*vec3(.64,.77,.94)+vec3(.06,.13,.24)*rim,moonlight);
 rgb+=nearbyLight(world,N)*(.16+.84*paint);
 vec3 mist=mix(dusk?vec3(.99,.66,.49):vec3(.77,.89,.96),vec3(.105,.17,.29),moonlight);
 color=vec4(mix(rgb,mist,smoothstep(230.,820.,length(eye))),1.);
}`;

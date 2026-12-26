// Embers ride the hot air over the lava, and a fall throws sparks from its foot. One
// triangle per ember, all from the list in the lava map, see lavaLamps().
const embers=sites&&link(`#version 300 es
precision highp float;
precision highp int;
uniform highp sampler2D street,depthMap;
uniform vec2 scale;
uniform vec4 basis;
uniform vec3 camera;
uniform bool flight;
out vec2 st;
out vec2 place;
out float away,heat;
${lavaGLSL}
vec3 screen(vec3 p){
 vec3 v=p-camera;
 float c=basis.w*sqrt(2./3.),t=basis.z;
 if(flight){v.z*=sqrt(2./3.);c=basis.w;}
 float ahead=dot(v.xy,basis.xy),d=-(c*ahead+t*v.z);
 return vec3(vec2(dot(v.xy,vec2(basis.y,-basis.x)),c*v.z-t*ahead)*scale/(flight?max(d,1.):1.),d);
}
// Sparks fly in an arc. Embers climb, and sway as the air turns.
vec3 fly(vec3 from,vec4 dice,float age,bool spark){
 float turn=6.2832*dice.x;
 if(spark)return from+vec3(vec2(cos(turn),sin(turn))*(6.+20.*dice.y)*age,(16.+30.*dice.z)*age-17.*age*age);
 vec2 sway=vec2(sin(age*2.1+turn),cos(age*1.7+turn*2.))*(1.+2.2*age)+vec2(2.6,1.2)*age;
 return from+vec3(sway,(7.+9.*dice.z)*age);
}
void main(){
 int id=gl_VertexID/3,corner=gl_VertexID%3;
 st=corner==2?vec2(0.,2.):vec2(3.4642*float(corner)-1.7321,-1.);
 gl_Position=vec4(2.,2.,2.,1.);place=vec2(0.);away=heat=0.;
 int n=id>>2,k=12+(id&3);
 vec4 root=floor(texelFetch(street,ivec2((n%200*2+(k>>2&1))*8+(k&3),n/200*2+(k>>3)),0)*255.+.5);
 if(root.w==0.)return;
 float drop=root.w-1.,own=basalt(vec2(float(id),7.3));
 bool spark=drop>8.&&own<.8;
 float life=spark?1.1+1.1*own:3.+4.*own,clock=lavaTime/life+37.*own,born=floor(clock),age=fract(clock);
 vec4 dice=vec4(basalt(vec2(own*911.,born)),basalt(vec2(born,own*577.)),basalt(vec2(own*313.+born,3.)),basalt(vec2(9.,born+own*101.)));
 ivec2 column=ivec2(root.xy)*4+ivec2(int(root.z)&3,int(root.z)>>2);
 vec3 from=vec3((vec2(column)+dice.zw)*4.,lavaColumn(column).g+1.);
 // Only a surge of heat throws embers off level lava.
 if(!spark&&dice.w>.3+.9*surge(from.xy))return;
 if(spark&&dice.w>.8)from.z+=drop*dice.x;
 vec3 a=screen(fly(from,dice,age*life,spark)),b=screen(fly(from,dice,age*life+.05,spark));
 if(flight&&min(a.z,b.z)<2.)return;
 vec2 size=vec2(textureSize(depthMap,0)),way=(b.xy-a.xy)*size;
 float unit=scale.x*size.x*.5/(flight?max(a.z,1.):1.),far=length(way);
 way=far>.01?way/far:vec2(0.,1.);
 float wide=max(1.8,(spark?.8:.95)*(.6+.8*dice.y)*unit*(1.-.6*age));
 vec2 offset=way*st.y*(wide+.3*far)+vec2(way.y,-way.x)*st.x*wide;
 heat=(1.-age*age)*smoothstep(0.,.06,age)*(.65+.35*sin(lavaTime*(9.+8.*own)+40.*own))*smoothstep(.7,2.,unit);
 away=a.z;place=a.xy*.5+.5;
 gl_Position=vec4(a.xy+offset*2./size,0.,1.);
}`,
`#version 300 es
precision highp float;
uniform highp sampler2D depthMap;
uniform bool flight;
in vec2 st;
in vec2 place;
in float away,heat;
out vec4 color;
void main(){
 float z=texture(depthMap,place).r;
 if((flight?.5/max(1e-6,1.-z):(z-.5)*10000.)<away-1.5)discard;
 float r=dot(st,st),core=exp(-9.*r),halo=exp(-3.2*r)*max(0.,1.-r);
 color=vec4((vec3(1.,.8,.42)*core+vec3(.9,.25,.03)*halo*.6)*heat,0.);
}`);
// The air of the Alien Dimension: a low fog that drifts over the ground, takes on
// the light of lava and crystals, and hides the edge of the world. One pass over
// the finished picture, so a still view only repeats this and the reflections.
const murk=sites&&link(`#version 300 es
out vec2 st;
void main(){st=vec2(gl_VertexID&1,gl_VertexID>>1)*2.;gl_Position=vec4(st*2.-1.,0.,1.);}`,
`#version 300 es
precision highp float;
uniform highp sampler2D depthMap,cloudMap,street;
uniform sampler2D scene; // the picture so far, with smaller copies
uniform highp sampler3D bounce;
uniform vec2 scale;
uniform vec4 basis;
uniform vec3 camera;
uniform float time,night,parted;
uniform vec4 gap;
uniform bool flight;
uniform int steps;
in vec2 st;
out vec4 color;
${viewGLSL}${lavaGLSL}
const float ceiling=150.;
float cloud(vec2 p){return textureLod(cloudMap,p,0.).r;}
// Fog finer than its own height would stand in stripes, so flight reads blurred copies.
float puff(vec2 p,float blur){return textureLod(cloudMap,p,blur).r;}
// Banks roll one way and their wisps another, so the pattern never repeats.
// Folds are where the fog billows toward the light, 0 to 1.
float thickness(vec3 p,vec2 q,float away,out float sick,out float folds){
 // The wisps push the banks about, which tears their edges into fingers.
 float rise=flight?p.z:.12*p.z,fine=flight?0.:1.;
 float wisp=puff((q-vec2(5.,11.)*time+rise*vec2(1.7,-1.1))/360.,4.-fine);
 // A whole map of one tile shows its rows, so from above two turned copies break them up.
 if(!flight){
  float broad=puff(mat2(.8,.6,-.6,.8)*(q-vec2(7.,3.)*time)/1370.,2.),curl=puff(mat2(.28,.96,-.96,.28)*(q+vec2(3.,6.)*time)/610.,2.);
  wisp=.5+1.25*(.26*wisp+.4*broad+.34*curl-.5);
 }
 float bank=puff((q+vec2(9.,4.)*time+150.*(wisp-.5))/(flight?1050.:1730.),3.);
 sick=smoothstep(.44,.62,puff((q-vec2(4.,-2.)*time)/(flight?1900.:2900.)+.31,3.));
 // Close up, threads of it part around the eye. Far away they would only flicker.
 float thread=exp(-away/160.)*(puff((q+vec2(3.,-8.)*time+rise*vec2(.8,-1.3))/110.,3.5-fine)-.5);
 float body=smoothstep(flight?.24:.16,flight?.58:.54,bank+.9*(wisp-.5)+.4*thread);
 folds=clamp(.5+2.2*(wisp-.5)+1.4*thread,0.,1.);
 // It has a top like a cloud bank, with a thin haze above.
 float top=17.+(78.*body+34.*(folds-.4))*(.35+.65*body);
 float over=.2*exp(-max(0.,p.z-15.)/45.)+smoothstep(top,top*.45,p.z);
 // More of it boils up where the ground ends.
 vec2 past=max(-p.xy,p.xy-3200.);
 float edge=max(past.x,past.y);
 // It parts around the selected site, with a torn edge and a last thin haze inside.
 vec2 off=max(gap.xz-q,q-gap.yw);
 float clear=parted*(1.-smoothstep(20.,230.,length(max(off,0.))+150.*(wisp-.5)));
 return (1.-.9*clear)*(flight?.75:1.15)*(1.+4.1*body+2.1*smoothstep(-300.,30.,edge)*(.4+body))*over*(1.-smoothstep(60.,900.,length(max(past,0.))));
}
// Now and then something glows deep in the fog, swells and sinks again.
vec3 stirring(vec2 p){
 float where=puff(p/760.+vec2(.013,-.009)*time,3.),when=puff(p/2600.+vec2(-.011,.017)*time+.6,3.);
 return vec3(.5,.035,.06)*smoothstep(.55,.72,where)*smoothstep(.48,.64,when);
}
vec3 sky(vec3 ray){
 // A low, slow ceiling with a bruise of light behind it.
 float h=max(0.,ray.z);
 vec2 p=(camera.xy+ray.xy*(430.-min(camera.z,300.))/sqrt(h*h+.04)-vec2(9.,4.)*time)/1500.;
 float high=cloud(p*1.7+.4),low=cloud(p+.03*high);
 vec3 dark=mix(vec3(.05,.035,.07),vec3(.03,.021,.052),night),pale=mix(vec3(.37,.27,.36),vec3(.25,.165,.3),night);
 vec3 far=mix(vec3(.29,.24,.31),vec3(.16,.125,.215),night);
 return mix(far,mix(dark,pale,smoothstep(.38,.72,low+.4*(high-.5))),smoothstep(-.02,.3,ray.z));
}
// What glows in the picture around a pixel. Rock is never redder than it is blue.
vec3 bleeding(float lod){
 vec2 off=exp2(lod)*.75/vec2(textureSize(scene,0));
 vec3 c=.25*(textureLod(scene,st+off,lod).rgb+textureLod(scene,st-off,lod).rgb+textureLod(scene,st+off*vec2(1.,-1.),lod).rgb+textureLod(scene,st+off*vec2(-1.,1.),lod).rgb);
 float hot=max(0.,c.r-1.15*c.b-.1);
 return vec3(1.,.27+.25*smoothstep(.1,.5,c.g),.05)*hot;
}
void main(){
 bool open=texture(depthMap,st).r>=1.;
 float d=depth(st);
 // Both cameras move through the world evenly along a pixel's ray.
 vec3 from=worldPoint(st,0.),way=worldPoint(st,1.)-from;
 vec3 even=way*vec3(1.,1.,.8165);
 float unit=length(even),enter=(ceiling-from.z)/way.z,near=flight?0.:enter;
 float far=!open?d:flight?760./unit:(8.-from.z)/way.z;
 if(flight){
  if(way.z<0.)near=max(near,enter);
  else far=from.z<ceiling?min(far,enter):0.;
  far=min(far,760./unit);
 }
 vec3 rgb=vec3(0.);
 float through=1.,hotAir=0.,swell=open?.5:surge(worldPoint(st,d).xy);
 // Breathing light, slow enough to doubt.
 float pulse=.86+.14*sin(time*.55)*sin(time*.23+1.);
 vec3 air=mix(vec3(.34,.31,.39),vec3(.25,.2,.33),night),ill=mix(vec3(.25,.36,.25),vec3(.13,.28,.21),night);
 if(far>near){
  float jitter=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))),before=0.;
  for(int i=0;i<steps;i++){
   // Shorter steps near the eye in flight, even ones from above.
   float f=(float(i)+1.)/float(steps),end=flight?f*f:f,at=mix(before,end,flight?.44+.12*jitter:jitter);
   vec3 p=from+way*mix(near,far,at);
   float middle=flight?at:.5*(before+end); // the light needs no jitter
   // From above, every step reads the noise where the ray crosses one height. Any
   // other slant would smear the banks into streaks across the whole map.
   vec2 q=flight?p.xy:p.xy-(p.z-40.)*way.xy/way.z;
   float sick,folds,dense=thickness(p,q,flight?at*far*unit:.12*2./scale.x,sick,folds),span=(end-before)*(far-near)*unit;
   before=end;
   float a=1.-exp(-dense*span*(flight?.0036:.0058));
   vec3 glow=textureLod(bounce,(from+way*mix(near,far,middle)+vec3(0.,0.,4.))/vec3(3200.,3200.,192.),0.).rgb;
   // Lava lights the air from below. The light rolls upward and swells with the flow.
   float fire=max(0.,glow.r-glow.b-.04);
   if(fire>0.){
    float roll=puff((q+vec2(9.,-14.)*time+p.z*vec2(1.3,-.9))/210.,2.);
    fire*=(.25+1.6*smoothstep(.3,.7,roll))*(.55+.9*swell);
    hotAir+=fire*span;
    glow=mix(glow,vec3(glow.b)+vec3(1.,.31,.05)*fire*2.,smoothstep(0.,.1,fire));
    rgb+=through*vec3(1.,.27,.05)*fire*fire*span*.011;
   }
   // Black at the bottom, pale where it rolls over.
   vec3 lit=mix(air,ill,sick)*(.22+1.15*folds)*(.5+.009*min(p.z,80.))+glow*pulse*mix(.8,1.8,night)+stirring(q)*exp(-p.z/60.);
   rgb+=through*a*lit;through*=1.-a;
  }
 }
 vec3 veil=mix(vec3(.29,.24,.31),vec3(.16,.125,.215),night);
 if(flight&&!open){float a=1.-exp(-max(0.,d*unit-170.)*.0032);rgb+=through*a*veil;through*=1.-a;}
 if(open&&flight){rgb+=through*sky(normalize(even));through=0.;}
 // The corners of the view close in.
 vec2 rim=2.*st-1.;
 float dim=1.-.5*smoothstep(.4,1.9,dot(rim,rim));
 // Hot air bends what lies behind it.
 float dots=scale.x*float(textureSize(scene,0).x)*.5,bend=0.;
 if(!open){
  bend=smoothstep(1.5,9.,hotAir);
  if(bend>0.){
   vec2 at=(2.*st-1.)/scale;
   vec2 wave=vec2(puff(vec2(at.x,at.y-15.*time)/46.,1.),puff(vec2(at.x+31.,at.y-19.*time)/37.,1.))-.5;
   rgb+=through*bend*texture(scene,st+wave*vec2(1.5,2.2)*bend*scale*.5).rgb;
  }
 }
 // The brightest lava bleeds into the air around it.
 if(!flight)rgb+=(.35+.65*through)*(.34*bleeding(log2(max(1.,1.6*dots)))+.42*bleeding(log2(max(1.,7.*dots))));
 color=vec4(rgb*dim,1.-through*(1.-bend)*dim);
}`);
const calm=matchMedia('(prefers-reduced-motion: reduce)');
let hotScene,murkFrame=0,murkCost=0,gap=[0,0,0,0],parted=0,murkTime=0;
/** Lay the fog over the picture on the canvas. The bare model is for looking at shapes. */
function drawMurk(moving){
 if(!sites||lightingPass||$('mesh').getAttribute('aria-pressed')==='true')return;
 clouds??=cloudTile();
 const lavaTime=trial?.state.clock??(calm.matches?0:performance.now()/1000);
 gl.disable(gl.CULL_FACE);gl.disable(gl.DEPTH_TEST);gl.enable(gl.BLEND);
 gl.activeTexture(gl.TEXTURE12);gl.bindTexture(gl.TEXTURE_2D,targets[2]);
 // Embers first, so that they glow and shimmer like the rest of the picture.
 gl.useProgram(embers);
 const each=name=>gl.getUniformLocation(embers,name);
 gl.uniform1i(each('depthMap'),12);gl.uniform1i(each('street'),7);gl.uniform1f(each('lavaTime'),lavaTime);
 view(each);
 gl.blendFunc(gl.ONE,gl.ONE);gl.drawArrays(gl.TRIANGLES,0,3*12288);
 gl.activeTexture(gl.TEXTURE8);gl.bindTexture(gl.TEXTURE_2D,hotScene??=gl.createTexture());
 gl.copyTexImage2D(gl.TEXTURE_2D,0,gl.RGB8,0,0,city.width,city.height,0);
 gl.generateMipmap(gl.TEXTURE_2D);
 gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);
 for(const axis of [gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,axis,gl.CLAMP_TO_EDGE);
 gl.useProgram(murk);
 const loc=name=>gl.getUniformLocation(murk,name);
 gl.activeTexture(gl.TEXTURE0);
 gl.uniform1i(loc('scene'),8);gl.uniform1i(loc('street'),7);gl.uniform1f(loc('lavaTime'),lavaTime);
 gl.uniform1i(loc('depthMap'),12);gl.uniform1i(loc('cloudMap'),13);gl.uniform1i(loc('bounce'),9);
 gl.uniform1f(loc('time'),calm.matches?40:performance.now()/1000);
 gl.uniform1f(loc('night'),sceneLight.night);
 // The gap opens and closes within a second. Another site starts its own.
 const now=performance.now(),step=calm.matches?1:(now-murkTime)/900;murkTime=now;
 if(selectedSite&&gap!==selectedSite.box){gap=selectedSite.box;parted=0}
 parted=Math.max(0,Math.min(1,parted+(selectedSite?step:-step)));
 gl.uniform4fv(loc('gap'),gap);gl.uniform1f(loc('parted'),parted*parted*(3-2*parted));
 gl.uniform1i(loc('steps'),window.touchGPU||moving&&!flying?12:18);
 view(loc);
 gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);
 gl.drawArrays(gl.TRIANGLES,0,3);
 gl.disable(gl.BLEND);gl.enable(gl.DEPTH_TEST);gl.enable(gl.CULL_FACE);
 gl.useProgram(program);
}
/** Let the fog drift over a still view. Flights, battles and the ray tracer draw their own frames. */
function driftMurk(){
 clearTimeout(murkFrame);
 if(!sites||calm.matches||document.hidden||flying||playing||queued||sunHour===null||lightingPass||tracing()||!picture.hidden||gl.isContextLost())return;
 // A gate lies over the fog and moves by its own clock.
 if(!gatePlay.hidden)return;
 // Lava moves under the fog, so refresh the scene as well as the overlay.
 murkFrame=setTimeout(()=>requestAnimationFrame(()=>{
  if(queued||flying||playing||!targetW||city.width!==targetW||city.height!==targetH)return;
  const from=performance.now();
  draw();
  requestAnimationFrame(()=>{murkCost=performance.now()-from});
 }),Math.max(24,Math.min(100,murkCost*.5)));
}

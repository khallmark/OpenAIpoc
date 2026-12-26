// The scene carries the currents, see alien/flow.mjs. Use the same field for
// visible paint, light samples and secondary triangle hits.
export const lavaGLSL=`
uniform float lavaTime;
float basalt(vec2 p){
 vec3 q=fract(p.xyx*vec3(.1031,.1030,.0973));
 q+=dot(q,q.yzx+33.33);
 return fract((q.x+q.y)*q.z);
}
float slag(vec2 p){
 vec2 i=floor(p),f=fract(p);
 f=f*f*(3.-2.*f);
 return mix(mix(basalt(i),basalt(i+vec2(1,0)),f.x),mix(basalt(i+vec2(0,1)),basalt(i+1.),f.x),f.y);
}
// Highest rock, height of the lava, direction and bank of a 4 by 4 column.
vec4 lavaColumn(ivec2 q){
 q=clamp(q,ivec2(0),ivec2(799));
 return texelFetch(street,ivec2((q.x/2)*8+4+(q.x&1)+2*(q.y&1),q.y/2),0)*255.;
}
// Downstream direction, and the depth behind the bank in map units.
vec3 flowAt(vec2 xy){
 vec2 g=xy*.25-.5,f=fract(g);
 ivec2 base=ivec2(floor(g));
 vec3 sum=vec3(0.);
 for(int k=0;k<4;k++){
  ivec2 o=ivec2(k&1,k>>1);
  vec2 t=lavaColumn(base+o).ba,w=mix(1.-f,f,vec2(o));
  float turn=(t.x-1.)*.0247369;
  sum+=w.x*w.y*vec3(t.x>.5?vec2(cos(turn),sin(turn)):vec2(0.),(t.y-128.)/8.);
 }
 return sum;
}
// The course at a point: depth, distance below the lip of a fall, and above its foot.
vec3 course(vec3 p,vec3 n){
 if(abs(n.z)>.5)return vec3(flowAt(p.xy).z,0.,99.);
 vec2 o=normalize(n.xy)*3.;
 float lip=lavaColumn(ivec2((p.xy-o)*.25)).r,foot=min(p.z,lavaColumn(ivec2((p.xy+o)*.25)).r);
 return vec3(mix(flowAt(p.xy+o).z,flowAt(p.xy-o).z,clamp((p.z-foot)/max(1.,lip-foot),0.,1.)),max(0.,lip-p.z),p.z-foot);
}
float lavaMask(vec3 paint,vec3 p,vec3 n){
 float ragged=slag(vec2(p.x+p.y,p.x-p.y+p.z)*.27)-.5;
 float mask=smoothstep(-.35,.35,course(p,n).x+1.5*ragged);
 // Loose stones stand a little higher in a pool, and the sprite paints them gray.
 if(mask>0.&&n.z>.97&&paint.r-paint.b<.2){
  float level=p.z;
  for(int k=0;k<4;k++)level=min(level,lavaColumn(ivec2((p.xy+(k<2?vec2(7,0):vec2(0,7))*float(2*(k&1)-1))*.25)).r);
  mask*=1.-smoothstep(.6,1.2,p.z-level)*(1.-smoothstep(.1,.2,paint.r-paint.b));
 }
 return mask;
}
// Swells of fresh heat cross the lava. The skin and the light it throws share them,
// so the rock brightens together with the lava beside it.
float surge(vec2 p){return slag(p*.031+vec2(.16,-.12)*lavaTime);}
// Units from the nearest crack into a plate of crust. Plates that have not formed are negative.
float plates(vec2 p,float size,float open){
 p+=size*.55*(vec2(slag(p/size*1.3),slag(p.yx/size*1.3+9.))-.5)+size*.16*(vec2(slag(p/size*4.1+5.),slag(p.yx/size*4.1))-.5);
 vec2 q=p/size,i=floor(q);
 float near=9.,next=9.,kind=0.;
 for(int y=-1;y<2;y++)for(int x=-1;x<2;x++){
  vec2 c=i+vec2(x,y);
  float h=basalt(c+3.7),d=length(c+.12+.76*vec2(h,basalt(c.yx+17.1))-q);
  if(d<near){next=near;near=d;kind=fract(h*91.7);}else next=min(next,d);
 }
 float edge=(next-near)*size*.62;
 return kind<open?-min(edge,2.):edge;
}
// The skin that rides at a point: how thick its crust is, and how rough.
vec2 skin(vec2 p,float pool,float fall){
 float crust=0.;
 if(pool<.98)crust=(1.-pool)*(plates(p,8.,mix(.1,.4,fall))-.2-.8*slag(p*.13+3.));
 if(pool>.02)crust+=pool*(plates(p,18.,.05)-.15-1.2*slag(p*.05));
 // Folds, like cloth pushed together by the current. A fall pulls them into broad ropes.
 float folds=mix((slag(p*.5)+.45*slag(p*1.2+7.))/1.45,(slag(p*.27+2.)+.3*slag(p*.7))/1.3,fall);
 return vec2(crust,folds);
}
vec3 glowing(float heat){
 vec3 c=mix(vec3(.045,.03,.032),vec3(.3,.022,.008),smoothstep(.06,.27,heat));
 c=mix(c,vec3(.83,.1,.008),smoothstep(.22,.44,heat));
 c=mix(c,vec3(1.,.36,.02),smoothstep(.4,.64,heat));
 c=mix(c,vec3(1.,.7,.16),smoothstep(.6,.84,heat));
 return mix(c,vec3(1.,.93,.62),smoothstep(.82,1.08,heat));
}
const float LIFE=15.;
// Glow of the lava. 'body' tells how cold the skin is, and its height for the relief.
vec3 magma(vec3 p,vec3 n,out vec2 body){
 vec3 at=course(p,n);
 float pool=smoothstep(8.,16.,at.x),fall=smoothstep(0.,5.,at.y),total=0.;
 vec2 wall=abs(n.z)>.5?vec2(0.):normalize(n.xy),sum=vec2(0.);
 // Follow the skin upstream to where it formed. Two generations overlap, so old
 // crust melts back while new crust forms and nothing ever jumps. Neighborhoods
 // take turns, or the whole map would change at once.
 for(int k=0;k<2;k++){
  float age=lavaTime/LIFE+.45*slag(p.xy*.012)+.5*float(k),young=fract(age);
  float share=smoothstep(0.,1.,1.-abs(2.*young-1.));
  if(share<.004)continue;
  float left=young*LIFE,fallen=min(left,at.y/5.5);
  vec2 q=p.xy-wall*1.5;
  left-=fallen;
  for(int j=0;j<5;j++){
   vec3 f=flowAt(q);
   float deep=smoothstep(8.,16.,f.z);
   vec2 churn=deep*.75*vec2(sin(q.y*.07+q.x*.03),sin(q.x*.06-q.y*.04+2.));
   q-=(f.xy*mix(1.9,.3,deep)+churn)*left*.2;
  }
  // A fall draws the skin that comes over its lip into long strands.
  q+=wall*(at.y-5.5*fallen)*.4+vec2(37.,-53.)*(2.*floor(age)+float(k));
  sum+=share*skin(q,pool,fall);total+=share*share;
 }
 // Two half-blended skins would look flatter than either.
 vec2 s=vec2(sum.x,(sum.y-.5))/sqrt(max(.2,total));
 // The banks chill the edge into a levee, and the middle of a stream stays open.
 float edge=at.x+1.2*(slag(p.xy*.31+p.z*.2)-.5);
 float crust=s.x+(1.-fall)*(1.-pool)*(2.3*(1.-smoothstep(.2,2.6,edge))-.5*smoothstep(2.4,5.,edge))+pool*2.*(1.-smoothstep(0.,3.,edge));
 float swell=surge(p.xy);
 crust-=1.1*(swell-.5)+1.4*exp(-at.z/6.);
 // Melt is brightest in the cracks. A plate still shows red heat near its rim.
 float melt=.6+.34*(swell-.45)+(.62-.16*fall)*s.y-.03*fall;
 float rim=exp(-max(0.,crust)*mix(1.25,.95,pool)),cold=smoothstep(-.25,.75,crust);
 float seams=1.-smoothstep(0.,.05,abs(s.y+.02));
 float heat=mix(melt,.07+.5*rim+.13*s.y+.2*seams*exp(-max(0.,crust)*.28),cold);
 body=vec2(cold*(1.-.8*rim),cold*(1.4-1.4*exp(-max(0.,crust)*.8))+(.35+.75*cold)*s.y);
 return glowing(heat+.15*exp(-at.z/5.)-.3*(1.-smoothstep(-.4,.9,edge)));
}
vec3 magma(vec3 p,vec3 n){vec2 body;return magma(p,n,body);}
// No street lamps here. Every 16-unit cell lists up to twelve pieces of lava that
// light it, the strongest first, see lavaLamps(). W is the size of the piece.
vec4 lavaSource(vec2 xy,int k){
 ivec2 cell=ivec2(clamp(xy,vec2(0.),vec2(3199.)))/16;
 vec4 l=texelFetch(street,ivec2((2*cell.x+((k>>2)&1))*8+(k&3),2*cell.y+(k>>3)),0)*255.;
 return vec4(vec2(cell)*16.+8.+l.xy-128.,l.z+7.,l.w/128.);
}
float lavaPower(vec3 p){
 float swell=surge(p.xy);
 return .3+1.9*swell*swell+.22*sin(lavaTime*2.3+p.x*.37)*sin(lavaTime*1.7+p.y*.29);
}
// Where the stone cooled to glass. Such patches mirror the lava.
float glaze(vec3 p,vec3 n){
 float patches=.6*slag(p.xy*.052+p.z*.03)+.4*slag(p.xy*.17-4.);
 return smoothstep(.44,.66,patches)*(.35+.65*smoothstep(.6,.95,n.z));
}
`;

// Dynamic light in both renderers uses rays through the 4-unit height field. The
// browser's Full ray tracing uses citytrace's triangle tree instead.
export const lavaTerrainGLSL=`
uniform bool lavaRays;
// How much of a piece of lava a point sees. Shadows soften with the distance to
// what casts them, because the lava has a width.
float lavaSeen(vec3 from,vec3 to,float jitter){
 vec3 way=to-from;
 float far=length(way.xy)+.01,steps=clamp(ceil(far/5.),2.,16.),open=1.;
 for(float i=0.;i<steps;i++){
  float t=(i+jitter)/steps;
  if(t*far<2.||(1.-t)*far<4.)continue;
  vec3 at=from+way*t;
  float over=lavaColumn(ivec2(at.xy*.25)).r-at.z;
  open=min(open,1.-smoothstep(-.6,.8+.09*min(far*t,40.),over));
  if(open<.02)return 0.;
 }
 return open;
}
// Light of the lava on stone, and in 'shine' what the glazed parts mirror. Linear.
vec3 lavaLight(vec3 p,vec3 N,vec3 n,vec3 eye,float jitter,out vec3 shine){
 vec3 light=vec3(0.),start=p+n*2.2;
 shine=vec3(0.);
 float glass=0.;
 for(int k=0;k<12;k++){
  vec4 source=lavaSource(p.xy,k);
  if(source.w==0.)break;
  if(k==0)glass=glaze(p,n);
  vec3 v=source.xyz-p;
  float d2=dot(v,v),window=max(0.,1.-d2/12100.),dist=sqrt(d2);
  vec3 to=v/max(.01,dist);
  // The lava is wide, so light wraps a little around an edge.
  float facing=max(0.,(dot(N,to)+.12)/1.12),power=source.w*window*window*lavaPower(source.xyz)*470./(d2+90.);
  vec3 halfway=normalize(eye+to);
  float glint=pow(max(0.,dot(N,halfway)),mix(9.,46.,glass))*(.06+1.5*glass);
  if(power*(facing+glint)<.012)continue;
  if(lavaRays)power*=lavaSeen(start,source.xyz,jitter);
  // Near the lava the light is orange. Far away only the red is left.
  vec3 tint=mix(vec3(1.,.125,.008),vec3(1.,.05,.006),smoothstep(10.,80.,dist));
  light+=tint*power*facing;
  shine+=tint*power*glint;
 }
 if(lavaRays&&glass>.05&&lavaSource(p.xy,0).w>0.){
  vec3 ray=reflect(-eye,normalize(mix(n,N,.5)));
  float reach=90.,step_=3.;
  for(float t=2.+3.*jitter;t<reach;t+=step_){
   vec3 at=start+ray*t;
   vec4 c=lavaColumn(ivec2(at.xy*.25));
   if(c.r<at.z)continue;
   // A fall is hot down its whole face.
   if(c.g>0.&&c.a>126.){
    float swell=surge(at.xy);
    vec3 seen=glowing(.5+.45*slag(vec2(at.x-at.y,at.z*.3+lavaTime*2.)*.3)+.25*(swell-.5));
    shine+=seen*seen*glass*(.5+.8*pow(1.-max(0.,dot(eye,n)),3.))*(1.-t/reach);
   }
   break;
  }
 }
 return light;
}`;

/**
 * List the lava that lights each 16-unit cell. `lights` holds eight RGBA texels per
 * 8-unit cell; the last four are columns with the highest rock, the lava and its bank.
 * Four neighbors share their first four, which makes sixteen: twelve lamps, then the
 * list of 12288 places where embers start. Matches lavaLamps() in citylight.cpp.
 */
export function lavaLamps(lights) {
 const column=(x,y)=>4*((400*(y>>1)+(x>>1))*8+4+(x&1)+2*(y&1)),pieces=new Map();
 const hot=at=>lights[at+1]>0&&lights[at+3]>=128;
 function add(x,y,z,size){
  const key=[x,y,z].map(v=>Math.floor(v/20)).reduce((sum,v)=>sum*160+v,0);
  let piece=pieces.get(key);
  if(!piece)pieces.set(key,piece=[0,0,0,0]);
  piece[0]+=x*size;piece[1]+=y*size;piece[2]+=z*size;piece[3]+=size;
 }
 const roots=[];
 for(let y=1;y<799;y++)for(let x=1;x<799;x++){
  const at=column(x,y);
  if(!hot(at))continue;
  const z=lights[at+1];
  add(4*x+2,4*y+2,z,16);
  let drop=0;
  for(const [dx,dy] of [[1,0],[-1,0],[0,1],[0,-1]]){const next=column(x+dx,y+dy);if(hot(next))drop=Math.max(drop,lights[next+1]-z)}
  // The foot of a fall throws many sparks.
  for(let i=drop>8?30:1;i--;)roots.push([x>>2,y>>2,x&3|(y&3)<<2,Math.min(255,drop+1)]);
  // The face of a fall, a little in front of the wall.
  for(const [dx,dy] of [[1,0],[-1,0],[0,1],[0,-1]]){
   const next=column(x+dx,y+dy);
   if(hot(next)&&z-lights[next+1]>8)for(let h=lights[next+1]+4;h<z;h+=8)add(4*x+2+5*dx,4*y+2+5*dy,h,32);
  }
 }
 const lists=Array.from({length:200*200},()=>[]);
 for(const [a,b,c,size] of pieces.values()){
  const x=Math.round(a/size),y=Math.round(b/size),z=Math.round(c/size);
  for(let j=Math.max(0,(y>>4)-7);j<=Math.min(199,(y>>4)+7);j++)for(let i=Math.max(0,(x>>4)-7);i<=Math.min(199,(x>>4)+7);i++){
   let low=255,high=0;
   for(let k=0;k<16;k++){const top=lights[column(4*i+(k&3),4*j+(k>>2))];low=Math.min(low,top);high=Math.max(high,top)}
   const dx=x-16*i-8,dy=y-16*j-8,dz=Math.max(0,z-high,low-z),d2=dx*dx+dy*dy+dz*dz;
   if(d2<14400)lists[200*j+i].push([size/(d2+90)*(1-d2/14400)**2,dx+128,dy+128,z,Math.min(255,Math.round(size/3))]);
  }
 }
 lists.forEach((list,n)=>{
  list.sort((a,b)=>b[0]-a[0]||a[1]-b[1]||a[2]-b[2]||a[3]-b[3]);
  for(let k=0;k<16;k++){
   const at=4*((400*(2*Math.floor(n/200)+(k>>3))+2*(n%200)+(k>>2&1))*8+(k&3));
   const root=4*n+k-12,ember=k>11&&root<12288&&roots.length?roots[Math.floor(root*roots.length/12288)]:null;
   for(let i=0;i<4;i++)lights[at+i]=ember?ember[i]:k<12&&list[k]?list[k][i+1]:0;
  }
 });
}

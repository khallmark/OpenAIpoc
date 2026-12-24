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
// Rafts of cooled crust: how solid the skin is here. 'open' of them have not formed.
float rafts(vec2 p,float size,float gap,float open){
 p+=.34*size*(vec2(slag(p/size*1.7),slag(p.yx/size*1.7+9.))-.5)*2.;
 vec2 q=p/size,i=floor(q);
 float near=9.,next=9.,kind=0.;
 for(int y=-1;y<2;y++)for(int x=-1;x<2;x++){
  vec2 c=i+vec2(x,y);
  float h=basalt(c+3.7),d=length(c+.15+.7*vec2(h,basalt(c.yx+17.1))-q);
  if(d<near){next=near;near=d;kind=fract(h*91.7);}else next=min(next,d);
 }
 return step(open,kind)*smoothstep(gap,gap+.9,(next-near)*size*.7);
}
// Heat of the skin, 0 cold crust to 1 yellow-hot, for a point carried by the current.
float skin(vec2 p,float depth,float pool){
 float melt=.6+.34*(slag(p*.16)-.5)+.2*(slag(p*.47)-.5)+.13*smoothstep(0.,3.5,depth);
 float crust=0.;
 if(pool<.98)crust=(1.-pool)*.85*rafts(p,5.2,.75,.5);
 if(pool>.02)crust+=pool*rafts(p,15.,1.1+2.6*slag(p*.045),.16);
 // Hot veins split a plate, and its rough skin catches a little of the glow.
 float cold=.05+.13*slag(p*.9)+.09*slag(p*2.3);
 cold+=pool*.3*(1.-smoothstep(0.,.07,abs(slag(p*.21+40.)-.5)));
 return mix(melt,cold,crust);
}
vec3 glowing(float heat){
 vec3 c=mix(vec3(.05,.032,.032),vec3(.4,.035,.008),smoothstep(.1,.33,heat));
 c=mix(c,vec3(.93,.17,.012),smoothstep(.27,.5,heat));
 c=mix(c,vec3(1.,.47,.045),smoothstep(.47,.7,heat));
 return mix(c,vec3(1.,.84,.33),smoothstep(.66,.9,heat));
}
const float LIFE=7.;
vec3 magma(vec3 p,vec3 n){
 vec3 at=course(p,n);
 float pool=smoothstep(6.,15.,at.x),heat=0.;
 vec2 wall=abs(n.z)>.5?vec2(0.):normalize(n.xy);
 // Follow the skin upstream to where it formed. Two generations overlap, so old
 // crust melts back while new crust forms and nothing ever jumps. Neighborhoods
 // take turns, or the whole map would change at once.
 for(int k=0;k<2;k++){
  float age=lavaTime/LIFE+.45*slag(p.xy*.016)+.5*float(k),young=fract(age);
  float left=young*LIFE,fallen=min(left,at.y/11.);
  vec2 q=p.xy-wall*1.5;
  left-=fallen;
  for(int j=0;j<5;j++){
   vec3 f=flowAt(q);
   float deep=smoothstep(6.,15.,f.z);
   vec2 churn=deep*1.3*vec2(sin(q.y*.11+q.x*.04),sin(q.x*.09-q.y*.05+2.));
   q-=(f.xy*mix(5.,1.6,deep)+churn)*left*.2;
  }
  // A fall stretches the skin that comes over its lip.
  q+=wall*(at.y-11.*fallen)*.5+vec2(37.,-53.)*(2.*floor(age)+float(k));
  heat+=smoothstep(.2,.8,1.-abs(2.*young-1.))*skin(q,at.x,pool);
 }
 heat+=.1*smoothstep(0.,6.,at.y)+.22*exp(-at.z/5.);
 // The banks chill the edge first.
 return glowing(heat*mix(.5,1.,smoothstep(-.4,1.7,at.x)));
}
// No street lamps here. Slots 0..3 hold the nearest hot triangle in each
// 48-unit height band, 4..7 the four columns above.
vec4 lavaSource(ivec2 cell,int band){
 vec4 l=texelFetch(street,ivec2(cell.x*8+band,cell.y),0)*255.;
 return vec4(vec2(cell)*8.+4.+(l.xy-128.)*.5,l.z,l.w);
}
// Hot patches pass by and light the bank in turn.
float lavaPower(vec3 p){
 vec2 way=flowAt(p.xy).xy;
 return .55+.9*slag(p.xy*.11-way*lavaTime*.4);
}
`;

// Native Dynamic uses local height-field rays. The browser's Full ray tracing
// uses citytrace's triangle tree instead. Neither path needs screen-space hits.
export const lavaTerrainGLSL=`
uniform bool lavaRays;
vec3 lavaLight(vec3 p,vec3 n,vec3 eye){
 vec2 grid=p.xy/8.-.5;
 ivec2 cell=ivec2(floor(grid));
 vec2 f=fract(grid);
 vec3 light=vec3(0.);
 bool nearFlow=false;
 for(int i=0;i<4;i++){
  if(abs(p.z-(29.+48.*float(i)))>62.)continue;
  // Blend light, not positions: a ray between two streams would hit dry rock.
  for(int j=0;j<4;j++){
   ivec2 offset=ivec2(j&1,j/2);
   vec4 source=lavaSource(clamp(cell+offset,ivec2(0),ivec2(399)),i);
   if(source.w==0.)continue;
   vec3 v=source.xyz+vec3(0,0,5)-p;
   float dist=length(v);
   if(dist>=38.)continue;
   nearFlow=true;
   vec2 weight=mix(1.-f,f,vec2(offset));
   float power=weight.x*weight.y*lavaPower(source.xyz)*(1.-smoothstep(2.,38.,dist))*(.22+.78*max(0.,dot(n,v)/max(.01,dist)));
   if(lavaRays){
    for(float t=3.;t<dist-3.;t+=2.){
     vec3 at=mix(p+n*1.7,p+v,t/dist);
     if(lavaColumn(ivec2(at.xy*.25)).r>at.z+1.){power=0.;break;}
    }
   }
   light+=vec3(1.,.21,.02)*power;
  }
 }
 if(nearFlow&&lavaRays){
  vec3 ray=reflect(-eye,n);
  for(float t=3.;t<48.;t+=2.){
   vec3 at=p+n*2.+ray*t;
   vec2 h=lavaColumn(ivec2(at.xy*.25)).rg;
   if(h.x<at.z)continue;
   if(h.y>0.&&abs(h.y-at.z)<4.)light+=.19*magma(at,vec3(0,0,1))*(1.-t/48.);
   break;
  }
 }
 return light;
}`;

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
float lavaMask(vec3 paint,vec3 p,vec3 n,out vec3 at){
 at=course(p,n);
 float ragged=slag(vec2(p.x+p.y,p.x-p.y+p.z)*.27)-.5;
 float mask=smoothstep(-.35,.35,at.x+1.5*ragged);
 // Loose stones stand a little higher in a pool, and the sprite paints them gray.
 if(mask>0.&&n.z>.97&&paint.r-paint.b<.2){
  float level=p.z;
  for(int k=0;k<4;k++)level=min(level,lavaColumn(ivec2((p.xy+(k<2?vec2(7,0):vec2(0,7))*float(2*(k&1)-1))*.25)).r);
  mask*=1.-smoothstep(.6,1.2,p.z-level)*(1.-smoothstep(.1,.2,paint.r-paint.b));
 }
 return mask;
}
// Light of a hot body, 0 cold to 1 white-hot. Red comes first and blue last.
vec3 glowing(float heat){
 float h=clamp(heat,0.,1.2);
 return 1.-exp(-vec3(9.5*pow(h,2.3),2.1*pow(h,3.5),.62*pow(h,5.5)));
}
// The plate of crust at a point: the way to its nearest edge, how far that is, and its seed.
vec4 plate(vec2 p,float size){
 vec2 q=p/size,i=floor(q),a=vec2(0.),b=vec2(0.);
 float near=99.,next=99.,seed=0.;
 for(int y=-1;y<2;y++)for(int x=-1;x<2;x++){
  vec2 c=i+vec2(x,y);
  float h=basalt(c+3.7);
  vec2 v=c+.12+.76*vec2(h,fract(h*57.31))-q;
  float d=dot(v,v);
  if(d<near){next=near;b=a;near=d;a=v;seed=fract(h*917.3);}else if(d<next){next=d;b=v;}
 }
 vec2 way=b-a;
 float l=max(.001,length(way));
 return vec4(way/l,(next-near)/l*.5*size,seed);
}
// One generation of rafts: how solid it is, how far inside a crack (below 0) or a plate, and
// the shade of its rough skin. The rafts grow from their middles, drift, and melt from the rim.
vec4 raft(vec2 q,float size,float young,float gap,float loose,float texel,out vec2 rim){
 q+=size*.3*(vec2(slag(q/size*2.1),slag(q.yx/size*2.1+9.))-.5);
 vec4 c=plate(q,size);
 float ripe=smoothstep(.02,.5,1.-abs(2.*young-1.)-.22*c.w);
 float inside=c.z-mix(size*.8,gap*(.5+c.w),ripe)-size*step(c.w,loose);
 // Ropes wrinkle the skin along the lines where it was pushed together.
 float fold=slag(q*.19+c.w*31.),fine=1.-smoothstep(.35,1.1,texel);
 float rope=mix(.5,.5+.5*sin(24.*fold),fine);
 rim=c.xy;
 return vec4(smoothstep(-.25-.5*texel,.25+.5*texel,inside),inside,rope,c.w);
}
const float LIFE=13.;
// Bubbles swell under the skin of a pool, stretch it until it glows, and burst. The dome is
// round: follow the line of sight to it instead of painting a disc on the pool.
void blister(vec3 p,vec3 eye,inout float heat,inout float skin,inout float cold,inout vec3 bump){
 vec2 cell=floor(p.xy/26.);
 float h=basalt(cell+71.),clock=lavaTime/(6.+5.*h)+h*17.,turn=mod(floor(clock),512.),age=fract(clock);
 float r1=basalt(cell+turn*1.7+5.),r2=fract(r1*73.7),size=2.6+3.2*r2*r2;
 vec2 at=(cell+.5+.2*(vec2(r1,fract(r1*31.7))-.5)*2.)*26.,o=p.xy-at;
 float d=length(o);
 if(d>13.||flowAt(at).z<size+3.)return;
 const float POP=.6;
 float ragged=slag(p.xy*.9+turn)-.5;
 if(age<POP){
  float grown=age/POP,swell=size*(1.-pow(1.-grown,2.2))*(1.+.04*sin(age*60.)*grown);
  // The skin tears loose around its foot.
  float foot=exp(-max(0.,abs(d-swell*1.04+.8*ragged)-.12)*1.6)*smoothstep(.12,.5,grown);
  heat=max(heat,.9*foot);skin*=1.-foot;
  float along=dot(o,eye.xy),inside=along*along-d*d+swell*swell;
  if(inside<=0.)return;
  vec3 dome=(vec3(o,0.)+eye*(sqrt(inside)-along))/max(.01,swell);
  if(dome.z<0.)return;
  // Thin skin glows through at the top first, between flakes of the old crust.
  float flake=slag(dome.xy*2.6+turn)*.65+slag(dome.yx*6.1+turn)*.35,thin=grown*grown*(.35+.65*dome.z);
  bump=dome;skin=1.;
  cold=.12+.85*thin+.5*(1.-smoothstep(.0,.09,abs(flake-.5)))*smoothstep(.1,.6,grown)-.3*smoothstep(.52,.62,flake)*(1.-.5*thin);
  return;
 }
 float after=(age-POP)/(1.-POP),cool=(1.-after)*(1.-after)*smoothstep(0.,.05,after);
 // Torn skin leaves a white-hot hole that closes from its rim, and a swell rolls away from it.
 float hole=1.-smoothstep(-size*.8,size*.35,d+3.4*ragged-size*(.5+.55*smoothstep(0.,.06,after)-1.7*after));
 float wave=(d+1.5*ragged-size*(1.+1.5*sqrt(after)))*1.3,ring=exp(-wave*wave)*cool;
 heat=max(heat,max(hole*(1.05-.35*after),ring*.72));
 skin*=1.-max(hole,ring);
 // Clots fly out and fall back.
 for(int k=0;k<6;k++){
  float s=fract(r1*(17.3+9.1*float(k))),a=6.283*fract(s*7.7+.17*float(k)),t=after*4.4/(.5+1.5*s);
  if(t>1.)continue;
  vec3 v=vec3(o,0.)-vec3(vec2(cos(a),sin(a))*size*(.7+(.9+1.4*s)*t),size*(3.5+4.*s)*t*(1.-t));
  float b=dot(v,eye),body=1.-smoothstep(.0,.3,sqrt(max(0.,dot(v,v)-b*b))-.12-.4*fract(s*31.)*(1.-.5*t));
  heat=max(heat,body*(.95-.3*t));skin*=1.-body;
 }
}
// What the current carries past a point. 'look' is the way to the eye and the width of a pixel.
vec3 magma(vec3 p,vec3 n,vec3 at,vec4 look){
 float pool=smoothstep(6.,15.,at.x),texel=look.w,time=lavaTime,fall=0.;
 vec2 q=p.xy,wall=vec2(0.);
 if(abs(n.z)<=.5){
  // Falling lava left the lip some time ago and has gathered speed since. Show what passed
  // the lip then, so that every rope hangs from the stream above and stretches on its way.
  wall=normalize(n.xy);
  fall=(sqrt(9.+5.6*at.y)-3.)/2.8;
  time-=fall;q-=wall*1.5;
 }
 // Follow the skin upstream to where it formed. Two generations of rafts overlap, so one
 // has grown before the other melts. Neighborhoods take turns, or the whole map would change at once.
 float age=time/LIFE+.45*slag(q*.016),young0=fract(age),young1=fract(age+.5);
 float early=min(young0,young1)*LIFE,part=early/3.;
 vec2 mid=q;
 for(int j=0;j<6;j++){
  if(j==3){mid=q;part=LIFE/6.;}
  vec3 f=flowAt(q);
  float deep=smoothstep(5.,12.,f.z);
  vec2 churn=deep*.75*vec2(sin(q.y*.083+q.x*.03),sin(q.x*.071-q.y*.04+2.));
  // The banks hold the current back, which bends the rafts into bows.
  q-=(f.xy*mix(2.1*(.7+.3*smoothstep(0.,5.,f.z)),1.2,deep)+churn)*part;
 }
 vec2 q0=(young0<young1?mid:q)+vec2(37.,-53.)*mod(2.*floor(age),64.);
 vec2 q1=(young0<young1?q:mid)+vec2(37.,-53.)*(mod(2.*floor(age+.5),64.)+1.);
 // Slow surges push through and pull the plates apart.
 // Weigh both generations, as either starts over while the other is at its height.
 float ripe=1.-abs(2.*young0-1.);
 float surge=smoothstep(.5,.75,mix(slag(q1*.045+time*.05),slag(q0*.045+time*.05),ripe));
 float gap=mix(.8,.42,pool)+1.3*surge,loose=mix(.12,.0,pool);
 const float size=12.;
 vec2 rim0,rim1;
 vec4 a=raft(q0,size,young0,gap,loose,texel,rim0),b=raft(q1,size,young1,gap,loose,texel,rim1);
 if(b.y>a.y){vec4 c=a;a=b;b=c;rim0=rim1;}
 float skin=a.x,open=max(0.,-a.y);
 // Molten rock is hottest in the open, and starts to skin over at once.
 float swirl=mix(slag(q1*.3),slag(q0*.3),ripe);
 float thread=1.-smoothstep(.0,.09,abs(swirl-.5));
 float heat=.9-.36*smoothstep(.35,2.2,open)*(1.-.7*thread)+.08*surge;
 // The rim of a plate glows, and a few veins run on into it.
 float vein=abs(slag((a.w>.5?q0:q1)*.33+a.w*17.)-.5);
 float cold=.04+.5*exp(-max(0.,a.y)*1.15)+.3*(1.-smoothstep(0.,.045+.03*texel,vein))*exp(-max(0.,a.y)*.33);
 vec3 bump=normalize(vec3(rim0*(1.1*exp(-max(0.,a.y)*.8))+.5*(a.z-.5)*vec2(.8,-.6),1.));
 float shade=.55+.75*a.z;
 if(wall!=vec2(0.)){
  // Ropes and sheets. Each strand keeps its place across the fall, swells and thins as its
  // lumps come down, and lies round beside the next.
  float u=dot(p.xy,vec2(-wall.y,wall.x)),down=time*1.5;
  u+=2.2*(slag(vec2(u*.16,down*.35))-.5)+.7*(slag(vec2(u*.5+30.,down*.9))-.5);
  float k=u/2.3,lane=floor(k),across=2.*(k-lane)-1.,lump=slag(vec2(lane*7.3,down*1.1+basalt(vec2(lane,3.))*40.));
  float round=sqrt(max(0.,1.-across*across)),drawn=smoothstep(0.,9.,at.y);
  float sheet=slag(vec2(u*.13+50.,down*.55)),fine=slag(vec2(u*1.9,down*2.3));
  float crusted=smoothstep(.5,.6,sheet*.55+.45*slag(vec2(u*.42+9.,down*.8))+.12*(skin-.5));
  float hot=.36+.42*round*(.4+.85*lump)+.2*fine+.1*(1.-sheet);
  skin=mix(skin,crusted*smoothstep(.15,.6,round),drawn);
  heat=mix(heat,hot,drawn);
  cold=mix(cold,.06+.34*(1.-smoothstep(.2,.75,round))+.12*fine,drawn);
  shade=mix(shade,.45+.9*fine,drawn);
  bump=normalize(vec3(mix(rim0,vec2(-.7*across,.25),drawn),1.));
  // It lands in a boil of its own.
  float boil=exp(-at.z/4.);
  heat+=.25*boil;skin*=1.-.85*boil;
 }else if(pool>.4)blister(p,look.xyz,heat,skin,cold,bump);
 // The banks chill the edge, and the crust that sticks there parts from the moving one.
 float levee=1.-smoothstep(.1,1.1,at.x);
 heat*=mix(1.,.6,levee);
 vec3 basaltic=vec3(.066,.062,.074)*shade*(.45+.9*max(0.,dot(bump,vec3(-.45,.3,.84))));
 basaltic+=vec3(.16,.14,.17)*pow(max(0.,dot(bump,normalize(look.xyz+vec3(-.45,.3,.84)))),24.)*(.4+a.z);
 // Blend the heat, not the colors, so that every edge cools through orange and red.
 return glowing(mix(heat,cold,skin))+basaltic*skin*skin;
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
   light+=mix(vec3(1.35,.36,.02),vec3(.95,.12,.0),smoothstep(3.,24.,dist))*power;
  }
 }
 if(nearFlow&&lavaRays){
  vec3 ray=reflect(-eye,n);
  for(float t=3.;t<48.;t+=2.){
   vec3 at=p+n*2.+ray*t;
   vec2 h=lavaColumn(ivec2(at.xy*.25)).rg;
   if(h.x<at.z)continue;
   if(h.y>0.&&abs(h.y-at.z)<4.)light+=.19*glowing(.45+.3*lavaPower(at))*(1.-t/48.);
   break;
  }
 }
 return light;
}`;

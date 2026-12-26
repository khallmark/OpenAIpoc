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
// Smooth noise with its slope: value, d/dx, d/dy.
vec3 slope(vec2 p){
 vec2 i=floor(p),f=fract(p),u=f*f*(3.-2.*f),d=6.*f*(1.-f);
 float a=basalt(i),b=basalt(i+vec2(1,0)),c=basalt(i+vec2(0,1)),e=a-b-c+basalt(i+1.);
 return vec3(a+(b-a)*u.x+(c-a)*u.y+e*u.x*u.y,d*vec2(b-a+e*u.y,c-a+e*u.x));
}
// Highest rock, height of the lava, age and bank of a 4 by 4 column.
vec4 lavaColumn(ivec2 q){
 q=clamp(q,ivec2(0),ivec2(799));
 return texelFetch(street,ivec2((q.x/2)*8+4+(q.x&1)+2*(q.y&1),q.y/2),0)*255.;
}
// The crust slides over the map like a sheet, see alien/flow.mjs. A fall carries
// the sheet down with it, and stretches it to more than twice its length.
const float DROP=.42,PACE=2.3;
vec2 sheet(ivec2 q){
 vec4 s=texelFetch(street,ivec2(q.x+800*(q.y&3),400+q.y/4),0)*255.;
 return (s.xz*256.+s.yw)/16.;
}
struct Flow{vec2 at,du,dv;float depth,age;}; // place on the sheet, and how it turns with x and y
Flow flowAt(vec3 p){
 vec2 g=p.xy*.25-.5,f=fract(g);
 ivec2 base=clamp(ivec2(floor(g)),ivec2(0),ivec2(798));
 vec4 c[4];
 for(int k=0;k<4;k++){
  ivec2 q=base+ivec2(k&1,k>>1);
  c[k]=vec4(sheet(q),lavaColumn(q).ab);
 }
 vec4 low=mix(c[0],c[1],f.x),high=mix(c[2],c[3],f.x),all=mix(low,high,f.y);
 vec2 dx=mix(c[1]-c[0],c[3]-c[2],f.y).xy*.25,dy=(high-low).xy*.25;
 return Flow(all.xy-vec2(DROP*p.z,0.),vec2(dx.x,dy.x),vec2(dx.y,dy.y),(all.z-128.)/8.,all.w*8.);
}
float lavaMask(vec3 paint,vec3 p,vec3 n){
 float ragged=slag(vec2(p.x+p.y,p.x-p.y+p.z)*.27)-.5;
 float mask=smoothstep(-.35,.35,flowAt(p).depth+1.5*ragged);
 // Loose stones stand a little higher in a pool, and the sprite paints them gray.
 if(mask>0.&&n.z>.97&&paint.r-paint.b<.2){
  float level=p.z;
  for(int k=0;k<4;k++)level=min(level,lavaColumn(ivec2((p.xy+(k<2?vec2(7,0):vec2(0,7))*float(2*(k&1)-1))*.25)).r);
  mask*=1.-smoothstep(.6,1.2,p.z-level)*(1.-smoothstep(.1,.2,paint.r-paint.b));
 }
 return mask;
}
// Color of glowing rock, from cold through dull red and orange to yellow-white.
vec3 glowing(float heat){
 vec3 c=vec3(.34,.018,.006)*smoothstep(.04,.3,heat);
 c=mix(c,vec3(.86,.1,.01),smoothstep(.24,.5,heat));
 c=mix(c,vec3(1.,.36,.025),smoothstep(.46,.72,heat));
 c=mix(c,vec3(1.,.72,.17),smoothstep(.7,.93,heat));
 return mix(c,vec3(1.,.95,.62),smoothstep(.92,1.15,heat));
}
// Plates of crust: distance to the nearest crack, the way to it, and a number for the plate.
struct Plate{float edge;vec2 way;float kind;};
Plate plates(vec2 p,float size){
 vec2 q=p/size,i=floor(q),seed[9];
 float near=9.;
 int own=0;
 Plate plate;
 for(int k=0;k<9;k++){
  vec2 c=i+vec2(k%3,k/3)-1.;
  float a=basalt(c+3.7),b=basalt(c.yx+17.1);
  // Plates jostle, so cracks open on one side and close on the other.
  seed[k]=c+.5+.27*vec2(sin(6.28*a+lavaTime*(.1+.09*b)),sin(6.28*b+lavaTime*(.19-.09*a)))+.45*(vec2(b,a)-.5)-q;
  float d=dot(seed[k],seed[k]);
  if(d<near){near=d;own=k;plate.kind=fract(a*91.7+b*13.3);}
 }
 // A soft minimum rounds the corners, where three plates meet and grind.
 float sum=0.;
 vec2 way=vec2(0.);
 for(int k=0;k<9;k++){
  if(k==own)continue;
  vec2 to=normalize(seed[k]-seed[own]);
  float w=exp(-17.*dot(.5*(seed[k]+seed[own]),to));
  sum+=w;way+=w*to;
 }
 plate.edge=-log(sum)*size/17.;plate.way=way/sum;
 return plate;
}
// Where the current brings hotter lava. It lights the rock as it passes.
float surge(vec2 at){return slag((at-vec2(PACE*lavaTime,0.))*vec2(.045,.09)+7.);}
// The skin of the lava, seen with pixels this many map units wide. Real channel lava
// is a thick raft of crust between two chilled levees. It glows where it tears.
vec3 magma(vec3 p,vec3 n,float pixel){
 Flow flow=flowAt(p);
 vec2 at=flow.at-vec2(PACE*lavaTime,0.);
 float wall=1.-smoothstep(.3,.75,abs(n.z));
 // Only a real fall tears the crust, not the small step where two slopes meet.
 if(wall>0.){
  vec2 past=normalize(n.xy)*3.;
  wall*=smoothstep(5.,18.,lavaColumn(ivec2((p.xy-past)*.25)).r-lavaColumn(ivec2((p.xy+past)*.25)).r);
 }
 float pool=smoothstep(6.,13.,flow.depth);
 float squeeze=length(flow.du)/mix(1.,1.6,pool); // over 1 the crust piles up, under 1 it tears
 float pile=smoothstep(1.02,1.4,squeeze)*(1.-wall),tear=max(.8*wall,smoothstep(.98,.7,squeeze));
 float fresh=exp(-flow.age/260.),hot=surge(flow.at);
 float melt=.63+.31*fresh+.36*(hot-.5)+.07*wall;
 vec3 rough=slope(at*.31),grain=slope(at*1.3+3.);
 // Keep each bend gentler than its length, or the plates would fold into rings.
 vec2 bent=at+11.*(vec2(slag(at*.045+30.),slag(at.yx*.045+70.))-.5)+1.9*(vec2(rough.x,slag(at.yx*.33+9.))-.5)+.45*(vec2(grain.x,slag(at.yx*1.2))-.5);
 // Rafts as wide as the channel, and the shards they crack into.
 Plate raft=plates(bent*vec2(.8,1.),26.),shard=plates(bent*vec2(.75,1.)+40.,8.5);
 float gape=slag(at*.08+lavaTime*.03),split=clamp(.25+tear+.9*(slag(at*.055+60.)-.5)+.45*(1.-pool)-.5*pile,0.,1.);
 float w1=(mix(.35,.1,pool)+2.6*gape*gape*gape)*(1.+tear)*(1.-.7*pile);
 // Some cracks have healed, so plates join into larger rafts of every shape.
 float heal=smoothstep(.52,.34,slag(at*.05+130.))*(1.-tear);
 w1-=1.3*heal;
 float w2=mix(-1.6,mix(.5,.32,pool)*(1.+1.5*tear),split);
 float soft=.3+.7*pixel;
 float rift=(1.-smoothstep(w1-.2,w1+soft,raft.edge))*smoothstep(-.7,.1,w1),crack=1.-smoothstep(w2-.2,w2+soft,shard.edge);
 float open=max(rift,crack*smoothstep(-1.,.2,w2));
 // Rock near a crack still glows, dull red within a step.
 float ember=max(.8*(1.-.8*heal)*exp(-max(0.,raft.edge-w1)/.9),.7*split*exp(-max(0.,shard.edge-w2)/.55));
 // Ropes: the skin wrinkles into arcs, held back at the banks. Bends press it into folds.
 float lag=at.x+4.5*exp(-.35*max(0.,flow.depth))+1.7*rough.x+7.*slag(at*vec2(.11,.16)+50.);
 float r1=lag*1.7,r2=lag*.62+1.;
 float ropy=clamp(2.6*(slag(at*.1+20.)-.42),0.,1.)*(1.-.8*pool)*(1.-smoothstep(.5,1.4,pixel))*(1.-wall);
 float rope=1.-abs(sin(r1)),fold=1.-abs(sin(r2));
 // How thick the lid is. Young skin is a film that the melt shines through.
 float lid=clamp(1.15-.62*fresh*(1.-.7*pool)-.5*(hot-.5)-.3*wall,.3,1.);
 float skin=.3*(1.-lid)+.3*ember*melt+.16*ropy*rope*rope*(1.3-lid)+.34*pile*fold*fold*fold*smoothstep(.3,.75,slag(at*vec2(.2,.13)+90.));
 float strand=slag(vec2(at.x*.09,at.y*1.5));
 skin+=wall*.34*smoothstep(.4,.8,strand);
 // A narrow crack has cooled. A wide one bares the yellow melt.
 float bare=mix(melt-.2*exp(-1.6*max(0.,max(w1*rift,w2*crack))),melt+.32*(strand-.55),wall)+.16*(rough.x-.5);
 float heat=mix(skin+.1*(grain.x-.5)*(1.4-lid),bare,open);
 // Levees: crust that has stopped, and the bright seam where the raft shears past it.
 float shear=flow.depth-.5-.9*rough.x-.4*grain.x;
 vec3 still=slope(flow.at*.7);
 float levee=1.-smoothstep(-.25,.25,shear);
 heat=mix(max(heat,(melt-.02)*exp(-abs(shear)/(.35+.5*pixel))),.12+.3*still.x*still.x+.2*exp(shear/.5),levee);
 // Light of the sky on slabs that tilt, fold and stand proud of the cracks.
 vec2 tilt=.42*vec2(sin(raft.kind*40.+lavaTime*.31),sin(raft.kind*90.+lavaTime*.23))+(vec2(shard.kind,fract(shard.kind*5.7))-.5)*mix(.35,1.,split);
 tilt-=raft.way*1.3*exp(-raft.edge/1.2)+shard.way*split*exp(-shard.edge/.8);
 tilt.x-=ropy*.8*sign(sin(r1))*cos(r1)+pile*1.2*sign(sin(r2))*cos(r2);
 tilt+=.16*grain.yz+.3*rough.yz;
 tilt=mix(tilt,1.2*still.yz,levee);
 vec3 rise=vec3(flow.du*tilt.x+flow.dv*tilt.y,-DROP*tilt.x);
 vec3 N=normalize(n-.8*(rise-n*dot(rise,n)));
 vec3 crust=vec3(.115,.104,.108)*(.8+.4*grain.x)*(.12+1.35*max(0.,dot(N,vec3(-.64,.07,.765))));
 crust+=vec3(.26,.26,.3)*pow(max(0.,dot(N,vec3(-.02,.47,.88))),22.);
 return crust*(1.-smoothstep(.25,.6,heat))+glowing(heat);
}
// No street lamps here. Slots 0..3 hold the nearest hot triangle in each
// 48-unit height band, 4..7 the four columns above.
vec4 lavaSource(ivec2 cell,int band){
 vec4 l=texelFetch(street,ivec2(cell.x*8+band,cell.y),0)*255.;
 return vec4(vec2(cell)*8.+4.+(l.xy-128.)*.5,l.z,l.w);
}
// Hot patches pass by and light the bank in turn.
float lavaPower(vec3 p){
 ivec2 q=clamp(ivec2(p.xy*.25),ivec2(0),ivec2(799));
 return (.25+1.05*surge(sheet(q)-vec2(DROP*p.z,0.)))*(.75+.5*exp(-lavaColumn(q).b/32.));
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
   float power=weight.x*weight.y*lavaPower(source.xyz)*min(1.4,130./(40.+dist*dist))*(1.-smoothstep(16.,38.,dist))*(.22+.78*max(0.,dot(n,v)/max(.01,dist)));
   if(lavaRays){
    for(float t=3.;t<dist-3.;t+=2.){
     vec3 at=mix(p+n*1.7,p+v,t/dist);
     if(lavaColumn(ivec2(at.xy*.25)).r>at.z+1.){power=0.;break;}
    }
   }
   light+=vec3(1.,.25,.03)*power;
  }
 }
 if(nearFlow&&lavaRays){
  vec3 ray=reflect(-eye,n);
  for(float t=3.;t<48.;t+=2.){
   vec3 at=p+n*2.+ray*t;
   vec2 h=lavaColumn(ivec2(at.xy*.25)).rg;
   if(h.x<at.z)continue;
   if(h.y>0.&&abs(h.y-at.z)<4.)light+=.19*magma(at,vec3(0,0,1),1.5)*(1.-t/48.);
   break;
  }
 }
 return light;
}`;

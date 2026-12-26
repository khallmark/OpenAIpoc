// Rasterize each rebuilt top into the same height field used by the map and shadows.
// Each 8-unit street cell lists every lamp in reach, nearest first, so pools of
// light add up instead of cutting off where the nearest lamp changes.
const lampSlots=8;
// `solids` fills each building from its lowest surface to its top, so that it
// stops the light of an explosion. Occupancy only has the surfaces themselves.
const occupancy=new Uint8Array(400*400*24),solids=new Uint8Array(400*400*24),lights=new Uint8Array(400*(sites?600:400)*4*lampSlots);
const rooftops=[];
// Inject the luminous facade samples into a coarser RGB irradiance volume.
const radiance=new Uint8Array(200*200*12*4);
function inject(x,y,z,r,g,b){
 if(x<0||y<0||z<0||x>=3200||y>=3200||z>=192)return;
 const p=((z>>4)*40000+(y>>4)*200+(x>>4))*4;
 radiance[p]=Math.max(radiance[p],r);radiance[p+1]=Math.max(radiance[p+1],g);radiance[p+2]=Math.max(radiance[p+2],b);
}
for(const item of instances){
 const v=worldVertices(item);
 // Separate lamp placements from vegetation.js: five pole faces and six head faces.
 const lamp=!sites && v.length===528 && item.shape.low===2 && Math.abs(item.shape.high-15.6)<=.01;
 // A pole is far thinner than an 8-unit cell, so it must not block the open sky.
 rasterize(v,!lamp);
 if(item.high-item.low>=12&&item.radius>=8)fill(v,item);
 if(sites){
  // Lava and crystals color the rock around them.
  const raw=item.shape.vertices;
  for(let i=0;i<v.length;i+=24)if(raw[i+7]===3 || raw[i+7]===4){
   const u=Math.floor((raw[i+4]+raw[i+12]+raw[i+20])/3),w=Math.floor((raw[i+5]+raw[i+13]+raw[i+21])/3);
   const c=surface[u+w*atlasWidth]>>12,r=(c>>8)*17,g=((c>>4)&15)*17,b=(c&15)*17,at=[0,1,2].map(j=>(v[i+j]+v[i+8+j]+v[i+16+j])/3);
   if(raw[i+7]===4)inject(...at,r*.6,g*.6,b*.6);
   else if(r-b>110){
    const [x,y,z]=at;
    inject(x,y,z+4,255,100,24);
    // Keep separate sources above and below a cliff. See CityLightMap.
    for(let j=Math.max(0,(y>>3)-5);j<=Math.min(399,(y>>3)+5);j++)for(let k=Math.max(0,(x>>3)-5);k<=Math.min(399,(x>>3)+5);k++){
     const dx=x-8*k-4,dy=y-8*j-4,score=255-Math.round(5*Math.hypot(dx,dy));
     const slot=4*((400*j+k)*lampSlots+Math.floor(z/48));
     if(score>lights[slot+3])lights.set([128+Math.round(dx*2),128+Math.round(dy*2),Math.round(z),score],slot);
    }
   }
  }
 }else if(sharedShapes && item.high>21){
  const raw=item.shape.vertices;
  for(let i=0;i<v.length;i+=24){
   if(Math.max(v[i+2],v[i+10],v[i+18])-Math.min(v[i+2],v[i+10],v[i+18])<1)continue;
   const u=Math.floor((raw[i+4]+raw[i+12]+raw[i+20])/3),w=Math.floor((raw[i+5]+raw[i+13]+raw[i+21])/3);
   const c=surface[u+w*atlasWidth],day=c>>12;
   const warm=(c&4095)>=0xed0 && ((c>>4)&15)>=13 && (c&15)<11 && (day>>8)<13;
   if(!warm && (day&15)-(day>>8)<6)continue;
   const p=(v[i]+v[i+8]+v[i+16])/3,q=(v[i+1]+v[i+9]+v[i+17])/3,h=(v[i+2]+v[i+10]+v[i+18])/3;
   if(h>21)inject(p,q,h,warm?255:62,warm?145:109,warm?64:191);
  }
 }
 if(!lamp)continue;
 const x=(v[432]+v[448])/2,y=(v[433]+v[449])/2,z=item.z+15;
 inject(x,y,z-8,200,120,50);
 for(let j=Math.max(0,(y>>3)-5);j<=Math.min(399,(y>>3)+5);j++)for(let i=Math.max(0,(x>>3)-5);i<=Math.min(399,(x>>3)+5);i++){
  const p=(j*400+i)*4*lampSlots,end=p+4*lampSlots,dx=x-8*i-4,dy=y-8*j-4,d=Math.hypot(dx,dy);
  // 35 units of light plus the distance from a cell's center to its corner.
  if(d>=41)continue;
  let slot=p;
  while(slot<end && lights[slot+3]>=255-d*5)slot+=4;
  if(slot===end)continue;
  lights.copyWithin(slot+4,slot,end-4);
  lights.set([128+dx*2,128+dy*2,z,255-d*5],slot);
 }
}
// On the alien map the last four lamp slots are 4 by 4 columns: the highest rock,
// the height of the lava (only the game uses it), its age and its bank. The rows
// below the map hold the sheet that its crust slides on, see lavaColumn in lava.js.
if(sites){
 const column=(x,y)=>4*((400*(y>>1)+(x>>1))*lampSlots+4+(x&1)+2*(y&1));
 for(let y=0;y<800;y++)for(let x=0;x<800;x++){
  let top=0;
  for(let j=0;j<4;j++)for(let i=0;i<4;i++)top=Math.max(top,height[(4*y+j)*3200+4*x+i]);
  lights[column(x,y)]=top;
 }
 const byte=p=>parseInt(flow.slice(p,p+2),16);
 for(let p=0;p<flow.length;p+=772)for(let i=0;i<64;i++){
  const x=8*byte(p)+(i&7),y=8*byte(p+2)+(i>>3),from=p+4+12*i,at=column(x,y);
  lights[at+3]=byte(from);lights[at+2]=byte(from+2);
  for(let j=0;j<4;j++)lights[4*(3200*(400+(y>>2))+800*(y&3)+x)+j]=byte(from+4+2*j);
 }
}
// Diffuse across six neighbors, attenuating transmission through occupied cells.
for(let z=0;z<12;z++)for(let y=0;y<200;y++)for(let x=0;x<200;x++){
 const p=2*(x+400*y+160000*z);
 radiance[4*(x+y*200+z*40000)+3]=occupancy[p]||occupancy[p+160000];
}
const spread=radiance.slice();
for(let step=0;step<4;step++){
 const src=step%2?spread:radiance,dst=step%2?radiance:spread;
 for(let z=1;z<11;z++)for(let y=1;y<199;y++)for(let x=1;x<199;x++){
  const i=4*(x+y*200+z*40000),weight=src[i+3]?.115:.156;
  for(let k=i;k<i+3;k++)dst[k]=Math.max(src[k],weight*(src[k-4]+src[k+4]+src[k-800]+src[k+800]+src[k-160000]+src[k+160000]));
 }
}
// Trees and poles cover too little of a cell to count.
function fill(v,item){
 const x0=Math.max(0,Math.floor((item.x-item.radius)/8)-1),y0=Math.max(0,Math.floor((item.y-item.radius)/8)-1);
 const w=Math.min(400,Math.ceil((item.x+item.radius)/8)+1)-x0,d=Math.min(400,Math.ceil((item.y+item.radius)/8)+1)-y0;
 if(w<=0||d<=0)return;
 // Per cell: samples hit by a surface that faces up, the lowest and highest surface, and whether the lowest faces up.
 const hits=new Uint8Array(w*d*16),low=new Float32Array(w*d).fill(1e9),high=new Float32Array(w*d),up=new Uint8Array(w*d);
 for(let i=0;i<v.length;i+=24){
  const x=v[i],y=v[i+1],z=v[i+2],u=v[i+8]-x,s=v[i+9]-y,a=v[i+16]-x,b=v[i+17]-y,det=u*b-a*s;
  if(Math.abs(det)<1e-5)continue;
  // Four by four samples per cell.
  for(let k=Math.max(y0*4,Math.floor((y+Math.min(0,s,b))/2));k<Math.min((y0+d)*4,(y+Math.max(0,s,b))/2);k++)
   for(let j=Math.max(x0*4,Math.floor((x+Math.min(0,u,a))/2));j<Math.min((x0+w)*4,(x+Math.max(0,u,a))/2);j++){
    const px=2*j+1-x,py=2*k+1-y,r=(px*b-py*a)/det,t=(u*py-s*px)/det;
    if(r<0||t<0||r+t>1)continue;
    const c=((k>>2)-y0)*w+(j>>2)-x0,h=z+(v[i+10]-z)*r+(v[i+18]-z)*t;
    if(h<low[c]){low[c]=h;up[c]=+(det>0)}
    high[c]=Math.max(high[c],h);hits[c*16+(k&3)*4+(j&3)]=1;
   }
 }
 for(let c=0;c<w*d;c++){
  let n=0;for(let i=0;i<16;i++)n+=hits[c*16+i];
  if(n<8)continue;
  // Nothing closes the bottom of a building that stands on the ground.
  const p=(y0+(c/w|0))*400+x0+c%w,from=up[c]?item.low:low[c];
  for(let z=Math.max(0,Math.round(from/8));z<Math.min(24,Math.round(high[c]/8));z++)solids[z*160000+p]=255;
 }
}
function rasterize(v,solid){
let roof,score=0;
for(let i=0;i<v.length;i+=24){
 const x=v[i],y=v[i+1],z=v[i+2],u=v[i+8],w=v[i+9],a=v[i+16],b=v[i+17];
 const det=(u-x)*(b-y)-(a-x)*(w-y);if(Math.abs(det)<1e-5)continue;
 // Keep a point strictly inside a substantial, near-horizontal roof triangle.
 const h=(z+v[i+10]+v[i+18])/3,area=Math.abs(det);
 if(h>=26 && area>24 && Math.max(Math.abs(z-v[i+10]),Math.abs(z-v[i+18]))<3 && h+Math.sqrt(area)*.25>score){
  roof=[(x+u+a)/3,(y+w+b)/3,h];score=h+Math.sqrt(area)*.25;
 }
 for(let j=Math.floor(Math.min(y,w,b));j<Math.max(y,w,b);j++)for(let k=Math.floor(Math.min(x,u,a));k<Math.max(x,u,a);k++){
  const r=((k+.5-x)*(b-y)-(j+.5-y)*(a-x))/det,t=((u-x)*(j+.5-y)-(w-y)*(k+.5-x))/det;
  if(r>=0&&t>=0&&r+t<=1){
   const p=j*3200+k,h=Math.round(z+(v[i+10]-z)*r+(v[i+18]-z)*t);
   height[p]=Math.max(height[p],h);
   if(solid)occupancy[(h>>3)*160000+(j>>3)*400+(k>>3)]=255;
  }
 }
}
if(roof)rooftops.push(roof);
}
// Sweep the skyline toward the lower-right, storing the local shadow ceiling.
function skyline(height){
const shade=new Uint8Array(height.length);
for(let x=1;x<3200;x++)for(let k=x;k<height.length;k+=3200){
 const prev=k-1+((x&1)?3200:0);
 if(prev<height.length)shade[k]=Math.max(height[prev]-1,shade[prev]-1,0);
}
return shade;
}
// Only the offline model needs the skyline before lighting is switched off.
const shade=sharedShapes?null:skyline(height);

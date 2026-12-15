// Alpha keeps the unmodified projection available for comparison.
const atlasWidth=32*80, atlasHeight=3072;
function paint(swatches=colors){
 const pixels=new Uint32Array(atlasWidth*atlasHeight), palette=new Uint32Array(256);
 for(let i=1;i<256;i++)palette[i]=swatches[3*i]|swatches[3*i+1]<<8|swatches[3*i+2]<<16;
 const n=65*49, near=new Int16Array(n), queue=new Int16Array(n);
 // Multi-tile roofs often split a continuous painted edge across two floors. Only borrow
 // a layer if every instance of the module has the same neighbor there.
 const layers=[new Int16Array(count).fill(-1),new Int16Array(count).fill(-1)];
 for(let p=10000;p<layout.length;p++){
  const t=layout[p];if(!t||props[3*t]||!props[3*t+2])continue;
  for(let j=0;j<2;j++){
   const other=layout[p+(j?10000:-10000)]||0;
   const donor=props[3*other]||!props[3*other+2]?0:other;
   if(layers[j][t]===-1)layers[j][t]=donor;
   else if(layers[j][t]!==donor)layers[j][t]=0;
  }
 }
 for(const id of ids){
  const tile=art.subarray(id*n,(id+1)*n), base=(id%32)*80+Math.floor(id/32)*64*atlasWidth;
  let end=0;near.fill(-1);
  for(let i=0;i<n;i++)if(tile[i]){near[i]=i;queue[end++]=i}
  if(!end)throw Error(`Tile ${id} has no paint`);
  function spread(from,to){if(near[to]===-1){near[to]=near[from];queue[end++]=to}}
  for(let i=0;i<end;i++){
   const p=queue[i];if(p%65)spread(p,p-1);if(p%65<64)spread(p,p+1);spread(p,p-65);spread(p,p+65);
  }
  for(let row=0;row<64;row++)for(let col=0;col<80;col++){
   const u=clamp(col-8,0,64),v=clamp(row-8,0,48),p=v*65+u;
   let index=tile[p];
   if(!index&&v<=32&&layers[1][id]>0)index=art[layers[1][id]*n+p+16*65];
   if(!index&&v>=16&&layers[0][id]>0)index=art[layers[0][id]*n+p-16*65];
   if(!index){
    // Extend patterned regions by folding back into the sprite, not stretching a single edge pixel.
    const j=near[p], x=j%65, y=(j/65)|0;
    for(let k=1;k>=.25;k*=.5){
     const a=Math.round(x+(x-u)*k),b=Math.round(y+(y-v)*k);
     if(a>=0&&a<=64&&b>=0&&b<=48&&tile[b*65+a]){index=tile[b*65+a];break}
    }
    if(!index)index=tile[j];
   }
   pixels[base+row*atlasWidth+col]=palette[index]|(tile[p]?0xff000000:0);
  }
 }
 for(const {image,slot} of roofs){
  for(let x=0;x<256;x++){
   let last=0;
   for(let y=0;y<256&&!last;y++)last=image[x+y*256];
   for(let y=0;y<256;y++){
    last=image[x+y*256]||last;
    pixels[(1920+y)*atlasWidth+slot*256+x]=palette[last];
   }
  }
 }
 for(const {image,x,y,w} of sheets)for(let i=0;i<image.length;i++)pixels[(y+Math.floor(i/w))*atlasWidth+x+i%w]=palette[image[i]];
 pixels.set(palette,(atlasHeight-1)*atlasWidth);
 return new Uint8Array(pixels.buffer);
}

const occupied=(id,p)=>bits[id*2048+(p>>3)]&(1<<(p&7));
const dim=[32,32,16], stride=[1,32,1024], offset=[1,100,10000];
// One rectangle per contiguous exposed patch. Reuse interior slices across all placements,
// but compute a boundary against its actual neighbor so roads and ledges remain open.
const cache=new Map();
function patches(id,dir,neighbor){
 const key=(id*5+dir)*1024+neighbor+1;
 if(cache.has(key))return cache.get(key);
 const out=[], axis=dir>>1,positive=dir%2===0, step=positive?1:-1;
 const s=stride[axis], end=positive?dim[axis]-1:0;
 const du=axis===0?32:1, dv=axis===2?32:1024, h=axis===2?32:16;
 const cells=new Uint8Array(h*32);
 for(let plane=0;plane<dim[axis];plane++){
  if((plane===end)!==(neighbor>=0))continue;
  const next=neighbor>=0?neighbor:id;
  const jump=s*step*(neighbor>=0?1-dim[axis]:1);
  for(let v=0,p=0;v<h;v++)for(let u=0;u<32;u++,p++){
   const at=s*plane+u*du+v*dv;
   cells[p]=occupied(id,at)&&!occupied(next,at+jump)?1:0;
  }
  for(let i=0;i<cells.length;i++)if(cells[i]){
   let x=i%32,y=i>>5,w=1,l=1;
   while(x+w<32&&cells[i+w])w++;
   loop:while(y+l<h){for(let j=0;j<w;j++)if(!cells[i+l*32+j])break loop;l++}
   for(let j=0;j<l;j++)cells.fill(0,i+j*32,i+j*32+w);
   out.push([plane+Number(positive),x,y,w,l]);
  }
 }
 cache.set(key,out);return out;
}
const footprints=new Uint8Array(10000);
lots.forEach(([x,X,y,Y],i)=>{for(let j=y;j<=Y;j++)footprints.fill(i+1,j*100+x,j*100+X+1)});
// Work one connected storey at a time. A courtyard can have four separate
// towers, and the centre of a roof need not coincide with the lot centre.
const partners=new Map(),seen=new Set(),scores=new Map();
const isPart=p=>layout[p]>133&&!props[3*layout[p]]&&props[3*layout[p]+2];
const debris=t=>t>=356&&t<=369;
function similarity(a,b,flip){
 const key=(a*1024+b)*4+flip;
 if(scores.has(key))return scores.get(key);
 let both=0,either=0;
 for(let z=2;z<16;z+=4)for(let y=2;y<32;y+=4)for(let x=2;x<32;x+=4){
  const l=occupied(a,x+32*y+1024*z),r=occupied(b,(flip&1?31-x:x)+32*(flip&2?31-y:y)+1024*z);
  if(l||r)either++;if(l&&r)both++;
 }
 const value=both/Math.max(1,either);scores.set(key,value);return value;
}
for(let seed=10000;seed<layout.length;seed++){
 const lot=footprints[seed%10000];if(!lot||seen.has(seed)||!isPart(seed))continue;
 const floor=[seed];seen.add(seed);
 let l=99,r=0,b=9900,f=0;
 for(const p of floor){
  const x=p%100,y=p%10000-x;l=Math.min(x,l);r=Math.max(x,r);b=Math.min(y,b);f=Math.max(y,f);
  for(const q of [p-1,p+1,p-100,p+100])if(!seen.has(q)&&footprints[q%10000]===lot&&isPart(q)){
   floor.push(q);seen.add(q);
  }
 }
 const group=new Set(floor);
 function reflect(p,flip){
  const x=p%100;return p+(flip&1?l+r-2*x:0)+(flip&2?b+f-2*(p%10000-x):0);
 }
 for(const flip of [3,1,2]){
  const fit=floor.map(p=>{const q=reflect(p,flip);return group.has(q)?similarity(layout[p],layout[q],flip):0});
  if(fit.reduce((a,v)=>a+v,0)<floor.length*.82)continue;
  floor.forEach((p,i)=>{
   const q=reflect(p,flip);if(fit[i]<.8||debris(layout[q]))return;
   for(let axis=0;axis<2;axis++){
    const key=p*2+axis,step=offset[axis];
    if(!(flip&(1<<axis))||partners.has(key)||group.has(p-step)||group.has(q+step))continue;
    partners.set(key,{q,turn:flip===3});
   }
  });
 }
}
function opposite(index,axis,d,u,v,w,h){
 const id=layout[index],step=offset[axis];
 const along=u+(w>>1),level=v+(h>>1);
 function find(t,j){
  const row=level*1024+j*stride[1-axis];
  for(let x=31;x>=0;x--)if(occupied(t,row+x*stride[axis]))return x+1;
  return 0;
 }
 const pair=partners.get(index*2+axis);
 if(pair){
  const t=layout[pair.q],plane=find(t,pair.turn?31-along:along);
  if(plane)return t+1024*(plane-1)+(pair.turn?32768:0);
 }
 let end=index;
 if(seen.has(index))while(seen.has(end+step)&&footprints[(end+step)%10000]===footprints[index%10000])end+=step;
 for(let i=end;i>=index;i-=step){
  if(i!==index&&debris(layout[i]))continue;
  const t=layout[i],plane=find(t,along);
  if(plane)return t+1024*(plane-1);
 }
 return id+1024*(31-d);
}
const chunks=[], height=new Uint8Array(3200*3200);
const roofs=[], replaced=new Set();
// Some round roofs are little more than disconnected strips of hit geometry. Infer a
// solid of revolution only if the upper sprite silhouette supports that symmetry.
function roof(x0,x1,y0,y1){
 const parts=[];
 for(let z=9;z>0;z--)for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++){
  const p=x+100*y+10000*z,t=layout[p];
  if(t&&!props[t*3]&&props[t*3+2])parts.push({x,y,z,t,p});
 }
 if(!parts.length||parts[0].z<4)return;
 const top=parts[0].z,upper=parts.filter(a=>a.z>=top-2);
 if(upper.length<9)return;
 let solids=0;
 for(const {t} of upper)for(let j=0;j<16384;j++)if(occupied(t,j))solids++;
 if(solids>upper.length*3200)return;
 const xMin=Math.min(...upper.map(a=>a.x)),yMin=Math.min(...upper.map(a=>a.y));
 const image=new Uint8Array(256*256),base=16*(top+1),slot=roofs.length;
 function stamp({x,y,z,t}){
  const left=96+32*(x-xMin-y+yMin),start=16*(top-z+x-xMin+y-yMin);
  for(let v=0;v<49;v++)for(let u=0;u<65;u++){
   const index=art[t*3185+v*65+u];
   if(index&&left+u>=0&&left+u<256&&start+v>=0&&start+v<256)image[(start+v)*256+left+u]=index;
  }
 }
 upper.reverse().forEach(stamp);
 const crest=new Int16Array(256).fill(256);
 for(let i=0;i<image.length;i++)if(image[i]&&crest[i%256]===256)crest[i%256]=i>>8;
 const left=crest.findIndex(v=>v<256),right=crest.findLastIndex(v=>v<256);
 const mid=Math.round((left+right+1)/2),radius=Math.floor((right-left-2)/Math.sqrt(8));
 if(radius<32||radius>64||slot>=10||Math.abs(mid-128)>16)return;
 let error=0;
 for(let i=1;i<radius;i++)error+=Math.abs(crest[mid-i]-crest[mid+i]);
 if(error/radius>5||crest[mid+radius]<crest[mid]+8)return;
 const cx=xMin*32+radius+(mid-128)/2,cy=yMin*32+radius-(mid-128)/2;
 const origin=base+radius,floor=base-64;
 const cluster=parts.filter(a=>a.z>=top-2||(Math.abs(a.x*32+16-cx)<=radius+16&&Math.abs(a.y*32+16-cy)<=radius+16));
 image.fill(0);cluster.reverse().forEach(stamp);
 // Fit an ellipsoid to the sprite's crest. Its apparent height includes the
 // foreshortened horizontal radius, so the actual apex sits below the crest.
 const rim=clamp(origin-(crest[left]+crest[right])/2,floor,origin-crest[mid]-radius*Math.SQRT1_2);
 const rise=Math.sqrt(Math.max(0,(origin-rim-crest[mid])**2-radius*radius/2));
 const shape=model();
 function skin(x,y,z){
  // Reflect the visible half across the diameter for the missing rear view.
  return [slot*256+mid+x-y,1920+origin-z+Math.abs(x+y)/2];
 }
 function point(i,j){
  const theta=i*Math.PI/48,phi=Math.max(0,j)*Math.PI/48;
  const r=radius*Math.cos(phi);
  return [r*Math.cos(theta),r*Math.sin(theta),j<0?floor:rim+rise*Math.sin(phi)];
 }
 for(let i=0;i<96;i++)for(let j=-1;j<24;j++){
  shape.quad(point(i,j),point(i+1,j),point(i+1,j+1),point(i,j+1),skin);
 }
 const dome={shape,x:cx,y:cy,z:0,k:0,radius};instances.push(dome);
 for(const a of cluster)if(a.z*16>=floor){replaced.add(a.p);modules.set(a.p,dome)}
 roofs.push({image,slot});
}
/*modules*/
function mesh(){
 const data=[];
 for(let y0=0;y0<100;y0+=5)for(let x0=0;x0<100;x0+=5){
  const start=data.length/8;
  for(let z=0;z<10;z++)for(let y=y0;y<y0+5;y++)for(let x=x0;x<x0+5;x++){
   const pos=z*10000+y*100+x,t=layout[pos];if(!t)continue;
   const neighbors=[x<99?layout[pos+1]:0,x?layout[pos-1]:0,y<99?layout[pos+100]:0,y?layout[pos-100]:0,layout[pos+10000]||0];
   for(let dir=0;dir<5;dir++){
    // Rebuilt outlines can expose ground or walls behind a solid collision box.
    const neighborPos=pos+[1,-1,100,-100,10000][dir];
    const near=neighbors[dir];
    const reveal=!replaced.has(pos)&&((near>=72&&near<=93)||narrowDecks.has(near)||architecture.has(neighborPos)||vegetation.has(neighborPos));
    for(const other of reveal?[-1,neighbors[dir],0]:[-1,neighbors[dir]])for(const [d,u,v,w,h] of patches(t,dir,other)){
     const rear=(dir&1)?opposite(pos,dir>>1,d,u,v,w,h):t;
     const layer=reveal&&other===0?32:replaced.has(pos)||reveal&&other!==-1?16:0;
     data.push(x,y,z+layer,dir+8*d,u+32*v,w+64*h,t,rear);
     if(dir===4&&!modules.has(pos))for(let j=0;j<h;j++){
      const k=(32*y+v+j)*3200+32*x+u;height.fill(z*16+d,k,k+w);
     }
    }
   }
  }
  chunks.push({x:x0*32+80,y:y0*32+80,start,n:data.length/8-start});
 }
 return new Uint16Array(data);
}
const rectangles=mesh();
// Rasterize each rebuilt top into the same height field used by the map and shadows.
for(let i=0;i<detailData.length;i+=24){
 const v=detailData,x=v[i],y=v[i+1],z=v[i+2],u=v[i+8],w=v[i+9],a=v[i+16],b=v[i+17];
 const det=(u-x)*(b-y)-(a-x)*(w-y);if(Math.abs(det)<1e-5)continue;
 for(let j=Math.floor(Math.min(y,w,b));j<Math.max(y,w,b);j++)for(let k=Math.floor(Math.min(x,u,a));k<Math.max(x,u,a);k++){
  const r=((k+.5-x)*(b-y)-(j+.5-y)*(a-x))/det,t=((u-x)*(j+.5-y)-(w-y)*(k+.5-x))/det;
  if(r>=0&&t>=0&&r+t<=1){const p=j*3200+k;height[p]=Math.max(height[p],Math.round(z+(v[i+10]-z)*r+(v[i+18]-z)*t))}
 }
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
const shade=skyline(height);
// Build the comparison shadow map only if the user asks for a reference mode.
// No rebuilt roof should cast its silhouette on the original hit boxes.
function referenceShadows(){
 const raw=new Uint8Array(height.length);
 for(let i=0;i<rectangles.length;i+=8){
  const x=rectangles[i],y=rectangles[i+1],z=rectangles[i+2],dir=rectangles[i+3];
  if(z>=32||(dir&7)!==4)continue;
  const uv=rectangles[i+4],wh=rectangles[i+5];
  for(let j=0;j<(wh>>6);j++){
   const k=(32*y+(uv>>5)+j)*3200+32*x+uv%32;raw.fill((z%16)*16+(dir>>3),k,k+wh%64);
  }
 }
 return skyline(raw);
}
// WebGL renderer
// Project along the skyline sweep's sun direction onto z=0. Leave room at
// the edges for shadows from the highest (160 unit) buildings.
const sunlight=`
uniform bool casting;
const vec3 toSun=vec3(-1.,.5,1.);
vec3 lightSpace(vec3 point){
 vec2 ground=point.xy-point.z*toSun.xy;
 return vec3((ground+vec2(8.,88.))/3376.,(168.-point.z)/192.);
}`;
const vs=`#version 300 es
${sunlight}
layout(location=0) in vec4 cell;
layout(location=1) in vec4 rect;
uniform vec3 center;
uniform vec2 scale;
uniform vec4 angle;
uniform int style;
uniform bool detail;
out vec3 world;
out vec2 uv;
flat out vec3 tile;
vec4 project(vec3 point){
 if(casting)return vec4(lightSpace(point)*2.-1.,1.);
 vec3 p=point-center;
 float depth=dot(p.xy,angle.xy);
 return vec4(vec2(dot(p.xy,vec2(angle.y,-angle.x)),p.z*angle.w-depth*angle.z)*scale,
             -(depth*angle.w+p.z*angle.z)/5000.,1.);
}
void main(){
 if(detail){
  world=cell.xyz;uv=rect.xy;tile=vec3(cell.w,-2.,rect.z);
  gl_Position=project(world);return;
 }
 int dir=int(cell.w)&7;
 vec2 q=vec2(gl_VertexID&1,(gl_VertexID>>1)&1);
 vec2 xy=vec2(mod(rect.x,32.),floor(rect.x/32.))+vec2(mod(rect.y,64.),floor(rect.y/64.))*q;
 float d=floor(cell.w/8.);
 vec3 local=dir<2?vec3(d,xy):dir<4?vec3(xy.x,d,xy.y):vec3(xy,d);
 if((cell.z>=32.&&style!=0)||(cell.z>=16.&&cell.z<32.&&style==0)){
  gl_Position=vec4(2.,2.,2.,1.);return;
 }
 world=vec3(cell.xy,mod(cell.z,16.))*vec3(32.,32.,16.)+local;
 gl_Position=project(world);
 float plane=style==0?1.+mod(floor(rect.w/1024.),32.):32.-d;
 if(style==0 && rect.w>=32768.)local.xy=32.-local.xy;
 if(dir==1)local.x=plane;
 if(dir==3)local.y=plane;
 uv=vec2(32.+local.x-local.y,16.+(local.x+local.y)*.5-local.z);
 tile=vec3(rect.z,mod(rect.w,1024.),float(dir));
}`;
const fs=`#version 300 es
precision highp float;
precision highp int;
${sunlight}
uniform highp sampler2DShadow sunDepth;
uniform vec4 angle;
uniform bool lighting,dusk;
in vec3 world;
in vec2 uv;
flat in vec3 tile;
uniform int style;
uniform bool upscale,unpainted;
uniform sampler2D atlas,shadows;
out vec4 color;
vec2 lookup(float id){return vec2(mod(id,32.)*80.,floor(id/32.)*64.)+8.+clamp(uv,vec2(0.),vec2(64.,48.));}
// Reconstruct between texel centers in sprite space. Favor the diagonal whose
// endpoints agree, falling back to bilinear on flat areas or ambiguous dithering.
vec3 reconstruct(vec2 coord){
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
 return taps*weights/dot(weights,vec4(1.));
}
vec4 surfaceSample(vec2 coord,vec2 size){
 // The solid strips on custom meshes use a single palette entry, never its neighbors.
 if(tile.y==-2.&&tile.z==1.)return texelFetch(atlas,ivec2(coord),0);
 // Curved glass blends along the palette row, never into neighboring sprites.
 if(coord.y>size.y-1.)return textureLod(atlas,coord/size,0.);
 vec2 dx=dFdx(coord),dy=dFdy(coord);
 // Straight street sprites cut through a dash at the tile boundary. Repeat
 // the interior run, keeping the unwrapped gradients for mip selection.
 if(tile.z==4.&&(tile.y==14.||tile.y==15.)){
  bool alongX=tile.y==14.;
  float s=mod(alongX?world.x:world.y,32.)-16.;
  coord-=vec2(alongX?8.:-8.,4.)*round(s/8.);
 }
 if(!upscale)return textureGrad(atlas,coord/size,dx/size,dy/size);
 float footprint=sqrt(max(dot(dx,dx),dot(dy,dy)));
 // Fade into the existing mip chain before a screen pixel covers a whole texel.
 if(footprint<=.4)return vec4(reconstruct(coord),texelFetch(atlas,ivec2(coord),0).a);
 vec4 filtered=textureLod(atlas,coord/size,log2(footprint)+.2);
 if(footprint<1.)filtered.rgb=mix(reconstruct(coord),filtered.rgb,smoothstep(.4,1.,footprint));
 return filtered;
}
vec3 lightSurface(vec3 paint){
 // The camera basis is left-handed. This order faces the viewer even on
 // two-sided panels, independently of the model's triangle winding.
 vec3 n=normalize(cross(dFdy(world),dFdx(world)));
 vec3 eye=normalize(vec3(angle.xy*angle.w,angle.z));
 vec3 sun=normalize(toSun);
 float visible=texture(sunDepth,lightSpace(world));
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
 float glass=smoothstep(.16,.44,paint.b-paint.r)*smoothstep(.25,.6,paint.b);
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
 return mix(rgb,paint,lamp);
}
void main(){
 if(casting)return;
 int dir=int(tile.z);
 float light=dir==4?1.:dir==0?.68:dir==1?.92:dir==2?.87:.74;
 float h=texture(shadows,world.xy/3200.).r*255.;
 float sun=1.-.26*smoothstep(1.,3.,h-world.z);
 vec3 clay=vec3(.78,.87,.96)*light*sun;
 vec3 rgb=clay;
 if(unpainted){
  vec3 normal=normalize(cross(dFdy(world),dFdx(world)));
  rgb=vec3(.78,.87,.96)*(.7+.32*dot(normal,normalize(vec3(-.7,.45,1.))));
 }else if(style==0){
  vec2 size=vec2(textureSize(atlas,0));
  vec2 coord=tile.y==-2.?uv:lookup(tile.y);
  vec4 sampleColor=surfaceSample(coord,size);
  if(lighting)rgb=lightSurface(sampleColor.rgb);
  else{
   rgb=sampleColor.rgb*(tile.y==-2.?tile.x:sun*(.56+.46*light));
   if(sampleColor.r>.88&&sampleColor.g>.88&&sampleColor.b<.74)rgb=sampleColor.rgb;
  }
 }else if(style==1){
  vec4 old=texelFetch(atlas,ivec2(lookup(tile.x)),0);
  if(old.a>.5)rgb=old.rgb;
 }
 color=vec4(rgb,1.);
}`;
const program=gl.createProgram();
for(const [kind,src] of [[gl.VERTEX_SHADER,vs],[gl.FRAGMENT_SHADER,fs]]){
 const shader=gl.createShader(kind);gl.shaderSource(shader,src);gl.compileShader(shader);
 if(!gl.getShaderParameter(shader,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(shader));
 gl.attachShader(program,shader);
}
gl.linkProgram(program);if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program));
gl.useProgram(program);gl.enable(gl.DEPTH_TEST);
gl.enable(gl.CULL_FACE);
function uploadMesh(){
 const vertices=new Uint16Array(rectangles.length*4),indices=new Uint32Array(rectangles.length/8*6);
 for(let i=0;i<rectangles.length/8;i++){
  const dir=rectangles[8*i+3]&7,base=i*4;
  const forward=dir===0||dir===3||dir===4;
  for(let j=0;j<32;j++)vertices[i*32+j]=rectangles[i*8+(j&7)];
  const a=forward?base+1:base+2,b=forward?base+2:base+1;
  indices.set([base,a,b,b,a,base+3],i*6);
 }
 gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,vertices,gl.STATIC_DRAW);
 gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,indices,gl.STATIC_DRAW);
}
uploadMesh();
for(let i=0;i<2;i++){
 gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,4,gl.UNSIGNED_SHORT,false,16,i*8);
}
const detailVAO=gl.createVertexArray();gl.bindVertexArray(detailVAO);
gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,detailData,gl.STATIC_DRAW);
for(let i=0;i<2;i++){
 gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,4,gl.FLOAT,false,32,i*16);
}
gl.bindVertexArray(null);
const uniform=name=>gl.getUniformLocation(program,name);
function upload(unit,name,w,h,bytes){
 gl.activeTexture(gl.TEXTURE0+unit);gl.bindTexture(gl.TEXTURE_2D,gl.createTexture());
 gl.texImage2D(gl.TEXTURE_2D,0,unit?gl.R8:gl.RGBA8,w,h,0,unit?gl.RED:gl.RGBA,gl.UNSIGNED_BYTE,bytes);
 gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,unit?gl.LINEAR:gl.NEAREST);
 gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,unit?gl.LINEAR:gl.LINEAR_MIPMAP_LINEAR);
 for(const axis of [gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,axis,gl.CLAMP_TO_EDGE);
 if(!unit){gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAX_LEVEL,3);gl.generateMipmap(gl.TEXTURE_2D)}
 gl.uniform1i(uniform(name),unit);
 return gl.getParameter(gl.TEXTURE_BINDING_2D);
}
const atlas=upload(0,'atlas',atlasWidth,atlasHeight,paint());upload(1,'shadows',3200,3200,shade);
let comparisonShade;
// Static scene: draw both sets of triangles from the sun just once. Unlike
// the height field, this leaves space for light to pass under raised spans.
function bakeSun(){
 const size=3376,depth=gl.createTexture(),frame=gl.createFramebuffer();
 gl.activeTexture(gl.TEXTURE2);gl.bindTexture(gl.TEXTURE_2D,depth);
 gl.texStorage2D(gl.TEXTURE_2D,1,gl.DEPTH_COMPONENT16,size,size);
 gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_COMPARE_MODE,gl.COMPARE_REF_TO_TEXTURE);
 gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);
 gl.bindFramebuffer(gl.FRAMEBUFFER,frame);
 gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,depth,0);
 gl.drawBuffers([gl.NONE]);gl.readBuffer(gl.NONE);
 if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw Error('Cannot create the sun shadow map.');
 gl.bindTexture(gl.TEXTURE_2D,null);gl.uniform1i(uniform('sunDepth'),2);
 gl.viewport(0,0,size,size);gl.clear(gl.DEPTH_BUFFER_BIT);
 gl.disable(gl.CULL_FACE);gl.enable(gl.POLYGON_OFFSET_FILL);gl.polygonOffset(1.25,6);
 gl.uniform1i(uniform('casting'),1);
 gl.drawElements(gl.TRIANGLES,rectangles.length/8*6,gl.UNSIGNED_INT,0);
 gl.bindVertexArray(detailVAO);gl.uniform1i(uniform('detail'),1);
 gl.drawArrays(gl.TRIANGLES,0,detailData.length/8);
 gl.bindVertexArray(null);gl.uniform1i(uniform('detail'),0);gl.uniform1i(uniform('casting'),0);
 gl.enable(gl.CULL_FACE);gl.disable(gl.POLYGON_OFFSET_FILL);
 gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.deleteFramebuffer(frame);
 gl.bindTexture(gl.TEXTURE_2D,depth);
}
bakeSun();

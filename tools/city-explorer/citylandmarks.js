function makeTower(rows){return authored('hospital',{view:composite(rows,3)})}
function house(tall){
 return authored(tall?'house-tall':'house',{view:stack(908,907),cap:stack(896)});
}
// Three bays in the source. A longer span moves the far projection right
// and the near projection down, keeping the painted ends on the walls.
function warehouse(rows){
 const n=rows[0].length/2,extra=n-3;
 const padded=rows.map(row=>row.flatMap((t,i)=>i%2?[t,...Array(n-2).fill(0)]:[t]));
 const sheet=composite(padded,n);
 const shape=authored('warehouse',{view:(u,v)=>u>64?sheet(u+32*extra,v):sheet(u,v+16*extra)});
 for(let i=1;i<shape.vertices.length;i+=8)shape.vertices[i]*=n/3;
 return shape;
}
function skylights(rows){return authored('skylights',{view:composite(rows,2)})}
function greenSpire(rows){return authored('green-spire',{view:stack(...rows.flat())})}
function goldSpire(rows){return authored('gold-spire',{view:composite(rows,2)})}
function glassSpire(rows){return authored('glass-spire-'+rows.length,{view:composite(rows,2)})}
function canopyView(){return composite([[634,633,632],[639,638,636]],3)}
function glassBase(){return authored('glass-base',{view:canopyView()})}
function glassPlinth(rows){return authored('glass-plinth',{view:composite(rows,2),canopy:canopyView()})}
function whiteHall(rows){return authored('white-hall-'+rows.length)}
function smallHangar(rows){return authored('small-hangar',{view:composite(rows,3)})}
function largeHangar(rows){return authored('large-hangar',{view:composite(rows,4)})}
function steppedHall(rows){return authored('stepped-hall',{view:composite(rows,3)})}
function terminal(rows){return authored('terminal',{view:composite(rows,4)})}
function broadcast(rows){
 const compact=rows[0].length===4;
 const view=composite(rows.map(row=>{
  const [a,b,c,d,e,f]=compact?[0,0,...row]:row;
  return [a,b,0,c,d,0,e,f,0];
 }),3);
 return authored(compact?'broadcast-short':'broadcast',{view});
}
function coolingStack(rows){
 return authored('cooling-stack',{view:composite(rows.map(([a,b])=>[a,0,b,0]),2)});
}
function twinPlant(rows){
 // CITY 684 repeats along the link. Compose one span for the texture even
 // when the map puts the two buildings farther apart.
 const length=rows[0].length/3,extra=16*(length-7);
 const view=composite(rows.map(row=>[0,1,2,3,length-3,length-2,length-1].flatMap(j=>
  [...row.slice(3*j,3*j+3),0,0,0,0])),7);
 // Unwrap each roof material into the unused margin. Keep the painted
 // pixels in place, looking through the stacks via the opposite wing.
 const {image,w}=sheets.at(-1);
 const sample=(u,v)=>image[v*w+u];
 for(let v=0;v<76;v++)for(let u=292;u<w;u++){
  const du=u-370;
  function wing(dv,min,max,patch){
   const front=sample(127+du,132+dv),back=sample(208-du,91-dv);
   return front>=min&&front<=max?front:back>=min&&back<=max?back:patch;
  }
  // Where neither wing is visible, repeat a contiguous patch of the same surface.
  image[v*w+u]=wing(v-30,176,181,sample(78+u%21,118+v%6));
  image[(76+v)*w+u]=wing(v-39,21,26,sample(145+u%24,80+v%11));
  image[(152+v)*w+u]=sample(246+u%24,122+v%12);
  image[(228+v)*w+u]=sample(217+u%18,121+v%12);
 }
 // Remove the pipe and its shadow from the gutters, preserving the cyan shading.
 for(const top of [90,124])for(let v=top;v<top+17;v++)for(let u=156;u<180;u++){
  const c=sample(u,v);
  if(!(c>=224&&c<=229||c>=21&&c<=27))image[v*w+u]=sample(217+u%18,121+v%12);
 }
 // Slide the wings apart. Only the connecting span and its projection grow.
 const shape=model();
 addLandmark(shape,authored('plant-front',{view}),0,extra);
 addLandmark(shape,authored('plant-back',{view}),0,-extra);
 const link=authored('plant-link',{
  wall:(u,v)=>view(u+(u>370?extra:-extra),v),
  roof:(u,v)=>u>370?view(u+extra,v-extra/2):view(u-extra,v+extra/2)
 });
 for(let i=1;i<link.vertices.length;i+=8)link.vertices[i]+=link.vertices[i]>0?extra:-extra;
 addLandmark(shape,link);
 return shape;
}
function starport(rows){
 const shape=model(),{frustum,quad}=shape;
 // Undo the half-pixel rise of the six front columns. The sign overlaps
 // the lintel in projection, so read the top floor separately.
 function front(u,h,sign){
  let c=0;
  for(let k=sign?6:0;k<=(sign?6:5);k++)for(let y=sign?0:1;y<=1;y++)for(let x=1;x<=6;x++){
   const a=128+u-32*(1+x-y),b=112+Math.floor(u/2)-h+16*(k-x-y);
   if(a>=0&&a<65&&b>=0&&b<49)c=art[rows[k][8*y+x]*3185+65*b+a]||c;
  }
  return c;
 }
 const crown=detailSheet(160,42,(x,y)=>{
  const c=front(x-77,98-y,false);
  // The floor above hides rubble along the crest. Extend the steel, not the debris.
  return y<6&&(c<66||c>75)?front(-39,83-y,false):c;
 });
 const doors=detailSheet(160,50,(x,y)=>front(x-77,56-y,false));
 const letters=detailSheet(42,14,(x,y)=>front(-12+38*Math.floor(x/14)+x%14,149-y,true));
 // Keep each panel below the bake's 64-sample limit. The projecting
 // keystone continues the same gold band but has a taller crown.
 function panel(wall,l,r,y,z,Z,v,V){
  quad([l,y,z],[r,y,z],[r,y,Z],[l,y,Z],[wall(l+80,v),wall(r+80,v),wall(r+80,V),wall(l+80,V)]);
 }
 extrusion(shape,-94,94,[[-31,0],[-31,64],[31,64],[31,0]],[27,25,147],27);
 panel(doors,-13,13,31.2,0,20,50,29);
 frustum(0,20,13,20,0,20,13,84,27,steelRoof);
 panel(doors,-13,13,33.1,20,48,29,0);
 panel(crown,-13,13,33.1,48,84,42,1);
 for(const s of [-1,1]){
  for(const x of [13,52]){
   const a=s*x,b=s*(x===13?52:76);
   panel(doors,a,b,32.1,0,48,50,0);
   panel(crown,a,b,32.1,48,79,42,9);
  }
  frustum(s*85,23,9.2,0,s*85,23,9.2,63,27,26);
  for(const z of [5,9,13,33,37,41,53,57,61])frustum(s*90,28,5,z,s*90,28,5,z+1,23);
  const x=s*112,top=rows[6][s<0?0:7]===507?112:80;
  frustum(x,-16,13,0,x,-16,13,64,[147,27,26,147]);
  frustum(x,-16,13,64,x,-16,13,top,[147,27,26,147],24);
  for(let k=0;k<4;k++){
   const p=(u,z)=>{const [a,b]=turnXY(u,-13.2,k);return [x+a,b-16,z]};
   quad(p(-5,top-26),p(5,top-26),p(11,top-2),p(-11,top-2),k%2?11:8);
  }
  frustum(x,-16,15,top-2,x,-16,16,top,147,25);
  for(const y of [-16,16])quad([s*94,y,66],[s*94,y,91],[s*120,y,71],[s*120,y,66],26);
 }
 extrusion(shape,-96,96,[[-32,63],[-32,79],[-28,81],[28,81],[32,79],[32,63]],[27,24,steelRoof,24,27],26);
 for(const s of [-1,1])frustum(65*s,0,14,81,75*s,0,3,95,25,23);
 capsule(shape,-42,42,15,[81,91,94],[27,24],steelRoof);
 capsule(shape,-51,51,19,[94,97],[27],steelRoof);
 for(const [i,x] of [-38,0,38].entries()){
  const point=(u,y,z)=>[x+u,y,97+z];
  for(const y of [-2,2])quad(point(-10,y,0),point(2,y,0),point(10,y,22),point(-10,y,22),71);
  quad(point(-10,2.1,4),point(4,2.1,4),point(4,2.1,18),point(-10,2.1,18),
   (a,b,h)=>letters(14*i+a-x+10,115-h));
  quad(point(-10,-2,22),point(10,-2,22),point(10,2,22),point(-10,2,22),68);
  for(const u of [-10,10])quad(point(u<0?u:2,-2,0),point(u<0?u:2,2,0),point(u,2,22),point(u,-2,22),74);
 }
 return shape;
}
function landmarkTile(t){
 ids.add(t);
 return (u,v)=>[8+80*(t%32)+u,8+64*(t>>5)+v];
}
function sunBeds(n,m,posts){
 const w=n*16,d=m*16,shape=authored(posts?'bed-long':'bed-short');
 // Anchor the copper lip at the front edge. Only the back wall moves.
 const v=shape.vertices;
 for(let i=0;i<v.length;i+=8){
  v[i]*=w/32;
  v[i+1]=v[i+1]===-96?-d:v[i+1]+d;
 }
 for(let x=32-w;x<w;x+=32)addLandmark(shape,authored('bed-divider'),x,d);
 addLandmark(shape,authored('bed-rails'),0,d,0,(w-1)/31);
 const dome=authored('bed-dome',{tile:landmarkTile(247)}),rib=authored('bed-rib');
 for(let x=16-w;x<w;x+=32)for(const y of [d-40,d-16])addLandmark(shape,dome,x,y);
 for(let y=-d+(posts?24:8);y<=d-56;y+=32){
  addLandmark(shape,authored('bed-roof'),0,y,0,(w-10)/22);
  for(let x=10-w;x<=w-11;x+=7.5)addLandmark(shape,rib,x,y);
 }
 if(posts)for(const x of [7-w,w-7])addLandmark(shape,authored('bed-post'),x,18-d);
 return shape;
}
function concourse(){return authored('concourse')}
// Assemble in model space before clad() projects the finishes, without
// adding a placement for each part or claiming any extra map cells.
function addLandmark(shape,part,x=0,y=0,z=0,scaleX=1){
 const v=part.vertices;
 for(let i=0;i<v.length;i+=8)
  shape.vertices.push(v[i]*scaleX+x,v[i+1]+y,v[i+2]+z,v[i+3],v[i+4],v[i+5],v[i+6],v[i+7]);
}
function works(rows){
 const shape=authored('works-crown'),extra=16*(rows.length-7);
 for(let z=0;z<extra;z+=16)addLandmark(shape,authored('works-floor'),0,0,98+z);
 addLandmark(shape,authored('works-base'));
 addLandmark(shape,authored('works-pipe'),0,0,extra);
 return shape;
}
function redBays(){return authored('red-bays')}
function terraces(){return authored('terraces')}
function senateBase(){
 const arcade=detailSheet(8,16,(x,y)=>art[780*3185+(10+y)*65+16+x]);
 const ribbon=detailSheet(7,14,(x,y)=>art[775*3185+(18+y)*65+34+x]);
 const glazing=detailSheet(7,10,(x,y)=>art[753*3185+(21+y)*65+38+x]);
 const shape=authored('senate',{arcade,ribbon,glazing});
 ringNoise(shape,48,-23,0,[[68,74],[70,76]]);
 ringNoise(shape,48,22,0,[[23,21],[24,22],[16,15],[17,16]]);
 return ringNoise(shape,24,22,0,[0,1,2,3,4].map(j=>Array(2).fill(9*Math.cos(j*Math.PI/10))));
}
function arboretum(rows){
 const padded=rows.map(row=>row.flatMap((t,i)=>i%3===2?[t,0]:[t]));
 return authored('arboretum',{view:composite(padded,4)});
}
function rotunda(rows){
 const extra=(rows.length-6)*16;
 // The base and door sill end at 3. Lift the crown and the entrance
 // together, keeping the same dome paint at every drum height.
 function lift(part){
  const v=part.vertices;
  for(let i=2;i<v.length;i+=8)if(v[i]>3)v[i]+=extra;
  return part;
 }
 const view=domePaint(rows);
 const shape=lift(ringNoise(authored('rotunda',{dome:(u,v)=>view(102+u,v)}),96,-15,11));
 ringNoise(shape,48,-15,11,[[48.1,48.1]]);
 for(let z=18;z<=18+extra;z+=16){
  addLandmark(shape,ringNoise(authored('rotunda-ceiling'),48,-15,11),0,0,z);
  if(z<18+extra)addLandmark(shape,ringNoise(authored('rotunda-belt'),48,-15,11),0,0,z);
 }
 addLandmark(shape,lift(ringNoise(authored('rotunda-entry'),16,-15,68)));
 return shape;
}
function spirePodium(rows){
 const shape=ringNoise(authored('podium'),48);
 for(let k=0;k<4;k++){
  // A missing glazed wing does not imply a missing diagonal fin.
  if(rows[0][[14,4,1,11][k]])addLandmark(shape,authored('podium-wing-'+k));
  const corner=[15,12,0,3][k],rise=rows[2][corner]?42:rows[1][corner]?30:0;
  if(rise)addLandmark(shape,authored(`podium-fin-${k}-${rise}`));
 }
 return shape;
}
// The recipes that these models replace built a ring as x+r*cos(a), y+r*sin(a). Where that
// is a whole or a half number, at every 30 and 90 degrees, its last bits were off, and a
// GLB holds floats. clad() and the bake round paint coordinates, so those bits widen a
// swatch or move a corner by a texel where a sheet lies in the first columns of the atlas.
// Compute these corners as before, ahead of clad(). `radii` lists the [rx, ry] of the
// rings; without it they are circles of any radius. Remove this with the first change
// that is meant to alter the baked scenes: the models themselves are exact.
function ringNoise(part,steps,x=0,y=0,radii){
 const v=part.vertices;
 // Where on the ring a corner lies, in steps, and the radii if it can be computed.
 // Nothing for a corner that is elsewhere, and no step for one at the centre.
 function place(i){
  const dx=v[i]-x,dy=v[i+1]-y;
  if(!dx&&!dy)return {};
  for(const [rx,ry] of radii??[[1,1]]){
   const t=Math.atan2(dy/ry,dx/rx)*steps/2/Math.PI,j=Math.round(t),whole=Math.abs(t-j)<1e-4;
   if(radii?Math.abs(Math.hypot(dx/rx,dy/ry)-1)>1e-5:!whole)continue;
   const at=((whole?j:t)+steps)%steps;
   if(radii)return {at,rx,ry,whole};
   // A circle gives its radius exactly at these corners, and no others can be exact.
   const r=4*j%steps?12*j%steps?0:2*Math.min(Math.abs(dx),Math.abs(dy)):Math.max(Math.abs(dx),Math.abs(dy));
   return {at,rx:r,ry:r,whole:r>0};
  }
 }
 for(let q=0;q<v.length;q+=48){
  // A face of a ring lies between two neighbouring steps, perhaps with the centre.
  const corners=[0,8,16,24,32,40].map(k=>place(q+k));
  if(corners.includes(undefined))continue;
  const span=shift=>{
   const at=corners.filter(c=>'at' in c).map(c=>(c.at+shift)%steps);
   return at.length&&Math.floor(Math.min(...at)+1e-4)+1>=Math.max(...at)-1e-4;
  };
  // The last face ends at a full turn, whose sine is not zero.
  const last=!span(0);
  if(last&&!span(1))continue;
  for(const [k,{at,rx,ry,whole}] of corners.entries()){
   if(!whole)continue;
   const a=(last&&!at?steps:at)*2*Math.PI/steps,to=[x+rx*Math.cos(a),y+ry*Math.sin(a)];
   for(const c of [0,1])if(Math.abs(to[c]-v[q+8*k+c])<1e-9)v[q+8*k+c]=to[c];
  }
 }
 return part;
}
function blueVault([[t]]){return authored(`blue-vault-${t}`)}
function landing([[t]]){
 const shape=authored(`landing-${t}`);
 return t===751?ringNoise(shape,24):shape;
}
// The shorter lanterns omit the pedestal and sometimes the white tip.
// The tall version repeats its two-storey light rather than stretching it.
function lantern(rows){
 return ringNoise(authored('lantern-'+rows.length+(rows.at(-1)[0]===884?'-tip':'')),24);
}
// Larger gardens are built in alternating one-tile strips. A violet strip
// carries the arch and buttresses, a green one carries a lower lantern.
function gardenStrip([[t]]){return authored('garden-'+t)}
function furnaceBank(rows){
 const depth=rows[0].length/3,end=16*depth;
 const shape=authored('furnace-spine'),hall=authored('furnace-hall',{tile:landmarkTile(672)});
 for(let i=1;i<shape.vertices.length;i+=8)shape.vertices[i]*=(end-12)/52;
 for(let j=0;j<depth;j++){
  if(rows[2][3*j+1]!==698&&rows[2][3*j+1]!==673)continue;
  const y=16+32*j-end;
  addLandmark(shape,hall,0,y);
  const stack=model();
  addLandmark(stack,authored(rows[3][3*j+1]===675?'furnace-stack-70':'furnace-stack-64'),0,y);
  addLandmark(shape,ringNoise(stack,32,0,y-8));
  if(j+3===depth)addLandmark(shape,authored('furnace-entry'),0,y);
  if(j+3<depth)addLandmark(shape,authored('furnace-pipe'),0,y);
 }
 return shape;
}
function terminalWing(rows){
 const half=rows[0].length*16,shape=model(),bay=authored('terminal-bay');
 addLandmark(shape,authored('terminal-wall'),0,0,0,half/96);
 for(let x=96-half;x<half-32;x+=128)addLandmark(shape,bay,x);
 return shape;
}
function watchtower(){return authored('watchtower')}
function approach(rows){
 return authored(rows.length===2?'approach-full':'approach',{left:landmarkTile(354),right:landmarkTile(355)});
}
// The two cross-links are suspended between adjacent works at different
// heights. Never fill the air between them with a solid foundation.
function crossLink([[t]]){return authored(`cross-link-${t}`)}
function plinth(rows){return authored('plinth-'+(rows[0][0]===590?590:rows.length))}
function roofSlats(){return authored('roof-slats-655')}
function plainBlock(){return authored('plain-block-357')}
function portWall([[t]]){return authored(`port-wall-${t===496?488:t}`)}
function portFin(){return authored('port-fin')}
function portDish([[t]]){return authored(`port-dish-${t}`)}
function portWedge([[t]]){
 const shape=model(),s=t===498?1:-1;
 shape.frustum(s*14,0,14,0,-s*8,0,5,12,27,steelRoof);return shape;
}

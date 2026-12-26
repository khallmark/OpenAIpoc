// The plants, lamps and lift shafts between the buildings. CITY 94–109 are the gardens
// and groves. Their lofts are collision proxies (even full cubes for dense woods).
const vegetation=new Set();
{
 const pixel=(t,u,v)=>u>=0&&u<65&&v>=0&&v<49?art[t*3185+v*65+u]:0;
 const uv=(t,u,v)=>[8+(t%32)*80+u,8+(t>>5)*64+v];
 const tile=t=>({tile:(u,v)=>uv(t,u,v)});
 function install(shape,p,replace=true){
  if(replace)vegetation.add(p);
  place(shape,p,0,+replace);
 }
 // The paint of city-plants.glb: the four park floors and the crowns, side by side.
 const width=160,image=new Uint8Array(width*240);
 sheet(image,width,240);
 const {x:ox,y:oy}=Object.assign(sheets.at(-1),{picture:'plants'});
 const plants={plants:(u,v)=>[ox+u,oy+v]};
 // The crowns of relatively unobstructed trees in the art: tile, centre, top, width and
 // height. The GLB counts on their order. The gardens have other trees than the groves.
 const crowns=[
  [100,31,6,6,14],[102,5,20,5,10],[101,6,16,5,11],[108,30,11,6,8],[106,13,24,3,5],[101,32,8,3,8],
  [102,35,27,5,9],[106,6,25,7,7],[103,38,31,9,8],[107,8,17,14,16],[104,41,0,8,21],
  [94,17,14,7,9],[94,21,28,7,10],[94,22,12,8,9],[94,29,28,8,9],[94,33,8,6,8],[94,41,10,7,9],
  [94,44,24,7,10],[94,49,18,9,12],[95,12,31,5,4],[95,14,11,8,13],[95,16,33,6,5],[95,20,20,9,17],
  [95,27,11,9,10],[95,36,11,7,8],[95,40,24,7,5],[95,45,26,6,4],[95,51,22,5,13],[95,56,15,6,14],
  [96,24,23,9,11],[96,48,28,9,7]
 ];
 crowns.forEach(([t,u,v,w,h],slot)=>{
  const x=90+slot%4*20,y=4+(slot>>2)*30;
  // No background, trunk or pond pixels on the far side of a crown.
  for(let j=-4;j<26;j++)for(let i=-10;i<10;i++){
   const c=pixel(t,u+clamp(i,-(w>>1),w>>1),v+clamp(j,0,h-1));
   image[(y+j)*width+x+i]=c===47||c===50||c===107||c>=109&&c<=111?c:110;
  }
 });
 // Keep the original art intact for Projection. Inpaint only this copy,
 // bridging the water and paths interrupted by trunks and the monument.
 for(let t=94;t<98;t++){
  const left=8,top=4+60*(t-94);
  const surface=c=>c>27&&c!==50&&c!==86&&c!==87&&(c<102||c>111)&&c!==145&&c!==147;
  for(let v=12;v<53;v++)for(let u=0;u<65;u++){
   let c=pixel(t,u,v);
   if(c!==108||t===97){
    for(let d=1;d<=10&&!surface(c);d++){
     c=pixel(t,u-d,v);
     if(!surface(c))c=pixel(t,u+d,v);
    }
    if(!surface(c))c=pixel(2,u,v-16)||43;
   }
   image[(top+v)*width+left+u]=c;
  }
 }
 // A tree that reaches into the storey above has a low form for under a road or a tube.
 function planting(t,covered){
  const name=`${t<98?'park':'grove'}-${t}`,trees=name+(covered?'-low':'-tall');
  const shape=authored(name,plants);
  if(parts.has(trees))shape.vertices.push(...authored(trees,plants).vertices);
  return shape;
 }

 // The derelict shaft. The clean one is in city-street.glb, and the Space Port's in
 // city-port.glb and city-terminal.glb. They share an L-shaped collision mask. Revolve the fluted
 // inner lining and extend the four lips to the pavement.
 function shaft(t){
  const shape=model(),{quad}=shape;
  let rim=0;
  while(occupied(t,16*32+rim))rim++;
  const radius=16-rim/2;
  const ring=(a,r,z)=>[r*Math.cos(a),r*Math.sin(a),z];
  const corner=(a,z)=>ring(a,16/Math.max(Math.abs(Math.cos(a)),Math.abs(Math.sin(a))),z);
  const lining=(x,y,z)=>uv(t,32+(x-y)*1.04,8+(16-z)*.77);
  const stone=(x,y,z)=>uv(t,32+x-y,32+Math.abs(x+y)/2-z);
  const lip=(x,y)=>uv(171,32+x-y,16+(x+y)/2);
  for(let i=0;i<32;i++){
   const a=i*Math.PI/16,b=(i+1)*Math.PI/16;
   quad(corner(a,0),corner(b,0),corner(b,16),corner(a,16),stone);
   quad(corner(a,16),corner(b,16),ring(b,radius,16),ring(a,radius,16),lip);
   quad(ring(a,radius,16),ring(b,radius,16),ring(b,radius-.5,15),ring(a,radius-.5,15),145);
   quad(ring(a,radius-.5,15),ring(b,radius-.5,15),ring(b,radius-1,0),ring(a,radius-1,0),lining);
   if(i%2===0)quad([0,0,.1],ring(a,radius-1,.1),ring(b,radius-1,.1),ring(b+Math.PI/16,radius-1,.1),87);
  }
  return shape;
 }
 function scaffold(){
  const shape=model(),{quad,frustum}=shape;
  const metal=[147,145,143,144];
  // The corner posts of 211 remain continuous across a stack. The crossing
  // braces meet halfway along each face, not in the centre of the volume.
  for(let k=0;k<4;k++){
   const at=(u,v,z)=>[...turnXY(u,v,k),z];
   const [x,y]=turnXY(11,11,k);
   frustum(x,y,.78,0,x,y,.78,16,metal,144);
   for(const edge of [-11,11])frustum(...turnXY(edge,11,k),.32,0,...turnXY(0,11,k),.32,16,metal);
   for(const v of [10.65,11.35])quad(at(-11,v,15.2),at(11,v,15.2),at(11,v,16),at(-11,v,16),145);
   quad(at(-11,10.65,16),at(11,10.65,16),at(11,11.35,16),at(-11,11.35,16),144);
  }
  return shape;
 }
 // The original collision volumes hid some or all of the ground below. These buildings
 // stand on pillars, taper or stop short of the edge of their tile, so it shows.
 const open=[
  [140,140],[149,157],[163,168],[231,239],[275,278],[284,287],[309,313],[333,339],[350,368],
  [389,397],[454,477],[481,516],[609,611],[628,634],[657,662],[677,693],[705,706],[717,718],
  [765,781],[817,834],[885,895],[904,908],[914,940]
 ];
 const floors=new Map();
 function floor(p){
  const ground=layout[p-10000];
  if(!floors.has(ground)){
   const shape=model();
   shape.quad([-16,-16,.04],[16,-16,.04],[16,16,.04],[-16,16,.04],(x,y)=>uv(ground,32+(x-y)*.97,16+(x+y)*.48));
   floors.set(ground,shape);
  }
  install(floors.get(ground),p,false);
 }
 const shapes=new Map();
 for(let p=0;p<layout.length;p++){
  const t=layout[p];
  // The street mesh replaces the road, but its lamp is a separate placement.
  if(t>=14&&t<=51&&pixel(t,t%2?6:56,13)===185){
   if(!shapes.has(t))shapes.set(t,authored(t%2?'lamp-odd':'lamp-even',tile(t)));
   install(shapes.get(t),p,false);continue;
  }
  if(p>=10000&&p<20000&&replaced.has(p)&&open.some(([a,b])=>t>=a&&t<=b)&&occupied(layout[p-10000],15*1024))floor(p);
  if(!t||replaced.has(p))continue;
  if(t===13||t===177||t===211){
   const apron=t===13&&aprons.has(apronLevel(p)),key=apron?'apron':t;
   if(!shapes.has(key))shapes.set(key,t===211?scaffold():apron?append(authored('port-shaft'),authored('port-shaft-sides',tile(t))):t===13?authored('shaft-13',tile(t)):shaft(t));
   if(t===211&&occupied(layout[p-10000],15*1024))floor(p);
   install(shapes.get(key),p);continue;
  }
  if(t<94||t>109)continue;
  const covered=!!layout[p+10000],key=`${t} ${covered}`;
  if(!shapes.has(key))shapes.set(key,planting(t,covered));
  install(shapes.get(key),p);
  if(t>97)floor(p);
 }
}

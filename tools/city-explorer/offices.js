function littleRoof([[t]]){
 const shape=model(),{front,back,walls}=facade(stack(t),32,32);
 if(t===160){
  shape.frustum(0,0,16,0,0,0,16,3,walls,front);
  for(let k=0;k<4;k++){
   const edge=(x,y,z)=>[...turnXY(x,y,k),z];
   shape.quad(edge(-16,-16,3),edge(16,-16,3),edge(15,-15,4),edge(-15,-15,4),107);
   shape.quad(edge(-15,-15,4),edge(15,-15,4),edge(14,-14,3),edge(-14,-14,3),108);
  }
 }else if(t===896){
  shape.frustum(0,0,15,0,0,0,15,5,walls);
  shape.frustum(0,0,16,5,0,0,16,6,walls);
  shape.frustum(0,0,16,6,0,0,0,10,front);
 }else{
  const half=t===144?[[0,16],[5,15.5],[9,14],[12,11.5],[14,8],[14,4],[16,4]]:
   t===145?[[0,12],[2,11],[3,9],[13,4],[16,4]]:[[0,16],[2,15],[9,8],[16,6]];
  pitched(shape,half.slice(1).reverse().map(([x,z])=>[-x,z]).concat(half),16,front,back);
 }
 return shape;
}
function cornerBays(){
 const shape=model(),{frustum}=shape,{walls,front}=facade(stack(900),32,32);
 frustum(0,0,16,0,0,0,16,4,walls,122);
 frustum(0,0,13,4,0,0,13,13,walls,121);
 for(let k=0;k<4;k++){
  const [x,y]=turnXY(10,10,k);
  const bay=(a,b,h)=>{
   const [u,v]=turnXY(a,b,(4-k)%4);return front(u,v,h);
  };
  frustum(x,y,5.7,4,x,y,5.7,10,bay);
  frustum(x,y,5.7,10,x,y,4.7,13,bay);
  frustum(x,y,4.7,13,x,y,3,14.5,bay,121);
 }
 return shape;
}
function octagon(){
 const shape=model(),{quad}=shape,{walls,front}=facade(stack(899),32,32);
 for(let k=0;k<4;k++){
  const p=(x,y,z)=>[...turnXY(x,y,k),z];
  for(const [a,b] of [[[-9,-16],[9,-16]],[[9,-16],[16,-9]]]){
   quad(p(...a,0),p(...b,0),p(...b,16),p(...a,16),walls[k]);
   quad([0,0,16],p(...a,16),p(...b,16),[0,0,16],front);
  }
 }
 return shape;
}
// Each gallery end is two quarter turns of the same glass vault. Sweep its
// section along a line or around a corner, continuing the gold ribs at joins.
function gallery([[t]]){
 const family=galleryTiles.findIndex(row=>row.includes(t));
 const k=galleryTiles[family].indexOf(t),corner=family%2===0,cap=family<2;
 const shape=model(),steps=corner?24:3;
 const plinth=family>=4;
 const profile=cap?Array.from({length:17},(_,i)=>[32*Math.sin(i*Math.PI/32),2+14*Math.cos(i*Math.PI/32)]):
  plinth?[[0,16],[32,16],[32,14],[31,13],[31,3],[32,2]]:[[0,16],[27,16],[30,15.6],[31.5,14.4],[32,12],[32,2]];
 profile.push([32,0]);
 const lit=cap?[225,225,225,225,225,225,224,224,226,226,225,225,224,225,226,226]:[225,226,226,225,226];
 const shade=cap?[225,226,226,227,228,228,229,229,229,228,227,226,226,227,228,229]:[225,226,227,228,229];
 function point(i,[r,z]){
  const a=i*Math.PI/(2*steps);
  return corner?[r*Math.cos(a)-16,r*Math.sin(a)-16,z]:[r-16,[-16,-14,14,16][i],z];
 }
 for(let i=0;i<steps;i++){
  // Pick the exposure at the middle of each curved panel before cladding it.
  const a=(corner?(i+.5)/steps:0)*Math.PI/2+k*Math.PI/2;
  const dark=clamp(.5+.55*(Math.cos(a)-Math.sin(a)),0,1);
  const band=(lo,hi)=>Math.round(lo+(hi-lo)*dark);
  const frame=i===0||i===steps-1;
  for(let j=1;j<profile.length;j++){
   const p=profile[j-1],q=profile[j];
   let color;
   if(plinth)color=j===4&&!frame?band(225,229):band(67,70);
   else if(q[1]===0)color=band(70,74);
   else if(frame||cap&&(j===1||j===16))color=band(68,69);
   else color=band(lit[j-1],shade[j-1]);
   shape.quad(point(i,p),point(i+1,p),point(i+1,q),point(i,q),color);
  }
 }
 for(const i of [0,steps])for(let j=1;j<profile.length;j++){
  const p=profile[j-1],q=profile[j];
  shape.quad(point(i,p),point(i,q),point(i,[q[0],0]),point(i,[p[0],0]),i?69:75);
 }
 // Composite placement uses map orientation. Rotate only after sampling the local glass bands.
 const v=shape.vertices;
 for(let i=0;i<v.length;i+=8)[v[i],v[i+1]]=turnXY(v[i],v[i+1],k);
 return shape;
}
// Pull window strips back behind the masonry. The source art supplies the
// mullions and glazing, including both exposures of the dusk palette.
function storey([[t]]){
 const shape=model(),{quad}=shape;
 const roof=[141,151,153,158,164,167,890,891,892,898,901,902,903,907].includes(t);
 const [low,high,width]=t===140?[0,16,6]:t===158?[4,14,15]:t===901?[4,14,13]:
  t===141?[0,15,2]:t===907?[0,10,15]:t===908?[6,16,15]:[2,14,14];
 for(let k=0;k<4;k++){
  const p=(u,r,h)=>[...turnXY(u,-r,k),h],paint=elevation(t,k);
  const face=(a,b,z,Z,r)=>quad(p(a,r,z),p(b,r,z),p(b,r,Z),p(a,r,Z),paint);
  if(low)face(-16,16,0,low,16);
  if(high<16)face(-16,16,high,16,16);
  face(-width,width,low,high,14.8);
  for(const s of [-1,1]){
   const u=s*width;
   face(u,16*s,low,high,16);
   quad(p(u,16,low),p(u,14.8,low),p(u,14.8,high),p(u,16,high),t>=898?159:75);
  }
  for(const z of [low,high])if(z>0&&z<16)
   quad(p(-width,16,z),p(width,16,z),p(width,14.8,z),p(-width,14.8,z),z===high?87:paint);
 }
 if(roof)quad([-16,-16,16],[16,-16,16],[16,16,16],[-16,16,16],tilePaint(t));
 return shape;
}
function officeBase([[t]]){
 const shape=model(),{frustum}=shape,top=t===162?9:16;
 frustum(0,0,11,0,0,0,11,top,[229,229,225,225],75);
 for(let k=0;k<4;k++){
  const [x,y]=turnXY(12,12,k);
  frustum(x,y,4,0,x,y,4,top,[74,75,178,179],72);
 }
 if(t===162)frustum(0,0,16,9,0,0,16,16,[0,1,2,3].map(k=>elevation(t,k)),71);
 return shape;
}
function cornerOffice([[t]]){
 const shape=model(),{quad}=shape,round=t===161;
 for(let k=0;k<4;k++){
  const point=(x,y,z)=>[...turnXY(x,y,k),z],paint=elevation(t,k);
  const half=round?8:10,steps=round?6:1;
  const path=[[-half,-16]];
  for(let j=0;j<=steps;j++){
   const a=j*Math.PI/(2*steps);
   path.push([half+(16-half)*Math.sin(a),-half-(16-half)*Math.cos(a)]);
  }
  for(let i=1;i<path.length;i++){
   const a=path[i-1],b=path[i];
   quad(point(...a,0),point(...b,0),point(...b,16),point(...a,16),i===1?paint:round?[107,109,122,107,109,122][i-2]:73);
   quad([0,0,16],point(...a,16),point(...b,16),[0,0,16],round?106:71);
  }
 }
 return shape;
}
function trestle([[t]]){
 const shape=model(),{frustum}=shape;
 for(const i of [-1,1])for(const j of [-1,1]){
  const x=i*9,y=j*9;
  if(t===904){
   frustum(x,y,4,0,x,y,5,15,[123,123,176,119]);
  }else{
   const foot=[159,123,93,94];
   for(const d of [-1,1]){
    frustum(x+d*4,y,2.6,0,x+d,y,2,15,foot);
    frustum(x,y+d*4,2.6,0,x,y+d,2,15,foot);
   }
   frustum(x,y,3.5,14,x,y,4,16,foot,119);
  }
 }
 if(t===904)frustum(0,0,16,15,0,0,16,16,159,95);
 else if(t===906)frustum(0,0,3,0,0,0,3,16,[147,229,225,159],147);
 return shape;
}
function storefront([[t]]){
 const shape=model(),{quad,frustum}=shape,top=t<137,h=top?8:16;
 frustum(0,0,13,0,0,0,13,h,[11,11,7,7]);
 if(top){
  frustum(0,0,14,8,0,0,16,10,[122,122,119,119]);
  frustum(0,0,16,10,0,0,16,16,[146,75,72,146],86);
 }else frustum(0,0,14,0,0,0,14,2,[27,27,24,24],23);
 for(let k=0;k<4;k++){
  const [x,y]=turnXY(14,14,k);
  frustum(x,y,2,0,x,y,2,h,[27,27,25,25]);
  const p=(u,z)=>[...turnXY(u,-13.1,k),z];
  for(const u of [-9,-3,3,9])quad(p(u-.6,0),p(u+.6,0),p(u+.6,h),p(u-.6,h),k===2?173:122);
 }
 return shape;
}
function piers([[t]]){
 const shape=model(),{frustum}=shape,open=t===156||t===157;
 if(open){
  extrusion(shape,-16,16,[[-16,0],[-16,16],[-9,16],[-9,0]],[75,74,73],74);
  extrusion(shape,-16,-9,[[-9,0],[-9,16],[16,16],[16,0]],[75,74,73],74);
 }else{
  if(t===147)frustum(0,0,16,0,0,0,12,4,73,69);
  frustum(0,0,9,t===147?4:0,0,0,8,16,[228,228,224,225],82);
 }
 for(let k=0;k<4;k++){
  const [x,y]=turnXY(12,12,k);
  frustum(x,y,3.6,0,x,y,3.6,13,[75,74,72,73]);
  frustum(x,y,3.6,13,x,y,4,16,72,69);
 }
 if(t===146||t===156)frustum(0,0,16,15,0,0,16,16,83,84);
 return shape;
}

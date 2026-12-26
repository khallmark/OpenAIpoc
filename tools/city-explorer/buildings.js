// Each shape is keyed by the actual tiles, never by a parcel number.
const architecture=new Set(),patterns=new Map();
function rebuild(p,n,m,h,build,include,finish){
 if(p<10000||p%100+n>100||Math.floor(p/100)%100+m>100||p+10000*(h-1)>=layout.length)return;
 const cells=[],rows=[];
 for(let z=0;z<h;z++){
  const row=[];
  for(let y=0;y<m;y++)for(let x=0;x<n;x++){
   const q=p+x+100*y+10000*z;
   if(include&&!include(layout[q],z)){row.push(0);continue}
   if(!layout[q]||replaced.has(q))return;
   cells.push(q);row.push(layout[q]);
  }
  rows.push(row);
 }
 if(!cells.length)return;
 const key=rows.join('|');
 if(!patterns.has(key))patterns.set(key,clad(build(rows),finish));
 const item=place(patterns.get(key),p,0,0,16*Math.hypot(n,m)+2);
 item.x+=16*(n-1);item.y+=16*(m-1);
 for(const q of cells){architecture.add(q);replaced.add(q);modules.set(q,item)}
}
// Project the two real exposures and turn them as a pair for the back.
function facade(view,u,v){
 const front=(x,y,z)=>view(u+x-y,v+(x+y)*.5-z),back=(x,y,z)=>front(-x,-y,z);
 return {front,back,walls:[back,front,front,back]};
}
function pitched(shape,profile,depth,front,back){
 const {quad}=shape;
 for(let i=1;i<profile.length;i++){
  const [x,z]=profile[i-1],[X,Z]=profile[i];
  quad([x,-depth,z],[X,-depth,Z],[X,depth,Z],[x,depth,z],x<0?back:front,x<0?1.06:1);
  for(const y of [-depth,depth])quad([x,y,0],[X,y,0],[X,y,Z],[x,y,z],y>0?front:back,y>0?1:.87);
 }
 for(const [x,z] of [profile[0],profile.at(-1)])quad([x,-depth,0],[x,depth,0],[x,depth,z],[x,-depth,z],x>0?front:back,x>0?1:1.08);
}
// Sample the two intact elevations, not the demolition art on top. Flatten
// the sample plane even when the window or pier stands back from the edge.
function elevation(t,k){
 const paint=tilePaint(t);
 return (x,y,z)=>{
  const u=clamp([x,y,-x,-y][k],-15.5,15.5),h=clamp(z,1,15.5);
  return k%2?paint(16,u,h):paint(-u,16,h);
 };
}
const singles=new Map([[144,littleRoof],[145,littleRoof],[160,littleRoof],[896,littleRoof],[897,littleRoof],[899,octagon],[900,cornerBays],[206,louvers]]);
for(const t of [197,198,199,200,203,204,208])singles.set(t,fortress);
for(const t of [201,202,205,207])singles.set(t,serviceRoof);
for(const t of [140,141,148,149,150,151,153,154,158,164,165,166,167,890,891,892,893,894,895,898,901,902,903,907,908])singles.set(t,storey);
for(const t of [143,161])singles.set(t,cornerOffice);
for(const t of [155,162,163,168])singles.set(t,officeBase);
for(const t of [904,905,906])singles.set(t,trestle);
const galleryTiles=[[911,909,925,913],[912,910,924,926],[916,914,928,918],[917,915,927,929],
 [921,919,931,923],[922,920,930,932]];
for(const t of galleryTiles.flat())singles.set(t,gallery);
for(let p=10000;p<layout.length;p++){
 const t=layout[p];if(!t||replaced.has(p))continue;
 if(parts.has('tile-'+t)){rebuild(p,1,1,1,ownTile);continue}
 if(singles.has(t))rebuild(p,1,1,1,singles.get(t));
 if(t===889&&[888,887,886,885,884].every((v,j)=>layout[p+10000*(j+1)]===v))rebuild(p,1,1,6,greenSpire);
 if(t===257&&layout[p+1]===258){
  let q=p+100;
  while(layout[q]===255&&layout[q+1]===256)q+=100;
  if(layout[q]===253&&layout[q+1]===254)rebuild(p-20000,2,1+(q-p)/100,3,warehouse);
 }
 if(t===234&&layout[p+1]===235&&layout[p+100]===233&&layout[p+101]===236)rebuild(p-10000,2,2,2,skylights);
 if(t===417&&layout[p+1]===416&&layout[p+100]===415&&layout[p+101]===414&&layout[p-70000]===441)rebuild(p-70000,2,2,8,goldSpire);
 if(t===364&&layout[p+2]===313&&layout[p+20001]===301&&layout[p+20201]===299)rebuild(p,3,3,3,smallHangar,v=>debris(v)||v>=299&&v<=313);
 if(t===365&&layout[p+3]===823&&layout[p+30000]===782&&layout[p+40203]===793)rebuild(p,4,4,5,largeHangar,v=>debris(v)||v>=782&&v<=823);
 if(t===359&&layout[p+2]===287&&layout[p+10101]===281)rebuild(p,3,2,2,steppedHall,v=>debris(v)||v>=280&&v<=287);
 // Two halls can stand one behind the other. The apron of the rear one ends at the front one.
 if(t===340&&layout[p+3]===343&&layout[p-19997]===353)rebuild(p-20000,4,layout[p+200]===340?2:3,3,terminal,v=>v>=340&&v<=357);
 if(t===612&&layout[p-10000]===614){
  const rear=layout[p-10100]===615?1:0;
  rebuild(p-80000-100*rear,2,2+rear,9,broadcast,v=>debris(v)||v>=612&&v<=631);
 }
 if(t===706&&layout[p+100]===705&&layout[p+60000]===716)rebuild(p,1,2,7,coolingStack);
 if(t===694&&layout[p+201]===686&&layout[p+301]===684){
  let n=4;while(layout[p+100*n+1]===684)n++;
  if(layout[p+100*n+1]===673&&layout[p+100*n+20001]===676)
   rebuild(p-20000,3,n+3,5,twinPlant,v=>debris(v)||v>=657&&v<=702);
 }
 if(t===655&&layout[p+1]===654)rebuild(p,1,1,1,roofSlats);
 if(t===654&&layout[p+1]===635&&layout[p+10000]===640&&layout[p+10001]===637)rebuild(p,2,1,2,glassPlinth);
 if(t===634&&!layout[p+10000]&&layout[p+10001]===638&&layout[p+10002]===636)
  rebuild(p,3,1,2,glassBase,v=>v>=632&&v<=638);
 if(t===639&&layout[p+1]===638&&layout[p+2]===636){
  if(layout[p-10000]===634)rebuild(p-10000,3,1,2,glassBase);
  else if(!layout[p-10000]&&layout[p-9999]===633&&layout[p-9998]===632){
   rebuild(p,3,1,1,glassBase);
   const item=modules.get(p);item.z-=16;
   for(const q of [p-9999,p-9998]){architecture.add(q);replaced.add(q);modules.set(q,item)}
  }
 }
 if(t===656&&layout[p+1]===641)for(const h of [5,7]){
  const q=p+10000*(h-1);if(layout[q]===652&&layout[q+1]===653)rebuild(p,2,1,h,glassSpire);
 }
}

const whiteRoof=16,steelRoof=23,greenRoof=106,bedding=140,violetRoof=151,slateRoof=241,limestone=64,masonry=81;
// Long roofs share a cross section in the YZ plane. Close the ends too:
// these buildings are often viewed from the road along their short axis.
function extrusion({quad},x,X,profile,skin,end){
 for(let i=1;i<profile.length;i++){
  const [y,z]=profile[i-1],[Y,Z]=profile[i];
  quad([x,y,z],[X,y,z],[X,Y,Z],[x,Y,Z],Array.isArray(skin)?skin[i-1]:skin);
  if(y!==Y)for(const a of [x,X])quad([a,y,profile[0][1]],[a,Y,profile[0][1]],[a,Y,Z],[a,y,z],end);
 }
}
// Smooth enamel has a few cool highlights, unlike the brown masonry
// normally used for palette 87. Use the fleck spacing from the fin cheek.
const enamels=new Map();
function enamel(c){
 if(!enamels.has(c)){
  const image=new Uint8Array(panelSize*panelSize),w=11,h=12;
  const highlight=c===87?241:[6,16,66].includes(c)?c+1:c-1;
  for(let y=0;y<panelSize;y++)for(let x=0;x<panelSize;x++){
   const fleck=art[474*3185+65*(12+y%h)+24+x%w]===146;
   image[y*panelSize+x]=fleck?highlight:c;
  }
  enamels.set(c,{image,w,h,plain:c,sample:sheet(image,panelSize,panelSize,8)});
  sheets.at(-1).plain=c;
 }
 return enamels.get(c);
}
// Double the texel grid so thin mullions and lettering survive filtering.
function detailSheet(w,h,source){
 const stride=2*w+4,image=new Uint8Array(stride*(2*h+4));
 for(let y=0;y<h+2;y++)for(let x=0;x<w+2;x++){
  const c=source(clamp(x-1,0,w-1),clamp(y-1,0,h-1)),i=2*(y*stride+x);
  image[i]=image[i+1]=image[i+stride]=image[i+stride+1]=c;
 }
 const sample=sheet(image,stride,2*h+4,8);
 return (u,v)=>sample(2+2*u,2+2*v);
}
// Read from the copper edge back towards the glass. Adjacent beds can touch
// on any side, and a short inset can end without the row of backing posts.
function rebuildBed(p){
 const x=p%100,y=Math.floor(p/100)%100;
 let n=2;
 while(x+n<=100&&layout[p+n-1]===247)n++;
 if(x+n>100||layout[p+n-1]!==248)return;
 function row(q,left,middle,right){
  if(layout[q]!==left||layout[q+n-1]!==right)return false;
  for(let i=1;i<n-1;i++)if(layout[q+i]!==middle)return false;
  return true;
 }
 if(!row(p+10000,0,0,0))return;
 let m=1;
 while(m<=y&&layout[p-100*m]===249){
  const q=p-100*m;
  if(!row(q,249,250,251)||!row(q+10000,243,242,240))return;
  m++;
 }
 if(m===1)return;
 const back=p-100*m;
 const posts=m<=y&&row(back,364,363,252)&&row(back+10000,244,245,241);
 if(posts)m++;
 else if(m<=y&&(!row(back,0,0,0)||!row(back+10000,0,0,0)))return;
 rebuild(p-100*(m-1),n,m,2,()=>sunBeds(n,m,posts),(t,z)=>!z||t!==0);
}
// Sweep the straight section and both round ends together so the glazing
// runs uninterrupted around the corners, including the two hidden ones.
function capsule({quad},l,r,radius,profile,colors,top){
 const ring=[];
 for(const side of [-1,1])for(let i=0;i<=12;i++){
  const a=Math.PI*i/12;
  ring.push([(side>0?r:l)+side*radius*Math.sin(a),-side*radius*Math.cos(a)]);
 }
 for(let i=0;i<ring.length;i++){
  const a=ring[i],b=ring[(i+1)%ring.length],z=profile.at(-1);
  for(let j=1;j<profile.length;j++)quad([...a,profile[j-1]],[...b,profile[j-1]],[...b,profile[j]],[...a,profile[j]],colors[j-1]);
  quad([(l+r)/2,0,z],[...a,z],[...b,z],[(l+r)/2,0,z],top);
 }
}
// The same paving and shafts occur all over the city. Only the floor
// directly under a lot's fins belongs to the spaceport apron.
const aprons=new Set(),deck=new Map();
const apronLevel=p=>Math.floor(p/10000)*256+footprints[p%10000];
function apronPaint(p){
 const t=layout[p];
 if(!(t===941||t===942||t===934||t>=875&&t<=883)||!aprons.has(apronLevel(p)))return;
 if(!deck.has(t)){
  // Reserve one step of the blue-grey ramp for daylight. Keep the guide
  // lights, crosshairs and dither dots in their original positions.
  const image=new Uint8Array(67*35);
  for(let y=0;y<=32;y++)for(let x=0;x<=64;x++){
   // Extend the diamond without pulling soil into the filtered seams.
   const edge=Math.ceil(Math.abs(x-32)/2),v=Math.max(edge,Math.min(y,32-edge));
   const c=art[t*3185+65*v+x]||(t===941?22:24);
   image[(y+1)*67+x+1]=c===22||c===24?c+1:c;
  }
  deck.set(t,sheet(image,67,35));
 }
 return deck.get(t);
}
// Match large assemblies after the small modules so sheets stay packed.
for(let p=10000;p<layout.length;p++){
 const t=layout[p];if(!t||replaced.has(p))continue;
 if(t>=134&&t<=139)rebuild(p,1,1,1,storefront);
 if(t===357&&layout[p+10000]===356&&layout[p+1]===139&&layout[p+10001]===135)rebuild(p,1,1,2,plainBlock);
 if([484,486,487,488,492,494,495,496].includes(t)&&layout[p+10000]>=481&&layout[p+10000]<=493)
  rebuild(p,t===484?2:1,1,2,portWall,v=>v>=481&&v<=496,enamel);
 if(t===478&&layout[p+100]===477&&layout[p+20000]===474){
  rebuild(p,1,2,3,portFin,v=>v>=474&&v<=478,enamel);
  if(footprints[p%10000])aprons.add(apronLevel(p-10000));
 }
 if(t===497||t===506)rebuild(p,1,1,1,portDish,null,enamel);
 if(t===504&&layout[p+7]===516&&layout[p+60002]===518&&layout[p+60105]===527)
  rebuild(p,8,2,7,starport,v=>debris(v)||v>=498&&v<=564&&v!==506);
 if(t===498||t===509)rebuild(p,1,1,1,()=>authored(`port-wing-${t}`));
 if(t===246)rebuildBed(p);
 if(t===365&&layout[p+2]===278){
  let q=p+10000;
  while(layout[q]===270&&layout[q+102]===273)q+=10000;
  if(layout[q+1]===268&&layout[q+101]===267)rebuild(p,3,2,1+(q-p)/10000,whiteHall,v=>debris(v)||v>=267&&v<=278);
 }
 if(t===232&&layout[p+2]===231&&layout[p+10001]===227)rebuild(p,3,1,2,concourse,v=>v>=227&&v<=232);
 if(t===401&&layout[p+1]===402&&layout[p+10001]===399&&layout[p-50000]===470){
  let h=7;
  while(layout[p+10000*(h-5)]===398)h++;
  rebuild(p-50000,3,1,h,works,v=>v>=398&&v<=412||v>=468&&v<=473);
 }
 if(t===336&&layout[p+10001]===331&&layout[p+20301]===320)
  rebuild(p-1,3,4,3,redBays,v=>v===363||v>=314&&v<=339&&!props[3*v]);
 if(t===781&&layout[p+497]===770&&layout[p+40299]===751)
  rebuild(p-4,5,7,5,senateBase,(v,z)=>v>=751&&v<=781&&v!==776||z===0&&debris(v));
 if(t===719&&layout[p+2]===721&&layout[p-49898]===749)rebuild(p-50100,3,3,6,terraces,v=>debris(v)||v>=719&&v<=750);
 if(t===362&&layout[p+302]===394&&layout[p+30201]===370)rebuild(p,3,4,4,arboretum,v=>debris(v)||v>=370&&v<=397);
}

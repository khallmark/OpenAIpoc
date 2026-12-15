// Each shape is keyed by the actual tiles, never by a parcel number.
const architecture=new Set(),patterns=new Map();
function rebuild(p,n,m,h,build,include){
 const cells=[],rows=[];
 for(let z=0;z<h;z++){
  const row=[];
  for(let y=0;y<m;y++)for(let x=0;x<n;x++){
   const q=p+x+100*y+10000*z;
   if(include&&!include(layout[q])){row.push(0);continue}
   if(!layout[q]||replaced.has(q))return;
   cells.push(q);row.push(layout[q]);
  }
  rows.push(row);
 }
 const key=rows.join('|');
 if(!patterns.has(key))patterns.set(key,build(rows));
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
function warehouse(rows){
 // Pad each row with one empty tile so the 2 x 3 assembly has square sheet coordinates.
 const padded=rows.map(r=>[r[0],r[1],0,r[2],r[3],0,r[4],r[5],0]);
 const shape=model(),{front,back}=facade(composite(padded,3),80,88);
 pitched(shape,[[-32,30],[-27,34],[-16,40],[0,44],[16,40],[27,34],[32,30]],48,front,back);
 return shape;
}
function skylights(rows){
 const shape=model(),{front,back,walls}=facade(composite(rows,2),64,64);
 shape.frustum(0,0,26,0,0,0,26,33,walls);
 shape.frustum(0,0,28,33,0,0,28,34,walls);
 shape.frustum(0,0,28,34,0,0,0,40,[back,front,front,back]);
 for(const y of [-16,16])shape.frustum(3,y,7,35,3,y,5,40,19,17);
 return shape;
}
function louvers(){
 const shape=model(),{quad,frustum}=shape,{front,walls}=facade(stack(206),32,32);
 frustum(0,0,16,0,0,0,16,3,walls,(x,y)=>front(x,y,3));
 // Three equal curved cowls stand on each fortress roof. The collision
 // data represents all three as a single rectangular step.
 for(const y of [-10,0,10]){
  const profile=[[-10,3],[-10,10],[-9,14],[-7,16],[-4,16],[0,14],[3,10],[4,7],[4,3]];
  for(let i=1;i<profile.length;i++){
   const [x,z]=profile[i-1],[X,Z]=profile[i];
   quad([x,y-2,z],[x,y+2,z],[X,y+2,Z],[X,y-2,Z],[0,87,85,84,193,194,195,146,147][i]);
   for(const d of [-2,2])quad([x,y+d,3],[X,y+d,3],[X,y+d,Z],[x,y+d,z],d>0?85:87);
  }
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
 const profile=cap?Array.from({length:17},(_,i)=>[32*Math.sin(i*Math.PI/32),2+14*Math.cos(i*Math.PI/32)]):[[0,16],[27,16],[30,15.6],[31.5,14.4],[32,12]];
 if(!cap)profile.push([32,2]);
 profile.push([32,0]);
 const lit=cap?[225,225,225,225,225,225,224,224,226,226,225,225,224,225,226,226]:[225,226,226,225,226];
 const shade=cap?[225,226,226,227,228,228,229,229,229,228,227,226,226,227,228,229]:[225,226,227,228,229];
 function point(i,[r,z]){
  const a=i*Math.PI/(2*steps);
  return corner?[r*Math.cos(a)-16,r*Math.sin(a)-16,z]:[r-16,[-16,-14,14,16][i],z];
 }
 // Sweep along continuous ranges of the active palette. Preserve the sharp
 // painted highlights between bands while blending light around the bend.
 function band(lo,hi){
  return (x,y)=>{
   const a=(corner?Math.atan2(y+16,x+16):0)+k*Math.PI/2;
   const dark=clamp(.5+.55*(Math.cos(a)-Math.sin(a)),0,1);
   return [.5+lo+(hi-lo)*dark,atlasHeight-.5];
  };
 }
 for(let i=0;i<steps;i++){
  const frame=i===0||i===steps-1;
  for(let j=1;j<profile.length;j++){
   const p=profile[j-1],q=profile[j];
   let color;
   if(q[1]===0)color=band(70,74);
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
function greenSpire(rows){
 const shape=model(),{quad}=shape,view=stack(...rows.flat());
 // The white lanterns and red lips repeat between four leaf-shaped ribs.
 for(let k=0;k<4;k++){
  const pt=(a,r,z)=>[...turnXY(r*Math.cos(a),r*Math.sin(a),k),z];
  const profile=[[0,12],[14,12],[16,14],[18,14],[20,10],[45,10],[48,12],[50,12],[52,9],[69,9],[71,12],[73,12],[76,9],[81,8],[83,9],[84,9],[89,7],[95,2],[96,0]];
  for(let i=0;i<8;i++)for(let j=1;j<profile.length;j++){
   const [z,r]=profile[j-1],[Z,R]=profile[j];
   const a=i*Math.PI/16,b=(i+1)*Math.PI/16;
   const paint=(x,y,h)=>{
    const [u,v]=turnXY(x,y,(4-k)%4);
    return view(34+(u-v)*.83,112+(u+v)*.5-h);
   };
   const surface=Z>=89?(i<4?207:209):[18,50,73,84].includes(Z)?32:paint;
   quad(pt(a,r,z),pt(b,r,z),pt(b,R,Z),pt(a,R,Z),surface,[1,.94,.84,.93][k]);
  }
  const outline=[[0,15],[12,16],[55,16],[65,14],[72,11],[79,6]];
  for(let j=1;j<outline.length;j++){
   const [z,r]=outline[j-1],[Z,R]=outline[j],pt=(u,v,h)=>[...turnXY(u,v,k),h];
   for(const d of [-1,1]){
    quad(pt(5,3*d,z),pt(r,3*d,z),pt(R,3*d,Z),pt(5,3*d,Z),d<0?109:108);
    quad(pt(r,3*d,z),pt(r+1,0,z),pt(R+1,0,Z),pt(R,3*d,Z),j>3?106:109,d<0?.86:1);
   }
  }
 }
 return shape;
}
function goldSpire(rows){
 const shape=model(),{quad,frustum}=shape,view=composite(rows,2);
 const profile=[[0,22],[55,22],[58,21],[60,20],[61,27],[65,27],[106,23],[111,22],[112,20]];
 for(let k=0;k<4;k++){
  const pt=(x,y,z)=>[...turnXY(x,y,k),z];
  // Carry a whole corner around the shaft. Use the same local highlights
  // on each petal but separate the gold and green regions at the rim.
  const skin=(x,y,h)=>{
   const [u,v]=turnXY(x,y,(4-k)%4);
   return view(64+clamp((u-v)*.88,-25,25),clamp(169+(u+v)/2-h,54,162));
  };
  function corner(r,z,j){
   const a=j*Math.PI/16;
   return pt(r*(.51+.49*Math.cos(a)),r*(.51+.49*Math.sin(a)),z);
  }
  for(let i=1;i<profile.length;i++){
   const [z,r]=profile[i-1],[Z,R]=profile[i];
   for(let j=0;j<8;j++){
    const light=(.87+.13*Math.sin(j*Math.PI/8))*[1,.94,.89,.93][k];
    quad(corner(r,z,j),corner(r,z,j+1),corner(R,Z,j+1),corner(R,Z,j),Z>=111?69:Z===61?74:skin,light);
    if(Z===112)quad([0,0,Z],corner(R,Z,j),corner(R,Z,j+1),[0,0,Z],68);
   }
   for(const s of [-1,1]){
    const panel=(x,y,h)=>view(64+s*(16-Math.min(Math.abs(x),Math.abs(y))*.8),clamp(166-h,54,160));
    quad(pt(r,0,z),pt(r,.51*r*s,z),pt(R,.51*R*s,Z),pt(R,0,Z),Z>106?69:panel,.94);
    quad(pt(r+.3,0,z),pt(r+.3,1.2*s,z),pt(R+.3,1.2*s,Z),pt(R+.3,0,Z),s<0?108:106);
    if(Z===112)quad([0,0,Z],pt(R,0,Z),pt(R,.51*R*s,Z),[0,0,Z],68);
   }
  }
  const leaf=(i,j)=>{
   const a=i/10,b=j*Math.PI/6,w=8*Math.sin(Math.PI*a);
   return pt(26*a,w*Math.cos(b),110+17*a+w*.72*Math.sin(b));
  };
  for(let i=0;i<10;i++)for(let j=0;j<12;j++){
   const color=[108,106,104,105,106,107,108,109,110,110,109,108][j];
   quad(leaf(i,j),leaf(i+1,j),leaf(i+1,j+1),leaf(i,j+1),color,[1,1.05,.89,.95][k]);
  }
 }
 frustum(0,0,12,0,0,0,12,112,73,68);
 return shape;
}
function glassSpire(rows){
 const shape=model(),{quad}=shape,view=composite(rows,2),h=16*rows.length;
 const {front}=facade(view,80,h+24),back=(x,y,z)=>front(-10-x,-y,z);
 // The upper plates protrude above the blue walls. Use the same curved
 // section on every fin and match the stepped skyline at both ends.
 const fins=[-30,-19,-7,6,20],heights=[8,1,1,1,8];
 for(const sign of [1,-1]){
  const paint=sign>0?front:back;
  const pt=(x,y,z)=>[sign*(x+5)-5,sign*y,z];
  quad(pt(-30,15,0),pt(20,15,0),pt(20,15,h-23),pt(-30,15,h-23),paint);
  quad(pt(20,15,0),pt(20,-15,0),pt(20,-15,h-23),pt(20,15,h-23),paint);
 }
 for(let i=0;i<5;i++){
  const x=fins[i],top=h-heights[i],paint=(u,v,z)=>view(80+x-v,h+24+(x+v)/2-z);
  for(let j=0;j<12;j++){
   const y=-16+j*32/12,Y=y+32/12,z=top-6*(y/16)**2,Z=top-6*(Y/16)**2;
   for(const d of [-1,1])quad([x+d,y,h-23],[x+d,Y,h-23],[x+d,Y,Z],[x+d,y,z],d>0?paint:(u,v,z)=>paint(u,-v,z));
   quad([x-1,y,z],[x+1,y,z],[x+1,Y,Z],[x-1,Y,Z],17);
  }
  for(const y of [-16,16])quad([x-1,y,h-23],[x+1,y,h-23],[x+1,y,top-6],[x-1,y,top-6],19);
  if(i<4){
   const X=fins[i+1],z=h-23;
   quad([x,-15,z],[X,-15,z],[X,15,z],[x,15,z],131);
  }
 }
 return shape;
}
function glassBase(){
 const shape=model(),view=composite([[634,633,632],[639,638,636]],3);
 const {front,back}=facade(view,139,69.5);
 // Recover the canopy from the clear front row. The rear row is covered by
 // the tower in the original projection, even where its hit box is wider.
 pitched(shape,[[-37,26],[-25,26],[-24,29],[-13,32],[0,33],[13,32],[24,29],[25,26],[37,26]],16,front,back);
 for(let i=0;i<shape.vertices.length;i+=8)shape.vertices[i]+=11;
 return shape;
}
function glassPlinth(rows){
 const shape=model(),{front,back}=facade(composite(rows,2),80,56);
 const canopy=composite([[634,633,632],[639,638,636]],3);
 for(const s of [-1,1]){
  const x=32*s,y=16*s;
  shape.quad([x,-16,0],[x,16,0],[x,16,32],[x,-16,32],s>0?front:back);
  shape.quad([-32,y,0],[32,y,0],[32,y,32],[-32,y,32],(a,b,h)=>canopy(123+s*a,77+s*a*.5-h));
 }
 shape.quad([-32,-16,32],[32,-16,32],[32,16,32],[-32,16,32],133);
 return shape;
}
function whiteHall(rows){
 const shape=model(),{quad}=shape;
 const {front,back}=facade(composite(rows,3),112,88);
 for(const s of [-1,1]){
  const x=s*39,y=s*25,paint=s>0?front:back;
  quad([-39,y,0],[39,y,0],[39,y,28],[-39,y,28],paint);
  quad([x,-25,0],[x,25,0],[x,25,28],[x,-25,28],paint);
  quad([0,-25,28],[x,-25,28],[x,25,28],[0,25,28],s>0?front:back);
  for(const w of [5,14,21]){
   const X=s*w,z=w===5?44:32;
   quad([X,-24,0],[X,24,0],[X,24,z],[X,-24,z],26);
   quad([X-1,-24,z],[X+1,-24,z],[X+1,24,z],[X-1,24,z],16);
   for(const Y of [-26,26])quad([X-1,Y,0],[X+1,Y,0],[X+1,Y,z],[X-1,Y,z],21);
  }
 }
 return shape;
}
function smallHangar(rows){
 const shape=model(),{quad}=shape,{front,back}=facade(composite(rows,3),96,96);
 pitched(shape,[[-33,12],[-31,20],[-24,29],[-13,36],[0,38],[13,36],[24,29],[31,20],[33,12]],40,front,back);
 for(const s of [-1,1]){
  const paint=s>0?front:back,x=s*33;
  quad([x,-22,11],[x,22,11],[x,22,30],[x,-22,30],paint);
  quad([x,-22,30],[x,22,30],[s*24,22,30],[s*24,-22,30],paint);
  for(const y of [-22,22])quad([x,y,11],[x,y,30],[s*24,y,30],[s*24,y,11],paint);
  quad([3*s,-40,36],[3*s,40,36],[3*s,40,46],[3*s,-40,46],paint);
  for(const y of [-40,40])quad([-3,y,36],[3,y,36],[3,y,46],[-3,y,46],121);
 }
 quad([-3,-40,46],[3,-40,46],[3,40,46],[-3,40,46],front);
 return shape;
}
function largeHangar(rows){
 const shape=model(),{quad}=shape,{front,back}=facade(composite(rows,4),128,144);
 const profile=[[0,73],[15,71],[30,65],[40,59],[45,54],[49,40],[51,26],[57,22],[57,0]];
 for(const s of [-1,1]){
  const paint=s>0?front:back;
  for(let i=1;i<profile.length;i++){
   const [y,z]=profile[i-1],[Y,Z]=profile[i];
   quad([-56,s*y,z],[56,s*y,z],[56,s*Y,Z],[-56,s*Y,Z],paint);
   quad([56,s*y,0],[56,s*Y,0],[56,s*Y,Z],[56,s*y,z],front);
   // Only the street side has a door. Carry the panelled side wall around the back.
   quad([-56,s*y,0],[-56,s*Y,0],[-56,s*Y,Z],[-56,s*y,z],(x,v,h)=>front(v,48,h));
  }
  quad([-39,0,79],[39,0,79],[39,s*27,73],[-39,s*27,73],paint);
  quad([-39,s*27,73],[39,s*27,73],[39,s*27,63],[-39,s*27,63],paint);
  for(const x of [-39,39])quad([x,0,79],[x,s*27,73],[x,s*27,63],[x,0,65],x>0?front:back);
 }
 return shape;
}
function steppedHall(rows){
 const shape=model(),{quad}=shape,{front,back}=facade(composite(rows,3),112,72);
 for(const s of [-1,1]){
  const pt=(x,y,h)=>[x*s,y*s,h],paint=s>0?front:back;
  for(const [z,Z,w,W] of [[0,9,39,35],[9,17,37,33],[17,25,35,31]]){
   quad(pt(w,-17,z),pt(w,17,z),pt(W,15,Z),pt(W,-15,Z),paint);
   quad(pt(-w,17,z),pt(w,17,z),pt(W,15,Z),pt(-W,15,Z),paint);
   const glass=(x,y)=>front(-16+.7*(Math.abs(x)-18),y*.68,22);
   quad(pt(0,0,Z),pt(w,0,Z),pt(w,17,Z),pt(0,17,Z),Z===25?glass:140);
   quad(pt(0,-17,Z),pt(w,-17,Z),pt(w,0,Z),pt(0,0,Z),Z===25?glass:140);
  }
  quad(pt(4,-28,0),pt(4,28,0),pt(4,28,32),pt(4,-28,32),paint);
  quad(pt(-4,28,0),pt(4,28,0),pt(4,28,32),pt(-4,28,32),paint);
  for(const d of [-1,1])quad(pt(6,d*14,25.1),pt(31,d*14,25.1),pt(31,d*12,25.1),pt(6,d*12,25.1),68);
 }
 quad([-4,-28,32],[4,-28,32],[4,28,32],[-4,28,32],front);
 return shape;
}
function terminal(rows){
 const shape=model(),{quad,frustum}=shape,{front}=facade(composite(rows,4),144,104);
 const back=(x,y,h)=>front(-x,-64-y,h);
 for(const s of [-1,1]){
  const pt=(x,y,z)=>[s*x,s*y-32,z],paint=s>0?front:back;
  quad(pt(-50,13,0),pt(50,13,0),pt(50,13,33),pt(-50,13,33),paint);
  quad(pt(50,-13,0),pt(50,13,0),pt(50,13,33),pt(50,-13,33),paint);
  quad(pt(-50,0,33),pt(50,0,33),pt(50,13,33),pt(-50,13,33),paint);
  for(const x of [-28,28]){
   frustum(x,-32+s*13,2,0,x,-32+s*13,1,42,[39,38,35,38],33);
  }
 }
 frustum(0,-32,10,33,0,-32,8,36,108,105);
 frustum(0,-32,1,36,0,-32,1,44,38);
 frustum(0,-32,2,42,0,-32,5,46,21);
 frustum(0,-32,5,46,0,-32,2,50,[19,25,17,20],16);
 for(const x of [-14,0,14])frustum(x,3,2,9,x,-19,1,24,[74,72,68,66],68);
 for(const [y,Y,z,Z] of [[-19,8,9,9],[8,14,9,4],[14,44,4,1]]){
  quad([-30,y,z],[30,y,z],[30,Y,Z],[-30,Y,Z],front);
  for(const x of [-30,30])quad([x,y,0],[x,Y,0],[x,Y,Z],[x,y,z],24);
 }
 return shape;
}
function broadcast(rows){
 const shape=model(),{quad,frustum}=shape;
 const view=composite(rows.map(([a,b,c,d,e,f])=>[a,b,0,c,d,0,e,f,0]),3);
 const {front}=facade(view,80,184),back=(x,y,h)=>front(-32-x,-y,h);
 for(const [z,Z,w,W] of [[0,14,27,27],[14,17,27,24],[17,27,24,23],[27,36,23,15]]){
  const reverse=(x,y,h)=>front(-x,32-y,h);
  frustum(0,16,w,z,0,16,W,Z,[reverse,front,front,reverse],front);
 }
 frustum(-16,0,14,27,-16,0,14,112,[back,front,front,back]);
 for(const s of [-1,1]){
  const pt=(x,y,z)=>[x*s-16,y*s,z],paint=s>0?front:back;
  quad(pt(-15,33,110),pt(15,33,110),pt(15,33,114),pt(-15,33,114),159);
  quad(pt(-15,0,114),pt(15,0,114),pt(15,33,114),pt(-15,33,114),paint);
  quad(pt(15,-33,110),pt(15,33,110),pt(15,33,114),pt(15,-33,114),158);
  quad(pt(-15,0,110),pt(15,0,110),pt(15,33,110),pt(-15,33,110),159);
  quad(pt(14.1,-9,42),pt(14.1,-4,42),pt(14.1,-4,110),pt(14.1,-9,110),11);
  quad(pt(14.1,4,42),pt(14.1,9,42),pt(14.1,9,110),pt(14.1,4,110),11);
  frustum(-16,0,1,135,-16,s*9,.55,144,21,17);
 }
 frustum(-16,0,15,114,-16,0,15,132,[back,front,front,back],front);
 frustum(-16,0,4,132,-16,0,3,136,20,17);
 return shape;
}
function coolingStack(rows){
 const shape=model(),{quad,frustum}=shape,view=composite(rows.map(([a,b])=>[a,0,b,0]),2);
 const {front,back}=facade(view,48,136);
 const profile=[[9,11],[27,11],[28,11.5],[29,11],[62,11],[63,11.5],[64,11],[74,11],[97,14],[99,14],[99,12],[95,12]];
 for(let i=0;i<24;i++){
  const pos=(j,r,z)=>[r*Math.cos(j*Math.PI/12),r*1.17*Math.sin(j*Math.PI/12),z];
  const paint=(x,y,h)=>{
   const u=46+(x-y)*.76;
   return view(clamp(u,33,58),136+(x+y)*.5-h);
  };
  for(let j=1;j<profile.length;j++){
   const [z,r]=profile[j-1],[Z,R]=profile[j];
   const color=j===9||j===10?16:j===11?26:j===8?i%6?85:87:j===2||j===5?108:paint;
   quad(pos(i,r,z),pos(i+1,r,z),pos(i+1,R,Z),pos(i,R,Z),color,.88+.12*Math.sin(i*Math.PI/12));
  }
  quad([0,0,95],pos(i,12,95),pos(i+1,12,95),[0,0,95],front);
 }
 for(const s of [-1,1]){
  const p=(x,y,z)=>[x*s,y*s,z];
  quad(p(-16,27,0),p(16,27,0),p(16,27,10),p(-16,27,10),24);
  quad(p(16,-27,0),p(16,27,0),p(16,27,10),p(16,-27,10),147);
  quad(p(-16,0,10),p(16,0,10),p(16,27,10),p(-16,27,10),s>0?front:back);
  frustum(0,23*s,3,10,0,13*s,2,42,[123,75,68,69]);
  frustum(12*s,0,1,10,14*s,0,1,100,[75,71,67,69]);
 }
 quad([-14,-1,100],[14,-1,100],[14,1,100],[-14,1,100],68);
 return shape;
}
function twinPlant(rows){
 const shape=model(),{quad,frustum}=shape;
 // CITY 684 repeats along the link. Compose one span for the texture even
 // when the map puts the two buildings farther apart.
 const length=rows[0].length/3,reach=41+16*(length-7);
 const view=composite(rows.map(row=>[0,1,2,3,length-3,length-2,length-1].flatMap(j=>
  [...row.slice(3*j,3*j+3),0,0,0,0])),7);
 // The lower sprites contain rubble under intact roofs. Fill the unused
 // right margin of this composite with grain from four clean materials.
 const {image,w}=sheets.at(-1);
 let seed=694;
 function swatch(index,t,accept){
  const samples=art.subarray(t*3185,(t+1)*3185).filter(accept);
  for(let j=0;j<76;j++)for(let i=292;i<w;i++){
   seed=Math.imul(seed,1664525)+1013904223>>>0;
   image[(index*76+j)*w+i]=samples[(seed>>>8)%samples.length];
  }
 }
 swatch(0,697,c=>c>=177&&c<=181);
 swatch(1,672,c=>c>=21&&c<=26);
 swatch(2,662,c=>c===146||c===147);
 swatch(3,679,c=>c>=23&&c<=27);
 for(const s of [1,-1]){
  const origin=s*reach-8;
  const pt=(x,y,z)=>[s*x,origin+s*y,z];
  const roof=(x,y,z)=>view(127+s*(x-y+origin),176.5+s*(x+y-origin)/2-z);
  const red=(x,y)=>view(390+s*(x-y+origin)*.88,26+s*(x+y-origin)*.44);
  const metal=(x,y)=>view(374+s*(x-y+origin)*.88,110+s*(x+y-origin)*.44);
  const wall=(x,y,z)=>view(370-s*(y-origin),210+s*(y-origin)/2-z);
  const end=(x,y,z)=>view(340+Math.abs(x),277+Math.abs(x)*.5-z);
  for(const side of [-1,1]){
   const at=(x,y,z)=>pt(side*x,y,z);
   quad(at(47,-17,0),at(47,22,0),at(47,22,44),at(47,-17,44),wall,side>0?1:1.14);
   quad(at(0,-17,0),at(47,-17,0),at(47,-17,44),at(0,-17,44),end);
   quad(at(0,22,0),at(47,22,0),at(47,22,44),at(0,22,44),147);
   quad(at(0,-17,44),at(47,-17,44),at(47,0,44),at(0,0,44),metal);
   quad(at(0,0,44),at(47,0,44),at(47,22,44),at(0,22,44),red);
   for(const [a,b,c] of [[-10,-9,86],[-9,-8,20],[-8,-7,87]])
    quad(at(47.1,a,0),at(47.1,b,0),at(47.1,b,44),at(47.1,a,44),c);
   quad(at(47.1,0,26),at(47.1,22,26),at(47.1,22,44),at(47.1,0,44),87);
   quad(at(34,22.1,26),at(47,22.1,26),at(47,22.1,44),at(34,22.1,44),(x,y,z)=>view(340+x,64-z),.57);
   quad(at(36,22.2,42),at(47,22.2,42),at(47,22.2,44),at(36,22.2,44),31);
   quad(at(36,20,44.1),at(47,20,44.1),at(47,22,44.1),at(36,22,44.1),32);
   quad(at(39,20,44.2),at(44,20,44.2),at(44,22,44.2),at(39,22,44.2),30);
  }
  // Wrap the front's blue glazing around the curved ends, with a dark
  // band above it. The original camera only sees part of the left curve.
  for(let i=0;i<24;i++){
   const bay=(j,z)=>pt(34*Math.cos(j*Math.PI/24),22+34*Math.sin(j*Math.PI/24),z);
   const rise=j=>25+10*Math.sqrt(Math.max(0,1-((j-12)/3)**2));
   const arch=i>=9&&i<15;
   const glass=(x,y,h)=>{
    const u=arch?65+Math.abs(x)*1.8:clamp(127+Math.abs(x)-s*(y-origin),98,131);
    const base=187.5+Math.sqrt(Math.max(0,578-(u-105)**2/4));
    return view(u,base-2-h*.71);
   };
   const light=.88+.12*Math.sin(i*Math.PI/12);
   const a=bay(i,rise(i)),b=bay(i+1,rise(i+1));
   quad(bay(i,0),bay(i+1,0),b,a,[0,8,15,23].includes(i)?146:glass);
   quad(a,b,bay(i+1,44),bay(i,44),arch?146:87,light);
   quad(pt(0,22,44),bay(i,44),bay(i+1,44),pt(0,22,44),arch?metal:red,i>=7&&i<17?.76:1);
  }
  frustum(0,origin+s*32,13,44,0,origin+s*32,13,49,[146,87,146,87],146);
  frustum(0,origin+s*32,12,49,0,origin+s*32,12,56,[147,86,195,87],roof);
  // Flared mouths are elliptical in plan: their projected rims tilt in
  // the sprite despite lying in a horizontal plane.
  const profile=[[44,1.18],[48,1],[55,.87],[62,.87],[68,.97],[70,1],[70,.88],[65,.83],[47,.75]];
  for(let i=0;i<32;i++){
   const ring=(j,r,z)=>pt(11*r*Math.cos(j*Math.PI/16),17*r*Math.sin(j*Math.PI/16),z);
   const a=(i+.5)*Math.PI/16;
   const skin=[87,147,244,110,244,87,86,145,85,86,87,244,87,87,146,87][i>>1];
   const ledge=(j,r)=>pt(11*r*Math.cos(j*Math.PI/16),Math.max(-17,17*r*Math.sin(j*Math.PI/16)),44.08);
   quad(ledge(i,1),ledge(i+1,1),ledge(i+1,1.34),ledge(i,1.34),146,.8);
   for(let j=1;j<profile.length;j++){
    const [z,r]=profile[j-1],[Z,R]=profile[j];
    const color=j===6?195:j===5?145:j===7?87:j===8?244:skin;
    quad(ring(i,r,z),ring(i+1,r,z),ring(i+1,R,Z),ring(i,R,Z),color,1+.12*Math.sin(a));
   }
   quad(pt(0,0,47),ring(i,.75,47),ring(i+1,.75,47),pt(0,0,47),244);
  }
  for(let i=0;i<3;i++){
   const x=-s*(18+4*i),y=origin-s*(25-4*i);
   frustum(x,y,2.15,0,x,y,2.15,4,147);
   frustum(x,y,2.15,4,x,y,2.15,43,[228,229,226,227],225);
   frustum(x,y,2.15,43,x,y,1.8,45,[226,227,225,226],224);
  }
 }
 const lo=-8-reach,hi=-8+reach;
 for(const sign of [-1,1]){
  const x=16*sign,u=16.15*sign;
  quad([x,lo,0],[x,hi,0],[x,hi,42],[x,lo,42],147);
  quad([0,lo,42],[0,hi,42],[x,hi,42],[x,lo,42],(a,b)=>view(370+a-32*(b+8)/reach,114+a/2+16*(b+8)/reach),.85);
  const pane=(a,b,z)=>view(115+sign*(b+8)*10/reach,206-.5*(z-6));
  quad([u,lo+17,6],[u,hi-17,6],[u,hi-17,36],[u,lo+17,36],pane,.59);
  for(const dx of [6,14]){
   const a=dx*sign,b=a+sign*1.5;
   quad([a,lo+17,42.2],[a,hi-17,42.2],[b,hi-17,42.2],[b,lo+17,42.2],22);
  }
 }
 for(let i=0;i<16;i++){
  const pipe=(j,y)=>[5*Math.cos(j*Math.PI/8),y,47+5*Math.sin(j*Math.PI/8)];
  quad(pipe(i,lo+12),pipe(i,hi-12),pipe(i+1,hi-12),pipe(i+1,lo+12),[244,87,86,145,85,86,87,244][i%8]);
 }
 return shape;
}
const singles=new Map([[144,littleRoof],[145,littleRoof],[160,littleRoof],[896,littleRoof],[897,littleRoof],[899,octagon],[900,cornerBays],[206,louvers]]);
const galleryTiles=[[911,909,925,913],[912,910,924,926],[916,914,928,918],[917,915,927,929]];
for(const t of galleryTiles.flat())singles.set(t,gallery);
for(let p=10000;p<layout.length;p++){
 const t=layout[p];if(!t||replaced.has(p))continue;
 if(singles.has(t))rebuild(p,1,1,1,singles.get(t));
 if(t===889&&[888,887,886,885,884].every((v,j)=>layout[p+10000*(j+1)]===v))rebuild(p,1,1,6,greenSpire);
 if(t===257&&[258,255,256,253,254].every((v,j)=>layout[p+[1,100,101,200,201][j]]===v))rebuild(p-20000,2,3,3,warehouse);
 if(t===234&&layout[p+1]===235&&layout[p+100]===233&&layout[p+101]===236)rebuild(p-10000,2,2,2,skylights);
 if(t===417&&layout[p+1]===416&&layout[p+100]===415&&layout[p+101]===414&&layout[p-70000]===441)rebuild(p-70000,2,2,8,goldSpire);
 if(t===365&&layout[p+2]===278&&layout[p+20001]===268&&layout[p+20101]===267)rebuild(p,3,2,3,whiteHall,v=>debris(v)||v>=267&&v<=278);
 if(t===364&&layout[p+2]===313&&layout[p+20001]===301&&layout[p+20201]===299)rebuild(p,3,3,3,smallHangar,v=>debris(v)||v>=299&&v<=313);
 if(t===365&&layout[p+3]===823&&layout[p+30000]===782&&layout[p+40203]===793)rebuild(p,4,4,5,largeHangar,v=>debris(v)||v>=782&&v<=823);
 if(t===359&&layout[p+2]===287&&layout[p+10101]===281)rebuild(p,3,2,2,steppedHall,v=>debris(v)||v>=280&&v<=287);
 if(t===350&&layout[p+3]===353&&layout[p+20000]===340)rebuild(p,4,3,3,terminal,v=>v>=340&&v<=357);
 if(t===612&&layout[p-10000]===614&&layout[p-10100]===615)rebuild(p-80100,2,3,9,broadcast,v=>debris(v)||v>=612&&v<=631);
 if(t===706&&layout[p+100]===705&&layout[p+60000]===716)rebuild(p,1,2,7,coolingStack);
 if(t===694&&layout[p+201]===686&&layout[p+301]===684){
  let n=4;while(layout[p+100*n+1]===684)n++;
  if(layout[p+100*n+1]===673&&layout[p+100*n+20001]===676)
   rebuild(p-20000,3,n+3,5,twinPlant,v=>debris(v)||v>=657&&v<=702);
 }
 if(t===655&&layout[p+1]===654)rebuild(p,1,1,1,()=>{
  const shape=model();
  shape.frustum(0,0,15,0,0,0,15,12,[135,133,131,135],131);
  for(let x=-12;x<=12;x+=4){
   shape.quad([x,-14,12],[x+2,-14,12],[x+2,14,12],[x,14,12],135);
   shape.quad([x,-15.1,3],[x+2,-15.1,3],[x+2,-15.1,10],[x,-15.1,10],130);
  }
  return shape;
 });
 if(t===654&&layout[p+1]===635&&layout[p+10000]===640&&layout[p+10001]===637)rebuild(p,2,1,2,glassPlinth);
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

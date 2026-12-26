function makeTower(rows){
 const shape=model(),{quad,frustum}=shape,view=composite(rows,3);
 // Both facades in the composite are unobstructed between the corner shafts.
 // Unskew those panels separately; do not carry the shaft across a side wall.
 const front=(x,y,z)=>view(58+x*.92,210+.46*x-z);
 const right=(x,y,z)=>view(134-y*.92,210+.46*y-z);
 const panels=[(x,y,z)=>front(-x,-y,z),right,front,(x,y,z)=>right(-x,-y,z)];
 for(let k=0;k<4;k++){
  const edge=(u,v,z)=>[...turnXY(u,-v,k),z];
  const profile=[[16,37],[43,37],[46,38],[58,38],[61,36],[87,36],[89,38],[94,38],[96,36],[125,36],[127,38],[128,38]];
  for(let j=1;j<profile.length;j++){
   const [z,w]=profile[j-1],[Z,W]=profile[j];
   quad(edge(-23,w,z),edge(23,w,z),edge(23,W,Z),edge(-23,W,Z),panels[k]);
  }
  // Tapered red ribs meet the four white diagonal roof beams.
  quad(edge(-3,0,140),edge(3,0,140),edge(3,38,128.2),edge(-3,38,128.2),33);
  for(const s of [-3,3])quad(edge(s,0,128),edge(s,0,140),edge(s,38,128.2),edge(s,38,128),39);
  const beam=(u,v,z)=>edge((v+u)*Math.SQRT1_2,(v-u)*Math.SQRT1_2,z);
  quad(beam(-3,0,140.3),beam(3,0,140.3),beam(3,44,140.3),beam(-3,44,140.3),16);
  for(const s of [-3,3])quad(beam(s,0,128),beam(s,0,140.3),beam(s,44,140.3),beam(s,44,128),s>0?85:26);
 }
 frustum(0,0,34,16,0,0,34,127,110,16);
 quad([-38,-38,128],[38,-38,128],[38,38,128],[-38,38,128],17);
 const outline=[[21,21],[39,21],[41,24],[41,34],[34,41],[24,41],[21,39]];
 for(let k=0;k<4;k++){
  for(let i=0;i<outline.length;i++){
   const point=(j,z)=>[...turnXY(...outline[j%outline.length],k),z];
   const shaft=(x,y,z)=>{
    const [a,b]=turnXY(x,y,(4-k)%4);
    return view(96+(a-b)*.94,226-z-.22*Math.abs(a-b));
   };
   const end=i===0||i===6;
   quad(point(i,0),point(i+1,0),point(i+1,126),point(i,126),end?110:shaft);
   quad(point(i,126),point(i+1,126),point(i+1,138),point(i,138),i<3?85:26);
  }
  const [x,y]=turnXY(32,32,k);
  frustum(x,y,8,128,x,y,9,142,[26,85,24,146],17);
  frustum(x,y,9,142,x,y,10,144,19,(u,v)=>view(96+.82*((u-x)-(v-y)),16+.41*((u-x)+(v-y))));
 }
 return shape;
}
// The support sprites 904–906 have solid collision cubes, even between the
// struts. Match their open silhouettes without altering the raw voxel mode.
function house(tall){
 const shape=model(),{frustum}=shape,lower=stack(908,907),cap=stack(896);
 function floor(z){
  const side=(x,y,h)=>lower(32+x-y,48+(x+y)*.5-(h-z));
  const rear=(x,y,h)=>side(-x,-y,h);
  frustum(0,0,16,z,0,0,16,z+32,[rear,side,side,rear],side);
 }
 floor(0);
 for(const i of [-1,1])for(const j of [-1,1]){
  const x=9*i,y=9*j;
  if(tall){
   const metal=[84,85,79,80];
   frustum(i*12,j*12,2.7,32,x,y,1.9,47,metal);
   frustum(x,y,1.9,47,x,y,1.9,82,metal);
   frustum(x,y,1.9,82,x,y,6,94,metal);
  }else{
   for(const dir of [-1,1]){
    const foot=[159,123,93,94];
    frustum(x+dir*4,y,2.8,32,x+dir,y,2,47,foot);
    frustum(x,y+dir*4,2.8,32,x,y+dir,2,47,foot);
   }
   frustum(x,y,4,46,x,y,5,64,[123,123,176,119],119);
  }
 }
 if(tall)frustum(0,0,15,93,0,0,16,96,80,77);else floor(64);
 const roof=(x,y,h)=>cap(32+x-y,128-h+(x+y)*.5);
 frustum(0,0,15,96,0,0,16,104,159,roof);
 return shape;
}
function warehouse(rows){
 const n=rows[0].length/2;
 const padded=rows.map(row=>row.flatMap((t,i)=>i%2?[t,...Array(n-2).fill(0)]:[t]));
 const shape=model(),{front,back}=facade(composite(padded,n),32+16*n,64+8*n);
 pitched(shape,[[-32,30],[-27,34],[-16,40],[0,44],[16,40],[27,34],[32,30]],16*n,front,back);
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
 // The same two end walls repeat under the clerestory. Use separate
 // reveals and window strips so no part of the roof projects down a wall.
 const h=rows.length*16-20;
 for(const s of [-1,1]){
  const x=s*39,y=s*25;
  quad([-39,y,0],[39,y,0],[39,y,h],[-39,y,h],23);
  quad([x,-25,0],[x,25,0],[x,25,12],[x,-25,12],25);
  quad([0,-25,h],[x,-25,h],[x,25,h],[0,25,h],whiteRoof);
  for(let z=h-16;z>=0;z-=16){
   for(const [a,b,c] of [[0,3,22],[3,5,10],[5,7,7],[7,9,10],[9,16,20]]){
    quad([x,-25,z+a],[x,25,z+a],[x,25,z+b],[x,-25,z+b],c);
   }
   for(const u of [-34,-26,-18,-10,10,18,26,34])
    quad([u-3,y+s*.1,z+2],[u+3,y+s*.1,z+2],[u+3,y+s*.1,z+14],[u-3,y+s*.1,z+14],18);
  }
  for(const w of [5,14,21]){
   const X=s*w,z=h+(w===5?16:4);
   quad([X,-24,0],[X,24,0],[X,24,z],[X,-24,z],26);
   quad([X-1,-24,z],[X+1,-24,z],[X+1,24,z],[X-1,24,z],16);
   for(const Y of [-26,26])quad([X-1,Y,0],[X+1,Y,0],[X+1,Y,z],[X-1,Y,z],21);
  }
 }
 extrusion(shape,-4.9,4.9,[[-24,h],[-24,h+11],[-21,h+15.9],[21,h+15.9],[24,h+11],[24,h]],whiteRoof,24);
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
 const shape=model(),{quad,frustum}=shape,compact=rows[0].length===4;
 const view=composite(rows.map(row=>{
  const [a,b,c,d,e,f]=compact?[0,0,...row]:row;
  return [a,b,0,c,d,0,e,f,0];
 }),3);
 const {front}=facade(view,80,184),back=(x,y,h)=>front(-32-x,-y,h);
 for(const [z,Z,w,W] of [[0,14,27,27],[14,17,27,24],[17,27,24,23],[27,36,23,15]]){
  const reverse=(x,y,h)=>front(-x,32-y,h);
  frustum(0,16,w,z,0,16,W,Z,[reverse,front,front,reverse],front);
 }
 frustum(-16,0,14,27,-16,0,14,112,[back,front,front,back]);
 if(compact)frustum(-16,0,16,42,-16,0,18,50,[159,156,155,158],154);
 for(const s of [-1,1]){
  const pt=(x,y,z)=>[x*s-16,compact?Math.max(-16,y*s):y*s,z],paint=s>0?front:back;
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
 if(compact)for(let i=1;i<shape.vertices.length;i+=8)shape.vertices[i]-=16;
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
 // Unwrap each roof material into the unused margin. Keep the painted
 // pixels in place, looking through the stacks via the opposite wing.
 const {image,w,x:ox,y:oy}=sheets.at(-1);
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
 // At roof height the exposed fin's back corner projects to (202,109).
 const linkX=2,halfWidth=12,roofZ=44,nearEdge=16.8,farEdge=21;
 const lo=-8-reach+farEdge,hi=-8+reach-nearEdge;
 for(const s of [1,-1]){
  const origin=s*reach-8,inner=s>0?-nearEdge:-farEdge;
  const pt=(x,y,z)=>[s*x,origin+s*y,z];
  const roof=(x,y,z)=>view(127+s*(x-y+origin),176.5+s*(x+y-origin)/2-z);
  const wing=v=>(x,y)=>view(370+s*(x-y+origin),v+s*(x+y-origin)/2);
  const red=wing(30.5),metal=wing(115.5);
  const wall=(x,y,z)=>view(370-s*(y-origin),210+s*(y-origin)/2-z);
  const end=(x,y,z)=>view(340+Math.abs(x),277+Math.abs(x)*.5-z);
  for(const side of [-1,1]){
   const at=(x,y,z)=>pt(side*x,y,z);
   quad(at(47,inner,0),at(47,22,0),at(47,22,roofZ),at(47,inner,roofZ),wall,side>0?1:1.14);
   quad(at(0,inner,0),at(47,inner,0),at(47,inner,roofZ),at(0,inner,roofZ),end);
   quad(at(0,22,0),at(47,22,0),at(47,22,44),at(0,22,44),(x,y,z)=>view(350+Math.abs(x),210-z));
   quad(at(0,inner,roofZ),at(47,inner,roofZ),at(47,0,roofZ),at(0,0,roofZ),metal);
   quad(at(0,0,44),at(47,0,44),at(47,22,44),at(0,22,44),red);
   for(const [a,b,c] of [[-10,-9,86],[-9,-8,20],[-8,-7,87]])
    quad(at(47.1,a,0),at(47.1,b,0),at(47.1,b,44),at(47.1,a,44),c);
   quad(at(47.1,0,26),at(47.1,22,26),at(47.1,22,44),at(47.1,0,44),87);
   quad(at(34,22.1,26),at(47,22.1,26),at(47,22.1,44),at(34,22.1,44),(x,y,z)=>view(340+x,64-z),.57);
   quad(at(36,22.2,42),at(47,22.2,42),at(47,22.2,44),at(36,22.2,44),31);
   quad(at(36,20,44.1),at(47,20,44.1),at(47,22,44.1),at(36,22,44.1),32);
   quad(at(39,20,44.2),at(44,20,44.2),at(44,22,44.2),at(39,22,44.2),30);
   // Mirror the unobstructed bank below the rim to avoid projecting wall shadows.
   const fin=(x,y,z)=>{
    const depth=s*(origin-y)+inner,across=Math.abs(x-linkX)-halfWidth;
    return view(202+across-depth,153+(across+depth)/2-z);
   };
   const cap=(x,y,z)=>{
    x+=side*s*.2;y-=s*.2;
    if(side<0)return fin(x,y,z);
    y+=s*(41-reach);
    return view(160+x-y,160+(x+y)/2-z);
   };
   const corner=(x,y,z)=>[linkX+side*s*(halfWidth+x),origin+s*(inner-y),z];
   // All three tips project to the same depth in the original view.
   const depths=[0,3.25,7.875,12];
   for(let row=0;row<3;row++){
    const y=depths[row],endY=depths[row+1],x=15.625-endY,nextX=row===2?0:15.625-depths[row+2];
    quad(corner(0,y,roofZ),corner(x,y,roofZ),corner(x,endY,roofZ),corner(0,endY,roofZ),cap);
    for(const alongX of [false,true]){
     const a=z=>corner(x,endY,z),b=z=>alongX?corner(nextX,endY,z):corner(x,y,z);
     const light=alongX?(s>0?.86:1):(s*side>0?.83:.97);
     quad(a(0),b(0),b(3),a(3),147,light);
     const rim=side>0&&s>0&&!alongX,top=rim?roofZ-1:roofZ;
     // Preserve the exposed foot. Keep each upright inside its four sprite columns.
     const exposed=side<0&&s<0,base=exposed?14:3;
     if(exposed)quad(a(3),b(3),b(base),a(base),fin,light);
     const panel=(x,y,z)=>{
      const uv=fin(x,y,z);
      if(exposed&&z===base)return uv;
      const left=ox+206-8*row+(alongX?0:4);
      uv[0]=clamp(uv[0],left+.5,left+3.5);
      uv[1]=clamp(uv[1],oy+118.5,oy+154.5);
      if(row===2&&alongX&&z===base)uv[0]=Math.max(uv[0],left+2.5);
      return uv;
     };
     quad(a(base),b(base),b(top),a(top),panel,light);
     if(rim)quad(a(top),b(top),b(roofZ),a(roofZ),cap,light);
    }
   }
  }
  // Invert the classic projection at the foot of the curved facade. Each knot
  // gives the composite column and the bottom and top edges of the glazing.
  const bays=[
   [71,170.5,148.5],[64,175,153],[59,180,158],[58,185,163],[60,191,169],
   [63,196.75,176.5],[65,199.25,169],[67,201.75,167.33],[68,202.31,166.5],
   [75,206.25,169.03],[77,206.97,169.75],[84,209.5,176.56],[86,209.67,178.5],
   [90,210,187.75],[98,213.25,191.5],[114,212.25,190.45],[117,211.79,190.25],
   [127,210.25,188.29],[131,208.75,187.5],[133,208,186],[139,204.5,182.5]
  ];
  const bay=([u,foot],z)=>pt(foot-187.5+(u-105)/2,foot-165.5-(u-105)/2,z);
  const rear=(x,y,z)=>view(clamp(127+Math.abs(x)-s*(y-origin),99,131),206-.7*z);
  for(let i=1;i<bays.length;i++){
   const a=bays[i-1],b=bays[i],hidden=b[1]<196,arch=a[0]>=63&&a[0]<90&&!hidden;
   const pier=b[0]===63||b[0]===98||b[0]===139||i===1;
   const l=bay(a,a[1]-a[2]),r=bay(b,b[1]-b[2]);
   quad(bay(a,0),bay(b,0),r,l,pier?146:hidden?rear:roof);
   quad(l,r,bay(b,44),bay(a,44),arch?146:87);
   quad(pt(0,22,44),bay(a,44),bay(b,44),pt(0,22,44),arch?metal:red);
  }
  frustum(0,origin+s*32,13,44,0,origin+s*32,13,49,[146,87,146,87],146);
  frustum(0,origin+s*32,12,49,0,origin+s*32,12,56,[147,86,195,87],roof);
  // Flared mouths are elliptical in plan: their projected rims tilt in
  // the sprite despite lying in a horizontal plane.
  const profile=[[44,1.18],[48,1],[55,.87],[62,.87],[68,.97],[70,1],[70,.88],[65,.83],[47,.75]];
  const stackY=(lo+hi)/2+s*reach;
  for(let i=0;i<32;i++){
   const ring=(j,r,z)=>[linkX+s*11*r*Math.cos(j*Math.PI/16),stackY+s*17*r*Math.sin(j*Math.PI/16),z];
   const a=(i+.5)*Math.PI/16;
   const skin=[87,147,244,110,244,87,86,145,85,86,87,244,87,87,146,87][i>>1];
   const ledge=(j,r)=>{
    const p=ring(j,r,44.08);
    p[1]=s>0?Math.max(hi,p[1]):Math.min(lo,p[1]);
    return p;
   };
   quad(ledge(i,1),ledge(i+1,1),ledge(i+1,1.34),ledge(i,1.34),146,.8);
   for(let j=1;j<profile.length;j++){
    const [z,r]=profile[j-1],[Z,R]=profile[j];
    const color=j===6?195:j===5?145:j===7?87:j===8?244:skin;
    quad(ring(i,r,z),ring(i+1,r,z),ring(i+1,R,Z),ring(i,R,Z),color,1+.12*Math.sin(a));
   }
   quad([linkX,stackY,47],ring(i,.75,47),ring(i+1,.75,47),[linkX,stackY,47],244);
  }
 }
 for(const sign of [-1,1]){
  const x=linkX+halfWidth*sign;
  const link=(a,b)=>view(370+a-b,115.5+(a+b)/2);
  quad([x,lo,0],[x,hi,0],[x,hi,roofZ],[x,lo,roofZ],(a,b,z)=>view(370-b,210-z));
  quad([linkX,lo,roofZ],[linkX,hi,roofZ],[x,hi,roofZ],[x,lo,roofZ],link,.85);
  for(const dx of [6,10]){
   const a=linkX+dx*sign,b=a+sign*1.5;
   quad([a,lo,44.2],[a,hi,44.2],[b,hi,44.2],[b,lo,44.2],22);
  }
 }
 for(let i=0;i<16;i++){
  const pipe=(j,y)=>[linkX+5*Math.cos(j*Math.PI/8),y,47+5*Math.sin(j*Math.PI/8)];
  quad(pipe(i,lo-5.4),pipe(i,hi+5.4),pipe(i+1,hi+5.4),pipe(i+1,lo-5.4),[244,87,86,145,85,86,87,244][i%8]);
 }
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
function sunBeds(n,m,posts){
 const shape=model(),{quad}=shape;
 const w=n*16,d=m*16;
 const lip=posts?[[d-70,16],[d-68,15],[d-56,15],[d-53,8]]:[[d-55,16],[d-54,15],[d-53,15],[d-51,8]];
 const profile=[[-d,0],[-d,16],...lip,[d,8],[d,0]];
 extrusion(shape,-w,w,profile,[75,bedding,140,bedding,73,bedding,141],bedding);
 for(let x=32-w;x<w;x+=32)quad([x-1,d-53,8.1],[x+1,d-53,8.1],[x+1,d-7,8.1],[x-1,d-7,8.1],74);
 for(const y of [d-52,d-28,d-7])quad([1-w,y,8.1],[w-1,y,8.1],[w-1,y+1,8.1],[1-w,y+1,8.1],73);
 const copper=tilePaint(247);
 for(let x=16-w;x<w;x+=32)for(const y of [d-40,d-16]){
  const point=(i,j)=>{
   const a=i*Math.PI/8,b=j*Math.PI/10,r=9*Math.cos(b);
   return [x+r*Math.cos(a),y+r*Math.sin(a),8+7*Math.sin(b)];
  };
  for(let i=0;i<16;i++)for(let j=0;j<5;j++){
   const paint=(u,v,z)=>copper((u-x)*.61-1,(v-y)*.61+2,6+(z-8)*.82);
   quad(point(i,j),point(i+1,j),point(i+1,j+1),point(i,j+1),paint);
  }
 }
 for(let y=-d+(posts?24:8);y<=d-56;y+=32){
  const roof=[[y-8,15],[y-8,21],[y-6,25],[y-2,28],[y+2,28],[y+6,25],[y+8,21],[y+8,15]];
  extrusion(shape,10-w,w-10,roof,[228,226,225,224,225,226,68],68);
  const rib=roof.map(([v,z])=>[v,z+.35]);
  for(let x=10-w;x<=w-11;x+=7.5)extrusion(shape,x,x+1,rib,68,69);
 }
 if(posts)for(const x of [7-w,w-7])shape.frustum(x,18-d,5,16,x,18-d,3,26,[74,73,68,69],67);
 return shape;
}
function concourse(){
 const shape=model();
 for(const x of [-32,32])capsule(shape,x,x,15.9,[0,12,14,16],[188,226,20],20);
 capsule(shape,-32,32,15.9,[16,22,24,28],[188,226,19],17);
 capsule(shape,-32,32,16,[28,29.5],[187],whiteRoof);
 return shape;
}
function works(rows){
 const shape=model(),{frustum,quad}=shape;
 capsule(shape,-32,8,15,[80,86,91,95,98],[27,11,10,25],steelRoof);
 const extra=16*(rows.length-7);
 for(let z=98;z<98+extra;z+=16) capsule(shape,-32,8,15,[z,z+12,z+16],[27,25],steelRoof);
 // Two inclined braces connect the lower machinery to the overhang.
 extrusion(shape,-47,46,[[-14,69],[-14,78],[-8,80],[8,80],[14,78],[14,69]],[27,25,steelRoof,25,27],26);
 frustum(-32,0,14,0,-32,0,12,69,[147,26,27,146],steelRoof);
 frustum(3,0,12,0,3,0,10,30,[146,26,27,146],steelRoof);
 frustum(0,0,6,30,0,0,6,69,[27,228,225,26]);
 for(const side of [-1,1]){
  const y=side*8;
  frustum(10,y,3,24,19,y,3,38,[75,73,68,69]);
  frustum(19,y,3,38,39,y,3,69,[229,228,225,226]);
 }
 for(const z of [42,52,62])frustum(-32,0,13,z,-32,0,14,z+4,[108,106,104,107],105);
 // A single bent pipe runs along the crown. Carry the highlight over
 // the elbows rather than wrapping a picture of the pipe around the roof.
 const path=[[-43,18,0],[-43,26,0],[-41,30,.75],[-37,32,Math.PI/2],[-1,32,Math.PI/2],[3,30,2.39],[5,26,Math.PI],[5,18,Math.PI]];
 const pipe=([x,z,a],j)=>{
  const b=j*Math.PI/6;
  return [x-3*Math.cos(a)*Math.cos(b),-5+3*Math.sin(b),80+extra+z+3*Math.sin(a)*Math.cos(b)];
 };
 for(let i=1;i<path.length;i++)for(let j=0;j<12;j++){
  const a=path[i-1],b=path[i];
  quad(pipe(a,j),pipe(b,j),pipe(b,j+1),pipe(a,j+1),[55,105,106,107,108,109,110,109,108,107,106,104][j]);
 }
 for(const x of [-43,5])frustum(x,-5,4,98+extra,x,-5,4,100+extra,146,27);
 return shape;
}
function redBays(){
 const shape=model(),{quad}=shape;
 // Three red headers over the two drive-through openings. Leave the
 // original road tiles below the doors available for picking.
 extrusion(shape,-48,1,[[-32,0],[-32,32],[32,32],[32,0]],[26,26,26],27);
 for(const y of [-16,16])quad([1.1,y-12,4],[1.1,y+12,4],[1.1,y+12,30],[1.1,y-12,30],147);
 for(const y of [-32,0,32]){
  extrusion(shape,0,40,[[y-2,0],[y-2,32],[y+2,32],[y+2,0]],[25,24,steelRoof],26);
  extrusion(shape,-14,48,[[y-6,32],[y-6,39],[y+6,39],[y+6,32]],[183,36,181],183);
  for(const d of [-4,0,4])quad([48.1,y+d-1,32],[48.1,y+d+1,32],[48.1,y+d+1,38],[48.1,y+d-1,38],244);
 }
 extrusion(shape,-17,-3,[[-38,32],[-38,40],[38,40],[38,32]],[183,35,181],183);
 extrusion(shape,-48,-17,[[-32,32],[-32,40],[32,40],[32,32]],[182,36,181],183);
 extrusion(shape,-39,-29,[[-19,40],[-13,44],[-6,46],[6,46],[13,44],[19,40]],16,86);
 return shape;
}
function terraces(){
 const shape=model(),profile=[[-46,0]],paints=[];
 // Four rows of curved glazing on each slope, separated by five continuous ribs.
 for(let i=0;i<4;i++){
  const y=-46+10*i,z=34+16*i;
  profile.push([y,z],[y,z+6],[y+1,z+9],[y+3,z+11],[y+5,z+12],[y+10,z+12]);
  paints.push(i?79:masonry,9,8,7,6,limestone);
 }
 profile.push([6,94],...profile.slice(0,-1).reverse().map(([y,z])=>[-y,z]));
 paints.push(limestone,...paints.slice().reverse());
 extrusion(shape,-47,31,profile,paints,85);
 const ribs=[[-48,0]];
 for(let i=0;i<4;i++)ribs.push([-48+i*10,48+i*16],[-38+i*10,48+i*16]);
 ribs.push([8,96],...ribs.slice(0,-1).reverse().map(([y,z])=>[-y,z]));
 for(let x=-48;x<=28;x+=19)extrusion(shape,x,x+4,ribs,limestone,83);
 return shape;
}
function senateBase(){
 const shape=model(),{quad}=shape;
 // Unbroken bays from the inner arcade, outside ribbon and drum. Wrap
 // each around the curve rather than projecting across the courtyard.
 const arcade=detailSheet(8,16,(x,y)=>art[780*3185+(10+y)*65+16+x]);
 const ribbon=detailSheet(7,14,(x,y)=>art[775*3185+(18+y)*65+34+x]);
 const glazing=detailSheet(7,10,(x,y)=>art[753*3185+(21+y)*65+38+x]);
 function bay(a,b,Z,sample,w,h){
  quad(a,b,[b[0],b[1],Z],[a[0],a[1],Z],[sample(0,h),sample(w,h),sample(w,0),sample(0,0)]);
 }
 // Carry the plinth under the stepped block and leave the approach road
 // between the two curved wings. Their end faces align with the lot edge.
 function drum(x,rx,ry,z,Z,color,cap){
  const p=(i,h)=>[x+rx*Math.cos(i*Math.PI/24),ry*Math.sin(i*Math.PI/24),h];
  for(let i=0;i<48;i++){
   quad(p(i,z),p(i+1,z),p(i+1,Z),p(i,Z),typeof color==='function'?color(i):color);
   if(cap)quad([x,0,Z],p(i,Z),p(i+1,Z),[x,0,Z],cap);
  }
 }
 const top=limestone;
 drum(-23,68,74,0,14,i=>i%2?85:84);
 drum(-23,70,76,14,16,80,top);
 for(const s of [-1,1]){
  const p=(i,r,z)=>[80-r*Math.cos(i*Math.PI/32),s*(28+r*Math.sin(i*Math.PI/32)),z];
  for(let i=0;i<16;i++){
   bay(p(i,52,0),p(i+1,52,0),20,arcade,8,16);
   const [x,y]=p(i,51.9,0);
   shape.frustum(x,y,.55,0,x,y,.55,20,[84,84,82,83],80);
   bay(p(i,82,0),p(i+1,82,0),20,ribbon,7,14);
   for(const r of [52,82])quad(p(i,r,20),p(i+1,r,20),p(i+1,r,21),p(i,r,21),80);
   quad(p(i,52,21),p(i,82,21),p(i+1,82,21),p(i+1,52,21),top);
  }
  quad(p(0,52,0),p(0,82,0),p(0,82,21),p(0,52,21),85);
  for(let y=80;y<110;y+=5){
   bay([80,s*y,0],[80,s*(y+5),0],20,ribbon,7,14);
   shape.frustum(80,s*y,.55,0,80,s*y,.55,20,83,80);
  }
  quad(p(16,52,20),p(16,82,20),p(16,82,21),p(16,52,21),80);
  // Continue the arcade to the two gateposts, leaving the road open.
  const gate=v=>[56-(v-16)*.8,s*v,0];
  for(let y=16;y<52;y+=6){
   const a=gate(y),b=gate(y+6);
   bay(a,b,17,arcade,8,16);
   quad([a[0],a[1],17],[b[0],b[1],17],[20,b[1],16.2],[20,a[1],16.2],top);
  }
 }
 // The drum and its stepped shoulders nest against the east end of the terraces.
 for(const s of [-1,1])for(let i=0;i<4;i++){
  const y=s*(29-4*i),z=26+10*i;
  shape.frustum(5,y,5,16,5,y,5,z,[147,27,146,147],23);
 }
 drum(22,23,21,16,56,i=>i<6||i>=42?86:masonry);
 const pane=i=>[22+23.2*Math.cos(i*Math.PI/24),21.2*Math.sin(i*Math.PI/24),16];
 for(let i=-6;i<6;i+=2)bay(pane(i),pane(i+2),56,glazing,7,10);
 drum(22,24,22,56,58,78,top);
 drum(22,16,15,58,62,133);
 drum(22,17,16,62,64,81,top);
 const dome=(i,j)=>{
  const a=i*Math.PI/12,b=j*Math.PI/10,r=9*Math.cos(b);
  return [22+r*Math.cos(a),r*Math.sin(a),64+8*Math.sin(b)];
 };
 for(let i=0;i<24;i++)for(let j=0;j<5;j++)quad(dome(i,j),dome(i+1,j),dome(i+1,j+1),dome(i,j+1),[27,25,22,19,17][j]);
 for(const s of [-1,1]){
  const y=15*s;
  shape.frustum(56,y,4.5,0,56,y,3.5,14,[83,84,81,84],limestone);
  extrusion(shape,48,61,[[10*s,13],[10*s,18],[22*s,22],[25*s,22],[25*s,13]],
   [82,top,top,82],81);
 }
 extrusion(shape,40,60,[[-12,11],[-12,18],[12,18],[12,11]],[83,top,83],84);
 for(const y of [-9,9])shape.frustum(22,y,1.4,64,22,y,.65,80,[26,27,24,25],21);
 return shape;
}
function arboretum(rows){
 const shape=model(),view=composite(rows.map(row=>row.flatMap((t,i)=>i%3===2?[t,0]:[t])),4);
 const {front}=facade(view,112,120);
 for(const y of [-36,-12,12,36]){
  const section=[[y-12,0],[y-12,20],[y-8,23],[y,24],[y+8,23],[y+12,20],[y+12,0]];
  extrusion(shape,-48,48,section,[108,greenRoof,greenRoof,greenRoof,greenRoof,108],(x,v,h)=>front(48,v,h));
  shape.quad([-48,y-12,20],[-48,y-11,21],[48,y-11,21],[48,y-12,20],97);
 }
 extrusion(shape,-10,10,[[-64,0],[-32,35],[-12,36],[12,36],[32,35],[64,0]],violetRoof,156);
 extrusion(shape,-11,11,[[-12,35],[-12,54],[-10,59],[-6,62],[0,63],[6,62],[10,59],[12,54],[12,35]], [156,violetRoof,151,149,150,151,violetRoof,155],(x,y,z)=>front(11,y,z));
 return shape;
}
function rotunda(rows){
 const shape=model(),{quad}=shape,view=domePaint(rows);
 const extra=(rows.length-6)*16,x=-15,y=11;
 // The upper sprite has a 150px gold cap, offset 26px from the tile
 // square's center. The drum and its entrance use that same center.
 // Below the far silhouette the original view contains the rim, not gold.
 // Mirror that section from the visible half instead of stretching the rim.
 const skin=(u,v,h)=>view(102+.94*(u-x-v+y),160+extra-h+Math.abs(u-x+v-y)*.43);
 const profile=[[0,0],[49,0,87],[49,3,86],[48,3,83],[48,18+extra,228],[54,18+extra,158],
  [55,20+extra,157],[55,38+extra,159],[56,40+extra,156],[56,43+extra,154],[52,43+extra,152]];
 for(let i=1;i<=24;i++){
  const a=i*Math.PI/48;
  profile.push([52*Math.cos(a),43+extra+37*Math.sin(a),skin]);
 }
 rings(shape,x,y,profile,96);
 for(let i=0;i<48;i++){
  const point=(j,z)=>[x+48.1*Math.cos(j*Math.PI/24),y+48.1*Math.sin(j*Math.PI/24),z];
  quad(point(i,3),point(i+.44,3),point(i+.44,18+extra),point(i,18+extra),i%2?84:86);
 }
 // Close the ceiling behind the glazing at each storey of the drum.
 for(let z=18;z<=18+extra;z+=16){
  rings(shape,x,y,[[0,z],[48,z,86]]);
  if(z<18+extra)rings(shape,x,y,[[48,z-2],[50,z,157],[50,z+1,154],[48,z+1,157]]);
 }
 for(let k=0;k<4;k++){
  const pt=(u,v,h)=>{const [a,b]=turnXY(u,v,k);return [x+a,y+b,h]};
  if(k!==0){
   for(const s of [-1,1]){
    const p=(u,z)=>pt(s*u,58-u/8,z+extra);
    quad(p(0,8),p(8,17),p(8,40),p(0,47),s>0?72:70);
    quad(p(8,17),pt(s*8,46,17+extra),pt(s*8,46,40+extra),p(8,40),75);
    quad(p(0,8),pt(0,46,8+extra),pt(s*8,46,17+extra),p(8,17),74);
    quad(p(0,47),p(8,40),pt(s*8,50,40+extra),pt(0,50,47+extra),68);
   }
   continue;
  }
  for(const sign of [-1,1]){
   const a=sign*6,b=sign*27,h=extra+41;
   const front=[pt(a,56,0),pt(b*.83,56,0),pt(b,61,h),pt(a,61,h)];
   quad(...front,bedding,.54);
   quad(front[3],front[2],pt(b,46,h),pt(a,46,h),68);
   quad(pt(a,38,0),front[0],front[3],pt(a,46,h),75);
   quad(pt(b*.83,38,0),front[1],front[2],pt(b,46,h),75);
  }
  const [u,v]=pt(0,57,0);
  rings(shape,u,v,[[6,0],[6,3,32],[5,3,35],[5,37+extra,9],[6,37+extra,34],
   [6,41+extra,32],[4,43+extra,33],[0,43+extra,31]],16);
 }
 return shape;
}
function spirePodium(rows){
 const shape=model(),{quad}=shape;
 rings(shape,0,0,[[39,0],[39,3,74],[38,3,70],[38,14,72],[36,16,68],[0,16,69]]);
 for(let k=0;k<4;k++){
  // A missing glazed wing does not imply a missing diagonal fin.
  const point=(i,j)=>{
   const a=i*Math.PI/20,b=j*Math.PI/24;
   return [...turnXY(27*Math.cos(a),34+13*Math.sin(a)*Math.cos(b),k),21*Math.sin(a)*Math.sin(b)];
  };
  if(rows[0][[14,4,1,11][k]])for(let i=0;i<20;i++)for(let j=0;j<24;j++){
   const shine=Math.hypot((i-9)/10,(j-7)/9);
   const c=k===0||k===3?Math.min(229,224+Math.round(shine*4)):Math.min(229,227+Math.floor(shine*2));
   quad(point(i,j),point(i+1,j),point(i+1,j+1),point(i,j+1),c);
  }
  const corner=[15,12,0,3][k];
  const rise=rows[2][corner]?42:rows[1][corner]?30:0;
  if(!rise)continue;
  const edge=(i,side)=>{
   const a=i*Math.PI/24,u=41+14*Math.cos(a),v=side*2;
   return [...turnXY(u+v,u-v,k),rise*Math.sin(a)];
  };
  for(let i=0;i<24;i++){
   for(const s of [-1,1]){
    const a=edge(i,s),b=edge(i+1,s);
    quad([a[0],a[1],0],[b[0],b[1],0],b,a,107);
   }
   quad(edge(i,-1),edge(i+1,-1),edge(i+1,1),edge(i,1),105);
  }
 }
 return shape;
}
function blueVault([[t]]){
 const shape=model(),{quad}=shape,cross=t===481||t===489;
 const pt=(u,v,z)=>cross?[v,u,z]:[u,v,z];
 const curve=(u,i,r)=>pt(u,r*Math.cos(i*Math.PI/16),6+r*Math.sin(i*Math.PI/16));
 for(let i=0;i<16;i++){
  const c=[134,133,132,131,130,10,9,8,7,8,9,10,131,132,133,134][i];
  quad(curve(-16,i,10),curve(16,i,10),curve(16,i+1,10),curve(-16,i+1,10),c);
  if(t===489)for(const x of [-9,7])quad(curve(x,i,10.5),curve(x+2,i,10.5),curve(x+2,i+1,10.5),curve(x,i+1,10.5),i<8?70:68);
  for(const x of [-16,16])quad(curve(x,i,10),curve(x,i+1,10),curve(x,i+1,7),curve(x,i,7),26);
 }
 for(const s of [-1,1]){
  for(const r of [7*s,10*s])quad(pt(-16,r,0),pt(16,r,0),pt(16,r,6),pt(-16,r,6),25);
  quad(pt(-16,0,0),pt(16,0,0),pt(16,s*10,0),pt(-16,s*10,0),26);
 }
 return shape;
}
function landing([[t]]){
 const shape=model(),{frustum,quad}=shape;
 if(t===142){
  extrusion(shape,-16,16,[[-16,0],[-16,13],[16,13],[16,0]],[74,bedding,73],75);
  extrusion(shape,-7,7,[[-16,0],[-16,15],[16,15],[16,0]],[10,8,10],10);
 }else if(t===159){
  for(const z of [0,8]){
   frustum(0,0,14,z,0,0,16,z+5,[27,229,105,108]);
   frustum(0,0,16,z+5,0,0,16,z+8,[147,26,27,87],slateRoof);
  }
 }else if(t===226){
  frustum(0,0,16,0,0,0,16,4,24,whiteRoof);
  capsule(shape,-9,9,6,[4,12,14],[11,22],whiteRoof);
 }else if(t===717||t===718){
  const side=t===717?-1:1;
  for(const x of [-14,13])frustum(x,14*side,1,0,x,14*side,1,6,27);
  extrusion(shape,-16,16,[[9*side,3],[9*side,7],[16*side,10],[16*side,3]],[24,whiteRoof,26],26);
 }else if(t===469||t===413){
  extrusion(shape,-16,16,[[-16,0],[-16,16],[t===413?-12:-9,16],[t===413?8:-9,0]],26,24);
 }else if(t===751){
  rings(shape,0,0,[[15,0],[15,3,84],[9,3,67],[8,7,24],[5,10,20],[0,11,18]],24);
  for(const x of [-10,0,10])frustum(x,0,1.5,3,x,0,.4,16,84);
 }else{
  frustum(0,0,16,0,0,0,16,16,[87,86,84,85],steelRoof);
  for(const s of [-1,1])for(const z of [1,13])quad([-16,16.1*s,z],[16,16.1*s,z],[16,16.1*s,z+2],[-16,16.1*s,z+2],26);
 }
 return shape;
}
// The shorter lanterns omit the pedestal and sometimes the white tip.
// The tall version repeats its two-storey light rather than stretching it.
function lantern(rows){
 const shape=model(),{quad}=shape,h=16*rows.length,tip=rows.at(-1)[0]===884;
 const shoulder=h-(tip?18:8);
 const profile=[[10,0]];
 for(let z=shoulder%32;z<shoulder;z+=32){
  if(z>0)profile.push([10,z,22]);
  profile.push([12,z,109],[12,z+2,33],[10,z+5,106]);
 }
 profile.push([10,shoulder,21],[9,shoulder+3,109],[8,shoulder+4,33],[7,h-3,18],[4,h-1,17],[0,h,16]);
 rings(shape,0,0,profile,24);
 for(let k=0;k<4;k++)for(let i=0;i<8;i++){
  const point=(j,u,v)=>{
   const a=j*Math.PI/16;
   return [...turnXY((u===0?5:10+u*Math.cos(a)),v,k),Math.pow(Math.sin(a),3)*(h-4)];
  };
  for(const s of [-1,1]){
   const p=(j,u)=>point(j,u,s*(u===6?0:3));
   quad(p(i,0),p(i,5),p(i+1,5),p(i+1,0),109);
   quad(p(i,5),p(i,6),p(i+1,6),p(i+1,5),s>0?106:108);
  }
 }
 return shape;
}
// Larger gardens are built in alternating one-tile strips. A violet strip
// carries the arch and buttresses, a green one carries a lower lantern.
function gardenStrip([[t]]){
 const shape=model(),{quad}=shape,arch=t===393;
 function greenhouse(y,h,r,paint){
  const profile=[[y-r,0],[y-r,h-5],[y-r*.75,h-2],[y,h],[y+r*.75,h-2],[y+r,h-5],[y+r,0]];
  extrusion(shape,-16,16,profile,[108,paint,paint,paint,paint,108],26);
  for(const x of [-16.08,16.08])for(let u=y-r+2;u<y+r-2;u+=6){
   const right=Math.min(u+5,y+r-1);
   for(let z=2;z<h-6;z+=10){
    const high=Math.min(z+9,h-6);
    quad([x,u,z],[x,right,z],[x,right,high],[x,u,high],x>0?228:229);
   }
  }
 }
 for(const y of [-36,-12,12,36])greenhouse(y,24,12,greenRoof);
 if(arch)extrusion(shape,-11,11,[[-64,0],[-42,34],[-12,36],[12,36],[42,34],[64,0]],violetRoof,156);
 greenhouse(0,arch?63:42,11,arch?violetRoof:greenRoof);
 return shape;
}
function furnaceBank(rows){
 const shape=model(),{quad,frustum}=shape,depth=rows[0].length/3;
 // Use a clean patch of the terracotta panel, clear of the broken edges.
 const panel=tilePaint(672);
 // A common spine passes through every bank, with the stacks opening
 // onto it. The short plant has no intermediate banks.
 const end=16*depth;
 extrusion(shape,-12,12,[[12-end,0],[12-end,44],[end-12,44],[end-12,0]],[26,steelRoof,26],26);
 for(let j=0;j<depth;j++){
  if(rows[2][3*j+1]!==698&&rows[2][3*j+1]!==673)continue;
  const y=16+32*j-end;
  const red=(u,v)=>panel(u*.10-4,(v-y)*.16+5,11);
  extrusion(shape,-25,25,[[y-24,0],[y-24,43],[y,43],[y+24,43],[y+24,0]],[87,red,steelRoof,87],27);
  for(const s of [-1,1]){
   for(let i=0;i<12;i++){
    const point=(a,z)=>[s*(25+22*Math.sin(a*Math.PI/12)),y+24*Math.cos(a*Math.PI/12),z];
    const top=a=>21+10*Math.sin(a*Math.PI/12);
    quad(point(i,0),point(i+1,0),point(i+1,top(i+1)),point(i,top(i)),i===0||i===11?27:224+Math.floor(i/2));
    quad(point(i,top(i)),point(i+1,top(i+1)),point(i+1,43),point(i,43),87);
    quad([s*25,y,43.1],point(i,43),point(i+1,43),[s*25,y,43.1],red);
   }
   frustum(34*s,y-17,6,35,34*s,y-17,6,44,182,36);
  }
  const rim=rows[3][3*j+1]===675?70:64;
  rings(shape,0,y-8,[[14,44],[12,52,147],[12,rim-5,244],[14,rim,87],[12,rim,85],[10,46,244],[0,46,244]],32);
  frustum(0,y+19,12,43,0,y+19,12,51,87);
  frustum(0,y+19,14,51,0,y+19,1,59,[21,22,18,19],17);
  if(j+3===depth){
   // The last hall ends in a glazed entrance, not another pipe span.
   for(let i=0;i<24;i++){
    const pt=(a,z)=>[6+23*Math.cos(a*Math.PI/24),y+22+35*Math.sin(a*Math.PI/24),z];
    quad(pt(i,0),pt(i+1,0),pt(i+1,23),pt(i,23),224+Math.floor(i/4));
    quad(pt(i,23),pt(i+1,23),pt(i+1,42),pt(i,42),87);
    quad([6,y+22,42],pt(i,42),pt(i+1,42),[6,y+22,42],steelRoof);
   }
  }
  if(j+3<depth)for(let i=0;i<16;i++){
   const p=(a,v)=>[5*Math.cos(a*Math.PI/8),v,48+5*Math.sin(a*Math.PI/8)];
   quad(p(i,y+23),p(i+1,y+23),p(i+1,y+81),p(i,y+81),[87,86,85,145,85,86,87,244][i%8]);
  }
 }
 return shape;
}
function terminalWing(rows){
 const shape=model(),{quad,frustum}=shape,half=rows[0].length*16;
 extrusion(shape,-half,half,[[-15,0],[-15,77],[-13,80],[13,80],[15,77],[15,0]],[27,24,steelRoof,24,27],26);
 for(let x=96-half;x<half-32;x+=128){
  capsule(shape,x-48,x+48,12,[80,88,93],[26,24],steelRoof);
  for(const a of [x-38,x,x+38])frustum(a,0,5,93,a,0,8,102,73,69);
  for(const s of [-1,1]){
   for(const d of [14,24,34,44]){
    const u=x+d*s;
    quad([u-3,15.2,0],[u+3,15.2,0],[u+3,15.2,17+d*.55],[u-3,15.2,17+d*.55],225);
   }
   for(const z of [54,57])quad([x,15.2,z],[x+s*64,15.2,z],[x+s*64,15.2,z+3],[x,15.2,z+3],z===54?73:69);
   const arch=(j,r)=>[x+s*r*Math.cos(j*Math.PI/16),16.2,69+r*Math.sin(j*Math.PI/16)];
   for(let j=0;j<8;j++)quad(arch(j,3),arch(j,10),arch(j+1,10),arch(j+1,3),71);
   quad([x+s*3,16.2,63],[x+s*10,16.2,63],[x+s*10,16.2,69],[x+s*3,16.2,69],71);
  }
  quad([x-9,15.3,0],[x+9,15.3,0],[x+9,15.3,20],[x-9,15.3,20],224);
 }
 return shape;
}
function watchtower(){
 const shape=model(),{quad,frustum}=shape;
 frustum(0,-16,13,0,0,-16,13,110,[147,27,26,147]);
 for(let k=0;k<4;k++){
  const p=(u,z)=>{const [x,y]=turnXY(u,-13.2,k);return [x,y-16,z]};
  quad(p(-5,86),p(5,86),p(11,110),p(-11,110),k%2?11:8);
 }
 frustum(0,-16,15,110,0,-16,16,112,147,steelRoof);
 extrusion(shape,-10,10,[[-5,64],[-5,70],[28,67],[28,65],[0,64]],[26,steelRoof,26,27],26);
 return shape;
}
function approach(rows){
 const shape=model(),offset=rows.length===2?16:0;
 if(offset){
  extrusion(shape,-30,30,[[-32,0],[-32,10],[-8,10],[0,5],[0,0]],[26,steelRoof,20,24],26);
  for(const x of [-14,0,14])shape.frustum(x,-10,2,10,x,-31,1,25,[74,72,68,66],68);
 }
 for(const s of [-1,1]){
  const paint=tilePaint(s<0?354:355);
  extrusion(shape,16*s-16,16*s+16,[[offset-16,0],[offset-16,5],[offset+16,1],[offset+16,0]],
   [24,(x,y,z)=>paint(x-16*s,y-offset,z),24],26);
 }
 return shape;
}
// The two cross-links are suspended between adjacent works at different
// heights. Never fill the air between them with a solid foundation.
function crossLink([[t]]){
 const shape=model(),h=t===400?2:0;
 extrusion(shape,-6,6,[[-16,h],[-16,h+5],[16,h+5],[16,h]],[26,steelRoof,26],26);
 shape.quad([-6,-16,h],[6,-16,h],[6,16,h],[-6,16,h],27);
 return shape;
}
function plinth(rows){
 const shape=model(),h=16*rows.length;
 shape.frustum(0,0,16,0,0,0,16,h-2,[87,86,84,85]);
 shape.frustum(0,0,16,h-2,0,0,16,h,26,masonry);
 if(rows[0][0]===590)for(const z of [0,16]){
  extrusion(shape,-16,16,[[13,z],[13,z+12],[16.2,z+12],[16.2,z]],[27,25,225],26);
 }
 return shape;
}
function roofSlats(){
 const shape=model();
 shape.frustum(0,0,15,0,0,0,15,12,[135,133,131,135],131);
 for(let x=-12;x<=12;x+=4){
  shape.quad([x,-14,12],[x+2,-14,12],[x+2,14,12],[x,14,12],135);
  shape.quad([x,-15.1,3],[x+2,-15.1,3],[x+2,-15.1,10],[x,-15.1,10],130);
 }
 return shape;
}
function plainBlock(){
 const shape=model();shape.frustum(0,0,16,0,0,0,16,32,[27,27,25,25],87);return shape;
}
function portWall([[t]]){return authored(`port-wall-${t===496?488:t}`)}
function portFin(){return authored('port-fin')}
function portDish([[t]]){return authored(`port-dish-${t}`)}
function portWedge([[t]]){
 const shape=model(),s=t===498?1:-1;
 shape.frustum(s*14,0,14,0,-s*8,0,5,12,27,steelRoof);return shape;
}

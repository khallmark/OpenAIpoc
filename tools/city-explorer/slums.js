function fortress([[t]]){
 ids.add(t);
 return authored(`fortress-${t}`,{tile:(u,v)=>[8+80*(t%32)+u,8+64*(t>>5)+v]});
}
function serviceRoof([[t]]){
 const shape=model(),{frustum,quad}=shape,paint=tilePaint(t);
 frustum(0,0,16,0,0,0,16,3,85,paint);
 if(t===205){
  frustum(0,0,9,3,0,0,9,13,[147,87,27,146]);
  frustum(0,0,9,13,0,0,12,15,26,paint);
  for(const y of [-9.1,9.1])quad([-4,y,6],[4,y,6],[4,y,10],[-4,y,10],107);
 }else if(t===207){
  frustum(0,0,9,3,0,0,9,9,[147,87,27,146]);
  for(const s of [-1,1]){
   quad([0,-12,16],[0,12,16],[s*12,12,8],[s*12,-12,8],s>0?paint:(x,y,h)=>paint(-x,-y,h));
   for(const y of [-9,9])quad([0,y,9],[s*9,y,9],[s*9,y,10],[0,y,16],146);
  }
 }else{
  const point=(s,j)=>[...turnXY(s,6*Math.cos(j*Math.PI/10),202-t),3+5*Math.sin(j*Math.PI/10)];
  const back=(x,y,z)=>paint(-x,-y,z);
  for(let j=0;j<10;j++){
   quad(point(-10,j),point(10,j),point(10,j+1),point(-10,j+1),(j<5)===(t===202)?paint:back);
   for(const s of [-10,10]){
    const center=[...turnXY(s,0,202-t),3];
    quad(center,point(s,j),point(s,j+1),center,86);
   }
  }
 }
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
// Two narrow window bands per floor. The straight portions meet the corner
// arcs tangentially. Only the cap carries the gravel, never the damaged top
// painted into an intermediate floor.
function bandedTower([[t]]){
 const shape=model(),{quad}=shape,cap=t===195;
 for(let k=0;k<4;k++){
  const wall=elevation(t,k),point=(i,r,z)=>{
   const angle=i*Math.PI/12;
   const u=i<0?-9:9+(r-9)*Math.sin(angle),v=i<0?-r:-9-(r-9)*Math.cos(angle);
   return [...turnXY(u,v,k),z];
  };
  for(let i=-1;i<6;i++){
   for(let z=0;z<(cap?8:16);z+=8){
    const levels=[[0,15],[1,15,87],[2,16,84],[6,16,wall],[7,15,83],[8,15,85]];
    for(let j=1;j<levels.length;j++){
     const [a,r]=levels[j-1],[b,R,paint]=levels[j];
     quad(point(i,r,z+a),point(i+1,r,z+a),point(i+1,R,z+b),point(i,R,z+b),paint);
    }
   }
   const h=cap?8:16;
   quad([0,0,h],point(i,15,h),point(i+1,15,h),[0,0,h],cap?tilePaint(t):84);
  }
 }
 return shape;
}

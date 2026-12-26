// Edges in the original view project to (x-y, (x+y)/2-z). A ring of radius
// r therefore spans 2*sqrt(2)*r pixels, not two whole collision tiles.
function rings({quad},x,y,profile,steps=48){
 for(let i=0;i<steps;i++){
  const point=(j,r,h)=>[x+r*Math.cos(j*2*Math.PI/steps),y+r*Math.sin(j*2*Math.PI/steps),h];
  const light=.9+.1*Math.sin(2*Math.PI*(i+.5)/steps);
  for(let j=1;j<profile.length;j++){
   const [r,h]=profile[j-1],[R,H,paint]=profile[j];
   quad(point(i,r,h),point(i+1,r,h),point(i+1,R,H),point(i,R,H),paint,typeof paint==='number'?light:1);
  }
 }
}
for(let p=10000;p<layout.length;p++){
 const t=layout[p];
 if(t===824&&layout[p-202]===832){
  let h=1;
  while(layout[p+10000*h]===835)h++;
  if(layout[p+10000*(h+3)]===868)rebuild(p-302,4,4,h+4,rotunda,v=>v>=824&&v<=874);
 }
 if(t===466&&layout[p+10000]===441)rebuild(p-101,4,4,3,spirePodium,v=>v>=442&&v<=466);
}

for(let p=10000;p<layout.length;p++){
 const t=layout[p];if(!t||replaced.has(p))continue;
 if(t===889||t===887||t===885){
  let q=p+10000;
  while(layout[q]>=884&&layout[q]<=889)q+=10000;
  if(layout[q-10000]===884||layout[q-10000]===885)rebuild(p,1,1,(q-p)/10000,lantern);
 }
 if(t===393&&layout[p+300]===392||t===397&&layout[p+300]===394)
  rebuild(p,1,4,4,gardenStrip,v=>v===356||v===357||v>=370&&v<=397);
 if(t===688&&layout[p+20000]===694){
  let q=p+301;
  while(layout[q]===678)q+=300;
  if(layout[q]===659)rebuild(p,3,1+(q-p-1)/100,layout[q+39800]===676?5:4,furnaceBank,v=>debris(v)||v>=657&&v<=702);
 }
 if(t===516&&layout[p+60000]===507)rebuild(p,1,2,7,watchtower,v=>v>=507&&v<=516&&v!==509);
 if(t===552&&layout[p+1]===559){
  let q=p+1;
  while(layout[q]===559&&layout[q+3]===562)q+=4;
  if(layout[q]===563)rebuild(p,q-p+1,1,7,terminalWing,v=>v>=517&&v<=563);
 }
 if(t===354&&layout[p+1]===355){
  if(layout[p-100]===351&&!replaced.has(p-100))rebuild(p-100,2,2,2,approach,v=>v>=344&&v<=355);
  else rebuild(p,2,1,1,approach);
 }
 if(t===590&&layout[p+10000]===585)rebuild(p,1,1,2,plinth);
}
const singleCells=new Map();
for(const t of [195,196])singleCells.set(t,bandedTower);
for(const t of [146,147,156,157])singleCells.set(t,piers);
for(const t of [481,483,489,491])singleCells.set(t,blueVault);
for(const t of [400,409])singleCells.set(t,crossLink);
for(const t of [142,159,226,413,469,607,717,718,751])singleCells.set(t,landing);
for(let p=10000;p<layout.length;p++){
 if(replaced.has(p)||!isPart(p))continue;
 const t=layout[p],build=singleCells.get(t);
 if(build)rebuild(p,1,1,1,build);
 if(t===356||t===357||t===363){
  let q=p+10000;
  while(!replaced.has(q)&&[356,357,363].includes(layout[q]))q+=10000;
  rebuild(p,1,1,(q-p)/10000,plinth);
 }
}

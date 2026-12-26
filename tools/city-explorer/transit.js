// CITYMAP.DAT orders the six track flags N, E, S, W, up, down. A transfer
// floor permits all directions; the neighboring track determines its sockets.
const track=TUBE_PORTS,delta=[-100,1,100,-1];
function incoming(p){
 let mask=0;
 for(let k=0;k<4;k++)if(track[layout[p+delta[k]]-72]&(1<<((k+2)%4)))mask|=1<<k;
 return mask;
}
function flutedPost(shape,r,lo,hi){
 const metal=[87,189,75,69,71,18,75,73,18,19,69,74,75,87,194,87];
 const point=(i,z)=>[r*Math.cos(i*Math.PI/8),r*Math.sin(i*Math.PI/8),z];
 for(let i=0;i<16;i++)shape.quad(point(i,lo),point(i+1,lo),point(i+1,hi),point(i,hi),metal[i]);
}
// The tubes, their junctions and the transfer towers are kits in models/city-tubes.glb. A tile
// still has one shape, put together from the parts of its own connections.
const sides='nesw';
function junction(ports,up){
 const shape=authored('tube-junction');
 for(let k=0;k<4;k++)append(shape,authored(`tube-${ports&(1<<k)?'arm':'sill'}-${sides[k]}`));
 return up?shape:append(shape,authored('tube-cap'));
}
const transferSkin=stack(90,89,88);
function transfer(code){
 const shape=authored('tower',{tower:transferSkin});
 for(let i=0;i<12;i++)if(code&(1<<i))append(shape,authored(`tower-dock-${sides[i%4]}`),0,16*(i>>2));
 return shape;
}
const stations=new Map(),tracks=new Map(),towers=[],tubes=[],posts=[],walks=[];
// The open suspension walks of the industrial district.
const walkways=[209,210].map(t=>authored(`catwalk-${t}`,{tile:stack(t)}));
for(let p=0;p<layout.length;p++){
 const t=layout[p];
 if(t===209||t===210)walks.push(place(walkways[t-209],p));
 else if(t===90&&layout[p+10000]===89&&layout[p+20000]===88){
  const code=incoming(p)|(incoming(p+10000)<<4)|(incoming(p+20000)<<8);
  if(!stations.has(code))stations.set(code,clad(transfer(code)));
  towers.push(place(stations.get(code),p,0,3));
 }else if(t>=72&&t<=87){
  // An incoming dead end still needs a visible sleeve, even if the original
  // scenery lacks a reciprocal walk flag. Never change the route data.
  const ports=track[t-72]|incoming(p);
  if(!tracks.has(ports)){
   const straight={5:'tube-ns',10:'tube-ew',48:'tube-lift'}[ports];
   tracks.set(ports,straight?authored(straight):junction(ports,ports&16));
  }
  tubes.push(place(tracks.get(ports),p));
 }else if(t>=91&&t<=93){
  const shape=model();
  const gap=!layout[p+10000]&&track[layout[p+20000]-72];
  const above=layout[p+10000];
  flutedPost(shape,4.5,layout[p-10000]===15?-14:0,gap?32.6:above>=91&&above<=93?16:16.6);
  posts.push(place(shape,p));
 }
}

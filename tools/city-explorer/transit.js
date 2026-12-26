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
// The industrial district uses open suspension walks for its tube routes.
// Project only the deck. A rail painted onto the deck disappears on edge.
function catwalk(t){
 const shape=model(),{quad,frustum}=shape,k=t-209,w=k?8:6;
 const at=(u,v,h)=>[...turnXY(u,v,k),h];
 const deck=stack(t),paint=(x,y)=>deck(32+x-y,29+(x+y)/2);
 quad(at(-16,-w,3),at(16,-w,3),at(16,w,3),at(-16,w,3),paint);
 quad(at(-16,-w,0),at(16,-w,0),at(16,w,0),at(-16,w,0),87);
 for(const v of [-w,w]){
  quad(at(-16,v,0),at(16,v,0),at(16,v,3),at(-16,v,3),k?147:195);
  for(const u of [-15.6,15.6]){
   const [x,y]=at(u,v,0);frustum(x,y,.42,0,x,y,.42,11,[87,147,195,86],195);
  }
  const h=u=>6+5*(u/16)**2;
  for(let u=-16;u<16;u+=4){
   const a=u+4;
   quad(at(u,v,h(u)),at(a,v,h(a)),at(a,v,h(a)-.6),at(u,v,h(u)-.6),87);
   quad(at(u,v-.32,h(u)),at(a,v-.32,h(a)),at(a,v+.32,h(a)),at(u,v+.32,h(u)),k?147:195);
  }
 }
 return shape;
}
const stations=new Map(),tracks=new Map(),towers=[],tubes=[],posts=[],walks=[];
const walkways=[catwalk(209),catwalk(210)];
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

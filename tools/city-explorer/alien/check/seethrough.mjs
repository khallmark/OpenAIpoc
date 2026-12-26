// seethrough.mjs CITY.bin X,Y,Z [SAMPLES=12]: look at one building from above and from tilted sides (parallel rays).
// Counts samples whose first face is seen from its back, and samples on the shell's top that fall far through it.
import {scene,world} from './decode.mjs';
const [,,f,spot,ss]=process.argv,[X,Y,Z]=spot.split(',').map(Number),S=+(ss??12),s=scene(f),v=world(s,s.items.find(i=>i.x===X&&i.y===Y&&i.z===Z)),T=[];
for(let i=0;i<v.length;i+=24){const t=[0,8,16].map(c=>[v[i+c]-X,v[i+c+1]-Y,v[i+c+2]-Z]);if(new Set(t.map(String)).size===3)T.push(t)}
const N=240*S;
for(const [yaw,tilt] of [[0,0],...[25,50].flatMap(t=>[...Array(8)].map((_,i)=>[i*45+7,t]))]){
 const a=yaw*Math.PI/180,b=tilt*Math.PI/180,d=[Math.cos(a)*Math.sin(b),Math.sin(a)*Math.sin(b),Math.cos(b)],u=[-Math.sin(a),Math.cos(a),0],w=[-Math.cos(a)*Math.cos(b),-Math.sin(a)*Math.cos(b),Math.sin(b)],dot=(p,q)=>p[0]*q[0]+p[1]*q[1]+p[2]*q[2];
 const dep=new Float32Array(N*N).fill(-1e9),sg=new Int8Array(N*N);
 for(const t of T){const [A,B,C]=t.map(p=>[dot(p,u)*S+N/2+.137,dot(p,w)*S+N/2+.219,dot(p,d)]),det=(B[0]-A[0])*(C[1]-A[1])-(C[0]-A[0])*(B[1]-A[1]);if(Math.abs(det)<1e-6)continue;
  for(let y=Math.max(0,Math.ceil(Math.min(A[1],B[1],C[1])));y<=Math.min(N-1,Math.max(A[1],B[1],C[1]));y++)for(let x=Math.max(0,Math.ceil(Math.min(A[0],B[0],C[0])));x<=Math.min(N-1,Math.max(A[0],B[0],C[0]));x++){
   const g=((x-A[0])*(C[1]-A[1])-(y-A[1])*(C[0]-A[0]))/det,h=((B[0]-A[0])*(y-A[1])-(B[1]-A[1])*(x-A[0]))/det;if(g<-1e-6||h<-1e-6||g+h>1+1e-6)continue;const z=A[2]+(B[2]-A[2])*g+(C[2]-A[2])*h,p=y*N+x;if(z>dep[p]){dep[p]=z;sg[p]=det>0?1:-1}}}
 let pos=0,neg=0;const at=[];const maj=()=>pos>neg?1:-1;for(const q of sg)q>0?pos++:q<0&&neg++;const m=maj();
 let drop=0;for(let p=0;p<sg.length;p++){if(sg[p]===-m&&at.length<4000){const x=(p%N-N/2-.137)/S,y=(Math.floor(p/N)-N/2-.219)/S,q=[0,1,2].map(k=>x*u[k]+y*w[k]+dep[p]*d[k]);at.push(q)}
  if(!tilt){const x=(p%N-N/2)/S,y=(Math.floor(p/N)-N/2)/S;if(Math.hypot(x,y)<90&&dep[p]<30)drop++}}
 const cl=[];for(const q of at){const c=cl.find(c=>Math.hypot(c[0][0]-q[0],c[0][1]-q[1],c[0][2]-q[2])<6);c?c.push(q):cl.push([q])}
 console.log(`yaw ${yaw} tilt ${tilt}: front ${Math.max(pos,neg)}, back faces ${Math.min(pos,neg)}`+(tilt?'':`, samples through the shell ${drop}`),cl.sort((a,b)=>b.length-a.length).slice(0,5).map(c=>`${c.length}@${c[0].map(v=>v.toFixed(0))}`).join(' '))}

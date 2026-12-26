// outline.mjs OLD.bin NEW.bin X,Y,Z ...: how far the new skin lies inside (+) or outside (-) the old one at one placement of each tube.
import {scene,world} from './decode.mjs';
const [,,oldBin,newBin,...spots]=process.argv,A=scene(oldBin),B=scene(newBin);
const tris=(s,x,y,z)=>{const v=world(s,s.items.find(i=>i.x===x&&i.y===y&&i.z===z&&Math.max(...s.mesh[i.mesh].filter((_,q)=>q%7===2))/128<24)),o=[];for(let i=0;i<v.length;i+=24)o.push([0,8,16].map(c=>[v[i+c]-x,v[i+c+1]-y,v[i+c+2]-z]));return o};
const sub=(a,b)=>a.map((v,i)=>v-b[i]),dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],add=(a,b,t)=>a.map((v,i)=>v+t*b[i]);
function near(p,[a,b,c]){const ab=sub(b,a),ac=sub(c,a),ap=sub(p,a),d1=dot(ab,ap),d2=dot(ac,ap);if(d1<=0&&d2<=0)return a;
 const bp=sub(p,b),d3=dot(ab,bp),d4=dot(ac,bp);if(d3>=0&&d4<=d3)return b;const vc=d1*d4-d3*d2;if(vc<=0&&d1>=0&&d3<=0)return add(a,ab,d1/(d1-d3));
 const cp=sub(p,c),d5=dot(ab,cp),d6=dot(ac,cp);if(d6>=0&&d5<=d6)return c;const vb=d5*d2-d1*d6;if(vb<=0&&d2>=0&&d6<=0)return add(a,ac,d2/(d2-d6));
 const va=d3*d6-d5*d4;if(va<=0&&d4-d3>=0&&d5-d6>=0)return add(b,sub(c,b),(d4-d3)/(d4-d3+d5-d6));const n=1/(va+vb+vc);return add(add(a,ab,vb*n),ac,vc*n)}
// Inside the closed-off old tube? Count crossings of a ray that starts at p and leaves sideways, away from both open ends.
const inside=(p,list)=>{let votes=0;for(const d of [[.013,.017,1],[.011,-.019,-1]]){let n=0;for(const [a,b,c] of list){const e=sub(b,a),f=sub(c,a),h=[d[1]*f[2]-d[2]*f[1],d[2]*f[0]-d[0]*f[2],d[0]*f[1]-d[1]*f[0]],k=dot(e,h);if(Math.abs(k)<1e-12)continue;
 const s=sub(p,a),u=dot(s,h)/k;if(u<0||u>1)continue;const q=[s[1]*e[2]-s[2]*e[1],s[2]*e[0]-s[0]*e[2],s[0]*e[1]-s[1]*e[0]],v=dot(d,q)/k;if(v<0||u+v>1)continue;if(dot(f,q)/k>1e-9)n++}votes+=n%2}return votes};
const area=([a,b,c])=>{const e=sub(b,a),f=sub(c,a);return Math.hypot(e[1]*f[2]-e[2]*f[1],e[2]*f[0]-e[0]*f[2],e[0]*f[1]-e[1]*f[0])>1e-9};
for(const spot of spots){const [x,y,z]=spot.split(',').map(Number),a=tris(A,x,y,z).filter(area),b=tris(B,x,y,z).filter(area);
 const scan=(from,to,sign)=>{let most=0,sum=0,n=0,out=0;for(const [p,q,r] of from)for(let i=0;i<=5;i++)for(let j=0;j<=5-i;j++){const w=[0,1,2].map(k=>(p[k]*i+q[k]*j+r[k]*(5-i-j))/5);let d=1e9;for(const t of to)d=Math.min(d,Math.hypot(...sub(w,near(w,t))));sum+=d;n++;most=Math.max(most,d);if(sign&&d>.01&&inside(w,to)===0)out=Math.max(out,d)}return {mean:+(sum/n).toFixed(3),most:+most.toFixed(3),...(sign?{outsideBy:+out.toFixed(3)}:{})}};
 console.log(spot,'new to old',JSON.stringify(scan(b,a,true)),'| old to new',JSON.stringify(scan(a,b,false)))}

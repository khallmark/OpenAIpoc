import {readFileSync} from 'node:fs'; import {gunzipSync} from 'node:zlib';
const [root,...files]=process.argv.slice(2);
const decode=Function(readFileSync(root+'/decode.js','utf8')+'\nreturn decodeScene;')();
const cells=files.map(f=>{const d=gunzipSync(readFileSync(f)),{flow}=decode(d.buffer.slice(d.byteOffset,d.byteOffset+d.byteLength)),m=new Map();
 for(let p=0;p<flow.length;p+=260)for(let i=0;i<64;i++)m.set(flow.slice(p,p+4)+i,[parseInt(flow.slice(p+4+4*i,p+6+4*i),16),parseInt(flow.slice(p+6+4*i,p+8+4*i),16)]);return m;});
const [a,b]=cells;let only=[0,0],turn=0,bank=0,big=0,maxb=0,wet=0,bigwet=0;
for(const k of new Set([...a.keys(),...b.keys()])){const p=a.get(k),q=b.get(k);if(!p||!q){only[p?0:1]++;continue;}
 if(p[1]!==q[1]){bank++;maxb=Math.max(maxb,Math.abs(p[1]-q[1]));}
 let d=Math.abs(p[0]-q[0]);d=Math.min(d,254-d);if(p[0]!==q[0])turn++;if(d>16)big++;if(p[1]>=128){wet++;if(d>16)bigwet++;}}
console.log({cells:a.size,cellsB:b.size,onlyA:only[0],onlyB:only[1],turn,over23deg:big,bank,maxBankUnits:maxb/8,wet,wetOver23deg:bigwet});

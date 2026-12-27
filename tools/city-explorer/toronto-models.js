// World units, as in bake_toronto.py. Only the ground height is relative.
export const sites = {
 union:[1625,3275,16], shed:[1640,3400,16], tower:[647,3485,16], stadium:[290,3595,16],
 'king-portland':[-1000,2545,16], 'spadina-80':[-295,2510,16],
 'the-well':[-305,3100,16], 'wellington-420':[-467,2840,16]
};

// The shed replaces track beds and, on newer surveys, roof steel in the train atlas.
// Keep platform concrete and rolling stock. Coordinates are quad centres in world units.
export function replacedRail(kind,u,x,y){
 return kind===8&&((x>=1324&&x<1892&&y>=3320&&y<3475)||
                   (x>=1892&&x<1919&&y>=3356&&y<3364)) ||
        kind===9&&u>=10240&&x>=1320&&x<1920&&y>=3320&&y<3485;
}

// Both the web page and the native pack use these exact triangles. A node is a single
// architectural section, including all its trim. Supports are alternatives, not a hierarchy.
export function landmark(data, name) {
 const length=new DataView(data).getUint32(12,true),start=28+length;
 const file=JSON.parse(new TextDecoder().decode(new Uint8Array(data,20,length)));
 const check=ok=>{if(!ok)throw Error(`Invalid Toronto landmark: ${name}`)};
 const get=(id,width)=>{
  const a=file.accessors[id],v=file.bufferViews[a.bufferView];
  const Type=width===1?{5121:Uint8Array,5123:Uint16Array,5125:Uint32Array}[a.componentType]:a.componentType===5126&&Float32Array;
  check(Type&&a.type===(width===1?'SCALAR':`VEC${width}`)&&!a.sparse);
  const step=(v.byteStride??width*Type.BYTES_PER_ELEMENT)/Type.BYTES_PER_ELEMENT;
  const raw=new Type(data,start+(v.byteOffset??0)+(a.byteOffset??0),(a.count-1)*step+width);
  return step===width?raw:Type.from({length:a.count*width},(_,i)=>raw[Math.floor(i/width)*step+i%width]);
 };
 const nodes=file.nodes,names=nodes.map(n=>n.name),origin=sites[name],vertices=[],order=[];
 check(nodes.length&&new Set(names).size===nodes.length&&file.images.length===1&&file.images[0].mimeType==='image/png');
 const image=file.bufferViews[file.images[0].bufferView];
 const sections=nodes.map(node=>{
  check(node.name&&!node.matrix&&!node.translation&&!node.rotation&&!node.scale&&Array.isArray(node.extras.supports));
  const supports=node.extras.supports.map(key=>names.indexOf(key));
  check(supports.every(i=>i>=0));
  const low=[Infinity,Infinity,Infinity],high=low.map(v=>-v),first=order.length,base=vertices.length/6;
  const xyz=[];
  for(const p of file.meshes[node.mesh].primitives){
   const tex=file.materials[p.material].pbrMetallicRoughness.baseColorTexture;
   check((p.mode??4)===4&&file.textures[tex.index].source===0);
   const pos=get(p.attributes.POSITION,3),uv=get(p.attributes.TEXCOORD_0,2),indices=get(p.indices,1);
   check(indices.length%3===0&&uv.length*3===pos.length*2);
   const offset=vertices.length/6;
   for(const i of indices){check(3*i<pos.length);order.push(offset+i)}
   for(let i=0;i<pos.length/3;i++){
    for(let k=0;k<3;k++){
     const v=Math.fround(pos[i*3+k]+origin[k]);
     check(Number.isFinite(v));xyz.push(v);low[k]=Math.min(low[k],v);high[k]=Math.max(high[k],v);
     vertices.push((v-(k===2?16:1600))*4);
    }
    // The land shader expects quarter units, kind in the high byte and UVs in sixteenths.
    vertices.push(12*256,uv[2*i]*16,uv[2*i+1]*16);
   }
  }
  check(order.length>first);
  const solid={part:'landmark',low,high,positions:new Float32Array(xyz),indices:Uint32Array.from(order.slice(first),v=>v-base),origin:[0,0,0],scale:1};
  const strength=node.extras.strength??1;
  check(Number.isInteger(strength)&&strength>0);
  return {name:node.name,first,n:order.length-first,supports,solid,strength,hits:0};
 });
 check(supported(sections).size===sections.length);
 return {name,sections,vertices:new Float32Array(vertices),indices:new Uint32Array(order),png:new Uint8Array(data,start+(image.byteOffset??0),image.byteLength)};
}

// Flood upwards from surviving foundations. Even a cycle of braces needs a path to earth.
function supported(sections){
 const held=new Set();
 let before;
 do{
  before=held.size;
  sections.forEach(({gone,supports},i)=>{if(!gone&&(!supports.length||supports.some(k=>held.has(k))))held.add(i)});
 }while(before!==held.size);
 return held;
}

// Squared distance to the face when the projection lies inside it, or to its closest edge.
function touches({positions:v,indices,low,high},at,r){
 if(at.some((p,k)=>p<low[k]-r||p>high[k]+r))return false;
 const sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
 const point=i=>v.subarray(3*indices[i],3*indices[i]+3);
 function edge(p,u){
  const t=Math.max(0,Math.min(1,dot(p,u)/(dot(u,u)||1)));
  const d=sub(p,[u[0]*t,u[1]*t,u[2]*t]);return dot(d,d)<=r*r;
 }
 for(let i=0;i<indices.length;i+=3){
  const a=point(i),b=point(i+1),c=point(i+2),p=sub(at,a),u=sub(b,a),w=sub(c,a);
  if(edge(p,u)||edge(p,w)||edge(sub(at,b),sub(c,b)))return true;
  const uu=dot(u,u),uw=dot(u,w),ww=dot(w,w),pu=dot(p,u),pw=dot(p,w);
  const det=uu*ww-uw*uw,s=pu*ww-pw*uw,t=pw*uu-pu*uw;
  if(det>0&&s>=0&&t>=0&&s+t<=det&&dot(p,p)-(s*pu+t*pw)/det<=r*r)return true;
 }
 return false;
}

export function fracture(sections,{at,power}){
 const lost=[];
 for(const s of sections)if(!s.gone&&touches(s.solid,at,5+.22*power)&&++s.hits>=s.strength){s.gone=true;lost.push(s)}
 if(lost.length){
  const held=supported(sections);
  sections.forEach((s,i)=>{if(!s.gone&&!held.has(i)){s.gone=true;lost.push(s)}});
 }
 return lost;
}

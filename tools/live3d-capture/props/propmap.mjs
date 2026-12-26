// propmap.mjs ROOT OUT.json : which library model each battle map sprite draws, read from props.js
import {existsSync,writeFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
const [,,root,out]=process.argv, dir=root+'/tools/city-explorer/', at=f=>import(pathToFileURL(dir+'ground/'+f));
const {bindings,fittedModel,copyOf,objects,allModels}=await at('props.js');
const tag=new Set(objects.flatMap(o=>o.tiles.flatMap(t=>t.tags))), tilesets={}, js={};
for (let n=1;n<=60;n++) { const set=String(n).padStart(2,'0'), list=bindings(set,'enhanced'); if (list.length) tilesets[set]=list.map(([atlas,t])=>[atlas,t]); }
const used=new Set(Object.values(tilesets).flat().map(([,t])=>t)), single={};
for (const t of used) { if (tag.has(t)) continue; const model=fittedModel(t), c=copyOf(t); if (model) single[t]={model,...(c && {at:c.at,yaw:c.yaw,scale:c.scale})}; else (js[c?.family.name ?? '?']??=[]).push(t); }
const whole=objects.map(({model,family,tiles,span,at,yaw,scale,tile,size,mirrored})=>({kind:family.name,model,tiles:tiles.map(({origin,tags,optional})=>({origin,tags,optional})),span,at,yaw,scale:scale ?? family.scale,tile,size:size ?? family.size,mirrored,extraJavaScript:Boolean(family.build)}));
const models=allModels();
writeFileSync(out,JSON.stringify({tilesets,single,whole,stillJavaScript:js},null,1));
console.log({models:models.length,missingFiles:models.filter(m=>!existsSync(`${dir}models/glb/${m}.glb`)).length,tilesets:Object.keys(tilesets).length,singleTags:Object.keys(single).length,objects:whole.length,jsFamilies:Object.keys(js).length,jsTags:Object.values(js).flat().length,mixed:whole.filter(o=>o.extraJavaScript).map(o=>o.kind)});

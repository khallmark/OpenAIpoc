// Swaps repeated props for shared models at draw time, in the private viewer
// and both baked formats. The original batches still decide damage and falls.
import {build, clip, place, rigid, tall} from './shapes.js';
import {arrange, modelFaces, modelOf} from './library.js';
import {chairPose, chairRuns, placeChair} from './chairs.js';
import {lampSprites} from './lamps.js';
import office from './props/office.js';
import tables from './props/tables.js';
import seating from './props/seating.js';
import washroom from './props/washroom.js';
import machines from './props/machines.js';
import plants from './props/plants.js';
import decor from './props/decor.js';
import {enhance, enhanceWhole, glowOf} from './enhanced.js';
import {vehicleMeshes, vehicleTiles} from './props/enhanced/parked-vehicles.js';
import {groups, kinds} from './props/enhanced/index.js';
import {brittleOf, heapsOf, remainsOf, wallWreckage, wreckage} from './remains.js';
import {packed as sheet} from './packed.js';

export const families=[office,tables,seating,washroom,machines,plants,decor].flat();
const copies=new Map(families.flatMap(f=>Object.entries(f.tags).map(([tag,copy])=>[tag,{...copy,family:f}])));

// GND1 and GND2 keep the atlas index, not the feature tag. Each entry is the
// first index and the consecutive tags that follow it; validate.mjs checks
// them against assemble.py.
//@runs
const packed={
    '01':'286:01F136-141 294:01F146-149 299:01F151 304:01F158-161 324:01F178-179 327:01F183-185 331:01F187-192 '+
        '339:01F195-199 344:01F201 345:01F203-206 349:01F209-222 363:01F234-236',
    '02':'214:02F13-17 247:01F151 251:02F51-53 256:01F234 257:01F236 258:02F59-65 276:02F78-79 278:01F191 '+
        '279:02F81 292:02F94-95 306:02F110-114',
    '03':'105:03F96-100 113:03F104 115:01F151 117:01F146 118:01F148-149 160:03F162-163 166:03F168-169 '+
        '181:03F190 182:01F185 183:01F187-188 185:01F191 186:02F81 189:03F201-203 200:03F234-237',
    '04':'175:04F18-21 187:04F30 188:02F110 189:04F33-38 219:01F234-236 222:02F59-62 226:02F64-65 232:04F78-79 '+
        '234:01F160-161 236:04F82 242:01F146 243:02F51-53 258:04F105-108 262:04F113-116 266:04F119 267:04F122 '+
        '276:04F151 277:01F183 278:03F190 279:01F185 281:04F158-161 308:04F192-196 315:04F199',
    '05':'173:05F39 174:02F110 175:05F41 176:02F112 177:05F43 197:03F168-169 221:04F151 222:05F96-97 224:03F190 '+
        '225:01F185 227:01F187-188',
    '06':'211:06F1 213:06F3-4 217:06F7-10 227:06F17 230:01F146-149 248:06F38 252:06F42 253:06F45-50 '+
        '276:06F68-70 279:03F98 280:06F72-73 288:06F80-81 300:06F92-95 305:06F98 306:03F202 334:03F190 '+
        '335:01F187-188 337:06F139-140 339:01F191 340:02F81 341:06F143-146 362:06F172-182',
    '07':'230:07F23 232:06F3 233:07F26 278:02F110 279:07F75 280:04F35 281:07F77 282:06F72 283:07F79-80 '+
        '291:01F151 294:01F146-148 297:07F100 317:07F121-122 319:01F160-161 325:01F183 326:03F190 '+
        '328:01F187-188 330:01F191 331:02F81 332:01F195-199 337:07F143-145 340:01F203 341:07F147 342:01F204 '+
        '343:07F149-152 347:01F209-210 373:04F105-108 377:07F190-191 379:04F119 380:07F193-194 382:04F114-116 '+
        '385:07F198-210',
    '08':'176:08F22 177:02F110 178:08F24-25 180:03F98 181:01F139 291:08F158-161 300:08F167 317:08F186-187 '+
        '334:08F206-209 356:03F162-163 364:03F168-169',
    '10':'294:10F102-106 300:08F22 306:10F120 307:01F147-149 321:01F160-161 323:10F142-143 357:04F151 '+
        '358:01F183 359:03F190 360:01F185 362:01F187-188 364:10F186-187 366:01F191 367:02F81 372:10F196-197 '+
        '381:10F206-207',
    '11':'131:11F51 132:05F41 133:11F53-54 135:06F72 136:01F139 141:11F63 144:01F146-149 148:02F59 149:02F61-65 '+
        '168:01F160-161 170:01F185 172:01F187-188 174:10F186 175:11F114 176:04F105-106 178:04F108 '+
        '179:07F198-199 181:07F208 182:11F124-125 184:04F114 185:11F129 186:11F131-141 213:11F166 243:03F162 '+
        '244:11F197',
    '12':'242:11F51 243:12F59 245:03F98 246:06F72 247:01F139 267:01F183-185 270:01F187-188 272:01F191 273:02F81 '+
        '314:08F186-187 393:12F241-245 398:07F198-199',
    '14':'126:14F58',
    '15':'207:06F72 208:15F59 217:08F22 219:15F70-71 223:02F110 224:05F41 235:01F187-188 237:05F96-97 '+
        '241:01F183 242:03F190 243:01F185 272:15F125 332:15F188-195',
    '18':'200:04F105 201:12F242 202:07F198-199 204:11F125 205:04F114-116 208:11F131-133 211:18F214 212:11F135 '+
        '213:18F216 214:11F139 215:18F220 216:12F244 217:18F230-233 225:18F238-241',
    '19':'137:01F146-149 141:10F142-143 145:19F60-61 147:02F64-65 149:01F234 150:01F236 151:02F59 152:19F74-75 '+
        '239:01F160-161',
    '20':'115:20F45-48 121:20F65',
    '21':'124:21F11-15 131:21F18 132:21F20 166:01F146-149 170:01F151 171:01F234-236 174:02F60-65 184:05F96-97 '+
        '186:01F187-188 218:06F7 254:03F234-235',
    '22':'120:04F151 121:01F183 122:03F190 123:01F185 124:01F187-188 126:05F96-97 128:01F234-235 130:02F59-65 '+
        '141:10F196 142:22F25 173:06F68-69 178:08F22 215:01F151 217:01F146-149 268:22F158-159 270:21F13-14 '+
        '272:22F162 275:22F165',
    '23':'161:23F44 162:15F71 163:02F112-113 166:08F22 220:01F147-149 223:01F151 226:01F234-236 229:02F59 '+
        '230:02F61-65 242:23F128-129 244:01F187-188 316:22F158-159 318:21F13-14 320:22F162 323:22F165',
    '25':'100:10F102 101:10F104 102:25F27 123:01F151 124:01F147-149 127:02F62-65',
    '26':'140:01F151 145:01F146 146:01F148-149 148:01F234-236 151:02F59-63 156:02F65 163:04F151 164:26F87-89 '+
        '168:01F187-188 170:26F93-94 299:22F158-159 301:21F13-14 303:22F162 306:22F165',
    '27':'163:02F110 193:01F147-149 196:01F151 202:01F234-235 204:02F59 205:02F61-63 210:27F87-88 213:05F96-97 '+
        '219:03F203 220:27F101 256:22F158-159 258:21F13-14 260:27F141 262:22F165',
    '28':'314:19F60-61 322:28F98-99 324:01F234-236 327:02F60-65 333:04F107-108 335:28F118-119 337:04F116 '+
        '338:28F125 339:04F122 340:28F128-129 342:28F132-134 364:28F166-167',
    '30':'65:30F56 66:03F203 67:30F58 72:30F64 73:01F159 74:10F196 75:30F67 78:01F234-236 81:02F59-65 88:30F82 '+
        '94:01F151 95:01F146-149 106:30F112-113 108:30F115-119 124:22F158-159 126:21F13-14 128:22F162 '+
        '131:22F165 145:08F186-187 149:02F110 150:07F75 151:30F196-197 154:03F98 155:01F139 158:04F151 '+
        '159:01F183 160:03F190 161:01F185',
    '32':'125:01F139 126:10F120 127:01F147-148 147:32F74-77 160:01F187-188',
    '33':'72:03F162 73:33F4 140:19F61 143:08F159-161 146:01F234-235 148:02F60-61 150:02F64-65',
    '36':'101:06F3 102:36F3 109:06F17 117:06F42 118:36F28 119:06F45 120:36F31 121:06F50 132:15F70 133:04F35 '+
        '134:06F72 139:01F161 140:01F178-179 158:01F185 159:01F187-188 161:06F172 162:06F175-177',
    '37':'352:37F95-96',
    '50':'195:07F77 196:06F72 197:50F27 198:11F51 199:01F137 222:50F63-64 224:50F66 226:50F70 227:04F107-108 '+
        '232:50F80-83 236:04F115-116 265:50F127 266:15F189 267:50F129-130 340:50F223-224',
};
//@end

export function unpack(runs='') {
    const out=[];
    for (const run of runs.split(' ').filter(Boolean)) {
        const [first,from,to]=run.match(/^(\d+):(\w+)(?:-(\d+))?$/).slice(1);
        const prefix=from.slice(0,3), n=Number(from.slice(3));
        for (let i=0;i<=(to ? to-n : 0);i++) out.push([Number(first)+i,prefix+(n+i)]);
    }
    return out;
}
export const bindings=(set,style='vanilla')=>[
    ...(chairRuns[set] ?? []).flatMap(([first,...tags])=>tags.map((tag,i)=>[first+i,tag])),
    ...unpack(packed[set]),
    ...(style==='enhanced' ? groups.flatMap(({runs})=>unpack(runs[Number(set)])) : [])
].sort((a,b)=>a[0]-b[0]);
// The wrecks and heaps among the parts of a pack. Only the game's packs have them: the web viewer
// puts them down by remains.js.
const wreckModel=new Map([...wreckage,...wallWreckage]);
export const wrecked=({id,parts},style='enhanced')=>{
    if (style!=='enhanced' || !parts) return [];
    const bound=new Set(bindings(id.slice(0,2),style).map(([sprite])=>sprite));
    return Object.values(parts).filter(([sprite,,,tag])=>wreckModel.has(tag) && !bound.has(sprite)).map(([sprite,,,tag])=>[sprite,tag]);
};
export const wreckModels=wrecks=>[...new Set(wrecks.map(([,tag])=>wreckModel.get(tag)))];
// Sprites that a slope has besides its own, see group-corphq-hills.js.
export const lent=(set,style)=>style==='enhanced' ? groups.flatMap(g=>unpack(g.lent?.[Number(set)])) : [];

// The reduced bake omits unused palette entries. Restore only missing
// swatches in its reserved first row, never pixels in a sprite.
//@inks
export const inks={
    1:0xffffff, 2:0x8a8a82, 3:0xb6759a, 4:0x9a4596, 5:0x823879, 6:0xa2efff, 7:0x71dbff, 8:0x3cc7ff, 9:0x309eff, 10:0x2479ff,
    11:0x0465ff, 12:0x18ae10, 13:0x08824d, 14:0x185151, 15:0x711420, 16:0xe7eff7, 17:0xdfdfdf, 18:0xe7e3b6, 19:0xcfbaa6, 20:0xbeba9a,
    21:0xaeae9a, 22:0xa6a69e, 23:0xa296a2, 24:0x8a9aa2, 25:0x8e8e8e, 26:0x8e8a82, 27:0x86867d, 28:0x828282, 29:0x82828e, 30:0x79829e,
    31:0x717986, 32:0x717979, 33:0x7d7979, 34:0x797171, 35:0x797969, 36:0x717169, 37:0x6d6969, 38:0x696d71, 39:0x696971, 40:0x6d6165,
    41:0x616161, 42:0x596161, 43:0x595d5d, 44:0x5d5959, 45:0x595151, 46:0x595949, 47:0x616155, 48:0x6d6155, 49:0x716d59, 50:0x6d5551,
    51:0x713c61, 52:0x4d4d4d, 53:0x494949, 54:0x494941, 55:0x494141, 56:0x4d4138, 57:0x514934, 58:0x514941, 59:0x495141, 60:0x49384d,
    61:0x51343c, 62:0x492838, 63:0x492030, 64:0x512830, 65:0x453428, 66:0x453420, 67:0x3c2820, 68:0x2c2828, 69:0x283028, 70:0x283030,
    71:0x303838, 72:0x383838, 73:0x413838, 74:0x413830, 75:0x384120, 76:0x303018, 77:0x1c2014, 78:0x1c1810, 79:0x142020, 80:0x1c2828,
    81:0x202028, 82:0x302030, 83:0x304541, 84:0x0c3c28, 85:0x143010, 86:0x140820, 87:0x180000, 88:0x410804, 89:0x7d3c20, 90:0x924134,
    91:0x9a5d2c, 92:0x928669, 93:0xaa9a86, 94:0xbaa28a, 95:0xdbb68e, 96:0xcfe361, 97:0x9abea6, 98:0x8aaedb, 99:0x758ecf, 100:0x4d8adb,
    101:0x4d69a6, 102:0x59829a, 103:0x418a71, 104:0x206171, 105:0x305d92, 106:0x344171, 107:0x007969, 108:0x7d657d, 109:0xa682ba, 110:0x82cbff,
    111:0x3851ef, 112:0x000000, 113:0xc7928a, 114:0xbe8651, 115:0x967149, 116:0x8a654d, 117:0x866138, 118:0x71593c, 119:0x61513c, 120:0xdbc7b6,
    121:0xb6b2ae, 122:0x9ea69e, 123:0x8a968e, 124:0x828e82, 125:0x6d8271, 126:0x657565, 127:0x55695d, 128:0x495d55, 129:0x495149, 130:0x414941,
    131:0x414538, 132:0x383830, 133:0x303028, 134:0x282020, 135:0x201818, 136:0x080808, 137:0xe7e38a, 138:0xcfc345, 139:0x86aa51, 140:0x8a9e24,
    141:0x8a9245, 142:0x86863c, 143:0x757945, 144:0x617138, 145:0x596130, 146:0x415134, 147:0x2c4128, 148:0x515128, 149:0x18e718, 150:0x18cf18,
    151:0x0c9e38, 152:0x349251, 153:0x008a30, 154:0x18714d, 155:0x206d08, 156:0x20614d, 157:0x0c383c, 158:0xe7cf5d, 159:0xcbaa2c, 160:0x696130,
    161:0xc37528, 162:0xba6128, 163:0x9e180c, 164:0x82201c, 165:0x651818, 166:0x551c14, 167:0x412414, 168:0x301810, 169:0xcfaa5d, 170:0xba9669,
    171:0xa68a71, 172:0xa67961, 173:0x967159, 174:0x966949, 175:0x8e8651, 176:0x8a5d20, 177:0x8a5538, 178:0x795130, 179:0x794930, 180:0x654934,
    181:0x614128, 182:0x65381c, 183:0x5d2c34, 184:0xffc3e7, 185:0xffa2db, 186:0xdf8abe, 187:0xdf75ba, 188:0xe369a2, 189:0xcb5992, 190:0xc7517d,
    191:0xc33892, 192:0xa2008a, 193:0xa23465, 194:0x8e2851, 195:0x7d284d, 196:0x69284d, 197:0x5d3049, 198:0x55304d, 199:0x456dcf, 200:0x2861d3,
    201:0x3449cb, 202:0x041cba, 203:0x79551c, 204:0x0c1879, 205:0x34344d, 206:0x382c41, 207:0x101c41, 208:0x181818, 209:0xffffdb, 210:0xffffbe,
    211:0xebf78a, 212:0xf7db75, 213:0xf3aa55, 214:0xef7d34, 215:0xeb4d18, 216:0xcb1c0c, 217:0xbe2424, 218:0xa66555, 219:0xa26d82, 220:0x929292,
    221:0xa2aeae, 222:0xbebebe, 223:0xc3dbeb, 224:0x65c3aa, 225:0x38aa9a, 226:0x2c828e, 227:0x516979, 228:0x495559, 229:0x494951, 230:0xefefef,
    231:0xdbdfe7, 232:0xd7d7db, 233:0xc7cbc7, 234:0xb6b6b6, 235:0xa6a6a6, 236:0x969696, 237:0x798686, 238:0x717171, 239:0x616569, 240:0x515555,
    241:0x414141, 242:0x303034, 243:0x202020, 244:0x101010, 245:0xebd718, 246:0x929a61, 247:0x8e7928, 248:0x00289a, 249:0xc78a20, 250:0x8a5d20,
};
//@end

// Each shape is built once and shared by every copy.
const shapes=new Map();
export function shapeOf({family,shape}, style='vanilla') {
    const key=style+family.name+JSON.stringify(shape ?? null), fine=style==='enhanced';
    if (!shapes.has(key)) shapes.set(key,build(fine && kinds.get(family.name).build || family.build,shape,fine));
    return shapes.get(key);
}
export const copyOf=tag=>copies.get(tag);

function vanilla(tag) {
    const copy=copies.get(tag);
    if (copy) return place(shapeOf(copy),copy);
    const data=[];
    placeChair(data,tag);
    return [{data,motion:null}];
}
const chair={name:'Cantilever chair'}, chairTags=new Set(Object.values(chairRuns).flat().flatMap(([,...tags])=>tags));
// Each object lists its tiles with the tags that may stand there. A tile the
// maps sometimes leave out is optional, but some tile must always be present.
export const objects=[...kinds.values()].flatMap(family=>(family.copies ?? []).map(copy=>{
    const {cells,swaps={},optional=[]}=copy;
    const tiles=Object.entries(cells).flatMap(([tag,at])=>(Array.isArray(at[0]) ? at : [at]).map(origin=>
        ({tag,origin,tags:[tag,...Object.keys(swaps).filter(other=>swaps[other]===tag)],optional:optional.includes(tag)})));
    return {...copy,model:copy.model ?? family.model,also:copy.also ?? family.also ?? [],family,tiles,span:[0,1,2].map(k=>1+Math.max(...tiles.map(t=>t.origin[k])))};
}));
// The library files of an object: its model, and those that stand in the same place.
export const filesOf=object=>[object.model,...object.also.map(more=>more.model)].filter(Boolean);
// What hangs on a wall, by the wall sprite it is painted on. The wall itself stays,
// unless its kind `replaces` it.
export const fixtures=new Map(objects.filter(o=>o.family.wall).map(o=>[o.tiles[0].tag,o]));
// What is a wall by itself, such as a railing. The model takes the whole wall's place.
export const fences=new Map(objects.filter(o=>o.family.fence).map(o=>[o.tiles[0].tag,o]));
// The wall sprite to draw behind a fixture whose own wall shows the object too, by atlas number.
export const repaints=(set,list)=>{
    const numbers=new Map(unpack(sheet[set]).map(([index,tag])=>[tag,index]));
    return new Map(list.filter(([,tag])=>fixtures.get(tag)?.paint).map(([index,tag])=>[index,numbers.get(fixtures.get(tag).paint)]));
};
// The library model of a prop that Vanilla draws too. Its kind names one in `model`,
// and others in `models` by tag or by shape. Colors differ by tag.
export function fittedModel(tag) {
    const {family,shape}=copies.get(tag) ?? {family:chairTags.has(tag) ? chair : null}, kind=family && kinds.get(family.name);
    return kind?.models?.[tag] ?? kind?.models?.[shape] ?? kind?.model;
}
// Every library model on the maps.
export const allModels=()=>[...new Set([...objects.flatMap(filesOf),...[...copies.keys(),...chairTags].map(fittedModel)])].filter(Boolean);
// The library models a tileset can show, whole or destroyed.
export function modelsOf(set) {
    const here=new Set(bindings(set.slice(0,2),'enhanced').map(([,tag])=>tag));
    const whole=objects.filter(o=>o.tiles.some(t=>t.tags.some(tag=>here.has(tag)))).flatMap(filesOf);
    const destroyed=[...remainsOf(set.slice(0,2)).map(([model])=>model),...Object.values(heapsOf(set.slice(0,2))).flat()];
    return [...new Set([...whole,...[...here].map(fittedModel),...destroyed])].filter(Boolean);
}
// The sprites that break into metal parts, each with eight paints of its own from
// dark to light. The list is empty until the model has loaded.
export function metalOf(set) {
    const paints=tag=>{
        const model=modelOf(objects.find(o=>o.tiles.some(t=>t.tags.includes(tag)))?.model);
        if (!model?.coat) return [];
        const {size,color}=model.coat;
        const faces=model.faces.filter(f=>model.materials[f.material].textured).map(({corners})=>{
            const [u,v]=[0,1].map(k=>Math.min(size-1,Math.floor(corners.reduce((n,c)=>n+c.uv[k],0)/3*size))), at=4*(v*size+u);
            const [a,b,c]=corners.map(c=>c.at), p=b.map((v,k)=>v-a[k]), q=c.map((v,k)=>v-a[k]);
            return {rgb:[...color.subarray(at,at+3)].map(v=>v/255),area:Math.hypot(p[1]*q[2]-p[2]*q[1],p[2]*q[0]-p[0]*q[2],p[0]*q[1]-p[1]*q[0])};
        }).sort((a,b)=>a.rgb[0]+a.rgb[1]+a.rgb[2]-b.rgb[0]-b.rgb[1]-b.rgb[2]);
        const all=faces.reduce((n,f)=>n+f.area,0);
        let seen=0;
        const out=[];
        for (const {rgb,area} of faces) for (seen+=area;out.length<8 && seen>=all*(out.length+.5)/8;) out.push(rgb);
        return out;
    };
    return new Map(groups.filter(g=>g.breaks==='metal').flatMap(g=>unpack(g.runs[Number(set.slice(0,2))])).map(([sprite,tag])=>[sprite,paints(tag)]));
}
/** How the objects of the other groups break, by sprite. See ground/debris.js. */
export const breaksOf=set=>new Map(groups.filter(g=>g.breaks && g.breaks!=='metal').flatMap(g=>unpack(g.runs[Number(set.slice(0,2))]).map(([sprite])=>[sprite,g.breaks])));
// An object's library model, moved to its place on the maps. `scale` is the map
// units for one unit of the model. Where the maps repeat a part of a larger model,
// `tile` is the low corner of that part and `size` the tiles of the whole. The part may
// reach `over` units past its sides, like its kind. `exchange`
// names two plain materials that trade places on the model's front half. `mirrored`
// swaps across and down, which turns a heap at a left wall into one at a right wall.
// `error` is how far a level of detail strays from the full model, in map units.
export function bodyOf({model,family,span,tile,mirrored,...copy}, level=0) {
    const scale=copy.scale ?? family.scale, size=copy.size ?? family.size ?? span, [i,j,k]=tile ?? [0,0,0];
    const {turn,move}=rigid({at:[12*size[0]-24*i,12*size[1]-24*j,2-20*k],...copy,scale});
    // A turn leaves tiny errors that would push a face on a tile's edge out of it.
    const snap=v=>Math.round(v*1e6)/1e6;
    let faces=modelFaces(model,family.exchange,level).map(face=>({...face,corners:face.corners.map(({at:[x,y,z],normal,uv})=>
        ({at:move([x,y,z/tall]).map(snap),normal:turn(normal),uv})),
        ...(face.spin && {spin:{pivot:move(face.spin.pivot.map((v,k)=>k===2 ? v/tall : v)),axis:turn(face.spin.axis),rate:copy.rate ?? family.rate ?? 1.6}})}));
    if (tile) faces=faces.flatMap(face=>{
        if (face.spin) return face.spin.pivot.every((v,axis)=>v>=0 && v<span[axis]*(axis===2 ? 20 : 24)) ? [face] : [];
        let poly=face.corners.map(({at,normal,uv})=>[...at,...normal,...uv]);
        for (let axis=0;axis<3 && poly.length;axis++) {
            const past=axis===2 ? 0 : copy.over ?? 0;
            poly=clip(poly,axis,-past,1);
            if (poly.length) poly=clip(poly,axis,axis===2 ? 20*(span[2]+(copy.rises ?? 0)) : past+24*span[axis],-1);
        }
        const corners=poly.map(p=>({at:p.slice(0,3),normal:p.slice(3,6),uv:p.slice(6)}));
        return corners.slice(2).map((_,n)=>({...face,corners:[corners[0],corners[n+1],corners[n+2]]}));
    });
    if (mirrored) faces=faces.map(face=>({...face,corners:face.corners.map(({at:[x,y,z],normal:[a,b,c],uv})=>
        ({at:[y,x,z],normal:[b,a,c],uv})).reverse()}));
    return {model,faces,error:level && modelOf(model).levels[level-1].error*(scale ?? 1)};
}
// A pile fills one tile and has no sprite on the maps, so it isn't in `objects`.
const heaps=new Map();
function pileOf(model, {yaw=0,mirrored=false}={}) {
    const key=[model,yaw,mirrored].join();
    if (!heaps.has(key)) heaps.set(key,{model,yaw,mirrored,family:{name:'Rubble'},tiles:[{origin:[0,0,0]}],span:[1,1,1]});
    return heaps.get(key);
}
const objectTags=new Set(objects.flatMap(o=>o.tiles.flatMap(t=>t.tags)));
// The same at every level of detail, the full one first. A file in `also` stands in the
// same place, with a scale of its own. It joins every level at its nearest one, and
// `picture` tells its faces from those of the model, which is number 0.
const bodiesOf=copy=>[null,...modelOf(copy.model).levels].map((_,level)=>{
    const body=bodyOf(copy,level);
    if (!copy.also?.length) return body;
    copy.also.forEach((more,n)=>{
        const {faces,error}=bodyOf({...copy,...more},Math.min(level,modelOf(more.model).levels.length));
        body.faces.push(...faces.map(face=>({...face,picture:n+1})));
        body.error=Math.max(body.error,error);
    });
    return {...body,also:copy.also.map(more=>more.model)};
});
const pieces=new Map();
let pieceSet;
// The parts for each tile of an object, in the order of its `tiles`.
export function piecesOf(object) {
    if (!pieces.has(object)) {
        const {family,tiles,yaw,span,rises}=object;
        const copy={at:[12*span[0],12*span[1]],...object,look:{...family.look,...object.look}};
        const parts=family.build && place(shapeOf(object,'enhanced'),copy);
        pieces.set(object,enhanceWhole(parts,{name:family.name,yaw,span,rises},tiles.map(t=>t.origin),object.model && bodiesOf(object)));
    }
    return pieces.get(object);
}
// Where a prop stands in the enhanced set. Its kind may move single tags in `places`.
export function poseOf(tag) {
    const copy=copies.get(tag) ?? {...chairPose(tag),family:chair};
    return {...copy,at:kinds.get(copy.family.name).places?.[tag] ?? copy.at};
}
function enhanced(tag) {
    const copy=poseOf(tag), {name}=copy.family;
    const kind=kinds.get(name), model=fittedModel(tag);
    if (model) return enhanceWhole(null,{name,yaw:copy.yaw,span:[1,1,1]},[[0,0,0]],bodiesOf({...copy,model,family:kind,span:[1,1,1]}))[0];
    const plain=name===chair.name && !kind.build;
    return enhance(plain ? vanilla(tag) : place(shapeOf(copy,'enhanced'),copy),{name,yaw:copy.yaw});
}
// Two looks for the same props. Vanilla follows the sprites, enhanced goes past
// them. Both share tags, poses, colors and moving parts.
export const styles={vanilla,enhanced};

// The map slots that make up complete objects, each with its object and the
// number of its tile. A tile whose neighbors are missing or belong to something
// else is left out, so it keeps its original shape. Where two objects could claim
// a slot, the one listed first gets it. `tags` maps an atlas index to a tag.
export function wholes({size:[w,h],instances}, tags) {
    const at=new Map(), byTag=new Map(), found=new Map();
    for (let s=0;s<instances.length/4;s++) {
        const [x,y,z,code]=instances.subarray(4*s,4*s+4), tag=(code&3)===3 && tags.get(code>>3);
        if (!objectTags.has(tag)) continue;
        const slot={s,x,y,z,tag};
        at.set((z*h+y)*w+x,slot);
        if (!byTag.has(tag)) byTag.set(tag,[]);
        byTag.get(tag).push(slot);
    }
    for (const object of objects) {
        const {tiles}=object, anchor=tiles.find(t=>!t.optional);
        for (const start of anchor.tags.flatMap(tag=>byTag.get(tag) ?? [])) {
            const members=tiles.map(({origin,tags:allowed})=>{
                const [x,y,z]=[start.x,start.y,start.z].map((v,k)=>v+origin[k]-anchor.origin[k]);
                const m=x>=0 && y>=0 && z>=0 && x<w && y<h ? at.get((z*h+y)*w+x) : undefined;
                return m && allowed.includes(m.tag) && !found.has(m.s) ? m.s : undefined;
            });
            if (members.some((s,i)=>s===undefined && !tiles[i].optional)) continue;
            members.forEach((s,tile)=>{ if (s!==undefined) found.set(s,{object,tile}); });
        }
    }
    return found;
}

// Only the GPU sees the extra geometry, once per sprite regardless of room size.
export function propModels({set,vertices,atlas,views,borrowed=[]}, style='vanilla') {
    if (pieceSet!==set.id) {
        pieces.clear();
        pieceSet=set.id;
    }
    const wrecks=wrecked(set,style), list=[...bindings(set.id.slice(0,2),style),...wrecks], tags=new Map([...list,...lent(set.id.slice(0,2),style)]);
    // Slopes with borrowed paint are drawn with another sprite than their own.
    for (const [index,sprite] of borrowed) if (tags.has(sprite)) tags.set(index,tags.get(sprite));
    if (!list.length) return {vertices,scene:map=>map};
    const models=new Map(), meshes=new Map(), chunks=[];
    const coats=arrange(style==='enhanced' ? [...new Set([...modelsOf(set.id),...wreckModels(wrecks)])].filter(id=>modelOf(id)?.coat) : []), places=[];
    let size=vertices.length;
    const store=({data,model,also=[],coat})=>{
        const spots=[model,...also].map(id=>coats.spots.get(id));
        if (spots.some(Boolean)) places.push([size/4,coat,spots]);
        const mesh={start:size/8,count:data.length/8};
        chunks.push([size,data]);
        size+=data.length;
        return mesh;
    };
    // All tiles of an object share `held`, the level it has now. The cut edges of two
    // tiles only meet at the same level, also after a hidden floor comes back.
    const add=(parts,held={})=>({glow:style==='enhanced' ? glowOf(parts,inks) : null,parts:parts.map(({motion,levels,...full})=>{
        const mesh={...store(full),motion};
        return levels?.length ? {...mesh,levels:[mesh,...levels.map(store)],errors:[0,...levels.map(l=>l.error)],held} : mesh;
    })});
    // A prop waits for its model unseen. The vanilla shape would pass for it.
    const unseen={glow:null,parts:[{start:0,count:0}]};
    const waits=tag=>style==='enhanced' && fittedModel(tag) && !modelOf(fittedModel(tag));
    for (const [index,tag] of list) {
        if (objectTags.has(tag)) continue;
        if (!meshes.has(tag)) meshes.set(tag,waits(tag) ? unseen : add(styles[style](tag)));
        models.set(index,meshes.get(tag));
    }
    const here=new Set(tags.values());
    for (const object of objects) {
        if (!object.tiles.every(t=>t.optional || t.tags.some(tag=>here.has(tag)))) continue;
        const held={};
        if (filesOf(object).every(modelOf)) meshes.set(object,piecesOf(object).map(parts=>add(parts,held)));
        // A floor keeps its old slab until then, or the tile would be a hole.
        else if (style==='enhanced' && object.tiles[0].tag[2]!=='G') meshes.set(object,object.tiles.map(()=>unseen));
    }
    const onWalls=replaces=>new Map(list.flatMap(([index,tag])=>fixtures.has(tag) && !!fixtures.get(tag).family.replaces===replaces ? [[index,meshes.get(fixtures.get(tag))]] : []));
    const hung=onWalls(false), standIns=onWalls(true);
    // Without its model, the painted wall stands.
    for (const [index,pieces] of standIns) if (pieces?.[0]===unseen) standIns.delete(index);
    const fenced=new Map(list.flatMap(([index,tag])=>fences.has(tag) ? [[index,meshes.get(fences.get(tag))]] : []));
    // A fixture that brings its own depth names a plain wall in `behind`. The sprite's block,
    // which would bury the model, is then drawn as thin as that wall.
    const slim=[...hung].flatMap(([index,parts])=>{
        const {behind}=fixtures.get(tags.get(index)), plain=behind && list.find(([,tag])=>tag===behind)?.[0];
        return plain!==undefined && parts[0].parts[0].count ? [[index,plain]] : [];
    });
    // A wall keeps its own picture until its model is there.
    const painted=[...repaints(set.id.slice(0,2),list)].filter(([index])=>hung.get(index)?.[0].parts[0].count);
    // Piles belong to no map tile until something breaks. See remains.js.
    const remains=new Map(), heaps={}, brittle=brittleOf(set.id.slice(0,2)), piles=new Map();
    // Heaps on open floor are turned by tile, so a wide collapse doesn't repeat itself.
    const pile=(model,wall,turn)=>{
        const key=[model,wall,turn].join();
        if (modelOf(model) && !piles.has(key)) {
            const poses=wall ? [{mirrored:wall==='2'}] : (turn===undefined ? [0,90,180,270] : [turn]).map(yaw=>({yaw}));
            const turns=poses.map(pose=>add(piecesOf(pileOf(model,pose))[0]).parts[0]);
            piles.set(key,{...turns[0],turns});
        }
        return piles.get(key);
    };
    if (style==='enhanced') {
        for (const [model,sprites,turn] of remainsOf(set.id.slice(0,2))) if (modelOf(model)) for (const sprite of sprites) remains.set(sprite,pile(model,'',turn));
        for (const [kind,list] of Object.entries(heapsOf(set.id.slice(0,2)))) heaps[kind]=list.map(model=>pile(model,kind<3 ? kind : ''));
    }
    const data=new Float32Array(size);
    data.set(vertices);
    for (const [at,values] of chunks) data.set(values,at);
    // Twelve bits for each place on a layer, and the layer above them, from 1.
    // Layer 0 has no picture, and holds how much a part shines and its roughness. The
    // last layers stand for casino games, with the place on the screen. A part can hold
    // several files: the second number of a corner on the picture of file n is 2n higher.
    let coat=null;
    if (places.length) {
        coat=new Uint16Array(size/4);
        for (const [at,uv,spots] of places) for (let i=0;i<uv.length;i+=2) {
            if (uv[i]<=-2) {
                coat[at+i]=Math.max(1,Math.min(4095,Math.round((-2-uv[i])*128)));
                coat[at+i+1]=Math.min(4095,Math.round((-1-uv[i+1])*4095));
            }
            if (uv[i]<-.5) continue;
            const game=uv[i]>1.5 ? Math.floor((uv[i]-1.5)/2) : -1, file=game<0 ? Math.floor((uv[i+1]+.5)/2) : 0;
            if (!spots[file]) continue;
            const {layer,x,y,size:side}=spots[file], on=game<0 ? layer+1 : 255-game;
            const [u,v]=(game<0 ? [(x+uv[i]*side)/coats.side,(y+(uv[i+1]-2*file)*side)/coats.side] : [uv[i]-2*game-2,uv[i+1]])
                .map(p=>Math.max(0,Math.min(4095,Math.round(p*4095))));
            coat[at+i]=u|(on&15)<<12;
            coat[at+i+1]=v|(on>>4)<<12;
        }
    }
    if (atlas.width===1024) for (const [index,rgb] of Object.entries(inks)) {
        const p=index*4;
        if (atlas.pixels[p*4+3]) continue;
        for (let y=0;y<4;y++) for (let x=0;x<4;x++)
            atlas.pixels.set([rgb>>16,(rgb>>8)&255,rgb&255,255],4*(p+x+y*atlas.width));
    }
    // These sprites already light the room as traced lamps, which stop at its walls.
    const fixed=lampSprites(set.id);
    const parked=style==='enhanced' && vehicleMeshes(set.id.slice(0,2),views);
    function scene(map) {
        const source=style==='enhanced' ? vehicleTiles(map,set.id.slice(0,2),parked) : map;
        const batches=[], moving=[], glows=[], empty=[], whole=wholes(source,tags), walls=new Map();
        for (const [index,plain] of slim) {
            const slot=map.instances.findIndex((cell,i)=>(i&3)===3 && cell>>3===plain)>>2;
            const wall=slot>=0 && map.batches.find(b=>slot>=b.offset/8 && slot<b.offset/8+b.copies);
            if (wall) walls.set(index,{glow:null,parts:[{start:wall.start,count:wall.count}]});
        }
        for (const batch of map.batches) {
            // Generic masks can share a batch with unrelated features.
            const at=i=>{
                const slot=batch.offset/8+i, cell=map.instances[4*slot+3];
                if ((cell&3)!==3) return (standIns.get(cell>>3) ?? fenced.get(cell>>3))?.[0] ?? walls.get(cell>>3);
                const piece=whole.get(slot);
                return piece ? meshes.get(piece.object)?.[piece.tile] : models.get(cell>>3);
            };
            for (let i=0;i<batch.copies;) {
                const model=at(i), first=i++;
                while (i<batch.copies && at(i)===model) i++;
                if (!model && i-first===batch.copies) { batches.push(batch); continue; }
                const run={...batch,offset:batch.offset+first*8,copies:i-first};
                if (!model) { batches.push(run); continue; }
                const {glow,parts:[still,...live]}=model;
                if (glow) for (let n=first;n<i;n++) {
                    const at=batch.offset/2+n*4;
                    if (fixed.has(map.instances[at+3]>>3)) continue;
                    glows.push({...glow,cell:at,position:glow.at.map((v,k)=>v+map.instances[at+k]*[24,24,20][k])});
                }
                // A tile the object doesn't reach draws nothing. The renderer takes a count of 0
                // for a flat sprite, so these are listed apart, for the audit.
                (still.count ? batches : empty).push({...run,...still});
                for (const {start,count,motion} of live) moving.push({...run,start,count,motion});
            }
            // A wall's fixture shares its slot, so it goes when the wall does.
            const fixture=i=>{ const cell=map.instances[batch.offset/2+4*i+3], kind=cell&3; return kind===1 || kind===2 ? hung.get(cell>>3)?.[0].parts[0] : undefined; };
            if (hung.size) for (let i=0;i<batch.copies;) {
                const still=fixture(i), first=i++;
                while (i<batch.copies && fixture(i)===still) i++;
                if (still?.count) batches.push({z:batch.z,offset:batch.offset+first*8,copies:i-first,...still,fixture:true});
            }
        }
        // A row of lamps shares its light, or the overlap would wash out the room.
        for (const glow of glows) glow.crowd=glows.reduce((sum,{position})=>
            sum+Math.max(0,1-Math.hypot(...position.map((v,k)=>v-glow.position[k]))/glow.radius),0);
        const instances=painted.length ? map.instances.slice() : map.instances, plain=new Map(painted);
        if (plain.size) for (let i=3;i<instances.length;i+=4) {
            const wall=(instances[i]&3)%3 && plain.get(instances[i]>>3);
            if (wall) instances[i]=wall<<3|instances[i]&7;
        }
        return {...map,instances,batches,moving,glows,empty,remains,heaps,brittle};
    }
    return {vertices:data,scene,coat,coats};
}

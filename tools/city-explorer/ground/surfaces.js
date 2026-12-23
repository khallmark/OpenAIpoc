// What each original picture is made of. Enhanced lights walls, floors and
// panes from this list. A picture that is missing here keeps the old colour
// rules, and audit/surfaces.mjs reports it.
import {materials} from './enhanced.js';
import {unpack} from './props.js';

// By art tag, see assemble.py. The first name covers the whole picture. "10:wood"
// gives another material to one block of 16 palette entries, here 160 to 175.
// "glass/paint" is a pane in a painted frame.
// Clear texels are glass, and every ink that isn't listed is frame.
// This covers the first two rooms: Luxury Apartments 06 floor 1 and Police
// Station 14 floor 5.
const groups={
    'glass':'15F31-34 15L78 15R61',
    'glass/paint 6:glass':'02L36-37 02L56-57 02R36-37',
    'light':'01F126 01L55 01R39',
    'light 0:plastic 1:plastic 2:plastic 7:plastic 13:plastic 14:plastic':'01F130 01R38 02L99',
    'paint':'02F99 02F101 02F130-132 02L8 02L32-33 02R7 02R32-33 12F121-122 15F104 15F106 15F247 '+
        '15L10 15L75 15L79 15L81 15R11-12 15R15 15R59 15R62',
    'paint 10:fabric':'15F241',
    'matte':'02L19 02L38-39 02L58 02L65 02R17 02R38-39',
    'matte 4:wood 11:wood':'07L36',
    'matte 7:wood 11:wood':'07L74',
    'matte 7:wood 8:wood 11:wood':'07R37',
    'steel':'01F96 01G5 02F221 02F223 02G9 02L41-43 02R41-43 10F2',
    'stone':'01G135 10G81 15G28 15G62',
    'fabric':'12G27 15F102-103 15F187',
    'fabric 1:stone 4:stone 5:stone 7:stone 8:stone 15:stone':'01F103 01F105',
    'wood':'01F68 02F134-135 02G60-63 02L23 02R23 06F74 14F32-33 15F173',
    'wood 2:paint 7:paint':'02L25',
    'wood 6:paint':'02L54 02R27',
    'wood 1:steel 2:steel 14:steel':'15F96',
    'wood 14:marble':'15F149-150',
    'plastic':'02F115 02F128 14F63 15F108 15F114-115',
    'foliage':'15G2-5',
    'glaze':'15G41'
};

// Numbers in the texture: 0 is unknown, then the props' list from 1.
export const names=[null,...materials,'light'];
const number=name=>{
    const n=names.indexOf(name);
    if (n<1) throw Error(`Unknown material ${name}`);
    return n;
};
function parse(text) {
    const [first,...rest]=text.split(' '), [main,frame=main]=first.split('/');
    return {main:number(main),frame:number(frame),
        blocks:new Map(rest.map(rule=>rule.split(':')).map(([block,name])=>[Number(block),number(name)]))};
}
export const surfaces=new Map(Object.entries(groups).flatMap(([text,tags])=>{
    const surface=parse(text);
    return tags.split(' ').flatMap(run=>{
        const [,prefix,from,to=from]=run.match(/^(\d\d[GLRF])(\d+)(?:-(\d+))?$/);
        return Array.from({length:to-from+1},(_,i)=>[prefix+(Number(from)+i),surface]);
    });
}));

// Published packs hold atlas numbers, not tags. `node audit/surfaces.mjs --write`
// makes this list again after a change above, and the audit checks it.
//@runs
const packed={
    '01':'4:01G5 69:01G135 120:01L55 157:01R38-39 224:01F68 251:01F96 254:01F103 255:01F105 276:01F126 280:01F130',
    '02':'8:02G9 13:01G5 35:01G135 50:02G60-63 82:02L8 91:02L19 95:02L23 97:02L25 104:02L32-33 108:02L36-39 113:02L41-43 126:02L54 128:02L56-58 134:02L65 139:01L55 143:02L99 145:01L55 152:02R7 160:02R17 166:02R23 170:02R27 175:02R32-33 179:02R36-39 184:02R41-43 199:01R38-39 297:02F99 298:02F101 311:02F115 324:02F128 326:02F130-132 330:02F134-135 404:01F130 405:01F126 414:02F221 416:02F223 417:02F223 418:02F223 419:02F223',
    '03':'0:01G5 56:01L55 84:01R39 112:02F115 145:02F132 147:02F134 206:01F126',
    '04':'4:01G5 109:01L55 154:01R38-39 316:01F126',
    '05':'4:01G5 14:02G9 69:02L37 70:02L36 73:02L8 91:02L56-57 97:01L55 119:02R33 120:02R32 126:02R36-37 130:02R7 139:01R38-39 167:01F126 171:01F130 172:02F115 189:02F134',
    '06':'8:01G5 27:01G135 132:01L55 205:01R38-39 271:01F126 275:01F130 282:06F74',
    '07':'53:01G5 60:01G5 67:01G5 68:01G5 69:01G5 70:01G5 104:07L36 139:07L74 152:01L55 187:07R37 206:01R38-39 240:01F126 244:01F130 287:02F115',
    '08':'0:01G5 108:02L8 131:01L55 154:02R7 167:01R38-39 175:06F74 295:01F126 304:01F130 326:02F128',
    '10':'0:01G5 21:01G135 22:01G135 23:01G135 24:01G135 27:02G9 61:10G81 62:10G81 63:10G81 64:10G81 102:02L8 138:01L55 174:02R7 197:01R38-39 202:10F2 289:01F126 293:01F130 325:02F128',
    '11':'4:01G5 65:01L55 94:01R39 97:01R38 268:01F126 272:01F130',
    '12':'4:01G5 25:12G27 141:01L55 189:01R38-39 209:02F115 296:12F121-122 387:01F126 391:01F130',
    '14':'65:01L55 91:01R39 95:01F126 103:14F32-33 131:14F63',
    '15':'1:15G2-5 23:15G28 25:01G135 26:01G135 29:15G41 33:01G5 37:15G62 38:10G81 45:12G27 59:15L10 70:07L36 86:01L55 92:07L74 104:15L75 106:15L78-79 109:15L81 118:15R11-12 121:15R15 127:01R38 130:07R37 150:01R39 152:15R59 154:15R61-62 158:02F221 182:15F31-34 216:02F115 218:06F74 244:15F96 250:15F102-104 254:15F106 255:15F108 261:15F114-115 263:14F63 274:12F121-122 294:15F149-150 317:15F173 318:01F68 329:14F32-33 331:15F187 346:01F103 348:01F105 371:01F96 374:15F241 380:15F247 382:10F2',
    '18':'50:01G5 54:02G9 57:01G5 58:01G5 59:01G5 60:01G5 78:02L8 90:01L55 98:02R7 101:01R39 144:02F221 229:01F126',
    '19':'13:01G5 78:01L55 104:01R38-39 252:01F126 256:01F130 257:02F221',
    '20':'5:01G5 56:02L8 67:02L8 78:01L55 88:02R7 98:02R7 101:01R38-39 214:02F221 222:01F126 226:01F130',
    '21':'4:01G5 19:02G9 43:02L8 58:02L36-37 80:01L55 90:02R7 105:02R36-37 112:01R38-39 134:02F115 275:01F126 276:01F130',
    '22':'6:01G5 12:01G135 60:02L37 72:02L57 83:01L55 108:02R37 109:02R36 118:01R38-39 177:02F115 207:01F126 292:01F130',
    '23':'6:01G5 9:02G9 12:01G135 59:02L36-37 80:01L55 104:02R36-37 116:01R38-39 165:02F115 172:02F130-131 327:01F126 339:01F130',
    '25':'50:02L36-37 65:02L56-57 72:01L55 80:02R36-37 91:01R39 95:02F132 164:01F126',
    '26':'5:01G5 15:02G9 35:02L37 42:02L36 53:02L8 65:01L55 74:02R37 81:02R36 87:02R7 97:01R38-39 105:02F135 119:02F130 313:01F126 317:01F130',
    '27':'6:01G5 9:01G135 62:02L36-37 87:02L57 96:01L55 118:02R37 121:02R36 139:01R39 351:01F126',
    '28':'85:12G27 174:01L55 231:01R39 269:02F221 410:01F126',
    '30':'0:01G5 2:02G9 22:02L8 40:01L55 43:02R7 57:01R39 163:01F126',
    '32':'4:01G5 23:02G9 50:01L55 61:02L8 81:01R38-39 92:02R7 100:02F221 123:01F130 124:01F126 139:02F130-131',
    '33':'0:01G5 14:02G9 27:02L36-37 34:02L8 44:02L56-57 52:01L55 54:02R36 56:02R37 59:02R7 68:01R38-39 137:01F130 138:01F126',
    '36':'62:01L55 98:01R38-39 127:01F126 131:01F130',
    '37':'195:01L55 275:01R38 350:01F130 351:01F126',
    '39':'54:01L55 63:01R39 93:01F126',
    '41':'75:01L55 78:01R39 96:01F126',
    '43':'46:01L55 58:01R39 114:01F126',
    '44':'74:01L55 85:01R39 124:01F126',
    '45':'52:01L55 61:01R39 102:01F126',
    '46':'72:01L55 85:01R39 116:01F126',
    '47':'45:01L55 56:01R39 114:01F126',
    '50':'41:02G9 85:07L36 107:02L8 117:01L55 121:07L74 142:01R39 145:01R38 147:07R37 166:02R7 193:01F130 194:01F126 218:02F134-135 242:14F32-33',
    '51':'85:01L55 106:01R39 146:01F126',
    '52':'65:01L55 85:01R39 106:01F126',
    '53':'72:01L55 104:01R39 133:01F126',
    '54':'94:01L55 122:01R39 152:01F126',
    '55':'64:01L55 94:01R39 128:01F126',
    '56':'74:01L55 96:01R39 127:01F126',
    '57':'84:01L55 104:01R39 134:01F126',
    '58':'114:01L55 143:01R39 180:01F126'
};
//@end

// `numbers` has one per texel, for the spare channel of the relief texture.
// `panes` holds new paint for glass: one even tint, with the frame as it was.
export function surfaceMap({set,atlas:{width,height,pixels}}) {
    const list=unpack(packed[set.id.slice(0,2)]);
    if (!list.length) return null;
    const numbers=new Uint8Array(width*height), panes=[], full=width===2048, scale=width/2048, glass=number('glass');
    // The first row holds one swatch per palette entry. The reduced atlas mixes
    // its texels, so there every picture keeps to its first material.
    const index=new Map();
    if (full) for (let i=255;i>=0;i--) index.set(pixels[32*i]<<16|pixels[32*i+1]<<8|pixels[32*i+2],i);
    for (const [sprite,tag] of list) {
        const {main,frame,blocks}=surfaces.get(tag);
        const left=(sprite&31)*64*scale, top=((sprite>>5)*80+8)*scale, wide=64*scale, high=80*scale;
        for (let y=top;y<top+high;y++) for (let x=left;x<left+wide;x++) {
            const p=y*width+x, [r,g,b,a]=pixels.subarray(4*p,4*p+4);
            const ink=full && blocks.size ? blocks.get(index.get(r<<16|g<<8|b)>>4) : 0;
            // Glass leaves every other texel clear. The reduced atlas mixes those
            // in, and clears the frame instead.
            numbers[p]=frame===main ? ink || main : (a<128)===full ? main : ink || frame;
        }
        if (full && main===glass) panes.push(evenTint(sprite));
        // Shapes painted in plain inks have no texel of their own. The empty
        // corner of the cell lists the material of each block for them.
        for (let block=0;block<16;block++) numbers[top*width+left+block]=blocks.get(block) ?? main;
    }
    // The painter dithered the glass. Mix that into the one color it stands for,
    // half clear everywhere, so that filtering finds the frame and nothing else.
    function evenTint(sprite) {
        const x=(sprite&31)*64, y=(sprite>>5)*80+8, w=64, h=80, paint=new Uint8Array(4*w*h), sum=[0,0,0], clear=[];
        // A bar's shaded side is dithered into the pane as single texels.
        const isGlass=(u,v)=>u<0 || v<0 || u>=w || v>=h || numbers[(y+v)*width+x+u]===glass, teeth=[];
        for (let v=0;v<h;v++) for (let u=0;u<w;u++) if (!isGlass(u,v) && isGlass(u,v-1) && isGlass(u,v+1) &&
            [-1,1].some(side=>[-1,0,1].every(step=>isGlass(u+side,v+step)))) teeth.push((y+v)*width+x+u);
        for (const p of teeth) numbers[p]=0;
        let n=0;
        for (let q=0;q<w*h;q++) {
            const p=(y+Math.floor(q/w))*width+x+q%w, texel=pixels.subarray(4*p,4*p+4);
            paint.set(texel,4*q);
            if (numbers[p]!==glass && numbers[p]) continue;
            clear.push(q);
            if (numbers[p] && texel[3]>127) { n++; for (let c=0;c<3;c++) sum[c]+=texel[c]; }
            numbers[p]=glass;
        }
        if (n) for (const q of clear) paint.set([...sum.map(c=>Math.round(c/n)),128],4*q);
        return {x,y,width:w,height:h,pixels:paint};
    }
    return {numbers,panes};
}

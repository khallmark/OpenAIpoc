// The original paint. The ground takes it from the player's own map, so its GLB
// holds only places in these pictures, see source/ground.py.
export const width = 4096;
const cellWidth = 65, cellHeight = 49, cell = cellWidth*cellHeight;
const clamp = (x,a,b) => Math.min(b,Math.max(a,x));

export function readMap(bytes) {
    const at = (type,offset,count) => new type(bytes.buffer.slice(bytes.byteOffset+offset,bytes.byteOffset+offset+count*type.BYTES_PER_ELEMENT));
    const layout = at(Uint16Array,0,100000), colors = at(Uint8Array,200000,768);
    const count = (bytes.length-200768)/(1024+cell);
    if (!Number.isInteger(count)) throw Error('Incomplete alien map');
    const tops = at(Uint8Array,200768,count*1024), art = at(Uint8Array,200768+count*1024,count*cell);
    // OpenApoc drops the two rock tiles that hang in the air here.
    for (const z of [6,7]) layout[z*10000+18*100+57] = 0;
    return {layout,colors,tops,art};
}

/** An RGB picture that remembers which pixels are painted. */
export class Picture {
    constructor(w,h) { this.w=w;this.h=h;this.rgb=new Float32Array(w*h*3);this.on=new Uint8Array(w*h); }
    get(u,v) { const p=(clamp(Math.floor(v),0,this.h-1)*this.w+clamp(Math.floor(u),0,this.w-1))*3;return this.rgb.subarray(p,p+3); }
    set(u,v,color) { const p=v*this.w+u;this.rgb.set(color,p*3);this.on[p]=1; }
    /** Continue the nearest paint into the empty pixels. */
    extend() {
        const near=new Int32Array(this.w*this.h).fill(-1),queue=[];
        this.on.forEach((on,p)=>{if(on){near[p]=p;queue.push(p)}});
        for (const p of queue) for (const q of [p%this.w?p-1:-1,(p+1)%this.w?p+1:-1,p-this.w,p+this.w]) {
            if (q<0||q>=near.length||near[q]>=0) continue;
            near[q]=near[p];queue.push(q);
        }
        near.forEach((q,p)=>{if(q!==p)this.rgb.copyWithin(p*3,q*3,q*3+3)});
        return this;
    }
    /** Bring the colors closer to their average. */
    soften(k) {
        const mean=[0,0,0],n=this.w*this.h;
        this.rgb.forEach((v,i)=>{mean[i%3]+=v/n});
        this.rgb.forEach((v,i)=>{this.rgb[i]+=(mean[i%3]-v)*k});
        return this;
    }
}

export function painter({layout,colors,art}) {
    const rgb = c => colors.subarray(3*c,3*c+3);
    const pictures = [];
    let x = 0, y = 0, row = 0;
    /** Reserve a place on the sheet. Returns picture coordinates to sheet coordinates. */
    function sheet(picture) {
        if (x+picture.w+4>width) {x=0;y+=row+4;row=0}
        const left=x+2,top=y+2;
        x+=picture.w+4;row=Math.max(row,picture.h);
        pictures.push({picture,left,top});
        return (u,v)=>[left+clamp(u,.5,picture.w-.5),top+clamp(v,.5,picture.h-.5)];
    }
    /** The pixel a tile shows at a sprite position, or nothing. */
    const pixel = (id,u,v) => {
        const c=u>=0&&v>=0&&u<cellWidth&&v<cellHeight?art[id*cell+Math.floor(v)*cellWidth+Math.floor(u)]:0;
        return c?rgb(c):null;
    };
    /** Read a patch of paint through a function, as for a slanted wall. */
    function patch(w,h,sample) {
        const picture=new Picture(w,h);
        for (let v=0;v<h;v++) for (let u=0;u<w;u++) {const c=sample(u,v);if(c)picture.set(u,v,c)}
        return picture.extend();
    }
    // Upright stone, from the unshadowed cliff sprite. Straighten its slant.
    const wall = id => patch(32,16,(u,v)=>pixel(id,28+u,18+u/2-15+v)).soften(.45);
    const extra = {960:()=>wall(22),961:()=>wall(25),962:()=>patch(4,4,()=>[9,10,12])};
    const cells = new Map();
    /** A place in the ground's pictures, 32 to a row in cells of 128 by 64: the sprite of each tile, then two walls and the dark. */
    function ground(u,v) {
        const id=32*Math.floor(v/64)+Math.floor(u/128);
        for (const id of cells.size?[]:[960,961,962]) cells.set(id,sheet(extra[id]()));
        if (!cells.has(id)) cells.set(id,sheet(patch(cellWidth,cellHeight,(x,y)=>pixel(id,x,y))));
        return cells.get(id)(u%128,v%64);
    }
    /** Everything reserved so far as one RGBA sheet. */
    function paint() {
        const height=y+row+8,pixels=new Uint8Array(width*height*4);
        for (const {picture,left,top} of pictures) for (let v=0;v<picture.h;v++) for (let u=0;u<picture.w;u++) {
            pixels.set([...picture.rgb.subarray((v*picture.w+u)*3,(v*picture.w+u)*3+3),255],((top+v)*width+left+u)*4);
        }
        return pixels;
    }
    return {sheet,ground,paint};
}

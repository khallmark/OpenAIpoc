// Bundled with the signed app. All inputs are data, never executable disc content.
import {collect} from './disc.js';
import {bake} from './livepack.js';

globalThis.buildIndex = patches => {
    const packs=collect(path=>{
        const data=readDisc(path);
        if (!data) throw Error('Cannot read '+path);
        return new Uint8Array(data);
    }, path=>JSON.parse(listDisc(path)), JSON.parse(patches));
    globalThis.packAt = i => JSON.stringify(packs[i]);
    return packs.map(p=>p.id).join(',');
};

// JavaScriptCore has typed arrays but no DOM or browser codecs.
globalThis.TextDecoder = class {
    decode(bytes) {
        let s='';
        for (let i=0; i<bytes.length; i+=8192) s+=String.fromCharCode(...bytes.subarray(i,i+8192));
        return decodeURIComponent(escape(s));
    }
};
globalThis.TextEncoder = class {
    encode(s) { return Uint8Array.from(unescape(encodeURIComponent(s)), c=>c.charCodeAt(0)); }
};
globalThis.Blob = class {
    constructor([bytes]) { this.bytes=bytes; }
    async arrayBuffer() { return this.bytes.slice().buffer; }
};
globalThis.console = {warn: (...args)=>report(args.join(' '))};
globalThis.makeTiles = (json,stamp) => {
    bake(JSON.parse(json),stamp,readModelFile).then(chunks=>{
        for (const chunk of chunks) writeChunk(chunk);
        finish('');
    }).catch(e=>finish(String(e)+' '+e.stack));
};

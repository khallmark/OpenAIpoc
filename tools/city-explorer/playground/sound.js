// Only read the weapon directories of a locally selected ISO 9660 image.
// Never put the original PCM in the public viewer or send the file anywhere.
export async function readSounds(iso) {
    const block=2048, text=new TextDecoder();
    async function read(start,size) {
        if (!size || size>1024*1024 || start+size>iso.size) throw Error('Invalid disc extent');
        return new DataView(await iso.slice(start,start+size).arrayBuffer());
    }
    const volume=await read(16*block,block);
    if (text.decode(new Uint8Array(volume.buffer,1,5))!=='CD001') throw Error('Not an ISO');
    const extent=(v,p)=>[block*v.getUint32(p+2,true),v.getUint32(p+10,true)];
    async function directory(location) {
        const v=await read(...location), entries=new Map();
        for (let p=0;p<v.byteLength;) {
            const length=v.getUint8(p);
            if (!length) {p+=block-p%block;continue;}
            if (length<34 || p+length>v.byteLength) throw Error('Invalid disc directory');
            const name=text.decode(new Uint8Array(v.buffer,p+33,v.getUint8(p+32))).split(';')[0];
            entries.set(name.toLowerCase(),extent(v,p));
            p+=length;
        }
        return entries;
    }
    const root=await directory(extent(volume,156)), game=await directory(root.get('xcom3'));
    const raw=await directory(game.get('rawsound')), samples=new Map();
    for (const area of ['strategc','tactical','extra']) {
        const folder=await directory(raw.get(area));
        for (const group of area==='extra'?['']:['weapons','explosns']) {
            const files=group ? await directory(folder.get(group)) : folder;
            for (const [name,location] of files) {
                if (!name.endsWith('.raw') || (!group && name!=='mbspread.raw')) continue;
                const key=[area,group,name.slice(0,-4)].filter(Boolean).join('/');
                samples.set(key,new Uint8Array((await read(...location)).buffer));
            }
        }
    }
    if (!samples.has('tactical/weapons/megcanon') || !samples.has('strategc/weapons/mcannon'))
        throw Error('Missing weapons');
    return samples;
}

export function player(context,samples) {
    const active=new Set(), buffers=new Map();
    const gain=context.createGain();
    gain.gain.value=.23;
    gain.connect(context.destination);
    return {
        play(events,from,to) {
            for (const {time,file} of events) {
                if (time<=from || time>to || !samples.has(file)) continue;
                if (!buffers.has(file)) {
                    const bytes=samples.get(file), buffer=context.createBuffer(1,bytes.length,22050);
                    const pcm=buffer.getChannelData(0);
                    bytes.forEach((v,i)=>pcm[i]=(v-128)/128);
                    buffers.set(file,buffer);
                }
                const source=context.createBufferSource();
                source.buffer=buffers.get(file);
                source.connect(gain);
                source.onended=()=>active.delete(source);
                active.add(source);
                source.start();
            }
        },
        stop() {
            for (const source of active) source.stop();
            active.clear();
        }
    };
}

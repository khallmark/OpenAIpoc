// Draws a model from the library that import_model.py made light enough for a prop.
const materials={plate:'steel',trim:'chrome',dark:'plastic',paint:'paint',suit:'fabric',grip:'plastic',visor:'glass',glass:'glass',
    glow:'glaze',skin:'matte',hide:'leather',vein:'leather',gill:'glaze',claw:'plastic'};

function unpack(text, Kind) {
    const raw=atob(text), bytes=Uint8Array.from(raw,c=>c.charCodeAt(0));
    return new Kind(bytes.buffer);
}

// `look` names an ink for each part, which a copy can replace. `surface` gives its
// material. `draw` puts the model inside a `build`, as often as needed: its nose
// points along y, and `scale` is the map units for one unit of the model. Turn or
// tip it with the kit's `at` and `within`.
export function library({look,unit,points,faces,keys}) {
    const names=Object.keys(look), p=unpack(points,Int16Array), f=unpack(faces,Uint16Array), key=unpack(keys,Uint8Array);
    return {
        look,
        surface:name=>materials[name.split('/')[0].split('.').at(-1)],
        draw(k, scale=1) {
            const s=unit*scale;
            for (let i=0;i<key.length;i++) {
                // The library has y up and z ahead. Maps have z up, and are mirrored.
                const [a,b,c]=[0,1,2].map(j=>{ const n=3*f[3*i+j]; return [p[n]*s,p[n+2]*s,p[n+1]*s/k.tall]; });
                const u=b.map((v,j)=>(v-a[j])*(j===2 ? k.tall : 1)), v=c.map((w,j)=>(w-a[j])*(j===2 ? k.tall : 1));
                const n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]], size=Math.hypot(...n);
                if (!size) continue;
                // Mirroring turns every triangle inside out, so `n` points into the model.
                const inside=a.map((q,j)=>(q+b[j]+c[j])/3+n[j]/size*.1/(j===2 ? k.tall : 1));
                k.face([a,b,c],inside,names[key[i]]);
            }
        },
    };
}

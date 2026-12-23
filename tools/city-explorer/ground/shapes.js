// Geometry kit for the reusable props. A family builds each shape once around
// the origin, standing on z=0. Copies are only moved, turned and recolored.
// One vertical unit is as long as 1.633 horizontal ones.
export const tall=1.633;

const cross=([a,b,c],[d,e,f])=>[b*f-c*e,c*d-a*f,a*e-b*d];
const less=(a,b)=>a.map((v,i)=>v-b[i]);
const mean=points=>[0,1,2].map(i=>points.reduce((n,p)=>n+p[i],0)/points.length);

// An ink is a palette index, a name for each copy to fill in, or
// {uv:[[u,v],...]} to paint a face from the original sprite.
// Every face is flat: the renderer culls each vertex by its own normal.
// `fine` rounds the turned parts further and takes the edge off plain boxes.
export function build(make, shape, fine=false) {
    const parts=[{motion:null,faces:[]}];
    let out=parts[0].faces, place=p=>p;

    function face(points, inside, ink, both) {
        const p=points.map(place), middle=mean(p);
        // Newell's method survives the repeated points at the end of a loft.
        let normal=[0,0,0];
        p.forEach((a,i)=>{
            const n=cross(less(a,middle),less(p[(i+1)%p.length],middle));
            normal=normal.map((v,j)=>v+n[j]);
        });
        normal[2]/=tall;
        const size=Math.hypot(...normal);
        if (size<1e-7) return;
        const away=less(middle,place(inside));
        const sign=normal[0]*away[0]+normal[1]*away[1]+normal[2]*away[2]*tall*tall<0 ? -1 : 1;
        normal=normal.map(v=>v*sign/size);
        for (let i=1;i<p.length-1;i++) {
            if ([[0,i],[i,i+1],[i+1,0]].some(([a,b])=>Math.hypot(...less(p[a],p[b]))<1e-7)) continue;
            const uv=ink?.uv && [0,i,i+1].map(j=>ink.uv[j]);
            out.push({points:[p[0],p[i],p[i+1]],normal,ink:uv ? {uv} : ink});
            if (both) out.push({points:[p[0],p[i],p[i+1]],normal:normal.map(v=>-v),ink:uv ? {uv} : ink});
        }
    }

    // Join rings that have the same number of points. The ink can depend on
    // the band and the side.
    function loft(rings, ink, {caps=true, open=false}={}) {
        const pick=typeof ink==='function' ? ink : ()=>ink;
        const n=rings[0].length;
        for (let i=1;i<rings.length;i++) {
            const inside=mean([...rings[i-1],...rings[i]]);
            for (let j=0;j<(open ? n-1 : n);j++) {
                const k=(j+1)%n;
                face([rings[i-1][j],rings[i-1][k],rings[i][k],rings[i][j]],inside,pick(i-1,j));
            }
        }
        if (!caps) return;
        const last=rings.length-1;
        for (const [end,next,band] of [[rings[0],rings[1],0],[rings[last],rings[last-1],last-1]])
            face(end,mean(next),pick(band,-1));
    }

    function box([x,y,z],[X,Y,Z],ink,bevel=0) {
        const least=Math.min(X-x,Y-y,(Z-z)*tall);
        if (fine && !bevel && least>.5) bevel=Math.min(.16,least*.2);
        if (!bevel) {
            const ring=h=>[[x,y,h],[X,y,h],[X,Y,h],[x,Y,h]];
            return loft([ring(z),ring(Z)],ink);
        }
        const c=bevel, d=c/tall;
        const ring=(h,e)=>[[x+c,y+e],[X-c,y+e],[X-e,y+c],[X-e,Y-c],[X-c,Y-e],[x+c,Y-e],[x+e,Y-c],[x+e,y+c]].map(([a,b])=>[a,b,h]);
        loft([ring(z,c),ring(z+d,0),ring(Z-d,0),ring(Z,c)],ink);
    }

    // Turn a [radius,height] profile. It may double back to hollow a bowl,
    // so each band faces the side its direction of travel puts outside.
    function lathe(profile, ink, {at=[0,0],sides=16,squash=[1,1],phase=0}={}) {
        const more=!fine || sides>20 ? 1 : sides<9 ? 3 : 2;
        const pick=typeof ink==='function' ? (band,j)=>ink(band,Math.floor(j/more)) : ()=>ink;
        sides*=more;
        phase*=more;
        const point=(r,z,j)=>{
            const a=(j+phase)*2*Math.PI/sides;
            return [at[0]+r*squash[0]*Math.cos(a),at[1]+r*squash[1]*Math.sin(a),z];
        };
        for (let i=1;i<profile.length;i++) {
            const [r,z]=profile[i-1], [R,Z]=profile[i];
            const length=Math.hypot(R-r,(Z-z)*tall) || 1;
            // The middle of a flat side lies inside the circle.
            const flat=(r+R)/2*Math.cos(Math.PI/sides);
            for (let j=0;j<sides;j++) {
                const inside=point(flat-(Z-z)*tall/length*.1,(z+Z)/2+(R-r)/length*.1/tall,j+.5);
                face([point(r,z,j),point(r,z,j+1),point(R,Z,j+1),point(R,Z,j)],inside,pick(i-1,j));
            }
        }
    }

    // A round bar through any path. Radii may vary along it.
    function tube(path, radius, ink, sides=6) {
        if (fine && Math.max(...[radius].flat())>.15) sides=Math.max(sides,Math.min(12,sides*2));
        const real=path.map(([x,y,z])=>[x,y,z*tall]);
        const unit=v=>{ const n=Math.hypot(...v)||1; return v.map(k=>k/n); };
        let side;
        const rings=real.map((p,i)=>{
            const way=unit(less(real[Math.min(i+1,real.length-1)],real[Math.max(i-1,0)]));
            if (!side) side=unit(cross(way,Math.abs(way[2])>.9 ? [1,0,0] : [0,0,1]));
            else {
                const along=side[0]*way[0]+side[1]*way[1]+side[2]*way[2];
                side=unit(side.map((v,j)=>v-along*way[j]));
            }
            const up=cross(way,side), r=Array.isArray(radius) ? radius[i] : radius;
            return Array.from({length:sides},(_,j)=>{
                const a=j*2*Math.PI/sides, c=r*Math.cos(a), s=r*Math.sin(a);
                const q=p.map((v,k)=>v+c*side[k]+s*up[k]);
                return [q[0],q[1],q[2]/tall];
            });
        });
        loft(rings,ink);
    }

    // Push a flat convex outline along one axis. The outline lists the other
    // two axes in x, y, z order.
    function prism(outline, axis, from, to, ink) {
        const n='xyz'.indexOf(axis);
        const ring=v=>outline.map(p=>{ const q=[...p]; q.splice(n,0,v); return q; });
        loft([ring(from),ring(to)],ink);
    }

    function ball([x,y,z],[a,b,c],ink,{sides=12,rows=7}={}) {
        if (fine) { sides=Math.max(sides,16); rows=Math.max(rows,9); }
        const rings=Array.from({length:rows+1},(_,i)=>{
            const t=(i/rows-.5)*Math.PI;
            return Array.from({length:sides},(_,j)=>{
                const u=j*2*Math.PI/sides;
                return [x+a*Math.cos(t)*Math.cos(u),y+b*Math.cos(t)*Math.sin(u),z+c*Math.sin(t)];
            });
        });
        loft(rings,ink,{caps:false});
    }

    // Thin leaves and paper need both sides.
    const sheet=(points,ink)=>{
        const [a,b,c]=points, n=cross(less(b,a),less(c,a));
        face(points,less(mean(points),n),ink,true);
    };

    // Place everything drawn inside with a point transform.
    function within(transform, draw) {
        const outer=place;
        place=p=>outer(transform(p));
        draw();
        place=outer;
    }
    // Turn about z in degrees, then move.
    const at=([x,y,z=0],yaw,draw)=>{
        const a=yaw*Math.PI/180, c=Math.cos(a), s=Math.sin(a);
        within(([u,v,w])=>[x+c*u-s*v,y+s*u+c*v,z+w],draw);
    };

    // Parts redrawn on every animated frame. kind is 'spin', 'screen',
    // 'lamp' or 'beam'. A spin needs a pivot, an axis and turns per second.
    function moving(motion, draw) {
        const outer=out, point=motion.pivot && place(motion.pivot);
        const tip=motion.axis && place(motion.pivot.map((v,i)=>v+motion.axis[i]/(i===2 ? tall : 1)));
        const axis=tip && less(tip,point).map((v,i)=>i===2 ? v*tall : v);
        const part={motion:{...motion,pivot:point,axis:axis && axis.map(v=>v/Math.hypot(...axis))},faces:[]};
        parts.push(part);
        out=part.faces;
        draw();
        out=outer;
    }

    make({face,loft,box,lathe,tube,prism,ball,sheet,within,at,moving,tall},shape);
    return parts;
}

// Keep the side of a polygon past `limit` on one axis. New corners blend every
// number the old ones carry.
export function clip(poly, axis, limit, sign) {
    const result=[];
    let a=poly.at(-1);
    for (const b of poly) {
        const u=(a[axis]-limit)*sign, v=(b[axis]-limit)*sign;
        if (u*v<0) result.push(a.map((x,i)=>i===axis ? limit : x+(b[i]-x)*u/(u-v)));
        if (v>=0) result.push(b);
        a=b;
    }
    return result;
}

// Turn, lean and move a finished shape. Lean is [about x, about y] in degrees.
export function rigid({at=[12,12],yaw=0,lean=[0,0],scale=1}) {
    const [a,b,c]=[yaw,...lean].map(v=>v*Math.PI/180);
    const turn=([x,y,z])=>{
        [y,z]=[y*Math.cos(b)-z*Math.sin(b),y*Math.sin(b)+z*Math.cos(b)];
        [x,z]=[x*Math.cos(c)+z*Math.sin(c),z*Math.cos(c)-x*Math.sin(c)];
        return [x*Math.cos(a)-y*Math.sin(a),x*Math.sin(a)+y*Math.cos(a),z];
    };
    const move=([x,y,z])=>{
        const p=turn([x*scale,y*scale,z*scale*tall]);
        return [at[0]+p[0],at[1]+p[1],(at[2]??2)+p[2]/tall];
    };
    return {turn,move};
}

// The renderer's wood grain follows the map, not the prop, so only a family
// that asks for it gets grain. The rest look the same from any side.
export function place(parts, copy) {
    const {turn,move}=rigid(copy), look=copy.look ?? {}, coat=copy.family?.grain ? 0 : 1;
    return parts.map(({motion,faces})=>{
        const data=[], keys=[];
        for (const {points,normal,ink} of faces) {
            const n=turn(normal), index=typeof ink==='string' ? look[ink] : ink;
            keys.push(ink);
            if (index===undefined) throw Error(`No ink for ${ink}`);
            points.forEach((p,i)=>data.push(...move(p),...n,...(index.uv ? index.uv[i] : [-index,coat])));
        }
        return {data,keys,motion:motion && {...motion,...(motion.pivot && {pivot:move(motion.pivot),axis:turn(motion.axis)})}};
    });
}

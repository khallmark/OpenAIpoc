// For the Lighting button. The path tracer of pathtrace.js for City.
//
// Traced: every triangle of the map, for the sun or moon, the street lamps the
// viewer already lists, shots, bounced light and reflections in wet paving,
// glass and metal. Lit windows are the viewer's own pattern; rays that reach
// one bring its light back. Invented: orbs and balls. Not traced: vehicles,
// smoke and debris, which are drawn on top and cast no shadow; clouds and rain
// ripples. A building keeps its undamaged shape for rays while it collapses.
import {tree, WIDTH, FIRST} from './trace.js';
import {createCore, staging} from './pathtrace.js';
import {lavaGLSL} from './lava.js';
const RISE=Math.sqrt(2/3);

const rays=`
vec4 rayTexel(highp sampler2D data, int i) { return texelFetch(data,ivec2(i%${WIDTH},i/${WIDTH}),0); }
uniform sampler2D rayNodes, rayTriangles, rayParts, rayPaint, atlas, materials, street;
${lavaGLSL}
uniform ivec2 raySpan;
uniform float night, alienMap; // 1 in the Alien Dimension: no panes, but lava and crystals.
// Lava and crystals keep some of their glow by day, as in the viewer.
float dark() { return max(night,.4*alienMap); }
int lampSlots() { return textureSize(street,0).x/400; }
struct Hit { float t; vec3 normal; vec2 uv; float plain, tube, height, kind; int triangle, turn; }; // kind: the numbers of alien/shapes.mjs
bool boxMet(vec3 from, vec3 inverse, vec3 low, vec3 high, float far) {
    vec3 a=(low-from)*inverse, b=(high-from)*inverse, n=min(a,b), f=max(a,b);
    return max(max(n.x,n.y),max(n.z,0.))<=min(min(f.x,f.y),min(f.z,far));
}
vec3 turned(vec3 v, int k) { return k==1 ? vec3(-v.y,v.x,v.z) : k==2 ? vec3(-v.xy,v.z) : k==3 ? vec3(v.y,-v.x,v.z) : v; }
bool follow(vec3 o, vec3 d, float reach, bool any, bool front, out Hit hit) {
    vec3 start=o/AXES, way=d*reach/AXES;
    way+=vec3(equal(way,vec3(0.)))*1e-6;
    vec3 from=start, ray=way, inverse=1./ray;
    float best=1.;
    int node=raySpan.x, last=raySpan.y, back=0, k=0;
    bool inside=false, found=false;
    vec4 mesh=vec4(0.);
    for (int guard=0;guard<4000;guard++) {
        if (node>=last) {
            if (!inside) break;
            inside=false; node=back; last=raySpan.y; from=start; ray=way; inverse=1./ray;
            continue;
        }
        vec4 low=rayTexel(rayNodes,2*node), high=rayTexel(rayNodes,2*node+1);
        if (!boxMet(from,inverse,low.xyz,high.xyz,best)) { node=int(low.w); continue; }
        node++;
        if (high.w<0.) continue;
        if (!inside) {
            vec4 pose=rayTexel(rayParts,2*int(high.w));
            mesh=rayTexel(rayParts,2*int(high.w)+1);
            k=int(pose.w);
            back=node; node=int(mesh.x); last=int(mesh.y); inside=true;
            from=turned(start-pose.xyz,(4-k)&3); ray=turned(way,(4-k)&3); inverse=1./ray;
            continue;
        }
        int leaf=int(high.w), first=leaf/8;
        for (int i=first;i<first+leaf%8;i++) {
            vec3 a=rayTexel(rayTriangles,3*i).xyz, u=rayTexel(rayTriangles,3*i+1).xyz-a, v=rayTexel(rayTriangles,3*i+2).xyz-a;
            vec3 p=cross(ray,v);
            float det=dot(u,p);
            if (abs(det)<1e-8) continue;
            vec3 s=(from-a)/det, q=cross(s,u);
            float x=dot(s,p), y=dot(ray,q), t=dot(v,q);
            if (x<0. || y<0. || x+y>1. || t<=0. || t>=best) continue;
            if (any) return true;
            vec4 ab=rayTexel(rayPaint,2*i), c=rayTexel(rayPaint,2*i+1);
            best=t; found=true;
            vec3 n=turned(normalize(cross(u*AXES,v*AXES)),k);
            hit=Hit(t*reach,dot(n,d)>0. ? -n : n,ab.xy+x*(ab.zw-ab.xy)+y*(c.xy-ab.xy),c.z,mesh.z,from.z+ray.z*t,c.w,i,k);
        }
    }
    return found;
}
vec3 linear(vec3 c) { return c*c*(.3*c+.7); }
float glassOf(vec3 c) { return smoothstep(.14,.43,c.b-c.r)*smoothstep(.26,.64,c.b); }
// The viewer's rules for which panes are lit, its lamp heads and tube fixtures.
// Strength in w.
vec4 litOf(vec3 c, float mask, Hit hit, vec3 p, float blur, vec4 look) {
    vec3 n=hit.normal;
    if (alienMap>0.) {
        vec3 at=vec3(0.);
        float hot=hit.kind==3. ? lavaMask(c,p,n,at) : 0.;
        if (hot<=0.) return vec4(c,hit.kind==4. ? 1.2 : 0.);
        // The melt shines, and its light must not turn the black crust red.
        vec3 melt=magma(p,n,at,look);
        return vec4(melt*mix(.5,1.,smoothstep(.15,.6,melt.r)),4.5*hot);
    }
    if (hit.tube<0.) {
        vec2 offset=abs(mod(p.xy,32.)-16.);
        float d=9.;
        if (hit.tube==-3.) d=length(vec3(offset-10.75,min(abs(hit.height-6.5),abs(hit.height-42.))));
        else if (hit.tube==-2.) d=length(vec3(max(0.,min(offset.x,offset.y)-4.),max(offset.x,offset.y)-9.4,hit.height-13.9));
        float core=1.-smoothstep(.55,1.6,d);
        return core>0. ? vec4(1.,.62,.23,2.*core) : vec4(c*vec3(.5,1.,.8),.45*glassOf(c));
    }
    ivec2 cell=clamp(ivec2(p.xy/8.),ivec2(0),ivec2(399));
    for (int i=0;i<2;i++) {
        vec4 l=texelFetch(street,ivec2(cell.x*lampSlots()+i,cell.y),0)*255.;
        if (l.w==0.) break;
        vec3 v=vec3(vec2(cell)*8.+4.+(l.xy-128.)*.5,l.z)-p;
        if (length(v.xy)<3.5 && abs(v.z)<1.1) return vec4(1.,.8,.5,6.);
    }
    float u=abs(n.x)>abs(n.y) ? p.y : p.x;
    vec2 pane=vec2(u/5.,p.z/6.), edge=abs(fract(pane)-.5);
    float inner=(1.-smoothstep(.33,.46,edge.x))*(1.-smoothstep(.25,.38,edge.y));
    float seed=fract(sin(dot(floor(pane),vec2(17.37,35.2)))*413.7);
    float panes=mix(inner*step(.38,seed),.21,blur);
    // Weakly blue wall paint is not a pane. The viewer hardly lights it, but
    // here it would glow like one.
    float source=max(mask,glassOf(c)*.8);
    source*=smoothstep(.3,.65,source);
    float on=source*panes*(1.-smoothstep(.08,.35,abs(n.z)))*step(21.,p.z);
    return vec4(mix(vec3(1.,.38,.06),vec3(1.,.81,.37),seed),2.2*on);
}
// The alien paint is already evened out, so it keeps closer to its palette.
vec3 painted(vec3 c, float shade) { return alienMap>0. ? min(vec3(1.),c*mix(1.,shade*1.992,.3))*vec3(.8,.84,.9) : min(vec3(1.),c*shade*1.992); }
void look(Hit hit, vec3 at, out vec3 albedo, out vec3 glow) {
    vec3 c=texelFetch(atlas,ivec2(hit.uv),0).rgb;
    vec4 m=texelFetch(materials,ivec2(hit.uv),0), lit=litOf(c,m.a,hit,at/AXES,0.,vec4(0.,0.,1.,1.));
    albedo=linear(hit.plain>0. ? c : painted(c,m.b));
    glow=dark()*lit.rgb*lit.rgb*lit.w*2.4;
}
void lampAt(int i, vec3 at, out vec4 lamp, out vec3 glow) {
    ivec2 cell=ivec2(floor(at.xy/8.));
    lamp=vec4(at+vec3(0.,0.,40.),1.); glow=vec3(0.);
    if (any(lessThan(cell,ivec2(0))) || any(greaterThan(cell,ivec2(399)))) return;
    if (alienMap>0.) {
        vec4 source=lavaSource(cell,i);
        if (source.w==0.) return;
        lamp=vec4((source.xyz+vec3(0,0,5))*AXES,3.);
        glow=vec3(1.,.12,.004)*850.*lavaPower(source.xyz)*(1.-smoothstep(12.,38.,distance(at,lamp.xyz)));
        return;
    }
    if (night<=0.) return;
    vec4 l=texelFetch(street,ivec2(cell.x*lampSlots()+i,cell.y),0)*255.;
    if (l.w<1.) return;
    // Just under the lamp head, or its own housing would shade it.
    vec3 p=vec3(vec2(cell)*8.+4.+(l.xy-128.)*.5,l.z-1.6), v=p-at/AXES;
    float far=length(v);
    lamp=vec4(p*AXES,.7);
    glow=night*vec3(1.,.44,.13)*340.*smoothstep(.1,.75,v.z/max(.01,far))*(1.-smoothstep(16.,35.,far));
}
float housing(vec3 lamp, vec3 d) { return .6; }`;

const projection=`
// The viewer's overview camera, backwards. Its depth mixes unscaled heights.
vec3 toWorld(vec2 frag, float d) {
    vec2 xy=((frag/viewport)*2.-1.)/scale;
    float c=angle.w*AXES.z, t=angle.z, z=(d-.5)*10000.;
    vec2 plane=vec2(-t*xy.y-c*z,c*xy.y-t*z)/(t*t+c*c);
    return center+vec3(vec2(angle.y,-angle.x)*xy.x+angle.xy*plane.x,plane.y);
}
vec3 clipOf(vec3 p, vec4 turn, vec2 size, vec2 shift) {
    vec3 v=p-center;
    float depth=dot(v.xy,turn.xy), c=turn.w*AXES.z;
    return vec3(vec2(dot(v.xy,vec2(turn.y,-turn.x)),v.z*c-depth*turn.z)*size+shift,-(depth*c+v.z*turn.z)/5000.);
}`;

const world={rise:RISE, projection, rays, rough:'.012', level:'.03', seen:'.35', start:'.7',
    // Keep the crystal volume. Hot sources go through direct()'s shadow rays.
    ambient:`    if (alienMap>0.) { vec3 spill=texture(bounce,(place.xyz+n*8.)/vec3(3200.,3200.,192.)).rgb; fill+=(.1+.9*night)*spill*spill*3.*(1.-smoothstep(.03,.2,spill.r-spill.b)); }`, strips:false, normals:true, sky:`uniform sampler3D bounce;
vec3 skyAt(vec3 d, bool seen) {
    vec3 c=mix(fill*1.6+night*vec3(.03,.024,.036),fill*.8,pow(clamp(d.z,0.,1.),.45));
    if (d.z<0.) c*=.3;
    if (seen) c+=sunTint*4.*smoothstep(.9985,.9995,dot(d,sun));
    return c;
}`};

// How many texels of the art one pixel covers on the surface that was hit, along
// the wider of the two screen axes. Roads and pavements carry four texels to
// the map unit and a wall seen at a slant more than that, so the size of a
// pixel on the map says too little.
export const footprintGLSL=`
vec2 texelsAlong(vec3 across, vec3 eye, vec3 u, vec3 v, vec2 s, vec2 t) {
    vec3 n=cross(u,v);
    float facing=dot(n,eye);
    // The step on the surface that one pixel across the screen covers.
    vec3 step=across-eye*dot(n,across)/(abs(facing)<1e-6 ? 1e-6 : facing);
    return (s*dot(cross(step,v),n)+t*dot(cross(u,step),n))/dot(n,n);
}
float footprint(Hit hit, vec3 eye) {
    int i=hit.triangle, back=(4-hit.turn)&3;
    vec3 a=rayTexel(rayTriangles,3*i).xyz, u=(rayTexel(rayTriangles,3*i+1).xyz-a)*AXES, v=(rayTexel(rayTriangles,3*i+2).xyz-a)*AXES;
    vec4 ab=rayTexel(rayPaint,2*i), c=rayTexel(rayPaint,2*i+1);
    vec3 right=vec3(angle.y,-angle.x,0.), up=cross(right,eye), here=turned(eye,back);
    vec2 dx=texelsAlong(turned(right,back)*texel,here,u,v,ab.zw-ab.xy,c.xy-ab.xy);
    vec2 dy=texelsAlong(turned(up,back)*texel,here,u,v,ab.zw-ab.xy,c.xy-ab.xy);
    return sqrt(max(dot(dx,dx),dot(dy,dy)));
}`;

const surface=(head,balls,reconstruct)=>`${head(world)}${balls}${rays}
uniform sampler2D image, seenNormals, sceneDepth;
uniform highp usampler2D surfaceNumbers;
uniform float polish, texel, wet, lampOn;
layout(location=0) out vec4 paint;
layout(location=1) out vec4 place;
layout(location=2) out vec4 facing;
${reconstruct}
${footprintGLSL}
float hash(vec2 p) { return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
float noise(vec2 p) {
    vec2 i=floor(p), f=fract(p);
    f=f*f*(3.-2.*f);
    return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);
}
vec4 packed(vec3 n) {
    n/=abs(n.x)+abs(n.y)+abs(n.z);
    vec2 e=n.z>=0. ? n.xy : (1.-abs(n.yx))*vec2(n.x>=0. ? 1. : -1.,n.y>=0. ? 1. : -1.);
    return vec4(e*.5+.5,0.,1.);
}
void main() {
    ivec2 px=ivec2(gl_FragCoord.xy);
    float depth=texelFetch(sceneDepth,px,0).r;
    vec3 eye=vec3(angle.xy*angle.w,angle.z), at=toWorld(gl_FragCoord.xy,depth)*AXES;
    bool empty=depth>=1.;
    paint=vec4(0.); place=vec4(at/AXES,-1.); facing=packed(eye);
    float best=empty ? 1e6 : 0.;
    int ball=-1;
    for (int i=0;i<ballCount;i++) {
        vec3 m=at-ballAt[i].xyz;
        float b=dot(m,-eye), h=b*b-dot(m,m)+ballAt[i].w*ballAt[i].w, t=-b-sqrt(max(0.,h));
        if (h>0. && t<best) { best=t; ball=i; }
    }
    if (ball>=0) {
        at=ballAt[ball].xyz+normalize(at-eye*best-ballAt[ball].xyz)*ballAt[ball].w;
        bool glowing=ballTint[ball].w>1.5;
        paint=glowing ? vec4(sqrt(ballTint[ball].rgb),0.) : vec4(0.,0.,0.,1.);
        place=vec4(at/AXES,glowing ? 2.6 : 0.);
        return;
    }
    if (empty) return;
    Hit hit;
    if (!follow(at+eye*.8,-eye,1.8,false,false,hit)) {
        paint=vec4(texelFetch(image,px,0).rgb,0.);
        place.w=-2.;
        return;
    }
    vec2 size=vec2(textureSize(atlas,0));
    vec3 c, p=at/AXES, n=hit.normal;
    if (hit.plain>0. || hit.uv.y>size.y-1.) c=texelFetch(atlas,ivec2(hit.uv),0).rgb;
    else {
        // As the viewer does it: a picture drawn smaller than its texels is averaged.
        float wide=footprint(hit,eye);
        if (wide<=.4) c=reconstruct(hit.uv);
        else {
            c=textureLod(atlas,hit.uv/size,log2(wide)-.22).rgb;
            if (wide<1.) c=mix(reconstruct(hit.uv),c,smoothstep(.4,1.,wide));
        }
    }
    vec4 m=textureLod(materials,hit.uv/size,0.);
    vec3 own=hit.plain>0. ? c : painted(c,m.b);
    // The surface families the viewer uses for its own reflections.
    float glass=glassOf(c), leaf=smoothstep(.015,.12,c.g-max(c.r,c.b));
    float road=smoothstep(.68,.96,n.z)*(1.-smoothstep(20.,25.,p.z))*(1.-leaf)*(1.-glass);
    float metal=max(smoothstep(.45,.85,min(c.r,c.b)),smoothstep(.24,.52,c.r-c.b)*smoothstep(.35,.6,c.g))*(1.-road)*(1.-leaf)*(1.-glass);
    float block=exp2(clamp(ceil(log2(max(.001,texel))),0.,3.));
    uint mark=texelFetch(surfaceNumbers,ivec2((floor(hit.uv/block)+.5)*block),0).r;
    // Enhanced names them, see names in materials/index.js: glass, foliage, stone, paint, chrome and gold.
    int known=int(mark&63u);
    if (known>0) {
        glass=float(known==10); leaf=float(known==16);
        road=known==11 || known==2 ? smoothstep(.68,.96,n.z)*(1.-smoothstep(20.,25.,p.z)) : 0.;
        metal=float(known==3 || known==13);
    }
    if (alienMap>0.) { glass=.8*float(hit.kind==4.); leaf=road=0.; metal=.15*float(hit.kind==5.); }
    float level=road*step(.96,n.z);
    float pool=level*smoothstep(.38,.72,.65*noise(p.xy*.045)+.35*noise(p.yx*.13));
    // A dry road is rough: it mirrors nothing sharply, least of all a lamp head.
    float base=min(.9,polish*(.3*glass+.1*metal+wet*(.14*level+.42*pool)));
    vec4 lit=litOf(c,m.a,hit,p,smoothstep(.12,.45,texel*.2),vec4(eye,texel));
    float on=min(1.,lit.w)*dark();
    if (alienMap>0.) {
        vec3 bed;
        if (hit.kind==3.) on=lavaMask(c,p,n,bed);
        // Give the basalt beside a flow a weak reflection, not a glass finish.
        if (hit.kind<=3. && on<.5) {
            ivec2 cell=clamp(ivec2(p.xy/8.),ivec2(0),ivec2(399));
            for (int i=0;i<4;i++) {
                vec4 source=lavaSource(cell,i);
                if (source.w>0.) base=max(base,.045*polish*(1.-smoothstep(20.,42.,distance(p,source.xyz))));
            }
        }
    }
    // Keep the viewer's relief, but let still water and glass lie flat.
    vec3 seen=texelFetch(seenNormals,px,0).rgb*2.-1.;
    if (dot(seen,seen)>.5 && dot(normalize(seen),n)>.4) n=normalize(mix(n,normalize(seen),.65*(1.-max(glass,level))));
    float fresnel=base+(1.-base)*pow(1.-clamp(dot(n,eye),0.,1.),5.)*min(1.,base*6.);
    paint=vec4(mix(sqrt(linear(own)),lit.rgb,on),fresnel*(1.-.8*on));
    place.w=dark()*lit.w*.75*step(.001,on);
    // The guide lights of the landing pads and their glow, as in renderer.js. They
    // blink, so they stay out of the bounced light, which is averaged over time.
    if (night>=.5 && (mark&63u)==17u) { paint=vec4(vec3(1.,.12,.12)*mix(.5,1.,lampOn),0.); place.w=mix(.1,1.,lampOn); }
    else if (night>=.5 && (mark&64u)!=0u) {
        float glow=.8*lampOn*lampOn*m.a*m.a;
        // Lay red light over the moonlight, about .12 here, and leave the paint's own color alone.
        vec3 pad=paint.rgb*paint.rgb;
        paint.rgb=sqrt(mix(pad,vec3(1.,.015,.015)*(.25+.75*pad),glow/(glow+.12)));
        place.w+=glow;
    }
    facing=packed(n);
}`;

/** The City scenes. The viewer's own hour and rain apply to all of them. */
export const cityShows={
    city:{name:'Street lamps and windows'},
    orbs:{name:'Drifting lights'},
    mirrors:{name:'Chrome and glass'}
};

function build(instances, tube) {
    const nodes=[], triangles=[], paint=[], meshes=new Map(), parts=new Float32Array(instances.length*8), boxes=new Float32Array(instances.length*6);
    instances.forEach(({shape,x,y,z,k},n)=>{
        const v=shape.vertices;
        if (!meshes.has(shape)) {
            const count=v.length/24, own=new Float32Array(count*6), root=nodes.length/8;
            for (let i=0;i<count;i++) for (let j=0;j<3;j++) {
                const a=v[24*i+j], b=v[24*i+j+8], c=v[24*i+j+16];
                own[6*i+j]=Math.min(a,b,c); own[6*i+j+3]=Math.max(a,b,c);
            }
            tree(own,nodes,list=>{
                const first=triangles.length/12;
                for (const i of list) {
                    const at=24*i;
                    for (const j of [0,8,16]) triangles.push(v[at+j],v[at+j+1],v[at+j+2],0);
                    paint.push(v[at+4],v[at+5],v[at+12],v[at+13],v[at+20],v[at+21],v[at+6],v[at+7]);
                }
                return first*8+list.length;
            },4);
            meshes.set(shape,{root,end:nodes.length/8,tube:tube(v)});
        }
        const mesh=meshes.get(shape), low=nodes.slice(8*mesh.root,8*mesh.root+3), high=nodes.slice(8*mesh.root+4,8*mesh.root+7);
        const spin=([a,b])=>[[a,b],[-b,a],[-a,-b],[b,-a]][k], p=spin(low), q=spin(high);
        boxes.set([x+Math.min(p[0],q[0]),y+Math.min(p[1],q[1]),z+low[2],x+Math.max(p[0],q[0]),y+Math.max(p[1],q[1]),z+high[2]],6*n);
        parts.set([x,y,z,k,mesh.root,mesh.end,mesh.tube,0],8*n);
    });
    const top=nodes.length/8;
    tree(boxes,nodes,([i])=>i,1);
    return {nodes,triangles,paint,parts,span:[top,nodes.length/8]};
}

/**
 * The sky and the sun of the viewer's light, as linear light for the tracer.
 * The viewer adds the two as display values. Here a surface that faces the sun
 * under the open sky gets the same sum, so a white roof stays as neutral as it
 * is there. The sky is traced dimmer than the viewer's by day, because bounced
 * light fills in the rest.
 */
export function skyAndSun(light, alien, dim=1) {
    const night=light.night, cloud=light.wet ? .55 : 1;
    const sky=light.sky.map((c,i)=>(c**2.2+(alien ? night*[.12,.085,.21][i] : 0))*dim*(.62+.7*night)*(light.wet ? 1.2 : 1));
    // The alien sky is the viewer's own invention, with no such sum to keep.
    if (alien) return {sky,sunTint:light.sunColor.map(c=>c*dim*(3.1-2.2*night)*cloud)};
    return {sky,sunTint:light.sunColor.map((c,i)=>Math.max(0,(light.sky[i]+c)**2.2-light.sky[i]**2.2*(.62+.7*night))*dim*cloud)};
}

export function createCityTracer(gl, state, {instances,tube,alien,fragment,lampSlots,tools}) {
    const {head,balls}=tools, reconstruct=fragment.match(/vec3 reconstruct\([^]*?\n}/)[0];
    const core=createCore(gl,state,{...world,lamps:alien?4:lampSlots},surface(head,balls,reconstruct),{atlas:0,materials:5,street:7,bounce:9});
    let scene, anchor, anchored, unnamed, frames=0;
    function upload(data) {
        const height=Math.max(1,Math.ceil(data.length/4/WIDTH)), padded=new Float32Array(WIDTH*height*4), texture=gl.createTexture(), unit=gl.getParameter(gl.ACTIVE_TEXTURE);
        padded.set(data);
        gl.activeTexture(gl.TEXTURE0+FIRST);
        gl.bindTexture(gl.TEXTURE_2D,texture);
        gl.texStorage2D(gl.TEXTURE_2D,1,gl.RGBA32F,WIDTH,height);
        gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,WIDTH,height,gl.RGBA,gl.FLOAT,padded);
        gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.NEAREST);
        gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.NEAREST);
        gl.bindTexture(gl.TEXTURE_2D,null);
        gl.activeTexture(unit);
        return texture;
    }
    const metric=([x,y,z])=>[x,y,z*RISE];
    return {
        get samples() { return core.samples; },
        get mirror() { return core.mirror; },
        get frames() { return frames; },
        get built() { return scene?.took; },
        draw({camera:[x,y,z,yaw,tilt,zoom],size:[w,h],viewport,light,targets:[image,seenNormals,sceneDepth],surfaceNumbers,lampOn,lavaTime,fields}) {
            if (!scene) {
                const start=performance.now(), {nodes,triangles,paint,parts,span}=build(instances,tube);
                scene={span,trees:{rayNodes:upload(nodes),rayTriangles:upload(triangles),rayParts:upload(parts),rayPaint:upload(paint)},took:performance.now()-start};
            }
            // Vanilla names no surfaces. One empty texel stands in for the numbers.
            if (!surfaceNumbers && !unnamed) {
                const unit=gl.getParameter(gl.ACTIVE_TEXTURE);
                unnamed=gl.createTexture();
                gl.activeTexture(gl.TEXTURE0+FIRST);
                gl.bindTexture(gl.TEXTURE_2D,unnamed);
                gl.texStorage2D(gl.TEXTURE_2D,1,gl.R8UI,1,1);
                gl.bindTexture(gl.TEXTURE_2D,null);
                gl.activeTexture(unit);
            }
            frames++;
            const spot=[state.show,state.stage].join();
            if (state.at) anchor=state.at;
            else if (spot!==anchored) { anchored=spot; anchor=[x,y,Math.max(17,z-20)]; }
            const stage=staging(state.show,state.clock ?? performance.now()/1000,anchor,1.7,RISE);
            const lights=stage.lights.map(l=>({...l,at:metric(l.at),rgb:l.rgb.map(c=>c*.6)}));
            // A shield or a closing cloak lasts, so it must not outshine the street lamps as a blast does.
            for (const {position,tail,color,radius,intensity,aura} of light.lights)
                if (intensity>.01) lights.push({at:metric(position),tail:tail && metric(tail),r:Math.min(8,2+radius*.04),rgb:color.map(c=>c*c*intensity*radius*(aura ? 18 : 48))});
            const night=light.night, dim=state.room ?? 1;
            const view={angle:[Math.cos(yaw),Math.sin(yaw),Math.sin(tilt),Math.cos(tilt)],scale:[2*zoom/w,2*zoom/h],pan:[0,0]};
            gl.disable(gl.CULL_FACE);
            const drawn=core.draw({view:{...view,center:[x,y,z]},viewport,center:[x,y,z],texel:w/(zoom*viewport[0]),lights,fields,balls:stage.balls.map(b=>({...b,at:metric(b.at)})),
                moving:alien || lights.length>0 || fields?.length>0,stamp:[light.night,light.wet,light.sun],trees:scene.trees,screen:{image,seenNormals,sceneDepth,surfaceNumbers:surfaceNumbers ?? unnamed},polish:state.polish ?? 1,
                ...skyAndSun(light,alien,dim),sun:light.sun,
                values:{raySpan:{ints:scene.span},night,alienMap:+!!alien,lavaTime,wet:+!!light.wet,lampOn,puffCount:{int:0},peopleCount:{int:0}}});
            gl.enable(gl.CULL_FACE);
            return drawn;
        }
    };
}

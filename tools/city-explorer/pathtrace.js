// For the Lighting button. A path tracer for Ground. The viewer's own
// depth and normals say what each pixel sees; every light, reflection and
// bounce after that is a ray against the same triangles as trace.js.
//
// Traced: soft shadows from glowing spheres, mirror and glass, and light that
// bounces between surfaces with the colour of the art. Invented for the demo:
// the glowing orbs, the balls and how polished a floor is. The 1997 art has no
// such data, but Enhanced names materials, and only the smooth ones mirror. Approximated: a person is a capsule that only casts shadows, and a
// fireball is a soft glow in reflections. A shield of fields.js lights the room
// from its whole surface, shows in every mirror and mirrors the scene itself; a
// cloaked person lets most light through. Not traced: map glass, sprites used
// as decoration, lift beams and flying debris, which the viewer draws on top.
//
// Lengths, normals and rays use equal axes ("metric"): Z is RISE times taller
// than in map units.
import {LAMPS, WIDTH, FIRST} from './trace.js';
import {BACK, backGLSL} from './ground/backs.js';
import {SEEN, shellGLSL, shellValues} from './fields.js';
const RISE=1.633, LIGHTS=12, BALLS=6, PUFFS=16, PEOPLE=4, SHELLS=4;

const screen=`#version 300 es
void main(){ gl_Position=vec4(vec2(gl_VertexID&1,gl_VertexID>>1)*4.-1.,0.,1.); }`;

const head=world=>`#version 300 es
precision highp float;
precision highp int;
precision highp sampler2D;
precision highp sampler3D;
const vec3 AXES=vec3(1.,1.,${world.rise});
uniform vec4 angle;
uniform vec3 center;
uniform vec2 scale, pan, viewport;
vec3 octDecode(vec2 e) {
    e=e*2.-1.;
    vec3 n=vec3(e,1.-abs(e.x)-abs(e.y));
    float t=max(-n.z,0.);
    n.xy+=vec2(n.x>=0. ? -t : t,n.y>=0. ? -t : t);
    return normalize(n);
}
${world.projection}`;

const groundProjection=`vec3 toWorld(vec2 frag, float d) {
    vec2 s=((frag/viewport)*2.-1.-pan)/scale;
    float z=-6000.*(2.*d-1.), near=z*angle.w-s.y*angle.z, h=z*angle.z+s.y*angle.w;
    return center+vec3((near*angle.xy+s.x*vec2(angle.y,-angle.x))/1.41421356,h/2.30940108);
}
vec3 clipOf(vec3 p, vec4 turn, vec2 size, vec2 shift) {
    vec3 v=(p-center)*vec3(1.41421356,1.41421356,2.30940108);
    float depth=dot(v.xy,turn.xy);
    return vec3(vec2(dot(v.xy,vec2(turn.y,-turn.x)),v.z*turn.w-depth*turn.z)*size+shift,-(depth*turn.w+v.z*turn.z)/6000.);
}`;

const balls=`
uniform int ballCount;
uniform vec4 ballAt[${BALLS}], ballTint[${BALLS}];  // tint.w: 0 chrome, 1 glass, 2 glowing
float ballHit(vec3 o, vec3 d, vec4 ball) {
    vec3 m=o-ball.xyz;
    float b=dot(m,d), h=b*b-dot(m,m)+ball.w*ball.w;
    return h<0. ? -1. : -b-sqrt(h);
}`;

// Closest hit, or any hit, among the solid triangles. Fences and grilles test
// the sprite's own holes.
const rays=`
vec4 rayTexel(highp sampler2D data, int i) { return texelFetch(data,ivec2(i%${WIDTH},i/${WIDTH}),0); }
uniform sampler2D rayNodes, rayTriangles, rayParts, rayVertices, atlas;
uniform ivec2 raySpan;
uniform vec2 floors;
uniform bool rayWalls;
struct Hit { float t; vec3 normal; vec2 uv; int sprite, at; vec2 across; }; // The triangle's first vertex, and where on it
bool boxMet(vec3 from, vec3 inverse, vec3 low, vec3 high, float far) {
    vec3 a=(low-from)*inverse, b=(high-from)*inverse, n=min(a,b), f=max(a,b);
    return max(max(n.x,n.y),max(n.z,0.))<=min(min(f.x,f.y),min(f.z,far));
}
// Enhanced props pack a finish or a sprite position into these two numbers.
vec2 unpacked(vec2 uv) {
    if (uv.y<127.5) return uv;
    int look=int(abs(uv.x));
    return uv.x>0. ? vec2(look&511,look>>9)/8. : vec2(-float(look&255)-.001,0.);
}
// The vertex shader's rule for the sprite that a face shows.
uniform vec4 carpet;
${backGLSL}
vec2 spriteAt(vec4 cell, float behind, vec3 n, vec2 uv, vec3 at, bool prop) {
    if (uv.x<0.) return vec2(8.*floor(-uv.x)+4.,4.);
    int kind=int(cell.w)&3;
    if (kind==3 && behind>=32768. && behind<65000.) {
        // The far side of a beveled block in a lined room.
        int code=int(behind)-32768, way=code&3, id=code>>2;
        if (dot(n.xy,vec2(way==1 ? 1. : -1.,way==2 ? 1. : -1.))>.9)
            return vec2(id&31,id>>5)*vec2(64.,80.)+vec2(8.,16.)+vec2(way==3 ? 24.+at.x-at.y : at.x+at.y,52.-2.*at.z);
    }
    bool rear=(kind==1 && n.x<-.9) || (kind==2 && n.y<-.9);
    float id=rear && behind<65000. ? behind : floor(cell.w/8.);
    // Sides that the original never drew have paint of their own, see backs.js.
    if (uv.x>=${BACK}.) {
        uv.x-=${BACK}.;
        if (!rear) id=backOf(atlas,id);
    } else if (kind==3 && !prop) id=shadeOf(atlas,id,n,angle.y);
    if (kind==0 && n.z>.9 && any(equal(vec4(id+1.),carpet))) {
        // As paintUV() in the viewer: a woven floor's diamond sits a little low.
        vec2 p=uv-vec2(24.,36.);
        p=clamp(vec2(p.y+.5*p.x,p.y-.5*p.x),.5,textureSize(atlas,0).x==2048 ? 23.5 : 22.5);
        uv=vec2(24.+p.x-p.y,37.5+.5*(p.x+p.y));
    }
    return vec2(mod(id,32.)*64.,floor(id/32.)*80.)+vec2(8.,16.)+uv;
}
bool follow(vec3 o, vec3 d, float reach, bool any, bool front, out Hit hit) {
    vec3 from=o/AXES, ray=d*reach/AXES;
    ray+=vec3(equal(ray,vec3(0.)))*1e-6;
    vec3 inverse=1./ray;
    float best=1.;
    int node=raySpan.x, last=raySpan.y, back=0;
    bool inside=false, found=false;
    vec3 base=from;
    vec4 cell=vec4(0.), mesh=vec4(0.);
    // One loop for both levels: a drawn part is a subtree with its own origin.
    for (int guard=0;guard<4000;guard++) {
        if (node>=last) {
            if (!inside) break;
            inside=false; node=back; last=raySpan.y; base=from;
            continue;
        }
        vec4 low=rayTexel(rayNodes,2*node), high=rayTexel(rayNodes,2*node+1);
        // best holds the bonus of its rank. A part on the same plane may have a larger one.
        if (!boxMet(base,inverse,low.xyz,high.xyz,best+.006/reach)) { node=int(low.w); continue; }
        node++;
        if (high.w<0.) continue;
        if (!inside) {
            cell=rayTexel(rayParts,2*int(high.w));
            int kind=int(cell.w)&3;
            if (cell.z<floors.x || cell.z>floors.y || (!rayWalls && (kind==1 || kind==2))) continue;
            mesh=rayTexel(rayParts,2*int(high.w)+1);
            back=node; node=int(mesh.x); last=int(mesh.y); inside=true;
            base=from-cell.xyz*vec3(24.,24.,20.);
            continue;
        }
        int leaf=int(high.w), first=leaf/8;
        for (int i=first;i<first+leaf%8;i++) {
            vec4 a4=rayTexel(rayTriangles,3*i);
            vec3 a=a4.xyz, u=rayTexel(rayTriangles,3*i+1).xyz-a, v=rayTexel(rayTriangles,3*i+2).xyz-a;
            vec3 p=cross(ray,v);
            float det=dot(u,p);
            if (abs(det)<1e-8) continue;
            vec3 s=(base-a)/det, q=cross(s,u);
            float x=dot(s,p), y=dot(ray,q), t=dot(v,q);
            // Coplanar parts: the viewer lets objects win over walls and floors, but
            // not on the outer sides, which a wall may line. A wall also keeps its top,
            // except in a block. The end of a wall is no lining. The ranks are those of
            // the viewer's vertex shader.
            float rank=float(int(cell.w)&3);
            bool west=a.x<.01 && u.x==0. && v.x==0., north=a.y<.01 && u.y==0. && v.y==0.;
            if (rank==3. && mesh.z<65535.) {
                bool block=mesh.z==65533.;
                if ((west && !(block && cell.x==0.)) || (north && !(block && cell.y==0.)) ||
                    (mesh.z<32768. && a.z>19.99 && u.z==0. && v.z==0.)) rank=.667;
            }
            if ((rank==1. && north) || (rank==2. && west)) rank=.333;
            t-=rank*.002/reach;
            if (x<0. || y<0. || x+y>1. || t<=0. || t>=best) continue;
            int at=int(a4.w);
            vec4 v0=rayTexel(rayVertices,2*at), w0=rayTexel(rayVertices,2*at+1);
            vec3 n=vec3(v0.w,w0.xy);
            if (front && dot(n,d)>=0.) continue;
            bool prop=w0.w>127.5;
            w0.zw=unpacked(w0.zw);
            vec2 uv=w0.zw+x*(unpacked(rayTexel(rayVertices,2*at+3).zw)-w0.zw)+y*(unpacked(rayTexel(rayVertices,2*at+5).zw)-w0.zw);
            // Turned metal and lift pads keep a palette entry in uv.x.
            if (w0.z<0.) uv=w0.zw;
            uv=spriteAt(cell,mesh.z,n,uv,base+ray*t,prop);
            if ((int(cell.w)&4)!=0 && texelFetch(atlas,ivec2(uv*float(textureSize(atlas,0).x)/2048.),0).a<.5) continue;
            if (any) return true;
            best=t; found=true;
            hit=Hit(t*reach,normalize(n),uv,int(cell.w)>>3,at,vec2(x,y));
        }
    }
    return found;
}
vec3 linear(vec3 c) { return c*c*(.3*c+.7); }
float lampOf(vec3 c) { return smoothstep(.83,.97,min(c.r,c.g))*(1.-smoothstep(.72,.87,c.b)); }
uniform float alien;
// The viewer's own cues for painted lamps and glowing alien cells.
float glowOf(vec3 c) {
    float hi=max(c.r,max(c.g,c.b)), lo=min(c.r,min(c.g,c.b));
    return 2.5*lampOf(c)+alien*2.*smoothstep(.3,.55,hi-lo)*smoothstep(.5,.85,hi);
}
uniform sampler2D rayLamps, lampGlow;
uniform ivec3 lampTiles;
uniform float lampPower;
// The viewer's list of sprites that are painted as a light: see lampShine() in lamps.js.
float shineOf(vec3 c, int sprite) {
    vec4 g=texelFetch(lampGlow,ivec2(sprite&63,sprite>>6),0);
    float bright=mix(max(c.r,max(c.g,c.b)),max(c.r,c.g)-.6*c.b,g.b);
    return 3.*min(1.,lampPower)*g.r*smoothstep(g.g-.12,g.g+.12,bright);
}
// A library model has its own picture. texel is the width to average, in map
// units. Returns 0 for a surface painted from the sprites, 1 for a lamp without a
// picture, whose shine is in tone.r, and 2 for a picture: color with roughness in
// tone, and metal and the shade of the corners in form.ba.
uniform highp usampler2D rayCoats;
uniform highp sampler2DArray coatColor, coatForm;
int pictured(Hit hit, float texel, out vec4 tone, out vec4 form) {
    uvec2 coat[3];
    vec3 p[3];
    vec2 uv[3];
    for (int i=0;i<3;i++) {
        int n=hit.at+i;
        coat[i]=texelFetch(rayCoats,ivec2(n%${WIDTH},n/${WIDTH}),0).xy;
        uv[i]=vec2(coat[i]&4095u)/4095.;
    }
    // Packed as in the viewer's vertex shader.
    int layer=int(coat[0].x>>12u|(coat[0].y>>12u)<<4u);
    tone=form=vec4(0.);
    if (layer==0) { tone.r=float(coat[0].x)/128.; return coat[0].x>0u ? 1 : 0; }
    for (int i=0;i<3;i++) p[i]=rayTexel(rayVertices,2*(hit.at+i)).xyz*AXES;
    vec2 a=uv[1]-uv[0], b=uv[2]-uv[0];
    float side=float(textureSize(coatColor,0).x), area=length(cross(p[1]-p[0],p[2]-p[0]));
    float dense=side*sqrt(abs(a.x*b.y-a.y*b.x)/max(area,1e-6));
    vec3 spot=vec3(uv[0]+a*hit.across.x+b*hit.across.y,float(layer-1));
    float lod=log2(max(1.,texel*dense));
    tone=textureLod(coatColor,spot,lod);
    form=textureLod(coatForm,spot,lod);
    return 2;
}
void look(Hit hit, vec3 at, out vec3 albedo, out vec3 glow) {
    vec4 tone, form;
    int own=pictured(hit,.25,tone,form);
    if (own==2) { albedo=linear(tone.rgb)*mix(.5,1.,form.a); glow=vec3(0.); return; }
    vec3 c=texelFetch(atlas,ivec2(hit.uv*float(textureSize(atlas,0).x)/2048.),0).rgb;
    albedo=linear(c);
    glow=albedo*(own==1 ? tone.r : max(glowOf(c),shineOf(c,hit.sprite)));
}
void lampAt(int i, vec3 at, out vec4 lamp, out vec3 glow) {
    vec3 p=at/AXES;
    ivec3 tile=ivec3(floor(p/vec3(24.,24.,20.)));
    lamp=vec4(at+vec3(0.,0.,40.),1.); glow=vec3(0.);
    if (lampPower<=0. || any(lessThan(tile,ivec3(0))) || any(greaterThanEqual(tile,lampTiles))) return;
    int first=3*(tile.x+lampTiles.x*(tile.y+lampTiles.y*tile.z)), n=int(rayTexel(rayLamps,first+i/4)[i%4]);
    if (n==0) return;
    int own=3*(lampTiles.x*lampTiles.y*lampTiles.z+n-1);
    vec4 place=rayTexel(rayLamps,own), tint=rayTexel(rayLamps,own+1), beam=rayTexel(rayLamps,own+2);
    // One above the cut still shines down into a room that is open to it.
    if (place.z<20.*floors.x) return;
    lamp=vec4(place.xyz*AXES,place.w);
    float fade=max(0.,1.-dot(lamp.xyz-at,lamp.xyz-at)/(tint.w*tint.w));
    // The same soft edge as beamAt in ground/lamps.js.
    if (beam.w>-1.) fade*=sqrt(smoothstep(beam.w,.5+.5*beam.w,dot(normalize(at-lamp.xyz),beam.xyz)));
    glow=tint.rgb*lampPower*rayTexel(rayLamps,first+2).x*fade*fade;
}
// How far a lamp's own fixture reaches towards a surface: the rest of its tile,
// but not the floor under it or the walls on the tile's low sides.
float housing(vec3 lamp, vec3 d) {
    // A beam starts at its lens, so measure from the light and not the middle.
    vec3 low=mod(lamp/AXES,vec3(24.,24.,20.));
    vec3 room=AXES*mix(vec3(24.1,24.1,20.)-low,max(vec3(0.),low-vec3(2.5,2.5,2.2)),vec3(greaterThan(d,vec3(0.))));
    vec3 far=room/max(abs(d),vec3(1e-4));
    return min(far.x,min(far.y,far.z));
}`;

// Full size: what each pixel shows. Colour and reflectance, then position and glow.
const surface=reconstruct=>`${head(ground)}${balls}${rays}
uniform sampler2D image, normals, sceneDepth, surfaceTraits;
uniform bool named; // whether surfaceTraits holds smoothness, mirror and metal
uniform float polish, texel;
layout(location=0) out vec4 paint;
layout(location=1) out vec4 place;
${reconstruct}
void main() {
    ivec2 px=ivec2(gl_FragCoord.xy);
    vec4 seen=texelFetch(image,px,0);
    vec3 eye=vec3(angle.xy*angle.w,angle.z);
    vec3 at=toWorld(gl_FragCoord.xy,seen.a>0. ? texelFetch(sceneDepth,px,0).r : 1.)*AXES;
    paint=vec4(0.); place=vec4(at/AXES,-1.);
    // Count from the surface, so a ball in front of it is at a negative distance.
    float best=seen.a>0. ? 0. : 1e6;
    int ball=-1;
    for (int i=0;i<ballCount;i++) {
        vec3 m=at-ballAt[i].xyz;
        float b=dot(m,-eye), h=b*b-dot(m,m)+ballAt[i].w*ballAt[i].w, t=-b-sqrt(max(0.,h));
        if (h>0. && t<best) { best=t; ball=i; }
    }
    if (ball>=0) {
        at-=eye*best;
        at=ballAt[ball].xyz+normalize(at-ballAt[ball].xyz)*ballAt[ball].w;
        // Chrome and glass show only what their rays find.
        paint=ballTint[ball].w>1.5 ? vec4(sqrt(ballTint[ball].rgb),0.) : vec4(0.,0.,0.,1.);
        place=vec4(at/AXES,ballTint[ball].w>1.5 ? 2.6 : 0.);
        return;
    }
    if (seen.a==0.) return;
    Hit hit;
    vec3 c=seen.rgb, n=octDecode(texelFetch(normals,px,0).rg);
    // Smoothed edges leave the depth up to about a pixel off, which is many
    // units when zoomed out. A miss would light the viewer's lit paint again.
    float slack=1.5+texel, shine=0.;
    int own=0;
    vec4 tone=vec4(0.), form=tone;
    bool met=follow(at+eye*slack,-eye,2.*slack,false,true,hit);
    if (met) own=pictured(hit,texel,tone,form);
    if (own==2) c=tone.rgb;
    else if (met) {
        vec2 size=vec2(textureSize(atlas,0)), coord=hit.uv*(size.x/2048.);
        float footprint=texel*size.x/2048.;
        c=textureLod(atlas,coord/size,log2(max(.001,footprint))).rgb;
        if (footprint<1.) c=mix(reconstruct(coord),c,smoothstep(.4,1.,footprint));
        shine=shineOf(c,hit.sprite);
    }
    float glow=own==0 ? max(glowOf(c),shine) : own==1 ? tone.r : 0.; // A model's picture has no painted lamps
    float chroma=max(abs(c.b-c.r),abs(c.b-c.g)), bright=dot(c,vec3(.3,.59,.11));
    float steel=(1.-smoothstep(.1,.22,chroma))*smoothstep(.22,.6,c.b);
    // Only walking height is polished, not the tops of crates.
    float level=n.z>.8 && mod(place.z,20.)<3.6 ? 1. : 0.;
    float base=level>0. ? polish*(.65+.7*bright) : .03+.3*steel*min(1.,polish*3.);
    vec4 traits=named ? texelFetch(surfaceTraits,px,0) : vec4(0.);
    // The reflection is sharp, so rough surfaces show little of it.
    if (traits.a>.5) base=level>0. ? base*smoothstep(.1,.7,traits.x) : traits.y*traits.x*traits.x;
    // The mirror pass has no color of its own, so even bare metal keeps half its paint.
    if (own==2) base=mix(.05,.5,form.b)*(1.-tone.a)*(1.-.6*tone.a);
    // The viewer's own puddles and waxed floors.
    if (n.z>.5) base=max(base,.55*texelFetch(normals,px,0).a);
    float fresnel=base+(1.-base)*pow(1.-clamp(dot(n,eye),0.,1.),5.)*min(1.,base*6.);
    paint=vec4(sqrt(linear(c)*(own==2 ? mix(.5,1.,form.a) : 1.)),min(.96,fresnel)*(1.-min(1.,glow)));
    place.w=glow;
}`;

// On odd viewports the last half-size pixel can land just past the full texture.
const fullPixel=`ivec2 fullPixel(vec2 pixel) {
    return min(ivec2(pixel/shrink),textureSize(placeMap,0)-1);
}`;

const light=world=>`${head(world)}${balls}${world.rays}
uniform sampler2D normals, paintMap, placeMap;
uniform float seed, shrink;
${fullPixel}
uniform int lightCount, puffCount, peopleCount, bounces;
uniform vec4 lightAt[${LIGHTS}], lightTint[${LIGHTS}], puffAt[${PUFFS}], puffTint[${PUFFS}], people[${PEOPLE}];
uniform vec4 peopleSolid; // How much light each person stops.
uniform mat4 fieldInto[${SHELLS}]; // From the world to the ball of each shell.
uniform int fieldCount;
${shellGLSL(SHELLS)}
uniform vec3 lightTail[${LIGHTS}]; // To the far end of a trail or beam; zero for a point.
uniform vec3 sky, sun, sunTint;
vec3 fill;       // The even light that reaches this pixel's surroundings,
float open=1.;   // and how much of the sun or moon does.
${world.sky}
layout(location=0) out vec4 diffuse;
layout(location=1) out vec4 mirror;
uvec3 state;
vec3 random() {
    state=state*1664525u+1013904223u;
    state.x+=state.y*state.z; state.y+=state.z*state.x; state.z+=state.x*state.y;
    state^=state>>16u;
    state.x+=state.y*state.z; state.y+=state.z*state.x; state.z+=state.x*state.y;
    return vec3(state>>8u)/16777216.;
}
vec3 onSphere(vec2 r) {
    float z=2.*r.x-1., a=6.2831853*r.y;
    return vec3(sqrt(max(0.,1.-z*z))*vec2(cos(a),sin(a)),z);
}
bool personBlocks(vec3 o, vec3 d, float reach) {
    for (int i=0;i<peopleCount;i++) {
        // Shortest distance from the ray to an upright line through the body.
        vec3 foot=people[i].xyz;
        float flat2=dot(d.xy,d.xy);
        float t=clamp(dot(foot.xy-o.xy,d.xy)/max(flat2,1e-5),0.,reach);
        vec3 p=o+d*t;
        p.z-=clamp(p.z,foot.z+3.,foot.z+people[i].w-3.);
        if (t>.5 && length(vec3(p.xy-foot.xy,p.z))<3.6 && (peopleSolid[i]>.99 || random().x<peopleSolid[i])) return true;
    }
    return false;
}
// One light per point, picked by how much it could add, then one ray to a
// random spot on it. Many frames of that average to a soft shadow.
vec3 direct(vec3 at, vec3 n) {
    float total=0., weight[${LIGHTS+1+world.lamps}];
    for (int i=0;i<=lightCount;i++) {
        if (i==lightCount) weight[i]=open*dot(sunTint,vec3(.33))*max(0.,dot(n,sun));
        else {
            vec3 v=lightAt[i].xyz-at, tail=lightTail[i], far=v+tail;
            float high=max(dot(n,v)/length(v),dot(n,far)/length(far));
            v+=tail*clamp(-dot(v,tail)/max(dot(tail,tail),1e-3),0.,1.);
            float d2=dot(v,v), r=lightAt[i].w;
            weight[i]=dot(lightTint[i].rgb,vec3(.33))*max(0.,max(high,dot(n,v)/sqrt(d2))+r/sqrt(d2+r*r))/(d2+r*r);
        }
        total+=weight[i];
    }
${world.lamps ? `    // Fixed lamps come from the viewer's own list for this patch of ground.
    vec4 lamp[${world.lamps}];
    vec3 glow[${world.lamps}];
    for (int i=0;i<${world.lamps};i++) {
        lampAt(i,at,lamp[i],glow[i]);
        vec3 v=lamp[i].xyz-at;
        float d2=dot(v,v)+lamp[i].w*lamp[i].w;
        weight[lightCount+1+i]=dot(glow[i],vec3(.33))*max(0.,dot(n,v)/sqrt(d2))/d2;
        total+=weight[lightCount+1+i];
    }
` : ''}    if (total<1e-6) return vec3(0.);
    vec3 r=random();
    float pick=r.z*total;
    int chosen=0;
    for (;chosen<lightCount${world.lamps ? `+${world.lamps}` : ''};chosen++) { pick-=weight[chosen]; if (pick<0.) break; }
    vec3 d, tint;
    float reach, skip=.6;
${world.lamps ? `    if (chosen>lightCount) {
        vec4 one=lamp[chosen-lightCount-1];
        vec3 v=one.xyz+one.w*onSphere(r.xy)-at;
        reach=length(v); d=v/reach;
        tint=glow[chosen-lightCount-1]/(reach*reach+one.w*one.w);
        skip=housing(one.xyz,d);
    } else` : ''}
    if (chosen==lightCount) { d=normalize(sun+.03*onSphere(r.xy)); reach=900.; tint=open*sunTint; }
    else {
        // What is left of the pick is even again, and says where along the trail.
        vec3 v=lightAt[chosen].xyz+lightTail[chosen]*clamp(1.+pick/weight[chosen],0.,1.)+lightAt[chosen].w*onSphere(r.xy)-at;
        reach=length(v); d=v/reach;
        tint=lightTint[chosen].rgb/(reach*reach+lightAt[chosen].w*lightAt[chosen].w);
    }
    float facing=dot(n,d);
    if (facing<=0. || weight[chosen]<=0.) return vec3(0.);
    float through=1.;
    for (int i=0;i<ballCount;i++) if (ballTint[i].w<1.5) {
        float t=ballHit(at,d,ballAt[i]);
        if (t>0. && t<reach) through*=ballTint[i].w>.5 ? .75 : 0.;
    }
    Hit unused;
    if (through==0. || personBlocks(at,d,reach) || (reach>skip && follow(at,d,reach-skip,true,false,unused))) return vec3(0.);
    return tint*facing*through*total/weight[chosen];
}
// Glows along a ray. A floor or wall between the ray and the glow hides it.
vec3 puffs(vec3 o, vec3 d, float reach) {
    vec3 sum=vec3(0.), from=sum, to=sum;
    float all=0.;
    for (int i=0;i<puffCount;i++) {
        vec3 v=puffAt[i].xyz-o;
        float t=clamp(dot(v,d),0.,reach), away=length(v-d*t)/puffAt[i].w;
        vec3 glow=puffTint[i].rgb*exp(-3.*away*away);
        float share=glow.r+glow.g+glow.b;
        sum+=glow; all+=share; from+=share*(o+d*t); to+=share*puffAt[i].xyz;
    }
    if (all<.002) return sum;
    vec3 way=(to-from)/all;
    float far=length(way);
    Hit unused;
    return far>2. && follow(from/all,way/far,far-2.,true,false,unused) ? vec3(0.) : sum;
}
// Both walls of every shell on the way.
vec3 shells(vec3 o, vec3 d, float reach) {
    vec3 sum=vec3(0.);
    for (int i=0;i<fieldCount;i++) {
        vec3 a=(fieldInto[i]*vec4(o,1.)).xyz, b=mat3(fieldInto[i])*d;
        float q=dot(b,b), h=dot(a,b), k=h*h-q*(dot(a,a)-1.), wave;
        if (k<=0.) continue;
        for (float side=-1.;side<2.;side+=2.) {
            float t=(side*sqrt(k)-h)/q;
            if (t<.5 || t>reach) continue;
            vec3 p=normalize(a+b*t), c=fieldGlow(i,p,dot(p,b)/sqrt(q),wave).rgb;
            sum+=c*c*2.4;
        }
    }
    return sum;
}
vec3 clampTo(vec3 c, float top) { return c*min(1.,top/max(1e-4,max(c.r,max(c.g,c.b)))); }
void main() {
    ivec2 px=ivec2(gl_FragCoord.xy), full=fullPixel(gl_FragCoord.xy);
    vec4 paint=texelFetch(paintMap,full,0), place=texelFetch(placeMap,full,0);
    diffuse=mirror=vec4(0.);
    if (place.w<0.) return;
    state=uvec3(px,int(seed));
    random(); random();
    vec3 eye=vec3(angle.xy*angle.w,angle.z), at=place.xyz*AXES, n=octDecode(texelFetch(normals,full,0).rg);
    int own=-1;
    for (int i=0;i<ballCount;i++) if (abs(distance(at,ballAt[i].xyz)-ballAt[i].w)<.05) own=i;
    if (own>=0) n=normalize(at-ballAt[own].xyz);
    bool shiny=own>=0;
    if (shiny && ballTint[own].w>1.5) return;
    fill=sky;
${world.ambient}
    Hit near;
    vec3 start=at+n*${world.start};
    if (!shiny) diffuse.rgb=clampTo(direct(start,n),30.);
    for (int path=0;path<2;path++) {
        bool reflection=path==1;
        if (reflection ? paint.a<.02 : shiny) continue;
        vec3 o=start, d, through=vec3(1.), sum=vec3(0.);
        vec3 r=random();
        bool curved=false, sees=reflection;       // Light spheres are sampled above, so only mirrors see them.
        int turns=0, soft=0, ball=own;
        if (!reflection) d=normalize(n+onSphere(r.xy)*.999);
        else if (shiny) d=-eye;
        else {
            // Relief breaks a level floor up a little; walls keep all of it.
            vec3 face=n.z>.8 ? normalize(mix(vec3(0.,0.,1.),n,.12)) : n;
            d=reflect(-eye,normalize(face+onSphere(r.xy)*(n.z>.8 ? ${world.level} : ${world.rough})));
            if (dot(d,n)<0.) d=reflect(d,n);
        }
        for (int step=0;step<8;step++) {
            if (ball>=0) {
                curved=true;
                vec4 b=ballAt[ball], tint=ballTint[ball];
                vec3 bn=normalize(o-b.xyz);
                if (ball==own && step==0) { o=at; bn=n; }
                float facing=clamp(-dot(d,bn),0.,1.), rim=pow(1.-facing,5.);
                if (tint.w>.5 && random().x>.04+.96*rim) {
                    // Glass: bend in, cross, and bend out again.
                    vec3 inner=refract(d,bn,1./1.5);
                    float across=-2.*dot(inner,bn)*b.w;
                    vec3 out1=o+inner*across, bn2=normalize(b.xyz-out1), away=refract(inner,bn2,1.5);
                    o=out1-bn2*.05; d=away==vec3(0.) ? reflect(inner,bn2) : away;
                    through*=mix(vec3(1.),tint.rgb,.35);
                } else { d=reflect(d,bn); o+=bn*.05; through*=tint.w>.5 ? vec3(1.) : mix(tint.rgb,vec3(1.),rim); }
                ball=-1;
            }
            Hit hit;
            bool found=follow(o,d,1400.,false,false,hit);
            float reach=found ? hit.t : 1400.;
            for (int i=0;i<ballCount;i++) {
                float t=ballHit(o,d,ballAt[i]);
                if (t>.01 && t<reach) { reach=t; ball=i; }
            }
            if (sees) sum+=through*(puffs(o,d,reach)+shells(o,d,reach));
            if (ball>=0) {
                if (ballTint[ball].w>1.5) { if (sees) sum+=through*ballTint[ball].rgb*4.; break; }
                o+=d*reach;
                continue;
            }
            if (!found) {
                sum+=through*skyAt(d,sees);
                // A plain sky makes dull chrome, so balls also see invented strip lights.
                // A flat floor must not: in this flat view all of it reflects one
                // direction, and would flash as the camera turns.
                if (${world.strips} && sees && curved && d.z>.12) {
                    vec2 roof=d.xy/d.z*2.2;
                    sum+=through*fill*5.*(1.-smoothstep(.04,.1,abs(fract(roof.x)-.5)))*(1.-smoothstep(.4,.46,abs(fract(roof.y*.4)-.5)))*smoothstep(.12,.4,d.z);
                }
                break;
            }
            vec3 a, shines;
            look(hit,o+d*hit.t,a,shines);
            vec3 hn=dot(hit.normal,d)>0. ? -hit.normal : hit.normal;
            o+=d*hit.t+hn*.7;
            // A lit pane in a puddle looks as bright as the pane, though it casts more.
            sum+=through*(shines*(sees ? ${world.seen} : 1.)+a*clampTo(direct(o,hn),20.));
            if (++soft>=bounces) {
                // The last bounce stops here. Reflections still need some room light.
                if (reflection) sum+=through*a*fill*.45;
                break;
            }
            through*=a;
            sees=false;
            d=normalize(hn+onSphere(random().xy)*.999);
        }
        if (reflection) mirror=vec4(clampTo(sum,14.),1.);
        else diffuse.rgb+=clampTo(sum,8.);
    }
    diffuse.a=1.;
}`;

// Average with what the same surface point showed last frame.
const blend=world=>`${head(world)}
uniform sampler2D diffuseMap, mirrorMap, oldDiffuse, oldMirror, placeMap, oldPlace;
uniform vec4 oldAngle;
uniform vec3 oldCenter;
uniform vec2 oldScale, oldPan, keep;
uniform float shrink, texel;
${fullPixel}
uniform bool fresh;
layout(location=0) out vec4 diffuse;
layout(location=1) out vec4 mirror;
void main() {
    ivec2 px=ivec2(gl_FragCoord.xy), full=fullPixel(gl_FragCoord.xy);
    diffuse=vec4(texelFetch(diffuseMap,px,0).rgb,1.);
    mirror=vec4(texelFetch(mirrorMap,px,0).rgb,1.);
    vec4 place=texelFetch(placeMap,full,0);
    if (fresh || place.w<0.) return;
    vec2 st=clipOf(place.xyz-oldCenter+center,oldAngle,oldScale,oldPan).xy*.5+.5;
    if (any(lessThan(st,vec2(0.))) || any(greaterThan(st,vec2(1.)))) return;
    vec4 was=texelFetch(oldPlace,ivec2(st*vec2(textureSize(oldPlace,0))),0);
    if (was.w<0. || distance(was.xyz*AXES,place.xyz*AXES)>.5+2.5*texel/shrink) return;
    // The place map gives one full-size pixel, not to the middle of this larger
    // one. Without this the picture drifts a little on every frame.
    st+=gl_FragCoord.xy/vec2(textureSize(diffuseMap,0))-(vec2(full)+.5)/viewport;
    vec4 a=texture(oldDiffuse,st), b=texture(oldMirror,st);
    float n=min(a.a+1.,keep.x), m=min(b.a+1.,keep.y);
    diffuse=vec4(mix(a.rgb,diffuse.rgb,1./n),n);
    mirror=vec4(mix(b.rgb,mirror.rgb,1./m),m);
}`;

// Smooth what is still noisy, never across an edge, a crease or a change of
// surface. The art itself is kept apart, so it can't blur.
const smooth_=world=>`${head(world)}
uniform sampler2D diffuseMap, mirrorMap, placeMap, paintMap, normals;
uniform float shrink, texel;
${fullPixel}
uniform int stride;
layout(location=0) out vec4 diffuse;
layout(location=1) out vec4 mirror;
float grey(vec3 c) { return dot(c,vec3(.3,.59,.11)); }
void main() {
    ivec2 px=ivec2(gl_FragCoord.xy), size=textureSize(diffuseMap,0);
    diffuse=texelFetch(diffuseMap,px,0); mirror=texelFetch(mirrorMap,px,0);
    ivec2 full=fullPixel(gl_FragCoord.xy);
    vec4 place=texelFetch(placeMap,full,0), paint=texelFetch(paintMap,full,0);
    if (place.w<0. || paint.a>.99) return;
    vec3 n=octDecode(texelFetch(normals,full,0).rg), at=place.xyz*AXES;
    float d0=grey(diffuse.rgb), m0=grey(mirror.rgb), near=0., nearM=0.;
    for (int i=0;i<9;i++) {
        ivec2 p=clamp(px+ivec2(i%3-1,i/3-1),ivec2(0),size-1);
        near+=grey(texelFetch(diffuseMap,p,0).rgb)/9.; nearM+=grey(texelFetch(mirrorMap,p,0).rgb)/9.;
    }
    // How far a neighbour may differ and still count as the same light. One sample
    // of a lit street lies .4 to .8 of the mean away from it, so this is about two
    // such steps of the running mean. A wider one also evens out light that has
    // settled, such as the pool under a street lamp.
    float loose=(1.5*near+.02)/sqrt(diffuse.a), looseM=(2.*nearM+.02)/sqrt(mirror.a);
    vec3 sum=vec3(0.), sumM=vec3(0.);
    float w=0., wM=0.;
    for (int y=-2;y<=2;y++) for (int x=-2;x<=2;x++) {
        ivec2 p=px+ivec2(x,y)*stride;
        if (any(lessThan(p,ivec2(0))) || any(greaterThanEqual(p,size))) continue;
        ivec2 q=fullPixel(vec2(p)+.5);
        vec4 there=texelFetch(placeMap,q,0);
        if (there.w<0. || texelFetch(paintMap,q,0).a>.99) continue;
        float k=exp(-.5*float(x*x+y*y))*pow(max(0.,dot(n,octDecode(texelFetch(normals,q,0).rg))),24.);
        k*=exp(-abs(dot(there.xyz*AXES-at,n))/(.35+.3*texel));
        vec3 c=texelFetch(diffuseMap,p,0).rgb, m=texelFetch(mirrorMap,p,0).rgb;
        float kd=k*exp(-abs(grey(c)-d0)/loose), km=stride>2 ? 0. : k*exp(-abs(grey(m)-m0)/looseM);
        sum+=c*kd; w+=kd; sumM+=m*km; wM+=km;
    }
    if (w>0.) diffuse.rgb=sum/w;
    if (wM>0.) mirror.rgb=sumM/wM;
}`;

const film=`// Paint in full light keeps its own color. Shadows deepen a little, and light
// beyond that rolls off halfway between two curves: one keeps the hue, the other
// lets orange run to yellow. Lamps, panes and lava stay amber but still look hot.
vec3 develop(vec3 c) {
    float peak=max(1e-5,max(c.r,max(c.g,c.b)));
    c*=pow(min(1.,peak/.22),.16);
    peak=max(1e-5,max(c.r,max(c.g,c.b)));
    if (peak<.7) return c;
    vec3 each=mix(c,1.-.09/max(vec3(.3),c-.4),step(.7,c));
    return mix(each,c*(1.-.09/(peak-.4))/peak,.55);
}`;

const show=world=>`${head(world)}
uniform sampler2D diffuseMap, mirrorMap, placeMap, paintMap, sceneDepth;
uniform float shrink, texel, exposure;
${fullPixel}
uniform vec2 haze; // Density, and where it starts. City leaves it at zero.
uniform vec3 fogColor;
uniform int view;
out vec4 color;
${film}
void main() {
    ivec2 px=ivec2(gl_FragCoord.xy), size=textureSize(diffuseMap,0);
    vec4 place=texelFetch(placeMap,px,0), paint=texelFetch(paintMap,px,0);
    // The viewer moved this surface, as in a collapse. Keep its own picture.
    if (place.w<-1.5) { color=vec4(paint.rgb,1.); gl_FragDepth=texelFetch(sceneDepth,px,0).r; return; }
    if (place.w<0.) discard;
    vec3 diffuse, mirror;
    if (shrink>.99) { diffuse=texelFetch(diffuseMap,px,0).rgb; mirror=texelFetch(mirrorMap,px,0).rgb; }
    else {
        // Four nearest traced pixels, weighted toward the same surface.
        vec2 p=gl_FragCoord.xy*shrink-.5, f=fract(p);
        vec3 a=vec3(0.), b=vec3(0.);
        float w=0.;
        for (int i=0;i<4;i++) {
            ivec2 o=ivec2(i&1,i>>1), q=clamp(ivec2(floor(p))+o,ivec2(0),size-1);
            vec4 there=texelFetch(placeMap,fullPixel(vec2(q)+.5),0);
            float k=(o.x==1 ? f.x : 1.-f.x)*(o.y==1 ? f.y : 1.-f.y)+.02;
            k*=there.w<0. ? 1e-4 : 1e-4+exp(-distance(there.xyz*AXES,place.xyz*AXES)/(1.5*texel/shrink));
            a+=k*texelFetch(diffuseMap,q,0).rgb; b+=k*texelFetch(mirrorMap,q,0).rgb; w+=k;
        }
        diffuse=a/w; mirror=b/w;
    }
    // What glows is not lit up again by the lamp it stands for.
    vec3 c=paint.rgb*paint.rgb*(diffuse/(1.+2.*place.w)+place.w)*(1.-paint.a)+mirror*paint.a;
    if (view==1) c=.5*diffuse;
    if (view==2) c=mirror*paint.a*2.;
    c=pow(develop(c*exposure),vec3(1./2.2));
    // The viewer's own haze across a tactical map, in the same units.
    float near=dot(place.xy-center.xy,angle.xy)*1.41421356;
    color=vec4(mix(c,fogColor,min(.75,1.-exp(-max(0.,haze.y-near)*haze.x))),1.);
    bool solid=paint.a>.99 || abs(place.w-2.6)<1e-4;
    gl_FragDepth=solid ? clipOf(place.xyz,angle,scale,pan).z*.5+.5 : texelFetch(sceneDepth,px,0).r;
}`;

// What a shell mirrors: one ray against the scene, lit by the sky, the fixed lamps,
// the sun or moon behind a shadow ray, and the shell's own light. Shown as show() does.
const mirrorOf=world=>`${head(world)}${world.rays}
uniform vec3 sky, sun, sunTint;
uniform float exposure;
uniform sampler2D normals;
vec3 fill;
float open=1.;
${world.sky}
${film}
// The light of a place, by the same rules as for a pixel. How open to the sky it
// is comes from the pixel behind the shell.
void surround(vec3 at, vec3 n) {
    ivec2 full=ivec2(gl_FragCoord.xy);
    vec3 place=at/AXES;
    fill=sky;
${world.ambient}
}
vec3 traced(vec3 o, vec3 d, vec3 own) {
    Hit hit, unused;
    vec3 c;
    surround(o,d);
    if (!follow(o,d,1400.,false,false,hit)) c=skyAt(d,true);
    else {
        vec3 paint, shines, at=o+d*hit.t, n=dot(hit.normal,d)>0. ? -hit.normal : hit.normal;
        look(hit,at,paint,shines);
        at+=n*.7;
        surround(at,n);
        vec3 sum=fill*.7+own*own*390.*max(0.,-dot(n,d))/(60.+hit.t*hit.t);
        float high=dot(n,sun);
        if (high>0. && dot(sunTint,vec3(1.))>.01 && !follow(at,sun,900.,true,false,unused)) sum+=open*sunTint*high;
${world.lamps ? `        for (int i=0;i<${world.lamps};i++) {
            vec4 lamp;
            vec3 glow;
            lampAt(i,at,lamp,glow);
            vec3 v=lamp.xyz-at;
            float d2=dot(v,v)+lamp.w*lamp.w;
            sum+=glow*max(0.,dot(n,v))/(sqrt(d2)*d2);
        }
` : ''}        c=shines*${world.seen}+paint*sum;
    }
    return pow(develop(c*exposure),vec3(1./2.2));
}`;

// The cut-away roof opens every room to the sky, which would light them all
// alike. The viewer knows how much sky each surface sees and which rooms have
// lamps: indoors there is only a little fill, and less where lamps do the work.
const ground={rise:RISE, projection:groundProjection, rays, lamps:LAMPS, rough:'.07', level:'.012', seen:'1.', strips:true,
    // Clear of the surface, but not inside a part that lies closer in front of it, as a pillow does.
    start:'(follow(at,n,.7,false,true,near) ? .5*near.t : .7)',
    sky:`uniform vec3 indoors;
uniform sampler3D lampLight;
float ceiling; // A floor must not mirror the sky through a roof that is only cut away.
vec3 skyAt(vec3 d, bool seen) { return fill*(d.z>0. ? .55+.5*d.z : .15)*(seen ? ceiling : 1.); }`,
    ambient:`    float outside=texelFetch(normals,full,0).b, lamplit=0.;
    if (lampPower>0.) lamplit=min(1.,lampPower)*texture(lampLight,(place.xyz+n*vec3(6.,6.,5.))/(vec3(lampTiles)*vec3(24.,24.,20.))).a;
    fill=mix(indoors*(1.-.5*lamplit),sky,outside);
    open=mix(.85-.25*lamplit,1.,outside);
    ceiling=mix(.12,1.,outside);`};

/** The demo scenes: what glows, what mirrors and how lit the room is, where 1
 *  is about as bright as the viewer's own picture. */
export const shows={
    day:{name:'Room light', room:1, polish:.14},
    orbs:{name:'Drifting lights', room:.25, polish:.3},
    mirrors:{name:'Chrome and glass', room:.6, polish:.25},
    shots:{name:'Shots and blasts only', room:.4, polish:.3}
};
const hot=[[1,.34,.08],[.12,.5,1],[1,.12,.45],[.2,1,.45]];
export function staging(show, t, [x,y,z], k=1, rise=RISE) {
    const lights=[], balls=[], up=h=>z+h*k, add=(at,r,rgb,power)=>{
        lights.push({at,r:r*k,rgb:rgb.map(c=>c*power*k*k)});
        balls.push({at,r:r*k,rgb,kind:2});
    };
    if (show==='orbs') for (let i=0;i<4;i++) {
        const a=t*(.42+.07*i)+i*1.571, far=k*(46+20*Math.sin(t*.31+i*2.1));
        add([x+far*Math.cos(a),y+far*Math.sin(a),up(17+8*Math.sin(t*.9+i*1.7))],3.2,hot[i],4200);
    }
    if (show==='mirrors') {
        for (const [i,[r,kind,rgb]] of [[15,0,[.95,.95,.96]],[11,1,[.8,1,.95]],[9,0,[1,.72,.32]]].entries()) {
            const a=t*.22+i*2.094;
            balls.push({at:[x+27*k*Math.cos(a),y+27*k*Math.sin(a),z+r*k/rise],r:r*k,rgb,kind});
        }
        add([x+58*k*Math.cos(-t*.6),y+58*k*Math.sin(-t*.6),up(20)],3,hot[0],4500);
        add([x+50*k*Math.cos(t*.45+2),y+50*k*Math.sin(t*.45+2),up(25)],3,hot[1],4500);
    }
    return {lights,balls};
}

export const tools={head,balls};

/** The passes and buffers, for any world. `units` are the viewer's own textures;
 *  the tracer binds its own from FIRST up and lets go after each frame. */
export function createCore(gl, state, world, surfaceSource, units, first=FIRST) {
    let seen, programs, targets, full='', half='', count=0, past, turn=0, still='';
    const vao=gl.createVertexArray();
    function link(source) {
        const program=gl.createProgram();
        for (const [type,text] of [[gl.VERTEX_SHADER,screen],[gl.FRAGMENT_SHADER,source]]) {
            const shader=gl.createShader(type);
            gl.shaderSource(shader,text);
            gl.compileShader(shader);
            if (!gl.getShaderParameter(shader,gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(shader));
            gl.attachShader(program,shader);
            gl.deleteShader(shader);
        }
        gl.linkProgram(program);
        if (!gl.getProgramParameter(program,gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(program));
        const known={};
        return {program, at:name=>known[name]??=gl.getUniformLocation(program,name)};
    }
    function target(width,height,formats) {
        const frame=gl.createFramebuffer(), textures=formats.map(format=>{
            const texture=gl.createTexture();
            gl.activeTexture(gl.TEXTURE0+first);
            gl.bindTexture(gl.TEXTURE_2D,texture);
            gl.texStorage2D(gl.TEXTURE_2D,1,format,width,height);
            const filter=format===gl.RGBA16F ? gl.LINEAR : gl.NEAREST;
            gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,filter);
            gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,filter);
            gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);
            gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
            return texture;
        });
        gl.bindFramebuffer(gl.FRAMEBUFFER,frame);
        textures.forEach((texture,i)=>gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0+i,gl.TEXTURE_2D,texture,0));
        gl.drawBuffers(textures.map((_,i)=>gl.COLOR_ATTACHMENT0+i));
        if (gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE) throw Error('Cannot create the ray tracing buffers.');
        return {frame,textures,width,height};
    }
    const free=list=>list?.forEach(({frame,textures})=>{gl.deleteFramebuffer(frame);textures.forEach(t=>gl.deleteTexture(t))});
    function run({program,at},to,textures,values) {
        gl.useProgram(program);
        gl.bindFramebuffer(gl.FRAMEBUFFER,to?.frame ?? null);
        if (to) gl.viewport(0,0,to.width,to.height);
        assign(at,textures,values);
        gl.drawArrays(gl.TRIANGLES,0,3);
    }
    function assign(at,textures,values) {
        for (const [name,unit] of Object.entries(units)) gl.uniform1i(at(name),unit);
        Object.entries(textures).forEach(([name,texture],i)=>{
            gl.activeTexture(gl.TEXTURE0+first+i);
            gl.bindTexture(gl.TEXTURE_2D,texture);
            gl.uniform1i(at(name),first+i);
        });
        gl.activeTexture(gl.TEXTURE0);
        for (const [name,v] of Object.entries(values)) {
            const where=at(name);
            if (where===null) continue;
            if (Array.isArray(v)) gl[`uniform${v.length}fv`](where,v);
            else if (v.ints) gl.uniform2i(where,...v.ints);
            else if (v.ints3) gl.uniform3i(where,...v.ints3);
            else if (v.list) { if (v.list.length) gl.uniform4fv(where,new Float32Array(v.list.flat())); }
            else if (v.list3) { if (v.list3.length) gl.uniform3fv(where,new Float32Array(v.list3.flat())); }
            else if (v.int!==undefined) gl.uniform1i(where,v.int);
            else if (v.turns) { if (v.turns.length) gl.uniformMatrix4fv(where,false,new Float32Array(v.turns.flat())); }
            else gl.uniform1f(where,v);
        }
    }
    // The place of a shell is its ball in the world, with its axes square. Undo it.
    function into({place:m}) {
        const rows=[0,4,8].map(i=>{
            const v=[m[i],m[i+1],m[i+2]*world.rise], long=v[0]**2+v[1]**2+v[2]**2;
            return v.map(c=>c/long);
        }), at=[m[12],m[13],m[14]*world.rise];
        return [...[0,1,2].flatMap(k=>[rows[0][k],rows[1][k],rows[2][k],0]),...rows.map(r=>-r[0]*at[0]-r[1]*at[1]-r[2]*at[2]),1];
    }
    return {
        get samples() { return count; },
        /** The scene of the last frame for the shells that are drawn over it; see fields.js. */
        mirror:{glsl:mirrorOf(world),bind:at=>assign(at,seen.trees,seen.values)},
        /** False if this device cannot trace. The viewer then keeps its own picture.
         *  Leaves the GL state as it was, except for its own units, now empty. */
        draw(frame) {
            const flags=[gl.BLEND,gl.DEPTH_TEST].map(flag=>[flag,gl.isEnabled(flag)]);
            const [program,array,to,from,viewport,unit,depth]=[gl.CURRENT_PROGRAM,gl.VERTEX_ARRAY_BINDING,gl.DRAW_FRAMEBUFFER_BINDING,
                gl.READ_FRAMEBUFFER_BINDING,gl.VIEWPORT,gl.ACTIVE_TEXTURE,gl.DEPTH_FUNC].map(name=>gl.getParameter(name));
            try {
                if (state.refuse) throw Error('Refused for a test.');
                trace(frame);
                return true;
            } catch (e) {
                console.warn('Ray tracing is off.',e);
                state.fail?.(e.message);
                return false;
            } finally {
                for (let i=0;i<10;i++) { gl.activeTexture(gl.TEXTURE0+first+i); gl.bindTexture(gl.TEXTURE_2D,null); }
                gl.activeTexture(unit);
                gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER,to);
                gl.bindFramebuffer(gl.READ_FRAMEBUFFER,from);
                gl.bindVertexArray(array);
                gl.useProgram(program);
                for (const [flag,on] of flags) gl[on ? 'enable' : 'disable'](flag);
                gl.depthFunc(depth);
                gl.viewport(...viewport);
            }
        }
    };
    function trace({view,viewport,center,texel,lights,balls,fields=[],moving,stamp,trees,screen:picture={},values,polish,sky,sun,sunTint,haze=[0,0],fogColor=[0,0,0]}) {
        const used=lights.slice(0,LIGHTS);
        if (!programs && !gl.getExtension('EXT_color_buffer_float')) throw Error('This device cannot draw to float textures.');
        programs??=Object.fromEntries(Object.entries({surface:surfaceSource,light:light(world),blend:blend(world),smooth:smooth_(world),show:show(world)}).map(([k,v])=>[k,link(v)]));
        const [w,h]=viewport, shrink=state.shrink ?? 1, tw=Math.max(1,Math.round(w*shrink)), th=Math.max(1,Math.round(h*shrink));
        gl.bindVertexArray(vao);
        gl.disable(gl.DEPTH_TEST); gl.disable(gl.BLEND);
        if (full!==`${w},${h}`) {
            free(targets?.full);
            targets={...targets,full:[0,1].map(()=>target(w,h,[gl.RGBA8,gl.RGBA32F,...world.normals ? [gl.RGBA16F] : []]))};
            full=`${w},${h}`; past=null;
        }
        if (half!==`${tw},${th}`) {
            free(targets.half);
            targets.half=[0,1,2,3,4].map(()=>target(tw,th,[gl.RGBA16F,gl.RGBA16F]));
            half=`${tw},${th}`; past=null;
        }
        const samples=state.samples ?? 1;
        // Rebuild from nothing for a stepped capture; otherwise blend frames.
        const lighting=JSON.stringify([state.show,state.stage,state.at,state.room,state.polish,state.undither,stamp]);
        // Reproject camera motion only while the same scene is lit.
        if (past?.lighting!==lighting) past=null;
        const key=JSON.stringify(view);
        const turned=!past || key!==still;
        still=key;
        const settled=!turned && (!moving || state.clock!==undefined);
        count=settled && samples===1 ? count+1 : samples;
        const shared={angle:view.angle,center,scale:view.scale,pan:view.pan,viewport,shrink,texel};
        const scene={...values,ballCount:{int:balls.length},'ballAt[0]':{list:balls.map(b=>[...b.at,b.r])},'ballTint[0]':{list:balls.map(b=>[...b.rgb,b.kind])}};
        const shown=fields.filter(f=>f.power*f.open>.004).slice(0,SHELLS), shells={fieldCount:{int:shown.length},'fieldInto[0]':{turns:shown.map(into)}};
        if (shown.length) for (const [name,v] of Object.entries(shellValues(shown,SHELLS))) shells[`${name}[0]`]={list:[v]};
        seen={trees,values:{...values,sky,sun,sunTint,exposure:state.exposure ?? 1}};
        const now=targets.full[turn&1], before=targets.full[(turn+1)&1];
        const [raw,histA,histB,ping,pong]=targets.half, next=turn&1 ? histA : histB, last=turn&1 ? histB : histA;
        turn++;
        run(programs.surface,now,{...trees,...picture},{...shared,...scene,polish});
        const [paintMap,placeMap,facing]=now.textures, normals=facing ? {normals:facing} : {};
        const blending=samples>1 && [gl.BLEND_SRC_RGB,gl.BLEND_DST_RGB,gl.BLEND_SRC_ALPHA,gl.BLEND_DST_ALPHA,gl.BLEND_COLOR].map(name=>gl.getParameter(name));
        if (blending) {
            gl.bindFramebuffer(gl.FRAMEBUFFER,raw.frame);
            raw.textures.forEach((_,i)=>gl.clearBufferfv(gl.COLOR,i,[0,0,0,0]));
            gl.enable(gl.BLEND); gl.blendFunc(gl.CONSTANT_ALPHA,gl.ONE); gl.blendColor(0,0,0,1/samples);
        }
        for (let i=0;i<samples;i++) {
            run(programs.light,raw,{...trees,paintMap,placeMap,...normals},{...shared,...scene,...shells,seed:(state.clock!==undefined && samples>1 ? 0 : turn*7)+i*131+1,
                bounces:{int:state.bounces ?? 2},lightCount:{int:used.length},
                'lightAt[0]':{list:used.map(l=>[...l.at,l.r])},'lightTint[0]':{list:used.map(l=>[...l.rgb,0])},'lightTail[0]':{list3:used.map(l=>l.tail ?? [0,0,0])},sky,sun,sunTint});
            // Wait, so a long capture never looks like a hung GPU.
            if (samples>4) gl.readPixels(0,0,1,1,gl.RGBA,gl.FLOAT,new Float32Array(4));
        }
        if (blending) {
            const tint=blending.pop();
            gl.disable(gl.BLEND); gl.blendFuncSeparate(...blending); gl.blendColor(...tint);
        }
        const keep=samples>1 ? [1,1] : settled ? [400,400] : moving ? [turned ? 14 : 18,turned ? 4 : 8] : [40,6];
        run(programs.blend,next,{diffuseMap:raw.textures[0],mirrorMap:raw.textures[1],oldDiffuse:last.textures[0],oldMirror:last.textures[1],placeMap,oldPlace:before.textures[1]},
            {...shared,keep,fresh:{int:+(!past || samples>1)},oldAngle:past?.angle ?? view.angle,oldCenter:past?.center ?? center,oldScale:past?.scale ?? view.scale,oldPan:past?.pan ?? view.pan});
        past={...view,center,lighting};
        let from=next;
        if (state.denoise!==false) for (const [i,stride] of (samples>1 ? [1,2,4] : [1,2,4,8]).entries()) {
            const to=i&1 ? pong : ping;
            run(programs.smooth,to,{diffuseMap:from.textures[0],mirrorMap:from.textures[1],placeMap,paintMap,...normals},{...shared,stride:{int:stride}});
            from=to;
        }
        gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.ALWAYS);
        gl.viewport(0,0,w,h);
        run(programs.show,null,{diffuseMap:from.textures[0],mirrorMap:from.textures[1],placeMap,paintMap,...picture.sceneDepth && {sceneDepth:picture.sceneDepth}},{...shared,haze,fogColor,exposure:state.exposure ?? 1,view:{int:state.only ?? 0}});
    }
}

export function createPathTracer(gl, state, tracer, fragmentSource, coats) {
    const reconstruct=fragmentSource.match(/vec3 reconstruct\([^]*?\n}/)[0];
    const core=createCore(gl,state,ground,surface(reconstruct),{atlas:0,image:2,normals:3,sceneDepth:4,lampLight:13,lampGlow:14,surfaceTraits:15,coatColor:coats,coatForm:coats+1});
    let anchor, anchored;
    const metric=([x,y,z])=>[x,y,z*RISE];
    return {
        get on() { return !!state.path; },
        get samples() { return core.samples; },
        get mirror() { return core.mirror; },
        get anchor() { return anchor; },
        /** The viewer lights its people and debris; give them the demo's room. */
        rig(rig) {
            if (!state.path) return rig;
            const k=.25+.75*(state.room ?? shows[state.show].room);
            return {...rig,fog:rig.fog.map(c=>c*k),room:rig.room.map(c=>c*k),key:rig.key.map(c=>c*k),sky:rig.sky.map(c=>c*k)};
        },
        nearby(time) {
            if (!state.path || !anchor) return [];
            return staging(state.show,state.clock ?? time,anchor).lights.map(({at,rgb})=>
                ({position:at,color:rgb.map(c=>c/Math.max(...rgb)),radius:80,intensity:1.1}));
        },
        // In a dark room the floor visibly slices a fireball's glow in half. Glows
        // drawn nearer the eye clear it, and land on the same pixels.
        clear(battle,[cos,sin,tilt,rise]) {
            const eye=[cos*rise,sin*rise,tilt/RISE];
            return {...battle,sprites:battle.sprites.map(s=>s.add && s.shape!=='ring' ? {...s,from:s.at,at:s.at.map((v,i)=>v+eye[i]*s.size*1.2)} : s)};
        },
        draw({camera,time,view,viewport,center,front,rig,lights,lamps,fixed,carpet,battle,lifts,cells,walls,alien,named,texel}) {
            const [cos,sin,tilt,rise]=view.angle;
            // Where the middle of the view meets the floor.
            const z=(camera.level-1)*20+2, vz=(z-center[2])*2.30940108;
            const sx=-view.pan[0]/view.scale[0], sy=-view.pan[1]/view.scale[1], near=(vz*rise-sy)/tilt;
            const middle=[(near*cos+sx*sin)/Math.SQRT2+center[0],(near*sin-sx*cos)/Math.SQRT2+center[1],z];
            // Stage the demo there, once.
            const spot=[state.show,state.stage,camera.level,tracer.scene.end].join();
            if (state.at) anchor=state.at;
            else if (spot!==anchored) { anchored=spot; anchor=middle; }
            const clock=state.clock ?? time/1000, stage=staging(state.show,clock,anchor), look=shows[state.show];
            const list=stage.lights.map(l=>({...l,at:metric(l.at),rgb:l.rgb.map(c=>c*2)}));
            const lit=from=>from.slice(0,8).forEach(({position,tail,color,intensity,radius,size})=>{
                if (intensity>.01) list.push({at:metric(position),tail:tail && metric(tail),r:size ?? Math.min(7,1.5+radius*.035),rgb:color.map(c=>c*c*intensity*radius*(size ? 85 : 10.5))}); // A shell is spread wide, so it needs more.
            });
            lit(lights);
            for (const {offset,copies,top,z} of lifts) for (let n=0;n<copies && list.length<LIGHTS;n++) {
                const i=offset/2+4*n, floor=Math.min(camera.level,top)-1;
                if (z<camera.level && floor===camera.level-1) list.push({at:metric([(cells[i]+1)*24,(cells[i+1]+1)*24,floor*20+9]),r:9,rgb:[260,4300,4800]});
            }
            // The lamps nearest the middle fill what is left, fading at the cut.
            const far=({position:p})=>Math.hypot(...p.map((v,k)=>v-middle[k]));
            const nearest=lamps.filter(l=>l.position[2]>=view.floors[0]*20 && l.position[2]<camera.level*20).sort((a,b)=>far(a)-far(b));
            const slots=Math.max(0,Math.min(8,LIGHTS-list.length)), edge=nearest[slots] ? far(nearest[slots]) : Infinity;
            const chosen=nearest.slice(0,slots).map(l=>({...l,intensity:l.intensity*Math.min(1,(edge-far(l))/40)}));
            lit(chosen);
            const room=state.room ?? look.room;
            const balls=stage.balls.slice(0,BALLS).map(b=>({...b,at:metric(b.at)}));
            const puffs=(battle?.sprites ?? []).filter(s=>s.add && s.shape!=='ring' && s.alpha>.03)
                .sort((a,b)=>b.size*b.alpha-a.size*a.alpha).slice(0,PUFFS);
            const people=(battle?.units ?? []).filter(u=>u.visible!==false).slice(0,PEOPLE);
            const moving=stage.lights.length>0 || lights.length>0 || puffs.length>0 || battle?.fields?.length>0;
            const [nodes,triangles,parts]=tracer.textures;
            const cool=[.86,.97,1.16], fill=(from,k)=>from.map((c,i)=>c**2.2*cool[i]*room*k);
            const sky=fill(rig.sky,rig.night ? .7 : .42), sun=rig.key.map(c=>c**1.4*room*(rig.night ? 3.2 : 4.4));
            const s=[-.72,.46,1.633], long=Math.hypot(...s);
            // The low ground mist and the spores of alien rooms are left out, as for units.
            return core.draw({view,viewport,center,texel,lights:list,balls,fields:battle?.fields,moving,stamp:[room,camera.level,camera.solo,walls,fixed.power,tracer.version],
                trees:{rayNodes:nodes,rayTriangles:triangles,rayParts:parts,rayVertices:tracer.vertices(),rayCoats:tracer.coats(),rayLamps:tracer.lamps(fixed.lamps)},polish:state.polish ?? look.polish,
                sky,sun:s.map(v=>v/long),sunTint:sun,haze:[rig.haze[0],front],fogColor:this.rig(rig).fog,
                values:{raySpan:{ints:[tracer.scene.top,tracer.scene.end]},floors:view.floors,lampTiles:{ints3:fixed.size},lampPower:2.5*fixed.power,indoors:fill(rig.room,.56),rayWalls:{int:+walls},named:{int:+named},alien,carpet,
                    puffCount:{int:puffs.length},peopleCount:{int:people.length},
                    peopleSolid:Array.from({length:PEOPLE},(_,i)=>1-(1-SEEN)*(people[i]?.cloak?.veil ?? 0)),
                    'puffAt[0]':{list:puffs.map(p=>[...metric(p.at),Math.max(1,p.size*.8)])},
                    'puffTint[0]':{list:puffs.map(p=>[...p.color.map(c=>c*c*p.alpha*2.2),0])},
                    'people[0]':{list:people.map(u=>[u.at[0],u.at[1],(u.at[2]-9)*RISE,26])}}});
        }
    };
}

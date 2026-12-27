// GPU side of the firefight. The scene shader gets two small hooks (lights
// and scorch marks, see sceneFx); everything else draws after the scene into
// the same depth buffer: debris and armoured soldiers, then tracers,
// beams, fire, smoke and flashes as premultiplied additive or "over" quads.
import {RISE} from './battle.js';
import {arms, figure} from './arms.js';
import {nearbyGLSL} from '../scene-light.js';
import {createFields} from '../fields.js';
import {flameGLSL} from './burning.js';

export const LIGHTS = 8, SCORCH = 48;
// Texture unit of the walls that stop a shot's light.
export const LIGHT_WALLS = 10;
// Texture units of the broken pieces: their material, then its relief. The models
// in ../models/live.js use the same two, and both bind theirs before each draw.
const PIECES = 11;

// Appended to the scene fragment shader. Bright surfaces stay readable:
// soot darkens paint, flashes add colour scaled by how the surface faces them.
export const sceneFx = `
uniform vec4 fxLight[${LIGHTS}];
uniform vec3 fxTint[${LIGHTS}];
uniform int fxLights;
uniform vec4 fxScorch[${SCORCH}];
uniform vec2 fxBurn[${SCORCH}];
uniform int fxScorches;
float fxHash(vec2 p) { return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
float fxNoise(vec2 p) {
    vec2 i=floor(p), f=fract(p);
    f=f*f*(3.-2.*f);
    return mix(mix(fxHash(i),fxHash(i+vec2(1,0)),f.x),mix(fxHash(i+vec2(0,1)),fxHash(i+1.),f.x),f.y);
}
// How burnt the last point given to fxSurface is: 0 clean, 1 all soot.
float fxBurnt=0.;
vec3 fxSurface(vec3 lit, vec3 paint, vec3 world, vec3 normal) {
    vec3 glow=vec3(0.);
    float clean=1.;
    vec2 grain=world.xy+world.z*vec2(.7,1.1);
    float n=fxScorches>0 ? .5+.35*fxNoise(grain*.16)+.25*fxNoise(grain*.55) : 1.;
    // Newest first: once soot has covered a point, older marks change nothing.
    for (int i=fxScorches-1;i>=0;i--) {
        if (clean<.04) break;
        vec3 d=(world-fxScorch[i].xyz)*vec3(1.,1.,1.633);
        float r=fxScorch[i].w, k=1.-smoothstep(r*.25,r,length(d));
        // The far side of the wall that was hit stays clean.
        k*=smoothstep(-3.,-1.,dot(normal,fxScorch[i].xyz-world));
        // Too faint to see, so not worth a ray.
        if (k*fxBurn[i].x<.02) continue;
#ifdef NEARBY_WALLS
        // Nor does it pass through a wall or floor. Furniture does not stop it.
        k*=smoothstep(.02,.2,nearbyPath(world+normal*vec3(3.,3.,2.),fxScorch[i].xyz));
#endif
        glow+=clean*vec3(1.,.38,.08)*fxBurn[i].y*k*k*n*.9;
        clean*=1.-.72*fxBurn[i].x*k*n;
    }
    vec3 rgb=lit*clean+glow;
    fxBurnt=min(1.,(1.-clean)/.72);
    for (int i=0;i<${LIGHTS};i++) {
        if (i>=fxLights) break;
        vec3 d=(fxLight[i].xyz-world)*vec3(1.,1.,1.633);
        float face=.35+.65*max(0.,dot(normal*vec3(1.,1.,1.633),normalize(d)));
        rgb+=(paint+.25)*fxTint[i]*fxLight[i].w*face/(1.+dot(d,d)/2600.);
    }
    return rgb;
}`;

// The view has no perspective until `optics` is set, for a camera at eye level. It
// holds how far the eye stands from the map's middle, two terms that turn a
// distance into depth, and the nearest distance drawn. Left at zero, as in the
// native viewer, every point projects as it always did.
export const lensGLSL = `
uniform vec4 optics;
// The place on screen, and how far it lies toward the viewer.
vec4 throughLens(vec2 at, float near) {
    if (optics.y==0.) return vec4(at,-near/6000.,1.);
    float away=optics.x-near;
    return vec4(at,optics.y*away+optics.z,away);
}
// The reverse of that depth, from -1 to 1.
float nearness(float depth) { return optics.y==0. ? -6000.*depth : optics.x-optics.z/(depth-optics.y); }
// The same place on screen, but sorted as if it were closer.
vec4 pulled(vec4 p, float by) {
    if (optics.y==0.) p.z-=by/6000.;
    else p.z=p.w*(optics.y+optics.z/max(optics.w,p.w-by));
    return p;
}
// Lines are widened on screen, so they must not start behind the eye.
void ahead(inout vec4 a, inout vec4 b) {
    if (optics.y==0.) return;
    vec4 from=a;
    if (a.w<optics.w && b.w>optics.w) a=mix(a,b,(optics.w-a.w)/(b.w-a.w));
    if (b.w<optics.w && from.w>optics.w) b=mix(b,from,(optics.w-b.w)/(from.w-b.w));
}`;

export const project = `
${lensGLSL}
uniform vec4 angle;
uniform vec2 scale, pan, viewport;
uniform vec3 center;
vec4 project(vec3 p) {
    vec3 v=(p-center)*vec3(1.41421356,1.41421356,2.30940108);
    float depth=dot(v.xy,angle.xy);
    vec2 screen=vec2(dot(v.xy,vec2(angle.y,-angle.x)), v.z*angle.w-depth*angle.z);
    return throughLens(screen*scale+pan, depth*angle.w+v.z*angle.z);
}`;

const boxVertex = `#version 300 es
${project}
layout(location=0) in vec3 corner;
layout(location=1) in vec3 side;
layout(location=2) in vec3 middle;
layout(location=3) in vec3 ax;
layout(location=4) in vec3 ay;
layout(location=5) in vec3 az;
layout(location=6) in vec4 paint;
out vec3 color;
out float glow;
out vec3 n;
void main() {
    vec3 p=middle+ax*corner.x+ay*corner.y+az*corner.z;
    n=normalize(ax*side.x/max(1e-4,dot(ax,ax))+ay*side.y/max(1e-4,dot(ay,ay))+az*side.z/max(1e-4,dot(az,az)));
    color=paint.rgb;
    glow=paint.a;
    gl_Position=project(p);
}`;

const boxFragment = `#version 300 es
precision highp float;
in vec3 color;
in float glow;
in vec3 n;
out vec4 result;
void main() {
    vec3 key=normalize(vec3(-.72,.46,1.633));
    vec3 rgb=color*(.5+.55*max(0.,dot(n,key))+.08*n.z);
    result=vec4(mix(rgb,vec3(1.,.6,.25)+color*.5,glow),1.);
}`;

// The pieces of ../models/glb/debris.glb, stretched to what broke. A face keeps the
// paint of its part as far as it is not `bare`; the rest shows the model's material.
const pieceVertex = `#version 300 es
${project}
layout(location=0) in vec3 corner;
layout(location=1) in vec3 side;
layout(location=2) in vec3 middle;
layout(location=3) in vec3 ax;
layout(location=4) in vec3 ay;
layout(location=5) in vec3 az;
layout(location=6) in vec4 paint;
layout(location=7) in vec3 skin;
// How light it is, whether it is still part of a floor that takes soot, or below 0 the same
// all through, and how much it shines.
layout(location=8) in vec3 finish;
out vec3 n, color, world;
out vec2 uv;
out float bare, glow, dim, height;
flat out float sooty, shine;
void main() {
    const vec3 rise=vec3(1.,1.,1.633);
    vec3 x=ax*rise, y=ay*rise, z=az*rise, p=middle+ax*corner.x+ay*corner.y+az*corner.z;
    n=normalize(x*side.x/dot(x,x)+y*side.y/dot(y,y)+z*side.z/dot(z,z));
    color=paint.rgb;
    glow=paint.a;
    uv=skin.xy;
    bare=finish.y<0. ? 0. : skin.z;
    dim=finish.x;
    sooty=finish.y;
    shine=finish.z;
    world=p;
    // Above the floor of this storey, for the shade where pieces touch down.
    height=(p.z-floor(middle.z/20.)*20.-2.)*1.633;
    gl_Position=project(p);
}`;

const pieceFragment = `#version 300 es
precision highp float;
#define NEARBY_WALLS
${nearbyGLSL}
${sceneFx}
in vec3 n, color, world;
in vec2 uv;
in float bare, glow, dim, height;
flat in float sooty, shine;
uniform vec4 angle;
uniform sampler2D stuff, relief;
out vec4 result;
void main() {
    vec3 rgb=mix(color*(.84+.32*texture(relief,uv).r),texture(stuff,uv).rgb*dim,bare);
    vec3 key=normalize(vec3(-.72,.46,1.633));
    rgb*=.5+.55*max(0.,dot(normalize(n),key))+.08*n.z;
    if (shine>0.) {
        // Bare metal and enamel catch the key light and a pale ceiling.
        vec3 face=normalize(n), eye=vec3(angle.xy*angle.w,angle.z), ray=reflect(-eye,face);
        rgb=rgb*.9+shine*(.35*pow(max(0.,dot(face,normalize(key+eye))),24.)+.16*smoothstep(.2,.95,ray.z))*(1.-.6*bare);
    }
    rgb*=mix(.55,1.,smoothstep(-.5,4.,height));
    if (sooty>0.) rgb=fxSurface(rgb,color,world,normalize(n));
    result=vec4(mix(rgb,vec3(1.,.6,.25)+color*.5,glow),1.);
}`;

const spriteVertex = `#version 300 es
${project}
layout(location=0) in vec2 corner;
layout(location=1) in vec4 place;
layout(location=2) in vec4 tint;
layout(location=3) in vec3 info;
layout(location=4) in vec3 room;
layout(location=5) in vec4 sides;
layout(location=6) in vec4 roof;
out vec2 q;
out vec4 col;
flat out vec3 kind;
flat out float ground;
// The solid sides of its room that face the camera, how far they run, then its
// middle with the depth and floor of that.
flat out vec3 walls;
flat out vec4 span, cover;
flat out vec3 middle;
flat out vec4 heart;
void main() {
    q=corner;
    ground=-9.;
    walls=room;
    span=sides;
    cover=roof;
    middle=place.xyz;
    heart=vec4(-1e6,0.,0.,place.w);
    col=tint;
    kind=info;
    if (info.x>=5. && info.x<9.) {
        gl_Position=project(place.xyz+vec3(corner*place.w,0.));
        return;
    }
    gl_Position=project(place.xyz);
    // Its depth, the floor of its storey, how far it is pulled and its size,
    // for clear(). The tracer asks for glows nearer the camera: that is more
    // pull on the same pixels, and the middle stays where the glow is.
    float more=info.z>1.5 ? 1.69705627*place.w : 0.;
    heart=vec4(optics.y==0. ? gl_Position.z*6000. : gl_Position.w-optics.x,floor(place.z/20.)*20.+2.5,.6*place.w+more,place.w);
    if (info.x==13.) {
        // A flame stands on its base.
        gl_Position.xy+=vec2(corner.x*1.15,corner.y+.8)*place.w*1.41421356*scale;
        gl_Position=pulled(gl_Position,heart.z);
        return;
    }
    gl_Position.xy+=corner*place.w*1.41421356*scale;
    // Pull round sprites toward the camera so a floor does not slice them.
    // A cloud stays put, or it would show in front of the wall that holds it.
    float pull=place.w*(info.z<0. ? .2 : .8)+more;
    heart.z=pull;
    gl_Position=pulled(gl_Position,pull);
    // Where the square meets the floor of its storey, to fade out above it.
    float above=place.z-floor(place.z/20.)*20.-1.5;
    ground=-(max(0.,above)*2.30940108+pull*angle.z)/(max(.2,angle.w)*place.w*1.41421356);
}`;

const spriteFragment = `#version 300 es
precision highp float;
in vec2 q;
in vec4 col;
flat in vec3 kind;
flat in float ground;
flat in vec3 walls;
flat in vec4 span, cover;
flat in vec3 middle;
flat in vec4 heart;
uniform highp sampler2D sceneDepth;
${lensGLSL}
uniform vec4 angle;
uniform vec2 scale, pan;
uniform vec3 center;
out vec4 result;
// How far a point lies outside a range, on a scale where 1 is well clear.
float past(float p, vec2 ends) { return smoothstep(0.,10.,max(ends.x-p,p-ends.y)); }
// The same for a wall. A shockwave thins out as it wraps round the end.
float around(float p, vec2 ends) { return kind.x==5. ? smoothstep(-24.,46.,max(ends.x-p,p-ends.y)) : past(p,ends); }
// The depth of the solid drawn at a pixel, and the place that is.
float depthAt(ivec2 pixel) { return nearness(texelFetch(sceneDepth,pixel,0).r*2.-1.); }
// How much wider the view is there than without perspective.
float wider(float z) { return optics.y==0. ? 1. : optics.x-z; }
vec3 placeAt(vec2 pixel, float z) {
    vec2 v=((pixel/vec2(textureSize(sceneDepth,0))*2.-1.)*wider(z)-pan)/scale;
    float near=z*angle.w-v.y*angle.z;
    return center+vec3((near*angle.xy+v.x*vec2(angle.y,-angle.x))/1.41421356,(z*angle.z+v.y*angle.w)/2.30940108);
}
// How fast the depth changes along one line of pixels, as far as the surface
// drawn here tells. On an even surface both neighbours agree. At an edge, a
// side counts only if the pixel beyond it carries on in line. A rail one
// pixel wide, the border of the image and empty depth leave no such side:
// then the surface counts as turned to the camera along that line.
float slope(ivec2 p, ivec2 way, float z, float tol) {
    ivec2 last=textureSize(sceneDepth,0)-1;
    bool more=all(lessThanEqual(p+way,last)), less=all(greaterThanEqual(p-way,ivec2(0)));
    float a=more ? depthAt(p+way)-z : 1e9, b=less ? z-depthAt(p-way) : -1e9;
    if (abs(a-b)<=tol) return .5*(a+b);
    more=more && all(lessThanEqual(p+2*way,last)) && abs(depthAt(p+2*way)-z-2.*a)<=tol;
    less=less && all(greaterThanEqual(p-2*way,ivec2(0))) && abs(z-depthAt(p-2*way)-2.*b)<=tol;
    return more && (!less || abs(a)<abs(b)) ? a : less ? b : 0.;
}
// How far the middle of the effect lies behind the surface drawn here, and
// how far that surface faces up. Up across over the pixels always gives the
// side the camera sees, so nothing has to turn it round.
vec2 behind(vec3 at, float z) {
    ivec2 p=ivec2(gl_FragCoord.xy);
    vec2 px=2.*wider(z)/(vec2(textureSize(sceneDepth,0))*scale);
    float tol=.01+.25*max(px.x,px.y), sx=slope(p,ivec2(1,0),z,tol), sy=slope(p,ivec2(0,1),z,tol);
    vec3 across=placeAt(gl_FragCoord.xy+vec2(1.,0.),z+sx)-at, up=placeAt(gl_FragCoord.xy+vec2(0.,1.),z+sy)-at;
    vec3 face=normalize(cross(up,across));
    return vec2(dot(at-middle,face),face.z);
}
// How much of the effect shows past the solid drawn here. A wall or slab
// between it and the effect hides it, as far as that wall runs; a nearer object in the room does so softly. The
// floor below does not, or it would slice every round sprite.
// The sprite is drawn nearer than its middle, so the depth test alone lets it
// onto the near side of a thin wall and cuts it off there along a hard line.
// So it fades out before the depth where it is drawn. Fire, smoke, glows and
// halos also leave a surface alone when their middle lies behind it, whoever
// owns that surface: a wall their room does not hold, a rail or the top of a
// table. A large glow reaches a little further round what stands in it. What
// faces up gets more room, so that fire still lies on a step or a low crate.
float clear() {
    float z=depthAt(ivec2(gl_FragCoord.xy));
    vec3 at=placeAt(gl_FragCoord.xy,z);
    vec3 side=vec3(sign(angle.xy),1.), way=at-middle, open=vec3(1.);
    for (int i=0;i<3;i++) if ((at[i]-walls[i])*side[i]>1.) {
        // Where the line from its middle meets this side.
        vec3 p=middle+way*max(0.,(walls[i]-middle[i])/way[i]);
        open[i]=i==0 ? around(p.y,span.xy) : i==1 ? around(p.x,span.zw) : max(past(p.x,cover.xy),past(p.y,cover.zw));
    }
    float shown=min(open.x,min(open.y,open.z));
    // Nothing is drawn where the depth is still empty.
    if (shown<=0. || texelFetch(sceneDepth,ivec2(gl_FragCoord.xy),0).r>=1.) return shown;
    if (at.z>=heart.y) {
        float reach=clamp(heart.z,.01,12.);
        shown*=1.-smoothstep(.25*reach,reach,z+heart.x);
    }
    if (shown<=0. || !(kind.x<5. || kind.x==11. || kind.x==13.)) return shown;
    vec2 back=behind(at,z);
    float top=smoothstep(.6,.9,back.y);
    return shown*(1.-smoothstep(4.*top,mix(clamp(.2*heart.w,4.,7.),7.,top),back.x));
}
float hash(vec2 p) { return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
float noise(vec2 p) {
    vec2 i=floor(p), f=fract(p);
    f=f*f*(3.-2.*f);
    return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);
}
${flameGLSL}
float ring(float x) { return exp(-x*x); }
void main() {
    float r=length(q), s=kind.y, a=0.;
    result=vec4(0.);
    // Leave before the depth is read where the shape draws nothing.
    if (kind.x==13.) {
        vec4 gas=burningGas(q,floor(s),fract(s)*256.);
        float visibility=col.a*clear();
        vec2 base=q+vec2(0.,.55);
        float glow=max(0.,1.-dot(base,base))*smoothstep(-1.,-.69,q.y);
        a=gas.a*visibility;
        result=vec4(gas.rgb*a+vec3(.3,.07,.008)*glow*glow*visibility,a*(.21+.65*gas.g));
        return;
    }
    if (r>=1.) return;
    vec3 rgb=col.rgb;
    float n=noise(q*2.6+s)*.6+noise(q*5.3-s)*.4;
    if (kind.x==0.) a=exp(-r*r*4.);
    else if (kind.x==1.) { a=(1.-smoothstep(.25,1.,r+.45*(n-.5))); rgb*=1.+1.4*(1.-r)*(1.-r); }
    else if (kind.x==2.) a=(1.-smoothstep(.15,1.,r+.55*(n-.45)))*.9;
    else if (kind.x==3.) a=exp(-r*r*14.)+.9*(max(0.,1.-abs(q.y)*12.)+max(0.,1.-abs(q.x)*12.))*(1.-r);
    else if (kind.x==4.) { a=exp(-r*r*9.)+.45*exp(-r*r*2.); rgb=mix(rgb,vec3(1.),exp(-r*r*30.)); }
    else if (kind.x==5.) a=ring((r-.82)*8.)*(.7+.3*n);
    else if (kind.x==6.) {
        a=max(0.,exp(-r*r*3.)-.05);
        // Coals: a dark crust with the heat showing through its cracks.
        if (s!=0.) { float crack=pow(1.-min(1.,abs(n-.5)*5.),2.); a*=.35+1.1*crack; rgb+=vec3(.3,.42,.12)*crack*a; }
    }
    else if (kind.x==7. || kind.x==8.) {
        // Scanners draw on the floor: rings, then a turning hand or a fan.
        float turn=atan(q.y,q.x)/6.2831853, line=0.;
        for (float i=1.;i<4.;i++) line+=ring((r-i*.323)*70.);
        if (kind.x==7.) {
            float behind=fract(s/6.2831853-turn);
            a=line*.45+(exp(-behind*7.)*.5+exp(-behind*90.))*step(r,.97);
        } else {
            float off=abs(fract(turn-floor(s)/62.831853+.5)-.5)*6.2831853, fan=(1.-smoothstep(.49,.52,off));
            a=fan*(.1+line*.4+1.1*ring((r-fract(s))*11.)+.5*smoothstep(.45,.5,off))*step(r,.98);
        }
    }
    else if (kind.x==9.) {
        // A ball seen from outside: clear in the middle, bright at the rim.
        float z=sqrt(max(0.,1.-r*r)), rim=pow(1.-z,2.2);
        vec2 p=q/(.55+.45*z)*3.2;
        a=(rim*1.2+.16*noise(p+s)+.5*pow(noise(p*1.4-s),6.)+.1)*step(r,1.);
    }
    else if (kind.x==10.) {
        vec2 b=abs(q);
        a=(1.-smoothstep(.2,.27,min(b.x,b.y)))*(1.-smoothstep(.72,.8,max(b.x,b.y)))+.25*exp(-r*r*5.);
    }
    else if (kind.x==11.) a=ring((r-.82)*13.)+.12*(1.-smoothstep(.5,1.,r));
    else {
        // A net: eight spokes and rings that sag between them.
        float turn=atan(q.y,q.x)*1.27323954, spoke=abs(fract(turn)-.5), sag=r*(1.+.18*(.25-spoke*spoke));
        a=(1.-smoothstep(.0,.06,(.5-spoke)*r))+(1.-smoothstep(.02,.1,abs(fract(sag*4.2)-.5)))*.85;
        a*=step(r,.98);
    }
    // Fade every shape out before the edge of its square.
    a=clamp(a,0.,1.)*(1.-smoothstep(kind.x>6.5 ? .97 : .7,1.,r))*smoothstep(ground,ground+.35,q.y)*col.a;
    if (a<=.001) return;
    a*=clear();
    // Overlapping fire hides some of what is behind it. Purely added light
    // would pile up to flat white.
    result=vec4(rgb*a,kind.z<.5 ? a : kind.x==1. ? a*.85 : a*.4);
}`;

const beamVertex = `#version 300 es
${project}
layout(location=0) in vec2 corner;
layout(location=1) in vec4 from;
layout(location=2) in vec4 to;
layout(location=3) in vec4 tint;
out vec2 q;
out vec4 col;
flat out float style;
void main() {
    vec4 a=project(from.xyz), b=project(to.xyz);
    ahead(a,b);
    vec2 d=(b.xy/b.w-a.xy/a.w)*viewport, perp=normalize(vec2(-d.y,d.x)+1e-6);
    float zoom=scale.x*viewport.x*.5;
    vec4 p=mix(a,b,corner.x);
    p.xy+=perp*corner.y*max(1.2*p.w,from.w*zoom*1.41421356*2.)/viewport;
    p=pulled(p,1.);
    q=corner;
    col=tint;
    style=to.w;
    gl_Position=p;
}`;

const beamFragment = `#version 300 es
precision highp float;
in vec2 q;
in vec4 col;
flat in float style;
out vec4 result;
void main() {
    float a=exp(-q.y*q.y*3.)*col.a;
    vec3 rgb=mix(col.rgb,vec3(1.),exp(-q.y*q.y*18.));
    if (style==0.) {
        // Sparks and tracers run to a point behind a rounded head.
        float y=abs(q.y)/max(.1,1.-q.x*.85);
        a=exp(-y*y*3.)*(1.-q.x)*smoothstep(-.02,.1,q.x)*(1.-smoothstep(.8,1.,abs(q.y)))*col.a;
        rgb=mix(col.rgb,vec3(1.),exp(-y*y*18.));
    }
    if (style>2.5) {
        // Bolts: a narrow hot core in a wide sheath that narrows and reddens
        // toward the tail. Heavy bolts carry beads of light along it.
        float y=abs(q.y)/max(.05,1.-q.x), bead=style>3.5 ? .55+.45*cos(q.x*44.) : 1.;
        float core=exp(-y*y*26.), sheath=exp(-y*y*4.)*.55;
        a=(core+sheath*bead)*(1.-q.x)*(1.-smoothstep(.75,1.,abs(q.y)))*col.a;
        rgb=mix(mix(col.rgb,vec3(1.,.3,.08),style>3.5 ? 0. : q.x*.8),vec3(1.),core*(1.-q.x));
    }
    result=vec4(rgb*a,0.);
}`;

const cube = [];
for (const [axis, sign] of [[0,1],[0,-1],[1,1],[1,-1],[2,1],[2,-1]]) {
    const u = (axis+1)%3, v = (axis+2)%3;
    for (const [s, t] of [[-1,-1],[1,-1],[1,1],[-1,-1],[1,1],[-1,1]]) {
        const p = [0,0,0], n = [0,0,0];
        p[axis] = sign; p[u] = s*sign; p[v] = t; n[axis] = sign;
        cube.push(...p, ...n);
    }
}

const unit = a => { const l = Math.hypot(...a) || 1; return a.map(v => v/l); };
const cross = (a, b) => [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]];
// Physical axes to world axes: one world z unit stands RISE times taller.
const toWorld = v => [v[0], v[1], v[2]/RISE];

function euler([a, b, c]) {
    const [ca, sa, cb, sb, cc, sc] = [Math.cos(a), Math.sin(a), Math.cos(b), Math.sin(b), Math.cos(c), Math.sin(c)];
    return [[cb*cc, cb*sc, -sb], [sa*sb*cc-ca*sc, sa*sb*sc+ca*cc, sa*cb], [ca*sb*cc+sa*sc, ca*sb*sc-sa*cc, ca*cb]];
}

// The roster supplies a planted pose in Ground coordinates. Keep one mesh
// per suit; only the feet and facing need to change during a firefight.
export function armourMesh(rig) {
    const vertices = [];
    rig.update({}, (a, b, c, rgb) => {
        const ab = b.map((v,i) => v-a[i]), ac = c.map((v,i) => v-a[i]);
        const normal = unit(cross(ab, ac));
        const color = [(rgb>>16)/255, ((rgb>>8)&255)/255, (rgb&255)/255];
        for (const p of [a,b,c]) vertices.push(...p, ...normal, ...color, 0);
    });
    rig.dispose();
    return vertices;
}

// Stand the boxes of a figure or weapon on three unit axes, in physical units.
export function build(out, parts, origin, ax, ay, az) {
    for (const [x, y, z, hx, hy, hz, color, glow = 0] of parts) {
        const c = [0,1,2].map(i => origin[i] + ax[i]*x + ay[i]*y + az[i]*z);
        out.push(...toWorld(c), ...toWorld(ax.map(v => v*hx)), ...toWorld(ay.map(v => v*hy)), ...toWorld(az.map(v => v*hz)), ...color, glow);
    }
}

// The native viewer's figures, for check_ground_fx.mjs. The page never draws them.
function soldiers(frame, out, suits) {
    for (const [i,u] of frame.units.entries()) {
        if (!u.visible) continue;
        const yaw = Math.atan2(u.aim[1]-u.at[1], u.aim[0]-u.at[0]);
        const fx = [Math.cos(yaw), Math.sin(yaw), 0], fy = [-Math.sin(yaw), Math.cos(yaw), 0];
        const feet = [u.at[0], u.at[1], u.at[2]-9];
        const place = (parts, origin, pitch = 0) => {
            const cp = Math.cos(pitch), sp = Math.sin(pitch);
            build(out, parts, origin, [fx[0]*cp, fx[1]*cp, sp], fy, [-fx[0]*sp, -fx[1]*sp, cp]);
        };
        const base = [feet[0], feet[1], feet[2]*RISE];
        if (suits.length) suits[i % suits.length].push(...feet, ...fx, ...fy, 0,0,1);
        else place(figure(u.suit), base);
        const rise = (u.aim[2]-u.at[2])*RISE, run = Math.hypot(u.aim[0]-u.at[0], u.aim[1]-u.at[1]);
        const grip = [base[0]+fx[0]*(3.5-1.6*u.recoil)+fy[0]*1.2, base[1]+fx[1]*(3.5-1.6*u.recoil)+fy[1]*1.2, base[2]+14.5];
        place(arms[u.weapon] || arms.m4000, grip, Math.atan2(rise, run));
    }
}

export function effects(gl) {
    function link(vs, fs, names) {
        const program = gl.createProgram();
        for (const [type, source] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) {
            const shader = gl.createShader(type);
            gl.shaderSource(shader, source);
            gl.compileShader(shader);
            if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(shader));
            gl.attachShader(program, shader);
            gl.deleteShader(shader);
        }
        gl.linkProgram(program);
        if (!gl.getProgramParameter(program, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(program));
        const u = {program};
        for (const name of ['angle','scale','pan','center','viewport','optics']) u[name] = gl.getUniformLocation(program, name);
        return u;
    }
    function layout(shape, vertex, instance) {
        const vao = gl.createVertexArray(), base = gl.createBuffer(), data = gl.createBuffer();
        gl.bindVertexArray(vao);
        function attributes(fields, divisor) {
            const stride = Object.values(fields).reduce((a,b) => a+b, 0);
            let offset = 0;
            for (const [i,n] of Object.entries(fields)) {
                gl.enableVertexAttribArray(i);
                gl.vertexAttribPointer(i, n, gl.FLOAT, false, stride*4, offset);
                gl.vertexAttribDivisor(i, divisor);
                offset += n*4;
            }
            return stride;
        }
        gl.bindBuffer(gl.ARRAY_BUFFER, base);
        gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(shape), gl.STATIC_DRAW);
        const count = shape.length / attributes(vertex, 0);
        gl.bindBuffer(gl.ARRAY_BUFFER, data);
        const size = attributes(instance, 1);
        gl.bindVertexArray(null);
        return {vao, data, size, count};
    }
    const quad = [-1,-1, 1,-1, -1,1, 1,1], strip = [0,-1, 1,-1, 0,1, 1,1];
    const transform = {2:3, 3:3, 4:3, 5:3};
    const passes = {
        box: {...link(boxVertex, boxFragment), ...layout(cube, {0:3,1:3}, {...transform,6:4})},
        sprite: {...link(spriteVertex, spriteFragment), ...layout(quad, {0:2}, {1:4,2:4,3:3,4:3,5:4,6:4})},
        piece: link(pieceVertex, pieceFragment),
        beam: {...link(beamVertex, beamFragment), ...layout(strip, {0:2}, {1:4,2:4,3:4})}
    };
    gl.useProgram(passes.sprite.program);
    gl.uniform1i(gl.getUniformLocation(passes.sprite.program, 'sceneDepth'), 4);
    const soot = Object.fromEntries(['fxLight','fxTint','fxLights','fxScorch','fxBurn','fxScorches'].map(name => [name, gl.getUniformLocation(passes.piece.program, name)]));
    // Shields and the lens of a cloak bend what is behind them, so they come last.
    const fields = createFields(gl, {project});
    // Broken pieces wait for their model. Until then the fight plays without them.
    let pieces = null;
    function setPieces({shapes, pictures}) {
        gl.useProgram(passes.piece.program);
        ['stuff','relief'].forEach((name, i) => gl.uniform1i(gl.getUniformLocation(passes.piece.program, name), PIECES+i));
        gl.uniform1i(gl.getUniformLocation(passes.piece.program, 'nearbyWalls'), LIGHT_WALLS);
        const textures = pictures.map(picture => {
            const texture = gl.createTexture();
            gl.activeTexture(gl.TEXTURE0+PIECES);
            gl.bindTexture(gl.TEXTURE_2D, texture);
            gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false);
            gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, picture);
            gl.generateMipmap(gl.TEXTURE_2D);
            gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
            return texture;
        });
        gl.activeTexture(gl.TEXTURE0);
        pieces = {textures, passes: new Map([...shapes].map(([name, shape]) => [name, {...passes.piece, ...layout(shape, {0:3,1:3,7:3}, {...transform,6:4,8:3})}]))};
    }
    // Armour shares the box shader, with paint at location 6 per vertex
    // rather than per instance. Reduced builds have no roster module.
    let armour = [];
    function setRoster(createCharacter) {
        armour = ['xcom2','xcom3','xcom4'].map(name => ({
            ...passes.box, ...layout(armourMesh(createCharacter(name)), {0:3,1:3,6:4}, transform)
        }));
    }
    const shapes = {glow: 0, fire: 1, smoke: 2, star: 3, orb: 4, ring: 5, spot: 6, scan: 7, cone: 8, dome: 9, plus: 10, halo: 11, web: 12, flame: 13};

    function run(pass, values, view, primitive) {
        if (!values.length) return;
        gl.useProgram(pass.program);
        gl.uniform4fv(pass.angle, view.angle);
        gl.uniform4fv(pass.optics, view.optics ?? [0,0,0,0]);
        gl.uniform2fv(pass.scale, view.scale);
        gl.uniform2fv(pass.pan, view.pan);
        gl.uniform3fv(pass.center, view.center);
        gl.uniform2fv(pass.viewport, view.viewport);
        gl.bindVertexArray(pass.vao);
        gl.bindBuffer(gl.ARRAY_BUFFER, pass.data);
        gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(values), gl.STREAM_DRAW);
        gl.drawArraysInstanced(primitive, 0, pass.count, values.length / pass.size);
        gl.bindVertexArray(null);
    }

    function opaque(frame, view) {
        const boxes = [];
        for (const b of frame.boxes) {
            let axes;
            if (b.euler) axes = euler(b.euler);
            else {
                const x = unit([b.dir[0], b.dir[1], b.dir[2]*RISE]);
                const y = unit(Math.abs(x[2]) > .95 ? [0,1,0] : cross([0,0,1], x));
                axes = [x, y, cross(x, y)];
            }
            boxes.push(...b.at, ...axes.flatMap((a, i) => toWorld(a.map(v => v*b.half[i]))), ...b.color, b.glow);
        }
        if (pieces && frame.pieces?.length) {
            const loose = new Map([...pieces.passes.keys()].map(name => [name, []]));
            for (const p of frame.pieces) loose.get(p.shape).push(...p.at, ...p.axes.flat(), ...p.paint, p.glow, p.shade, p.through ? -1 : p.sooty ? 1 : 0, p.shine);
            pieces.textures.forEach((texture, i) => {
                gl.activeTexture(gl.TEXTURE0+PIECES+i);
                gl.bindTexture(gl.TEXTURE_2D, texture);
            });
            gl.activeTexture(gl.TEXTURE0);
            gl.useProgram(passes.piece.program);
            scene(soot, {scorch: frame.scorch});
            for (const [name, pass] of pieces.passes) run(pass, loose.get(name), view, gl.TRIANGLES);
        }
        const suits = armour.map(() => []);
        // Rounds and grenades are boxes only for check_ground_fx.mjs, like the
        // figures. The page draws library models or nothing.
        for (const item of frame.items ?? []) if (view.units===undefined) {
            const x = unit([item.dir[0], item.dir[1], item.dir[2]*RISE]), y = unit(cross([0,0,1], x));
            build(boxes, [[0,0,0, item.roll ? 1.8 : 4,1.4,1.4, [.5,.5,.42]]], [item.at[0], item.at[1], item.at[2]*RISE], x, y, cross(x, y));
        }
        if (view.units) view.units.fight(frame, view, boxes);
        else if (view.units!==false) soldiers(frame, boxes, suits);
        armour.forEach((pass,i) => run(pass, suits[i], view, gl.TRIANGLES));
        run(passes.box, boxes, view, gl.TRIANGLES);
    }

    // The sides of a room that face the camera. Open sides hide nothing, nor does
    // a wall that the effect has gone round. The tracer draws glows nearer the
    // camera, and keeps their true place in `from`.
    const near = ({angle}, {room, at, from = at} = {}) => {
        const high = [angle[0]>0, angle[1]>0, true], limit = (v, up) => Number.isFinite(v) ? v : up ? 1e6 : -1e6;
        const gone = (i, up) => room && (from[i]-room[i][+up])*(up ? 1 : -1) > 2;
        const runs = i => (room?.[i][2+high[i]] ?? [[-Infinity,Infinity],[-Infinity,Infinity]]).map(([a, b]) => [limit(a, false), limit(b, true)]);
        // Walls run along one level axis, a ceiling along both.
        return [...high.map((up, i) => gone(i, up) ? limit(Infinity, up) : limit(room?.[i][+up] ?? Infinity, up)), ...runs(0)[0], ...runs(1)[1], ...runs(2).flat()];
    };

    // Soften the floor under the feet of the new models.
    function shadows(view) {
        gl.depthMask(false);
        gl.enable(gl.BLEND);
        gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
        run(passes.sprite, view.spots.flatMap(([x, y, z, r, k = 1]) => [x,y,z+.2,r, 0,0,0,.6*k, 6,0,0, ...near(view)]), view, gl.TRIANGLE_STRIP);
        gl.disable(gl.BLEND);
        gl.depthMask(true);
    }

    function translucent(frame, view) {
        const sprites = [], coverage = new Map();
        for (const s of [...frame.sprites].sort((a, b) => a.add - b.add)) {
            let alpha = s.alpha;
            if (s.burnCell) {
                // Crossfade overlapping burns as the earlier layer dies. Leave
                // the sampled timeline and its lights intact for every view.
                const key = `${s.shape}:${s.burnCell}`;
                const free = coverage.get(key) ?? 1;
                if (free <= 0) continue;
                coverage.set(key, free-s.cover);
                alpha *= free;
            }
            // A glow the tracer moved nearer goes in at its true place, marked
            // for the shader to pull instead. Flat shapes stay as they came.
            const shape = shapes[s.shape], pulled = s.from && (shape < 5 || shape > 8);
            sprites.push(...(pulled ? s.from : s.at), s.size, ...s.color, alpha, shape, s.seed % 97, pulled ? 2 : s.add ? 1 : s.inside ? -1 : 0, ...near(view, s));
        }
        const beams = [];
        for (const b of frame.beams) beams.push(...b.from, b.width, ...b.to, b.style, ...b.color, b.alpha);
        gl.depthMask(false);
        gl.enable(gl.BLEND);
        gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
        run(passes.sprite, sprites, view, gl.TRIANGLE_STRIP);
        run(passes.beam, beams, view, gl.TRIANGLE_STRIP);
        gl.disable(gl.BLEND);
        gl.depthMask(true);
        if (!frame.fields?.length) return;
        const [cos, sin, tilt, rise] = view.angle;
        fields.trace(view.mirror ?? null);
        fields.draw(frame.fields, {angle:view.angle, scale:view.scale, pan:view.pan, center:view.center, squash:[1,1,RISE], optics:view.optics ?? [0,0,0,0], ortho:!view.eye, eye:view.eye ?? [cos*rise,sin*rise,tilt]});
    }

    // Upload lights and scorch marks to the scene program before it draws.
    function scene(u, frame) {
        const lights = frame?.lights ?? [], marks = (frame?.scorch ?? []).slice(-SCORCH);
        const L = new Float32Array(LIGHTS*4), T = new Float32Array(LIGHTS*3);
        lights.slice(0, LIGHTS).forEach((l, i) => { L.set([...l.at, l.power], i*4); T.set(l.color, i*3); });
        const S = new Float32Array(SCORCH*4), B = new Float32Array(SCORCH*2);
        marks.forEach((s, i) => { S.set([...s.at, s.radius], i*4); B.set([s.power, s.heat], i*2); });
        gl.uniform4fv(u.fxLight, L);
        gl.uniform3fv(u.fxTint, T);
        gl.uniform1i(u.fxLights, Math.min(LIGHTS, lights.length));
        gl.uniform4fv(u.fxScorch, S);
        gl.uniform2fv(u.fxBurn, B);
        gl.uniform1i(u.fxScorches, marks.length);
    }
    return {opaque, shadows, translucent, scene, setRoster, setPieces, setShell: fields.shape};
}

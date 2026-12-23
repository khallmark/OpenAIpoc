// One frame per view. Positions and shadow projection use map units, Z up.
// Distances, normals and the direction toward the sun use equal axes.
const limit = 8;
function direction([x,y,z], rise) {
    const length = Math.hypot(x,y,z*rise);
    return [x/length,y/length,z*rise/length];
}

export function cityLight(hour, wet, lights = []) {
    const rise = Math.sqrt(2/3);
    const t = hour === null ? 0 : hour > 19 ? 1-(hour-19)*.43 : Math.max(-1,Math.min(1,(hour-12)/5));
    const night = hour === null ? 0 : Math.min(1,Math.max(0,(hour-17)/2));
    const toSun = hour === null ? [-1,.5,1] : [2.1*t,.37-.9*t*t,1];
    const mix = (a,b,k) => a.map((v,i) => v+(b[i]-v)*k);
    const ambient = mix([.57,.63,.73],[.36,.41,.59],t*t);
    const key = mix([.54,.45,.32],[1.18,.62,.23],t*t);
    const sky = mix(ambient,[.16,.225,.39],night);
    const sunColor = mix(key,[.16,.21,.32],night).map(c => c*(wet && hour !== null ? .82 : 1));
    return {rise, lights, night, wet, toSun, sun:direction(toSun,rise), direction:hour === null ? null : t,
        sunColor, sky, ground:sky.map(c => c*.38)};
}

// Ground's palette-space lighting is relative to a sheltered room. The model
// shader applies exposure and shadow visibility at the actual fragment.
export function groundLight(rig, rise, lights, wet = false) {
    const toSun = [-.72,.46,1];
    const sky = rig.room.map(c => (c+.05)**2.2);
    const ground = rig.room.map(c => Math.max(0,c-.05)**2.2);
    const sunColor = rig.key.map((c,i) => (rig.room[i]+c+.05)**2.2-sky[i]);
    return {rise, lights, wet, night:rig.night ?? 0, toSun, sun:direction(toSun,rise), sunColor, sky, ground};
}

export const nearbyGLSL = `
#define NEARBY_LIGHT
#ifdef NEARBY_BLOCKS
#define NEARBY_WALLS
#endif
uniform int nearbyCount;
uniform float nearbyRise;
uniform vec4 nearbySource[${limit}], nearbyColor[${limit}];
// From each source to the end of its trail; zero for a point.
uniform vec3 nearbyTail[${limit}];
#ifdef NEARBY_BLOCKS
// The city has buildings instead of tiles, and its shader defines this.
float nearbyPath(vec3 from, vec3 to);
#elif defined(NEARBY_WALLS)
// One texel per tile: floor, wall on the low X edge, wall on the low Y edge,
// and the height of the object standing in it. See lightWalls in the renderer.
uniform highp sampler3D nearbyWalls;
float nearbyPath(vec3 from, vec3 to) {
    vec3 a=from/vec3(24.,24.,20.), d=to/vec3(24.,24.,20.)-a;
    d+=vec3(equal(d,vec3(0.)))*1e-6;
    ivec3 cell=ivec3(floor(a)), way=ivec3(sign(d)), last=ivec3(floor(a+d)), size=textureSize(nearbyWalls,0);
    vec3 each=1./abs(d), next=(vec3(cell)+step(0.,d)-a)/d;
    float open=1.;
    for (int i=0;i<20;i++) {
        int axis=next.x<next.y ? (next.x<next.z ? 0 : 2) : (next.y<next.z ? 1 : 2);
        if (next[axis]>=1.) break;
        ivec3 edge=cell;
        cell[axis]+=way[axis];
        if (way[axis]>0) edge=cell;
        next[axis]+=each[axis];
        if (all(greaterThanEqual(edge,ivec3(0))) && all(lessThan(edge,size)))
            open*=1.-texelFetch(nearbyWalls,edge,0)[axis==2 ? 0 : axis+1];
        if (open<.02) return 0.;
        if (cell==last || any(lessThan(cell,ivec3(0))) || any(greaterThanEqual(cell,size))) continue;
        // An object shades what lies behind it, softly: only its height is known.
        vec2 q=a.xy-vec2(cell.xy)-.5;
        float k=clamp(-dot(q,d.xy)/dot(d.xy,d.xy),0.,1.), tall=texelFetch(nearbyWalls,cell,0).a;
        open*=1.-.7*smoothstep(.42,.22,length(q+d.xy*k))*step(a.z+d.z*k-float(cell.z),tall);
    }
    return open;
}
#endif
vec3 nearbyLight(vec3 world, vec3 normal) {
    vec3 rgb=vec3(0.);
    for(int i=0;i<${limit};i++) {
        if(i>=nearbyCount) break;
        vec3 rise=vec3(1.,1.,nearbyRise), trail=nearbyTail[i]*rise;
        float along=clamp(dot((world-nearbySource[i].xyz)*rise,trail)/max(dot(trail,trail),.001),0.,1.);
        vec3 source=nearbySource[i].xyz+nearbyTail[i]*along;
        vec3 delta=(source-world)*rise;
        float d=length(delta), fall=max(0.,1.-d/nearbySource[i].w);
        float facing=max(0.,dot(normal,delta/max(d,.001)));
        float power=nearbyColor[i].w*fall*fall*(.3+.7*facing)*(1.-.6*along);
#ifdef NEARBY_WALLS
        if (power<.008) continue;
        power*=nearbyPath(world+normal*vec3(3.,3.,2.),source);
#endif
        rgb+=nearbyColor[i].rgb*power;
    }
    // Compress the brightest light, keeping its hue and the paint under it.
    return rgb/(1.+.6*max(rgb.r,max(rgb.g,rgb.b)));
}
// How closely a direction from the pane meets a light or its trail.
float nearbyGlint(vec3 way, vec3 source, vec3 trail) {
    vec3 a=source-way*dot(source,way), b=trail-way*dot(trail,way);
    float k=clamp(-dot(a,b)/max(dot(b,b),.001),0.,1.);
    return pow(clamp(dot(way,normalize(source+trail*k+way*.001)),0.,1.),16.)*(1.-.6*k);
}
// Glass adds a highlight that moves with the light. The normal and the
// direction to the eye use equal axes.
vec3 glassLight(vec3 world, vec3 normal, vec3 eye) {
    vec3 rgb=vec3(0.), ray=reflect(-eye,normal), rise=vec3(1.,1.,nearbyRise);
    for(int i=0;i<${limit};i++) {
        if(i>=nearbyCount) break;
        vec3 trail=nearbyTail[i]*rise, head=(nearbySource[i].xyz-world)*rise;
        float along=clamp(-dot(head,trail)/max(dot(trail,trail),.001),0.,1.);
        vec3 delta=head+trail*along;
        float d=length(delta), fall=max(0.,1.-d/nearbySource[i].w);
        if (fall<=0.) continue;
        vec3 light=delta/max(d,.001);
        // A light behind the pane shines through along the line of sight. On
        // the viewer's side it follows the mirror direction instead.
        float glint=max(nearbyGlint(ray,head,trail),nearbyGlint(-eye,head,trail));
        // A mirrored light keeps its size as it recedes, so it fades more
        // slowly than the light it casts.
        float power=nearbyColor[i].w*fall*(fall*(.12+.32*abs(dot(normal,light)))*(1.-.6*along)+3.2*glint);
#ifdef NEARBY_WALLS
        if (power<.008) continue;
        // Start on the light's side, or the pane would shade its own highlight.
        vec3 side=normal*(dot(normal,delta)<0. ? -1. : 1.);
        power*=nearbyPath(world+side*vec3(3.,3.,2.),nearbySource[i].xyz+nearbyTail[i]*along);
#endif
        rgb+=nearbyColor[i].rgb*power;
    }
    // A blast keeps its color, and the scene behind the glass still shows.
    return rgb/(1.+max(rgb.r,max(rgb.g,rgb.b)));
}`;

const programs = new WeakMap();
export function bindNearby(gl, program, frame) {
    let u = programs.get(program);
    if (!u) {
        const at = name => gl.getUniformLocation(program, name);
        u = {count:at('nearbyCount'), rise:at('nearbyRise'), sources:at('nearbySource[0]'), colors:at('nearbyColor[0]'), tails:at('nearbyTail[0]'),
            position:new Float32Array(limit*4), tint:new Float32Array(limit*4), tail:new Float32Array(limit*3)};
        programs.set(program, u);
    }
    const count = Math.min(limit, frame?.lights?.length ?? 0);
    gl.uniform1i(u.count, count);
    if (!count) return;
    for (let i=0; i<count; i++) {
        const {position, radius, color, intensity, tail = [0,0,0]} = frame.lights[i];
        u.position.set(position,4*i);
        u.position[4*i+3] = radius;
        u.tint.set(color,4*i);
        u.tint[4*i+3] = intensity;
        u.tail.set(tail,3*i);
    }
    gl.uniform1f(u.rise,frame.rise);
    gl.uniform4fv(u.sources,u.position);
    gl.uniform4fv(u.colors,u.tint);
    gl.uniform3fv(u.tails,u.tail);
}

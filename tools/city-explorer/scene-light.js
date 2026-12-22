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
uniform int nearbyCount;
uniform float nearbyRise;
uniform vec4 nearbySource[${limit}], nearbyColor[${limit}];
vec3 nearbyLight(vec3 world, vec3 normal) {
    vec3 rgb=vec3(0.);
    for(int i=0;i<${limit};i++) {
        if(i>=nearbyCount) break;
        vec3 delta=(nearbySource[i].xyz-world)*vec3(1.,1.,nearbyRise);
        float d=length(delta), fall=max(0.,1.-d/nearbySource[i].w);
        float facing=max(0.,dot(normal,delta/max(d,.001)));
        rgb+=nearbyColor[i].rgb*nearbyColor[i].w*fall*fall*(.3+.7*facing);
    }
    return rgb;
}
// Glass adds a highlight that moves with the light. The normal and the
// direction to the eye use equal axes.
vec3 glassLight(vec3 world, vec3 normal, vec3 eye) {
    vec3 rgb=vec3(0.), ray=reflect(-eye,normal);
    for(int i=0;i<${limit};i++) {
        if(i>=nearbyCount) break;
        vec3 delta=(nearbySource[i].xyz-world)*vec3(1.,1.,nearbyRise);
        float d=length(delta), fall=max(0.,1.-d/nearbySource[i].w);
        vec3 light=delta/max(d,.001);
        // A light behind the pane shines through along the line of sight. On
        // the viewer's side it follows the mirror direction instead.
        float glint=pow(clamp(max(dot(ray,light),dot(-eye,light)),0.,1.),16.);
        // A mirrored light keeps its size as it recedes, so it fades more
        // slowly than the light it casts.
        rgb+=nearbyColor[i].rgb*nearbyColor[i].w*fall*(fall*(.12+.32*abs(dot(normal,light)))+3.2*glint);
    }
    // A blast keeps its color, and the scene behind the glass still shows.
    return rgb/(1.+max(rgb.r,max(rgb.g,rgb.b)));
}`;

const programs = new WeakMap();
export function bindNearby(gl, program, frame) {
    let u = programs.get(program);
    if (!u) {
        const at = name => gl.getUniformLocation(program, name);
        u = {count:at('nearbyCount'), rise:at('nearbyRise'), sources:at('nearbySource[0]'), colors:at('nearbyColor[0]'),
            position:new Float32Array(limit*4), tint:new Float32Array(limit*4)};
        programs.set(program, u);
    }
    const count = Math.min(limit, frame?.lights?.length ?? 0);
    gl.uniform1i(u.count, count);
    if (!count) return;
    for (let i=0; i<count; i++) {
        const {position, radius, color, intensity} = frame.lights[i];
        u.position.set(position,4*i);
        u.position[4*i+3] = radius;
        u.tint.set(color,4*i);
        u.tint[4*i+3] = intensity;
    }
    gl.uniform1f(u.rise,frame.rise);
    gl.uniform4fv(u.sources,u.position);
    gl.uniform4fv(u.colors,u.tint);
}

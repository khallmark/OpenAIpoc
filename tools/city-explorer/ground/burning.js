// One draft moves the whole bed and its light. Individual tongues follow at
// their own speed. Evaluate from time, never the number of frames drawn.
export function draft(t, seed) {
    return .92 + .16*Math.sin(t*(2.7+seed)+seed*39) + .12*Math.sin(t*(6.3+seed*3)+seed*71)
        + .07*Math.sin(t*13.7+seed*113);
}

// The fractional part of a ground sprite's seed carries the distance risen.
// Wrap the noise lattice itself so crossing the clock boundary is continuous.
export const flameGLSL = `
float fireHash(vec2 p) {
    vec3 v=fract(vec3(p.x,mod(p.y,256.),p.x)*vec3(.1031,.103,.0973));
    v+=dot(v,v.yzx+33.33);
    return fract((v.x+v.y)*v.z);
}
float billow(vec2 p) {
    vec2 i=floor(p), f=fract(p);
    f=f*f*(3.-2.*f);
    return mix(mix(fireHash(i),fireHash(i+vec2(1,0)),f.x),
               mix(fireHash(i+vec2(0,1)),fireHash(i+1.),f.x),f.y)-.5;
}
vec4 burningGas(vec2 q,float seed,float rise) {
    float y=q.y*.5+.5;
    vec2 flow=vec2(seed*5.7,y*3.6-rise);
    float curl=billow(flow+vec2(q.x,0.));
    float x=q.x+curl*(.23+y*.93);
    vec2 p=flow+vec2(x*3.2,curl*.7);
    float eddy=billow(p), fringe=billow(p*2.+eddy*1.8);
    float field=.78-y-abs(x)*.96+(.55*eddy+.28*fringe+.12*billow(p*4.+fringe))*(.55+y);
    float edge=smoothstep(0.,.16,y)*(1.-smoothstep(.78,1.,max(abs(q.x),y)));
    float a=(smoothstep(-.16,.14,field)*.32+smoothstep(-.03,.065,field)*.68)*edge;
    vec3 rgb=mix(vec3(.88,.105,.015),vec3(1.,.52,.055),smoothstep(-.08,.22,field));
    return vec4(mix(rgb,vec3(1.,.97,.68),smoothstep(.19,.62,field)),a);
}`;

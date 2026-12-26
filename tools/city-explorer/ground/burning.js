// One draft moves the whole bed and its light. Individual tongues follow at
// their own speed. Evaluate from time, never the number of frames drawn.
export function draft(t, seed) {
    return 1 + .16*Math.sin(t*(3.7+seed)+seed*39) + .1*Math.sin(t*(8.3+seed*3)+seed*71)
        + .045*Math.sin(t*18.7+seed*113);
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
    // Bend the column, then split it into narrow ribbons. Faster eddies
    // overtake the tips, pinching off little islands of incandescent gas.
    vec2 flow=vec2(seed*5.7,y*4.6-rise);
    float curl=billow(flow+vec2(q.x*1.4,0.));
    float x=q.x+curl*(.18+y*.73);
    // Outside even a fully stretched ribbon, spare the two finer samples.
    float cone=.73-y-abs(x)*1.18+.64*curl*y;
    if (cone+.5*(.52+y)<-.35) return vec4(0.);
    float eddy=billow(vec2(flow.x+x*6.4,y*3.3-rise+curl*1.3));
    float fringe=billow(flow*2.+vec2(x*17.+eddy*1.6,curl+eddy));
    float field=cone+(.66*eddy+.31*fringe)*(.52+y);
    // Round off the foot so a flame dissolves into the bed, not a flat line.
    float foot=y-.25*x*x+.035*eddy;
    float edge=smoothstep(.0,.23,foot)*(1.-smoothstep(.78,1.,max(abs(q.x),y)));
    float a=.32*smoothstep(-.35,.12,field)+.68*smoothstep(-.05,.10,field);
    vec3 rgb=mix(vec3(1.,.075,.012),vec3(1.,.55,.03),smoothstep(-.07,.23,field));
    return vec4(mix(rgb,vec3(1.,1.,.92),smoothstep(.22,.49,field)),a*edge);
}`;

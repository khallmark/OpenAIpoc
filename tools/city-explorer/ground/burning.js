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
    // The broad current bends the tongue; finer cells race up through it.
    float curl=billow(flow+vec2(q.x*.8,0.));
    float x=q.x+curl*(.16+y*.82);
    vec2 p=flow+vec2(x*3.4,curl*.65);
    float eddy=billow(p);
    float fine=billow(p*2.1+vec2(eddy*1.7,-rise*.32));
    float body=.79-y*.98-abs(x)*(.78+y*.62)+(.52*eddy+.28*fine)*(.45+y*.75);
    // Squaring coverage makes the combustion rim translucent, not a dark decal.
    float edge=smoothstep(-.02,.12,y)*(1.-smoothstep(.88,1.,abs(q.x)));
    float a=smoothstep(-.09,.13,body);
    a*=a*(.68+.32*smoothstep(.03,.36,body))*edge;
    float heat=body+.08-y*.3+fine*.08;
    vec3 rgb=mix(vec3(1.,.16,.01),vec3(1.,.43,.025),smoothstep(-.1,.2,heat));
    rgb=mix(rgb,vec3(1.,.72,.14),smoothstep(.18,.46,heat));
    float core=smoothstep(.42,.72,heat)*(1.-smoothstep(.22,.68,y))*smoothstep(-.08,.28,fine);
    rgb=mix(rgb,vec3(1.2,1.15,.92),core);
    // A tongue pinches off, climbs into the clear space above the bed and cools.
    float cycle=fract(rise*.17+seed*.618), life=4.*cycle*(1.-cycle);
    life*=life;
    float ly=.58+cycle*.43;
    float lx=(fract(seed*.618)-.5)*(.32+cycle*.36)+curl*.12+(cycle-.5)*.18;
    vec2 d=vec2((q.x-lx)*4.8,(y-ly)*6.5);
    float tear=(1.-smoothstep(.15,1.,dot(d,d)))*life*smoothstep(.45,.7,y);
    float ta=tear*.52*(1.-smoothstep(.94,1.,abs(q.x)));
    vec3 tc=mix(vec3(1.,.18,.01),vec3(1.,.72,.12),tear*(1.-cycle));
    rgb=mix(rgb,tc,clamp(tear*1.4,0.,1.));
    return vec4(rgb,clamp(max(a,ta),0.,1.));
}`;

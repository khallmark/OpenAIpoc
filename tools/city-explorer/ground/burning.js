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
// Colour by temperature: dull red, orange, yellow, then almost white.
vec3 incandescence(float t) {
    return vec3(min(1.,.3+1.9*t),smoothstep(.08,.98,t),.86*smoothstep(.55,1.08,t));
}
// The rising field wraps at 256 cells, so every layer climbs a whole multiple of
// it and each sway turns a whole number of times: 41 and 67.
vec4 burningGas(vec2 q,float seed,float rise) {
    float y=q.y*.5+.5;
    float curl=.24*sin(y*3.9-rise*1.0062914+seed*2.4)+.15*sin(y*7.3-rise*1.6444275+seed*4.1+q.x*1.7);
    float x=q.x+curl*(.12+y*1.15);
    // Even at its strongest the noise cannot fill the far corners.
    if (.8-y-abs(x)*1.05+.44*(.5+1.05*y)<-.08) return vec4(0.);
    vec2 p=vec2(x*2.7+seed*3.1,y*3.4-rise*2.+curl);
    float eddy=billow(p), fringe=billow(vec2(p.x*2.1+eddy,p.y*2.+eddy*1.6-rise));
    // Noise outgrows the body with height, so tips tear off and burn away.
    float field=.8-y-abs(x)*1.05+(.62*eddy+.26*fringe)*(.5+1.05*y);
    float edge=smoothstep(0.,.2,y)*(1.-smoothstep(.76,1.,max(abs(q.x),y)));
    float heat=clamp(.3+field*1.15-y*.16+fringe*.14,0.,1.);
    return vec4(incandescence(heat),smoothstep(-.06,.24,field)*(1.-.45*y)*edge);
}
// Smoke over a fire. Its undersides take the glow and its crowns stay dark:
// the slope of the noise serves as the normal of each billow.
vec4 fireSmoke(vec2 q,float seed,float heat,vec3 grey) {
    float r=dot(q,q);
    if (r>=1.) return vec4(0.);
    vec2 p=q*2.4+vec2(seed*7.3,seed*3.7), i=floor(p), f=p-i, u=f*f*(3.-2.*f);
    float a=fireHash(i), b=fireHash(i+vec2(1,0)), c=fireHash(i+vec2(0,1)), d=fireHash(i+1.);
    float body=mix(mix(a,b,u.x),mix(c,d,u.x),u.y)-.5;
    float slope=6.*f.y*(1.-f.y)*mix(c-a,d-b,u.x);
    float curl=billow(p*2.3+body*1.5);
    float thick=smoothstep(1.,.12,sqrt(r)+.62*body+.3*curl);
    float lit=clamp(.45-.42*slope+.6*curl-.45*q.y,0.,1.);
    return vec4(grey*(.85+.8*curl-.4*body)+vec3(1.,.33,.06)*heat*lit*lit*(1.4-.5*thick),thick);
}
// Lumps of coal under a crust of ash. A draught wanders over the bed, and
// what it passes over glows up and dulls again.
vec4 coalBed(vec2 p,float heat,float clock) {
    float wind=billow(p*.23+vec2(clock*.6,clock*.35));
    vec2 cell=floor(p-.5);
    float near=9., next=9., lump=0.;
    for (int i=0;i<4;i++) {
        vec2 c=cell+vec2(i&1,i>>1);
        float h=fireHash(c), d=length(p-c-.5-(vec2(h,fract(h*61.))-.5)*.7);
        if (d<near) { next=near; near=d; lump=fract(h*23.); } else next=min(next,d);
    }
    float breath=heat*(.62+.95*wind+.2*sin(clock*(1.1+1.9*lump)+lump*40.)+.35*(lump-.5));
    float gap=next-near;
    // Whole lumps glow through, hottest between them. Ash dulls the crowns.
    float t=breath*(.3+.4*lump+.34*exp(-gap*3.5))-.16*smoothstep(.3,.8,gap);
    vec3 ash=vec3(.1,.088,.082)*(.5+.9*lump)*(.45+.75*smoothstep(0.,.4,gap));
    return vec4(ash+incandescence(clamp(t*.92,0.,1.))*smoothstep(.12,.72,t),.85);
}`;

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
// One tongue on a square, rooted at its lower edge. Its colour is the light it
// gives, white-hot low in the middle and deep red where it cools. Green climbs
// with the heat, so a caller can take it for how much the gas hides.
vec4 burningGas(vec2 q,float seed,float rise) {
    float y=q.y*.5+.5, wide=abs(q.x);
    // Most of the square stays empty. Leave before the first noise there.
    if (wide>.36+1.1*y || wide>1.02-.5*y*y) return vec4(0.);
    // A slow wave climbs the tongue and swings its tip further than its foot.
    float sway=billow(vec2(seed*5.7,y*2.3-rise));
    float x=q.x+sway*(.12+1.05*y);
    float core=.8-y*.98-abs(x)*(1.02+.5*y);
    // Noise reaches higher than the body, and breaks its crown into loose licks.
    float reach=.3+1.25*y;
    if (core+.62*reach<0.) return vec4(0.);
    vec2 p=vec2(x*2.5+seed*3.1,y*2.5-rise);
    float eddy=billow(p), gas=core+.8*eddy*reach;
    if (gas+.32*reach<0.) return vec4(0.);
    float lick=billow(vec2(p.x*2.1+eddy*1.7,p.y*2.));
    gas+=.44*lick*reach;
    if (gas+.1*reach<0.) return vec4(0.);
    gas+=.2*billow(vec2(p.x*4.6+lick*1.5,p.y*4.))*reach;
    // The foot is round and thin, where the vapour has yet to catch.
    float a=smoothstep(0.,.2,gas)*smoothstep(0.,.24,y-.45*wide*wide)*smoothstep(1.,.8,max(wide,y));
    float heat=clamp(gas*1.55+.34*lick+.16-.62*y,0.,1.);
    return vec4(min(1.,.62+heat*1.5),.07+heat*(.55+.38*heat),heat*heat*heat*.82,a);
}`;

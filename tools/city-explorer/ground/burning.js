// One draft moves the whole bed and its light. Individual tongues follow at
// their own speed. Evaluate from time, never the number of frames drawn.
export function draft(t, seed) {
    return .92 + .16*Math.sin(t*(2.7+seed)+seed*39) + .12*Math.sin(t*(6.3+seed*3)+seed*71)
        + .07*Math.sin(t*13.7+seed*113);
}

// The fractional part of a ground sprite's seed carries the distance risen.
// Every lattice repeats after 64 cells, a divisor of the 256 the clock runs
// through, so crossing that boundary is continuous for any quarter of the rise.
//
// burningGas() returns the colour and how thick the gas is there. Draw it as
// light that hides only part of what is behind it: see kind 13 in effects.js.
export const flameGLSL = `
float billow(vec2 p) {
    vec2 i=floor(p), f=p-i;
    f*=f*(3.-2.*f);
    // All four corners at once.
    vec4 c=mod(vec4(i,i+1.),64.)+vec2(26.,161.).xyxy;
    c*=c;
    c=fract(c.xzxz*c.yyww*.00105117);
    c.xy=mix(c.xy,c.zw,f.y);
    return mix(c.x,c.y,f.x)-.5;
}
vec4 burningGas(vec2 q,float seed,float rise) {
    float y=q.y*.5+.5, wild=.2+1.15*y;
    // Most of the square is empty air. Leave before the costly noise.
    if (abs(q.x)>.62+.38*y) return vec4(0.);
    // Gas speeds up as it climbs, which draws its eddies out into tongues.
    float up=y*(3.7-1.35*y);
    float sway=billow(vec2(seed*5.7+q.x*.8,up*.75-rise*.5));
    float x=q.x+sway*1.15*y;
    // The foot is round and the body narrows as it climbs.
    float foot=max(0.,1.-y*5.5), core=.86-1.02*y-x*x*(1.9+2.6*y)-foot*foot*.62;
    if (core+.74*wild<0.) return vec4(0.);
    float eddy=billow(vec2(seed*3.1+x*(3.1+y),up*1.25-rise*1.25+sway));
    float lick=billow(vec2(seed*7.3+x*8.+eddy*2.6,up*1.9-rise*1.5));
    float gas=core+(eddy*.92+lick*.56)*wild;
    // Upright folds of the sheet burn brightest, with darker gas between them.
    float fold=.25-abs(lick+eddy*.35-.12)*1.5;
    float heat=gas*(1.2-.5*y)+fold*(.5-.2*y);
    float a=smoothstep(.02,.24,gas)*smoothstep(0.,.2,y-.18*q.x*q.x)*smoothstep(1.,.86,max(abs(q.x),y))*clamp(.5+heat,.35,1.);
    vec3 rgb=min(vec3(.66,.045,.008)+max(heat,0.)*vec3(1.7,1.12,.1),vec3(1.,.9,.3));
    return vec4(mix(rgb,vec3(1.,.96,.78),smoothstep(.55,1.05,heat)),a);
}`;

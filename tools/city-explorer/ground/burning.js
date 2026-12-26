// One draft moves the whole bed and its light. Individual tongues follow at
// their own speed. Evaluate from time, never the number of frames drawn.
export function draft(t, seed) {
    return .92 + .16*Math.sin(t*(2.7+seed)+seed*39) + .12*Math.sin(t*(6.3+seed*3)+seed*71)
        + .07*Math.sin(t*13.7+seed*113);
}

// The fractional part of a ground sprite's seed carries the distance risen.
// Wrap the noise lattice itself so crossing the clock boundary is continuous:
// `rise` may only be multiplied by whole numbers.
//
// The colour is what the gas gives off for each part of `a` it hides, so thin
// red edges shine well above 1 and add light instead of drawing an outline.
export const flameGLSL = `
float billow(vec2 p) {
    vec2 i=floor(p), f=p-i;
    f=f*f*(3.-2.*f);
    // The hashes of all four corners at once.
    vec4 x=i.x+vec4(0,1,0,1), a=fract(x*.1031), b=fract(mod(i.y+vec4(0,0,1,1),256.)*.103), c=fract(x*.0973);
    vec4 d=a*(b+33.33)+b*(c+33.33)+c*(a+33.33), h=fract((a+b+2.*d)*(c+d));
    vec2 k=mix(h.xy,h.zw,f.y);
    return mix(k.x,k.y,f.x)-.5;
}
vec4 burningGas(vec2 q,float seed,float rise) {
    float y=q.y*.5+.5, side=abs(q.x);
    // Outside the widest reach of a lick there is nothing to work out.
    if (side>1.05-.35*y) return vec4(0.);
    // Hot gas speeds up as it climbs, which draws its pattern out.
    float root=seed*5.7, up=y*(4.1-1.6*y);
    float sway=billow(vec2(root+3.+q.x*.8,up*.6-rise));
    float x=q.x+sway*y*(.4+.6*y);
    // Three scales. Each is folded by the one before and climbs faster.
    float big=billow(vec2(root+x*2.3,up-rise));
    float curl=billow(vec2(root+x*4.9+big*2.4,up*1.6-rise*2.));
    float fine=billow(vec2(root+x*10.+curl*3.,up*2.7-rise*4.));
    // How much burning gas the eye looks through. Turbulence bites deeper with
    // height, until the tips tear off and burn out on their own.
    float gas=.97-1.02*y-x*x*(1.05+1.5*y)+(1.6*big+.85*curl+.45*fine)*(.2+1.25*y);
    float room=smoothstep(0.,.14,y+.12*curl)*smoothstep(1.05-.35*y,.8-.35*y,side);
    // Lower the gas towards the top, so that a lick ends in a point there.
    gas=gas*room-1.1*smoothstep(.68,1.,y);
    if (gas<=0.) return vec4(0.);
    // Heat is lost on the way up and at the edge. Folded sheets burn hottest.
    float t=clamp(gas*(1.3-.68*y)+.17*(1.-abs(curl+.5*fine)*5.)*min(1.,gas*3.),.02,1.12), s=sqrt(t);
    // Cool gas glows but hides little. Tongues in a crowd therefore shine through
    // each other, and only the outline of the whole fire shows deep red.
    float glow=.9*smoothstep(0.,.62,gas), a=glow*(.42+.58*min(1.,t*1.25));
    // Black body: green and then blue join the red as the gas gets hotter.
    return vec4(vec3(1.32*s,1.02*t*s,.54*t*t*t*s)*(1.5-.55*glow)*glow/max(a,.001),a);
}`;

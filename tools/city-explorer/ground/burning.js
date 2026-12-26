// One draft moves the whole bed and its light. Individual tongues follow at
// their own speed. Evaluate from time, never the number of frames drawn.
export function draft(t, seed) {
    return .95 + .15*Math.sin(t*(2.7+seed)+seed*39) + .13*Math.sin(t*(6.3+seed*3)+seed*71)
        + .09*Math.sin(t*(15.1+seed*4)+seed*113) - .2*(.5+.5*Math.sin(t*(1.9+seed)+seed*57))**6;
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
// Fire in flat steps of colour, like drawn effects animation. Layer 0 is the red
// silhouette, layer 1 the orange body, layer 2 the yellow heart and its white core.
// Draw each layer for every fire before the next: then no outline crosses a
// neighbour, and any number of flames closes up into one body.
vec4 burningGas(vec2 q,float seed,float rise,float layer) {
    float y=q.y*.5+.5, soft=max(.02,2.6*fwidth(q.y));
    // Each step up in heat asks for a deeper place in the flame, and more so near the tip.
    float cut=layer<.5 ? 0. : layer<1.5 ? .075+.05*y : .24+.28*y+.55*smoothstep(.42,.72,y);
    // A teardrop with a round foot, that sways more the higher it gets.
    float x=q.x+billow(vec2(seed*5.7,y*1.6-rise))*y*1.25, loose=.08+.62*y, gap=loose*(.55+.75*y);
    float field=.74*smoothstep(-.02,.27,y)*pow(max(0.,1.-y),.75)-abs(x)-.6*smoothstep(.8,1.,abs(q.x))
        -1.6*max(0.,y-.6);
    // The noise crosses zero along lines. Stretched upright, they crease the flame
    // into tongues with sharp tips.
    field+=loose*(.4-2.3*abs(billow(vec2(x*2.7+seed*3.1,y*.9-rise))));
    if (field+.5*gap<cut) return vec4(0.);
    // Gaps climb faster than the flame, and pinch its tips off into loose licks.
    field+=gap*billow(vec2(x*2.8-seed*1.7,y*3.-rise*2.5));
    float a=smoothstep(cut,cut+soft,field);
    if (layer<.5) return vec4(.93,.13,.03,a*.86);
    if (layer<1.5) return vec4(1.,.44,.03,a);
    float white=.38+.5*y;
    return vec4(mix(vec3(1.,.79,.13),vec3(1.,.98,.8),smoothstep(white,white+soft,field)),a);
}
// Smoke in two tones: the tint on the side that faces the fire below, soot on
// top. It breaks up from its edge as the opacity falls.
vec4 fumes(vec2 q,float seed,vec3 tint,float opacity) {
    float round=length(q), kept=.58-round-(1.-opacity)*.55;
    // The lumps add up to .94 at most.
    if (kept<-.94 || round>1.) return vec4(0.);
    vec2 p=q*1.5+vec2(seed*3.7,seed*1.3);
    float lump=abs(billow(p))*1.7+abs(billow(p*2.1+5.))*.8;
    float body=kept+lump*.75;
    float a=smoothstep(0.,.16,body)*smoothstep(1.,.86,round);
    float top=smoothstep(-.1,.12,q.y+.25+(lump-.5)*.9);
    return vec4(mix(tint,vec3(min(tint.r,min(tint.g,tint.b))*.8),top),a*min(1.,opacity*1.1));
}`;

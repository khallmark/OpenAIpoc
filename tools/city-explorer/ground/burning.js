// One draft moves the whole bed and its light. Fire puffs: it swells fast,
// sheds a lick and sags slowly, and now and then a gust makes it flare.
// Evaluate from time, never the number of frames drawn.
export function draft(t, seed) {
    const beat = t*(8.2+seed*3)+seed*39;
    const gust = Math.max(0, Math.sin(t*(1.3+seed*.6)+seed*71)*Math.sin(t*(.83+seed*.3)+seed*23));
    return .83 + .13*Math.sin(beat+.7*Math.cos(beat)) + .05*Math.sin(t*21.7+seed*113) + .62*gust*gust;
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
// Gas speeds up as it climbs, so flow packs its lines at the root and
// stretches them above. Necks ride up with it, two cells apart. They only dent
// the root, but cut the top into licks that rise alone, shrink and go out.
// Every use of flow repeats after 256 cells, like the clock.
vec4 burningGas(vec2 q,float seed,float rise) {
    float y=q.y*.5+.5;
    if (y<=0.) return vec4(0.);
    float flow=4.9*sqrt(y+.05)-rise+seed*.73;
    float lick=flow*.5, part=fract(lick), wild=fireHash(vec2(seed*1.7,floor(lick)*2.));
    float torn=smoothstep(.26,.68,y), top=.86+.3*wild;
    // A lick is blunt below and drawn out to a point above.
    float shape=smoothstep(0.,.34,part)*sqrt(1.-part)*1.3;
    float width=(.17+.3*smoothstep(0.,.2,y))*(1.-.42*y)
        *mix(1.,shape*(.62+.6*wild)*(1.-smoothstep(top-.3,top,y)),torn);
    // 65 and 122 turns in 256 cells.
    float sway=.24*sin(flow*1.59534+seed)+.13*sin(flow*2.99433+seed*2.1);
    // The licks swing apart, but meet at the necks.
    float x=q.x-y*sway-torn*shape*(wild-.5)*.4;
    // Ragged where there is gas to tear. Clear air needs no noise at all.
    float ragged=min(1.,width*9.);
    if (width<.004 || abs(x)>width+ragged*(.09+.32*y)) return vec4(0.);
    vec2 p=vec2(seed*5.7+x*2.4,flow);
    float eddy=billow(p);
    float fringe=billow(p*2.+vec2(2.6,1.4)*eddy);
    float fine=billow(p*4.+vec2(1.8,2.4)*fringe);
    float field=width-abs(x+eddy*ragged*(.12+.42*y))+(.3*fringe+.17*fine)*ragged*(.3+.8*y);
    float a=smoothstep(0.,.17,field)*smoothstep(0.,.13,y)*(1.-smoothstep(.8,1.,max(abs(q.x),y)));
    // White at the heart, then yellow, orange and a red that is nearly clear.
    float heat=clamp(.23+field*1.35+.26*(1.-y)*smoothstep(0.,.3,field)+.4*fine+.3*eddy-.08*y,0.,1.);
    float h2=heat*heat;
    return vec4(min(vec3(1.),vec3(2.6*heat,1.05*h2,.8*h2*h2)),a*smoothstep(.02,.45,heat));
}`;

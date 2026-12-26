// One draft moves the whole bed and its light. Individual tongues follow at
// their own speed. Evaluate from time, never the number of frames drawn.
export function draft(t, seed) {
    const gust = .5 + .5*Math.sin(t*(1.7+seed*1.1)+seed*23);
    return .84 + .18*Math.sin(t*(2.9+seed*1.3)+seed*39)
        + .13*Math.sin(t*(6.7+seed*2.7)+seed*71)
        + .08*Math.sin(t*(14.3+seed*4.1)+seed*113)
        + .16*gust*gust*gust;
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
    if (y<=.005 || y>=.995 || abs(q.x)>=.995) return vec4(0.);
    float s0=seed*5.73;
    // Scale 1: macro buoyant sway bending the flame spine.
    vec2 flow=vec2(s0,y*2.25-rise*.78);
    float sway=billow(flow+vec2(q.x*1.1,0.));
    float x=q.x+sway*(.14+y*.74);
    // Broad roaring base that tapers into multiple jagged whipping tongues (no flat cut or narrow ball).
    float taper=mix(.66,1.98,smoothstep(.14,.88,y));
    float body=.67-y*.95-abs(x)*taper*.55-max(0.,.18-y)*abs(x)*1.45;
    float edge=smoothstep(0.,.10,y)*(1.-smoothstep(.82,1.,max(abs(q.x),y)));
    vec2 hq=vec2(q.x*1.22,(y-.30)*1.42);
    float halo=exp(-dot(hq,hq)*4.6)*.17*edge;
    // Fast conservative reject before higher-frequency octaves.
    if (body<-.58 && halo<.004) return vec4(0.);
    // Scale 2: mid-scale rolling convection eddies rising faster than sway.
    vec2 p=vec2(s0+x*3.05,y*3.25-rise*1.32)+vec2(sway*.52,-sway*.42);
    float eddy=billow(p);
    float amp=.36+y*1.22;
    float est=body+.64*eddy*amp;
    bool inLick=y>.38 && y<.97 && abs(x)<.82 && eddy>-.12;
    if (est<-.44 && !inLick) {
        if (halo<.004) return vec4(0.);
        return vec4(.94,.12,.01,halo);
    }
    // Scale 3: fine high-speed inner tendrils and serrated tongue edges.
    vec2 p2=vec2(s0*1.7+x*6.2+eddy*1.55,y*5.6-rise*2.32+eddy*.92);
    float fringe=billow(p2);
    // Irregular organic base edge so roots melt into each other without a straight chop.
    float baseMask=smoothstep(.01,.20+eddy*.09,y+(1.-abs(q.x))*.07);
    float pinch=smoothstep(.32,.70,y)*max(0.,.28-abs(eddy-fringe*.48)*1.05);
    float mainField=est+.36*fringe*amp-pinch;
    // Detached upper licks tear off cleanly from aligned eddy+fringe crests, curl and vanish.
    float lickField=-1.;
    if (inLick) {
        float lickZone=smoothstep(.38,.58,y)*(1.-smoothstep(.76,.97,y))
            *(1.-smoothstep(.22,.82,abs(x)));
        lickField=(eddy*.74+fringe*.66-.18)*2.55*lickZone-.08;
    }
    float field=max(mainField,lickField);
    float flameA=(smoothstep(-.12,.06,field)*.32+smoothstep(-.01,.15,field)*.68)*edge*baseMask;
    float a=clamp(flameA+halo,0.,1.);
    if (a<.004) return vec4(0.);
    // Undulating vertical white-hot combustion veins (warped by eddies, never a static round dot).
    float cx=x+eddy*.30+fringe*.14;
    float heart=exp(-pow(cx*2.55,2.)-pow((y-.27-eddy*.11)*2.45,2.));
    float temp=clamp(smoothstep(-.05,.64,field)*.72+heart*.48*smoothstep(.02,.26,field)
        -y*.42+fringe*.14,0.,1.);
    float isLick=smoothstep(mainField,mainField+.05,lickField);
    temp=mix(temp,min(temp,.64*(1.-smoothstep(.58,.95,y))),isLick);
    temp*=smoothstep(-.15,.05,field);
    vec3 rgb=mix(vec3(.94,.12,.01),vec3(1.,.40,.02),smoothstep(.0,.36,temp));
    rgb=mix(rgb,vec3(1.,.80,.15),smoothstep(.34,.72,temp));
    rgb=mix(rgb,vec3(1.,.99,.88),smoothstep(.72,.96,temp));
    return vec4(rgb,a);
}`;

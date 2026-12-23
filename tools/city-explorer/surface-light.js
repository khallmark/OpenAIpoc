// How a named material answers light. City and Ground Enhanced share this; the
// names are in ground/surfaces.js and citysurfaces.mjs.
// Roughness, mirror at the center, metal, velvet edge. In the order of
// ground/enhanced.js, with painted lights at the end.
export const finishGLSL = `
const vec4 finishes[17]=vec4[17](
    vec4(.85,.02,0.,0.),vec4(.26,.1,0.,0.),vec4(.1,.62,1.,0.),vec4(.38,.42,1.,0.),
    vec4(.24,.085,0.,0.),vec4(.95,.01,0.,.42),vec4(.34,.09,0.,.08),vec4(.24,.09,0.,0.),
    vec4(.05,.2,0.,0.),vec4(.03,.26,0.,0.),vec4(.85,.02,0.,0.),vec4(.85,.02,0.,0.),
    vec4(.24,.55,1.,0.),vec4(.42,.05,0.,.12),vec4(.12,.14,0.,0.),vec4(.7,.02,0.,.1),vec4(1.,0.,0.,0.));`;

export const sheenGLSL = `
vec3 toLinear(vec3 c) { return pow(max(c,vec3(0.)),vec3(2.2)); }
vec3 toDisplay(vec3 c) { return pow(max(c,vec3(0.)),vec3(1./2.2)); }
// GGX, as in models/live.js. Roughness is squared once, here.
float sheenOf(vec3 n, vec3 eye, vec3 light, float rough) {
    float a=max(.0025,rough*rough), k=a*.5, facing=max(0.,dot(n,light)), seen=max(.001,dot(n,eye));
    float h=max(0.,dot(n,normalize(light+eye))), d=h*h*(a*a-1.)+1.;
    return a*a/(d*d)*.25*facing/((facing*(1.-k)+k)*(seen*(1.-k)+k));
}`;

// The highlight of each shot, fire or lamp near a named surface. It lies where
// the surface mirrors the light toward the eye, so it follows both. Needs
// nearbyGLSL. The paint is linear, and m is an entry of finishes.
export const nearbySheenGLSL = `
vec3 nearbySheen(vec3 world, vec3 n, vec3 eye, vec3 paint, vec4 m) {
    vec3 rgb=vec3(0.), tint=mix(vec3(1.),paint/max(.02,max(paint.r,max(paint.g,paint.b))),m.z);
    m.y*=mix(1.,min(1.,.05+1.3*sqrt(dot(paint,vec3(.3,.59,.11)))),m.z);
    for (int i=0;i<8;i++) {
        if (i>=nearbyCount) break;
        vec3 delta=(nearbySource[i].xyz-world)*vec3(1.,1.,nearbyRise);
        float d=length(delta), fall=max(0.,1.-d/nearbySource[i].w);
        vec3 way=delta/max(d,.001);
        // A lamp has a size, so it never shrinks to a spark.
        float wide=min(1.,m.x+2.5/max(d,4.));
        float power=nearbyColor[i].w*fall*fall*sheenOf(n,eye,way,wide);
        if (power<.002) continue;
#ifdef NEARBY_WALLS
        power*=nearbyPath(world+n*vec3(3.,3.,2.),nearbySource[i].xyz);
#endif
        rgb+=nearbyColor[i].rgb*(m.y*tint+(1.-m.y)*pow(1.-max(0.,dot(eye,normalize(way+eye))),5.))*power;
    }
    return rgb/(1.+.7*max(rgb.r,max(rgb.g,rgb.b)));
}`;

// What the "Materials" pass paints each material. Unnamed surfaces are magenta.
export const chartGLSL = `
vec3 chartOf(int number) {
    const vec3 chart[17]=vec3[17](vec3(.45),vec3(.25,.45,.85),vec3(.9,.95,1.),vec3(.6,.7,.78),vec3(.6,.36,.15),
        vec3(.85,.35,.45),vec3(.4,.2,.1),vec3(.95,.6,.2),vec3(.3,.75,.95),vec3(.1,.9,.9),vec3(.7,.65,.5),
        vec3(.95,.93,.8),vec3(.95,.8,.1),vec3(.4,.8,.2),vec3(.85,.8,.95),vec3(.1,.6,.15),vec3(1.,1.,.35));
    return number>0 ? chart[number-1] : vec3(1.,0.,1.);
}`;

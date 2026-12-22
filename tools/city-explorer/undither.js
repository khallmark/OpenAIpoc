// Experiment, loaded only by ?lab. Rebuild the tone that the 1997 artists
// dithered between palette entries. It runs once per texture, in texels, so it
// can't shimmer with the camera, and it never sees screen edges or effects.
//
// Colours come from at most two texels away: City swatches repeat only two edge
// texels before the next, unrelated swatch begins.
const screen = `#version 300 es
void main(){ gl_Position=vec4(vec2(gl_VertexID&1,gl_VertexID>>1)*4.-1.,0.,1.); }`;

// Haar detail of each 2x2 block around a texel. Edges and lines put their
// energy in one slope. Dither spreads it, and a checkerboard is all twist.
// Red: how surely this is dither. Green: how safe it is to change. Blue: contrast.
const evidence = `#version 300 es
precision highp float;
uniform highp sampler2D art;
uniform int keep;      // rows at the end that hold loose palette entries
out vec4 color;
void main() {
    ivec2 at=ivec2(gl_FragCoord.xy), size=textureSize(art,0), last=size-1;
    color=vec4(0.);
    if (at.y>=size.y-keep) return;
    vec3 t[25];
    for (int i=0;i<25;i++) t[i]=texelFetch(art,clamp(at+ivec2(i%5,i/5)-2,ivec2(0),last-ivec2(0,keep)),0).rgb;
    float xx=0.,yy=0.,xy=0.,twist=0.;
    for (int y=0;y<4;y++) for (int x=0;x<4;x++) {
        int i=x+5*y;
        vec3 a=t[i],b=t[i+1],c=t[i+5],d=t[i+6];
        vec3 u=.5*(b+d-a-c),v=.5*(c+d-a-b),w=.5*(a+d-b-c);
        xx+=dot(u,u); yy+=dot(v,v); xy+=dot(u,v); twist+=dot(w,w);
    }
    float energy=xx+yy+twist;
    if (energy<1e-5) return;
    float ratio=twist/energy;
    float grain=sqrt((xx-yy)*(xx-yy)+4.*xy*xy)/energy; // 1 on a clean line
    float contrast=sqrt(energy/16.);
    // A regular checkerboard is a mix at any contrast. Otherwise only palette
    // neighbours count: rivets, lettering and lit windows stand out further.
    float board=smoothstep(.62,.8,ratio);
    float close=1.-smoothstep(.2,.3,contrast);
    float noise=smoothstep(.17,.28,ratio)*(1.-smoothstep(.34,.6,grain))*close;
    color=vec4(max(noise,board),max(board,close*(1.-smoothstep(.55,.72,grain))),min(1.,contrast),1.);
}`;

const smoothing = `#version 300 es
precision highp float;
uniform highp sampler2D art, before;   // before: the evidence
uniform int keep;
uniform bool show;     // paint the confidence instead of the result
out vec4 color;
void main() {
    ivec2 at=ivec2(gl_FragCoord.xy), size=textureSize(art,0), last=size-1-ivec2(0,keep);
    vec4 centre=texelFetch(art,at,0), own=texelFetch(before,at,0);
    color=show ? vec4(centre.rgb*.25,centre.a) : centre;
    if (at.y>last.y) return;
    vec4 t[25];
    float k[25];
    // Random dither has quiet spots. Let the texels around them decide.
    float found=0.;
    for (int i=0;i<25;i++) {
        ivec2 o=ivec2(i%5,i/5)-2, p=clamp(at+o,ivec2(0),last);
        t[i]=texelFetch(art,p,0);
        ivec2 b=abs(o);
        k[i]=(b.x==0 ? 6. : b.x==1 ? 4. : 1.)*(b.y==0 ? 6. : b.y==1 ? 4. : 1.)/256.;
        found+=k[i]*texelFetch(before,p,0).r;
    }
    float sure=smoothstep(.2,.5,found)*own.g;
    if (show) { color=vec4(mix(centre.rgb*.25,vec3(1.,.55,.1),sure),centre.a); return; }
    if (sure==0.) return;
    // The binomial mean cancels every period-2 pattern exactly.
    vec3 mean=vec3(0.);
    float total=0.;
    for (int y=-1;y<=1;y++) for (int x=-1;x<=1;x++) {
        vec4 s=t[12+x+5*y];
        float w=float((2-abs(x))*(2-abs(y)))*step(abs(s.a-centre.a),.5);
        mean+=w*s.rgb; total+=w;
    }
    mean/=total;
    // Then average only what belongs to that tone, not a bordering colour.
    float spread=1./(2.5*own.b*own.b+.0004);
    vec3 sum=vec3(0.);
    total=0.;
    for (int i=0;i<25;i++) {
        vec3 d=t[i].rgb-mean;
        float w=k[i]*exp(-dot(d,d)*spread)*step(abs(t[i].a-centre.a),.5);
        sum+=w*t[i].rgb; total+=w;
    }
    if (total>0.) color.rgb=mix(centre.rgb,sum/total,sure);
}`;

// study.js derives relief and exposure from the same art, so dither also
// becomes bumps that every moving light picks out. Repeat its arithmetic on
// the smoothed art. The original map still supplies the emission in alpha.
const relief = `#version 300 es
precision highp float;
uniform highp sampler2D art, before;
uniform bool solid;    // City art has no alpha and stops at its own edges
out vec4 color;
float luma(ivec2 p, float own) {
    ivec2 size=textureSize(art,0);
    if (p.x<0 || p.y<0 || p.x>=size.x || p.y>=size.y) return own;
    vec4 c=texelFetch(art,p,0)*255.;
    return solid || c.a>0. ? dot(c.rgb,vec3(.3,.6,.1)) : own;
}
void main() {
    ivec2 at=ivec2(gl_FragCoord.xy);
    vec3 c=texelFetch(art,at,0).rgb*255.;
    float v=dot(c,vec3(.3,.6,.1));
    float l=luma(at-ivec2(1,0),v),r=luma(at+ivec2(1,0),v),u=luma(at-ivec2(0,1),v),d=luma(at+ivec2(0,1),v);
    bool glass=c.b-c.r>48. && c.b>88.,leaf=c.g>c.r+14. && c.g>c.b+8.,metal=!glass && (c.r>c.b+42. || v>175.);
    float depth=glass ? .14 : leaf ? .8 : metal ? .38 : .55;
    float mean=(v*4.+l+r+u+d+luma(at-ivec2(4,0),v)+luma(at+ivec2(4,0),v)+luma(at-ivec2(0,4),v)+luma(at+ivec2(0,4),v))/12.;
    float target=leaf ? 90. : metal ? 176. : glass ? 134. : 141.;
    float open=pow(target/(mean+15.),glass ? .22 : leaf ? .32 : metal ? .4 : .54);
    color=vec4((128.+depth*vec2(l-r,u-d))/255.,128.*clamp(open,.72,1.65)/255.,texelFetch(before,at,0).a);
}`;

export function createUndither(gl) {
    const programs=[evidence,smoothing,relief].map(source => {
        const program=gl.createProgram();
        for (const [type,text] of [[gl.VERTEX_SHADER,screen],[gl.FRAGMENT_SHADER,source]]) {
            const shader=gl.createShader(type);
            gl.shaderSource(shader,text);
            gl.compileShader(shader);
            if (!gl.getShaderParameter(shader,gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(shader));
            gl.attachShader(program,shader);
            gl.deleteShader(shader);
        }
        gl.linkProgram(program);
        if (!gl.getProgramParameter(program,gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(program));
        return program;
    });
    const frame=gl.createFramebuffer(), vao=gl.createVertexArray();
    // Draw one program from `inputs` into a new mipmapped texture. Both viewers
    // cache their own state, so leave everything as it was.
    function pass(program,inputs,width,height,values) {
        const kept={program:gl.getParameter(gl.CURRENT_PROGRAM),vao:gl.getParameter(gl.VERTEX_ARRAY_BINDING),
            draw:gl.getParameter(gl.DRAW_FRAMEBUFFER_BINDING),read:gl.getParameter(gl.READ_FRAMEBUFFER_BINDING),
            view:gl.getParameter(gl.VIEWPORT),unit:gl.getParameter(gl.ACTIVE_TEXTURE)};
        const flags=[gl.BLEND,gl.DEPTH_TEST,gl.CULL_FACE,gl.SCISSOR_TEST].filter(flag=>gl.isEnabled(flag));
        flags.forEach(flag=>gl.disable(flag));
        const bound=inputs.map((_,i)=>{gl.activeTexture(gl.TEXTURE0+i);return gl.getParameter(gl.TEXTURE_BINDING_2D)});
        const made=gl.createTexture();
        gl.activeTexture(gl.TEXTURE0);
        gl.bindTexture(gl.TEXTURE_2D,made);
        gl.texStorage2D(gl.TEXTURE_2D,4,gl.RGBA8,width,height);
        gl.bindFramebuffer(gl.FRAMEBUFFER,frame);
        gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,made,0);
        inputs.forEach((texture,i)=>{gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(gl.TEXTURE_2D,texture)});
        gl.useProgram(program);
        gl.uniform1i(gl.getUniformLocation(program,'before'),1);
        for (const [name,value] of Object.entries(values)) gl.uniform1i(gl.getUniformLocation(program,name),value);
        gl.bindVertexArray(vao);
        gl.viewport(0,0,width,height);
        gl.drawArrays(gl.TRIANGLES,0,3);
        gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,null,0);
        gl.activeTexture(gl.TEXTURE0);
        gl.bindTexture(gl.TEXTURE_2D,made);
        gl.generateMipmap(gl.TEXTURE_2D);
        gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);
        bound.forEach((texture,i)=>{gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(gl.TEXTURE_2D,texture)});
        gl.activeTexture(kept.unit);
        gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER,kept.draw);
        gl.bindFramebuffer(gl.READ_FRAMEBUFFER,kept.read);
        gl.bindVertexArray(kept.vao);
        gl.viewport(...kept.view);
        gl.useProgram(kept.program);
        flags.forEach(flag=>gl.enable(flag));
        return made;
    }
    return {
        art(source,width,height,{keep=0,show=false}={}) {
            const found=pass(programs[0],[source],width,height,{keep});
            const made=pass(programs[1],[source,found],width,height,{keep,show});
            gl.deleteTexture(found);
            return made;
        },
        relief:(art,before,width,height,solid=false)=>pass(programs[2],[art,before],width,height,{solid})
    };
}

// The same filter for a page whose textures start as pictures.
let desk;
export function undithered(image,show=false) {
    if (!desk) {
        const gl=new OffscreenCanvas(1,1).getContext('webgl2',{premultipliedAlpha:false});
        if (!gl) throw Error('WebGL 2 is unavailable.');
        desk={gl,filter:createUndither(gl),frame:gl.createFramebuffer()};
    }
    const {gl,filter,frame}=desk, {width,height}=image, source=gl.createTexture();
    gl.activeTexture(gl.TEXTURE0);
    gl.bindTexture(gl.TEXTURE_2D,source);
    gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,gl.RGBA,gl.UNSIGNED_BYTE,image);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.NEAREST);
    const made=filter.art(source,width,height,{show}), pixels=new ImageData(width,height);
    gl.bindFramebuffer(gl.FRAMEBUFFER,frame);
    gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,made,0);
    gl.readPixels(0,0,width,height,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array(pixels.data.buffer));
    gl.bindFramebuffer(gl.FRAMEBUFFER,null);
    gl.deleteTexture(source);
    gl.deleteTexture(made);
    const canvas=document.createElement('canvas');
    canvas.width=width;
    canvas.height=height;
    canvas.getContext('2d').putImageData(pixels,0,0);
    return canvas;
}

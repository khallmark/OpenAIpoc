// Shields and cloaks: one description of each, for City, Ground and the model
// page, and for their ray tracers.
//
//   const fields = createFields(gl, { project });
//   fields.shape(geometry);       // the ball, once it has loaded
//   fields.draw(list, view);     // after everything solid, with depth intact
//
// A field is a thin shell round its user, and a plain object:
//
//   { look, place, time, power, open, hits, cap, floor }
//
// `look` is an entry of LOOKS. `place` turns the unit ball into the viewer's
// world. `open` runs from 0 to 1 as the shell forms, cell by cell. `hits` are
// blows it took: { way, age, power }, where `way` is a direction in the ball and
// `age` is in seconds. `cap` keeps the part round a direction: [x, y, z, cosine].
// `floor` is a height where the shell cuts the ground and lights its outline.
// Nothing is remembered between two calls, so any moment can be drawn again.
//
// Taken from the game: shields are blue, a struck one is a ball of current
// (DOODAD_27_SHIELD), and whatever is cloaked shows at 95/255. The two sides'
// own patterns, the violet of alien shields and the bending are this project's.
export const SEEN = 95 / 255;
const HEXAGONS = 0, LIVING = 1, RINGS = 2;
export const LOOKS = {
  shield: {
    xcom: { color: [0.12, 0.46, 1], hot: [0.72, 0.93, 1], pattern: HEXAGONS, bend: 0.1 },
    alien: { color: [0.52, 0.2, 1], hot: [1, 0.66, 0.96], pattern: LIVING, bend: 0.16 },
  },
  barrier: {
    xcom: { color: [0.95, 0.3, 0.85], hot: [1, 0.86, 0.98], pattern: HEXAGONS, bend: 0.08 },
    alien: { color: [0.95, 0.2, 0.62], hot: [1, 0.8, 0.9], pattern: LIVING, bend: 0.12 },
  },
  cloak: {
    xcom: { color: [0.16, 0.95, 0.72], hot: [0.8, 1, 0.94], pattern: HEXAGONS, bend: 0.2 },
    alien: { color: [0.3, 1, 0.16], hot: [0.88, 1, 0.6], pattern: LIVING, bend: 0.28 },
  },
  mind: { xcom: { color: [0.55, 0.42, 1], hot: [0.95, 0.88, 1], pattern: RINGS, bend: 0.12 } },
};
LOOKS.mind.alien = LOOKS.mind.xcom;

export const HITS = 4; // blows that one shell shows at once
// Unit of the picture behind a field. The viewers and pens use 0 to 15, the ray
// tracers 16 to 23 and Ground's painted materials 28 up.
const BEHIND = 24;

const cells = `
float fieldHash(vec3 p) { p=fract(p*vec3(.1031,.11369,.13787)); p+=dot(p,p.yzx+19.19); return fract((p.x+p.y)*p.z); }
// Hexagons on a ball: the twelve corners of an icosahedron, with every face cut
// into a triangular grid. Gives the middle of the cell, and in w how far its
// seam is: 0 on the seam, 1 in the middle.
vec4 fieldHexagons(vec3 p, float n) {
  vec3 a=vec3(0.), b=a, c=a;
  float x=-2., y=-2., z=-2.;
  for (int k=0;k<12;k++) {
    vec3 v=vec3(0.,(k&1)==0 ? 1. : -1.,(k&2)==0 ? 1.618034 : -1.618034)/1.902113;
    v=k<4 ? v : k<8 ? v.zxy : v.yzx;
    float d=dot(p,v);
    if (d>x) { c=b; z=y; b=a; y=x; a=v; x=d; }
    else if (d>y) { c=b; z=y; b=v; y=d; }
    else if (d>z) { c=v; z=d; }
  }
  vec3 w=vec3(dot(p,cross(b,c)),dot(p,cross(c,a)),dot(p,cross(a,b)));
  w*=n/(w.x+w.y+w.z);
  vec3 r=floor(w+.5), off=abs(r-w);
  if (off.x>off.y && off.x>off.z) r.x=n-r.y-r.z;
  else if (off.y>off.z) r.y=n-r.x-r.z;
  else r.z=n-r.x-r.y;
  vec3 f=abs((w-r)-(w-r).yzx);
  return vec4(normalize(a*r.x+b*r.y+c*r.z),1.-max(f.x,max(f.y,f.z)));
}
// Cells that crowd and drift like living tissue.
vec4 fieldLiving(vec3 p, float time) {
  vec3 q=p*2.7, home=floor(q), best=p;
  float near=9., next=9.;
  for (int k=0;k<27;k++) {
    vec3 cell=home+vec3(k%3-1,k/3%3-1,k/9-1), at=vec3(fieldHash(cell+7.),fieldHash(cell+31.),fieldHash(cell+63.));
    at=cell+.5+.4*sin(time*(.5+.5*at)+6.2831853*at.yzx);
    float d=distance(at,q);
    if (d<near) { next=near; near=d; best=at; } else if (d<next) next=d;
  }
  return vec4(normalize(best),min(1.,(next-near)*1.5));
}`;

/** What a shell gives off, for any number of shells in one program. */
export const shellGLSL = (count) => `
#define FIELDS ${count}
uniform vec4 fieldColor[FIELDS], fieldHot[FIELDS]; // w: pattern, bend
uniform vec4 fieldState[FIELDS], fieldCap[FIELDS]; // time, power, how open
uniform vec4 fieldHits[FIELDS*${HITS}]; // direction and age
uniform vec4 fieldBlows[FIELDS]; // the strength of each hit
${cells}
// Light toward the eye from point p of ball i, seen at the cosine \`facing\`. In w,
// how much of the shell stands there. \`wave\` is the push of the hits.
vec4 fieldGlow(int i, vec3 p, float facing, out float wave) {
  float time=fieldState[i].x, kind=fieldColor[i].w, rim=pow(1.-min(1.,abs(facing)),2.4);
  vec4 cell=kind<.5 ? fieldHexagons(p,6.) : kind<1.5 ? fieldLiving(p,time) : vec4(p,abs(fract(p.x*2.6+.35*sin(p.y*3.+time)+.35*sin(p.z*4.-time*1.3)-time*.5)*2.-1.));
  float seed=fieldHash(floor(cell.xyz*40.+.5)), seam=1.-smoothstep(.02,kind<.5 ? .17 : .3,cell.w);
  if (kind>1.5) seed=.5;
  float here=smoothstep(0.,.16,fieldState[i].z*1.4-.14-seed*.9), front=4.*here*(1.-here);
  float beat=kind<.5 ? .5+.5*sin(time*2.2+seed*40.) : pow(.5+.5*sin(dot(cell.xyz,vec3(2.,3.,2.5))*2.2-time*2.6),5.);
  vec3 color=fieldColor[i].rgb, hot=fieldHot[i].rgb;
  vec3 rgb=color*(.03+.95*rim+seam*(.2+.3*rim+.3*beat)+.16*beat*step(.86,seed));
  rgb+=mix(color,hot,.6)*front*(.35+seam);
  wave=0.;
  for (int k=0;k<${HITS};k++) {
    vec4 hit=fieldHits[i*${HITS}+k];
    float force=fieldBlows[i][k];
    if (force<=0.) continue;
    // The blow burns where it lands and runs round the ball from there.
    float a=acos(clamp(dot(p,hit.xyz),-1.,1.)), whole=acos(clamp(dot(cell.xyz,hit.xyz),-1.,1.));
    float ring=exp(-pow((a-hit.w*2.7)*4.2,2.))*exp(-hit.w*2.2), tile=exp(-pow((whole-hit.w*2.7)*3.6,2.))*exp(-hit.w*2.6);
    float burn=exp(-a*a*9.)*exp(-hit.w*4.5);
    rgb+=force*(color*(ring*(.3+1.5*seam)+.55*tile)+hot*(1.5*burn+.9*ring*seam));
    wave+=force*(ring+burn);
  }
  if (fieldCap[i].w>-1.) {
    // Only part of a ball: a curved wall with a bright border.
    float in_=dot(p,fieldCap[i].xyz)-fieldCap[i].w;
    here*=smoothstep(0.,.02,in_);
    rgb+=color*1.2*exp(-in_*in_*900.);
  }
  return vec4(rgb*here*fieldState[i].y,here*fieldState[i].y);
}`;

/** Uniform values for shellGLSL, by name. */
export function shellValues(list, count) {
  const out = { fieldColor: [], fieldHot: [], fieldState: [], fieldCap: [], fieldHits: [], fieldBlows: [] };
  for (let i = 0; i < count; i++) {
    const { look = LOOKS.shield.xcom, time = 0, power = 0, open = 1, hits = [], cap = [0, 0, 0, -9] } = list[i] ?? {};
    // The latest blows, if there are too many.
    const last = [...hits].sort((a, b) => a.age - b.age).slice(0, HITS);
    out.fieldColor.push(...look.color, look.pattern);
    out.fieldHot.push(...look.hot, look.bend);
    out.fieldState.push(time % 1000, power, open, 0);
    out.fieldCap.push(...cap);
    for (let k = 0; k < HITS; k++) {
      out.fieldHits.push(...(last[k]?.way ?? [0, 0, 1]), last[k]?.age ?? 9);
      out.fieldBlows.push(last[k]?.power ?? (last[k] ? 1 : 0));
    }
  }
  return out;
}

/** The light that a field throws on what is round it: how strong, and its colour.
 *  A blow lights the place where it lands; see `way`. */
export function fieldLight({ look, power = 1, open = 1, hits = [] }) {
  const rest = { color: look.color, power: 0.8 * power * open };
  return { rest, blows: hits.map((h) => ({ way: h.way, color: look.color.map((c, i) => c + (look.hot[i] - c) * 0.45), power: 3 * (h.power ?? 1) * power * Math.exp(-h.age * 3.6) })).filter((b) => b.power > 0.03) };
}

/** Bends the view through a cloaked figure. `own` and `shifted` are the clip
 *  positions of a point and of the same point moved along its normal. */
export const cloakGLSL = `
${cells}
uniform sampler2D behind;
uniform vec4 cloak;     // how far it has closed, time, pattern, how much still shows
uniform vec3 cloakTint;
vec3 cloaked(vec3 seen, vec3 within, float facing, vec4 own, vec4 shifted) {
  // It closes over the figure in patches: hexagons for people, cells for aliens.
  vec3 q=within*.16, cell=floor(q);
  vec4 patch_=cloak.z<.5 ? fieldHexagons(normalize(within+vec3(.01,.02,.03)),9.) : fieldLiving(q*.6,cloak.y*.7);
  float seed=fieldHash(floor(patch_.xyz*40.+.5)), gone=smoothstep(0.,.14,cloak.x*1.2-.03-seed), front=4.*gone*(1.-gone);
  float rim=pow(1.-min(1.,abs(facing)),2.);
  vec2 size=vec2(textureSize(behind,0)), at=gl_FragCoord.xy/size, way=(shifted.xy/shifted.w-own.xy/own.w)*.5;
  way*=(.35+.65*rim)*(1.+.25*sin(dot(within,vec3(.5,.9,.4))+cloak.y*2.4));
  // Colours part a little, as in a prism.
  vec3 back=vec3(texture(behind,at+way*.88).r,texture(behind,at+way).g,texture(behind,at+way*1.12).b);
  float flow=pow(.5+.5*sin(dot(within,vec3(.35,.8,.25))*1.1-cloak.y*2.2),14.);
  vec3 ghost=mix(back,seen,cloak.w)+cloakTint*(.28*rim+.1*flow);
  float seam=1.-smoothstep(.02,.2,patch_.w);
  return mix(seen,ghost,gone)+cloakTint*front*(.12+1.1*seam);
}`;

/** The same for the native game, which draws no cloaks. A constant lets the
 *  compiler drop the code behind them, and no texture is needed. */
export const uncloakedGLSL = `const vec4 cloak=vec4(0.);
vec3 cloaked(vec3 seen, vec3 within, float facing, vec4 own, vec4 shifted) { return seen; }`;

const vertex = (project) => `#version 300 es
${project}
layout(location=0) in vec3 position;
uniform mat4 place;
uniform mat3 upright;
uniform float lens;
out vec3 ball, world, n;
out vec4 own, shifted;
void main() {
  ball=position;
  world=(place*vec4(position,1.)).xyz;
  n=upright*position;
  own=project(world);
  // The same point drawn in toward the middle: what the lens shows there.
  shifted=project((place*vec4(position*(1.-lens),1.)).xyz);
  gl_Position=own;
}`;
const CLEAR = "vec3 finish(vec3 rgb, vec3 normal, vec3 world) { return rgb; }";
const fragment = (finish, trace) => `${trace ? trace.glsl : "#version 300 es\nprecision highp float;"}
in vec3 ball, world, n;
in vec4 own, shifted;
uniform sampler2D behind;
uniform vec3 eye, squash;
uniform bool ortho, far;
uniform vec2 cut; // the height of the floor, and 1 if there is one
layout(location=0) out vec4 result;
${shellGLSL(1)}
${trace ? "" : `uniform vec3 glow;\nuniform bool staged;\n${finish}`}
void main() {
  vec3 p=world*squash, V=ortho ? normalize(eye) : normalize(eye-p), N=normalize(n), at=normalize(ball);
  float facing=dot(N,V), wave;
  if (facing<0. != far) discard;
  vec4 light=fieldGlow(0,at,facing,wave);
  if (cut.y>0.) light.rgb+=fieldColor[0].rgb*.8*light.a*exp(-abs(world.z-cut.x)*1.3);
${trace ? "" : `  // Haze hides the light of a far shell, and must not be added twice.
  light.rgb=max(vec3(0.),finish(light.rgb,N,world)-finish(vec3(0.),N,world));`}
  if (far) { result=vec4(light.rgb*.4,0.); return; }
  float rim=1.-facing, edge=pow(rim,4.);
  vec2 size=vec2(textureSize(behind,0)), here=gl_FragCoord.xy/size, way=(shifted.xy/shifted.w-own.xy/own.w)*.5*(pow(rim,1.4)+1.6*wave)*light.a;
  vec3 back=vec3(texture(behind,here+way*.9).r,texture(behind,here+way).g,texture(behind,here+way*1.1).b);
  // Thicker toward the rim, where it takes the light of what is behind.
  back*=mix(vec3(1.),.35+.5*fieldColor[0].rgb,light.a*pow(rim,2.)*.75);
${trace ? `  vec3 mirror=traced(p+N*.4,reflect(-V,N),fieldColor[0].rgb*light.a);
  back=mix(back,mirror,light.a*(.05+.75*edge));` : ""}
  result=vec4(back*light.a+light.rgb,light.a);
}`;

/** The shells' own pass, for a viewer with a raw WebGL 2 context. */
export function createFields(gl, { project, finish = CLEAR }) {
  const programs = new Map();
  let ball, picture, wide, high, trace = null;
  function program() {
    const key = trace?.glsl ?? "";
    if (programs.has(key)) return programs.get(key);
    const made = gl.createProgram();
    for (const [type, source] of [[gl.VERTEX_SHADER, vertex(project)], [gl.FRAGMENT_SHADER, fragment(finish, trace)]]) {
      const shader = gl.createShader(type);
      gl.shaderSource(shader, source);
      gl.compileShader(shader);
      if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(shader));
      gl.attachShader(made, shader);
      gl.deleteShader(shader);
    }
    gl.linkProgram(made);
    if (!gl.getProgramParameter(made, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(made));
    const known = {}, at = (name) => (known[name] ??= gl.getUniformLocation(made, name));
    programs.set(key, { made, at });
    return programs.get(key);
  }
  /** The ball that every shell is drawn on: `shield` of models/effects.glb, a
   *  three.js geometry. Until it is here, shells are not drawn. It is empty when
   *  the file is lost. */
  function shape({ index, attributes: { position } }) {
    if (ball || !index) return;
    const vao = gl.createVertexArray();
    gl.bindVertexArray(vao);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(position.array), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0);
    gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 0, 0);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint16Array(index.array), gl.STATIC_DRAW);
    gl.bindVertexArray(null);
    ball = { vao, count: index.count };
  }
  /** Copy what has been drawn so far, to look at through a field. Returns its unit. */
  function grab() {
    const [w, h] = [gl.drawingBufferWidth, gl.drawingBufferHeight], unit = gl.getParameter(gl.ACTIVE_TEXTURE);
    gl.activeTexture(gl.TEXTURE0 + BEHIND);
    if (!picture) {
      gl.bindTexture(gl.TEXTURE_2D, (picture = gl.createTexture()));
      for (const [name, value] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, name, value);
    }
    gl.bindTexture(gl.TEXTURE_2D, picture);
    if (w === wide && h === high) gl.copyTexSubImage2D(gl.TEXTURE_2D, 0, 0, 0, 0, 0, w, h);
    else gl.copyTexImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 0, 0, w, h, 0);
    [wide, high] = [w, h];
    gl.activeTexture(unit);
    return BEHIND;
  }
  function set(at, values) {
    for (const [name, v] of Object.entries(values)) {
      if (at(name) === null) continue;
      if (typeof v === "boolean") gl.uniform1i(at(name), v ? 1 : 0);
      else if (typeof v === "number") gl.uniform1f(at(name), v);
      else gl[`uniform${v.length}fv`](at(name), v);
    }
  }
  /** `view` names the camera's uniforms, the direction or place of the `eye`, and
   *  `squash`, which gives the world equal axes. Leaves blending off. */
  function draw(list, { squash = [1, 1, 1], ortho = true, ...view }) {
    const seen = list.filter((f) => f.power * f.open > 0.004);
    if (!seen.length || !ball) return;
    const { made, at } = program(), culls = gl.isEnabled(gl.CULL_FACE);
    gl.useProgram(made);
    set(at, { ...view, squash, ortho });
    trace?.bind(at);
    gl.disable(gl.CULL_FACE);
    gl.enable(gl.BLEND);
    gl.blendFuncSeparate(gl.ONE, gl.ONE_MINUS_SRC_ALPHA, gl.ZERO, gl.ONE);
    gl.depthMask(false);
    for (const field of seen) {
      const m = field.place, k = squash;
      // The normal's matrix: the ball has a different size along each axis.
      const x = [m[0] * k[0], m[1] * k[1], m[2] * k[2]], y = [m[4] * k[0], m[5] * k[1], m[6] * k[2]], z = [m[8] * k[0], m[9] * k[1], m[10] * k[2]];
      const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
      const turned = [cross(y, z), cross(z, x), cross(x, y)], side = Math.sign(x[0] * turned[0][0] + x[1] * turned[0][1] + x[2] * turned[0][2]);
      gl.uniformMatrix4fv(at("place"), false, m);
      gl.uniformMatrix3fv(at("upright"), false, turned.flat().map((v) => v * side));
      gl.uniform1f(at("lens"), field.look.bend);
      gl.uniform2f(at("cut"), field.floor ?? 0, field.floor === undefined ? 0 : 1);
      const values = shellValues([field], 1);
      for (const [name, v] of Object.entries(values)) gl.uniform4fv(at(`${name}[0]`), v);
      gl.bindVertexArray(ball.vao);
      for (const far of [1, 0]) {
        if (!far) gl.uniform1i(at("behind"), grab());
        gl.uniform1i(at("far"), far);
        gl.drawElements(gl.TRIANGLES, ball.count, gl.UNSIGNED_SHORT, 0);
      }
    }
    gl.bindVertexArray(null);
    gl.depthMask(true);
    gl.disable(gl.BLEND);
    if (culls) gl.enable(gl.CULL_FACE);
  }
  return { draw, grab, shape, /** Mirror the scene in the shells with a ray tracer's own rays; null stops it. */ trace(next) { trace = next; } };
}

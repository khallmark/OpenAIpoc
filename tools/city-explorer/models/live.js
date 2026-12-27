// Draw the library's models inside another viewer: in its WebGL context, its
// depth buffer and its light. three.js only reads and poses the files here.
//
//   const pen = createPen(gl, { project, finish, shelter });
//   const craft = pen.upload(root);          // any three.js scene from stage.js
//   pen.use({ sceneLight, eye, ortho, night, ...yours });
//   pen.draw(craft, place, scale, held);     // once per copy, after posing root
//
// `scale` is device pixels per library unit where the copy stands. It decides the
// level of detail, see tiers.js; without it everything is drawn in full. `held` is
// a WeakMap that belongs to this copy and keeps its levels from frame to frame.
//
// Glow, opacity and point lights are read again for every copy, so effects.js
// can change them between two draws.
//
// `project` is GLSL that declares `vec4 project(vec3 world)`. `finish` declares
// `vec3 finish(vec3 rgb, vec3 normal, vec3 world)` for haze and the hour.
// `shelter`, if given, declares `vec3 shelter(vec3 world, vec3 normal, out
// float outside)`: how much sun and sky light arrives, and 1 for `outside`
// where rain can fall. Nearby lights ignore it, so a shot is as bright under a
// roof. `sceneLight` is a frame of scene-light.js. With null the pen keeps the
// `sun`, `sunColor`, `sky`, `ground` and `squash` it is given, and the GLSL
// above sees `staged` as false.
// `night` runs from 0 by day to 1 and lights the windows; it starts at 0.
// `place` turns library units (Y up, nose along +Z) into the viewer's world.
//
// A shield of effects.js is drawn by ../fields.js. `cloak`, the last argument of
// draw(), bends the view through a figure: { look, veil, time }. Such a figure
// needs what is behind it, so draw it after that. `pen.fields` is the shells' pass.
import { T, windowLight } from "./stage.js";
import { choose } from "./tiers.js";
import { nearbyGLSL, bindNearby } from "../scene-light.js";
import { createFields, cloakGLSL, SEEN } from "../fields.js";

// Bones are sent as three rows each: 64 whole matrices would not fit the 256
// uniform vectors that some phones allow.
const BONES = 64;
const LAMPS = 6; // a model's own point lights, such as an engine's fire
// The ground viewer leaves these free. The city's reflections share 11 and 12 and
// bind their own textures again before they read them.
const UNITS = { base: 11, surface: 12, bumps: 15 };

const skinGLSL = `
layout(location=3) in vec4 joints;
layout(location=4) in vec4 weights;
uniform vec4 bones[${BONES * 3}];
uniform bool skinned;
mat4 bone(float joint) {
  int i=int(joint)*3;
  return transpose(mat4(bones[i],bones[i+1],bones[i+2],vec4(0.,0.,0.,1.)));
}
mat4 skin() {
  return bone(joints.x)*weights.x+bone(joints.y)*weights.y+bone(joints.z)*weights.z+bone(joints.w)*weights.w;
}`;

const vertex = (project) => `#version 300 es
${project}
${skinGLSL}
layout(location=0) in vec3 position;
layout(location=1) in vec3 normal;
layout(location=2) in vec2 uv;
uniform mat4 place,local;
uniform mat3 upright;
uniform vec3 squash;
uniform float bend;
out vec3 world,n,within;
out vec2 st;
out vec4 own,shifted;
void main() {
  mat4 m=local;
  if (skinned) {
    m=skin()*local;
  }
  within=(m*vec4(position,1.)).xyz;
  world=(place*vec4(within,1.)).xyz;
  n=upright*(mat3(m)*normal);
  st=uv;
  gl_Position=own=project(world);
  shifted=bend>0. ? project(world-normalize(n)*bend/squash) : own;
}`;

const OPEN = `vec3 shelter(vec3 world, vec3 normal, out float outside) { outside=1.; return vec3(1.); }`;
const fragment = (finish, shelter) => `#version 300 es
precision highp float;
in vec3 world,n,within;
in vec2 st;
in vec4 own,shifted;
uniform sampler2D base,surface,bumps;
uniform vec4 color;
uniform vec3 glow,sun,sunColor,sky,ground,squash,eye;
uniform vec2 metalRough;
uniform float wet;
uniform bool textured,bumpy,ortho,staged,added;
uniform vec4 lamps[${LAMPS}];
uniform vec3 lampColors[${LAMPS}];
uniform int lampCount;
layout(location=0) out vec4 result;
layout(location=1) out vec4 surfaceInfo;
${shelter}
${nearbyGLSL}
${finish}
${cloakGLSL}
vec3 bumped(vec3 N, vec3 p) {
  vec3 dp=dFdx(p),dq=dFdy(p); vec2 du=dFdx(st),dv=dFdy(st);
  vec3 a=cross(dq,N),b=cross(N,dp),t=a*du.x+b*dv.x,u=a*du.y+b*dv.y;
  float s=max(dot(t,t),dot(u,u));
  if (s<1e-12) return N;
  vec3 m=texture(bumps,st).xyz*2.-1.;
  // Both viewers' worlds are mirrored, which turns the texture's axes round.
  float hand=dot(cross(dp,dq),N)<0.?-1.:1.;
  return normalize((t*m.x-u*m.y)*hand*inversesqrt(s)+N*m.z);
}
void main() {
  vec4 paint=color; float metal=metalRough.x,rough=metalRough.y;
  // Physical space: some viewers squash height, which would bend the light.
  vec3 p=world*squash,V=ortho?normalize(eye):normalize(eye-p),N=normalize(n);
  if (dot(N,V)<0.) N=-N;
  if (textured) {
    vec4 t=texture(base,st); paint*=t;
    vec3 s=texture(surface,st).rgb; rough*=s.g; metal*=s.b;
  }
  if (bumpy) N=bumped(N,p);
  float outside; vec3 reach=shelter(world,N,outside);
  // Rain darkens and smooths what faces the sky.
  float soaked=wet*outside*smoothstep(-.2,.7,N.z)*(1.-.6*metal);
  paint.rgb*=1.-.22*soaked; rough=clamp(rough*(1.-.45*soaked),.08,1.);
  float up=.5+.5*N.z,k=max(0.,dot(N,V));
  vec3 H=normalize(sun+V),R=reflect(-V,N),f0=mix(vec3(.04),paint.rgb,metal);
  float a=rough*rough,d=dot(N,H)*dot(N,H)*(a*a-1.)+1.;
  float lobe=min(12.,a*a/(3.1416*d*d))*.25/mix(.25,1.,a);
  // Weaker than physical: small figures would get a pale outline.
  vec3 fresnel=f0+.3*(max(vec3(1.-rough),f0)-f0)*pow(1.-k,5.);
  // A soft room: bright above, dark at the horizon, warm below.
  float h=mix(R.z,N.z,rough),band=smoothstep(-.25,.55,h);
  vec3 room=mix(ground,sky,band)*(1.+1.3*(1.-rough)*smoothstep(.45,.75,h));
  vec3 lit=paint.rgb*(1.-metal)*(mix(ground,sky,up)+sunColor*max(0.,dot(N,sun)));
  lit+=fresnel*room+f0*sunColor*lobe*max(0.,dot(N,sun));
  lit=lit*reach+glow;
  // The craft's own fire and muzzle flashes, on the craft itself.
  for (int i=0;i<lampCount;i++) {
    vec3 to=lamps[i].xyz-p; float d2=dot(to,to),near=max(0.,1.-d2*d2/pow(lamps[i].w,4.));
    lit+=paint.rgb*(1.-.5*metal)*lampColors[i]*max(0.,dot(N,to)*inversesqrt(d2))*near*near/max(d2,.01)/3.1416;
  }
  lit=lit/(1.+.06*lit)*1.04;
  vec3 rgb=mix(12.92*lit,1.055*pow(max(lit,vec3(1e-5)),vec3(1./2.4))-.055,step(.0031308,lit));
  // Shots and fires add to the shown colour, as they do on the scenery, so a
  // figure brightens as much as the wall behind it. Metal mirrors them.
  rgb+=nearbyLight(world,normalize(mix(N,R,metal*(1.-rough))))*(.16+.84*pow(paint.rgb,vec3(1./2.2)));
  vec3 seen=finish(clamp(rgb,0.,1.),N,world);
  // Haze hides a flame, but a flame must not add the haze a second time.
  if (added) seen=max(vec3(0.),seen-finish(vec3(0.),N,world));
  if (cloak.x>0.) seen=cloaked(seen,within,k,own,shifted);
  result=vec4(seen,paint.a);
  surfaceInfo=vec4(N*.5+.5,metal*(1.-rough)*.25);
}`;

export function createPen(gl, { project, finish, shelter = OPEN }) {
  const program = gl.createProgram();
  for (const [type, source] of [[gl.VERTEX_SHADER, vertex(project)], [gl.FRAGMENT_SHADER, fragment(finish, shelter)]]) {
    const shader = gl.createShader(type);
    gl.shaderSource(shader, source);
    gl.compileShader(shader);
    if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(shader));
    gl.attachShader(program, shader);
    gl.deleteShader(shader);
  }
  gl.linkProgram(program);
  if (!gl.getProgramParameter(program, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(program));
  const fields = createFields(gl, { project, finish }), kept = {};
  const found = new Map(), at = (name) => {
    if (!found.has(name)) found.set(name, gl.getUniformLocation(program, name));
    return found.get(name);
  };
  const before = gl.getParameter(gl.CURRENT_PROGRAM);
  gl.useProgram(program);
  for (const [name, unit] of Object.entries(UNITS)) gl.uniform1i(at(name), unit);
  gl.uniform1i(at("behind"), UNITS.base); // until a cloak brings its own
  gl.useProgram(before);

  const textures = new Map();
  function picture(map, format, size) {
    if (!map) return null;
    if (textures.has(map.uuid)) return textures.get(map.uuid);
    const t = gl.createTexture();
    let image = map.image;
    if (image.width > size) {
      image = new OffscreenCanvas(size, size * map.image.height / map.image.width);
      image.getContext("2d").drawImage(map.image, 0, 0, image.width, image.height);
    }
    gl.activeTexture(gl.TEXTURE0 + UNITS.base);
    gl.bindTexture(gl.TEXTURE_2D, t);
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false);
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
    gl.texImage2D(gl.TEXTURE_2D, 0, format, gl.RGBA, gl.UNSIGNED_BYTE, image);
    map.image.close?.(); // the decoded copy is as large as the texture
    gl.generateMipmap(gl.TEXTURE_2D);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    gl.activeTexture(gl.TEXTURE0);
    textures.set(map.uuid, t);
    return t;
  }

  // Levels made by tiers.py differ only in their indices, so they share the vertices.
  function buffer(geometry, made) {
    if (made.has(geometry)) return made.get(geometry);
    const vao = gl.createVertexArray();
    gl.bindVertexArray(vao);
    const buffers = [gl.createBuffer()], fields = [["position", 3], ["normal", 3], ["uv", 2], ["skinIndex", 4], ["skinWeight", 4]];
    fields.forEach(([name, n], slot) => {
      const from = geometry.attributes[name];
      if (!from) return;
      if (!made.has(from)) {
        const data = new Float32Array(from.count * n);
        for (let i = 0; i < from.count; i++) for (let k = 0; k < n; k++) data[i * n + k] = from.getComponent(i, k);
        made.set(from, gl.createBuffer());
        buffers.push(made.get(from));
        gl.bindBuffer(gl.ARRAY_BUFFER, made.get(from));
        gl.bufferData(gl.ARRAY_BUFFER, data, gl.STATIC_DRAW);
      }
      gl.bindBuffer(gl.ARRAY_BUFFER, made.get(from));
      gl.enableVertexAttribArray(slot);
      gl.vertexAttribPointer(slot, n, gl.FLOAT, false, 0, 0);
    });
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, buffers[0]);
    gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint32Array(geometry.index.array), gl.STATIC_DRAW);
    gl.bindVertexArray(null);
    return { vao, buffers, count: geometry.index.count };
  }

  /** Copy a loaded model to this context. Upload once; pose `root` freely after.
   *  `size` limits the width of its textures, for models that stay small. */
  function upload(root, size = Infinity) {
    const parts = [], shells = [], made = new Map(); // vertex buffers by the data they hold
    root.traverse((mesh) => {
      if (!mesh.isMesh) return;
      if (mesh.userData.field) {
        fields.shape(mesh.geometry);
        return shells.push(mesh);
      }
      const m = mesh.material;
      if (mesh.isSkinnedMesh && mesh.skeleton.bones.length > BONES) throw Error(`${mesh.name} has more than ${BONES} bones`);
      parts.push({ mesh, errors: mesh.geometry.levels?.errors, levels: (mesh.geometry.levels ?? [mesh.geometry]).map((g) => buffer(g, made)), base: picture(m.map, gl.SRGB8_ALPHA8, size), surface: picture(m.roughnessMap, gl.RGBA8, size), bumps: picture(m.normalMap, gl.RGBA8, size),
        material: m, metalRough: [m.metalness, m.roughness], added: m.blending === T.AdditiveBlending });
    });
    const last = (p) => (p.added ? 2 : p.material.transparent ? 1 : 0), lamps = [];
    parts.sort((a, b) => last(a) - last(b));
    root.traverse((o) => { if (o.isPointLight) lamps.push(o); });
    return { root, parts, shells, lamps };
  }

  /** Free what upload() made, once nothing draws the model. */
  function release({ parts }) {
    for (const p of parts) {
      for (const { vao, buffers } of p.levels) {
        gl.deleteVertexArray(vao);
        buffers.forEach((b) => gl.deleteBuffer(b));
      }
      for (const t of [p.base, p.surface, p.bumps]) if (t) gl.deleteTexture(t);
    }
    const gone = new Set(parts.flatMap((p) => [p.base, p.surface, p.bumps]));
    for (const [id, t] of textures) if (gone.has(t)) textures.delete(id);
  }

  let squash = [1, 1, 1], windows = windowLight(0);
  /** Select the program and set uniforms by name: the light, and those of the
   *  viewer's own GLSL. `squash` turns its world into one with equal axes.
   *  Everything stays set until it is named again, `sceneLight` too. */
  function use({ sceneLight: frame, night, ...values }) {
    gl.useProgram(program);
    if (frame !== undefined) {
      bindNearby(gl, program, frame);
      Object.assign(values, { staged: !!frame, wet: +(frame?.wet ?? 0) });
      if (frame) Object.assign(values, { sun: frame.sun, sunColor: frame.sunColor, sky: frame.sky, ground: frame.ground, squash: [1, 1, frame.rise] });
    }
    Object.assign(kept, values);
    squash = values.squash ?? squash;
    if (night !== undefined) windows = windowLight(night);
    for (const [name, v] of Object.entries(values)) {
      if (typeof v === "boolean") gl.uniform1i(at(name), v ? 1 : 0);
      else if (typeof v === "number") gl.uniform1f(at(name), v);
      else gl[`uniform${v.length}fv`](at(name), v);
    }
  }

  const rows = new Float32Array(BONES * 12), shown = (o) => !o || (o.visible && shown(o.parent)), bind = new T.Matrix4(), turn = new T.Matrix3();
  /** Draw one copy, after use(). */
  function draw({ root, parts, shells = [], lamps }, place, scale = Infinity, held, cloak = null) {
    root.updateMatrixWorld(true);
    const hides = cloak?.veil > 0.002;
    gl.uniform4f(at("cloak"), hides ? cloak.veil : 0, (cloak?.time ?? 0) % 1000, cloak?.look.pattern ?? 0, SEEN);
    gl.uniform1f(at("bend"), hides ? cloak.look.bend * cloak.size : 0);
    if (hides) {
      gl.uniform3fv(at("cloakTint"), cloak.look.color);
      gl.uniform1i(at("behind"), fields.grab());
    }
    // The brightest lamps, in the space with equal axes that the light uses.
    const burning = lamps.filter((l) => l.intensity > 0.01).sort((a, b) => b.intensity - a.intensity).slice(0, LAMPS);
    gl.uniform1i(at("lampCount"), burning.length);
    if (burning.length) {
      const flat = new T.Matrix4().makeScale(...squash).multiply(place), size = flat.getMaxScaleOnAxis();
      gl.uniform4fv(at("lamps[0]"), burning.flatMap((l) => [...new T.Vector3().setFromMatrixPosition(l.matrixWorld).applyMatrix4(flat), l.distance * size]));
      gl.uniform3fv(at("lampColors[0]"), burning.flatMap((l) => l.color.toArray().map((v) => v * l.intensity * size * size)));
    }
    gl.uniformMatrix4fv(at("place"), false, place.elements);
    turn.setFromMatrix4(new T.Matrix4().makeScale(...squash).multiply(place));
    gl.uniformMatrix3fv(at("upright"), false, turn.elements);
    for (const p of parts) {
      // A cloaked hull is solid: what shows through it is bent, not blended.
      const m = p.material, bent = hides && !p.added, clear = m.transparent && !bent;
      if (!m.visible || !shown(p.mesh)) continue;
      const skin = p.mesh.isSkinnedMesh && p.mesh.skeleton;
      gl.uniform1i(at("skinned"), skin ? 1 : 0);
      if (skin) {
        skin.update();
        const m = skin.boneMatrices;
        for (let i = 0; i < skin.bones.length; i++) for (let row = 0; row < 3; row++) for (let k = 0; k < 4; k++) rows[i * 12 + row * 4 + k] = m[i * 16 + k * 4 + row];
        gl.uniform4fv(at("bones"), rows);
      }
      gl.uniformMatrix4fv(at("local"), false, (skin ? bind.copy(p.mesh.bindMatrix) : p.mesh.matrixWorld).elements);
      gl.uniform4f(at("color"), m.color.r, m.color.g, m.color.b, bent ? 1 : m.opacity);
      const bright = m.userData.window ? m.userData.window * windows : m.emissiveIntensity;
      gl.uniform3f(at("glow"), m.emissive.r * bright, m.emissive.g * bright, m.emissive.b * bright);
      gl.uniform2fv(at("metalRough"), p.metalRough);
      gl.uniform1i(at("textured"), p.base ? 1 : 0);
      gl.uniform1i(at("added"), p.added ? 1 : 0);
      gl.uniform1i(at("bumpy"), p.bumps ? 1 : 0);
      for (const [name, unit] of Object.entries(UNITS)) {
        gl.activeTexture(gl.TEXTURE0 + unit);
        gl.bindTexture(gl.TEXTURE_2D, p[name]);
      }
      if (clear) { gl.enable(gl.BLEND); gl.blendFuncSeparate(gl.SRC_ALPHA, p.added ? gl.ONE : gl.ONE_MINUS_SRC_ALPHA, p.added ? gl.ZERO : gl.ONE, p.added ? gl.ONE : gl.ONE_MINUS_SRC_ALPHA); }
      const open = p.added || p.material.userData.fading;
      if (open) gl.depthMask(false);
      const cull = p.added && gl.isEnabled(gl.CULL_FACE);
      if (cull) gl.disable(gl.CULL_FACE);
      // The hull, each pod and each donor of a suit part decide for themselves.
      const level = p.errors ? choose(p.errors, scale, held?.get(p.errors)) : 0;
      if (p.errors) held?.set(p.errors, level);
      const shape = p.levels[Math.min(level, p.levels.length - 1)];
      gl.bindVertexArray(shape.vao);
      gl.drawElements(gl.TRIANGLES, shape.count, gl.UNSIGNED_INT, 0);
      if (clear) gl.disable(gl.BLEND);
      if (open) gl.depthMask(true);
      if (cull) gl.enable(gl.CULL_FACE);
    }
    gl.bindVertexArray(null);
    gl.activeTexture(gl.TEXTURE0);
    const round = shells.filter((o) => o.userData.field.power > 0 && shown(o));
    if (!round.length) return;
    fields.draw(round.map((o) => ({ ...o.userData.field, place: new T.Matrix4().multiplyMatrices(place, o.matrixWorld).elements })), kept);
    gl.useProgram(program);
  }
  return { use, upload, release, draw, fields };
}

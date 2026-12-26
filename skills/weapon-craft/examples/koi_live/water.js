// Water out of three things: a pond that mirrors and carries rings, drops, and a jet that is one connected tube and breaks up at its end
import * as T from "three"; import { Reflector } from "three/examples/jsm/objects/Reflector.js";
const TAU = 2 * Math.PI, sat = (x) => Math.min(1, Math.max(0, x)); export const RINGS = 28;
export class Pond {
  constructor(scene, w, h, sun) {
    this.i = 0; const rings = Array.from({ length: RINGS }, () => new T.Vector4(0, 0, -99, 0));
    this.o = new Reflector(new T.PlaneGeometry(240, 240), { textureWidth: w, textureHeight: h, clipBias: .002, multisample: 4, shader: { name: "Pond", uniforms: { color: { value: null }, tDiffuse: { value: null }, textureMatrix: { value: null }, time: { value: 0 }, eye: { value: new T.Vector3() }, sun: { value: sun.clone().normalize() }, rings: { value: rings } },
      vertexShader: "uniform mat4 textureMatrix; varying vec4 U; varying vec3 P; void main(){ U = textureMatrix * vec4(position, 1.); P = (modelMatrix * vec4(position, 1.)).xyz; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }",
      fragmentShader: `uniform vec3 color, eye, sun; uniform sampler2D tDiffuse; uniform float time; uniform vec4 rings[${RINGS}]; varying vec4 U; varying vec3 P;
vec2 wave(vec2 p){ vec2 g = vec2(0.); float a = .010; mat2 m = mat2(.8, -.6, .6, .8); vec2 d = vec2(1., .25); float f = .8; for (int i = 0; i < 6; i++) { g += a * f * d * cos(dot(d, p) * f + time * (.7 + f * .35)); d = m * d; f *= 1.75; a *= .60; } return g; }
void main(){ vec3 V = P - eye; float dist = length(V); V /= dist; vec2 g = wave(P.xz) * 1. / (1. + dist * .035);
 for (int i = 0; i < ${RINGS}; i++) { vec4 r = rings[i]; float a = time - r.z; if (a < 0. || a > 3.2) continue; vec2 q = P.xz - r.xy; float d = length(q) + 1e-4, front = a * 1.35, x = d - front; float w = exp(-x * x * 9.) * exp(-a * 1.3) * r.w / (.35 + d * .6); g += q / d * w * cos(x * 11.) * 1.0; }
 vec3 N = normalize(vec3(-g.x, 1., -g.y)); float F = .02 + .98 * pow(1. - max(0., dot(-V, N)), 5.); vec2 uv = U.xy / U.w + vec2(N.x, N.z) * vec2(.9, -1.1) * min(.12, 1.4 / dist); vec3 refl = texture2D(tDiffuse, clamp(uv, .002, .998)).rgb;
 vec3 deep = mix(vec3(.004, .040, .046), vec3(.012, .11, .10), smoothstep(-.06, .10, g.x + g.y)); vec3 H = normalize(sun - V); float s = pow(max(0., dot(N, H)), 420.) * 5.; vec3 c = mix(deep, refl, clamp(F * 1.0 + .10, 0., .96)) + vec3(1., .78, .5) * s; gl_FragColor = vec4(c, 1.); }` } });
    this.o.rotation.x = -Math.PI / 2; this.u = this.o.material.uniforms; scene.add(this.o);
  }
  ring(x, z, t, k) { this.u.rings.value[this.i = (this.i + 1) % RINGS].set(x, z, t, k); }
  draw(t, cam) { this.u.time.value = t; this.u.eye.value.copy(cam.position); }
}
// clear water without real refraction: dark inside, bright rim, a sharp light spot
export const waterMat = (sun) => new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, uniforms: { sun: { value: sun.clone().normalize() } }, vertexShader: "varying vec3 N, V; void main(){ vec4 p = vec4(position, 1.); vec3 n = normal;\n#ifdef USE_INSTANCING\n p = instanceMatrix * p; mat3 m = mat3(instanceMatrix); n = m * (n / vec3(dot(m[0], m[0]), dot(m[1], m[1]), dot(m[2], m[2]) + 1e-9));\n#endif\n vec4 w = modelMatrix * p; N = normalize(mat3(modelMatrix) * n); V = normalize(cameraPosition - w.xyz); gl_Position = projectionMatrix * viewMatrix * w; }",
  fragmentShader: "varying vec3 N, V; uniform vec3 sun; void main(){ vec3 n = normalize(N); if (!gl_FrontFacing) n = -n; float f = pow(1. - max(0., dot(n, V)), 2.2); vec3 r = reflect(-V, n); vec3 sky = mix(vec3(.10, .34, .38), vec3(.98, .72, .48), smoothstep(-.1, .55, r.y)); vec3 back = mix(vec3(.05, .42, .46), vec3(.55, .95, .92), smoothstep(-.7, .7, dot(-V, sun))); float s = pow(max(0., dot(r, sun)), 60.) * 3. + pow(max(0., dot(normalize(sun + V), n)), 160.) * 3.; vec3 c = mix(back * .75, sky, .25 + .75 * f) + vec3(1., .92, .8) * s; gl_FragColor = vec4(c, clamp(.38 + .62 * f + s, 0., 1.)); }" });
export class Drops {
  constructor(scene, n, mat) { this.n = n; this.i = 0; this.d = Array.from({ length: n }, () => ({ on: false })); this.o = new T.InstancedMesh(new T.IcosahedronGeometry(1, 2), mat, n); this.o.frustumCulled = false; scene.add(this.o); this.m = new T.Matrix4(); this.q = new T.Quaternion(); this.up = new T.Vector3(0, 1, 0); }
  add(p, v, size, o = {}) { const d = this.d[this.i = (this.i + 1) % this.n]; Object.assign(d, { on: true, p: p.clone(), v: v.clone(), s: size, age: 0, pull: null, life: 9, land: true }, o); }
  step(dt, t, pond) { for (const d of this.d) { if (!d.on) continue; d.age += dt; if (d.pull) d.pull(d, dt); else { d.v.y -= 9.8 * dt; d.v.multiplyScalar(1 - .25 * dt); } d.p.addScaledVector(d.v, dt); if (d.age > d.life) d.on = false; else if (d.p.y < 0 && d.land && d.v.y < 0) { d.on = false; if (d.s > .028) pond.ring(d.p.x, d.p.z, t, Math.min(.5, d.s * 5)); } } }
  draw() { this.d.forEach((d, i) => { if (!d.on) { this.o.setMatrixAt(i, this.m.makeScale(0, 0, 0)); return; } const sp = d.v.length(), k = 1 + Math.min(1.1, sp * .06); this.q.setFromUnitVectors(this.up, sp > .01 ? d.v.clone().divideScalar(sp) : this.up); const s = d.s * Math.min(1, d.age * 14 + .2) * Math.min(1, (d.life - d.age) * 6); this.o.setMatrixAt(i, this.m.compose(d.p, this.q, new T.Vector3(s / Math.sqrt(k), s * k, s / Math.sqrt(k)))); }); this.o.instanceMatrix.needsUpdate = true; }
}
export class Jet {                                          // every bit of water that left the muzzle flies on its own; the tube goes through all of them
  constructor(scene, mat, n = 150, sides = 10) { this.N = n; this.S = sides; this.h = []; const g = this.g = new T.BufferGeometry(); g.setAttribute("position", new T.BufferAttribute(new Float32Array(n * sides * 3), 3)); g.setAttribute("normal", new T.BufferAttribute(new Float32Array(n * sides * 3), 3)); const I = []; for (let i = 0; i < n - 1; i++) for (let j = 0; j < sides; j++) { const a = i * sides + j, b = i * sides + (j + 1) % sides; I.push(a, a + sides, b, b, a + sides, b + sides); } g.setIndex(I); this.o = new T.Mesh(g, mat); this.o.frustumCulled = false; scene.add(this.o); }
  push(p, v, r, seed) { this.h.unshift({ p: p.clone(), v: v.clone(), r, age: 0, seed }); if (this.h.length > this.N) this.h.pop(); }
  step(dt, hit) { for (const q of this.h) { q.age += dt; q.v.y -= 9.8 * dt; q.p.addScaledVector(q.v, dt); } while (this.h.length && hit(this.h.at(-1))) this.h.pop(); }
  draw() {
    const H = this.h, n = H.length, P = this.g.attributes.position, Q = this.g.attributes.normal; this.o.visible = n > 3; if (n < 4) return; let up = new T.Vector3(0, 1, 0);
    for (let i = 0; i < this.N; i++) { const q = H[Math.min(i, n - 1)], a = H[Math.max(0, Math.min(i, n - 1) - 1)].p, b = H[Math.min(n - 1, i + 1)].p, d = b.clone().sub(a).normalize(), s = d.clone().cross(up).normalize(), u = s.clone().cross(d), beads = 1 + sat(q.age * 3.2) * .55 * Math.sin(q.seed * .55) + .10 * Math.sin(q.seed * 1.7 + q.age * 30), r = i >= n - 1 || (i === 0 && q.age > .02) ? 0 : q.r * beads * (1 + q.age * .7) * Math.min(1, (n - 1 - i) / 3); for (let j = 0; j < this.S; j++) { const w = TAU * j / this.S, c = Math.cos(w), e = Math.sin(w), k = i * this.S + j; P.setXYZ(k, q.p.x + (s.x * c + u.x * e) * r, q.p.y + (s.y * c + u.y * e) * r, q.p.z + (s.z * c + u.z * e) * r); Q.setXYZ(k, s.x * c + u.x * e, s.y * c + u.y * e, s.z * c + u.z * e); } }
    P.needsUpdate = Q.needsUpdate = true;
  }
}

// The effects. Every one is made of things Roblox has too: flakes (ParticleEmitter), tip lines (Trail), dial and crescent (flat meshes with a picture), small moths (two cards), shards (parts).
import * as T from "three";
const TAU = 2 * Math.PI, sat = (x) => Math.min(1, Math.max(0, x)), smooth = (a, b, x) => { x = sat((x - a) / (b - a)); return x * x * (3 - 2 * x); };
export const random = (s) => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const ADD = { transparent: true, depthWrite: false, blending: T.AdditiveBlending };

export class Flakes {                                       // wing scales: tiny plates that turn while they sink, so they blink
  constructor(scene, n, seed = 5) {
    this.n = n; this.r = random(seed); this.i = 0; this.p = new Float32Array(n * 3); this.v = new Float32Array(n * 3); this.a = new Float32Array(n * 4); this.c = new Float32Array(n * 3); this.life = new Float32Array(n).fill(-1); this.age = new Float32Array(n); this.drag = new Float32Array(n);
    const g = this.g = new T.BufferGeometry(); g.setAttribute("position", new T.BufferAttribute(this.p, 3)); g.setAttribute("a", new T.BufferAttribute(this.a, 4)); g.setAttribute("c", new T.BufferAttribute(this.c, 3));
    this.u = { scale: { value: 900 } }; this.m = new T.ShaderMaterial({ ...ADD, uniforms: this.u, vertexShader: "attribute vec4 a; attribute vec3 c; varying vec4 A; varying vec3 C; uniform float scale; void main(){ vec4 q = modelViewMatrix * vec4(position, 1.); A = a; C = c; float s = a.x * scale / -q.z; gl_PointSize = clamp(s, 1.5, 90.); A.y *= min(1., s / 1.5); gl_Position = projectionMatrix * q; if (a.y <= 0.) gl_Position = vec4(9.); }",
      fragmentShader: "varying vec4 A; varying vec3 C; void main(){ vec2 p = gl_PointCoord * 2. - 1.; float k = cos(A.z), s = sin(A.z); p = mat2(k, -s, s, k) * p; float blink = abs(cos(A.w)); float body = smoothstep(.62, .40, length(vec2(p.x / (.25 + .55 * blink), p.y))); float halo = exp(-dot(p, p) * 5.) * .35; gl_FragColor = vec4(C * (body * (.35 + 1.5 * pow(blink, 5.)) + halo) * A.y, 1.);\n#include <colorspace_fragment>\n}" });
    this.o = new T.Points(g, this.m); this.o.frustumCulled = false; scene.add(this.o);
  }
  add(p, v, life, size, col, drag = 1.6) { const i = this.i = (this.i + 1) % this.n, r = this.r; this.p.set([p.x, p.y, p.z], i * 3); this.v.set([v.x, v.y, v.z], i * 3); this.life[i] = life; this.age[i] = 0; this.a.set([size, 0, r() * TAU, r() * TAU], i * 4); this.c.set([col.r, col.g, col.b], i * 3); this.drag[i] = drag; }
  step(dt, t) {
    for (let i = 0; i < this.n; i++) {
      const k = i * 3, q = i * 4; if (this.life[i] <= 0) { this.a[q + 1] = 0; continue; } const u = (this.age[i] += dt) / this.life[i]; if (u >= 1) { this.life[i] = 0; this.a[q + 1] = 0; continue; }
      const x = this.p[k], y = this.p[k + 1], z = this.p[k + 2], f = Math.exp(-this.drag[i] * dt), w = .9 * dt; this.v[k] = this.v[k] * f + w * Math.sin(y * 1.7 + t * 1.1 + i); this.v[k + 1] = this.v[k + 1] * f + w * (.55 * Math.sin(x * 1.3 + t * .9 + i * 2) - .42); this.v[k + 2] = this.v[k + 2] * f + w * Math.sin(x * 1.5 + y + t + i * 3);
      this.p[k] += this.v[k] * dt; this.p[k + 1] += this.v[k + 1] * dt; this.p[k + 2] += this.v[k + 2] * dt; this.a[q + 1] = Math.min(1, u * 9) * (1 - u) ** 1.3; this.a[q + 2] += dt * 1.2 * (i % 2 ? 1 : -1); this.a[q + 3] += dt * (3 + i % 5);
    }
    for (const n of ["position", "a", "c"]) this.g.attributes[n].needsUpdate = true;
  }
}

export class Line {                                         // the thin line a wing tip leaves in the air
  constructor(scene, color, width = .05, keep = .34) { this.keep = keep; this.w = width; this.h = []; this.N = 48; const g = this.g = new T.BufferGeometry(); this.p = new Float32Array(this.N * 6); this.al = new Float32Array(this.N * 4); const I = []; for (let i = 0; i < this.N - 1; i++) I.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2);
    g.setAttribute("position", new T.BufferAttribute(this.p, 3)); g.setAttribute("e", new T.BufferAttribute(this.al, 2)); g.setIndex(I); this.o = new T.Mesh(g, new T.ShaderMaterial({ ...ADD, side: T.DoubleSide, uniforms: { col: { value: new T.Color(color) }, k: { value: 0 } }, vertexShader: "attribute vec2 e; varying vec2 E; void main(){ E = e; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }", fragmentShader: "uniform vec3 col; uniform float k; varying vec2 E; void main(){ float s = clamp(1. - E.y * E.y, 0., 1.); gl_FragColor = vec4((col * s + vec3(.8, 1., .95) * pow(s, 6.)) * E.x * k, 1.);\n#include <colorspace_fragment>\n}" })); this.o.frustumCulled = false; scene.add(this.o); }
  push(p, t) { this.h.unshift({ p: p.clone(), t }); while (this.h.length && t - this.h.at(-1).t > this.keep) this.h.pop(); }
  draw(cam, t, k) {
    this.o.material.uniforms.k.value = k; const H = this.h, n = H.length; if (n < 3) { this.al.fill(0); this.p.fill(0); } else for (let i = 0; i < this.N; i++) {
      const f = i / (this.N - 1) * (n - 1), j = Math.min(n - 2, Math.floor(f)), p = H[j].p.clone().lerp(H[j + 1].p, f - j), a = H[Math.max(0, j - 1)].p, b = H[Math.min(n - 1, j + 2)].p, u = sat((t - H[j].t) / this.keep), s = b.clone().sub(a).cross(p.clone().sub(cam.position)).normalize().multiplyScalar(this.w * (1 - u) * Math.min(1, i / 4)); this.p.set([p.x + s.x, p.y + s.y, p.z + s.z, p.x - s.x, p.y - s.y, p.z - s.z], i * 6); const sp = Math.min(1, a.distanceTo(b) / Math.max(1e-4, Math.abs(H[Math.max(0, j - 1)].t - H[Math.min(n - 1, j + 2)].t)) / 7); this.al.set([(1 - u) ** 1.5 * sp, 1, (1 - u) ** 1.5 * sp, -1], i * 4);
    } this.g.attributes.position.needsUpdate = this.g.attributes.e.needsUpdate = true;
  }
}

export class Crescent {                                     // built from the real way of the blade, painted like a wing; then it flies on alone
  constructor(scene, map, lit) {
    this.M = 120; this.R = 8; const n = (this.M + 1) * (this.R + 1), g = this.g = new T.BufferGeometry(), I = [], uv = new Float32Array(n * 2); this.p = new Float32Array(n * 3);
    for (let i = 0; i <= this.M; i++) for (let j = 0; j <= this.R; j++) { uv.set([i / this.M, j / this.R], (i * (this.R + 1) + j) * 2); if (i < this.M && j < this.R) { const a = i * (this.R + 1) + j, b = a + this.R + 1; I.push(a, b, a + 1, b, b + 1, a + 1); } }
    g.setAttribute("position", new T.BufferAttribute(this.p, 3)); g.setAttribute("uv", new T.BufferAttribute(uv, 2)); g.setIndex(I);
    this.u = { map: { value: map }, lit: { value: lit }, head: { value: 0 }, k: { value: 0 }, burn: { value: 0 }, gain: { value: 1 } };
    this.o = new T.Mesh(g, new T.ShaderMaterial({ uniforms: this.u, side: T.DoubleSide, transparent: true, depthWrite: false, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor, vertexShader: "varying vec2 U; void main(){ U = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }",
      fragmentShader: `uniform sampler2D map, lit; uniform float head, k, burn, gain; varying vec2 U;
float h(vec2 p){ return fract(sin(dot(p, vec2(12.99, 78.23))) * 43758.5); } float ns(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }
void main(){ vec4 c = texture2D(map, U); vec3 l = texture2D(lit, U).rgb; float on = smoothstep(head, head - .02, U.x); float n = ns(U * vec2(46., 12.)) * .65 + ns(U * vec2(110., 30.)) * .35; float mid = 1. - abs(U.x * 2. - 1.); float b = burn * 1.75 - mid * .55 - n * .5; float gone = smoothstep(.02, .0, b), rim = smoothstep(-.10, 0., b) * gone * step(.001, burn);
 float ends = smoothstep(0., .10, U.x) * smoothstep(1., .93, U.x); float a = c.a * on * gone * ends * k; vec3 col = pow(c.rgb, vec3(1.8)); float front = smoothstep(.10, 0., head - U.x) * on * step(head, .999); gl_FragColor = vec4(col * a * .75 + pow(l, vec3(1.4)) * gain * on * gone * ends * k + vec3(.55, 1., .85) * (rim * 1.8 + front * 1.4) * a, a * .92);\n#include <colorspace_fragment>\n}` }));
    this.o.frustumCulled = false; this.o.visible = false; scene.add(this.o); this.way = [];
  }
  start() { this.way = []; this.o.visible = true; this.o.position.set(0, 0, 0); this.o.quaternion.identity(); this.o.scale.setScalar(1); this.u.burn.value = 0; this.mid = null; }
  push(tip, low, part) { this.way.push([tip.clone(), low.clone(), part]); }           // part 0..1 = share of the whole cut, so the picture is not stretched where the blade is fast
  fill(done) {                                              // done 0..1 = how much of the cut has happened
    const W = this.way, n = W.length; if (n < 2) return; this.u.head.value = done;
    const curve = (j, s, u) => { const p1 = W[j][s], p2 = W[j + 1][s], a = W[Math.max(0, j - 1)], b = W[Math.min(n - 1, j + 2)], d = W[j + 1][2] - W[j][2], m1 = p2.clone().sub(a[s]).multiplyScalar(d / Math.max(1e-6, W[j + 1][2] - a[2])), m2 = b[s].clone().sub(p1).multiplyScalar(d / Math.max(1e-6, b[2] - W[j][2])), q = u * u, c = q * u; return p1.clone().multiplyScalar(2 * c - 3 * q + 1).addScaledVector(m1, c - 2 * q + u).addScaledVector(p2, 3 * q - 2 * c).addScaledVector(m2, c - q); };      // the blade is so fast that straight lines between two steps would show corners
    let j = 0; for (let i = 0; i <= this.M; i++) { const u = i / this.M, at = Math.min(u, W[n - 1][2]); while (j < n - 2 && W[j + 1][2] < at) j++; const f = j + sat((at - W[j][2]) / Math.max(1e-6, W[j + 1][2] - W[j][2])), t = curve(j, 0, f - j), l = curve(j, 1, f - j), k = .10 + .90 * Math.sin(Math.PI * u) ** .75; l.lerpVectors(t, l, k); const o = t.clone().sub(l).normalize().multiplyScalar(.22 * k); for (let q = 0; q <= this.R; q++) { const p = l.clone().lerp(t, q / this.R).addScaledVector(o, q / this.R); this.p.set([p.x, p.y, p.z], (i * (this.R + 1) + q) * 3); } }
    this.g.attributes.position.needsUpdate = true;
  }
  loose(c) { for (let i = 0; i < this.p.length; i += 3) { this.p[i] -= c.x; this.p[i + 1] -= c.y; this.p[i + 2] -= c.z; } this.g.attributes.position.needsUpdate = true; this.o.position.copy(c); this.mid = c.clone(); }
  point(u, v) { const i = Math.round(u * this.M), j = Math.round(v * this.R), k = (i * (this.R + 1) + j) * 3; this.o.updateMatrixWorld(); return this.o.localToWorld(new T.Vector3(this.p[k], this.p[k + 1], this.p[k + 2])); }
}

export class Moths {                                        // small moths with the wings of the sword; path(i, age, t) gives the place, they look where they fly
  constructor(scene, map, n) {
    this.n = n; this.list = Array.from({ length: n }, () => ({ born: 1e9, size: 0 })); const g = new T.PlaneGeometry(4, 2.1, 6, 3); g.translate(0, 1.05, 0);
    const mat = this.mat = new T.MeshBasicMaterial({ map, transparent: true, alphaTest: .35, side: T.DoubleSide }); this.wing = [0, 1].map(() => { const m = new T.InstancedMesh(g, mat, n); m.frustumCulled = false; scene.add(m); return m; }); const b = new T.LatheGeometry([[0, -.62], [.07, -.5], [.10, -.2], [.12, .05], [.17, .25], [.16, .42], [.09, .56], [0, .62]].map((p) => new T.Vector2(...p)), 8); b.rotateZ(-Math.PI / 2); b.translate(.15, 0, 0); this.body = new T.InstancedMesh(b, new T.MeshBasicMaterial({ color: 0xd9cfa8 }), n); this.body.frustumCulled = false; scene.add(this.body);
  }
  draw(t, path) {
    const m = new T.Matrix4(), z = new T.Matrix4().makeScale(0, 0, 0), X = new T.Vector3(), Yv = new T.Vector3(), Z = new T.Vector3();
    this.list.forEach((q, i) => {
      const a = t - q.born; if (a < 0 || q.size <= 0) { for (const o of [...this.wing, this.body]) o.setMatrixAt(i, z); return; }
      const p = path(i, a, t), n = path(i, a + .05, t + .05); X.copy(n).sub(p); if (X.lengthSq() < 1e-8) X.set(1, 0, 0); X.normalize(); const up = Yv.set(0, .55, 1).addScaledVector(X, -X.dot(Yv)).normalize(); Z.crossVectors(X, up); const s = q.size * (1 + 2.6 * (q.far ? 1 - smooth(.3, 2.6, a) : 0)) * smooth(0, .28, a) * (q.fade ? q.fade(t) : 1), B = new T.Matrix4().makeBasis(X, up.clone(), Z.clone()).scale(new T.Vector3(s, s, s)).setPosition(p), ph = t * (4.6 + (i % 7) * .22) + i * .37, f = .95 - 1.05 * -Math.cos(TAU * ph) * .75;
      for (const side of [0, 1]) this.wing[side].setMatrixAt(i, m.copy(B).multiply(new T.Matrix4().makeRotationX(side ? -(Math.PI / 2 - f) : Math.PI / 2 - f))); this.body.setMatrixAt(i, B);
    }); for (const o of [...this.wing, this.body]) o.instanceMatrix.needsUpdate = true;
  }
}

export const dial = (map) => { const o = new T.Mesh(new T.PlaneGeometry(2, 2), new T.ShaderMaterial({ ...ADD, side: T.DoubleSide, uniforms: { map: { value: map }, k: { value: 0 }, open: { value: 0 } }, vertexShader: "varying vec2 U; void main(){ U = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }", fragmentShader: "uniform sampler2D map; uniform float k, open; varying vec2 U; void main(){ vec2 p = U * 2. - 1.; float a = atan(-p.x, -p.y) / 6.28318 + .5; float on = smoothstep(a - .02, a + .02, open * 1.05); float lead = smoothstep(.06, 0., abs(a - open * 1.05)) * step(open, .99); gl_FragColor = vec4(pow(texture2D(map, U).rgb, vec3(1.3)) * on * (k + lead * 2.), 1.);\n#include <colorspace_fragment>\n}" })); o.frustumCulled = false; return o; };
export { sat, smooth, TAU };

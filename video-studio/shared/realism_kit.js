// realism_kit.js — believable worlds for the anime-realism look (2026-12-17, from the reference study 06-reference-anime-monster-story.md)
// Idea: realism comes from DEPTH LAYERS + ATMOSPHERE, not from detail on one object.
//   far:  skyDome (gradient + 2 layers of shaded fbm clouds + sun glow)  → mountainRings (silhouettes that fade into the horizon colour)
//   mid:  terrain (rolling fbm hills, flat play area) + rocks + distant city lights / fires + smoke
//   near: grassField (instanced blades, wind in the shader) + fogCards (soft drifting mist) + embers / dust
// Every builder returns an Object3D; animated ones have userData.update(t). buildWorld(scene, preset) wires a whole preset.
import * as THREE from 'three';
import { rng } from './world_kit.js';

const NOISE = /* glsl */`
float h21(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(h21(i), h21(i + vec2(1, 0)), f.x), mix(h21(i + vec2(0, 1)), h21(i + vec2(1, 1)), f.x), f.y); }
float fbm(vec2 p){ float a = 0.5, s = 0.0; for (int i = 0; i < 6; i++){ s += a * vn(p); p = p * 2.03 + 17.1; a *= 0.5; } return s; }`;

// JS value noise (same idea) for geometry
function noise2(seed) { const r = rng(seed), P = new Float32Array(512); for (let i = 0; i < 512; i++) P[i] = r();
  const h = (x, y) => P[((x * 73856093) ^ (y * 19349663)) & 511];
  const vn = (x, y) => { const xi = Math.floor(x), yi = Math.floor(y), xf = x - xi, yf = y - yi, u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf);
    return (h(xi, yi) * (1 - u) + h(xi + 1, yi) * u) * (1 - v) + (h(xi, yi + 1) * (1 - u) + h(xi + 1, yi + 1) * u) * v; };
  return (x, y, oct = 5) => { let a = 0.5, s = 0; for (let i = 0; i < oct; i++) { s += a * vn(x, y); x = x * 2.03 + 17.1; y = y * 2.03 + 9.7; a *= 0.5; } return s; }; }
const C = c => new THREE.Color(c);

// ---------- SKY: gradient + sun + two cloud layers with lit tops and dark bellies ----------
export function skyDome(o = {}) {
  const R = o.radius ?? 2400;
  const u = { uTop: { value: C(o.top ?? 0x1a0a14) }, uMid: { value: C(o.mid ?? 0x8a2a24) }, uHor: { value: C(o.horizon ?? 0xff7a4a) },
    uSunDir: { value: (o.sunDir ?? new THREE.Vector3(0.3, 0.08, -1)).clone().normalize() }, uSun: { value: C(o.sun ?? 0xffd0a0) }, uSunSize: { value: o.sunSize ?? 0.02 },
    uCloud: { value: C(o.cloudLit ?? 0xff9a6a) }, uShade: { value: C(o.cloudShade ?? 0x3a1418) }, uCover: { value: o.cover ?? 0.5 }, uTime: { value: 0 },
    uSpeed: { value: o.speed ?? 0.004 }, uStars: { value: o.stars ?? 0 } };
  const m = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: u,
    vertexShader: `varying vec3 vD; void main(){ vD = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
    fragmentShader: NOISE + `uniform vec3 uTop, uMid, uHor, uSunDir, uSun, uCloud, uShade; uniform float uSunSize, uCover, uTime, uSpeed, uStars; varying vec3 vD;
      void main(){ vec3 d = normalize(vD); float y = d.y;
        vec3 col = y > 0.0 ? mix(mix(uHor, uMid, smoothstep(0.0, 0.18, y)), uTop, smoothstep(0.15, 0.75, y)) : mix(uHor, uMid * 0.5, smoothstep(0.0, -0.2, y));
        float sd = max(dot(d, uSunDir), 0.0);
        col += uSun * (pow(sd, 6.0) * 0.35 + pow(sd, 60.0) * 0.6) + uSun * smoothstep(1.0 - uSunSize, 1.0 - uSunSize * 0.6, sd) * 2.0;
        if (uStars > 0.0 && y > 0.0) { vec2 sp = d.xz / (y + 0.2) * 260.0; float s = step(0.996, h21(floor(sp))); col += vec3(s) * uStars * smoothstep(0.05, 0.35, y); }
        if (y > -0.02) { vec2 p = d.xz / (y + 0.12);                       // planar projection → clouds flatten toward the horizon like real decks
          for (int L = 0; L < 2; L++) { float fl = float(L); vec2 q = p * (0.9 + fl * 1.3) + vec2(uTime * uSpeed * (1.0 + fl), fl * 7.0);
            float n = fbm(q), n2 = fbm(q + uSunDir.xz * 0.06);              // n2 offset toward the sun → lighting of the cloud tops
            float a = smoothstep(1.0 - uCover, 1.0 - uCover + 0.28, n) * smoothstep(-0.02, 0.12, y) * (0.85 - fl * 0.25);
            float lit = clamp((n - n2) * 6.0 + 0.45, 0.0, 1.0);
            vec3 cc = mix(mix(uShade, uCloud, 0.35), uCloud, lit) + uSun * pow(sd, 8.0) * 0.5 * lit;
            col = mix(col, mix(cc, uHor, smoothstep(0.25, 0.0, y) * 0.55), a); } }
        gl_FragColor = vec4(col, 1.0); }` });
  const mesh = new THREE.Mesh(new THREE.SphereGeometry(R, 48, 24), m); mesh.renderOrder = -10; mesh.frustumCulled = false; mesh.name = 'skyDome';
  mesh.userData.update = t => { u.uTime.value = t; }; mesh.userData.u = u;
  return mesh;
}

// ---------- MOUNTAINS: rings of silhouettes, each farther ring closer to the horizon colour (aerial perspective) ----------
export function mountainRings(o = {}) {
  const g = new THREE.Group(); g.name = 'mountains'; const hor = C(o.horizon ?? 0xff7a4a), base = C(o.color ?? 0x1a0c10);
  const rings = o.rings ?? [{ r: 420, h: 70 }, { r: 750, h: 140 }, { r: 1300, h: 260 }];
  rings.forEach((ri, k) => { const n = noise2((o.seed ?? 3) + k * 11), seg = 360, pos = [], idx = [];
    for (let i = 0; i <= seg; i++) { const a = i / seg * Math.PI * 2, x = Math.cos(a), z = Math.sin(a);
      const ridge = n(a * (3 + k * 2), k, 6); const hh = ri.h * (0.25 + Math.pow(ridge, 1.6) * 1.6);
      pos.push(x * ri.r, -20, z * ri.r, x * ri.r, hh, z * ri.r); if (i < seg) { const b = i * 2; idx.push(b, b + 2, b + 1, b + 1, b + 2, b + 3); } }
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setIndex(idx);
    const f = (k + 1) / (rings.length + 0.6), col = base.clone().lerp(hor, f * (o.haze ?? 0.75));
    const m = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ color: col, side: THREE.DoubleSide, fog: false })); m.renderOrder = -9 + k * 0; g.add(m); });
  g.children.reverse(); return g;
}

// ---------- TERRAIN: rolling hills, flat in the play circle, vertex colours (dirt in valleys, grass on slopes) ----------
export function terrain(o = {}) {
  const S = o.size ?? 900, seg = o.seg ?? 220, H = o.height ?? 6, flatR = o.flat ?? 10, n = noise2(o.seed ?? 5), sc = o.scale ?? 0.025;
  const heightAt = (x, z) => { const d = Math.hypot(x - (o.cx ?? 0), z - (o.cz ?? 0)); const k = Math.min(1, Math.max(0, (d - flatR) / (flatR * 2.5)));
    return (n(x * sc + 50, z * sc + 50) - 0.45) * H * (0.15 + 0.85 * k * k) + (o.bowl ?? 0) * k * k; };
  const geo = new THREE.PlaneGeometry(S, S, seg, seg); geo.rotateX(-Math.PI / 2); const p = geo.attributes.position, cols = new Float32Array(p.count * 3);
  const A = C(o.colA ?? 0x3a2a20), B = C(o.colB ?? 0x4a3a26), D = C(o.colDirt ?? 0x2a1e18), tmp = new THREE.Color();
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), y = heightAt(x, z); p.setY(i, y);
    const v = n(x * 0.3, z * 0.3, 3); tmp.copy(A).lerp(B, v); tmp.lerp(D, Math.max(0, -y / H) * 1.4); cols.set([tmp.r, tmp.g, tmp.b], i * 3); }
  geo.setAttribute('color', new THREE.BufferAttribute(cols, 3)); geo.computeVertexNormals();
  const mesh = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.96, metalness: 0 }));
  mesh.receiveShadow = true; mesh.name = 'terrain'; mesh.userData.heightAt = heightAt; mesh.userData.ok = 'ground';
  return mesh;
}

// ---------- GRASS: instanced 5-blade clumps, colour gradient root→tip, wind in the vertex shader ----------
export function grassField(o = {}) {
  const N = o.count ?? 9000, area = o.area ?? [-30, 30, -30, 30], h = o.height ?? 0.35, heightAt = o.heightAt ?? (() => 0), r = rng(o.seed ?? 21);
  const pos = [], cl = [];
  for (let b = 0; b < 5; b++) { const a = b / 5 * Math.PI * 2 + 0.3, ox = Math.cos(a) * 0.04, oz = Math.sin(a) * 0.04, lean = 0.1 + 0.08 * (b % 2), w = o.blade ?? 0.012;
    const tx = ox + Math.cos(a) * lean, tz = oz + Math.sin(a) * lean, hh = h * (0.7 + 0.3 * ((b * 7) % 5) / 4);
    pos.push(ox - w, 0, oz, ox + w, 0, oz, tx, hh, tz); cl.push(0, 0, 1); }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('tip', new THREE.Float32BufferAttribute(cl, 1)); geo.computeVertexNormals();
  const root = C(o.root ?? 0x1e1a12), tip = C(o.tip ?? 0x8a7a4a);
  const m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.9, side: THREE.DoubleSide }); const U = { uTime: { value: 0 }, uWind: { value: o.wind ?? 1 } };
  m.onBeforeCompile = s => { Object.assign(s.uniforms, U, { uRoot: { value: root }, uTip: { value: tip } });
    s.vertexShader = 'attribute float tip; uniform float uTime, uWind; varying float vTip;\n' + s.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
      vTip = tip; vec4 wp = instanceMatrix * vec4(0.0, 0.0, 0.0, 1.0); float ph = wp.x * 0.35 + wp.z * 0.21;
      transformed.x += tip * uWind * (0.07 * sin(uTime * 1.7 + ph) + 0.03 * sin(uTime * 4.1 + ph * 2.3)); transformed.z += tip * uWind * 0.03 * cos(uTime * 1.3 + ph);`);
    s.fragmentShader = 'uniform vec3 uRoot, uTip; varying float vTip;\n' + s.fragmentShader.replace('vec4 diffuseColor = vec4( diffuse, opacity );', 'vec4 diffuseColor = vec4( mix(uRoot, uTip, pow(vTip, 0.8)), opacity );'); };
  const mesh = new THREE.InstancedMesh(geo, m, N); const M = new THREE.Matrix4(), q = new THREE.Quaternion(), sv = new THREE.Vector3(), pv = new THREE.Vector3(), cv = new THREE.Color();
  const keep = o.keepClear ?? [];
  let k = 0; for (let i = 0; i < N * 3 && k < N; i++) { const x = area[0] + r() * (area[1] - area[0]), z = area[2] + r() * (area[3] - area[2]);
    if (keep.some(([cx, cz, cr]) => Math.hypot(x - cx, z - cz) < cr)) continue; if (o.density && r() > o.density(x, z)) continue;
    pv.set(x, heightAt(x, z) - 0.02, z); q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), r() * 6.28); const s = 0.5 + r() * 0.6; sv.set(s, s * (0.7 + r() * 0.6), s);
    M.compose(pv, q, sv); mesh.setMatrixAt(k, M); cv.setScalar(0.75 + r() * 0.4); mesh.setColorAt(k, cv); k++; }
  mesh.count = k; mesh.frustumCulled = false; mesh.name = 'grass'; mesh.userData.noBlock = true; mesh.userData.ok = 'grass';
  mesh.userData.update = t => { U.uTime.value = t; }; return mesh;
}

// ---------- ROCKS: 4 noise-displaced shapes, instanced, half-buried, mossy/dusty tops ----------
export function rocks(o = {}) {
  const g = new THREE.Group(); g.name = 'rocks'; const r = rng(o.seed ?? 31), N = o.count ?? 60, area = o.area ?? [-40, 40, -40, 40], heightAt = o.heightAt ?? (() => 0);
  const base = C(o.color ?? 0x4a4038), top = C(o.top ?? 0x6a5a48), keep = o.keepClear ?? [];
  const variants = [0, 1, 2, 3].map(v => { const n = noise2(100 + v * 7 + (o.seed ?? 0)), geo = new THREE.IcosahedronGeometry(1, 3), p = geo.attributes.position, cols = new Float32Array(p.count * 3), tmp = new THREE.Color();
    for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), d = 0.7 + n(x * 1.6 + 3, z * 1.6 + y * 1.3, 4) * 0.7;
      const flat = y > 0.3 ? 0.75 + 0.25 * (1 - y) : 1; p.setXYZ(i, x * d * (1 + v * 0.15), y * d * 0.7 * flat, z * d);
      tmp.copy(base).lerp(top, Math.max(0, y) * 0.9 + n(x * 5, z * 5, 2) * 0.3); cols.set([tmp.r, tmp.g, tmp.b], i * 3); }
    geo.setAttribute('color', new THREE.BufferAttribute(cols, 3)); geo.computeVertexNormals();
    return new THREE.InstancedMesh(geo, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.92, flatShading: !!o.facets }), N); });
  const cnt = [0, 0, 0, 0], M = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
  for (let i = 0; i < N * 4 && cnt.reduce((a, b) => a + b) < N; i++) { const x = area[0] + r() * (area[1] - area[0]), z = area[2] + r() * (area[3] - area[2]);
    if (keep.some(([cx, cz, cr]) => Math.hypot(x - cx, z - cz) < cr)) continue;
    const s = (o.min ?? 0.25) + Math.pow(r(), 3) * ((o.max ?? 2.4) - (o.min ?? 0.25)), v = Math.floor(r() * 4);
    q.setFromEuler(e.set(r() * 0.3, r() * 6.28, r() * 0.3)); M.compose(new THREE.Vector3(x, heightAt(x, z) - s * 0.25, z), q, new THREE.Vector3(s, s, s)); variants[v].setMatrixAt(cnt[v]++, M); }
  variants.forEach((m, i) => { m.count = cnt[i]; m.castShadow = m.receiveShadow = true; m.userData.ok = 'rock'; g.add(m); });
  return g;
}
export function boulder(o = {}) { const g = rocks({ ...o, count: 1, area: [0, 0.001, 0, 0.001], min: o.size ?? 1.5, max: o.size ?? 1.5, keepClear: [] }); return g; }

// ---------- FOG CARDS: big soft mist sheets that drift (layered depth like the reference) ----------
let _fogTex; function fogTex() { if (_fogTex) return _fogTex; const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d');
  for (let i = 0; i < 18; i++) { const r = rng(i + 3); const cx = 60 + r() * 136, cy = 90 + r() * 76, rr = 40 + r() * 60; const gr = x.createRadialGradient(cx, cy, 0, cx, cy, rr);
    gr.addColorStop(0, 'rgba(255,255,255,0.22)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = gr; x.fillRect(0, 0, 256, 256); }
  _fogTex = new THREE.CanvasTexture(c); _fogTex.colorSpace = THREE.SRGBColorSpace; return _fogTex; }
export function fogCards(o = {}) {
  const g = new THREE.Group(); g.name = 'fogCards'; const r = rng(o.seed ?? 41), N = o.count ?? 14, area = o.area ?? [-40, 40, -60, -10], heightAt = o.heightAt ?? (() => 0);
  const m = new THREE.MeshBasicMaterial({ map: fogTex(), color: o.color ?? 0xc08070, transparent: true, opacity: o.opacity ?? 0.5, depthWrite: false, fog: false });
  for (let i = 0; i < N; i++) { const s = (o.size ?? 18) * (0.6 + r() * 0.8), p = new THREE.Mesh(new THREE.PlaneGeometry(s, s * 0.45), m);
    const x = area[0] + r() * (area[1] - area[0]), z = area[2] + r() * (area[3] - area[2]); p.position.set(x, heightAt(x, z) + (o.y ?? 1.2) + r() * 1.5, z);
    p.userData.x0 = x; p.userData.sp = (r() - 0.5) * (o.drift ?? 0.4); p.renderOrder = 5; g.add(p); }
  g.userData.update = (t, cam) => g.children.forEach(p => { p.position.x = p.userData.x0 + p.userData.sp * t; if (cam) p.quaternion.copy(cam.quaternion); });
  g.userData.noBlock = true; return g;
}

// ---------- EMBERS / DUST: rising sparks (additive) or slow floating dust ----------
export function embers(o = {}) {
  const N = o.count ?? 300, area = o.area ?? [-20, 20, -20, 10], H = o.height ?? 10, r = rng(o.seed ?? 51), pos = new Float32Array(N * 3), ph = new Float32Array(N);
  for (let i = 0; i < N; i++) { pos.set([area[0] + r() * (area[1] - area[0]), r() * H, area[2] + r() * (area[3] - area[2])], i * 3); ph[i] = r() * 100; }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setAttribute('ph', new THREE.BufferAttribute(ph, 1));
  const U = { uTime: { value: 0 }, uH: { value: H }, uRise: { value: o.rise ?? 0.8 }, uCol: { value: C(o.color ?? 0xff8a3a) }, uSize: { value: o.size ?? 9 } };
  const m = new THREE.ShaderMaterial({ uniforms: U, transparent: true, depthWrite: false, blending: o.dust ? THREE.NormalBlending : THREE.AdditiveBlending, fog: false,
    vertexShader: `attribute float ph; uniform float uTime, uH, uRise, uSize; varying float vA;
      void main(){ vec3 p = position; p.y = mod(p.y + uTime * uRise * (0.6 + fract(ph) * 0.8), uH); p.x += sin(uTime * 0.9 + ph) * 0.4; p.z += cos(uTime * 0.7 + ph) * 0.3;
        vA = smoothstep(0.0, 0.15, p.y / uH) * smoothstep(1.0, 0.6, p.y / uH) * (0.5 + 0.5 * sin(uTime * 6.0 + ph * 3.0));
        vec4 mv = modelViewMatrix * vec4(p, 1.0); gl_PointSize = uSize * (0.5 + fract(ph * 7.0)) * (12.0 / -mv.z); gl_Position = projectionMatrix * mv; }`,
    fragmentShader: `uniform vec3 uCol; varying float vA; void main(){ float d = length(gl_PointCoord - 0.5); if (d > 0.5) discard; gl_FragColor = vec4(uCol * 1.6, vA * smoothstep(0.5, 0.0, d)); }` });
  const pts = new THREE.Points(geo, m); pts.frustumCulled = false; pts.name = 'embers'; pts.userData.noBlock = true; pts.userData.update = t => { U.uTime.value = t; }; return pts;
}

// ---------- DISTANT CITY: silhouette skyline with lit windows, fire glow and smoke (the "burning city" on the horizon) ----------
export function distantCity(o = {}) {
  const g = new THREE.Group(); g.name = 'distantCity'; const r = rng(o.seed ?? 61), W = o.width ?? 160, n = o.count ?? 70, fire = o.fire ?? true;
  const dark = new THREE.MeshBasicMaterial({ color: C(o.color ?? 0x140a0c).lerp(C(o.horizon ?? 0xc8503a), o.haze ?? 0.35), fog: false });
  const win = new THREE.MeshBasicMaterial({ color: o.windows ?? 0xffb060, fog: false });
  for (let i = 0; i < n; i++) { const w = 3 + r() * 6, h = 6 + Math.pow(r(), 2) * 34, x = -W / 2 + r() * W, z = r() * 30;
    const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, w), dark); b.position.set(x, h / 2 - 2, z); g.add(b);
    const lit = Math.floor(r() * 6 + 2); for (let k = 0; k < lit; k++) { const q = new THREE.Mesh(new THREE.PlaneGeometry(0.8, 0.6), win); q.position.set(x - w / 2 + 0.6 + r() * (w - 1.2), 2 + r() * (h - 4), z + w / 2 + 0.05); g.add(q); } }
  if (fire) { const tex = (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'); const gr = x.createRadialGradient(64, 64, 0, 64, 64, 64);
      gr.addColorStop(0, 'rgba(255,200,120,1)'); gr.addColorStop(0.35, 'rgba(255,110,40,0.55)'); gr.addColorStop(1, 'rgba(255,60,20,0)'); x.fillStyle = gr; x.fillRect(0, 0, 128, 128); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; })();
    const glows = []; for (let i = 0; i < (o.fires ?? 6); i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, transparent: true }));
      const sz = (o.fireSize ?? 12) * (0.6 + r() * 0.8); s.scale.set(sz * 1.6, sz, 1); s.position.set(-W / 2 + r() * W, 2 + r() * 4, 16 + r() * 16); s.userData.ph = r() * 9; s.userData.sz = sz; g.add(s); glows.push(s); }
    // smoke: a leaning column of soft puffs above each fire, coloured into the haze so it never reads as a stain in the sky
    const smk = new THREE.MeshBasicMaterial({ map: fogTex(), color: C(o.smoke ?? 0x3a1a18).lerp(C(o.horizon ?? 0xc8503a), 0.3), transparent: true, opacity: o.smokeOpacity ?? 0.55, depthWrite: false, fog: false });
    const puffs = []; glows.forEach(gl => { for (let k = 0; k < 7; k++) { const sz = 10 + k * 5, p = new THREE.Mesh(new THREE.PlaneGeometry(sz, sz * 0.8), smk);
      p.position.set(gl.position.x + k * k * 0.5, gl.position.y + 6 + k * 7, gl.position.z - 1); p.userData.b = p.position.clone(); p.userData.k = k; g.add(p); puffs.push(p); } });
    g.userData.update = t => { puffs.forEach(p => { p.position.x = p.userData.b.x + Math.sin(t * 0.3 + p.userData.k) * 1.5 + t * 0.4 * p.userData.k; p.position.y = p.userData.b.y + (t * 0.8) % 7; }); glows.forEach(s => { const f = 0.85 + 0.15 * Math.sin(t * 3.1 + s.userData.ph) * Math.sin(t * 1.7 + s.userData.ph * 2); s.scale.set(s.userData.sz * 1.6 * f, s.userData.sz * f, 1); }); }; }
  g.userData.noBlock = true; return g;
}

// ---------- VOID: black mirror floor (real reflection) + faint blue mist ring ----------
export async function mirrorFloor(o = {}) {
  const { Reflector } = await import('three/addons/objects/Reflector.js');
  const S = o.size ?? 1600, ref = new Reflector(new THREE.PlaneGeometry(S, S), { textureWidth: o.res ?? 512, textureHeight: o.res ?? 512, color: o.tint ?? 0x3a4a6a, clipBias: 0.003 });
  ref.rotation.x = -Math.PI / 2; ref.position.y = -0.002; const g = new THREE.Group(); g.add(ref);
  const veil = new THREE.Mesh(new THREE.PlaneGeometry(S, S), new THREE.MeshBasicMaterial({ color: o.veil ?? 0x04060e, transparent: true, opacity: o.veilOpacity ?? 0.55, depthWrite: false }));
  veil.rotation.x = -Math.PI / 2; veil.position.y = 0.004; g.add(veil); g.name = 'mirrorFloor'; g.userData.ok = 'ground'; return g;
}

// ---------- PRESETS ----------
export const WORLDS = {
  // red dusk wasteland: the reference's red sky + dark land + far burning city
  duskHill: { sky: { top: 0x2a0810, mid: 0xa82a22, horizon: 0xff9a5a, sun: 0xffd8a0, sunDir: [0.5, 0.06, -1], cloudLit: 0xffb07a, cloudShade: 0x6a2224, cover: 0.62 },
    fog: [0x8a3428, 0.004], mountains: { color: 0x2a0c10, horizon: 0xe8704a, haze: 0.75 }, terrain: { colA: 0x5a4032, colB: 0x6e4e38, colDirt: 0x3a2a20, height: 9 },
    grass: { root: 0x2a2018, tip: 0xb08a58, count: 16000 }, rocks: { color: 0x4a3c34, top: 0x7a5e48, count: 70 }, fogCards: { color: 0xe08870, opacity: 0.3 },
    embers: { color: 0xffa040 }, city: { fire: true, fireSize: 20, color: 0x1a0a0c, horizon: 0xe8704a, haze: 0.4 }, mood: 'duskred' },
  // night village: blue moonlight, warm windows, low mist in the valley
  nightVillage: { sky: { top: 0x02040c, mid: 0x0a1630, horizon: 0x2a3a5a, sun: 0xc8d8ff, sunDir: [-0.4, 0.35, -1], sunSize: 0.006, cloudLit: 0x5a6a8a, cloudShade: 0x0a0e1a, cover: 0.42, stars: 1 },
    fog: [0x1a2236, 0.014], mountains: { color: 0x03060c, horizon: 0x2a3a5a, haze: 0.7 }, terrain: { colA: 0x18221a, colB: 0x22301e, colDirt: 0x141810, height: 7 },
    grass: { root: 0x0a120c, tip: 0x3a5a3a, count: 14000 }, rocks: { color: 0x2a2e30, top: 0x3e4644, count: 50 }, fogCards: { color: 0x8a9ac8, opacity: 0.3 },
    embers: { color: 0xfff2a0, size: 6, rise: 0.15 }, city: null, mood: 'night' },
  // the void: black-blue nothing, mirror floor, faint mist
  void: { sky: { top: 0x000000, mid: 0x010208, horizon: 0x060a1c, sun: 0x2a4aaa, sunDir: [0, 0.1, -1], sunSize: 0.0, cloudLit: 0x1a2a5a, cloudShade: 0x000000, cover: 0.3, stars: 0.4 },
    fog: [0x01030a, 0.02], mirror: true, mirrorOpt: { tint: 0x2a3450, veilOpacity: 0.6 }, fogCards: { color: 0x4a6aff, opacity: 0.18, y: 0.3 }, embers: { color: 0x6a9aff, dust: false, size: 5, rise: 0.25 }, mood: 'void' },
};
const V = a => Array.isArray(a) ? new THREE.Vector3(...a) : a;

// buildWorld(scene, 'duskHill', { at: [x, z], keepClear: [[x, z, r]] }) → { group, update(t, cam), heightAt, mood, fog }
export async function buildWorld(scene, name, o = {}) {
  const P = { ...WORLDS[name], ...(o.override ?? {}) }, g = new THREE.Group(); g.name = 'world:' + name; const [cx, cz] = o.at ?? [0, 0]; g.position.set(cx, 0, cz);
  const live = []; const add = x => { g.add(x); if (x.userData.update) live.push(x); return x; };
  const dome = add(skyDome({ ...P.sky, sunDir: V(P.sky.sunDir) })); const du = dome.userData.update;
  dome.userData.update = (t, cam) => { du(t); if (cam) dome.position.copy(cam.position).sub(g.position); };   // the sky always surrounds the camera
  let heightAt = () => 0;
  if (P.mirror) add(await mirrorFloor(P.mirrorOpt ?? {}));
  else { const tr = add(terrain({ ...P.terrain, flat: o.flat ?? 12, seed: o.seed ?? 5 })); heightAt = tr.userData.heightAt;
    if (P.mountains) add(mountainRings(P.mountains));
    if (P.grass) add(grassField({ ...P.grass, heightAt, area: o.grassArea ?? [-45, 45, -60, 30], keepClear: o.keepClear ?? [] }));
    if (P.rocks) add(rocks({ ...P.rocks, heightAt, area: [-70, 70, -90, 40], keepClear: [[0, 0, 6], ...(o.keepClear ?? [])] }));
    if (P.city) { const c = add(distantCity(P.city)); c.position.set(o.cityX ?? 40, 0, -300); } }
  if (P.fogCards) add(fogCards({ ...P.fogCards, heightAt }));
  if (P.embers) add(embers({ ...P.embers, area: [-25, 25, -30, 12] }));
  scene.add(g);
  return { group: g, heightAt, mood: P.mood, fog: new THREE.FogExp2(P.fog[0], P.fog[1]), update: (t, cam) => live.forEach(x => x.userData.update(t, cam)) };
}

// ---------- GLOW EYES: a pair of huge almond eyes in the dark (monster / void) ----------
export function glowEyes(o = {}) { if (o.scary !== false) return scaryEyes({ color: '#3a7aff', hot: '#e8f4ff', ...o }); /* user pick 2026-12-17: scary BLUE eyes by default; scary:false = the old simple eyes */ const c = document.createElement('canvas'); c.width = 256; c.height = 128; const x = c.getContext('2d');
  const col = o.color ?? '#7ab0ff', gr = x.createRadialGradient(128, 64, 4, 128, 64, 120); gr.addColorStop(0, col); gr.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = gr; x.globalAlpha = 0.55; x.fillRect(0, 0, 256, 128);
  x.globalAlpha = 1; x.beginPath(); x.moveTo(40, 66); x.quadraticCurveTo(128, 18, 216, 60); x.quadraticCurveTo(128, 100, 40, 66); x.fillStyle = '#e8f2ff'; x.shadowColor = col; x.shadowBlur = 30; x.fill();
  x.shadowBlur = 0; x.fillStyle = o.pupil ?? '#0a1830'; x.beginPath(); x.ellipse(128, 60, 7, 22, 0, 0, 7); x.fill();
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; const g = new THREE.Group(); g.name = 'glowEyes'; const S = o.size ?? 6;
  for (const s of [-1, 1]) { const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, transparent: true })); sp.scale.set(S * 2, S, 1); sp.position.x = s * S * 1.25; g.add(sp); }
  g.userData.update = tt => { const bl = (tt % (o.blinkEvery ?? 4.3)) < 0.14 ? 0.08 : 1; g.children.forEach(sp => sp.scale.y = S * bl); }; return g; }

// ---------- EYE SPARKS: small glowing sparks rising from a character's eyes (glowStyle 'sparks') ----------
// eyeSparks(av, { color }) → add to the SCENE; call .userData.update(t) after the avatar is posed (reads the head's world matrix)
export function eyeSparks(av, o = {}) { const N = o.count ?? 40, r = rng(o.seed ?? 77), g = new THREE.Group(); g.name = 'eyeSparks';
  const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'); const gr = x.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, '#ffffff'); gr.addColorStop(0.3, o.css ?? '#7ab8ff'); gr.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = gr; x.fillRect(0, 0, 64, 64);
  const tex = new THREE.CanvasTexture(c); const ps = [];
  for (let i = 0; i < N; i++) { const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, fog: false })); sp.userData = { side: i % 2 ? 1 : -1, ph: r(), sp: 0.5 + r() * 0.6, dx: (r() - 0.5) * 0.5 }; g.add(sp); ps.push(sp); }
  const eye = o.eye ?? [0.23, 0.04, 0.6];   // eye offset in head-local units (x spread, y, z front)
  g.userData.update = t => { const H = av.userData.P.head; H.updateWorldMatrix(true, false); const s = av.scale.x;
    ps.forEach(p => { const u = (t * p.userData.sp + p.userData.ph) % 1; const loc = new THREE.Vector3(p.userData.side * (eye[0] + 0.12 + u * 0.35) + p.userData.dx * u * 0.4, eye[1] + 0.05 + u * 1.1, eye[2] + 0.04); H.localToWorld(loc);
      p.position.copy(loc); const k = (1 - u * 0.7) * s * (o.size ?? 0.13); p.scale.set(k, k, 1); p.material.opacity = Math.min(1, (1 - u) * 1.6); }); };
  return g; }

// ---------- SCARY EYES: slanted, bloodshot, slit pupils, hot core, dark brow shadow, slow narrowing + twitching pupils ----------
function scaryEyeTex(o, side) { const c = document.createElement('canvas'); c.width = 512; c.height = 256; const x = c.getContext('2d'); const col = o.color ?? '#ff3a1a', hot = o.hot ?? '#fff0a0';
  x.save(); if (side > 0) { x.translate(512, 0); x.scale(-1, 1); }
  const halo = x.createRadialGradient(256, 140, 10, 256, 140, 240); halo.addColorStop(0, col); halo.addColorStop(1, 'rgba(0,0,0,0)'); x.globalAlpha = 0.5; x.fillStyle = halo; x.fillRect(0, 0, 512, 256); x.globalAlpha = 1;
  // jagged almond, inner corner (toward the nose = right side before mirroring) pulled DOWN → angry slant
  const P = new Path2D(); P.moveTo(60, 100); P.bezierCurveTo(140, 10, 340, 30, 460, 150); P.lineTo(440, 162); P.bezierCurveTo(330, 236, 150, 220, 60, 100); P.closePath();
  x.save(); x.clip(P); const sc = x.createRadialGradient(270, 130, 5, 270, 130, 200); sc.addColorStop(0, hot); sc.addColorStop(0.45, col); sc.addColorStop(1, '#3a0404'); x.fillStyle = sc; x.fillRect(0, 0, 512, 256);
  x.strokeStyle = 'rgba(90,0,0,0.75)'; x.lineWidth = 2.2; const r = rng(side > 0 ? 9 : 5);   // veins from the edges inward
  for (let k = 0; k < 16; k++) { let px = k < 8 ? 70 + r() * 30 : 420 + r() * 30, py = 100 + r() * 70; x.beginPath(); x.moveTo(px, py); for (let s = 0; s < 6; s++) { px += (k < 8 ? 1 : -1) * (10 + r() * 14); py += (r() - 0.5) * 16; x.lineTo(px, py); } x.stroke(); }
  x.fillStyle = 'rgba(0,0,0,0.55)'; x.fillRect(0, 0, 512, 70); x.restore();   // upper lid shadow inside the eye
  x.lineWidth = 7; x.strokeStyle = '#0a0000'; x.stroke(P); x.restore();
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }
export function scaryEyes(o = {}) { const g = new THREE.Group(); g.name = 'scaryEyes'; const S = o.size ?? 6;
  // dark head silhouette behind the eyes (blocks the stars → you feel something HUGE)
  if (o.silhouette !== false) { const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'); const gr = x.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, 'rgba(0,0,0,0.95)'); gr.addColorStop(0.6, 'rgba(0,0,0,0.7)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = gr; x.fillRect(0, 0, 128, 128);
    const sh = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(c), depthWrite: false, fog: false, transparent: true })); sh.scale.set(S * 9, S * 7, 1); sh.position.set(0, S * 0.8, -0.5); sh.renderOrder = -1; g.add(sh); }   // soft darkness: the stars behind it vanish
  const eyes = [-1, 1].map(s => { const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: scaryEyeTex(o, s), blending: THREE.AdditiveBlending, depthWrite: false, fog: false, transparent: true })); sp.scale.set(S * 2.4, S * 1.25, 1); sp.position.set(s * S * 1.35, 0, 0); g.add(sp); return sp; });
  const pupils = [-1, 1].map(s => { const p = new THREE.Mesh(new THREE.CircleGeometry(1, 24), new THREE.MeshBasicMaterial({ color: 0x050000, fog: false, transparent: true })); p.scale.set(S * 0.1, S * 0.5, 1); p.position.set(s * S * 1.35, -S * 0.03, 0.05); p.renderOrder = 6; g.add(p); return p; });
  g.userData.update = t => { const narrow = 0.75 + 0.25 * Math.sin(t * 0.6); const look = Math.sin(t * 0.37) * S * 0.12 + (Math.sin(t * 7.3) > 0.97 ? S * 0.05 : 0);
    eyes.forEach(e => { e.scale.y = S * 1.25 * narrow; }); pupils.forEach((p, i) => { p.position.x = (i ? 1 : -1) * S * 1.35 + look; p.scale.y = S * 0.5 * narrow; }); };
  return g; }

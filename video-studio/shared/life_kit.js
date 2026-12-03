// ===== Life kit: ambient life so places never look dead =====
// Each maker returns a THREE.Object3D with .userData.update(t). Call update(t) every frame (pure function of t —
// frames render in parallel). Three layers per shot: SKY (birds, clouds), MID (wind in trees, flags, smoke, people,
// cars, pets), NEAR (leaves, dust, insects, steam). See skills/living-worlds.
import * as THREE from 'three';
import { noise1, hash, walk, wind, clamp } from './motion_kit.js';
import { TEX as DTX } from './detail_kit.js';
const v3 = (x, y, z) => new THREE.Vector3(x, y, z);
const M = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.7, ...o });

// ---------- SKY ----------
// flock of birds circling (flap, glide, slight height waves). center = Vector3, r = radius
export function birds(count = 7, center = v3(0, 18, -20), r = 14, seed = 1, color = 0x2a2a30) {
  const g = new THREE.Group(); const m = M(color, { roughness: 1 }); const list = [];
  for (let i = 0; i < count; i++) {
    const b = new THREE.Group(); const body = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.1, 0.42), m); b.add(body);
    const wings = [-1, 1].map(s => { const p = new THREE.Group(); p.position.x = 0.05 * s; const w = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.02, 0.2), m); w.position.x = 0.25 * s; p.add(w); b.add(p); return p; });
    g.add(b); list.push({ b, wings, rr: r * (0.7 + hash(i + seed) * 0.6), sp: 0.25 + hash(i * 3 + seed) * 0.15, ph: hash(i * 7 + seed) * 6.28, h: (hash(i * 5 + seed) - 0.5) * 3 });
  }
  g.userData.update = t => list.forEach((o, i) => {
    const a = o.ph + t * o.sp; o.b.position.set(center.x + Math.cos(a) * o.rr, center.y + o.h + Math.sin(t * 0.7 + i) * 0.6, center.z + Math.sin(a) * o.rr * 0.6);
    o.b.rotation.y = -a; o.b.rotation.z = 0.25; const glide = Math.sin(t * 0.5 + i) > 0.4; const f = glide ? 0.15 : Math.sin(t * 14 + i * 2) * 0.7;
    o.wings[0].rotation.z = f; o.wings[1].rotation.z = -f;
  });
  return g;
}

// ---------- MID ----------
// wind on an existing tree / bush / sign group: rotates around its base (attach once, update every frame)
export function windSway(obj, seed = 0, strength = 1) { obj.userData.update = t => { obj.rotation.z = wind(t, seed, strength); obj.rotation.x = wind(t + 7, seed + 2, strength) * 0.6; }; return obj; }
// rising smoke / steam puffs (chimneys, cups, pots, vents). Looping: age = fract(t*rate + i/count)
export function smoke(pos, o = {}) {
  const n = o.count ?? 14, H = o.height ?? 4, col = o.color ?? 0xd8d8d8, size = o.size ?? 0.35; const g = new THREE.Group(); const puffs = [];
  for (let i = 0; i < n; i++) { const p = new THREE.Mesh(new THREE.IcosahedronGeometry(1, 1), new THREE.MeshStandardMaterial({ color: col, roughness: 1, transparent: true, opacity: 0.5, depthWrite: false })); g.add(p); puffs.push(p); }
  g.position.copy(pos);
  g.userData.update = t => puffs.forEach((p, i) => { const age = ((t * (o.rate ?? 0.18) + i / n) % 1); p.position.set(age * (o.drift ?? 1.2) + noise1(t + i, i) * 0.2, age * H, noise1(t * 0.7 + i, i + 4) * 0.25); p.scale.setScalar(size * (0.5 + age * 2.2)); p.material.opacity = (o.opacity ?? 0.45) * Math.sin(age * Math.PI) ; p.rotation.set(age * 2, i, 0); });
  return g;
}
// waving flag (cloth on a pole). Vertex wave that grows toward the free edge
export function flag(o = {}) {
  const w = o.w ?? 1.6, h = o.h ?? 1.0, pole = o.pole ?? 4; const g = new THREE.Group();
  const p = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.06, pole, 8), M(0xd8d8d8, { metalness: 0.6, roughness: 0.3 })); p.position.y = pole / 2; g.add(p);
  const geo = new THREE.PlaneGeometry(w, h, 16, 8); geo.translate(w / 2, 0, 0); const base = geo.attributes.position.array.slice();
  const cloth = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color: 0xffffff, map: o.map || null, side: THREE.DoubleSide, roughness: 0.8, ...(o.map ? {} : { color: o.color ?? 0xd04040 }) })); cloth.position.y = pole - h / 2; cloth.castShadow = true; g.add(cloth);
  g.userData.update = t => { const a = geo.attributes.position.array; for (let i = 0; i < a.length; i += 3) { const x = base[i], y = base[i + 1], k = x / w; a[i + 2] = Math.sin(x * 3.2 - t * 6 + y * 0.8) * 0.16 * k + Math.sin(x * 7 - t * 9) * 0.04 * k; a[i + 1] = y - k * k * 0.12; } geo.attributes.position.needsUpdate = true; geo.computeVertexNormals(); };
  return g;
}
// string of bunting flags between two points, sagging and swaying
export function bunting(a, b, o = {}) {
  const n = o.count ?? 14, cols = o.colors ?? [0xe84a5f, 0xf6c445, 0x3fb8af, 0x7a5cff, 0xff8c42]; const g = new THREE.Group(); const flags = [];
  const tri = new THREE.BufferGeometry().setFromPoints([v3(-0.22, 0, 0), v3(0.22, 0, 0), v3(0, -0.45, 0)]); tri.computeVertexNormals();
  for (let i = 0; i < n; i++) { const f = new THREE.Mesh(tri, new THREE.MeshStandardMaterial({ color: cols[i % cols.length], side: THREE.DoubleSide, roughness: 0.8 })); g.add(f); flags.push(f); }
  const sag = o.sag ?? 0.5;
  g.userData.update = t => flags.forEach((f, i) => { const u = (i + 0.5) / n; const p = a.clone().lerp(b, u); p.y -= sag * 4 * u * (1 - u) + Math.sin(t * 1.3 + u * 3) * 0.05; f.position.copy(p); f.lookAt(p.x + (b.z - a.z), p.y, p.z - (b.x - a.x)); f.rotateX(wind(t, i, 4)); });
  return g;
}
// background walker: an avatar loops along a closed path at its own speed; feet synced to distance (needs applyBlock)
export function walker(av, path, speed = 1.2, seed = 0, applyBlock) {
  const segs = []; let L = 0; for (let i = 0; i < path.length; i++) { const a = path[i], b = path[(i + 1) % path.length]; const d = a.distanceTo(b); segs.push({ a, b, d, s: L }); L += d; }
  av.userData.update = t => { const dist = (t * speed + hash(seed) * L) % L; const sg = segs.find(s => dist < s.s + s.d) || segs[segs.length - 1]; const u = (dist - sg.s) / sg.d;
    av.position.copy(sg.a).lerp(sg.b, u); av.rotation.y = Math.atan2(sg.b.x - sg.a.x, sg.b.z - sg.a.z); applyBlock(av, walk(dist + seed, 2.4 * av.scale.x)); };
  return av;
}
// simple block car with spinning wheels; drives along x (lane at z) looping between x0..x1
export function car(color = 0x3a7ad0, seed = 0) {
  const g = new THREE.Group(); const body = new THREE.Mesh(new THREE.BoxGeometry(3.6, 0.8, 1.7), M(color, { metalness: 0.4, roughness: 0.35 })); body.position.y = 0.75; g.add(body);
  const cab = new THREE.Mesh(new THREE.BoxGeometry(2.0, 0.7, 1.5), M(color, { metalness: 0.4, roughness: 0.35 })); cab.position.set(-0.2, 1.45, 0); g.add(cab);
  const glass = new THREE.Mesh(new THREE.BoxGeometry(2.02, 0.5, 1.52), M(0x223344, { metalness: 0.8, roughness: 0.1 })); glass.position.set(-0.2, 1.5, 0); g.add(glass);
  for (const s of [-1, 1]) { const hl = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.18, 0.3), new THREE.MeshBasicMaterial({ color: 0xfff4c0 })); hl.position.set(1.81, 0.85, 0.55 * s); g.add(hl); }
  const wheels = []; for (const x of [-1.15, 1.15]) for (const z of [-0.85, 0.85]) { const w = new THREE.Mesh(new THREE.CylinderGeometry(0.38, 0.38, 0.3, 18), M(0x1a1a1a, { roughness: 0.9 })); w.rotation.x = Math.PI / 2; w.position.set(x, 0.38, z); g.add(w); wheels.push(w); }
  g.traverse(m => { if (m.isMesh) m.castShadow = true; });
  g.userData.drive = (t, x0, x1, z, speed = 6, dir = 1) => { const L = Math.abs(x1 - x0); const d = ((t * speed + hash(seed) * L) % L); g.position.set(dir > 0 ? x0 + d : x1 - d, 0, z); g.rotation.y = dir > 0 ? 0 : Math.PI; wheels.forEach(w => w.rotation.y = d / 0.38); body.position.y = 0.75 + Math.sin(t * 9 + seed) * 0.015; };
  return g;
}
// block dog (body, head, 4 legs, wagging tail, ear flop). update(t, pos, yaw, dist, mode) — mode 'trot' | 'sit'
export function dog(color = 0xc88a4a, seed = 0, o = {}) {
  const g = new THREE.Group(); const furT = DTX.fur(color, o.belly ?? 0xf4e8d8, seed + 1); const m = new THREE.MeshStandardMaterial({ map: furT, roughness: 0.85 }), dark = M(0x2a1a10);
  const body = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.45, 1.0), m); body.position.y = 0.62; g.add(body);
  const head = new THREE.Group(); head.position.set(0, 0.95, 0.55); g.add(head); const hm = new THREE.Mesh(new THREE.BoxGeometry(0.45, 0.42, 0.45), m); head.add(hm);
  const snout = new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.2, 0.25), m); snout.position.set(0, -0.08, 0.3); head.add(snout); const nose = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.08, 0.06), dark); nose.position.set(0, -0.03, 0.44); head.add(nose);
  for (const s of [-1, 1]) { const e = new THREE.Mesh(new THREE.BoxGeometry(0.075, 0.085, 0.03), dark); e.position.set(0.11 * s, 0.07, 0.23); head.add(e); const sh = new THREE.Mesh(new THREE.BoxGeometry(0.025, 0.025, 0.01), new THREE.MeshBasicMaterial({ color: 0xffffff })); sh.position.set(0.12 * s + 0.015, 0.09, 0.248); head.add(sh); }
  nose.material = new THREE.MeshStandardMaterial({ color: 0x1a1010, roughness: 0.2 }); const muzzle = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.08, 0.2), M(o.belly ?? 0xf4e8d8)); muzzle.position.set(0, -0.15, 0.3); head.add(muzzle);
  const collar = new THREE.Mesh(new THREE.TorusGeometry(0.2, 0.035, 8, 20), M(o.collar ?? 0xd8304a, { roughness: 0.5 })); collar.rotation.x = Math.PI / 2 - 0.3; collar.position.set(0, 0.82, 0.42); g.add(collar);
  const tag = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.015, 12), M(0xf2c230, { metalness: 0.9, roughness: 0.25 })); tag.rotation.x = Math.PI / 2; tag.position.set(0, 0.7, 0.6); g.add(tag);
  // o.cat: pointed upright ears, small snout, tail up, no dog tag (dog(color, seed, { cat: true }))
  const ears = [-1, 1].map(s => { const p = new THREE.Group(); p.position.set(0.15 * s, 0.2, -0.05); let e;
    if (o.cat) { e = new THREE.Mesh(new THREE.ConeGeometry(0.09, 0.2, 4), m); e.position.y = 0.08; e.rotation.y = Math.PI / 4; } else { e = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.28, 0.16), dark); e.position.y = -0.12; }
    p.add(e); head.add(p); return p; });
  if (o.cat) { snout.scale.set(0.8, 0.7, 0.45); muzzle.scale.set(0.8, 0.8, 0.5); nose.scale.set(0.6, 0.6, 1); nose.position.z = 0.36; tag.visible = false; body.scale.set(0.85, 0.85, 0.85); }
  const legs = []; for (const [x, z] of [[-0.17, 0.36], [0.17, 0.36], [-0.17, -0.36], [0.17, -0.36]]) { const p = new THREE.Group(); p.position.set(x, 0.42, z); const l = new THREE.Mesh(new THREE.BoxGeometry(0.15, 0.42, 0.15), m); l.position.y = -0.21; p.add(l); g.add(p); legs.push(p); }
  const tail = new THREE.Group(); tail.position.set(0, 0.78, -0.5); const tm = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.08, 0.4), m); tm.position.z = -0.18; tail.add(tm); tail.rotation.x = o.cat ? 1.25 : 0.6; if (o.cat) tm.scale.set(0.7, 0.7, 1.4); g.add(tail);
  g.traverse(o => { if (o.isMesh) o.castShadow = true; });
  Object.assign(g.userData, { head, body, legs, tail, ears, snout, muzzle, nose, collar, tag, furMat: m });   // pet_kit (talking pets, pets1) needs the parts
  g.userData.update = (t, pos, yaw, dist = 0, mode = 'trot') => {
    if (pos) g.position.copy(pos); if (yaw != null) g.rotation.y = yaw; const ph = dist / 0.9 * Math.PI * 2;
    if (mode === 'trot') { legs.forEach((l, i) => l.rotation.x = Math.sin(ph + (i === 0 || i === 3 ? 0 : Math.PI)) * 0.6); body.position.y = 0.62 + Math.abs(Math.cos(ph)) * 0.04; body.rotation.x = 0; head.rotation.x = Math.sin(ph * 2) * 0.05; }
    else { legs[2].rotation.x = legs[3].rotation.x = -1.2; legs[0].rotation.x = legs[1].rotation.x = 0; body.rotation.x = -0.5; body.position.y = 0.5; head.rotation.x = noise1(t, seed) * 0.15; }
    tail.rotation.y = Math.sin(t * (mode === 'trot' ? 14 : 18)) * 0.7; head.rotation.y = noise1(t * 0.6, seed + 3) * 0.4; ears.forEach((e, i) => e.rotation.z = (i ? -1 : 1) * (0.2 + Math.sin(ph * 2 + i) * 0.15));
  };
  return g;
}
// lit windows that are not all the same: some flicker (TV), some switch on/off over time
export function livingWindows(mats, seed = 0) { const o = new THREE.Object3D(); o.userData.update = t => mats.forEach((m, i) => { const r = hash(i + seed * 13); const on = r < 0.7 ? 1 : (Math.sin(t * 0.2 + r * 20) > 0 ? 1 : 0.15); const tv = r > 0.85 ? 0.65 + 0.35 * Math.abs(noise1(t * 6, i)) : 1; m.emissiveIntensity = (m.userData.base ?? (m.userData.base = m.emissiveIntensity || 1)) * on * tv; }); return o; }

// ---------- NEAR ----------
// falling leaves / petals / paper confetti (loop forever inside a box). area: {x0,x1,y0,y1,z0,z1}
export function leaves(count = 30, area, colors = [0xd8a030, 0xc8602a, 0x8aa83a], seed = 2) {
  const g = new THREE.Group(); const geo = new THREE.PlaneGeometry(0.16, 0.11); const list = [];
  for (let i = 0; i < count; i++) { const l = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color: colors[i % colors.length], side: THREE.DoubleSide, roughness: 0.9 })); g.add(l); list.push([hash(i + seed), hash(i * 3 + seed), hash(i * 7 + seed)]); }
  const H = area.y1 - area.y0;
  g.userData.update = t => g.children.forEach((l, i) => { const [a, b, c] = list[i]; const fall = (t * (0.35 + a * 0.3) + b * H) % H; const y = area.y1 - fall; const sw = Math.sin(t * (1.2 + c) + i) * 0.5;
    l.position.set(area.x0 + a * (area.x1 - area.x0) + sw + (t * 0.25) % 1, y, area.z0 + c * (area.z1 - area.z0) + Math.cos(t * 1.1 + i) * 0.3); l.rotation.set(t * (1 + a * 2) + i, t * (0.7 + b) + i, sw); });
  return g;
}
// dust motes / pollen / snow glitter in the air (tiny bright points drifting) — sells sunbeams and interiors
export function motes(count = 120, area, color = 0xfff4d0, size = 0.05, seed = 3) {
  const geo = new THREE.BufferGeometry(); const pos = new Float32Array(count * 3); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const pts = new THREE.Points(geo, new THREE.PointsMaterial({ color, size, transparent: true, opacity: 0.7, depthWrite: false, blending: THREE.AdditiveBlending }));
  pts.userData.update = t => { for (let i = 0; i < count; i++) { const a = hash(i + seed), b = hash(i * 3 + seed), c = hash(i * 5 + seed);
    pos[i * 3] = area.x0 + ((a + noise1(t * 0.08, i) * 0.08) % 1 + 1) % 1 * (area.x1 - area.x0); pos[i * 3 + 1] = area.y0 + ((b + t * 0.015 * (c - 0.3)) % 1 + 1) % 1 * (area.y1 - area.y0); pos[i * 3 + 2] = area.z0 + ((c + noise1(t * 0.07, i + 9) * 0.08) % 1 + 1) % 1 * (area.z1 - area.z0); }
    geo.attributes.position.needsUpdate = true; };
  return pts;
}
// butterflies / moths fluttering around a point (moths around a lamp: small radius, fast)
export function butterflies(count = 4, center = v3(0, 1.5, 0), r = 2, color = 0xffd040, seed = 4) {
  const g = new THREE.Group(); const list = [];
  for (let i = 0; i < count; i++) { const b = new THREE.Group(); const wings = [-1, 1].map(s => { const p = new THREE.Group(); const w = new THREE.Mesh(new THREE.PlaneGeometry(0.14, 0.12), new THREE.MeshStandardMaterial({ color: i % 2 ? color : 0xffffff, side: THREE.DoubleSide })); w.position.x = 0.07 * s; p.add(w); b.add(p); return p; }); g.add(b); list.push({ b, wings }); }
  g.userData.update = t => list.forEach(({ b, wings }, i) => { const a = t * (0.6 + hash(i + seed) * 0.5) + i * 2; b.position.set(center.x + Math.sin(a) * r * (0.6 + 0.4 * Math.sin(a * 0.7)), center.y + Math.sin(a * 1.7 + i) * 0.5, center.z + Math.cos(a * 0.8) * r * 0.7); b.rotation.y = a; const f = Math.sin(t * 22 + i) * 1.1; wings[0].rotation.y = f; wings[1].rotation.y = -f; });
  return g;
}
// one call to update everything in a list
export function updateAll(list, t) { for (const o of list) o.userData.update && o.userData.update(t); }

// AURORA curtains in the night sky (wonder, magic, the "impossible" rule at night). Big curved ribbons with an additive shader.
export function aurora(center = v3(0, 0, -200), o = {}) {
  const g = new THREE.Group(); const mat = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
    uniforms: { time: { value: 0 }, c1: { value: new THREE.Color(o.c1 ?? 0x3affb0) }, c2: { value: new THREE.Color(o.c2 ?? 0x8a5aff) } },
    vertexShader: `varying vec2 vUv; uniform float time; void main(){ vUv = uv; vec3 p = position; p.z += sin(p.x * 0.02 + time * 0.4) * 30.0; gl_Position = projectionMatrix * modelViewMatrix * vec4(p, 1.0); }`,
    fragmentShader: `varying vec2 vUv; uniform float time; uniform vec3 c1; uniform vec3 c2;
      void main(){ float rays = 0.5 + 0.5 * sin(vUv.x * 90.0 + sin(vUv.x * 7.0 + time) * 4.0); float fall = smoothstep(0.0, 0.25, vUv.y) * (1.0 - smoothstep(0.35, 1.0, vUv.y));
        vec3 col = mix(c1, c2, vUv.y); gl_FragColor = vec4(col * rays * fall * 0.55, 1.0); }` });
  for (let i = 0; i < 3; i++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(o.width ?? 700, o.height ?? 160, 80, 1), mat); m.position.set(center.x + (i - 1) * 60, center.y + (o.y ?? 120) + i * 20, center.z - i * 40); m.rotation.y = (i - 1) * 0.25; m.userData.noBlock = true; g.add(m); }
  g.userData.update = t => { mat.uniforms.time.value = t; }; return g;
}
// RIBBON TRAIL: a glowing ribbon following a moving point (magic, a thrown object, a flying light). pathFn(t) → Vector3
export function ribbon(pathFn, o = {}) {
  const N = o.segments ?? 40, len = o.length ?? 0.8, w = o.width ?? 0.15; const geo = new THREE.BufferGeometry(); const pos = new Float32Array(N * 2 * 3); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const alpha = new Float32Array(N * 2); for (let i = 0; i < N; i++) alpha[i * 2] = alpha[i * 2 + 1] = 1 - i / N; geo.setAttribute('alpha', new THREE.BufferAttribute(alpha, 1));
  const idx = []; for (let i = 0; i < N - 1; i++) { const a = i * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } geo.setIndex(idx);
  const mat = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, uniforms: { col: { value: new THREE.Color(o.color ?? 0xffd24a) } },
    vertexShader: `attribute float alpha; varying float vA; void main(){ vA = alpha; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
    fragmentShader: `uniform vec3 col; varying float vA; void main(){ gl_FragColor = vec4(col * 1.6 * vA, 1.0); }` });
  const mesh = new THREE.Mesh(geo, mat); mesh.frustumCulled = false; mesh.userData.noBlock = true;
  mesh.userData.update = t => { for (let i = 0; i < N; i++) { const p = pathFn(t - (i / N) * len), q = pathFn(t - (i / N) * len - 0.01); const d = p.clone().sub(q).normalize(); const side = new THREE.Vector3(-d.z, 0.4, d.x).normalize().multiplyScalar(w * (1 - i / N));
    pos.set([p.x + side.x, p.y + side.y, p.z + side.z], i * 6); pos.set([p.x - side.x, p.y - side.y, p.z - side.z], i * 6 + 3); } geo.attributes.position.needsUpdate = true; };
  return mesh;
}
// FLOW FIELD / MAGNETIC DOTS: many glowing points streaming along a smooth noise field toward an optional attractor (energy, wishes, a rule "flowing")
export function flowDots(count = 300, area, o = {}) {
  const geo = new THREE.BufferGeometry(); const pos = new Float32Array(count * 3); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const pts = new THREE.Points(geo, new THREE.PointsMaterial({ color: o.color ?? 0x8ae0ff, size: o.size ?? 0.08, transparent: true, opacity: 0.85, depthWrite: false, blending: THREE.AdditiveBlending }));
  pts.frustumCulled = false; pts.userData.noBlock = true; const A = o.attract;
  pts.userData.update = t => { for (let i = 0; i < count; i++) { const life = ((t * 0.25 + hash(i)) % 1); let x = area.x0 + hash(i * 3) * (area.x1 - area.x0), y = area.y0 + hash(i * 5) * (area.y1 - area.y0), z = area.z0 + hash(i * 7) * (area.z1 - area.z0);
    for (let s = 0; s < 6; s++) { const a = noise1(x * 0.3 + t * 0.2, z * 0.3) * 3; x += Math.cos(a) * life * 0.6; z += Math.sin(a) * life * 0.6; y += noise1(x, i) * life * 0.15; }
    if (A) { const k = life * life * (o.pull ?? 0.8); x += (A.x - x) * k; y += (A.y - y) * k; z += (A.z - z) * k; } pos.set([x, y, z], i * 3); } geo.attributes.position.needsUpdate = true; };
  return pts;
}

// PERSONAL RAIN: a little cloud over ONE person with falling drops, splash rings and a growing puddle.
// update(t, pos, k = 0..1 drizzle→rain, storm = 0..1 extra size/darkness). Pure function of t.
export function personalRain(o = {}) {
  const N = o.drops ?? 220, g = new THREE.Group(); g.userData.noBlock = true;
  const dropGeo = new THREE.BoxGeometry(0.018, 0.34, 0.018); const drops = new THREE.InstancedMesh(dropGeo, new THREE.MeshBasicMaterial({ color: 0xc8dcf0, transparent: true, opacity: 0.75, depthWrite: false }), N); drops.frustumCulled = false; g.add(drops);
  const cloud = new THREE.Group(); const cm = new THREE.MeshStandardMaterial({ color: 0x8a93a3, roughness: 1, flatShading: true }); const puffs = [];
  for (let i = 0; i < 9; i++) { const p = new THREE.Mesh(new THREE.IcosahedronGeometry(0.42 + hash(i + 3) * 0.25, 1), cm); p.position.set((i - 4) * 0.28, Math.sin(i * 1.7) * 0.12, (hash(i) - 0.5) * 0.5); cloud.add(p); puffs.push(p); }
  g.add(cloud);
  const ringGeo = new THREE.RingGeometry(0.05, 0.075, 16); ringGeo.rotateX(-Math.PI / 2); const rings = new THREE.InstancedMesh(ringGeo, new THREE.MeshBasicMaterial({ color: 0xe8f2ff, transparent: true, opacity: 0.6, depthWrite: false }), 30); rings.frustumCulled = false; g.add(rings);
  const puddle = new THREE.Mesh(new THREE.CircleGeometry(1, 32), new THREE.MeshStandardMaterial({ color: 0x3a4a5a, roughness: 0.05, metalness: 0.6, transparent: true, opacity: 0.55 })); puddle.rotation.x = -Math.PI / 2; g.add(puddle);
  const d = new THREE.Object3D();
  g.userData.update = (t, pos, k = 1, storm = 0, wetFor = 3) => {
    g.visible = k > 0.01; if (!g.visible) return; const top = (o.height ?? 4.6) + storm * 1.2, R = (o.radius ?? 0.75) * (1 + storm * 0.9);
    cloud.position.set(pos.x, pos.y + top + 0.2 + Math.sin(t * 1.3) * 0.06, pos.z); const cs = (0.45 + 0.55 * k) * (1 + storm * 0.9); cloud.scale.set(cs * 1.1, cs * 0.75, cs);
    cm.color.setHex(storm > 0.5 ? 0x4a505c : 0x8a93a3); puffs.forEach((p, i) => p.position.y = Math.sin(i * 1.7 + t * 0.8) * 0.1);
    const n = Math.floor(N * Math.min(1, 0.15 + k * 0.85) * (storm > 0 ? 1 : 0.7)); const sp = 11 + storm * 6;
    for (let i = 0; i < N; i++) { if (i >= n) { d.position.set(0, -99, 0); d.scale.setScalar(0); d.updateMatrix(); drops.setMatrixAt(i, d.matrix); continue; }
      const a = hash(i * 3) * Math.PI * 2, r = Math.sqrt(hash(i * 7)) * R; const ph = (t * sp / top + hash(i * 11)) % 1;
      d.position.set(pos.x + Math.cos(a) * r + storm * 0.15 * (1 - ph), pos.y + top * (1 - ph), pos.z + Math.sin(a) * r); d.rotation.set(0, 0, storm * 0.15); d.scale.set(1, 1 + storm * 0.6, 1); d.updateMatrix(); drops.setMatrixAt(i, d.matrix); }
    drops.instanceMatrix.needsUpdate = true;
    for (let i = 0; i < 30; i++) { const ph = (t * 2.2 + hash(i * 5)) % 1; const a = hash(i * 13) * Math.PI * 2, r = Math.sqrt(hash(i * 17)) * R * 1.1; const on = i < 30 * k;
      d.position.set(pos.x + Math.cos(a) * r, 0.03, pos.z + Math.sin(a) * r); d.rotation.set(0, 0, 0); d.scale.setScalar(on ? 0.5 + ph * 3.5 : 0); d.updateMatrix(); rings.setMatrixAt(i, d.matrix); }
    rings.instanceMatrix.needsUpdate = true; rings.material.opacity = 0.6 * k;
    puddle.position.set(pos.x, 0.025, pos.z); puddle.scale.setScalar(R * (0.6 + 0.7 * Math.min(1, wetFor / 3)) * (0.5 + 0.5 * k)); puddle.material.opacity = 0.5 * k;
  };
  return g;
}
// ===== HORSE (blocky, rideable): horse(color, { mane, eyes, seed }) → group; update(t, pos, yaw, dist, mode: 'gallop'|'walk'|'stand'|'rear', k)
// sizes fit adult avatars at scale ~0.6 (shoulder ≈ 3.1). Rider: put the avatar at g.userData.saddle (world pos via localToWorld) with legs spread.
export function horse(color = 0x1a1414, o = {}) {
  const g = new THREE.Group(); const m = M(color, { roughness: 0.55 }), mane = M(o.mane ?? 0x0a0808, { roughness: 0.9 }), hoof = M(0x2a2420, { roughness: 0.6 });
  const body = new THREE.Group(); body.position.y = 2.6; g.add(body);
  const torso = new THREE.Mesh(new THREE.BoxGeometry(1.2, 1.25, 3.2), m); body.add(torso);
  const rump = new THREE.Mesh(new THREE.SphereGeometry(0.72, 16, 12), m); rump.scale.set(0.95, 0.95, 0.8); rump.position.set(0, 0.1, -1.35); body.add(rump);
  const chest = new THREE.Mesh(new THREE.SphereGeometry(0.7, 16, 12), m); chest.scale.set(0.95, 0.95, 0.8); chest.position.set(0, 0.05, 1.35); body.add(chest);
  const neck = new THREE.Group(); neck.position.set(0, 0.35, 1.5); neck.rotation.x = -0.7; body.add(neck);
  const nk = new THREE.Mesh(new THREE.BoxGeometry(0.62, 1.7, 0.78), m); nk.position.y = 0.8; neck.add(nk);
  const head = new THREE.Group(); head.position.set(0, 1.62, 0.05); head.rotation.x = 1.45; neck.add(head);
  const hd = new THREE.Mesh(new THREE.BoxGeometry(0.55, 1.15, 0.62), m); hd.position.y = 0.5; head.add(hd);
  const muz = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.36, 0.56), M(0x2a2222, { roughness: 0.7 })); muz.position.set(0, 1.0, -0.02); head.add(muz);
  for (const s of [-1, 1]) { const ear = new THREE.Mesh(new THREE.ConeGeometry(0.1, 0.3, 4), m); ear.position.set(0.18 * s, -0.12, -0.12); ear.rotation.x = Math.PI; head.add(ear);
    const eye = new THREE.Mesh(new THREE.SphereGeometry(0.07, 10, 8), o.eyes != null ? new THREE.MeshBasicMaterial({ color: o.eyes }) : M(0x0a0a0a, { roughness: 0.2 })); eye.position.set(0.29 * s, 0.35, -0.12); head.add(eye); }
  for (let i = 0; i < 7; i++) { const mn = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.36, 0.3), mane); mn.position.set(0, 0.25 + i * 0.22, -0.42); mn.rotation.x = 0.25; neck.add(mn); }
  const tail = new THREE.Group(); tail.position.set(0, 0.35, -1.85); body.add(tail); for (let i = 0; i < 4; i++) { const tp = new THREE.Mesh(new THREE.BoxGeometry(0.22 - i * 0.02, 0.5, 0.22), mane); tp.position.set(0, -0.2 - i * 0.42, -0.12 - i * 0.12); tp.rotation.x = 0.25; tail.add(tp); }
  const legs = []; for (const [x, z] of [[-0.38, 1.2], [0.38, 1.2], [-0.38, -1.2], [0.38, -1.2]]) { const p = new THREE.Group(); p.position.set(x, 2.15, z); g.add(p);
    const up = new THREE.Mesh(new THREE.BoxGeometry(0.32, 1.1, 0.36), m); up.position.y = -0.55; p.add(up); const kn = new THREE.Group(); kn.position.y = -1.1; p.add(kn);
    const lo = new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.95, 0.26), m); lo.position.y = -0.48; kn.add(lo); const hf = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.15, 0.34), hoof); hf.position.y = -0.98; kn.add(hf); legs.push({ p, kn }); }
  const saddle = new THREE.Mesh(new THREE.BoxGeometry(1.3, 0.16, 1.1), M(o.saddle ?? 0x3a1a10, { roughness: 0.6 })); saddle.position.set(0, 0.7, 0.2); body.add(saddle);
  g.userData.saddle = new THREE.Vector3(0, 3.38, 0.2); g.userData.head = head; g.userData.body = body;
  g.traverse(c => { if (c.isMesh) { c.castShadow = true; c.receiveShadow = true; } });
  g.userData.update = (t, pos, yaw, dist = 0, mode = 'gallop', k = 1) => {
    if (pos) g.position.copy(pos); if (yaw != null) g.rotation.y = yaw; const seed = o.seed ?? 0;
    if (mode === 'gallop' || mode === 'walk') { const ph = dist / (mode === 'gallop' ? 3.6 : 2.4) * Math.PI * 2, A = mode === 'gallop' ? 0.75 : 0.35;
      legs.forEach((l, i) => { const off = mode === 'gallop' ? [0, 0.4, 2.6, 3.0][i] : [0, Math.PI, Math.PI * 1.5, Math.PI * 0.5][i]; const s = Math.sin(ph + off); l.p.rotation.x = s * A; l.kn.rotation.x = Math.max(0, -Math.cos(ph + off)) * A * 1.2; });
      body.position.y = 2.6 + (mode === 'gallop' ? Math.abs(Math.sin(ph)) * 0.22 : Math.abs(Math.sin(ph * 2)) * 0.05); body.rotation.x = mode === 'gallop' ? Math.sin(ph) * 0.06 : 0; neck.rotation.x = -0.7 + Math.sin(ph) * (mode === 'gallop' ? 0.12 : 0.05); tail.rotation.x = 0.5 + Math.sin(ph) * 0.2; }
    else if (mode === 'rear') { const r = k; body.rotation.x = -0.75 * r; body.position.y = 2.6 + r * 0.9; legs[0].p.rotation.x = legs[1].p.rotation.x = -1.4 * r; legs[0].kn.rotation.x = legs[1].kn.rotation.x = 1.6 * r; legs[2].p.rotation.x = legs[3].p.rotation.x = 0.5 * r; neck.rotation.x = -0.7 - 0.3 * r; }
    else { legs.forEach(l => { l.p.rotation.x = 0; l.kn.rotation.x = 0; }); body.position.y = 2.6 + Math.sin(t * 1.4 + seed) * 0.02; body.rotation.x = 0; neck.rotation.x = -0.7 + Math.sin(t * 0.9 + seed) * 0.06; tail.rotation.x = 0.35 + Math.sin(t * 1.7) * 0.08; }
    head.rotation.z = Math.sin(t * 0.7 + seed) * 0.05;
  };
  g.userData.update(0, null, null, 0, 'stand'); return g;
}

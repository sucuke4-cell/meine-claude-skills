// sky_kit.js — skies that TELL the time of day at a glance (skill: mood-skies).
//   nightSky({seed, stars, moon, moonDir, moonSize, moonColor, milkyWay, clouds, shooting}) → group; call group.userData.update(t, camera) every frame
//       big moon with craters + soft halo glow, 2–4k twinkling stars (a few coloured, a few bright with cross-sparkle), faint milky-way band,
//       thin moonlit cloud streaks, optional shooting star. Follows the camera (always "infinitely far").
//   horizonRing({center, radius, kind:'forest'|'hills'|'mountains', color, seed}) → dark layered silhouettes all around the horizon so a
//       low camera never sees an empty green plane or bare sky behind the hero set.
//   treeWall({center, radius, rows, seed, night}) → 2–3 rows of real trees right at a clearing's edge (the "forest backdrop" in mid-shots).
import * as THREE from 'three';
import { rng, canvasTex, treePine, treeRound } from './world_kit.js';

const V = (x, y, z) => new THREE.Vector3(x, y, z);
function dirFrom(az, el) { return V(Math.cos(el) * Math.sin(az), Math.sin(el), -Math.cos(el) * Math.cos(az)); }

// ---------------- NIGHT SKY ----------------
export function nightSky(o = {}) {
  const seed = o.seed ?? 7, r = rng(seed), R = o.radius ?? 1800, g = new THREE.Group(); g.name = 'nightSky';
  // stars: Points with per-star size + colour, twinkle in the shader (deterministic in uTime)
  const N = o.stars ?? 3000, pos = new Float32Array(N * 3), size = new Float32Array(N), col = new Float32Array(N * 3), ph = new Float32Array(N);
  const tints = [[1, 1, 1], [0.8, 0.88, 1], [1, 0.92, 0.78], [0.75, 0.82, 1], [1, 0.8, 0.7]];
  for (let i = 0; i < N; i++) { const u = r(), v = r(); const az = u * Math.PI * 2, el = Math.asin(0.04 + v * 0.96) ; const d = dirFrom(az, el).multiplyScalar(R);
    pos.set([d.x, d.y, d.z], i * 3); const big = r() < 0.03; size[i] = big ? 14 + r() * 10 : 3 + r() * r() * 7; const t = tints[r() < 0.75 ? 0 : 1 + Math.floor(r() * 4)]; col.set(t, i * 3); ph[i] = r() * 100; }
  const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.BufferAttribute(pos, 3)); sg.setAttribute('size', new THREE.BufferAttribute(size, 1)); sg.setAttribute('col', new THREE.BufferAttribute(col, 3)); sg.setAttribute('ph', new THREE.BufferAttribute(ph, 1));
  const starM = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, fog: false, blending: THREE.AdditiveBlending, uniforms: { uTime: { value: 0 }, uAmt: { value: 1 } },
    vertexShader: `attribute float size; attribute vec3 col; attribute float ph; uniform float uTime; varying vec3 vCol; varying float vA; varying float vBig;
      void main(){ vCol = col; float tw = 0.65 + 0.35 * sin(uTime * (1.5 + fract(ph) * 3.0) + ph); vA = tw; vBig = step(8.0, size);
        vec4 mv = modelViewMatrix * vec4(position, 1.0); gl_PointSize = size * (0.75 + 0.25 * tw); gl_Position = projectionMatrix * mv; }`,
    fragmentShader: `uniform float uAmt; varying vec3 vCol; varying float vA; varying float vBig;
      void main(){ vec2 p = gl_PointCoord - 0.5; float d = length(p); float core = smoothstep(0.5, 0.0, d); core *= core;
        float cross = vBig * (smoothstep(0.06, 0.0, abs(p.x)) + smoothstep(0.06, 0.0, abs(p.y))) * smoothstep(0.5, 0.1, d) * 0.6;
        float a = (core + cross) * vA * uAmt; if (a < 0.01) discard; gl_FragColor = vec4(vCol * a, a); }` });
  const stars = new THREE.Points(sg, starM); stars.frustumCulled = false; g.add(stars);
  // milky way: soft dotted band across the sky
  if (o.milkyWay !== false) { const tex = canvasTex(1024, 256, (c, w, h) => { const rr = rng(seed + 3); const grd = c.createLinearGradient(0, 0, 0, h); grd.addColorStop(0, 'rgba(0,0,0,0)'); grd.addColorStop(0.5, 'rgba(150,160,220,0.22)'); grd.addColorStop(1, 'rgba(0,0,0,0)'); c.fillStyle = grd; c.fillRect(0, 0, w, h);
      for (let i = 0; i < 2600; i++) { const y = h / 2 + (rr() + rr() + rr() - 1.5) * h * 0.35; c.fillStyle = `rgba(${220 + rr() * 35},${215 + rr() * 40},255,${rr() * 0.5})`; c.fillRect(rr() * w, y, 1 + rr() * 1.5, 1 + rr() * 1.5); }
      for (let i = 0; i < 40; i++) { c.fillStyle = 'rgba(20,20,40,0.25)'; c.beginPath(); c.ellipse(rr() * w, h / 2 + (rr() - 0.5) * h * 0.2, 20 + rr() * 60, 4 + rr() * 8, 0, 0, 7); c.fill(); } });
    const band = new THREE.Mesh(new THREE.CylinderGeometry(R * 0.98, R * 0.98, R * 0.5, 64, 1, true), new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false, fog: false, side: THREE.BackSide, blending: THREE.AdditiveBlending, opacity: 0.9 }));
    band.rotation.set(1.1, 0.3, 0.5); g.add(band); g.userData.band = band; }
  // moon: lit disc with craters + 2 halo sprites (inner glow, wide haze)
  const moonDir = (o.moonDir ? o.moonDir.clone().normalize() : dirFrom(o.moonAz ?? 0.35, o.moonEl ?? 0.42)); const MS = (o.moonSize ?? 1) * R * 0.065;
  const moonTex = canvasTex(512, 512, (c, w, h) => { const rr = rng(seed + 9); const grd = c.createRadialGradient(w * 0.42, h * 0.4, w * 0.05, w / 2, h / 2, w / 2); grd.addColorStop(0, '#fffdf2'); grd.addColorStop(0.75, '#f0ead6'); grd.addColorStop(1, '#d8d0bc');
    c.fillStyle = grd; c.beginPath(); c.arc(w / 2, h / 2, w / 2 - 2, 0, 7); c.fill(); c.save(); c.beginPath(); c.arc(w / 2, h / 2, w / 2 - 2, 0, 7); c.clip();
    for (let i = 0; i < 9; i++) { c.fillStyle = `rgba(150,145,140,${0.18 + rr() * 0.2})`; c.beginPath(); c.ellipse(w * (0.2 + rr() * 0.6), h * (0.2 + rr() * 0.6), 30 + rr() * 70, 25 + rr() * 50, rr() * 3, 0, 7); c.fill(); }
    for (let i = 0; i < 40; i++) { const x = rr() * w, y = rr() * h, s = 4 + rr() * 16; c.strokeStyle = 'rgba(120,115,110,0.35)'; c.lineWidth = 2; c.beginPath(); c.arc(x, y, s, 0, 7); c.stroke(); c.fillStyle = 'rgba(255,255,255,0.15)'; c.beginPath(); c.arc(x - s * 0.2, y - s * 0.2, s * 0.6, 0, 7); c.fill(); }
    c.restore(); });
  const moonCol = new THREE.Color(o.moonColor ?? 0xc8c2b0);   // below white so bloom keeps the craters visible
  const moon = new THREE.Mesh(new THREE.CircleGeometry(MS, 48), new THREE.MeshBasicMaterial({ map: moonTex, color: moonCol, transparent: true, fog: false, depthWrite: false })); g.add(moon);
  const glowTex = canvasTex(256, 256, (c, w, h) => { const grd = c.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2); grd.addColorStop(0, 'rgba(255,255,255,1)'); grd.addColorStop(0.25, 'rgba(255,255,255,0.35)'); grd.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = grd; c.fillRect(0, 0, w, h); });
  const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, color: new THREE.Color(0xc8d8ff), transparent: true, opacity: 0.55, depthWrite: false, fog: false, blending: THREE.AdditiveBlending })); halo.scale.setScalar(MS * 5); g.add(halo);
  const haze = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, color: new THREE.Color(0x6a80c8), transparent: true, opacity: 0.35, depthWrite: false, fog: false, blending: THREE.AdditiveBlending })); haze.scale.setScalar(MS * 14); g.add(haze);
  const mp = moonDir.clone().multiplyScalar(R * 0.95); moon.position.copy(mp); halo.position.copy(mp); haze.position.copy(mp.clone().multiplyScalar(1.001)); moon.lookAt(0, 0, 0);
  // moonlit cloud streaks (thin, bluish, edge-lit)
  const clouds = new THREE.Group(); g.add(clouds);
  if (o.clouds !== false) { const ct = canvasTex(512, 128, (c, w, h) => { const rr = rng(seed + 5); for (let i = 0; i < 70; i++) { const x = w * (0.1 + rr() * 0.8), y = h * (0.35 + rr() * 0.35), rx = 30 + rr() * 80, ry = 8 + rr() * 18;
      const grd = c.createRadialGradient(x, y, 0, x, y, rx); grd.addColorStop(0, 'rgba(170,185,230,0.35)'); grd.addColorStop(1, 'rgba(170,185,230,0)'); c.fillStyle = grd; c.beginPath(); c.ellipse(x, y, rx, ry, 0, 0, 7); c.fill(); } });
    for (let i = 0; i < (o.clouds ?? 7); i++) { const az = (o.moonAz ?? 0.35) + (r() - 0.5) * 2.4, el = 0.12 + r() * 0.35; const p = dirFrom(az, el).multiplyScalar(R * 0.9);
      const s = new THREE.Mesh(new THREE.PlaneGeometry(R * 0.45, R * 0.11), new THREE.MeshBasicMaterial({ map: ct, transparent: true, depthWrite: false, fog: false, opacity: 0.8 })); s.position.copy(p); s.lookAt(0, 0, 0); clouds.add(s); } }
  // shooting star
  const shoot = new THREE.Mesh(new THREE.PlaneGeometry(R * 0.12, R * 0.0025), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0, depthWrite: false, fog: false, blending: THREE.AdditiveBlending })); g.add(shoot);
  g.userData.moon = moon; g.userData.moonDir = moonDir; g.userData.stars = stars; g.userData.clouds = clouds;
  g.userData.update = (t, camera) => { if (camera) g.position.copy(camera.position); starM.uniforms.uTime.value = t; clouds.rotation.y = t * 0.002;
    if (o.shooting) { const T0 = o.shooting, u = (t - T0) / 0.9; shoot.material.opacity = u > 0 && u < 1 ? Math.sin(u * Math.PI) * 0.9 : 0; const a = dirFrom(0.9 - u * 0.5, 0.6 - u * 0.25).multiplyScalar(R * 0.9); shoot.position.copy(a); shoot.lookAt(0, 0, 0); shoot.rotateZ(-0.5); } };
  g.userData.setAmount = k => { starM.uniforms.uAmt.value = k; moon.material.opacity = k; halo.material.opacity = 0.55 * k; haze.material.opacity = 0.35 * k; if (g.userData.band) g.userData.band.material.opacity = 0.9 * k; clouds.children.forEach(c => c.material.opacity = 0.8 * k); };
  g.traverse(c => { c.userData.noBlock = true; c.renderOrder = -1; });
  return g;
}

// ---------------- HORIZON SILHOUETTE RING ----------------
export function horizonRing(o = {}) {
  const C = o.center || V(0, 0, 0), R = o.radius ?? 160, kind = o.kind ?? 'forest', seed = o.seed ?? 4, r = rng(seed), g = new THREE.Group(); g.name = 'horizonRing';
  const col = new THREE.Color(o.color ?? (kind === 'forest' ? 0x14261c : kind === 'hills' ? 0x2a4a2a : 0x3a4458));
  for (let layer = 0; layer < 3; layer++) { const rr = R * (1 + layer * 0.25), c2 = col.clone().lerp(new THREE.Color(o.fogColor ?? 0x3a4a6a), layer * 0.25);
    const m = new THREE.MeshStandardMaterial({ color: c2, roughness: 1, flatShading: true });
    if (kind === 'forest') { const N = Math.round(rr * 1.4); const geo = new THREE.ConeGeometry(1, 1, 6); const inst = new THREE.InstancedMesh(geo, m, N); const d = new THREE.Object3D();
      for (let i = 0; i < N; i++) { const a = i / N * Math.PI * 2 + r() * 0.02, h = (10 + r() * 14) * (1 + layer * 0.35), w = h * (0.28 + r() * 0.1); d.position.set(C.x + Math.cos(a) * (rr + r() * 6), h / 2 - 1, C.z + Math.sin(a) * (rr + r() * 6)); d.scale.set(w, h, w); d.rotation.y = r() * 3; d.updateMatrix(); inst.setMatrixAt(i, d.matrix); }
      inst.instanceMatrix.needsUpdate = true; g.add(inst); }
    else { const seg = 96, pts = []; for (let i = 0; i <= seg; i++) { const a = i / seg * Math.PI * 2; const h = (kind === 'mountains' ? 30 + Math.abs(Math.sin(a * 7 + seed + layer)) * 60 + r() * 15 : 8 + Math.sin(a * 5 + seed + layer) * 6 + r() * 3) * (1 + layer * 0.4); pts.push([a, h]); }
      const geo = new THREE.BufferGeometry(), vs = []; for (let i = 0; i < seg; i++) { const [a0, h0] = pts[i], [a1, h1] = pts[i + 1]; const p = (a, y) => [C.x + Math.cos(a) * rr, y, C.z + Math.sin(a) * rr];
        vs.push(...p(a0, -2), ...p(a1, -2), ...p(a1, h1), ...p(a0, -2), ...p(a1, h1), ...p(a0, h0)); }
      geo.setAttribute('position', new THREE.Float32BufferAttribute(vs, 3)); geo.computeVertexNormals(); m.side = THREE.DoubleSide; g.add(new THREE.Mesh(geo, m)); } }
  g.traverse(c => { c.userData.noBlock = true; });
  return g;
}

// ---------------- TREE WALL AT A CLEARING EDGE ----------------
export function treeWall(o = {}) {
  const C = o.center || V(0, 0, 0), R = o.radius ?? 14, rows = o.rows ?? 3, seed = o.seed ?? 5, r = rng(seed), g = new THREE.Group(); g.name = 'treeWall'; const gaps = o.gaps || []; // gaps: [{a, w}] angle (rad) + width (rad) to keep a path open
  for (let row = 0; row < rows; row++) { const rr = R + row * 3.2, n = Math.round(rr * 2 * Math.PI / (2.6 + row * 0.4));
    for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2 + row * 0.37 + (r() - 0.5) * 0.08; if (gaps.some(gp => Math.abs(Math.atan2(Math.sin(a - gp.a), Math.cos(a - gp.a))) < gp.w / 2)) continue;
      const t = r() < (o.pineMix ?? 0.65) ? treePine(seed * 100 + row * 37 + i, 1.1 + r() * 0.7 + row * 0.25) : treeRound(seed * 100 + row * 37 + i, 1.0 + r() * 0.6 + row * 0.2);
      t.position.set(C.x + Math.cos(a) * (rr + (r() - 0.5) * 1.6), 0, C.z + Math.sin(a) * (rr + (r() - 0.5) * 1.6)); t.rotation.y = r() * 6; g.add(t); } }
  g.traverse(c => { if (c.isMesh) { c.castShadow = true; c.receiveShadow = true; } c.userData.noBlock = true; });
  if (o.night) g.traverse(c => { if (c.isMesh && c.material && c.material.color) { c.material = c.material.clone(); c.material.color.multiplyScalar(1 - o.night * 0.4); } });
  return g;
}

// aurora(o) — northern lights (penguin1, 2026-12-04): N curtains of additive light that ripple and fold slowly.
//   aurora({ center, radius, height, colors:[0x3affa0,0x8a5aff], strength }) → Group; .userData.update(t)
//   Put it far (radius 150–400) behind the subject, at night (nightSky), fog OFF on its material (fog would grey it out).
export function aurora(o = {}) {
  const g = new THREE.Group(), C = o.center || new THREE.Vector3(), R = o.radius ?? 260, H = o.height ?? 110, cols = (o.colors || [0x3affa0, 0x8a5aff]).map(c => new THREE.Color(c));
  const mats = [];
  for (let i = 0; i < (o.count ?? 4); i++) {
    const geo = new THREE.PlaneGeometry(R * 1.6, H, 120, 1);
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, fog: false,
      uniforms: { t: { value: 0 }, c1: { value: cols[0] }, c2: { value: cols[1 % cols.length] }, k: { value: o.strength ?? 0.8 }, seed: { value: i * 3.7 } },
      vertexShader: `uniform float t, seed; varying vec2 vUv; void main(){ vUv = uv; vec3 p = position; p.z += sin(p.x * 0.018 + t * 0.25 + seed) * 22.0 + sin(p.x * 0.05 - t * 0.4 + seed * 2.0) * 7.0; gl_Position = projectionMatrix * modelViewMatrix * vec4(p, 1.0); }`,
      fragmentShader: `uniform float t, k, seed; uniform vec3 c1, c2; varying vec2 vUv;
        float n(float x){ return sin(x) * 0.5 + 0.5; }
        void main(){ float rays = n(vUv.x * 90.0 + t * 0.6 + seed) * 0.55 + n(vUv.x * 37.0 - t * 0.35 + seed * 2.0) * 0.45; float band = smoothstep(0.0, 0.18, vUv.y) * (1.0 - smoothstep(0.35, 1.0, vUv.y));
          float edge = smoothstep(0.0, 0.12, vUv.x) * (1.0 - smoothstep(0.88, 1.0, vUv.x)); vec3 c = mix(c1, c2, smoothstep(0.25, 0.95, vUv.y));
          gl_FragColor = vec4(c * band * edge * (0.35 + rays * 0.9) * k * (0.75 + 0.25 * sin(t * 0.5 + seed)), 1.0); }` });
    const p = new THREE.Mesh(geo, m); const a = -0.35 + i * 0.22; p.position.set(C.x + Math.sin(a) * R, C.y + H * 0.5 + 40 + i * 8, C.z - Math.cos(a) * R); p.lookAt(C.x, p.position.y, C.z); p.frustumCulled = false; p.renderOrder = -5; g.add(p); mats.push(m);
  }
  g.userData.update = t => mats.forEach(m => { m.uniforms.t.value = t; });
  return g;
}

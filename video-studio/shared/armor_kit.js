// armor_kit.js — power-fantasy look for block avatars (2026-12-17). OWN designs inspired by the "dark hunter" genre look, not a copy of any character.
//   shadowArmor(av, o)  black plate armour with glowing energy cracks, spiked pauldrons, high collar, clawed gauntlets, torn cape, smoke tendrils
//   powerAura(av, o)    rising flame wisps + sparks + a coloured light around a character
//   gate(o)             a hovering portal (swirling energy disc + ring + ground glow)
//   shadowSoldier(o)    a black silhouette soldier with glowing eyes that can RISE out of the ground (riseAt(t, t0))
// Every builder with animation has userData.update(t).
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { rng } from './world_kit.js';
import { makeBlockAvatar, setBlockFace } from './avatars_block.js';

const C = c => new THREE.Color(c);
const css = c => '#' + C(c).getHexString();
const rbox = (w, h, d, r = 0.06) => new RoundedBoxGeometry(w, h, d, 3, r);

// glowing crack texture: jagged branching lines on black (used as emissiveMap → only the cracks glow + bloom)
function crackTex(seed = 1, n = 6, w = 256, h = 256) { const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d'); x.fillStyle = '#000'; x.fillRect(0, 0, w, h);
  const r = rng(seed); x.lineCap = 'round'; x.lineJoin = 'round';
  const bolt = (px, py, ang, len, width, depth) => { for (const [lw, a] of [[width * 4, 0.18], [width * 2, 0.4], [width, 1]]) { x.strokeStyle = `rgba(255,255,255,${a})`; x.lineWidth = lw; x.beginPath(); x.moveTo(px, py);
      let qx = px, qy = py, r2 = rng(seed * 31 + depth * 7 + Math.floor(px)); for (let s = 0; s < 8; s++) { ang += (r2() - 0.5) * 0.9; qx += Math.cos(ang) * len / 8; qy += Math.sin(ang) * len / 8; x.lineTo(qx, qy); } x.stroke(); }
    if (depth < 2) for (let b = 0; b < 2; b++) bolt(px + Math.cos(ang) * len * (0.3 + r() * 0.4), py + Math.sin(ang) * len * (0.3 + r() * 0.4), ang + (r() - 0.5) * 2, len * 0.5, width * 0.6, depth + 1); };
  for (let i = 0; i < n; i++) bolt(w * (0.2 + r() * 0.6), h * (0.15 + r() * 0.7), r() * 6.28, w * (0.35 + r() * 0.3), 3 + r() * 2, 0);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }
// main chest sigil: a crescent split by a jagged bolt (own emblem)
function sigilTex() { const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d'); x.fillStyle = '#000'; x.fillRect(0, 0, 256, 256);
  for (const [lw, a] of [[26, 0.15], [12, 0.45], [5, 1]]) { x.strokeStyle = `rgba(255,255,255,${a})`; x.lineWidth = lw; x.beginPath(); x.arc(128, 120, 62, 0.6, Math.PI * 2 - 0.6); x.stroke();
    x.beginPath(); x.moveTo(150, 30); x.lineTo(118, 100); x.lineTo(146, 118); x.lineTo(104, 220); x.stroke(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }
// torn cape alpha
function capeTex(seed = 3) { const c = document.createElement('canvas'); c.width = 128; c.height = 256; const x = c.getContext('2d'); const r = rng(seed); x.fillStyle = '#fff'; x.beginPath(); x.moveTo(0, 0); x.lineTo(128, 0);
  let px = 128; while (px > 0) { const nx = Math.max(0, px - 8 - r() * 14); x.lineTo(px - (px - nx) / 2, 170 + r() * 86); x.lineTo(nx, 150 + r() * 60); px = nx; } x.closePath(); x.fill(); return new THREE.CanvasTexture(c); }

// detailed wisp materials (2026-12-17 v2, user: the shoulder wisps were "only purple, no detail, look dead")
//  flame: dark shadow-fire — black core, bright violet veins streaming upward, hot pink-white near the root, the tip burns away in noisy holes
//  rune:  dark energy ribbon — two thin glowing edge lines, runes flowing up the middle, crackling sparks
function wispMat(style, U) {
  return new THREE.ShaderMaterial({ uniforms: U, transparent: true, depthWrite: false, side: THREE.DoubleSide,
    vertexShader: 'varying vec2 vUv; varying vec3 vN; varying vec3 vV; void main(){ vUv = uv; vec4 w = modelViewMatrix * vec4(position,1.0); vN = normalize(normalMatrix * normal); vV = normalize(-w.xyz); gl_Position = projectionMatrix * w; }',
    fragmentShader: `uniform float uT; uniform vec3 uG, uHot; varying vec2 vUv; varying vec3 vN; varying vec3 vV;
      float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
      float n(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(h(i), h(i+vec2(1,0)), f.x), mix(h(i+vec2(0,1)), h(i+vec2(1,1)), f.x), f.y); }
      float fbm(vec2 p){ float v = 0.0, a = 0.5; for (int k = 0; k < 5; k++) { v += a * n(p); p *= 2.1; a *= 0.5; } return v; }
      void main(){ float u = vUv.x, ar = vUv.y * 6.2832; vec2 ring = vec2(cos(ar), sin(ar));
        float rim = pow(1.0 - abs(dot(normalize(vN), normalize(vV))), 1.8);
        ${style === 'flame' ? `
        float flow = fbm(vec2(u * 7.0 - uT * 2.2, 0.0) + ring * 1.3);
        float veins = pow(1.0 - abs(fbm(vec2(u * 11.0 - uT * 3.0, 3.0) + ring * 2.0) * 2.0 - 1.0), 7.0);
        float burn = fbm(vec2(u * 9.0 - uT * 1.6, 7.0) + ring * 1.7);
        float a = smoothstep(u * 1.05 - 0.05, u * 1.05 + 0.25, burn + 0.35 - u * 0.25);
        vec3 col = vec3(0.012, 0.004, 0.025) + uG * (veins * 1.05 + rim * 0.6 + flow * 0.12) + uHot * pow(1.0 - u, 5.0) * (0.3 + veins * 0.6);
        col += uHot * smoothstep(0.06, 0.0, abs(burn + 0.35 - u * 0.25 - u * 1.05 - 0.1)) * 0.9;   /* glowing burning edge */
        gl_FragColor = vec4(col, a * (0.7 + 0.3 * rim));` : `
        float edge = smoothstep(0.12, 0.0, abs(abs(sin(ar * 0.5)) - 0.98)) + pow(rim, 3.0) * 1.2;
        vec2 rc = vec2(u * 14.0 - uT * 1.4, vUv.y * 3.0); vec2 cell = floor(rc), f = fract(rc) - 0.5;
        float rune = step(0.45, h(cell)) * (step(abs(f.x), 0.06) * step(abs(f.y), 0.3) + step(abs(f.y), 0.06) * step(abs(f.x), 0.25) * step(0.5, h(cell + 3.1)) + step(abs(f.x + f.y), 0.07) * step(abs(f.y), 0.25) * step(0.5, h(cell + 7.7)));
        float spark = step(0.97, h(floor(vec2(u * 40.0 - uT * 9.0, vUv.y * 8.0)))) * step(0.5, fract(uT * 7.0 + h(floor(vec2(u * 40.0, 0.0)))));
        float fade = smoothstep(1.0, 0.7, u);
        vec3 col = vec3(0.015, 0.005, 0.03) + uG * (edge * 1.0 + rune * 1.2 + rim * 0.3) + uHot * (spark * 1.6 + pow(1.0 - u, 6.0) * 0.4);
        gl_FragColor = vec4(col, fade * (0.75 + 0.25 * rim));`} }` }); }

export function shadowArmor(av, o = {}) {
  const P = av.userData.P, glow = C(o.glow ?? 0x9a4aff), g = { parts: [] };
  const plate = (seed, k = 1) => new THREE.MeshStandardMaterial({ color: o.metal ?? 0x0e0c16, metalness: 0.75, roughness: 0.32, emissive: glow, emissiveMap: crackTex(seed, 4 + seed % 3), emissiveIntensity: (o.crack ?? 2.2) * k });
  const dark = new THREE.MeshStandardMaterial({ color: o.metal ?? 0x0e0c16, metalness: 0.7, roughness: 0.38 });
  const add = (par, geo, m, x, y, z, rx = 0, ry = 0, rz = 0) => { const mesh = new THREE.Mesh(geo, m); mesh.position.set(x, y, z); mesh.rotation.set(rx, ry, rz); mesh.castShadow = true; par.add(mesh); g.parts.push(mesh); return mesh; };
  // torso: chest plate + sigil + ab plates + belt + high collar
  add(P.body, rbox(2.16, 1.15, 1.14, 0.12), plate(1), 0, 1.45, 0);
  const sig = new THREE.MeshStandardMaterial({ color: 0x0e0c16, metalness: 0.75, roughness: 0.3, emissive: glow, emissiveMap: sigilTex(), emissiveIntensity: 3, transparent: false });
  add(P.body, new THREE.PlaneGeometry(0.8, 0.8), sig, 0, 1.45, 0.58);
  for (let i = 0; i < 3; i++) add(P.body, rbox(1.7 - i * 0.08, 0.26, 1.08, 0.05), i === 1 ? plate(5, 0.7) : dark, 0, 0.78 - i * 0.28, 0);
  add(P.body, rbox(2.12, 0.18, 1.12, 0.04), dark, 0, 0.06, 0);
  add(P.body, rbox(1.5, 0.42, 1.1, 0.1), dark, 0, 2.18, -0.02, -0.12);   // collar
  for (const s of [-1, 1]) add(P.body, new THREE.ConeGeometry(0.16, 0.7, 5), dark, s * 0.62, 2.4, -0.25, -0.5, 0, s * -0.35);
  // clawed gauntlet, built like a real hand: the arm hangs down, so the knuckle row runs FRONT-TO-BACK (z) and the fingers curl INWARD toward the thigh.
  //   palm block (narrower than the arm) → 4 fingers of different length (middle longest), each 3 round segments with joint balls and a plate on the back → glowing claw tips; thumb on the front.
  const tipM = new THREE.MeshStandardMaterial({ color: 0x1a0a2a, metalness: 0.6, roughness: 0.3, emissive: glow, emissiveIntensity: 1.8 });
  const segM = new THREE.MeshStandardMaterial({ color: 0x2e2a3c, metalness: 0.6, roughness: 0.32 });
  const knuckM = plate(31, 0.6);
  const FING = [[0.2, [0.23, 0.17, 0.14]], [0.07, [0.26, 0.19, 0.15]], [-0.07, [0.24, 0.18, 0.14]], [-0.2, [0.19, 0.14, 0.12]]];   // [z offset, segment lengths] index → little
  function clawHand(par, yEnd, side) { const inward = -side, hand = new THREE.Group(); hand.position.set(inward * 0.08, yEnd, 0); hand.scale.setScalar(1.25); par.add(hand);
    add(par, rbox(1.02, 0.14, 1.02, 0.05), dark, 0, yEnd + 0.02, 0); hand.userData.fingers = [];   /* cuff cap above hides the skin-coloured end of the block arm */
    add(hand, rbox(0.34, 0.5, 0.64, 0.1), knuckM, 0, -0.22, 0);                                     // palm / back of hand
    add(hand, rbox(0.06, 0.4, 0.56, 0.03), dark, -inward * 0.19, -0.2, 0);                           // back plate
    FING.forEach(([z, L], k) => { let f = new THREE.Group(); f.position.set(inward * 0.02, -0.46, z); f.rotation.set((k - 1.5) * -0.06, 0, -inward * -0.18); hand.add(f); hand.userData.fingers.push(f);
      add(f, new THREE.SphereGeometry(0.075, 12, 8), segM, 0, 0, 0);                                  // knuckle
      L.forEach((len, j) => { const r = 0.068 - j * 0.008;
        add(f, new THREE.CylinderGeometry(r * 0.9, r, len, 10), segM, 0, -len / 2, 0);
        add(f, rbox(0.025, len * 0.75, r * 1.2, 0.01), j === 0 ? knuckM : dark, -inward * r * 0.95, -len / 2, 0);   // armour plate on the back of the finger
        const nf = new THREE.Group(); nf.position.y = -len; nf.rotation.z = inward * (0.32 + j * 0.08) * -1; f.add(nf); f = nf;   // curl toward the palm
        if (j < 2) add(f, new THREE.SphereGeometry(r * 0.95, 10, 8), segM, 0, 0, 0); });
      add(f, new THREE.ConeGeometry(0.038, 0.22, 6), tipM, inward * 0.01, -0.09, 0, 0, 0, Math.PI + inward * -0.35); });   // claw
    let th = new THREE.Group(); th.position.set(inward * 0.12, -0.2, 0.3); th.rotation.set(0.75, 0, inward * -0.35); hand.add(th);
    add(th, new THREE.SphereGeometry(0.08, 12, 8), segM, 0, 0, 0); add(th, new THREE.CylinderGeometry(0.065, 0.075, 0.2, 10), segM, 0, -0.1, 0);
    const t2 = new THREE.Group(); t2.position.y = -0.2; t2.rotation.x = 0.35; th.add(t2); add(t2, new THREE.CylinderGeometry(0.055, 0.065, 0.16, 10), segM, 0, -0.08, 0);
    add(t2, rbox(0.03, 0.13, 0.11, 0.01), dark, -inward * 0.06, -0.08, 0); add(t2, new THREE.ConeGeometry(0.045, 0.17, 6), tipM, 0, -0.22, 0, Math.PI, 0, 0);
    return hand; }
  // pauldrons with three curved spikes, forearm plates, clawed hands
  for (const [side, arm] of [[-1, P.armL], [1, P.armR]]) {
    add(arm, rbox(1.22, 0.62, 1.2, 0.2), plate(7 + side, 0.8), side * 0.08, 0.05, 0, 0, 0, side * 0.25);
    for (let k = 0; k < 3; k++) add(arm, new THREE.ConeGeometry(0.13 - k * 0.02, 0.85 - k * 0.15, 5), dark, side * (0.3 + k * 0.18), 0.45 - k * 0.06, -0.15 + k * 0.12, 0.1, 0, side * (-0.75 - k * 0.15));
    add(arm, rbox(1.04, 0.9, 1.04, 0.1), plate(11 + side), 0, -1.35, 0);
    if (o.claws !== false) clawHand(P['elbow' + (side < 0 ? 'L' : 'R')] ? P['elbow' + (side < 0 ? 'L' : 'R')] : arm, P['elbow' + (side < 0 ? 'L' : 'R')] ? -0.99 : -1.85, side);
    else { add(arm, rbox(1.08, 0.5, 1.08, 0.1), plate(41 + side), 0, -1.78, 0); add(arm, rbox(1.12, 0.1, 1.12, 0.04), dark, 0, -1.5, 0);   /* plain armoured gauntlet (user: no claws when he holds the daggers) */
      for (let k = 0; k < 3; k++) add(arm, rbox(0.12, 0.3, 0.9, 0.04), dark, side * -0.48, -1.75 + k * 0.0, -0.3 + k * 0.3); }
  }
  for (const [side, leg] of [[-1, P.legL], [1, P.legR]]) { add(leg, rbox(1.06, 1.0, 1.06, 0.08), plate(21 + side), 0, -1.35, 0); add(leg, new THREE.ConeGeometry(0.12, 0.38, 5), dark, 0, -0.75, 0.55, Math.PI / 2, 0, 0); add(leg, rbox(1.04, 0.42, 1.04, 0.08), dark, 0, -0.62, 0); }
  // torn cape: segmented so it can sway
  if (o.cape !== false) { const cm = new THREE.MeshStandardMaterial({ color: o.capeColor ?? 0x0a0810, roughness: 0.85, alphaMap: capeTex(), transparent: true, alphaTest: 0.4, side: THREE.DoubleSide });
    const geo = new THREE.PlaneGeometry(2.2, 3.6, 8, 12); geo.translate(0, -1.8, 0); const cape = add(P.body, geo, cm, 0, 2.05, -0.62, 0.08); const base = geo.attributes.position.array.slice();
    g.cape = { mesh: cape, base }; }
  // shadow wisps: tapered, curling ribbons of black smoke with a glowing violet rim, rebuilt every frame so they wave like smoke
  const tendrils = [];
  const WS = o.wispStyle ?? 'smoke', WU = { uT: { value: 0 }, uG: { value: glow.clone() }, uHot: { value: C(o.hot ?? 0xffb8ff) } };
  if (o.tendrils !== false) { const tm = WS === 'smoke' ? new THREE.MeshStandardMaterial({ color: 0x050409, roughness: 0.9, metalness: 0, emissive: glow, emissiveIntensity: 1, side: THREE.DoubleSide, transparent: true }) : wispMat(WS, WU);
    if (WS === 'smoke') tm.onBeforeCompile = sh => { sh.fragmentShader = sh.fragmentShader.replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n float rimK = pow(1.0 - abs(dot(normalize(vNormal), normalize(vViewPosition))), 2.2); totalEmissiveRadiance *= 0.08 + rimK * 2.6;'); };
    const r = rng(o.seed ?? 4), SEG = 36, RAD = 8;
    for (let i = 0; i < (o.wisps ?? 9); i++) { const s = i % 2 ? 1 : -1, k = Math.floor(i / 2);
      const root = new THREE.Vector3(s * (0.55 + r() * 0.5), 1.7 + r() * 0.6, -0.45 - r() * 0.2);
      const dir = new THREE.Vector3(s * (0.5 + r() * 0.6), 1.0, -0.35 - r() * 0.3).normalize();
      const len = 2.4 + r() * 2.2 + k * 0.2, w0 = 0.16 + r() * 0.08;
      const geo = new THREE.BufferGeometry(), pos = new Float32Array((SEG + 1) * RAD * 3), idx = [];
      for (let a = 0; a < SEG; a++) for (let b = 0; b < RAD; b++) { const p0 = a * RAD + b, p1 = a * RAD + (b + 1) % RAD, p2 = p0 + RAD, p3 = p1 + RAD; idx.push(p0, p2, p1, p1, p2, p3); }
      geo.setIndex(idx); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
      const uvs = new Float32Array((SEG + 1) * RAD * 2); for (let a2 = 0; a2 <= SEG; a2++) for (let b = 0; b < RAD; b++) { uvs[(a2 * RAD + b) * 2] = a2 / SEG; uvs[(a2 * RAD + b) * 2 + 1] = b / RAD; } geo.setAttribute('uv', new THREE.BufferAttribute(uvs, 2));
      const mesh = add(P.body, geo, tm, 0, 0, 0); mesh.castShadow = false; mesh.frustumCulled = false;
      mesh.userData = { root, dir, len, w0, s, ph: r() * 6.28, fq: 1.2 + r() * 1.2, curl: 0.6 + r() * 0.8 }; tendrils.push(mesh); } }
  const _p = new THREE.Vector3(), _q = new THREE.Vector3(), _t = new THREE.Vector3(), _n = new THREE.Vector3(), _b = new THREE.Vector3(), up = new THREE.Vector3(0, 0, 1);
  const wisp = (m, t) => { const d = m.userData, SEG = 36, RAD = 8, a = m.geometry.attributes.position, pts = [];
    for (let i = 0; i <= SEG; i++) { const u = i / SEG, L = u * d.len;
      const wave = Math.sin(t * d.fq - u * 5 + d.ph) * u * 0.55 * d.curl, wave2 = Math.cos(t * d.fq * 0.7 - u * 4 + d.ph * 2) * u * 0.35;
      pts.push(new THREE.Vector3(d.root.x + d.dir.x * L + d.s * u * u * 0.6 * d.curl + wave, d.root.y + d.dir.y * L, d.root.z + d.dir.z * L + wave2)); }
    for (let i = 0; i <= SEG; i++) { const u = i / SEG; _t.copy(pts[Math.min(SEG, i + 1)]).sub(pts[Math.max(0, i - 1)]).normalize(); _n.crossVectors(_t, up).normalize(); _b.crossVectors(_t, _n);
      const w = d.w0 * Math.pow(1 - u, 0.9) * (0.75 + 0.25 * Math.sin(u * 9 + t * 2 + d.ph)) + 0.004;   // tapered + slight pulsing like smoke
      for (let k = 0; k < RAD; k++) { const ang = k / RAD * Math.PI * 2; _q.copy(pts[i]).addScaledVector(_n, Math.cos(ang) * w * 1.6).addScaledVector(_b, Math.sin(ang) * w * 0.55); a.setXYZ(i * RAD + k, _q.x, _q.y, _q.z); } }   // flattened ribbon
    a.needsUpdate = true; m.geometry.computeVertexNormals(); };
  tendrils.forEach(m => wisp(m, 0));
  if (WS !== 'smoke' && tendrils.length) {   /* glowing embers that peel off the wisps and drift up (flame + rune styles) */
    const tex = (() => { const c = document.createElement('canvas'); c.width = c.height = 32; const x = c.getContext('2d'); const gr = x.createRadialGradient(16, 16, 0, 16, 16, 16); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.35, 'rgba(255,255,255,.5)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = gr; x.fillRect(0, 0, 32, 32); return new THREE.CanvasTexture(c); })();
    const sp = [], r2 = rng(77); for (let i = 0; i < 40; i++) { const m = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, color: i % 3 ? glow : C(o.hot ?? 0xffb8ff), blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, fog: false })); P.body.add(m); sp.push({ m, w: tendrils[i % tendrils.length], u0: r2(), sp: 0.25 + r2() * 0.4, s: 0.05 + r2() * 0.08, dx: (r2() - 0.5) * 0.6 }); }
    g.embers = { update: t => sp.forEach(e => { const ph = (t * e.sp + e.u0) % 1, a = e.w.geometry.attributes.position, i = Math.min(35, Math.floor(ph * 30)) * 8; e.m.position.set(a.getX(i) + e.dx * ph, a.getY(i) + ph * 0.9, a.getZ(i)); e.m.scale.setScalar(e.s * (1 - ph)); e.m.material.opacity = Math.sin(ph * Math.PI); }) }; }
  av.userData.armor = g;
  av.userData.armorUpdate = t => { WU.uT.value = t; tendrils.forEach(m => wisp(m, t)); if (g.embers) g.embers.update(t);
    if (g.cape) { const a = g.cape.mesh.geometry.attributes.position; for (let i = 0; i < a.count; i++) { const by = g.cape.base[i * 3 + 1], bx = g.cape.base[i * 3], d = -by / 3.6;
        a.setZ(i, -d * d * (0.5 + 0.25 * Math.sin(t * 2.1 + bx * 1.7 + by)) ); a.setX(i, bx + d * 0.08 * Math.sin(t * 1.7 + by * 2)); } a.needsUpdate = true; } };
  return g;
}

// power aura: flame wisps that rise around the body + a coloured point light
let _wisp; function wispTex() { if (_wisp) return _wisp; const c = document.createElement('canvas'); c.width = 64; c.height = 128; const x = c.getContext('2d');
  const gr = x.createRadialGradient(32, 90, 2, 32, 80, 60); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.25, 'rgba(255,255,255,0.55)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
  x.fillStyle = gr; x.beginPath(); x.moveTo(32, 0); x.quadraticCurveTo(64, 70, 32, 128); x.quadraticCurveTo(0, 70, 32, 0); x.fill(); _wisp = new THREE.CanvasTexture(c); return _wisp; }
export function powerAura(av, o = {}) { const g = new THREE.Group(); g.name = 'powerAura'; const r = rng(o.seed ?? 8), N = o.count ?? 60, col = C(o.color ?? 0x9a4aff);
  const ws = []; for (let i = 0; i < N; i++) { const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: wispTex(), color: col, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, fog: false }));
    sp.userData = { a: r() * 6.28, rad: 0.25 + r() * 0.35, ph: r(), sp: 0.7 + r() * 0.8, y0: r() * 0.5 }; g.add(sp); ws.push(sp); }
  const light = new THREE.PointLight(col, o.light ?? 8, 6, 1.6); g.add(light);
  g.userData.update = t => { av.updateWorldMatrix(true, false); const s = av.scale.x, base = av.getWorldPosition(new THREE.Vector3()), H = 5.0 * s * (o.height ?? 1);
    light.position.copy(base).add(new THREE.Vector3(0, H * 0.5, 0.4 * s));
    ws.forEach(w => { const u = (t * w.userData.sp * 0.6 + w.userData.ph) % 1, d = w.userData; const rad = d.rad * (1 - u * 0.4);
      w.position.set(base.x + Math.cos(d.a + t * 0.5) * rad, base.y + (d.y0 + u) * H, base.z + Math.sin(d.a + t * 0.5) * rad * 0.6);
      const k = (o.size ?? 0.5) * (1 - u * 0.6); w.scale.set(k * 0.6, k * 1.4, 1); w.material.opacity = (o.strength ?? 0.5) * Math.sin(u * Math.PI); }); };
  return g; }

// hovering gate / portal
export function gate(o = {}) { const g = new THREE.Group(); g.name = 'gate'; const R = o.radius ?? 3, A = C(o.color ?? 0x3a8aff), B = C(o.core ?? 0xe8f4ff);
  const U = { uTime: { value: 0 }, uA: { value: A }, uB: { value: B } };
  const disc = new THREE.Mesh(new THREE.CircleGeometry(R, 64), new THREE.ShaderMaterial({ uniforms: U, transparent: true, depthWrite: false, side: THREE.DoubleSide,
    vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: `uniform float uTime; uniform vec3 uA, uB; varying vec2 vUv;
      float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
      float n(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(h(i), h(i+vec2(1,0)), f.x), mix(h(i+vec2(0,1)), h(i+vec2(1,1)), f.x), f.y); }
      float fbm(vec2 p){ float v = 0.0, a = 0.5; for (int k = 0; k < 4; k++) { v += a * n(p); p *= 2.03; a *= 0.5; } return v; }
      void main(){ vec2 p = vUv - 0.5; float r = length(p) * 2.0, a = atan(p.y, p.x);
        /* TUNNEL: depth = 1/r, the walls stream toward the viewer and twist (v2 2026-12-17: user said the portal was plain purple without detail) */
        float depth = 0.35 / max(r, 0.02) + uTime * 0.9, tw = a / 6.2832 + depth * 0.18;
        float tA = a + depth * 1.13; vec2 tp = vec2(cos(tA), sin(tA)) * 2.6 + vec2(depth * 1.7, depth * 0.9);   /* seamless around the circle (atan jumps at ±pi) */
        float wall = fbm(tp) * 0.7 + fbm(tp * 2.7 + 3.1) * 0.5;
        float rings = pow(0.5 + 0.5 * sin(depth * 9.0), 6.0) * 0.6;                       /* ribs of the tunnel */
        float arms = pow(0.5 + 0.5 * sin(a * 4.0 + r * 7.0 - uTime * 2.6), 10.0);           /* bright spiral arms */
        vec2 sc2 = vec2(a * 28.6, depth * 16.0); float stars = step(0.993, h(floor(sc2))) * smoothstep(0.5, 0.0, length(fract(sc2) - 0.5)) * smoothstep(0.15, 0.6, r) * 1.6;   /* light streaks rushing past */
        float bolt = smoothstep(0.018, 0.0, abs(fbm(vec2(cos(a), sin(a)) * 2.2 + vec2(uTime * 3.0, 0.0)) - 0.5 - (r - 0.75) * 0.8)) * smoothstep(0.35, 0.8, r);   /* crackling arcs */
        float fade = smoothstep(0.0, 0.45, r);                                              /* dark, deep centre */
        vec3 tint = mix(uA, vec3(1.0, 0.35, 0.75), 0.5 + 0.5 * sin(depth * 1.3 + a));   /* blue ↔ magenta bands along the tunnel */
        float w2 = pow(wall, 2.6) * 2.6;
        vec3 col = vec3(0.01, 0.0, 0.03) + tint * w2 * fade + uB * (rings * 0.9 * fade + arms * 0.45 * fade) + vec3(1.0) * (stars * 1.3 + bolt * 1.2);
        col += vec3(0.05, 0.0, 0.08) * (1.0 - fade);
        float edge = smoothstep(1.0, 0.9, r) * smoothstep(0.78, 0.97, r);
        col += uB * edge * (1.2 + 0.6 * sin(a * 18.0 + uTime * 8.0));
        float al = smoothstep(1.0, 0.95, r);
        gl_FragColor = vec4(col, al); }` }));
  g.add(disc); const ring = new THREE.Mesh(new THREE.TorusGeometry(R * 1.01, R * 0.025, 8, 96), new THREE.MeshBasicMaterial({ color: o.ring ?? B, fog: false })); g.add(ring);
  const light = new THREE.PointLight(A, o.light ?? 30, R * 6, 1.5); light.position.z = 1; g.add(light);
  g.userData.update = t => { U.uTime.value = t; ring.scale.setScalar(1 + 0.01 * Math.sin(t * 5)); }; return g; }

// shadow soldier: pure black block figure with a purple rim, glowing eyes; riseAt sinks/raises it out of the ground with smoke
export function shadowSoldier(o = {}) { const av = makeBlockAvatar({ seed: o.seed ?? 1, skin: 0x08070c, shirt: 'tee', color: 0x08070c, sleeve: 0x08070c, pants: 0x08070c, shoes: 0x08070c,
    hair: { style: o.hair ?? 'slick', color: 0x08070c }, face: { anime: true, iris: 0x1a0a2a, glow: o.eyes ?? 0x9a6aff, glowStyle: 'halo' }, scale: o.scale ?? 0.3 });
  av.traverse(m => { if (m.isMesh) { m.material = Array.isArray(m.material) ? m.material.map(x => x.map ? x : dk(x, o)) : (m.material.map ? m.material : dk(m.material, o)); } });
  setBlockFace(av, o.expr ?? 'stern'); if ((o.hair ?? 'spiky') === 'spiky') spikyHair(av, { color: 0x08070c, seed: o.seed });
  av.userData.riseAt = (t, t0, y = 0, dur = 1.2) => { const u = Math.min(1, Math.max(0, (t - t0) / dur)), e = 1 - Math.pow(1 - u, 3); av.position.y = y - (1 - e) * 6 * av.scale.x; av.visible = t >= t0 - 0.05; return e; };
  return av; }
function dk(m, o) { return new THREE.MeshStandardMaterial({ color: 0x08070c, roughness: 0.6, emissive: C(o.rim ?? 0x4a1a8a), emissiveIntensity: 0.55 }); }

// spiky anime hair: a layer of tapered spikes on top of a base hair style (slick works best). Bangs fall over the forehead in 5 sharp tips.
export function spikyHair(av, o = {}) { const H = av.userData.P.head, m = new THREE.MeshStandardMaterial({ color: o.color ?? 0x14101a, roughness: 0.55, metalness: 0.05 }), r = rng(o.seed ?? 6);
  const spike = (x, y, z, len, rad, rx, rz) => { const c = new THREE.Mesh(new THREE.ConeGeometry(rad, len, 5), m); c.position.set(x, y, z); c.rotation.set(rx, 0, rz); c.castShadow = true; H.add(c); };
  for (let i = 0; i < 16; i++) { const a = (i / 16) * Math.PI * 2, x = Math.cos(a) * 0.48, z = Math.sin(a) * 0.45 - 0.08; if (z > 0.3) continue;
    spike(x, 0.62, z, 0.55 + r() * 0.3, 0.17, -z * 1.6 - 0.2, -x * 1.6); }
  for (let i = 0; i < 6; i++) spike(-0.28 + i * 0.12 + (r() - 0.5) * 0.04, 0.6, -0.15 + r() * 0.2, 0.6 + r() * 0.25, 0.16, -0.5 - r() * 0.3, (r() - 0.5) * 0.5);
  for (let i = 0; i < 5; i++) { const x = -0.44 + i * 0.22; spike(x, 0.42, 0.56, 0.42 + (i % 2) * 0.12, 0.13, Math.PI - 0.35, x * 0.5); } }

// ---------- SHADOW CAGE: what the monster traps someone in (3 own styles, 2026-12-17) ----------
// shadowCage({ style: 'thorns' | 'hand' | 'runes', color, radius, height }) → Group with userData.update(t)
const limb = (pts, r0, r1, mat, par, joints = true) => { for (let i = 0; i < pts.length - 1; i++) { const a = pts[i], b = pts[i + 1], d = b.clone().sub(a), L = d.length();
    const ra = r0 + (r1 - r0) * i / (pts.length - 1), rb = r0 + (r1 - r0) * (i + 1) / (pts.length - 1);
    const s = new THREE.Mesh(new THREE.CylinderGeometry(rb, ra, L * 1.02, 8), mat); s.position.copy(a).addScaledVector(d, 0.5); s.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()); s.castShadow = true; par.add(s);
    if (joints && i > 0) { const j = new THREE.Mesh(new THREE.SphereGeometry(ra * 1.08, 10, 8), mat); j.position.copy(a); par.add(j); } } };
function runeTex(seed = 4, w = 1024, h = 64) { const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d'); x.fillStyle = '#000'; x.fillRect(0, 0, w, h); const r = rng(seed);
  x.strokeStyle = '#fff'; x.lineWidth = 4; x.lineCap = 'round'; x.shadowColor = '#fff'; x.shadowBlur = 8;
  for (let i = 0; i < 28; i++) { const cx = i * (w / 28) + 18; x.beginPath(); for (let k = 0; k < 4; k++) { const px = cx + (r() - 0.5) * 22, py = 10 + r() * 44; k ? x.lineTo(px, py) : x.moveTo(px, py); } x.stroke(); }
  x.fillStyle = '#fff'; x.fillRect(0, 2, w, 3); x.fillRect(0, h - 5, w, 3); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = THREE.RepeatWrapping; return t; }
export function shadowCage(o = {}) { const g = new THREE.Group(); g.name = 'shadowCage'; const st = o.style ?? 'thorns', R = o.radius ?? 1.0, H = o.height ?? 2.8, col = C(o.color ?? 0x8a3aff), r = rng(o.seed ?? 9);
  const dark = new THREE.MeshStandardMaterial({ color: 0x0a0812, roughness: 0.45, metalness: 0.2, emissive: col, emissiveMap: crackTex(o.seed ?? 9, 3), emissiveIntensity: 1.1 });
  const glow = new THREE.MeshBasicMaterial({ color: col.clone().lerp(C(0xffffff), 0.35), fog: false });
  const live = [];
  // ground: glowing seal circle under every style
  const seal = new THREE.Mesh(new THREE.RingGeometry(R * 1.05, R * 1.5, 64), new THREE.MeshBasicMaterial({ map: runeTex(o.seed ?? 4), color: col, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide }));
  seal.rotation.x = -Math.PI / 2; seal.position.y = 0.02; g.add(seal); live.push(t => { seal.rotation.z = t * 0.25; seal.material.opacity = 0.7 + 0.3 * Math.sin(t * 2.2); });
  if (st === 'thorns') {   // twisting black thorn vines growing up and knotting together above the head
    const N = o.bars ?? 9;
    for (let i = 0; i < N; i++) { const a0 = i / N * Math.PI * 2, pts = []; for (let k = 0; k <= 10; k++) { const u = k / 10, a = a0 + u * 0.9, rad = R * (1 + 0.25 * Math.sin(u * Math.PI)) * (1 - Math.pow(u, 3) * 0.92);
        pts.push(new THREE.Vector3(Math.cos(a) * rad, u * H, Math.sin(a) * rad)); }
      limb(pts, 0.085, 0.03, dark, g, false);
      for (let k = 1; k < 9; k++) { if (r() < 0.35) continue; const p = pts[k], out = new THREE.Vector3(p.x, 0, p.z).normalize(); const th = new THREE.Mesh(new THREE.ConeGeometry(0.03, 0.18, 5), dark);
        th.position.copy(p).addScaledVector(out, 0.06); th.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), out.clone().add(new THREE.Vector3(0, 0.6 - r(), 0)).normalize()); g.add(th); } }
    const knot = new THREE.Mesh(new THREE.IcosahedronGeometry(0.16, 0), dark); knot.position.y = H; g.add(knot);
    const gem = new THREE.Mesh(new THREE.OctahedronGeometry(0.11), glow); gem.position.y = H + 0.28; g.add(gem); live.push(t => { gem.rotation.y = t * 1.4; gem.position.y = H + 0.28 + 0.05 * Math.sin(t * 2); });
  }
  if (st === 'hand') {   // a giant shadow hand rising out of the ground, fingers closing around her like bars
    const wrist = new THREE.Mesh(new THREE.CylinderGeometry(R * 1.05, R * 1.25, 0.35, 16), dark); wrist.position.y = 0.12; g.add(wrist);
    const F = [[0, 1.0], [0.95, 1.08], [1.9, 1.04], [2.85, 0.92], [4.4, 0.8]];   // [angle, length factor], the last = thumb
    const fingers = F.map(([a0, lf], i) => { const f = new THREE.Group(); f.rotation.y = -a0; g.add(f); const pts = []; const L = H * 1.05 * lf;
      for (let k = 0; k <= 6; k++) { const u = k / 6, bend = Math.pow(u, 2.2) * (i === 4 ? 0.95 : 1.05); pts.push(new THREE.Vector3(R * (1.05 - bend * 0.95), 0.2 + Math.sin(u * 1.35) * L * 0.78, 0)); }
      limb(pts, i === 4 ? 0.15 : 0.13, 0.055, dark, f);
      const claw = new THREE.Mesh(new THREE.ConeGeometry(0.06, 0.32, 6), glow); const p = pts[6], q = pts[5]; claw.position.copy(p).addScaledVector(p.clone().sub(q).normalize(), 0.12);
      claw.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), p.clone().sub(q).normalize()); f.add(claw); return f; });
    live.push(t => fingers.forEach((f, i) => { f.rotation.z = 0.03 * Math.sin(t * 1.6 + i); }));
  }
  if (st === 'runes') {   // a floating glass-like orb of shadow light, held by rotating rune rings and chains to the ground
    const U = { uC: { value: col }, uT: { value: 0 } };
    const orb = new THREE.Mesh(new THREE.SphereGeometry(R * 1.05, 48, 32), new THREE.ShaderMaterial({ uniforms: U, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
      vertexShader: 'varying vec3 vN; varying vec3 vV; varying vec3 vP; void main(){ vec4 w = modelViewMatrix * vec4(position,1.0); vN = normalize(normalMatrix * normal); vV = normalize(-w.xyz); vP = position; gl_Position = projectionMatrix * w; }',
      fragmentShader: 'uniform vec3 uC; uniform float uT; varying vec3 vN; varying vec3 vV; varying vec3 vP; void main(){ float f = pow(1.0 - abs(dot(vN, vV)), 2.5); float hex = step(0.92, fract(vP.y * 6.0 + uT * 0.3)) * 0.25; gl_FragColor = vec4(uC * (f * 1.6 + hex + 0.04), 1.0); }' }));
    orb.position.y = R * 1.2; g.add(orb);
    const rt = runeTex(o.seed ?? 5); const rings = [0, 1, 2].map(i => { const m = new THREE.Mesh(new THREE.CylinderGeometry(R * (1.2 + i * 0.08), R * (1.2 + i * 0.08), 0.14, 64, 1, true),
        new THREE.MeshBasicMaterial({ map: rt, color: col.clone().lerp(C(0xffffff), 0.3), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, fog: false }));
      m.position.y = R * 1.2; m.rotation.set(i * 0.9 + 0.3, 0, i * 0.7); g.add(m); return m; });
    const linkG = new THREE.TorusGeometry(0.07, 0.022, 6, 12);
    for (let c = 0; c < 4; c++) { const a = c / 4 * Math.PI * 2 + 0.4, A = new THREE.Vector3(Math.cos(a) * R * 1.9, 0.02, Math.sin(a) * R * 1.9), B = new THREE.Vector3(Math.cos(a) * R * 0.8, R * 0.75, Math.sin(a) * R * 0.8);
      const n = 14; for (let k = 0; k < n; k++) { const l = new THREE.Mesh(linkG, dark); l.position.lerpVectors(A, B, k / (n - 1)); l.lookAt(B); l.rotateZ(k % 2 ? Math.PI / 2 : 0); g.add(l); } }
    live.push(t => { U.uT.value = t; rings.forEach((m, i) => m.rotation.y = t * (0.4 + i * 0.25) * (i % 2 ? -1 : 1)); orb.scale.setScalar(1 + 0.015 * Math.sin(t * 2.5)); });
  }
  const light = new THREE.PointLight(col, o.light ?? 7, 6, 1.5); light.position.y = H * 0.55; g.add(light);
  live.push(t => { dark.emissiveIntensity = 0.9 + 0.35 * Math.sin(t * 2.1); light.intensity = (o.light ?? 7) * (0.85 + 0.15 * Math.sin(t * 2.1)); });
  g.userData.update = t => live.forEach(f => f(t)); return g; }

// ---------- RED KNIGHT: a dungeon boss in blood-red plate with a greatsword (own design, 2026-12-17) ----------
// redKnight({ scale, seed }) → block avatar with helmet (glowing T-visor, horns, crest), pauldrons, chest plate, gauntlets, greaves, torn cape and a greatsword in the right hand.
// userData: sword (Group on the right hand, blade along -y = continues the arm), blade, visor material, setShadow(k) = turns red → shadow black/purple (k 0..1), update(t)
export function redKnight(o = {}) {
  const av = makeBlockAvatar({ seed: o.seed ?? 77, skin: 0x2a1a1a, shirt: 'tee', color: 0x3a0a0e, sleeve: 0x3a0a0e, pants: 0x2a080a, shoes: 0x1a0a0a, hair: { style: 'slick', color: 0x1a0a0a }, scale: o.scale ?? 0.42 });
  const P = av.userData.P, r = rng(o.seed ?? 77);
  const red = new THREE.MeshStandardMaterial({ color: 0x8a0e14, metalness: 0.75, roughness: 0.3, emissive: 0xff2a1a, emissiveMap: crackTex(41, 3), emissiveIntensity: 0.9 });
  const dred = new THREE.MeshStandardMaterial({ color: 0x3a060a, metalness: 0.7, roughness: 0.4 });
  const gold = new THREE.MeshStandardMaterial({ color: 0xc8922a, metalness: 0.9, roughness: 0.28 });
  const visor = new THREE.MeshBasicMaterial({ color: 0xff3a2a, fog: false });
  const add = (par, geo, m, x, y, z, rx = 0, ry = 0, rz = 0) => { const mesh = new THREE.Mesh(geo, m); mesh.position.set(x, y, z); mesh.rotation.set(rx, ry, rz); mesh.castShadow = true; par.add(mesh); return mesh; };
  // helmet (covers the whole block head)
  P.head.traverse(m => { if (m.isMesh) m.visible = false; });
  add(P.head, rbox(1.4, 1.42, 1.38, 0.22), red, 0, 0.0, 0);
  add(P.head, rbox(1.46, 0.16, 1.44, 0.05), gold, 0, 0.18, 0);                       // brow band
  add(P.head, new THREE.BoxGeometry(1.0, 0.11, 0.05), visor, 0, 0.05, 0.7);           // T-visor: eye slit
  add(P.head, new THREE.BoxGeometry(0.12, 0.62, 0.05), visor, 0, -0.26, 0.7);         //          nose/mouth slit
  add(P.head, rbox(0.18, 1.1, 0.16, 0.05), gold, 0, 0.1, 0.66);                       // nose guard ridge (behind the slit edge)
  for (const s of [-1, 1]) { const horn = new THREE.Group(); horn.position.set(s * 0.66, 0.35, 0); horn.rotation.z = -s * 0.9; P.head.add(horn); let par = horn;
    for (let i = 0; i < 4; i++) { const seg = add(par, new THREE.CylinderGeometry(0.13 - i * 0.03, 0.16 - i * 0.03, 0.42, 8), i ? dred : gold, 0, 0.21, 0); const nx = new THREE.Group(); nx.position.y = 0.4; nx.rotation.z = s * 0.38; par.add(nx); par = nx; }
    add(par, new THREE.ConeGeometry(0.05, 0.3, 8), gold, 0, 0.12, 0); }
  for (let i = 0; i < 7; i++) add(P.head, new THREE.BoxGeometry(0.08, 0.5 + r() * 0.2, 0.22), dred, 0, 0.9, 0.45 - i * 0.17, -0.3 - i * 0.12);   // crest
  // torso
  add(P.body, rbox(2.2, 1.3, 1.18, 0.14), red, 0, 1.4, 0);
  add(P.body, new THREE.CylinderGeometry(0.34, 0.34, 0.05, 6), gold, 0, 1.45, 0.6, Math.PI / 2);   // chest emblem
  for (let i = 0; i < 3; i++) add(P.body, rbox(1.9 - i * 0.1, 0.24, 1.12, 0.05), i === 1 ? gold : dred, 0, 0.62 - i * 0.24, 0);
  add(P.body, rbox(1.4, 0.36, 1.16, 0.1), red, 0, 2.15, -0.02);                        // gorget
  for (let i = 0; i < 5; i++) add(P.body, rbox(0.42, 0.8, 0.12, 0.04), i % 2 ? dred : red, -0.84 + i * 0.42, -0.3, 0.52, 0.12);   // tassets
  // pauldrons + gauntlets
  for (const [arm, s] of [[P.armL, -1], [P.armR, 1]]) {
    add(arm, rbox(1.25, 0.55, 1.3, 0.2), red, s * 0.12, 0.12, 0, 0, 0, s * 0.25); add(arm, rbox(1.3, 0.12, 1.36, 0.04), gold, s * 0.12, -0.12, 0, 0, 0, s * 0.25);
    for (let k = 0; k < 3; k++) add(arm, new THREE.ConeGeometry(0.09, 0.4, 6), dred, s * (0.2 + k * 0.05), 0.52, -0.3 + k * 0.3, 0, 0, -s * 0.4);
    add(arm, rbox(1.08, 0.7, 1.08, 0.08), red, 0, -1.45, 0); add(arm, rbox(1.12, 0.1, 1.12, 0.03), gold, 0, -1.1, 0);
    add(arm, rbox(0.9, 0.36, 0.9, 0.1), dred, 0, -1.95, 0); }
  // greaves
  for (const leg of [P.legL, P.legR]) { add(leg, rbox(1.06, 0.9, 1.1, 0.1), red, 0, -1.1, 0.02); add(leg, rbox(0.7, 0.5, 0.3, 0.1), gold, 0, -0.55, 0.52); }
  // cape
  const cape = new THREE.Mesh(new THREE.PlaneGeometry(2.1, 3.6, 6, 10), new THREE.MeshStandardMaterial({ color: 0x5a060c, roughness: 0.85, side: THREE.DoubleSide, alphaMap: capeTex(9), transparent: true, alphaTest: 0.5 }));
  cape.position.set(0, 0.5, -0.62); P.body.add(cape); const cp = cape.geometry.attributes.position, base = cp.array.slice();
  // greatsword in the right hand (blade continues the arm along -y)
  const sword = new THREE.Group(); sword.position.set(0, -2.0, 0); P.armR.add(sword);
  add(sword, new THREE.CylinderGeometry(0.09, 0.09, 0.7, 8), dred, 0, 0.1, 0);                  // grip
  add(sword, new THREE.SphereGeometry(0.15, 10, 8), gold, 0, 0.5, 0);                          // pommel
  add(sword, rbox(1.4, 0.16, 0.24, 0.05), gold, 0, -0.28, 0);                                   // crossguard
  const bladeM = new THREE.MeshStandardMaterial({ color: 0x5a5a62, metalness: 0.95, roughness: 0.18, emissive: 0xff2a1a, emissiveMap: crackTex(55, 2), emissiveIntensity: 0.6 });
  const blade = add(sword, new THREE.BoxGeometry(0.34, 4.2, 0.07), bladeM, 0, -2.45, 0);
  add(sword, new THREE.ConeGeometry(0.17, 0.5, 4), bladeM, 0, -4.8, 0, Math.PI, Math.PI / 4).scale.z = 0.25;
  add(sword, new THREE.BoxGeometry(0.06, 3.9, 0.08), new THREE.MeshBasicMaterial({ color: 0xff4a2a, fog: false }), 0, -2.4, 0);   // glowing fuller line
  const RED = [red, dred], from = RED.map(m => m.color.clone()), toC = C(o.shadowColor ?? 0x3a1470), glowTo = C(0xb06aff);   /* v2: turns PURPLE (user) */
  av.userData.sword = sword; av.userData.blade = blade; av.userData.visor = visor;
  av.userData.setShadow = k => { red.emissiveIntensity = 0.9 + k * 1.4; RED.forEach((m, i) => m.color.copy(from[i]).lerp(i ? toC.clone().multiplyScalar(0.5) : toC, k)); red.emissive.set(0xff2a1a).lerp(glowTo, k); visor.color.set(0xff3a2a).lerp(C(0xc89aff), k); gold.color.set(0xc8922a).lerp(C(0x2a2236), k); };
  av.userData.update = t => { for (let i = 0; i < cp.count; i++) { const y = base[i * 3 + 1], d = (1.8 - y) / 3.6; cp.array[i * 3 + 2] = base[i * 3 + 2] - d * d * 0.5 + Math.sin(t * 2.4 + base[i * 3] * 1.7 + y) * 0.08 * d; } cp.needsUpdate = true; };
  return av; }

// ---------- SHADOW ABSORB: a defeated enemy becomes the hero's shadow (3 own styles, 2026-12-18) ----------
// const fx = shadowAbsorb(scene, renderer, target, { style: 'hands' | 'dissolve' | 'seal', owner: Vector3 (hero's feet) }); every frame: fx.update(t, t0)
//   (t0 = start time; the target's own position/pose is set by the caller before update; fx moves target.position.y while sinking)
export function shadowAbsorb(scene, renderer, target, o = {}) {
  const st = o.style ?? 'dissolve', col = C(o.color ?? 0x9a4aff), g = new THREE.Group(); g.name = 'shadowAbsorb'; scene.add(g); renderer.localClippingEnabled = true;
  const r = rng(o.seed ?? 21), ez = u => { u = Math.min(1, Math.max(0, u)); return u * u * (3 - 2 * u); }, live = [];
  const soft = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'); const gr = x.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.4, 'rgba(255,255,255,.45)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = gr; x.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();
  const poolTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d'); const gr = x.createRadialGradient(128, 128, 0, 128, 128, 128);
    gr.addColorStop(0, 'rgba(0,0,0,1)'); gr.addColorStop(0.65, 'rgba(4,0,10,0.95)'); gr.addColorStop(0.85, 'rgba(40,10,80,0.5)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = gr; x.fillRect(0, 0, 256, 256); return new THREE.CanvasTexture(c); })();
  const mkPool = () => { const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: poolTex, transparent: true, depthWrite: false, fog: false, polygonOffset: true, polygonOffsetFactor: -6 })); m.rotation.x = -Math.PI / 2; m.renderOrder = 2; g.add(m); return m; };
  const ownerPool = mkPool(); const owner = o.owner ?? new THREE.Vector3();
  const shadowMat = () => { const m = new THREE.MeshStandardMaterial({ color: 0x040208, roughness: 0.7, emissive: col, emissiveIntensity: 1.0 });
    m.onBeforeCompile = sh => { sh.fragmentShader = sh.fragmentShader.replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n float rimK = pow(1.0 - abs(dot(normalize(vNormal), normalize(vViewPosition))), 2.0); totalEmissiveRadiance *= 0.05 + rimK * 2.2;'); }; return m; };
  const T0 = new THREE.Vector3(); let baseY = 0;
  const knightMats = []; target.traverse(m => { if (m.material) [].concat(m.material).forEach(x => { if (!knightMats.includes(x)) knightMats.push(x); }); });
  const cut = new THREE.Plane(new THREE.Vector3(0, -1, 0), 100);
  if (st === 'dissolve') knightMats.forEach(m => { m.clippingPlanes = [cut]; m.clipping = true; });
  // --- A: shadow hands rise from the ground, grab him and pull him down ---
  const arms = [];
  if (st === 'hands') { const M = shadowMat();
    for (let i = 0; i < 7; i++) { const a = i / 7 * Math.PI * 2 + r() * 0.3, R0 = 0.9 + r() * 0.35, H = 1.6 + r() * 0.8, segs = [];
      for (let k = 0; k < 8; k++) { const s = new THREE.Mesh(new THREE.CylinderGeometry(0.09 * (1 - k / 9) + 0.025, 0.1 * (1 - k / 9) + 0.03, 1, 8), M); s.visible = false; g.add(s); segs.push(s); }
      const claws = [0, 1, 2].map(() => { const c = new THREE.Mesh(new THREE.ConeGeometry(0.03, 0.22, 5), M); g.add(c); return c; });
      arms.push({ a, R0, H, segs, claws, ph: r() * 6, d0: r() * 0.35 }); } }
  // --- B: dissolve top-down into a river of shadow particles that flows into his shadow ---
  const parts = [], edge = new THREE.Mesh(new THREE.TorusGeometry(0.55, 0.012, 6, 40), new THREE.MeshBasicMaterial({ color: col.clone().lerp(C(0xffffff), 0.15), transparent: true, opacity: 0.85, blending: THREE.AdditiveBlending, fog: false })); edge.rotation.x = Math.PI / 2; g.add(edge); edge.visible = false;
  if (st === 'dissolve') for (let i = 0; i < 340; i++) { const dark = i % 3 === 0, m = new THREE.Sprite(new THREE.SpriteMaterial({ map: soft, color: dark ? 0x050208 : (i % 3 === 1 ? col : C(0xe0c0ff)), blending: dark ? THREE.NormalBlending : THREE.AdditiveBlending, depthWrite: false, transparent: true, fog: false }));
    m.visible = false; g.add(m); parts.push({ m, s: r(), ox: (r() - 0.5) * 0.9, oz: (r() - 0.5) * 0.6, sw: (r() - 0.5) * 2, sz: dark ? 0.28 + r() * 0.2 : 0.11 + r() * 0.12, sp: 1.2 + r() * 0.7 }); }
  // --- C: a rune seal opens under him, shadow flames rise, he sinks through it, the seal snaps shut ---
  let seal, flames = [];
  if (st === 'seal') { seal = new THREE.Mesh(new THREE.RingGeometry(0.85, 1.15, 96), new THREE.MeshBasicMaterial({ map: runeTex(9), color: col, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, fog: false })); seal.rotation.x = -Math.PI / 2; g.add(seal);
    for (let i = 0; i < 70; i++) { const m = new THREE.Sprite(new THREE.SpriteMaterial({ map: soft, color: i % 4 ? col : C(0xf0d8ff), blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, fog: false })); g.add(m); flames.push({ m, a: r() * 6.28, R: 0.4 + r() * 0.9, sp: 0.7 + r() * 0.8, o: r() }); } }
  const targetPool = mkPool();
  const fx = { group: g, update(t, t0) { const u = t - t0; g.visible = u >= 0; if (u < 0) { cut.constant = 100; return; }
      if (u < 0.02 || !fx._base) { fx._base = true; } T0.copy(target.position); baseY = T0.y;
      ownerPool.position.set(owner.x, 0.035, owner.z); const pulse = st === 'dissolve' ? ez((u - 1.0) / 0.6) * (1 - ez((u - 3.4) / 0.6)) : 0; ownerPool.scale.setScalar(0.9 + 0.5 * pulse); ownerPool.material.opacity = 0.5 + 0.5 * pulse;
      if (st === 'hands') { const grow = ez(u / 0.9), pull = ez((u - 1.2) / 1.4);
        target.position.y = baseY - pull * 2.6; targetPool.position.set(T0.x, 0.036, T0.z); targetPool.scale.setScalar(0.5 + 2.4 * ez(u / 0.5) * (1 - ez((u - 2.8) / 0.6)));
        arms.forEach(A => { const gr = ez((u - A.d0) / 0.8) * (1 - ez((u - 2.4 - A.d0 * 0.5) / 0.7)), pts = [];
          for (let k = 0; k <= 8; k++) { const q = k / 8, rad = A.R0 * (1 - q * 0.75), h = Math.sin(q * Math.PI * 0.62) * A.H * gr * (1 - pull * 0.85), w = Math.sin(t * 3 + A.ph + q * 4) * 0.08 * q;
            pts.push(new THREE.Vector3(T0.x + Math.cos(A.a + w) * rad, h, T0.z + Math.sin(A.a + w) * rad)); }
          A.segs.forEach((s, k) => { const a = pts[k], b = pts[k + 1], d = b.clone().sub(a), L = d.length(); s.visible = gr > 0.02 && L > 0.001; if (!s.visible) return; s.position.copy(a).addScaledVector(d, 0.5); s.scale.set(1, L * 1.05, 1); s.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()); });
          const tip = pts[8], dir = pts[8].clone().sub(pts[7]).normalize(); A.claws.forEach((c, j) => { c.visible = gr > 0.3; c.position.copy(tip).add(new THREE.Vector3((j - 1) * 0.05, 0, 0)); c.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir.clone().add(new THREE.Vector3((j - 1) * 0.3, -0.2, 0)).normalize()); }); }); }
      if (st === 'dissolve') { const top = baseY + 2.5, bot = baseY - 0.1, h = top + (bot - top) * ez((u - 0.3) / 2.4); cut.constant = h; edge.visible = u > 0.3 && u < 2.7; edge.position.set(T0.x, h, T0.z); edge.scale.setScalar(0.9 + 0.2 * Math.sin(t * 20));
        targetPool.position.set(T0.x, 0.036, T0.z); targetPool.scale.setScalar(1.4 * (1 - ez((u - 2.6) / 0.6)));
        parts.forEach(p => { const ts = 0.3 + p.s * 2.4, d = u - ts; p.m.visible = d > 0 && d < p.sp; if (!p.m.visible) return; const k = d / p.sp, y0 = top + (bot - top) * p.s;
          const start = new THREE.Vector3(T0.x + p.ox * 0.6, y0, T0.z + p.oz * 0.6), mid = new THREE.Vector3((start.x + owner.x) / 2 + p.sw * 0.4, Math.max(0.15, y0 * 0.45) + 0.25, (start.z + owner.z) / 2);
          const e = ez(k), a1 = start.clone().lerp(mid, e), a2 = mid.clone().lerp(new THREE.Vector3(owner.x + p.ox * 0.3, 0.05, owner.z + p.oz * 0.3), e); p.m.position.copy(a1.lerp(a2, e));
          p.m.scale.setScalar(p.sz * (1 - 0.6 * k)); p.m.material.opacity = Math.sin(k * Math.PI) * 0.95; }); }
      if (st === 'seal') { const open = ez(u / 0.6) * (1 - ez((u - 2.6) / 0.35)), sink = ez((u - 0.8) / 1.6); seal.position.set(T0.x, 0.04, T0.z); seal.scale.setScalar(0.2 + 0.8 * open + (u > 2.6 ? 0 : 0.03 * Math.sin(t * 9))); seal.rotation.z = t * 1.4; seal.material.opacity = open;
        target.position.y = baseY - sink * 2.6; targetPool.position.set(T0.x, 0.036, T0.z); targetPool.scale.setScalar(2.2 * open);
        flames.forEach(f => { const ph = (t * f.sp + f.o) % 1; f.m.visible = open > 0.05; f.m.position.set(T0.x + Math.cos(f.a + t) * f.R * open, ph * 2.2 * open, T0.z + Math.sin(f.a + t) * f.R * open); f.m.scale.setScalar(0.24 * (1 - ph) + 0.05); f.m.material.opacity = (1 - ph) * open; }); }
    }, reset() { cut.constant = 100; g.visible = false; } };
  return fx; }

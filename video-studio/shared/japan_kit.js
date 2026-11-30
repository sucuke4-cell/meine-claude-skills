// japan_kit.js — a Japanese village / old-town kit for the user's three.js story videos (skill: object-craft).
// Everything in real metres; scale ×1.6 to match the block avatars (see hand-props). Deterministic (no Math.random).
// machiya(o)   two-storey wooden townhouse: dark timber, latticed (koshi) windows, tiled eaves, noren curtain, warm light
// torii(o)     shrine gate (red/vermilion), shimenawa rope option
// toro()       stone lantern with a warm glow
// chochin(o)   red/white paper lantern that sways (update(t))
// bridge(o)    arched wooden bridge with railings over a stream
// bamboo(o)    a bamboo grove clump
// yatai(o)     night noodle stall: cart, roof, noren, steam, lantern, stools
// shopShelves(o) antique-shop shelves full of old objects (pots, boxes, scrolls)
// stairs(o)    stone shrine stairs
import * as THREE from 'three';
import { mat, canvasTex, rng } from './world_kit.js';
const add = (p, m, x, y, z) => { m.position.set(x, y, z); m.castShadow = true; m.receiveShadow = true; p.add(m); return m; };
const box = (w, h, d, m) => new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m);
const DARKWOOD = 0x3a2618, WOOD = 0x6a4428, PLASTER = 0xe8dcc4, TILE = 0x3a3e46, VERMILION = 0xd2381e;
const tileTex = canvasTex(128, 128, (c, w, h) => { c.fillStyle = '#3a3e46'; c.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 16) { c.fillStyle = 'rgba(255,255,255,.08)'; c.fillRect(0, y, w, 3); for (let x = (y / 16 % 2) * 8; x < w; x += 16) { c.fillStyle = 'rgba(0,0,0,.25)'; c.fillRect(x, y, 2, 16); } } });
tileTex.wrapS = tileTex.wrapT = THREE.RepeatWrapping;
const glowMat = (col, k = 1) => new THREE.MeshStandardMaterial({ color: col, emissive: col, emissiveIntensity: k, roughness: 0.6 });

export function machiya(o = {}) {
  const w = o.w ?? 6, d = o.d ?? 6, h1 = 2.8, h2 = 2.2, g = new THREE.Group(), r = rng(o.seed ?? 1);
  const wood = mat(o.wood ?? DARKWOOD, { roughness: 0.8 }), plaster = mat(o.plaster ?? PLASTER, { roughness: 0.9 });
  add(g, box(w, h1, d, plaster), 0, h1 / 2, 0); add(g, box(w - 0.6, h2, d - 0.6, plaster), 0, h1 + h2 / 2 + 0.012, -0.2);   // +0.012: no shared face with the ground floor (z-fighting)
  // timber posts + beams on the front
  for (let i = 0; i <= 4; i++) add(g, box(0.16, h1 - 0.02, 0.16, wood), -w / 2 + 0.09 + i * (w - 0.18) / 4, h1 / 2 - 0.01, d / 2 + 0.03);
  add(g, box(w + 0.1, 0.18, 0.2, wood), 0, h1 - 0.1, d / 2 + 0.04);
  // koshi lattice windows lit from inside
  const lit = o.lit ?? 0.8, lm = glowMat(0xffc878, lit * 0.9);
  for (const x of [-w / 4 - w / 8, w / 4 + w / 8]) { add(g, box(w / 4 - 0.3, 1.3, 0.04, lm), x, 1.6, d / 2 + 0.03); for (let k = 0; k < 7; k++) add(g, box(0.05, 1.3, 0.06, wood), x - (w / 4 - 0.3) / 2 + k * (w / 4 - 0.3) / 6, 1.6, d / 2 + 0.07); }
  // door + noren curtain (two flaps)
  add(g, box(1.4, 2.2, 0.05, glowMat(0x4a2a18, 0.15)), 0, 1.1, d / 2 + 0.03);
  const nm = mat(o.noren ?? 0x1e3a6a, { roughness: 0.9, side: THREE.DoubleSide }); for (const s of [-1, 1]) { const n = new THREE.Mesh(new THREE.PlaneGeometry(0.66, 0.8), nm); add(g, n, s * 0.35, 1.9, d / 2 + 0.12); }
  // upper floor window strip
  add(g, box(w - 1.4, 0.7, 0.04, glowMat(0xffd090, lit * 0.6)), 0, h1 + 1.1, d / 2 - 0.47);
  for (let k = 0; k < 9; k++) add(g, box(0.05, 0.7, 0.05, wood), -(w - 1.4) / 2 + k * (w - 1.4) / 8, h1 + 1.1, d / 2 - 0.44);
  // tiled eaves: lower skirt roof + main gable roof
  const tm = new THREE.MeshStandardMaterial({ map: tileTex, color: TILE, roughness: 0.7 }); tileTex.repeat.set(w / 2, 1);
  const eave = box(w + 0.8, 0.12, 1.2, tm); eave.rotation.x = 0.35; add(g, eave, 0, h1 + 0.05, d / 2 + 0.35);
  for (const s of [-1, 1]) { const rf = box(w + 0.8, 0.14, (d - 0.6) / 2 / Math.cos(0.5) + 0.6, tm); rf.rotation.x = s * 0.5; add(g, rf, 0, h1 + h2 + 0.62, -0.2 + s * ((d - 0.6) / 4 + 0.05)); }
  add(g, box(w + 0.9, 0.22, 0.3, mat(0x2a2e36)), 0, h1 + h2 + 1.22, -0.2);
  if (o.lantern !== false) { const c = chochin({ color: o.lanternColor ?? 0xe23a2a, seed: o.seed }); c.position.set(w / 2 - 0.5, h1 - 0.3, d / 2 + 0.6); g.add(c); g.userData.lantern = c; }
  return g;
}
export function torii(o = {}) {
  const w = o.w ?? 5, h = o.h ?? 5, g = new THREE.Group(), m = mat(o.color ?? VERMILION, { roughness: 0.6 }), blk = mat(0x1a1a1a);
  for (const s of [-1, 1]) { add(g, new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.26, h, 16), m), s * w / 2, h / 2, 0); add(g, new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.3, 0.4, 16), blk), s * w / 2, 0.2, 0); }
  add(g, box(w + 0.6, 0.3, 0.4, m), 0, h - 0.9, 0);
  const kasagi = box(w + 1.6, 0.35, 0.55, blk); add(g, kasagi, 0, h + 0.05, 0); const shimaki = box(w + 1.4, 0.25, 0.5, m); add(g, shimaki, 0, h - 0.25, 0);
  for (const s of [-1, 1]) { const tip = box(0.6, 0.3, 0.55, blk); tip.rotation.z = s * -0.25; add(g, tip, s * (w / 2 + 1.0), h + 0.15, 0); }
  if (o.rope) { const rp = new THREE.Mesh(new THREE.TorusGeometry(w / 2, 0.09, 8, 40, Math.PI), mat(0xd8c890)); rp.rotation.z = Math.PI; add(g, rp, 0, h - 1.2, 0.05); }
  return g;
}
export function toro(o = {}) {
  const g = new THREE.Group(), st = mat(o.color ?? 0x8a8a82, { roughness: 1 });
  add(g, box(0.8, 0.25, 0.8, st), 0, 0.12, 0); add(g, new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.2, 1.0, 10), st), 0, 0.75, 0);
  add(g, box(0.7, 0.18, 0.7, st), 0, 1.33, 0); const fire = add(g, box(0.5, 0.45, 0.5, glowMat(0xffb060, o.glow ?? 1.4)), 0, 1.65, 0);
  for (const [x, z] of [[-0.22, -0.22], [0.22, -0.22], [-0.22, 0.22], [0.22, 0.22]]) add(g, box(0.09, 0.46, 0.09, st), x, 1.65, z);
  const roof = new THREE.Mesh(new THREE.ConeGeometry(0.62, 0.45, 4), st); roof.rotation.y = Math.PI / 4; add(g, roof, 0, 2.1, 0); add(g, new THREE.Mesh(new THREE.SphereGeometry(0.1, 8, 6), st), 0, 2.38, 0);
  const l = new THREE.PointLight(0xffb060, o.light ?? 6, 9, 1.6); l.position.set(0, 1.65, 0); g.add(l); g.userData.light = l; return g;
}
export function chochin(o = {}) {
  const g = new THREE.Group(), body = new THREE.Group(); g.add(body); const col = o.color ?? 0xe23a2a;
  const lt = canvasTex(128, 128, (c, w, h) => { c.fillStyle = '#' + new THREE.Color(col).getHexString(); c.fillRect(0, 0, w, h); c.strokeStyle = 'rgba(0,0,0,.25)'; for (let y = 6; y < h; y += 12) { c.beginPath(); c.moveTo(0, y); c.lineTo(w, y); c.stroke(); } if (o.text) { c.fillStyle = '#111'; c.font = 'bold 44px serif'; c.textAlign = 'center'; c.fillText(o.text, w / 2, 80); } });
  const pm = new THREE.MeshStandardMaterial({ map: lt, emissive: 0xffffff, emissiveMap: lt, emissiveIntensity: o.glow ?? 0.9, roughness: 0.8 });
  const p = new THREE.Mesh(new THREE.SphereGeometry(0.3, 18, 14), pm); p.scale.y = 1.35; body.add(p);
  for (const y of [0.4, -0.4]) { const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.17, 0.17, 0.08, 14), mat(0x1a1a1a)); cap.position.y = y; body.add(cap); }
  const cord = new THREE.Mesh(new THREE.CylinderGeometry(0.01, 0.01, 0.4, 4), mat(0x1a1a1a)); cord.position.y = 0.62; g.add(cord);
  const l = new THREE.PointLight(0xff7a40, o.light ?? 3, 6, 1.8); body.add(l); const seed = o.seed ?? 1;
  g.userData.update = t => { body.rotation.z = Math.sin(t * 1.3 + seed) * 0.08; body.rotation.x = Math.sin(t * 0.9 + seed * 2) * 0.05; };
  g.userData.body = body; g.userData.light = l; return g;
}
export function bridge(o = {}) {
  const L = o.length ?? 8, w = o.width ?? 2.2, rise = o.rise ?? 1.0, g = new THREE.Group(), m = mat(o.color ?? VERMILION, { roughness: 0.7 }), deck = mat(WOOD, { roughness: 0.9 });
  const N = 16; for (let i = 0; i < N; i++) { const u0 = i / N, u1 = (i + 1) / N, x0 = (u0 - 0.5) * L, x1 = (u1 - 0.5) * L, y0 = Math.sin(u0 * Math.PI) * rise, y1 = Math.sin(u1 * Math.PI) * rise;
    const len = Math.hypot(x1 - x0, y1 - y0), pl = box(len + 0.02, 0.12, w, deck); pl.rotation.z = Math.atan2(y1 - y0, x1 - x0); add(g, pl, (x0 + x1) / 2, (y0 + y1) / 2, 0);
    for (const s of [-1, 1]) { const rail = box(len + 0.02, 0.08, 0.08, m); rail.rotation.z = pl.rotation.z; add(g, rail, (x0 + x1) / 2, (y0 + y1) / 2 + 0.9, s * w / 2); if (i % 2 === 0) add(g, box(0.1, 0.9, 0.1, m), x0, y0 + 0.45, s * w / 2); } }
  g.userData.deckY = u => Math.sin(u * Math.PI) * rise + 0.06; return g;
}
export function bamboo(o = {}) {
  const g = new THREE.Group(), r = rng(o.seed ?? 3), n = o.count ?? 9, m = mat(0x5a8a3a, { roughness: 0.6 }), lm = mat(0x6aa04a, { roughness: 0.8, side: THREE.DoubleSide });
  for (let i = 0; i < n; i++) { const h = 7 + r() * 5, x = (r() - 0.5) * 2.4, z = (r() - 0.5) * 2.4; const st = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.09, h, 7), m); st.rotation.z = (r() - 0.5) * 0.12; add(g, st, x, h / 2, z);
    for (let k = 1; k < 6; k++) add(g, new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.1, 0.05, 7), mat(0x4a7a2a)), x + st.rotation.z * -k, k * h / 6, z);
    for (let k = 0; k < 4; k++) { const lf = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 0.18), lm); lf.rotation.set(r() * 3, r() * 3, r() * 3); add(g, lf, x + (r() - 0.5) * 0.8, h * (0.6 + r() * 0.4), z + (r() - 0.5) * 0.8); } }
  g.userData.update = t => g.children.forEach((c, i) => { if (c.geometry.type === 'PlaneGeometry') c.rotation.z += Math.sin(t * 1.5 + i) * 0.002; }); return g;
}
export function yatai(o = {}) {
  const g = new THREE.Group(), wood = mat(WOOD, { roughness: 0.8 }), dark = mat(DARKWOOD);
  add(g, box(2.4, 1.0, 1.1, wood), 0, 0.75, 0); add(g, box(2.6, 0.08, 1.4, dark), 0, 1.29, 0.1);
  for (const x of [-1.15, 1.15]) for (const z of [-0.5, 0.5]) add(g, box(0.08, 2.3, 0.08, dark), x, 1.15 + (z > 0 ? 0 : 0.4), z);
  const roof = box(2.9, 0.1, 1.6, mat(0x3a2a20)); roof.rotation.x = 0.2; add(g, roof, 0, 2.55, 0);
  const nm = mat(o.noren ?? 0xd8d0b8, { side: THREE.DoubleSide, roughness: 0.9 }); for (let i = 0; i < 4; i++) add(g, new THREE.Mesh(new THREE.PlaneGeometry(0.62, 0.55), nm), -0.95 + i * 0.63, 2.15, 0.62);
  for (const x of [-0.7, 0, 0.7]) { const s = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.22, 0.6, 12), wood); add(g, s, x, 0.3, 1.1); }
  const pot = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.28, 0.35, 16), mat(0x8a8a90, { metalness: 0.6, roughness: 0.3 })); add(g, pot, 0.6, 1.5, -0.1);
  const c = chochin({ color: 0xe23a2a, text: o.sign ?? 'ラ', seed: 7 }); c.position.set(-1.25, 1.9, 0.75); g.add(c); g.userData.lantern = c; g.userData.pot = pot;
  return g;
}
export function shopShelves(o = {}) {
  const g = new THREE.Group(), r = rng(o.seed ?? 5), wood = mat(DARKWOOD, { roughness: 0.8 }), w = o.w ?? 4, h = o.h ?? 2.6, levels = 4;
  add(g, box(w, h, 0.08, wood), 0, h / 2, -0.4); for (let i = 0; i <= levels; i++) add(g, box(w, 0.06, 0.8, wood), 0, i * h / levels, 0); for (const x of [-w / 2, w / 2]) add(g, box(0.08, h, 0.8, wood), x, h / 2, 0);
  const cols = [0x8a5a3a, 0x3a5a6a, 0xa8a090, 0x6a3a2a, 0x2a2a2a, 0xc8b890];
  for (let i = 0; i < levels; i++) for (let k = 0; k < 6; k++) { const x = -w / 2 + 0.35 + k * (w - 0.7) / 5, y = i * h / levels + 0.03, t = r(); const m = mat(cols[Math.floor(r() * cols.length)], { roughness: 0.7 });
    if (t < 0.4) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.12 + r() * 0.08, 0.14, 0.3 + r() * 0.2, 12), m); add(g, p, x, y + 0.2, 0); } else if (t < 0.7) add(g, box(0.4, 0.2 + r() * 0.2, 0.3, m), x, y + 0.15, 0); else { const sc = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.5, 8), mat(0xe8dcc0)); sc.rotation.z = Math.PI / 2; add(g, sc, x, y + 0.08, 0); } }
  return g;
}
export function stairs(o = {}) {
  const n = o.steps ?? 14, w = o.w ?? 3, g = new THREE.Group(), st = mat(0x8a8a82, { roughness: 1 });
  for (let i = 0; i < n; i++) add(g, box(w, 0.22, 0.45, st), 0, i * 0.22 + 0.11, -i * 0.4); g.userData.topY = n * 0.22; g.userData.topZ = -(n - 1) * 0.4; return g;
}

// ---------------- YOKAI ----------------
// kappa(o): river imp ~2.7 units tall (fits block kids). update(t, s) with s = { bow 0..1, reachR 0..1, reachL, munch 0..1, limp 0..1, glow 0..1, dish 0..1 (water left) }
export function kappa(o = {}) {
  const g = new THREE.Group(), skin = mat(o.color ?? 0x5a9a4a, { roughness: 0.55 }), belly = mat(0xc8c878, { roughness: 0.7 }), dark = mat(0x2a4a2a, { roughness: 0.8 });
  const shellTex = canvasTex(256, 256, (c, w, h) => { c.fillStyle = '#6a4a2a'; c.fillRect(0, 0, w, h); c.strokeStyle = '#3a2614'; c.lineWidth = 6; for (let y = 0; y < 5; y++) for (let x = 0; x < 5; x++) { const cx = x * 56 + (y % 2) * 28, cy = y * 52; c.beginPath(); for (let k = 0; k < 6; k++) { const a = k / 6 * Math.PI * 2; c.lineTo(cx + Math.cos(a) * 26, cy + Math.sin(a) * 26); } c.closePath(); c.stroke(); } });
  const hips = new THREE.Group(); hips.position.y = 0.95; g.add(hips);
  const legs = [-1, 1].map(s => { const L = new THREE.Group(); L.position.set(s * 0.28, 0.95, 0); g.add(L); const th = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.12, 0.85, 10), skin); th.position.y = -0.42; L.add(th);
    const foot = new THREE.Mesh(new THREE.SphereGeometry(0.2, 12, 8), skin); foot.scale.set(1, 0.35, 1.6); foot.position.set(0, -0.88, 0.12); L.add(foot); return L; });
  const torso = new THREE.Group(); hips.add(torso);
  const body = new THREE.Mesh(new THREE.SphereGeometry(0.55, 20, 16), skin); body.scale.set(1, 1.15, 0.85); body.position.y = 0.55; torso.add(body);
  const bp = new THREE.Mesh(new THREE.SphereGeometry(0.5, 18, 14), belly); bp.scale.set(0.8, 1.0, 0.5); bp.position.set(0, 0.5, 0.25); torso.add(bp);
  const shell = new THREE.Mesh(new THREE.SphereGeometry(0.62, 22, 14, 0, Math.PI * 2, 0, Math.PI / 2), new THREE.MeshStandardMaterial({ map: shellTex, roughness: 0.6 })); shell.rotation.x = -Math.PI / 2; shell.scale.set(1, 1.25, 0.9); shell.position.set(0, 0.6, -0.2); torso.add(shell);
  const neck = new THREE.Group(); neck.position.y = 1.15; torso.add(neck);
  const head = new THREE.Mesh(new THREE.SphereGeometry(0.42, 20, 16), skin); head.position.y = 0.32; neck.add(head);
  const beak = new THREE.Mesh(new THREE.ConeGeometry(0.16, 0.34, 12), mat(0xe8b830, { roughness: 0.4 })); beak.rotation.x = Math.PI / 2; beak.position.set(0, 0.22, 0.48); neck.add(beak);
  const jaw = new THREE.Mesh(new THREE.ConeGeometry(0.12, 0.24, 10), mat(0xd8a020)); jaw.rotation.x = Math.PI / 2; jaw.position.set(0, 0.12, 0.42); neck.add(jaw);
  const eyeW = mat(0xffffff, { roughness: 0.2 }), pupilM = new THREE.MeshStandardMaterial({ color: 0x111111, emissive: 0xffe040, emissiveIntensity: 0, roughness: 0.2 });
  for (const s of [-1, 1]) { const e = new THREE.Mesh(new THREE.SphereGeometry(0.12, 14, 10), eyeW); e.position.set(s * 0.17, 0.42, 0.33); neck.add(e); const p = new THREE.Mesh(new THREE.SphereGeometry(0.06, 10, 8), pupilM); p.position.set(s * 0.18, 0.42, 0.44); neck.add(p); }
  const hair = new THREE.Mesh(new THREE.TorusGeometry(0.33, 0.09, 8, 24), dark); hair.rotation.x = Math.PI / 2; hair.position.y = 0.62; neck.add(hair);
  const dish = new THREE.Mesh(new THREE.TorusGeometry(0.24, 0.05, 8, 24), mat(0xe8e4d8, { roughness: 0.4 })); dish.rotation.x = Math.PI / 2; dish.position.y = 0.72; neck.add(dish);
  const water = new THREE.Mesh(new THREE.CircleGeometry(0.22, 20), new THREE.MeshStandardMaterial({ color: 0x5ab8e8, emissive: 0x1a6aa0, emissiveIntensity: 0.5, roughness: 0.05 })); water.rotation.x = -Math.PI / 2; water.position.y = 0.73; neck.add(water);
  const arms = [-1, 1].map(s => { const A = new THREE.Group(); A.position.set(s * 0.55, 0.95, 0); torso.add(A); const up = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.08, 0.75, 8), skin); up.position.y = -0.37; A.add(up);
    const hand = new THREE.Mesh(new THREE.SphereGeometry(0.15, 10, 8), skin); hand.scale.set(1.3, 0.5, 1.1); hand.position.y = -0.78; A.add(hand); A.userData.hand = hand; return A; });
  g.traverse(m => { if (m.isMesh) { m.castShadow = true; } }); g.name = 'kappa';
  g.userData.parts = { hips, torso, neck, jaw, arms, legs, water, pupilM, hand: arms[1].userData.hand };
  g.userData.update = (t, s = {}) => { const bow = s.bow ?? 0, limp = s.limp ?? 0, br = Math.sin(t * 2.2) * 0.02;
    torso.rotation.x = bow * 1.25 + limp * 0.5 + br; neck.rotation.x = bow * 0.35 + limp * 0.4 * Math.sin(t * 3); torso.rotation.z = limp * Math.sin(t * 2.3) * 0.35;
    hips.position.y = 0.95 - limp * 0.45; legs.forEach((L, i) => L.rotation.x = limp * (i ? -0.9 : -0.6));
    arms[1].rotation.x = -(s.reachR ?? 0) * 1.5 - limp * Math.sin(t * 2.5) * 0.4; arms[0].rotation.x = -(s.reachL ?? 0) * 1.5 + limp * Math.sin(t * 2.7) * 0.4;
    arms.forEach((A, i) => A.rotation.z = (i ? -1 : 1) * (0.15 + 0.1 * Math.sin(t * 1.7 + i) + limp * 0.6));
    jaw.rotation.x = Math.PI / 2 + (s.munch ?? 0) * Math.abs(Math.sin(t * 14)) * 0.5; pupilM.emissiveIntensity = (s.glow ?? 0) * 2.5;
    water.visible = (s.dish ?? 1) > 0.05; water.scale.setScalar(Math.max(0.05, s.dish ?? 1)); };
  g.userData.update(0); return g;
}

// tsukumogami helpers: one big eye (opens), a long red tongue (wiggles) — shared by lantern / umbrella / teapot / chair
function yokaiFace(parent, o = {}) {
  const r = o.r ?? 0.22, eyeG = new THREE.Group(); eyeG.position.copy(o.eyePos ?? new THREE.Vector3(0, 0, 0.3)); parent.add(eyeG);
  const white = new THREE.Mesh(new THREE.SphereGeometry(r, 18, 14), mat(0xfafaf0, { roughness: 0.3 })); white.scale.z = 0.5; eyeG.add(white);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(r * 1.02, r * 0.14, 8, 28), mat(0x111111)); ring.position.z = r * 0.12; eyeG.add(ring);   // dark outline so the eye reads on a glowing lantern
  const pupil = new THREE.Mesh(new THREE.SphereGeometry(r * 0.38, 14, 10), new THREE.MeshStandardMaterial({ color: 0x111111, emissive: 0xff3a1a, emissiveIntensity: 0, roughness: 0.2 })); pupil.position.z = r * 0.42; eyeG.add(pupil);
  const lid = new THREE.Mesh(new THREE.SphereGeometry(r * 1.05, 18, 10, 0, Math.PI * 2, 0, Math.PI / 2), mat(o.lidColor ?? 0xe8d8b0)); lid.scale.z = 0.55; eyeG.add(lid);
  const tongue = new THREE.Group(); tongue.position.copy(o.mouthPos ?? new THREE.Vector3(0, -0.3, 0.3)); parent.add(tongue);
  const tm = mat(0xd8304a, { roughness: 0.4 }); const segs = []; let prev = tongue; for (let i = 0; i < 5; i++) { const s = new THREE.Group(); s.position.y = i ? -0.09 : 0; const m = new THREE.Mesh(new THREE.BoxGeometry(0.11 - i * 0.01, 0.1, 0.04), tm); m.position.y = -0.05; s.add(m); prev.add(s); segs.push(s); prev = s; }
  return { set(t, s = {}) { const open = s.eye ?? 1; lid.rotation.x = -Math.PI * 0.5 * (1 - open) + (s.blink ? Math.PI * 0.5 * Math.max(0, Math.sin(t * 9)) ** 30 : 0); lid.visible = open < 0.98 || !!s.blink; lid.rotation.x = open >= 0.98 && !s.blink ? 0 : lid.rotation.x;
      pupil.position.x = (s.lookX ?? 0) * r * 0.3; pupil.material.emissiveIntensity = 0.6 + (s.glow ?? 0) * 2; ring.visible = open > 0.05; const tg = s.tongue ?? 0; tongue.visible = tg > 0.02; tongue.scale.setScalar(Math.max(0.01, tg));
      segs.forEach((sg, i) => sg.rotation.x = Math.sin(t * 7 + i) * 0.25 * tg + (i ? 0.15 : 0)); } };
}
// chochin-obake: paper lantern with one eye and a long tongue. update(t, {eye, tongue, glow, blink, sway})
export function lanternYokai(o = {}) {
  const g = chochin({ color: o.color ?? 0xf2e2b8, glow: 0.3, light: 2.5, seed: 3 }); g.scale.setScalar(o.size ?? 2.2);
  const face = yokaiFace(g.userData.body, { r: 0.12, eyePos: new THREE.Vector3(0, 0.06, 0.33), mouthPos: new THREE.Vector3(0, -0.16, 0.31), lidColor: 0xe8d8a8 });
  const base = g.userData.update; g.userData.update = (t, s = {}) => { base(t); g.userData.body.rotation.z += (s.sway ?? 0) * Math.sin(t * 5) * 0.2; face.set(t, s); }; g.name = 'lantern yokai'; return g;
}
// kasa-obake: umbrella with one eye, tongue and one leg; update(t, {eye, tongue, hop 0..1 phase, open 0..1, glow, cry})
export function umbrellaYokai(o = {}) {
  const g = new THREE.Group(), body = new THREE.Group(); g.add(body); const col = o.color ?? 0x2a5a9a, pm = mat(col, { roughness: 0.7, side: THREE.DoubleSide });
  const closed = new THREE.Mesh(new THREE.ConeGeometry(0.42, 1.9, 12, 1, true), pm); closed.position.y = 1.55; body.add(closed);
  const openC = new THREE.Mesh(new THREE.ConeGeometry(1.9, 0.75, 16, 1, true), pm); openC.position.y = 2.6; body.add(openC);
  for (let i = 0; i < 8; i++) { const rib = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.03, 1.95), mat(0x3a2a1a)); rib.rotation.y = i * Math.PI / 4; rib.rotation.x = 0.36; rib.position.y = 2.45; rib.userData.open = true; body.add(rib); }
  const tip = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.4, 6), mat(0x3a2a1a)); tip.position.y = 2.65; body.add(tip);
  const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.7, 8), mat(0xe8c8a0)); leg.position.y = 0.35; body.add(leg);
  const foot = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.08, 0.38), mat(0xe8c8a0)); foot.position.set(0, 0.04, 0.08); body.add(foot);
  const clog = new THREE.Mesh(new THREE.BoxGeometry(0.26, 0.1, 0.44), mat(0x6a4428)); clog.position.set(0, -0.02, 0.08); body.add(clog);
  const face = yokaiFace(body, { r: 0.16, eyePos: new THREE.Vector3(0, 1.55, 0.3), mouthPos: new THREE.Vector3(0, 1.2, 0.33), lidColor: col });
  const tears = new THREE.Group(); body.add(tears); const tmM = new THREE.MeshStandardMaterial({ color: 0x9ad8ff, transparent: true, opacity: 0.85, depthWrite: false }); const TD = []; for (let i = 0; i < 6; i++) { const d = new THREE.Mesh(new THREE.SphereGeometry(0.04, 8, 6), tmM); tears.add(d); TD.push(d); }
  g.name = 'umbrella yokai'; g.userData.update = (t, s = {}) => { const op = s.open ?? 0; closed.visible = op < 0.5; openC.visible = op >= 0.5; body.children.forEach(c => { if (c.userData.open) c.visible = op >= 0.5; }); tip.position.y = op >= 0.5 ? 3.0 : 2.65;
    const hp = s.hop; body.position.y = hp == null ? 0 : Math.abs(Math.sin(hp * Math.PI)) * 0.6; body.rotation.z = hp == null ? 0 : Math.sin(hp * Math.PI * 2) * 0.08; face.set(t, s);
    tears.visible = !!s.cry; TD.forEach((d, i) => { const k = ((t * 1.4 + i / 6) % 1); d.position.set((i % 2 ? 0.14 : -0.14), 1.45 - k * 1.0, 0.3); }); };
  g.userData.update(0); return g;
}
// teapot (old iron kettle) with eyes; lid rattles when it talks; update(t, {eye, talk, steam 0..1, glow, sniff})
export function teapotYokai(o = {}) {
  const g = new THREE.Group(), iron = mat(o.color ?? 0x3a3630, { roughness: 0.5, metalness: 0.4 }), S = o.size ?? 1;
  const body = new THREE.Mesh(new THREE.SphereGeometry(0.5, 20, 14), iron); body.scale.set(1, 0.8, 1); body.position.y = 0.4; g.add(body);
  const lid = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.3, 0.08, 18), iron); lid.position.y = 0.82; g.add(lid); const knob = new THREE.Mesh(new THREE.SphereGeometry(0.07, 10, 8), iron); knob.position.y = 0.9; g.add(knob);
  const spout = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.1, 0.5, 10), iron); spout.rotation.z = -0.9; spout.position.set(0.55, 0.55, 0); g.add(spout);
  const handle = new THREE.Mesh(new THREE.TorusGeometry(0.42, 0.03, 8, 24, Math.PI), mat(0x2a2420)); handle.position.y = 0.8; g.add(handle);
  const faces = [-1, 1].map(s => yokaiFace(g, { r: 0.1, eyePos: new THREE.Vector3(s * 0.17, 0.5, 0.43), mouthPos: new THREE.Vector3(0, 0.2, 0.47), lidColor: 0x3a3630 }));
  const steam = new THREE.Group(); g.add(steam); const sm = new THREE.MeshBasicMaterial({ color: 0xf0f0f0, transparent: true, opacity: 0.5, depthWrite: false }); const P = []; for (let i = 0; i < 8; i++) { const p = new THREE.Mesh(new THREE.SphereGeometry(0.1, 8, 6), sm.clone()); steam.add(p); P.push(p); }
  g.scale.setScalar(S); g.name = 'teapot yokai';
  g.userData.update = (t, s = {}) => { const talk = s.talk ? 1 : 0; lid.position.y = 0.82 + talk * Math.abs(Math.sin(t * 16)) * 0.08; knob.position.y = lid.position.y + 0.08; lid.rotation.z = talk * Math.sin(t * 13) * 0.12;
    faces.forEach((f, i) => f.set(t, { ...s, tongue: i ? 0 : (s.tongue ?? 0) })); const st = s.steam ?? 0.3;
    P.forEach((p, i) => { const k = ((t * 0.8 + i / 8) % 1); p.position.set(0.8 + k * 0.4, 0.75 + k * 1.2, Math.sin(i * 2 + t) * 0.1); p.scale.setScalar(0.6 + k * 1.6); p.material.opacity = st * 0.55 * (1 - k); }); };
  g.userData.update(0); return g;
}

// scooter (delivery scooter, real metres → scale 1.6): body, leg shield, seat, wheels, handlebar, headlight + beam, delivery box
export function scooter(o = {}) {
  const g = new THREE.Group(), body = mat(o.color ?? 0xd8d4c8, { roughness: 0.4, metalness: 0.2 }), dark = mat(0x1a1a1e, { roughness: 0.6 });
  const deck = box(0.38, 0.12, 0.9, dark); add(g, deck, 0, 0.32, 0.05);
  const rear = box(0.42, 0.42, 0.75, body); add(g, rear, 0, 0.55, -0.42);
  const seat = box(0.34, 0.1, 0.6, mat(0x2a2a2a, { roughness: 0.8 })); add(g, seat, 0, 0.8, -0.35);
  const shield = box(0.44, 0.75, 0.12, body); shield.rotation.x = -0.25; add(g, shield, 0, 0.7, 0.55);
  const col = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.6, 8), dark); col.rotation.x = -0.3; add(g, col, 0, 0.95, 0.68);
  const bar = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.62, 8), dark); bar.rotation.z = Math.PI / 2; add(g, bar, 0, 1.22, 0.76);
  const lampM = new THREE.MeshStandardMaterial({ color: 0xfff4d0, emissive: 0xfff4d0, emissiveIntensity: 1.5 }); const lamp = new THREE.Mesh(new THREE.SphereGeometry(0.07, 12, 8), lampM); add(g, lamp, 0, 1.12, 0.84);
  for (const z of [-0.6, 0.62]) { const w = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.1, 18), dark); w.rotation.z = Math.PI / 2; add(g, w, 0, 0.2, z); const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 0.11, 12), mat(0xa0a0a8, { metalness: 0.7 })); hub.rotation.z = Math.PI / 2; add(g, hub, 0, 0.2, z); }
  const bx = box(0.5, 0.42, 0.5, mat(o.boxColor ?? 0xc83a2a, { roughness: 0.6 })); add(g, bx, 0, 1.06, -0.72);
  const tt = canvasTex(256, 128, (c, w, h) => { c.fillStyle = '#c83a2a'; c.fillRect(0, 0, w, h); c.fillStyle = '#fff'; c.font = 'bold 54px Arial'; c.textAlign = 'center'; c.fillText(o.text ?? 'RAMEN', w / 2, 84); });
  const lbl = new THREE.Mesh(new THREE.PlaneGeometry(0.46, 0.22), new THREE.MeshBasicMaterial({ map: tt })); lbl.rotation.y = Math.PI / 2; add(g, lbl, 0.256, 1.06, -0.72);
  const beam = new THREE.SpotLight(0xfff0d0, o.beam ?? 40, 30, 0.45, 0.5, 1.2); beam.position.set(0, 1.12, 0.9); beam.target.position.set(0, 0, 8); g.add(beam, beam.target);
  g.userData.seatY = 0.85; g.userData.beam = beam; g.userData.lamp = lampM; g.name = 'scooter'; return g;
}

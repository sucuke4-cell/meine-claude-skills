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
  add(g, box(w, h1, d, plaster), 0, h1 / 2, 0); add(g, box(w - 0.6, h2, d - 0.6, plaster), 0, h1 + h2 / 2, -0.2);
  // timber posts + beams on the front
  for (let i = 0; i <= 4; i++) add(g, box(0.16, h1, 0.16, wood), -w / 2 + i * w / 4, h1 / 2, d / 2 + 0.02);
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

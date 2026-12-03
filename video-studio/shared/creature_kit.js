// creature_kit.js — animals and monsters with real anatomy instead of blocks (skill: creature-craft).
// Every creature: origin = ground between the feet, front = +z, metres, deterministic seed, shadows on,
// g.userData.update(t, pos, yaw, dist, mode, k) for animation (same signature as life_kit.horse/dog).
//   horse2(color, o)  — barrel body, chest + rump masses, arched tapered neck, long head with muzzle/nostrils/jaw,
//                       eyes with shine, ears, strand mane + forelock, flowing tail, jointed legs (shoulder, knee, cannon,
//                       fetlock, hoof), saddle with blanket + stirrups, bridle. Drop-in for life_kit.horse.
//   beast(o)          — wolf / bear (big): snout, ears, ruff, tail, jointed legs. SMALL animals (dog, cat, fox, birds) stay in the
//                       block style of life_kit.dog / avatars animal option — the user prefers it for small animals.
//   bird(o)           — crow / owl / songbird: feathered wings that flap, beak, tail fan, legs.
//   dragon(o)         — long neck + horned head + jaw, spine spikes, belly plates, membrane wings, tail spade, glowing eyes.
//   ghost(o)          — flowing sheet with wavy hem, glow, hollow eyes, wispy arms.
//   troll(o)          — hunched big humanoid: tusks, big nose, ears, long arms, club, warts.
import * as THREE from 'three';
import { rng, canvasTex } from './world_kit.js';

const M = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.7, ...o });
const sph = (r, m, p, x = 0, y = 0, z = 0, sx = 1, sy = 1, sz = 1, seg = 18) => { const s = new THREE.Mesh(new THREE.SphereGeometry(r, seg, Math.round(seg * 0.7)), m); s.position.set(x, y, z); s.scale.set(sx, sy, sz); if (p) p.add(s); return s; };
// tapered limb from the group origin along +y (length len), radius r1 at the base, r2 at the tip
const taper = (r1, r2, len, m, p, seg = 12) => { const c = new THREE.Mesh(new THREE.CylinderGeometry(r2, r1, len, seg), m); c.position.y = len / 2; if (p) p.add(c); return c; };
const grp = (p, x = 0, y = 0, z = 0) => { const g = new THREE.Group(); g.position.set(x, y, z); if (p) p.add(g); return g; };
const shadow = g => { g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } }); return g; };
// coat texture: fine directional strokes so a big body does not read as flat plastic
export function furTex(color, seed = 1, len = 10, density = 900) { const r = rng(seed), c = new THREE.Color(color); const t = canvasTex(256, 256, (g, w, h) => {
  g.fillStyle = '#' + c.getHexString(); g.fillRect(0, 0, w, h);
  for (let i = 0; i < density * 1.6; i++) { const k = 0.9 + r() * 0.2; const cc = c.clone().multiplyScalar(k); g.strokeStyle = `rgba(${Math.min(255, cc.r * 255) | 0},${Math.min(255, cc.g * 255) | 0},${Math.min(255, cc.b * 255) | 0},0.35)`; g.lineWidth = 0.8 + r();
    const x = r() * w, y = r() * h; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (r() - 0.5) * 3, y + len * (0.6 + r() * 0.8)); g.stroke(); } });
  t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; }
const coat = (color, seed, rough = 0.75) => new THREE.MeshStandardMaterial({ color: 0xffffff, map: furTex(color, seed), roughness: rough });
// eye: white + iris + pupil + shine (glow > 0 → emissive monster eye)
export function eye(r, o = {}) { const g = new THREE.Group(); const glow = o.glow ?? 0;
  sph(r, M(glow ? o.iris ?? 0xff5a1a : 0xf4f0e8, { roughness: 0.25, emissive: glow ? o.iris ?? 0xff5a1a : 0x000000, emissiveIntensity: glow }), g, 0, 0, 0, 1, 1, 0.75);
  if (!glow) { sph(r * 0.62, M(o.iris ?? 0x4a2a12, { roughness: 0.2 }), g, 0, 0, r * 0.45, 1, 1, 0.5); sph(r * 0.34, M(0x050505, { roughness: 0.1 }), g, 0, 0, r * 0.62, 1, 1, 0.4); }
  else sph(r * 0.3, new THREE.MeshBasicMaterial({ color: 0x1a0500 }), g, 0, 0, r * 0.62, 0.35, 1.2, 0.3);
  sph(r * 0.18, new THREE.MeshBasicMaterial({ color: 0xffffff }), g, r * 0.3, r * 0.32, r * 0.72, 1, 1, 0.5); return g; }
// hair strands: n tapered curved locks hanging from a line (mane, tail, fur ruff)
function strands(p, n, len, r0, m, spread, seed, bend = 0.5) { const r = rng(seed); const out = [];
  for (let i = 0; i < n; i++) { const s = grp(p, (r() - 0.5) * spread[0], (r() - 0.5) * spread[1], (r() - 0.5) * spread[2]); const L = len * (0.7 + r() * 0.5);
    const a = taper(r0 * (0.8 + r() * 0.4), 0.004, L * 0.55, m, s, 6); const b2 = grp(s, 0, L * 0.55, 0); b2.rotation.x = bend * (0.6 + r() * 0.6); taper(r0 * 0.55, 0.002, L * 0.5, m, b2, 6);
    s.rotation.set(Math.PI + (r() - 0.5) * 0.4, 0, (r() - 0.5) * 0.5); out.push(s); } return out; }

// ======================= HORSE =======================
export function horse2(color = 0x6a3a1e, o = {}) {
  const seed = o.seed ?? 1, g = new THREE.Group(), body = grp(g, 0, 2.6, 0);
  const cm = coat(color, seed), dark = M(new THREE.Color(color).multiplyScalar(0.55).getHex(), { roughness: 0.6 }), maneM = M(o.mane ?? new THREE.Color(color).multiplyScalar(0.35).getHex(), { roughness: 0.85 });
  const muzzM = M(o.muzzle ?? 0x2a2220, { roughness: 0.55 }), hoofM = M(0x2a2420, { roughness: 0.5 }), sock = o.socks ? M(0xf0ece4, { roughness: 0.8 }) : cm;
  // torso: barrel + chest + rump + withers + belly
  { const barrel = new THREE.Mesh(new THREE.CylinderGeometry(0.56, 0.6, 2.1, 20), cm); barrel.rotation.x = Math.PI / 2; barrel.scale.set(0.82, 1, 1.05); body.add(barrel); }
  sph(0.58, cm, body, 0, 0.04, 1.05, 0.8, 0.98, 0.75); sph(0.62, cm, body, 0, 0.08, -1.05, 0.84, 0.95, 0.8); sph(0.22, cm, body, 0, 0.5, 0.75, 0.7, 0.5, 1.6);
  // neck: arched, tapered, deeper than wide
  const neck = grp(body, 0, 0.35, 1.32); neck.rotation.x = 0.72; const nk = taper(0.36, 0.22, 1.55, cm, neck, 16); nk.scale.set(0.8, 1, 1.35); sph(0.34, cm, neck, 0, 0.05, 0.05, 0.8, 1, 1.3);
  // head: skull + long tapered face + soft muzzle + jaw + nostrils + eyes + ears + forelock
  const head = grp(neck, 0, 1.5, 0.05); head.rotation.x = 1.55; sph(0.3, cm, head, 0, 0.12, 0.02, 0.95, 1.05, 1.0);
  const face = taper(0.27, 0.19, 0.82, cm, head, 14); face.scale.z = 1.12; face.position.y += 0.12;
  sph(0.22, muzzM, head, 0, 0.98, 0.02, 1.0, 0.85, 1.12); sph(0.2, cm, head, 0, 0.25, 0.15, 0.9, 1.25, 0.8);                     // muzzle + jaw/cheek
  for (const s of [-1, 1]) { sph(0.045, M(0x0a0808), head, s * 0.1, 1.1, 0.12, 1, 0.8, 0.6); const e = eye(0.075, { glow: o.eyes != null ? 1.8 : 0, iris: o.eyes ?? 0x3a1e0c }); e.position.set(s * 0.26, 0.3, -0.04); e.rotation.y = s * 1.3; head.add(e);
    const ear = grp(head, s * 0.14, -0.12, -0.02); ear.rotation.set(Math.PI + 0.2, 0, -s * 0.25); const em = new THREE.Mesh(new THREE.ConeGeometry(0.075, 0.28, 8), cm); em.scale.z = 0.5; em.position.y = 0.14; ear.add(em); }
  strands(grp(head, 0, -0.05, -0.12), 7, 0.32, 0.035, maneM, [0.12, 0.04, 0.04], seed + 3, 0.3).forEach(s => s.rotation.x = -0.5);         // forelock
  // mane: strands along the back of the neck, falling to one side
  for (let i = 0; i < 9; i++) { const mg = grp(neck, 0.02, 0.15 + i * 0.16, -0.34 + i * 0.012); strands(mg, 4, 0.48 - i * 0.015, 0.045, maneM, [0.06, 0.05, 0.05], seed + 10 + i, 0.6).forEach(s => s.rotation.set(Math.PI - 0.5, 0, 0.9)); }
  // tail: 3 nested joints with strand bundles (sways in update)
  const tail = grp(body, 0, 0.42, -1.78); tail.rotation.x = 0.5; const tj = [tail]; let parent = tail;
  for (let i = 0; i < 3; i++) { taper(0.09 - i * 0.02, 0.06 - i * 0.015, 0.4, maneM, parent, 8).rotation.x = Math.PI; strands(grp(parent, 0, -0.15, 0), 6, 0.75, 0.045, maneM, [0.14, 0.1, 0.14], seed + 30 + i, 0.25).forEach(s => s.rotation.x = Math.PI * 0 + (s.rotation.x - Math.PI) * 0.6);
    const nx = grp(parent, 0, -0.38, 0); nx.rotation.x = 0.25; tj.push(nx); parent = nx; }
  // legs: shoulder/hip muscle, forearm/gaskin, knee, cannon, fetlock, pastern, hoof
  const legs = [];
  for (const [x, z, back] of [[-0.36, 1.05, 0], [0.36, 1.05, 0], [-0.36, -1.08, 1], [0.36, -1.08, 1]]) {
    const p = grp(g, x, 2.15, z); sph(back ? 0.3 : 0.25, cm, p, 0, 0.15, back ? -0.05 : 0.05, 0.7, 1.6, 1.1);
    const up = grp(p, 0, -1.08, 0); up.rotation.x = Math.PI; taper(0.1, back ? 0.2 : 0.16, 1.1, cm, up, 12); up.rotation.x = 0; up.position.y = -1.08; // forearm from knee (bottom) widening up
    const kn = grp(p, 0, -1.1, back ? -0.06 : 0); sph(0.12, cm, kn, 0, 0, 0, 1, 1.1, 1);
    const cannon = new THREE.Mesh(new THREE.CylinderGeometry(0.085, 0.095, 0.66, 10), sock); cannon.position.y = -0.36; kn.add(cannon);
    sph(0.105, sock, kn, 0, -0.72, 0.01, 1, 0.9, 1.05); const pas = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.1, 0.16, 10), sock); pas.position.set(0, -0.84, 0.03); pas.rotation.x = 0.25; kn.add(pas);
    const hf = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.145, 0.15, 14), hoofM); hf.position.set(0, -0.97, 0.05); kn.add(hf);
    if (o.feathers) strands(grp(kn, 0, -0.75, 0), 8, 0.22, 0.03, M(0xf0ece4, { roughness: 1 }), [0.16, 0.04, 0.16], seed + 50 + x * 10 + z, 0.1);
    legs.push({ p, kn }); }
  // tack: blanket, shaped saddle with pommel + cantle, girth, stirrups, bridle
  if (o.saddle !== false) { const sc = o.saddle ?? 0x4a2414, sm = M(sc, { roughness: 0.45 }), bl = M(o.blanket ?? 0x2a3a6a, { roughness: 0.9 }), metal = M(0xb8b0a0, { metalness: 0.8, roughness: 0.3 });
    const blanket = new THREE.Mesh(new THREE.CylinderGeometry(0.6, 0.6, 1.05, 24, 1, true, -1.15, 2.3), bl); blanket.rotation.x = Math.PI / 2; blanket.rotation.y = Math.PI / 2; blanket.position.set(0, 0.04, 0.15); blanket.material.side = THREE.DoubleSide; body.add(blanket);
    sph(0.33, sm, body, 0, 0.58, 0.15, 1.0, 0.28, 1.35); sph(0.12, sm, body, 0, 0.72, 0.58, 1.3, 1.1, 0.8); sph(0.16, sm, body, 0, 0.74, -0.27, 1.5, 0.9, 0.6);
    const girth = new THREE.Mesh(new THREE.TorusGeometry(0.58, 0.035, 6, 30), sm); girth.position.set(0, 0, 0.32); girth.scale.set(0.84, 1, 1); girth.rotation.y = Math.PI / 2; body.add(girth);
    for (const s of [-1, 1]) { const strap = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.65, 0.05), sm); strap.position.set(s * 0.52, 0.2, 0.15); body.add(strap); const st = new THREE.Mesh(new THREE.TorusGeometry(0.07, 0.015, 6, 12), metal); st.position.set(s * 0.54, -0.15, 0.15); st.rotation.y = Math.PI / 2; body.add(st); }
    const nose = new THREE.Mesh(new THREE.TorusGeometry(0.22, 0.02, 6, 20), sm); nose.position.set(0, 0.78, 0.02); nose.rotation.x = Math.PI / 2; nose.scale.set(1.0, 1.15, 1); head.add(nose);
    for (const s of [-1, 1]) { const ch = new THREE.Mesh(new THREE.BoxGeometry(0.02, 0.7, 0.04), sm); ch.position.set(s * 0.27, 0.42, 0.0); head.add(ch); sph(0.03, metal, head, s * 0.23, 0.9, -0.1); } }
  g.userData.saddle = new THREE.Vector3(0, 3.38, 0.2); g.userData.head = head; g.userData.body = body; g.userData.neck = neck;
  shadow(g);
  g.userData.update = (t, pos, yaw, dist = 0, mode = 'gallop', k = 1) => {
    if (pos) g.position.copy(pos); if (yaw != null) g.rotation.y = yaw;
    const swayTail = (a, sp) => tj.forEach((j, i) => { j.rotation.z = Math.sin(t * sp + i * 0.8 + seed) * a * (i + 1) * 0.4; });
    if (mode === 'gallop' || mode === 'walk') { const gal = mode === 'gallop', ph = dist / (gal ? 3.6 : 2.4) * Math.PI * 2, A = gal ? 0.75 : 0.35;
      legs.forEach((l, i) => { const off = gal ? [0, 0.4, 2.6, 3.0][i] : [0, Math.PI, Math.PI * 1.5, Math.PI * 0.5][i]; const s = Math.sin(ph + off); l.p.rotation.x = s * A; l.kn.rotation.x = (i < 2 ? 1 : -1) * Math.max(0, -Math.cos(ph + off)) * A * 1.2; });
      body.position.y = 2.6 + (gal ? Math.abs(Math.sin(ph)) * 0.22 : Math.abs(Math.sin(ph * 2)) * 0.05); body.rotation.x = gal ? Math.sin(ph) * 0.06 : 0; neck.rotation.x = 0.72 + Math.sin(ph) * (gal ? 0.12 : 0.05);
      tail.rotation.x = 0.5 + (gal ? 0.6 : 0.1) + Math.sin(ph) * 0.15; swayTail(gal ? 0.12 : 0.05, gal ? 9 : 4); }
    else if (mode === 'rear') { body.rotation.x = -0.75 * k; body.position.y = 2.6 + k * 0.9; legs[0].p.rotation.x = legs[1].p.rotation.x = -1.4 * k; legs[0].kn.rotation.x = legs[1].kn.rotation.x = 1.6 * k; legs[2].p.rotation.x = legs[3].p.rotation.x = 0.5 * k; neck.rotation.x = 0.72 - 0.4 * k; swayTail(0.1, 6); }
    else { legs.forEach(l => { l.p.rotation.x = 0; l.kn.rotation.x = 0; }); body.position.y = 2.6 + Math.sin(t * 1.4 + seed) * 0.02; body.rotation.x = 0; neck.rotation.x = 0.72 + Math.sin(t * 0.9 + seed) * 0.06 - (mode === 'graze' ? 1.1 * k : 0); tail.rotation.x = 0.4 + Math.sin(t * 1.7) * 0.06; swayTail(0.06, 1.5); }
    head.rotation.z = Math.sin(t * 0.7 + seed) * 0.05;
  };
  g.userData.update(0, null, null, 0, 'stand'); return g;
}

// ======================= FOUR-LEGGED BEASTS =======================
const BEAST = { // body len, height, snout, ears, tail fluff, ruff
  wolf: { s: 1.0, snout: 0.32, ear: 0.16, earR: 0.07, tail: 0.6, ruff: true, legs: 0.5 }, dog: { s: 0.9, snout: 0.25, ear: 0.13, earR: 0.07, tail: 0.45, ruff: false, legs: 0.45, floppy: true },
  fox: { s: 0.75, snout: 0.3, ear: 0.18, earR: 0.07, tail: 0.75, ruff: true, legs: 0.38 }, bear: { s: 1.6, snout: 0.22, ear: 0.08, earR: 0.08, tail: 0.1, ruff: false, legs: 0.55, round: true },
  cat: { s: 0.55, snout: 0.1, ear: 0.13, earR: 0.07, tail: 0.6, ruff: false, legs: 0.32, thinTail: true } };
export function beast(o = {}) {
  const kind = o.kind ?? 'wolf', P = BEAST[kind], S = P.s, seed = o.seed ?? 1, g = new THREE.Group();
  const cm = coat(o.color ?? { wolf: 0x7a7470, dog: 0xb8864a, fox: 0xd8702a, bear: 0x5a3a22, cat: 0x8a8a8a }[kind], seed), belly = coat(o.belly ?? 0xece4d8, seed + 1), dark = M(0x1a1412, { roughness: 0.4 });
  const LH = P.legs * S * 1.15, body = grp(g, 0, LH + 0.25 * S, 0);
  sph(0.28 * S, cm, body, 0, 0, 0, P.round ? 1.15 : 0.9, P.round ? 1.05 : 0.95, 2.0); sph(0.27 * S, cm, body, 0, 0.03 * S, 0.38 * S, 1, 1.05, 1); sph(0.2 * S, belly, body, 0, -0.1 * S, 0.12 * S, 0.9, 0.7, 2.2);
  if (P.ruff) strands(grp(body, 0, 0.05 * S, 0.45 * S), 14, 0.22 * S, 0.05 * S, cm, [0.4 * S, 0.3 * S, 0.1 * S], seed + 5, 0.3).forEach(s => s.rotation.x = Math.PI * 0.75);
  const neck = grp(body, 0, 0.1 * S, 0.5 * S); neck.rotation.x = 0.9; taper(0.19 * S, 0.15 * S, 0.3 * S, cm, neck, 12);
  const head = grp(neck, 0, 0.3 * S, 0.03 * S); head.rotation.x = -0.75; sph(0.17 * S, cm, head, 0, 0.08 * S, 0, 1.05, 1, 1.05);
  const sn = taper(0.1 * S, 0.055 * S, P.snout * S, cm, grp(head, 0, 0.08 * S, 0.06 * S), 10); sn.parent.rotation.x = Math.PI / 2; sn.parent.position.set(0, 0.06 * S, 0.1 * S); sn.scale.z = 0.85;
  sph(0.04 * S, dark, sn.parent, 0, P.snout * S, 0, 1.2, 0.8, 0.9); sph(0.06 * S, belly, sn.parent, 0, P.snout * S * 0.55, 0.035 * S, 1, 1.4, 0.7);
  for (const s of [-1, 1]) { const e = eye(0.032 * S, { glow: o.eyes != null ? 1.5 : 0, iris: o.eyes ?? (kind === 'cat' ? 0x6ab030 : 0x8a5a10) }); e.position.set(s * 0.075 * S, 0.12 * S, 0.13 * S); e.rotation.y = s * 0.35; head.add(e);
    const ear = grp(head, s * 0.1 * S, 0.2 * S, -0.02 * S); if (P.floppy) { ear.rotation.set(0.3, 0, s * 2.4); } else ear.rotation.set(-0.15, 0, -s * 0.25);
    const em = new THREE.Mesh(new THREE.ConeGeometry(P.earR * S, P.ear * S, 8), cm); em.scale.z = 0.45; em.position.y = P.ear * S / 2; ear.add(em); const inner = new THREE.Mesh(new THREE.ConeGeometry(P.earR * S * 0.6, P.ear * S * 0.75, 8), M(0xd89a8a)); inner.scale.z = 0.3; inner.position.set(0, P.ear * S * 0.42, 0.012 * S); ear.add(inner); }
  if (kind === 'cat') for (const s of [-1, 1]) for (let k = 0; k < 3; k++) { const w = new THREE.Mesh(new THREE.CylinderGeometry(0.002, 0.002, 0.16, 3), M(0xffffff)); w.rotation.z = Math.PI / 2 + s * (k - 1) * 0.15; w.position.set(s * 0.1 * S, P.snout * S * 0.7, 0.04 * S); sn.parent.add(w); }
  const tail = grp(body, 0, 0.12 * S, -0.52 * S); tail.rotation.x = -2.2; const tj = [];
  if (P.tail > 0.15) { let par = tail; for (let i = 0; i < 4; i++) { const seg = grp(par, 0, i ? P.tail * S / 4 : 0, 0); seg.rotation.x = 0.18; const r0 = P.thinTail ? 0.035 * S : (0.06 + i * 0.015) * S; sph(r0, i === 3 && kind === 'fox' ? belly : cm, seg, 0, P.tail * S / 8, 0, 1, P.tail * S / 4 / r0 / 1.6, 1); tj.push(seg); par = seg; } }
  else sph(0.06 * S, cm, tail, 0, 0.03 * S, 0);
  const legs = []; const LX = 0.13 * S;
  for (const [x, z, back] of [[-LX, 0.38 * S, 0], [LX, 0.38 * S, 0], [-LX, -0.4 * S, 1], [LX, -0.4 * S, 1]]) { const p = grp(g, x, LH, z); sph(back ? 0.13 * S : 0.11 * S, cm, p, 0, 0, 0, 0.9, 1.5, 1.2);
    const up = taper(0.05 * S, 0.085 * S, LH * 0.5, cm, grp(p, 0, -LH * 0.5, 0), 10); const kn = grp(p, 0, -LH * 0.5, back ? -0.02 * S : 0.02 * S);
    const lo = new THREE.Mesh(new THREE.CylinderGeometry(0.045 * S, 0.04 * S, LH * 0.46, 10), cm); lo.position.y = -LH * 0.23; kn.add(lo);
    sph(0.06 * S, cm, kn, 0, -LH * 0.48, 0.03 * S, 1, 0.6, 1.4); for (const t2 of [-1, 0, 1]) sph(0.018 * S, dark, kn, t2 * 0.025 * S, -LH * 0.5, 0.09 * S, 1, 0.6, 1); legs.push({ p, kn }); }
  shadow(g); g.rotation.order = 'YXZ'; g.userData.head = head; g.userData.body = body; g.userData.legs = legs; g.userData.neck = neck; g.userData.tail = tj;
  g.userData.update = (t, pos, yaw, dist = 0, mode = 'trot', k = 1) => { if (pos) g.position.copy(pos); if (yaw != null) g.rotation.y = yaw; g.rotation.x = 0; head.rotation.x = -0.75; neck.rotation.x = 0.9;
    legs.forEach(l => { l.p.position.y = LH; });   // reset (loaf lowers the hips; sleep2 lesson: a lying dog kept its legs up in the air)
    const wag = (a, sp) => tj.forEach((j, i) => { j.rotation.z = Math.sin(t * sp + i * 0.7) * a; });
    if (mode === 'trot' || mode === 'run') { const run = mode === 'run', ph = dist / ((run ? 1.6 : 0.9) * S) * Math.PI * 2, A = run ? 0.8 : 0.45;
      legs.forEach((l, i) => { const off = run ? [0, 0.3, Math.PI, Math.PI + 0.3][i] : [0, Math.PI, Math.PI, 0][i]; l.p.rotation.x = Math.sin(ph + off) * A; l.kn.rotation.x = (i < 2 ? -1 : 1) * Math.max(0, Math.cos(ph + off)) * A; });
      body.position.y = LH + 0.25 * S + Math.abs(Math.sin(ph)) * 0.05 * S; body.rotation.x = run ? Math.sin(ph) * 0.08 : 0; wag(run ? 0.1 : 0.25, run ? 6 : 8); }
    else if (mode === 'sit') { legs[2].p.rotation.x = legs[3].p.rotation.x = -1.3 * k; legs[2].kn.rotation.x = legs[3].kn.rotation.x = 2.2 * k; body.rotation.x = -0.55 * k; body.position.y = LH + 0.25 * S - 0.12 * S * k; wag(0.3, 6); }
    else if (mode === 'howl') { body.rotation.x = -0.3 * k; neck.rotation.x = 0.9 - 0.9 * k; head.rotation.x = 0.7 - 0.6 * k; wag(0.05, 2); }
    // ---- cat / pet moves (meme1 "karate cat", 2026-11-30): rear = stand on the hind legs (karate guard), punch = rear + paw jabs,
    // kick = rear + one hind leg up high, loaf = lie down with folded paws (sleep), lick = sit + lick a raised paw. k = 0..1 blend.
    else if (mode === 'rear' || mode === 'punch' || mode === 'kick') { const a = 1.15 * k; g.rotation.x = -a; if (pos) { g.position.y += Math.sin(a) * 0.42 * S; g.position.z -= (1 - Math.cos(a)) * 0.4 * S * Math.cos(g.rotation.y); g.position.x -= (1 - Math.cos(a)) * 0.4 * S * Math.sin(g.rotation.y); }   // pass pos every frame in these modes
      legs[2].p.rotation.x = legs[3].p.rotation.x = a * 0.95; legs[2].kn.rotation.x = legs[3].kn.rotation.x = 0.15 * k;
      const jab = mode === 'punch' ? Math.max(0, Math.sin(t * 14)) : 0, jab2 = mode === 'punch' ? Math.max(0, -Math.sin(t * 14)) : 0;
      legs[0].p.rotation.x = -0.9 * k - jab * 0.9 + a * 0.4; legs[0].kn.rotation.x = -1.4 * k * (1 - jab); legs[1].p.rotation.x = -0.9 * k - jab2 * 0.9 + a * 0.4; legs[1].kn.rotation.x = -1.4 * k * (1 - jab2);
      if (mode === 'kick') { legs[3].p.rotation.x = a * 0.95 - 1.9 * k; legs[3].kn.rotation.x = 0; }
      body.rotation.x = 0; neck.rotation.x = 0.9 + a * 0.55; head.rotation.x = -0.75 + a * 0.25; wag(0.4, 5); }
    else if (mode === 'loaf') { legs.forEach((l, i) => { l.p.rotation.x = (i < 2 ? -1.45 : 1.45) * k; l.kn.rotation.x = (i < 2 ? 1.2 : -1.6) * k; l.p.position.y = LH - (LH - 0.07 * S) * k; }); body.position.y = LH + 0.25 * S - (LH - 0.02 * S) * k + Math.sin(t * 1.6 + seed) * 0.008 * S;
      neck.rotation.x = 0.9 + 0.5 * k; head.rotation.x = -0.75 + 0.1 * k; body.rotation.x = 0; wag(0.06, 1.2); }
    else if (mode === 'lick') { legs[2].p.rotation.x = legs[3].p.rotation.x = -1.3; legs[2].kn.rotation.x = legs[3].kn.rotation.x = 2.2; body.rotation.x = -0.55; body.position.y = LH + 0.25 * S - 0.12 * S;
      legs[0].p.rotation.x = -1.2; legs[0].kn.rotation.x = -1.3; neck.rotation.x = 1.3; head.rotation.x = -0.2 + Math.sin(t * 9) * 0.18; wag(0.2, 3); }
    else { legs.forEach(l => { l.p.rotation.x = 0; l.kn.rotation.x = 0; }); body.rotation.x = 0; body.position.y = LH + 0.25 * S + Math.sin(t * 2.2 + seed) * 0.006 * S; wag(0.15, 3); }
    head.rotation.z = Math.sin(t * 0.8 + seed) * 0.06; };
  g.userData.update(0, null, null, 0, 'stand'); return g;
}

// ======================= BIRD =======================
export function bird(o = {}) { const kind = o.kind ?? 'crow', seed = o.seed ?? 1, S = o.size ?? ({ crow: 0.5, owl: 0.55, songbird: 0.25 }[kind]); const g = new THREE.Group();
  const col = o.color ?? { crow: 0x1a1a22, owl: 0x8a6a4a, songbird: 0xd84a2a }[kind], m = coat(col, seed, 0.5), bel = coat(o.belly ?? (kind === 'crow' ? 0x2a2a34 : 0xe8dcc8), seed + 1, 0.6), beakM = M(kind === 'crow' ? 0x2a2a2a : 0xe8a830, { roughness: 0.35 });
  const body = grp(g, 0, 0.5 * S, 0); sph(0.3 * S, m, body, 0, 0, 0, 0.9, 0.95, 1.4); sph(0.24 * S, bel, body, 0, -0.06 * S, 0.12 * S, 0.85, 0.9, 1.0);
  const head = grp(body, 0, 0.3 * S, 0.3 * S); sph(kind === 'owl' ? 0.24 * S : 0.17 * S, m, head, 0, 0, 0, 1, 1, 1);
  const bk = new THREE.Mesh(new THREE.ConeGeometry(0.05 * S, (kind === 'crow' ? 0.22 : 0.1) * S, 8), beakM); bk.rotation.x = Math.PI / 2; bk.position.set(0, -0.02 * S, (kind === 'owl' ? 0.24 : 0.2) * S); head.add(bk);
  for (const s of [-1, 1]) { const e = eye((kind === 'owl' ? 0.07 : 0.035) * S, { glow: o.eyes != null ? 1.5 : 0, iris: o.eyes ?? (kind === 'owl' ? 0xe8a020 : 0x1a1008) }); e.position.set(s * (kind === 'owl' ? 0.09 : 0.11) * S, 0.04 * S, (kind === 'owl' ? 0.2 : 0.11) * S); e.rotation.y = kind === 'owl' ? 0 : s * 1.1; head.add(e);
    if (kind === 'owl') { const tuft = new THREE.Mesh(new THREE.ConeGeometry(0.04 * S, 0.14 * S, 6), m); tuft.position.set(s * 0.14 * S, 0.22 * S, 0); tuft.rotation.z = -s * 0.4; head.add(tuft); } }
  const wings = [-1, 1].map(s => { const w = grp(body, s * 0.22 * S, 0.1 * S, 0.05 * S); for (let i = 0; i < 6; i++) { const f = new THREE.Mesh(new THREE.BoxGeometry(0.42 * S - i * 0.03 * S, 0.012 * S, 0.11 * S), m); f.position.set(s * (0.2 * S + i * 0.03 * S), 0, -i * 0.07 * S); f.rotation.y = s * i * 0.12; w.add(f); } return w; });
  const tailF = grp(body, 0, 0.04 * S, -0.38 * S); for (let i = -2; i <= 2; i++) { const f = new THREE.Mesh(new THREE.BoxGeometry(0.06 * S, 0.01 * S, 0.3 * S), m); f.position.set(i * 0.035 * S, 0, -0.12 * S); f.rotation.y = i * 0.12; tailF.add(f); }
  for (const s of [-1, 1]) { const l = new THREE.Mesh(new THREE.CylinderGeometry(0.012 * S, 0.012 * S, 0.22 * S, 5), beakM); l.position.set(s * 0.08 * S, 0.12 * S, 0.02 * S); g.add(l); for (const a of [-0.4, 0, 0.4]) { const t2 = new THREE.Mesh(new THREE.CylinderGeometry(0.006 * S, 0.006 * S, 0.08 * S, 4), beakM); t2.rotation.x = Math.PI / 2; t2.rotation.y = a; t2.position.set(s * 0.08 * S + Math.sin(a) * 0.03 * S, 0.01 * S, 0.05 * S); g.add(t2); } }
  shadow(g); g.userData.head = head;
  g.userData.update = (t, pos, yaw, dist = 0, mode = 'perch', k = 1) => { if (pos) g.position.copy(pos); if (yaw != null) g.rotation.y = yaw;
    const fl = mode === 'fly' ? Math.sin(t * 14 + seed) : 0; wings.forEach((w, i) => { const s = i ? 1 : -1; w.rotation.z = mode === 'fly' ? s * fl * 0.9 : s * -0.05; w.rotation.y = mode === 'fly' ? 0 : s * 0.15; });
    head.rotation.y = mode === 'perch' ? Math.sin(t * 0.9 + seed) * 0.5 * (Math.sin(t * 0.37 + seed) > 0 ? 1 : 0) : 0; tailF.rotation.x = mode === 'fly' ? 0.1 : Math.sin(t * 2 + seed) * 0.05; };
  g.userData.update(0); return g; }

// ======================= DRAGON =======================
export function dragon(o = {}) { const S = o.scale ?? 1, seed = o.seed ?? 1, g = new THREE.Group(), col = o.color ?? 0x2a6a3a;
  const skin = new THREE.MeshStandardMaterial({ color: 0xffffff, map: scaleTex(col, seed), roughness: 0.5, metalness: 0.1 }), bellyM = M(o.belly ?? 0xd8b060, { roughness: 0.6 }), hornM = M(0xe8dcc0, { roughness: 0.4 }), memM = M(o.wing ?? new THREE.Color(col).multiplyScalar(0.7).getHex(), { roughness: 0.6, side: THREE.DoubleSide, transparent: true, opacity: 0.95 });
  const body = grp(g, 0, 1.6 * S, 0); sph(0.8 * S, skin, body, 0, 0, 0, 1, 0.95, 1.7, 22); sph(0.6 * S, bellyM, body, 0, -0.25 * S, 0.1 * S, 0.9, 0.7, 1.6);
  for (let i = 0; i < 6; i++) { const band = new THREE.Mesh(new THREE.TorusGeometry(0.5 * S, 0.03 * S, 6, 20, Math.PI), M(new THREE.Color(o.belly ?? 0xd8b060).multiplyScalar(0.8).getHex())); band.position.set(0, -0.38 * S, (-0.8 + i * 0.32) * S); band.rotation.set(Math.PI / 2, 0, Math.PI); band.scale.set(0.95, 1, 0.45); body.add(band); }
  // neck chain + head
  let par = grp(body, 0, 0.35 * S, 1.1 * S); par.rotation.x = 0.6; const neckJ = [];
  const NECK = o.neck ?? [0.1, -0.05, -0.12, -0.15, -0.2];   // S-curve (dragon1 fix: -0.12 on every joint cancelled the base tilt → giraffe neck, snout pointing at the sky)
  for (let i = 0; i < 5; i++) { const j = grp(par, 0, i ? 0.4 * S : 0, 0); j.rotation.x = NECK[i]; sph((0.36 - i * 0.04) * S, skin, j, 0, 0.2 * S, 0, 1, 1.15, 1.1); taper((0.36 - i * 0.04) * S, (0.32 - i * 0.04) * S, 0.42 * S, skin, j, 14); spike(j, 0.18 * S, -0.3 * S + i * 0.01 * S, 0.12 * S - i * 0.015 * S, hornM); neckJ.push(j); par = j; }
  const head = grp(par, 0, 0.5 * S, 0.05 * S); head.rotation.x = o.headPitch ?? 1.9;   // snout forward, slightly down (was 0.9 = snout up) sph(0.42 * S, skin, head, 0, 0.1 * S, 0, 1, 1, 1.1);
  const snout = taper(0.3 * S, 0.19 * S, 0.75 * S, skin, grp(head, 0, 0.2 * S, 0.06 * S), 12); snout.scale.z = 0.8; const jaw = grp(head, 0, 0.12 * S, -0.14 * S); const jm = taper(0.18 * S, 0.12 * S, 0.62 * S, skin, jaw, 10); jm.scale.z = 0.55;
  for (let i = 0; i < 6; i++) for (const s of [-1, 1]) { const tooth = new THREE.Mesh(new THREE.ConeGeometry(0.025 * S, 0.09 * S, 5), hornM); tooth.position.set(s * 0.13 * S, 0.3 * S + i * 0.07 * S, -0.06 * S); tooth.rotation.x = Math.PI / 2 + 1.3; jaw.add(tooth); }
  for (const s of [-1, 1]) { const e = eye(0.075 * S, { glow: 2.2, iris: o.eyes ?? 0xffb020 }); e.position.set(s * 0.25 * S, 0.2 * S, 0.14 * S); e.rotation.y = s * 0.9; head.add(e);
    const brow = sph(0.09 * S, skin, head, s * 0.22 * S, 0.24 * S, 0.22 * S, 1.4, 0.6, 0.8); brow.rotation.z = s * 0.4;
    const horn = grp(head, s * 0.2 * S, -0.1 * S, 0.12 * S); horn.rotation.set(-0.6, 0, s * 0.5); taper(0.09 * S, 0.01 * S, 0.7 * S, hornM, horn, 10); sph(0.03 * S, M(0x1a0808), head, s * 0.08 * S, 0.78 * S, 0.12 * S); }
  // spine spikes, wings, tail, legs
  for (let i = 0; i < 7; i++) spike(body, 0.25 * S - Math.abs(i - 3) * 0.02 * S, 0.75 * S, (0.9 - i * 0.3) * S, hornM);
  const wings = [-1, 1].map(s => { const w = grp(body, s * 0.55 * S, 0.55 * S, 0.3 * S); const span = (o.wingSpan ?? 3.2) * S;
    // outline in (x, back) metres: wrist joint, wing tip, scalloped trailing edge between finger bones
    const J = [s * span * 0.42, -span * 0.12], tips = [[s * span, span * 0.12], [s * span * 0.66, span * 0.42], [s * span * 0.36, span * 0.55]];
    const shape = new THREE.Shape(); shape.moveTo(0, 0); shape.lineTo(J[0], J[1]); shape.lineTo(tips[0][0], tips[0][1]);
    shape.quadraticCurveTo(s * span * 0.74, span * 0.2, tips[1][0], tips[1][1]); shape.quadraticCurveTo(s * span * 0.46, span * 0.38, tips[2][0], tips[2][1]); shape.quadraticCurveTo(s * span * 0.16, span * 0.36, 0, span * 0.42); shape.lineTo(0, 0);
    const mem = new THREE.Mesh(new THREE.ShapeGeometry(shape, 14), memM); mem.rotation.x = Math.PI / 2; w.add(mem);   // (x, y) → (x, 0, y): y = backward... mirrored below
    mem.scale.z = -1; mem.rotation.x = -Math.PI / 2;                                                                       // shape y (back) → world -z
    const bone = (a, b, r) => { const tube = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([new THREE.Vector3(a[0], 0.02, -a[1]), new THREE.Vector3((a[0] + b[0]) / 2, 0.06, -(a[1] + b[1]) / 2), new THREE.Vector3(b[0], 0.02, -b[1])]), 8, r, 6), skin); w.add(tube); };
    bone([0, 0], J, 0.07 * S); tips.forEach(tp => bone(J, tp, 0.035 * S)); sph(0.08 * S, skin, w, J[0], 0.02, -J[1]);
    return w; });
  const tail = grp(body, 0, 0.1 * S, -1.25 * S); tail.rotation.x = -1.9; const tj = []; par = tail;
  for (let i = 0; i < 7; i++) { const j = grp(par, 0, i ? 0.42 * S : 0, 0); j.rotation.x = 0.1; sph((0.34 - i * 0.045) * S, skin, j, 0, 0.21 * S, 0, 1, 1.4, 1); if (i < 6) spike(j, 0.13 * S - i * 0.015 * S, 0, -(0.3 - i * 0.04) * S, hornM, true); tj.push(j); par = j; }
  const spade = new THREE.Mesh(new THREE.ConeGeometry(0.2 * S, 0.45 * S, 4), skin); spade.scale.z = 0.25; spade.position.y = 0.55 * S; par.add(spade);
  const legs = []; for (const [x, z, back] of [[-0.5, 0.75, 0], [0.5, 0.75, 0], [-0.55, -0.7, 1], [0.55, -0.7, 1]]) { const p = grp(g, x * S, 1.45 * S, z * S); sph((back ? 0.38 : 0.3) * S, skin, p, 0, 0, 0, 0.9, 1.3, 1.1);
    const kn = grp(p, 0, -0.7 * S, back ? -0.15 * S : 0.1 * S); taper(0.14 * S, 0.2 * S, 0.72 * S, skin, grp(kn, 0, 0, 0), 10).position.y = 0.36 * S; taper(0.1 * S, 0.13 * S, 0.7 * S, skin, grp(kn, 0, -0.7 * S, 0), 10);
    for (const c of [-1, 0, 1]) { const cl = new THREE.Mesh(new THREE.ConeGeometry(0.04 * S, 0.18 * S, 5), hornM); cl.rotation.x = Math.PI / 2; cl.position.set(c * 0.08 * S, -0.68 * S, 0.17 * S); kn.add(cl); } sph(0.15 * S, skin, kn, 0, -0.66 * S, 0.05 * S, 1.2, 0.6, 1.4); legs.push({ p, kn }); }
  shadow(g); g.userData.head = head; g.userData.jaw = jaw; g.userData.mouth = head; g.userData.neck = neckJ;   // head local: +y = snout, +z = top of the head
  g.userData.update = (t, pos, yaw, dist = 0, mode = 'stand', k = 1) => { if (pos) g.position.copy(pos); if (yaw != null) g.rotation.y = yaw;
    const fly = mode === 'fly', flap = fly ? Math.sin(t * 5 + seed) : Math.sin(t * 0.8) * 0.08;
    wings.forEach((w, i) => { const s = i ? 1 : -1; w.rotation.z = s * (fly ? flap * 0.7 : 0.35 + Math.sin(t * 0.8) * 0.05); w.rotation.y = fly ? 0 : s * 0.25; });
    tj.forEach((j, i) => { j.rotation.z = Math.sin(t * 1.8 - i * 0.5 + seed) * 0.08; }); neckJ.forEach((j, i) => { j.rotation.z = Math.sin(t * 0.9 - i * 0.4 + seed) * 0.03; });
    jaw.rotation.x = mode === 'roar' ? -0.55 * k : Math.max(0, Math.sin(t * 0.5)) * 0.06;
    legs.forEach((l, i) => { l.p.rotation.x = fly ? 0.7 : mode === 'walk' ? Math.sin(dist * 1.6 + [0, Math.PI, Math.PI, 0][i]) * 0.35 : 0; });
    body.position.y = 1.6 * S + (fly ? Math.sin(t * 5 + seed - 0.6) * 0.15 * S : Math.sin(t * 1.2) * 0.02 * S); };
  g.userData.update(0); return g; }
const V0 = () => new THREE.Vector3();
function spike(p, h, y, z, m, back = false) { const s = new THREE.Mesh(new THREE.ConeGeometry(h * 0.4, h, 6), m); s.position.set(0, y, z); s.rotation.x = back ? -0.9 : -0.35; s.scale.x = 0.5; p.add(s); return s; }
function scaleTex(color, seed) { const r = rng(seed), c = new THREE.Color(color); const t = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#' + c.clone().multiplyScalar(0.6).getHexString(); g.fillRect(0, 0, w, h);
  for (let row = 0; row < 16; row++) for (let i = 0; i < 17; i++) { const x = i * 16 + (row % 2) * 8, y = row * 16; g.fillStyle = '#' + c.clone().multiplyScalar(0.85 + r() * 0.3).getHexString(); g.beginPath(); g.arc(x, y, 9, 0, Math.PI); g.fill(); g.strokeStyle = 'rgba(0,0,0,0.3)'; g.stroke(); } });
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(3, 3); return t; }

// ======================= GHOST =======================
export function ghost(o = {}) { const S = o.scale ?? 1, seed = o.seed ?? 1, col = o.color ?? 0xdce8ff, g = new THREE.Group();
  const pts = []; for (let i = 0; i <= 20; i++) { const u = i / 20; pts.push(new THREE.Vector2((u < 0.35 ? Math.sin(u / 0.35 * Math.PI / 2) * 0.45 : 0.45 + (u - 0.35) * 0.35) * S, (1 - u) * 1.9 * S)); }
  const geo = new THREE.LatheGeometry(pts, 40); const base = geo.attributes.position.array.slice();
  const m = new THREE.MeshStandardMaterial({ color: col, emissive: col, emissiveIntensity: o.glow ?? 0.55, transparent: true, opacity: 0.82, roughness: 0.6, side: THREE.DoubleSide, depthWrite: false });
  const sheet = new THREE.Mesh(geo, m); sheet.position.y = 0.2 * S; g.add(sheet); const holeM = new THREE.MeshBasicMaterial({ color: 0x0a0a18 });
  for (const s of [-1, 1]) { const e = sph(0.08 * S, holeM, g, s * 0.15 * S, 1.65 * S, 0.37 * S, 0.8, 1.3, 0.4); } const mouth = sph(0.07 * S, holeM, g, 0, 1.42 * S, 0.42 * S, 1, 1.4, 0.4);
  const arms = [-1, 1].map(s => { const a = grp(g, s * 0.45 * S, 1.3 * S, 0.1 * S); const t2 = taper(0.1 * S, 0.03 * S, 0.55 * S, m, a, 10); a.rotation.z = -s * 2.2; return a; });
  const light = new THREE.PointLight(col, (o.glow ?? 0.55) * 4, 6 * S, 1.6); light.position.y = 1.2 * S; g.add(light); g.traverse(c => { c.userData.noBlock = true; });
  g.userData.update = (t, pos, yaw, dist = 0, mode = 'float', k = 1) => { if (pos) g.position.copy(pos); if (yaw != null) g.rotation.y = yaw; const p = geo.attributes.position.array;
    for (let i = 0; i < p.length; i += 3) { const y = base[i + 1], hem = Math.max(0, 1 - y / (0.9 * S)); const a = Math.atan2(base[i + 2], base[i]); const w = Math.sin(a * 6 + t * 3 + seed) * 0.08 * S * hem; p[i] = base[i] * (1 + w / S); p[i + 2] = base[i + 2] * (1 + w / S); p[i + 1] = y + Math.sin(a * 6 + t * 3) * 0.06 * S * hem; }
    geo.attributes.position.needsUpdate = true; sheet.position.y = 0.2 * S + Math.sin(t * 1.6 + seed) * 0.12 * S; arms.forEach((a, i) => { a.rotation.x = Math.sin(t * 1.3 + i) * 0.25 + (mode === 'boo' ? -1.2 * k : 0); a.position.y = 1.3 * S + Math.sin(t * 1.6 + seed) * 0.12 * S; });
    mouth.scale.y = mode === 'boo' ? 2.4 * k + 1.4 : 1.4; };
  g.userData.update(0); return g; }

// ======================= TROLL =======================
export function troll(o = {}) { const S = o.scale ?? 1.6, seed = o.seed ?? 1, g = new THREE.Group(), col = o.color ?? 0x6a8a5a, r = rng(seed);
  const skin = new THREE.MeshStandardMaterial({ color: 0xffffff, map: furTex(col, seed, 3, 500), roughness: 0.8 }), cloth = M(o.cloth ?? 0x6a4a2a, { roughness: 0.95 }), tusk = M(0xf0e8d0, { roughness: 0.4 });
  const body = grp(g, 0, 1.25 * S, 0); { const tor = new THREE.Mesh(new THREE.CylinderGeometry(0.62 * S, 0.45 * S, 1.0 * S, 7), skin); tor.position.y = 0.3 * S; tor.scale.z = 0.62; body.add(tor); const hip = new THREE.Mesh(new THREE.CylinderGeometry(0.46 * S, 0.42 * S, 0.4 * S, 7), cloth); hip.position.y = -0.32 * S; hip.scale.z = 0.66; body.add(hip); sph(0.3 * S, skin, body, 0, 0.42 * S, 0.12 * S, 1.3, 0.8, 0.7); }
  const head = grp(body, 0, 0.82 * S, 0.3 * S); sph(0.3 * S, skin, head, 0, 0.1 * S, 0, 1.0, 0.95, 1.0); sph(0.1 * S, skin, head, 0, 0.06 * S, 0.29 * S, 0.9, 1.2, 1.0);
  sph(0.18 * S, skin, head, 0, -0.08 * S, 0.17 * S, 1.3, 0.7, 0.9); const jaw = grp(head, 0, -0.08 * S, 0.05 * S); sph(0.2 * S, skin, jaw, 0, -0.06 * S, 0.12 * S, 1.3, 0.6, 1.0);
  for (const s of [-1, 1]) { const tk = new THREE.Mesh(new THREE.ConeGeometry(0.035 * S, 0.14 * S, 6), tusk); tk.position.set(s * 0.11 * S, 0.02 * S, 0.27 * S); tk.rotation.set(-0.3, 0, -s * 0.2); jaw.add(tk);
    const e = eye(0.05 * S, { glow: o.eyes != null ? 1.5 : 0, iris: o.eyes ?? 0xd8a020 }); e.position.set(s * 0.11 * S, 0.17 * S, 0.24 * S); head.add(e); sph(0.07 * S, skin, head, s * 0.11 * S, 0.24 * S, 0.24 * S, 1.3, 0.4, 0.6);
    const ear = new THREE.Mesh(new THREE.ConeGeometry(0.07 * S, 0.28 * S, 6), skin); ear.position.set(s * 0.32 * S, 0.12 * S, 0); ear.rotation.z = -s * 1.2; ear.scale.z = 0.4; head.add(ear); }
  for (let i = 0; i < 8; i++) sph(0.025 * S, M(new THREE.Color(col).multiplyScalar(0.7).getHex()), body, (r() - 0.5) * 0.9 * S, r() * 0.8 * S, 0.42 * S, 1, 1, 0.6);
  const arms = [-1, 1].map(s => { const a = grp(body, s * 0.62 * S, 0.55 * S, 0); sph(0.22 * S, skin, a, 0, 0, 0); const up = grp(a, 0, 0, 0); up.rotation.x = Math.PI; taper(0.18 * S, 0.14 * S, 0.65 * S, skin, up, 10);
    const el = grp(a, 0, -0.65 * S, 0); taper(0.16 * S, 0.12 * S, 0.6 * S, skin, grp(el, 0, 0, 0), 10).parent.rotation.x = Math.PI; sph(0.17 * S, skin, el, 0, -0.66 * S, 0.02 * S, 1, 0.9, 1.1); return { a, el }; });
  const club = grp(arms[1].el, 0, -0.7 * S, 0.05 * S); club.rotation.x = 1.3; taper(0.05 * S, 0.12 * S, 1.1 * S, M(0x6a4a2a, { roughness: 0.9 }), club, 10);
  const legs = [-1, 1].map(s => { const p = grp(g, s * 0.3 * S, 0.95 * S, 0); const l = grp(p, 0, 0, 0); l.rotation.x = Math.PI; taper(0.2 * S, 0.15 * S, 0.9 * S, skin, l, 10); sph(0.2 * S, skin, p, 0, -0.9 * S, 0.1 * S, 1.1, 0.55, 1.6); return p; });
  shadow(g); g.userData.head = head;
  g.userData.update = (t, pos, yaw, dist = 0, mode = 'stand', k = 1) => { if (pos) g.position.copy(pos); if (yaw != null) g.rotation.y = yaw; const ph = dist / (1.2 * S) * Math.PI * 2;
    if (mode === 'walk') { legs.forEach((l, i) => l.rotation.x = Math.sin(ph + i * Math.PI) * 0.5); arms.forEach((a, i) => a.a.rotation.x = -Math.sin(ph + i * Math.PI) * 0.4); body.position.y = 1.25 * S + Math.abs(Math.sin(ph)) * 0.06 * S; body.rotation.z = Math.sin(ph) * 0.06; }
    else if (mode === 'smash') { arms[1].a.rotation.x = -2.8 * (1 - k) + 0.3 * k; body.rotation.x = 0.3 * k; jaw.rotation.x = 0.3; }
    else { legs.forEach(l => l.rotation.x = 0); arms.forEach((a, i) => a.a.rotation.x = Math.sin(t * 1.1 + i) * 0.06); body.position.y = 1.25 * S + Math.sin(t * 1.3) * 0.015 * S; body.rotation.set(0, 0, 0); }
    jaw.rotation.x = mode === 'roar' ? 0.4 * k : jaw.rotation.x * 0.9; head.rotation.y = Math.sin(t * 0.5 + seed) * 0.15; };
  g.userData.update(0); return g; }

// ======================= CUTE DRAGON (dragon1 v2, from the user's ChatGPT reference sheet) =======================
// Chibi proportions: big round head (≈ body size), short rounded snout with nostrils, big green eyes with lids + shine,
// brown brows, wide smile + jaw that opens (mouth + tongue inside), cream horns, small back spikes, stubby legs with cream claws,
// small bat wings, spiky tail, yellow belly with plates. Options: apron, hat ('chef'), colours. Front = +z, head local: +z = snout, +y = up.
// userData: head, neck (tilt: rotation.x < 0 lifts the chin), jaw (rotation.x > 0 opens), hat, snoutTip / headTop (head-local Vector3),
//           setFace({ blink 0..1, squint 0..1, brow -1 (worried) .. 1 (angry), smile 0..1 }), update(t, pos, yaw, dist, mode, k)
export function cuteDragon(o = {}) { const S = o.scale ?? 1, g = new THREE.Group(), seed = o.seed ?? 3;
  const skinC = o.color ?? 0xf08a2a, bellyC = o.belly ?? 0xf6c45a, hornC = 0xf0dcb0, browC = 0x7a4420;
  const skin = new THREE.MeshStandardMaterial({ color: 0xffffff, map: softScaleTex(skinC, seed), roughness: 0.5 }), muzzle = new THREE.MeshStandardMaterial({ color: 0xffffff, map: softScaleTex(o.muzzle ?? 0xf7a547, seed + 1), roughness: 0.5 }), belly = M(bellyC, { roughness: 0.55 }), horn = M(hornC, { roughness: 0.45 });
  const root = grp(g); root.scale.setScalar(S);
  // body + belly
  const body = grp(root, 0, 0, 0); sph(0.72, skin, body, 0, 0.95, -0.15, 1, 0.92, 1.25, 28); sph(0.5, belly, body, 0, 1.0, 0.42, 1, 1.25, 0.72, 24);
  for (let i = 0; i < 5; i++) { const b = new THREE.Mesh(new THREE.TorusGeometry(0.42 - Math.abs(i - 2) * 0.04, 0.012, 6, 24, Math.PI), M(new THREE.Color(bellyC).multiplyScalar(0.85).getHex())); b.position.set(0, 0.62 + i * 0.17, 0.7 - Math.abs(i - 2) * 0.02); b.rotation.set(0, 0, Math.PI); b.scale.set(1, 0.5, 1); b.rotation.x = -0.25; body.add(b); }
  // neck
  const neckBase = grp(root, 0, 1.35, 0.32); sph(0.36, skin, neckBase, 0, 0.25, 0, 1, 1.3, 0.95, 20); sph(0.26, belly, neckBase, 0, 0.22, 0.18, 1, 1.35, 0.7, 18);
  const neck = grp(neckBase, 0, 0.55, 0.05);
  // head
  const head = grp(neck, 0, 0.42, 0.08); sph(0.62, skin, head, 0, 0, 0, 1.05, 0.95, 0.95, 32);
  sph(0.44, muzzle, head, 0, -0.2, 0.42, 0.98, 0.7, 0.85, 26);                               // snout (upper)
  for (const s of [-1, 1]) { sph(0.045, M(0x6a2a10), head, s * 0.13, -0.08, 0.78, 1, 0.8, 0.6, 10); sph(0.2, muzzle, head, s * 0.36, -0.18, 0.3, 1, 0.9, 1, 16); }   // nostrils, cheeks
  const inner = sph(0.3, M(0x6a1020, { roughness: 0.8 }), head, 0, -0.45, 0.5, 1.0, 0.3, 0.75, 18);   // mouth inside: grows with the jaw opening (onBeforeRender reads jaw.rotation.x)
  const tongue = sph(0.15, M(0xe86a7a, { roughness: 0.6 }), head, 0, -0.5, 0.6, 1, 0.3, 0.9, 14);
  const smileCurve = new THREE.CatmullRomCurve3([[-0.42, -0.16, 0.46], [-0.3, -0.3, 0.66], [0, -0.37, 0.79], [0.3, -0.3, 0.66], [0.42, -0.16, 0.46]].map(p => new THREE.Vector3(...p)));
  const smile = new THREE.Mesh(new THREE.TubeGeometry(smileCurve, 30, 0.026, 6), M(0x5a2a12)); head.add(smile);
  const jaw = grp(head, 0, -0.3, 0.15); sph(0.36, belly, jaw, 0, -0.08, 0.3, 1.05, 0.45, 0.85, 22);   // chin
  const openK = () => Math.max(0, Math.min(1, jaw.rotation.x / 0.45));
  inner.onBeforeRender = () => { const k = openK(); inner.scale.y = 0.05 + 1.15 * k; inner.position.y = -0.4 - 0.1 * k; };
  tongue.onBeforeRender = () => { const k = openK(); tongue.scale.y = 0.3 + 0.4 * k; tongue.position.y = -0.46 - 0.14 * k; };
  // eyes: white, green iris, pupil, shine; lids (skin) close from the top; brows
  const lids = [], brows = [];
  for (const s of [-1, 1]) { const e = grp(head, s * 0.25, 0.1, 0.46); e.rotation.y = s * 0.28;
    sph(0.17, M(0xffffff, { roughness: 0.2 }), e, 0, 0, 0, 1, 1.12, 0.75, 22);
    const iris = new THREE.Mesh(new THREE.CircleGeometry(0.105, 24), M(0x3a9a3a, { roughness: 0.3 })); iris.position.z = 0.13; e.add(iris);
    const pup = new THREE.Mesh(new THREE.CircleGeometry(0.055, 20), M(0x0a0a0a)); pup.position.z = 0.132; e.add(pup);
    const sh = new THREE.Mesh(new THREE.CircleGeometry(0.03, 12), new THREE.MeshBasicMaterial({ color: 0xffffff })); sh.position.set(0.03 * s, 0.04, 0.134); e.add(sh);
    const lid = new THREE.Mesh(new THREE.SphereGeometry(0.182, 22, 12, 0, Math.PI * 2, 0, Math.PI / 2), skin); lid.scale.set(1, 1.12, 0.8); e.add(lid); lids.push(lid);
    const br = new THREE.Mesh(new THREE.CapsuleGeometry(0.03, 0.2, 4, 8), M(browC)); br.rotation.z = Math.PI / 2; br.position.set(0, 0.26, 0.06); e.add(br); brows.push(br); }
  // horns + head spikes
  for (const s of [-1, 1]) { const h = grp(head, s * 0.38, 0.42, -0.15); h.rotation.set(-0.35, 0, -s * 0.45); taper(0.1, 0.03, 0.32, horn, h, 12); }
  for (let i = 0; i < 3; i++) { const sp = new THREE.Mesh(new THREE.ConeGeometry(0.07, 0.17, 8), skin); sp.position.set(0, 0.38 - i * 0.28, -0.58 + i * 0.03); sp.rotation.x = -1.2 - i * 0.3; head.add(sp); }
  // back spikes + wings
  for (let i = 0; i < 4; i++) { const sp = new THREE.Mesh(new THREE.ConeGeometry(0.09, 0.2, 8), skin); sp.position.set(0, 1.58 - i * 0.12, -0.25 - i * 0.28); sp.rotation.x = -0.6; root.add(sp); }
  const memM = M(o.wing ?? 0xf6a84a, { side: THREE.DoubleSide, roughness: 0.6 });
  const wings = [-1, 1].map(s => { const w = grp(root, s * 0.42, 1.5, -0.2); const sh = new THREE.Shape(); sh.moveTo(0, 0); sh.lineTo(s * 0.55, 0.45); sh.lineTo(s * 0.95, 0.2);
    sh.quadraticCurveTo(s * 0.78, 0.02, s * 0.72, -0.28); sh.quadraticCurveTo(s * 0.52, -0.12, s * 0.4, -0.38); sh.quadraticCurveTo(s * 0.22, -0.18, 0, -0.25); sh.lineTo(0, 0);
    const m = new THREE.Mesh(new THREE.ShapeGeometry(sh, 10), memM); m.rotation.y = s * -0.5; w.add(m);
    const bone = new THREE.Mesh(new THREE.CapsuleGeometry(0.035, 0.6, 4, 8), skin); bone.position.set(s * 0.26, 0.22, 0); bone.rotation.z = -s * 0.9; m.add(bone); return w; });
  // legs: stubby with cream claws
  const legs = [[-0.36, 0.42, 0.24], [0.36, 0.42, 0.24], [-0.48, -0.55, 0.3], [0.48, -0.55, 0.3]].map(([x, z, r]) => { const p = grp(root, x, 0.62, z); const l = sph(r, skin, p, 0, -0.2, 0, 1, 1.5, 1.1, 18);
    sph(0.2, skin, p, 0, -0.55, 0.06, 1.1, 0.55, 1.35, 16); for (const c of [-1, 0, 1]) sph(0.05, horn, p, c * 0.09, -0.6, 0.3, 1, 0.8, 1, 10); return p; });
  // tail
  const tail = grp(root, 0, 0.75, -1.0); const tj = []; let par = tail;
  for (let i = 0; i < 6; i++) { const j = grp(par, 0, -0.04, i ? -0.26 : 0); sph(0.3 - i * 0.042, skin, j, 0, 0, 0, 1, 0.9, 1.2, 16); const sp = new THREE.Mesh(new THREE.ConeGeometry(0.06 - i * 0.006, 0.15, 8), skin); sp.position.set(0, 0.26 - i * 0.035, 0); sp.rotation.x = -0.5; j.add(sp); tj.push(j); par = j; }
  const tip = new THREE.Mesh(new THREE.ConeGeometry(0.14, 0.3, 4), skin); tip.rotation.x = -Math.PI / 2; tip.scale.y = 0.4; tip.position.z = -0.25; par.add(tip);
  // apron + chef hat
  if (o.apron !== false) { const ap = new THREE.Mesh(new THREE.CylinderGeometry(0.8, 0.86, 0.78, 28, 1, true, -0.8, 1.6), M(0xf6f0e2, { side: THREE.DoubleSide, roughness: 0.9 })); ap.position.set(0, 0.92, 0.02); body.add(ap);
    const strap = new THREE.Mesh(new THREE.TorusGeometry(0.33, 0.025, 6, 24), M(0xf6f0e2)); strap.position.set(0, 0.25, 0.05); strap.rotation.x = Math.PI / 2 - 0.3; neckBase.add(strap);
    const pocket = new THREE.Mesh(new THREE.PlaneGeometry(0.3, 0.2), M(0xe8e0cc, { side: THREE.DoubleSide })); pocket.position.set(0, 0.8, 0.885); body.add(pocket); }
  const hat = grp(head, 0, 0.5, -0.05); { const hm = M(0xf8f2e6, { roughness: 0.9 }); const band = new THREE.Mesh(new THREE.CylinderGeometry(0.4, 0.42, 0.34, 28), hm); band.position.y = 0.12; hat.add(band);
    sph(0.36, hm, hat, 0, 0.5, 0, 1, 0.8, 1, 18); for (let i = 0; i < 7; i++) { const a = i / 7 * Math.PI * 2; sph(0.24, hm, hat, Math.cos(a) * 0.3, 0.42, Math.sin(a) * 0.3, 1, 0.9, 1, 14); } }
  hat.visible = o.hat === 'chef';
  shadow(g);
  let face = { blink: 0, squint: 0, brow: 0, smile: 1 };
  const setFace = f => { face = { ...face, ...f }; const close = Math.max(face.blink, face.squint);
    lids.forEach(l => { l.rotation.x = -1.7 + close * 2.35; }); brows.forEach((b, i) => { const s = i ? 1 : -1; b.rotation.z = Math.PI / 2 + s * face.brow * 0.35; b.position.y = 0.26 - face.squint * 0.05 + (face.brow < 0 ? -face.brow * 0.04 : 0); });
    smile.scale.set(1, 0.6 + 0.4 * face.smile, 1); };
  g.userData = { head, neck, jaw, hat, setFace, snoutTip: new THREE.Vector3(0, -0.22, 0.86), headTop: new THREE.Vector3(0, 0.62, 0), scale: S };
  g.userData.update = (t, pos, yaw, dist = 0, mode = 'stand', k = 1) => { if (pos) g.position.copy(pos); if (yaw != null) g.rotation.y = yaw;
    body.position.y = Math.sin(t * 2.2) * 0.012; neckBase.rotation.x = Math.sin(t * 1.1 + 1) * 0.03;
    wings.forEach((w, i) => { const s = i ? 1 : -1; w.rotation.z = s * (0.15 + Math.sin(t * 2 + i) * 0.06); w.rotation.y = s * 0.3; });
    tj.forEach((j, i) => { j.rotation.y = Math.sin(t * 2.2 - i * 0.6 + seed) * 0.12; j.rotation.x = 0.06; });
    legs.forEach((l, i) => { l.rotation.x = mode === 'walk' ? Math.sin(dist * 3 + [0, Math.PI, Math.PI, 0][i]) * 0.45 : 0; });
    const bl = ((t + seed * 0.7) % 3.7) < 0.14 ? 1 : 0; setFace({ blink: bl }); jaw.rotation.x = 0; };
  setFace({}); g.userData.update(0); return g; }

// soft, small scales (cuteDragon): the base colour with faint lighter arcs — reads as smooth skin from afar, scaly up close
function softScaleTex(color, seed) { const r = rng(seed), c = new THREE.Color(color); const t = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#' + c.getHexString(); g.fillRect(0, 0, w, h);
  for (let row = 0; row < 22; row++) for (let i = 0; i < 23; i++) { const x = i * 12 + (row % 2) * 6, y = row * 12; g.strokeStyle = `rgba(${r() < 0.5 ? '120,40,0' : '255,220,160'},0.16)`; g.lineWidth = 1.5; g.beginPath(); g.arc(x, y, 6, 0.1, Math.PI - 0.1); g.stroke(); } });
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(4, 4); return t; }

// ======================= REALISTIC LOW-POLY DRAGONS (style study 2026-11-30: faceted game-model look, own designs) =======================
// westernDragon(o) — four legs (digitigrade hind legs), S-curved neck with cream plates + side frill, horned wedge head with teeth,
//                    big membrane wings with finger bones, long tail with a spike row and an end fin. Front = +z.
// dragonKin(o)     — upright dragon humanoid: digitigrade legs, plated chest, clawed hands, dragon head, small wings, tail, optional armour + sword.
// Both: flat-shaded low-poly materials, feet auto-placed on y = 0, userData.head / jaw (rotation.x > 0 opens) / update(t, pos, yaw, dist, mode, k).
const flatM = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.62, flatShading: true, ...o });
const lowp = (r, m, p, x = 0, y = 0, z = 0, sx = 1, sy = 1, sz = 1, det = 1) => { const s = new THREE.Mesh(new THREE.IcosahedronGeometry(r, det), m); s.position.set(x, y, z); s.scale.set(sx, sy, sz); if (p) p.add(s); return s; };
// limb segment hanging from the group origin along -y; the next joint goes at y = -len
const seg = (p, len, r1, r2, m, sides = 6) => { const c = new THREE.Mesh(new THREE.CylinderGeometry(r1, r2, len, sides), m); c.position.y = -len / 2; p.add(c); return c; };
const cone = (p, r, h, m, x, y, z, rx = 0, ry = 0, rz = 0, sides = 5, flat = 1) => { const c = new THREE.Mesh(new THREE.ConeGeometry(r, h, sides), m); c.position.set(x, y, z); c.rotation.set(rx, ry, rz); c.scale.z = flat; p.add(c); return c; };
function dragonMats(o) { const gl = o.glow != null ? { emissive: o.glow, emissiveIntensity: 0.55 } : {};   // glow: emissive accents (shadow dragon stays readable in the dark)
  return { skin: flatM(o.color ?? 0xa8302c, o.glow != null ? { roughness: 0.38, metalness: 0.25 } : {}), plate: flatM(o.belly ?? 0xd8c39a, gl), horn: flatM(o.horn ?? 0xe6d8b8, { roughness: 0.45 }), claw: flatM(0x1c1616, { roughness: 0.4 }),
  wing: flatM(o.wing ?? 0xcdb38a, { side: THREE.DoubleSide, roughness: 0.75 }), frill: flatM(o.frill ?? o.wing ?? 0xd8c39a, { side: THREE.DoubleSide, roughness: 0.75, ...gl }), eye: new THREE.MeshBasicMaterial({ color: new THREE.Color(o.eyes ?? 0x40e0ff).multiplyScalar(1.6) }), eyeColor: o.eyes ?? 0x40e0ff, dark: flatM(0x2a0a0a) }; }
// head: local +z = snout, +y = up; ~1.2 long at hs = 1
function dragonHead(p, m, hs = 1, ho = {}) { const head = grp(p); const H = grp(head); H.scale.setScalar(hs);
  lowp(0.32, m.skin, H, 0, 0.05, 0, 1.0, 0.85, 1.2);                                                                  // skull
  const sn = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.21, 0.78, 6), m.skin); sn.rotation.x = Math.PI / 2; sn.position.set(0, 0.0, 0.48); sn.scale.set(1.15, 1, 0.72); H.add(sn);   // snout (wedge)
  for (const s of [-1, 1]) { lowp(0.03, m.dark, H, s * 0.07, 0.07, 0.84, 1, 0.7, 1, 0);                               // nostrils
    const brow = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.06, 0.32), m.skin); brow.position.set(s * 0.15, 0.2, 0.2); brow.rotation.set(0.15, s * 0.3, s * -0.35); H.add(brow);
    lowp(0.07, m.eye, H, s * 0.215, 0.085, 0.29, 0.85, 0.6, 1.2, 1);                                                    // glowing eye (unlit, bigger, in front of the brow)
    const halo = new THREE.Sprite(eyeGlowMat(m.eyeColor)); halo.scale.setScalar(0.42); halo.position.set(s * 0.24, 0.085, 0.32); H.add(halo);
    const pu = new THREE.Mesh(new THREE.BoxGeometry(0.012, 0.06, 0.02), m.dark); pu.position.set(s * 0.205, 0.12, 0.25); pu.rotation.y = s * 0.9; H.add(pu);
    for (let i = 0; i < 5; i++) cone(H, 0.022, 0.08, m.horn, s * (0.12 - i * 0.008), -0.1, 0.78 - i * 0.12, Math.PI, 0, 0, 4);   // upper teeth
    // main horns: curve back + up
    let hp = grp(H, s * 0.17, 0.22, -0.12); hp.rotation.set(-0.9, s * 0.25, s * -0.25); for (let i = 0; i < 4; i++) { const r0 = 0.075 - i * 0.016; const c = seg(hp, 0.24, r0 * 0.75, r0, m.horn, 5); c.rotation.x = Math.PI; c.position.y = 0.12; const n = grp(hp, 0, 0.24, 0); n.rotation.x = -0.32; hp = n; }
    cone(hp, 0.02, 0.12, m.horn, 0, 0.05, 0, 0, 0, 0, 4);
    for (let k = 0; k < 2; k++) cone(H, 0.04, 0.32 - k * 0.08, m.horn, s * (0.24 + k * 0.03), 0.02 - k * 0.14, -0.2 - k * 0.04, -1.9, 0, s * -0.5, 4);   // cheek horns
  }
  if (ho.frill !== false) { const tips = [], ctr = new THREE.Vector3(0, 0.02, -0.3), Z = new THREE.Vector3(0, 0, 1), n = ho.frillSpines ?? 9;   // webbed frill: spines + membrane between them
    for (let i = 0; i < n; i++) { const a = -1.75 + i * (3.5 / (n - 1)), h = (ho.frillSize ?? 0.55) - Math.abs(i - (n - 1) / 2) * 0.035; const f = grp(H, 0, 0.02, -0.22); f.rotation.z = a; cone(f, 0.035, h, m.horn, 0, 0.3, -0.12, -0.7, 0, 0, 4, 0.5);
      tips.push(new THREE.Vector3(0, 0.3 + 0.765 * h / 2, -0.12 - 0.644 * h / 2).applyAxisAngle(Z, a).add(new THREE.Vector3(0, 0.02, -0.22))); }
    const tri = []; for (let i = 0; i < tips.length - 1; i++) { const mid = tips[i].clone().lerp(tips[i + 1], 0.5).lerp(ctr, 0.28); tri.push(ctr, tips[i], mid, ctr, mid, tips[i + 1]); }
    const fg = new THREE.BufferGeometry().setFromPoints(tri); fg.computeVertexNormals(); H.add(new THREE.Mesh(fg, m.frill || m.plate)); }
  if (ho.whiskers) for (const s of [-1, 1]) { const c = new THREE.CatmullRomCurve3([[s * 0.1, -0.02, 0.8], [s * 0.4, -0.05, 0.75], [s * 0.75, -0.25, 0.5], [s * 0.95, -0.55, 0.2]].map(v => new THREE.Vector3(...v)));
    H.add(new THREE.Mesh(new THREE.TubeGeometry(c, 16, 0.018, 5), m.horn)); }
  const jaw = grp(H, 0, -0.12, 0.08); const jm = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.16, 0.7, 5), m.skin); jm.rotation.x = Math.PI / 2; jm.position.set(0, -0.03, 0.36); jm.scale.set(1.15, 1, 0.6); jaw.add(jm);
  const jp = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.03, 0.55), m.plate); jp.position.set(0, -0.08, 0.34); jaw.add(jp);
  for (const s of [-1, 1]) for (let i = 0; i < 4; i++) cone(jaw, 0.02, 0.07, m.horn, s * (0.1 - i * 0.008), 0.03, 0.64 - i * 0.13, 0, 0, 0, 4);
  const mouth = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.02, 0.6), flatM(0x5a0a12)); mouth.position.set(0, -0.08, 0.42); H.add(mouth);
  for (const s of [-1, 1]) cone(jaw, 0.03, 0.18, m.horn, s * 0.08, -0.08, 0.0, -2.2, 0, 0, 4);   // chin spikes
  head.userData = { jaw, snoutTip: new THREE.Vector3(0, 0, 0.88 * hs) }; return head; }
// membrane wing in the local XZ plane (x outward, z forward); rotate the group about z to raise / flap
function dragonWing(p, m, s, ws = 1) { const w = grp(p); const W = grp(w); W.scale.set(s * ws, ws, ws);
  const P = { sh: [0, 0, 0], el: [0.8, 0.12, 0.35], wr: [1.5, 0.25, 0.6], f1: [3.1, 0.05, -0.3], f2: [2.75, 0, -1.45], f3: [2.0, 0, -2.2], f4: [1.05, 0, -2.5], at: [0.05, 0, -1.6] };
  const V = k => new THREE.Vector3(...P[k]); const mid = (a, b) => V(a).lerp(V(b), 0.5).lerp(V('wr'), 0.22);
  const tris = []; const T = (a, b, c) => tris.push(a, b, c);
  T(V('sh'), V('el'), V('wr')); const tips = ['f1', 'f2', 'f3', 'f4', 'at'];
  for (let i = 0; i < tips.length - 1; i++) { const mm = mid(tips[i], tips[i + 1]); T(V('wr'), V(tips[i]), mm); T(V('wr'), mm, V(tips[i + 1])); }
  T(V('wr'), V('at'), V('sh'));
  const gm = new THREE.BufferGeometry().setFromPoints(tris); gm.computeVertexNormals(); W.add(new THREE.Mesh(gm, m.wing));
  const bone = (a, b, r) => { const A = V(a), B = V(b), d = B.clone().sub(A); const c = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.7, r, d.length(), 5), m.skin); c.position.copy(A).add(B).multiplyScalar(0.5); c.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()); W.add(c); };
  bone('sh', 'el', 0.09); bone('el', 'wr', 0.07); ['f1', 'f2', 'f3', 'f4'].forEach((f, i) => bone('wr', f, 0.04 - i * 0.004)); cone(W, 0.04, 0.2, m.claw, ...P.wr.map((v, i) => i === 2 ? v + 0.12 : v), Math.PI / 2, 0, 0, 4);
  return w; }
function dragonTail(p, m, n, len, r0, o = {}) { const tj = []; let par = p;
  for (let i = 0; i < n; i++) { const u = i / n, r = r0 * (1 - u * 0.88); const j = grp(par, 0, 0, i ? -len : 0); j.rotation.x = i ? (o.droop ?? 0.06) : 0; lowp(r, m.skin, j, 0, 0, -len / 2, 1, 0.95, len / r * 0.8);
    cone(j, r * 0.35 + 0.02, r * 0.9 + 0.08, i % 2 ? m.plate : m.skin, 0, r * 0.95, -len / 2, -0.7, 0, 0, 4, 0.4);
    const pl = new THREE.Mesh(new THREE.BoxGeometry(r * 1.2, 0.03, len * 0.9), m.plate); pl.position.set(0, -r * 0.9, -len / 2); j.add(pl); tj.push(j); par = j; }
  for (let k = 0; k < 5; k++) cone(par, 0.05, 0.5, m.plate, 0, 0, -len, -Math.PI / 2 + (k - 2) * 0.35, 0, 0, 4, 0.3);   // end fin
  return tj; }
const ground = (g, root) => { g.updateMatrixWorld(true); const b = new THREE.Box3().setFromObject(root); root.position.y -= b.min.y - g.position.y; };

export function westernDragon(o = {}) { const S = o.scale ?? 1, g = new THREE.Group(), m = dragonMats(o), seed = o.seed ?? 4, age = o.age ?? 1, wyv = !!o.wyvern;
  const root = grp(g); root.scale.setScalar(S); const body = grp(root, 0, 1.55, 0);
  lowp(0.75, m.skin, body, 0, 0.1, 0.55, 0.85, 0.92, 1.05); lowp(0.66, m.skin, body, 0, 0, -0.35, 0.82, 0.85, 1.1); lowp(0.58, m.skin, body, 0, 0.05, -1.1, 0.85, 0.85, 0.95);
  for (let i = 0; i < 8; i++) { const pl = new THREE.Mesh(new THREE.BoxGeometry(0.62 - Math.abs(i - 3) * 0.04, 0.06, 0.34), m.plate); pl.position.set(0, -0.62 + Math.abs(i - 3.5) * 0.03, 1.05 - i * 0.28); pl.rotation.x = 0.12; body.add(pl); }
  for (let i = 0; i < 9; i++) cone(body, 0.07, 0.3, i % 2 ? m.plate : m.skin, 0, 0.78 - Math.abs(i - 3) * 0.03, 0.9 - i * 0.27, -0.6, 0, 0, 4, 0.45);   // dorsal spikes
  // neck (S-curve) with front plates + side frill spikes
  const nb = grp(body, 0, 0.35, 1.0); nb.rotation.x = 0.6; const neck = []; let par = nb;
  const nL = 0.34 * (0.45 + 0.55 * age); for (let i = 0; i < 6; i++) { const j = grp(par, 0, i ? nL : 0, 0); j.rotation.x = [0, -0.06, -0.12, -0.16, -0.14, -0.02][i]; const r = 0.36 - i * 0.03; lowp(r, m.skin, j, 0, 0.17, 0, 0.95, 1.15, 1.0);
    const pl = new THREE.Mesh(new THREE.BoxGeometry(r * 1.1, 0.3, 0.05), m.plate); pl.position.set(0, 0.17, r * 0.9); j.add(pl);
    cone(j, 0.05, 0.26, m.skin, 0, 0.17, -r * 0.95, -1.9, 0, 0, 4, 0.45); for (const s of [-1, 1]) cone(j, 0.05, 0.34 - i * 0.03, m.plate, s * r * 0.9, 0.2, -r * 0.3, -1.8, 0, s * -0.6, 4, 0.35); neck.push(j); par = j; }
  const hj = grp(par, 0, nL, 0); hj.rotation.x = 0.0; const head = dragonHead(hj, m, 1.35 * (o.headScale ?? 1) * (1 + (1 - age) * 0.7), { frillSize: 0.55 * (0.5 + 0.5 * age), whiskers: o.whiskers }); head.position.z = 0.1;
  // legs
  const leg = (x, y, z, hind, side) => { const hip = grp(body, x, y, z); const r0 = hind ? 0.3 : 0.22;
    lowp(r0 * 1.35, m.skin, hip, 0, -0.1, 0, 0.9, 1.3, 1.1); const th = grp(hip); seg(th, hind ? 0.75 : 0.65, r0, r0 * 0.75, m.skin); lowp(r0 * 1.05, m.skin, th, 0, -0.3, 0.02, 1, 1.7, 1.15);   /* muscle */ const kn = grp(th, 0, hind ? -0.75 : -0.65, 0);
    seg(kn, hind ? 0.6 : 0.55, r0 * 0.7, r0 * 0.5, m.skin); lowp(r0 * 0.7, m.skin, kn, 0, -0.18, -0.04, 1, 1.6, 1.1); const an = grp(kn, 0, hind ? -0.6 : -0.55, 0); seg(an, hind ? 0.42 : 0.18, r0 * 0.45, r0 * 0.4, m.skin); const ft = grp(an, 0, hind ? -0.42 : -0.18, 0);
    const foot = new THREE.Mesh(new THREE.BoxGeometry(r0 * 1.4, 0.1, r0 * 1.6), m.skin); foot.position.set(0, -0.02, r0 * 0.5); ft.add(foot);
    for (const c of [-1, 0, 1]) cone(ft, 0.035, 0.18, m.claw, c * r0 * 0.45, -0.03, r0 * 1.35, Math.PI / 2 + 0.3, 0, 0, 4);
    if (hind) { th.rotation.x = 0.55; kn.rotation.x = -1.15; an.rotation.x = 0.75; ft.rotation.x = -0.15; } else { th.rotation.x = -0.2; kn.rotation.x = 0.25; an.rotation.x = 0.0; ft.rotation.x = -0.05; }
    return { th, kn, an, ft, base: [th.rotation.x, kn.rotation.x, an.rotation.x] }; };
  const legs = wyv ? [leg(-0.5, -0.05, -0.6, true), leg(0.5, -0.05, -0.6, true)] : [leg(-0.42, -0.25, 0.75, false), leg(0.42, -0.25, 0.75, false), leg(-0.48, -0.05, -1.1, true), leg(0.48, -0.05, -1.1, true)];
  if (wyv) body.rotation.x = -0.3;   // wyvern: two legs, body tilted up, the wings are its arms
  const wings = [-1, 1].map(s => { const w = dragonWing(body, m, s, (o.wingScale ?? 1) * (wyv ? 0.8 : 1.15) * (0.45 + 0.55 * age)); w.position.set(s * 0.42, 0.62, 0.55); return w; });
  if (o.crystals) for (let i = 0; i < 7; i++) { const c = new THREE.Mesh(new THREE.OctahedronGeometry(0.12 + (i % 3) * 0.05, 0), new THREE.MeshStandardMaterial({ color: o.crystals, emissive: o.crystals, emissiveIntensity: 0.8, flatShading: true, roughness: 0.2 })); c.scale.y = 2.2; c.position.set((i % 2 ? 1 : -1) * 0.15, 0.8, 0.8 - i * 0.3); c.rotation.z = (i % 2 ? -1 : 1) * 0.4; body.add(c); }
  let seat = null; if (o.saddle) { const lea = flatM(0x6a3a1e), bl = flatM(o.blanket ?? 0x2a5aa8); const blanket = new THREE.Mesh(new THREE.BoxGeometry(1.0, 0.05, 0.9), bl); blanket.position.set(0, 0.78, 0.3); blanket.rotation.x = -0.05; body.add(blanket);
    const sad = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.14, 0.7), lea); sad.position.set(0, 0.86, 0.3); body.add(sad); const horn = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.06, 0.25, 6), lea); horn.position.set(0, 1.0, 0.62); body.add(horn);
    const back = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.22, 0.08), lea); back.position.set(0, 0.98, -0.02); body.add(back); for (const s2 of [-1, 1]) { const st = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.6, 0.06), lea); st.position.set(s2 * 0.45, 0.55, 0.3); body.add(st); }
    seat = grp(body, 0, 0.93, 0.3); }
  const tailRoot = grp(body, 0, 0.05, -1.55); const tail = dragonTail(tailRoot, m, 12, 0.42, 0.34);
  shadow(g); ground(g, root);
  g.userData = { head, jaw: head.userData.jaw, neck, wings, tail, seat, snoutTip: head.userData.snoutTip, body, legs, nb, hj, root, S, wyv, wingInner: wings.map(w => w.children[0]) };   // seat: add a rider avatar as its child; body/legs/nb/hj/wingInner: for dragon_moves.js
  g.userData.update = (t, pos, yaw, dist = 0, mode = 'stand', k = 1) => { if (pos) g.position.copy(pos); if (yaw != null) g.rotation.y = yaw;
    const fly = mode === 'fly', roar = mode === 'roar', br = Math.sin(t * 1.6 + seed);
    body.scale.set(1 + br * 0.012, 1 + br * 0.012, 1); neck.forEach((j, i) => { j.rotation.y = Math.sin(t * 0.7 - i * 0.4 + seed) * 0.04; });
    wings.forEach((w, i) => { const s = i ? 1 : -1; const up = fly ? Math.sin(t * 4 + seed) * 0.8 : roar ? 0.25 : wyv ? -0.3 : 0.75 + Math.sin(t * 0.9) * 0.04; w.rotation.z = s * up; w.rotation.y = fly ? 0 : s * (roar ? 0.1 : wyv ? 1.25 : -0.55); w.rotation.x = fly ? 0 : roar ? 0 : wyv ? 0.35 : 0.45;   /* wyvern: wings folded back along the body, head free */ });
    tail.forEach((j, i) => { j.rotation.y = Math.sin(t * 1.4 - i * 0.45 + seed) * 0.07; });
    legs.forEach((l, i) => { const ph = (wyv ? [0, Math.PI] : [0, Math.PI, Math.PI, 0])[i], sw = mode === 'walk' ? Math.sin(dist * 2.2 + ph) : 0; l.th.rotation.x = l.base[0] + sw * 0.4; l.kn.rotation.x = l.base[1] + Math.max(0, -sw) * 0.3 * (i > 1 ? -1 : 1); });
    head.userData.jaw.rotation.x = roar ? 0.55 * k : Math.max(0, Math.sin(t * 0.4 + seed)) * 0.04; };
  g.userData.update(0); return g; }

export function dragonKin(o = {}) { const S = o.scale ?? 1, g = new THREE.Group(), m = dragonMats({ color: 0x3a6a8a, belly: 0xd8c8a0, eyes: 0xffb020, wing: 0x6a3a5a, ...o }), seed = o.seed ?? 6;
  const metal = flatM(o.metal ?? 0x8a8a92, { metalness: 0.75, roughness: 0.35 }), leather = flatM(0x5a3a22);
  const root = grp(g); root.scale.setScalar(S); const hips = grp(root, 0, 1.45, 0); lowp(0.3, m.skin, hips, 0, 0, 0, 1.15, 0.8, 0.9);
  const chest = grp(hips, 0, 0.2, 0); lowp(0.42, m.skin, chest, 0, 0.6, 0, 1.3, 1.0, 0.82); lowp(0.27, m.skin, chest, 0, 0.2, 0.02, 1.0, 1.1, 0.78);
  for (let i = 0; i < 6; i++) { const pl = new THREE.Mesh(new THREE.BoxGeometry(0.3 - Math.abs(i - 2) * 0.03, 0.11, 0.05), m.plate); pl.position.set(0, 0.86 - i * 0.13, 0.3 - Math.abs(i - 2) * 0.03); pl.rotation.x = -0.1; chest.add(pl); }
  // neck + head
  const nk = grp(chest, 0, 0.95, 0.04); nk.rotation.x = 0.4; lowp(0.17, m.skin, nk, 0, 0.1, 0, 1, 1.4, 1); for (const s of [-1, 1]) cone(nk, 0.04, 0.3, m.plate, s * 0.15, 0.12, -0.08, -1.8, 0, s * -0.6, 4, 0.35);
  const hj = grp(nk, 0, 0.3, 0.05); const head = dragonHead(hj, m, 0.95 * (o.headScale ?? 1));
  // arms
  const arm = s => { const sh = grp(chest, s * 0.52, 0.78, 0); lowp(0.16, m.skin, sh, 0, 0, 0, 1, 1, 1); const ua = grp(sh); seg(ua, 0.55, 0.16, 0.12, m.skin); lowp(0.13, m.skin, ua, 0, -0.22, 0.03, 1, 1.6, 1); const el = grp(ua, 0, -0.55, 0); seg(el, 0.5, 0.13, 0.09, m.skin); lowp(0.1, m.skin, el, 0, -0.15, 0, 1, 1.6, 1);
    if (o.armour !== false) { const br = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.1, 0.22, 7), leather); br.position.y = -0.35; el.add(br); for (let k = 0; k < 2; k++) cone(el, 0.025, 0.1, metal, s * 0.1, -0.3 - k * 0.1, 0, 0, 0, s * -1.5, 4); }
    const hd = grp(el, 0, -0.5, 0); lowp(0.08, m.skin, hd, 0, -0.06, 0.02, 1, 1.1, 0.8); for (let f = 0; f < 4; f++) { const fg = grp(hd, (f - 1.5) * 0.04, -0.12, 0.05); seg(fg, 0.12, 0.022, 0.016, m.skin, 4); cone(fg, 0.018, 0.07, m.claw, 0, -0.15, 0, Math.PI, 0, 0, 4); fg.rotation.x = 0.4; }
    if (o.armour !== false) { const pd = lowp(0.21, metal, sh, s * 0.04, 0.06, 0, 1.1, 0.7, 1.1); for (let i = 0; i < 3; i++) cone(sh, 0.03, 0.16, metal, s * (0.05 + i * 0.05), 0.2, -0.05 + i * 0.03, 0, 0, s * -0.4, 4); }
    return { sh, ua, el, hd }; };
  const arms = [arm(-1), arm(1)];
  // legs (digitigrade)
  const leg = s => { const hp = grp(hips, s * 0.2, -0.05, 0); const th = grp(hp); lowp(0.2, m.skin, th, 0, -0.22, 0, 1, 1.6, 1.1); seg(th, 0.62, 0.17, 0.12, m.skin); const kn = grp(th, 0, -0.62, 0); seg(kn, 0.5, 0.14, 0.09, m.skin); lowp(0.12, m.skin, kn, 0, -0.14, -0.05, 1, 1.5, 1.1);
    const an = grp(kn, 0, -0.5, 0); seg(an, 0.38, 0.09, 0.07, m.skin); const ft = grp(an, 0, -0.38, 0); const foot = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.07, 0.26), m.skin); foot.position.set(0, -0.02, 0.08); ft.add(foot);
    for (const c of [-1, 0, 1]) cone(ft, 0.025, 0.13, m.claw, c * 0.055, -0.02, 0.25, Math.PI / 2 + 0.3, 0, 0, 4);
    th.rotation.x = -0.5; kn.rotation.x = 0.88; an.rotation.x = -0.38; ft.rotation.x = 0; return { th, kn, an, ft, base: [-0.5, 0.88, -0.38] }; };   /* knees bent forward like a strong stance (user: straight legs looked stick-like) */   /* user 2026-11-30: legs must not bend backwards → nearly straight, knee slightly forward */
  const legs = [leg(-1), leg(1)];
  const wings = [-1, 1].map(s => { const w = dragonWing(chest, m, s, 0.36 * (o.wingScale ?? 1));   /* user: wings were too big */ w.position.set(s * 0.18, 0.75, -0.25); return w; });
  const tailRoot = grp(hips, 0, -0.05, -0.25); const tail = dragonTail(tailRoot, m, 10, 0.24, 0.17, { droop: 0.12 });
  if (o.armour !== false) { const belt = new THREE.Mesh(new THREE.TorusGeometry(0.33, 0.04, 5, 16), leather); belt.rotation.x = Math.PI / 2; belt.scale.set(1.05, 0.85, 1); belt.position.y = 0.02; hips.add(belt);
    const buckle = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.08, 0.03), metal); buckle.position.set(0, 0.02, 0.28); hips.add(buckle);
    const cloth = new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.42, 0.02), flatM(o.cloth ?? 0x8a1a1a, { side: THREE.DoubleSide })); cloth.position.set(0, -0.2, 0.29); hips.add(cloth); }
  let sword = null; if (o.sword) { sword = grp(arms[1].hd, 0, -0.1, 0.05); const bl = new THREE.Mesh(new THREE.BoxGeometry(0.07, 1.1, 0.025), flatM(0xd8dce4, { metalness: 0.9, roughness: 0.2 })); bl.position.y = -0.62; sword.add(bl);
    const gd = new THREE.Mesh(new THREE.BoxGeometry(0.26, 0.04, 0.05), metal); gd.position.y = -0.06; sword.add(gd); const hl = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.2, 5), leather); hl.position.y = 0.04; sword.add(hl); sword.rotation.x = -Math.PI / 2; }
  shadow(g); ground(g, root);
  g.userData = { head, jaw: head.userData.jaw, arms, legs, wings, tail, sword, snoutTip: head.userData.snoutTip };
  g.userData.update = (t, pos, yaw, dist = 0, mode = 'stand', k = 1, pose = {}) => { if (pos) g.position.copy(pos); if (yaw != null) g.rotation.y = yaw;
    const br = Math.sin(t * 1.7 + seed), walk = mode === 'walk' ? Math.sin(dist * 2.6) : 0; chest.scale.set(1 + br * 0.015, 1 + br * 0.015, 1); chest.rotation.x = 0.0;
    arms.forEach((a, i) => { const s = i ? 1 : -1; a.ua.rotation.set((pose[i ? 'armR' : 'armL'] ?? 0.15) - walk * s * 0.4, 0, s * 0.22); a.el.rotation.x = pose[i ? 'elbowR' : 'elbowL'] ?? -0.6; });
    legs.forEach((l, i) => { const s = i ? 1 : -1; l.th.rotation.x = l.base[0] + walk * s * 0.45; l.kn.rotation.x = l.base[1] + Math.max(0, walk * s) * 0.3; });
    if (sword) sword.rotation.x = mode === 'guard' ? 0 : -Math.PI / 2; if (mode === 'guard') { arms[1].ua.rotation.x = -0.35; arms[1].el.rotation.x = -0.15; arms[0].ua.rotation.set(-0.35, 0, 0.5); arms[0].el.rotation.x = -0.3; }
    wings.forEach((w, i) => { const s = i ? 1 : -1; w.rotation.z = s * (mode === 'roar' ? 0.5 : 1.0 + br * 0.03); w.rotation.y = s * -0.7; w.rotation.x = 0.5; });
    tail.forEach((j, i) => { j.rotation.y = Math.sin(t * 1.3 - i * 0.45 + seed) * 0.08; }); head.userData.jaw.rotation.x = mode === 'roar' ? 0.5 * k : 0.02; hj.rotation.x = -0.45; };
  g.userData.update(0); return g; }

// ---------- dragon kinds for a world where everyone has a dragon (user story plan 2026-11-30) ----------
// DRAGON_TYPES[name] → options for westernDragon / dragonKin; e.g. westernDragon({ ...DRAGON_TYPES.frost, scale: 0.6 })
export const DRAGON_TYPES = {
  fire:   { color: 0xa8302c, belly: 0xd8c39a, wing: 0xcdb38a, frill: 0xd8c39a, horn: 0xe6d8b8, eyes: 0x40e0ff },
  frost:  { color: 0x8ab8d8, belly: 0xe8f4ff, wing: 0xc8e4f4, frill: 0xd8f0ff, horn: 0xffffff, eyes: 0x60c8ff, crystals: 0x9ae8ff },
  forest: { color: 0x3a7a3a, belly: 0xc8d890, wing: 0x8ab85a, frill: 0x9ac85a, horn: 0x6a4a2a, eyes: 0xffd040 },
  storm:  { color: 0x4a3a7a, belly: 0xb8b0d8, wing: 0x6a5aa8, frill: 0xf0d840, horn: 0xf0d840, eyes: 0xfff060 },
  sand:   { color: 0xc8963a, belly: 0xf0dca8, wing: 0xe0b870, frill: 0xa8602a, horn: 0x5a3a1a, eyes: 0x40ff90 },
  shadow: { color: 0x34303e, belly: 0x6a1a28, wing: 0x5a1830, frill: 0x9a1a2c, horn: 0xc8c8d0, eyes: 0xff3030, glow: 0xff2030 },   // v2: lighter charcoal with sheen + glowing red plates/frill (v1 vanished on dark backgrounds)
};

// eastern "lung" dragon: long floating serpent body, four small legs, whiskers, mane, no wings. Body follows a travelling wave.
export function lungDragon(o = {}) { const S = o.scale ?? 1, g = new THREE.Group(), m = dragonMats({ color: 0x2a8a6a, belly: 0xf0d88a, frill: 0xd84a2a, horn: 0xf0e0b0, eyes: 0xffd040, ...o }), seed = o.seed ?? 8, N = o.segments ?? 26, L = 0.42;
  const root = grp(g); root.scale.setScalar(S); const segs = [];
  for (let i = 0; i < N; i++) { const u = i / N, r = 0.32 * (1 - u * 0.75) * (i < 2 ? 0.85 : 1); const sg = grp(root); lowp(r, m.skin, sg, 0, 0, 0, 1, 1, 1.5);
    const pl = new THREE.Mesh(new THREE.BoxGeometry(r * 1.2, 0.04, L * 0.9), m.plate); pl.position.y = -r * 0.85; sg.add(pl);
    cone(sg, r * 0.45, r * 1.3 + 0.05, m.frill, 0, r * 1.0, 0, -0.5, 0, 0, 4, 0.35); segs.push(sg); }
  for (let k = 0; k < 5; k++) cone(segs[N - 1], 0.05, 0.6, m.frill, 0, 0, -0.2, -Math.PI / 2 + (k - 2) * 0.4, 0, 0, 4, 0.3);   // tail tuft
  const legAt = [3, 14].flatMap(i => [-1, 1].map(s => { const l = grp(segs[i], s * 0.22, -0.1, 0); seg(l, 0.35, 0.07, 0.05, m.skin); const ft = grp(l, 0, -0.35, 0); for (const c of [-1, 0, 1]) cone(ft, 0.02, 0.1, m.claw, c * 0.04, 0, 0.05, Math.PI / 2, 0, 0, 4); l.rotation.set(0.6, 0, s * 0.5); return l; }));
  const head = dragonHead(root, m, 1.1, { whiskers: true, frillSpines: 11, frillSize: 0.45 });
  shadow(g); const P = new THREE.Vector3(), Q = new THREE.Vector3();
  const pathAt = (s, t) => P.set(Math.sin(t * 1.1 - s * 0.55 + seed) * 0.7 * Math.min(1, s / 2.5 + 0.3), (o.height ?? 2.2) + Math.sin(t * 0.8 - s * 0.4) * 0.45, -s).clone();
  g.userData = { head, jaw: head.userData.jaw, segs, legs: legAt, snoutTip: head.userData.snoutTip };
  g.userData.update = (t, pos, yaw, dist = 0, mode = 'float', k = 1) => { if (pos) g.position.copy(pos); if (yaw != null) g.rotation.y = yaw; const tt = t + dist * 0.6;
    const Zf = new THREE.Vector3(0, 0, 1); for (let i = 0; i < N; i++) { const a = pathAt(i * L, tt), b = pathAt(i * L + 0.1, tt); segs[i].position.copy(a); segs[i].quaternion.setFromUnitVectors(Zf, a.sub(b).normalize()); }
    const h0 = pathAt(-0.55, tt), h1 = pathAt(-0.45, tt); head.position.copy(h0); head.quaternion.setFromUnitVectors(Zf, h0.clone().sub(h1).normalize());   /* local frames (root is scaled) */ head.userData.jaw.rotation.x = mode === 'roar' ? 0.5 * k : 0.04; };
  g.userData.update(0); return g; }

// dragon egg: ovoid with scales and spots; update(t, crack 0..1): wobble, glowing cracks, light inside; hatch at crack 1 (shell top lifts)
export function dragonEgg(o = {}) { const S = o.scale ?? 1, g = new THREE.Group(), c = new THREE.Color(o.color ?? 0x8a3a2a), spot = new THREE.Color(o.spots ?? 0xe8c070), glow = o.glow ?? 0xffa030;
  const tex = canvasTex(256, 256, (cx, w, h) => { cx.fillStyle = '#' + c.getHexString(); cx.fillRect(0, 0, w, h); const r = rng(o.seed ?? 2); for (let row = 0; row < 20; row++) for (let i = 0; i < 21; i++) { cx.strokeStyle = 'rgba(0,0,0,0.18)'; cx.beginPath(); cx.arc(i * 13 + (row % 2) * 6, row * 13, 7, 0.2, Math.PI - 0.2); cx.stroke(); }
    for (let i = 0; i < 26; i++) { cx.fillStyle = '#' + spot.clone().multiplyScalar(0.8 + r() * 0.4).getHexString(); cx.beginPath(); cx.ellipse(r() * w, r() * h, 4 + r() * 10, 3 + r() * 6, r() * 3, 0, 7); cx.fill(); } }); tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  const shellM = new THREE.MeshStandardMaterial({ map: tex, roughness: 0.45 }); const root = grp(g); root.scale.setScalar(S);
  const lower = new THREE.Mesh(new THREE.SphereGeometry(0.5, 32, 20, 0, Math.PI * 2, Math.PI * 0.42, Math.PI * 0.58), shellM); lower.scale.set(1, 1.35, 1); lower.position.y = 0.68; root.add(lower);
  const cap = grp(root, 0, 0.68, 0); const top = new THREE.Mesh(new THREE.SphereGeometry(0.5, 32, 12, 0, Math.PI * 2, 0, Math.PI * 0.42), shellM); top.scale.set(1, 1.35, 1); cap.add(top);
  const cm = new THREE.MeshBasicMaterial({ color: glow }); const cracks = []; const r = rng(o.seed ?? 5);
  for (let k = 0; k < 7; k++) { const a0 = r() * Math.PI * 2, pts = []; let a = a0, y = 0.75 + r() * 0.3; for (let j = 0; j < 6; j++) { pts.push(new THREE.Vector3(Math.cos(a) * 0.505 * Math.sqrt(Math.max(0.05, 1 - ((y - 0.68) / 0.675) ** 2)), y, Math.sin(a) * 0.505 * Math.sqrt(Math.max(0.05, 1 - ((y - 0.68) / 0.675) ** 2)))); a += (r() - 0.5) * 0.5; y += (r() - 0.6) * 0.15; }
    const cr = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 12, 0.022, 4), cm); cr.userData.k = k / 7; root.add(cr); cracks.push(cr); }
  const light = new THREE.PointLight(glow, 0, 4, 1.6); light.position.y = 0.7; root.add(light); shadow(g);
  g.userData = { cap }; g.userData.update = (t, crack = 0) => { root.rotation.z = crack > 0.05 ? Math.sin(t * 9) * 0.06 * crack * (Math.sin(t * 2.3) > 0.2 ? 1 : 0.15) : 0;
    cracks.forEach(cr => cr.visible = crack > cr.userData.k * 0.9); light.intensity = crack * 6; const h = Math.max(0, (crack - 0.85) / 0.15); cap.position.set(h * 0.3, 0.68 + h * 0.5, 0); cap.rotation.z = -h * 0.9; };
  g.userData.update(0); return g; }

// soft additive glow sprite around glowing eyes (user 2026-11-30: "die Augen leuchten nicht")
const _eyeGlow = new Map();
function eyeGlowMat(color) { if (_eyeGlow.has(color)) return _eyeGlow.get(color); const c = new THREE.Color(color);
  const tex = canvasTex(64, 64, (g, w, h) => { const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, `rgba(${c.r * 255 | 0},${c.g * 255 | 0},${c.b * 255 | 0},1)`); gr.addColorStop(0.35, `rgba(${c.r * 255 | 0},${c.g * 255 | 0},${c.b * 255 | 0},0.45)`); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, h); });
  const mm = new THREE.SpriteMaterial({ map: tex, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true }); _eyeGlow.set(color, mm); return mm; }

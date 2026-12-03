// pet_kit.js — TALKING PETS for "In This Town, pets can talk" stories (creature-craft + lip-sync, pets1 2026-12-03).
// Small animals stay in the BLOCK style the user prefers (life_kit.dog), plus reusable human lips (pigeon_kit.lips) and a face that acts.
//   talkingDog({ color, belly, collar, seed, old, cat, fat, lipScale })  → dog / cat (cat:true) with lips, brows, eyelids
//   talkingParrot({ color, wing, tail, seed })  → block parrot on a perch stand
//   talkingFish({ seed })                       → goldfish in a glass bowl (origin = bowl bottom)
//   talkingHamster({ seed })                    → hamster in its wheel (origin = wheel stand bottom)
// Every pet: g.userData.pose(t, { mode, dist, headX, headY, headZ, wag, open, wide, smile, sad, angry, blink, run }) — call EVERY frame.
//   dog modes: 'sit' | 'stand' | 'trot' | 'lie' (old dog by the fire) ; parrot: flap 0..1 ; fish: swim ; hamster: run 0..1 (wheel spins)
// visMouth(stage.visemes, VO, ['key1', …], t) → { open, wide, talking } from visemes.json (lip-sync skill): feed it into pose().
// g.userData.mouthP() → world position of the lips (screen overlays, frameOn targets).
import * as THREE from 'three';
import { dog } from './life_kit.js';
import { lips } from './pigeon_kit.js';
const M = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.75, ...o });
const box = (w, h, d, m, x, y, z, p) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); b.castShadow = true; p.add(b); return b; };
const sph = (r, m, x, y, z, p, sx = 1, sy = 1, sz = 1) => { const s = new THREE.Mesh(new THREE.SphereGeometry(r, 20, 14), m); s.position.set(x, y, z); s.scale.set(sx, sy, sz); s.castShadow = true; p.add(s); return s; };
const LIP = 0x9c5c68;   // creature-craft lesson (pigeon1): natural lip colours turn orange under the warm grade → mauve-pink
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));

// ---------- voice → lips (visemes.json: '' closed, e wide, o round, a open) ----------
export function visMouth(vis, VO, keys, t) {
  for (const k of keys) { const v = VO[k]; if (!v || t < v.start || t >= v.start + v.dur) continue;
    const str = vis && vis.lines && vis.lines[k]; if (!str) return { open: 0.35 + 0.3 * Math.abs(Math.sin(t * 14)), wide: 0, talking: true };
    const i = Math.floor((t - v.start) * vis.fps), c = str[Math.min(str.length - 1, Math.max(0, i))], c2 = str[Math.min(str.length - 1, Math.max(0, i + 1))];
    const o = ch => ch === 'a' ? 0.95 : ch === 'o' ? 0.62 : ch === 'e' ? 0.42 : 0.04, w = ch => ch === 'e' ? 0.6 : ch === 'o' ? -0.7 : 0;
    const f = (t - v.start) * vis.fps % 1; return { open: o(c) * (1 - f) + o(c2) * f, wide: w(c) * (1 - f) + w(c2) * f, talking: true }; }
  return { open: 0, wide: 0, talking: false };
}
const attach = (parent, x, y, z, scale, color = LIP) => { const L = lips({ scale, color }); L.group.position.set(x, y, z); L.group.userData.y0 = y; parent.add(L.group); return L; };
const mouthWorld = L => () => L.group.getWorldPosition(new THREE.Vector3());

// ---------- DOG / CAT ----------
export function talkingDog(o = {}) {
  const cat = !!o.cat; const g = dog(o.color ?? (cat ? 0xf2eee6 : 0xd8a050), o.seed ?? 1, { belly: o.belly ?? (cat ? 0xffffff : 0xf2dcb8), collar: o.collar ?? 0xd8304a, cat });
  const U = g.userData, head = U.head; const fur = U.furMat, dark = M(0x2a1c14);
  if (o.old) { U.muzzle.material = M(0xe4e0d8); U.snout.material = M(0xd8ccb8); sph(0.1, M(0xe0d8c8), 0, 0.02, 0.18, head, 1.6, 0.6, 0.5); }   // grey muzzle + grey around the eyes
  if (o.fat) { U.body.scale.multiply(new THREE.Vector3(1.3, 1.18, 1.0)); }
  if (cat) { for (const s of [-1, 1]) sph(0.07, M(o.color ?? 0xf2eee6), s * 0.2, -0.08, 0.1, head, 1, 1.3, 1); sph(0.16, fur, 0, -0.22, 0.12, head, 1.3, 0.7, 0.8); }   // fluffy cheeks + ruff (Persian)
  // brows (act: sad = inner ends up, angry = inner ends down) + eyelids (blink, sleepy)
  const brows = [-1, 1].map(s => { const b = box(0.1, 0.022, 0.02, dark, s * 0.11, 0.135, 0.232, head); return b; });
  const lids = [-1, 1].map(s => { const l = box(0.085, 0.09, 0.012, fur, s * 0.11, 0.07, 0.247, head); l.geometry.translate(0, -0.045, 0); l.position.y = 0.115; return l; });
  const zLip = cat ? 0.372 : 0.438, L = attach(head, 0, cat ? -0.115 : -0.13, zLip, o.lipScale ?? (cat ? 0.5 : 0.7));
  const legs = U.legs, body = U.body, tail = U.tail;
  U.mouthP = mouthWorld(L); U.lips = L;
  U.pose = (t, p = {}) => {
    const mode = p.mode ?? 'sit'; U.update(t, null, null, p.dist ?? 0, mode === 'trot' ? 'trot' : 'sit');
    head.position.set(0, 0.95, 0.55);
    if (mode === 'stand') { legs.forEach(l => l.rotation.x = 0); body.rotation.x = 0; body.position.y = 0.62 + Math.sin(t * 2) * 0.004; }
    if (mode === 'lie') { legs[0].rotation.x = legs[1].rotation.x = -1.45; legs[2].rotation.x = legs[3].rotation.x = 1.45; body.rotation.x = 0; body.position.y = 0.3 + Math.sin(t * 1.4) * 0.008; head.position.set(0, 0.48, 0.6); }
    if (mode === 'sit') { head.position.set(0, 1.0, 0.5); }
    head.rotation.x = (p.headX ?? 0) + Math.sin(t * 1.1 + 3) * 0.02; head.rotation.y = (p.headY ?? 0) + Math.sin(t * 0.7) * 0.04; head.rotation.z = p.headZ ?? 0;
    tail.rotation.y = Math.sin(t * (p.wagSpeed ?? 14)) * 0.7 * (p.wag ?? 0.5); if (cat) tail.rotation.x = 1.25 + Math.sin(t * 1.3) * 0.1;
    // sad = inner brow ends UP (pets1 lesson: with the sign flipped the old dog looked angry)
    const sad = p.sad ?? 0, ang = p.angry ?? 0; brows.forEach((b, i) => { const s = i ? 1 : -1; b.rotation.z = -s * (0.45 * sad - 0.45 * ang); b.position.y = 0.135 + 0.012 * sad; });
    const bl = Math.max(p.blink ?? 0, (t * 0.37 + (o.seed ?? 1) * 0.13) % 1 < 0.025 ? 1 : 0, p.sleepy ?? 0); lids.forEach(l => { l.scale.y = Math.max(0.02, bl); });
    L.set(p.open ?? 0, p.wide ?? 0, p.smile ?? 0); };
  U.pose(0); return g;
}

// ---------- PARROT (block style, on a perch stand) ----------
export function talkingParrot(o = {}) {
  const g = new THREE.Group(), green = M(o.color ?? 0x2ab84a), wingM = M(o.wing ?? 0x2a5ad8), tailM = M(o.tail ?? 0xd8302a), yel = M(0xf2c230, { roughness: 0.4 }), wood = M(0x6a4224), metal = M(0x8a8a90, { metalness: 0.6, roughness: 0.4 });
  // perch stand: base + pole + bar (origin = floor)
  const base = new THREE.Mesh(new THREE.CylinderGeometry(0.32, 0.36, 0.06, 20), metal); base.position.y = 0.03; g.add(base); box(0.04, 1.25, 0.04, metal, 0, 0.66, 0, g);
  const bar = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.7, 10), wood); bar.rotation.z = Math.PI / 2; bar.position.y = 1.3; g.add(bar);
  const bird = new THREE.Group(); bird.position.y = 1.33; g.add(bird); const body = new THREE.Group(); bird.add(body);
  box(0.26, 0.4, 0.24, green, 0, 0.22, 0, body); box(0.2, 0.26, 0.04, M(0x8ae05a), 0, 0.2, 0.13, body);   // body + lighter chest
  const wings = [-1, 1].map(s => { const w = new THREE.Group(); w.position.set(s * 0.14, 0.36, 0); body.add(w); box(0.05, 0.34, 0.2, wingM, 0, -0.15, -0.02, w); box(0.04, 0.12, 0.18, tailM, s * 0.005, -0.02, -0.01, w); return w; });
  const tailG = new THREE.Group(); tailG.position.set(0, 0.05, -0.1); body.add(tailG); for (const [x, c] of [[-0.05, tailM], [0, wingM], [0.05, tailM]]) { const f = box(0.045, 0.5, 0.02, c, x, -0.25, 0, tailG); } tailG.rotation.x = 0.35;
  for (const s of [-1, 1]) { box(0.03, 0.06, 0.03, M(0x5a5a5a), s * 0.06, -0.01, 0.04, bird); box(0.05, 0.02, 0.08, M(0x5a5a5a), s * 0.06, -0.035, 0.05, bird); }
  const head = new THREE.Group(); head.position.set(0, 0.46, 0.03); body.add(head); box(0.24, 0.24, 0.24, green, 0, 0.1, 0, head); box(0.25, 0.08, 0.2, M(0xf2c230), 0, 0.2, -0.01, head);   // head + yellow crown
  const beak = box(0.1, 0.1, 0.1, yel, 0, 0.12, 0.16, head); const tip = box(0.07, 0.07, 0.06, M(0x3a3a3a), 0, 0.08, 0.22, head);
  for (const s of [-1, 1]) { const e = box(0.06, 0.06, 0.02, M(0xffffff), s * 0.075, 0.15, 0.121, head); box(0.03, 0.035, 0.01, M(0x111111), s * 0.075, 0.148, 0.133, head); }
  const L = attach(head, 0, 0.025, 0.128, o.lipScale ?? 0.42);
  const U = g.userData; U.head = head; U.mouthP = mouthWorld(L); U.lips = L;
  U.pose = (t, p = {}) => { const fl = p.flap ?? 0; wings.forEach((w, i) => { const s = i ? 1 : -1; w.rotation.z = s * (0.05 + fl * (1.1 + Math.sin(t * 22) * 0.9)); });
    body.position.y = Math.abs(Math.sin(t * 6)) * 0.03 * (p.bob ?? 0); body.rotation.x = (p.lean ?? 0) * 0.4;
    head.rotation.x = (p.headX ?? 0) + Math.sin(t * 2.3) * 0.03; head.rotation.y = (p.headY ?? 0) + (Math.sin(t * 1.7) > 0.6 ? 0.4 : 0) * (1 - (p.open ?? 0)); head.rotation.z = (p.headZ ?? 0);
    tailG.rotation.x = 0.35 + Math.sin(t * 3) * 0.04; L.set(p.open ?? 0, p.wide ?? 0, p.smile ?? 0); };
  U.pose(0); return g;
}

// ---------- GOLDFISH in a bowl ----------
export function talkingFish(o = {}) {
  const g = new THREE.Group(), orange = M(0xff7a1a, { roughness: 0.35 }), fin = new THREE.MeshStandardMaterial({ color: 0xffa040, roughness: 0.4, transparent: true, opacity: 0.85, side: THREE.DoubleSide });
  const R = 0.42; const glass = new THREE.Mesh(new THREE.SphereGeometry(R, 32, 24, 0, Math.PI * 2, 0.35, Math.PI - 0.35), new THREE.MeshPhysicalMaterial({ color: 0xdff4ff, transparent: true, opacity: 0.18, roughness: 0.05, side: THREE.DoubleSide, depthWrite: false }));
  glass.position.y = R * 0.94; glass.name = 'ok:bowl'; glass.userData.noGuard = true; g.add(glass);
  const water = new THREE.Mesh(new THREE.SphereGeometry(R * 0.96, 28, 20, 0, Math.PI * 2, Math.PI * 0.3, Math.PI * 0.7), new THREE.MeshStandardMaterial({ color: 0x7ac8f0, transparent: true, opacity: 0.25, depthWrite: false, side: THREE.DoubleSide }));
  water.position.y = R * 0.94; water.userData.noGuard = true; g.add(water);
  const gravel = new THREE.Mesh(new THREE.CylinderGeometry(R * 0.6, R * 0.45, 0.06, 24), M(0xd8b89a)); gravel.position.y = 0.06; g.add(gravel);
  const plantM = M(0x3aa04a); for (let i = 0; i < 3; i++) { const p2 = new THREE.Mesh(new THREE.ConeGeometry(0.03, 0.3 + i * 0.05, 5), plantM); p2.position.set(-0.15 + i * 0.05, 0.22, -0.12); p2.rotation.z = (i - 1) * 0.2; g.add(p2); }
  const fish = new THREE.Group(); g.add(fish); const bodyF = new THREE.Group(); fish.add(bodyF);
  sph(0.11, orange, 0, 0, 0, bodyF, 0.8, 0.9, 1.15); const tail = new THREE.Group(); tail.position.z = -0.12; bodyF.add(tail);
  const tg = new THREE.Mesh(new THREE.CircleGeometry(0.1, 3), fin); tg.rotation.y = Math.PI / 2; tg.rotation.z = Math.PI; tg.position.z = -0.06; tail.add(tg);
  const tg2 = tg.clone(); tg2.rotation.x = 0.0; tg2.scale.set(1, 1.2, 1); tail.add(tg2);
  for (const s of [-1, 1]) { const f = new THREE.Mesh(new THREE.CircleGeometry(0.045, 3), fin); f.position.set(s * 0.085, -0.03, 0.02); f.rotation.y = s * 1.2; bodyF.add(f);
    sph(0.035, M(0xffffff, { roughness: 0.2 }), s * 0.055, 0.04, 0.08, bodyF); sph(0.02, M(0x111111, { roughness: 0.2 }), s * 0.065, 0.045, 0.105, bodyF); }
  const L = attach(bodyF, 0, -0.025, 0.125, o.lipScale ?? 0.3);
  const U = g.userData; U.head = bodyF; U.mouthP = mouthWorld(L); U.lips = L; U.fish = fish;
  U.pose = (t, p = {}) => { const a = (p.still ? 0 : t * 0.9); fish.position.set(Math.sin(a) * 0.1 * (p.still ? 0 : 1), R * 0.9 + Math.sin(t * 1.7) * 0.03, Math.cos(a) * 0.06); fish.rotation.y = p.face ?? (p.still ? 0 : Math.cos(a) * 0.6);
    tail.rotation.y = Math.sin(t * 9) * 0.5; bodyF.rotation.z = Math.sin(t * 2) * 0.05; L.set(p.open ?? 0, p.wide ?? 0, p.smile ?? 0); };
  U.pose(0); return g;
}

// ---------- HAMSTER in its wheel ----------
export function talkingHamster(o = {}) {
  const g = new THREE.Group(), fur = M(o.color ?? 0xd89a5a), white = M(0xfff4e8), pink = M(0xf0a0a0), metal = M(0xb8b8c0, { metalness: 0.7, roughness: 0.3 });
  const WR = 0.42, wheel = new THREE.Group(); wheel.position.y = WR + 0.12; g.add(wheel);
  for (const z of [-0.14, 0.14]) { const rim = new THREE.Mesh(new THREE.TorusGeometry(WR, 0.012, 6, 40), metal); rim.position.z = z; wheel.add(rim); }
  for (let i = 0; i < 22; i++) { const a = i / 22 * Math.PI * 2; const rung = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.006, 0.28, 4), metal); rung.rotation.x = Math.PI / 2; rung.position.set(Math.cos(a) * WR, Math.sin(a) * WR, 0); wheel.add(rung); }
  for (let i = 0; i < 6; i++) { const a = i / 6 * Math.PI * 2; const sp = new THREE.Mesh(new THREE.CylinderGeometry(0.005, 0.005, WR, 4), metal); sp.position.set(Math.cos(a) * WR / 2, Math.sin(a) * WR / 2, -0.14); sp.rotation.z = a - Math.PI / 2; wheel.add(sp); }
  box(0.04, WR + 0.12, 0.04, metal, 0, (WR + 0.12) / 2, -0.17, g); box(0.5, 0.03, 0.3, metal, 0, 0.015, -0.1, g);
  const ham = new THREE.Group(); ham.position.set(0, 0.12 + 0.02, 0); g.add(ham); const bodyH = new THREE.Group(); ham.add(bodyH);
  sph(0.12, fur, 0, 0.11, 0, bodyH, 1.1, 0.95, 1.25); sph(0.09, white, 0, 0.08, 0.05, bodyH, 1, 0.9, 1.1);
  const head = new THREE.Group(); head.position.set(0, 0.16, 0.11); bodyH.add(head); sph(0.085, fur, 0, 0, 0, head, 1.05, 0.95, 1); sph(0.05, white, 0, -0.03, 0.05, head, 1.3, 0.8, 0.8);
  for (const s of [-1, 1]) { sph(0.03, pink, s * 0.06, 0.075, -0.01, head, 1, 1, 0.4); sph(0.017, M(0x111111, { roughness: 0.2 }), s * 0.042, 0.022, 0.072, head); sph(0.045, fur, s * 0.065, -0.025, 0.035, head, 1, 0.9, 1); }
  const legs = [[-0.06, 0.07], [0.06, 0.07], [-0.07, -0.08], [0.07, -0.08]].map(([x, z]) => { const p = new THREE.Group(); p.position.set(x, 0.05, z); bodyH.add(p); box(0.035, 0.06, 0.04, pink, 0, -0.03, 0, p); return p; });
  const L = attach(head, 0, -0.038, 0.088, o.lipScale ?? 0.32);
  const U = g.userData; U.head = head; U.mouthP = mouthWorld(L); U.lips = L;
  U.pose = (t, p = {}) => { const run = p.run ?? 1, sp = 14 * run; wheel.rotation.z = -t * 5 * run; legs.forEach((l, i) => l.rotation.x = Math.sin(t * sp + (i % 3 ? Math.PI : 0)) * 0.9 * run);
    bodyH.position.y = Math.abs(Math.sin(t * sp)) * 0.015 * run; bodyH.rotation.x = 0.12 * run; head.rotation.x = (p.headX ?? 0) - 0.12 * run; head.rotation.y = p.headY ?? 0; head.rotation.z = p.headZ ?? 0;
    ham.rotation.y = p.face ?? 0; L.set(p.open ?? 0, p.wide ?? 0, p.smile ?? 0); };
  U.pose(0); return g;
}

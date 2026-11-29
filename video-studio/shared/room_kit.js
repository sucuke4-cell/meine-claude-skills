// room_kit.js — furnished interiors in one call (skill: interiors). Real multi-part furniture (object-craft rules), scaled for the
// ~1.6× block avatars (props are built at real size and scaled by S = 1.6). Every room: walls/floor/ceiling from interior_kit.room +
// a lit window (left wall), warm practical lights, a rug, wall decoration and the furniture of its type.
//   buildRoom(kind, { w, d, h, seed, wall, floor }) → { group, anchors, lights, update(t) }
//   kinds: 'kitchen' | 'bedroom' | 'classroom' | 'throne' (castle hall) | 'tavern' | 'cave' | 'living'
//   anchors: named Vector3 spots in ROOM coordinates (add group.position) — door, center, seat, bed, table, fire, window, desk…
// Furniture builders (also exported): fireplace, bookshelf, windowCurtains, painting, plant, chandelier, throne, banner, candle, kitchenStove, cupboard
import * as THREE from 'three';
import { room } from './interior_kit.js';
import { mat, canvasTex, rng } from './world_kit.js';
import { TEX, rbox, table, chair, bench, barrel, crate, frame } from './prop_kit.js';
import { fire } from './fx_kit.js';

const S = 1.6, V = (x, y, z) => new THREE.Vector3(x, y, z);
const box = (w, h, d, m, x, y, z, p) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); p.add(b); return b; };
const sh = g => { g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } }); return g; };

export function fireplace(o = {}) { const g = new THREE.Group(), st = new THREE.MeshStandardMaterial({ map: TEX.stoneWall(0xa89c88, 3, 1, 1), roughness: 0.95 }), dark = mat(0x140c08);
  box(1.8, 0.25, 0.7, st, 0, 0.12, 0.05, g); for (const s of [-1, 1]) box(0.35, 1.2, 0.6, st, s * 0.72, 0.85, 0, g); box(2.0, 0.3, 0.75, st, 0, 1.55, 0.02, g); box(2.1, 0.08, 0.85, mat(0x6a4224), 0, 1.74, 0.05, g);
  box(1.1, 1.0, 0.1, dark, 0, 0.75, -0.25, g); box(1.2, 1.4, 0.5, st, 0, 2.4, -0.1, g); for (let i = 0; i < 3; i++) { const l = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.7, 8), mat(0x5a3a20)); l.rotation.z = Math.PI / 2; l.rotation.y = (i - 1) * 0.4; l.position.set(0, 0.32 + i * 0.05, 0); g.add(l); }
  const f = fire({ size: 0.45, position: V(0, 0.3, 0.02) }); g.add(f); g.userData.fire = f; return sh(g); }
export function bookshelf(o = {}) { const g = new THREE.Group(), r = rng(o.seed ?? 2), wood = new THREE.MeshStandardMaterial({ map: TEX.planks(0x6a4224, 3), roughness: 0.8 }), W = o.w ?? 1.4, H = o.h ?? 2.0;
  box(W, H, 0.05, wood, 0, H / 2, -0.17, g); for (const s of [-1, 1]) box(0.05, H, 0.38, wood, s * W / 2, H / 2, 0, g); const rows = 4;
  for (let k = 0; k <= rows; k++) box(W, 0.04, 0.38, wood, 0, k * H / rows + 0.02, 0, g);
  const cols = [0x8a2a2a, 0x2a4a8a, 0x2a6a3a, 0xc8a040, 0x5a3a6a, 0xd8d0b8, 0x8a5a2a]; for (let k = 0; k < rows; k++) { let x = -W / 2 + 0.06; while (x < W / 2 - 0.08) { const bw = 0.04 + r() * 0.05, bh = H / rows * (0.6 + r() * 0.3); if (r() < 0.1) { x += 0.12; continue; }
      const b = box(bw, bh, 0.26, mat(cols[Math.floor(r() * cols.length)], { roughness: 0.7 }), x + bw / 2, k * H / rows + 0.04 + bh / 2, 0.02, g); if (r() < 0.12) b.rotation.z = 0.25; x += bw + 0.008; } }
  return sh(g); }
export function windowCurtains(o = {}) { const g = new THREE.Group(), W = o.w ?? 1.4, H = o.h ?? 1.6, c = o.color ?? 0x8a2a3a; const wood = mat(0x5a3a20);
  const glass = new THREE.Mesh(new THREE.PlaneGeometry(W, H), new THREE.MeshBasicMaterial({ color: o.sky ?? 0xbfe0ff })); glass.name = 'ok:winglass'; g.add(glass); g.userData.glass = glass;
  frame(W, H, 0.08, wood, g, 0.03); box(W, 0.05, 0.05, wood, 0, 0, 0.04, g); box(0.05, H, 0.05, wood, 0, 0, 0.04, g); box(W + 0.3, 0.08, 0.2, wood, 0, -H / 2 - 0.1, 0.08, g);
  const cm = new THREE.MeshStandardMaterial({ color: c, roughness: 0.9, side: THREE.DoubleSide }); for (const s of [-1, 1]) { const geo = new THREE.PlaneGeometry(W * 0.4, H + 0.4, 12, 1); const p = geo.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, Math.sin(p.getX(i) * 18) * 0.05); geo.computeVertexNormals();
    const cu = new THREE.Mesh(geo, cm); cu.position.set(s * (W / 2 + 0.05), -0.1, 0.12); g.add(cu); } const rod = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, W + 0.9, 8), mat(0xc8a040, { metalness: 0.7 })); rod.rotation.z = Math.PI / 2; rod.position.set(0, H / 2 + 0.2, 0.14); g.add(rod);
  return sh(g); }
export function painting(o = {}) { const g = new THREE.Group(), W = o.w ?? 0.9, H = o.h ?? 0.7, r = rng(o.seed ?? 4);
  const t = canvasTex(256, 200, (c, w, h) => { const sky = c.createLinearGradient(0, 0, 0, h); sky.addColorStop(0, '#7ab0e0'); sky.addColorStop(1, '#f0d8a8'); c.fillStyle = sky; c.fillRect(0, 0, w, h); c.fillStyle = '#4a7a3a'; c.beginPath(); c.moveTo(0, h * 0.7); for (let x = 0; x <= w; x += 16) c.lineTo(x, h * (0.55 + r() * 0.15)); c.lineTo(w, h); c.lineTo(0, h); c.fill(); c.fillStyle = '#f8e080'; c.beginPath(); c.arc(w * 0.75, h * 0.25, 18, 0, 7); c.fill(); });
  const pic = new THREE.Mesh(new THREE.PlaneGeometry(W, H), new THREE.MeshStandardMaterial({ map: t, roughness: 0.7 })); pic.position.z = 0.02; g.add(pic); frame(W, H, 0.07, mat(0xb8902a, { metalness: 0.6, roughness: 0.35 }), g, 0.03); return sh(g); }
export function plant(o = {}) { const g = new THREE.Group(), r = rng(o.seed ?? 5); const pot = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.15, 0.35, 14), mat(0xb8603a)); pot.position.y = 0.17; g.add(pot);
  for (let i = 0; i < 9; i++) { const lf = new THREE.Mesh(new THREE.SphereGeometry(0.14, 8, 6), mat([0x3a8a3a, 0x2a6a2a, 0x4a9a3a][i % 3], { roughness: 0.7 })); const a = i / 9 * Math.PI * 2; lf.scale.set(0.6, 1.6, 0.35); lf.position.set(Math.cos(a) * 0.14, 0.5 + r() * 0.25, Math.sin(a) * 0.14); lf.rotation.set(Math.sin(a) * 0.5, a, -Math.cos(a) * 0.5); g.add(lf); } return sh(g); }
export function candle(o = {}) { const g = new THREE.Group(); const c = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.04, 0.22, 10), mat(0xf4ecd8)); c.position.y = 0.11; g.add(c);
  const fl = new THREE.Mesh(new THREE.SphereGeometry(0.025, 8, 6), new THREE.MeshBasicMaterial({ color: 0xffd070 })); fl.scale.y = 1.8; fl.position.y = 0.26; g.add(fl); const L = new THREE.PointLight(0xffb060, 0.8, 4, 1.8); L.position.y = 0.3; g.add(L); g.userData.light = L; g.userData.flame = fl; return g; }
export function chandelier(o = {}) { const g = new THREE.Group(), iron = mat(0x2a2420, { metalness: 0.6, roughness: 0.4 }); const ring = new THREE.Mesh(new THREE.TorusGeometry(0.7, 0.04, 8, 32), iron); ring.rotation.x = Math.PI / 2; g.add(ring);
  const chain = new THREE.Mesh(new THREE.CylinderGeometry(0.015, 0.015, 1.2, 6), iron); chain.position.y = 0.6; g.add(chain); for (let i = 0; i < 8; i++) { const a = i / 8 * Math.PI * 2, c = candle(); c.position.set(Math.cos(a) * 0.7, 0.02, Math.sin(a) * 0.7); c.userData.light.intensity = i % 2 ? 0 : 1.6; c.userData.light.distance = 9; g.add(c); } return g; }
export function throne(o = {}) { const g = new THREE.Group(), gold = mat(0xd8a830, { metalness: 0.8, roughness: 0.3 }), velvet = mat(o.color ?? 0x8a1a2a, { roughness: 0.8 });
  box(1.0, 0.45, 0.9, gold, 0, 0.22, 0, g); box(0.9, 0.12, 0.8, velvet, 0, 0.5, 0.02, g); box(1.0, 1.7, 0.15, gold, 0, 1.15, -0.4, g); box(0.8, 1.3, 0.06, velvet, 0, 1.15, -0.31, g);
  for (const s of [-1, 1]) { box(0.12, 0.35, 0.85, gold, s * 0.5, 0.72, 0, g); const k = new THREE.Mesh(new THREE.SphereGeometry(0.1, 12, 8), gold); k.position.set(s * 0.45, 2.05, -0.4); g.add(k); }
  const top = new THREE.Mesh(new THREE.ConeGeometry(0.18, 0.35, 5), gold); top.position.set(0, 2.15, -0.4); g.add(top); return sh(g); }
export function banner(o = {}) { const g = new THREE.Group(), c = o.color ?? 0x8a1a2a; const t = canvasTex(128, 256, (cx, w, h) => { cx.fillStyle = '#' + new THREE.Color(c).getHexString(); cx.fillRect(0, 0, w, h); cx.fillStyle = '#e8c040'; cx.fillRect(8, 8, w - 16, 6); cx.beginPath(); cx.moveTo(w / 2, 70); cx.lineTo(w / 2 + 26, 110); cx.lineTo(w / 2, 150); cx.lineTo(w / 2 - 26, 110); cx.fill(); });
  const cl = new THREE.Mesh(new THREE.PlaneGeometry(0.8, 1.9, 1, 8), new THREE.MeshStandardMaterial({ map: t, roughness: 0.9, side: THREE.DoubleSide })); cl.position.y = -0.95; g.add(cl); const rod = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 1.0, 8), mat(0xc8a040, { metalness: 0.7 })); rod.rotation.z = Math.PI / 2; g.add(rod); return sh(g); }
export function kitchenStove(o = {}) { const g = new THREE.Group(), iron = mat(0x2a2a2e, { metalness: 0.5, roughness: 0.5 }); box(1.2, 0.9, 0.7, iron, 0, 0.45, 0, g); box(0.5, 0.35, 0.04, mat(0x1a1008), 0, 0.4, 0.36, g);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(0.4, 0.25), new THREE.MeshBasicMaterial({ color: 0xff7a20 })); fl.position.set(0, 0.38, 0.385); g.add(fl);
  const pot = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.2, 0.3, 16), mat(0x6a6a72, { metalness: 0.6, roughness: 0.4 })); pot.position.set(-0.25, 1.05, 0); g.add(pot); const pipe = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.07, 2.5, 10), iron); pipe.position.set(0.35, 2.1, -0.2); g.add(pipe); return sh(g); }
export function cupboard(o = {}) { const g = new THREE.Group(), wood = new THREE.MeshStandardMaterial({ map: TEX.planks(o.color ?? 0x8a5a32, 6), roughness: 0.8 }); box(1.4, 1.0, 0.6, wood, 0, 0.5, 0, g); box(1.5, 0.06, 0.66, mat(0x6a4224), 0, 1.03, 0, g);
  for (const s of [-1, 1]) { box(0.62, 0.8, 0.03, wood, s * 0.33, 0.5, 0.31, g); const k = new THREE.Mesh(new THREE.SphereGeometry(0.03, 8, 6), mat(0xc8a040, { metalness: 0.8 })); k.position.set(s * 0.08, 0.6, 0.34); g.add(k); }
  box(1.4, 0.05, 0.25, wood, 0, 1.9, -0.17, g); for (let i = 0; i < 5; i++) { const pl = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, 0.02, 16), mat(0xf4f0e8)); pl.rotation.x = Math.PI / 2 - 0.2; pl.position.set(-0.5 + i * 0.25, 2.03, -0.15); g.add(pl); } return sh(g); }
function rugMesh(w, d, c1, c2) { const t = canvasTex(256, 256, (c, W, H) => { c.fillStyle = c1; c.fillRect(0, 0, W, H); c.strokeStyle = c2; c.lineWidth = 14; c.strokeRect(14, 14, W - 28, H - 28); c.lineWidth = 4; c.strokeRect(34, 34, W - 68, H - 68); c.fillStyle = c2; for (let i = 0; i < 5; i++) { c.beginPath(); c.arc(W / 2, H / 2, 20 + i * 18, 0, 7); c.globalAlpha = 0.25; c.fill(); } c.globalAlpha = 1; });
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d), new THREE.MeshStandardMaterial({ map: t, roughness: 1 })); m.rotation.x = -Math.PI / 2; m.position.y = 0.012; m.receiveShadow = true; m.name = 'ok:rug'; return m; }
const put = (g, o, x, z, ry = 0, s = S, y = 0) => { o.position.set(x, y, z); o.rotation.y = ry; o.scale.multiplyScalar(s); g.add(o); return o; };

export function buildRoom(kind = 'living', o = {}) {
  const W = o.w ?? 12, D = o.d ?? 10, H = o.h ?? 5.2, cfg = { kitchen: [0xf0e0c0, 0x7a5a3a, 'wood', 0x9a6a3a], bedroom: [0xd8e4f0, 0x6a7ab0, 'wood', 0xa87a4e], classroom: [0xf0ead8, 0x4a7a5a, 'wood', 0xb2854f],
    throne: [0xb8ae96, 0x8a1a2a, 'tile', 0x8a8070], tavern: [0xd8c0a0, 0x5a3a20, 'wood', 0x6a4224], cave: [0x6a5a4a, 0x4a3a2a, 'tile', 0x5a4a3a], living: [0xf2e6cf, 0x7aa0c0, 'wood', 0xb2854f] }[kind];
  const R = room({ w: W, d: D, h: H, wall: o.wall ?? cfg[0], stripe: cfg[1], floor: cfg[2], floorColor: o.floor ?? cfg[3], windowWall: 'left', windows: 2 }); const g = new THREE.Group(); g.add(R);
  const back = -D / 2 + 0.05, A = { center: V(0, 0, 0), door: V(W / 2 - 1.5, 0, D / 2 - 1), window: V(-W / 2 + 0.6, 0, -D * 0.2) }, lights = [];
  const warm = (x, y, z, i = 3, dist = 12) => { const L = new THREE.PointLight(0xffc890, i, dist, 1.6); L.position.set(x, y, z); g.add(L); lights.push(L); return L; };
  if (kind !== 'cave') g.add(rugMesh(W * 0.45, D * 0.4, kind === 'throne' ? '#7a1a2a' : '#a84a3a', '#e8c070'));
  if (kind !== 'cave') { put(g, painting({ seed: 3 }), W * 0.15, back + 0.02, 0, S, H * 0.55); put(g, plant({ seed: 2 }), W / 2 - 0.8, back + 0.8); }
  switch (kind) {
    case 'kitchen': { put(g, kitchenStove(), -W * 0.2, back + 0.55); put(g, cupboard(), W * 0.18, back + 0.55); const t = put(g, table({ w: 1.8, d: 1.0 }), 0, 0.5); put(g, chair(), -1.6, 0.5, Math.PI / 2); put(g, chair(), 1.6, 0.5, -Math.PI / 2);
      put(g, barrel({ seed: 3 }), -W / 2 + 1.0, D / 2 - 1.5); put(g, crate(0.6, 2), -W / 2 + 1.0, D / 2 - 2.8); warm(-W * 0.2, 2.2, back + 1.5, 2.5); A.table = V(0, 0, 0.5); A.stove = V(-W * 0.2, 0, back + 2); A.seat = V(-1.6, 0, 0.5); break; }
    case 'bedroom': { const bed = new THREE.Group(); { const wood = mat(0x6a4224); box(1.6, 0.4, 2.3, wood, 0, 0.3, 0, bed); box(1.5, 0.25, 2.2, mat(0xf4f0e8), 0, 0.6, 0, bed); box(1.52, 0.2, 1.4, mat(0x4a6ab0), 0, 0.7, 0.35, bed); box(0.6, 0.18, 0.4, mat(0xffffff), 0, 0.78, -0.85, bed); box(1.7, 1.2, 0.1, wood, 0, 0.7, -1.15, bed); } sh(bed);
      put(g, bed, -W * 0.15, back + 2.1); put(g, bookshelf({ seed: 5 }), W * 0.25, back + 0.35); const c = put(g, candle(), -W * 0.15 + 2, back + 0.7, 0, S, 0.9); put(g, table({ w: 0.6, d: 0.5, h: 0.55 }), -W * 0.15 + 2, back + 0.7);
      warm(-W * 0.15 + 2, 2.2, back + 1.2, 2.2); A.bed = V(-W * 0.15, 0, back + 2.1); break; }
    case 'classroom': { const board = new THREE.Group(); box(4.5, 1.8, 0.06, mat(0x1f3a2a), 0, 0, 0, board); frame(4.5, 1.8, 0.1, mat(0x8a5a32), board, 0.02); put(g, board, 0, back + 0.05, 0, 1, H * 0.48);
      for (let r = 0; r < 2; r++) for (let c = -1; c <= 1; c++) { put(g, table({ w: 1.2, d: 0.7, h: 0.75 }), c * 2.8, -0.5 + r * 2.6); put(g, chair(), c * 2.8, 0.3 + r * 2.6, Math.PI); }
      put(g, table({ w: 1.8, d: 0.9 }), W * 0.3, back + 1.5); put(g, bookshelf({ seed: 7 }), -W / 2 + 0.6, back + 1.6, Math.PI / 2); warm(0, H - 0.5, 0, 2.5, 16); A.desk = V(W * 0.3, 0, back + 2.4); A.board = V(0, 0, back + 1.5); break; }
    case 'throne': { put(g, throne(), 0, back + 1.4, 0, S * 1.2); for (const s of [-1, 1]) { put(g, banner({ color: 0x8a1a2a }), s * W * 0.3, back + 0.08, 0, S, H * 0.82); const p = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.4, H, 12), new THREE.MeshStandardMaterial({ map: TEX.stoneWall(0xb8ae96, 7, 1, 2), roughness: 0.9 })); p.position.set(s * W * 0.38, H / 2, -D * 0.1); g.add(p);
        const c = candle(); put(g, c, s * 1.6, back + 1.2, 0, S * 1.4, 0); } const ch = chandelier(); ch.position.set(0, H - 1.2, 0); ch.scale.setScalar(S); g.add(ch); warm(0, H - 1.6, 0, 3.5, 18); A.throne = V(0, 0, back + 1.4); A.seat = V(0, 0, back + 1.5); break; }
    case 'tavern': { const fp = put(g, fireplace(), -W * 0.25, back + 0.4); for (const [x, z] of [[1.5, 0], [-2, 1.8], [2.8, 2.6]]) { put(g, table({ w: 1.4, d: 0.9 }), x, z); put(g, bench(1.4), x, z + 1.0); put(g, bench(1.4), x, z - 1.0, Math.PI); }
      for (let i = 0; i < 3; i++) put(g, barrel({ seed: i + 4 }), W / 2 - 0.9, back + 0.8 + i * 1.2); put(g, bookshelf({ seed: 9, w: 1.2 }), W * 0.15, back + 0.35); warm(-W * 0.25, 1.6, back + 1.6, 4, 14); g.userData.fire = fp.userData.fire; A.fire = V(-W * 0.25, 0, back + 2); A.table = V(1.5, 0, 0); break; }
    case 'cave': { const rock = mat(0x5a4a3a, { roughness: 1, flatShading: true }); const r = rng(o.seed ?? 3); for (let i = 0; i < 26; i++) { const s = 0.6 + r() * 1.6; const m = new THREE.Mesh(new THREE.DodecahedronGeometry(s, 0), rock); const a = r() * Math.PI * 2; m.position.set(Math.cos(a) * W * 0.42, r() * H * 0.6, Math.sin(a) * D * 0.42); m.rotation.set(r() * 3, r() * 3, 0); g.add(m); }
      for (let i = 0; i < 9; i++) { const st = new THREE.Mesh(new THREE.ConeGeometry(0.18 + r() * 0.2, 0.8 + r() * 1.2, 6), rock); st.rotation.x = Math.PI; st.position.set((r() - 0.5) * W * 0.7, H - 0.4, (r() - 0.5) * D * 0.7); g.add(st); }
      const crys = mat(0x6ad8ff, { emissive: 0x2a8ac8, emissiveIntensity: 1.4, roughness: 0.2 }); for (let i = 0; i < 7; i++) { const c = new THREE.Mesh(new THREE.OctahedronGeometry(0.15 + r() * 0.2, 0), crys); c.scale.y = 2.2; c.position.set((r() - 0.5) * W * 0.8, 0.2, -D * 0.35 + r() * 0.6); c.rotation.z = (r() - 0.5) * 0.8; g.add(c); }
      const L = new THREE.PointLight(0x6ad8ff, 3, 10, 1.6); L.position.set(0, 1.0, -D * 0.3); g.add(L); lights.push(L); put(g, fire({ size: 0.6 }), 0, 1.0, 0, 1); A.fire = V(0, 0, 1); break; }
    default: { put(g, fireplace(), 0, back + 0.4); put(g, bookshelf({ seed: 3 }), -W * 0.3, back + 0.35); put(g, bookshelf({ seed: 4 }), W * 0.3, back + 0.35); put(g, table({ w: 1.2, d: 0.8, h: 0.5 }), 0, 0.5); put(g, chair(), -1.8, 0.8, 0.6); put(g, chair(), 1.8, 0.8, -0.6);
      warm(0, 1.6, back + 1.6, 3.5, 14); A.fire = V(0, 0, back + 2); A.seat = V(-1.8, 0, 0.8); }
  }
  if (kind !== 'cave') { const win = windowCurtains({ color: kind === 'throne' ? 0x8a1a2a : 0x3a5a8a }); win.position.set(-W / 2 + 0.03, H * 0.5, -D * 0.2); win.rotation.y = Math.PI / 2; win.scale.setScalar(S); g.add(win); g.userData.windowGlass = win.userData.glass; }
  const update = t => { g.traverse(c => { if (c.userData.fire) c.userData.fire.userData.update(t); if (c.isPointLight && c.parent && c.parent.userData.flame) c.intensity = (c.userData.base ?? (c.userData.base = c.intensity)) * (0.85 + 0.15 * Math.sin(t * 11 + c.id)); }); };
  g.traverse(c => { if (c.isMesh) c.userData.noBlock = c.userData.noBlock ?? false; });
  return { group: g, anchors: A, lights, update, room: R };
}

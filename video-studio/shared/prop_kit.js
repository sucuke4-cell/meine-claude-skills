// prop_kit.js — REAL objects instead of single blocks (skill: object-craft).
// Every builder returns a THREE.Group: origin = ground centre, front = +z, sizes in metres, deterministic (seed), shadows on.
// Rule of thumb from the reference study: a named object is never one box — it is built from 5-40 parts with
// trim, depth (recesses, overhangs), bevelled/rounded edges, wear and one "readable silhouette" detail (spokes, hoops, beams).
//   wheel(r, spokes) · cart(o) · barrel(o) · crate(s) · sack() · bread() · table/chair/bench(o) · ladder(h)
//   timberHouse(o)  (half-timbered, jettied upper floor, dormers, shutters, lit windows, flower boxes, chimney)
//   marketStall(o) · well(o) · lantern(o) · fence(len) · archGate(o) · haystack() · signboard(text)
//   cumulus(seed, size) puffy cartoon clouds · TEX.cobble/stoneWall/roofTiles/planks/plaster canvas textures
import * as THREE from 'three';
import { mat, rng, canvasTex } from './world_kit.js';

const V = (x, y, z) => new THREE.Vector3(x, y, z);
// window/door frame as 4 bars around an opening (never a solid box in front of the glass)
export function frame(w, h, t, m, p, z = 0.05) { box(w + 2 * t, t, t, m, 0, h / 2 + t / 2, z, p); box(w + 2 * t, t, t, m, 0, -h / 2 - t / 2, z, p); box(t, h, t, m, -w / 2 - t / 2, 0, z, p); box(t, h, t, m, w / 2 + t / 2, 0, z, p); }
const shadow = g => { g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } }); return g; };
const box = (w, h, d, m, x = 0, y = 0, z = 0, p) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); if (p) p.add(b); return b; };
const cyl = (r1, r2, h, m, seg = 12, p) => { const c = new THREE.Mesh(new THREE.CylinderGeometry(r1, r2, h, seg), m); if (p) p.add(c); return c; };
// rounded box (soft edges catch the rim light — the "toy" look of the reference)
export function rbox(w, h, d, r = 0.04, m) {
  const s = new THREE.Shape(), x = -w / 2 + r, y = -h / 2 + r, W = w - 2 * r, H = h - 2 * r;
  s.moveTo(x, y - r); s.lineTo(x + W, y - r); s.quadraticCurveTo(x + W + r, y - r, x + W + r, y); s.lineTo(x + W + r, y + H); s.quadraticCurveTo(x + W + r, y + H + r, x + W, y + H + r);
  s.lineTo(x, y + H + r); s.quadraticCurveTo(x - r, y + H + r, x - r, y + H); s.lineTo(x - r, y); s.quadraticCurveTo(x - r, y - r, x, y - r);
  const g = new THREE.ExtrudeGeometry(s, { depth: Math.max(0.001, d - 2 * r), bevelEnabled: true, bevelThickness: r, bevelSize: r * 0.6, bevelSegments: 2, curveSegments: 4 }); g.translate(0, 0, -(d - 2 * r) / 2);
  return new THREE.Mesh(g, m);
}

// ---------------- TEXTURES (canvas, deterministic) ----------------
const shade = (hex, k) => { const c = new THREE.Color(hex); c.multiplyScalar(k); return '#' + c.getHexString(); };
export const TEX = {
  // irregular cobblestones with dark gaps and a light top edge per stone
  cobble(base = 0x8e8a84, seed = 1, rep = 6) { const r = rng(seed); const t = canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = shade(base, 0.38); g.fillRect(0, 0, w, h);
    for (let row = 0; row < 16; row++) { let x = -10 + r() * 10; const cy0 = row * (h / 15.5); while (x < w + 20) { const rx = 11 + r() * 13, ry = 10 + r() * 8, cx = x + rx, cy = cy0 + (r() - 0.5) * 8;
      g.save(); g.translate(cx, cy); g.rotate((r() - 0.5) * 0.9); g.beginPath(); const k0 = 5 + Math.floor(r() * 4); for (let a = 0; a < k0; a++) { const ang = a / k0 * Math.PI * 2 + r() * 0.3, k = 0.78 + r() * 0.3; g.lineTo(Math.cos(ang) * rx * k, Math.sin(ang) * ry * k); } g.closePath();
      const tone = 0.72 + r() * 0.42, warm = r() < 0.15; g.fillStyle = warm ? shade(0x9a8a78, tone) : shade(base, tone); g.fill();
      g.strokeStyle = 'rgba(255,255,255,0.16)'; g.lineWidth = 2.5; g.stroke(); g.fillStyle = 'rgba(0,0,0,0.12)'; g.beginPath(); g.ellipse(rx * 0.15, ry * 0.25, rx * 0.6, ry * 0.4, 0, 0, 7); g.fill(); g.restore(); x += rx * 2 + 3 + r() * 4; } } });
    t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep); return t; },
  // big stone blocks with mortar lines and per-block colour variation (castle walls, well, gate)
  stoneWall(base = 0xb8ae96, seed = 2, rx = 4, ry = 4) { const r = rng(seed); const t = canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = shade(base, 0.55); g.fillRect(0, 0, w, h); const rows = 8, bh = h / rows;
    for (let row = 0; row < rows; row++) { let x = (row % 2) * -40; while (x < w) { const bw = 60 + r() * 50; g.fillStyle = shade(base, 0.8 + r() * 0.3); g.fillRect(x + 3, row * bh + 3, bw - 6, bh - 6);
      g.fillStyle = 'rgba(255,255,255,0.12)'; g.fillRect(x + 3, row * bh + 3, bw - 6, 4); g.fillStyle = 'rgba(0,0,0,0.15)'; g.fillRect(x + 3, row * bh + bh - 7, bw - 6, 4);
      for (let k = 0; k < 6; k++) { g.fillStyle = `rgba(0,0,0,${0.04 + r() * 0.06})`; g.fillRect(x + r() * bw, row * bh + r() * bh, 2 + r() * 6, 2 + r() * 4); } x += bw; } } });
    t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, ry); return t; },
  // overlapping roof tiles (rows of rounded scallops with a shadow under each row)
  roofTiles(base = 0x9a4a32, seed = 3) { const r = rng(seed); const t = canvasTex(256, 256, (g, w, h) => {
    g.fillStyle = shade(base, 0.6); g.fillRect(0, 0, w, h); const rows = 8, th = h / rows, tw = w / 6;
    for (let row = 0; row < rows; row++) for (let i = -1; i < 7; i++) { const x = i * tw + (row % 2) * tw / 2, y = row * th; g.fillStyle = shade(base, 0.85 + r() * 0.3);
      g.beginPath(); g.moveTo(x + 2, y); g.lineTo(x + tw - 2, y); g.lineTo(x + tw - 2, y + th * 0.7); g.quadraticCurveTo(x + tw / 2, y + th * 1.15, x + 2, y + th * 0.7); g.closePath(); g.fill();
      g.fillStyle = 'rgba(0,0,0,0.25)'; g.fillRect(x + 2, y, tw - 4, 3); } });
    t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; },
  planks(base = 0x8a5a32, seed = 4, rep = 1) { const r = rng(seed); const t = canvasTex(256, 256, (g, w, h) => {
    g.fillStyle = shade(base, 1); g.fillRect(0, 0, w, h); const n = 6, pw = w / n;
    for (let i = 0; i < n; i++) { g.fillStyle = shade(base, 0.85 + r() * 0.3); g.fillRect(i * pw + 1, 0, pw - 2, h); g.strokeStyle = 'rgba(0,0,0,0.12)';
      for (let k = 0; k < 5; k++) { g.beginPath(); const x0 = i * pw + 4 + r() * (pw - 8); g.moveTo(x0, 0); g.bezierCurveTo(x0 + 6, h * 0.3, x0 - 6, h * 0.6, x0 + 3, h); g.stroke(); }
      g.fillStyle = 'rgba(0,0,0,0.35)'; g.fillRect(i * pw, 0, 2, h); g.fillStyle = 'rgba(30,20,10,0.6)'; g.fillRect(i * pw + pw / 2 - 2, 10, 4, 4); g.fillRect(i * pw + pw / 2 - 2, h - 14, 4, 4); } });
    t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep); return t; },
  plaster(base = 0xf0e6d0, seed = 5) { const r = rng(seed); const t = canvasTex(256, 256, (g, w, h) => {
    g.fillStyle = shade(base, 1); g.fillRect(0, 0, w, h); for (let i = 0; i < 260; i++) { g.fillStyle = `rgba(${r() > 0.5 ? '255,255,255' : '90,70,50'},${0.03 + r() * 0.05})`; g.beginPath(); g.arc(r() * w, r() * h, 2 + r() * 10, 0, 7); g.fill(); }
    const grd = g.createLinearGradient(0, h * 0.75, 0, h); grd.addColorStop(0, 'rgba(80,60,40,0)'); grd.addColorStop(1, 'rgba(80,60,40,0.25)'); g.fillStyle = grd; g.fillRect(0, 0, w, h); });
    t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; },
};

// ---------------- WHEELS / CARTS ----------------
export function wheel(r = 0.55, spokes = 10, color = 0x6a4224) {
  const g = new THREE.Group(), wm = mat(color, { roughness: 0.8 }), iron = mat(0x2a2a2e, { roughness: 0.5, metalness: 0.5 });
  const rim = new THREE.Mesh(new THREE.TorusGeometry(r, r * 0.09, 8, 32), wm); g.add(rim);
  const tyre = new THREE.Mesh(new THREE.TorusGeometry(r + r * 0.07, r * 0.035, 6, 32), iron); g.add(tyre);
  const hub = cyl(r * 0.16, r * 0.16, r * 0.34, wm, 12, g); hub.rotation.x = Math.PI / 2; const cap = cyl(r * 0.09, r * 0.09, r * 0.4, iron, 10, g); cap.rotation.x = Math.PI / 2;
  for (let i = 0; i < spokes; i++) { const a = i / spokes * Math.PI * 2; const s = box(r * 0.06, r * 0.9, r * 0.06, wm, Math.cos(a) * r * 0.5, Math.sin(a) * r * 0.5, 0, g); s.rotation.z = a - Math.PI / 2; }
  return shadow(g); // axis = z (rotate y by PI/2 to mount on an x-axle)
}
// two-wheeled hand cart / farm cart: plank bed, slatted sides with posts, spoked wheels on an axle, shafts in front
export function cart(o = {}) {
  const { len = 2.6, wid = 1.4, wood = 0x8a5a32, wheelR = 0.62, seed = 1, sides = true, load = null } = o; const r = rng(seed);
  const g = new THREE.Group(), pm = new THREE.MeshStandardMaterial({ map: TEX.planks(wood, seed), roughness: 0.8 }), dark = mat(new THREE.Color(wood).multiplyScalar(0.6).getHex(), { roughness: 0.85 });
  const bedY = wheelR + 0.08; const n = 6;
  for (let i = 0; i < n; i++) box(wid / n - 0.02, 0.07, len, pm, -wid / 2 + (i + 0.5) * wid / n, bedY, 0, g);                       // floor planks
  for (const s of [-1, 1]) box(0.1, 0.12, len + 0.1, dark, s * (wid / 2 - 0.05), bedY - 0.09, 0, g);                                  // frame beams
  if (sides) { for (const s of [-1, 1]) { for (let k = 0; k < 4; k++) box(0.07, 0.6, 0.07, dark, s * (wid / 2 - 0.02), bedY + 0.32, -len / 2 + 0.1 + k * (len - 0.2) / 3, g);
      for (let k = 0; k < 2; k++) box(0.05, 0.12, len, pm, s * (wid / 2 + 0.02), bedY + 0.22 + k * 0.26, 0, g); }
    for (let k = 0; k < 2; k++) box(wid, 0.12, 0.05, pm, 0, bedY + 0.22 + k * 0.26, -len / 2 - 0.02, g); }
  const axle = cyl(0.05, 0.05, wid + 0.5, mat(0x2a2a2e, { metalness: 0.5, roughness: 0.5 }), 8, g); axle.rotation.z = Math.PI / 2; axle.position.set(0, wheelR, 0.1);
  const wheels = [-1, 1].map(s => { const w = wheel(wheelR, 10, wood * 0 + 0x5a3a20); w.rotation.y = Math.PI / 2; w.position.set(s * (wid / 2 + 0.2), wheelR, 0.1); g.add(w); return w; });
  for (const s of [-1, 1]) { const sh = box(0.08, 0.08, 1.9, dark, s * 0.45, bedY - 0.05, len / 2 + 0.9, g); sh.rotation.x = 0.18; }               // shafts
  box(0.9, 0.06, 0.06, dark, 0, bedY - 0.2, len / 2 + 1.75, g);
  if (load === 'hay') { const hay = haystack(1.1); hay.scale.set(wid * 0.8, 0.6, len * 0.55); hay.position.y = bedY + 0.05; g.add(hay); }
  else if (load === 'goods') { [[-0.3, -0.5], [0.35, -0.3], [0, 0.45]].forEach(([x, z], i) => { const c = i === 1 ? barrel({ h: 0.8, r: 0.3, seed: seed + i }) : crate(0.55, seed + i); c.position.set(x, bedY + 0.04, z); c.rotation.y = r() * 0.5; g.add(c); }); const s = sack(); s.position.set(-0.35, bedY + 0.04, 0.6); g.add(s); }
  g.userData.wheels = wheels; g.userData.wheelR = wheelR; // roll: w.rotation.x = distance / wheelR
  return shadow(g);
}

// ---------------- BARRELS / CRATES / SACKS / FOOD ----------------
export function barrel(o = {}) {
  const { h = 1.0, r = 0.38, wood = 0x8a5530, seed = 1 } = o; const pts = []; for (let i = 0; i <= 12; i++) { const u = i / 12; pts.push(new THREE.Vector2(r * (0.82 + 0.18 * Math.sin(u * Math.PI)), u * h)); }
  const stave = canvasTex(256, 64, (g2, w, hh) => { const rr = rng(seed); for (let i = 0; i < 16; i++) { g2.fillStyle = shade(wood, 0.8 + rr() * 0.35); g2.fillRect(i * w / 16, 0, w / 16, hh); g2.fillStyle = 'rgba(0,0,0,0.35)'; g2.fillRect(i * w / 16, 0, 2, hh); } });
  const g = new THREE.Group(); const body = new THREE.Mesh(new THREE.LatheGeometry(pts, 24), new THREE.MeshStandardMaterial({ map: stave, roughness: 0.75 })); g.add(body);
  const lid = new THREE.Mesh(new THREE.CircleGeometry(r * 0.8, 24), mat(new THREE.Color(wood).multiplyScalar(0.75).getHex())); lid.rotation.x = -Math.PI / 2; lid.position.y = h - 0.01; g.add(lid);
  const iron = mat(0x3a3a3e, { metalness: 0.6, roughness: 0.4 }); for (const u of [0.12, 0.38, 0.62, 0.88]) { const rad = r * (0.82 + 0.18 * Math.sin(u * Math.PI)) + 0.012; const hoop = new THREE.Mesh(new THREE.TorusGeometry(rad, 0.018, 6, 28), iron); hoop.rotation.x = Math.PI / 2; hoop.position.y = u * h; g.add(hoop); }
  return shadow(g);
}
export function crate(s = 0.7, seed = 1, wood = 0xb08048) {
  const g = new THREE.Group(), pm = new THREE.MeshStandardMaterial({ map: TEX.planks(wood, seed), roughness: 0.8 }), fm = mat(new THREE.Color(wood).multiplyScalar(0.7).getHex(), { roughness: 0.85 });
  box(s * 0.94, s * 0.94, s * 0.94, pm, 0, s / 2, 0, g); const e = s * 0.08;
  for (const x of [-1, 1]) for (const z of [-1, 1]) box(e, s, e, fm, x * (s / 2 - e / 2), s / 2, z * (s / 2 - e / 2), g);            // corner posts
  for (const y of [e / 2, s - e / 2]) for (const z of [-1, 1]) box(s, e, e, fm, 0, y, z * (s / 2 - e / 2), g);
  for (const z of [-1, 1]) { const d = box(s * 1.25, e * 0.8, e * 0.6, fm, 0, s / 2, z * (s / 2 + 0.005), g); d.rotation.z = Math.PI / 4; }   // diagonal brace front/back
  return shadow(g);
}
export function sack(color = 0xc8a878) { const g = new THREE.Group(); const m = mat(color, { roughness: 1 });
  const b = new THREE.Mesh(new THREE.SphereGeometry(0.28, 14, 10), m); b.scale.set(1, 1.25, 0.8); b.position.y = 0.32; g.add(b);
  const neck = cyl(0.07, 0.12, 0.16, m, 10, g); neck.position.y = 0.68; const tie = new THREE.Mesh(new THREE.TorusGeometry(0.075, 0.018, 6, 14), mat(0x6a4a2a)); tie.rotation.x = Math.PI / 2; tie.position.y = 0.66; g.add(tie); return shadow(g); }
export function bread(l = 0.34) { const g = new THREE.Group(); const m = mat(0xc8843a, { roughness: 0.6 }); const b = new THREE.Mesh(new THREE.SphereGeometry(l / 2, 16, 10), m); b.scale.set(1, 0.6, 0.62); b.position.y = l * 0.18; g.add(b);
  for (let i = 0; i < 3; i++) { const c = box(0.012, 0.01, l * 0.36, mat(0xf0d090), -l * 0.22 + i * l * 0.22, l * 0.36, 0, g); c.rotation.y = 0.6; } return shadow(g); }

// ---------------- FURNITURE ----------------
export function table(o = {}) { const { w = 1.6, d = 0.9, h = 0.78, wood = 0x7a4a2a } = o; const g = new THREE.Group(), m = new THREE.MeshStandardMaterial({ map: TEX.planks(wood, 7), roughness: 0.7 }), lm = mat(new THREE.Color(wood).multiplyScalar(0.7).getHex());
  const top = rbox(w, 0.07, d, 0.02, m); top.position.y = h; g.add(top); for (const x of [-1, 1]) for (const z of [-1, 1]) { const l = cyl(0.04, 0.035, h, lm, 8, g); l.position.set(x * (w / 2 - 0.1), h / 2, z * (d / 2 - 0.1)); }
  box(w - 0.2, 0.08, 0.04, lm, 0, h - 0.1, d / 2 - 0.1, g); box(w - 0.2, 0.08, 0.04, lm, 0, h - 0.1, -d / 2 + 0.1, g); return shadow(g); }
export function chair(wood = 0x7a4a2a) { const g = new THREE.Group(), m = mat(wood, { roughness: 0.75 }); const seat = rbox(0.48, 0.05, 0.46, 0.015, m); seat.position.y = 0.46; g.add(seat);
  for (const x of [-1, 1]) for (const z of [-1, 1]) { const l = cyl(0.025, 0.022, 0.46 + (z < 0 ? 0.5 : 0), m, 6, g); l.position.set(x * 0.2, (0.46 + (z < 0 ? 0.5 : 0)) / 2, z * 0.19); }
  for (const y of [0.72, 0.9]) box(0.42, 0.05, 0.025, m, 0, y, -0.19, g); return shadow(g); }
export function bench(len = 1.8, wood = 0x7a4a2a) { const g = new THREE.Group(), m = mat(wood, { roughness: 0.8 }); for (let i = 0; i < 3; i++) box(len, 0.05, 0.12, m, 0, 0.45, -0.14 + i * 0.14, g);
  for (const s of [-1, 1]) { box(0.06, 0.45, 0.4, mat(0x3a3a3e, { metalness: 0.4 }), s * (len / 2 - 0.15), 0.225, 0, g); } return shadow(g); }
export function ladder(h = 3) { const g = new THREE.Group(), m = mat(0x8a6a42); for (const s of [-1, 1]) box(0.06, h, 0.06, m, s * 0.22, h / 2, 0, g); for (let y = 0.3; y < h; y += 0.32) { const r2 = cyl(0.025, 0.025, 0.44, m, 6, g); r2.rotation.z = Math.PI / 2; r2.position.y = y; } return shadow(g); }
export function haystack(s = 1.2) { const g = new THREE.Group(), m = mat(0xd8b450, { roughness: 1 }); const b = new THREE.Mesh(new THREE.SphereGeometry(s, 14, 10, 0, Math.PI * 2, 0, Math.PI / 2), m); b.scale.y = 0.75; g.add(b);
  for (let i = 0; i < 40; i++) { const st = box(0.015, 0.25, 0.015, mat(0xe8c868), 0, 0, 0, g); const a = i * 2.4, rr = s * (0.6 + (i % 5) * 0.08); st.position.set(Math.cos(a) * rr, Math.sqrt(Math.max(0, s * s - rr * rr)) * 0.75 + 0.05, Math.sin(a) * rr); st.rotation.set(Math.sin(i) * 0.8, 0, Math.cos(i) * 0.8); } return shadow(g); }
export function signboard(text = 'BAKERY', color = '#f2d08a', w = 1.4) { const g = new THREE.Group(), wood = mat(0x5a3a20); const t = canvasTex(512, 160, (c, W, H) => { c.fillStyle = '#6a4224'; c.fillRect(0, 0, W, H); c.strokeStyle = '#3a2412'; c.lineWidth = 12; c.strokeRect(6, 6, W - 12, H - 12); c.fillStyle = color; c.font = 'bold 84px Georgia, serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(text, W / 2, H / 2 + 4); });
  const board = new THREE.Mesh(new THREE.BoxGeometry(w, w * 0.32, 0.06), [wood, wood, wood, wood, new THREE.MeshStandardMaterial({ map: t, roughness: 0.7 }), wood]); board.position.y = -0.45; g.add(board);
  box(0.05, 0.05, w * 0.55, mat(0x2a2a2e, { metalness: 0.5 }), 0, 0, w * 0.27, g); for (const s of [-1, 1]) box(0.012, 0.3, 0.012, mat(0x2a2a2e), s * w * 0.35, -0.15, 0.0, g); g.userData.board = board; return shadow(g); }

// ---------------- HALF-TIMBERED HOUSE ----------------
// stone or plaster ground floor, JETTIED (overhanging) upper floors, dark timber frame laid ON the wall (posts, rails, diagonal braces),
// recessed windows with frame + cross mullions + sill + shutters + warm glow, door with frame + handle + step, steep tiled gable roof with
// overhang + ridge + gable timbers, dormers, chimney (top position in userData.chimneyTop for smoke), flower boxes.
export function timberHouse(o = {}) {
  const { w = 6, d = 5, floors = 2, floorH = 2.8, wall = 0xf0e6cc, timber = 0x4a2e1c, roof = 0x9a4a32, stoneBase = true, seed = 1, lit = 0.8, dormers = true, shutters = 0x3a6a4a, flowers = true } = o;
  const r = rng(seed), g = new THREE.Group();
  const plM = new THREE.MeshStandardMaterial({ map: TEX.plaster(wall, seed), roughness: 0.9 }), stM = new THREE.MeshStandardMaterial({ map: TEX.stoneWall(0xb8ae96, seed, 2, 1), roughness: 0.95 });
  const tM = mat(timber, { roughness: 0.85 }), trimM = mat(0xe8e0d0), roofT = TEX.roofTiles(roof, seed); roofT.repeat.set(w / 1.5, 3); const roofM = new THREE.MeshStandardMaterial({ map: roofT, roughness: 0.8 });
  const glassM = () => new THREE.MeshStandardMaterial({ color: 0x5a7898, metalness: 0.3, emissive: 0xffc070, emissiveIntensity: r() < lit ? 0.9 + r() * 0.6 : 0, roughness: 0.2 });
  const shM = mat(shutters, { roughness: 0.7 }), fbM = mat(0x6a4224), flowerC = [0xe84a6a, 0xf2c230, 0xffffff, 0xb85ad8];
  let y = 0; const jetty = 0.35;
  for (let f = 0; f < floors; f++) {
    const ext = f * jetty, W = w + ext * 2 * 0.5, D = d + ext; // upper floors overhang front + sides
    const isStone = f === 0 && stoneBase; const body = box(W, floorH, D, isStone ? stM : plM, 0, y + floorH / 2, ext * 0.5, g); body.material = (isStone ? stM : plM).clone(); body.material.map = (isStone ? stM : plM).map.clone(); body.material.map.needsUpdate = true; body.material.map.repeat.set(W / 2.5, floorH / 2.5);
    const fz = ext * 0.5 + D / 2; // front face z
    if (f > 0) { box(W + 0.1, 0.22, D + 0.1, tM, 0, y + 0.11, ext * 0.5, g); for (let i = 0; i <= Math.round(W / 1.2); i++) { const k = box(0.14, 0.16, jetty + 0.2, tM, -W / 2 + 0.1 + i * (W - 0.2) / Math.round(W / 1.2), y - 0.05, fz - jetty / 2 + 0.05, g); } } // floor beam + joist ends under the overhang
    if (!isStone) { // timber frame on front + both sides (0.04 in front of the wall: no z-fight)
      const nP = Math.max(3, Math.round(W / 1.5)); for (let i = 0; i <= nP; i++) box(0.16, floorH, 0.08, tM, -W / 2 + 0.1 + i * (W - 0.2) / nP, y + floorH / 2, fz + 0.046, g);
      for (const yy of [0.12, floorH * 0.42, floorH - 0.1]) box(W, 0.14, 0.08, tM, 0, y + yy, fz + 0.052, g);
      for (const s of [-1, 1]) { for (const yy of [0.12, floorH - 0.1]) box(0.08, 0.14, D, tM, s * (W / 2 + 0.065), y + yy, ext * 0.5, g); for (let i = 0; i <= 3; i++) box(0.08, floorH, 0.16, tM, s * (W / 2 + 0.05), y + floorH / 2, ext * 0.5 - D / 2 + 0.08 + i * (D - 0.16) / 3, g);
        const br = box(0.08, floorH * 0.8, 0.14, tM, s * (W / 2 + 0.058), y + floorH * 0.5, ext * 0.5 + D * 0.25, g); br.rotation.x = s * 0.55; }
      for (const s of [-1, 1]) { const br = box(0.13, floorH * 0.62, 0.08, tM, s * (W / 2 - (W / nP) * 0.5), y + floorH * 0.3, fz + 0.05, g); br.rotation.z = s * 0.6; } }
    // windows (skip the door slot on the ground floor)
    const nW = Math.max(2, Math.round(W / 1.9)); for (let i = 0; i < nW; i++) { const x = -W / 2 + (i + 0.5) * W / nW; if (f === 0 && Math.abs(x) < 0.9) continue;
      const wy = y + floorH * (f === 0 ? 0.5 : 0.56), ww = 0.8, wh = f === 0 ? 1.0 : 1.1; const win = new THREE.Group(); win.position.set(x, wy, fz);
      frame(ww, wh, 0.08, tM, win, 0.06); box(ww, wh, 0.02, glassM(), 0, 0, 0.03, win);                              // frame + glass (glass in front of the frame back)
      box(ww, 0.05, 0.03, tM, 0, 0, 0.09, win); box(0.05, wh, 0.036, tM, 0, 0, 0.09, win); box(ww + 0.3, 0.07, 0.2, trimM, 0, -wh / 2 - 0.1, 0.12, win);   // mullions + sill
      if (shutters != null) for (const s of [-1, 1]) { const sh = box(ww * 0.5, wh, 0.05, shM, s * (ww * 0.75 + 0.1), 0, 0.08, win); for (let k = 0; k < 4; k++) box(ww * 0.42, 0.03, 0.02, mat(new THREE.Color(shutters).multiplyScalar(0.7).getHex()), s * (ww * 0.75 + 0.1), -wh / 2 + 0.15 + k * wh / 4, 0.12, win); }
      if (flowers && f > 0 && r() < 0.7) { box(ww + 0.1, 0.18, 0.22, fbM, 0, -wh / 2 - 0.25, 0.2, win); for (let k = 0; k < 6; k++) { const fl = new THREE.Mesh(new THREE.SphereGeometry(0.06, 6, 5), mat(flowerC[(k + i) % 4], { roughness: 0.6 })); fl.position.set(-ww / 2 + 0.1 + k * ww / 5.5, -wh / 2 - 0.12, 0.22); win.add(fl); } }
      g.add(win); }
    if (f === 0) { const door = new THREE.Group(); door.position.set(0, 0, fz); const dm = new THREE.MeshStandardMaterial({ map: TEX.planks(0x6a3e22, seed + 9), roughness: 0.7 });
      box(1.25, 2.25, 0.12, tM, 0, 1.12, 0.06, door); box(1.0, 2.05, 0.06, dm, 0, 1.03, 0.1, door); const knob = new THREE.Mesh(new THREE.SphereGeometry(0.04, 8, 6), mat(0xd8b040, { metalness: 0.8, roughness: 0.3 })); knob.position.set(0.35, 1.0, 0.15); door.add(knob);
      box(1.5, 0.12, 0.5, stM, 0, 0.06, 0.3, door); const lampP = lantern({ wall: true }); lampP.position.set(0.95, 2.1, 0.1); door.add(lampP); g.add(door); g.userData.doorZ = fz; }
    y += floorH;
  }
  // gable roof (two slanted slabs with overhang), ridge, gable wall triangles with timbers
  const ext = (floors - 1) * jetty, W = w + ext, D = d + ext, zc = ext * 0.5, rh = W * 0.55, slope = Math.atan2(rh, W / 2), sl = Math.hypot(W / 2, rh) + 0.45;
  for (const s of [-1, 1]) { const slab = new THREE.Mesh(new THREE.BoxGeometry(sl, 0.16, D + 0.7), [roofM, roofM, roofM, mat(timber), roofM, roofM]); slab.position.set(s * (W / 4 + 0.05), y + rh / 2, zc); slab.rotation.z = -s * slope; g.add(slab); }
  const ridge = cyl(0.12, 0.12, D + 0.8, mat(new THREE.Color(roof).multiplyScalar(0.7).getHex()), 8, g); ridge.rotation.x = Math.PI / 2; ridge.position.set(0, y + rh + 0.06, zc);
  const tri = new THREE.Shape([new THREE.Vector2(-W / 2, 0), new THREE.Vector2(W / 2, 0), new THREE.Vector2(0, rh)]); for (const s of [-1, 1]) { const gm = new THREE.Mesh(new THREE.ShapeGeometry(tri), plM); gm.position.set(0, y, zc + s * D / 2); if (s < 0) gm.rotation.y = Math.PI; g.add(gm);
    box(0.14, rh * 0.95, 0.08, tM, 0, y + rh * 0.47, zc + s * (D / 2 + 0.04), g); for (const k of [-1, 1]) { const b2 = box(0.12, rh * 0.75, 0.08, tM, k * W * 0.2, y + rh * 0.3, zc + s * (D / 2 + 0.04), g); b2.rotation.z = -k * 0.5; } }
  { const gw = new THREE.Group(); gw.position.set(0, y + rh * 0.38, zc + D / 2); frame(0.5, 0.6, 0.07, tM, gw, 0.08); box(0.5, 0.6, 0.02, glassM(), 0, 0, 0.04, gw); g.add(gw); }   // gable window
  if (dormers && W > 4.5) { const dx = W * 0.28; const dz = zc + D * 0.18; const dg = new THREE.Group(); dg.position.set(dx, y + rh * 0.3, dz);
    box(1.0, 1.0, 1.0, plM, 0, 0.3, 0, dg); box(0.6, 0.6, 0.02, glassM(), 0, 0.3, 0.51, dg); { const fr = new THREE.Group(); fr.position.set(0, 0.3, 0.5); frame(0.6, 0.6, 0.07, tM, fr, 0.04); dg.add(fr); }
    for (const s of [-1, 1]) { const rs = new THREE.Mesh(new THREE.BoxGeometry(0.8, 0.08, 1.3), roofM); rs.position.set(s * 0.3, 1.0, 0.05); rs.rotation.z = -s * 0.7; dg.add(rs); } g.add(dg); }
  const cx = -W * 0.28, ch = rh + 1.2; const chim = box(0.6, ch, 0.6, stM, cx, y + ch / 2, zc - D * 0.15, g); box(0.75, 0.12, 0.75, mat(0x6a6058), cx, y + ch + 0.075, zc - D * 0.15, g);
  g.userData.chimneyTop = V(cx, y + ch + 0.15, zc - D * 0.15); g.userData.height = y + rh; g.userData.front = zc + D / 2;
  return shadow(g);
}

// ---------------- TOWN PROPS ----------------
export function marketStall(o = {}) { const { w = 2.4, d = 1.2, stripe = ['#d83a3a', '#f4ecd8'], seed = 1, goods = 'veg' } = o; const r = rng(seed); const g = new THREE.Group(), wood = mat(0x7a4a2a, { roughness: 0.8 });
  for (const x of [-1, 1]) for (const z of [-1, 1]) box(0.09, z > 0 ? 2.1 : 2.4, 0.09, wood, x * (w / 2 - 0.05), (z > 0 ? 2.1 : 2.4) / 2, z * (d / 2 - 0.05), g);
  const ct = rbox(w, 0.1, d, 0.02, new THREE.MeshStandardMaterial({ map: TEX.planks(0x9a6a3a, seed), roughness: 0.7 })); ct.position.y = 0.95; g.add(ct); box(w - 0.1, 0.85, 0.05, new THREE.MeshStandardMaterial({ map: TEX.planks(0x7a4a2a, seed + 1) }), 0, 0.47, d / 2 - 0.04, g);
  const aw = canvasTex(256, 64, (c, W) => { for (let i = 0; i < 8; i++) { c.fillStyle = stripe[i % 2]; c.fillRect(i * W / 8, 0, W / 8, 64); } });
  const awn = new THREE.Mesh(new THREE.PlaneGeometry(w + 0.3, d + 0.5, 1, 1), new THREE.MeshStandardMaterial({ map: aw, side: THREE.DoubleSide, roughness: 0.9 })); awn.rotation.x = -Math.PI / 2 + 0.25; awn.position.set(0, 2.3, 0.05); g.add(awn);
  const val = canvasTex(256, 32, (c, W, H) => { for (let i = 0; i < 8; i++) { c.fillStyle = stripe[i % 2]; c.beginPath(); c.moveTo(i * W / 8, 0); c.lineTo((i + 1) * W / 8, 0); c.lineTo((i + 0.5) * W / 8, H); c.fill(); } });
  const valance = new THREE.Mesh(new THREE.PlaneGeometry(w + 0.3, 0.22), new THREE.MeshStandardMaterial({ map: val, transparent: true, alphaTest: 0.1, side: THREE.DoubleSide })); valance.position.set(0, 2.03, d / 2 + 0.32); g.add(valance);
  const colors = goods === 'veg' ? [0xd83a2a, 0x4aa83a, 0xf28a2a, 0xe8c840, 0x8a3a8a] : [0xc8843a, 0xd8a050, 0xb87030];
  for (let k = 0; k < 3; k++) { const bx = crate(0.42, seed + k); bx.position.set(-w / 2 + 0.45 + k * (w - 0.9) / 2, 1.0, 0); g.add(bx); for (let i = 0; i < 7; i++) { const it = goods === 'veg' ? new THREE.Mesh(new THREE.SphereGeometry(0.07 + r() * 0.03, 10, 8), mat(colors[(k * 2 + i) % colors.length], { roughness: 0.45 })) : bread(0.22);
      it.position.set(bx.position.x + (r() - 0.5) * 0.28, 1.43 + r() * 0.06, (r() - 0.5) * 0.28); g.add(it); } }
  return shadow(g); }
export function well(o = {}) { const { r = 1.1, seed = 1 } = o; const g = new THREE.Group(), sm = new THREE.MeshStandardMaterial({ map: TEX.stoneWall(0xa8a090, seed, 1, 1), roughness: 0.95 }), wood = mat(0x6a4224, { roughness: 0.8 }); const rr = rng(seed);
  for (let row = 0; row < 4; row++) { const n = 14; for (let i = 0; i < n; i++) { const a = (i + (row % 2) * 0.5) / n * Math.PI * 2; const st = rbox(0.5, 0.24, 0.32, 0.04, sm); st.position.set(Math.cos(a) * r, 0.13 + row * 0.27 + rr() * 0.015, Math.sin(a) * (r + (i % 2) * 0.012)); st.rotation.y = -a + Math.PI / 2; st.scale.setScalar(0.92 + rr() * 0.12); g.add(st); } }
  const water = new THREE.Mesh(new THREE.CircleGeometry(r - 0.12, 24), new THREE.MeshStandardMaterial({ color: 0x1a3a4a, roughness: 0.3 })); water.rotation.x = -Math.PI / 2; water.position.y = 0.6; g.add(water);
  for (const s of [-1, 1]) box(0.14, 2.3, 0.14, wood, s * (r + 0.05), 1.15, 0.03, g); const crank = cyl(0.08, 0.08, r * 2 + 0.4, wood, 10, g); crank.rotation.z = Math.PI / 2; crank.position.y = 1.85;
  const rope = cyl(0.015, 0.015, 0.9, mat(0xc8b080), 6, g); rope.position.set(0.1, 1.4, 0); const b = barrel({ h: 0.32, r: 0.16, seed }); b.position.set(0.1, 0.9, 0); g.add(b);
  for (const s of [-1, 1]) { const rs = new THREE.Mesh(new THREE.BoxGeometry(r * 1.6, 0.08, r * 2.6), new THREE.MeshStandardMaterial({ map: TEX.roofTiles(0x8a3a2a, seed), roughness: 0.8 })); rs.position.set(s * r * 0.55, 2.55, 0); rs.rotation.z = -s * 0.6; g.add(rs); }
  return shadow(g); }
export function lantern(o = {}) { const { wall = false, h = 3.2, glow = 1.6 } = o; const g = new THREE.Group(), iron = mat(0x1e1e22, { metalness: 0.6, roughness: 0.4 });
  const glass = new THREE.MeshStandardMaterial({ color: 0xfff0c0, emissive: 0xffb050, emissiveIntensity: glow, transparent: true, opacity: 0.9 });
  const cage = new THREE.Group(); box(0.26, 0.34, 0.26, glass, 0, 0, 0, cage); for (const x of [-1, 1]) for (const z of [-1, 1]) box(0.025, 0.38, 0.025, iron, x * 0.13, 0, z * 0.13, cage);
  const cap = new THREE.Mesh(new THREE.ConeGeometry(0.22, 0.2, 4), iron); cap.rotation.y = Math.PI / 4; cap.position.y = 0.27; cage.add(cap); box(0.3, 0.04, 0.3, iron, 0, -0.19, 0, cage);
  if (wall) { box(0.04, 0.04, 0.45, iron, 0, 0.32, -0.22, g); cage.position.set(0, 0, 0.05); g.add(cage); }
  else { cyl(0.06, 0.09, h, iron, 8, g).position.y = h / 2; box(0.5, 0.04, 0.04, iron, 0.25, h - 0.05, 0, g); cage.position.set(0.48, h - 0.35, 0); g.add(cage); cyl(0.16, 0.2, 0.25, iron, 8, g).position.y = 0.12; }
  g.userData.glass = glass; return shadow(g); }
export function fence(len = 4, wood = 0x8a6a42) { const g = new THREE.Group(), m = mat(wood, { roughness: 0.85 }); const n = Math.round(len / 0.5);
  for (let i = 0; i <= n; i++) { const p = box(0.09, 1.0, 0.06, m, -len / 2 + i * len / n, 0.5, 0, g); const tip = new THREE.Mesh(new THREE.ConeGeometry(0.065, 0.14, 4), m); tip.rotation.y = Math.PI / 4; tip.position.set(p.position.x, 1.07, 0); g.add(tip); }
  for (const y of [0.3, 0.75]) box(len, 0.08, 0.04, m, 0, y, -0.05, g); return shadow(g); }
// stone arch with voussoir blocks + iron portcullis (castle / town gate)
export function archGate(o = {}) { const { w = 2.6, h = 3.4, depth = 1.0, bars = true, seed = 1 } = o; const g = new THREE.Group(), sm = new THREE.MeshStandardMaterial({ map: TEX.stoneWall(0x9a9488, seed, 1, 1), roughness: 0.95 }), iron = mat(0x2a2624, { metalness: 0.6, roughness: 0.45 });
  const R = w / 2, sh = h - R; for (const s of [-1, 1]) for (let k = 0; k < Math.ceil(sh / 0.45); k++) box(0.5, 0.42, depth, sm, s * (R + 0.25), 0.22 + k * 0.45, 0, g);
  const n = 11; for (let i = 0; i < n; i++) { const a = Math.PI * (i + 0.5) / n; const v = box(0.5, 0.34, depth + 0.04, sm, Math.cos(a) * (R + 0.25), sh + Math.sin(a) * (R + 0.25), 0, g); v.rotation.z = a - Math.PI / 2; }
  const dark = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: 0x0c0a08 })); dark.position.set(0, h / 2, -depth / 2 + 0.02); dark.name = 'ok:gatedark'; g.add(dark);
  if (bars) { const pc = new THREE.Group(); for (let i = 0; i < 7; i++) { const b2 = box(0.06, h - 0.2, 0.06, iron, -w / 2 + 0.2 + i * (w - 0.4) / 6, (h - 0.2) / 2, 0, pc); const sp = new THREE.Mesh(new THREE.ConeGeometry(0.06, 0.18, 4), iron); sp.position.set(b2.position.x, -0.05, 0); sp.rotation.x = Math.PI; pc.add(sp); }
    for (let k = 0; k < 4; k++) box(w - 0.3, 0.06, 0.07, iron, 0, 0.5 + k * (h - 1) / 3, 0, pc); g.add(pc); g.userData.portcullis = pc; } // raise: pc.position.y = up * h
  return shadow(g); }
// puffy cartoon cumulus: flat-bottomed cluster of spheres, white with a slightly darker belly; tint for sunsets / emotional moments
export function cumulus(seed = 1, size = 8, tint = 0xffffff) { const r = rng(seed), g = new THREE.Group(); const top = new THREE.MeshStandardMaterial({ color: tint, roughness: 1, emissive: tint, emissiveIntensity: 0.18 }), belly = new THREE.MeshStandardMaterial({ color: new THREE.Color(tint).multiplyScalar(0.82), roughness: 1 });
  const n = 9 + Math.floor(r() * 6); for (let i = 0; i < n; i++) { const rad = size * (0.18 + r() * 0.2), x = (r() - 0.5) * size * 1.4, z = (r() - 0.5) * size * 0.6, y = rad * 0.55 + r() * size * 0.15; const s = new THREE.Mesh(new THREE.IcosahedronGeometry(rad, 2), y < size * 0.25 ? belly : top); s.position.set(x, y, z); s.scale.y = 0.85; g.add(s); }
  const base = new THREE.Mesh(new THREE.CylinderGeometry(size * 0.75, size * 0.7, size * 0.12, 20), belly); base.scale.z = 0.45; base.position.y = size * 0.06; g.add(base); g.userData.noBlock = true; g.traverse(o => { o.userData.noBlock = true; }); return g; }

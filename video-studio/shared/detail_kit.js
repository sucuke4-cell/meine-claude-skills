// ===== Detail kit: the small things that make a frame look rich instead of basic =====
// Strand hair from many tapered, curved locks (with a sheen), multi-scale surface textures (macro colour
// variation → meso patches/cracks/stains → micro grain), grass tufts and flowers, fur for animals.
import * as THREE from 'three';
const rng = seed => () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const v3 = (x, y, z) => new THREE.Vector3(x, y, z);
const hex = c => '#' + (c >>> 0).toString(16).padStart(6, '0');
const shade = (c, k) => { const r = Math.min(255, ((c >> 16) & 255) * k), g = Math.min(255, ((c >> 8) & 255) * k), b = Math.min(255, (c & 255) * k); return (r << 16) | (g << 8) | b; };
export function canvasTex(w, h, draw, repeat = false) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; }

// ---------------- HAIR ----------------
const hairMats = new Map();
export function hairMaterial(color) {
  if (hairMats.has(color)) return hairMats.get(color);
  const map = canvasTex(256, 64, (g, w, h) => {
    const grd = g.createLinearGradient(0, 0, w, 0); grd.addColorStop(0, hex(shade(color, 0.8))); grd.addColorStop(0.5, hex(color)); grd.addColorStop(1, hex(shade(color, 1.12))); g.fillStyle = grd; g.fillRect(0, 0, w, h);
    const r = rng(color & 9999); for (let i = 0; i < 46; i++) { const y = r() * h; g.strokeStyle = r() < 0.5 ? `rgba(0,0,0,${0.06 + r() * 0.1})` : `rgba(255,255,255,${0.05 + r() * 0.09})`; g.lineWidth = 2 + r() * 3; g.beginPath(); g.moveTo(0, y); g.bezierCurveTo(w * 0.3, y + (r() - 0.5) * 6, w * 0.7, y + (r() - 0.5) * 6, w, y + (r() - 0.5) * 4); g.stroke(); }
  });
  const bump = canvasTex(256, 64, (g, w, h) => { const r = rng(7); g.fillStyle = '#808080'; g.fillRect(0, 0, w, h); for (let i = 0; i < 22; i++) { const y = r() * h; const gr = g.createLinearGradient(0, y - 4, 0, y + 4); gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(0.5, 'rgba(0,0,0,0.5)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.fillRect(0, y - 4, w, 8); } }); bump.colorSpace = THREE.NoColorSpace;
  const m = new THREE.MeshPhysicalMaterial({ map, bumpMap: bump, bumpScale: 1.2, roughness: 0.42, metalness: 0, sheen: 1, sheenColor: new THREE.Color(shade(color, 2.2)).lerp(new THREE.Color(0xffffff), 0.18), sheenRoughness: 0.32, clearcoat: 0.15, clearcoatRoughness: 0.5 });
  hairMats.set(color, m); return m;
}

const shellMats = new Map();
export function hairShellMaterial(color) {
  if (shellMats.has(color)) return shellMats.get(color); const base = hairMaterial(color);
  const map = canvasTex(256, 256, (g, w, h) => { const grd = g.createLinearGradient(0, 0, 0, h); grd.addColorStop(0, hex(shade(color, 0.9))); grd.addColorStop(0.5, hex(color)); grd.addColorStop(1, hex(shade(color, 1.1))); g.fillStyle = grd; g.fillRect(0, 0, w, h);
    const r = rng((color & 9999) + 1); for (let i = 0; i < 46; i++) { const x = r() * w; g.strokeStyle = r() < 0.5 ? `rgba(0,0,0,${0.06 + r() * 0.1})` : `rgba(255,255,255,${0.05 + r() * 0.09})`; g.lineWidth = 2 + r() * 3; g.beginPath(); g.moveTo(x, 0); g.bezierCurveTo(x + (r() - 0.5) * 6, h * 0.3, x + (r() - 0.5) * 6, h * 0.7, x + (r() - 0.5) * 4, h); g.stroke(); } });
  const bump = canvasTex(256, 256, (g, w, h) => { const r = rng(7); g.fillStyle = '#808080'; g.fillRect(0, 0, w, h); for (let i = 0; i < 22; i++) { const x = r() * w; const gr = g.createLinearGradient(x - 4, 0, x + 4, 0); gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(0.5, 'rgba(0,0,0,0.5)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.fillRect(x - 4, 0, 8, h); } }); bump.colorSpace = THREE.NoColorSpace;
  for (const t of [map, bump]) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(6, 1); }
  const m = base.clone(); m.map = map; m.bumpMap = bump; shellMats.set(color, m); return m;
}
// a tapered tube along a smooth curve (root radius r0 → tip r1), optionally flattened like a real lock
export function lockGeo(pts, r0, r1, seg = 16, rad = 10, flat = 0.65, center = new THREE.Vector3(0, 0.15, 0)) {
  // round tube along a smooth curve, tapered root→tip; flattened ONLY along the direction away from the head centre,
  // so locks hug the head like real hair (no twisting Frenet frames → no shards/glitches)
  const curve = new THREE.CatmullRomCurve3(pts, false, 'centripetal'); const geo = new THREE.TubeGeometry(curve, seg, 1, rad, false); const p = geo.attributes.position;
  for (let i = 0; i <= seg; i++) { const u = i / seg; const c = curve.getPointAt(u); const out = c.clone().sub(center).normalize(); const r = (r0 + (r1 - r0) * Math.pow(u, 0.9)) * (1 - 0.15 * Math.pow(1 - u, 6));
    for (let j = 0; j <= rad; j++) { const k = i * (rad + 1) + j; const v = v3(p.getX(k), p.getY(k), p.getZ(k)).sub(c); const a = v.dot(out); v.addScaledVector(out, -a * (1 - flat)); v.multiplyScalar(r); p.setXYZ(k, c.x + v.x, c.y + v.y, c.z + v.z); } }
  geo.computeVertexNormals(); return geo;
}

// soft hair shell: a superellipsoid (between sphere and cube) slightly bigger than the block head, cut along an organic hairline
// hl = { front, side, back } hairline heights (head-local y); bangs = number of points on the front hairline
export function helmetGeo(hl, o = {}) {
  const n = o.round ?? 2.6, S = o.size ?? [0.74, 0.6, 0.73], cy = o.cy ?? 0.22; const g = new THREE.SphereGeometry(1, 48, 32); const p = g.attributes.position; const keep = [];
  const line = (x, z) => { const a = Math.atan2(x, z); const f = Math.cos(a), side = Math.abs(Math.sin(a)); let y = f > 0 ? hl.side + (hl.front - hl.side) * Math.pow(f, 1.5) : hl.side + (hl.back - hl.side) * Math.pow(-f, 1.2);
    if (f > 0.5 && o.bangs) y -= Math.max(0, Math.sin(a * o.bangs * 2 + 1.3)) * (o.bangDepth ?? 0.12) * f; return y + Math.sin(a * 9) * 0.02; };
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i); const f = (v) => Math.sign(v) * Math.pow(Math.abs(v), 2 / n);
    let nx = f(x) * S[0], ny = f(y) * S[1] + cy, nz = f(z) * S[2] - 0.02; const L = line(nx, nz); if (ny < L) { const k = 0.985; nx *= k; nz *= k; ny = L - (L - ny) * 0.02; } p.setXYZ(i, nx, ny, nz); }
  g.computeVertexNormals(); return g;
}
function rboxGeo(w, h, d, r) { const s = new THREE.Shape(); const x = -w / 2, y = -h / 2; s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.quadraticCurveTo(x + w, y, x + w, y + r); s.lineTo(x + w, y + h - r); s.quadraticCurveTo(x + w, y + h, x + w - r, y + h); s.lineTo(x + r, y + h); s.quadraticCurveTo(x, y + h, x, y + h - r); s.lineTo(x, y + r); s.quadraticCurveTo(x, y, x + r, y);
  const g = new THREE.ExtrudeGeometry(s, { depth: d - 2 * r, bevelEnabled: true, bevelThickness: r, bevelSize: r * 0.9, bevelSegments: 3, curveSegments: 6 }); g.translate(0, 0, -(d - 2 * r) / 2); return g; }
/** buildHair(head, { style, color }, seed) — head-local units (block head 1.22 wide, top y≈0.61, face at z≈+0.59). */
export function buildHair(head, cfg, seed = 1) {
  if (!cfg) return; const m = hairMaterial(cfg.color); const capM = hairShellMaterial(cfg.color); const r = rng(seed * 7 + 3); const J = (a) => (r() - 0.5) * a; const TH = cfg.thick ?? 1.5;
  const add = (geo, x = 0, y = 0, z = 0, mm = m) => { const k = new THREE.Mesh(geo, mm); k.position.set(x, y, z); k.castShadow = true; head.add(k); return k; };
  const lock = (pts, r0, r1, flat) => add(lockGeo(pts.map(p => p.clone().add(v3(0, 0.03, 0))), r0 * TH, r1 * TH, 16, 10, Math.min(0.75, (flat ?? 0.6) + 0.1)));
  // shell instead of a box: rounder silhouette, organic hairline; the old box args map to hairline heights
  const cap = (h = 0.42, back = 0.75, front = 0, hl = null) => { const H = hl || { front: 0.46, side: 0.62 - h - 0.05, back: 0.62 - Math.max(back, h) - 0.05 }; add(helmetGeo(H, { bangs: cfg.bangs ?? 3, bangDepth: 0.1, ...(cfg.shell || {}) }), 0, 0, 0, capM);
    if (cfg.tufts ?? ['swoop', 'pixie', undefined].includes(cfg.style)) for (let k = 0; k < 16; k++) { const a = (k / 16) * Math.PI * 2 + J(0.2); if (Math.cos(a) > 0.55) continue; const sx = Math.sin(a), sz = Math.cos(a); const y0 = 0.5 + J(0.1); // silhouette tufts breaking the outline
      lock([v3(sx * 0.6, y0 + 0.18, sz * 0.58), v3(sx * 0.74, y0 + 0.02, sz * 0.72), v3(sx * (0.77 + J(0.04)), y0 - 0.14 - r() * 0.08, sz * (0.77 + J(0.04)))], 0.12, 0.05, 0.9); } };
  const st = cfg.style;
  if (st === 'swoop') { cap(0.4, 0.7);
    for (let i = 0; i < 7; i++) { const x = -0.36 + i * 0.12 + J(0.03); lock([v3(x - 0.05, 0.62, -0.15), v3(x, 0.92 + J(0.04), 0.18), v3(x + 0.12, 0.95 + J(0.05), 0.5), v3(x + 0.22, 0.8, 0.68)], 0.2, 0.05, 0.85); }
    for (let i = 0; i < 28; i++) { const x = -0.58 + (i % 7) * 0.19 + J(0.08), z = -0.5 + Math.floor(i / 7) * 0.24 + J(0.06); lock([v3(x, 0.66, z), v3(x + 0.12, 0.84 + J(0.04), z + 0.3), v3(x + 0.28 + J(0.06), 0.8, 0.56), v3(x + 0.38 + J(0.05), 0.76 + J(0.03), 0.68)], 0.15, 0.05, 0.85); }
    for (const s of [-1, 1]) lock([v3(0.6 * s, 0.5, 0.1), v3(0.66 * s, 0.25, 0.15), v3(0.64 * s, 0.05, 0.2)], 0.09, 0.02, 0.5); }
  else if (st === 'slick') { cap(0.38, 0.8);
    for (let i = 0; i < 30; i++) { const x = -0.58 + (i % 10) * 0.129 + J(0.04), lay = Math.floor(i / 10); lock([v3(x, 0.56 + lay * 0.04, 0.57), v3(x * 0.98, 0.76 + lay * 0.03, 0.15), v3(x * 0.95, 0.66, -0.4), v3(x * 0.9 + J(0.04), 0.35, -0.66)], 0.08, 0.03, 0.45); } }
  else if (st === 'curly') { cap(0.4, 0.6);
    for (let i = 0; i < 80; i++) { const a = r() * Math.PI * 2, el = 0.1 + r() * 1.1; if (Math.sin(a) > 0.55 && el > 0.9) continue; const c = v3(Math.cos(a) * Math.sin(el) * 0.7, 0.42 + Math.cos(el) * 0.42, Math.sin(a) * Math.sin(el) * 0.68 - 0.04); if (c.z > 0.45 && c.y < 0.6) continue;
      const n = c.clone().sub(v3(0, 0.3, 0)).normalize(); const t1 = v3(-n.z, 0, n.x).normalize(), t2 = n.clone().cross(t1); const R = 0.13 + r() * 0.06; const ph = r() * 6;
      const pts = []; for (let k = 0; k <= 5; k++) { const q = ph + k * 1.25; pts.push(c.clone().addScaledVector(t1, Math.cos(q) * R).addScaledVector(t2, Math.sin(q) * R).addScaledVector(n, 0.03 + k * 0.03)); } lock(pts, 0.065, 0.05, 1.0); } }
  else if (st === 'bob' || st === 'long') { const L = st === 'long' ? 1.25 : 0.55; cap(0.42, 0.0);
    for (let i = 0; i < 30; i++) { const a = -2.7 + (i / 29) * 5.4; if (Math.abs(a) < 0.62) continue; const sx = Math.sin(a), sz = Math.cos(a); const w = 0.69 + J(0.04);
      lock([v3(sx * 0.5, 0.66, sz * 0.46), v3(sx * w, 0.45, sz * w * 0.95), v3(sx * (w + 0.03), 0.05 - L * 0.3, sz * (w + 0.03)), v3(sx * (w + 0.02) + J(0.05), -L + J(0.08), sz * (w + 0.06)), v3(sx * (w - 0.08), -L - 0.12, sz * (w - 0.04))], 0.13, 0.03, 0.55); }
    for (let i = 0; i < 9; i++) { const x = -0.48 + i * 0.12 + J(0.03); lock([v3(x * 0.6, 0.72, 0.15), v3(x, 0.66, 0.55), v3(x + J(0.04), 0.46 + J(0.04), 0.66)], 0.08, 0.02, 0.6); } }
  else if (st === 'ponytail' || st === 'bun') { cap(0.38, 0.75);
    for (let i = 0; i < 14; i++) { const x = -0.56 + (i % 7) * 0.186 + J(0.04); lock([v3(x, 0.5 + J(0.03), 0.52), v3(x * 0.92, 0.74, 0.08), v3(x * 0.45, 0.64, -0.5), v3(x * 0.1, 0.52, -0.66)], 0.1, 0.06, 0.8); }
    const tie = add(new THREE.TorusGeometry(0.1, 0.045, 8, 16), 0, st === 'bun' ? 0.75 : 0.5, -0.7); tie.material = new THREE.MeshStandardMaterial({ color: cfg.tie ?? 0xe8405a, roughness: 0.5 }); tie.rotation.x = 0.4;
    if (st === 'ponytail') for (let i = 0; i < 12; i++) { const a = (i / 12) * Math.PI * 2; const ox = Math.cos(a) * 0.07, oz = Math.sin(a) * 0.05; lock([v3(ox, 0.5, -0.72 + oz), v3(ox * 1.6, 0.35, -0.95 + oz), v3(ox * 1.8 + J(0.06), -0.25, -1.02 + oz), v3(ox * 0.6 + J(0.08), -0.75 + J(0.1), -0.9 + J(0.06))], 0.09, 0.02, 0.6); }
    else for (let i = 0; i < 9; i++) { const pts = []; for (let k = 0; k <= 8; k++) { const q = k * 0.8 + i * 0.7; const rr = 0.24 - k * 0.012; pts.push(v3(Math.cos(q) * rr, 0.82 + i * 0.012 + Math.sin(k * 0.6) * 0.04, -0.48 + Math.sin(q) * rr * 0.8)); } lock(pts, 0.08, 0.06, 0.8); } }
  else if (st === 'pixie') { cap(0.36, 0.6);
    for (let i = 0; i < 24; i++) { const x = -0.55 + (i % 8) * 0.157 + J(0.04), z = -0.4 + Math.floor(i / 8) * 0.38 + J(0.06); lock([v3(x, 0.62, z), v3(x + J(0.1), 0.86 + r() * 0.12, z + 0.12), v3(x + J(0.16), 0.96 + r() * 0.12, z + 0.28)], 0.1, 0.01, 0.7); } }
  else { cap(0.42, 0.7); }
}

// ---------------- SURFACES (multi-scale: macro tint blotches → meso detail → micro grain) ----------------
function grain(g, w, h, r, n, a) { for (let i = 0; i < n; i++) { g.fillStyle = r() < 0.5 ? `rgba(0,0,0,${r() * a})` : `rgba(255,255,255,${r() * a * 0.8})`; g.fillRect(r() * w, r() * h, 1 + r() * 2, 1 + r() * 2); } }
function blotches(g, w, h, r, cols, n = 40, size = 90, a = 0.18) { for (let i = 0; i < n; i++) { const x = r() * w, y = r() * h, s = size * (0.5 + r()); const grd = g.createRadialGradient(x, y, 0, x, y, s); const c = cols[Math.floor(r() * cols.length)]; grd.addColorStop(0, `rgba(${(c >> 16) & 255},${(c >> 8) & 255},${c & 255},${a})`); grd.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = grd; g.fillRect(x - s, y - s, 2 * s, 2 * s); } }
export const TEX = {
  grass: (base = 0x5aa040, seed = 1) => canvasTex(1024, 1024, (g, w, h) => { const r = rng(seed); g.fillStyle = hex(base); g.fillRect(0, 0, w, h);
    blotches(g, w, h, r, [shade(base, 0.7), shade(base, 1.25), 0x9ab040, 0x3a7a3a], 70, 140, 0.35);
    for (let i = 0; i < 9000; i++) { const x = r() * w, y = r() * h, l = 5 + r() * 9; g.strokeStyle = `rgba(${r() < 0.5 ? '30,70,20' : '150,200,90'},${0.25 + r() * 0.35})`; g.lineWidth = 1 + r(); g.beginPath(); g.moveTo(x, y); g.lineTo(x + (r() - 0.5) * 4, y - l); g.stroke(); }
    for (let i = 0; i < 70; i++) { const x = r() * w, y = r() * h; for (let k = 0; k < 3; k++) { g.fillStyle = 'rgba(60,120,40,0.55)'; g.beginPath(); g.arc(x + Math.cos(k * 2.1) * 3, y + Math.sin(k * 2.1) * 3, 3, 0, 7); g.fill(); } } // clover
    for (let i = 0; i < 90; i++) { const x = r() * w, y = r() * h; g.fillStyle = ['#fff8e8', '#ffe14a', '#c8a0ff', '#ff9ab0'][i % 4]; for (let k = 0; k < 5; k++) { g.beginPath(); g.arc(x + Math.cos(k * 1.26) * 2.2, y + Math.sin(k * 1.26) * 2.2, 1.6, 0, 7); g.fill(); } g.fillStyle = '#e8a020'; g.beginPath(); g.arc(x, y, 1.2, 0, 7); g.fill(); }
    grain(g, w, h, r, 6000, 0.12); }, true),
  asphalt: (seed = 2) => canvasTex(1024, 1024, (g, w, h) => { const r = rng(seed); g.fillStyle = '#56595f'; g.fillRect(0, 0, w, h); blotches(g, w, h, r, [0x3e4146, 0x6a6c70, 0x4a4c50], 50, 120, 0.4);
    for (let i = 0; i < 26000; i++) { const c = 60 + r() * 90; g.fillStyle = `rgba(${c},${c},${c + 4},${0.25 + r() * 0.4})`; g.fillRect(r() * w, r() * h, 1.5, 1.5); }
    g.strokeStyle = 'rgba(20,20,22,0.55)'; g.lineWidth = 1.5; for (let i = 0; i < 10; i++) { let x = r() * w, y = r() * h; g.beginPath(); g.moveTo(x, y); for (let k = 0; k < 8; k++) { x += (r() - 0.5) * 60; y += (r() - 0.5) * 60; g.lineTo(x, y); } g.stroke(); } // cracks
    for (let i = 0; i < 4; i++) { g.fillStyle = 'rgba(30,30,34,0.35)'; g.fillRect(r() * w, r() * h, 80 + r() * 120, 60 + r() * 90); } // patches
    for (let i = 0; i < 30; i++) { g.fillStyle = 'rgba(25,25,28,0.5)'; g.beginPath(); g.arc(r() * w, r() * h, 2 + r() * 4, 0, 7); g.fill(); } }, true), // gum/oil spots
  sidewalk: (base = 0xb8b2a6, seed = 3) => canvasTex(1024, 1024, (g, w, h) => { const r = rng(seed); g.fillStyle = hex(base); g.fillRect(0, 0, w, h); const S = 128;
    for (let y = 0; y < h; y += S) for (let x = 0; x < w; x += S) { const k = 0.9 + r() * 0.16; g.fillStyle = hex(shade(base, k)); g.fillRect(x + 2, y + 2, S - 4, S - 4); }
    blotches(g, w, h, r, [0x8a8478, 0xd0cabe], 30, 90, 0.25); grain(g, w, h, r, 14000, 0.16);
    g.strokeStyle = 'rgba(40,36,30,0.55)'; g.lineWidth = 3; for (let i = 0; i <= w; i += S) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i, h); g.stroke(); g.beginPath(); g.moveTo(0, i); g.lineTo(w, i); g.stroke(); }
    g.lineWidth = 1.2; for (let i = 0; i < 8; i++) { let x = r() * w, y = r() * h; g.beginPath(); g.moveTo(x, y); for (let k = 0; k < 5; k++) { x += (r() - 0.5) * 40; y += (r() - 0.5) * 40; g.lineTo(x, y); } g.stroke(); }
    for (let i = 0; i < 25; i++) { g.fillStyle = 'rgba(40,40,40,0.35)'; g.beginPath(); g.ellipse(r() * w, r() * h, 3, 2, 0, 0, 7); g.fill(); } }, true),
  brick: (base = 0xa85a40, seed = 4) => canvasTex(512, 512, (g, w, h) => { const r = rng(seed); g.fillStyle = '#c8bca8'; g.fillRect(0, 0, w, h); const bw = 64, bh = 24;
    for (let y = 0, row = 0; y < h; y += bh, row++) for (let x = row % 2 ? -bw / 2 : 0; x < w; x += bw) { g.fillStyle = hex(shade(base, 0.8 + r() * 0.35)); g.fillRect(x + 2, y + 2, bw - 4, bh - 4); g.fillStyle = 'rgba(255,255,255,0.08)'; g.fillRect(x + 2, y + 2, bw - 4, 3); g.fillStyle = 'rgba(0,0,0,0.12)'; g.fillRect(x + 2, y + bh - 5, bw - 4, 3); }
    grain(g, w, h, r, 6000, 0.15); }, true),
  siding: (base = 0xa8d0e8, seed = 5) => canvasTex(512, 512, (g, w, h) => { const r = rng(seed); const bh = 32;
    for (let y = 0; y < h; y += bh) { const grd = g.createLinearGradient(0, y, 0, y + bh); grd.addColorStop(0, hex(shade(base, 1.06))); grd.addColorStop(0.85, hex(shade(base, 0.96))); grd.addColorStop(1, hex(shade(base, 0.72))); g.fillStyle = grd; g.fillRect(0, y, w, bh); }
    for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(0,0,0,${r() * 0.05})`; g.fillRect(r() * w, r() * h, 20 + r() * 60, 1); } // wood grain
    const dirt = g.createLinearGradient(0, h * 0.7, 0, h); dirt.addColorStop(0, 'rgba(60,50,40,0)'); dirt.addColorStop(1, 'rgba(60,50,40,0.28)'); g.fillStyle = dirt; g.fillRect(0, 0, w, h); grain(g, w, h, r, 3000, 0.08); }, true),
  plaster: (base = 0xf0e0c8, seed = 6) => canvasTex(512, 512, (g, w, h) => { const r = rng(seed); g.fillStyle = hex(base); g.fillRect(0, 0, w, h); blotches(g, w, h, r, [shade(base, 0.85), shade(base, 1.08)], 40, 80, 0.3);
    for (let i = 0; i < 6; i++) { const x = r() * w; const grd = g.createLinearGradient(0, 0, 0, h); grd.addColorStop(0, 'rgba(80,70,60,0)'); grd.addColorStop(1, 'rgba(80,70,60,0.12)'); g.fillStyle = grd; g.fillRect(x, r() * h * 0.5, 6 + r() * 14, h); } // rain streaks
    grain(g, w, h, r, 8000, 0.1); }, true),
  roofTiles: (base = 0x8a4a3a, seed = 7) => canvasTex(512, 512, (g, w, h) => { const r = rng(seed); g.fillStyle = hex(shade(base, 0.6)); g.fillRect(0, 0, w, h); const tw = 42, th = 30;
    for (let y = 0, row = 0; y < h; y += th, row++) for (let x = row % 2 ? -tw / 2 : 0; x < w; x += tw) { const grd = g.createLinearGradient(0, y, 0, y + th); const c = shade(base, 0.85 + r() * 0.3); grd.addColorStop(0, hex(c)); grd.addColorStop(1, hex(shade(c, 0.7))); g.fillStyle = grd; g.beginPath(); g.moveTo(x + 2, y); g.lineTo(x + tw - 2, y); g.lineTo(x + tw - 2, y + th - 6); g.quadraticCurveTo(x + tw / 2, y + th + 4, x + 2, y + th - 6); g.fill(); }
    blotches(g, w, h, r, [0x5a6a3a, 0x3a3a3a], 10, 60, 0.18); grain(g, w, h, r, 4000, 0.12); }, true),
  fur: (base = 0xd8a060, belly = null, seed = 8) => canvasTex(256, 256, (g, w, h) => { const r = rng(seed); g.fillStyle = hex(base); g.fillRect(0, 0, w, h);
    if (belly != null) { const grd = g.createLinearGradient(0, 0, 0, h); grd.addColorStop(0.55, 'rgba(0,0,0,0)'); grd.addColorStop(0.75, hex(belly)); grd.addColorStop(1, hex(belly)); g.fillStyle = grd; g.fillRect(0, 0, w, h); }
    for (let i = 0; i < 4200; i++) { const x = r() * w, y = r() * h, l = 3 + r() * 6; g.strokeStyle = r() < 0.55 ? `rgba(0,0,0,${0.08 + r() * 0.18})` : `rgba(255,255,255,${0.08 + r() * 0.2})`; g.lineWidth = 0.8 + r() * 0.8; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (r() - 0.5) * 2, y + l); g.stroke(); } }),
};
export function texMat(t, repX = 1, repY = 1, o = {}) { const tt = t.clone(); tt.needsUpdate = true; tt.wrapS = tt.wrapT = THREE.RepeatWrapping; tt.repeat.set(repX, repY); return new THREE.MeshStandardMaterial({ map: tt, roughness: 0.88, ...o }); }

// ---------------- GROUND CLUTTER ----------------
// grass tufts (instanced crossed blades) + little flowers; keep away from paths with keepOut(x,z) → true
export function grassTufts(count, area, o = {}) {
  const r = rng(o.seed ?? 11); const g = new THREE.Group();
  const blade = new THREE.PlaneGeometry(0.12, 0.42); blade.translate(0, 0.21, 0); const pa = blade.attributes.position; for (let i = 0; i < pa.count; i++) if (pa.getY(i) > 0.3) pa.setX(i, pa.getX(i) * 0.15);
  const tuft = new THREE.BufferGeometry(); const parts = []; for (let k = 0; k < 5; k++) { const b = blade.clone(); b.rotateZ((k - 2) * 0.22); b.rotateY(k * 1.26); parts.push(b); }
  const merged = mergeGeos(parts); const mat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.8, side: THREE.DoubleSide });
  const mesh = new THREE.InstancedMesh(merged, mat, count); const d = new THREE.Object3D(); const col = new THREE.Color(); const greens = o.colors ?? [0x4a9a3a, 0x5aaa44, 0x3a8a34, 0x7ab84a]; let n = 0;
  for (let i = 0; i < count * 3 && n < count; i++) { const x = area.x0 + r() * (area.x1 - area.x0), z = area.z0 + r() * (area.z1 - area.z0); if (o.keepOut && o.keepOut(x, z)) continue; d.position.set(x, 0, z); d.rotation.set(0, r() * 6, 0); const s = 0.6 + r() * 0.9; d.scale.set(s, s * (0.8 + r() * 0.6), s); d.updateMatrix(); mesh.setMatrixAt(n, d.matrix); mesh.setColorAt(n, col.setHex(greens[n % greens.length])); n++; }
  mesh.count = n; mesh.receiveShadow = true; mesh.userData.noBlock = true; g.add(mesh);
  const fc = Math.floor(n * (o.flowers ?? 0.15)); if (fc) { const fl = new THREE.InstancedMesh(new THREE.SphereGeometry(0.05, 6, 4), new THREE.MeshStandardMaterial({ roughness: 0.6 }), fc); const fcol = [0xffffff, 0xffe14a, 0xff7ab0, 0xa07aff, 0xff6a3a];
    for (let i = 0; i < fc; i++) { const m4 = new THREE.Matrix4(); mesh.getMatrixAt(i * 3 % n, m4); const p = v3().setFromMatrixPosition(m4); d.position.set(p.x + (r() - 0.5) * 0.2, 0.3 + r() * 0.15, p.z + (r() - 0.5) * 0.2); d.rotation.set(0, 0, 0); d.scale.setScalar(1); d.updateMatrix(); fl.setMatrixAt(i, d.matrix); fl.setColorAt(i, col.setHex(fcol[i % fcol.length])); }
    fl.userData.noBlock = true; g.add(fl); }
  g.userData.noBlock = true; return g;
}
// pebbles + fallen leaves scattered on ground or sidewalk
export function scatter(count, area, o = {}) { const r = rng(o.seed ?? 12); const mesh = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(0.06, 0), new THREE.MeshStandardMaterial({ roughness: 0.9, flatShading: true }), count); const d = new THREE.Object3D(); const col = new THREE.Color(); const cols = o.colors ?? [0x8a8478, 0x6a645a, 0xa89a88, 0xc8902a, 0xa85a2a];
  for (let i = 0; i < count; i++) { d.position.set(area.x0 + r() * (area.x1 - area.x0), 0.02, area.z0 + r() * (area.z1 - area.z0)); d.rotation.set(r() * 3, r() * 3, r() * 3); const s = 0.5 + r() * 1.2; d.scale.set(s * (o.flat ? 2 : 1), s * (o.flat ? 0.2 : 0.7), s); d.updateMatrix(); mesh.setMatrixAt(i, d.matrix); mesh.setColorAt(i, col.setHex(cols[i % cols.length])); }
  mesh.receiveShadow = true; mesh.userData.noBlock = true; return mesh; }
function mergeGeos(list) { let total = 0; list.forEach(g => total += g.attributes.position.count); const pos = new Float32Array(total * 3), nor = new Float32Array(total * 3), idx = []; let off = 0;
  for (const g of list) { const gi = g.index ? g.index.array : null; pos.set(g.attributes.position.array, off * 3); nor.set(g.attributes.normal.array, off * 3); if (gi) for (const i of gi) idx.push(i + off); off += g.attributes.position.count; }
  const m = new THREE.BufferGeometry(); m.setAttribute('position', new THREE.BufferAttribute(pos, 3)); m.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); m.setIndex(idx); return m; }

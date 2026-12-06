// ===== Scarecrow kit (crow1 / Wickerby, 2026-12-06) — creepy-but-clean scarecrows + cornfield for horror stories =====
// scarecrow(o) → Group on a cross post: burlap sack head with stitched mouth + button eyes, straw hat, patched shirt or a coat,
//   straw tufts at neck/cuffs/waist, limp trouser legs, rope ties.  o: { seed, hat:'straw'|'none'|'beanie', coat:0xRRGGBB (raincoat instead of
//   shirt), shirt, pants, beanie (colour of a knit beanie — the hero's), empty:true (post only + whatever is hung on it), tilt (head tilt),
//   eyes:'button'|'x'|'none', glow (eye glow 0..1, use sparingly), height }
//   g.userData.update(t, look?) → tiny wind sway; look (Vector3) slowly turns the HEAD toward a point (the horror beat: "it moved").
// cornfield(o) → instanced dry corn rows (stalks + leaves) with a clear path; o: { x0,x1,z0,z1, path:{x,w}, seed, color }
import * as THREE from 'three';
const rng = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const M = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.95, metalness: 0, ...o });
const hex = c => `#${(c >>> 0).toString(16).padStart(6, '0')}`;
function tex(w, h, draw) { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); draw(g, w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }
function weave(g, w, h, base, R) { g.fillStyle = hex(base); g.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 4) { g.fillStyle = `rgba(0,0,0,${0.05 + R() * 0.06})`; g.fillRect(0, y, w, 1); }
  for (let x = 0; x < w; x += 4) { g.fillStyle = `rgba(255,240,200,${0.03 + R() * 0.05})`; g.fillRect(x, 0, 1, h); } for (let i = 0; i < 500; i++) { g.fillStyle = `rgba(${R() < 0.5 ? '40,25,10' : '255,235,190'},${R() * 0.12})`; g.fillRect(R() * w, R() * h, 2 + R() * 6, 1 + R() * 3); } }
function burlap(seed, eyes) { const R = rng(seed); return tex(256, 256, (g, w, h) => { weave(g, w, h, 0xb89a68, R);
  // face sits on the FRONT (u 0.25..0.5 of a sphere's map ≈ front when rotated) — we paint it centred and rotate the head mesh instead
  const ink = '#1e140c'; g.strokeStyle = ink; g.fillStyle = ink; g.lineCap = 'round';
  const ex = [w * 0.4, w * 0.6], ey = h * 0.44;
  if (eyes === 'button') for (const x of ex) { g.fillStyle = '#16100c'; g.beginPath(); g.arc(x, ey, 13, 0, 7); g.fill(); g.fillStyle = '#4a3a2a'; for (const [dx, dy] of [[-4, -4], [4, -4], [-4, 4], [4, 4]]) { g.beginPath(); g.arc(x + dx, ey + dy, 2, 0, 7); g.fill(); } g.fillStyle = 'rgba(255,255,255,0.35)'; g.beginPath(); g.arc(x - 5, ey - 6, 3, 0, 7); g.fill(); }
  if (eyes === 'x') { g.lineWidth = 6; for (const x of ex) { g.beginPath(); g.moveTo(x - 10, ey - 10); g.lineTo(x + 10, ey + 10); g.moveTo(x + 10, ey - 10); g.lineTo(x - 10, ey + 10); g.stroke(); } }
  // stitched mouth: a long thin seam with cross stitches (no teeth, no gore — just wrong)
  g.lineWidth = 4; g.beginPath(); g.moveTo(w * 0.33, h * 0.62); g.quadraticCurveTo(w * 0.5, h * 0.68, w * 0.67, h * 0.61); g.stroke();
  g.lineWidth = 3; for (let i = 0; i <= 8; i++) { const x = w * (0.34 + i * 0.041), y = h * (0.62 + Math.sin(i / 8 * Math.PI) * 0.055); g.beginPath(); g.moveTo(x, y - 9); g.lineTo(x, y + 9); g.stroke(); }
  // patch + coarse seam lines
  g.fillStyle = '#8a7048'; g.fillRect(w * 0.66, h * 0.24, w * 0.12, h * 0.1); g.strokeStyle = '#3a2a18'; g.setLineDash([5, 4]); g.lineWidth = 2; g.strokeRect(w * 0.66, h * 0.24, w * 0.12, h * 0.1); g.setLineDash([]); }); }
function shirtTex(base, seed, plaid = true) { const R = rng(seed); return tex(256, 256, (g, w, h) => { weave(g, w, h, base, R);
  if (plaid) { g.fillStyle = 'rgba(0,0,0,0.18)'; for (let x = 0; x < w; x += 48) g.fillRect(x, 0, 14, h); for (let y = 0; y < h; y += 48) g.fillRect(0, y, w, 14); g.fillStyle = 'rgba(255,220,160,0.08)'; for (let x = 24; x < w; x += 48) g.fillRect(x, 0, 3, h); }
  for (const [x, y, c] of [[0.15, 0.55, '#6a5a3a'], [0.62, 0.2, '#5a4a6a']]) { g.fillStyle = c; g.fillRect(w * x, h * y, w * 0.2, h * 0.18); g.strokeStyle = '#1a1410'; g.setLineDash([5, 4]); g.lineWidth = 2; g.strokeRect(w * x, h * y, w * 0.2, h * 0.18); g.setLineDash([]); } }); }
function coatTex(base, seed) { const R = rng(seed); return tex(256, 256, (g, w, h) => { g.fillStyle = hex(base); g.fillRect(0, 0, w, h); for (let i = 0; i < 400; i++) { g.fillStyle = `rgba(0,0,0,${R() * 0.07})`; g.fillRect(R() * w, R() * h, 3, 3); }
  g.fillStyle = 'rgba(0,0,0,0.28)'; g.fillRect(w * 0.48, 0, 6, h); g.fillStyle = '#2a2a2a'; for (const y of [0.2, 0.42, 0.64]) { g.beginPath(); g.arc(w * 0.44, h * y, 7, 0, 7); g.fill(); }
  g.fillStyle = 'rgba(255,255,255,0.12)'; g.fillRect(w * 0.08, 0, 10, h); g.fillStyle = 'rgba(0,0,0,0.2)'; g.fillRect(w * 0.1, h * 0.6, w * 0.25, 5); g.fillRect(w * 0.62, h * 0.6, w * 0.25, 5); }); }
// straw tuft: a fan of thin tapered cones
function tuft(n, len, spread, R, color = 0xd8b45a) { const g = new THREE.Group(); const m = M(color, { roughness: 1 }); const geo = new THREE.ConeGeometry(0.018, 1, 4);
  for (let i = 0; i < n; i++) { const s = new THREE.Mesh(geo, m); const L = len * (0.6 + R() * 0.6); s.scale.set(1, L, 1); s.position.y = -L / 2; const p = new THREE.Group(); p.add(s);
    p.rotation.set((R() - 0.5) * spread, R() * 6.28, (R() - 0.5) * spread); g.add(p); } return g; }

export function scarecrow(o = {}) {
  const seed = o.seed ?? 1, R = rng(seed * 97 + 3), H = o.height ?? 3.3, g = new THREE.Group(); g.name = o.name ?? 'scarecrow';
  const wood = M(0x5a4430, { roughness: 1 }); const post = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.09, H + 0.4, 8), wood); post.position.y = (H + 0.4) / 2 - 0.4; post.castShadow = true; g.add(post);
  const armY = H - 0.95; const bar = new THREE.Mesh(new THREE.CylinderGeometry(0.055, 0.055, 2.3, 8), wood); bar.rotation.z = Math.PI / 2; bar.position.y = armY; g.add(bar);
  const body = new THREE.Group(); g.add(body); const U = { body, post };
  if (!o.empty) {
    const clothMat = o.coat != null ? new THREE.MeshStandardMaterial({ map: coatTex(o.coat, seed), roughness: 0.45 }) : new THREE.MeshStandardMaterial({ map: shirtTex(o.shirt ?? [0x8a3a2a, 0x3a5a7a, 0x5a6a3a, 0x7a5a3a][seed % 4], seed), roughness: 1 });
    // torso: slightly sagging stuffed shirt
    const torso = new THREE.Mesh(new THREE.CylinderGeometry(0.36, 0.3, 1.05, 10, 2), clothMat); torso.scale.z = 0.62; torso.position.y = armY - 0.42; torso.castShadow = true; body.add(torso);
    if (o.coat != null) { const hem = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.42, 0.55, 10, 1, true), clothMat); hem.scale.z = 0.66; hem.position.y = armY - 1.2; body.add(hem);
      const hood = new THREE.Mesh(new THREE.TorusGeometry(0.2, 0.08, 6, 12), clothMat); hood.rotation.x = Math.PI / 2; hood.position.set(0, armY + 0.1, -0.06); body.add(hood); }
    for (const s of [-1, 1]) { // sleeves along the bar, droopy, with straw out of the cuffs
      const sl = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.17, 0.95, 8), clothMat); sl.rotation.z = Math.PI / 2 + s * 0.08; sl.position.set(s * 0.68, armY - 0.06, 0); sl.castShadow = true; body.add(sl);
      const cuff = tuft(14, 0.34, 1.2, R); cuff.rotation.z = s * Math.PI / 2; cuff.position.set(s * 1.13, armY - 0.1, 0); body.add(cuff);
      const rope = new THREE.Mesh(new THREE.TorusGeometry(0.15, 0.025, 5, 10), M(0xa88a5a)); rope.rotation.y = Math.PI / 2; rope.position.set(s * 0.9, armY - 0.07, 0); body.add(rope); }
    const waist = tuft(18, 0.32, 0.9, R); waist.position.y = armY - (o.coat != null ? 1.45 : 0.92); body.add(waist);
    const pm = M(o.pants ?? 0x4a4a5a); for (const s of [-1, 1]) { const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.09, 0.85, 7), pm); leg.position.set(s * 0.15, armY - 1.35 - (o.coat != null ? 0.2 : 0), 0.02); leg.rotation.z = s * 0.05; body.add(leg);
      const ft = tuft(8, 0.22, 0.8, R); ft.position.set(s * 0.15, armY - 1.78 - (o.coat != null ? 0.2 : 0), 0.02); body.add(ft); }
    const neck = tuft(16, 0.2, 2.2, R); neck.rotation.x = Math.PI; neck.position.y = armY + 0.12; body.add(neck);
  }
  // head (pivot at the neck so it can tilt / turn)
  const head = new THREE.Group(); head.position.y = armY + 0.2; g.add(head); U.head = head;
  if (!o.empty) {
    const sack = new THREE.Mesh(new THREE.SphereGeometry(0.34, 20, 16), new THREE.MeshStandardMaterial({ map: burlap(seed, o.eyes ?? 'button'), roughness: 1 }));
    sack.scale.set(1, 1.12, 0.92); sack.position.y = 0.32; sack.rotation.y = -Math.PI / 2; sack.castShadow = true; head.add(sack);   // painted face centre → +Z
    const tie = new THREE.Mesh(new THREE.TorusGeometry(0.17, 0.03, 5, 12), M(0x8a6a3a)); tie.rotation.x = Math.PI / 2; tie.position.y = 0.02; head.add(tie);
    if ((o.eyes ?? 'button') !== 'none' && o.glow) for (const x of [-0.07, 0.07]) { const e = new THREE.Mesh(new THREE.SphereGeometry(0.022, 8, 6), new THREE.MeshBasicMaterial({ color: 0xffe08a })); e.position.set(x, 0.36, 0.31); e.userData.glowEye = true; e.material.transparent = true; e.material.opacity = o.glow; head.add(e); }
    const hat = o.hat ?? (R() < 0.75 ? 'straw' : 'none');
    if (hat === 'straw') { const sm = M(0xc8a050, { roughness: 1, side: THREE.DoubleSide }); const brim = new THREE.Mesh(new THREE.CylinderGeometry(0.58, 0.62, 0.03, 20), sm); brim.position.y = 0.62; brim.rotation.z = (R() - 0.5) * 0.25; head.add(brim);
      const crown = new THREE.Mesh(new THREE.ConeGeometry(0.32, 0.42, 14), sm); crown.position.y = 0.82; head.add(crown); const band = new THREE.Mesh(new THREE.CylinderGeometry(0.29, 0.31, 0.07, 14), M(0x5a2a1a)); band.position.y = 0.68; head.add(band); }
  }
  if (o.beanie != null) { // the hero's knit beanie — on a head, or hung on the bare post top
    const bm = M(o.beanie, { roughness: 0.9 }); const b = new THREE.Mesh(new THREE.SphereGeometry(0.27, 16, 10, 0, Math.PI * 2, 0, Math.PI / 2), bm); b.scale.y = 0.9; const cuffB = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.28, 0.1, 16), M(new THREE.Color(o.beanie).multiplyScalar(0.8).getHex()));
    const pom = new THREE.Mesh(new THREE.SphereGeometry(0.08, 10, 8), M(0xf4f0e8)); const bg = new THREE.Group(); bg.add(b, cuffB, pom); cuffB.position.y = 0.02; pom.position.y = 0.27;
    if (o.empty) { bg.position.set(0.02, H + 0.0, 0); bg.rotation.z = -0.35; g.add(bg); } else { bg.position.y = 0.5; head.add(bg); } U.beanie = bg; }
  const tilt0 = o.tilt ?? (R() - 0.5) * 0.5; head.rotation.z = tilt0; const ph = R() * 10;
  g.userData.U = U;
  g.userData.update = (t, look = null, k = 1) => { body.rotation.z = Math.sin(t * 0.9 + ph) * 0.02; head.rotation.z = tilt0 + Math.sin(t * 0.7 + ph) * 0.03;
    if (look) { const lp = g.worldToLocal(look.clone()); const yaw = Math.atan2(lp.x, lp.z); head.rotation.y = yaw * k; } else head.rotation.y = 0; };
  return g;
}

export function cornfield(o = {}) { const { x0 = -30, x1 = 30, z0 = -40, z1 = -4, seed = 5, color = 0x9a8a4a, rowGap = 1.1, gap = 0.55 } = o; const R = rng(seed);
  const pos = []; for (let x = x0; x <= x1; x += rowGap) { if (o.path && Math.abs(x - o.path.x) < o.path.w) continue; for (let z = z0; z <= z1; z += gap) if (!o.clear || !o.clear.some(c => Math.hypot(x - c.x, z - c.z) < c.r)) pos.push([x + (R() - 0.5) * 0.3, z + (R() - 0.5) * 0.2, 1.8 + R() * 0.9, R()]); }
  const g = new THREE.Group(); const stalkM = M(color), leafM = M(new THREE.Color(color).multiplyScalar(0.85).getHex(), { side: THREE.DoubleSide }), tasselM = M(0xd8b860);
  const stalk = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.025, 0.04, 1, 5), stalkM, pos.length); const leafGeo = new THREE.PlaneGeometry(0.12, 0.9); leafGeo.translate(0, 0.45, 0);
  const leaves = new THREE.InstancedMesh(leafGeo, leafM, pos.length * 4); const tassel = new THREE.InstancedMesh(new THREE.ConeGeometry(0.08, 0.35, 5), tasselM, pos.length); const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
  pos.forEach(([x, z, h, r], i) => { m4.compose(new THREE.Vector3(x, h / 2, z), q.identity(), new THREE.Vector3(1, h, 1)); stalk.setMatrixAt(i, m4);
    m4.compose(new THREE.Vector3(x, h + 0.12, z), q.identity(), new THREE.Vector3(1, 1, 1)); tassel.setMatrixAt(i, m4);
    for (let k = 0; k < 4; k++) { e.set(1.0 + r * 0.3, r * 6.28 + k * 1.7, 0); q.setFromEuler(e); m4.compose(new THREE.Vector3(x, h * (0.3 + k * 0.15), z), q, new THREE.Vector3(1, 0.8 + r * 0.4, 1)); leaves.setMatrixAt(i * 4 + k, m4); } });
  [stalk, leaves, tassel].forEach(m => { m.castShadow = true; m.receiveShadow = true; m.userData.noBlock = true; g.add(m); }); g.name = 'ok:cornfield'; g.userData.noBlock = true; return g; }

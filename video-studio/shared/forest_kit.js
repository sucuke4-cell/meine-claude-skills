// ===== Forest kit (big-worlds for nature): a dense, endless-looking forest in a few draw calls =====
// makeForest({ center, radius, clear:[{x,z,r}], paths:[[x0,z0,x1,z1,width]], seed, mix }) → { group, setNight(k), heroTree(seed,kind) }
//  - instanced pines + round trees + bushes + rocks + mushrooms + fallen logs, denser toward the edge (wall of trees on the horizon)
//  - forest-floor ground with a dirt path texture painted in, grass tufts kept off paths and clearings
//  - hero trees near the camera should be real treePine/treeRound groups (windSway works on them); the far forest stays instanced
// Deterministic (seeded rng). All instanced parts are noBlock so safeCam never fights hundreds of trunks.
import * as THREE from 'three';
import { rng, mat, canvasTex } from './world_kit.js';
import { grassTufts } from './detail_kit.js';
const hex = c => '#' + c.toString(16).padStart(6, '0');

function floorTex(seed, paths, C, size) {
  return canvasTex(2048, 2048, (g, w, h) => { const r = rng(seed); g.fillStyle = '#3a5a2a'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 2600; i++) { const x = r() * w, y = r() * h, s = 6 + r() * 40; g.fillStyle = ['#2f4f22', '#4a6a30', '#5a4a2a', '#3a5228', '#6a5a30'][i % 5]; g.globalAlpha = 0.25 + r() * 0.35; g.beginPath(); g.ellipse(x, y, s, s * (0.4 + r() * 0.6), r() * 3, 0, 7); g.fill(); }
    g.globalAlpha = 1; const toPx = (x, z) => [((x - C.x) / size + 0.5) * w, ((z - C.z) / size + 0.5) * h];
    for (const [x0, z0, x1, z1, wd] of paths) { const [a, b] = toPx(x0, z0), [c, d] = toPx(x1, z1), lw = wd / size * w;
      g.strokeStyle = '#7a5a3a'; g.lineCap = 'round'; g.lineWidth = lw * 1.25; g.globalAlpha = 0.5; g.beginPath(); g.moveTo(a, b); g.lineTo(c, d); g.stroke();
      g.globalAlpha = 1; g.strokeStyle = '#8a6a44'; g.lineWidth = lw; g.beginPath(); g.moveTo(a, b); g.lineTo(c, d); g.stroke();
      for (let i = 0; i < 160; i++) { const u = r(), px = a + (c - a) * u + (r() - 0.5) * lw, py = b + (d - b) * u + (r() - 0.5) * lw; g.fillStyle = r() < 0.5 ? '#6a4a2a' : '#a08058'; g.fillRect(px, py, 3 + r() * 6, 3 + r() * 6); } }
  });
}
const distToSeg = (x, z, [x0, z0, x1, z1]) => { const dx = x1 - x0, dz = z1 - z0, L = dx * dx + dz * dz || 1; let u = ((x - x0) * dx + (z - z0) * dz) / L; u = Math.max(0, Math.min(1, u)); return Math.hypot(x - x0 - dx * u, z - z0 - dz * u); };

export function makeForest(o = {}) {
  const C = o.center || new THREE.Vector3(), R = o.radius ?? 120, seed = o.seed ?? 3, r = rng(seed), clear = o.clear || [], paths = o.paths || [];
  const g = new THREE.Group(); g.name = 'forest';
  const size = R * 2.4; const ft = floorTex(seed, paths, C, size);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(size, size), mat(0xffffff, { map: ft, roughness: 0.95 })); floor.rotation.x = -Math.PI / 2; floor.position.set(C.x, 0, C.z); floor.receiveShadow = true; floor.userData.noBlock = true; g.add(floor);
  const free = (x, z, pad = 0) => clear.every(c => Math.hypot(x - c.x, z - c.z) > c.r + pad) && paths.every(p => distToSeg(x, z, p) > p[4] / 2 + 0.8 + pad);
  // instanced geometry
  const trunkG = new THREE.CylinderGeometry(0.16, 0.26, 1, 7); trunkG.translate(0, 0.5, 0);
  const pineG = new THREE.ConeGeometry(1, 1.3, 9); const roundG = new THREE.IcosahedronGeometry(1, 1);
  const barkM = mat(0x4a3424, { roughness: 0.95 }), pineM = mat(0xffffff, { roughness: 0.9, flatShading: true }), roundM = mat(0xffffff, { roughness: 0.85, flatShading: true });
  const N = o.count ?? 900; const trunks = new THREE.InstancedMesh(trunkG, barkM, N), pines = new THREE.InstancedMesh(pineG, pineM, N * 3), rounds = new THREE.InstancedMesh(roundG, roundM, N * 3);
  const d = new THREE.Object3D(), col = new THREE.Color(); let ti = 0, pi = 0, ri = 0;
  const pineCols = [0x1f4d2e, 0x255a34, 0x1a3f26, 0x2c5e36], roundCols = [0x2f6b2f, 0x376f34, 0x245c2a, 0x4a7a32, 0x5a7a2a];
  for (let k = 0; k < N * 4 && ti < N; k++) {
    const a = r() * Math.PI * 2, rr = Math.sqrt(r()) * R; const x = C.x + Math.cos(a) * rr, z = C.z + Math.sin(a) * rr;
    const s = (0.8 + r() * 0.7) * (1 + 0.6 * (rr / R)); if (!free(x, z, 1.6 * s)) continue; /* lesson wolf1: keep the CANOPY (1.6*s wide) off paths/clearings, not just the trunk */ const pine = r() < (o.mix ?? 0.55); const th = pine ? 1.2 * s : 2.2 * s;
    d.position.set(x, 0, z); d.rotation.set(0, r() * 6, 0); d.scale.set(s, th, s); d.updateMatrix(); trunks.setMatrixAt(ti++, d.matrix);
    if (pine) for (let i = 0; i < 3; i++) { const cs = (1.6 - i * 0.38) * s; d.position.set(x, th + i * 0.85 * s, z); d.scale.set(cs, cs, cs); d.updateMatrix(); pines.setMatrixAt(pi, d.matrix); pines.setColorAt(pi++, col.setHex(pineCols[(i + ti) % 4])); }
    else for (let i = 0; i < 3; i++) { const cs = (1.5 - i * 0.25) * s * (0.9 + r() * 0.3); d.position.set(x + (r() - 0.5) * 0.5 * s, th + i * 0.75 * s, z + (r() - 0.5) * 0.5 * s); d.scale.setScalar(cs); d.updateMatrix(); rounds.setMatrixAt(ri, d.matrix); rounds.setColorAt(ri++, col.setHex(roundCols[(i + ti) % 5])); }
  }
  trunks.count = ti; pines.count = pi; rounds.count = ri;
  for (const m of [trunks, pines, rounds]) { m.castShadow = true; m.receiveShadow = true; m.userData.noBlock = true; m.instanceMatrix.needsUpdate = true; if (m.instanceColor) m.instanceColor.needsUpdate = true; g.add(m); }
  // bushes, rocks, mushrooms, logs
  const bushM = mat(0xffffff, { roughness: 0.9, flatShading: true }), bushes = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 1), bushM, 500); let bi = 0;
  const rockG = new THREE.DodecahedronGeometry(1, 0), rocks = new THREE.InstancedMesh(rockG, mat(0x7a7a72, { roughness: 0.95, flatShading: true }), 160); let ki = 0;
  const capG = new THREE.SphereGeometry(1, 10, 6, 0, Math.PI * 2, 0, Math.PI / 2), shroomCap = new THREE.InstancedMesh(capG, mat(0xffffff, { roughness: 0.5 }), 120), stemG = new THREE.CylinderGeometry(0.4, 0.5, 1, 6); stemG.translate(0, 0.5, 0); const shroomStem = new THREE.InstancedMesh(stemG, mat(0xf4ecd8, { roughness: 0.7 }), 120); let mi = 0;
  for (let k = 0; k < 4000 && (bi < 500 || ki < 160 || mi < 120); k++) { const a = r() * Math.PI * 2, rr = 3 + Math.sqrt(r()) * R * 0.9; const x = C.x + Math.cos(a) * rr, z = C.z + Math.sin(a) * rr; if (!free(x, z, -0.6)) continue; const t = r();
    if (t < 0.6 && bi < 500) { const s = 0.5 + r() * 0.9; d.position.set(x, s * 0.45, z); d.rotation.set(0, r() * 6, 0); d.scale.set(s * 1.3, s * 0.8, s * 1.2); d.updateMatrix(); bushes.setMatrixAt(bi, d.matrix); bushes.setColorAt(bi++, col.setHex(roundCols[bi % 5])); }
    else if (t < 0.85 && ki < 160) { const s = 0.3 + r() * 0.9; d.position.set(x, s * 0.3, z); d.rotation.set(r() * 3, r() * 3, r() * 3); d.scale.set(s, s * 0.7, s); d.updateMatrix(); rocks.setMatrixAt(ki++, d.matrix); }
    else if (mi < 120) { const s = 0.08 + r() * 0.12; d.position.set(x, 0, z); d.rotation.set(0, 0, 0); d.scale.set(s * 0.5, s * 1.4, s * 0.5); d.updateMatrix(); shroomStem.setMatrixAt(mi, d.matrix); d.position.y = s * 1.35; d.scale.set(s * 1.2, s * 0.9, s * 1.2); d.updateMatrix(); shroomCap.setMatrixAt(mi, d.matrix); shroomCap.setColorAt(mi++, col.setHex(r() < 0.6 ? 0xd8302a : 0xc89a5a)); } }
  bushes.count = bi; rocks.count = ki; shroomCap.count = shroomStem.count = mi;
  for (const m of [bushes, rocks, shroomCap, shroomStem]) { m.castShadow = true; m.receiveShadow = true; m.userData.noBlock = true; m.instanceMatrix.needsUpdate = true; if (m.instanceColor) m.instanceColor.needsUpdate = true; g.add(m); }
  // grass tufts near the middle, off paths/clearings edges kept natural
  const tufts = grassTufts(o.tufts ?? 1400, { x0: C.x - R * 0.35, x1: C.x + R * 0.35, z0: C.z - R * 0.35, z1: C.z + R * 0.35 }, { flowers: 0.12, seed: seed + 5, keepOut: (x, z) => paths.some(p => distToSeg(x, z, p) < p[4] / 2) });
  g.add(tufts);
  const nightables = [pineM, roundM, bushM];
  return { group: g, setNight(k) { nightables.forEach(m => m.color.setScalar(1 - k * 0.45)); } };
}
// fireflies / will-o-wisps: tiny glowing points that drift (deterministic in t)
export function fireflies(count, area, color = 0xfff2a0, seed = 9) {
  const r = rng(seed); const geo = new THREE.BufferGeometry(); const pos = new Float32Array(count * 3); const base = [];
  for (let i = 0; i < count; i++) base.push([area.x0 + r() * (area.x1 - area.x0), area.y0 + r() * (area.y1 - area.y0), area.z0 + r() * (area.z1 - area.z0), r() * 6]);
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const m = new THREE.PointsMaterial({ color, size: 0.09, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending });
  const p = new THREE.Points(geo, m); p.userData.noBlock = true;
  p.userData.update = t => { for (let i = 0; i < count; i++) { const [x, y, z, ph] = base[i]; pos[i * 3] = x + Math.sin(t * 0.5 + ph) * 0.6; pos[i * 3 + 1] = y + Math.sin(t * 0.8 + ph * 2) * 0.3; pos[i * 3 + 2] = z + Math.cos(t * 0.4 + ph) * 0.6; } geo.attributes.position.needsUpdate = true; m.opacity = 0.6 + 0.4 * Math.sin(t * 3); };
  return p;
}

// ===== City kit: BIG worlds so the background is never empty =====
// makeWorld() fills a large area (hundreds of metres) around the hero set with a street grid, hundreds of
// instanced buildings (cheap to render), trees, a hazy skyline ring and horizon hills. Hand-built hero props
// (world_kit buildings, Blender GLBs) stay in a "keep clear" circle in the middle.
// Rule: wherever the camera looks, it must see town → skyline → hills → sky (never an empty plane).
import * as THREE from 'three';
const rng = seed => () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const tex = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };

const STYLES = {
  town: { floors: [1, 2, 2, 3], pitched: 0.75, palette: [0xf2b8a0, 0xa8d0e8, 0xf4dc90, 0xb8e0b0, 0xe0b8e0, 0xf0c8a0, 0xc8d8f0, 0xe8e0d0], roof: [0x8a4a3a, 0x3a5a7a, 0x6a4a6a, 0x5a3a2a, 0x4a6a4a], sky: [2, 5] },
  grey: { floors: [1, 2, 2, 3], pitched: 0.6, palette: [0x8a8e96, 0x9a9488, 0x7a8490, 0xa09a94, 0x868a80], roof: [0x4a4e56, 0x3a3e46], sky: [2, 6] },
  city: { floors: [4, 6, 9, 14, 20], pitched: 0.05, palette: [0xc8ccd4, 0xa8b4c4, 0xd8d0c4, 0x8a96a8, 0xb8c4d0, 0xe0d8cc], roof: [0x4a4e56], sky: [10, 28] },
};

// window façade textures for N floors (wall is white so instance colour tints it)
function facade(floors, cols, seed, lit = false) {
  const r = rng(seed);
  return tex(128, 64 * floors, (g, w, h) => {
    g.fillStyle = lit ? '#000' : '#fff'; g.fillRect(0, 0, w, h);
    for (let f = 0; f < floors; f++) for (let c = 0; c < cols; c++) {
      const x = 10 + c * (108 / cols), y = f * 64 + 14, ww = 108 / cols - 12;
      if (lit) { if (r() < 0.45) { g.fillStyle = r() < 0.2 ? '#9ad0ff' : '#ffd890'; g.fillRect(x, y, ww, 34); } }
      else { g.fillStyle = '#3a4656'; g.fillRect(x, y, ww, 34); g.fillStyle = 'rgba(255,255,255,0.35)'; g.fillRect(x + 2, y + 2, ww * 0.4, 10); g.fillStyle = 'rgba(0,0,0,0.25)'; g.fillRect(x - 2, y + 34, ww + 4, 4); }
    }
    if (!lit) { for (let f = 0; f < floors; f++) for (let c = 0; c < cols; c++) { const x = 10 + c * (108 / cols), ww = 108 / cols - 12; g.fillStyle = 'rgba(255,255,255,0.55)'; g.fillRect(x - 3, f * 64 + 48, ww + 6, 4); } // sills
      for (let i = 0; i < 500; i++) { g.fillStyle = `rgba(0,0,0,${r() * 0.05})`; g.fillRect(r() * w, r() * h, 2, 2); }
      const grd = g.createLinearGradient(0, h - 40, 0, h); grd.addColorStop(0, 'rgba(40,32,24,0)'); grd.addColorStop(1, 'rgba(40,32,24,0.35)'); g.fillStyle = grd; g.fillRect(0, h - 40, w, 40); } // street grime at the base
  });
}
// one block cell seen from above: road ring, kerb, sidewalk, inner ground
function blockTex(style, seed, roadFrac = 0.12) {
  const r = rng(seed); const RB = Math.round(512 * roadFrac), SW = RB + 22;
  return tex(512, 512, (g, w, h) => {
    g.fillStyle = '#5a5e66'; g.fillRect(0, 0, w, h);                         // asphalt
    for (let i = 0; i < 600; i++) { g.fillStyle = `rgba(0,0,0,${r() * 0.12})`; g.fillRect(r() * w, r() * h, 3, 3); }
    g.fillStyle = '#e8e4d0'; for (let i = 0; i < 8; i++) { g.fillRect(i * 64 + 20, 0, 26, 4); g.fillRect(0, i * 64 + 20, 4, 26); g.fillRect(i * 64 + 20, h - 4, 26, 4); g.fillRect(w - 4, i * 64 + 20, 4, 26); } // centre-line dashes (shared with neighbour tile)
    g.fillStyle = '#b8b4aa'; g.fillRect(RB, RB, w - 2 * RB, h - 2 * RB);                   // sidewalk
    g.fillStyle = 'rgba(0,0,0,0.25)'; g.strokeStyle = 'rgba(0,0,0,0.25)'; g.lineWidth = 3; g.strokeRect(RB, RB, w - 2 * RB, h - 2 * RB); // kerb
    g.fillStyle = style === 'city' ? '#a8a49a' : '#6aa84a'; g.fillRect(SW, SW, w - 2 * SW, h - 2 * SW); // inner (plaza / grass)
    if (style !== 'city') for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(${r() < 0.5 ? '40,90,30' : '120,170,80'},0.35)`; g.fillRect(SW + r() * (w - 2 * SW), SW + r() * (h - 2 * SW), 2, 5); }
    g.fillStyle = '#f0ece0'; for (let i = 0; i < 5; i++) { g.fillRect(RB + 6 + i * 12, RB - 34, 7, 30); g.fillRect(RB - 34, RB + 6 + i * 12, 30, 7); } // zebra crossings
  });
}

/**
 * makeWorld({ center, radius, style, seed, block, street, clear:[{x,z,r}], skyline:true, hills:true, trees:true })
 * returns { group, update(t), setNight(k) }
 */
export function makeWorld(o = {}) {
  // o.snow (pets1, 2026-12-03): winter town — white ground + far plane, snow on the roofs, snowy tree crowns, white hills
  const S0 = STYLES[o.style || 'town'], S = o.snow ? { ...S0, roof: [0xf2f5fa, 0xe6ecf4, 0xdde5ef] } : S0, seed = o.seed ?? 1, r = rng(seed);
  const C = o.center || new THREE.Vector3(), R = o.radius ?? 160, B = o.block ?? 26, ST = o.street ?? 8, cell = B + ST;
  const clear = o.clear || [{ x: C.x, z: C.z, r: 30 }];
  const g = new THREE.Group(); g.name = 'world';
  // ground with the street grid (one texture = one cell, repeated)
  let n = Math.ceil(R * 2 / cell) + 2; n += n % 2; const gt = blockTex(o.style || 'town', seed, (ST / 2) / cell); gt.wrapS = gt.wrapT = THREE.RepeatWrapping; gt.repeat.set(n, n);
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(n * cell, n * cell), new THREE.MeshStandardMaterial({ map: gt, roughness: 0.92, color: o.snow ? 0xdfe7f2 : 0xffffff }));
  ground.rotation.x = -Math.PI / 2; ground.position.set(C.x - ST / 2 + cell / 2 - cell / 2 + ST / 2, -0.03, C.z); ground.receiveShadow = true; g.add(ground);
  const far = new THREE.Mesh(new THREE.CircleGeometry(R * 6, 48), new THREE.MeshStandardMaterial({ color: o.snow ? 0xeaf0f8 : o.style === 'city' ? 0x8a8a84 : 0x6a9a4a, roughness: 1 }));
  far.rotation.x = -Math.PI / 2; far.position.set(C.x, -0.06, C.z); g.add(far);
  // building lots: 2–6 houses per block, along the block edges
  const lots = [];
  const inClear = (x, z, pad = 0) => clear.some(c => Math.hypot(x - c.x, z - c.z) < c.r + pad);
  for (let i = -n / 2; i < n / 2; i++) for (let j = -n / 2; j < n / 2; j++) {
    const bx = C.x + i * cell + ST / 2 + B / 2, bz = C.z + j * cell + ST / 2 + B / 2; // block centre
    const d = Math.hypot(bx - C.x, bz - C.z); if (d > R) continue;
    const park = r() < 0.08; if (park) { lots.push({ park: true, x: bx, z: bz }); continue; }
    const per = 2 + Math.floor(r() * 2);  // houses per side
    for (const side of [0, 1, 2, 3]) for (let k = 0; k < per; k++) {
      const along = (k + 0.5) / per - 0.5; const dep = B * 0.36, inset = 2.5 + dep / 2;
      let x = bx, z = bz, ry = 0;
      if (side === 0) { x += along * (B - 4); z += B / 2 - inset; ry = 0; } else if (side === 1) { x += along * (B - 4); z -= B / 2 - inset; ry = Math.PI; }
      else if (side === 2) { x += B / 2 - inset; z += along * (B - 4); ry = Math.PI / 2; } else { x -= B / 2 - inset; z += along * (B - 4); ry = -Math.PI / 2; }
      if (inClear(x, z, 6)) continue;
      lots.push({ x, z, ry, w: (B - 4) / per - 1.2, d: dep, dist: d });
    }
  }
  // instanced bodies, grouped by floor count (so window rows match)
  const floorSet = [...new Set(S.floors)]; const dummy = new THREE.Object3D(); const col = new THREE.Color();
  const bodies = [], litMats = [];
  for (const fl of floorSet) {
    const list = lots.filter(l => !l.park && (l.fl ??= S.floors[Math.floor(r() * S.floors.length)] + (l.dist > R * 0.6 && o.style === 'city' ? 4 : 0)) === fl);
    if (!list.length) continue;
    const map = facade(fl, 3, seed + fl), em = facade(fl, 3, seed + fl, true); map.wrapS = THREE.RepeatWrapping; em.wrapS = THREE.RepeatWrapping;
    const mat = new THREE.MeshStandardMaterial({ map, emissiveMap: em, emissive: 0xffffff, emissiveIntensity: 0, roughness: 0.8 }); litMats.push(mat);
    const geo = new THREE.BoxGeometry(1, 1, 1); geo.translate(0, 0.5, 0);
    const mesh = new THREE.InstancedMesh(geo, mat, list.length); mesh.castShadow = mesh.receiveShadow = true;
    list.forEach((l, i) => { const h = fl * 3.2 + 0.6; dummy.position.set(l.x, 0, l.z); dummy.rotation.set(0, l.ry, 0); dummy.scale.set(l.w, h, l.d); dummy.updateMatrix(); mesh.setMatrixAt(i, dummy.matrix); mesh.setColorAt(i, col.setHex(S.palette[Math.floor(r() * S.palette.length)])); l.h = h; });
    g.add(mesh); bodies.push(mesh);
  }
  // pitched roofs on low houses
  const pit = lots.filter(l => !l.park && l.h && l.h < 12 && r() < S.pitched);
  if (pit.length) { const geo = new THREE.ConeGeometry(0.7071, 1, 4); geo.rotateY(Math.PI / 4); geo.translate(0, 0.5, 0);
    const mesh = new THREE.InstancedMesh(geo, new THREE.MeshStandardMaterial({ roughness: 0.85, flatShading: true }), pit.length); mesh.castShadow = true;
    pit.forEach((l, i) => { dummy.position.set(l.x, l.h, l.z); dummy.rotation.set(0, l.ry, 0); dummy.scale.set(l.w * 1.08, 2.4 + r() * 1.2, l.d * 1.08); dummy.updateMatrix(); mesh.setMatrixAt(i, dummy.matrix); mesh.setColorAt(i, col.setHex(S.roof[Math.floor(r() * S.roof.length)])); });
    g.add(mesh); }
  // rooftop boxes on flat roofs (AC units / water tanks) for silhouette detail
  const flat = lots.filter(l => !l.park && l.h && !pit.includes(l));
  if (flat.length) { const mesh = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshStandardMaterial({ color: 0x9a9ea6, roughness: 0.7 }), flat.length);
    flat.forEach((l, i) => { dummy.position.set(l.x + (r() - 0.5) * l.w * 0.4, l.h + 0.6, l.z); dummy.rotation.set(0, l.ry, 0); dummy.scale.set(1.6 + r() * 2, 1.2, 1.6 + r() * 1.5); dummy.updateMatrix(); mesh.setMatrixAt(i, dummy.matrix); }); g.add(mesh); }
  // trees: along sidewalks + many in parks
  if (o.trees !== false) {
    const spots = [];
    for (const l of lots) { if (l.park) { for (let k = 0; k < 14; k++) spots.push([l.x + (r() - 0.5) * (B - 8), l.z + (r() - 0.5) * (B - 8), 1 + r() * 0.6]); } else if (r() < 0.35) { const ox = Math.sin(l.ry), oz = Math.cos(l.ry); spots.push([l.x + ox * (l.d / 2 + 1.3) + (r() - 0.5) * 2, l.z + oz * (l.d / 2 + 1.3), 0.6 + r() * 0.35]); } }
    const ok = spots.filter(([x, z]) => !inClear(x, z, 2));
    const trunk = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.22, 0.3, 1, 6).translate(0, 0.5, 0), new THREE.MeshStandardMaterial({ color: 0x6a4a30, roughness: 1 }), ok.length);
    const crown = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 1), new THREE.MeshStandardMaterial({ roughness: 0.9, flatShading: true }), ok.length); trunk.castShadow = crown.castShadow = true;
    const greens = o.snow ? [0xe8eef6, 0xcfdccf, 0xdfe8f0, 0xb8ccbc] : [0x3a8a44, 0x4a9a4a, 0x2e7a3a, 0x5aa84a];
    ok.forEach(([x, z, s], i) => { dummy.rotation.set(0, r() * 6, 0); dummy.position.set(x, 0, z); dummy.scale.set(s, 2.6 * s, s); dummy.updateMatrix(); trunk.setMatrixAt(i, dummy.matrix); dummy.position.set(x, 3.2 * s, z); dummy.scale.set(2.0 * s, 2.2 * s, 2.0 * s); dummy.updateMatrix(); crown.setMatrixAt(i, dummy.matrix); crown.setColorAt(i, col.setHex(greens[i % 4])); });
    g.add(trunk, crown); g.userData.crown = crown;
  }
  // skyline ring: taller, hazier buildings beyond the grid (fills every horizon)
  if (o.skyline !== false) {
    const cnt = 160, mesh = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1).translate(0, 0.5, 0), new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.9 }), cnt);
    const hz = o.style === 'city' ? [0xa8b4c8, 0x98a4b8, 0xb8c0cc] : [0xb8c8d0, 0xc8d0c8, 0xa8b8c4];
    for (let i = 0; i < cnt; i++) { const a = (i / cnt) * Math.PI * 2 + r() * 0.03, rr = R * (1.15 + r() * 0.5); const h = (S.sky[0] + r() * (S.sky[1] - S.sky[0])) * 3.2;
      dummy.position.set(C.x + Math.cos(a) * rr, 0, C.z + Math.sin(a) * rr); dummy.rotation.set(0, -a, 0); dummy.scale.set(10 + r() * 14, h, 10 + r() * 10); dummy.updateMatrix(); mesh.setMatrixAt(i, dummy.matrix); mesh.setColorAt(i, col.setHex(hz[i % 3])); }
    g.add(mesh); g.userData.skyline = mesh;
  }
  // horizon hills / mountains
  if (o.hills !== false) {
    const cnt = 26, mesh = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 16, 10), new THREE.MeshStandardMaterial({ roughness: 1, flatShading: true }), cnt);
    for (let i = 0; i < cnt; i++) { const a = (i / cnt) * Math.PI * 2, rr = R * (2.3 + r() * 0.6); dummy.position.set(C.x + Math.cos(a) * rr, -R * 0.05, C.z + Math.sin(a) * rr); dummy.rotation.set(0, r() * 6, 0); dummy.scale.set(R * (0.5 + r() * 0.4), R * (0.18 + r() * 0.25), R * (0.4 + r() * 0.3)); dummy.updateMatrix(); mesh.setMatrixAt(i, dummy.matrix); mesh.setColorAt(i, col.setHex((o.snow ? [0xdfe6ee, 0xe8eef4, 0xcfd8e2, 0xf0f4f8] : [0x7aa070, 0x8ab080, 0x6a9068, 0x9ab4a0])[i % 4])); }
    g.add(mesh);
  }
  g.userData.lots = lots;
  return {
    group: g,
    // windows glow at night (0..1); emissive map only lights ~45 % of the windows
    setNight(k) { litMats.forEach(m => m.emissiveIntensity = k * 1.6); },
  };
}

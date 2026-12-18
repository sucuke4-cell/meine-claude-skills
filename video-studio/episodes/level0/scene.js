// level0 "In This Town, Everyone Gets a Level at 16… Mine Said ZERO" — SETS (2026-12-17). Map preview first (user rule: show everything first).
// Sets: TOWN (x 0) street + Hunter Hall front + laundromat · HALL interior (x 300) · LAUNDRO interior (x -300) · DUNGEON gate world (x 600)
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { v3, canvasTex } from '../../shared/world_kit.js';
import { makeAnimeAvatar } from '../../shared/avatars_anime.js';
import { setBlockFace, poseBlock, walkBlock } from '../../shared/avatars_block.js';
import { setupStage, storyTools } from '../../shared/story_kit.js';
import { addLens } from '../../shared/lens_kit.js';
import { buildWorld, glowEyes, rocks, embers, fogCards } from '../../shared/realism_kit.js';
import { timberHouse, lantern, TEX } from '../../shared/prop_kit.js';
import { banner, chandelier } from '../../shared/room_kit.js';
import { gate, shadowCage, shadowArmor, powerAura, redKnight, shadowAbsorb } from '../../shared/armor_kit.js';
import { beast } from '../../shared/creature_kit.js';
const stage = await setupStage(TL, { mood: 'night' }); const { scene, camera } = stage;
const T = storyTools(stage, TL, {}); const lens = addLens(stage, {});
const M = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.8, ...o });
const box = (w, h, d, m, x, y, z, par) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); b.castShadow = b.receiveShadow = true; par.add(b); return b; };
const label = (text, w, h, o = {}) => new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ transparent: true, map: canvasTex(512, Math.round(512 * h / w), (g, W, H) => {
  g.fillStyle = o.bg ?? 'rgba(0,0,0,0)'; g.fillRect(0, 0, W, H); g.font = `800 ${o.size ?? H * 0.6}px Inter, DejaVu Sans, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.shadowColor = o.glow ?? 'transparent'; g.shadowBlur = o.glow ? 24 : 0; g.fillStyle = o.color ?? '#fff'; g.fillText(text, W / 2, H / 2); }) }));

// ---------------- CAST ----------------
const rowan = makeAnimeAvatar({ seed: 31, skin: 0xf0d0bc, shirt: 'jacket', color: 0x3a3e46, sleeve: 0x3a3e46, pants: 0x2a2a30, shoes: 0x4a4440,
  hair: { style: 'swoop', color: 0x1a161a }, face: { iris: 0x4a3a5a }, scale: 0.3, wear: 0.45 });
const lia = makeAnimeAvatar({ seed: 32, skin: 0xf2d4c0, shirt: 'puffer', color: 0xe8c03a, sleeve: 0xe8c03a, pants: 0x3a4a6a, shoes: 0xc84a3a,
  hair: { style: 'ponytail', color: 0x2a1e1a }, face: { iris: 0x5a4a6a, lashes: true }, scale: 0.22, wear: 0.15 });
const darius = makeAnimeAvatar({ seed: 33, skin: 0xe8c4a8, shirt: 'coat', color: 0xe8e4dc, sleeve: 0xe8e4dc, pants: 0x2a2a34, shoes: 0x1a1a1e,
  hair: { style: 'slick', color: 0xd8d0c0 }, face: { iris: 0xc8a040, brow: 0xa89870 }, scale: 0.33, wear: 0 });
scene.add(rowan); scene.add(lia); scene.add(darius);
const crowd = []; const CROWD = [[0x6a3a3a, 'bob', 0x3a2a1a], [0x3a5a3a, 'slick', 0x1a1a1a], [0x4a4a6a, 'curly', 0x2a1a14], [0x7a6a4a, 'ponytail', 0x6a3a1a], [0x2a3a5a, 'swoop', 0x0a0a0a], [0x5a2a4a, 'bun', 0x3a2a2a]];
for (let i = 0; i < 6; i++) { const [c, h, hc] = CROWD[i]; const a = makeAnimeAvatar({ seed: 50 + i, skin: [0xf0d0bc, 0xc8a088, 0xe8c4a8, 0x8a6048, 0xf2d8c8, 0xd8b090][i], shirt: i % 2 ? 'jacket' : 'tee', color: c, sleeve: c, pants: 0x2a2a30, shoes: 0x2a2420,
  hair: { style: h, color: hc }, face: { iris: 0x4a3a2a, lashes: i % 3 === 0 }, scale: 0.29 + (i % 3) * 0.01, wear: 0.2 }); scene.add(a); crowd.push(a); }
// props in hands / scene
const mop = new THREE.Group(); { const st = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 1.5, 8), M(0x8a6a42)); st.position.y = 0.75; mop.add(st); const hd = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.2, 0.16, 12), M(0xd8d4c4, { roughness: 1 })); mop.add(hd);
  const bucket = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.16, 0.32, 14, 1, true), M(0x3a6a9a, { side: THREE.DoubleSide })); bucket.position.set(0.45, 0.16, 0.1); mop.add(bucket); } scene.add(mop);

// ---------------- TOWN (x 0): street, houses, laundromat, Hunter Hall front ----------------
const town = new THREE.Group(); town.name = 'TOWN'; scene.add(town);
const STREET_KEEP = []; for (let z = 14; z >= -46; z -= 6) STREET_KEEP.push([0, z, 6.5]);
const W_TOWN = await buildWorld(scene, 'nightVillage', { flat: 60, keepClear: [...STREET_KEEP, [-7, -4, 5], [7, -4, 5]],
  override: { sky: { top: 0x04060e, mid: 0x14203a, horizon: 0x4a5a78, sun: 0xd8e4ff, sunDir: [-0.3, 0.3, -1], sunSize: 0.006, cloudLit: 0x6a7a9a, cloudShade: 0x10141e, cover: 0.5, stars: 0.8 }, fog: [0x1a2236, 0.012] } });
W_TOWN.group.add(town);
{ const road = new THREE.Mesh(new THREE.PlaneGeometry(7, 64), new THREE.MeshStandardMaterial({ map: TEX.cobble(0x6a6a72, 3, 10), roughness: 0.9 })); road.material.map.repeat.set(2, 18); road.rotation.x = -Math.PI / 2; road.position.set(0, 0.02, -16); road.receiveShadow = true; town.add(road); }
const HOUSES = [[-7, 8, 1], [7, 8, 2], [7, -4, 3], [-7, -15, 4], [7, -15, 5], [-7, -26, 6], [7, -26, 7]];
HOUSES.forEach(([x, z, sd]) => { const h = timberHouse({ seed: sd, lit: 0.9, flowers: false, wall: [0xd8ccb4, 0xc8bca4, 0xb8b0a0][sd % 3], roof: [0x4a3a3a, 0x3a3a46, 0x5a3a2a][sd % 3] }); h.position.set(x, 0, z); h.rotation.y = x < 0 ? Math.PI / 2 : -Math.PI / 2; town.add(h); });
for (let z = 12; z >= -32; z -= 8) for (const s of [-1, 1]) { const l = lantern({}); l.position.set(s * 3.8, 0, z + (s > 0 ? 4 : 0)); town.add(l); const pl = new THREE.PointLight(0xffb060, 5, 9, 1.6); pl.position.set(s * 3.8, 3.1, z + (s > 0 ? 4 : 0)); town.add(pl); }
// laundromat: flat-roof shop with a big lit window + sign
const laundro = new THREE.Group(); laundro.position.set(-7.5, 0, -4); laundro.rotation.y = Math.PI / 2; town.add(laundro);
{ box(7, 3.6, 5, new THREE.MeshStandardMaterial({ map: TEX.plaster(0x9aa0a8, 9), roughness: 0.9 }), 0, 1.8, 0, laundro); box(7.3, 0.3, 5.3, M(0x2a2a30), 0, 3.75, 0, laundro);
  const glass = box(5, 2.2, 0.06, new THREE.MeshStandardMaterial({ color: 0xcfe8ff, emissive: 0x9ac8ff, emissiveIntensity: 1.1, roughness: 0.2 }), -0.4, 1.5, 2.52, laundro);
  box(1.1, 2.4, 0.06, M(0x2a3a4a), 2.7, 1.2, 2.52, laundro);
  const sign = label('WASH · 24H', 4.4, 0.8, { color: '#bfe8ff', glow: '#3aa0ff', bg: '#0a1420' }); sign.position.set(0, 3.2, 2.56); laundro.add(sign);
  for (let i = 0; i < 4; i++) { const m = new THREE.Mesh(new THREE.CircleGeometry(0.32, 20), new THREE.MeshBasicMaterial({ color: 0x1a2a3a })); m.position.set(-2.4 + i * 1.3, 1.2, 2.56); laundro.add(m); }
  const lp = new THREE.PointLight(0xbfe0ff, 8, 8, 1.5); lp.position.set(0, 1.5, 3.6); laundro.add(lp); }
// Hunter Hall front: stone hall with columns, steps, banners and a glowing rank crystal over the door
const hallF = new THREE.Group(); hallF.position.set(0, 0, -44); town.add(hallF);
{ const st = new THREE.MeshStandardMaterial({ map: TEX.stoneWall(0x9a96a0, 7, 4, 2), roughness: 0.95 }); box(18, 9, 10, st, 0, 4.5, 0, hallF);
  const roof = new THREE.Mesh(new THREE.ConeGeometry(12, 4, 4), M(0x2a2a34)); roof.rotation.y = Math.PI / 4; roof.scale.z = 0.62; roof.position.y = 11; hallF.add(roof);
  for (let i = 0; i < 4; i++) box(18 - i * 0.6, 0.3, 1.2, st, 0, 0.15 + i * 0.3, 5.6 + (3 - i) * 0.5, hallF);
  for (const x of [-6, -3, 3, 6]) { const c = new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.5, 7.6, 16), M(0xb8b4bc)); c.position.set(x, 4.9, 5.8); c.castShadow = true; hallF.add(c); }
  box(14, 0.9, 1.4, st, 0, 9.1, 5.8, hallF); box(3.2, 4.6, 0.2, M(0x3a2414), 0, 3.4, 5.02, hallF);
  for (const x of [-4.5, 4.5]) { const b = banner({ color: 0x2a2a6a }); b.position.set(x, 6.5, 5.08); b.scale.setScalar(1.6); hallF.add(b); }
  const crys = new THREE.Mesh(new THREE.OctahedronGeometry(0.8), new THREE.MeshStandardMaterial({ color: 0x9ad0ff, emissive: 0x4aa0ff, emissiveIntensity: 2, roughness: 0.1 })); crys.position.set(0, 7.5, 5.4); crys.scale.y = 1.6; hallF.add(crys);
  const t = label('HUNTER HALL', 7, 0.9, { color: '#e8ecf4' }); t.position.set(0, 9.1, 6.52); hallF.add(t);
  const hl = new THREE.PointLight(0x8ac0ff, 20, 16, 1.5); hl.position.set(0, 7, 8); hallF.add(hl); }

// ---------------- HALL interior (x 300): ceremony hall with level orb + rank board ----------------
const hall = new THREE.Group(); hall.name = 'HALL'; hall.position.set(300, 0, 0); scene.add(hall);
{ const W = 16, D = 22, H = 8; const fl = new THREE.Mesh(new THREE.PlaneGeometry(W, D), new THREE.MeshStandardMaterial({ map: TEX.stoneWall(0x8a8690, 3, 6, 8), roughness: 0.6, metalness: 0.1 })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; hall.add(fl);
  const walls = new THREE.Mesh(new THREE.BoxGeometry(W, H, D), [0, 1, 2, 3, 4, 5].map(i => new THREE.MeshStandardMaterial({ map: TEX.stoneWall(0x7a7684, 11 + i, 4, 2), roughness: 0.95, side: THREE.BackSide })));
  walls.position.y = H / 2; walls.material[2].color.set(0x4a4654); walls.material[4].visible = false; walls.material[3].visible = false; /* -y face sat on the floor → z-fighting flicker */ hall.add(walls);   /* +y ceiling darker, +z wall open for the camera */
  for (const x of [-5.5, 5.5]) for (let z = -8; z <= 6; z += 4.6) { const c = new THREE.Mesh(new THREE.CylinderGeometry(0.4, 0.46, H, 16), M(0xa8a4b0)); c.position.set(x, H / 2, z); c.castShadow = true; hall.add(c); }
  const stg = box(9, 0.6, 4, new THREE.MeshStandardMaterial({ map: TEX.stoneWall(0x6a6674, 21, 3, 1) }), 0, 0.3, -8.5, hall);
  for (let i = 0; i < 2; i++) box(4, 0.3, 0.5, M(0x6a6674), 0, 0.15 + i * 0.3, -6.2 + (1 - i) * 0.5, hall);
  const ped = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.5, 1.1, 8), M(0x4a4658)); ped.position.set(0, 1.15, -8.3); hall.add(ped);
  const orb = new THREE.Mesh(new THREE.SphereGeometry(0.42, 32, 16), new THREE.MeshStandardMaterial({ color: 0xbfe0ff, emissive: 0x4aa0ff, emissiveIntensity: 1.6, roughness: 0.05, transparent: true, opacity: 0.92 })); orb.position.set(0, 2.15, -8.3); orb.name = 'orb'; hall.add(orb);
  const ol = new THREE.PointLight(0x6ab0ff, 12, 10, 1.4); ol.position.set(0, 2.6, -7.6); hall.add(ol);
  const board = new THREE.Mesh(new THREE.PlaneGeometry(6, 3.4), new THREE.MeshStandardMaterial({ roughness: 0.6, emissive: 0xffffff, emissiveIntensity: 0.25, map: canvasTex(1024, 580, (g, w, h) => {
    g.fillStyle = '#1a1a24'; g.fillRect(0, 0, w, h); g.strokeStyle = '#c8a860'; g.lineWidth = 12; g.strokeRect(10, 10, w - 20, h - 20); g.fillStyle = '#e8d8a8'; g.font = '800 64px Inter, DejaVu Sans'; g.textAlign = 'center'; g.fillText('HUNTER RANKS', w / 2, 90);
    ['S', 'A', 'B', 'C', 'D', 'E'].forEach((r, i) => { const x = 110 + i * 162; g.fillStyle = ['#ffd24a', '#ff8a4a', '#8ad0ff', '#9ae08a', '#c8c8c8', '#8a8a8a'][i]; g.font = '800 96px Inter, DejaVu Sans'; g.fillText(r, x, 230);
      g.fillStyle = '#d8d4c8'; g.font = '500 30px Inter, DejaVu Sans'; for (let k = 0; k < 4 - (i === 0 ? 3 : 0); k++) g.fillText(['LV 92', 'LV 71', 'LV 48', 'LV 30', 'LV 14', 'LV 3'][i], x, 300 + k * 52); }); }) }));
  board.position.set(0, 4.6, -10.9); hall.add(board);
  for (const x of [-4.5, 4.5]) { const b = banner({ color: 0x2a2a6a }); b.position.set(x, 5, -10.9); b.scale.setScalar(1.5); hall.add(b); }
  for (const z of [-4, 3]) { const c = chandelier({}); c.position.set(0, H - 1.6, z); hall.add(c); const l = new THREE.PointLight(0xffd8a0, 14, 14, 1.4); l.position.set(0, H - 2.2, z); hall.add(l); }
  for (let row = 0; row < 3; row++) for (const s of [-1, 1]) box(4.2, 0.45, 0.6, M(0x5a3a24), s * 2.8, 0.45, -1 + row * 2.4, hall);
}

// ---------------- LAUNDRO interior (x -300) ----------------
const lau = new THREE.Group(); lau.name = 'LAUNDRO'; lau.position.set(-300, 0, 0); scene.add(lau);
const machines = [];
{ const W = 10, D = 7, H = 3.4; const tile = canvasTex(256, 256, (g, w, h) => { for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) { g.fillStyle = (x + y) % 2 ? '#8a9098' : '#5a6270'; g.fillRect(x * 32, y * 32, 32, 32); } }); tile.wrapS = tile.wrapT = THREE.RepeatWrapping; tile.repeat.set(3, 2);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(W, D), new THREE.MeshStandardMaterial({ map: tile, roughness: 0.92, envMapIntensity: 0.15 })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = false; lau.add(fl);   /* no shadow: the 28 m-high key light + ceiling made the floor flip between lit and shadowed (user saw flicker) */
  const walls = new THREE.Mesh(new THREE.BoxGeometry(W, H, D), [0, 1, 2, 3, 4, 5].map(i => M([0x7a8a90, 0x7a8a90, 0xffffff, 0x9aa0a0, 0x6a7a80, 0x6a7a80][i], { side: THREE.BackSide, roughness: 0.9 })));
  walls.position.y = H / 2; walls.material[2].color.set(0xb8c0c4); walls.material[4].visible = false; walls.material[3].visible = false; /* -y face sat on the floor → z-fighting flicker */ lau.add(walls);
  box(W, 0.9, 0.05, M(0x3a7a8a), 0, 0.45, -D / 2 + 0.03, lau);   // tiled stripe
  for (let i = 0; i < 9; i++) { const m = new THREE.Group(); m.position.set(-4.2 + i * 1.05, 0, -D / 2 + 0.5); lau.add(m); machines.push(m);
    box(0.95, 1.05, 0.8, M(0xc8ccd0, { roughness: 0.4, metalness: 0.2 }), 0, 0.525, 0, m); box(0.95, 0.16, 0.06, M(0x8a9aa8), 0, 0.97, 0.41, m);
    const ring = new THREE.Mesh(new THREE.TorusGeometry(0.3, 0.045, 10, 32), M(0xb8c0c8, { metalness: 0.7, roughness: 0.3 })); ring.position.set(0, 0.52, 0.42); m.add(ring);
    const door = new THREE.Mesh(new THREE.CircleGeometry(0.29, 32), new THREE.MeshStandardMaterial({ color: 0x2a3a4a, roughness: 0.1, metalness: 0.3, emissive: 0x0a1420 })); door.position.set(0, 0.52, 0.43); door.name = 'door'; m.add(door);
    const n = label(String(i + 1), 0.24, 0.16, { color: '#1a2a3a' }); n.position.set(0.3, 0.97, 0.445); m.add(n); }
  box(2.4, 1.0, 0.7, M(0x6a4a32), 3.4, 0.5, 2.2, lau); box(2.6, 0.06, 0.8, M(0xd8d0c0), 3.4, 1.03, 2.2, lau);   // counter
  const tb = box(1.2, 0.06, 0.8, M(0xc8b090), -2.8, 0.72, 1.6, lau); for (const [x, z] of [[-0.5, -0.3], [0.5, -0.3], [-0.5, 0.3], [0.5, 0.3]]) box(0.05, 0.7, 0.05, M(0x6a6a70), -2.8 + x, 0.35, 1.6 + z, lau);
  const draw = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 0.56), new THREE.MeshStandardMaterial({ roughness: 0.9, map: canvasTex(256, 342, (g, w, h) => { g.fillStyle = '#f4f0e6'; g.fillRect(0, 0, w, h);
      g.strokeStyle = '#2a1a3a'; g.lineWidth = 5; g.fillStyle = '#2a1a3a'; g.fillRect(100, 110, 56, 110); g.fillRect(84, 110, 18, 80); g.fillRect(154, 110, 18, 80); g.fillRect(104, 220, 20, 80); g.fillRect(132, 220, 20, 80); g.beginPath(); g.arc(128, 86, 26, 0, 7); g.fill();
      g.strokeStyle = '#9a4aff'; g.lineWidth = 6; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(128 + s * 30, 120); g.quadraticCurveTo(128 + s * 100, 60, 128 + s * 90, 20); g.stroke(); } g.fillStyle = '#9a4aff'; g.fillRect(114, 82, 10, 5); g.fillRect(132, 82, 10, 5);
      g.fillStyle = '#3a2a1a'; g.font = '700 26px Comic Sans MS, DejaVu Sans'; g.textAlign = 'center'; g.fillText('MY BROTHER', w / 2, 330); }) }));
  draw.rotation.x = -Math.PI / 2; draw.rotation.z = 0.2; draw.position.set(-2.8, 0.755, 1.6); draw.name = 'drawing'; lau.add(draw);
  for (const x of [-3.2, 0, 3.2]) { const p = box(1.6, 0.05, 0.3, new THREE.MeshStandardMaterial({ color: 0xffffff, emissive: 0xe8f4ff, emissiveIntensity: 1.0 }), x, H - 0.03, 0, lau); p.castShadow = false;
    const l = new THREE.PointLight(0xd8f0ff, 3.5, 7, 1.4); l.position.set(x, H - 0.4, 0.4); lau.add(l); }
  const neon = label('OPEN 24H', 1.6, 0.4, { color: '#ff7ab8', glow: '#ff2a8a' }); neon.position.set(3.4, 2.4, -D / 2 + 0.04); lau.add(neon);
  for (let i = 0; i < 3; i++) box(0.5, 0.45, 0.5, M(0x4a5a6a), -0.6 + i * 0.55, 0.23, 1.2, lau);   // plastic chairs
}
const gate9 = gate({ radius: 0.27, color: 0x6a2aff, core: 0x1a0030, ring: 0xd8b8ff, light: 6 }); gate9.position.set(-300 + 4.2, 0.52, -3.5 + 0.44); scene.add(gate9);

// ---------------- DUNGEON (x 600): inside the gate ----------------
const W_DUN = await buildWorld(scene, 'void', { at: [600, 0], flat: 30, override: { mirror: false, terrain: { colA: 0x221a2c, colB: 0x2e2438, colDirt: 0x16101c, height: 4 }, mountains: { color: 0x07030e, horizon: 0x3a1a5a, haze: 0.6 }, sky: { top: 0x030108, mid: 0x12061e, horizon: 0x3a1a5a, sun: 0x9a6aff, sunDir: [0, 0.12, -1], sunSize: 0, cloudLit: 0x4a2a7a, cloudShade: 0x05020a, cover: 0.5, stars: 0.3 },
  fog: [0x0e0618, 0.02], fogCards: null, embers: { color: 0xb08aff, size: 6, rise: 0.3 } } });
const dun = new THREE.Group(); dun.name = 'DUNGEON'; W_DUN.group.add(dun);
{ const ft = TEX.stoneWall(0x4a4058, 17, 14, 14); const fl = new THREE.Mesh(new THREE.PlaneGeometry(56, 56), new THREE.MeshStandardMaterial({ map: ft, roughness: 0.95, envMapIntensity: 0.1, polygonOffset: true, polygonOffsetFactor: -2 }));
  fl.rotation.x = -Math.PI / 2; fl.position.set(0, 0.02, -10); fl.receiveShadow = true; dun.add(fl); }   /* real stone-slab dungeon floor (user: floor looked buggy) */
{ const stm = new THREE.MeshStandardMaterial({ map: TEX.stoneWall(0x4a4458, 31, 1, 3), roughness: 0.95 });
  for (let i = 0; i < 10; i++) { const s = i % 2 ? 1 : -1, z = 4 - Math.floor(i / 2) * 7, h = 6 + (i * 37 % 7); const p = new THREE.Mesh(new THREE.CylinderGeometry(0.8, 1.0, h, 10), stm); p.position.set(s * (6 + (i % 3)), h / 2, z); p.rotation.z = s * (i % 3 === 1 ? 0.12 : 0); p.castShadow = true; dun.add(p);
    const cap = new THREE.Mesh(new THREE.BoxGeometry(2.4, 0.5, 2.4), stm); cap.position.set(p.position.x, h, z); dun.add(cap); }
  dun.add(rocks({ count: 40, area: [-20, 20, -40, 10], color: 0x2a2434, top: 0x4a3e5a, keepClear: [[0, 0, 5], [0, -12, 6]], min: 0.3, max: 1.6 }));
}
const cage = shadowCage({ style: 'runes' }); cage.position.set(0, 0, -12); cage.name = 'cage'; dun.add(cage);   /* user pick 2026-12-17: rune orb */
const beastEyes = glowEyes({ size: 6 }); beastEyes.position.set(0, 13, -40); dun.add(beastEyes);
const dunLight = new THREE.DirectionalLight(0xb07aff, 5); dunLight.position.set(600, 6, -20); dunLight.target.position.set(600, 0, 0); scene.add(dunLight); scene.add(dunLight.target);

// ---------------- PREVIEW: 4 map fly-throughs, 5 s each ----------------
const lerp = (a, b, u) => a + (b - a) * u, ease = u => u * u * (3 - 2 * u);
const P = (a, b, u) => v3(lerp(a[0], b[0], u), lerp(a[1], b[1], u), lerp(a[2], b[2], u));
const FLY = [
  { set: 'town', cam: [[0.6, 16, 26], [0.3, 2.4, -20]], look: [[0, 1, -10], [0, 4, -44]], fov: 54 },
  { set: 'hall', cam: [[300 + 4, 3.2, 9.5], [300 - 1.5, 2.0, -3]], look: [[300, 2, -4], [300, 2.4, -9]], fov: 54 },
  { set: 'lau', cam: [[-300 - 1.5, 2.2, 6.5], [-300 + 2.6, 1.2, 0.4]], look: [[-300 - 1, 1, -2], [-300 + 4.2, 0.6, -3.2]], fov: 56 },
  { set: 'dun', cam: [[600 + 2, 1.2, 9], [600 + 0.6, 2.4, -2]], look: [[600, 2, -12], [600, 8, -38]], fov: 54 }];
function showSet(s) { W_TOWN.group.visible = s === 'town'; hall.visible = s === 'hall'; lau.visible = s === 'lau'; gate9.visible = s === 'lau'; W_DUN.group.visible = s === 'dun'; dunLight.visible = s === 'dun';
  scene.fog = s === 'town' ? W_TOWN.fog : s === 'dun' ? W_DUN.fog : null; }
function placeCast(s, t) { [rowan, lia, darius, ...crowd].forEach(a => { a.visible = false; a.rotation.set(0, 0, 0); poseBlock(a, { armLx: 0.05, armRx: 0.05, armLz: -0.06, armRz: 0.06 }); }); mop.visible = false;
  if (s === 'town') { rowan.visible = true; rowan.position.set(-1, 0, -2); rowan.rotation.y = Math.PI; lia.visible = true; lia.position.set(-0.4, 0, -2.3); lia.rotation.y = Math.PI; setBlockFace(rowan, 'default'); setBlockFace(lia, 'smile'); }
  if (s === 'hall') { darius.visible = true; darius.position.set(300 + 1.5, 0.6, -7.8); darius.rotation.y = -0.3; setBlockFace(darius, 'smug');
    crowd.forEach((a, i) => { a.visible = true; a.position.set(300 + (i % 2 ? 2.4 : -2.4) + (i % 3) * 0.6, 0, 0.2 + Math.floor(i / 2) * 1.6); a.rotation.y = Math.PI; });
    rowan.visible = true; rowan.position.set(300 - 3.6, 0, 4); rowan.rotation.y = 0.6; poseBlock(rowan, { armLx: -0.7, armRx: -0.6, armLz: 0.2, armRz: -0.2, headX: 0.2 }); setBlockFace(rowan, 'sad'); mop.visible = true; mop.position.set(300 - 3.2, 0, 4.5); mop.rotation.set(0.25, 0, -0.1); }
  if (s === 'lau') { lia.visible = true; lia.position.set(-300 - 2.8, 0, 2.35); lia.rotation.y = Math.PI; poseBlock(lia, { armLx: -1.1, armRx: -1.2 }); setBlockFace(lia, 'focus');
    rowan.visible = true; rowan.position.set(-300 - 1.3, 0, -1.7); rowan.rotation.y = 0.5; setBlockFace(rowan, 'smile'); }
  if (s === 'dun') { lia.visible = true; lia.position.set(600, 0.62, -12); setBlockFace(lia, 'cry'); rowan.visible = true; rowan.position.set(600 + 0.5, 0, 0); rowan.rotation.y = Math.PI; setBlockFace(rowan, 'scared'); } }
function flyAt(t) { const i = Math.min(FLY.length - 1, Math.floor(t / 5)), F = FLY[i], u = ease((t - i * 5) / 5);
  showSet(F.set); placeCast(F.set, t);
  const C = { cam: P(F.cam[0], F.cam[1], u), look: P(F.look[0], F.look[1], u), fov: F.fov, raw: true };
  camera.position.copy(C.cam); camera.lookAt(C.look); camera.updateMatrixWorld();
  if (F.set === 'town') W_TOWN.update(t, camera); if (F.set === 'dun') { W_DUN.update(t, camera); beastEyes.userData.update(t); cage.userData.update(t); } gate9.userData.update(t);
  lens.set({ t });
  const mood = F.set === 'town' || F.set === 'lau' ? 'night' : F.set === 'dun' ? 'void' : 'bright';
  return T.finish(t, C, { mood, night: F.set === 'town', inside: F.set === 'hall' || F.set === 'lau', camFill: F.set === 'dun' ? 9 : undefined }); };
const BEATS_AT = 20; const BEATS_LEN = await import('./beats.js').then(m => m.setupBeats({ redKnight, shadowAbsorb, THREE, scene, camera, stage, T, lens, rowan, lia, darius, crowd, mop, hall, lau, gate9, dun, cage, beastEyes, W_TOWN, W_DUN, showSet, placeCast, poseBlock, setBlockFace, walkBlock, makeAnimeAvatar, shadowArmor, powerAura, gate, beast, glowEyes }));
const PREVIEW = new URLSearchParams(location.search).has('preview') || !!window.PREVIEW_MODE;
const SC = Object.fromEntries(TL.scenes.map(x => [x.id, x])), VS = k => TL.vo[k].start;
/* FINAL video (2026-12-17): scene id → segment of beats.js. Times come from timeline.json (make_vo.py). */
function storyAt(t) { const id = (TL.scenes.find(x => t >= x.start && t < x.end) ?? TL.scenes.at(-1)).id, u = t - SC[id].start, F = { final: true };
  switch (id) {
    case 1: return window.segAt('hook', u, t, F);
    case 2: return window.segAt('mop', u, t, F);
    case 3: return window.segAt('bond', u, t, F);
    case 4: return u < 2.2 ? window.segAt('clock', u, t, F) : window.segAt(1, u - 2.0, t, { ...F, noSys: true });
    case 5: return window.segAt('jump', u, t, F);
    case 6: return window.segAt('hit', u, t, F);
    case 7: return window.segAt('accept', u, t, F);
    case 8: return window.segAt(3, u, t, F);
    case 9: { const K0 = VS('kneel') - (10.3 + window.FIGHT_SHIFT); return window.segAt(4, Math.max(0, t - K0), t, { ...F, standoff: t < K0 }); }
    default: return window.segAt(5, u, t, F); } }
window.renderAt = function (t) { if (PREVIEW) { if (t < BEATS_AT) { T.begin(t); return flyAt(t); } return window.beatAt(t - BEATS_AT, t); } return storyAt(t); };
window.__THREE = THREE; window.__scene = scene; window.DURATION = PREVIEW ? BEATS_AT + BEATS_LEN : TL.duration; window.READY = true;

// fries2 "Now Milo Can't STOP Dancing" — Part 2 of fries1 (the user's viral "Viernes de papa frita" story), 2026-12-13. humor: strong.
// Locations: Saltwick market square (x 0, from fries1: fry stand + fryer, fountain, Rosa's house + porch, + ice-cream van, wedding arch, NO PAPAS signs, night)
//   · classroom (x 3000, buildRoom classroom) · the dentist (x 5000, furnished room + dental chair) · Grandma's kitchen (x 2000, fridge with the old radio inside).
// Skill pass: background → makeWorld town + horizonRing + houses (big-worlds, mood-skies day/gold + nightSky moon/stars); life → birds, bunting, smoke, leaves,
//   butterflies, motes, fountain spray, flying test papers (living-worlds); interiors → buildRoom classroom/kitchen/living (interiors); people → bodyLife/talkBeats/lookAt,
//   phone/drill/pillow/fry in hands (hand-props grip); comedy → storytime-comedy (deadpan "A plus for effort", held looks), impact flashes, motion-presets stickers,
//   cuts-and-camera whip/zoomBlur/dip, comeback-engine end card.
const TL = await (await fetch('./timeline.json')).json();
const ST = await (await fetch('./story_times.json')).json();
import * as THREE from 'three';
import { v3, mat, makeSky, sunGlowSprite, treeRound, building, contactShadow, canvasTex, ground } from '../../shared/world_kit.js';
import { horizonRing, nightSky } from '../../shared/sky_kit.js';
import { makeWorld } from '../../shared/city_kit.js';
import { rbox, timberHouse, marketStall, signboard, crate, bench, lantern, cumulus, TEX } from '../../shared/prop_kit.js';
import { buildRoom, plant } from '../../shared/room_kit.js';
import { room } from '../../shared/interior_kit.js';
import { smoke, bunting, motes, birds, leaves, butterflies, updateAll } from '../../shared/life_kit.js';
import { bird } from '../../shared/creature_kit.js';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { rimShade } from '../../shared/light_kit.js';
import { lookAt, shiver } from '../../shared/acting_kit.js';
import { E, clamp, lerp } from '../../shared/motion_kit.js';
import { cuts } from '../../shared/cut_kit.js';
import { bodyLife, talkBeats } from '../../shared/body_kit.js';
import { addLens } from '../../shared/lens_kit.js';
import { endCard } from '../../shared/comeback_kit.js';
import { flashes, useCanvas } from '../../shared/impact_fx.js';
import { grip } from '../../shared/hand_kit.js';
import { setupStage, storyTools, roleHL } from '../../shared/story_kit.js';
const VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur;
const stage = await setupStage(TL, { far: 4000, mood: 'bright' }); const { scene, camera } = stage; useCanvas(stage.renderer.domElement);
const SK = { day: makeSky(0x5a9ef0, 0xe8f2fa, 3000), gold: makeSky(0x6a9ae0, 0xffd8a8, 3000) }; Object.values(SK).forEach(k => scene.add(k));
const sunG = sunGlowSprite(0xfff0c8, 50); sunG.position.set(300, 260, -900); scene.add(sunG);
scene.fog = new THREE.Fog(0xdde8f2, 80, 420);
const txt = (w, h, draw) => canvasTex(w, h, draw);
const hash = i => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const box = (w, h, d, m, x, y, z, p) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); b.castShadow = b.receiveShadow = true; if (p) p.add(b); return b; };

// ================= SALTWICK MARKET SQUARE (x 0) =================
const town = makeWorld({ center: v3(0, 0, -8), radius: 170, style: 'town', seed: 31, clear: [{ x: 0, z: -8, r: 30 }] }); scene.add(town.group);
scene.add(horizonRing({ center: v3(0, 0, -8), radius: 330, kind: 'hills', color: 0x5a8a5a, fogColor: 0xdde8f2, seed: 3 }));
for (let i = 0; i < 7; i++) { const c = cumulus(10 + i, 14 + hash(i) * 10); c.position.set(-220 + i * 75, 90 + hash(i + 2) * 30, -320 - hash(i + 5) * 80); scene.add(c); }
const cobT = txt(512, 512, (g, W, H) => { g.fillStyle = '#b8a890'; g.fillRect(0, 0, W, H); for (let y = 0; y < H; y += 32) for (let x = (y / 32 % 2) * 20; x < W; x += 40) { const k = hash(x * 7 + y); g.fillStyle = `rgb(${150 + k * 50},${140 + k * 44},${120 + k * 40})`; g.beginPath(); g.roundRect(x + 2, y + 2, 36, 28, 8); g.fill(); g.strokeStyle = 'rgba(60,50,40,.35)'; g.lineWidth = 2; g.stroke(); } });
cobT.wrapS = cobT.wrapT = THREE.RepeatWrapping; cobT.repeat.set(9, 7);
const plaza = new THREE.Mesh(new THREE.PlaneGeometry(46, 36), new THREE.MeshStandardMaterial({ map: cobT, roughness: 0.9 })); plaza.rotation.x = -Math.PI / 2; plaza.position.set(0, 0.015, -8); plaza.receiveShadow = true; scene.add(plaza);
// Grandma Rosa's house (front at z -14.5) + porch steps
const rosaHouse = timberHouse({ w: 6, d: 5, floors: 2, wall: 0xf4e2c8, roof: 0xa84a32, seed: 7, shutters: 0x3a7a5a }); rosaHouse.position.set(-9, 0, -17); scene.add(rosaHouse);
const stoneM = new THREE.MeshStandardMaterial({ map: TEX.stoneWall(0xb8ae96, 3, 2, 1), roughness: 0.95 });
for (let i = 0; i < 3; i++) box(2.6, 0.22, 0.45, stoneM, -9, 0.11 + i * 0.22, -13.2 - i * 0.42);   // top step top at y 0.66, z -14.04
const pots = [-10.6, -7.4].map(x => { const p = new THREE.Group(); const pot = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.2, 0.45, 12), mat(0xb8603a)); pot.position.y = 0.22; p.add(pot); for (let k = 0; k < 6; k++) { const f = new THREE.Mesh(new THREE.SphereGeometry(0.12, 8, 6), mat([0xff6a8a, 0xffd23a, 0xffffff][k % 3])); f.position.set(Math.cos(k) * 0.16, 0.55 + hash(k + x) * 0.15, Math.sin(k) * 0.16); p.add(f); } p.position.set(x, 0, -13.6); scene.add(p); return p; });
const porchLamp = lantern({ wall: true, glow: 1.2 }); porchLamp.position.set(-10.4, 2.2, -14.4); scene.add(porchLamp);
// other houses around the square
const houses = [[9, -18, 0, 0xf0d8a8, 0x3a5a7a], [16.5, -11, -Math.PI / 2, 0xe8c0c8, 0x6a4a6a], [-16.5, -10, Math.PI / 2, 0xc8e0d0, 0x4a6a4a], [17, -1, -Math.PI / 2, 0xd8e0f0, 0x8a4a3a]].map(([x, z, r, w, rf], i) => { const h = timberHouse({ w: 6, d: 5, floors: 2 + (i % 2), wall: w, roof: rf, seed: 20 + i }); h.position.set(x, 0, z); h.rotation.y = r; scene.add(h); return h; });
const shop = building({ w: 6, h: 5, d: 5, wallColor: 0xe8a878, roofColor: 0x5a3a2a, wall: 'brick', windowRows: 2, windowCols: 2, lit: 0.3, chimney: true, seed: 51 }); shop.position.set(1, 0, -21); scene.add(shop);
const bakerSign = signboard('BAKERY', '#f2d08a', 1.6); bakerSign.position.set(1, 3.2, -18.3); scene.add(bakerSign);
for (const [x, z, s] of [[-20, -18, 1], [21, -18, 2], [-21, 3, 3], [22, 6, 4]]) { const tr = treeRound(s, 1.3); tr.position.set(x, 0, z); scene.add(tr); }
// the fry stand (heart of the town) + fountain
const fryStand = new THREE.Group(); fryStand.position.set(6.2, 0, -10.5); fryStand.rotation.y = -0.35; scene.add(fryStand);
fryStand.add(marketStall({ w: 2.8, d: 1.4, stripe: ['#e83a2a', '#ffd23a'], seed: 4, goods: 'bread' }));
const frySign = new THREE.Mesh(new THREE.PlaneGeometry(2.8, 0.8), new THREE.MeshBasicMaterial({ map: txt(560, 160, (g, W, H) => { g.fillStyle = '#c8201a'; g.beginPath(); g.roundRect(0, 0, W, H, 30); g.fill(); g.strokeStyle = '#ffd23a'; g.lineWidth = 10; g.stroke(); g.fillStyle = '#ffd23a'; g.font = 'bold 92px Arial'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('FRY FRIDAY', W / 2, H / 2 + 4); }) })); frySign.position.set(0, 3.05, 0.72); fryStand.add(frySign);
const fryM = new THREE.MeshStandardMaterial({ color: 0xf2c040, roughness: 0.55, emissive: 0x3a2400, emissiveIntensity: 0.3 });
function fryCone(n = 9, s = 1) { const g = new THREE.Group(); const cone = new THREE.Mesh(new THREE.ConeGeometry(0.16 * s, 0.38 * s, 14, 1, true), new THREE.MeshStandardMaterial({ color: 0xd8201a, side: THREE.DoubleSide, roughness: 0.6 })); cone.rotation.x = Math.PI; cone.position.y = 0.19 * s; g.add(cone);
  for (let i = 0; i < n; i++) { const f = new THREE.Mesh(new THREE.BoxGeometry(0.035 * s, 0.3 * s, 0.035 * s), fryM); f.position.set((hash(i) - 0.5) * 0.18 * s, 0.4 * s, (hash(i + 4) - 0.5) * 0.18 * s); f.rotation.set((hash(i + 9) - 0.5) * 0.5, 0, (hash(i + 2) - 0.5) * 0.5); g.add(f); } return g; }
const bigCone = fryCone(14, 3.2); bigCone.position.set(0, 3.45, 0.1); fryStand.add(bigCone);
for (let i = 0; i < 5; i++) { const c = fryCone(7, 0.9); c.position.set(-1.0 + i * 0.5, 1.0, 0.35); fryStand.add(c); }
const fryer = new THREE.Group(); box(0.9, 0.35, 0.6, mat(0xb8bcc4, { metalness: 0.7, roughness: 0.3 }), 0, 0.18, 0, fryer); const oil = new THREE.Mesh(new THREE.PlaneGeometry(0.8, 0.5), mat(0xe8a020, { emissive: 0x6a3a00, emissiveIntensity: 0.6, roughness: 0.15 })); oil.rotation.x = -Math.PI / 2; oil.position.y = 0.36; fryer.add(oil); fryer.position.set(0.7, 1.0, -0.15); fryStand.add(fryer);
const fountain = new THREE.Group(); fountain.position.set(-1.5, 0, -15); scene.add(fountain);
{ const basin = new THREE.Mesh(new THREE.CylinderGeometry(1.9, 2.0, 0.6, 28, 1, true), stoneM); basin.position.y = 0.3; fountain.add(basin); const rim = new THREE.Mesh(new THREE.TorusGeometry(1.95, 0.12, 8, 32), stoneM); rim.rotation.x = Math.PI / 2; rim.position.y = 0.6; fountain.add(rim);
  const wat = new THREE.Mesh(new THREE.CircleGeometry(1.88, 28), new THREE.MeshStandardMaterial({ color: 0x4aa8d8, roughness: 0.1, metalness: 0.2, transparent: true, opacity: 0.85 })); wat.rotation.x = -Math.PI / 2; wat.position.y = 0.45; fountain.add(wat);
  const col = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.3, 1.6, 12), stoneM); col.position.y = 0.8; fountain.add(col); const bowl = new THREE.Mesh(new THREE.CylinderGeometry(0.8, 0.3, 0.3, 18), stoneM); bowl.position.y = 1.7; fountain.add(bowl); }
const spray = (() => { const N = 160, geo = new THREE.BufferGeometry(), pos = new Float32Array(N * 3); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); const p = new THREE.Points(geo, new THREE.PointsMaterial({ color: 0xd8f0ff, size: 0.06, transparent: true, opacity: 0.8 })); p.frustumCulled = false;
  p.userData.update = t => { for (let i = 0; i < N; i++) { const u = ((t * 0.9 + hash(i)) % 1), a = hash(i * 3) * 6.28, r = u * 0.95; pos[i * 3] = fountain.position.x + Math.cos(a) * r; pos[i * 3 + 1] = 2.0 + u * 1.2 - u * u * 2.6; pos[i * 3 + 2] = fountain.position.z + Math.sin(a) * r; } geo.attributes.position.needsUpdate = true; }; scene.add(p); return p; })();
const benches = [[-5, -2, Math.PI / 2], [12, -4, -Math.PI / 2]].map(([x, z, r]) => { const b = bench(1.8); b.position.set(x, 0, z); b.rotation.y = r; b.scale.setScalar(1.3); scene.add(b); return b; });
const lamps = [[-4.5, -12.5], [4, -14.5], [-12, -4], [12.5, -7]].map(([x, z]) => { const l = lantern({ h: 3.2, glow: 0.4 }); l.position.set(x, 0, z); scene.add(l); return l; });
const flags = [bunting(v3(-12, 4.6, -12), v3(12, 4.6, -12), { count: 26, sag: 0.9 }), bunting(v3(-12, 4.3, -5), v3(12, 4.3, -5), { count: 26, sag: 1.0 }), bunting(v3(-7, 4.8, -16), v3(-7, 4.4, -2), { count: 16, sag: 0.6 })]; flags.forEach(b => scene.add(b));

// Mayor's little stage (scene 6)
const podium = crate(1.4, 6); scene.add(podium);
const mic = new THREE.Group(); { const st = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 1.6, 8), mat(0x2a2a30, { metalness: 0.7 })); st.position.y = 0.8; mic.add(st); const hd = new THREE.Mesh(new THREE.SphereGeometry(0.1, 12, 10), mat(0x3a3a40, { metalness: 0.6, roughness: 0.4 })); hd.position.y = 1.65; mic.add(hd); } scene.add(mic);
const confetti = motes(600, { x0: -8, x1: 8, y0: 0.3, y1: 7, z0: -12, z1: 2 }, 0xffffff, 0.1, 7);
confetti.material = new THREE.PointsMaterial({ size: 0.12, vertexColors: true }); { const n = confetti.geometry.attributes.position.count, cols = new Float32Array(n * 3); const pal = [[1, 0.3, 0.4], [1, 0.85, 0.2], [0.3, 0.8, 1], [0.5, 1, 0.5]]; for (let i = 0; i < n; i++) cols.set(pal[i % 4], i * 3); confetti.geometry.setAttribute('color', new THREE.BufferAttribute(cols, 3)); }
scene.add(confetti);
const squareLife = [birds(9, v3(0, 22, -40), 18, 3), ...flags, smoke(v3(1 + 1.5, 6.5, -21), { height: 4 }), smoke(v3(-9.8, 8.4, -17.6), { height: 4 }), leaves(30, { x0: -12, x1: 12, y0: 0.5, y1: 6, z0: -14, z1: 4 }), butterflies(3, v3(-9, 1.2, -13), 1.5), spray, motes(140, { x0: -10, x1: 10, y0: 0.5, y1: 6, z0: -14, z1: 4 }, 0xfff4d0, 0.04, 5)];
squareLife.forEach(o => { if (!o.parent) scene.add(o); });

// ================= GRANDMA'S KITCHEN (x 2000) =================
const KX = 2000; const kitchen = buildRoom('kitchen', { w: 12, d: 10, seed: 5 }); kitchen.group.position.set(KX, 0, 0); scene.add(kitchen.group);
function bigFridge() { const g = new THREE.Group(), white = mat(0xeef3f6, { roughness: 0.3, metalness: 0.15 }), inner = mat(0xf8fbff, { roughness: 0.5 }); const W = 1.4, H = 2.6, D = 1.0;
  box(W, H, 0.06, white, 0, H / 2, -D / 2, g); for (const s of [-1, 1]) box(0.06, H, D, white, s * W / 2, H / 2, 0, g); box(W, 0.08, D, white, 0, H, 0, g); box(W, 0.12, D, white, 0, 0.06, 0, g);
  for (const y of [0.9, 1.6]) box(W - 0.14, 0.03, D - 0.1, mat(0xd8eef8, { transparent: true, opacity: 0.6 }), 0, y, 0, g);
  for (let i = 0; i < 4; i++) { const j = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 0.22, 12), mat([0xd83a2a, 0x6ab84a, 0xf0d040, 0xffffff][i], { roughness: 0.3 })); j.position.set(-0.45 + i * 0.3, 1.74, -0.2); g.add(j); }
  const light = new THREE.PointLight(0xd8f0ff, 0, 4, 1.5); light.position.set(0, H - 0.3, 0.1); g.add(light);
  const door = new THREE.Group(); door.position.set(-W / 2, 0, D / 2); g.add(door); box(W, H, 0.12, white, W / 2, H / 2, 0.06, door); box(0.06, 0.8, 0.08, mat(0xaaaaaa, { metalness: 0.8 }), W - 0.15, 1.5, 0.16, door);
  for (let i = 0; i < 4; i++) { const p = new THREE.Mesh(new THREE.PlaneGeometry(0.22, 0.28), mat([0xffd040, 0x6ac0ff, 0xff8aa0, 0x8aff9a][i])); p.position.set(0.3 + (i % 2) * 0.35, 1.3 + Math.floor(i / 2) * 0.4, 0.125); p.rotation.z = (hash(i) - 0.5) * 0.3; door.add(p); }
  const ph = new THREE.Mesh(new THREE.PlaneGeometry(0.3, 0.34), new THREE.MeshBasicMaterial({ map: txt(120, 136, (c, w, h) => { c.fillStyle = '#fff'; c.fillRect(0, 0, w, h); c.fillStyle = '#f2d0b0'; c.fillRect(10, 10, 100, 96); c.fillStyle = '#222'; c.font = 'bold 18px Arial'; c.textAlign = 'center'; c.fillText('MILO ♥', 60, 126); c.fillRect(42, 46, 8, 8); c.fillRect(70, 46, 8, 8); c.fillRect(46, 76, 30, 5); }) })); ph.position.set(1.05, 1.15, 0.125); door.add(ph);
  g.userData = { door, light }; return g; }
const fridgeK = bigFridge(); fridgeK.position.set(KX - 4.5, 0, -4.2); kitchen.group.parent.add(fridgeK);
const frost = (() => { const N = 260, geo = new THREE.BufferGeometry(), pos = new Float32Array(N * 3); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); const p = new THREE.Points(geo, new THREE.PointsMaterial({ color: 0xe8f6ff, size: 0.09, transparent: true, opacity: 0.5, depthWrite: false })); p.frustumCulled = false;
  p.userData.update = (t, t0) => { const d = Math.max(0, t - t0); for (let i = 0; i < N; i++) { const u = ((d * 0.5 + hash(i)) % 1), a = hash(i * 5); pos[i * 3] = KX - 4.5 + (hash(i * 3) - 0.5) * 1.2 + (a - 0.5) * u * 2.5; pos[i * 3 + 1] = Math.max(0.05, 2.2 * (1 - hash(i * 7)) - u * 2.0); pos[i * 3 + 2] = -3.6 + u * 3.2 * Math.min(1, d * 1.5); } geo.attributes.position.needsUpdate = true; }; scene.add(p); return p; })();
const kitchenLife = [motes(90, { x0: KX - 5, x1: KX + 5, y0: 0.4, y1: 4, z0: -4, z1: 4 }, 0xfff0d0, 0.04, 8), birds(5, v3(KX - 30, 14, -12), 6, 8)];
kitchenLife.forEach(o => scene.add(o));

// ================= SALTWICK EXTRAS: ice-cream van, wedding arch, NO PAPAS signs, night sky =================
const van = new THREE.Group(); { const wh = mat(0xfafafa, { roughness: 0.4 }), pink = mat(0xff8ab8, { roughness: 0.5 }), dark = mat(0x1a1a22, { roughness: 0.6 });
  box(3.4, 1.9, 1.7, wh, 0, 1.35, 0, van); box(3.42, 0.3, 1.72, pink, 0, 0.75, 0, van); box(1.2, 1.4, 1.6, wh, 2.25, 1.1, 0, van); box(0.05, 0.6, 1.3, mat(0x6ab8e8, { roughness: 0.1, metalness: 0.3 }), 2.86, 1.5, 0, van);
  box(1.6, 0.8, 0.05, dark, -0.3, 1.65, 0.86, van); box(1.8, 0.08, 0.3, pink, -0.3, 1.22, 0.98, van);
  for (const [x, z] of [[-1.1, 0.8], [-1.1, -0.8], [2.1, 0.8], [2.1, -0.8]]) { const w = new THREE.Mesh(new THREE.CylinderGeometry(0.38, 0.38, 0.22, 18), dark); w.rotation.x = Math.PI / 2; w.position.set(x, 0.38, z); w.castShadow = true; van.add(w); }
  const cone = new THREE.Mesh(new THREE.ConeGeometry(0.32, 0.9, 16), mat(0xd8a050, { roughness: 0.8 })); cone.rotation.x = Math.PI; cone.position.set(-0.4, 2.75, 0); van.add(cone);
  const scoop = new THREE.Mesh(new THREE.SphereGeometry(0.42, 16, 12), mat(0xff9ac8, { roughness: 0.5 })); scoop.position.set(-0.4, 3.3, 0); van.add(scoop);
  const vs2 = new THREE.Mesh(new THREE.PlaneGeometry(2.6, 0.42), new THREE.MeshBasicMaterial({ map: txt(520, 84, (g, W, H) => { g.fillStyle = '#ff6aa8'; g.fillRect(0, 0, W, H); g.fillStyle = '#fff'; g.font = 'bold 60px Arial'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('🍦 ICE CREAM 🍦', W / 2, H / 2 + 3); }) }));
  vs2.position.set(-0.2, 2.15, 0.86); van.add(vs2); }
van.position.set(-7.0, 0, -4.2); scene.add(van);
const arch = new THREE.Group(); { const wh = mat(0xf8f4ee, { roughness: 0.6 }); for (const s of [-1, 1]) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 2.9, 10), wh); p.position.set(s * 1.5, 1.45, 0); p.castShadow = true; arch.add(p); }
  const top = new THREE.Mesh(new THREE.TorusGeometry(1.5, 0.09, 8, 28, Math.PI), wh); top.position.y = 2.9; arch.add(top);
  for (let i = 0; i < 46; i++) { const u = i / 45, a = u * Math.PI; let x, y; if (i < 10) { x = -1.5; y = 0.4 + i * 0.25; } else if (i < 20) { x = 1.5; y = 0.4 + (i - 10) * 0.25; } else { x = Math.cos((i - 20) / 25 * Math.PI) * 1.5; y = 2.9 + Math.sin((i - 20) / 25 * Math.PI) * 1.5; }
    const f = new THREE.Mesh(new THREE.SphereGeometry(0.12 + hash(i) * 0.06, 8, 6), mat([0xff8ab8, 0xffffff, 0xffd86a, 0xff5a8a][i % 4], { roughness: 0.6 })); f.position.set(x + (hash(i + 3) - 0.5) * 0.15, y, (hash(i + 5) - 0.5) * 0.15); arch.add(f); } }
arch.position.set(1.5, 0, -10.9); scene.add(arch);
const pillow = new THREE.Group(); box(0.55, 0.12, 0.42, mat(0xfaf6ff, { roughness: 0.3 }), 0, 0, 0, pillow); scene.add(pillow);
const rings = new THREE.Group(); for (const s of [-1, 1]) { const r = new THREE.Mesh(new THREE.TorusGeometry(0.07, 0.022, 8, 20), mat(0xffd23a, { metalness: 0.9, roughness: 0.2, emissive: 0x6a4a00, emissiveIntensity: 0.3 })); r.position.set(s * 0.07, 0.07, 0); r.rotation.y = s * 0.4; rings.add(r); } scene.add(rings);
const signs = [[3.6, -3.4, -0.35], [-4.2, -2.6, 0.35], [8.6, -6.4, -0.7]].map(([x, z, r]) => { const g = new THREE.Group(); const post = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 2.0, 8), mat(0x6a4224)); post.position.y = 1.0; g.add(post);
  const b = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 1.0), new THREE.MeshStandardMaterial({ side: THREE.DoubleSide, roughness: 0.7, map: txt(320, 200, (c, W, H) => { c.fillStyle = '#fff'; c.fillRect(0, 0, W, H); c.strokeStyle = '#d81a1a'; c.lineWidth = 16; c.strokeRect(8, 8, W - 16, H - 16); c.fillStyle = '#d81a1a'; c.font = 'bold 50px Arial'; c.textAlign = 'center'; c.fillText('NO PAPAS', W / 2, 82); c.fillText('ZONE 🚫🍟', W / 2, 150); }) }));
  b.position.y = 2.1; g.add(b); g.position.set(x, 0, z); g.rotation.y = r; g.userData.home = v3(x, 0, z); scene.add(g); return g; });
const SKN = makeSky(0x0a1430, 0x2a3a6a, 3000); scene.add(SKN); const ns = nightSky({ seed: 5, moonAz: 0.3, moonEl: 0.35 }); scene.add(ns);

// ================= CLASSROOM (x 3000) =================
const CLX = 3000; const classR = buildRoom('classroom', { w: 12, d: 10, seed: 12, wall: 0xffe6a8 }); classR.group.position.set(CLX, 0, 0); scene.add(classR.group);
{ const L = new THREE.PointLight(0xfff2dc, 3.0, 16, 1.4); L.position.set(CLX, 4.4, -1.5); scene.add(L); const L2 = new THREE.PointLight(0xdcecff, 1.6, 12, 1.4); L2.position.set(CLX + 3, 3.6, -4); scene.add(L2);
  [[-4.2, 0x5ac8ff, 'ABC'], [4.4, 0xff8ab8, '1 2 3']].forEach(([x, c, w]) => { const p = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 1.1), new THREE.MeshBasicMaterial({ map: txt(320, 220, (g, W, H) => { g.fillStyle = '#' + c.toString(16).padStart(6, '0'); g.fillRect(0, 0, W, H); g.fillStyle = '#fff'; g.font = 'bold 80px Arial'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(w, W / 2, H / 2); }) })); p.position.set(CLX + x, 3.0, -4.92); scene.add(p); }); }
const boardTxt = new THREE.Mesh(new THREE.PlaneGeometry(4.2, 1.6), new THREE.MeshBasicMaterial({ transparent: true, map: txt(840, 320, (g, W, H) => { g.clearRect(0, 0, W, H); g.fillStyle = '#f4f4ec'; g.font = 'bold 92px Arial'; g.textAlign = 'center'; g.fillText('MATH TEST', W / 2, 120); g.font = '62px Arial'; g.fillText('12 × 7 = ?    NO TALKING!', W / 2, 240); }) }));
boardTxt.position.set(CLX, 2.5, -4.88); scene.add(boardTxt);
const SEATS = [[-2.8, 0.3], [0, 0.3], [2.8, 0.3], [-2.8, 2.9], [0, 2.9], [2.8, 2.9]];   /* chairs (students face -z, the board); Milo = seat 1 */
const lineTex = txt(64, 84, (g, W, H) => { g.fillStyle = '#fafaf4'; g.fillRect(0, 0, W, H); g.fillStyle = '#8aa0c8'; for (let y = 14; y < H; y += 9) g.fillRect(6, y, W - 12, 1.5); g.fillStyle = '#d83a3a'; g.fillRect(14, 0, 1.5, H); });
const deskPapers = SEATS.map(([x, z]) => { const p = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 0.55), new THREE.MeshStandardMaterial({ map: lineTex, roughness: 0.9 })); p.rotation.x = -Math.PI / 2; p.position.set(CLX + x, 1.275, z - 0.85); scene.add(p); return p; });
const papers = Array.from({ length: 22 }, () => { const p = new THREE.Mesh(new THREE.PlaneGeometry(0.34, 0.44), new THREE.MeshStandardMaterial({ map: lineTex, side: THREE.DoubleSide, roughness: 0.9 })); p.castShadow = true; scene.add(p); return p; });
const flyPapers = (t, t0, cx, cz) => { const d = t - t0; papers.forEach((p, i) => { p.visible = d > 0; if (!p.visible) return; const a = hash(i) * 6.28, sp = 0.6 + hash(i + 3) * 1.4;
  p.position.set(cx + Math.cos(a) * sp * Math.min(d, 2.5) * 1.3, Math.max(0.05, 1.4 + Math.min(d, 1.0) * (1.2 + 2.2 * hash(i + 5)) + Math.sin(d * 3 + i) * 0.15 - Math.max(0, d - 1.0) * 0.7), cz + Math.sin(a) * sp * Math.min(d, 2.5) * 0.9);
  p.rotation.set(d * (2 + hash(i + 7) * 4), d * 3 * hash(i + 1), d * 2); }); };
const classLife = [motes(80, { x0: CLX - 5, x1: CLX + 5, y0: 0.5, y1: 4, z0: -4, z1: 4 }, 0xfff4d8, 0.035, 13), birds(4, v3(CLX - 30, 12, -8), 6, 14)]; classLife.forEach(o => scene.add(o));

// ================= DENTIST (x 5000) =================
const DX = 5000; const dRoom = room({ w: 10, d: 8, h: 4.6, wall: 0xd8f2ea, stripe: 0x3ab8c8, floor: 'tile', windows: 2 }); dRoom.position.set(DX, 0, 0); scene.add(dRoom);
{ const L = new THREE.PointLight(0xfff4e8, 2.0, 14, 1.5); L.position.set(DX, 3.9, 0.5); scene.add(L); const L2 = new THREE.PointLight(0xe8fff8, 0.9, 10, 1.5); L2.position.set(DX - 3, 3.5, 2); scene.add(L2);
  const cab = new THREE.Group(); box(3.2, 1.1, 0.7, mat(0xf4f8fa, { roughness: 0.4 }), 0, 0.55, 0, cab); box(3.3, 0.06, 0.75, mat(0x7ab8c8, { roughness: 0.3 }), 0, 1.13, 0, cab); for (let i = 0; i < 4; i++) box(0.7, 0.9, 0.02, mat(0xe8eef2), -1.2 + i * 0.8, 0.55, 0.36, cab);
  const sink = new THREE.Mesh(new THREE.CylinderGeometry(0.25, 0.2, 0.1, 16), mat(0xffffff, { roughness: 0.2 })); sink.position.set(0.8, 1.18, 0); cab.add(sink); for (let i = 0; i < 3; i++) { const j = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 0.26, 12), mat([0x6ac0ff, 0xff8aa0, 0xffd040][i], { roughness: 0.3 })); j.position.set(-1.0 + i * 0.3, 1.3, -0.1); cab.add(j); }
  cab.position.set(DX - 2.6, 0, -3.6); scene.add(cab); const pl = plant({ seed: 4 }); pl.scale.setScalar(1.6); pl.position.set(DX + 4.2, 0, -3.3); scene.add(pl); }
const dChair = new THREE.Group(); { const blue = mat(0x3aa8c8, { roughness: 0.4 }), steel = mat(0xc8ccd4, { metalness: 0.7, roughness: 0.3 });
  const base = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.5, 0.55, 16), steel); base.position.y = 0.27; dChair.add(base);
  box(0.95, 0.2, 1.3, blue, 0, 0.72, 0.1, dChair); const back = new THREE.Group(); back.position.set(0, 0.8, -0.5); back.rotation.x = -0.4; dChair.add(back); box(0.9, 1.3, 0.2, blue, 0, 0.65, 0, back); box(0.5, 0.3, 0.22, blue, 0, 1.45, 0.02, back);
  box(0.85, 0.16, 0.8, blue, 0, 0.5, 1.05, dChair); const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 2.6, 8), steel); pole.position.set(-0.85, 1.3, -0.6); dChair.add(pole);
  box(0.08, 0.08, 1.1, steel, -0.85, 2.6, -0.1, dChair); const lamp = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.16, 0.14, 16), mat(0xffffff, { emissive: 0xfff6d0, emissiveIntensity: 1.2 })); lamp.position.set(-0.85, 2.5, 0.42); lamp.rotation.x = 0.5; dChair.add(lamp);
  const tray = new THREE.Group(); box(0.6, 0.04, 0.4, steel, 0, 0, 0, tray); for (let i = 0; i < 4; i++) box(0.02, 0.02, 0.3, steel, -0.2 + i * 0.13, 0.03, 0, tray); tray.position.set(1.0, 1.2, 0.3); dChair.add(tray);
  const tp = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 1.2, 8), steel); tp.position.set(1.0, 0.6, 0.3); dChair.add(tp); }
dChair.position.set(DX, 0, -1.4); scene.add(dChair);
const smile = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 1.1), new THREE.MeshBasicMaterial({ map: txt(320, 220, (g, W, H) => { g.fillStyle = '#ffffff'; g.fillRect(0, 0, W, H); g.fillStyle = '#3ab8c8'; g.fillRect(0, 0, W, 50); g.fillStyle = '#fff'; g.font = 'bold 38px Arial'; g.textAlign = 'center'; g.fillText('DR. MOLAR', W / 2, 38); g.font = '96px Arial'; g.fillText('🦷', W / 2, 160); g.fillStyle = '#2a6a7a'; g.font = 'bold 34px Arial'; g.fillText('SMILE!', W / 2, 205); }) }));
smile.position.set(DX + 2.0, 2.4, -3.93); scene.add(smile);
const drill = new THREE.Group(); { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.03, 0.32, 10), mat(0xe8ecf0, { metalness: 0.6, roughness: 0.3 })); b.position.y = 0.12; drill.add(b); const tip = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.006, 0.1, 6), mat(0x8a8a8a, { metalness: 0.9 })); tip.position.y = 0.32; drill.add(tip); } scene.add(drill);
const dentLife = [motes(60, { x0: DX - 4, x1: DX + 4, y0: 0.5, y1: 3.8, z0: -3, z1: 3 }, 0xe8fff8, 0.03, 15), birds(4, v3(DX - 30, 12, -8), 6, 16)]; dentLife.forEach(o => scene.add(o));

// ================= THE RADIO in Grandma's fridge (on the lower shelf) =================
const radio = new THREE.Group(); { box(0.62, 0.36, 0.26, mat(0x9a5a2a, { roughness: 0.45 }), 0, 0.18, 0, radio);
  const gr = new THREE.Mesh(new THREE.PlaneGeometry(0.3, 0.26), new THREE.MeshStandardMaterial({ map: txt(96, 84, (g, W, H) => { g.fillStyle = '#e8d8b0'; g.fillRect(0, 0, W, H); g.fillStyle = '#6a4a2a'; for (let y = 6; y < H; y += 10) for (let x = 6; x < W; x += 10) { g.beginPath(); g.arc(x, y, 2.4, 0, 6.3); g.fill(); } }) })); gr.position.set(-0.12, 0.18, 0.131); radio.add(gr);
  const dial = new THREE.Mesh(new THREE.CircleGeometry(0.07, 18), mat(0xf2e6c0)); dial.position.set(0.19, 0.2, 0.131); radio.add(dial);
  const btn = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 0.04, 12), mat(0xe83a2a)); btn.position.set(0.2, 0.38, 0.02); radio.add(btn); radio.userData.btn = btn;
  const ant = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.55, 6), mat(0xc8c8c8, { metalness: 0.9 })); ant.position.set(-0.22, 0.6, -0.05); ant.rotation.z = 0.5; radio.add(ant);
  const note = new THREE.Mesh(new THREE.PlaneGeometry(0.4, 0.2), new THREE.MeshBasicMaterial({ map: txt(200, 100, (g, W, H) => { g.fillStyle = '#fff59a'; g.fillRect(0, 0, W, H); g.fillStyle = '#d8203a'; g.font = 'bold 26px Arial'; g.textAlign = 'center'; g.fillText('MILO', W / 2, 36); g.fillText('DANCE MIX ♥', W / 2, 74); }) })); note.position.set(0.05, 0.42, 0.06); note.rotation.x = -0.25; radio.add(note); }
radio.position.set(KX - 4.5, 0.93, -4.25); scene.add(radio);

// ================= CAST =================
const mk = (name, o) => { const a = makeBlockAvatar({ shoes: 0xf4f4f4, elbows: true, ...o }); a.name = name; a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x * 0.5)); scene.add(a); rimShade(a); return a; };
const milo = mk('Milo', { seed: 501, scale: 0.3, skin: 0xf2d0b0, shirt: 'jacket', color: 0x2a9a6a, sleeve: 0x2a9a6a, pants: 0x2a3a5a, hair: { style: 'swoop', color: 0x6a3a1a }, face: {} });
const rosa = mk('Grandma Rosa', { seed: 502, scale: 0.34, skin: 0xf0d0b8, shirt: 'coat', color: 0xd8705a, sleeve: 0xd8705a, pants: 0x5a4a6a, hair: { style: 'bun', color: 0xeeeeee }, glasses: 'round', face: { lashes: true } });
const bea = mk('Mayor Bea', { seed: 503, scale: 0.4, skin: 0x8a5a3a, shirt: 'suit', color: 0xe84a8a, sleeve: 0xe84a8a, pants: 0x2a2a3a, stripe: 0xffd23a, hair: { style: 'bob', color: 0x1a1a1a }, face: { lashes: true } });
const LOOKS = [['tee', 0x3a6ad8, 'curly', 0x2a1a10], ['tee', 0xd83a3a, 'ponytail', 0x8a4a1a], ['jacket', 0xffd23a, 'slick', 0x1a1a1a], ['coat', 0x8a5ad8, 'bob', 0xd8b060], ['tee', 0x3ab07a, 'pixie', 0x2a1a10], ['tunic', 0xff8a3a, 'bun', 0x4a2a1a],
  ['tee', 0xff6ab0, 'swoop', 0xd8b060], ['puffer', 0x3ac8d8, 'curly', 0x1a1a1a], ['tee', 0xf4f4f4, 'slick', 0x6a3a1a], ['jacket', 0x6a4a2a, 'ponytail', 0x1a1a1a], ['tee', 0xb8e04a, 'bob', 0x8a4a1a], ['coat', 0x2a4a8a, 'pixie', 0xeeeeee]];
const SKINS = [0xf2d0b0, 0x8a5a3a, 0xc8946a, 0xf0d0b8, 0x5a3a2a, 0xe0b890];
const crowd = LOOKS.map(([sh, c, hs, hc], i) => mk('Dancer ' + i, { seed: 600 + i, scale: 0.33 + (i % 4) * 0.02, skin: SKINS[i % 6], shirt: sh, color: c, sleeve: c, pants: [0x2a2a3a, 0x3a4a6a, 0x5a3a2a][i % 3], hair: { style: hs, color: hc }, glasses: i === 3 ? 'round' : i === 7 ? 'sunglasses' : undefined, face: { lashes: i % 2 === 1 } }));
const cop = mk('Officer', { seed: 620, scale: 0.4, skin: 0xc8946a, shirt: 'uniform', color: 0x2a3a6a, sleeve: 0x2a3a6a, pants: 0x1a1a2a, hat: 'cap', hatColor: 0x1a2a4a, glasses: 'sunglasses', face: { mustache: true } });
const baker = mk('Baker', { seed: 621, scale: 0.42, skin: 0xf0d0b8, shirt: 'tee', color: 0xf8f8f8, sleeve: 0xf8f8f8, pants: 0x3a3a4a, hat: 'cap', hatColor: 0xffffff, face: { mustache: true } });
const toddler = mk('Toddler', { seed: 622, scale: 0.19, skin: 0xe0b890, shirt: 'tee', color: 0xffd23a, sleeve: 0xffd23a, pants: 0x6ab0ff, hair: { style: 'curly', color: 0x2a1a10 }, face: {} });
const EXTRA = [cop, baker, toddler];
const pup = (() => { const g = new THREE.Group(); const fur = mat(0xd8a060, { roughness: 0.9 }); const body = new THREE.Mesh(new THREE.CapsuleGeometry(0.22, 0.5, 6, 12), fur); body.rotation.z = Math.PI / 2; body.position.y = 0.45; g.add(body);
  const head = new THREE.Group(); head.position.set(0.48, 0.72, 0); g.add(head); const hm = new THREE.Mesh(new THREE.SphereGeometry(0.2, 14, 12), fur); head.add(hm); const sn = new THREE.Mesh(new THREE.SphereGeometry(0.09, 10, 8), mat(0xe8c090)); sn.position.set(0.17, -0.05, 0); head.add(sn); const no = new THREE.Mesh(new THREE.SphereGeometry(0.035, 8, 6), mat(0x1a1a1a)); no.position.set(0.25, -0.02, 0); head.add(no);
  for (const s of [-1, 1]) { const e = new THREE.Mesh(new THREE.SphereGeometry(0.03, 8, 6), mat(0x101010)); e.position.set(0.13, 0.06, s * 0.09); head.add(e); const ear = new THREE.Mesh(new THREE.SphereGeometry(0.1, 8, 6), mat(0x8a5a30)); ear.scale.set(0.5, 1.2, 0.8); ear.position.set(-0.02, 0.1, s * 0.17); ear.rotation.x = s * 0.4; head.add(ear); }
  const legs = []; for (const [x, z] of [[0.3, 0.13], [0.3, -0.13], [-0.3, 0.13], [-0.3, -0.13]]) { const l = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.32, 8), fur); l.geometry.translate(0, -0.16, 0); l.position.set(x, 0.34, z); g.add(l); legs.push(l); }
  const tail = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.05, 0.35, 8), fur); tail.geometry.translate(0, 0.17, 0); tail.position.set(-0.45, 0.55, 0); tail.rotation.z = 0.8; g.add(tail);
  g.userData = { head, legs, tail }; g.add(contactShadow(0.9)); scene.add(g); return g; })();
const dancePup = (t, x, z, ry, on = 1) => { pup.visible = true; pup.position.set(x, on ? Math.abs(Math.sin(t * 7)) * 0.25 : 0, z); pup.rotation.set(0, ry, on ? Math.sin(t * 3.5) * 0.15 : 0); const U = pup.userData; U.tail.rotation.x = Math.sin(t * 16) * 0.6; U.head.rotation.z = on ? Math.sin(t * 7) * 0.25 : 0; U.legs.forEach((l, i) => l.rotation.z = on ? Math.sin(t * 7 + i * 1.6) * 0.5 : 0); };
const fry = (() => { const g = new THREE.Group(); const f = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.34, 0.05), new THREE.MeshStandardMaterial({ color: 0xffd040, roughness: 0.4, emissive: 0x8a5a00, emissiveIntensity: 0.55 })); f.position.y = 0.12; g.add(f); scene.add(g); return g; })();
const sparkle = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.5), new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, map: txt(128, 128, (g, W, H) => { const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, 'rgba(255,250,200,1)'); gr.addColorStop(0.3, 'rgba(255,220,120,.5)'); gr.addColorStop(1, 'rgba(255,200,80,0)'); g.fillStyle = gr; g.fillRect(0, 0, W, H); g.fillStyle = '#fff'; g.fillRect(60, 6, 8, 116); g.fillRect(6, 60, 116, 8); }) }));
sparkle.userData.noGuard = true; scene.add(sparkle);
const phone = new THREE.Group(); box(0.09, 0.17, 0.02, mat(0x1a1a22, { roughness: 0.3 }), 0, 0.1, 0, phone); { const s = new THREE.Mesh(new THREE.PlaneGeometry(0.075, 0.14), new THREE.MeshBasicMaterial({ color: 0x8ad8ff })); s.position.set(0, 0.1, 0.011); phone.add(s); } scene.add(phone);

const teacher = mk('Ms. Pratt', { seed: 530, scale: 0.4, skin: 0xc8946a, shirt: 'coat', color: 0x5a7a5a, sleeve: 0x5a7a5a, pants: 0x3a3a4a, hair: { style: 'bun', color: 0x3a2a1a }, glasses: 'square', face: { lashes: true } });
const dentist = mk('Dr. Molar', { seed: 531, scale: 0.4, skin: 0xf0d0b8, shirt: 'coat', color: 0xf4f8fa, sleeve: 0xf4f8fa, pants: 0x4a8ab8, hair: { style: 'slick', color: 0x6a6a6a }, glasses: 'round', face: { mustache: true } });
const ted = mk('Ted', { seed: 532, scale: 0.4, skin: 0xe0b890, shirt: 'suit', color: 0x1a1a24, sleeve: 0x1a1a24, pants: 0x1a1a24, hair: { style: 'slick', color: 0x2a1a10 }, face: {} });
const officiant = mk('Officiant', { seed: 533, scale: 0.38, skin: 0x8a5a3a, shirt: 'suit', color: 0x4a2a5a, sleeve: 0x4a2a5a, pants: 0x2a2a30, hair: { style: 'slick', color: 0xeeeeee }, glasses: 'round', face: { mustache: true } });
const veil = new THREE.Group(); { const v = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 1.5, 3.2, 20, 1, true, Math.PI * 0.35, Math.PI * 1.3), new THREE.MeshStandardMaterial({ color: 0xffffff, transparent: true, opacity: 0.55, side: THREE.DoubleSide, roughness: 0.4, depthWrite: false })); v.position.set(0, -1.1, -0.15); veil.add(v);
  for (let i = 0; i < 7; i++) { const f = new THREE.Mesh(new THREE.SphereGeometry(0.16, 8, 6), mat([0xffffff, 0xff8ab8][i % 2])); f.position.set(-0.9 + i * 0.3, 0.45 + Math.sin(i / 6 * Math.PI) * 0.25, 0.1); veil.add(f); } }
veil.position.set(0, 5.2, -0.2); bea.add(veil);
const PEOPLE = [teacher, dentist, ted, officiant];
const ALL = [milo, rosa, bea, ...crowd, ...EXTRA, ...PEOPLE];

// ================= TOOLS =================
const lens = addLens(stage);
const end = endCard({ t0: ve('q') - 0.1, teaser: 'Comment where YOU would dance 👇', cta: 'FOLLOW', share: 'Tag the friend who can\'t stop dancing' });
const T = storyTools(stage, TL, { M: [milo], R: [rosa], B: [bea], T: [teacher], D: [dentist], P: [officiant] }); const { put, act, headP } = T;
const HL = roleHL({ gold: /milo|grandma/i, key: /danc\w*|song|papas?|fritas?|viernes|tres|stop/i, red: /once|worse|worst|banned|nothing|purpose|job|back/i, green: /happy|loved|effort|more/i });
const CUTS = [['zoomBlur', 1.5], ['zoomBlur', ST.JUMP1 - 0.04], ['dip', vs('ring') - 0.25, { half: 0.2 }], ['whip', vs('truck') - 0.06], ['whip', vs('humming') - 0.06], ['zoomBlur', vs('why') - 0.08], ['dip', vs('test') - 0.25, { half: 0.22 }], ['zoomBlur', ST.HUM3 + 0.9],
  ['dip', vs('dentist') - 0.25, { half: 0.22 }], ['whip', ST.ESC4 - 0.06], ['dip', vs('wedding') - 0.25, { half: 0.22 }], ['zoomBlur', vs('song5') + 0.6], ['whip', ST.RINGS5 - 0.05], ['zoomBlur', vs('ido') - 0.1], ['dip', vs('ban') - 0.2, { half: 0.2 }],
  ['dip', ST.NIGHT6, { half: 0.25 }], ['dip', TL.scenes[6].start, { half: 0.25 }], ['dip', TL.scenes[7].start, { half: 0.22 }], ['whip', vs('caught') - 0.1], ['zoomBlur', ST.PLAY9 - 0.95], ['whip', vs('song10') + 0.05]];
const cut = cuts(stage.renderer.domElement, CUTS);
const mix = (...ps) => ps.reduce((a, p) => { for (const k in p) a[k] = (a[k] || 0) + (p[k] || 0); return a; }, {});
const cuCam = (av, o = {}) => { const h = headP(av), k = av.scale.x / 0.4, yaw = av.rotation.y + (o.dir ?? 0), d = (o.d ?? 4.6) * k; return { cam: h.clone().add(v3(Math.sin(yaw) * d, (o.h ?? 0.15) * k, Math.cos(yaw) * d)), look: h.clone().add(v3(0, (o.ly ?? -0.45) * k, 0)), fov: o.fov ?? 36, raw: true }; };
const K = (cam, look, fov = 48) => ({ cam, look, fov, raw: true });
const STICK = (id, text, t0, o = {}) => T.S(id, text, null, t0, { x: o.x ?? 540, y: o.y ?? 450, dur: o.dur ?? 1.3, size: o.size ?? 82, color: o.color ?? '#ffd24a', rot: o.rot ?? -5, anim: 'auto' });
const hideAll = () => { ALL.forEach(a => { a.visible = false; a.rotation.set(0, 0, 0); a.scale.y = a.scale.x; }); pup.visible = false; fry.visible = false; phone.visible = false; sparkle.visible = false; podium.visible = mic.visible = false; confetti.visible = false; frost.visible = false;
  van.visible = arch.visible = pillow.visible = rings.visible = drill.visible = false; signs.forEach(s => s.visible = false); papers.forEach(p => p.visible = false); deskPapers.forEach(p => p.visible = false); };
// three dance styles so the crowd never moves in lockstep
const DANCE = (t, i) => { const ph = t * 7 + i * 1.3, st = i % 3;
  if (st === 0) return { armLz: -1.2 - Math.sin(ph) * 0.9, armRz: 1.2 + Math.sin(ph + 1) * 0.9, elbowLz: -0.6, elbowRz: 0.6, legL: Math.sin(ph) * 0.3, legR: -Math.sin(ph) * 0.3, headX: Math.abs(Math.sin(ph)) * 0.15, bodyZ: Math.sin(ph * 0.5) * 0.08, hipY: Math.abs(Math.sin(ph)) * 0.15 };
  if (st === 1) return { armRx: -2.4 + Math.sin(ph) * 0.5, armLx: -0.4, armLz: -0.5, elbowRx: -0.3, legL: Math.max(0, Math.sin(ph)) * 0.5, legR: Math.max(0, -Math.sin(ph)) * 0.5, headZ: Math.sin(ph) * 0.2, bodyY: Math.sin(ph * 0.5) * 0.35, hipY: Math.abs(Math.sin(ph)) * 0.12 };
  return { armLx: -1.3, armRx: -1.3, elbowLx: -1.2 + Math.sin(ph) * 0.4, elbowRx: -1.2 - Math.sin(ph) * 0.4, bodyZ: Math.sin(ph) * 0.15, bodyY: Math.sin(ph * 0.5) * 0.25, legL: Math.sin(ph) * 0.25, legR: Math.sin(ph) * 0.25, headY: Math.sin(ph * 0.5) * 0.3, hipY: Math.abs(Math.sin(ph)) * 0.18 }; };
const TIRED = (t, i) => { const ph = t * 2.2 + i; return { armLz: -0.25 - Math.sin(ph) * 0.15, armRz: 0.25 + Math.sin(ph) * 0.15, headX: 0.35, bodyX: 0.22, legL: Math.sin(ph) * 0.12, legR: -Math.sin(ph) * 0.12, bodyZ: Math.sin(ph * 0.5) * 0.08 }; };
const BAD = t => ({ armLz: -1.6 + Math.sin(t * 9.3) * 1.4, armRz: 1.0 + Math.sin(t * 5.1 + 2) * 1.6, armLx: Math.sin(t * 4.2) * 1.2, armRx: -1.0 + Math.cos(t * 6.7) * 1.3, elbowLz: -0.9, elbowRx: -0.8, legL: Math.max(0, Math.sin(t * 6.1)) * 0.9, legR: -Math.max(0, Math.sin(t * 4.3 + 1)) * 0.5, headZ: Math.sin(t * 3.3) * 0.35, headX: Math.sin(t * 7.7) * 0.2, bodyZ: Math.sin(t * 2.7) * 0.18, bodyY: Math.sin(t * 3.9) * 0.4, hipY: Math.abs(Math.sin(t * 8.4)) * 0.22 });
const CROSS = { armLx: -1.1, armRx: -1.1, armLz: 0.55, armRz: -0.55, elbowLx: -1.5, elbowRx: -1.5 };
const SLOTS = [[-6.5, -8.5], [-4.5, -10.2], [-2.6, -8.2], [-0.6, -10.6], [1.4, -8.4], [3.4, -9.8], [-5.6, -5.8], [-3.2, -6.4], [-1.0, -6.0], [1.2, -6.2], [3.0, -5.8], [-7.6, -11.4]];
const EXS = [[-4.2, -3.6], [2.4, -3.8], [0.6, -4.2]];
// crowd: mode 'dance' | 'tired' | 'still' | 'cheer' | 'freeze' | 'watch' ; ring = circle around (cx,cz) for scene 8
const crowdAt = (t, mode, o = {}) => { const all = [...crowd, cop, baker, toddler];
  all.forEach((a, i) => { let x, z; if (o.ring) { const n = all.length, ang = -2.4 + (i / (n - 1)) * 4.8; x = o.ring[0] + Math.sin(ang) * (o.r ?? 4.6) * (i % 2 ? 1 : 1.18); z = o.ring[1] - Math.cos(ang) * (o.r ?? 4.6) * (i % 2 ? 1 : 1.18) * 0.75; }
    else { const s = i < 12 ? SLOTS[i] : EXS[i - 12]; x = s[0]; z = s[1]; }
    if (o.skip && o.skip.includes(a)) return; const ry = o.face ? Math.atan2(o.face[0] - x, o.face[1] - z) : (hash(i + 3) - 0.5) * 0.6;
    put(a, x, z, ry, 0); const s = a.userData.P.o.seed ?? i;
    if (mode === 'dance') act(a, ['beam', 'laugh', 'grin', 'happy', 'smug'][i % 5], DANCE(t, i), 0.6);
    else if (mode === 'tired') { act(a, ['tired', 'sleepy', 'bored', 'sad'][i % 4] === 'tired' ? 'sleepy' : ['sleepy', 'bored', 'sad'][i % 3], TIRED(t, i), 0.2); a.position.y = -Math.abs(Math.sin(t * 2.2 + i)) * 0.05; }
    else if (mode === 'cheer') { act(a, ['beam', 'laugh', 'excited'][i % 3], { armLz: -2.7 + Math.sin(t * 9 + i) * 0.2, armRz: 2.7 - Math.sin(t * 9 + i) * 0.2, headX: -0.15 }, 0.7); a.position.y = Math.abs(Math.sin(t * 8 + i)) * 0.25; }
    else if (mode === 'freeze') act(a, ['scared', 'surprise', 'worried'][i % 3], { armLz: -2.5, armRz: 2.5, headX: -0.1 }, 0);
    else if (mode === 'watch') act(a, ['worried', 'surprise', 'confused', 'scared'][i % 4], mix({ armLx: -1.9, armRx: -1.9, elbowLx: -1.6, elbowRx: -1.6 }, bodyLife(t, s, { calm: 0.5 })), 0.3);
    else act(a, ['flat', 'stern', 'suspicious', 'bored'][i % 4], bodyLife(t, s, { calm: 0.6 }), 0.3);
    if (i === 14) a.position.y += 0; });
};
const SPOT = (av, x, z, ry, mode, t, i) => { put(av, x, z, ry, 0); if (mode === 'dance') act(av, ['beam', 'laugh', 'grin'][i % 3], DANCE(t, i), 0.6); else if (mode === 'shock') act(av, ['surprise', 'scared', 'shock'][i % 3], { armLx: -1.9, armRx: -1.9, elbowLx: -1.6, elbowRx: -1.6 }, 0.1); else act(av, ['flat', 'confused', 'bored'][i % 3], bodyLife(t, i, { calm: 0.6 }), 0.3); };
const classAt = (t, mode, skipMilo) => SEATS.forEach(([x, z], i) => { const a = i === 1 ? milo : crowd[[0, 0, 4, 7, 10, 1][i]]; if (i === 1 && skipMilo) return; put(a, CLX + x, z, Math.PI, T.sitY(a, 0.8));
  if (i === 1) return; act(a, mode === 'shock' ? ['surprise', 'scared', 'shock'][i % 3] : mode === 'stare' ? 'confused' : 'flat', mix(T.SIT, mode === 'shock' ? { armLx: -0.9, armRx: -0.9, elbowLx: -1.5, elbowRx: -1.5, headX: -0.15 } : { armLx: -1.2, armRx: -1.2, elbowLx: -0.6, elbowRx: -0.6, headX: 0.3 }), 0.2); });
const wedding = (t, mode) => { const L = [[-3.6, -7.2], [-4.6, -8.6], [-3.8, -10.0], [-5.4, -6.8], [-5.6, -9.6], [-6.4, -8.0]], R = [[4.4, -6.2], [5.2, -7.6], [3.8, -4.8], [5.8, -5.0]];
  L.forEach(([x, z], i) => SPOT(crowd[i], x, z, Math.atan2(1.5 - x, -9.6 - z), mode, t, i)); R.forEach(([x, z], i) => SPOT(crowd[6 + i], x, z, Math.atan2(1.5 - x, -9.6 - z), mode, t, i + 6));
  SPOT(cop, -2.6, -5.4, 0.6, mode, t, 3); SPOT(baker, 3.4, -12.2, -0.5, mode === 'dance' ? 'dance' : mode, t, 4); };

window.renderAt = function (t) {
  T.begin(t); hideAll(); end.update(t);
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1];
  let C, mood = 'bright', sky = 'day', lo = { t, grain: 0.03, ca: 0.2 }, inside = false, where = 'square', shake = null, lift, camFill;
  const u = clamp((t - sc.start) / (sc.end - sc.start));
  switch (sc.id) {
    case 1: { // HOOK: silent classroom → the song → Milo jumps on his desk and dances
      where = 'class'; inside = true; deskPapers.forEach(p => p.visible = true); put(teacher, CLX + 3.4, -3.2, -0.25, 0);
      if (t < ST.JUMP1) { classAt(t, 'calm'); act(milo, 'flat', mix(T.SIT, { armLx: -1.2, armRx: -1.2, elbowLx: -0.6, elbowRx: -0.6, headX: 0.25 }, talkBeats(t, VO.hook)), 0.2); act(teacher, 'stern', mix({ armLx: -1.9, armRx: -1.9, elbowLx: -1.6, elbowRx: -1.6 }, bodyLife(t, 30)), 0.2);
        const k = E.inOut(clamp(t / ST.JUMP1)); C = t < 1.5 ? K(v3(CLX - 0.9, 2.5, -2.6), v3(CLX, 1.95, 0.3), 50) : K(v3(CLX + 0.3, 2.35, -2.5 + k * 0.6), v3(CLX, 1.95, 0.3), 46 - k * 6); STICK('quiet', '🤫 TOTAL SILENCE', 0.4, { size: 60, color: '#ffffff', dur: 2.0, y: 330, rot: 0 }); }
      else { classAt(t, 'shock', true); const j = clamp((t - ST.JUMP1) / 0.35); put(milo, CLX, lerp(0.3, -0.45, E.out(j)), Math.PI + Math.sin(t * 2) * 0.4, lerp(T.sitY(milo, 0.8), 1.3, E.out(j)) + Math.sin(j * Math.PI) * 0.4);
        act(milo, t < ST.JUMP1 + 1.4 ? 'shock' : 'beam', j < 1 ? { armLz: -2.4, armRz: 2.4, legL: -0.8, legR: -0.8 } : DANCE(t, 1), 0.6); act(teacher, 'shock', { armLz: -0.4, armRz: 0.4, armLx: -0.6 }, 0.1); milo.rotation.y = Math.PI + Math.sin(t * 2) * 0.5;
        if (t < ST.JUMP1 + 1.6) C = K(v3(CLX + 0.3, 2.6, -3.4), v3(CLX, 2.0, -0.4), 50); else if (t < ST.JUMP1 + 3.0) C = K(v3(CLX - 2.6, 1.4, -3.0), v3(CLX, 2.1, -0.3), 44); else C = cuCam(teacher, { dir: -0.3, d: 3.6, ly: -0.4 });
        STICK('cant', "😳 HE CAN'T STOP", ST.JUMP1 + 0.5, { size: 72, color: '#ffd24a', dur: 2.0 }); }
      break; }
    case 2: { // montage in the square: ringtone · ice-cream truck · the baker humming at the fryer · "Why ME?!"
      van.visible = true; crowdAt(t, 'still', { skip: [cop, baker] }); put(baker, 6.0, -11.4, -0.35, 0); act(baker, t > ST.HUM2 - 0.2 ? 'happy' : 'flat', bodyLife(t, 21), 0.3);
      if (t < vs('truck') - 0.05) { put(cop, 1.6, -3.4, 0.3, 0); const ring = t > ST.RING2; act(cop, ring && t > vs('s2a') + 0.4 ? 'surprise' : 'flat', { armRx: -1.6, elbowRx: -1.1, armRz: -0.2 }, 0.2);
        phone.visible = true; grip(cop, phone, { hand: 'R', size: 1.6 }); put(milo, 0.2, -3.2, 0.4, 0); act(milo, t > vs('s2a') ? 'shock' : 'flat', t > vs('s2a') ? DANCE(t, 0) : bodyLife(t, 1), 0.4);
        C = K(v3(0.9, 2.0, 1.6), v3(0.8, 1.5, -3.3), 46); if (ring) STICK('ph', '📱 RINGTONE', ST.RING2 + 0.1, { size: 70, color: '#ffffff', dur: 1.6 }); }
      else if (t < vs('humming') - 0.05) { put(milo, -6.4, -2.2, 0.15, 0); act(milo, t > vs('s2b') ? 'scared' : 'flat', t > vs('s2b') ? DANCE(t, 2) : bodyLife(t, 1), 0.5);
        C = K(v3(-5.2, 1.9, 1.4), v3(-6.5, 1.5, -2.6), 46); STICK('ic', '🍦 ICE-CREAM TRUCK', vs('truck') + 0.2, { size: 64, color: '#ff9ac8', dur: 1.8 }); }
      else if (t < vs('why') - 0.08) { const w = clamp((t - ST.WOBBLE2) / 1.2), k = Math.sin(w * Math.PI); const fp = fryer.getWorldPosition(v3(0, 0, 0));
        put(milo, lerp(4.2, fp.x - 0.4, k), lerp(-8.4, fp.z + 0.9, k), -0.7, 0); milo.rotation.z = -k * 0.4; act(milo, k > 0.2 ? 'scared' : 'shock', k > 0.2 ? { armLz: -2.2 + Math.sin(t * 22) * 0.9, armRz: 2.2 - Math.sin(t * 22 + 1) * 0.9, legL: 0.5 } : BAD(t), 0.4);
        C = K(v3(4.0, 2.2, -5.4), v3(5.6, 1.4, -10.4), 46); STICK('hm', '♪ hmm-hmm ♪', vs('humming') + 0.3, { size: 60, color: '#ffffff', dur: 1.6, x: 720 }); if (k > 0.3) STICK('oil', '😬 HOT OIL', ST.WOBBLE2 + 0.3, { size: 66, color: '#ff4a3a', dur: 1.0, y: 560 }); }
      else { put(milo, 1.0, -4.0, 0, 0); act(milo, 'angry', mix({ armLz: -2.5, armRz: 2.5, headX: -0.3 }, talkBeats(t, VO.why)), 0.4); C = K(v3(1.0, 0.6, -0.6), v3(1.0, 2.0, -4.0), 52); shake = v3(Math.sin(t * 70), Math.cos(t * 63), 0).multiplyScalar(0.02); }
      break; }
    case 3: { // math test: silence → a kid hums → Milo dances, papers fly → "A plus for effort."
      where = 'class'; inside = true; deskPapers.forEach(p => p.visible = t < ST.PAPERS3); put(teacher, CLX + 3.4, -3.2, -0.25, 0);
      const hummer = crowd[0]; const dancing = t > ST.HUM3 + 0.35 && t < ve('song3') + 0.2;
      classAt(t, t > ST.PAPERS3 ? 'shock' : 'calm', dancing || t > ve('song3')); if (t > ST.HUM3 && t < ve('song3')) act(hummer, 'happy', mix(T.SIT, { headZ: Math.sin(t * 6) * 0.15, armLx: -1.2, armRx: -1.2, elbowLx: -0.6, elbowRx: -0.6 }), 0.3);
      if (dancing) { put(milo, CLX + Math.sin(t * 1.7) * 0.45, -2.0 + Math.sin(t * 1.1) * 0.3, Math.PI + Math.sin(t * 2.2) * 0.6, 0); act(milo, 'scared', BAD(t), 0.5); flyPapers(t, ST.PAPERS3, CLX, -0.6); }
      else if (t > ve('song3')) { put(milo, CLX + 0.4, -2.0, Math.PI + 0.3, 0); act(milo, 'worried', { armLz: -0.4, armRz: 0.4, headX: 0.15 }, 0.1); papers.forEach((p, i) => { p.visible = true; p.position.set(CLX + (hash(i) - 0.5) * 6, 0.03, (hash(i + 2) - 0.5) * 5); p.rotation.set(-Math.PI / 2, 0, hash(i + 4) * 6); }); }
      else act(milo, 'worried', mix(T.SIT, { armLx: -1.2, armRx: -1.2, elbowLx: -0.6, elbowRx: -0.6, headX: 0.3 }), 0.2);
      act(teacher, t > vs('aplus') - 0.3 ? 'flat' : t > ST.PAPERS3 ? 'shock' : 'stern', mix(t > vs('aplus') - 0.3 ? { armRx: -1.6, elbowRx: -0.5 } : { armLx: -1.9, armRx: -1.9, elbowLx: -1.6, elbowRx: -1.6 }, talkBeats(t, VO.aplus)), 0.2);
      if (t < ST.HUM3 - 0.05) { C = K(v3(CLX + 4.6, 3.4, -4.2), v3(CLX - 0.5, 1.5, 1.0), 54); STICK('tst', '📝 MATH TEST', vs('test') + 0.1, { size: 66, color: '#ffffff', dur: 1.6 }); }
      else if (t < ST.HUM3 + 0.9) { C = cuCam(hummer, { dir: 0.15, d: 5.0, h: 0.7, ly: -0.5 }); STICK('hm3', '♪ hmm hm hm ♪', ST.HUM3 + 0.1, { size: 60, color: '#ffffff', dur: 1.6, x: 700 }); }
      else if (t < vs('aplus') - 0.1) { C = K(v3(CLX + 0.3, 2.0, -4.85), v3(CLX, 1.5, -1.6), 56); STICK('nope3', '🙈 NOT AGAIN', ST.HUM3 + 1.2, { size: 66, color: '#ff4a3a', dur: 1.4 }); }
      else { C = cuCam(teacher, { dir: -0.3, d: 3.6, ly: -0.45 }); STICK('ap', 'A+ ✏️', vs('aplus') + 0.8, { size: 110, color: '#7dffa8', dur: 1.4, x: 760, y: 420 }); }
      break; }
    case 4: { // the dentist: "Open wide!" → the drill buzzes the song → Milo dances out of the chair, the dentist chases
      where = 'dent'; inside = true; drill.visible = true; const inChair = t < ST.ESC4;
      if (inChair) { put(milo, DX, -1.55, 0, T.sitY(milo, 0.84)); act(milo, t > vs('song4') ? 'scared' : 'worried', mix(T.SIT, { bodyX: -0.35, armLx: -0.2, armRx: -0.2 }, t > vs('song4') + 0.3 ? { armLz: -1.0 + Math.sin(t * 12) * 0.6, armRz: 1.0 - Math.sin(t * 12) * 0.6 } : {}), 0.2);
        put(dentist, DX + 1.05, -1.2, -1.3, 0); act(dentist, 'happy', mix(talkBeats(t, VO.wide), { armRx: -1.4, elbowRx: -0.8, armRz: 0.3 }), 0.3); }
      else { const r = clamp((t - ST.ESC4) / 3.4); const ang = r * 4.5; put(milo, DX + Math.sin(ang) * 2.2, 0.6 + Math.cos(ang) * 1.0, ang + 1.4, Math.abs(Math.sin(t * 7)) * 0.15); act(milo, t > vs('cantstop') - 0.2 ? 'shock' : 'scared', mix(BAD(t), talkBeats(t, VO.cantstop)), 0.5);
        const ch = clamp((t - ST.CHASE4) / 3.0), a2 = ang - 0.9; if (t > ST.CHASE4) { put(dentist, DX + Math.sin(a2) * 2.2, 0.6 + Math.cos(a2) * 1.0, a2 + 1.4, 0); act(dentist, 'grin', { armRx: -1.6, elbowRx: -0.3, legL: Math.sin(t * 12) * 0.6, legR: -Math.sin(t * 12) * 0.6 }, 0.4); }
        else { put(dentist, DX + 1.05, -1.2, -1.3, 0); act(dentist, 'surprise', { armRx: -1.4, elbowRx: -0.8 }, 0.2); } }
      grip(dentist, drill, { hand: 'R', size: 1.0 });
      if (t < vs('wide') - 0.1) { C = K(v3(DX + 1.6, 2.3, 2.6), v3(DX + 0.1, 1.3, -1.3), 46); STICK('dt', '🦷 DR. MOLAR', vs('dentist') + 1.0, { size: 64, color: '#ffffff', dur: 1.5 }); }
      else if (t < ST.DRILL4 + 0.5) C = cuCam(dentist, { dir: 1.0, d: 5.0, ly: -0.45 });
      else if (t < ST.ESC4) { C = K(v3(DX + 0.3, 2.0, 1.4), v3(DX, 1.3, -1.4), 44); STICK('dr', '🔊 BZZZ-papas-BZZZ', ST.DRILL4 + 0.6, { size: 58, color: '#bfe2ff', dur: 1.6 }); }
      else if (t < vs('cantstop') - 0.1) C = K(v3(lerp(DX, milo.position.x, 0.6), 2.2, milo.position.z + 3.2), v3(lerp(DX, milo.position.x, 0.8), 1.3, milo.position.z - 0.4), 56);
      else C = cuCam(milo, { dir: 0, d: 4.4, ly: -0.5 });
      break; }
    case 5: { // the wedding: ONE job → "Do you, Bea…" → the song, the rings fly into the fryer → "I DO… want those rings BACK!"
      arch.visible = true; put(officiant, 1.5, -11.2, 0, 0); put(bea, 0.8, -10.0, 0.35, 0); put(ted, 2.25, -10.0, -0.35, 0);
      const song = t > vs('song5') && t < ve('song5'), after = t > ST.PLOP5; wedding(t, after ? 'shock' : 'watch');
      act(officiant, after ? 'shock' : 'flat', mix(talkBeats(t, VO.doyou), { armLx: -1.3, armRx: -1.3, elbowLx: -1.0, elbowRx: -1.0 }), 0.2);
      act(bea, t > vs('ido') - 0.2 ? 'angry' : after ? 'shock' : 'beam', mix(talkBeats(t, VO.ido), t > vs('ido') ? { armRx: -1.6, armRz: 0.5, elbowRx: -0.2 } : {}), 0.3); act(ted, after ? 'shock' : 'happy', bodyLife(t, 32, { calm: 0.5 }), 0.2);
      const mz = -8.6; put(milo, 0.3, mz, 0.35, 0); pillow.visible = true; rings.visible = t < ST.PLOP5;
      if (!song) { act(milo, t > ve('song5') ? 'worried' : 'determined', { armLx: -1.3, armRx: -1.3, elbowLx: -0.5, elbowRx: -0.5 }, 0.1); }
      else { act(milo, t < ST.RINGS5 ? 'shock' : 'scared', BAD(t), 0.5); milo.rotation.y = 0.35 + Math.sin(t * 2.4) * 0.6; }
      milo.updateMatrixWorld(true); grip(milo, pillow, { hand: 'R', size: 1 }); pillow.updateMatrixWorld(true); const pp = pillow.getWorldPosition(v3(0, 0, 0));
      if (t < ST.RINGS5) rings.position.copy(pp).add(v3(0, 0.08, 0));
      else if (t < ST.PLOP5) { const f = (t - ST.RINGS5) / (ST.PLOP5 - ST.RINGS5), fp = fryer.getWorldPosition(v3(0, 0, 0)).add(v3(0, 0.4, 0)); rings.position.set(lerp(pp.x, fp.x, f), lerp(pp.y, fp.y, f) + Math.sin(f * Math.PI) * 2.6, lerp(pp.z, fp.z, f)); rings.rotation.set(t * 9, t * 6, 0); rings.scale.setScalar(2.6); }
      else rings.scale.setScalar(1);
      if (t < vs('doyou') - 0.1) { C = t < vs('onejob') - 0.1 ? K(v3(1.2, 3.2, 1.6), v3(1.3, 1.6, -10), 50) : cuCam(milo, { dir: 0, d: 4.4, ly: -0.25 }); if (t > vs('onejob')) STICK('job', '💍 ONE JOB', vs('onejob') + 0.4, { size: 76, color: '#ffd24a', dur: 1.4 }); }
      else if (t < vs('song5') + 0.6) C = K(v3(1.5, 2.2, -6.0), v3(1.5, 1.5, -10.8), 46);
      else if (t < ST.RINGS5 - 0.05) C = K(v3(-0.6, 1.9, -5.6), v3(0.6, 1.4, -9.0), 46);
      else if (t < ST.PLOP5 + 1.0) { C = K(v3(2.2, 3.0, -3.6), v3(4.2, 2.4, -10.0), 58); if (t < ST.PLOP5) { sparkle.visible = true; sparkle.position.copy(rings.position); sparkle.quaternion.copy(camera.quaternion); sparkle.scale.setScalar(2.2 + Math.sin(t * 12) * 0.4); } STICK('ri', '💍 ➜ 🍟', ST.PLOP5 + 0.1, { size: 96, color: '#ffffff', dur: 1.2 }); }
      else if (t < vs('ido') - 0.1) { C = K(v3(1.4, 2.4, -3.4), v3(1.2, 1.6, -9.6), 50); STICK('gs', '😱', ST.PLOP5 + 1.1, { size: 120, x: 780, y: 420, dur: 1.4 }); }
      else C = cuCam(bea, { dir: 0.15, d: 5.4, ly: -0.3 });
      break; }
    case 6: { // the ban (day) → the song again at night → "But someone… on PURPOSE."
      signs.forEach((s, i) => { s.visible = t > ST.SIGN6 + i * 0.45; const d = t - ST.SIGN6 - i * 0.45; s.position.y = d < 0.35 ? (1 - d / 0.35) * 2.5 : Math.max(0, Math.sin((d - 0.35) * 18) * 0.12 * Math.exp(-(d - 0.35) * 6)); });
      if (t < ST.NIGHT6) { podium.visible = mic.visible = true; podium.position.set(-1.5, 0, -11.6); mic.position.set(-2.3, 1.4, -11.3); put(bea, -1.5, -11.6, 0, 1.4); act(bea, 'angry', mix(talkBeats(t, VO.ban), { armRx: -1.6, armRz: 0.4 }), 0.5); crowdAt(t, 'watch', { face: [-1.5, -11.6] });
        if (t < ST.SIGN6 + 1.6) C = cuCam(bea, { dir: 0.1, d: 5.6, ly: -0.2 }); else C = K(v3(1.6, 3.6, 4.4), v3(1.0, 1.4, -6), 52);
        STICK('bn', '🚫 BANNED!', vs('ban') + 0.4, { size: 92, color: '#ff4a3a', dur: 1.5 }); }
      else { mood = 'night'; sky = 'night'; lo.grain = 0.05; put(milo, -3.6, -11.4, 0.25, 0); const sng = t < ve('song6') + 0.2;
        act(milo, sng ? 'sleepy' : t > vs('purpose') + 1.2 ? 'suspicious' : 'worried', sng ? DANCE(t * 0.7, 0) : { headY: Math.sin(t * 1.6) * 0.5 }, 0.3);
        if (t < vs('purpose') + 1.0) C = K(v3(-2.6, 2.2, -7.6), v3(-3.6, 1.6, -11.6), 46); else C = cuCam(milo, { dir: 0, d: 4.6, ly: -0.45 });
        STICK('nt', '🌙 3:00 AM', ST.NIGHT6 + 0.2, { size: 64, color: '#bfe2ff', dur: 1.8, y: 330, rot: 0 }); if (t > vs('purpose') + 1.4) STICK('who', '🕵️ WHO?!', vs('purpose') + 1.5, { size: 86, color: '#ffd24a', dur: 1.4, x: 740, y: 420 }); }
      break; }
    case 7: { // the porch, golden hour: Grandma hums… "Maybe it's not so bad, kid." · "…why is your fridge humming?"
      mood = 'golden'; sky = 'gold'; lo.focusOn = headP(milo); signs.forEach(s => s.visible = true);
      put(rosa, -8.4, -13.95, -0.25, T.sitY(rosa, 0.66)); put(milo, -9.6, -13.95, 0.3, T.sitY(milo, 0.66)); const hears = t > ST.FHUM7;
      act(rosa, t > vs('fridge') + 0.6 ? 'worried' : t > vs('notbad') ? 'smug' : 'happy', mix(T.SIT, talkBeats(t, VO.notbad), t < vs('notbad') ? { headZ: Math.sin(t * 5) * 0.12 } : {}, t > vs('fridge') + 0.6 ? { headY: -0.4 } : lookAt(rosa, headP(milo), { maxX: 0.12 })), 0.3);
      act(milo, hears ? 'suspicious' : 'flat', mix(T.SIT, talkBeats(t, VO.fridge), { armRx: -1.6, elbowRx: -1.3, armRz: -0.2 }, hears ? { headY: 0.9 * clamp((t - ST.FHUM7) / 0.5) } : {}), 0.3);
      fry.visible = true; grip(milo, fry, { hand: 'R', size: 0.9 }); fry.scale.y = t > vs('notbad') - 0.9 ? 0.5 : 1;
      if (t < vs('notbad') - 0.1) { C = K(v3(-6.2, 1.8, -9.6), v3(-9.0, 1.2, -14.0), 42); STICK('hr', '♪ hmm-hmm ♪', ST.HUMR7 + 0.2, { size: 58, color: '#ffffff', dur: 1.4, x: 700 }); }
      else if (t < ST.FHUM7) C = cuCam(rosa, { dir: -0.25, d: 4.6, ly: -0.5 });
      else if (t < ve('fridge') + 0.15) C = cuCam(milo, { dir: 0.05, d: 4.4, ly: -0.5 });
      else { C = cuCam(rosa, { dir: -0.25, d: 4.0, ly: -0.5 }); STICK('ey', '👀', ve('fridge') + 0.25, { size: 120, x: 760, y: 420, dur: 1.2 }); }
      break; }
    case 8: case 9: { // the kitchen: the fridge, the radio, "MILO DANCE MIX" · "You just looked… SO happy." · "…One more time?" → play
      where = 'kitchen'; inside = true; const door = fridgeK.userData.door, o = clamp((t - ST.OPEN8) / 0.4); door.rotation.y = -1.95 * E.out(o); fridgeK.userData.light.intensity = o * 2.0;
      const walk = clamp((t - sc.start) / (ST.OPEN8 - TL.scenes[7].start)); const mx = sc.id === 8 ? lerp(KX - 1.0, KX - 3.0, E.inOut(walk)) : KX - 3.0;
      const turned = t > vs('caught') - 0.25; put(milo, mx, lerp(-2.4, -3.4, E.inOut(walk)), turned ? 0.2 : -2.06, 0);
      put(rosa, KX - 1.0, -1.9, -0.6, 0); const press = sc.id === 9 && t > ST.PLAY9 - 0.9;
      act(milo, t > vs('more') - 0.2 ? 'smile' : t > vs('happy') + 1.2 ? 'sad' : turned ? 'angry' : t > ST.OPEN8 + 0.3 ? 'shock' : 'suspicious', mix(talkBeats(t, VO.caught), talkBeats(t, VO.more), turned && t < vs('happy') ? { armLz: -0.5, armRz: 0.5, armRx: -0.6, elbowRx: -0.8 } : {}, !turned && walk < 1 ? { legL: Math.sin(t * 9) * 0.4, legR: -Math.sin(t * 9) * 0.4 } : {}), 0.3);
      act(rosa, t > vs('more') + 0.3 ? 'grin' : t > vs('happy') - 0.2 ? 'smile' : t > vs('caught') ? 'worried' : 'flat', mix(talkBeats(t, VO.happy), press ? { armRx: -1.4, armRz: 0.3 } : { armLx: -0.4, armRx: -0.4 }), 0.3);
      if (press) { put(rosa, KX - 3.4, -3.5, -2.0, 0); radio.userData.btn.position.y = t > ST.PLAY9 ? 0.36 : 0.38; }
      if (t < ST.OPEN8 - 0.05) C = K(v3(KX - 0.6, 2.0, 2.6), v3(KX - 3.2, 1.3, -3.2), 48);
      else if (t < vs('caught') - 0.1) { C = K(v3(KX - 4.0, 1.6, -1.6), v3(KX - 4.5, 1.15, -4.2), 40); STICK('mix', '📻 "MILO DANCE MIX ♥"', ST.OPEN8 + 0.6, { size: 60, color: '#ffd24a', dur: 2.0 }); }
      else if (t < vs('happy') - 0.1) C = cuCam(milo, { dir: 0, d: 4.4, ly: -0.5 });
      else if (sc.id === 8) C = cuCam(rosa, { dir: 0.1, d: 4.4, ly: -0.5 });
      else if (t < ve('more') + 0.3) C = cuCam(milo, { dir: 0, d: 4.0, ly: -0.5 });
      else if (t < ST.PLAY9 - 0.95) C = cuCam(rosa, { dir: 0.1, d: 4.2, ly: -0.5 });
      else { C = K(v3(KX - 4.6, 1.5, -2.5), v3(KX - 4.5, 1.1, -4.2), 40); if (t > ST.PLAY9) STICK('pl', '▶️ PLAY', ST.PLAY9 + 0.05, { size: 90, color: '#7dffa8', dur: 1.0 }); }
      break; }
    case 10: { // finale: the whole square dances in the NO PAPAS ZONE, Bea's ring back on her finger, TRES! confetti, the question
      signs.forEach(s => s.visible = true); crowdAt(t, 'dance', { ring: [0.5, -7.1], r: 4.8 }); dancePup(t, 2.5, -4.4, -0.4);
      put(milo, 1.3, -6.0, -0.15, 0); act(milo, 'beam', BAD(t * 0.8), 0.5); put(rosa, -0.3, -6.2, 0.2, 0); act(rosa, 'laugh', DANCE(t, 2), 0.6);
      [[bea, -1.6, -8.4], [ted, -0.4, -8.9], [teacher, 2.6, -8.6], [dentist, 3.8, -7.8], [officiant, 1.2, -9.4]].forEach(([a, x, z], i) => { put(a, x, z, (hash(i) - 0.5) * 0.6, 0); act(a, ['laugh', 'beam', 'grin', 'beam', 'laugh'][i], DANCE(t, i + 3), 0.6); });
      confetti.visible = t > ST.TRES10 - 0.05;
      if (t < vs('song10') + 2.0) C = K(v3(0.5 + Math.sin(t * 0.4) * 0.5, 1.8, -0.4), v3(0.5, 1.3, -6.1), 50);
      else if (t < vs('song10') + 4.0) { C = cuCam(bea, { dir: 0.2, d: 5.4, ly: -0.3 }); STICK('rg', '💍 (rescued)', vs('song10') + 2.2, { size: 66, color: '#ffd24a', dur: 1.6 }); }
      else if (t < ST.TRES10 - 0.1) C = K(v3(1.8, 1.6, -2.6), v3(0.9, 1.4, -6.6), 44);
      else if (t < vs('q') - 0.2) C = K(v3(2.8, 4.2, 3.0), v3(0.5, 1.2, -6.4), 52);
      else C = K(v3(0.5, 2.2, -0.6), v3(0.5, 1.5, -6.2), 46);
      if (t > ST.TRES10 - 0.1) STICK('tres', '¡TRES! 🍟', ST.TRES10, { size: 110, color: '#ffd24a', dur: 1.4 });
      break; }
  }
  // places
  if (where === 'class') { lift = lift ?? 0.8; camFill = camFill ?? 1.5; }
  const out = where === 'square'; SK.day.visible = out && sky === 'day'; SK.gold.visible = out && sky === 'gold'; SKN.visible = ns.visible = out && sky === 'night'; stage.sky = out ? (sky === 'night' ? SKN : SK[sky]) : null; sunG.visible = out && sky !== 'night';
  if (ns.visible) ns.userData.update(t, camera); scene.fog.far = out ? 420 : 4000;
  if (where === 'square') updateAll(squareLife, t); else if (where === 'class') updateAll(classLife, t); else if (where === 'dent') updateAll(dentLife, t); else { updateAll(kitchenLife, t); kitchen.update(t); }
  if (confetti.visible) { confetti.userData.update(t); const p = confetti.geometry.attributes.position; for (let i = 0; i < p.count; i++) { const d = t - ST.TRES10; p.setY(i, Math.max(0.05, 3 + hash(i) * 5 + d * 2.4 - d * d * 1.3 - hash(i + 9) * d * 1.4)); } p.needsUpdate = true; }
  if (sc.id !== 8 && sc.id !== 9) { fridgeK.userData.light.intensity = 0; fridgeK.userData.door.rotation.y = 0; }
  if (sc.id !== 9 || t < ST.PLAY9) radio.userData.btn.position.y = 0.38;
  lamps.forEach(l => l.traverse(o => { if (o.isPointLight) o.intensity = sky === 'night' ? 6 : 0.4; }));
  flashes(t, [ST.TRES10, ST.PLOP5]);
  if (!C) C = K(v3(0, 3, 10), v3(0, 2, -10), 50);
  if (window.COVER) { hideAll(); where = 'class'; inside = true; classAt(1, 'shock', true); deskPapers.forEach(p => p.visible = true); put(milo, CLX, -0.45, Math.PI + 0.35, 1.3); act(milo, 'beam', DANCE(2.1, 1), 0.6); put(teacher, CLX + 3.4, -3.2, -0.25, 0); act(teacher, 'shock', { armLz: -0.4, armRz: 0.4, armLx: -0.6 }, 0.1); flyPapers(3.4, 2.6, CLX, -0.5); C = K(v3(CLX + 0.6, 2.2, -3.6), v3(CLX, 2.0, -0.4), 52); }
  if (window.CAMOVR) C = window.CAMOVR(t, C, v3);
  lens.set(lo); const r = T.finish(t, C, { mood, inside, night: 0, HL, shake, bloom: 0.3, lift, camFill }); cut.update(t); return r;
};
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;

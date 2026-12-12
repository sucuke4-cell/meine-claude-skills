// fries1 "In Saltwick, Everyone Must Dance When THIS Song Plays… Except Milo" — own story on the "Viernes de papa frita" trend (2026-12-12). humor: strong.
// Locations: Saltwick market square (x 0: FRY FRIDAY stand, fountain, Grandma Rosa's timber house + porch steps, houses, bunting, crowd)
//   · Grandma's kitchen (x 2000, buildRoom kitchen + big fridge with a hinged door) · inside the fridge (x 8000, dark, blue light, a 2nd pair of eyes)
//   · the park with the "TOTALLY A STATUE" pedestal (x 4000) · the cake flashback, sepia (x 6000, living room).
// Skill pass (MANDATORY): background → makeWorld town + horizonRing + timberHouse/building/treeRound/treeWall (big-worlds, mood-skies day sky + cumulus);
//   life → birds, bunting, smoke, leaves, butterflies, motes, fountain spray (living-worlds); surfaces → cobble canvasTex + grass ground (fine-details);
//   interiors → buildRoom kitchen + living (interiors); people → bodyLife/talkBeats/lookAt (body-motion, acting), fry in the hand (hand-props: grip);
//   pigeon → creature-craft bird(); comedy → storytime-comedy (silence after "Hi.", held reaction), impact-fx flashes on TRES!, motion-presets stickers,
//   cuts-and-camera whip/zoomBlur/dip, cinematic-lens grain, comeback-engine end card, sepia flashback (motion-graphics-styles, 1 special style).
const TL = await (await fetch('./timeline.json')).json();
const ST = await (await fetch('./story_times.json')).json();
import * as THREE from 'three';
import { v3, mat, makeSky, sunGlowSprite, treeRound, building, contactShadow, canvasTex, ground } from '../../shared/world_kit.js';
import { horizonRing, treeWall } from '../../shared/sky_kit.js';
import { makeWorld } from '../../shared/city_kit.js';
import { rbox, timberHouse, marketStall, signboard, crate, bench, lantern, cumulus, TEX } from '../../shared/prop_kit.js';
import { buildRoom } from '../../shared/room_kit.js';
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
// the carpet (scene 5): a roll that unrolls into a dance floor
const rugT = txt(256, 512, (g, W, H) => { g.fillStyle = '#a8282a'; g.fillRect(0, 0, W, H); g.strokeStyle = '#ffd27a'; g.lineWidth = 14; g.strokeRect(14, 14, W - 28, H - 28); g.lineWidth = 6; for (let i = 0; i < 6; i++) { g.beginPath(); g.moveTo(W / 2, 60 + i * 70); g.lineTo(W - 50, 95 + i * 70); g.lineTo(W / 2, 130 + i * 70); g.lineTo(50, 95 + i * 70); g.closePath(); g.stroke(); } });
const rugFlat = new THREE.Mesh(new THREE.PlaneGeometry(2.6, 5), new THREE.MeshStandardMaterial({ map: rugT, roughness: 0.95 })); rugFlat.rotation.x = -Math.PI / 2; rugFlat.receiveShadow = true; scene.add(rugFlat);
const rugRoll = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.5, 2.6, 20), new THREE.MeshStandardMaterial({ map: rugT, roughness: 0.95 })); rugRoll.rotation.z = Math.PI / 2; rugRoll.castShadow = true; scene.add(rugRoll);
const rugEnd = new THREE.Mesh(new THREE.CircleGeometry(0.5, 20), new THREE.MeshStandardMaterial({ color: 0x6a1a1a, map: txt(128, 128, (g, W, H) => { g.fillStyle = '#8a1e20'; g.fillRect(0, 0, W, H); g.strokeStyle = '#ffd27a'; g.lineWidth = 3; g.beginPath(); for (let a = 0; a < 40; a += 0.2) g.lineTo(W / 2 + Math.cos(a) * a * 1.5, H / 2 + Math.sin(a) * a * 1.5); g.stroke(); }) })); scene.add(rugEnd);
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

// ================= INSIDE THE FRIDGE (x 8000) =================
const FX = 8000; const fIn = new THREE.Group(); fIn.position.set(FX, 0, 0); scene.add(fIn);
{ const pl = mat(0x7a8a98, { roughness: 0.6, side: THREE.BackSide }); const shell = new THREE.Mesh(new THREE.BoxGeometry(3.4, 3.0, 2.6), pl); shell.position.set(0, 1.5, -0.2); shell.receiveShadow = true; fIn.add(shell);
  box(3.3, 0.05, 2.2, mat(0xc8e4f0, { transparent: true, opacity: 0.55 }), 0, 2.15, -0.3, fIn);
  const goods = [[0xffffff, 0.34, 0.7, 0.34, -1.2, 2.53, -0.9], [0xd83a2a, 0.22, 0.55, 0.22, -0.7, 2.45, -0.8], [0x6ab84a, 0.4, 0.4, 0.4, 0.9, 2.38, -0.9], [0xf0d040, 0.3, 0.45, 0.3, 1.35, 2.4, -0.6]];
  goods.forEach(([c, w, h, d, x, y, z]) => box(w, h, d, mat(c, { roughness: 0.4 }), x, y, z, fIn));
  const milk = new THREE.Group(); box(0.42, 0.9, 0.42, mat(0xffffff), 0, 0.45, 0, milk); const lbl = new THREE.Mesh(new THREE.PlaneGeometry(0.4, 0.4), new THREE.MeshBasicMaterial({ map: txt(128, 128, (g, W, H) => { g.fillStyle = '#3a7ad8'; g.fillRect(0, 0, W, H); g.fillStyle = '#fff'; g.font = 'bold 34px Arial'; g.textAlign = 'center'; g.fillText('MILK', W / 2, 74); }) })); lbl.position.set(0, 0.5, 0.215); milk.add(lbl); milk.position.set(0.75, 0, -0.1); fIn.add(milk);
  const jar = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.3, 0.8, 16), mat(0xff8a3a, { transparent: true, opacity: 0.85, roughness: 0.2 })); jar.position.set(1.2, 0.4, 0.15); fIn.add(jar);
  const lettuce = new THREE.Mesh(new THREE.SphereGeometry(0.32, 12, 10), mat(0x7ac85a, { roughness: 0.9 })); lettuce.position.set(-1.35, 0.3, -0.5); fIn.add(lettuce); }
const fLight = new THREE.PointLight(0x8ac8ff, 2.2, 6, 1.5); fLight.position.set(FX, 2.6, 0.6); scene.add(fLight);
const eyesG = new THREE.Group(); const lids = []; for (const s of [-1, 1]) { const w = new THREE.Mesh(new THREE.SphereGeometry(0.075, 14, 10), new THREE.MeshBasicMaterial({ color: 0xf4f8ff })); w.position.set(s * 0.13, 0, 0); eyesG.add(w); const p = new THREE.Mesh(new THREE.SphereGeometry(0.035, 10, 8), new THREE.MeshBasicMaterial({ color: 0x101018 })); p.position.set(s * 0.13 - 0.025, 0, 0.055); eyesG.add(p); lids.push(w, p); }
eyesG.position.set(FX + 0.95, 1.55, -1.05); scene.add(eyesG);
const fridgeLife = [motes(70, { x0: FX - 1.5, x1: FX + 1.5, y0: 0.2, y1: 2.6, z0: -1.4, z1: 1 }, 0xcfe8ff, 0.03, 11)]; fridgeLife.forEach(o => scene.add(o));

// ================= THE PARK (x 4000) =================
const PX = 4000; const park = ground(90, 90, 'grass', 0x4a8a3a, 0x3a7a2a); park.position.set(PX, 0, -10); scene.add(park);
const pathM = new THREE.Mesh(new THREE.PlaneGeometry(3, 40), new THREE.MeshStandardMaterial({ map: (() => { const t = txt(128, 512, (g, W, H) => { g.fillStyle = '#c8b090'; g.fillRect(0, 0, W, H); for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(90,70,50,${hash(i) * 0.25})`; g.fillRect(hash(i + 1) * W, hash(i + 2) * H, 3, 3); } }); return t; })(), roughness: 1 })); pathM.rotation.x = -Math.PI / 2; pathM.position.set(PX, 0.02, -4); scene.add(pathM);
scene.add(treeWall({ center: v3(PX, 0, -6), radius: 24, rows: 2, seed: 9, gaps: [{ a: 0, w: 0.9 }] }));
for (const [x, z, s] of [[-7, -12, 5], [6.5, -13, 6], [-9, -3, 7], [9, -2, 8], [-4, -17, 9], [4, -18, 10]]) { const tr = treeRound(s, 1.2); tr.position.set(PX + x, 0, z); scene.add(tr); }
const pedestal = new THREE.Group(); box(1.5, 1.3, 1.5, stoneM, 0, 0.65, 0, pedestal); box(1.8, 0.15, 1.8, stoneM, 0, 1.36, 0, pedestal); box(1.8, 0.15, 1.8, stoneM, 0, 0.07, 0, pedestal);
const plaque = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 0.38), new THREE.MeshStandardMaterial({ metalness: 0.6, roughness: 0.35, map: txt(360, 114, (g, W, H) => { g.fillStyle = '#b8902a'; g.fillRect(0, 0, W, H); g.strokeStyle = '#6a4a10'; g.lineWidth = 6; g.strokeRect(6, 6, W - 12, H - 12); g.fillStyle = '#3a2808'; g.font = 'bold 40px Georgia'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('TOTALLY A STATUE', W / 2, H / 2 + 2); }) })); plaque.position.set(0, 0.8, 0.76); pedestal.add(plaque);
pedestal.position.set(PX, 0, -5); scene.add(pedestal);
const parkBench = bench(1.8); parkBench.position.set(PX + 3.2, 0, -3); parkBench.rotation.y = -0.6; parkBench.scale.setScalar(1.3); scene.add(parkBench);
const parkLife = [birds(6, v3(PX, 18, -25), 12, 5), butterflies(4, v3(PX - 2, 1.4, -3), 2.5), leaves(40, { x0: PX - 10, x1: PX + 10, y0: 0.5, y1: 7, z0: -14, z1: 4 }, undefined, 4), motes(100, { x0: PX - 8, x1: PX + 8, y0: 0.5, y1: 5, z0: -10, z1: 3 }, 0xfff8d0, 0.04, 6)];
parkLife.forEach(o => scene.add(o));
const pigeon = bird({ kind: 'songbird', color: 0x8a8a98, belly: 0xc0c0cc, size: 0.34, seed: 6 }); scene.add(pigeon);

// ================= CAKE FLASHBACK (x 6000, sepia) =================
const CX = 6000; const party = buildRoom('living', { w: 12, d: 10, seed: 8 }); party.group.position.set(CX, 0, 0); scene.add(party.group);
const cake = new THREE.Group(); { const t1 = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.5, 0.32, 24), mat(0xf8e0f0, { roughness: 0.5 })); t1.position.y = 0.96; cake.add(t1); const t2 = new THREE.Mesh(new THREE.CylinderGeometry(0.34, 0.34, 0.26, 24), mat(0xffc8e0, { roughness: 0.5 })); t2.position.y = 1.25; cake.add(t2);
  for (let i = 0; i < 5; i++) { const c = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.16, 6), mat(0x6ac0ff)); const a = i * 1.25; c.position.set(Math.cos(a) * 0.2, 1.46, Math.sin(a) * 0.2); cake.add(c); } }
cake.position.set(CX, 0, 0.5); scene.add(cake);
const splat = new THREE.Group(); for (let i = 0; i < 9; i++) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.07 + hash(i) * 0.06, 10, 8), mat(0xffe0f0, { roughness: 0.4 })); b.position.set((hash(i + 3) - 0.5) * 0.5, (hash(i + 6) - 0.5) * 0.45, 0.28); splat.add(b); } scene.add(splat);
const balloons = [0xff5a7a, 0x5ac8ff, 0xffd23a, 0x8aff7a].map((c, i) => { const b = new THREE.Mesh(new THREE.SphereGeometry(0.32, 16, 12), mat(c, { roughness: 0.25 })); b.scale.y = 1.2; b.position.set(CX - 2.5 + i * 1.7, 3.3 + hash(i) * 0.5, -3.5); scene.add(b); return b; });
const partyLife = [motes(60, { x0: CX - 4, x1: CX + 4, y0: 0.5, y1: 4, z0: -3, z1: 3 }, 0xfff0d0, 0.04, 12)]; partyLife.forEach(o => scene.add(o));

// ================= CAST =================
const mk = (name, o) => { const a = makeBlockAvatar({ shoes: 0xf4f4f4, elbows: true, ...o }); a.name = name; a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x * 0.5)); scene.add(a); rimShade(a); return a; };
const milo = mk('Milo', { seed: 501, scale: 0.3, skin: 0xf2d0b0, shirt: 'jacket', color: 0x2a9a6a, sleeve: 0x2a9a6a, pants: 0x2a3a5a, hair: { style: 'swoop', color: 0x6a3a1a }, face: {} });
const statue = mk('Statue Milo', { seed: 501, scale: 0.3, skin: 0xa8a8a8, shirt: 'jacket', color: 0x9a9a9a, sleeve: 0x9a9a9a, pants: 0x8a8a8a, shoes: 0x8a8a8a, hair: { style: 'swoop', color: 0x909090 }, face: {} });
const rosa = mk('Grandma Rosa', { seed: 502, scale: 0.34, skin: 0xf0d0b8, shirt: 'coat', color: 0xd8705a, sleeve: 0xd8705a, pants: 0x5a4a6a, hair: { style: 'bun', color: 0xeeeeee }, glasses: 'round', face: { lashes: true } });
const bea = mk('Mayor Bea', { seed: 503, scale: 0.4, skin: 0x8a5a3a, shirt: 'suit', color: 0xe84a8a, sleeve: 0xe84a8a, pants: 0x2a2a3a, stripe: 0xffd23a, hair: { style: 'bob', color: 0x1a1a1a }, face: { lashes: true } });
// Rosa's blanket (scenes 9-10): a plaid wrap over her shoulders, frost in her hair
const blanket = new THREE.Mesh(new THREE.CylinderGeometry(1.1, 1.4, 2.3, 18, 1, true, -2.6, 5.2), new THREE.MeshStandardMaterial({ side: THREE.DoubleSide, roughness: 1, map: txt(256, 256, (g, W, H) => { g.fillStyle = '#5a7ad8'; g.fillRect(0, 0, W, H); g.globalAlpha = 0.5; for (let i = 0; i < W; i += 48) { g.fillStyle = '#f4f0e8'; g.fillRect(i, 0, 14, H); g.fillRect(0, i, W, 14); g.fillStyle = '#2a3a8a'; g.fillRect(i + 24, 0, 8, H); g.fillRect(0, i + 24, W, 8); } }) }));
blanket.position.set(0, 2.75, 0); blanket.castShadow = true; rosa.add(blanket);
const frostHair = new THREE.Group(); for (let i = 0; i < 12; i++) { const f = new THREE.Mesh(new THREE.SphereGeometry(0.16 + hash(i) * 0.1, 8, 6), new THREE.MeshStandardMaterial({ color: 0xeaf8ff, emissive: 0x6a9ac8, emissiveIntensity: 0.4, roughness: 0.2 })); f.position.set((hash(i + 1) - 0.5) * 1.6, 5.4 + hash(i + 2) * 0.5, (hash(i + 3) - 0.5) * 1.4); frostHair.add(f); } rosa.add(frostHair);
const LOOKS = [['tee', 0x3a6ad8, 'curly', 0x2a1a10], ['tee', 0xd83a3a, 'ponytail', 0x8a4a1a], ['jacket', 0xffd23a, 'slick', 0x1a1a1a], ['coat', 0x8a5ad8, 'bob', 0xd8b060], ['tee', 0x3ab07a, 'pixie', 0x2a1a10], ['tunic', 0xff8a3a, 'bun', 0x4a2a1a],
  ['tee', 0xff6ab0, 'swoop', 0xd8b060], ['puffer', 0x3ac8d8, 'curly', 0x1a1a1a], ['tee', 0xf4f4f4, 'slick', 0x6a3a1a], ['jacket', 0x6a4a2a, 'ponytail', 0x1a1a1a], ['tee', 0xb8e04a, 'bob', 0x8a4a1a], ['coat', 0x2a4a8a, 'pixie', 0xeeeeee]];
const SKINS = [0xf2d0b0, 0x8a5a3a, 0xc8946a, 0xf0d0b8, 0x5a3a2a, 0xe0b890];
const crowd = LOOKS.map(([sh, c, hs, hc], i) => mk('Dancer ' + i, { seed: 600 + i, scale: 0.33 + (i % 4) * 0.02, skin: SKINS[i % 6], shirt: sh, color: c, sleeve: c, pants: [0x2a2a3a, 0x3a4a6a, 0x5a3a2a][i % 3], hair: { style: hs, color: hc }, glasses: i === 3 ? 'round' : i === 7 ? 'sunglasses' : undefined, face: { lashes: i % 2 === 1 } }));
const cop = mk('Officer', { seed: 620, scale: 0.4, skin: 0xc8946a, shirt: 'uniform', color: 0x2a3a6a, sleeve: 0x2a3a6a, pants: 0x1a1a2a, hat: 'cap', hatColor: 0x1a2a4a, glasses: 'sunglasses', face: { mustache: true } });
const baker = mk('Baker', { seed: 621, scale: 0.42, skin: 0xf0d0b8, shirt: 'tee', color: 0xf8f8f8, sleeve: 0xf8f8f8, pants: 0x3a3a4a, hat: 'cap', hatColor: 0xffffff, face: { mustache: true } });
const toddler = mk('Toddler', { seed: 622, scale: 0.19, skin: 0xe0b890, shirt: 'tee', color: 0xffd23a, sleeve: 0xffd23a, pants: 0x6ab0ff, hair: { style: 'curly', color: 0x2a1a10 }, face: {} });
const EXTRA = [cop, baker, toddler]; const ALL = [milo, statue, rosa, bea, ...crowd, ...EXTRA];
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

// ================= TOOLS =================
const lens = addLens(stage);
const end = endCard({ t0: ve('q') - 0.1, teaser: 'Comment DANCE 🕺 or FRIDGE 🧊', cta: 'FOLLOW', share: 'Tag the friend who never dances' });
const T = storyTools(stage, TL, { M: [milo], R: [rosa], B: [bea] }); const { put, act, headP } = T;
const HL = roleHL({ gold: /milo|grandma/i, key: /dance[sd]?|dancing|song|fries|frita|fritas|papa|papas|viernes|tres/i, red: /except|everyone|statue|carpet|fridge|cake|stopped|dare/i, green: /safe|once|okay/i });
const CUTS = [['zoomBlur', ST.DANCE1 - 0.05], ['whip', vs('except') - 0.1], ['flash', ST.CAKE2[0] - 0.08, { half: 0.12 }], ['flash', ST.CAKE2[1] + 0.1, { half: 0.12 }], ['dip', vs('friday') - 0.25, { half: 0.22 }], ['whip', ST.DIVE3 + 0.3],
  ['dip', vs('statue') - 0.25, { half: 0.22 }], ['zoomBlur', ST.LAND4 - 0.05], ['whip', vs('dare') - 0.08], ['dip', vs('carpet') - 0.2, { half: 0.2 }], ['whip', ST.UNROLL5 - 0.05], ['dip', vs('kept') - 0.2, { half: 0.2 }],
  ['whip', ST.TURN6 - 0.06], ['dip', vs('once') - 0.9, { half: 0.25 }], ['zoomBlur', vs('song5') - 0.05], ['whip', ST.WOBBLE8 - 0.06], ['zoomBlur', ST.FREEZE9 - 0.04], ['whip', ST.FRIDGE9 - 0.4], ['zoomBlur', ST.GRANDMA9 - 0.04], ['whip', vs('song7') + 0.2]];
const cut = cuts(stage.renderer.domElement, CUTS);
const mix = (...ps) => ps.reduce((a, p) => { for (const k in p) a[k] = (a[k] || 0) + (p[k] || 0); return a; }, {});
const cuCam = (av, o = {}) => { const h = headP(av), k = av.scale.x / 0.4, yaw = av.rotation.y + (o.dir ?? 0), d = (o.d ?? 4.6) * k; return { cam: h.clone().add(v3(Math.sin(yaw) * d, (o.h ?? 0.15) * k, Math.cos(yaw) * d)), look: h.clone().add(v3(0, (o.ly ?? -0.45) * k, 0)), fov: o.fov ?? 36, raw: true }; };
const K = (cam, look, fov = 48) => ({ cam, look, fov, raw: true });
const STICK = (id, text, t0, o = {}) => T.S(id, text, null, t0, { x: o.x ?? 540, y: o.y ?? 450, dur: o.dur ?? 1.3, size: o.size ?? 82, color: o.color ?? '#ffd24a', rot: o.rot ?? -5, anim: 'auto' });
const hideAll = () => { ALL.forEach(a => { a.visible = false; a.rotation.set(0, 0, 0); a.scale.y = a.scale.x; }); blanket.visible = frostHair.visible = false; pup.visible = false; pigeon.visible = false; fry.visible = false; sparkle.visible = false;
  rugFlat.visible = rugRoll.visible = rugEnd.visible = false; podium.visible = mic.visible = false; splat.visible = false; eyesG.visible = false; confetti.visible = false; frost.visible = false; };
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

window.renderAt = function (t) {
  T.begin(t); hideAll(); end.update(t);
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1];
  let C, mood = 'bright', sky = 'day', lo = { t, grain: 0.03, ca: 0.2 }, inside = false, where = 'square', shake = null, sty = 'none', styAmt = 0, lift, camFill;
  const u = clamp((t - sc.start) / (sc.end - sc.start));
  switch (sc.id) {
    case 1: { // HOOK: the square, the song starts, everyone dances — except Milo
      if (t < ST.DANCE1) { crowdAt(t, 'still'); put(milo, 3.2, -2.2, -0.4, 0); act(milo, 'flat', mix(CROSS, bodyLife(t, 1)), 0.3); dancePup(t, -2, -3.5, 0.8, 0);
        C = K(v3(lerp(-6, -2, E.inOut(u * 6)), lerp(9, 5, E.inOut(clamp(t / 1.8))), 12 - t), v3(0, 2, -9), 52); }
      else if (t < vs('everyone2') - 0.06) { crowdAt(t, 'dance'); dancePup(t, -2, -3.5, 0.8); put(milo, 3.2, -2.2, -0.4, 0); act(milo, 'flat', mix(CROSS, bodyLife(t, 1)), 0.3);
        const k = clamp((t - ST.DANCE1) / (vs('everyone2') - ST.DANCE1));
        if (t < ST.DANCE1 + 2.6) C = K(v3(-1 + k * 3, 3.2, 3.5), v3(0, 1.4, -9), 50);
        else if (t < ST.DANCE1 + 4.6) C = K(v3(cop.position.x + 1.2, 2.0, cop.position.z + 3.4), v3(cop.position.x, 1.6, cop.position.z), 40);
        else if (t < ST.DANCE1 + 6.4) C = K(v3(baker.position.x - 1.6, 2.1, baker.position.z + 3.5), v3(baker.position.x, 1.7, baker.position.z), 42);
        else C = K(v3(-3, 4.5, 6.5), v3(-1, 1.2, -8), 50);
        STICK('everyone', 'EVERYONE 🕺', vs('everyone') + 0.1, { color: '#ffd24a', size: 84 }); }
      else if (t < vs('except') - 0.1) { crowdAt(t, 'dance'); dancePup(t, toddler.position.x - 1.3, toddler.position.z - 1.4, 0.6); put(milo, 3.2, -2.2, -0.4, 0); act(milo, 'flat', CROSS, 0.3);
        C = K(v3(toddler.position.x + 0.5, 1.0, toddler.position.z + 2.6), v3(toddler.position.x + 0.4, 0.6, toddler.position.z), 44); STICK('baby', 'EVEN THE DOG', vs('everyone2') + 0.25, { size: 70, color: '#ffffff', dur: 1 }); }
      else { crowdAt(t, 'dance'); put(milo, 3.2, -2.2, -0.4, 0); act(milo, 'flat', mix(CROSS, { headY: 0.15 }), 0.2); C = cuCam(milo, { dir: 0.15, d: 5.2, ly: -0.45 }); STICK('nope', '❌ NOPE', vs('except') + 0.35, { color: '#ff4a3a', size: 84, x: 760, y: 420 }); }
      break; }
    case 2: { // the rule + "the cake" (sepia flashback)
      if (t < ST.CAKE2[0]) { crowdAt(t, 'still'); put(milo, 3.2, -2.2, -0.2, 0); act(milo, t > vs('dont') ? 'stern' : 'flat', mix(CROSS, talkBeats(t, VO.dont), t > vs('dont') + 0.9 ? { headX: 0.12, headY: -0.2 } : {}), 0.3);
        if (t < vs('dont') - 0.1) { C = K(v3(-4, 3.0, 4), v3(0, 1.4, -8), 48); STICK('rule', 'UNTIL THE LAST WORD', vs('rule') + 1.3, { size: 66, color: '#46d6e0' }); }
        else C = cuCam(milo, { dir: 0.2, d: 5.0, ly: -0.45 }); }
      else if (t < ST.CAKE2[1]) { where = 'party'; inside = true; sty = 'sepia'; styAmt = 1; lo.grain = 0.08;
        const f = clamp((t - ST.CAKE2[0]) / (ST.SPLAT2 - ST.CAKE2[0])); put(milo, CX, -0.75, 0, 0);
        act(milo, t < ST.SPLAT2 ? 'scared' : 'blank', t < ST.SPLAT2 ? { ...BAD(t * 1.4), bodyX: f * 0.9, legL: -0.4 } : { bodyX: 0.95, armLz: -1.3, armRz: 1.3 }, 0);
        if (t >= ST.SPLAT2) { splat.visible = true; splat.position.copy(headP(milo)).add(v3(0, -0.05, 0.05)); }
        crowd.slice(0, 3).forEach((a, i) => { put(a, CX - 2.0 + i * 2.0, -2.2 + (i === 1 ? -0.6 : 0), 0, 0); act(a, t > ST.SPLAT2 ? 'surprise' : 'beam', t > ST.SPLAT2 ? { armLx: -1.9, armRx: -1.9, elbowLx: -1.6, elbowRx: -1.6 } : DANCE(t, i), 0.5); });
        C = K(v3(CX + 2.7, 1.5, 1.6), v3(CX, 1.05, -0.3), 44); STICK('yr', 'BIRTHDAY, AGE 7', ST.CAKE2[0] + 0.05, { size: 60, color: '#ffffff', dur: 2.6, y: 330, rot: 0 }); STICK('splat', 'SPLAT 🎂', ST.SPLAT2 + 0.05, { size: 92, color: '#ff8ab8' }); }
      else { crowdAt(t, 'still'); put(milo, 3.2, -2.2, -0.2, 0); act(milo, 'sad', mix(CROSS, { headX: 0.18 }), 0.2); C = K(v3(4.6, 1.9, 1.6), v3(3.2, 1.25, -2.2), 40); }
      break; }
    case 3: { // Grandma's kitchen: dive into the fridge — inside: "Safe." — a second pair of eyes
      const door = fridgeK.userData.door;
      if (t < ST.SHUT3 + 0.25) { where = 'kitchen'; inside = true;
        const run = clamp((t - (sc.start + 0.6)) / (ST.DIVE3 - sc.start - 0.6)); const x = lerp(KX + 4.2, KX - 4.5, E.inOut(run)), z = lerp(-1.8, -3.1, E.inOut(run));
        const open = t < ST.DIVE3 - 0.5 ? 0 : t < ST.DIVE3 ? (t - ST.DIVE3 + 0.5) / 0.5 : 1 - clamp((t - ST.DIVE3 - 0.1) / (ST.SHUT3 - ST.DIVE3 - 0.1)); door.rotation.y = -1.9 * E.out(clamp(open));
        if (t < ST.DIVE3 + 0.15) { put(milo, x, z, Math.atan2(KX - 4.5 - x, -3.4 - z), 0); act(milo, 'scared', { armLz: -0.6, armRz: 0.6, armLx: Math.sin(t * 14) * 1.0, armRx: -Math.sin(t * 14) * 1.0, legL: Math.sin(t * 14) * 0.7, legR: -Math.sin(t * 14) * 0.7, bodyX: 0.25 }, 0.3); }
        C = K(v3(KX + 1.2, 3.1, 4.2), v3(KX - 2.4, 1.1, -3.0), 50); STICK('fri', 'FRIDAY · 3:00 PM', sc.start + 0.3, { size: 64, color: '#ffffff', dur: 2.2, y: 330, rot: 0 }); }
      else { where = 'fridge'; inside = true; mood = 'night'; door.rotation.y = 0;
        put(milo, FX - 0.35, -0.2, 0.15, 0); act(milo, t > vs('safe') - 0.2 ? 'smug' : 'worried', mix(T.SIT, { legL: -1.9, legR: -1.9, armLx: -1.3, armRx: -1.3, elbowLx: -1.1, elbowRx: -1.1, headX: 0.05 }, talkBeats(t, VO.safe)), 0.15); milo.position.y = T.sitY(milo, 0.1);
        const k = clamp((t - ST.SHUT3) / (sc.end - ST.SHUT3));
        C = K(v3(FX + 0.4 - k * 0.3, 1.6, 3.5 - k * 0.6), v3(FX + 0.25, 1.1, -0.5), 44);
        eyesG.visible = t > ST.EYES3 - 0.5; if (eyesG.visible) { const b = Math.abs(t - ST.EYES3) < 0.09 || Math.abs(t - ST.EYES3 - 0.55) < 0.07 ? 0.1 : 1; eyesG.scale.set(1, b, 1); }
        if (t < vs('safe')) STICK('mm', '♪ muffled papas fritas ♪', ST.SHUT3 + 0.6, { size: 54, color: '#bfe2ff', dur: 3.6, y: 330, rot: 0 }); lift = 1.0; camFill = 1.5; }
      break; }
    case 4: { // the park: Milo the statue, the pigeon dances on his head
      where = 'park';
      put(statue, PX, -5, 0, 1.44); const glance = t > vs('dare') - 0.2 && t < ve('pigeon') ? 1 : 0;
      act(statue, glance ? 'angry' : 'flat', { armRx: -1.2, armLx: 0.15, elbowRx: -1.6, armRz: 0.2, headX: 0.12, headY: glance * -0.2, headZ: glance * 0.1 }, 0); statue.userData.P.head.rotation.x = glance ? -0.25 : 0.12;
      const dancersHere = crowd.slice(0, 8); if (t > vs('song3')) dancersHere.forEach((a, i) => { const ang = -2.2 + i * 0.63; put(a, PX + Math.sin(ang) * 4.2, -5 - Math.cos(ang) * 3.2 + 1.2, -ang * 0.4, 0); act(a, ['beam', 'laugh', 'grin'][i % 3], DANCE(t, i), 0.6); });
      pigeon.visible = t > ST.PIGEON4 - 0.6; const top = headP(statue).add(v3(0, 0.55, 0));
      if (pigeon.visible) { const f = clamp((t - ST.PIGEON4 + 0.6) / (ST.LAND4 - ST.PIGEON4 + 0.6)); const p = t < ST.LAND4 ? v3(lerp(PX + 6, top.x, E.out(f)), lerp(6, top.y, E.out(f)) + Math.sin(f * 3.14) * 0.8, lerp(-9, top.z, f)) : top.clone();
        const dance = t > ST.LAND4 && t < ve('song3') + 0.4; pigeon.userData.update(t, p, t < ST.LAND4 ? -1.6 : 0.2 + (dance ? Math.sin(t * 7) * 0.6 : 0), 0, t < ST.LAND4 ? 'fly' : 'perch', 1);
        if (dance) { pigeon.position.y += Math.abs(Math.sin(t * 7)) * 0.12; pigeon.rotation.z = Math.sin(t * 3.5) * 0.3; } }
      if (t < ST.PIGEON4 - 0.3) C = K(v3(PX + 2.4, 2.4 + u * 0.4, 3.2), v3(PX, 1.9, -5), 46);
      else if (t < ST.LAND4 + 2.8) C = K(v3(PX + 1.6, 2.9, -2.4), v3(PX, top.y - 0.25, -5), 40);
      else if (t < vs('dare') - 0.08) C = K(v3(PX - 3.6, 2.6, 2.6), v3(PX, 2.0, -5.2), 46);
      else C = K(v3(PX + 0.8, top.y + 0.1, -2.5), v3(PX, top.y - 0.2, -5), 40);
      if (t > ST.LAND4 + 0.3) STICK('pg', '🐦 PIGEON GOT MOVES', ST.LAND4 + 0.5, { size: 62, color: '#ffffff', dur: 1.8 });
      STICK('stat', 'TOTALLY A STATUE ✅', vs('statue') + 0.9, { size: 58, color: '#ffd24a', dur: 1.6 });
      break; }
    case 5: { // the carpet → "A dance floor!" → unroll, Milo spins out
      const RX = 0.5, RZ = -6.2; const unroll = clamp((t - ST.UNROLL5) / (ST.OUT5 - ST.UNROLL5));
      rugRoll.visible = unroll < 1; rugEnd.visible = unroll < 1; rugFlat.visible = t > ST.UNROLL5;
      const rr = lerp(0.5, 0.12, unroll), rz = RZ - 2.5 + unroll * 5; rugRoll.scale.set(rr / 0.5, 1, rr / 0.5); rugRoll.position.set(RX, rr, rz); rugRoll.rotation.set(unroll * 14, 0, Math.PI / 2);
      if (t < ST.UNROLL5) { rugRoll.position.x += Math.sin(t * 13) * 0.02 * (t > vs('floor') ? 0 : 1); rugRoll.rotation.x = Math.sin(t * 9) * 0.06; }
      rugEnd.position.set(RX + 1.31, rr, rz); rugEnd.rotation.set(0, Math.PI / 2, 0); rugEnd.scale.setScalar(rr / 0.5);
      rugFlat.scale.set(1, Math.max(0.01, unroll), 1); rugFlat.position.set(RX, 0.03, RZ - 2.5 + unroll * 2.5);
      const RING = { ring: [RX, RZ - 2.8], r: 6.2, face: [RX, RZ - 2] }; if (t < vs('floor') - 0.1) { crowdAt(t, 'still', RING); C = K(v3(RX + 0.9, 1.3, RZ + 2.2), v3(RX, 0.5, RZ - 2.4), 44); STICK('rug', '(definitely just a carpet)', vs('carpet') + 0.6, { size: 54, color: '#ffffff', dur: 1.8, rot: 0 }); }
      else { put(bea, RX + 2.0, RZ - 1.2, -1.1, 0); act(bea, t < ST.UNROLL5 ? 'beam' : 'laugh', mix(t < ST.UNROLL5 ? { armLz: -2.3, armRz: 2.3 } : DANCE(t, 1), talkBeats(t, VO.floor)), 0.6);
        if (t < ST.UNROLL5) { crowdAt(t, 'still', RING); C = cuCam(bea, { dir: 0.5, d: 5.0, ly: -0.35 }); }
        else { crowdAt(t, t > vs('song4') ? 'dance' : 'still', RING); const sp = clamp((t - ST.UNROLL5 - 0.15) / (ST.OUT5 - ST.UNROLL5 + 0.3)); put(milo, RX, RZ - 2.5 + sp * 3.6, sp * 18, 0);
          act(milo, sp < 1 ? 'surprise' : 'confused', sp < 1 ? { armLz: -1.5, armRz: 1.5, legL: 0.3 } : { headZ: Math.sin(t * 6) * 0.3, bodyZ: Math.sin(t * 5) * 0.12, ...CROSS }, 0.2); if (sp >= 1) milo.rotation.y = Math.sin(t * 3) * 0.25;
          C = t < ST.OUT5 + 0.3 ? K(v3(RX + 3.2, 2.2, RZ + 3.0), v3(RX, 0.9, RZ - 1.0), 48) : K(v3(RX + 0.3, 1.9, RZ + 3.6), v3(RX, 1.2, RZ + 0.3), 42);
          if (t > ST.OUT5) STICK('dz', '😵‍💫 STILL NOT DANCING', ST.OUT5 + 0.4, { size: 60, color: '#ffd24a', dur: 2.2 }); } }
      break; }
    case 6: { // the song kept coming back · the mayor's rule · the town turns to Milo
      if (t < ST.MONTAGE6[0]) { crowdAt(t, 'dance'); C = K(v3(4.5, 5.5, 5), v3(-1, 1.0, -8), 50); STICK('clk', '⏰ EVERY FRIDAY', vs('kept') + 0.8, { size: 66, color: '#ffffff' }); }
      else if (t < vs('stops') - 0.08) { crowdAt(t, 'tired'); const n = Math.min(3, Math.floor((t - ST.MONTAGE6[0]) / 0.75)); const lab = ['1 PM', '2 PM', '3 AM', '4 AM'][n];
        const who = [cop, baker, crowd[4], crowd[9]][n]; C = K(v3(who.position.x + 1.1, 1.9, who.position.z + 3.0), v3(who.position.x, who.position.y + 1.4, who.position.z), 40); T.S('hr', '⏰ ' + lab, null, ST.MONTAGE6[0] + n * 0.75, { x: 540, y: 420, size: 88, color: n > 1 ? '#ff4a3a' : '#ffffff', dur: 0.75, rot: -4, anim: 'auto' }); }
      else { const turn = clamp((t - ST.TURN6) / 1.1); podium.visible = mic.visible = true; podium.position.set(-1.5, 0, -11.6); mic.position.set(-2.3, 1.4, -11.3);
        put(bea, -1.5, -11.6, 0, 1.4); act(bea, t > ST.TURN6 ? 'smug' : 'stern', mix(talkBeats(t, VO.stops), t > ST.TURN6 ? { armRx: -1.4, armRz: 0.4, headY: -0.5 * turn } : {}), 0.4);
        crowdAt(t, 'tired', { skip: [] }); if (t > ST.TURN6) [...crowd, cop, baker, toddler].forEach(a => { const y0 = a.rotation.y, want = Math.atan2(4.2 - a.position.x, 0.2 - a.position.z); a.rotation.y = lerp(y0, want, E.inOut(turn)); act(a, 'stern', { headX: 0.05 }, 0.05); });
        put(milo, 4.2, 0.2, Math.PI + 0.35, 0); act(milo, t > vs('hi') - 0.3 ? 'worried' : 'flat', mix(talkBeats(t, VO.hi), t > vs('hi') ? { armRz: 1.9, elbowRz: 0.6, armRx: -0.3 } : CROSS), 0.2); milo.rotation.y = t > ST.TURN6 + 0.6 ? Math.PI + 0.35 - turn * 0.25 : Math.PI + 0.35;
        if (t < ST.TURN6) { C = cuCam(bea, { dir: 0.1, d: 5.6, ly: -0.2 }); STICK('once', 'EVERYONE. ONCE.', vs('stops') + 3.2, { size: 70, color: '#ff4a3a', dur: 2.0 }); }
        else if (t < vs('hi') - 0.6) C = K(v3(6.6, 2.6, 4.6), v3(0, 1.2, -6), 46);
        else { milo.rotation.y = 0.2; C = cuCam(milo, { dir: 0.0, d: 4.2, ly: -0.55 }); } }
      break; }
    case 7: { // the porch: Grandma Rosa, the crispiest fry, "Just once, kid."
      mood = 'golden'; sky = 'gold'; lo.focusOn = headP(milo);
      put(rosa, -8.4, -13.95, -0.25, T.sitY(rosa, 0.66)); put(milo, -9.6, -13.95, 0.3, T.sitY(milo, 0.66));
      const give = clamp((t - ST.FRY7) / 0.7), take = t > ST.BITE7 - 0.6;
      act(rosa, t > vs('once') ? 'smile' : 'happy', mix(T.SIT, talkBeats(t, VO.once), lookAt(rosa, headP(milo), { maxX: 0.12 }), !take ? { armRx: -0.4 - give * 0.9, armRz: -0.1, elbowRx: -0.4 } : {}), 0.3);
      act(milo, t > vs('onedance') - 0.2 ? 'determined' : t > ST.BITE7 ? 'happy' : 'sad', mix(T.SIT, talkBeats(t, VO.onedance), t < vs('onedance') ? lookAt(milo, t > ST.FRY7 ? fry.getWorldPosition(v3(0, 0, 0)) : headP(rosa), { maxX: 0.15 }) : {}, take ? { armRx: -1.7, elbowRx: -1.4, armRz: -0.2 } : { armLx: -0.4, armRx: -0.4 }), 0.3);
      if (t > ST.FRY7 && t < ST.BITE7 + 0.25) { fry.visible = true; grip(take ? milo : rosa, fry, { hand: 'R', size: 0.9 }); fry.scale.y = 1; }
      else if (t >= ST.BITE7 + 0.25) { fry.visible = true; grip(milo, fry, { hand: 'R', size: 0.9 }); fry.scale.y = 0.5; }
      if (t > ST.FRY7 && t < ST.BITE7) { sparkle.visible = true; fry.updateMatrixWorld(true); sparkle.position.copy(fry.getWorldPosition(v3(0, 0, 0))).add(v3(0, 0.15, 0.1)); sparkle.quaternion.copy(camera.quaternion); sparkle.scale.setScalar(0.8 + Math.sin(t * 9) * 0.2); }
      if (t < ST.FRY7) C = K(v3(-6.2, 1.8, -9.6), v3(-9.0, 1.2, -14.0), 42);
      else if (t < vs('once') - 0.05) C = K(v3(-8.7, 1.35, -12.1), v3(-9.0, 1.15, -14.0), 34);
      else if (t < vs('onedance') - 0.1) C = cuCam(rosa, { dir: -0.25, d: 4.6, ly: -0.5 });
      else C = cuCam(milo, { dir: 0.05, d: 4.0, ly: -0.5 });
      if (t > ST.FRY7 + 0.3 && t < vs('once')) STICK('crisp', '✨ THE CRISPIEST FRY ✨', ST.FRY7 + 0.3, { size: 60, color: '#ffd24a', dur: 1.5 });
      break; }
    case 8: { // the climax: the worst dance in Saltwick history, near-fall into the fryer, the song stops, the cheer
      const MX = 1.0, MZ = -6.5; const done = t > ST.END8;
      crowdAt(t, t > ST.CHEER8 ? 'cheer' : 'watch', { ring: [MX, MZ - 0.6], r: 4.8, face: [MX, MZ] });
      let mx = MX, mz = MZ, tilt = 0, ry = Math.sin(t * 2.1) * 0.5; const w = clamp((t - ST.WOBBLE8) / 1.6);
      if (t > ST.WOBBLE8 - 0.4 && t < ST.WOBBLE8 + 2.0) { const k = Math.sin(clamp((t - ST.WOBBLE8 + 0.4) / 2.4) * Math.PI); mx = lerp(MX, 4.6, k); mz = lerp(MZ, -9.0, k); tilt = Math.sin(w * Math.PI) * 0.55; ry = -0.9; }
      put(milo, mx, mz, ry, 0); milo.rotation.z = -tilt;
      act(milo, done ? (t > ST.CHEER8 ? 'beam' : 'surprise') : t > ST.WOBBLE8 - 0.4 && t < ST.WOBBLE8 + 2.0 ? 'scared' : 'determined', done ? { armLz: -2.6, armRz: 2.6, legL: 0.2 } : t > ST.WOBBLE8 - 0.4 && t < ST.WOBBLE8 + 2.0 ? { armLz: -2.2 + Math.sin(t * 22) * 0.9, armRz: 2.2 - Math.sin(t * 22 + 1) * 0.9, legL: 0.5 } : BAD(t), 0.3);
      if (done && t < ST.CHEER8) milo.rotation.y = 0;
      if (t < vs('song5') + 2.2) C = K(v3(MX + 0.6, 1.2, MZ + 3.2), v3(MX, 1.25, MZ), 44);
      else if (t < ST.WOBBLE8 - 0.08) C = K(v3(MX - 3.4, 3.6, MZ + 5.2), v3(MX, 1.0, MZ - 0.6), 48);
      else if (t < ST.WOBBLE8 + 2.0) C = K(v3(4.0, 1.6, -5.0), v3(5.5, 1.2, -9.6), 44);
      else if (t < ST.CHEER8) { milo.rotation.y = 0; C = cuCam(milo, { dir: 0, d: 4.2, ly: -0.5 }); }
      else C = K(v3(MX + 2.2, 2.6, MZ + 5.4), v3(MX, 1.3, MZ - 0.6), 50);
      if (t > ST.WOBBLE8 && t < ST.WOBBLE8 + 1.8) STICK('fryer', 'NOT THE FRYER!!', ST.WOBBLE8 + 0.1, { size: 76, color: '#ff4a3a', dur: 1.6 });
      if (t > vs('song5') + 0.8 && t < ST.WOBBLE8 - 0.2) STICK('worst', 'ROBOT? CHICKEN? BOTH?', vs('song5') + 1.0, { size: 58, color: '#ffffff', dur: 2.2 });
      if (t > ST.CHEER8) STICK('w', '🎉 HE DANCED! 🎉', ST.CHEER8 + 0.1, { size: 80, color: '#7dffa8', dur: 1.8 });
      break; }
    case 9: { // the song AGAIN — freeze — "who ELSE never danced?" — the fridge opens: Grandma!
      if (t < ST.FRIDGE9 - 0.4) { crowdAt(t, t < ST.FREEZE9 ? 'cheer' : 'freeze', { ring: [1.0, -7.1], r: 4.8, face: [1.0, -6.5] }); put(milo, 1.0, -6.5, 0, 0); act(milo, t < ST.FREEZE9 ? 'beam' : t > vs('who') ? 'confused' : 'scared', t < ST.FREEZE9 ? { armLz: -2.6, armRz: 2.6 } : mix({ armLz: -2.4, armRz: 2.4 }, { headY: Math.sin(t * 2.4) * 0.5 }), 0.1);
        if (t < vs('who') - 0.1) C = K(v3(3.4, 2.4, -1.6), v3(1.0, 1.4, -7.0), 46); else C = cuCam(milo, { dir: 0, d: 4.0, ly: -0.5 });
        if (t > ST.FREEZE9 && t < vs('who')) STICK('again', '…AGAIN?!', ST.FREEZE9 + 0.25, { size: 92, color: '#ff4a3a', dur: 2.0 });
        if (t > vs('who') + 0.2) STICK('q9', '🤔', vs('who') + 0.4, { size: 120, x: 790, y: 420, dur: 1.4 }); }
      else if (t < ST.GRANDMA9 - 0.04) { where = 'kitchen'; inside = true; const door = fridgeK.userData.door, o = clamp((t - ST.FRIDGE9) / 0.35); door.rotation.y = -1.95 * E.out(o) + (o >= 1 ? Math.sin((t - ST.FRIDGE9) * 18) * 0.05 * Math.exp(-(t - ST.FRIDGE9) * 3) : 0);
        fridgeK.userData.light.intensity = o * 2.2; frost.visible = t > ST.FRIDGE9; frost.userData.update(t, ST.FRIDGE9);
        const step = clamp((t - vs('coming') - 0.3) / 1.6); put(rosa, KX - 4.5, -4.25 + step * 2.4, 0, 0.12 * (1 - step)); blanket.visible = frostHair.visible = true;
        act(rosa, 'laugh', mix(talkBeats(t, VO.coming), shiver(t, 1.2), { armLx: -0.9, armRx: -0.9, elbowLx: -1.3, elbowRx: -1.3, legL: Math.sin(t * 7) * 0.3 * step, legR: -Math.sin(t * 7) * 0.3 * step }), 0.4);
        if (t < vs('coming') - 0.05) C = K(v3(KX - 3.2, 1.5, 0.6), v3(KX - 4.4, 1.4, -3.9), 46); else C = cuCam(rosa, { dir: 0.15, d: 4.6, ly: -0.5 });
        STICK('frz', '🧊 -18 °C', ST.FRIDGE9 + 0.3, { size: 66, color: '#bfe2ff', dur: 1.6, x: 760, y: 420 }); }
      else { crowdAt(t, 'freeze', { ring: [1.0, -7.1], r: 4.8, face: [1.0, -6.5] }); put(milo, 1.0, -6.5, 0, 0); act(milo, 'surprise', mix({ armLz: -2.6, armRz: 2.6, headX: -0.08 }, talkBeats(t, VO.grandma)), 0.1); C = cuCam(milo, { dir: 0, d: 3.6, ly: -0.5, fov: 34 }); shake = v3(Math.sin(t * 70), Math.cos(t * 63), 0).multiplyScalar(0.025); }
      break; }
    case 10: { // finale: Grandma and Milo dance together, TRES! confetti, the question
      crowdAt(t, 'dance', { ring: [0.5, -7.1], r: 4.8 }); dancePup(t, 2.5, -4.4, -0.4);
      put(milo, 1.3, -6.0, -0.15, 0); act(milo, 'beam', mix(BAD(t * 0.8), { bodyZ: 0 }), 0.5); put(rosa, -0.3, -6.2, 0.2, 0); blanket.visible = frostHair.visible = true; act(rosa, 'laugh', DANCE(t, 2), 0.6);
      confetti.visible = t > ST.TRES10 - 0.05;
      if (t < ST.TRES10 - 0.1) C = K(v3(0.5 + Math.sin(t * 0.4) * 0.5, 1.8, -0.4), v3(0.5, 1.3, -6.1), 50);
      else if (t < vs('q') - 0.2) C = K(v3(2.8, 4.2, 3.0), v3(0.5, 1.2, -6.4), 52);
      else C = K(v3(0.5, 2.2, -0.6), v3(0.5, 1.5, -6.2), 46);
      if (t > ST.TRES10 - 0.1) STICK('tres', '¡TRES! 🍟', ST.TRES10, { size: 110, color: '#ffd24a', dur: 1.4 });
      break; }
  }
  // places
  const out = where === 'square' || where === 'park'; for (const k in SK) SK[k].visible = out && k === sky; stage.sky = out ? SK[sky] : null; sunG.visible = out;
  scene.fog.far = out ? 420 : 4000;
  if (where === 'square') updateAll(squareLife, t); else if (where === 'park') updateAll(parkLife, t); else if (where === 'kitchen') { updateAll(kitchenLife, t); kitchen.update(t); } else if (where === 'fridge') updateAll(fridgeLife, t); else updateAll(partyLife, t);
  if (confetti.visible) { confetti.userData.update(t); const p = confetti.geometry.attributes.position; for (let i = 0; i < p.count; i++) { const d = t - ST.TRES10; p.setY(i, Math.max(0.05, 3 + hash(i) * 5 + d * 2.4 - d * d * 1.3 - hash(i + 9) * d * 1.4)); } p.needsUpdate = true; }
  if (sc.id !== 9 || t < ST.FRIDGE9 - 0.4) { fridgeK.userData.light.intensity = 0; }
  if (sc.id !== 3 && sc.id !== 9) fridgeK.userData.door.rotation.y = 0;
  flashes(t, [ST.TRES10]);
  if (!C) C = K(v3(0, 3, 10), v3(0, 2, -10), 50);
  if (window.COVER) { hideAll(); crowdAt(1.0, 'dance'); put(milo, 1.0, -3.2, 0, 0); act(milo, 'flat', CROSS, 0.1); C = cuCam(milo, { dir: 0.15, d: 5.6, ly: -0.3, fov: 44 }); where = 'square'; }
  if (window.CAMOVR) C = window.CAMOVR(t, C, v3);
  lens.set(lo); const r = T.finish(t, C, { mood, inside, night: 0, HL, shake, sty, styAmt, bloom: where === 'fridge' ? 0.35 : 0.3, lift, camFill }); cut.update(t); return r;
};
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;

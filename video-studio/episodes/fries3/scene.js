// fries3 "The Mayor Who Banned the Song... Secretly Dances to It" — Saltwick story 3 (the user's viral "Viernes de papa frita" series), 2026-12-14. humor: strong.
// Location: Saltwick market square only (from fries1/2: fry stand + fryer, fountain, Rosa's house + porch, ice-cream van, podium, NO PAPAS signs), day / 3 AM night / golden dusk,
//   + a sepia flashback (school fair) in the same square.
// Skill pass: background → makeWorld town + horizonRing + houses (big-worlds, mood-skies day/gold + nightSky moon/stars); life → birds, bunting, smoke, leaves,
//   butterflies, motes, fountain spray, confetti (living-worlds); people → bodyLife/talkBeats/lookAt, fries/radio/trash bag in hands (hand-props grip);
//   comedy → storytime-comedy (deadpan "I'll think about it", held freeze), motion-presets stickers, sepia flashback (motion-graphics-styles, story reason),
//   cuts-and-camera whip/zoomBlur/dip, comeback-engine end card.
const TL = await (await fetch('./timeline.json')).json();
const ST = await (await fetch('./story_times.json')).json();
import * as THREE from 'three';
import { v3, mat, makeSky, sunGlowSprite, treeRound, building, contactShadow, canvasTex, ground } from '../../shared/world_kit.js';
import { horizonRing, nightSky } from '../../shared/sky_kit.js';
import { makeWorld } from '../../shared/city_kit.js';
import { rbox, timberHouse, marketStall, signboard, crate, bench, lantern, cumulus, TEX } from '../../shared/prop_kit.js';
import { smoke, bunting, motes, birds, leaves, butterflies, updateAll } from '../../shared/life_kit.js';
import { bird } from '../../shared/creature_kit.js';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { rimShade } from '../../shared/light_kit.js';
import { lookAt, shiver } from '../../shared/acting_kit.js';
import { E, clamp, lerp, walk, travel } from '../../shared/motion_kit.js';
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

// ================= EXTRAS: ice-cream van, NO PAPAS signs, night sky =================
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
const signs = [[3.6, -3.4, -0.35], [-4.2, -2.6, 0.35], [8.6, -6.4, -0.7]].map(([x, z, r]) => { const g = new THREE.Group(); const post = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 2.0, 8), mat(0x6a4224)); post.position.y = 1.0; g.add(post);
  const b = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 1.0), new THREE.MeshStandardMaterial({ side: THREE.DoubleSide, roughness: 0.7, map: txt(320, 200, (c, W, H) => { c.fillStyle = '#fff'; c.fillRect(0, 0, W, H); c.strokeStyle = '#d81a1a'; c.lineWidth = 16; c.strokeRect(8, 8, W - 16, H - 16); c.fillStyle = '#d81a1a'; c.font = 'bold 54px Arial'; c.textAlign = 'center'; c.fillText('NO', W / 2, 78); c.font = 'bold 48px Arial'; c.fillText('DANCING 🚫', W / 2, 148); }) }));
  b.position.y = 2.1; g.add(b); g.position.set(x, 0, z); g.rotation.y = r; g.userData.ry = r; g.userData.home = v3(x, 0, z); scene.add(g); return g; });
const SKN = makeSky(0x0a1430, 0x2a3a6a, 3000); scene.add(SKN); const ns = nightSky({ seed: 5, moonAz: 0.3, moonEl: 0.35 }); scene.add(ns);

// ================= THE RADIO (Grandma Rosa's) =================
const radio = new THREE.Group(); { box(0.62, 0.36, 0.26, mat(0x9a5a2a, { roughness: 0.45 }), 0, 0.18, 0, radio);
  const gr = new THREE.Mesh(new THREE.PlaneGeometry(0.3, 0.26), new THREE.MeshStandardMaterial({ map: txt(96, 84, (g, W, H) => { g.fillStyle = '#e8d8b0'; g.fillRect(0, 0, W, H); g.fillStyle = '#6a4a2a'; for (let y = 6; y < H; y += 10) for (let x = 6; x < W; x += 10) { g.beginPath(); g.arc(x, y, 2.4, 0, 6.3); g.fill(); } }) })); gr.position.set(-0.12, 0.18, 0.131); radio.add(gr);
  const dial = new THREE.Mesh(new THREE.CircleGeometry(0.07, 18), mat(0xf2e6c0)); dial.position.set(0.19, 0.2, 0.131); radio.add(dial);
  const btn = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 0.04, 12), mat(0xe83a2a)); btn.position.set(0.2, 0.38, 0.02); radio.add(btn); radio.userData.btn = btn;
  const ant = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.55, 6), mat(0xc8c8c8, { metalness: 0.9 })); ant.position.set(-0.22, 0.6, -0.05); ant.rotation.z = 0.5; radio.add(ant);
  const note = new THREE.Mesh(new THREE.PlaneGeometry(0.4, 0.2), new THREE.MeshBasicMaterial({ map: txt(200, 100, (g, W, H) => { g.fillStyle = '#fff59a'; g.fillRect(0, 0, W, H); g.fillStyle = '#d8203a'; g.font = 'bold 26px Arial'; g.textAlign = 'center'; g.fillText('MILO', W / 2, 36); g.fillText('DANCE MIX ♥', W / 2, 74); }) })); note.position.set(0.05, 0.42, 0.06); note.rotation.x = -0.25; radio.add(note); }
radio.position.set(-8, 0, -14); scene.add(radio);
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


// ================= fries3 CAST: Bea's other looks, little Bea + kids (flashback), props =================
const beaRobe = mk('Bea (robe)', { seed: 503, scale: 0.4, skin: 0x8a5a3a, shirt: 'coat', color: 0xffb8d0, sleeve: 0xffb8d0, pants: 0xffb8d0, stripe: 0xffffff, hair: { style: 'bob', color: 0x1a1a1a }, face: { lashes: true } });
const beaDisg = mk('Bea (disguise)', { seed: 503, scale: 0.4, skin: 0x8a5a3a, shirt: 'suit', color: 0xe84a8a, sleeve: 0xe84a8a, pants: 0x2a2a3a, stripe: 0xffd23a, hair: { style: 'bob', color: 0x1a1a1a }, hat: 'cap', hatColor: 0x2a2a2a, glasses: 'sunglasses', face: { lashes: true, mustache: true } });
const kidBea = mk('little Bea', { seed: 540, scale: 0.21, skin: 0x8a5a3a, shirt: 'tunic', color: 0xff8ab8, sleeve: 0xff8ab8, pants: 0xffffff, hair: { style: 'ponytail', color: 0x1a1a1a }, face: { lashes: true } });
const KIDL = [['tee', 0x3a6ad8, 'curly', 0x2a1a10, 0xf2d0b0], ['tee', 0xffd23a, 'pixie', 0x8a4a1a, 0xc8946a], ['jacket', 0x3ab07a, 'slick', 0x1a1a1a, 0xe0b890], ['tee', 0xd83a3a, 'bob', 0xd8b060, 0xf0d0b8], ['puffer', 0x8a5ad8, 'swoop', 0x2a1a10, 0x5a3a2a]];
const kids = KIDL.map(([sh, c, hs, hc, sk], i) => mk('kid ' + i, { seed: 560 + i, scale: 0.2 + (i % 2) * 0.015, skin: sk, shirt: sh, color: c, sleeve: c, pants: 0x3a4a6a, hair: { style: hs, color: hc }, face: {} }));
const trashCan = new THREE.Group(); { const m = mat(0x8a949c, { metalness: 0.5, roughness: 0.5 }); const c = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.36, 1.0, 16), m); c.position.y = 0.5; c.castShadow = true; trashCan.add(c); const lid = new THREE.Mesh(new THREE.CylinderGeometry(0.46, 0.46, 0.08, 16), m); lid.position.y = 1.04; trashCan.add(lid); trashCan.userData.lid = lid; }
trashCan.position.set(-6.6, 0, -13.4); scene.add(trashCan);
const bag = new THREE.Group(); { const b = new THREE.Mesh(new THREE.SphereGeometry(0.22, 12, 10), mat(0x1a1a20, { roughness: 0.35 })); b.scale.y = 1.2; b.position.y = -0.18; bag.add(b); } scene.add(bag);
const speaker = new THREE.Group(); { box(0.4, 0.55, 0.3, mat(0x2a2a32, { roughness: 0.5 }), 0, 0.28, 0, speaker); for (const y of [0.18, 0.4]) { const c = new THREE.Mesh(new THREE.CircleGeometry(0.11, 18), mat(0x101014, { roughness: 0.8 })); c.position.set(0, y, 0.152); speaker.add(c); } const led = new THREE.Mesh(new THREE.SphereGeometry(0.025, 8, 6), new THREE.MeshBasicMaterial({ color: 0x6aff9a })); led.position.set(0.14, 0.5, 0.152); speaker.add(led); }
scene.add(speaker);
const table = crate(0.95, 9); scene.add(table);
const pile = new THREE.Group(); { let k = 0; for (let lay = 0; lay < 4; lay++) { const n = [9, 6, 3, 1][lay]; for (let i = 0; i < n; i++) { const c = fryCone(9, 1.15); const a = i / n * Math.PI * 2 + lay; const r = [0.32, 0.22, 0.12, 0][lay]; c.position.set(Math.cos(a) * r, lay * 0.3, Math.sin(a) * r); c.rotation.set((hash(k) - 0.5) * 0.4, a, (hash(k + 3) - 0.5) * 0.4); pile.add(c); k++; } } } scene.add(pile);
const ALL = [milo, rosa, bea, beaRobe, beaDisg, kidBea, ...kids, ...crowd, ...EXTRA];

// ================= TOOLS =================
const lens = addLens(stage);
const end = endCard({ t0: ve('q') - 0.1, teaser: 'Who dances when nobody is watching? 👇', cta: 'FOLLOW', share: 'Tag the person who dances when nobody watches' });
const T = storyTools(stage, TL, { M: [milo], R: [rosa], B: [bea, beaRobe, beaDisg], C: [baker] }); const { put, act, headP } = T;
const HL = roleHL({ gold: /milo|grandma|bea/i, key: /danc\w*|song|papas?|fritas?|viernes|tres|fries/i, red: /never|banned|not|fine|hates|worse|worst|nothing|rules|lost|laughed/i, green: /good|back|forever|this/i });
const mix = (...ps) => ps.reduce((a, p) => { for (const k in p) a[k] = (a[k] || 0) + (p[k] || 0); return a; }, {});
const cuCam = (av, o = {}) => { const h = headP(av), k = av.scale.x / 0.4, yaw = av.rotation.y + (o.dir ?? 0), d = (o.d ?? 4.6) * k; return { cam: h.clone().add(v3(Math.sin(yaw) * d, (o.h ?? 0.15) * k, Math.cos(yaw) * d)), look: h.clone().add(v3(0, (o.ly ?? -0.45) * k, 0)), fov: o.fov ?? 36, raw: true }; };
const K = (cam, look, fov = 48) => ({ cam, look, fov, raw: true });
const KM = (t, t0, t1, c0, c1, l0, l1, fov = 48) => { const u = E.inOut((t - t0) / Math.max(0.01, t1 - t0)); return { cam: c0.clone().lerp(c1, u), look: l0.clone().lerp(l1, u), fov, raw: true }; };   // slow push / drift inside one shot
const cuPair = (av, o, dNear) => { const a = cuCam(av, o), b = cuCam(av, { ...o, d: dNear }); return [a.cam, b.cam, a.look, b.look, a.fov]; };
const scl = (p, k) => { const o = {}; for (const q in p) o[q] = p[q] * k; return o; };
const turn = (a, b, u) => { const d = ((b - a + Math.PI) % (Math.PI * 2) + Math.PI * 2) % (Math.PI * 2) - Math.PI; return a + d * E.inOut(u); };
// walk from a to b between t0 and t0+dur: distance-driven legs (feet never slide), eased start/stop, then turn to endRy at turnAt (user 2026-12-14: "die sliden")
const GO = (av, t, t0, dur, a, b, endRy, turnAt) => { const dx = b[0] - a[0], dz = b[1] - a[1], L = Math.hypot(dx, dz), d = travel(t, t0, dur, L), u = L ? d / L : 1, ry0 = Math.atan2(dx, dz);
  const ry = endRy == null ? ry0 : turn(ry0, endRy, (t - (turnAt ?? t0 + dur)) / 0.45); put(av, a[0] + dx * u, a[1] + dz * u, ry, 0);
  const moving = t > t0 && t < t0 + dur, amt = moving ? clamp(Math.min(t - t0, t0 + dur - t) / 0.25) : 0; return { pose: walk(d, 2.4 * av.scale.x, amt), moving, done: t >= t0 + dur }; };
const STICK = (id, text, t0, o = {}) => T.S(id, text, null, t0, { x: o.x ?? 540, y: o.y ?? 450, dur: o.dur ?? 1.3, size: o.size ?? 82, color: o.color ?? '#ffd24a', rot: o.rot ?? -5, anim: 'auto' });
const hideAll = () => { ALL.forEach(a => { a.visible = false; a.rotation.set(0, 0, 0); a.scale.y = a.scale.x; }); pup.visible = false; fry.visible = false; phone.visible = false; sparkle.visible = false; podium.visible = mic.visible = false; confetti.visible = false;
  van.visible = false; signs.forEach(s => { s.visible = false; s.rotation.set(0, s.userData.ry, 0); s.position.y = 0; }); bag.visible = speaker.visible = table.visible = pile.visible = false; radio.visible = false; fryStand.rotation.set(0, -0.35, 0); fryStand.position.y = 0; trashCan.userData.lid.position.set(0, 1.04, 0); trashCan.userData.lid.rotation.set(0, 0, 0); };
const DANCE = (t, i) => { const ph = t * 7 + i * 1.3, st = i % 3;
  if (st === 0) return { armLz: -1.2 - Math.sin(ph) * 0.9, armRz: 1.2 + Math.sin(ph + 1) * 0.9, elbowLz: -0.6, elbowRz: 0.6, legL: Math.sin(ph) * 0.3, legR: -Math.sin(ph) * 0.3, headX: Math.abs(Math.sin(ph)) * 0.15, bodyZ: Math.sin(ph * 0.5) * 0.08, hipY: Math.abs(Math.sin(ph)) * 0.15 };
  if (st === 1) return { armRx: -2.4 + Math.sin(ph) * 0.5, armLx: -0.4, armLz: -0.5, elbowRx: -0.3, legL: Math.max(0, Math.sin(ph)) * 0.5, legR: Math.max(0, -Math.sin(ph)) * 0.5, headZ: Math.sin(ph) * 0.2, bodyY: Math.sin(ph * 0.5) * 0.35, hipY: Math.abs(Math.sin(ph)) * 0.12 };
  return { armLx: -1.3, armRx: -1.3, elbowLx: -1.2 + Math.sin(ph) * 0.4, elbowRx: -1.2 - Math.sin(ph) * 0.4, bodyZ: Math.sin(ph) * 0.15, bodyY: Math.sin(ph * 0.5) * 0.25, legL: Math.sin(ph) * 0.25, legR: Math.sin(ph) * 0.25, headY: Math.sin(ph * 0.5) * 0.3, hipY: Math.abs(Math.sin(ph)) * 0.18 }; };
const BAD = t => ({ armLz: -1.6 + Math.sin(t * 9.3) * 1.4, armRz: 1.0 + Math.sin(t * 5.1 + 2) * 1.6, armLx: Math.sin(t * 4.2) * 1.2, armRx: -1.0 + Math.cos(t * 6.7) * 1.3, elbowLz: -0.9, elbowRx: -0.8, legL: Math.max(0, Math.sin(t * 6.1)) * 0.9, legR: -Math.max(0, Math.sin(t * 4.3 + 1)) * 0.5, headZ: Math.sin(t * 3.3) * 0.35, headX: Math.sin(t * 7.7) * 0.2, bodyZ: Math.sin(t * 2.7) * 0.18, bodyY: Math.sin(t * 3.9) * 0.4, hipY: Math.abs(Math.sin(t * 8.4)) * 0.22 });
// Bea's dance: smooth, sharp, much better than Milo's — disco point, hip sway, arm waves
const PRO = (t, i = 0) => { const ph = t * 7.5 + i, k = Math.floor(t * 1.2 + i) % 3;
  if (k === 0) return { armRx: -2.9 + Math.sin(ph) * 0.2, armRz: 0.35, armLz: -0.6 + Math.sin(ph) * 0.3, elbowLz: -0.8, legL: Math.max(0, Math.sin(ph)) * 0.45, legR: Math.max(0, -Math.sin(ph)) * 0.45, bodyZ: Math.sin(ph) * 0.18, hipY: Math.abs(Math.sin(ph)) * 0.2, headZ: Math.sin(ph) * 0.15 };
  if (k === 1) return { armLz: -1.6 + Math.sin(ph) * 0.5, armRz: 1.6 + Math.sin(ph + Math.PI) * 0.5, elbowLz: -0.4 + Math.sin(ph) * 0.5, elbowRz: 0.4 + Math.sin(ph) * 0.5, bodyY: Math.sin(ph * 0.5) * 0.4, legL: Math.sin(ph) * 0.35, legR: -Math.sin(ph) * 0.35, hipY: Math.abs(Math.sin(ph)) * 0.22, headY: Math.sin(ph * 0.5) * 0.3 };
  return { armLx: -1.5 + Math.sin(ph) * 0.4, armRx: -1.5 - Math.sin(ph) * 0.4, elbowLx: -0.9, elbowRx: -0.9, bodyX: 0.1, bodyZ: Math.sin(ph) * 0.2, legL: Math.max(0, Math.sin(ph)) * 0.6, legR: Math.max(0, -Math.sin(ph)) * 0.6, hipY: Math.abs(Math.sin(ph)) * 0.28 }; };
const MOON = t => ({ legL: Math.max(0, Math.sin(t * 6)) * 0.35, legR: Math.max(0, -Math.sin(t * 6)) * 0.35, bodyX: -0.12, armLx: Math.sin(t * 6) * 0.4, armRx: -Math.sin(t * 6) * 0.4, headY: 0.4 });
const POINT = { armRx: -1.6, armRz: 0.1, elbowRx: -0.1 };
const CROSS = { armLx: -1.1, armRx: -1.1, armLz: 0.55, armRz: -0.55, elbowLx: -1.5, elbowRx: -1.5 };
const SLOTS = [[-6.5, -8.5], [-4.5, -10.2], [-2.6, -8.2], [-0.6, -10.6], [1.4, -8.4], [3.4, -9.8], [-5.6, -5.8], [-3.2, -6.4], [-1.0, -6.0], [1.2, -6.2], [3.0, -5.8], [-7.6, -11.4]];
const EXS = [[-4.2, -3.6], [2.4, -3.8], [0.6, -4.2]];
const crowdAt = (t, mode, o = {}) => { const all = [...crowd, cop, baker, toddler];
  all.forEach((a, i) => { if (o.skip && o.skip.includes(a)) return; let x, z; if (o.ring) { const n = all.length, ang = -2.3 + (i / (n - 1)) * 4.6; x = o.ring[0] + Math.sin(ang) * (o.r ?? 4.6) * (i % 2 ? 1 : 1.15); z = o.ring[1] - Math.cos(ang) * (o.r ?? 4.6) * (i % 2 ? 1 : 1.15) * 0.75; }
    else { const s = i < 12 ? SLOTS[i] : EXS[i - 12]; x = s[0]; z = s[1]; }
    const ry = o.face ? Math.atan2(o.face[0] - x, o.face[1] - z) : (hash(i + 3) - 0.5) * 0.6; put(a, x, z, ry, 0); const s = a.userData.P.o.seed ?? i;
    if (mode === 'dance') act(a, ['beam', 'laugh', 'grin', 'happy', 'smug'][i % 5], DANCE(t, i), 0.6);
    else if (mode === 'cheer') { act(a, ['beam', 'laugh', 'excited'][i % 3], { armLz: -2.7 + Math.sin(t * 9 + i) * 0.2, armRz: 2.7 - Math.sin(t * 9 + i) * 0.2, headX: -0.15 }, 0.7); a.position.y = Math.abs(Math.sin(t * 8 + i)) * 0.25; }
    else if (mode === 'freeze') act(a, ['shock', 'surprise', 'confused'][i % 3], { armLx: -1.9, armRx: -1.9, elbowLx: -1.6, elbowRx: -1.6 }, 0.05);
    else if (mode === 'watch') act(a, ['flat', 'bored', 'suspicious', 'confused'][i % 4], mix(i % 3 ? {} : CROSS, bodyLife(t, s, { calm: 0.5 })), 0.3);
    else act(a, ['flat', 'happy', 'smug', 'bored'][i % 4], bodyLife(t, s, { calm: 0.6 }), 0.3); }); };

const CUTS = [['zoomBlur', ST.DANCE1 + 0.5], ['dip', TL.scenes[1].start, { half: 0.22 }], ['whip', ST.HUM2 - 0.05], ['whip', vs('fine') - 0.05], ['dip', TL.scenes[2].start, { half: 0.25 }], ['zoomBlur', ST.SONG3 + 1.2], ['zoomBlur', ST.FREEZE3 - 0.05], ['whip', vs('mayor') - 0.1],
  ['dip', TL.scenes[3].start, { half: 0.22 }], ['zoomBlur', ve('free') + 0.2], ['dip', TL.scenes[4].start, { half: 0.2 }], ['whip', ST.VAN5 - 0.05], ['whip', ST.HIDE5 - 0.05],
  ['dip', TL.scenes[5].start, { half: 0.2 }], ['whip', ST.HUM6 + 0.8], ['zoomBlur', ST.DISG6 + 0.05], ['whip', vs('who') - 0.1], ['dip', TL.scenes[6].start, { half: 0.3 }], ['dip', ST.FLASH7, { half: 0.2 }], ['dip', ST.FLASHEND7, { half: 0.2 }],
  ['dip', TL.scenes[8].start, { half: 0.22 }], ['whip', ST.BEA9 - 0.05], ['zoomBlur', ST.WIN9 + 0.1], ['dip', TL.scenes[9].start, { half: 0.2 }], ['whip', vs('song10') + 0.05]];
const cut = cuts(stage.renderer.domElement, CUTS);
const placeBea = (av, x, z, ry, y = 0) => put(av, x, z, ry, y);

window.renderAt = function (t) {
  T.begin(t); hideAll(); end.update(t);
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1];
  let C, mood = 'bright', sky = 'day', lo = { t, grain: 0.03, ca: 0.2 }, shake = null, sty, styAmt, camFill;
  switch (sc.id) {
    case 1: { // HOOK, 3 AM: the banned song from a little speaker, a dancer in a bathrobe — seen from behind, who is it? (she dances IN PLACE: no drift)
      mood = 'night'; sky = 'night'; lo.grain = 0.05; signs.forEach(s => s.visible = true);
      placeBea(beaRobe, -1.4, -11.2, Math.PI + Math.sin(t * 1.3) * 0.3); speaker.visible = true; speaker.position.set(-3.0, 0, -11.4); speaker.rotation.y = 0.5;
      const on = t > ST.DANCE1 - 0.1 && t < ve('song1') + 0.3; act(beaRobe, 'beam', on ? PRO(t, 0) : { headX: 0.05, armLz: -0.2, armRz: 0.2 }, 0.6);
      if (t < 1.4) C = KM(t, 0, 1.4, v3(3.2, 5.0, -1.4), v3(2.6, 4.4, -2.4), v3(-1.4, 1.0, -11.2), v3(-1.4, 1.0, -11.2), 52);                 // wide: the empty night square
      else if (t < ST.DANCE1 + 0.5) C = KM(t, 1.4, ST.DANCE1 + 0.5, v3(-1.5, 1.1, -8.2), v3(-1.8, 0.95, -9.0), v3(-3.0, 0.4, -11.4), v3(-3.0, 0.4, -11.4), 42); // insert: the little speaker
      else if (t < ST.DANCE1 + 2.0) C = K(v3(0.2, 3.6, -4.2), v3(-1.4, 1.2, -11.4), 52);                                                         // high: a dancer!
      else if (t < vs('hook2') - 0.05) C = KM(t, ST.DANCE1 + 2.0, vs('hook2'), v3(-4.8, 1.7, -5.8), v3(-4.2, 1.7, -6.4), v3(-1.4, 1.2, -11.2), v3(-1.4, 1.2, -11.2), 48); // low side-back
      else C = KM(t, vs('hook2'), sc.end, v3(-1.2, 1.9, -6.4), v3(-1.3, 1.8, -8.0), v3(-1.4, 1.6, -11.2), v3(-1.4, 1.6, -11.2), 46);              // slow push on the mystery dancer
      STICK('ban1', '🚫 BANNED SONG', 0.3, { size: 64, color: '#ff4a3a', dur: 1.8, y: 330, rot: 0 }); STICK('am', '🌙 3:00 AM', ST.DANCE1 + 0.5, { size: 64, color: '#bfe2ff', dur: 1.6, y: 330, rot: 0 });
      if (t > vs('hook2') + 0.5) STICK('who1', '❓ WHO?!', vs('hook2') + 0.6, { size: 92, color: '#ffd24a', dur: 1.6 });
      break; }
    case 2: { // who is Bea: "This is Mayor Bea. She made the rule." → "NOT allowed!" → a kid hums → her foot taps (plant) → "Hey! That's a FINE." → "…or does she?"
      signs.forEach(s => s.visible = true); podium.visible = mic.visible = true; podium.position.set(-1.5, 0, -11.6); mic.position.set(-2.3, 1.4, -11.3);
      placeBea(bea, -1.5, -11.6, 0, 1.4); crowdAt(t, 'watch', { face: [-1.5, -11.6], skip: [toddler, crowd[3]] }); put(toddler, 0.4, -7.6, -0.3, 0);
      const hum = t > ST.HUM2 && t < ve('s2') + 0.1, tap = (t > ST.TAP2 && t < ve('s2') + 0.3) || t > vs('hates') + 1.3, sly = t > vs('hates') + 1.3;
      act(toddler, hum ? 'happy' : t > vs('fine') ? 'sad' : 'flat', hum ? { headZ: Math.sin(t * 6) * 0.2, bodyZ: Math.sin(t * 3) * 0.1 } : bodyLife(t, 22), 0.4);
      act(bea, sly ? 'smirk' : t > vs('fine') - 0.3 ? 'angry' : hum ? 'suspicious' : 'stern', mix(talkBeats(t, VO.ban), talkBeats(t, VO.fine), sly ? { headZ: Math.sin(t * 5) * 0.12 } : t < vs('s2') || (t > vs('fine') - 0.3 && t < ve('fine') + 0.3) ? POINT : CROSS, tap ? { legR: Math.max(0, Math.sin(t * 14)) * -0.35 } : {}), 0.3);
      if (t < vs('intro') + 1.5) C = KM(t, sc.start, vs('intro') + 1.5, v3(3.2, 6.6, -2.6), v3(2.6, 5.8, -3.6), v3(-1.5, 1.4, -10.8), v3(-1.5, 1.8, -11.2), 50);   // wide crane: the square, the crowd, the rule signs
      else if (t < vs('ban') - 0.05) { C = K(v3(-0.7, 1.1, -7.6), v3(-1.5, 2.7, -11.6), 46); STICK('mb', '👑 MAYOR BEA', vs('intro') + 1.6, { size: 72, color: '#ffd24a', dur: 1.8, y: 360, rot: 0 }); } // low hero shot
      else if (t < vs('ban') + 1.3) C = cuCam(bea, { dir: 0.1, d: 5.2, ly: -0.25 });
      else if (t < vs('s2') - 0.05) { C = K(v3(-3.8, 4.8, -14.6), v3(0.4, 1.0, -6.0), 52); STICK('nd', '🚫💃', vs('ban') + 1.4, { size: 110, dur: 1.2, x: 760, y: 420 }); }  // over her shoulder onto the crowd
      else if (t < ST.TAP2 + 0.15) { C = cuCam(toddler, { dir: 0.1, d: 6.4, ly: -0.6, h: 0.5 }); STICK('hm', '♪ hmm-hmm ♪', ST.HUM2 + 0.1, { size: 60, color: '#ffffff', dur: 1.2, x: 700 }); }
      else if (t < vs('fine') - 0.05) { C = K(v3(-0.9, 1.5, -7.2), v3(-1.5, 2.1, -11.6), 44); STICK('tap', '👀 tap tap', ST.TAP2 + 0.3, { size: 62, color: '#ffffff', dur: 1.3, x: 700, y: 560 }); }
      else if (t < ve('fine') + 0.35) { C = cuCam(bea, { dir: -0.2, d: 5.0, ly: -0.25 }); STICK('fn', '🧾 FINE: $5', vs('fine') + 0.4, { size: 80, color: '#ff4a3a', dur: 1.3 }); }
      else if (t < vs('hates') + 1.3) C = K(v3(1.6, 2.4, -6.6), v3(-1.5, 2.4, -11.6), 46);
      else { C = KM(t, vs('hates') + 1.3, sc.end, ...cuPair(bea, { dir: -0.2, d: 5.6, ly: -0.3 }, 4.6)); STICK('od', '🤔 or does she?', vs('hates') + 1.5, { size: 64, color: '#ffffff', dur: 1.4, x: 700, y: 560 }); }
      break; }
    case 3: { // "This is Milo." He takes out the trash at night → the song → a dancer in a bathrobe → freeze → "Mayor Bea?!" → "You saw NOTHING."
      mood = 'night'; sky = 'night'; lo.grain = 0.05; signs.forEach(s => s.visible = true); speaker.visible = true; speaker.position.set(-2.4, 0, -11.6); speaker.rotation.y = 0.9;
      const toBea = Math.atan2(-3.6 - -7.3, -11.2 - -12.6); const w = GO(milo, t, sc.start + 0.3, ST.LID3 - sc.start - 0.5, [-9.6, -13.0], [-7.3, -12.6], 0.9, ST.LID3 - 0.2); if (t > ST.SONG3 + 0.2) milo.rotation.y = turn(0.9, toBea, (t - ST.SONG3 - 0.2) / 0.45);
      if (t < ST.LID3 + 0.2) { bag.visible = true; grip(milo, bag, { hand: 'R', size: 1 }); } if (t > ST.LID3 - 0.1 && t < ST.LID3 + 0.25) { trashCan.userData.lid.position.set(0.3, 1.1, 0); trashCan.userData.lid.rotation.z = -0.8; }
      const song = t > ST.SONG3 && t < ST.FREEZE3, frozen = t >= ST.FREEZE3; const bx = song ? -3.0 - clamp((t - ST.SONG3 - 1.4) / 2.4) * 1.0 : -4.0;
      placeBea(beaRobe, bx, -11.2, frozen ? -1.85 : song && t > ST.SONG3 + 1.4 ? -1.6 : Math.PI + Math.sin(t * 2) * 0.4);
      act(beaRobe, frozen ? (t > vs('nothing') - 0.3 ? 'stern' : 'shock') : 'beam', frozen ? mix({ armRx: -2.9, armRz: 0.35, armLz: -0.6, elbowLz: -0.8, legL: 0.45 }, talkBeats(t, VO.nothing)) : song ? (t > ST.SONG3 + 1.4 ? MOON(t) : PRO(t, 1)) : bodyLife(t, 40), frozen ? 0.05 : 0.6);
      act(milo, t > vs('mayor') - 0.3 ? (frozen ? 'scared' : 'shock') : w.moving ? 'sleepy' : t > ST.SONG3 + 0.3 ? 'surprise' : 'flat', mix(talkBeats(t, VO.mayor), w.pose, t > ST.SONG3 + 0.6 ? { armLz: -0.3, armRz: 0.3 } : {}), 0.3);
      const mp = milo.position;
      if (t < vs('trash') + 1.0) { C = K(v3(-4.4, 2.4, -7.6), v3(-8.4, 1.2, -13.2), 48); STICK('ml', '🧢 MILO', vs('trash') + 0.4, { size: 70, color: '#7dd8ff', dur: 1.4, y: 360, rot: 0 }); } // wide: Grandma Rosa's house, Milo comes out
      else if (t < ST.LID3 - 0.15) C = K(v3(mp.x + 1.4, 1.4, mp.z + 3.0), v3(mp.x, 1.0, mp.z), 46);                                                     // tracking him
      else if (t < ST.SONG3 + 0.1) C = K(v3(-5.0, 1.8, -10.2), v3(-7.1, 1.0, -13.0), 48);                                                                 // insert: the trash lid
      else if (t < ST.SONG3 + 1.2) C = cuCam(milo, { dir: -0.3, d: 4.6, ly: -0.45 });                                                                    // he hears it
      else if (t < ST.SONG3 + 2.6) { C = K(v3(-9.6, 2.3, -14.0), v3(bx, 1.2, -11.2), 46); STICK('mw', '🕺 MOONWALK?!', ST.SONG3 + 1.6, { size: 70, color: '#ffd24a', dur: 1.6 }); } // over his shoulder
      else if (t < ST.FREEZE3 - 0.05) C = K(v3(-2.4, 2.4, -6.8), v3(-4.2, 1.2, -11.6), 48);                                                              // front-high: the moonwalk
      else if (t < vs('mayor') - 0.1) { C = K(v3(bx - 3.0, 1.6, -10.4), v3(bx, 1.7, -11.2), 40); STICK('frz', '⏸️', ST.FREEZE3 + 0.1, { size: 120, dur: 1.0, x: 760, y: 420 }); }
      else if (t < vs('nothing') - 0.1) C = cuCam(milo, { dir: -0.5, d: 4.4, ly: -0.5 });
      else if (t < ve('nothing') + 0.3) C = KM(t, vs('nothing') - 0.1, ve('nothing') + 0.3, ...cuPair(beaRobe, { dir: 0, d: 4.8, ly: -0.3, h: 0.1 }, 4.0));
      else C = K(v3(-5.5, 2.2, -2.6), v3(-5.5, 1.2, -12.0), 58);                                                                                          // two-shot, both frozen
      break; }
    case 4: { // next morning, the deal: Bea walks up to Milo → a mountain of fries → "Keep my secret… free fries. FOREVER." → "…Deal."
      signs.forEach(s => s.visible = true); crowdAt(t, 'calm', { skip: [cop, baker, toddler] }); table.visible = pile.visible = true; table.position.set(-1.0, 0, -4.6); const drop = clamp((t - ST.PILE4 + 0.35) / 0.35);
      pile.position.set(-1.0, 0.95 + (1 - E.in(drop)) * 3.0, -4.6); pile.visible = t > ST.PILE4 - 0.35;
      put(milo, -1.0, -3.4, 0.25, 0); const wb = GO(bea, t, sc.start + 0.2, ST.PILE4 - sc.start - 0.7, [2.0, -6.0], [0.4, -4.9], -0.7, ST.PILE4 - 0.5);
      act(bea, t > vs('free') + 1.0 ? 'grin' : 'smug', mix(talkBeats(t, VO.free), wb.pose, t > vs('free') + 1.0 ? { armLz: -1.2, armRz: 1.2, armLx: -0.6, armRx: -0.6 } : wb.moving ? {} : POINT), 0.4);
      const eat = t > ve('deal') + 0.1; act(milo, t > vs('deal') - 0.3 ? 'flat' : t > ST.PILE4 ? 'surprise' : 'suspicious', mix(talkBeats(t, VO.deal), lookAt(milo, headP(bea), { maxX: 0.12 }), eat ? { armRx: -2.0, elbowRx: -1.6 } : { armRx: -1.1, elbowRx: -1.0 }), 0.2);
      fry.visible = t > vs('deal') - 0.6; if (fry.visible) grip(milo, fry, { hand: 'R', size: 0.9 });
      if (t < ST.PILE4 - 0.45) { C = K(v3(-3.8, 3.4, 1.8), v3(0.6, 1.2, -5.2), 50); STICK('nx', '🌞 NEXT MORNING', sc.start + 0.2, { size: 60, color: '#ffffff', dur: 1.4, y: 330, rot: 0 }); }
      else if (t < vs('free') - 0.05) C = K(v3(1.6, 1.8, -2.6), v3(-1.0, 1.15, -4.6), 46);                                                                   // the fries drop in front of Milo
      else if (t < ve('free') + 0.2) { C = cuCam(bea, { dir: 0.25, d: 5.0, ly: -0.3, h: 0 }); STICK('ff', '🍟 = ♾️', vs('free') + 1.4, { size: 96, color: '#ffd24a', dur: 1.4 }); }
      else if (t < vs('deal') - 0.1) C = K(v3(1.3, 2.4, -6.6), v3(-1.0, 1.4, -3.6), 44);                                                                     // over Bea's shoulder: Milo thinks
      else if (t < ve('deal') + 0.5) { C = cuCam(milo, { dir: 0.6, d: 4.6, ly: -0.45 }); STICK('dl', '🤝', vs('deal') + 0.3, { size: 120, dur: 1.2, x: 760, y: 430 }); }
      else C = K(v3(2.0, 2.2, -1.2), v3(-0.3, 1.4, -4.4), 48);                                                                                                 // side two-shot, he munches
      break; }
    case 5: { // she can't stop: walking with Milo → the ice-cream truck plays it → twitch → she DIVES into the fry stand (shown) → the stand dances
      signs.forEach(s => s.visible = true); van.visible = true; crowdAt(t, 'calm', { skip: [cop, baker, toddler, crowd[3], crowd[4], crowd[5], crowd[9], crowd[10], crowd[1], crowd[2]] }); put(baker, 8.2, -9.6, -0.9, 0); act(baker, t > ST.STAND5 ? 'confused' : 'flat', bodyLife(t, 21), 0.3);
      const dive = clamp((t - ST.HIDE5) / 0.45), hidden = t > ST.HIDE5 + 0.45, twitch = t > ST.VAN5 + 0.15;
      const wb = GO(bea, t, sc.start + 0.2, ST.VAN5 - sc.start - 0.4, [-0.6, -3.6], [2.6, -6.6], -0.9, ST.VAN5 - 0.2);
      if (!hidden) { if (dive > 0) { placeBea(bea, lerp(2.6, 5.6, E.in(dive)), lerp(-6.6, -9.8, E.in(dive)), 2.4, Math.sin(dive * Math.PI) * 0.9); bea.rotation.x = dive * 0.9; }
        act(bea, twitch ? 'scared' : 'stern', twitch ? (dive > 0 ? { armLx: -2.6, armRx: -2.6 } : mix(BAD(t * 1.3), { legL: 0, legR: 0 })) : mix(wb.pose, bodyLife(t, 41, { calm: 0.4 })), 0.6); }
      else bea.visible = false;
      if (t > ST.STAND5) { const d = t - ST.STAND5; fryStand.rotation.z = Math.sin(d * 9) * 0.06; fryStand.position.y = Math.abs(Math.sin(d * 9)) * 0.18; fryStand.rotation.y = -0.35 + Math.sin(d * 4.5) * 0.12; }
      const wm = GO(milo, t, sc.start + 0.2, ST.VAN5 - sc.start - 0.4, [0.4, -2.8], [3.6, -5.8], -0.5, ST.VAN5 - 0.2); if (t > ST.HIDE5 + 0.3) milo.rotation.y = turn(-0.5, 2.6, (t - ST.HIDE5 - 0.3) / 0.45);
      act(milo, t > vs('stand') - 0.3 ? 'confused' : t > ST.STAND5 ? 'surprise' : t > ST.VAN5 ? 'worried' : 'flat', mix(talkBeats(t, VO.stand), wm.pose, t > ST.STAND5 + 0.4 ? POINT : {}), 0.3);
      const bp = bea.position;
      if (t < sc.start + 1.6) { C = K(v3(-3.2, 4.8, 4.2), v3(1.0, 1.2, -5.2), 52); }                                                                        // wide: the square, the van, the two of them walking
      else if (t < ST.VAN5 - 0.05) C = K(v3(bp.x + 2.8, 1.5, bp.z - 1.0), v3(bp.x - 0.2, 1.3, bp.z + 0.6), 50);                                         // tracking beside them
      else if (t < ST.VAN5 + 0.9) { C = K(v3(-5.0, 2.4, -0.6), v3(-7.2, 2.5, -4.2), 46); STICK('vn', '🍦🎵 ♪♪', ST.VAN5 + 0.15, { size: 80, color: '#ff8ab8', dur: 0.9, x: 700, y: 420 }); } // the truck plays it
      else if (t < ST.HIDE5 - 0.05) { C = cuCam(bea, { dir: 0.2, d: 5.0, ly: -0.3 }); STICK('tw', '⚡ NOT NOW…', ST.VAN5 + 1.0, { size: 64, color: '#ffffff', dur: 0.9, x: 700, y: 560 }); }
      else if (t < ST.STAND5 + 0.3) C = K(v3(1.2, 2.2, -3.6), v3(4.4, 1.5, -9.0), 50);                                                                    // side: she dives in
      else if (t < vs('stand') - 0.1) { C = K(v3(4.4, 2.3, -5.2), v3(6.2, 2.0, -10.5), 48); STICK('st', '🍟💃', ST.STAND5 + 0.4, { size: 110, dur: 1.4, x: 760, y: 420 }); }
      else if (t < ve('stand') + 0.3) C = cuCam(milo, { dir: 0.2, d: 4.4, ly: -0.5 });
      else C = K(v3(2.4, 1.2, -5.8), v3(6.2, 2.2, -10.5), 44);                                                                                               // low: the stand keeps dancing
      break; }
    case 6: { // the speech in front of the whole town → someone hums → she can't stop dancing → pulls a mustache + sunglasses from her pocket → "you're DANCING!" "Who? Never heard of her."
      signs.forEach(s => s.visible = true); podium.visible = mic.visible = true; podium.position.set(-1.5, 0, -11.6); mic.position.set(-2.3, 1.4, -11.3);
      const disg = t > ST.DISG6; const B = disg ? beaDisg : bea; placeBea(B, -1.5, -11.6, 0, 1.4); const song = t > ST.HUM6 && t < ve('song6') + 0.3, dancing = t > ST.HUM6 + 0.6, pocket = t > ST.DISG6 - 0.7 && t < ST.DISG6 + 0.2;
      crowdAt(t, dancing ? 'freeze' : 'watch', { face: [-1.5, -11.6], skip: [baker, crowd[3], crowd[9]] }); put(baker, 1.6, -5.8, Math.atan2(-3.1, -5.8), 0); act(baker, t > vs('isthat') - 0.3 ? 'shock' : dancing ? 'surprise' : 'flat', mix(talkBeats(t, VO.isthat), bodyLife(t, 21)), 0.3);
      if (!disg) act(bea, pocket ? 'worried' : dancing ? 'scared' : 'angry', pocket ? { armRx: -2.3, elbowRx: -1.7, armLx: -0.5, legL: Math.max(0, Math.sin(t * 7)) * 0.4, legR: Math.max(0, -Math.sin(t * 7)) * 0.4 } : dancing ? PRO(t, 2) : mix(talkBeats(t, VO.speech), POINT), 0.6);
      else act(beaDisg, t > vs('who') - 0.3 ? 'smug' : 'beam', song ? PRO(t, 2) : mix(talkBeats(t, VO.who), CROSS), 0.6);
      put(crowd[0], 0.3, -5.4, 0, 0); if (song && !dancing) act(crowd[0], 'happy', { headZ: Math.sin(t * 6) * 0.2, armLx: -0.3, armRx: -0.3 }, 0.4); else if (dancing) act(crowd[0], 'surprise', { armLx: -1.9, armRx: -1.9, elbowLx: -1.6, elbowRx: -1.6 }, 0.05); else act(crowd[0], 'flat', bodyLife(t, 600), 0.3);
      if (t < vs('worst') + 1.8) { C = KM(t, sc.start, vs('worst') + 1.8, v3(2.4, 4.4, 5.0), v3(1.8, 3.6, 4.0), v3(-1.0, 1.6, -7.0), v3(-1.0, 1.8, -8.0), 52); STICK('tw6', '🎤 BIG SPEECH', vs('worst') + 0.6, { size: 66, color: '#ffffff', dur: 1.4, y: 360, rot: 0 }); }
      else if (t < vs('speech') - 0.05) C = K(v3(-4.2, 5.6, -15.2), v3(0.4, 0.8, -5.6), 52);                                                                // behind her: the whole town is watching
      else if (t < ST.HUM6 + 0.05) C = cuCam(bea, { dir: 0.1, d: 5.4, ly: -0.2 });
      else if (t < ST.HUM6 + 0.8) { C = cuCam(crowd[0], { dir: 0, d: 5.0, ly: -0.5, h: 0.3 }); STICK('hm6', '♪ hmm-hmm ♪', ST.HUM6 + 0.1, { size: 60, color: '#ffffff', dur: 0.8, x: 700 }); }
      else if (t < ST.DISG6 - 0.75) C = K(v3(-0.5, 2.0, -6.6), v3(-1.5, 2.4, -11.6), 46);                                                                  // she's dancing in front of everyone
      else if (t < ST.DISG6 + 0.05) { C = cuCam(bea, { dir: -0.15, d: 5.0, ly: -0.25 }); STICK('pk', '🫣 quick…', ST.DISG6 - 0.6, { size: 62, color: '#ffffff', dur: 0.7, x: 700, y: 560 }); } // pocket!
      else if (t < vs('isthat') - 0.1) { C = K(v3(-1.0, 1.3, -8.2), v3(-1.5, 2.7, -11.6), 46); STICK('ds', '🥸 DISGUISE!', ST.DISG6 + 0.2, { size: 84, color: '#ffd24a', dur: 1.4 }); } // low hero: the "disguise"
      else if (t < ve('isthat') + 0.2) C = cuCam(baker, { dir: 0, d: 4.4, ly: -0.4 });
      else if (t < ve('who') + 0.3) C = cuCam(beaDisg, { dir: 0.15, d: 5.0, ly: -0.25 });
      else C = K(v3(-3.6, 4.6, -4.2), v3(-1.5, 1.8, -10.6), 48);                                                                                              // the crowd stares, deadpan
      break; }
    case 7: { // golden dusk at the fountain: Milo walks up and sits → "Why did you ban the song?" → the school fair (sepia flashback) → "…nobody would ever dance again."
      mood = 'golden'; sky = 'gold'; signs.forEach(s => s.visible = true); const flash = t > ST.FLASH7 && t < ST.FLASHEND7;
      if (flash) { sty = 'sepia'; styAmt = 1; lo.grain = 0.08; put(kidBea, 0.5, -7.4, 0.2, 0); const f = t - ST.FLASH7, sad = f > 1.9; act(kidBea, sad ? 'sad' : 'beam', sad ? { headX: 0.25, armLz: -0.2, armRz: 0.2 } : PRO(t, 0), sad ? 0.1 : 0.6);
        kids.forEach((k, i) => { const a = -1.2 + i * 0.6; put(k, 0.5 + Math.sin(a) * 2.2, -7.4 - Math.cos(a) * 1.8, 0, 0); k.rotation.y = Math.atan2(0.5 - k.position.x, -7.4 - k.position.z);
          act(k, f > 0.9 ? 'laugh' : 'happy', f > 0.9 ? mix(i % 2 ? POINT : { armLz: -0.3, armRz: 0.3 }, { bodyX: 0.25 + Math.abs(Math.sin(t * 9 + i)) * 0.15 }) : bodyLife(t, 70 + i), 0.5); });
        if (f < 1.0) { C = K(v3(0.5, 1.3, -3.6), v3(0.5, 0.9, -7.4), 46); STICK('yr', '📸 SCHOOL FAIR', ST.FLASH7 + 0.2, { size: 60, color: '#fff2d0', dur: 2.2, y: 330, rot: 0 }); }
        else if (f < 1.95) C = cuCam(kids[2], { dir: 0.55, d: 5.2, ly: -0.5 });                                                                             // reverse: the kids laugh at her
        else C = cuCam(kidBea, { dir: 0, d: 4.6, ly: -0.5 }); }                                                                                              // little Bea, sad
      else { const seat = 0.6; placeBea(bea, -1.9, -13.05, 0.15, T.sitY(bea, seat)); const arrive = ve('dusk') - 0.2;
        const wm = GO(milo, t, sc.start + 0.2, arrive - sc.start - 0.6, [0.9, -11.3], [-0.75, -12.75], -0.15, arrive - 0.4); const sk = clamp((t - arrive) / 0.45), sE = E.inOut(sk);
        if (sk > 0) { milo.position.y = lerp(0, T.sitY(milo, seat), sE); milo.position.z = lerp(-12.75, -12.95, sE); }
        act(bea, t > vs('laughed') ? 'sad' : t > vs('why') ? 'worried' : 'sad', mix(T.SIT, talkBeats(t, VO.when), talkBeats(t, VO.laughed), { headX: t > ST.FLASHEND7 ? 0 : 0.12, armLx: -0.5, armRx: -0.5, elbowLx: -0.8, elbowRx: -0.8 }, t > vs('why') && t < ST.FLASH7 ? lookAt(bea, headP(milo), { maxX: 0.12 }) : {}), 0.2);
        act(milo, 'worried', mix(wm.pose, scl(T.SIT, sE), talkBeats(t, VO.why), sk > 0 ? lookAt(milo, headP(bea), { maxX: 0.12 }) : {}), 0.2);
        const mp = milo.position;
        if (t < sc.start + 1.6) C = K(v3(3.8, 3.6, -4.6), v3(-0.8, 1.2, -12.6), 48);                                                                         // wide golden: Bea alone at the fountain
        else if (t < arrive + 0.4) C = K(v3(mp.x + 0.6, 1.5, mp.z + 3.6), v3(mp.x - 0.6, 1.1, mp.z - 0.6), 46);                                         // following Milo
        else if (t < vs('why') - 0.05) C = K(v3(-1.3, 1.6, -9.4), v3(-1.3, 1.2, -13.0), 44);                                                               // the two of them, front
        else if (t < ve('why') + 0.3) C = cuCam(milo, { dir: -0.35, d: 4.6, ly: -0.45 });
        else if (t < ST.FLASH7) C = KM(t, ve('why') + 0.3, ST.FLASH7, ...cuPair(bea, { dir: 0.35, d: 4.8, ly: -0.45 }, 4.2));
        else C = cuCam(bea, { dir: 0.2, d: 4.4, ly: -0.4, h: -0.05 }); }
      break; }
    case 8: { // "They didn't laugh at you. You were just… too GOOD for them." → Grandma Rosa walks up with the old radio: "Then show them again!"
      mood = 'golden'; sky = 'gold'; signs.forEach(s => s.visible = true); placeBea(bea, -1.9, -13.05, 0.15, T.sitY(bea, 0.6)); put(milo, -0.75, -12.95, -0.15, T.sitY(milo, 0.6));
      act(milo, 'smile', mix(T.SIT, talkBeats(t, VO.good), lookAt(milo, headP(bea), { maxX: 0.12 })), 0.3); act(bea, t > ve('good') ? 'smile' : 'sad', mix(T.SIT, { headX: t > ve('good') ? 0 : 0.12 }, t > ve('radio') + 0.4 ? {} : t > vs('radio') - 0.4 ? lookAt(bea, headP(rosa), { maxX: 0.12 }) : lookAt(bea, headP(milo), { maxX: 0.12 })), 0.2);
      const wr = GO(rosa, t, vs('good') + 0.6, vs('radio') - vs('good') - 0.75, [-6.6, -11.6], [-3.5, -12.3], 0.35, vs('radio') - 0.15);
      act(rosa, 'happy', mix(talkBeats(t, VO.radio), wr.pose, { armRx: -0.8, elbowRx: -0.9 }, t > vs('radio') ? { armLz: -1.6, headX: -0.1 } : {}), 0.3);
      radio.visible = true; grip(rosa, radio, { hand: 'R', size: 1.0 });
      if (t < vs('good') + 1.4) C = K(v3(-2.6, 1.9, -10.4), v3(-0.9, 1.3, -13.0), 44);                                                                     // over Bea's shoulder onto Milo
      else if (t < ve('good') + 0.05) C = cuCam(milo, { dir: -0.3, d: 4.4, ly: -0.5 });
      else if (t < vs('radio') + 0.3) C = K(v3(-2.2, 2.0, -7.8), v3(-3.0, 1.1, -12.6), 50);                                                               // Rosa walks in, Bea smiles
      else if (t < ve('radio') + 0.4) { C = cuCam(rosa, { dir: 0, d: 4.8, ly: -0.65 }); STICK('rd', '📻 "MILO DANCE MIX ♥"', vs('radio') + 0.4, { size: 60, color: '#ffd24a', dur: 1.8 }); }
      else if (t < ve('radio') + 2.0) C = cuCam(bea, { dir: 0.3, d: 4.4, ly: -0.4, h: -0.05 });                                                                  // Bea looks at the radio, smiles
      else C = K(v3(-2.4, 1.8, -7.6), v3(-2.2, 1.0, -12.8), 54);                                                                                            // all three
      break; }
    case 9: { // the dance battle: Milo first (bad) → Bea (incredible) → the crowd explodes → "Milo LOST. Badly."
      signs.forEach(s => s.visible = true); crowdAt(t, t > ST.BEA9 + 0.6 ? 'cheer' : 'watch', { ring: [0.5, -7.6], r: 5.0, face: [0.5, -7.6] }); dancePup(t, 3.2, -4.6, -0.6, t > ST.WIN9 ? 1 : 0);
      table.visible = true; table.position.set(-2.8, 0, -4.2); radio.visible = true; radio.position.set(-2.8, 0.95, -4.2); radio.rotation.set(0, 0.5, 0); radio.scale.setScalar(1.3); if (radio.parent !== scene) scene.add(radio);
      put(rosa, -3.6, -4.8, 0.6, 0); act(rosa, 'laugh', t > ST.BEA9 ? DANCE(t, 2) : bodyLife(t, 50), 0.4);
      const milTurn = t > ST.MILO9 && t < ST.BEA9, beaTurn = t >= ST.BEA9 && t < ST.WIN9, won = t >= ST.WIN9;
      put(milo, -0.4, -7.2, 0.25, 0); placeBea(bea, 1.4, -7.6, -0.25, 0);
      act(milo, won ? 'sad' : beaTurn ? 'shock' : 'determined', won ? { headX: 0.3, armLz: -0.2, armRz: 0.2, bodyX: 0.15 } : milTurn ? BAD(t) : CROSS, 0.4);
      if (beaTurn) { act(bea, 'beam', PRO(t * 1.15, 1), 0.8); const sp = clamp((t - ST.BEA9 - 1.6) / 0.5); bea.rotation.y = -0.25 + E.inOut(sp) * Math.PI * 2; bea.position.y = Math.abs(Math.sin(t * 7.5)) * 0.12; }
      else act(bea, won ? 'smug' : milTurn ? 'smug' : 'determined', won ? { armLz: -2.7, armRz: 2.7, headX: -0.15 } : CROSS, 0.4);
      if (t < vs('battle') + 1.6) { C = KM(t, sc.start, vs('battle') + 1.6, v3(0.5, 7.0, 2.4), v3(0.5, 4.6, 0.6), v3(0.5, 1.0, -7.4), v3(0.5, 1.2, -7.4), 52); STICK('fr', '📅 FRIDAY', sc.start + 0.3, { size: 62, color: '#ffffff', dur: 1.3, y: 330, rot: 0 }); } // crane down onto the ring
      else if (t < ST.MILO9 - 0.05) { C = K(v3(0.5, 1.8, -2.4), v3(0.5, 1.5, -7.4), 46); STICK('vs', 'MILO ⚔️ BEA', vs('battle') + 1.7, { size: 76, color: '#ffd24a', dur: 1.6 }); }
      else if (t < ST.MILO9 + 1.5) C = K(v3(-0.6, 1.4, -4.4), v3(-0.4, 1.2, -7.2), 44);
      else if (t < ST.BEA9 - 0.05) { C = K(v3(-3.4, 0.9, -6.0), v3(-0.4, 1.3, -7.2), 46); STICK('m9', '😬', ST.MILO9 + 1.7, { size: 110, dur: 1.0, x: 780, y: 420 }); } // low side
      else if (t < ST.BEA9 + 1.5) { C = K(v3(1.2, 1.1, -4.4), v3(1.4, 1.6, -7.6), 44); STICK('wow', '🔥 WHOA', ST.BEA9 + 0.6, { size: 92, color: '#ff8a3a', dur: 1.2 }); }
      else if (t < ST.BEA9 + 2.6) C = K(v3(3.8, 1.6, -5.0), v3(1.4, 1.4, -7.6), 46);                                                                         // side: the spin
      else if (t < ST.BEA9 + 3.3) C = cuCam(bea, { dir: 0.3, d: 5.8, ly: -0.3 });                                                                             // her face: pure joy
      else if (t < ST.WIN9 + 0.1) C = K(v3(0.5 + Math.sin(t * 0.8) * 1.2, 3.4, -1.4), v3(0.5, 1.4, -7.4), 50);
      else if (t < vs('lost') - 0.05) { C = cuCam(bea, { dir: 0.25, d: 5.2, ly: -0.3 }); STICK('win', '👑 WINNER: BEA', ST.WIN9 + 0.2, { size: 76, color: '#ffd24a', dur: 1.6 }); }
      else C = cuCam(milo, { dir: -0.25, d: 4.4, ly: -0.45 });
      break; }
    case 10: { // "Fry Friday is BACK!" — Bea rips the NO DANCING sign → the whole square dances → TRES! confetti → the question
      const sg = signs[0]; signs.forEach(s => s.visible = true); const r = clamp((t - ST.RIP10) / 0.6); sg.rotation.z = r > 0 ? E.in(r) * 1.45 : 0; sg.position.y = 0; if (r >= 1) sg.visible = t < ST.RIP10 + 1.2;
      if (t < vs('song10')) { placeBea(bea, 2.9, -2.6, 0.5, 0); act(bea, t > vs('back') - 0.2 ? 'beam' : 'determined', mix(talkBeats(t, VO.back), t < ST.RIP10 + 0.4 ? { armRx: -2.4, armRz: 0.3 } : { armLz: -2.6, armRz: 2.6 }), 0.6); crowdAt(t, 'watch', { face: [2.9, -2.6] });
        C = t < ST.RIP10 + 0.7 ? K(v3(1.0, 1.8, 0.8), v3(3.4, 1.8, -3.2), 46) : cuCam(bea, { dir: -0.2, d: 5.2, ly: -0.25 }); if (t > ST.RIP10 + 0.2) STICK('bk', '🍟 FRY FRIDAY IS BACK!', ST.RIP10 + 0.4, { size: 64, color: '#7dffa8', dur: 1.6 }); }
      else { crowdAt(t, 'dance', { ring: [0.5, -7.1], r: 4.8 }); dancePup(t, 2.5, -4.4, -0.4); put(milo, 1.4, -6.0, -0.15, 0); act(milo, 'beam', BAD(t * 0.8), 0.5); put(rosa, -0.6, -6.2, 0.2, 0); act(rosa, 'laugh', DANCE(t, 2), 0.6);
        placeBea(bea, 0.4, -7.0, 0, 0); act(bea, 'laugh', PRO(t, 3), 0.8); confetti.visible = t > ST.TRES10 - 0.05; const u = t - vs('song10');
        if (u < 1.8) C = K(v3(0.5 + Math.sin(t * 0.4) * 0.5, 1.8, -0.6), v3(0.5, 1.3, -6.4), 50);
        else if (u < 3.3) C = KM(t, vs('song10') + 1.8, vs('song10') + 3.3, v3(-4.0, 6.0, -1.0), v3(-2.6, 5.0, -2.0), v3(0.5, 0.8, -7.0), v3(0.5, 0.9, -7.0), 52); // crane over the dancing square
        else if (u < 4.8) C = cuCam(bea, { dir: 0.15, d: 5.4, ly: -0.3 });
        else if (t < ST.TRES10 - 0.1) C = K(v3(0.6, 1.3, -3.2), v3(0.4, 1.3, -6.2), 46);                                                                    // Milo + Rosa
        else if (t < vs('q') - 0.2) C = K(v3(2.8, 4.2, 3.0), v3(0.5, 1.2, -6.4), 52);
        else C = K(v3(0.5, 2.2, -0.8), v3(0.5, 1.5, -6.4), 46);
        if (t > ST.TRES10 - 0.1) STICK('tres', '¡TRES! 🍟', ST.TRES10, { size: 110, color: '#ffd24a', dur: 1.4 }); }
      break; }
  }
  if (sc.id !== 9 && radio.parent === scene && !radio.visible) radio.scale.setScalar(1);
  SK.day.visible = sky === 'day'; SK.gold.visible = sky === 'gold'; SKN.visible = ns.visible = sky === 'night'; stage.sky = sky === 'night' ? SKN : SK[sky]; sunG.visible = sky !== 'night';
  if (ns.visible) ns.userData.update(t, camera); scene.fog.far = 420;
  updateAll(squareLife, t);
  if (confetti.visible) { confetti.userData.update(t); const p = confetti.geometry.attributes.position; for (let i = 0; i < p.count; i++) { const d = t - ST.TRES10; p.setY(i, Math.max(0.05, 3 + hash(i) * 5 + d * 2.4 - d * d * 1.3 - hash(i + 9) * d * 1.4)); } p.needsUpdate = true; }
  lamps.forEach(l => l.traverse(o => { if (o.isPointLight) o.intensity = sky === 'night' ? 6 : 0.4; })); porchLamp.traverse(o => { if (o.isPointLight) o.intensity = sky === 'night' ? 5 : 1.2; });
  flashes(t, [ST.TRES10, ST.WIN9]);
  if (mood === 'night') camFill = 6; else if (mood === 'golden') camFill = 3;
  if (!C) C = K(v3(0, 3, 10), v3(0, 2, -10), 50);
  if (window.COVER) { hideAll(); sky = 'day'; SK.day.visible = true; SK.gold.visible = false; SKN.visible = ns.visible = false; stage.sky = SK.day; sunG.visible = true; signs.forEach(s => s.visible = true); podium.visible = mic.visible = true; podium.position.set(-1.5, 0, -11.6); mic.position.set(-2.3, 1.4, -11.3);
    placeBea(beaDisg, -1.5, -11.6, 0, 1.4); act(beaDisg, 'beam', PRO(0.3, 0), 0.6); crowdAt(1, 'freeze', { face: [-1.5, -11.6], skip: [crowd[3], crowd[1]] }); C = K(v3(-0.9, 2.4, -6.6), v3(-1.5, 2.5, -11.6), 48); mood = 'bright'; sty = undefined; }
  if (window.CAMOVR) C = window.CAMOVR(t, C, v3);
  lens.set(lo); const res = T.finish(t, C, { mood, inside: false, night: 0, HL, shake, bloom: 0.3, sty, styAmt, camFill }); cut.update(t); return res;
};
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;

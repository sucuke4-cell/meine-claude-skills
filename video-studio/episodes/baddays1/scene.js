// baddays1 "In This Town, You Can SELL Your Bad Days" — heart, humor: light (user's choice 2026-12-16). New town Fernhollow, new cast.
// Visual rule: a bad day = a little grey RAIN CLOUD over your head. Sold days live in jars on Mr. Grimsby's shelves.
// The price: the world loses its colour (canvas wrapper filter saturate, captions stay coloured) — full colour comes back at the end.
// Sets: Fernhollow plaza (fountain, the BAD DAY BUYER shop, makeWorld town), the shop inside (x = -400), Grandpa's kitchen (x = +400).
// Skill pass: background → makeWorld town + horizonRing + cumulus (big-worlds, mood-skies); life → birds, motes, bunting, fountain spray,
//   rain under every cloud, pan smoke (living-worlds, vfx); interiors → room + stove/cupboard/shelves/jars/lamps (interiors, object-craft);
//   people → bodyLife, lookAt, grip (letter, pan, plate, jar, coins), GO() distance-synced walks (motion-director); shots → 3–6 per scene,
//   wide/medium/OTS/low/high/CU (user 2026-12-14); comedy → snap + hold, deadpan Grimsby, stickers (storytime-comedy, motion-presets);
//   front walls show only for reverse shots (cameras looking at the open side).
const TL = await (await fetch('./timeline.json')).json();
const ST = await (await fetch('./story_times.json')).json();
import * as THREE from 'three';
import { v3, mat, makeSky, sunGlowSprite, treeRound, building, contactShadow, canvasTex } from '../../shared/world_kit.js';
import { horizonRing } from '../../shared/sky_kit.js';
import { makeWorld } from '../../shared/city_kit.js';
import { room } from '../../shared/interior_kit.js';
import { rbox, bench, lantern, cumulus, chair, table as tableK, TEX } from '../../shared/prop_kit.js';
import { kitchenStove, cupboard, plant, painting } from '../../shared/room_kit.js';
import { smoke, bunting, motes, birds, updateAll } from '../../shared/life_kit.js';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { rimShade } from '../../shared/light_kit.js';
import { lookAt } from '../../shared/acting_kit.js';
import { E, clamp, lerp, walk, run, travel } from '../../shared/motion_kit.js';
import { cuts } from '../../shared/cut_kit.js';
import { bodyLife } from '../../shared/body_kit.js';
import { addLens } from '../../shared/lens_kit.js';
import { endCard } from '../../shared/comeback_kit.js';
import { grip } from '../../shared/hand_kit.js';
import { setupStage, storyTools, roleHL } from '../../shared/story_kit.js';
const VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur; const SCN = id => TL.scenes.find(s => s.id === id); const s = id => SCN(id).start, e = id => SCN(id).end;
const stage = await setupStage(TL, { far: 4000, mood: 'bright' }); const { scene, camera } = stage;
// colour wrapper: the grey-out filter sits on a div around the canvas (cut_kit owns canvas.style.filter for its blurs)
const cv = stage.renderer.domElement, wrap = document.createElement('div'); cv.parentNode.insertBefore(wrap, cv); wrap.appendChild(cv);
const SKY = makeSky(0x4a9af2, 0xe6f2fc, 3000); scene.add(SKY); stage.sky = SKY;
const sunG = sunGlowSprite(0xfff0c8, 50); scene.add(sunG);
scene.fog = new THREE.Fog(0xe0ecf6, 80, 420);
const hash = i => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const box = (w, h, d, m, x, y, z, p) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); b.castShadow = b.receiveShadow = true; (p || scene).add(b); return b; };
const cyl = (rt, rb, h, m, x, y, z, p, seg = 20) => { const c = new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, seg), m); c.position.set(x, y, z); c.castShadow = c.receiveShadow = true; (p || scene).add(c); return c; };
const label = (w, h, text, bg, fg, font = 'bold 90px Arial', p) => { const R = Math.max(200, 256 / w); const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: canvasTex(Math.round(w * R), Math.round(h * R), (g, W, H) => {
  g.fillStyle = bg; g.beginPath(); g.roundRect(0, 0, W, H, 24); g.fill(); g.fillStyle = fg; g.font = font; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text, W / 2, H / 2 + 4, W * 0.92); }) })); (p || scene).add(m); return m; };

// ================= FERNHOLLOW PLAZA =================
const town = makeWorld({ center: v3(0, 0, -8), radius: 170, style: 'town', seed: 23, clear: [{ x: 0, z: -8, r: 28 }] }); scene.add(town.group);
scene.add(horizonRing({ center: v3(0, 0, -8), radius: 330, kind: 'hills', color: 0x6a9a6a, fogColor: 0xe0ecf6, seed: 5 }));
for (let i = 0; i < 7; i++) { const c = cumulus(40 + i, 14 + hash(i) * 10); c.position.set(-220 + i * 75, 90 + hash(i + 2) * 30, -320 - hash(i + 5) * 80); scene.add(c); }
const cobT = TEX.cobble ? TEX.cobble(0xc8b8a0, 10, 8) : canvasTex(256, 256, (g, W, H) => { g.fillStyle = '#c8b8a0'; g.fillRect(0, 0, W, H); for (let y = 0; y < H; y += 32) for (let x = (y / 32) % 2 * 16; x < W; x += 32) { g.fillStyle = `rgb(${180 + hash(x + y) * 40},${165 + hash(x * 2 + y) * 35},${140 + hash(x + y * 3) * 30})`; g.beginPath(); g.roundRect(x + 2, y + 2, 28, 28, 7); g.fill(); } });
cobT.wrapS = cobT.wrapT = THREE.RepeatWrapping; cobT.repeat.set(10, 8);
const plaza = new THREE.Mesh(new THREE.PlaneGeometry(46, 36), new THREE.MeshStandardMaterial({ map: cobT, roughness: 0.9 })); plaza.rotation.x = -Math.PI / 2; plaza.position.set(0, 0.015, -8); plaza.receiveShadow = true; plaza.name = 'ok:plaza'; scene.add(plaza);
// the fountain (centre F)
const F = v3(0, 0, -6.5), stoneM = new THREE.MeshStandardMaterial({ map: TEX.stoneWall ? TEX.stoneWall(0xd8d0c0, 3, 1, 1) : null, color: 0xd8d0c0, roughness: 0.9 });
const rim = new THREE.Mesh(new THREE.TorusGeometry(2.0, 0.2, 10, 48), stoneM); rim.rotation.x = Math.PI / 2; rim.position.set(F.x, 0.5, F.z); rim.castShadow = true; scene.add(rim);
const wallF = cyl(2.05, 2.1, 0.5, stoneM, F.x, 0.25, F.z, scene, 48); wallF.name = 'ok:fwall';
const waterM = new THREE.MeshStandardMaterial({ color: 0x5ab0d0, roughness: 0.08, metalness: 0.3, transparent: true, opacity: 0.85 });
const water = cyl(1.9, 1.9, 0.04, waterM, F.x, 0.38, F.z, scene, 48); water.name = 'ok:water'; water.userData.noGuard = true;
cyl(0.22, 0.3, 1.4, stoneM, F.x, 0.9, F.z); const bowl = cyl(0.75, 0.25, 0.25, stoneM, F.x, 1.65, F.z, scene, 28); cyl(0.12, 0.16, 0.6, stoneM, F.x, 2.0, F.z);
const sprayM = new THREE.MeshStandardMaterial({ color: 0xcfefff, transparent: true, opacity: 0.6, roughness: 0.1 });
const SPRAY = []; for (let i = 0; i < 26; i++) { const d = new THREE.Mesh(new THREE.SphereGeometry(0.035, 6, 4), sprayM); d.userData.noGuard = true; scene.add(d); SPRAY.push(d); }
const SPL = []; for (let i = 0; i < 30; i++) { const d = new THREE.Mesh(new THREE.SphereGeometry(0.06, 6, 4), sprayM); d.userData.noGuard = true; d.visible = false; scene.add(d); SPL.push(d); }
// the shop: THE BAD DAY BUYER (dark purple, a jar in the window)
const shopB = building({ w: 7, h: 5.4, d: 6, wallColor: 0x5a4a6a, roofColor: 0x2a2234, wall: 'brick', windowRows: 1, windowCols: 2, lit: 0.6, seed: 51 }); shopB.position.set(9, 0, -18); scene.add(shopB);
const shopSign = label(4.2, 0.8, 'THE BAD DAY BUYER ☁', '#1e1626', '#c8d0ff', 'bold 82px Arial'); shopSign.position.set(9, 3.7, -14.9);
const shopSub = label(2.6, 0.42, 'WE BUY BAD DAYS', '#c8d0ff', '#1e1626', 'bold 60px Arial'); shopSub.position.set(9, 3.05, -14.9);
const awnT = canvasTex(256, 64, (g, W, H) => { for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? '#e8e0f4' : '#5a4a8a'; g.fillRect(i * 32, 0, 32, H); } });
const awn = new THREE.Mesh(new THREE.BoxGeometry(6.2, 0.12, 1.4), new THREE.MeshStandardMaterial({ map: awnT, roughness: 0.7 })); awn.position.set(9, 2.65, -14.4); awn.rotation.x = 0.25; awn.castShadow = true; scene.add(awn);
// the other houses around the plaza
const HOUSES = [[-9, -19, 0xf2c89a, 0x7a3a2a, 61], [-16, -12, 0xa8d0e8, 0x3a4a6a, 62], [17, -10, 0xf0e0a0, 0x6a4a2a, 63], [0, -22, 0xe8b0b0, 0x5a2a3a, 64], [-17, -2, 0xc8e0b0, 0x4a5a3a, 65]];
for (const [x, z, wc, rc, sd] of HOUSES) { const b = building({ w: 6, h: 5 + hash(sd) * 2, d: 5, wallColor: wc, roofColor: rc, wall: sd % 2 ? 'siding' : 'brick', windowRows: 2, windowCols: 2, lit: 0.3, seed: sd }); b.position.set(x, 0, z); b.rotation.y = Math.atan2(F.x - x, F.z - z); scene.add(b); }
for (const [x, z, sd] of [[-5, -15, 1], [5, -15, 2], [-12, -6, 3], [13, -4, 4], [-6, 3, 5], [7, 3, 6], [-20, -18, 7], [20, -18, 8]]) { const t = treeRound(sd * 13, 1.4 + (sd % 3) * 0.2); t.position.set(x, 0, z); scene.add(t); }
for (const [x, z] of [[-4.5, -2.5], [4.5, -2.5], [-4.5, -10.5], [4.5, -10.5]]) { const l = lantern({ h: 3.0 }); l.position.set(x, 0, z); scene.add(l); }
const pb1 = bench(1.8); pb1.position.set(-4.0, 0, -6.5); pb1.rotation.y = Math.PI / 2; scene.add(pb1);
const bunt = bunting(v3(-4.5, 3.0, -10.5), v3(4.5, 3.0, -10.5), { count: 16 }); scene.add(bunt);
const flock = birds(6, v3(0, 16, -20), 14, 3); scene.add(flock);
const dust = motes(50, { x0: -6, x1: 10, y0: 0.4, y1: 3, z0: -10, z1: 0 }, 0xfff0c8, 0.03, 4); scene.add(dust);
const lego = box(0.12, 0.07, 0.07, mat(0xe8302a, { roughness: 0.35 }), 0, 0.05, 0); for (const dx of [-0.03, 0.03]) cyl(0.018, 0.018, 0.025, mat(0xe8302a, { roughness: 0.35 }), dx, 0.045, 0, lego, 10);

// ================= CLOUDS (a bad day) =================
const cloudM = new THREE.MeshStandardMaterial({ color: 0x8a929e, roughness: 1 }), stormM = new THREE.MeshStandardMaterial({ color: 0x3e4450, roughness: 1 });
const dropM = new THREE.MeshBasicMaterial({ color: 0x9ad0ff, transparent: true, opacity: 0.8 });
function mkCloud(k = 1, storm = false) { const g = new THREE.Group(); const m = storm ? stormM : cloudM;
  for (const [x, y, z, r] of [[0, 0, 0, 0.2], [-0.18, -0.03, 0.02, 0.15], [0.18, -0.03, 0, 0.16], [0.07, 0.08, -0.04, 0.15], [-0.08, 0.06, 0.05, 0.13], [0.3, -0.06, 0.03, 0.1], [-0.3, -0.06, -0.02, 0.1]]) {
    const b = new THREE.Mesh(new THREE.SphereGeometry(r * k, 14, 10), m); b.position.set(x * k, y * k, z * k); b.scale.y = 0.8; g.add(b); }
  const drops = []; for (let i = 0; i < 18 * Math.ceil(k); i++) { const d = new THREE.Mesh(new THREE.BoxGeometry(0.012 * Math.sqrt(k), 0.09 * Math.sqrt(k), 0.012), dropM); d.userData.ph = hash(i * 7 + k * 3); d.userData.x = (hash(i * 3 + 1) - 0.5) * 0.55 * k; d.userData.z = (hash(i * 5 + 2) - 0.5) * 0.3 * k; g.add(d); drops.push(d); }
  g.userData.drops = drops; g.userData.k = k; g.traverse(o => { o.userData.noGuard = true; o.userData.noBlock = true; }); g.visible = false; scene.add(g); return g; }
// show a cloud over an avatar: pop (0..1 = scale-in), rain fall height
function cloudOn(c, av, t, pop = 1, o = {}) { c.visible = true; const h = T.headP(av); const k = E.out(clamp(pop)) * (o.s ?? 1);
  c.position.copy(o.at || h.clone().add(v3(0, (o.up ?? 0.62) * av.scale.x / 0.3, 0))); c.position.y += Math.sin(t * 2.1 + c.userData.k) * 0.025; c.scale.setScalar(Math.max(0.001, k * (1 + Math.sin(t * 3) * 0.03)));
  const fall = o.fall ?? 0.75; c.userData.drops.forEach(d => { const u = (t * 1.6 + d.userData.ph) % 1; d.position.set(d.userData.x, -0.1 - u * fall / Math.max(0.3, k), d.userData.z); d.visible = pop > 0.6 && !o.dry; }); }
const miaCloud = mkCloud(1), legoCloud = mkCloud(0.6), bigCloud = mkCloud(2.1, true), xCloud1 = mkCloud(0.9), xCloud2 = mkCloud(0.8), endCloud = mkCloud(1.2), flyCloud = mkCloud(1);
const CLOUDS = [miaCloud, legoCloud, bigCloud, xCloud1, xCloud2, endCloud, flyCloud];
const flash = new THREE.PointLight(0xdfe8ff, 0, 8, 1.5); scene.add(flash);

// ================= JARS =================
const glassM = new THREE.MeshPhysicalMaterial({ color: 0xdff0f4, roughness: 0.1, transparent: true, opacity: 0.32, depthWrite: false });
const dustyM = new THREE.MeshPhysicalMaterial({ color: 0xb8a888, roughness: 0.7, transparent: true, opacity: 0.55, depthWrite: false });
const corkM = mat(0x9a6a3a, { roughness: 0.9 }), puffM = mat(0x8a929e, { roughness: 1 }), darkPuffM = mat(0x4a4e58, { roughness: 1 });
function mkJar(o = {}) { const g = new THREE.Group(), k = o.k ?? 1; const gl = new THREE.Mesh(new THREE.CylinderGeometry(0.09 * k, 0.09 * k, 0.22 * k, 16, 1, true), o.dusty ? dustyM : glassM); gl.position.y = 0.11 * k; gl.renderOrder = 2; g.add(gl);
  const bt = new THREE.Mesh(new THREE.CircleGeometry(0.09 * k, 16), o.dusty ? dustyM : glassM); bt.rotation.x = -Math.PI / 2; bt.position.y = 0.002; g.add(bt);
  const lid = cyl(0.075 * k, 0.075 * k, 0.05 * k, corkM, 0, 0.245 * k, 0, g, 12); g.userData.lid = lid;
  const pm = o.dark ? darkPuffM : puffM, n = o.puffs ?? 3; for (let i = 0; i < n; i++) { const p = new THREE.Mesh(new THREE.SphereGeometry((0.035 + hash(i + (o.seed ?? 0)) * 0.02) * k * (n > 6 ? 0.8 : 1), 8, 6), pm); p.position.set((hash(i * 3 + (o.seed ?? 0)) - 0.5) * 0.09 * k, (0.06 + (i / n) * 0.12) * k, (hash(i * 5 + 1) - 0.5) * 0.08 * k); g.add(p); }
  if (o.text) { const lb = label(0.15 * k, 0.07 * k, o.text, o.dusty ? '#e8dcb8' : '#f4ecd8', '#3a2418', `bold ${o.font ?? 44}px Arial`, g); lb.position.set(0, 0.1 * k, 0.092 * k); }
  g.traverse(x => { x.userData.noGuard = true; }); scene.add(g); return g; }
// ================= THE SHOP INSIDE (x = -400) =================
const SH = v3(-400, 0, 0), SW = 9, SD = 7, SHH = 3.6;
const shopR = room({ w: SW, d: SD, h: SHH, wall: 0x6a5a7a, stripe: 0x3a2a4a, floorColor: 0x7a5a3a, windowWall: 'left', windows: 1 }); shopR.position.copy(SH); scene.add(shopR);
const woodM = new THREE.MeshStandardMaterial({ map: TEX.planks ? TEX.planks(0x6a4224, 4) : null, color: 0x8a5a32, roughness: 0.8 });
// the counter (Grimsby behind it at z -1.5, customers at z +0.6)
const ctr = rbox(3.6, 0.95, 0.7, 0.03, woodM); ctr.position.set(SH.x, 0.475, SH.z - 0.6); scene.add(ctr); box(3.7, 0.05, 0.8, mat(0x4a2a18, { roughness: 0.4 }), SH.x, 0.97, SH.z - 0.6);
const CTOP = 1.0;
// shelves on the back wall with ~60 jars, the dusty jar on the top shelf
const JARS = [];
for (let r = 0; r < 4; r++) { const y = 0.45 + r * 0.72; box(SW - 1.6, 0.05, 0.42, woodM, SH.x, y, SH.z - SD / 2 + 0.25);
  for (let i = 0; i < 16; i++) { if (r === 3 && i === 7) continue; const j = mkJar({ seed: r * 20 + i, puffs: 2 + (i % 3), dark: hash(r * 9 + i) < 0.2, text: ['MON', 'RAIN', 'LOST', 'OUCH', 'TEST', 'SOCK', 'TUE'][(r * 3 + i) % 7], font: 40 });
    j.position.set(SH.x - (SW - 2) / 2 + i * ((SW - 2) / 15), y + 0.025, SH.z - SD / 2 + 0.25 + (hash(i + r) - 0.5) * 0.1); JARS.push(j); } }
for (const s of [-1, 1]) box(0.08, 2.9, 0.45, woodM, SH.x + s * (SW / 2 - 0.8), 1.45, SH.z - SD / 2 + 0.25);
const DJ0 = v3(SH.x - (SW - 2) / 2 + 7 * ((SW - 2) / 15), 0.45 + 3 * 0.72 + 0.025, SH.z - SD / 2 + 0.25);
const dusty = mkJar({ k: 1.5, dusty: true, puffs: 14, dark: true, seed: 99, text: 'GRIMSBY, 12', font: 34 });
const cobweb = new THREE.Mesh(new THREE.PlaneGeometry(0.3, 0.3), new THREE.MeshBasicMaterial({ map: canvasTex(128, 128, (g, W, H) => { g.strokeStyle = 'rgba(240,240,240,.7)'; g.lineWidth = 2; for (let i = 0; i < 8; i++) { g.beginPath(); g.moveTo(0, 0); g.lineTo(Math.cos(i / 16 * Math.PI) * W, Math.sin(i / 16 * Math.PI) * H); g.stroke(); } for (let r = 20; r < 128; r += 22) { g.beginPath(); g.arc(0, 0, r, 0, Math.PI / 2); g.stroke(); } }), transparent: true, depthWrite: false }));
cobweb.position.copy(DJ0).add(v3(0.0, 0.3, 0.12)); scene.add(cobweb);
// counter props: the open jar (for the sale), the cash register, a brass bell, coins
const saleJar = mkJar({ k: 1.1, puffs: 0, text: 'FOUNTAIN', font: 30 }); const tinyJar = mkJar({ k: 0.8, puffs: 1, text: 'HOMEWRK', font: 30 });
const reg = new THREE.Group(); box(0.5, 0.3, 0.4, mat(0xb8902a, { metalness: 0.7, roughness: 0.3 }), 0, 0.15, 0, reg); box(0.4, 0.12, 0.05, mat(0x1a1a1a), 0, 0.36, -0.1, reg); reg.position.set(SH.x - 1.45, CTOP, SH.z - 0.75); scene.add(reg);
const coinM = mat(0xd8a828, { metalness: 0.55, roughness: 0.4 });
const mkCoin = (half = false) => { const c = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.012, 18, 1, false, 0, half ? Math.PI : Math.PI * 2), coinM); c.castShadow = true; scene.add(c); return c; };
const COINS = []; for (let i = 0; i < 24; i++) COINS.push(mkCoin()); const halfCoin = mkCoin(true);
const TUEJ = []; for (let i = 0; i < 7; i++) TUEJ.push(mkJar({ puffs: 2, seed: 70 + i, text: 'TUE', font: 50 }));
const MIAJ = []; for (let i = 0; i < 6; i++) MIAJ.push(mkJar({ puffs: 2 + (i % 2), seed: 80 + i, text: ['FOUNTAIN', 'LEGO', 'HOMEWRK', 'RAIN', 'OOPS', 'TEST'][i], font: 30 }));
const crateM = new THREE.Group(); box(0.75, 0.05, 0.4, woodM, 0, 0.025, 0, crateM); for (const s of [-1, 1]) { box(0.75, 0.16, 0.03, woodM, 0, 0.1, s * 0.19, crateM); box(0.03, 0.16, 0.4, woodM, s * 0.36, 0.1, 0, crateM); } scene.add(crateM);
const pouch = new THREE.Mesh(new THREE.SphereGeometry(0.1, 12, 8), mat(0x8a5a3a, { roughness: 0.95 })); pouch.scale.set(1, 1.2, 0.9); cyl(0.03, 0.05, 0.06, mat(0x6a3a2a), 0, 0.12, 0, pouch, 8); scene.add(pouch);
const shopLamp = new THREE.PointLight(0xffc880, 5, 10, 1.6); shopLamp.position.set(SH.x, 3.0, SH.z - 0.5); scene.add(shopLamp);
for (const x of [-1.5, 1.5]) { const sh = cyl(0.25, 0.12, 0.2, mat(0x3a2a1a), SH.x + x, 3.3, SH.z - 0.5, scene, 14); const b = new THREE.Mesh(new THREE.SphereGeometry(0.08, 10, 8), new THREE.MeshBasicMaterial({ color: 0xffe0a0 })); b.position.set(SH.x + x, 3.18, SH.z - 0.5); scene.add(b); }
const shopFront = new THREE.Group(); { const fm = mat(0x5a4a6a, { roughness: 0.9 }); box(SW, 0.6, 0.12, fm, 0, SHH - 0.3, 0, shopFront); box(2.6, SHH - 0.6, 0.12, fm, -SW / 2 + 1.3, (SHH - 0.6) / 2, 0, shopFront); box(2.6, SHH - 0.6, 0.12, fm, SW / 2 - 1.3, (SHH - 0.6) / 2, 0, shopFront);
  const win = new THREE.Mesh(new THREE.PlaneGeometry(SW - 5.2 - 1.2, SHH - 1.4), new THREE.MeshBasicMaterial({ color: 0xbfe0f4 })); win.position.set(-0.6, 1.6, -0.07); win.rotation.y = Math.PI; shopFront.add(win);
  box(1.1, 2.3, 0.1, mat(0x3a2a4a), SW / 2 - 3.2, 1.15, 0, shopFront); box(SW - 5.2 - 1.2, 0.9, 0.12, fm, -0.6, 0.45, 0, shopFront); }
shopFront.position.set(SH.x, 0, SH.z + SD / 2); scene.add(shopFront);
// ================= GRANDPA'S KITCHEN (x = +400) =================
const KI = v3(400, 0, 0), KW = 9, KD = 7, KH = 3.4;
const kitR = room({ w: KW, d: KD, h: KH, wall: 0xf4e4c4, stripe: 0x8a5a3a, floorColor: 0xa87a4e, windowWall: 'left', windows: 2 }); kitR.position.copy(KI); scene.add(kitR);
const stove = kitchenStove(); stove.position.set(KI.x - 2.2, 0, KI.z - KD / 2 + 0.45); scene.add(stove);
const cup = cupboard(); cup.position.set(KI.x + 1.6, 0, KI.z - KD / 2 + 0.4); scene.add(cup);
const pnt = painting({ seed: 7 }); pnt.position.set(KI.x + 0.0, 2.1, KI.z - KD / 2 + 0.03); scene.add(pnt);
const kp = plant({ seed: 3 }); kp.position.set(KI.x + 3.6, 0, KI.z - KD / 2 + 0.6); scene.add(kp);
const kTable = tableK({ w: 1.6, d: 0.95, h: 0.95 }); kTable.position.set(KI.x, 0, KI.z + 0.3); scene.add(kTable); const KTOP = 0.97;
const ch1 = chair(0x6a3a2a); ch1.position.set(KI.x - 1.05, 0, KI.z + 0.45); ch1.rotation.y = Math.PI / 2 - 0.35; ch1.scale.setScalar(1.25); scene.add(ch1);
const ch2 = chair(0x6a3a2a); ch2.position.set(KI.x + 1.05, 0, KI.z + 0.45); ch2.rotation.y = -Math.PI / 2 + 0.35; ch2.scale.setScalar(1.25); scene.add(ch2);
const kLamp = new THREE.PointLight(0xffd090, 4, 10, 1.6); kLamp.position.set(KI.x, 2.8, KI.z + 0.3); scene.add(kLamp);
{ const sh = cyl(0.35, 0.18, 0.25, mat(0xc8503a), KI.x, 2.95, KI.z + 0.3, scene, 16); const b = new THREE.Mesh(new THREE.SphereGeometry(0.09, 10, 8), new THREE.MeshBasicMaterial({ color: 0xfff0c0 })); b.position.set(KI.x, 2.8, KI.z + 0.3); scene.add(b); cyl(0.01, 0.01, 0.5, mat(0x222222), KI.x, 3.2, KI.z + 0.3); }
const kitFront = new THREE.Group(); { const fm = mat(0xf4e4c4, { roughness: 0.9 }); box(KW, KH, 0.12, fm, 0, KH / 2, 0, kitFront); const fr = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 1.2), new THREE.MeshBasicMaterial({ color: 0xbfe0ff })); fr.position.set(-1.6, 1.7, -0.07); fr.rotation.y = Math.PI; kitFront.add(fr); box(1.0, 2.2, 0.06, mat(0x6a8a5a), 2.2, 1.1, -0.07, kitFront); }
kitFront.position.set(KI.x, 0, KI.z + KD / 2); scene.add(kitFront);
// pancakes: burnt stack, the pan, the plate
const pcM = mat(0x5a3414, { roughness: 0.9 }), pcEdge = mat(0x2a1a0a, { roughness: 1 });
const mkStack = (n) => { const g = new THREE.Group(); const pl = cyl(0.2, 0.18, 0.025, mat(0xf4f0e8, { roughness: 0.3 }), 0, 0.012, 0, g, 24); for (let i = 0; i < n; i++) { const p = cyl(0.14 - i * 0.004, 0.145 - i * 0.004, 0.028, i % 2 ? pcM : pcEdge, (hash(i) - 0.5) * 0.02, 0.04 + i * 0.03, 0, g, 18); p.rotation.y = i; } scene.add(g); return g; };
const stack = mkStack(5), stack2 = mkStack(3);
const pan = new THREE.Group(); cyl(0.17, 0.15, 0.05, mat(0x2a2a2e, { metalness: 0.6, roughness: 0.4 }), 0.25, 0, 0, pan, 20); box(0.28, 0.025, 0.04, mat(0x1a1a1a), 0.0, 0.0, 0, pan); const panCake = cyl(0.12, 0.12, 0.025, pcEdge, 0.25, 0.04, 0, pan, 16); scene.add(pan);
const panSmoke = smoke(v3(KI.x - 2.2, 1.2, KI.z - KD / 2 + 0.5), { count: 8, height: 1.6, size: 0.15 }); scene.add(panSmoke);
const letter = new THREE.Mesh(new THREE.PlaneGeometry(0.22, 0.3), new THREE.MeshStandardMaterial({ map: canvasTex(110, 150, (g, W, H) => { g.fillStyle = '#f8f4ea'; g.fillRect(0, 0, W, H); g.fillStyle = '#b02a2a'; g.font = 'bold 18px Arial'; g.textAlign = 'center'; g.fillText('NOTICE', W / 2, 26); g.fillStyle = '#555'; for (let i = 0; i < 6; i++) g.fillRect(14, 44 + i * 16, W - 28 - (i % 2) * 20, 5); }), side: THREE.DoubleSide })); scene.add(letter);
const cake = new THREE.Group(); cyl(0.26, 0.26, 0.22, mat(0xf4c8d8, { roughness: 0.6 }), 0, 0.11, 0, cake, 28); cyl(0.27, 0.27, 0.04, mat(0xffffff), 0, 0.22, 0, cake, 28);
for (const [x, z] of [[-0.06, 0], [0.06, 0]]) { cyl(0.012, 0.012, 0.14, mat(0x6aa8e8), x, 0.31, z, cake, 8); const fl = new THREE.Mesh(new THREE.SphereGeometry(0.018, 8, 6), new THREE.MeshBasicMaterial({ color: 0xffc040 })); fl.scale.y = 1.7; fl.position.set(x, 0.4, z); cake.add(fl); } scene.add(cake);
const BALL = []; for (let i = 0; i < 5; i++) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.2, 14, 10), mat([0xe84a5f, 0xf6c445, 0x3fb8af, 0x7a5cff, 0xff8c42][i], { roughness: 0.3 })); b.scale.y = 1.2; b.position.set(KI.x - 3 + i * 0.4 + (i > 2 ? 4.2 : 0), 2.4 + hash(i) * 0.4, KI.z - KD / 2 + 0.5 + hash(i + 3) * 0.6); scene.add(b); BALL.push(b); }
const kBunt = bunting(v3(KI.x - 3.5, 2.9, KI.z - KD / 2 + 0.2), v3(KI.x + 3.5, 2.9, KI.z - KD / 2 + 0.2), { count: 14 }); scene.add(kBunt);
const hat = new THREE.Mesh(new THREE.ConeGeometry(0.12, 0.3, 16), new THREE.MeshStandardMaterial({ map: canvasTex(64, 64, (g, W, H) => { for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? '#ffd24a' : '#e84a7a'; g.fillRect(0, i * 8, W, 8); } }) })); scene.add(hat);
const horn = new THREE.Group(); cyl(0.012, 0.03, 0.2, mat(0xe84a7a), 0, 0.1, 0, horn, 10); const hornTip = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.2, 8), mat(0xffd24a)); hornTip.position.y = 0.3; horn.add(hornTip); scene.add(horn);
const piggy = new THREE.Group(); { const pm = mat(0xf4a0b8, { roughness: 0.4 }); const b = new THREE.Mesh(new THREE.SphereGeometry(0.16, 18, 14), pm); b.scale.set(1.25, 1, 1); b.position.y = 0.17; piggy.add(b); const sn = cyl(0.06, 0.06, 0.05, pm, 0.21, 0.18, 0, piggy, 12); sn.rotation.z = Math.PI / 2;
  for (const [x, z] of [[-0.1, -0.08], [0.1, -0.08], [-0.1, 0.08], [0.1, 0.08]]) cyl(0.03, 0.03, 0.07, pm, x, 0.035, z, piggy, 8); for (const z of [-0.06, 0.06]) { const ear = new THREE.Mesh(new THREE.ConeGeometry(0.04, 0.07, 8), pm); ear.position.set(0.12, 0.31, z); piggy.add(ear); }
  const ey = mat(0x1a1a1a); for (const z of [-0.05, 0.05]) { const ee = new THREE.Mesh(new THREE.SphereGeometry(0.015, 8, 6), ey); ee.position.set(0.18, 0.23, z); piggy.add(ee); } box(0.08, 0.01, 0.02, mat(0x1a1a1a), 0, 0.33, 0, piggy); } scene.add(piggy);
const SHARDS = []; for (let i = 0; i < 10; i++) { const sh = new THREE.Mesh(new THREE.TetrahedronGeometry(0.05 + hash(i) * 0.04), mat(0xf4a0b8, { roughness: 0.4 })); scene.add(sh); SHARDS.push(sh); }

// ================= CAST =================
const mk = (name, o) => { const a = makeBlockAvatar({ shoes: 0xf4f4f4, elbows: true, ...o }); a.name = name; a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x * 0.5)); scene.add(a); rimShade(a); return a; };
const mia = mk('Mia', { seed: 801, scale: 0.3, skin: 0xf4d0b4, shirt: 'puffer', color: 0xf2c230, sleeve: 0xf2c230, pants: 0x2a3a6a, shoes: 0xe84a4a, hair: { style: 'ponytail', color: 0xc8442a }, face: { lashes: true, freckles: true } });
const opa = mk('Grandpa Ollie', { seed: 802, scale: 0.32, skin: 0xecc6a8, shirt: 'coat', color: 0x6a8a5a, sleeve: 0x6a8a5a, pants: 0x5a4a3a, shoes: 0x3a2a1a, hair: { style: 'slick', color: 0xe8e8e8 }, glasses: 'round', face: { mustache: 0xe0e0e0 } });
const grim = mk('Mr. Grimsby', { seed: 803, scale: 0.34, skin: 0xd8c0b0, shirt: 'coat', color: 0x3a2a4a, sleeve: 0x3a2a4a, pants: 0x2a2230, shoes: 0x1a1a1a, hair: { style: 'slick', color: 0x8a8a90 }, glasses: 'round', face: { mustache: 0x7a7a80 } });
const leo = mk('Leo', { seed: 804, scale: 0.3, skin: 0xe8c0a0, shirt: 'tee', color: 0x3a8ad0, sleeve: 0x3a8ad0, pants: 0x4a4a52, hair: { style: 'swoop', color: 0xe8c860 }, face: {} });
const tue = mk('Tuesday Man', { seed: 805, scale: 0.32, skin: 0xc8946a, shirt: 'jacket', color: 0x5a6a7a, sleeve: 0x5a6a7a, pants: 0x3a3a44, shoes: 0x1a1a1a, hair: { style: 'buzz', color: 0x2a2a2a }, face: {} });
const ex1 = mk('Kid', { seed: 806, scale: 0.26, skin: 0x8a5a3a, shirt: 'puffer', color: 0xe84a7a, sleeve: 0xe84a7a, pants: 0x3a4a6a, hair: { style: 'curly', color: 0x1a1210 }, face: { lashes: true } });
const ex2 = mk('Lady', { seed: 807, scale: 0.31, skin: 0xf0d0b8, shirt: 'jacket', color: 0x3aa08a, sleeve: 0x3aa08a, pants: 0x4a3a5a, hair: { style: 'bob', color: 0x3a2418 }, face: { lashes: true } });
const ex3 = mk('Man', { seed: 808, scale: 0.32, skin: 0xd8a888, shirt: 'tee', color: 0xd87a2a, sleeve: 0xd87a2a, pants: 0x2a2a30, hair: { style: 'swoop', color: 0x5a3a22 }, face: {} });
const CAST = [mia, opa, grim, leo, tue, ex1, ex2, ex3];
const T = storyTools(stage, TL, {}); const { put, act, headP } = T;
const HL = roleHL({ gold: /mia|grandpa|grimsby|you/i, key: /cloud|sell|sold|shop|buys|jar|coins?|vintage/i, red: /bad|sad|forgotten|quieter|tuesday|weak|burnt|worst/i, green: /back|free|perfect|love|everything|better/i });
const lens = addLens(stage);
const end = endCard({ t0: vs('q') + 0.2, teaser: 'Which bad day would YOU sell first? 👇', cta: 'FOLLOW', share: 'Send this to someone having a bad day ☁️' });
const CUTS = [['dip', s(2), { half: 0.2 }], ['dip', ST.IN2, { half: 0.12, max: 0.6 }], ['dip', s(3), { half: 0.22 }], ['whip', vs('lego') + 0.85], ['whip', ST.SHOP4 - 0.05], ['whip', vs('tuesdays') - 0.05], ['dip', s(5), { half: 0.2 }],
  ['dip', ST.BDAY5 - 0.1, { half: 0.18 }], ['dip', s(6), { half: 0.3, max: 0.85 }], ['zoomBlur', ST.STORM6], ['dip', s(7), { half: 0.15 }], ['whip', ST.RUN7[0] - 0.05], ['whip', ST.RUN7[1] - 0.02], ['dip', s(8), { half: 0.15, max: 0.6 }],
  ['zoomBlur', ST.LABEL8[0]], ['dip', s(9), { half: 0.3, max: 0.85 }]];
const cut = cuts(cv, CUTS);
// ---------- helpers ----------
const mix = (...ps) => ps.reduce((a, p) => { for (const k in p) a[k] = (a[k] || 0) + (p[k] || 0); return a; }, {});
const K = (cam, look, fov = 46) => ({ cam, look, fov, raw: true });
const KM = (t, t0, t1, c0, c1, l0, l1, fov = 46) => { const u = E.inOut(clamp((t - t0) / Math.max(0.01, t1 - t0))); return { cam: c0.clone().lerp(c1, u), look: l0.clone().lerp(l1, u), fov, raw: true }; };
// close-up by WORLD angle (dragon1 lesson): camera in front of the face at distance d
const CU = (av, ang, d = 1.5, o = {}) => { const h = headP(av), k = av.scale.x / 0.3; return K(h.clone().add(v3(Math.sin(ang) * d * k, (o.h ?? 0.05) * k, Math.cos(ang) * d * k)), h.clone().add(v3(o.lx ?? 0, (o.ly ?? -0.14) * k, 0)), o.fov ?? 36); };
const CUM = (t, t0, t1, av, ang, d0, d1, o = {}) => { const a = CU(av, ang, d0, o), b = CU(av, ang, d1, o); return KM(t, t0, t1, a.cam, b.cam, a.look, b.look, a.fov); };
const turn = (a, b, u) => { const d = ((b - a + Math.PI) % (Math.PI * 2) + Math.PI * 2) % (Math.PI * 2) - Math.PI; return a + d * E.inOut(clamp(u)); };
const GO = (av, t, t0, dur, a, b, endRy, turnAt, strideK = 2.4) => { const dx = b[0] - a[0], dz = b[1] - a[1], L = Math.hypot(dx, dz), d = travel(t, t0, dur, L), u = L ? d / L : 1, ry0 = Math.atan2(dx, dz);
  const ry = endRy == null ? ry0 : turn(ry0, endRy, (t - (turnAt ?? t0 + dur)) / 0.45); put(av, a[0] + dx * u, a[1] + dz * u, ry, 0);
  const moving = t > t0 && t < t0 + dur, amt = moving ? clamp(Math.min(t - t0, t0 + dur - t) / 0.25) : 0; return { pose: walk(d, strideK * av.scale.x, amt), moving, done: t >= t0 + dur }; };
const STICK = (id, text, t0, o = {}) => T.S(id, text, null, t0, { x: o.x ?? 540, y: o.y ?? 430, dur: o.dur ?? 1.4, size: o.size ?? 84, color: o.color ?? '#ffd24a', rot: o.rot ?? -4, anim: 'auto' });
const handP = (av, h = 'R') => { const m = new THREE.Object3D(); scene.add(m); grip(av, m, { hand: h, kind: 'fist' }); av.updateMatrixWorld(true); const p = m.getWorldPosition(v3(0, 0, 0)); m.parent.remove(m); return p; };
const free = o => { if (o.parent !== scene) scene.attach(o); };
const at = (o, x, y, z, ry = 0) => { free(o); o.visible = true; o.position.set(x, y, z); o.rotation.set(0, ry, 0); };
const WAVE = t => ({ armRz: 2.5 + Math.sin(t * 12) * 0.35, elbowRz: 0.3 });
const SNIFF = { bodyX: 0.35, headX: 0.15, armLx: -0.4, armRx: -0.4 };
const HUG = { armLx: -1.5, armRx: -1.5, armLz: 0.5, armRz: -0.5, elbowLx: -0.6, elbowRx: -0.6 };
const hideAll = () => { CAST.forEach(a => { a.visible = false; a.rotation.set(0, 0, 0); a.scale.y = a.scale.x; }); CLOUDS.forEach(c => c.visible = false);
  [lego, saleJar, tinyJar, dusty, crateM, pouch, ...COINS, halfCoin, ...TUEJ, ...MIAJ, stack, stack2, pan, letter, cake, hat, horn, piggy, ...SHARDS, ...SPL].forEach(o => o.visible = false);
  BALL.forEach(b => b.visible = false); kBunt.visible = false; [saleJar, tinyJar, dusty, pouch, stack, stack2, pan, letter, horn, hat, lego, ...COINS, halfCoin].forEach(free); flash.intensity = 0; };
// standing spots
const CUST = v3(SH.x + 0.1, 0, SH.z + 0.25), GRIMP = v3(SH.x - 0.2, 0, SH.z - 1.55);
const OPA_SEAT = [KI.x - 0.95, KI.z + 0.45], MIA_SEAT = [KI.x + 0.95, KI.z + 0.45];
const sitOpa = (t, face, p = {}, look) => { put(opa, OPA_SEAT[0], OPA_SEAT[1], Math.PI / 2 - 0.35, T.sitY(opa, 0.62)); act(opa, face, mix(T.SIT, bodyLife(t, 802, { calm: 1 }), look ? lookAt(opa, look) : {}, p), 0.25); };
const sitMia = (t, face, p = {}, look) => { put(mia, MIA_SEAT[0], MIA_SEAT[1], -Math.PI / 2 + 0.35, T.sitY(mia, 0.62)); act(mia, face, mix(T.SIT, bodyLife(t, 801, { calm: 1 }), look ? lookAt(mia, look) : {}, p), 0.25); };
const grimAt = (t, face = 'flat', p = {}, look) => { put(grim, GRIMP.x, GRIMP.z, 0, 0); act(grim, face, mix(bodyLife(t, 803, { calm: 1 }), look ? lookAt(grim, look) : {}, p), 0.15); };
const miaAtCounter = (t, face, p = {}, look) => { put(mia, CUST.x, CUST.z, Math.PI, 0); act(mia, face, mix(bodyLife(t, 801, { calm: 0.7 }), look ? lookAt(mia, look) : {}, p), 0.3); };
let sat = 1.1, front = null, flashI = 0;
window.renderAt = function (t) {
  T.begin(t); hideAll(); end.update(t);
  const sc = TL.scenes.find(x => t >= x.start && t < x.end) || TL.scenes[TL.scenes.length - 1];
  let C, mood = 'bright', inside = false, lo = { t, grain: 0.035, ca: 0.15 }, night = 0; sat = 1.1; front = null;
  switch (sc.id) {
    case 1: { // HOOK — waving at Leo, slip, SPLASH, the cloud pops over her head
      put(leo, F.x + 3.4, F.z + 1.4, -1.75, 0);
      const fallU = clamp((t - ST.SLIP1) / (ST.SPLASH1 - ST.SLIP1 + 0.1));
      if (t < ST.SLIP1) { const g = GO(mia, t, -0.4, 1.6, [F.x - 2.6, F.z + 2.35], [F.x - 0.2, F.z + 2.35], null); act(mia, 'beam', mix(g.pose, t > 0.15 ? { armRz: 2.4 + Math.sin(t * 12) * 0.3, elbowRz: 0.3 } : {}, lookAt(mia, headP(leo))), 0.5); act(leo, 'smile', mix(bodyLife(t, 804), lookAt(leo, headP(mia))), 0.3); }
      else if (t < ST.SPLASH1 + 0.1) { const p0 = v3(F.x - 0.7, 0, F.z + 2.35), p1 = v3(F.x - 0.5, 0, F.z + 1.4); const p = p0.lerp(p1, E.in(fallU)); put(mia, p.x, p.z, Math.PI / 2, Math.sin(fallU * Math.PI) * 0.35 - fallU * 0.15); mia.rotation.x = -E.in(fallU) * 1.2; act(mia, 'scared', { armLz: -2.6, armRz: 2.6, legL: -0.6 * fallU, legR: 0.4 }, 0.6); act(leo, 'surprise', lookAt(leo, headP(mia)), 0.3); }
      else { put(mia, F.x - 0.5, F.z + 1.25, 0.25, T.sitY(mia, 0.36)); act(mia, t > ST.POOF1 + 0.3 ? 'sad' : 'blank', mix(T.SIT, { armLz: -0.6, armRz: 0.6, headX: t > ST.POOF1 + 0.4 ? 0.12 : 0 }, bodyLife(t, 801, { calm: 1 })), 0.2);
        act(leo, t > ST.LEO1[0] + 0.4 ? 'laugh' : 'surprise', mix(bodyLife(t, 804), lookAt(leo, headP(mia)), t > ST.LEO1[0] + 0.4 ? { armRx: -1.6, armRz: 0.1, bodyX: 0.15 } : { armLx: -1.6, elbowLx: -2.0 }), 0.3); }
      if (t > ST.SPLASH1 - 0.05) SPL.forEach((d, i) => { const u = t - ST.SPLASH1 + 0.05; if (u > 0.9) return; d.visible = true; const a = hash(i) * 6.28, v = 1.2 + hash(i + 5) * 1.8; d.position.set(F.x - 0.5 + Math.cos(a) * v * u * 0.6, 0.4 + (2.5 + hash(i + 9) * 2) * u - 6 * u * u, F.z + 1.3 + Math.sin(a) * v * u * 0.6); });
      if (t > ST.POOF1) cloudOn(miaCloud, mia, t, (t - ST.POOF1) / 0.35);
      if (t < ST.SLIP1) C = K(v3(mia.position.x + 0.9, 1.45, F.z + 5.6), headP(mia).add(v3(0.2, -0.35, 0)), 44);
      else if (t < 1.75) C = K(v3(F.x - 3.6, 1.3, F.z + 4.8), v3(F.x - 0.5, 0.7, F.z + 1.4), 48);                      // wide side: the splash
      else if (t < ST.LEO1[0]) { C = CUM(t, 1.75, ST.LEO1[0], mia, 0.25, 2.4, 1.6, { ly: 0.05, h: 0.25 }); lo.focusOn = headP(mia); }   // push in: the cloud pops
      else if (t < ST.LEO1[1]) { C = CU(leo, -1.75, 2.0); lo.focusOn = headP(leo); }                                    // Leo: surprise → laugh
      else C = K(v3(F.x - 0.2, 0.75, F.z + 3.6), v3(F.x - 0.5, 1.0, F.z + 1.2), 44);                                     // low: Mia in the fountain, raining
      break; }
    case 2: { // THE SHOP — walk in dripping, Grimsby sniffs the cloud like wine: VINTAGE. FIVE COINS. The cloud gets sucked into a jar.
      if (t < ST.IN2) {
        const g = GO(mia, t, s(2), ST.DOOR2 - s(2) + 0.2, [5.2, -9.5], [8.4, -14.2], null); act(mia, 'sad', mix(g.pose, bodyLife(t, 801, { calm: 1 })), 0.3); cloudOn(miaCloud, mia, t, 1);
        put(ex2, 3.2, -11.5, 0.6, 0); act(ex2, 'surprise', mix(bodyLife(t, 807), lookAt(ex2, headP(mia))), 0.3);
        C = t < ST.DOOR2 - 0.3 ? KM(t, s(2), ST.DOOR2, v3(6.0, 0.7, -6.6), v3(6.5, 0.9, -8.2), v3(8.9, 2.5, -15.5), v3(8.9, 2.8, -15.5), 56) : K(v3(8.4, 1.5, -9.6), v3(8.9, 2.9, -14.9), 50);
        lo.focusOn = shopSign.position;
      } else {
        inside = true; mood = 'bright'; grimAt(t, t > ST.SNIFF2 && t < ST.SNIFF2 + 1.4 ? 'sleep' : 'flat', t > vs('sniff') + 0.3 && t < vs('vintage') ? SNIFF : {}, t < ST.SUCK2 ? headP(mia).add(v3(0, 0.6, 0)) : saleJar.position);
        const enter = clamp((t - ST.IN2) / 0.9); if (enter < 1) { put(mia, CUST.x + 1.6 - 1.6 * E.out(enter), CUST.z + 0.6 - 0.6 * enter, Math.PI - 0.6 * (1 - enter), 0); act(mia, 'sad', walk(enter * 2.4, 0.7, 1 - enter), 0.3); }
        else miaAtCounter(t, t > ST.SUN2 ? 'beam' : t > ST.SUCK2 ? 'surprise' : 'sad', t > ST.SUN2 ? { armLz: -2.4, armRz: 2.4 } : {}, headP(grim));
        at(saleJar, SH.x + 0.05, CTOP, SH.z - 0.55); saleJar.userData.lid.visible = t > ST.LID2; saleJar.userData.lid.position.y = 0.27 + Math.max(0, 0.3 - (t - ST.LID2) * 1.2);
        if (t > ST.COINS2) for (let i = 0; i < 5; i++) at(COINS[i], SH.x + 0.55 + i * 0.07, CTOP + 0.006 + Math.max(0, 0.15 - (t - ST.COINS2 - i * 0.08) * 1.5), SH.z - 0.3);
        if (t < ST.SUCK2) cloudOn(miaCloud, mia, t, 1);
        else if (t < ST.LID2) { const u = E.in(clamp((t - ST.SUCK2) / 0.55)); cloudOn(flyCloud, mia, t, 1, { s: 1 - u * 0.85, at: headP(mia).add(v3(0, 0.6, 0)).lerp(saleJar.position.clone().add(v3(0, 0.2, 0)), u), dry: true }); }
        if (t > vs('vintage') + 1.9) STICK('vin', 'VINTAGE 🍷', vs('vintage') + 1.9, { dur: 1.2, y: 420 });
        if (t > ST.SUN2) STICK('five', '+5 🪙', ST.SUN2, { dur: 1.3, y: 430, color: '#7dffa8' });
        if (t < vs('sniff') - 0.1) C = KM(t, ST.IN2, vs('sniff'), v3(SH.x - 2.4, 1.9, SH.z + 3.1), v3(SH.x - 2.0, 1.8, SH.z + 2.7), v3(SH.x + 0.0, 1.3, SH.z - 1.6), v3(SH.x - 0.1, 1.3, SH.z - 1.5), 52);   // wide: shelves full of jars
        else if (t < vs('vintage')) { C = K(v3(SH.x + 0.8, 1.75, SH.z + 1.3), v3(SH.x - 0.1, 1.55, SH.z - 0.9), 44); lo.focusOn = headP(grim); }   // side two-shot: the sniff
        else if (t < ST.COINS2 - 0.15) { C = CUM(t, vs('vintage'), ST.COINS2, grim, 0.6, 1.9, 1.6, { h: 0.0 }); lo.focusOn = headP(grim); }   // over the counter: deadpan Grimsby
        else if (t < ST.SUCK2 - 0.05) { C = K(v3(SH.x + 1.0, 1.65, SH.z + 0.75), v3(SH.x + 0.7, CTOP, SH.z - 0.3), 40); lo.focusOn = COINS[2].position; }   // insert: five coins
        else if (t < ST.SUN2) C = K(v3(SH.x + 1.0, 1.8, SH.z + 1.5), v3(SH.x - 0.05, 1.45, SH.z - 0.6), 48);                   // the cloud flies into the jar
        else { C = CUM(t, ST.SUN2, e(2), mia, Math.PI - 0.55, 1.8, 1.5); lo.focusOn = headP(mia); front = 'shop'; }                 // Mia beams
      }
      break; }
    case 3: { // GRANDPA'S KITCHEN — burnt pancakes ritual. "Today Mia had already sold hers." His smile freezes.
      inside = true;
      const atStove = t < ST.PLATE3 + 1.0; const stoveP = v3(KI.x - 2.2, 0, KI.z - KD / 2 + 1.25);
      if (atStove) { const flip = clamp((t - ST.FLIP3) / 0.6); put(opa, stoveP.x, stoveP.z, Math.PI + (t > ST.PLATE3 ? E.inOut(clamp((t - ST.PLATE3) / 0.6)) * Math.PI * 0.8 : 0), 0);
        act(opa, 'smile', mix(bodyLife(t, 802, { calm: 1 }), { armRx: -1.0 - (flip > 0 && flip < 1 ? Math.sin(flip * Math.PI) * 0.6 : 0), elbowRx: -0.4 }), 0.3);
        if (t < ST.PLATE3) { pan.visible = true; grip(opa, pan, { hand: 'R', kind: 'fist' }); panCake.position.y = 0.04 + Math.sin(flip * Math.PI) * 0.5; panCake.rotation.x = flip * Math.PI; }
        else { stack.visible = true; free(stack); stack.position.copy(handP(opa, 'R')).add(v3(0, -0.02, 0)); } }
      else { const g = GO(opa, t, ST.PLATE3 + 1.0, 1.4, [KI.x - 1.6, KI.z - 1.6], [OPA_SEAT[0] - 0.3, OPA_SEAT[1] - 0.6], 1.35);
        act(opa, t > ST.FREEZE3 ? 'worried' : 'smile', mix(g.pose, bodyLife(t, 802, { calm: 1 }), t > ST.FREEZE3 ? { armRx: -0.6, elbowRx: -0.3 } : { armRx: -1.0, elbowRx: -0.4 }), 0.3);
        stack.visible = true; free(stack); stack.position.copy(handP(opa, 'R')).add(v3(0, -0.02 - (t > ST.FREEZE3 ? E.out(clamp((t - ST.FREEZE3) / 0.5)) * 0.1 : 0), 0)); }
      sitMia(t, t > ST.SOLD3 ? 'beam' : 'smile', t > ST.SOLD3 && t < ST.SOLD3 + 1.4 ? { armLx: -2.6, armLz: -0.3, elbowLx: -1.5, headZ: 0.15 } : {}, headP(opa));
      if (t > ST.FREEZE3 + 0.4) STICK('frz', '…', ST.FREEZE3 + 0.4, { dur: 1.6, y: 430, color: '#ffffff', size: 110 });
      if (t < vs('taste') - 0.1) C = KM(t, s(3), vs('taste'), v3(KI.x + 2.2, 2.0, KI.z + 3.6), v3(KI.x + 1.7, 1.8, KI.z + 3.0), v3(KI.x - 1.6, 1.0, KI.z - 2.0), v3(KI.x - 1.9, 1.0, KI.z - 2.4), 52);   // wide: the kitchen, the flip
      else if (t < vs('sold') - 0.1) { C = CU(opa, 0.6, 2.0, { ly: -0.12, h: 0.1 }); lo.focusOn = headP(opa); }                 // Grandpa with the plate
      else if (t < ST.FREEZE3) { C = CU(mia, -0.95, 1.8); lo.focusOn = headP(mia); }                                                        // Mia beams, points at her empty head
      else { C = CUM(t, ST.FREEZE3, e(3), opa, 1.15, 1.8, 1.4); lo.focusOn = headP(opa); }                                                   // his smile freezes (slow push)
      break; }
    case 4: { // MONTAGE — Lego (1 coin), homework (weak, half a coin), the Tuesday man, the piggy bank fills up
      if (t < ST.SHOP4) { // plaza: skipping, then the Lego
        const stepT = ST.LEGO4; const g = GO(mia, t, s(4) - 0.4, stepT - s(4) + 0.4, [-3.5, -1.8], [-0.4, -2.2], null); lego.visible = true; at(lego, -0.38, 0.035, -2.15);
        if (t < stepT) act(mia, 'beam', mix(g.pose, { armLz: -0.5, armRz: 0.5 }), 0.5);
        else { const hop = Math.abs(Math.sin((t - stepT) * 11)) * 0.12; put(mia, -0.4, -2.2, 0.4, hop); act(mia, 'angry', { legR: -1.3, armLz: -2.2, armRz: 2.0, headX: -0.1 }, 0.5); cloudOn(legoCloud, mia, t, (t - stepT - 0.12) / 0.3, { s: 0.75 }); }
        C = t < stepT - 0.25 ? KM(t, s(4), stepT, v3(1.6, 1.3, 1.6), v3(1.2, 1.25, 1.2), v3(-2.2, 1.0, -2.0), v3(-0.9, 1.0, -2.1), 48) : t < stepT + 0.3 ? K(v3(0.3, 0.25, -1.2), v3(-0.4, 0.1, -2.15), 40) : CU(mia, 0.4, 1.7);
      } else { inside = true;
        miaAtCounter(t, t < vs('tuesdays') ? 'smile' : t < ST.PIGGY4[0] ? 'surprise' : 'beam', {}, t < vs('tuesdays') ? headP(grim) : headP(tue));
        grimAt(t, 'flat', t > ST.HW4 && t < vs('tuesdays') ? { armRx: -1.4, elbowRx: -0.8 } : {}, t < vs('tuesdays') ? headP(mia) : headP(tue));
        if (t < vs('homework')) { cloudOn(legoCloud, mia, t, 1, { s: 0.75 }); at(COINS[0], SH.x + 0.4, CTOP + 0.006 + Math.max(0, 0.15 - (t - ST.COIN4) * 1.5), SH.z - 0.35); COINS[0].visible = t > ST.COIN4; }
        if (t > ST.HW4 && t < vs('tuesdays')) { tinyJar.visible = true; grip(grim, tinyJar, { hand: 'R', kind: 'fist' }); if (t > ST.HALF4) { at(halfCoin, SH.x + 0.35, CTOP + 0.006 + Math.max(0, 0.15 - (t - ST.HALF4) * 1.5), SH.z - 0.32); } }
        if (t > vs('homework') + 0.95 && t < vs('tuesdays')) STICK('weak', 'WEAK. 😐', vs('homework') + 0.95, { dur: 1.1, y: 420 });
        if (t > vs('tuesdays') - 0.1) { put(tue, CUST.x - 0.85, CUST.z, Math.PI + 0.15, 0); act(tue, 'sleepy', mix(bodyLife(t, 805, { calm: 1 }), lookAt(tue, headP(grim)), t < ST.TUE4 + 0.6 ? { armRx: -1.2, elbowRx: -0.6 } : {}), 0.2);
          TUEJ.forEach((j, i) => { const ti = ST.TUE4 - 0.35 + i * 0.12; j.visible = t > ti; at(j, SH.x - 1.45 + i * 0.2, CTOP + Math.max(0, 0.12 - (t - ti) * 1.2), SH.z - 0.45); if (t < ti) j.visible = false; }); }
        if (t > ST.CASH4) STICK('tue', 'ALL HIS TUESDAYS 💼', ST.CASH4, { dur: 1.4, y: 430, size: 72 });
        if (t > ST.PIGGY4[0]) { at(piggy, SH.x + 0.35, CTOP, SH.z - 0.4, -0.5); for (let i = 0; i < 6; i++) { const ti = ST.PIGGY4[0] + 0.15 + i * 0.32, u = clamp((t - ti) / 0.3); if (t > ti && u < 1) at(COINS[6 + i], SH.x + 0.35, CTOP + 0.7 - u * 0.37, SH.z - 0.4); } }
        if (t < vs('homework')) { C = K(v3(SH.x + 1.35, 1.75, SH.z + 0.55), v3(SH.x + 0.35, CTOP + 0.05, SH.z - 0.35), 40); lo.focusOn = COINS[0].position; }   // ONE coin
        else if (t < vs('tuesdays')) { C = CUM(t, vs('homework'), vs('tuesdays'), grim, 0.65, 1.9, 1.6); lo.focusOn = headP(grim); }  // weak.
        else if (t < ST.PIGGY4[0]) { C = K(v3(SH.x - 1.6, 1.6, SH.z - 2.9), v3(SH.x - 0.4, 1.3, SH.z + 0.2), 50); front = 'shop'; }                               // the Tuesday man, 7 jars
        else { C = KM(t, ST.PIGGY4[0], e(4), v3(SH.x + 1.8, 1.55, SH.z + 1.1), v3(SH.x + 1.5, 1.5, SH.z + 0.8), v3(SH.x + 0.25, 1.2, SH.z - 0.3), v3(SH.x + 0.25, 1.2, SH.z - 0.2), 46); lo.focusOn = piggy.position; }   // piggy fills, Mia beams
      }
      break; }
    case 5: { // NO BAD DAYS — sunny walk, everyone else has a cloud; the colour drains; the grey birthday (sad trombone)
      if (t < ST.BDAY5) {
        sat = lerp(1.1, 0.35, clamp((t - ST.GREY5[0]) / (ST.BDAY5 - ST.GREY5[0])));
        const g = GO(mia, t, s(5) - 0.5, 5.5, [-5.0, -1.4], [2.4, -2.6], null); act(mia, t < ST.GREY5[0] ? 'beam' : t < ST.GREY5[0] + 1.2 ? 'smile' : 'flat', mix(g.pose, bodyLife(t, 801)), 0.4);
        put(ex1, -2.4, -3.6, 0.4, 0); act(ex1, 'cry', bodyLife(t, 806, { calm: 1 }), 0.2); cloudOn(xCloud1, ex1, t, 1, { s: 0.9 });
        put(ex3, 0.4, -4.0, -0.3, 0); act(ex3, 'sad', mix(bodyLife(t, 808, { calm: 1 }), { armRx: -0.5 }), 0.2); cloudOn(xCloud2, ex3, t, 1);
        put(leo, 3.6, -3.2, -1.0, 0); act(leo, 'worried', mix(bodyLife(t, 804), lookAt(leo, headP(mia))), 0.2);
        if (t < vs('quiet')) C = K(v3(mia.position.x + 0.2, 1.45, 2.4), v3(mia.position.x + 0.5, 1.05, -3.2), 54);   // tracking: sun, others have clouds
        else { C = CUM(t, vs('quiet'), ST.BDAY5, mia, mia.rotation.y - 0.3, 2.3, 1.5, { ly: -0.1 }); lo.focusOn = headP(mia); }   // the colour drains, the smile fades
      } else { inside = true; sat = 0.3;
        kBunt.visible = true; BALL.forEach(b => b.visible = true); at(cake, KI.x, KTOP, KI.z + 0.3);
        sitMia(t, 'flat', t > ST.HORN5 - 0.3 ? { armRx: -1.6, elbowRx: -1.8 } : {}, t > ST.HORN5 - 0.3 ? null : headP(opa)); hat.visible = true; free(hat); hat.position.copy(headP(mia)).add(v3(0, 0.42, 0));
        put(opa, KI.x - 0.6, KI.z - 0.6, 0.6, 0); act(opa, 'beam', mix(bodyLife(t, 802), lookAt(opa, headP(mia)), { armLx: -1.3, armRx: -1.3, armLz: 0.45 + Math.abs(Math.sin(t * 9)) * 0.25, armRz: -0.45 - Math.abs(Math.sin(t * 9)) * 0.25, elbowLx: -0.4, elbowRx: -0.4 }), 0.3);
        if (t > ST.HORN5 - 0.3) { horn.visible = true; free(horn); const fd = v3(Math.sin(mia.rotation.y), 0, Math.cos(mia.rotation.y)), hp = headP(mia).addScaledVector(fd, 0.3).add(v3(0, -0.16, 0)); horn.position.copy(hp); const droop = 0.1 + E.out(clamp((t - ST.HORN5 - 0.2) / 0.8)) * 0.9; horn.lookAt(hp.clone().add(fd).add(v3(0, -droop, 0))); horn.rotateX(Math.PI / 2); }
        if (t < ST.BDAY5 + 1.8) C = K(v3(KI.x + 0.2, 1.9, KI.z + 4.3), v3(KI.x + 0.1, 1.15, KI.z + 0.1), 54);        // wide: the grey party
        else if (t < ST.HORN5 - 0.35) { C = CU(mia, -0.9, 1.6); lo.focusOn = headP(mia); }                         // flat face, party hat
        else { C = CU(mia, -1.45, 1.5, { ly: -0.2 }); lo.focusOn = headP(mia); }                                     // the sad horn droops
      }
      break; }
    case 6: { // THE LOW — a letter. Grandpa's BIG storm cloud. Mia can't remember how sad feels. (wordless at the end)
      inside = true; sat = 0.12; mood = 'golden'; kLamp.intensity = 2.5;
      const read = t < ST.STORM6 + 0.8; sitOpa(t, t > ST.LETTER6 + 0.9 ? 'sad' : 'flat', read ? { armLx: -0.9, armRx: -0.9, elbowLx: -0.9, elbowRx: -0.9, headX: 0.3 } : { headX: 0.25, armLx: -0.4, armRx: -0.4 });
      if (read) { letter.visible = true; free(letter); letter.position.copy(handP(opa, 'R').lerp(handP(opa, 'L'), 0.5)).add(v3(0.05, -0.12, 0.0)); letter.rotation.set(-0.9, opa.rotation.y, 0); }
      else { at(letter, KI.x - 0.35, KTOP + 0.003, KI.z + 0.45); letter.rotation.set(-Math.PI / 2, 0, 0.4); }
      if (t > ST.STORM6) { cloudOn(bigCloud, opa, t, (t - ST.STORM6) / 0.4, { up: 1.05, fall: 1.4 }); flash.position.copy(bigCloud.position); flash.intensity = Math.max(0, 1 - (t - ST.STORM6) * 3) * 25; }
      const reach = t > vs('forgot') + 0.4 && t < ST.MOUTH6[0] + 0.3 ? E.inOut(clamp((t - vs('forgot') - 0.4) / 0.8)) * (1 - clamp((t - vs('forgot') - 2.4) / 0.6)) : 0;
      sitMia(t, t > ST.MOUTH6[0] ? (Math.floor((t - ST.MOUTH6[0]) * 1.4) % 2 ? 'surprise' : 'flat') : 'flat', { armRx: -0.9 * reach, armRz: 0.4 * reach, elbowRx: -0.3 * reach }, headP(opa));
      if (t < ST.STORM6) { C = CUM(t, s(6), ST.STORM6, opa, opa.rotation.y - 0.2, 1.9, 1.5, { ly: -0.25 }); lo.focusOn = headP(opa); }   // reading
      else if (t < vs('forgot') + 0.2) C = K(v3(KI.x - 0.1, 1.5, KI.z + 4.4), v3(KI.x - 0.2, 1.45, KI.z + 0.3), 60);            // wide: the storm cloud over him
      else if (t < ST.MOUTH6[0]) { C = K(v3(KI.x - 2.5, 1.6, KI.z + 1.45), headP(mia).lerp(headP(opa), 0.25).add(v3(0, -0.2, 0)), 52); lo.focusOn = headP(mia); }   // over his shoulder: her hand hovers
      else if (t < e(6) - 1.2) { C = CUM(t, ST.MOUTH6[0], e(6) - 1.2, mia, -0.75, 1.85, 1.45); lo.focusOn = headP(mia); }                // wordless: open mouth, nothing
      else C = K(v3(KI.x + 0.1, 3.0, KI.z + 4.6), v3(KI.x, 1.0, KI.z + 0.3), 58);                                                      // high: two at the table, rain on one
      break; }
    case 7: { // THE CHOICE — smash the piggy bank, run, SLAM: "I want them back. All of them."
      sat = 0.15;
      if (t < ST.RUN7[0]) { inside = true; kLamp.intensity = 2.5; mood = 'golden';
        put(mia, KI.x + 0.4, KI.z - 0.5, 0, 0); act(mia, 'determined', mix(bodyLife(t, 801), t < ST.SMASH7 ? { armRx: -2.8, elbowRx: -0.4 } : { armRx: -1.0, elbowRx: -0.2 }), 0.5);
        if (t < ST.SMASH7) at(piggy, KI.x + 0.4, KTOP, KI.z + 0.4, 1.0);
        else SHARDS.forEach((sh, i) => { const u = t - ST.SMASH7, a = hash(i) * 6.28, v = 0.6 + hash(i + 4); sh.visible = true; sh.position.set(KI.x + 0.4 + Math.cos(a) * v * u, Math.max(KTOP + 0.02, KTOP + 0.15 + 2 * u - 5 * u * u), KI.z + 0.4 + Math.sin(a) * v * u); sh.rotation.set(u * 9 + i, u * 7, 0); });
        if (t > ST.SMASH7) for (let i = 0; i < 12; i++) { const u = t - ST.SMASH7, a = hash(i + 20) * 6.28, v = 0.3 + hash(i + 30) * 0.5; at(COINS[i], KI.x + 0.4 + Math.cos(a) * v * Math.min(u, 0.4), Math.max(KTOP + 0.006, KTOP + 0.15 + 1.8 * u - 5 * u * u), KI.z + 0.4 + Math.sin(a) * v * Math.min(u, 0.4)); }
        C = K(v3(KI.x + 0.55, 1.55, KI.z + 2.5), v3(KI.x + 0.4, 1.05, KI.z + 0.1), 44); lo.focusOn = v3(KI.x + 0.4, KTOP + 0.2, KI.z + 0.4);
      } else if (t < ST.RUN7[1]) { const u = clamp((t - ST.RUN7[0]) / (ST.RUN7[1] - ST.RUN7[0])), x = lerp(-2, 6.8, u), z = lerp(-1, -12.0, u);
        put(mia, x, z, Math.atan2(8.8, -11), 0); act(mia, 'determined', run(u * 22, 1.0, 1), 0.6); pouch.visible = true; grip(mia, pouch, { hand: 'R', kind: 'fist' });
        C = K(v3(x + 0.3, 0.7, z - 2.8), v3(x, 1.0, z), 50); lo.focusOn = headP(mia);                                      // action cam in front of the runner
      } else { inside = true;
        miaAtCounter(t, 'determined', t < vs('back') + 0.3 ? { armRx: -1.4, elbowRx: -0.5, bodyX: 0.15 } : {}, headP(grim)); grimAt(t, 'flat', {}, t < e(7) - 1.6 ? headP(mia) : v3(DJ0.x, DJ0.y + 0.2, DJ0.z));
        if (t > ST.SLAM7) for (let i = 0; i < 16; i++) at(COINS[i], SH.x + 0.1 + (hash(i) - 0.5) * 0.5, CTOP + 0.006 + (i % 4) * 0.012, SH.z - 0.3 + (hash(i + 7) - 0.5) * 0.3);
        if (t < vs('back') + 0.1) { C = K(v3(SH.x + 1.3, 1.45, SH.z + 0.15), v3(SH.x + 0.1, CTOP + 0.05, SH.z - 0.3), 42); }        // SLAM: the coins
        else if (t < ve('back') + 0.5) { C = CU(mia, Math.PI + 0.25, 1.45); lo.focusOn = headP(mia); front = 'shop'; }           // determined
        else if (t < e(7) - 1.6) { C = CUM(t, ve('back') + 0.5, e(7) - 1.6, grim, 0.65, 1.9, 1.6); lo.focusOn = headP(grim); }   // Grimsby, silent
        else C = K(v3(SH.x + 1.7, 1.2, SH.z + 2.4), v3(SH.x - 0.3, 2.0, SH.z - 1.8), 52);                                         // low wide: he looks up at the top shelf
      }
      break; }
    case 8: { // THE TWIST — the dusty jar: GRIMSBY, 12. That's why he can't smile. "Take them. Free."
      inside = true; sat = lerp(0.15, 0.3, clamp((t - ST.PUSH8) / 2));
      const reachU = clamp((t - ST.REACH8) / 0.6), down = clamp((t - ST.SLIDE8 - 0.3) / 0.8);
      const gP = t < ST.SLIDE8 + 1.1 ? v3(DJ0.x + 0.2, 0, SH.z - 2.2) : GRIMP; put(grim, gP.x, gP.z, t < ST.SLIDE8 + 1.1 ? Math.PI : 0, 0);
      act(grim, t > ST.TRY8 && t < ST.PUSH8 - 0.3 ? (Math.floor((t - ST.TRY8) * 3) % 2 ? 'worried' : 'flat') : 'flat', mix(bodyLife(t, 803, { calm: 1 }), t < ST.SLIDE8 + 1.1 ? { armRx: -2.8 * E.out(reachU) * (1 - down), elbowRx: -0.2 } : t > ST.PUSH8 && t < ST.PUSH8 + 0.8 ? { armRx: -1.3, armLx: -1.3, bodyX: 0.25 } : {}), 0.15);
      if (t < ST.SLIDE8 + 0.2) at(dusty, DJ0.x, DJ0.y, DJ0.z);
      else if (t < ST.SLIDE8 + 1.1) { dusty.visible = true; free(dusty); dusty.position.copy(handP(grim, 'R')).add(v3(0, -0.12, 0)); dusty.rotation.set(0, Math.PI, 0); }
      else at(dusty, SH.x - 0.35, CTOP, SH.z - 0.65, 0);
      cobweb.visible = t < ST.SLIDE8 + 0.2;
      miaAtCounter(t, t < vs('twelve') ? 'determined' : t < ST.PUSH8 ? 'worried' : t < ST.PUSH8 + 1.2 ? 'surprise' : 'sad', {}, t < ST.SLIDE8 + 1.1 ? dusty.position : t < ST.PUSH8 ? headP(grim) : crateM.position);
      const pu = E.out(clamp((t - ST.PUSH8) / 0.7)); at(crateM, SH.x + 0.45, CTOP, SH.z - 0.75 + pu * 0.45); MIAJ.forEach((j, i) => at(j, crateM.position.x - 0.27 + (i % 3) * 0.27, CTOP + 0.05, crateM.position.z + (i < 3 ? -0.09 : 0.09)));
      at(pouch, SH.x + 0.95, CTOP + 0.1, SH.z - 0.75 + pu * 0.45);
      if (t > ST.LABEL8[0] && t < ST.LABEL8[1] + 0.8) { STICK('lab', 'GRIMSBY, AGE 12', ST.LABEL8[0] + 0.1, { dur: ST.LABEL8[1] - ST.LABEL8[0] + 0.7, y: 380, size: 92, color: '#ffffff', rot: 0 }); }
      if (t > ST.PUSH8 + 0.5) STICK('free', 'FREE.', ST.PUSH8 + 0.5, { dur: 1.4, y: 430, color: '#7dffa8', rot: 0 });
      if (t < ST.SLIDE8 + 1.1) C = K(v3(SH.x + 2.4, 1.4, SH.z - 0.9), v3(DJ0.x + 0.1, 1.85, DJ0.z + 0.6), 56);                          // low: he reaches for the top shelf
      else if (t < ST.LABEL8[0]) C = K(v3(SH.x + 1.4, 1.6, SH.z + 0.6), v3(SH.x - 0.3, 1.2, SH.z - 0.9), 44);                           // the jar on the counter
      else if (t < ST.TRY8) { C = KM(t, ST.LABEL8[0], ST.TRY8, v3(SH.x - 0.3, 1.64, SH.z + 0.75), v3(SH.x - 0.32, 1.59, SH.z + 0.5), v3(SH.x - 0.35, CTOP + 0.35, SH.z - 0.65), v3(SH.x - 0.35, CTOP + 0.35, SH.z - 0.65), 36); lo.focusOn = dusty.position; }   // insert: the dusty jar
      else if (t < ST.PUSH8) { C = CUM(t, ST.TRY8, ST.PUSH8, grim, 0, 1.6, 1.3); lo.focusOn = headP(grim); front = 'shop'; }             // he tries to smile. can't.
      else if (t < ST.PUSH8 + 1.3) C = K(v3(SH.x + 1.8, 1.6, SH.z + 1.0), v3(SH.x + 0.4, 1.1, SH.z - 0.4), 44);                         // he pushes everything back
      else { C = CUM(t, ST.PUSH8 + 1.3, e(8), mia, Math.PI + 0.3, 1.6, 1.35); lo.focusOn = headP(mia); front = 'shop'; }                 // Mia, moved
      break; }
    case 9: { // ENDING — the jars open, little clouds rain on her, she cries… burnt pancakes… the colour floods back
      inside = true; mood = 'golden'; kLamp.intensity = 3;
      sat = lerp(0.15, 1.2, E.inOut(clamp((t - ST.COLOR9[0]) / (ST.COLOR9[1] - ST.COLOR9[0]))));
      at(stack, KI.x - 0.25, KTOP, KI.z + 0.3); at(stack2, KI.x + 0.25, KTOP, KI.z + 0.35); MIAJ.forEach((j, i) => { at(j, KI.x - 0.5 + i * 0.2, KTOP, KI.z + 0.0); j.userData.lid.visible = t < ST.POP9 + i * 0.12; });
      const hugU = E.inOut(clamp((t - ST.HUG9) / 0.7));
      if (hugU <= 0) { sitOpa(t, t > ST.COLOR9[0] + 0.5 ? 'smile' : 'sad', t > ST.EAT9 && t < ST.COLOR9[0] + 1 ? { armRx: -1.4, elbowRx: -1.5 } : {}, headP(mia)); sitMia(t, t < ST.POP9 + 0.6 ? 'worried' : t < vs('felt') + 0.9 ? 'cry' : 'laugh', t > ST.EAT9 && t < ST.COLOR9[0] + 1 ? { armRx: -1.4, elbowRx: -1.6 } : {}, headP(opa)); }
      else { put(opa, OPA_SEAT[0], OPA_SEAT[1], lerp(Math.PI / 2 - 0.35, 0.45, hugU), T.sitY(opa, 0.62)); act(opa, 'laugh', mix(T.SIT, { armRx: -1.1 * hugU, armRz: -1.2 * hugU, elbowRx: -0.5 * hugU }), 0.2);
        const mp = v3(lerp(MIA_SEAT[0], OPA_SEAT[0] + 0.62, hugU), 0, lerp(MIA_SEAT[1], OPA_SEAT[1] + 0.3, hugU)); put(mia, mp.x, mp.z, lerp(-Math.PI / 2 + 0.35, -0.45, hugU), 0); act(mia, 'laugh', mix(walk(hugU * 1.2, 0.7, hugU < 1 ? 1 : 0), { armLx: -1.1 * hugU, armLz: 1.2 * hugU, elbowLx: -0.5 * hugU, bodyZ: 0.12 * hugU }), 0.2); }
      const cu = clamp((t - ST.POP9) / 0.9); if (t > ST.POP9) cloudOn(endCloud, mia, t, cu, { s: lerp(1.0, 0.75, clamp((t - ST.COLOR9[0]) / 3)) });
      cloudOn(bigCloud, opa, t, 1, { up: 1.05, fall: 1.4, s: lerp(1.0, 0.45, E.inOut(clamp((t - ST.COLOR9[0]) / 3))) });
      if (t < ST.EAT9) { C = CU(mia, -0.8, 2.3, { ly: 0.25, h: 0.35, fov: 40 }); lo.focusOn = headP(mia); }      // the jars pop, the clouds come back
      else if (t < ST.COLOR9[0]) { C = K(v3(KI.x + 0.1, 1.6, KI.z + 3.4), v3(KI.x, 1.2, KI.z + 0.3), 60); }                               // both eat (two-shot)
      else if (t < ST.HUG9) { C = CUM(t, ST.COLOR9[0], ST.HUG9, mia, -0.7, 1.8, 1.4); lo.focusOn = headP(mia); }                          // cry → laugh, the colour returns
      else C = KM(t, ST.HUG9, e(9), v3(KI.x - 0.6, 1.5, KI.z + 2.6), v3(KI.x - 0.6, 1.9, KI.z + 3.6), v3(KI.x - 0.62, 1.35, KI.z + 0.6), v3(KI.x - 0.6, 1.45, KI.z + 0.5), 50);   // the hug, pull back
      if (t > vs('q')) { STICK('q1', 'WHICH BAD DAY', vs('q') - 0.05, { dur: 6, y: 300, size: 88, color: '#ffffff', rot: 0 }); STICK('q2', 'WOULD YOU SELL? ☁️', vs('q') + 0.15, { dur: 6, y: 405, size: 88, color: '#ffd24a', rot: 0 }); }
      break; }
  }
  // ---------- world state ----------
  const outdoor = !inside;
  SPRAY.forEach((d, i) => { const u = (t * 0.9 + hash(i)) % 1, a = i / SPRAY.length * 6.28; d.visible = outdoor; d.position.set(F.x + Math.cos(a) * u * 0.75, 2.15 + 0.5 * u - 1.9 * u * u * 1.0, F.z + Math.sin(a) * u * 0.75); });
  flock.visible = dust.visible = bunt.visible = outdoor; sunG.visible = outdoor; sunG.position.copy(camera.position).add(v3(300, 260, -900));
  shopFront.visible = front === 'shop'; kitFront.visible = inside && C && C.cam.x > 200 && C.cam.z < KI.z + KD / 2 - 0.2 && C.look.z > C.cam.z;
  if (sc.id === 2 || sc.id === 4 || sc.id === 7 || sc.id === 8) shopFront.visible = front === 'shop';
  updateAll([dust, flock, bunt, kBunt, panSmoke], t); panSmoke.visible = sc.id === 3 && t < ST.PLATE3 + 0.6;
  if (sc.id !== 6 && sc.id !== 7 && sc.id !== 9) kLamp.intensity = 4;
  if (window.COVER && !window.COVER_RAW) { /* the cover uses COVER_RAW with a custom camera */ }
  if (window.CAMOVR) C = window.CAMOVR(t, C, v3);
  if (!C) C = K(v3(0, 3, 10), v3(0, 2, -10), 50);
  // FLOAT: locked shots drift slowly (dog1 film-gate lesson: static shots read as a slideshow)
  if (C.raw && !window.COVER) { const off = C.cam.clone().sub(C.look), a = Math.sin(t * 0.55) * 0.05 + Math.sin(t * 0.29 + 1) * 0.03; off.applyAxisAngle(v3(0, 1, 0), a); C = { ...C, cam: C.look.clone().add(off).add(v3(0, Math.sin(t * 0.37) * 0.02, 0)) }; }
  wrap.style.filter = Math.abs(sat - 1) < 0.01 ? 'none' : `saturate(${sat.toFixed(3)})${sat < 0.6 ? ` brightness(${(0.92 + sat * 0.13).toFixed(3)})` : ''}`;
  lens.set(lo); const res = T.finish(t, C, { mood, inside, night, HL, bloom: 0.3 }); cut.update(t); return res;
};
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;

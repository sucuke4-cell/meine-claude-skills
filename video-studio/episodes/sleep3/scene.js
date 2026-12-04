// sleep3 — Cozy Nights Ambience video 3: RAINY CHRISTMAS EVE — cottage living room, rain on the window, fireplace with stockings, lit tree (skill sleep-loop-studio + real-rain).
// 3 golden rules: window rule (warm room, rain + misty lamp outside) · ONE story anchor (block cat asleep on the rug; tree + stockings are decor) · zero people.
// Different from sleep1 (A-frame attic + cat): flat-ceiling log cabin, big multi-pane window, armchair + bookshelves, dog on the rug.
// Seamless loop: every motion periodic in LOOP.L (loop_kit.js); camera locked; no text.
import * as THREE from 'three';
import { setupStage } from '../../shared/story_kit.js';
import { LOOP, ph, pwave, pnoise, flicker, dropPath, breathe } from '../../shared/loop_kit.js';
import { fireplace, bookshelf } from '../../shared/room_kit.js';
import { talkingDog } from '../../shared/pet_kit.js';
import { treePine } from '../../shared/world_kit.js';
import { rainStreaks, glassRainPass, splashes, paneRect } from '../../shared/rain_kit.js';

LOOP.L = 24; const L = LOOP.L;
const stage = await setupStage({ vo: {}, duration: L }, { W: 1920, H: 1080, far: 120, vibrance: 0.15, contrast: 0.2, shadowSize: 8 });
const { scene, camera, composer, rig } = stage; if (stage.bloom) stage.bloom.strength = 0.35;
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const rng = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
function tex(w, h, draw, rep = [1, 1]) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); t.anisotropy = 8; return t; }
const M = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.85, ...o });
function box(w, h, d, m, x, y, z, p = scene) { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); b.castShadow = b.receiveShadow = true; p.add(b); return b; }

// ---------- materials: round logs (walls), planks (floor), fabric ----------
const logs = tex(512, 512, (g, w, h) => { const r = rng(8); g.fillStyle = '#d8c4a4'; g.fillRect(0, 0, w, h); for (let i = 0; i < 1800; i++) { g.fillStyle = r() < 0.5 ? 'rgba(255,245,225,.03)' : 'rgba(120,90,60,.025)'; const x = r() * w, y = r() * h, s2 = 6 + r() * 26; g.beginPath(); g.ellipse(x, y, s2, s2 * 0.6, r() * 3, 0, 7); g.fill(); } }, [2, 2.2]);   // warm plaster (cottage), not logs
const planks = tex(1024, 1024, (g, w, h) => { const r = rng(4); for (let i = 0; i < 16; i++) { const c = 60 + r() * 25; g.fillStyle = `rgb(${c + 40},${c + 18},${c - 6})`; g.fillRect(0, i * 64, w, 64); g.fillStyle = 'rgba(20,10,4,.6)'; g.fillRect(0, i * 64, w, 2); g.fillRect(((i * 397) % 900), i * 64, 2, 64); } }, [3, 3]);
const plaid = tex(256, 256, (g, w, h) => { g.fillStyle = '#7a1e1e'; g.fillRect(0, 0, w, h); g.fillStyle = 'rgba(20,20,20,.55)'; for (const x of [40, 160]) { g.fillRect(x, 0, 48, h); g.fillRect(0, x, w, 48); } g.fillStyle = 'rgba(230,200,150,.35)'; for (const x of [110, 230]) { g.fillRect(x, 0, 6, h); g.fillRect(0, x, w, 6); } }, [2, 2]);
const logM = M(0xffffff, { map: logs, roughness: 0.8 }), woodM = M(0xffffff, { map: planks, roughness: 0.75 }), dark = M(0x2a1a10), plaidM = M(0xffffff, { map: plaid, roughness: 1 });

// each wall piece gets its own texture repeat (same log height everywhere — v1 had thinner stripes above/below the window)
const logFor = (w, h) => { const m = logM.clone(); m.map = logs.clone(); m.map.needsUpdate = true; m.map.repeat.set(w / 2.6, h / 2.6); return m; };
// ---------- cabin: back wall with a big 3×2-pane window, side walls, beamed ceiling ----------
const RW = 3.4, BZ = -3, H = 2.9;
const floor = new THREE.Mesh(new THREE.PlaneGeometry(2 * RW, 9), woodM); floor.rotation.x = -Math.PI / 2; floor.position.z = 1.5; floor.receiveShadow = true; scene.add(floor);
const ceil = new THREE.Mesh(new THREE.PlaneGeometry(2 * RW, 9), M(0x5a3a22, { map: planks })); ceil.rotation.x = Math.PI / 2; ceil.position.set(0, H, 1.5); scene.add(ceil);
for (let z = BZ + 0.6; z < 6; z += 1.3) box(2 * RW, 0.18, 0.2, dark, 0, H - 0.09, z);
for (const s of [-1, 1]) { const w = new THREE.Mesh(new THREE.PlaneGeometry(9, H), logFor(9, H)); w.rotation.y = -s * Math.PI / 2; w.position.set(s * RW, H / 2, 1.5); w.receiveShadow = true; scene.add(w); }
const WX0 = -1.5, WX1 = 1.3, WY0 = 0.75, WY1 = 2.35;                                    // window opening on the back wall
const backParts = [[-RW, WX0, 0, H], [WX1, RW, 0, H], [WX0, WX1, 0, WY0], [WX0, WX1, WY1, H]];
for (const [x0, x1, y0, y1] of backParts) { const m = new THREE.Mesh(new THREE.PlaneGeometry(x1 - x0, y1 - y0), logFor(x1 - x0, y1 - y0)); m.material.map.offset.y = y0 / 2.6; m.position.set((x0 + x1) / 2, (y0 + y1) / 2, BZ); m.receiveShadow = true; scene.add(m); }
const frameM = M(0x3a2414, { roughness: 0.6 });
box(WX1 - WX0 + 0.16, 0.12, 0.22, frameM, (WX0 + WX1) / 2, WY0 - 0.06, BZ + 0.05); box(WX1 - WX0 + 0.16, 0.12, 0.16, frameM, (WX0 + WX1) / 2, WY1 + 0.06, BZ);
for (const x of [WX0, WX1]) box(0.12, WY1 - WY0, 0.16, frameM, x, (WY0 + WY1) / 2, BZ);
for (const x of [WX0 + (WX1 - WX0) / 3, WX0 + 2 * (WX1 - WX0) / 3]) box(0.06, WY1 - WY0, 0.1, frameM, x, (WY0 + WY1) / 2, BZ);
box(WX1 - WX0, 0.06, 0.1, frameM, (WX0 + WX1) / 2, (WY0 + WY1) / 2, BZ);
box(WX1 - WX0 + 0.4, 0.06, 0.32, M(0x4a2e1a), (WX0 + WX1) / 2, WY0 - 0.14, BZ + 0.14);     // window sill
const glass = new THREE.Mesh(new THREE.PlaneGeometry(WX1 - WX0, WY1 - WY0), new THREE.MeshBasicMaterial({ color: 0x9ab0c0, transparent: true, opacity: 0.08, depthWrite: false })); glass.position.set((WX0 + WX1) / 2, (WY0 + WY1) / 2, BZ + 0.01); scene.add(glass);

// ---------- outside: wet dark forest in mist ----------
const backdrop = new THREE.Mesh(new THREE.PlaneGeometry(160, 60), new THREE.MeshBasicMaterial({ map: tex(512, 256, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#3a4c60'); gr.addColorStop(0.5, '#8aa2b6'); gr.addColorStop(1, '#9ab0c0'); g.fillStyle = gr; g.fillRect(0, 0, w, h); }), fog: false }));
backdrop.position.set(0, 14, -70); scene.add(backdrop); scene.fog = new THREE.Fog(0x7a909e, 6, 30);
// misty clearing in front of the window (dense trees right behind the glass made it a black wall → nothing for the drops to refract)
const r0 = rng(21); for (let i = 0; i < 80; i++) { const z = -9 - r0() * 36, x = (r0() - 0.5) * (12 + (-z) * 1.5); if (Math.abs(x) < 4.5 && z > -22) continue; const t = treePine(i + 9, 1.4 + r0() * 1.9); t.position.set(x, -0.4 - r0() * 1.2, z); scene.add(t); }
const ground = new THREE.Mesh(new THREE.PlaneGeometry(200, 120), M(0x1a2418)); ground.rotation.x = -Math.PI / 2; ground.position.set(0, -0.6, -50); scene.add(ground);
// ---------- REAL rain (skill real-rain, rain_kit.js) ----------
// a lamp post outside lights the rain near the window (rain is only visible where it is lit)
const lampPos = V(0.15, 2.2, -6.2);   // visible through the middle panes: its light is what the drops on the glass refract
{ const post = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.06, 2.8, 8), M(0x1a1a1c)); post.position.set(lampPos.x, 1.4 - 0.6, lampPos.z); scene.add(post);
  const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.12, 16, 12), new THREE.MeshBasicMaterial({ color: 0xfff0c8 })); bulb.position.copy(lampPos); scene.add(bulb);
  const lp = new THREE.PointLight(0xffe6b0, 18, 10, 1.4); const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex(128, 128, (g) => { const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.2, 'rgba(255,235,200,.5)'); gr.addColorStop(1, 'rgba(255,220,170,0)'); g.fillStyle = gr; g.fillRect(0, 0, 128, 128); }), color: 0xffe0a8, transparent: true, opacity: 0.6, blending: THREE.AdditiveBlending, depthWrite: false })); halo.scale.set(1.6, 1.6, 1); halo.position.copy(lampPos); scene.add(halo); lp.position.copy(lampPos); scene.add(lp); }
const rainNear = rainStreaks({ count: 800, box: { x0: -3, x1: 4, y0: -0.6, y1: 4.5, z0: -7.5, z1: -3.3 }, len: [0.45, 0.8], trips: [26, 34], slant: 0.08, light: lampPos, lightR: 3.2, base: 0.02, seed: 3 });   // fewer, clearer, lit streaks: survive video compression (sleep2 lesson)
const rainMid = rainStreaks({ count: 700, box: { x0: -6, x1: 7, y0: -0.6, y1: 6, z0: -12, z1: -7.5 }, len: [0.3, 0.5], trips: [22, 30], slant: 0.08, light: lampPos, lightR: 4.0, base: 0.015, seed: 5 });
const rainFar = rainStreaks({ count: 400, box: { x0: -14, x1: 14, y0: -0.6, y1: 9, z0: -30, z1: -12 }, len: [0.3, 0.5], trips: [18, 26], slant: 0.08, base: 0.03, seed: 7 });
[rainNear, rainMid, rainFar].forEach(r => scene.add(r));
const sillOut = splashes({ area: { x0: WX0, x1: WX1, y: WY0 - 0.08, z0: BZ - 0.22, z1: BZ - 0.08 }, count: 36, seed: 4 }); scene.add(sillOut);
box(WX1 - WX0 + 0.3, 0.06, 0.26, M(0x2a2018), (WX0 + WX1) / 2, WY0 - 0.11, BZ - 0.15);          // outside sill (wet, dark)
const puddles = splashes({ area: { x0: -2.5, x1: 3.5, y: -0.58, z0: -6, z1: -4 }, count: 50, seed: 9 }); scene.add(puddles);
// panes for the glass pass (3 × 2 between the mullions)
const PX = [WX0 + 0.06, WX0 + (WX1 - WX0) / 3, WX0 + 2 * (WX1 - WX0) / 3, WX1 - 0.06], PY = [WY0 + 0.06, (WY0 + WY1) / 2, WY1 - 0.06];
const glassRain = glassRainPass({ W: 1920, H: 1080, fog: 0.62, density: 1.0 }); composer.addPass(glassRain);

// ---------- fireplace (right wall), armchair, side table + lamp, bookshelves, rug, sleeping dog ----------
const fp = fireplace(); fp.scale.setScalar(0.9); fp.position.set(RW - 0.38, 0, -0.9); fp.rotation.y = -Math.PI / 2; scene.add(fp); fp.traverse(o => { if (o.isSprite || o.isPoints || o.isLight) o.visible = false; }); if (fp.userData.fire) fp.userData.fire.visible = false;
scene.updateMatrixWorld(true); const fireBase = fp.localToWorld(V(0, 0.36, 0.05));
const flameTex = tex(64, 128, (g) => { const gr = g.createRadialGradient(32, 96, 2, 32, 80, 60); gr.addColorStop(0, 'rgba(255,250,210,1)'); gr.addColorStop(0.25, 'rgba(255,190,80,.9)'); gr.addColorStop(0.6, 'rgba(230,90,20,.45)'); gr.addColorStop(1, 'rgba(120,20,0,0)'); g.fillStyle = gr; g.beginPath(); g.ellipse(32, 80, 26, 50, 0, 0, 7); g.fill(); });
const flames = Array.from({ length: 12 }, (_, i) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: flameTex, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false })); s.userData.i = i; scene.add(s); return s; });
const fireL = new THREE.PointLight(0xff9a40, 9, 9, 1.6); fireL.position.copy(fireBase).add(V(-0.5, 0.35, 0)); fireL.castShadow = true; fireL.shadow.mapSize.set(1024, 1024); scene.add(fireL);
const ember = new THREE.PointLight(0xff5a10, 2, 2.5, 2); ember.position.copy(fireBase); scene.add(ember);
// armchair (plaid, wing back) angled towards the fire
const chair = new THREE.Group(); { box(0.9, 0.42, 0.85, plaidM, 0, 0.21, 0, chair); box(0.9, 0.9, 0.2, plaidM, 0, 0.75, -0.33, chair); for (const s of [-1, 1]) { box(0.16, 0.62, 0.85, plaidM, s * 0.42, 0.42, 0, chair); box(0.14, 0.55, 0.3, plaidM, s * 0.4, 0.95, -0.25, chair); }
  const cushion = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.14, 0.62, 8, 2, 8), M(0xd8c8a8, { roughness: 1 })); const p = cushion.geometry.attributes.position; for (let i = 0; i < p.count; i++) if (p.getY(i) > 0) p.setY(i, p.getY(i) + 0.03 * Math.cos(p.getX(i) * 4) * Math.cos(p.getZ(i) * 4)); cushion.geometry.computeVertexNormals(); cushion.position.set(0, 0.49, 0.05); cushion.castShadow = true; chair.add(cushion);
  const blanket = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.04, 0.7, 10, 1, 10), M(0xe8dcc4, { roughness: 1 })); blanket.position.set(0.2, 0.58, 0.12); blanket.rotation.set(0, 0.3, -0.12); chair.add(blanket); }
chair.position.set(1.0, 0, 0.6); chair.rotation.y = -1.0; scene.add(chair);
box(0.45, 0.55, 0.45, M(0x4a2e1a), 1.95, 0.275, 1.45);
{ const shade = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.2, 0.26, 24, 1, true), new THREE.MeshStandardMaterial({ color: 0xffe0b0, emissive: 0xffb060, emissiveIntensity: 1.4, side: THREE.DoubleSide })); shade.position.set(1.95, 0.98, 1.45); scene.add(shade);
  box(0.03, 0.3, 0.03, dark, 1.95, 0.7, 1.45); const lamp = new THREE.PointLight(0xffb870, 2.6, 5, 1.5); lamp.position.set(1.95, 1.0, 1.4); scene.add(lamp); }
const books = [bookshelf({ seed: 3, w: 1.3, h: 2.2 })]; books.forEach((b, i) => { b.rotation.y = Math.PI / 2; b.position.set(-RW + 0.22, 0, -1.8 + i * 1.4); scene.add(b); });
const rugT = tex(256, 256, (g, w, h) => { g.fillStyle = '#6a3a2a'; g.fillRect(0, 0, w, h); g.strokeStyle = '#c8a070'; g.lineWidth = 12; g.strokeRect(14, 14, w - 28, h - 28); g.lineWidth = 3; for (let i = 0; i < 6; i++) g.strokeRect(34 + i * 14, 34 + i * 14, w - 68 - i * 28, h - 68 - i * 28); });
const rug = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 1.7), M(0xffffff, { map: rugT, roughness: 1 })); rug.rotation.x = -Math.PI / 2; rug.position.set(0.3, 0.01, -0.6); rug.rotation.z = 0.1; rug.receiveShadow = true; scene.add(rug);
// cat: BLOCK style (user prefers blocky animals), ginger + white, asleep on the rug in front of the fire
const dog = talkingDog({ cat: true, color: 0xd88a3a, belly: 0xfaf2e6, seed: 6 }); dog.scale.setScalar(0.55); dog.position.set(0.1, 0, -0.45); dog.rotation.y = 0.5; scene.add(dog);
if (dog.userData.lips && dog.userData.lips.group) dog.userData.lips.group.visible = false;
const dogBody = dog.userData.body, dogHead = dog.userData.head; let dogCollar = null;
dog.traverse(o => { if (o.geometry && o.geometry.type === 'TorusGeometry') o.visible = false; });   // collar sat at sitting height → hidden for the lying cat
// ---------- Christmas: tree with twinkling lights (loop-safe), presents, stockings + garland on the mantel ----------
const tree = new THREE.Group(); { const needle = new THREE.MeshStandardMaterial({ color: 0x1e5a32, roughness: 0.9 });
  [[0.75, 0.9, 0.55], [0.6, 0.8, 1.05], [0.45, 0.7, 1.5], [0.28, 0.55, 1.9]].forEach(([r, h, y]) => { const c = new THREE.Mesh(new THREE.ConeGeometry(r, h, 18, 1), needle); c.position.y = y; c.castShadow = true; tree.add(c); });
  const trunk = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.09, 0.3, 10), M(0x4a2e1a)); trunk.position.y = 0.15; tree.add(trunk);
  const pot = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.18, 0.28, 16), M(0x8a2020)); pot.position.y = 0.14; tree.add(pot);
  const star = new THREE.Mesh(new THREE.OctahedronGeometry(0.1, 0), new THREE.MeshStandardMaterial({ color: 0xffe08a, emissive: 0xffc040, emissiveIntensity: 2 })); star.position.y = 2.25; tree.add(star);
  const rb = rng(17); for (let i = 0; i < 26; i++) { const y = 0.35 + rb() * 1.6, rad = 0.72 * (1 - (y - 0.2) / 2.0) + 0.02, a2 = rb() * 6.283; const ball = new THREE.Mesh(new THREE.SphereGeometry(0.045, 10, 8), M([0xc82a2a, 0xd8a830, 0x2a5ac8, 0xe8e0d0][i % 4], { roughness: 0.25, metalness: 0.5 })); ball.position.set(Math.cos(a2) * rad, y, Math.sin(a2) * rad); tree.add(ball); } }
tree.position.set(-2.35, 0, -1.95); scene.add(tree);
const lightsT = []; { const rb = rng(23); for (let i = 0; i < 70; i++) { const y = 0.3 + (i / 70) * 1.75, rad = 0.74 * (1 - (y - 0.2) / 2.0) + 0.03, a2 = i * 2.4; const col = new THREE.Color([0xffd27a, 0xff7a5a, 0xffe8b0, 0x8ac8ff, 0xffb040][i % 5]);
    const m = new THREE.Mesh(new THREE.SphereGeometry(0.018, 8, 6), new THREE.MeshBasicMaterial({ color: col.clone() })); m.position.set(Math.cos(a2) * rad, y, Math.sin(a2) * rad); tree.add(m); lightsT.push({ m, col, n: 1 + Math.floor(rb() * 4), off: rb() }); } }
const treeGlow = new THREE.PointLight(0xffc070, 2.2, 4, 1.5); treeGlow.position.set(-2.2, 1.2, -1.6); scene.add(treeGlow);
{ const rp = rng(31); for (let i = 0; i < 6; i++) { const w = 0.22 + rp() * 0.2, h = 0.14 + rp() * 0.16; const gift = box(w, h, w * (0.8 + rp() * 0.4), M([0xb82a2a, 0x2a6a3a, 0xd8c8a8, 0x2a4a9a, 0xc89a2a, 0x8a2a6a][i]), -2.35 + Math.cos(i * 1.1) * 0.55, h / 2, -1.95 + Math.sin(i * 1.1) * 0.5 + 0.3);
    const rib = M(0xf0d070, { roughness: 0.4, metalness: 0.3 }); box(w + 0.005, h + 0.005, 0.03, rib, 0, 0, 0, gift); box(0.03, h + 0.006, w * 1.2, rib, 0, 0, 0, gift); } }
{ const mx = RW - 0.72, mz = -0.9; const knit = [0xb82020, 0x2a6a3a, 0xb82020];
  for (let i = 0; i < 3; i++) { const st = new THREE.Group(); box(0.05, 0.32, 0.16, M(knit[i], { roughness: 1 }), 0, -0.16, 0, st); box(0.05, 0.1, 0.24, M(knit[i], { roughness: 1 }), 0, -0.33, 0.05, st); box(0.06, 0.08, 0.18, M(0xf4f0e8, { roughness: 1 }), 0, 0, 0, st); st.position.set(mx, 1.5, mz + (i - 1) * 0.42); scene.add(st); }
  for (let i = 0; i < 14; i++) { const gb = new THREE.Mesh(new THREE.SphereGeometry(0.06, 8, 6), M(0x1e5a32, { roughness: 1 })); gb.position.set(mx + 0.05, 1.6 - Math.sin(i / 13 * Math.PI) * 0.1, mz - 0.85 + i * 0.13); scene.add(gb); } }
// ---------- MORE CHRISTMAS (user 2026-12-04: "da fehlt noch die Weihnachtsstimmung, da muss viel mehr rein") ----------
// fairy lights: warm bulbs hanging in a sag between two points, each twinkles loop-safe (pwave, integer cycles)
const fairy = []; const fr = rng(41);
function fairyLine(A, B, n, sag = 0.12, cols = [0xffd890, 0xffc070, 0xfff0c0]) { for (let i = 0; i <= n; i++) { const k = i / n; const p = A.clone().lerp(B, k); p.y -= Math.sin(k * Math.PI) * sag;
    const c = new THREE.Color(cols[i % cols.length]); const m = new THREE.Mesh(new THREE.SphereGeometry(0.014, 8, 6), new THREE.MeshBasicMaterial({ color: c.clone() })); m.position.copy(p); scene.add(m); fairy.push({ m, c, n: 1 + Math.floor(fr() * 3), off: fr() }); }
  const wire = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(Array.from({ length: 9 }, (_, i) => { const k = i / 8; const p = A.clone().lerp(B, k); p.y -= Math.sin(k * Math.PI) * sag; return p; })), 24, 0.003, 4), M(0x1a2a18)); scene.add(wire); }
for (let i = 0; i < 4; i++) { const z = BZ + 0.6 + i * 1.3; fairyLine(V(-RW + 0.2, H - 0.2, z), V(RW - 0.2, H - 0.2, z), 46, 0.22); }                 // under the ceiling beams
fairyLine(V(WX0 - 0.1, WY1 + 0.12, BZ + 0.08), V(WX1 + 0.1, WY1 + 0.12, BZ + 0.08), 30, 0.1);                                                      // over the window
for (const [x0, x1] of [[WX0 - 0.1, WX0 - 0.1], [WX1 + 0.1, WX1 + 0.1]]) fairyLine(V(x0, WY1 + 0.1, BZ + 0.08), V(x1, WY0 - 0.05, BZ + 0.08), 18, 0.0);
fairyLine(V(RW - 0.66, 1.62, -1.75), V(RW - 0.66, 1.62, -0.05), 22, 0.08, [0xffd890, 0xff8a6a, 0x9ad0ff, 0xfff0c0]);                                // mantel garland
fairyLine(V(-RW + 0.25, 2.28, -2.4), V(-RW + 0.25, 2.28, -1.2), 14, 0.05);                                                                          // bookshelf top
const fairyGlow = new THREE.PointLight(0xffd8a0, 1.0, 6, 1.6); fairyGlow.position.set(0, H - 0.4, -0.5); scene.add(fairyGlow);
// wreath with a red bow on the chimney breast
{ const wr = new THREE.Group(); const ring = new THREE.Mesh(new THREE.TorusGeometry(0.28, 0.08, 10, 30), M(0x1e5a32, { roughness: 1 })); wr.add(ring);
  const rb2 = rng(5); for (let i = 0; i < 12; i++) { const a2 = i / 12 * 6.283; const b = new THREE.Mesh(new THREE.SphereGeometry(0.03, 8, 6), M(i % 3 ? 0xc82a2a : 0xd8a830, { roughness: 0.3, metalness: 0.4 })); b.position.set(Math.cos(a2) * 0.28, Math.sin(a2) * 0.28, 0.07); wr.add(b); }
  const red = M(0xc81e2a, { roughness: 0.5 }); for (const s2 of [-1, 1]) { const l = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.1, 0.03), red); l.position.set(s2 * 0.09, -0.3, 0.09); l.rotation.z = s2 * 0.4; wr.add(l); const t2 = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.2, 0.02), red); t2.position.set(s2 * 0.05, -0.43, 0.08); t2.rotation.z = s2 * 0.25; wr.add(t2); }
  wr.position.set(RW - 0.6, 2.15, -0.9); wr.rotation.y = -Math.PI / 2; scene.add(wr); }
// candles + lanterns on the window sill (flickering, loop-safe)
const flameTex2 = tex(32, 64, (g) => { const gr = g.createRadialGradient(16, 44, 1, 16, 36, 28); gr.addColorStop(0, 'rgba(255,255,230,1)'); gr.addColorStop(0.4, 'rgba(255,200,90,.9)'); gr.addColorStop(1, 'rgba(255,120,20,0)'); g.fillStyle = gr; g.beginPath(); g.ellipse(16, 36, 10, 26, 0, 0, 7); g.fill(); });
const candles = []; function candle2(x, y, z, h, lantern) { const c = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.038, h, 14), M(0xf2e8d4, { roughness: 0.6 })); c.position.set(x, y + h / 2, z); scene.add(c);
  const f = new THREE.Sprite(new THREE.SpriteMaterial({ map: flameTex2, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false })); f.position.set(x, y + h + 0.04, z); f.scale.set(0.035, 0.08, 1); scene.add(f);
  const L = new THREE.PointLight(0xffb060, 0.6, 2.5, 1.8); L.position.set(x, y + h + 0.06, z); scene.add(L);
  if (lantern) { const fr2 = M(0x2a2a2a, { metalness: 0.6, roughness: 0.4 }); for (const dx of [-1, 1]) for (const dz of [-1, 1]) box(0.012, h + 0.14, 0.012, fr2, x + dx * 0.07, y + (h + 0.14) / 2, z + dz * 0.07); box(0.17, 0.02, 0.17, fr2, x, y + h + 0.15, z); box(0.17, 0.02, 0.17, fr2, x, y + 0.01, z);
    const gl = new THREE.Mesh(new THREE.BoxGeometry(0.14, h + 0.12, 0.14), new THREE.MeshStandardMaterial({ color: 0xfff0d0, transparent: true, opacity: 0.15, roughness: 0.1 })); gl.position.set(x, y + (h + 0.14) / 2, z); scene.add(gl); }
  candles.push({ f, L, seed: candles.length * 7 + 3 }); }
const sillY = WY0 - 0.11, sillZ = BZ + 0.16; candle2(WX0 + 0.25, sillY, sillZ, 0.16, true); candle2(WX0 + 0.55, sillY, sillZ, 0.1, false); candle2(WX1 - 0.25, sillY, sillZ, 0.2, true); candle2(WX1 - 0.5, sillY, sillZ, 0.12, false);
// poinsettia (red Christmas star plant) on the sill middle
{ const pot = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.07, 0.12, 14), M(0xc8a030, { metalness: 0.5, roughness: 0.3 })); const px = (WX0 + WX1) / 2; pot.position.set(px, sillY + 0.06, sillZ); scene.add(pot);
  for (let i = 0; i < 14; i++) { const a2 = i / 14 * 6.283 + (i % 2) * 0.2; const leaf = new THREE.Mesh(new THREE.SphereGeometry(0.05, 8, 6), M(i < 10 ? 0xc0141e : 0x1e5a2a, { roughness: 0.7 })); leaf.scale.set(1.8, 0.25, 0.7); leaf.position.set(px + Math.cos(a2) * 0.08, sillY + 0.16 + (i % 3) * 0.015, sillZ + Math.sin(a2) * 0.08); leaf.rotation.y = -a2; scene.add(leaf); } }
// coffee table: advent wreath (4 lit candles), cookies, mug of cocoa with steam
{ const tbl = new THREE.Group(); const wood2 = M(0x5a3820, { roughness: 0.6 }); box(0.9, 0.05, 0.55, wood2, 0, 0.42, 0, tbl); for (const [dx, dz] of [[-0.38, -0.22], [0.38, -0.22], [-0.38, 0.22], [0.38, 0.22]]) box(0.05, 0.42, 0.05, wood2, dx, 0.21, dz, tbl);
  tbl.position.set(-1.15, 0, 0.35); tbl.rotation.y = 0.25; scene.add(tbl); }
{ const cx = -1.3, cz = 0.3, ty = 0.445; const ring = new THREE.Mesh(new THREE.TorusGeometry(0.17, 0.05, 8, 24), M(0x1e5a32, { roughness: 1 })); ring.rotation.x = Math.PI / 2; ring.position.set(cx, ty + 0.03, cz); scene.add(ring);
  for (let i = 0; i < 4; i++) { const a2 = i / 4 * 6.283 + 0.4; candle2(cx + Math.cos(a2) * 0.17, ty + 0.03, cz + Math.sin(a2) * 0.17, 0.12 + (3 - i) * 0.02, false); candles[candles.length - 1].f.scale.multiplyScalar(0.8); }
  const plate = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.1, 0.015, 20), M(0xf4f0e8)); plate.position.set(-0.85, ty + 0.01, 0.42); scene.add(plate);
  for (let i = 0; i < 5; i++) { const ck = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.012, 12), M(0xb87a3a)); ck.position.set(-0.85 + Math.cos(i * 1.3) * 0.05, ty + 0.025 + i * 0.006, 0.42 + Math.sin(i * 1.3) * 0.05); scene.add(ck); }
  const mug = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.04, 0.1, 16), M(0xc82a2a, { roughness: 0.4 })); mug.position.set(-0.95, ty + 0.05, 0.18); scene.add(mug); }
const steamTex = tex(64, 64, (g) => { const gr = g.createRadialGradient(32, 32, 1, 32, 32, 30); gr.addColorStop(0, 'rgba(255,255,255,.5)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 64, 64); });
const steam = Array.from({ length: 6 }, () => { const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: steamTex, transparent: true, depthWrite: false })); scene.add(sp); return sp; });
// Santa hat for the sleeping cat
{ const hat = new THREE.Group(); const cone = new THREE.Mesh(new THREE.ConeGeometry(0.17, 0.42, 16), M(0xc81e2a, { roughness: 0.8 })); cone.position.y = 0.21; cone.rotation.z = -0.35; hat.add(cone);
  const brim = new THREE.Mesh(new THREE.TorusGeometry(0.16, 0.05, 8, 20), M(0xf6f2ea, { roughness: 1 })); brim.rotation.x = Math.PI / 2; hat.add(brim);
  const pom = new THREE.Mesh(new THREE.SphereGeometry(0.06, 10, 8), M(0xf6f2ea, { roughness: 1 })); pom.position.set(0.17, 0.38, 0); hat.add(pom);
  hat.position.set(0, 0.25, 0.0); hat.rotation.set(-0.2, 0, 0.25); dogHead.add(hat); }
const moodNight = { key: 0x8aa0c8, keyI: 0.45, fill: 0x3a4a6a, fillI: 0.22, rim: 0x9ab0d8, rimI: 0.7, hemiSky: 0x4a4440, hemiGround: 0x22170c, hemiI: 0.36, edge: 0x9ab0d8, edgeI: 0.3 };
const winL = new THREE.SpotLight(0x8aa4c8, 9, 12, 0.9, 0.8, 1.2); winL.position.set(0, 3.5, -5); winL.target.position.set(0, 0, 1); scene.add(winL, winL.target);

camera.fov = 52; camera.near = 0.05; camera.updateProjectionMatrix();
window.renderAt = (t) => {
  const u = ph(t);
  [rainNear, rainMid, rainFar, sillOut, puddles].forEach(r => r.userData.update(u));
  lightsT.forEach(L => { const k = 0.55 + 0.45 * Math.max(0, pwave(t, L.n, L.off)); L.m.material.color.copy(L.col).multiplyScalar(0.4 + k * 1.4); }); treeGlow.intensity = 2.0 + 0.3 * pwave(t, 2);
  fairy.forEach(F => { const k = 0.6 + 0.4 * pwave(t, F.n, F.off); F.m.material.color.copy(F.c).multiplyScalar(0.5 + k * 1.3); });
  candles.forEach(c => { const fl = flicker(t, c.seed); c.f.scale.y = 0.08 * (0.85 + 0.2 * pnoise(t, c.seed + 2, 9, 2)) * (c.f.scale.x / 0.035); c.L.intensity = 0.6 * fl; });
  steam.forEach((sp, i) => { const q = (ph(t) * 4 + i / 6) % 1; sp.position.set(-0.95 + Math.sin(q * 6 + i) * 0.03, 0.56 + q * 0.35, 0.18); sp.scale.setScalar(0.05 + q * 0.12); sp.material.opacity = Math.sin(q * Math.PI) * 0.35; });
  fireL.intensity = 9 * flicker(t, 3); ember.intensity = 2 * flicker(t, 8);
  flames.forEach(s => { const i = s.userData.i, n = pnoise(t, 10 + i, 5 + i, 3); const hgt = 0.42 + 0.14 * n + (i % 3 === 1 ? 0.14 : 0); s.position.copy(fireBase).add(V(-0.02, hgt * 0.5, ((i % 5) - 2) * 0.085)); s.scale.set(0.26 + 0.06 * pnoise(t, 30 + i, 7, 2), hgt, 1); s.material.opacity = 0.75 + 0.25 * pnoise(t, 50 + i, 9, 2); });
  dog.userData.pose(0, { mode: 'lie', sleepy: 1, wag: 0 }); const br = breathe(t, 5);   // pose(0): pet_kit's own sin(t) idle is not loop-safe → breathing from loop_kit instead
  dogBody.position.y = 0.3 + br * 0.012; dogBody.scale.set(1 + br * 0.02, 1 + br * 0.03, 1); dogHead.position.set(0, 0.44, 0.58); dogHead.rotation.set(0.2, 0.3, 0.15); if (dogCollar) dogCollar.position.set(0, 0.42, 0.44); dog.userData.tail.position.set(0, 0.34, -0.5); dog.userData.tail.rotation.set(-0.1, 1.1, 0);   // lying: tail flat on the rug
  camera.position.set(-1.15, 1.42, 3.1); camera.lookAt(0.35, 1.2, -1.8);
  rig.update(camera, V(0, 1, 0), moodNight);
  camera.updateMatrixWorld(); const rects = []; for (let i = 0; i < 3; i++) for (let j = 0; j < 2; j++) { const x0 = PX[i] + 0.035, x1 = PX[i + 1] - 0.035, y0 = PY[j] + 0.035, y1 = PY[j + 1] - 0.035;
    rects.push(paneRect(camera, [V(x0, y0, BZ), V(x1, y0, BZ), V(x0, y1, BZ), V(x1, y1, BZ)])); }
  glassRain.userData.setPanes(rects); glassRain.userData.update(u);
  composer.render();
};
window.__scene = scene; window.__THREE = THREE; window.__cam = camera; window.DURATION = L; window.READY = true;

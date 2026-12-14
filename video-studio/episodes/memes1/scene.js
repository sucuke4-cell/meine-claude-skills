// memes1 "In Lolbury, Everyone Is a Meme... Except Me" — new town Lolbury, new cast, 2026-12-14. humor: strong. Narrator = Benny (first person, he never speaks on screen).
// Memes = well-known meme FORMATS played by our own characters: they LOOK like the meme (outfit, pose, props) but not 1:1, no real person's face.
// Location: Lolbury main street only (Fred's burning cafe, Gains Capital + the stonks board, Nina's ring light, Granny Mae's bench, Kai's lamp post,
//   Zed's corner, Lena's fry truck, the MEME PARADE banner). Day only.
// Skill pass: background → makeWorld town + horizonRing + clouds (big-worlds, mood-skies); life → birds, bunting, leaves, motes, smoke, fire (living-worlds, vfx);
//   people → bodyLife/talkBeats-free acting, lookAt, grip (mug, arrow, fries, phones); comedy → storytime-comedy (snap/hold, deadpan Fred), motion-presets stickers,
//   cuts-and-camera whip/zoomBlur/dip, comeback-engine end card. Walks: GO() (distance-driven legs, never slide). 5–9 shots per scene (user 2026-12-14).
const TL = await (await fetch('./timeline.json')).json();
const ST = await (await fetch('./story_times.json')).json();
import * as THREE from 'three';
import { v3, mat, makeSky, sunGlowSprite, treeRound, building, contactShadow, canvasTex } from '../../shared/world_kit.js';
import { horizonRing } from '../../shared/sky_kit.js';
import { makeWorld } from '../../shared/city_kit.js';
import { rbox, bench, lantern, cumulus, chair, table as tableK, TEX } from '../../shared/prop_kit.js';
import { smoke, bunting, motes, birds, leaves, updateAll } from '../../shared/life_kit.js';
import { fire, aura } from '../../shared/fx_kit.js';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { rimShade } from '../../shared/light_kit.js';
import { lookAt } from '../../shared/acting_kit.js';
import { E, clamp, lerp, walk, travel } from '../../shared/motion_kit.js';
import { cuts } from '../../shared/cut_kit.js';
import { bodyLife } from '../../shared/body_kit.js';
import { addLens } from '../../shared/lens_kit.js';
import { endCard } from '../../shared/comeback_kit.js';
import { flashes, useCanvas } from '../../shared/impact_fx.js';
import { grip } from '../../shared/hand_kit.js';
import { setupStage, storyTools, roleHL } from '../../shared/story_kit.js';
const VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur;
const stage = await setupStage(TL, { far: 4000, mood: 'bright' }); const { scene, camera } = stage; useCanvas(stage.renderer.domElement);
const SKY = makeSky(0x4a9af2, 0xe6f2fc, 3000); scene.add(SKY); stage.sky = SKY;
const sunG = sunGlowSprite(0xfff0c8, 50); sunG.position.set(300, 260, -900); scene.add(sunG);
scene.fog = new THREE.Fog(0xe0ecf6, 80, 420);
const txt = (w, h, draw) => canvasTex(w, h, draw);
const hash = i => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const box = (w, h, d, m, x, y, z, p) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); b.castShadow = b.receiveShadow = true; (p || scene).add(b); return b; };
const label = (w, h, text, bg, fg, font = 'bold 90px Arial') => new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: txt(Math.round(w * 200), Math.round(h * 200), (g, W, H) => {
  g.fillStyle = bg; g.beginPath(); g.roundRect(0, 0, W, H, 30); g.fill(); g.fillStyle = fg; g.font = font; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text, W / 2, H / 2 + 4); }) }));

// ================= LOLBURY MAIN STREET =================
const town = makeWorld({ center: v3(0, 0, -8), radius: 170, style: 'town', seed: 77, clear: [{ x: 0, z: -8, r: 30 }] }); scene.add(town.group);
scene.add(horizonRing({ center: v3(0, 0, -8), radius: 330, kind: 'hills', color: 0x6a9a6a, fogColor: 0xe0ecf6, seed: 8 }));
for (let i = 0; i < 7; i++) { const c = cumulus(30 + i, 14 + hash(i) * 10); c.position.set(-220 + i * 75, 90 + hash(i + 2) * 30, -320 - hash(i + 5) * 80); scene.add(c); }
// pastel tile street (pink / mint checker, rounded tiles)
const tileT = txt(512, 512, (g, W, H) => { for (let y = 0; y < H; y += 64) for (let x = 0; x < W; x += 64) { const k = ((x + y) / 64) % 2, n = hash(x * 3 + y);
  g.fillStyle = k ? `rgb(${214 + n * 14},${128 + n * 16},${150 + n * 14})` : `rgb(${110 + n * 14},${190 + n * 14},${160 + n * 12})`; g.fillRect(x, y, 64, 64);
  g.strokeStyle = 'rgba(90,70,80,.28)'; g.lineWidth = 3; g.strokeRect(x + 1.5, y + 1.5, 61, 61); } });
tileT.wrapS = tileT.wrapT = THREE.RepeatWrapping; tileT.repeat.set(10, 8);
const plaza = new THREE.Mesh(new THREE.PlaneGeometry(44, 34), new THREE.MeshStandardMaterial({ map: tileT, roughness: 0.85 })); plaza.rotation.x = -Math.PI / 2; plaza.position.set(0, 0.015, -8); plaza.receiveShadow = true; scene.add(plaza);
// Fred's cafe (always on fire)
const cafe = building({ w: 6, h: 5, d: 5, wallColor: 0xf2c89a, roofColor: 0x7a3a2a, wall: 'brick', windowRows: 2, windowCols: 2, lit: 0.6, seed: 61 }); cafe.position.set(-9, 0, -19); scene.add(cafe);
const cafeSign = label(2.6, 0.7, "FRED'S CAFE ☕", '#3a2418', '#ffe2a8', 'bold 80px Arial'); cafeSign.position.set(-9, 3.4, -16.42); scene.add(cafeSign);
const awn = new THREE.Mesh(new THREE.BoxGeometry(5.6, 0.12, 1.4), new THREE.MeshStandardMaterial({ map: txt(256, 64, (g, W, H) => { for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? '#fff4e0' : '#d84a3a'; g.fillRect(i * 32, 0, 32, H); } }), roughness: 0.7 }));
awn.position.set(-9, 2.7, -15.8); awn.rotation.x = 0.25; awn.castShadow = true; scene.add(awn);
const fredChair = chair(0x6a3a2a); fredChair.position.set(-9.0, 0, -13.9); fredChair.scale.setScalar(1.25); scene.add(fredChair);
const fredTable = tableK({ w: 1.0, d: 0.8, h: 0.95 }); fredTable.position.set(-9.0, 0, -12.9); scene.add(fredTable);
const FIRES = [[-10.9, 0.9, -16.1, 1.1], [-7.1, 1.0, -16.1, 1.1], [-9.0, 5.3, -18.6, 2.0], [-11.6, 0, -13.6, 0.8], [-6.4, 0, -14.0, 0.7], [-10.6, 2.8, -15.6, 0.7]].map(([x, y, z, s]) => { const f = fire({ size: s }); f.position.set(x, y, z); scene.add(f); return f; });
const fredSmoke = smoke(v3(-9, 7.5, -18.6), { height: 6 });
// Gains Capital + the stonks board (black chart with the orange arrow going UP)
const bank = building({ w: 7, h: 9, d: 5, wallColor: 0xd8e2ee, roofColor: 0x3a4a5a, windowRows: 4, windowCols: 3, lit: 0.3, seed: 62 }); bank.position.set(9.5, 0, -21); scene.add(bank);
const bankSign = label(3.4, 0.7, 'GAINS CAPITAL 📈', '#1a2a4a', '#7dffa8', 'bold 78px Arial'); bankSign.position.set(9.5, 6.2, -18.42); scene.add(bankSign);
const board = new THREE.Group(); { const bm = new THREE.MeshStandardMaterial({ roughness: 0.6, map: txt(640, 480, (g, W, H) => { g.fillStyle = '#10141c'; g.fillRect(0, 0, W, H); g.strokeStyle = 'rgba(120,160,200,.25)'; g.lineWidth = 2;
  for (let x = 0; x < W; x += 64) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, H); g.stroke(); } for (let y = 0; y < H; y += 64) { g.beginPath(); g.moveTo(0, y); g.lineTo(W, y); g.stroke(); }
  g.fillStyle = '#ffffff'; g.font = 'bold 64px Arial'; g.textAlign = 'left'; g.fillText('STONKS', 30, 80); }) });
  box(4.2, 3.0, 0.12, bm, 0, 2.2, 0, board); for (const x of [-1.9, 1.9]) box(0.12, 0.8, 0.12, mat(0x2a2a30), x, 0.4, 0, board);
  const am = mat(0xff7a1a, { emissive: 0x8a3000, emissiveIntensity: 0.5, roughness: 0.4 }); const pts = [[-1.8, 1.1], [-0.9, 1.8], [-0.2, 1.4], [0.7, 2.4], [1.4, 2.1], [1.75, 3.2]];
  for (let i = 0; i < pts.length - 1; i++) { const [x0, y0] = pts[i], [x1, y1] = pts[i + 1], L = Math.hypot(x1 - x0, y1 - y0); const seg = new THREE.Mesh(new THREE.BoxGeometry(L + 0.12, 0.16, 0.1), am); seg.position.set((x0 + x1) / 2, (y0 + y1) / 2 + 0.7, 0.1); seg.rotation.z = Math.atan2(y1 - y0, x1 - x0); board.add(seg); }
  const head = new THREE.Mesh(new THREE.ConeGeometry(0.3, 0.55, 3), am); head.position.set(1.85, 4.0, 0.1); head.rotation.z = -0.25; board.add(head); }
board.position.set(8.6, 0, -15.0); scene.add(board);
// Nina's ring light + phone on a tripod
const ring = new THREE.Group(); { const rl = new THREE.Mesh(new THREE.TorusGeometry(0.42, 0.05, 10, 40), new THREE.MeshStandardMaterial({ color: 0xffffff, emissive: 0xffffff, emissiveIntensity: 0.9 })); rl.position.y = 1.75; ring.add(rl);
  const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 1.7, 8), mat(0x1a1a20, { metalness: 0.6 })); pole.position.y = 0.85; ring.add(pole);
  for (let i = 0; i < 3; i++) { const l = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.6, 6), mat(0x1a1a20)); l.position.set(Math.sin(i * 2.1) * 0.2, 0.25, Math.cos(i * 2.1) * 0.2); l.rotation.set(Math.cos(i * 2.1) * 0.6, 0, -Math.sin(i * 2.1) * 0.6); ring.add(l); }
  box(0.09, 0.17, 0.02, mat(0x1a1a22), 0, 1.75, 0.02, ring); const lt = new THREE.PointLight(0xfff4ff, 2.5, 5, 1.5); lt.position.set(0, 1.75, 0.3); ring.add(lt); }
ring.position.set(-2.6, 0, -9.0); ring.rotation.y = Math.PI + 0.9; scene.add(ring);
// Granny Mae's bench, Kai's lamp post, the bonk lamp post, other lamps
const maeBench = bench(1.8); maeBench.position.set(4.2, 0, -6.2); maeBench.scale.setScalar(1.3); scene.add(maeBench);
const lamps = [[1.0, -12.0], [-1.0, -3.0], [-12.5, -6.0], [13.0, -10.0], [5.5, -13.5]].map(([x, z]) => { const l = lantern({ h: 3.2, glow: 0.4 }); l.position.set(x, 0, z); scene.add(l); return l; });
const bonkPost = lamps[1];
// the MEME PARADE banner between the cafe and the bank
const banner = new THREE.Group(); { for (const x of [-4.6, 4.6]) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 5.2, 10), mat(0xf4f4f4, { metalness: 0.4 })); p.position.set(x, 2.6, 0); banner.add(p); }
  const b = label(8.6, 1.3, '🎉 MEME PARADE · FRIDAY 🎉', '#7a3ad8', '#ffe24a', 'bold 150px Arial'); b.position.y = 4.4; banner.add(b); }
banner.position.set(0, 0, -17.6); scene.add(banner);
// Lena's fry truck (yellow, serving window toward the street)
const truck = new THREE.Group(); { const yel = mat(0xffd23a, { roughness: 0.45 }), red = mat(0xe83a2a, { roughness: 0.5 }), dark = mat(0x1a1a22, { roughness: 0.6 }), wh = mat(0xf8f8f8, { roughness: 0.4 });
  box(1.9, 2.1, 4.2, yel, 0, 1.55, 0, truck); box(1.92, 0.32, 4.22, red, 0, 0.62, 0, truck); box(1.7, 1.5, 1.2, yel, 0, 1.2, 2.6, truck); box(1.5, 0.6, 0.05, mat(0x6ab8e8, { roughness: 0.1, metalness: 0.3 }), 0, 1.65, 3.21, truck);
  box(0.05, 1.0, 2.4, dark, -0.96, 1.85, -0.2, truck); box(0.5, 0.08, 2.6, wh, -1.18, 1.32, -0.2, truck);
  const aw = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.06, 2.8), new THREE.MeshStandardMaterial({ map: txt(64, 256, (g, W, H) => { for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? '#ffffff' : '#e83a2a'; g.fillRect(0, i * 32, W, 32); } }) })); aw.position.set(-1.35, 2.55, -0.2); aw.rotation.z = -0.3; truck.add(aw);
  for (const [x, z] of [[0.85, 1.6], [-0.85, 1.6], [0.85, -1.5], [-0.85, -1.5]]) { const w = new THREE.Mesh(new THREE.CylinderGeometry(0.4, 0.4, 0.24, 18), dark); w.rotation.z = Math.PI / 2; w.position.set(x, 0.4, z); truck.add(w); }
  const sg = label(2.6, 0.6, '🍟 LENA\'S FRIES', '#e83a2a', '#ffe24a', 'bold 84px Arial'); sg.rotation.y = -Math.PI / 2; sg.position.set(-0.97, 2.9, -0.2); truck.add(sg); }
truck.position.set(11.4, 0, -6.4); scene.add(truck);
const stool = new THREE.Group(); { const s = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.28, 0.08, 16), mat(0xe83a2a)); s.position.y = 0.72; stool.add(s); const l = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.7, 8), mat(0xc8c8c8, { metalness: 0.7 })); l.position.y = 0.36; stool.add(l); }
stool.position.set(9.3, 0, -5.6); scene.add(stool);
const radio = new THREE.Group(); { box(0.5, 0.3, 0.22, mat(0x3ab8a8, { roughness: 0.45 }), 0, 0.15, 0, radio); const gr = new THREE.Mesh(new THREE.CircleGeometry(0.09, 16), mat(0x1a1a20)); gr.position.set(-0.1, 0.15, 0.112); radio.add(gr);
  const ant = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.45, 6), mat(0xc8c8c8, { metalness: 0.9 })); ant.position.set(0.18, 0.5, 0); ant.rotation.z = -0.4; radio.add(ant); }
radio.position.set(10.24, 1.36, -6.9); radio.rotation.y = -Math.PI / 2; scene.add(radio);
// birthday table + cake (scene 2)
const bTable = tableK({ w: 1.6, d: 0.9, h: 0.8 }); bTable.position.set(0, 0, -6.9); scene.add(bTable);
const cake = new THREE.Group(); { const c1 = new THREE.Mesh(new THREE.CylinderGeometry(0.36, 0.36, 0.26, 24), mat(0xffb8d0, { roughness: 0.5 })); c1.position.y = 0.13; cake.add(c1); const c2 = new THREE.Mesh(new THREE.CylinderGeometry(0.37, 0.37, 0.05, 24), mat(0xffffff)); c2.position.y = 0.27; cake.add(c2);
  cake.userData.flames = []; for (let i = 0; i < 13; i++) { const a = i / 13 * Math.PI * 2; const cd = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.14, 6), mat([0x6ab8ff, 0xffd23a, 0xff6ab0][i % 3])); cd.position.set(Math.cos(a) * 0.26, 0.36, Math.sin(a) * 0.26); cake.add(cd);
    const fl = new THREE.Mesh(new THREE.SphereGeometry(0.022, 8, 6), new THREE.MeshBasicMaterial({ color: 0xffc040 })); fl.scale.y = 1.6; fl.position.set(Math.cos(a) * 0.26, 0.46, Math.sin(a) * 0.26); cake.add(fl); cake.userData.flames.push(fl); } }
cake.position.set(0, 0.8, -6.9); scene.add(cake);
for (const [x, z, s] of [[-19, -18, 1], [20, -17, 2], [-20, 4, 3], [21, 5, 4], [-15, -22, 5]]) { const tr = treeRound(s, 1.3); tr.position.set(x, 0, z); scene.add(tr); }
const houses = [[-16.5, -9, Math.PI / 2, 0xc8e0f0, 0x4a5a8a], [17, -1, -Math.PI / 2, 0xf0d0e0, 0x6a3a5a], [2, -22.5, 0, 0xe0f0c8, 0x5a6a3a]].map(([x, z, r, w, rf], i) => { const h = building({ w: 6, h: 5 + i, d: 5, wallColor: w, roofColor: rf, windowRows: 2, windowCols: 2, lit: 0.3, seed: 70 + i }); h.position.set(x, 0, z); h.rotation.y = r; scene.add(h); return h; });
const flags = [bunting(v3(-12, 4.6, -11), v3(12, 4.6, -11), { count: 26, sag: 0.9 }), bunting(v3(-12, 4.3, -3.5), v3(12, 4.3, -3.5), { count: 26, sag: 1.0 })]; flags.forEach(b => scene.add(b));
const confetti = motes(600, { x0: -8, x1: 8, y0: 0.3, y1: 7, z0: -12, z1: 2 }, 0xffffff, 0.1, 7);
confetti.material = new THREE.PointsMaterial({ size: 0.12, vertexColors: true }); { const n = confetti.geometry.attributes.position.count, cols = new Float32Array(n * 3); const pal = [[1, 0.3, 0.4], [1, 0.85, 0.2], [0.3, 0.8, 1], [0.5, 1, 0.5]]; for (let i = 0; i < n; i++) cols.set(pal[i % 4], i * 3); confetti.geometry.setAttribute('color', new THREE.BufferAttribute(cols, 3)); }
scene.add(confetti);
const life = [birds(9, v3(0, 22, -40), 18, 3), ...flags, fredSmoke, smoke(v3(9.5 + 2, 10, -21), { height: 3 }), leaves(30, { x0: -12, x1: 12, y0: 0.5, y1: 6, z0: -14, z1: 4 }), motes(140, { x0: -10, x1: 10, y0: 0.5, y1: 6, z0: -14, z1: 4 }, 0xfff4d0, 0.04, 5), ...FIRES];
life.forEach(o => { if (!o.parent) scene.add(o); });
// foam (scene 4) — white blobs that cover Benny
const foam = new THREE.Group(); { const fm = mat(0xffffff, { roughness: 0.9 }); for (let i = 0; i < 26; i++) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.16 + hash(i) * 0.14, 10, 8), fm); b.userData.p = [(hash(i + 1) - 0.5) * 0.9, 0.3 + hash(i + 2) * 1.6, (hash(i + 3) - 0.2) * 0.5]; foam.add(b); } } scene.add(foam);
const extinguisher = new THREE.Group(); { const c = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 0.42, 12), mat(0xd81a1a, { roughness: 0.4 })); c.position.y = 0.21; extinguisher.add(c); const n = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.03, 0.2, 8), mat(0x1a1a1a)); n.position.set(0, 0.48, 0.06); n.rotation.x = 0.9; extinguisher.add(n); } scene.add(extinguisher);
const toaster = new THREE.Group(); { box(0.36, 0.24, 0.22, mat(0xc8ccd4, { metalness: 0.7, roughness: 0.3 }), 0, 0.12, 0, toaster); const toast = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.18, 0.04), mat(0xc88a3a)); toast.position.y = 0.2; toaster.add(toast); toaster.userData.toast = toast; } scene.add(toaster);
const tFire = fire({ size: 0.5 }); scene.add(tFire);
const mug = new THREE.Group(); { const c = new THREE.Mesh(new THREE.CylinderGeometry(0.075, 0.065, 0.16, 14), mat(0xf4f4f4)); c.position.y = 0.08; mug.add(c); const cf = new THREE.Mesh(new THREE.CircleGeometry(0.068, 14), mat(0x4a2a14)); cf.rotation.x = -Math.PI / 2; cf.position.y = 0.15; mug.add(cf); } scene.add(mug);
const mug2 = mug.clone(); scene.add(mug2);
// Benny's cardboard arrow (scene 5), sunglasses (scene 6), fries cone (7–9), phones
const cardArrow = new THREE.Group(); { const cm = mat(0xc89a5a, { roughness: 0.95 }); const shaft = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.9, 0.03), cm); shaft.position.y = 0.45; cardArrow.add(shaft); const hd = new THREE.Mesh(new THREE.ConeGeometry(0.22, 0.32, 3), cm); hd.position.y = 1.0; hd.scale.z = 0.15; cardArrow.add(hd);
  const ln = new THREE.Mesh(new THREE.PlaneGeometry(0.1, 0.7), new THREE.MeshBasicMaterial({ color: 0x2aa84a })); ln.position.set(0, 0.5, 0.017); cardArrow.add(ln); } scene.add(cardArrow);
const fryM = new THREE.MeshStandardMaterial({ color: 0xf2c040, roughness: 0.55, emissive: 0x3a2400, emissiveIntensity: 0.3 });
function fryCone(n = 9, s = 1) { const g = new THREE.Group(); const cone = new THREE.Mesh(new THREE.ConeGeometry(0.16 * s, 0.38 * s, 14, 1, true), new THREE.MeshStandardMaterial({ color: 0xd8201a, side: THREE.DoubleSide, roughness: 0.6 })); cone.rotation.x = Math.PI; cone.position.y = 0.19 * s; g.add(cone);
  for (let i = 0; i < n; i++) { const f = new THREE.Mesh(new THREE.BoxGeometry(0.035 * s, 0.3 * s, 0.035 * s), fryM); f.position.set((hash(i) - 0.5) * 0.18 * s, 0.4 * s, (hash(i + 4) - 0.5) * 0.18 * s); f.rotation.set((hash(i + 9) - 0.5) * 0.5, 0, (hash(i + 2) - 0.5) * 0.5); g.add(f); } return g; }
const fries = fryCone(10, 1); scene.add(fries);
const truckFries = [0, 1, 2].map(i => { const c = fryCone(7, 0.9); c.position.set(10.2, 1.36, -7.6 + i * 0.45); scene.add(c); return c; });
const bigFry = new THREE.Mesh(new THREE.BoxGeometry(0.16, 1.6, 0.16), fryM); bigFry.castShadow = true; scene.add(bigFry);
const mkPhone = () => { const p = new THREE.Group(); box(0.09, 0.17, 0.02, mat(0x1a1a22, { roughness: 0.3 }), 0, 0.1, 0, p); const s = new THREE.Mesh(new THREE.PlaneGeometry(0.075, 0.14), new THREE.MeshBasicMaterial({ color: 0x8ad8ff })); s.position.set(0, 0.1, -0.011); s.rotation.y = Math.PI; p.add(s); scene.add(p); return p; };
const phones = Array.from({ length: 8 }, mkPhone);

// ================= CAST =================
const mk = (name, o) => { const a = makeBlockAvatar({ shoes: 0xf4f4f4, elbows: true, ...o }); a.name = name; a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x * 0.5)); scene.add(a); rimShade(a); return a; };
const benny = mk('Benny', { seed: 701, scale: 0.3, skin: 0xf0cca8, shirt: 'puffer', color: 0x9a9aa2, sleeve: 0x9a9aa2, pants: 0x5a6070, hair: { style: 'swoop', color: 0x5a3a22 }, face: {} });
// "this is fine": a yellow-brown dog in a little black bowler hat, mug of coffee, sitting in his burning cafe
const fred = mk('Fred', { seed: 702, scale: 0.36, skin: 0xe0a24a, shirt: 'tee', color: 0xe0a24a, sleeve: 0xe0a24a, pants: 0xe0a24a, shoes: 0xc88a3a, animal: { kind: 'dog', inner: 0x8a5a2a, light: 0xf0c87a }, face: {} });
{ const H = fred.userData.P.head, bm = mat(0x1a1a1a, { roughness: 0.5 }); const dome = new THREE.Mesh(new THREE.SphereGeometry(0.42, 20, 12, 0, Math.PI * 2, 0, Math.PI / 2), bm); dome.position.y = 0.6; H.add(dome);
  const brim = new THREE.Mesh(new THREE.CylinderGeometry(0.66, 0.66, 0.05, 28), bm); brim.position.y = 0.62; H.add(brim); }
// "stonks": smooth bald pale head, black suit, blue tie
const gains = mk('Mister Gains', { seed: 703, scale: 0.4, skin: 0xeadfd6, shirt: 'suit', color: 0x1e1e26, sleeve: 0x1e1e26, pants: 0x1e1e26, stripe: 0x2a6ad8, face: {} });
// NPC streamer: pink pigtails, pink top, a little cowboy-ish hat replaced by a bandana (vibe only, not a real person's face)
const nina = mk('Nina', { seed: 704, scale: 0.34, skin: 0xf0c8a8, shirt: 'tee', color: 0xff7ac0, sleeve: 0xff7ac0, pants: 0x2a2a3a, hair: { style: 'ponytail', color: 0xff9ad8 }, face: { lashes: true } });
// sigma: huge, slicked black hair, black tee, sunglasses
const rex = mk('Rex', { seed: 705, scale: 0.46, skin: 0xd8b498, shirt: 'tee', color: 0x1a1a1e, sleeve: 0x1a1a1e, pants: 0x2a2a30, hair: { style: 'slick', color: 0x141414 }, glasses: 'sunglasses', face: {} });
// side eye: Granny Mae, cardigan + bun + round glasses
const mae = mk('Granny Mae', { seed: 706, scale: 0.34, skin: 0xf0d0b8, shirt: 'coat', color: 0x8a6ab8, sleeve: 0x8a6ab8, pants: 0x4a4a5a, hair: { style: 'bun', color: 0xe8e8e8 }, glasses: 'round', face: { lashes: true } });
// mewing: sharp kid, finger on the lips, chin up
const kai = mk('Kai', { seed: 707, scale: 0.29, skin: 0xc8946a, shirt: 'jacket', color: 0x2a3a5a, sleeve: 0x2a3a5a, pants: 0x1a1a24, hair: { style: 'curly', color: 0x1a1a1a }, face: {} });
// galaxy brain: little Zed, glowing brain above his head
const zed = mk('Zed', { seed: 708, scale: 0.23, skin: 0xf2d0b0, shirt: 'tee', color: 0x3a6ad8, sleeve: 0x3a6ad8, pants: 0x3a4a6a, hair: { style: 'pixie', color: 0x8a4a1a }, glasses: 'round', face: {} });
const brain = new THREE.Group(); { const bm = new THREE.MeshStandardMaterial({ color: 0xff9ae0, emissive: 0x8a4aff, emissiveIntensity: 1.2, roughness: 0.3, transparent: true, opacity: 0.92 }); for (let i = 0; i < 7; i++) { const s = new THREE.Mesh(new THREE.SphereGeometry(0.16, 12, 10), bm); s.position.set((hash(i) - 0.5) * 0.3, (hash(i + 1) - 0.3) * 0.18, (hash(i + 2) - 0.5) * 0.2); brain.add(s); }
  const gl = new THREE.PointLight(0xaa6aff, 3, 4, 1.5); brain.add(gl); brain.userData.light = gl; } scene.add(brain);
const zedAura = aura({ size: 0.35, color: 0x9a7aff }); scene.add(zedAura);
const lena = mk('Lena', { seed: 709, scale: 0.36, skin: 0x8a5a3a, shirt: 'tee', color: 0xe83a2a, sleeve: 0xe83a2a, pants: 0x2a2a3a, hair: { style: 'bun', color: 0x1a1a1a }, hat: 'cap', hatColor: 0xffd23a, face: { lashes: true } });
const LOOKS = [['tee', 0x3a6ad8, 'curly', 0x2a1a10], ['tee', 0xd83a3a, 'ponytail', 0x8a4a1a], ['jacket', 0xffd23a, 'slick', 0x1a1a1a], ['coat', 0x8a5ad8, 'bob', 0xd8b060], ['tee', 0x3ab07a, 'pixie', 0x2a1a10], ['tunic', 0xff8a3a, 'bun', 0x4a2a1a], ['puffer', 0x3ac8d8, 'curly', 0x1a1a1a], ['tee', 0xb8e04a, 'bob', 0x8a4a1a]];
const SKINS = [0xf2d0b0, 0x8a5a3a, 0xc8946a, 0xf0d0b8, 0x5a3a2a, 0xe0b890];
const crowd = LOOKS.map(([sh, c, hs, hc], i) => mk('Extra ' + i, { seed: 720 + i, scale: 0.31 + (i % 4) * 0.02, skin: SKINS[i % 6], shirt: sh, color: c, sleeve: c, pants: [0x2a2a3a, 0x3a4a6a, 0x5a3a2a][i % 3], hair: { style: hs, color: hc }, glasses: i === 3 ? 'round' : undefined, face: { lashes: i % 2 === 1 } }));
const bennyShades = new THREE.Mesh(new THREE.BoxGeometry(1.2, 0.3, 0.1), mat(0x101010, { roughness: 0.1, metalness: 0.5 })); bennyShades.position.set(0, 0.15, 0.62); benny.userData.P.head.add(bennyShades);
const MEMES = [fred, gains, nina, rex, mae, kai, zed];
const ALL = [benny, ...MEMES, lena, ...crowd];
// meme tags above every head (the town rule) — Benny has none until scene 8
const tagTex = (text, bg, fg) => txt(640, 140, (g, W, H) => { g.fillStyle = bg; g.beginPath(); g.roundRect(6, 6, W - 12, H - 12, 60); g.fill(); g.strokeStyle = '#ffffff'; g.lineWidth = 8; g.stroke(); g.fillStyle = fg; g.font = 'bold 74px Arial'; { const w = g.measureText(text).width, fs = Math.floor(74 * Math.min(1, (W - 70) / w)); g.font = `bold ${fs}px Arial`; } g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text, W / 2, H / 2 + 4); });
const mkTag = (text, bg = '#1a1a2a', fg = '#ffffff') => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: tagTex(text, bg, fg), transparent: true, depthWrite: false })); s.scale.set(1.0, 0.22, 1); s.userData.noGuard = true; s.userData.noBlock = true; scene.add(s); return s; };
const TAGS = new Map([[fred, mkTag('☕ THIS IS FINE', '#d84a1a')], [gains, mkTag('📈 STONKS', '#1a7a3a')], [nina, mkTag('🍦 NPC', '#d83a9a')], [rex, mkTag('🗿 SIGMA', '#2a2a30')], [mae, mkTag('👀 SIDE EYE', '#6a3ab8')],
  [kai, mkTag('🤫 MEWING', '#2a4a8a')], [zed, mkTag('🧠 GALAXY BRAIN', '#5a2ad8')], [lena, mkTag('💛 WHOLESOME', '#d8a01a')]]);
['😂 LOL', '💅 SLAY', '🐐 GOAT', '😐 BRUH', '🤡 CLOWN', '💀 SKULL', '🫠 MELT', '🔥 RIZZ'].forEach((t, i) => TAGS.set(crowd[i], mkTag(t, ['#3a3a8a', '#d83a7a', '#2a8a5a', '#5a5a6a', '#d85a1a', '#1a1a1a', '#3a8ad8', '#d82a2a'][i])));
const errTag = mkTag('⚠️ 404: MEME NOT FOUND', '#c81a1a'); errTag.scale.set(1.7, 0.3, 1);
const fryTag = mkTag('🍟 PAPA FRITA', '#ffd23a', '#c81a1a'); fryTag.scale.set(1.5, 0.33, 1);

// ================= TOOLS =================
const lens = addLens(stage);
const end = endCard({ t0: ve('q') - 0.1, teaser: 'Which meme would YOU be? 👇', cta: 'FOLLOW', share: 'Tag the friend who is a walking meme' });
const T = storyTools(stage, TL, {}); const { put, act, headP } = T;
const HL = roleHL({ gold: /benny|fred|gains|nina|rex|mae|kai|zed|lena/i, key: /meme|papa|fritas?|viernes|tres|fries|stonks|sigma|fine/i, red: /not|nothing|default|down|fire|everything|alone/i, green: /up|loaded|mine|glows|good/i });
const mix = (...ps) => ps.reduce((a, p) => { for (const k in p) a[k] = (a[k] || 0) + (p[k] || 0); return a; }, {});
const cuCam = (av, o = {}) => { const h = headP(av), k = av.scale.x / 0.4, yaw = av.rotation.y + (o.dir ?? 0), d = (o.d ?? 4.6) * k; return { cam: h.clone().add(v3(Math.sin(yaw) * d, (o.h ?? 0.15) * k, Math.cos(yaw) * d)), look: h.clone().add(v3(0, (o.ly ?? -0.45) * k, 0)), fov: o.fov ?? 36, raw: true }; };
const K = (cam, look, fov = 48) => ({ cam, look, fov, raw: true });
const KM = (t, t0, t1, c0, c1, l0, l1, fov = 48) => { const u = E.inOut(clamp((t - t0) / Math.max(0.01, t1 - t0))); return { cam: c0.clone().lerp(c1, u), look: l0.clone().lerp(l1, u), fov, raw: true }; };
const CUM = (t, t0, t1, av, o, dNear) => { const a = cuCam(av, o), b = cuCam(av, { ...o, d: dNear }); return KM(t, t0, t1, a.cam, b.cam, a.look, b.look, a.fov); };   // slow push-in close-up
const turn = (a, b, u) => { const d = ((b - a + Math.PI) % (Math.PI * 2) + Math.PI * 2) % (Math.PI * 2) - Math.PI; return a + d * E.inOut(clamp(u)); };
// walk from a to b between t0 and t0+dur: distance-driven legs (feet never slide), eased start/stop, then turn to endRy at turnAt
const GO = (av, t, t0, dur, a, b, endRy, turnAt, strideK = 2.4) => { const dx = b[0] - a[0], dz = b[1] - a[1], L = Math.hypot(dx, dz), d = travel(t, t0, dur, L), u = L ? d / L : 1, ry0 = Math.atan2(dx, dz);
  const ry = endRy == null ? ry0 : turn(ry0, endRy, (t - (turnAt ?? t0 + dur)) / 0.45); put(av, a[0] + dx * u, a[1] + dz * u, ry, 0);
  const moving = t > t0 && t < t0 + dur, amt = moving ? clamp(Math.min(t - t0, t0 + dur - t) / 0.25) : 0; return { pose: walk(d, strideK * av.scale.x, amt), moving, done: t >= t0 + dur }; };
const STICK = (id, text, t0, o = {}) => T.S(id, text, null, t0, { x: o.x ?? 540, y: o.y ?? 450, dur: o.dur ?? 1.3, size: o.size ?? 82, color: o.color ?? '#ffd24a', rot: o.rot ?? -5, anim: 'auto' });
const DANCE = (t, i) => { const ph = t * 7 + i * 1.3, st = i % 3;
  if (st === 0) return { armLz: -1.2 - Math.sin(ph) * 0.9, armRz: 1.2 + Math.sin(ph + 1) * 0.9, elbowLz: -0.6, elbowRz: 0.6, legL: Math.sin(ph) * 0.3, legR: -Math.sin(ph) * 0.3, headX: Math.abs(Math.sin(ph)) * 0.15, bodyZ: Math.sin(ph * 0.5) * 0.08, hipY: Math.abs(Math.sin(ph)) * 0.15 };
  if (st === 1) return { armRx: -2.4 + Math.sin(ph) * 0.5, armLx: -0.4, armLz: -0.5, elbowRx: -0.3, legL: Math.max(0, Math.sin(ph)) * 0.5, legR: Math.max(0, -Math.sin(ph)) * 0.5, headZ: Math.sin(ph) * 0.2, bodyY: Math.sin(ph * 0.5) * 0.35, hipY: Math.abs(Math.sin(ph)) * 0.12 };
  return { armLx: -1.3, armRx: -1.3, elbowLx: -1.2 + Math.sin(ph) * 0.4, elbowRx: -1.2 - Math.sin(ph) * 0.4, bodyZ: Math.sin(ph) * 0.15, bodyY: Math.sin(ph * 0.5) * 0.25, legL: Math.sin(ph) * 0.25, legR: Math.sin(ph) * 0.25, headY: Math.sin(ph * 0.5) * 0.3, hipY: Math.abs(Math.sin(ph)) * 0.18 }; };
// Benny's papa frita dance: fries hand up, hip bounce, step-touch, point down / up on the beat
const FRITA = (t, i = 0) => { const ph = t * 7.5 + i, k = Math.floor(t * 1.4 + i) % 3;
  if (k === 0) return { armRx: -2.7 + Math.sin(ph) * 0.25, armLz: -0.9 + Math.sin(ph) * 0.4, elbowLz: -0.7, legL: Math.max(0, Math.sin(ph)) * 0.45, legR: Math.max(0, -Math.sin(ph)) * 0.45, bodyZ: Math.sin(ph) * 0.18, hipY: Math.abs(Math.sin(ph)) * 0.2, headZ: Math.sin(ph) * 0.15 };
  if (k === 1) return { armRx: -1.6, armRz: 0.2, armLz: -1.5 + Math.sin(ph) * 0.5, elbowLz: -0.5, bodyY: Math.sin(ph * 0.5) * 0.4, legL: Math.sin(ph) * 0.35, legR: -Math.sin(ph) * 0.35, hipY: Math.abs(Math.sin(ph)) * 0.22, headY: Math.sin(ph * 0.5) * 0.3 };
  return { armRx: -2.2 + Math.sin(ph) * 0.4, armLx: -1.5 - Math.sin(ph) * 0.4, elbowLx: -0.9, bodyX: 0.1, bodyZ: Math.sin(ph) * 0.2, legL: Math.max(0, Math.sin(ph)) * 0.6, legR: Math.max(0, -Math.sin(ph)) * 0.6, hipY: Math.abs(Math.sin(ph)) * 0.28 }; };
const FLAIL = t => ({ armLz: -2.4 + Math.sin(t * 19) * 0.6, armRz: 2.4 + Math.sin(t * 17 + 1) * 0.6, elbowLz: -0.5, elbowRz: 0.5, legL: Math.max(0, Math.sin(t * 14)) * 0.8, legR: Math.max(0, -Math.sin(t * 14)) * 0.8, headZ: Math.sin(t * 11) * 0.25 });
const POINT = { armRx: -1.6, armRz: 0.1, elbowRx: -0.1 };
const CROSS = { armLx: -1.1, armRx: -1.1, armLz: 0.55, armRz: -0.55, elbowLx: -1.5, elbowRx: -1.5 };
const MEW = { armRx: -2.2, armRz: 0.55, elbowRx: -1.9, armLx: -0.6, armLz: -1.0, elbowLx: -1.6, headX: -0.18 };   // 🤫 finger to the lips + 🧏 hand to the ear, chin up
const SIP = { armRx: -1.3, elbowRx: -1.5, armRz: 0.2 };
// the memes doing their thing (at home spots)
const FREDP = [-9.0, -13.9], GAINSP = [8.6, -13.6], NINAP = [-3.6, -10.0], MAEP = [4.2, -6.4], KAIP = [1.9, -11.6], ZEDP = [-6.4, -11.0], LENAP = [10.4, -6.6];
const fredSit = (t, face = 'beam', drink = true) => { put(fred, FREDP[0], FREDP[1], 0, T.sitY(fred, 0.58)); act(fred, face, mix(T.SIT, drink ? SIP : {}, { headX: Math.sin(t * 0.7) * 0.03 }), 0.15); mug.visible = true; if (drink) grip(fred, mug, { hand: 'R', size: 1.0 }); else { if (mug.parent !== scene) scene.add(mug); mug.position.set(-8.8, 0.96, -12.9); mug.rotation.set(0, 0, 0); mug.scale.setScalar(1); } };
const gainsPose = (t) => { put(gains, GAINSP[0], GAINSP[1], 0, 0); act(gains, 'smug', mix({ armLz: -0.3, armRx: -2.6 + Math.sin(t * 2) * 0.1, armRz: 0.2, elbowRx: -0.2 }, bodyLife(t, 3, { calm: 0.7 })), 0.2); };
const ninaPose = (t) => { put(nina, NINAP[0], NINAP[1], 0, 0); const k = Math.floor(t * 1.6) % 4; act(nina, ['beam', 'smile', 'surprise', 'beam'][k], [{ armLz: -2.6, armRz: 0.2 }, { armRx: -1.4, elbowRx: -1.4, headZ: 0.25 }, { armLx: -1.9, armRx: -1.9, elbowLx: -1.6, elbowRx: -1.6 }, { armRz: 2.6, armLz: -0.2, headZ: -0.25 }][k], 0.05); };
const maeSit = (t, face = 'sideeye', yaw = 0.45) => { put(mae, MAEP[0], MAEP[1], 0, T.sitY(mae, 0.6)); act(mae, face, mix(T.SIT, CROSS, { headY: yaw }), 0.1); };
const kaiPose = (t, face = 'smug') => { put(kai, KAIP[0], KAIP[1], 0.15, 0); act(kai, face, mix(MEW, bodyLife(t, 7, { calm: 0.8 })), 0.1); };
const zedPose = (t, k = 1) => { put(zed, ZEDP[0], ZEDP[1], 0.2, 0); act(zed, 'surprise', { armLx: -2.8, armRx: -2.8, armLz: -0.3, armRz: 0.3, headX: -0.1 }, 0.2); brainAt(zed, t, k); };
const brainAt = (av, t, k = 1) => { const h = headP(av); brain.visible = zedAura.visible = true; const s = av.scale.x / 0.23 * 0.55 * (0.9 + k * 0.4 + Math.sin(t * 5) * 0.06); brain.scale.setScalar(s); brain.position.copy(h).add(v3(0, 0.36 * av.scale.x / 0.23, 0)); brain.userData.light.intensity = 2 + k * 3 + Math.sin(t * 7);
  zedAura.position.copy(av.position); zedAura.scale.setScalar(av.scale.x / 0.23); };
const lenaPose = (t, face = 'smile', p = {}) => { put(lena, LENAP[0], LENAP[1], -Math.PI / 2 + 0.25, 0.25); act(lena, face, mix(bodyLife(t, 9, { calm: 0.5 }), p), 0.2); };
const allHome = (t, o = {}) => { if (!o.skip?.includes(fred)) fredSit(t, 'beam'); if (!o.skip?.includes(gains)) gainsPose(t); if (!o.skip?.includes(nina)) ninaPose(t); if (!o.skip?.includes(mae)) maeSit(t, 'flat', 0);
  if (!o.skip?.includes(kai)) kaiPose(t); if (!o.skip?.includes(zed)) zedPose(t, 0.5); if (!o.skip?.includes(lena)) lenaPose(t);
  if (!o.skip?.includes(rex)) { const u = ((t * 0.35) % 1), x = -8 + u * 14; put(rex, x, -4.6, Math.PI / 2, 0); act(rex, 'flat', walk(x * 1.0, 2.4 * rex.scale.x, 1), 0.05); } };
const EXTRAS = [[-6.0, -7.0], [-8.4, -6.4], [6.0, -9.4], [-7.8, -3.0], [6.8, -2.6], [-7.2, -9.8], [7.2, -4.0], [-5.0, -12.6]]; EXTRAS[5] = [-11.6, -9.6];
const crowdAt = (t, mode, o = {}) => crowd.forEach((a, i) => { if (o.skip?.includes(a)) return; const [x, z] = o.ring ? [o.ring[0] + Math.sin(-2.2 + i * 0.63) * (o.r ?? 3.6), o.ring[1] - Math.cos(-2.2 + i * 0.63) * (o.r ?? 3.6) * 0.8] : EXTRAS[i];
  const ry = o.face ? Math.atan2(o.face[0] - x, o.face[1] - z) : (hash(i + 3) - 0.5) * 0.6; put(a, x, z, ry, 0);
  if (mode === 'dance') act(a, ['beam', 'laugh', 'grin', 'happy', 'smug'][i % 5], DANCE(t, i), 0.6);
  else if (mode === 'laugh') act(a, 'laugh', mix(i % 2 ? POINT : { armLz: -0.3, armRz: 0.3 }, { bodyX: 0.2 + Math.abs(Math.sin(t * 9 + i)) * 0.15 }), 0.5);
  else if (mode === 'film') { act(a, ['surprise', 'beam', 'grin'][i % 3], { armRx: -2.0, elbowRx: -0.9, armLx: -1.7, elbowLx: -1.1 }, 0.1); if (i < phones.length) { phones[i].visible = true; grip(a, phones[i], { hand: 'R', size: 1.0 }); } }
  else act(a, ['flat', 'happy', 'smug', 'bored'][i % 4], bodyLife(t, 30 + i, { calm: 0.6 }), 0.3); });
const hideAll = () => { ALL.forEach(a => { a.visible = false; a.rotation.set(0, 0, 0); a.scale.y = a.scale.x; }); [bennyShades, foam, extinguisher, toaster, tFire, mug, mug2, cardArrow, fries, bigFry, brain, zedAura, confetti, errTag, fryTag, cake, bTable, ...phones].forEach(o => o.visible = false);
  TAGS.forEach(s => s.visible = false); radio.rotation.set(0, -Math.PI / 2, 0); bonkPost.rotation.set(0, 0, 0); board.visible = true; [cardArrow, fries, bigFry, mug, mug2, extinguisher, ...phones].forEach(o => { if (o.parent !== scene) scene.add(o); }); };
const showTags = (t) => TAGS.forEach((s, av) => { if (!av.visible) return; s.visible = true; const h = headP(av); s.position.copy(h).add(v3(0, 1.75 * av.scale.x + 0.15 + (av === zed && brain.visible ? 0.45 * brain.scale.x : 0) + Math.sin(t * 2 + av.userData.P.o.seed) * 0.03, 0)); });
const benTag = (s, t, pop = 1) => { s.visible = true; const h = headP(benny); s.position.copy(h).add(v3(0, 1.75 * benny.scale.x + 0.2, 0)); const k = E.out(clamp(pop)); s.material.opacity = k; s.scale.set(s.userData.w0 * (0.6 + 0.4 * k), s.userData.h0 * (0.6 + 0.4 * k), 1); };
errTag.userData.w0 = 1.7; errTag.userData.h0 = 0.3; fryTag.userData.w0 = 1.5; fryTag.userData.h0 = 0.33;

const CUTS = [['whip', 0.85], ['whip', 1.7], ['zoomBlur', ve('hook2') + 0.02], ['dip', TL.scenes[1].start, { half: 0.2 }], ['zoomBlur', ST.ERR2], ['dip', TL.scenes[2].start, { half: 0.2 }],
  ['whip', vs('fred') - 0.05], ['whip', vs('gains') - 0.05], ['zoomBlur', vs('c_stonks')], ['whip', vs('nina') - 0.05], ['whip', vs('rex') - 0.05], ['whip', vs('mae') - 0.05], ['zoomBlur', vs('c_side')], ['whip', vs('kai') - 0.05], ['whip', vs('zed') - 0.05],
  ['dip', TL.scenes[3].start, { half: 0.22 }], ['zoomBlur', ST.FIRE4], ['dip', TL.scenes[4].start, { half: 0.2 }], ['zoomBlur', ST.ARROW5], ['dip', TL.scenes[5].start, { half: 0.2 }], ['zoomBlur', ST.BONK6 - 0.02], ['zoomBlur', ST.EYE6],
  ['dip', TL.scenes[6].start, { half: 0.3 }], ['zoomBlur', ST.DANCE8], ['whip', ST.PHONES8 - 0.05], ['zoomBlur', ST.TAG8], ['dip', TL.scenes[8].start, { half: 0.2 }], ['whip', vs('song9') + 0.05], ['whip', vs('still') - 0.05], ['dip', TL.scenes[9].start, { half: 0.2 }]];
const cut = cuts(stage.renderer.domElement, CUTS);

window.renderAt = function (t) {
  T.begin(t); hideAll(); end.update(t);
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1];
  let C, mood = 'bright', lo = { t, grain: 0.03, ca: 0.2 }, shake = null, sty, styAmt, camFill;
  switch (sc.id) {
    case 1: { // HOOK: fast tour of memes → Benny, the only one with no tag → the parade banner "memes only"
      allHome(t); put(benny, 0.2, -6.2, 0, 0); act(benny, t > ve('hook2') ? 'flat' : 'blank', mix(bodyLife(t, 1, { calm: 0.6 }), t > ve('hook2') ? { headY: Math.sin(t * 1.5) * 0.25 } : {}), 0.2); crowdAt(t, 'idle');
      if (t < 0.85) C = CUM(t, 0, 0.85, fred, { dir: 0.2, d: 4.8, ly: -0.2 }, 4.2);                                                  // 🔥 this is fine
      else if (t < 1.7) C = CUM(t, 0.85, 1.7, gains, { dir: -0.15, d: 5.4, ly: 0.2, h: -0.3 }, 4.8);                                  // 📈 stonks
      else if (t < vs('hook2') - 0.05) { put(rex, lerp(-5.6, -4.4, (t - 1.7) / 0.6), -4.6, Math.PI / 2, 0); act(rex, 'flat', walk(t * 1.6, 2.4 * rex.scale.x, 1), 0.05); C = K(v3(-3.2, 1.0, -1.4), v3(-4.8, 1.9, -4.6), 46); } // 🗿 Rex walks by (slow-mo)
      else if (t < ve('hook2') + 0.02) C = KM(t, vs('hook2'), ve('hook2'), v3(0.2, 6.2, 2.8), v3(0.2, 5.0, 0.8), v3(0.2, 0.6, -7.0), v3(0.2, 0.9, -6.4), 52); // crane down: every head has a tag... except one
      else if (t < vs('parade') - 0.05) { C = cuCam(benny, { dir: 0, d: 5.2, ly: 0.05 }); STICK('nm', '❌ NO MEME', ve('hook2') + 0.1, { size: 92, color: '#ff4a3a', dur: 1.0, y: 380 }); }
      else C = KM(t, vs('parade'), sc.end, v3(0.5, 1.25, -3.4), v3(0.45, 1.3, -3.9), v3(0, 2.6, -17.6), v3(0, 2.8, -17.6), 56);      // Benny looks at the banner
      STICK('lol', 'LOLBURY', 0.15, { size: 96, color: '#ffffff', dur: 1.4, y: 330, rot: 0 });
      if (t > vs('parade') + 1.2) STICK('mo', '🚫 MEMES ONLY', vs('parade') + 1.3, { size: 78, color: '#ff4a3a', dur: 1.2 });
      break; }
    case 2: { // the birthday: 13 candles → wait → 404 MEME NOT FOUND → "Default" (kids laugh, Lena smiles at him)
      cake.visible = bTable.visible = true; put(benny, 0, -7.75, 0, 0); const blown = t > ST.BLOW2 + 0.2;
      cake.userData.flames.forEach(f => f.visible = !blown);
      act(benny, t > vs('default') ? 'sad' : t > ST.ERR2 ? 'shock' : t > ST.BLOW2 + 0.4 ? 'surprise' : t > ST.BLOW2 - 0.3 ? 'round' : 'beam', t > ST.BLOW2 + 0.4 && t < ST.ERR2 ? { headX: -0.25, armLx: -0.3, armRx: -0.3 } : t > vs('default') ? { headX: 0.12, armLz: -0.15, armRz: 0.15 } : { bodyX: t > ST.BLOW2 - 0.3 && t < ST.BLOW2 + 0.3 ? 0.2 : 0 }, 0.2);
      crowd.slice(0, 6).forEach((a, i) => { const [x, z] = [[-2.0, -7.9], [-1.1, -9.0], [2.0, -7.9], [1.1, -9.0], [-2.7, -6.8], [2.7, -6.8]][i]; put(a, x, z, Math.atan2(-x, -7.3 - z), 0);
        if (t > vs('default') - 0.2) act(a, 'laugh', mix(i % 2 ? POINT : { armLz: -0.3, armRz: 0.3 }, { bodyX: 0.2 + Math.abs(Math.sin(t * 9 + i)) * 0.12 }), 0.4); else act(a, t > ST.ERR2 ? 'surprise' : 'beam', t < ST.BLOW2 ? { armLz: -2.4 + Math.sin(t * 8 + i) * 0.2, armRz: 2.4 } : bodyLife(t, i), 0.4); TAGS.get(a).visible = true; });
      put(lena, 3.6, -9.6, -0.7, 0); act(lena, t > vs('default') ? 'worried' : 'smile', t < ST.BLOW2 ? { armRz: 2.6 + Math.sin(t * 6) * 0.3 } : bodyLife(t, 9), 0.3);
      if (t > ST.ERR2) benTag(errTag, t, (t - ST.ERR2) / 0.25);
      if (t < ST.BLOW2 - 0.35) C = K(v3(0.3, 2.6, -2.4), v3(0, 1.0, -7.4), 50);                                                               // the party, wide
      else if (t < ST.BLOW2 + 0.9) C = cuCam(benny, { dir: 0, d: 4.8, ly: -0.6 });                                                           // he blows
      else if (t < ST.ERR2 - 0.05) { C = KM(t, ST.BLOW2 + 0.9, ST.ERR2, v3(0, 2.0, -4.6), v3(0, 2.2, -5.2), v3(0, 2.0, -7.75), v3(0, 2.2, -7.75), 40); STICK('w8', '⏳ …', ST.BLOW2 + 1.0, { size: 90, color: '#ffffff', dur: 0.9, y: 380 }); } // waiting for the meme
      else if (t < vs('default') - 0.05) C = KM(t, ST.ERR2, vs('default'), v3(0, 2.1, -3.0), v3(0, 2.1, -3.5), v3(0, 2.0, -7.75), v3(0, 2.0, -7.75), 46); // 404 + "Nothing."
      else if (t < ST.DEF2 + 0.6) { C = K(v3(0.9, 1.9, -3.2), v3(-0.2, 1.4, -8.0), 54); STICK('df', '"DEFAULT" 🤣', vs('default') + 0.5, { size: 88, color: '#ffffff', dur: 1.4 }); } // the kids laugh
      else { C = cuCam(lena, { dir: -0.2, d: 4.6, ly: -0.4 }); crowd.forEach(a => { a.visible = false; TAGS.get(a).visible = false; }); } // only Lena doesn't laugh
      if (t < ST.BLOW2) STICK('13', '🎂 13!', 7.4, { size: 96, color: '#ffd24a', dur: 1.5, y: 360 });
      break; }
    case 3: { // Benny studies the memes — each one gets its line + its ORIGINAL sound + 2 shots
      allHome(t, { skip: [rex] }); put(benny, -1.6, -1.6, -0.5, 0); act(benny, 'determined', { armLx: -1.2, elbowLx: -1.4, armRx: -1.0, elbowRx: -1.2, headX: 0.1 }, 0.2); crowdAt(t, 'idle', { skip: [crowd[0], crowd[3], crowd[7]] });
      const rexT0 = vs('rex') - 0.2, wr = GO(rex, t, rexT0, ve('c_sigma') - rexT0 + 0.3, [-6.5, -4.8], [-0.5, -4.8], null, null, 1.6); act(rex, 'flat', wr.pose, 0.05);
      const mt = t > vs('c_side') && t < ve('c_side') + 0.4; maeSit(t, mt ? 'sideeye' : 'flat', mt ? 0.55 : 0);
      if (t > vs('zed')) zedPose(t, clamp((t - vs('zed') - 0.8) / 1.0) * 1.6);
      if (t < vs('fred') - 0.05) { C = KM(t, sc.start, vs('fred'), v3(-3.8, 2.1, 1.2), v3(-3.4, 2.0, 0.6), v3(-1.6, 1.0, -1.6), v3(-1.6, 1.0, -1.6), 46); STICK('nb', '📓 MEME RESEARCH', sc.start + 0.4, { size: 66, color: '#ffffff', dur: 1.6, y: 360, rot: 0 }); }
      else if (t < vs('c_fine') + 0.05) C = K(v3(-6.4, 2.4, -6.8), v3(-9.0, 1.8, -14.6), 50);                                                                     // the burning cafe
      else if (t < vs('gains') - 0.05) { C = CUM(t, vs('c_fine'), vs('gains'), fred, { dir: 0.15, d: 4.6, ly: -0.3 }, 4.0); STICK('tf', 'this is fine. ☕🔥', vs('c_fine') + 0.2, { size: 70, color: '#ffffff', dur: 2.6, y: 360, rot: 0 }); }
      else if (t < vs('c_stonks') - 0.05) C = K(v3(8.6, 1.6, -7.8), v3(8.6, 2.2, -14.4), 50);                                                                   // Gains + the board
      else if (t < vs('nina') - 0.05) { C = K(v3(7.4, 1.0, -9.6), v3(8.6, 2.4, -13.6), 46); STICK('st', '📈 STONKS', vs('c_stonks'), { size: 104, color: '#7dffa8', dur: 1.1 }); } // low hero shot
      else if (t < vs('c_ice') - 0.05) C = K(v3(-5.0, 1.6, -7.2), v3(-3.4, 1.4, -10.0), 46);                                                                   // past the ring light
      else if (t < vs('rex') - 0.05) { C = cuCam(nina, { dir: -0.2, d: 4.8, ly: -0.3 }); STICK('ic', '🍦✅', vs('c_ice') + 0.3, { size: 100, dur: 1.2, x: 780, y: 520 }); }
      else if (t < vs('c_sigma') + 0.9) C = K(v3(rex.position.x + 2.0, 0.6, -2.4), v3(rex.position.x + 0.2, 2.2, -4.8), 52);                                  // low tracking: the sigma walk
      else if (t < vs('mae') - 0.05) { C = CUM(t, vs('c_sigma') + 0.9, vs('mae'), rex, { dir: -0.5, d: 4.8, ly: -0.2 }, 4.2); STICK('sg', '🗿', vs('c_sigma') + 1.0, { size: 120, dur: 1.6, x: 800, y: 480 }); }
      else if (t < vs('c_side') - 0.05) C = K(v3(5.6, 2.0, -1.8), v3(4.2, 1.2, -6.4), 46);                                                                     // Granny on her bench
      else if (t < vs('kai') - 0.05) C = CUM(t, vs('c_side'), vs('kai'), mae, { dir: 0, d: 4.4, ly: -0.25 }, 3.4);                                              // 👀 BOMBASTIC SIDE EYE push
      else if (t < vs('c_mew') - 0.05) C = K(v3(2.4, 1.3, -8.4), v3(1.9, 1.3, -11.6), 46);
      else if (t < vs('zed') - 0.05) { C = cuCam(kai, { dir: 0.1, d: 5.0, ly: -0.2, h: -0.2 }); STICK('mw', '🤫🧏‍♂️', vs('c_mew') + 0.2, { size: 110, dur: 1.6, x: 790, y: 520 }); }
      else if (t < vs('zed') + 1.3) C = K(v3(-4.4, 1.0, -8.2), v3(-6.4, 0.9, -11.0), 46);
      else C = KM(t, vs('zed') + 1.3, sc.end, v3(-5.0, 1.3, -8.8), v3(-5.5, 1.5, -9.5), v3(-6.4, 1.3, -11.0), v3(-6.4, 1.5, -11.0), 44);                    // the brain grows
      break; }
    case 4: { // Day 1: "this is fine" — Benny sits next to Fred with a coffee, the toaster catches fire, he panics, Fred calmly sprays him with foam
      fredSit(t, t > ST.FIRE4 ? 'flat' : 'beam', !(t > ST.FOAM4 - 0.6 && t < ST.FOAM4 + 0.6)); allHome(t, { skip: [fred, rex, lena, zed] });
      fredChair.visible = true; const bx = -7.7, bz = -13.6, sitting = t < ST.PANIC4;
      toaster.visible = true; toaster.position.set(-8.25, 0.95, -12.9); toaster.userData.toast.position.y = t > ST.TOAST4 ? 0.28 : 0.2;
      tFire.visible = t > ST.FIRE4; tFire.position.set(-8.25, 1.1, -12.9); tFire.scale.setScalar(1 + clamp((t - ST.FIRE4) / 1.2) * 1.4); tFire.userData.update(t);
      if (sitting) { put(benny, bx, bz, -0.25, T.sitY(benny, 0.55)); act(benny, t > ST.FIRE4 + 0.2 ? 'worried' : 'beam', mix(T.SIT, SIP, t < ST.FIRE4 ? { headZ: 0.1 } : {}), 0.2); mug2.visible = true; grip(benny, mug2, { hand: 'R', size: 1.0 }); }
      else { put(benny, bx + Math.sin(t * 9) * 0.06, bz + 0.6, -0.25 + Math.sin(t * 6) * 0.6, 0); act(benny, 'scared', FLAIL(t), 0.4); }
      if (t > ST.FOAM4 - 0.6 && t < ST.FOAM4 + 0.6) { extinguisher.visible = true; grip(fred, extinguisher, { hand: 'R', size: 1.0 }); act(fred, 'flat', mix(T.SIT, { armRx: -1.4, armRz: 0.5 }), 0.1); }
      if (t > ST.FOAM4) { foam.visible = true; const g = clamp((t - ST.FOAM4) / 0.4); foam.children.forEach(b => { const [x, y, z] = b.userData.p; b.position.set(benny.position.x + x, y * 1.15 * benny.scale.x / 0.3, benny.position.z + z + 0.1); b.scale.setScalar(E.out(g)); }); tFire.visible = false; act(benny, 'flat', { armLz: -0.2, armRz: 0.2 }, 0); }
      if (t < vs('day1') + 0.9) { C = KM(t, sc.start, vs('day1') + 0.9, v3(-5.4, 2.6, -8.4), v3(-6.0, 2.2, -9.4), v3(-8.4, 1.2, -13.4), v3(-8.4, 1.2, -13.4), 50); STICK('d1', 'DAY 1', sc.start + 0.2, { size: 100, color: '#ffffff', dur: 1.2, y: 330, rot: 0 }); }
      else if (t < ST.TOAST4 - 0.05) { C = cuCam(benny, { dir: 0.3, d: 4.6, ly: -0.35 }); STICK('tfb', 'this is fine. 😎☕', vs('day1') + 1.0, { size: 66, color: '#ffffff', dur: 1.4, y: 380, rot: 0 }); }
      else if (t < ST.FIRE4 + 0.6) C = K(v3(-7.3, 1.6, -10.6), v3(-8.0, 1.0, -13.0), 44);                                                                       // insert: the toaster pops... and burns
      else if (t < ST.PANIC4) C = cuCam(benny, { dir: 0.2, d: 4.4, ly: -0.35 });                                                                                 // the face
      else if (t < ST.FOAM4 + 0.1) { C = K(v3(-6.0, 1.8, -8.6), v3(-8.4, 1.1, -13.2), 50); shake = v3(Math.sin(t * 41) * 0.05, Math.sin(t * 37) * 0.04, 0); STICK('nf', '🔥 NOT FINE 🔥', ST.PANIC4 + 0.1, { size: 92, color: '#ff4a3a', dur: 1.0 }); }
      else if (t < vs('notfine') + 0.6) C = K(v3(-7.3, 1.6, -10.4), v3(-8.2, 1.2, -13.4), 46);                                                                    // foam
      else C = cuCam(fred, { dir: -0.2, d: 4.6, ly: -0.3 });                                                                                                       // Fred sips. deadpan.
      break; }
    case 5: { // Day 2: stonks — Benny next to Mr. Gains holds up a cardboard arrow… it flops down. sad violin.
      gainsPose(t); allHome(t, { skip: [gains, rex] }); put(benny, 7.3, -13.0, 0.15, 0); const up = t > ST.ARROW5, flop = clamp((t - ST.FLOP5) / 0.35);
      act(benny, t > ST.NOT5 ? 'sad' : up ? 'beam' : 'determined', up ? mix({ armRx: -2.6, elbowRx: -0.2, armRz: -0.1 }, t > ST.NOT5 ? { headX: 0.12 } : {}) : { armRx: -0.6, elbowRx: -1.0 }, 0.2);
      cardArrow.visible = true; grip(benny, cardArrow, { hand: 'R', size: 1.0 }); cardArrow.rotation.x = E.out(flop) * Math.PI * 0.95;
      if (t > ST.NOT5) act(gains, 'sad', { armLz: -0.2, armRz: 0.2, headX: 0.15 }, 0.1);
      if (t < vs('day2') + 0.4) { C = K(v3(5.4, 2.2, -8.4), v3(8.0, 1.8, -14.0), 50); STICK('d2', 'DAY 2', sc.start + 0.2, { size: 100, color: '#ffffff', dur: 1.2, y: 330, rot: 0 }); }
      else if (t < ST.FLOP5 - 0.05) { C = K(v3(6.4, 0.9, -10.2), v3(7.6, 2.4, -13.6), 46); STICK('st2', '📈 STONKS?!', ST.ARROW5 + 0.15, { size: 96, color: '#7dffa8', dur: 1.0 }); }  // low hero: both of them
      else if (t < ST.NOT5 + 0.2) C = K(v3(6.9, 1.7, -11.6), v3(7.3, 1.6, -13.0), 40);                                                                               // insert: the arrow flops
      else if (t < vs('down') - 0.05) { C = cuCam(gains, { dir: -0.25, d: 5.0, ly: -0.2 }); STICK('ns', '📉 NOT STONKS', ST.NOT5 + 0.2, { size: 92, color: '#ff4a3a', dur: 1.4 }); }
      else C = CUM(t, vs('down'), sc.end, benny, { dir: 0.2, d: 4.6, ly: -0.35 }, 4.0);                                                                              // sad Benny, slow push
      break; }
    case 6: { // Day 3: the sigma walk — sunglasses, slow motion, phonk … BONK into the lamp post. Granny Mae: BOMBASTIC SIDE EYE.
      allHome(t, { skip: [rex] }); const w0 = vs('c_sigma2') - 0.6, wb = GO(benny, t, w0, ST.BONK6 - w0, [-7.0, -2.8], [-1.35, -2.95], null, null, 1.6);
      const hit = clamp((t - ST.BONK6) / 0.35); if (t < ST.BONK6) act(benny, 'smug', mix(wb.pose, { headX: -0.08 }), 0.05);
      else { put(benny, -1.45 - E.out(hit) * 0.25, -2.95, Math.PI / 2, 0); benny.rotation.x = 0; benny.rotation.z = E.out(hit) * 1.35; act(benny, 'sleep', { armLz: -0.6, armRz: 0.6 }, 0); bonkPost.rotation.z = Math.sin((t - ST.BONK6) * 20) * Math.exp(-(t - ST.BONK6) * 4) * 0.06; }
      bennyShades.visible = true;
      const eye = t > ST.EYE6 - 0.1; maeSit(t, eye ? 'sideeye' : 'flat', eye ? 0.6 : 0);
      if (t < vs('c_sigma2')) { C = KM(t, sc.start, vs('c_sigma2'), v3(-4.2, 2.6, 1.8), v3(-4.6, 2.4, 1.2), v3(-6.6, 1.0, -2.8), v3(-6.6, 1.0, -2.8), 50); STICK('d3', 'DAY 3', sc.start + 0.2, { size: 100, color: '#ffffff', dur: 1.2, y: 330, rot: 0 }); }
      else if (t < vs('c_sigma2') + 1.4) { const bp = benny.position; C = K(v3(bp.x + 1.6, 0.5, bp.z + 1.6), v3(bp.x, 1.5, bp.z), 52); STICK('sg2', '🗿 SIGMA', vs('c_sigma2') + 0.2, { size: 92, color: '#ffffff', dur: 1.2 }); } // low sigma hero
      else if (t < ST.BONK6 - 0.05) { const bp = benny.position; C = K(v3(bp.x - 0.9, 1.3, bp.z + 2.6), v3(bp.x + 0.5, 1.1, bp.z - 0.3), 50); }                                 // he doesn't see the post coming
      else if (t < ST.EYE6 - 0.05) { C = K(v3(-0.2, 2.2, 1.6), v3(-1.6, 0.6, -3.0), 48); STICK('bk', '💥 BONK', ST.BONK6 + 0.05, { size: 110, color: '#ffd24a', dur: 0.8 }); }
      else if (t < vs('saw') - 0.05) C = CUM(t, ST.EYE6, vs('saw'), mae, { dir: 0, d: 4.6, ly: -0.25 }, 3.4);                                                              // BOMBASTIC SIDE EYE
      else C = K(v3(-0.9, 0.55, -1.7), v3(4.2, 1.0, -6.4), 46);                                                                                                              // over Granny: Benny on the ground
      break; }
    case 7: { // Friday: the parade marches by (all memes), Benny alone at the fry truck → Lena gives him fries → radio
      put(benny, 9.3, -5.6, -0.6, T.sitY(benny, 0.76)); act(benny, t > ST.FRIES7 + 0.3 ? 'smile' : 'sad', mix(T.SIT, t > ST.FRIES7 ? { armRx: -1.2, elbowRx: -1.3 } : { headX: 0.15, armLx: -0.4, armRx: -0.4, elbowLx: -0.6, elbowRx: -0.6 }), 0.15);
      lenaPose(t, 'smile', t > ST.FRIES7 - 0.5 && t < ST.FRIES7 + 0.2 ? { armRx: -1.4 } : t > ST.RADIO7 - 0.4 ? { armLx: -1.3, elbowLx: -0.5 } : {});
      if (t > ST.FRIES7) { fries.visible = true; grip(benny, fries, { hand: 'R', size: 1.0 }); }
      const pT0 = sc.start + 0.2; [rex, gains, nina, kai, zed, mae, ...crowd.slice(0, 4)].forEach((a, i) => { const wp = GO(a, t, pT0, 10.0, [2.0 - i * 1.3, -10.2 - (i % 2) * 1.1], [9.0 - i * 1.3, -10.2 - (i % 2) * 1.1], null, null); act(a, ['beam', 'smug', 'happy'][i % 3], mix(wp.pose, { armLz: -0.4 + Math.sin(t * 6 + i) * 0.3 }), 0.3); });
      if (zed.visible) brainAt(zed, t, 0.6); fredSit(t, 'beam');
      if (t < vs('friday') + 1.6) { C = KM(t, sc.start, vs('friday') + 1.6, v3(-2.0, 5.4, 2.0), v3(-1.0, 4.6, 1.0), v3(-4.0, 1.0, -10.4), v3(-2.0, 1.0, -10.4), 52); STICK('fr', '🎉 FRIDAY', sc.start + 0.3, { size: 96, color: '#ffffff', dur: 1.4, y: 330, rot: 0 }); }
      else if (t < vs('alone') - 0.05) C = K(v3(0.6, 1.4, -6.2), v3(-2.0, 1.4, -10.4), 46);                                                                                 // the parade passes
      else if (t < vs('alone') + 1.5) C = K(v3(6.4, 1.3, -2.4), v3(9.3, 1.0, -5.6), 46);                                                                                    // Benny alone at the truck
      else if (t < vs('lena') - 0.05) C = CUM(t, vs('alone') + 1.5, vs('lena'), benny, { dir: 0.35, d: 4.8, ly: -0.4 }, 4.2);                                             // sad, slow push
      else if (t < ST.FRIES7 + 0.7) C = K(v3(7.8, 1.7, -3.6), v3(10.0, 1.4, -6.4), 46);                                                                                    // Lena hands him fries
      else if (t < ST.RADIO7 - 0.05) C = cuCam(lena, { dir: 0.25, d: 4.6, ly: -0.4 });
      else { C = K(v3(8.7, 1.75, -6.6), v3(10.24, 1.5, -6.9), 40); lena.visible = false; }                                                                                                         // insert: the radio
      break; }
    case 8: { // the song: foot tap → Benny dances with the fries → everyone films → his tag LOADS: PAPA FRITA
      lenaPose(t, t > ST.DANCE8 ? 'laugh' : 'smile', t > ST.DANCE8 ? DANCE(t, 1) : {}); const up = t > ST.DANCE8;
      if (!up) { put(benny, 9.3, -5.6, -0.6, T.sitY(benny, 0.76)); act(benny, 'surprise', mix(T.SIT, { armRx: -1.2, elbowRx: -1.3, legL: -1.5 + Math.max(0, Math.sin(t * 15)) * 0.3 }), 0.1); }
      else { put(benny, 8.2, -4.6, -0.75, 0); act(benny, t > ST.TAG8 ? 'beam' : 'grin', FRITA(t), 0.8); }
      fries.visible = true; grip(benny, fries, { hand: 'R', size: 1.0 });
      [rex, gains, nina, kai, zed, mae].forEach((a, i) => { const p = [[3.4, -6.4], [4.6, -8.4], [2.6, -8.0], [5.6, -6.2], [4.0, -4.6], [2.2, -5.2]][i]; put(a, p[0], p[1], Math.atan2(8.2 - p[0], -4.6 - p[1]), 0); act(a, t > ST.TAG8 ? 'beam' : 'surprise', t > ST.PHONES8 ? { armRx: -2.0, elbowRx: -0.9 } : bodyLife(t, i), 0.2); if (t > ST.PHONES8) { phones[i].visible = true; grip(a, phones[i], { hand: 'R', size: 1.0 }); } });
      if (zed.visible) brainAt(zed, t, 0.6); fredSit(t, 'surprise');
      if (t > ST.TAG8) benTag(fryTag, t, (t - ST.TAG8) / 0.3);
      const ld = clamp((t - ST.PHONES8 - 0.6) / (ST.TAG8 - ST.PHONES8 - 0.6));
      if (t < vs('song8') + 0.6) { C = K(v3(8.7, 1.75, -6.6), v3(10.24, 1.5, -6.9), 40); lena.visible = false; STICK('nt', '♪ ♫', vs('song8') + 0.1, { size: 110, color: '#ffffff', dur: 0.9, x: 760, y: 520 }); } // the radio plays
      else if (t < ST.DANCE8 - 0.05) C = K(v3(7.85, 1.0, -3.44), v3(9.3, 0.7, -5.6), 46);                                                                                  // insert: the foot taps
      else if (t < ST.DANCE8 + 1.0) C = cuCam(benny, { dir: 0.1, d: 5.4, ly: -0.1 });
      else if (t < ST.PHONES8 - 0.05) C = KM(t, ST.DANCE8 + 1.0, ST.PHONES8, v3(5.6, 2.2, -0.8), v3(5.2, 2.0, -1.4), v3(8.2, 1.2, -4.6), v3(8.2, 1.2, -4.6), 50);       // dancing in the street
      else if (t < ST.PHONES8 + 1.4) C = K(v3(9.9, 2.3, -3.0), v3(4.0, 1.1, -6.6), 50);                                                                                  // everyone films
      else if (t < ST.TAG8 - 0.05) { C = K(v3(6.0, 1.5, -2.6), v3(8.2, 1.6, -4.6), 46); STICK('ld', `LOADING MEME… ${Math.round(ld * 99)}%`, ST.PHONES8 + 1.4, { size: 66, color: '#7dffa8', dur: ST.TAG8 - ST.PHONES8 - 1.4, y: 360, rot: 0 }); }
      else C = KM(t, ST.TAG8, sc.end, v3(6.4, 2.0, -1.8), v3(6.9, 2.0, -2.4), v3(8.2, 1.9, -4.6), v3(8.2, 2.0, -4.6), 46);                                               // TAG LOADED
      if (t > ST.TAG8 + 0.2) STICK('ok', 'MEME LOADED ✅', ST.TAG8 + 0.3, { size: 76, color: '#ffd24a', dur: 1.6, y: 360, rot: 0 });
      break; }
    case 9: { // the whole town drops its meme and dances HIS — Fred puts the coffee down, Gains swaps the arrow for a fry, Kai opens his mouth, Zed's brain explodes with joy
      const dancing = t > vs('song9') + 0.2; benTag(fryTag, t, 1);
      put(benny, 0.4, -6.6, 0, 0); act(benny, 'beam', FRITA(t), 0.8); fries.visible = true; grip(benny, fries, { hand: 'R', size: 1.0 });
      const spots = [[-1.8, -8.4], [2.6, -8.6], [-3.2, -6.4], [3.6, -6.2], [-0.6, -9.6], [1.6, -10.4], [-2.6, -10.6]];
      [fred, gains, nina, rex, mae, kai, zed].forEach((a, i) => { put(a, spots[i][0], spots[i][1], Math.atan2(0.4 - spots[i][0], -2 - spots[i][1]) * 0.4, 0); act(a, dancing ? ['beam', 'laugh', 'grin'][i % 3] : 'surprise', dancing ? FRITA(t + i * 0.13, i) : { armLz: -0.3, armRz: 0.3 }, 0.6); });
      if (!dancing) { mug.visible = true; if (mug.parent !== scene) scene.add(mug); mug.position.set(-1.5, 0.02, -8.0); bigFry.visible = false; }
      bigFry.visible = dancing; if (dancing) { grip(gains, bigFry, { hand: 'R', size: 1.0 }); }
      brainAt(zed, t, dancing ? 1.8 : 1); crowdAt(t, dancing ? 'dance' : 'idle', { ring: [0.4, -7.6], r: 5.4 }); lenaPose(t, 'laugh', DANCE(t, 2));
      confetti.visible = t > ST.TRES9 - 0.05;
      if (t < vs('stop') + 1.1) C = K(v3(-1.0, 1.6, -4.2), v3(-1.8, 1.2, -8.4), 44);                                                                                      // Fred puts his coffee down
      else if (t < vs('song9') + 0.05) C = cuCam(gains, { dir: -0.2, d: 5.0, ly: -0.2 });
      else if (t < vs('song9') + 1.9) C = KM(t, vs('song9'), vs('song9') + 1.9, v3(-4.0, 6.4, 0.0), v3(-2.6, 5.2, -1.0), v3(0.4, 0.8, -7.6), v3(0.4, 0.9, -7.6), 52); // crane over the dancing street
      else if (t < vs('song9') + 3.3) C = cuCam(benny, { dir: 0.15, d: 5.6, ly: 0.0 });
      else if (t < vs('song9') + 4.6) { C = cuCam(kai, { dir: 0.1, d: 5.0, ly: -0.2 }); crowd.forEach(a => { a.visible = false; TAGS.get(a).visible = false; }); [fred, gains, nina, rex, zed, mae].forEach(a => { a.visible = false; TAGS.get(a).visible = false; }); bigFry.visible = false; STICK('mo2', 'HE OPENED HIS MOUTH 😮', vs('song9') + 3.4, { size: 60, color: '#ffffff', dur: 1.1, y: 380, rot: 0 }); }
      else if (t < ST.TRES9 - 0.1) C = K(v3(0.6, 1.2, -7.4), v3(-1.8, 1.2, -10.2), 46);                                                                                 // Zed + Granny dancing
      else if (t < vs('still') - 0.05) C = K(v3(2.8, 4.2, 2.8), v3(0.4, 1.2, -7.4), 52);
      else { C = K(v3(-5.6, 1.5, -5.6), v3(-4.6, 1.9, -12.0), 48); crowd[0].visible = crowd[1].visible = false; }                                                                                                         // Fred dances... the cafe is STILL burning behind him
      if (t > vs('still') + 1.0) STICK('sf', '🔥 STILL ON FIRE 🔥', vs('still') + 1.1, { size: 72, color: '#ff8a3a', dur: 1.4 });
      if (t > ST.TRES9 - 0.1) STICK('tres', '¡TRES! 🍟', ST.TRES9, { size: 110, color: '#ffd24a', dur: 1.2 });
      if (t > vs('still') - 0.1) put(fred, -4.4, -9.4, 0.3, 0);
      break; }
    case 10: { // wide: the whole street dances; the question
      benTag(fryTag, t, 1); put(benny, 0.4, -6.6, 0, 0); act(benny, 'beam', FRITA(t), 0.8); fries.visible = true; grip(benny, fries, { hand: 'R', size: 1.0 });
      const spots = [[-1.8, -8.4], [2.6, -8.6], [-3.2, -6.4], [3.6, -6.2], [-0.6, -9.6], [1.6, -10.4], [-2.6, -10.6]];
      [fred, gains, nina, rex, mae, kai, zed].forEach((a, i) => { put(a, spots[i][0], spots[i][1], Math.atan2(0.4 - spots[i][0], -2 - spots[i][1]) * 0.4, 0); act(a, ['beam', 'laugh', 'grin'][i % 3], FRITA(t + i * 0.13, i), 0.6); });
      brainAt(zed, t, 1.8); crowdAt(t, 'dance', { ring: [0.4, -7.6], r: 5.4 }); lenaPose(t, 'laugh', DANCE(t, 2)); bigFry.visible = true; grip(gains, bigFry, { hand: 'R', size: 1.0 });
      C = KM(t, sc.start, sc.end, v3(0.4, 2.0, -1.2), v3(0.4, 3.6, 1.4), v3(0.4, 1.4, -7.2), v3(0.4, 1.2, -7.4), 50);
      break; }
  }
  if (sc.id !== 2) showTags(t); else TAGS.forEach((s, av) => { if (av.visible && s.visible) { const h = headP(av); s.position.copy(h).add(v3(0, 1.75 * av.scale.x + 0.15, 0)); } });
  scene.fog.far = 420; updateAll(life, t);
  if (confetti.visible) { confetti.userData.update(t); const p = confetti.geometry.attributes.position; for (let i = 0; i < p.count; i++) { const d = t - ST.TRES9; p.setY(i, Math.max(0.05, 3 + hash(i) * 5 + d * 2.4 - d * d * 1.3 - hash(i + 9) * d * 1.4)); } p.needsUpdate = true; }
  if (zedAura.visible) zedAura.userData.update(t);
  flashes(t, [ST.TRES9, ST.TAG8]);
  if (window.COVER && !window.COVER_RAW) { hideAll(); fredSit(1, 'beam'); put(benny, -7.6, -12.6, -0.3, 0); act(benny, 'beam', FRITA(0.35), 0.8); fries.visible = true; grip(benny, fries, { hand: 'R', size: 1.0 }); benTag(fryTag, 1, 1); TAGS.get(fred).visible = true; showTags(1); C = K(v3(-7.4, 1.8, -8.6), v3(-8.2, 1.6, -13.2), 50); }
  if (window.CAMOVR) C = window.CAMOVR(t, C, v3);
  if (!C) C = K(v3(0, 3, 10), v3(0, 2, -10), 50);
  lens.set(lo); const res = T.finish(t, C, { mood, inside: false, night: 0, HL, shake, bloom: 0.3, sty, styAmt, camFill }); cut.update(t); return res;
};
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;

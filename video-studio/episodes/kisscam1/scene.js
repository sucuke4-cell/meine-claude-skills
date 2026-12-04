// kisscam1 "In This Town, the Kiss Cam Never Misses…" — trend batch 2026-12-04 (kiss-cam trend; own characters only, no real people).
// humor: strong. Locations: Silverport Arena (x 0): wood court, bleachers full of fans, a 4-sided JUMBOTRON that shows a LIVE second camera
//   (render target → screen texture, with a heart frame) · the concourse (x 600): toilet line, hot-dog stand, nacho stand.
// Skill pass (MANDATORY): interiors → arena + concourse built from parts (bleachers, seats, rails, counters, signs, menu boards) (interiors);
//   life → bouncing crowd, waving foam fingers, light motes, flashing ad boards (living-worlds); people → body-motion + acting (lookAt at
//   the jumbotron, flinch, double take); comedy → storytime-comedy rule of three (duck / nachos / mascot head), escalation, the cut-away
//   twist; cuts → whip, zoomBlur, flash on the twist (cuts-and-camera); the kiss-cam view = a camera-in-camera overlay (cinematic-lens); end card.
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { v3, mat, contactShadow, canvasTex } from '../../shared/world_kit.js';
import { rbox } from '../../shared/prop_kit.js';
import { motes, updateAll } from '../../shared/life_kit.js';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { rimShade } from '../../shared/light_kit.js';
import { E, clamp, lerp } from '../../shared/motion_kit.js';
import { cuts } from '../../shared/cut_kit.js';
import { talkBeats } from '../../shared/body_kit.js';
import { addLens } from '../../shared/lens_kit.js';
import { endCard } from '../../shared/comeback_kit.js';
import { flashes, useCanvas } from '../../shared/impact_fx.js';
import { handPos } from '../../shared/hand_kit.js';
import { setupStage, storyTools, roleHL } from '../../shared/story_kit.js';
const VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur;
const stage = await setupStage(TL, { far: 1500 }); const { scene, camera, renderer } = stage; useCanvas(renderer.domElement);
scene.background = new THREE.Color(0x0c0e18); scene.fog = new THREE.Fog(0x0c0e18, 40, 140);
const txt = (w, h, draw) => { const t = canvasTex(w, h, draw); t.colorSpace = THREE.SRGBColorSpace; return t; };
const hash = i => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
// ================= ARENA (x 0) =================
const woodT = txt(512, 512, (g, W, H) => { g.fillStyle = '#c8945a'; g.fillRect(0, 0, W, H); for (let x = 0; x < W; x += 24) { g.fillStyle = `rgba(90,50,20,${0.06 + hash(x) * 0.1})`; g.fillRect(x, 0, 2, H); } g.strokeStyle = '#f4f0e8'; g.lineWidth = 5; g.beginPath(); g.arc(W / 2, H / 2, 60, 0, 7); g.stroke(); g.beginPath(); g.moveTo(0, H / 2); g.lineTo(W, H / 2); g.stroke();
  g.fillStyle = '#2a5ad8'; g.font = 'bold 44px Arial'; g.textAlign = 'center'; g.fillText('SILVERPORT', W / 2, H / 2 - 80); });
const court = new THREE.Mesh(new THREE.PlaneGeometry(16, 28), new THREE.MeshStandardMaterial({ map: woodT, roughness: 0.3 })); court.rotation.x = -Math.PI / 2; court.receiveShadow = true; scene.add(court);
const floor2 = new THREE.Mesh(new THREE.PlaneGeometry(80, 80), mat(0x1a1c24)); floor2.rotation.x = -Math.PI / 2; floor2.position.y = -0.01; scene.add(floor2);
// bleachers on both long sides: steps + blue seats; ROWS give seat positions
const stepM = mat(0x2a2c36), seatM = mat(0x2a5ad8, { roughness: 0.6 }), seatM2 = mat(0xd83a3a, { roughness: 0.6 });
const ROWS = []; for (const s of [-1, 1]) for (let r = 0; r < 8; r++) { const x = s * (9.5 + r * 1.1), y = r * 0.55; const st = new THREE.Mesh(new THREE.BoxGeometry(1.1, 0.55, 30), stepM); st.position.set(x, y + 0.27, 0); scene.add(st);
  for (let k = -13; k <= 13; k += 0.9) { const se = rbox(0.62, 0.12, 0.6, 0.04, (Math.round(k / 0.9) + r) % 7 === 0 ? seatM2 : seatM); se.position.set(x - s * 0.1, y + 0.62, k); scene.add(se); const bk = rbox(0.62, 0.5, 0.08, 0.04, seatM); bk.position.set(x + s * 0.26, y + 0.85, k); bk.rotation.y = Math.PI / 2; scene.add(bk); }
  ROWS.push({ s, r, x: x - s * 0.1, y: y + 0.62 }); }
const rails = [-1, 1].map(s => { const r = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.06, 30), mat(0xc8c8d0, { metalness: 0.8 })); r.position.set(s * 8.9, 1.0, 0); scene.add(r); return r; });
const adBoards = [-1, 1].map(s => { const c = document.createElement('canvas'); c.width = 1024; c.height = 64; const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; const m = new THREE.Mesh(new THREE.PlaneGeometry(28, 0.7), new THREE.MeshBasicMaterial({ map: t })); m.position.set(s * 8.95, 0.4, 0); m.rotation.y = -s * Math.PI / 2; scene.add(m); return { c, t }; });
const drawAds = t => adBoards.forEach(({ c, t: tx }, i) => { const g = c.getContext('2d'); const k = Math.floor(t * 0.7 + i) % 3; g.fillStyle = ['#d83a3a', '#2a5ad8', '#f4c23a'][k]; g.fillRect(0, 0, 1024, 64); g.fillStyle = '#fff'; g.font = 'bold 44px Arial'; g.textAlign = 'center'; g.fillText(['SILVERPORT SHARKS 🦈', 'NACHOS 2 FOR 1', 'MAKE SOME NOISE!'][k], 512 - ((t * 120) % 200), 48); tx.needsUpdate = true; });
const hoop = (z, ry) => { const g = new THREE.Group(); const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.18, 4, 10), mat(0x3a3a40, { metalness: 0.6 })); pole.position.y = 2; g.add(pole); const board = rbox(2.0, 1.2, 0.08, 0.02, new THREE.MeshPhysicalMaterial({ color: 0xffffff, transparent: true, opacity: 0.5, roughness: 0.1 })); board.position.set(0, 3.9, 0.6); g.add(board);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(0.28, 0.025, 8, 24), mat(0xff5a1a, { metalness: 0.5 })); rim.rotation.x = Math.PI / 2; rim.position.set(0, 3.45, 0.95); g.add(rim); g.position.set(0, 0, z); g.rotation.y = ry; scene.add(g); return g; };
hoop(-14.5, 0); hoop(14.5, Math.PI);
// JUMBOTRON: 4 screens around a box, each shows the kiss-cam render target
const RT = new THREE.WebGLRenderTarget(640, 360, { samples: 2 }); RT.texture.colorSpace = THREE.SRGBColorSpace;
const kissCam = new THREE.PerspectiveCamera(34, 16 / 9, 0.1, 400);
const frameTex = txt(640, 360, (g, W, H) => { g.strokeStyle = '#ff3a8a'; g.lineWidth = 22; g.strokeRect(11, 11, W - 22, H - 22); g.fillStyle = '#ff3a8a'; g.fillRect(W / 2 - 150, 0, 300, 64); g.fillStyle = '#fff'; g.font = 'bold 50px Arial'; g.textAlign = 'center'; g.fillText('KISS CAM', W / 2, 50);
  const heart = (x, y, s) => { g.fillStyle = '#ff3a8a'; g.beginPath(); g.moveTo(x, y + s * 0.3); g.bezierCurveTo(x, y, x - s / 2, y, x - s / 2, y + s * 0.3); g.bezierCurveTo(x - s / 2, y + s * 0.6, x, y + s * 0.8, x, y + s); g.bezierCurveTo(x, y + s * 0.8, x + s / 2, y + s * 0.6, x + s / 2, y + s * 0.3); g.bezierCurveTo(x + s / 2, y, x, y, x, y + s * 0.3); g.fill(); };
  for (let i = 0; i < 8; i++) { heart(40 + i * 80, H - 52, 34); } heart(40, 90, 40); heart(W - 40, 90, 40); });
const jumbo = new THREE.Group(); { const box = rbox(6.6, 4.2, 6.6, 0.1, mat(0x14161e, { metalness: 0.4 })); jumbo.add(box);
  for (let i = 0; i < 4; i++) { const f = new THREE.Group(); f.rotation.y = i * Math.PI / 2; const scr = new THREE.Mesh(new THREE.PlaneGeometry(6.0, 3.375), new THREE.MeshBasicMaterial({ map: RT.texture, toneMapped: false })); scr.position.z = 3.32; f.add(scr);
    const fr = new THREE.Mesh(new THREE.PlaneGeometry(6.0, 3.375), new THREE.MeshBasicMaterial({ map: frameTex, transparent: true, toneMapped: false })); fr.position.z = 3.34; f.add(fr); fr.name = 'frame'; jumbo.add(f); }
  const lip = rbox(6.8, 0.25, 6.8, 0.06, mat(0x22252e, { metalness: 0.5 })); lip.position.y = -2.15; jumbo.add(lip); }
jumbo.position.set(0, 11.5, 0); scene.add(jumbo); const jumboFrames = []; jumbo.traverse(o => { if (o.name === 'frame') jumboFrames.push(o); });
const spots = [-8, -3, 3, 8].map((z, i) => { const l = new THREE.SpotLight(0xfff4e0, 45, 40, 0.6, 0.5, 1.2); l.position.set(i % 2 ? 6 : -6, 16, z); l.target.position.set(0, 0, z * 0.5); scene.add(l, l.target); return l; });
const standLights = [-1, 1].flatMap(s => [-10, 0, 10].map(z => { const l = new THREE.PointLight(0xffe8d0, 40, 26, 1.4); l.position.set(s * 13, 9, z); scene.add(l); return l; }));
const arenaLife = [motes(120, { x0: -12, x1: 12, y0: 2, y1: 12, z0: -12, z1: 12 }, 0xfff0d0, 0.05, 7)]; arenaLife.forEach(o => scene.add(o));
// ================= CONCOURSE (x 600) =================
const CX = 600; const cFloor = new THREE.Mesh(new THREE.PlaneGeometry(30, 16), mat(0x8a8a94, { roughness: 0.4 })); cFloor.rotation.x = -Math.PI / 2; cFloor.position.set(CX, 0, 0); scene.add(cFloor);
const cWall = new THREE.Mesh(new THREE.PlaneGeometry(30, 6), mat(0x3a4a6a)); cWall.position.set(CX, 3, -4); scene.add(cWall); const cCeil = new THREE.Mesh(new THREE.PlaneGeometry(30, 16), mat(0x2a2c36)); cCeil.rotation.x = Math.PI / 2; cCeil.position.set(CX, 5.5, 0); scene.add(cCeil);
const sign = (text, x, y, z, w, col) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, w * 0.25), new THREE.MeshBasicMaterial({ map: txt(512, 128, (g, W, H) => { g.fillStyle = col; g.fillRect(0, 0, W, H); g.fillStyle = '#fff'; g.font = 'bold 72px Arial'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text, W / 2, H / 2 + 4); }), toneMapped: false })); m.position.set(x, y, z); scene.add(m); return m; };
sign('🚻 RESTROOMS', CX - 8, 4.2, -3.95, 4, '#2a5ad8'); const door = rbox(1.4, 2.4, 0.1, 0.03, mat(0x6a7a9a)); door.position.set(CX - 8, 1.2, -3.94); scene.add(door);
sign('🌭 HOT DOGS', CX + 6, 4.2, -3.95, 4, '#d83a3a'); const counter = rbox(5, 1.1, 1.0, 0.05, mat(0xd8d0c0)); counter.position.set(CX + 6, 0.55, -2.8); scene.add(counter);
const grill = rbox(3, 0.1, 0.6, 0.02, mat(0x2a2a2a, { metalness: 0.6 })); grill.position.set(CX + 6, 1.15, -2.8); scene.add(grill);
for (let i = 0; i < 6; i++) { const hd = new THREE.Mesh(new THREE.CapsuleGeometry(0.05, 0.25, 4, 8), mat(0xb8502a)); hd.rotation.z = Math.PI / 2; hd.position.set(CX + 4.8 + i * 0.45, 1.22, -2.8); scene.add(hd); }
const cLights = [-6, 0, 6].map(x => { const l = new THREE.PointLight(0xfff0d8, 12, 14, 1.5); l.position.set(CX + x, 5, 0); scene.add(l); return l; });
// ================= CAST =================
const mk = (name, o) => { const a = makeBlockAvatar({ elbows: true, shoes: 0xf4f4f4, ...o }); a.name = name; a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x * 0.5)); scene.add(a); rimShade(a); return a; };
const gary = mk('Gary', { seed: 701, scale: 0.34, skin: 0xf2d0b0, shirt: 'tee', color: 0x2a5ad8, sleeve: 0x2a5ad8, stripe: 0xf4f0e8, pants: 0x3a3a4a, hair: { style: 'swoop', color: 0xc87a3a }, freckles: true, face: {} });
const noor = mk('Noor', { seed: 702, scale: 0.33, skin: 0xc8946a, shirt: 'jacket', color: 0xd83a6a, sleeve: 0xd83a6a, pants: 0x2a2a3a, hair: { style: 'long', color: 0x1a100a }, lashes: true, blush: true, face: {} });
const edna = mk('Grandma Edna', { seed: 703, scale: 0.33, skin: 0xf0d0b8, shirt: 'coat', color: 0x8a5ab0, sleeve: 0x8a5ab0, pants: 0x3a3a4a, hair: { style: 'bun', color: 0xe8e8e8 }, glasses: 'round', blush: true, face: {} });
const sparky = mk('Sparky', { seed: 704, scale: 0.4, skin: 0xffd23a, shirt: 'tee', color: 0x2a5ad8, sleeve: 0xffd23a, pants: 0xffd23a, shoes: 0x2a5ad8, face: {} });
// Sparky's big foam head (also the one Gary puts on): round, two big eyes, a grin, a fin on top (the Silverport Sharks)
const foamHead = () => { const g = new THREE.Group(); const h = new THREE.Mesh(new THREE.SphereGeometry(1.25, 28, 20), new THREE.MeshStandardMaterial({ color: 0x5aa8e8, roughness: 0.9 })); g.add(h);
  const belly = new THREE.Mesh(new THREE.SphereGeometry(1.0, 24, 16), mat(0xf4f4f4, { roughness: 0.9 })); belly.scale.set(0.9, 0.6, 0.5); belly.position.set(0, -0.45, 0.82); g.add(belly);
  for (const s of [-1, 1]) { const e = new THREE.Mesh(new THREE.SphereGeometry(0.32, 16, 12), mat(0xffffff)); e.position.set(s * 0.45, 0.35, 0.98); g.add(e); const p = new THREE.Mesh(new THREE.SphereGeometry(0.15, 12, 10), mat(0x101010)); p.position.set(s * 0.45, 0.33, 1.27); g.add(p); }
  const fin = new THREE.Mesh(new THREE.ConeGeometry(0.45, 1.0, 4), mat(0x5aa8e8, { roughness: 0.9 })); fin.position.set(0, 1.4, -0.1); fin.scale.z = 0.3; g.add(fin);
  const grin = new THREE.Mesh(new THREE.TorusGeometry(0.42, 0.06, 6, 16, Math.PI), mat(0x1a1a1a)); grin.rotation.z = Math.PI; grin.position.set(0, -0.15, 1.18); g.add(grin); return g; };
const sparkyHead = foamHead(); sparkyHead.position.y = 0.3; sparky.userData.P.head.add(sparkyHead); sparky.userData.P.head.children.forEach(c => { if (c !== sparkyHead && c.isMesh) c.visible = false; });
const garyMascot = foamHead(); garyMascot.position.y = 0.35; garyMascot.scale.setScalar(0.95); gary.userData.P.head.add(garyMascot);
const ref1 = mk('Ref A', { seed: 705, scale: 0.36, skin: 0xf0d0b8, shirt: 'tee', color: 0xd0d0d0, sleeve: 0xd0d0d0, stripe: 0x1a1a1a, pants: 0x1a1a1a, face: {} });
const ref2 = mk('Ref B', { seed: 706, scale: 0.36, skin: 0x8a5a3a, shirt: 'tee', color: 0xd0d0d0, sleeve: 0xd0d0d0, stripe: 0x1a1a1a, pants: 0x1a1a1a, mustache: true, face: {} });
const nachoMan = mk('Nacho man', { seed: 707, scale: 0.36, skin: 0xe8c0a0, shirt: 'tee', color: 0xd83a3a, sleeve: 0xd83a3a, pants: 0x2a2a3a, hat: 'cap', hatColor: 0x2a5ad8, beard: true, face: {} });
const nachoTray = (big = 1) => { const g = new THREE.Group(); const tr = rbox(0.9, 0.12, 0.6, 0.03, mat(0xf4f0e8)); g.add(tr); for (let i = 0; i < 26; i++) { const ch = new THREE.Mesh(new THREE.ConeGeometry(0.09, 0.02, 3), mat(0xf0b83a)); ch.position.set((hash(i) - 0.5) * 0.7, 0.08 + hash(i * 3) * 0.12, (hash(i * 5) - 0.5) * 0.4); ch.rotation.set(hash(i) * 3, hash(i * 7) * 3, hash(i * 9) * 3); g.add(ch); }
  const cheese = new THREE.Mesh(new THREE.SphereGeometry(0.3, 16, 8, 0, Math.PI * 2, 0, Math.PI / 2), mat(0xffc81a, { roughness: 0.3 })); cheese.scale.set(1.1, 0.35, 0.7); cheese.position.y = 0.1; g.add(cheese); g.scale.setScalar(big); scene.add(g); return g; };
const nachoA = nachoTray(1), nachoG = nachoTray(1.6);
const fans = Array.from({ length: 34 }, (_, i) => { const a = mk('Fan ' + i, { seed: 720 + i, scale: 0.3, skin: [0xf2d0b0, 0xc8946a, 0x8a5a3a, 0xe0b890][i % 4], shirt: 'tee', color: [0x2a5ad8, 0xd83a3a, 0xf4c23a, 0xf4f4f4, 0x3ab07a][i % 5], sleeve: [0x2a5ad8, 0xd83a3a, 0xf4c23a, 0xf4f4f4, 0x3ab07a][i % 5], pants: 0x2a2a3a,
  hair: { style: ['curly', 'slick', 'bun', 'swoop', 'long', 'pixie'][i % 6], color: [0x1a100a, 0x6a3a1a, 0xd8b060][i % 3] }, hat: i % 7 === 0 ? 'cap' : undefined, hatColor: 0x2a5ad8, face: {} }); a.userData.noShadow = true; return a; });
const line = Array.from({ length: 4 }, (_, i) => mk('Line ' + i, { seed: 760 + i, scale: 0.33, skin: [0xf2d0b0, 0xc8946a, 0x8a5a3a, 0xe0b890][i], shirt: 'tee', color: [0x3ab07a, 0xd83a3a, 0x2a5ad8, 0xf4c23a][i], sleeve: [0x3ab07a, 0xd83a3a, 0x2a5ad8, 0xf4c23a][i], pants: 0x2a2a3a, hair: { style: ['slick', 'curly', 'bob', 'swoop'][i], color: 0x2a1a10 }, face: {} }));
const cook = mk('Cook', { seed: 770, scale: 0.36, skin: 0xe0b890, shirt: 'tee', color: 0xf4f4f4, sleeve: 0xf4f4f4, apron: 0xd83a3a, hat: 'chef', pants: 0x2a2a3a, mustache: true, face: {} });
const couple = [mk('Fan couple A', { seed: 780, scale: 0.32, skin: 0xe0b890, shirt: 'tee', color: 0xd83a3a, sleeve: 0xd83a3a, pants: 0x2a2a3a, hair: { style: 'slick', color: 0x2a1a10 }, face: {} }), mk('Fan couple B', { seed: 781, scale: 0.31, skin: 0xf2d0b0, shirt: 'tee', color: 0xf4c23a, sleeve: 0xf4c23a, pants: 0x2a2a3a, hair: { style: 'ponytail', color: 0x6a3a1a }, lashes: true, face: {} })];
const hearts = (() => { const N = 30, g = new THREE.Group(); const hm = new THREE.MeshBasicMaterial({ color: 0xff3a8a, toneMapped: false }); const shape = new THREE.Shape(); shape.moveTo(0, 0.3); shape.bezierCurveTo(0, 0.5, -0.4, 0.5, -0.4, 0.2); shape.bezierCurveTo(-0.4, -0.05, 0, -0.2, 0, -0.4); shape.bezierCurveTo(0, -0.2, 0.4, -0.05, 0.4, 0.2); shape.bezierCurveTo(0.4, 0.5, 0, 0.5, 0, 0.3);
  const geo = new THREE.ShapeGeometry(shape); for (let i = 0; i < N; i++) { const m = new THREE.Mesh(geo, hm); m.scale.setScalar(0.12 + hash(i) * 0.1); g.add(m); } scene.add(g); g.userData.update = (t, c, t0) => { g.children.forEach((m, i) => { const k = ((t - t0) * 0.6 + hash(i * 3)) % 1; m.position.set(c.x + (hash(i) - 0.5) * 1.6, c.y + k * 1.6, c.z + (hash(i * 5) - 0.5) * 0.6); m.lookAt(camera.position); }); }; return g; })();
const ALL = [gary, noor, edna, sparky, ref1, ref2, nachoMan, ...line, cook, ...couple];
const lens = addLens(stage);
const end = endCard({ t0: vs('you') + 0.3, teaser: 'Comment 💋 or 🏃 — what would YOU do?', cta: 'FOLLOW', share: 'Tag the friend who would hide' });
const T = storyTools(stage, TL, { G: [gary], O: [noor] }); const { put, act, headP } = T;
const HL = roleHL({ gold: /gary|noor/i, key: /kiss cam|kiss/i, red: /ducked|nachos|mascot|grandma/i, green: /waiting/i });
const CUTS = [['zoomBlur', vs('found') - 0.06], ['whip', vs('date') - 0.08], ['zoomBlur', vs('please') - 0.06], ['whip', vs('kisscam') - 0.08], ['whip', vs('ducked') - 0.08], ['whip', vs('nachos') - 0.08], ['whip', vs('mascot') - 0.08],
  ['whip', vs('followed') - 0.08], ['zoomBlur', vs('how') - 0.06], ['dip', vs('gaveup') - 0.2, { half: 0.25 }], ['flash', vs('grandma') + 1.2, { half: 0.12 }], ['whip', vs('waiting') - 0.08]];
const cut = cuts(renderer.domElement, CUTS);
const mix = (...ps) => ps.reduce((a, p) => { for (const k in p) a[k] = (a[k] || 0) + (p[k] || 0); return a; }, {});
const cuCam = (av, o = {}) => { const h = headP(av), k = av.scale.x / 0.4, yaw = av.rotation.y + (o.dir ?? 0), d = (o.d ?? 4.6) * k; return { cam: h.clone().add(v3(Math.sin(yaw) * d, (o.h ?? 0.15) * k, Math.cos(yaw) * d)), look: h.clone().add(v3(0, (o.ly ?? -0.45) * k, 0)), fov: o.fov ?? 36, raw: true }; };
const STICK = (id, text, t0, o = {}) => T.S(id, text, null, t0, { x: o.x ?? 540, y: o.y ?? 430, dur: o.dur ?? 1.3, size: o.size ?? 82, color: o.color ?? '#ffd24a', rot: o.rot ?? -5, anim: 'auto' });
// a full-screen KISS CAM frame (DOM overlay) for the shots where we SEE the kiss-cam view
const kcDiv = document.createElement('div'); kcDiv.style.cssText = 'position:absolute;inset:0;pointer-events:none;border:34px solid #ff3a8a;box-sizing:border-box;display:none;box-shadow:inset 0 0 60px rgba(255,58,138,.6)';
kcDiv.innerHTML = '<div style="position:absolute;top:-34px;left:50%;transform:translateX(-50%);background:#ff3a8a;color:#fff;font:bold 84px Lilita,Arial;padding:6px 46px 14px;border-radius:0 0 30px 30px">💋 KISS CAM 💋</div><div style="position:absolute;top:150px;right:60px;color:#fff;font:bold 54px Arial;display:flex;align-items:center;gap:14px"><span style="width:30px;height:30px;border-radius:50%;background:#ff2a2a;display:inline-block"></span>LIVE</div>';
document.body.appendChild(kcDiv);
// seating: Gary + Noor on the left stand, row 2, z = 0 / 0.9 (they face +x towards the court)
const seatOf = (s, r, z) => { const R = ROWS.find(q => q.s === s && q.r === r); return v3(R.x, R.y, z); };
const sitSeat = (av, p, face, pose = {}, e = 0.4) => { const ry = p.x < 0 ? Math.PI / 2 : -Math.PI / 2; put(av, p.x, p.z, ry, T.sitY(av, p.y + 0.06)); act(av, face, mix(T.SIT, pose), e); return av; };
const GS = seatOf(-1, 2, 0), NS = seatOf(-1, 2, 0.9);
const fanSeats = fans.map((f, i) => { const s = i % 2 ? 1 : -1, r = Math.floor(i / 2) % 7 + (i % 5 === 0 ? 1 : 0), z = -12 + ((i * 3.7) % 24); return seatOf(s, Math.min(7, r), Math.abs(z - 0.45) < 1.6 && s < 0 && r < 4 ? z + 3.2 : z); });
const crowd = (t, mood = 'beam', cheer = 0.5) => fans.forEach((f, i) => { sitSeat(f, fanSeats[i], i % 3 === 0 ? 'laugh' : mood, (cheer > 0.3 && i % 2) ? { armLz: -2.6 + Math.sin(t * 8 + i) * 0.3, armRz: 2.6 } : { headX: -0.25 }, 0.3); f.position.y += Math.abs(Math.sin(t * 7 + i)) * 0.05 * cheer; });
const hideAll = () => { ALL.forEach(a => { a.visible = false; a.rotation.set(0, 0, 0); }); fans.forEach(f => f.visible = false); nachoA.visible = nachoG.visible = false; garyMascot.visible = false; hearts.visible = false; };
// two-shot of the seated couple, framed on their HEADS (first version aimed at the seat → faces at the bottom edge)
const seatCam = (d0 = 3.2, fov = 34, dz = 0, d = d0 * 1.25) => { const hm = headP(gary).add(headP(noor)).multiplyScalar(0.5); return { cam: hm.clone().add(v3(d, 0.25, dz)), look: hm.clone().add(v3(0, -0.2, 0)), fov, raw: true }; };
// wide: from high in the LEFT stand towards the jumbotron — the right stand full of fans fills the lower half (court-level version was black)
const jumboCam = (u, from = 0, to = 1) => ({ cam: v3(lerp(-17, -15.5, lerp(from, to, u)), lerp(6.4, 5.8, lerp(from, to, u)), lerp(5, 2.5, lerp(from, to, u))), look: v3(0, 7.6, 0), fov: 52, raw: true });
const look = (fromAv, p) => Math.atan2(p.x - fromAv.position.x, p.z - fromAv.position.z) - fromAv.rotation.y;

window.renderAt = function (t) {
  T.begin(t); hideAll(); end.update(t); drawAds(t);
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1];
  let C, KC = null, kcView = false, where = 'arena', lo = { t, grain: 0.03, ca: 0.2 };
  const u = clamp((t - sc.start) / (sc.end - sc.start));
  const showSeats = (gFace = 'worried', gPose = {}, nFace = 'beam', nPose = {}) => { sitSeat(gary, GS, gFace, gPose); sitSeat(noor, NS, nFace, nPose); };
  switch (sc.id) {
    case 1: { crowd(t, 'beam', 0.8); const a = couple[0], b = couple[1]; const p = seatOf(1, 3, 4), q = seatOf(1, 3, 4.9); sitSeat(a, p, 'love', { headZ: 0.3, bodyZ: 0.15 }); sitSeat(b, q, 'love', { headZ: -0.3, bodyZ: -0.15 });
      KC = { cam: v3(p.x - 4.2, p.y + 1.6, p.z + 0.45), look: v3(p.x, p.y + 1.1, p.z + 0.45), fov: 26 };
      C = jumboCam(u); break; }
    case 2: { kcView = true; if (t < vs('found') + 1.25) { put(ref1, 2, 3, 0.4, 0); put(ref2, 2.7, 3.1, -0.4, 0); act(ref1, 'grin', { headZ: 0.3, bodyZ: 0.1, armRx: -0.6 }, 0.3); act(ref2, 'smug', { headZ: -0.3, armLz: -2.4 }, 0.3); C = { cam: v3(2.35, 1.6, 6.2), look: v3(2.35, 1.45, 3), fov: 32, raw: true }; }
      else { const p = seatOf(1, 1, -5); sitSeat(nachoMan, p, 'love', { armLx: -1.3, armRx: -1.3, elbowLx: -0.9, elbowRx: -0.9, headX: 0.25 }); nachoMan.updateMatrixWorld(true); const hp = handPos(nachoMan, 'R'); nachoA.visible = true; nachoA.position.set(hp.x - 0.25, hp.y + 0.05, p.z); nachoA.rotation.set(0, 0, 0.4);
        const h = headP(nachoMan); C = { cam: h.clone().add(v3(-3.4, 0.2, 0.6)), look: h.clone().add(v3(0, -0.45, 0)), fov: 36, raw: true }; } break; }
    case 3: { crowd(t, 'beam', 0.3); showSeats('worried', { armLx: -0.3, armRx: -0.3, headY: Math.sin(t * 3) * 0.3 }, 'beam', { headY: -0.4 });
      C = seatCam(3.6); break; }
    case 4: { crowd(t, 'beam', 0.3); showSeats('scared', mix({ headX: -0.5 }, talkBeats(t, VO.please)), 'beam', { headY: -0.4 }); C = cuCam(gary, { dir: 0.3, d: 3.8, h: -0.3, ly: -0.2 });
      lo.dofFocus = 1.6; break; }
    case 5: { crowd(t, 'beam', 1); showSeats('scared', { headX: -0.5 }, 'beam', { headX: -0.4 }); const sweep = -10 + u * 9; KC = { cam: v3(-2, 3.2, sweep), look: v3(-13, 2.2, sweep), fov: 30 };
      C = jumboCam(u, 0.3, 1); STICK('kc', '💋 KISS CAM 💋', vs('kisscam') + 0.2, { color: '#ff3a8a', size: 86, y: 360, dur: 1.6 }); break; }
    case 6: { crowd(t, 'laugh', 0.6); kcView = true; const k3 = t < vs('nachos') - 0.08 ? 0 : t < vs('mascot') - 0.08 ? 1 : 2;
      if (k3 === 0) { sitSeat(noor, NS, 'confused', { headY: 0.6 }); put(gary, GS.x + 0.3, GS.z, Math.PI / 2, GS.y - 1.1); act(gary, 'scared', { bodyX: 0.9, headX: 0.4, armLz: -0.5, armRz: 0.5 }, 0.3); STICK('duck', '🦆', vs('ducked') + 0.3, { size: 110, x: 330, y: 700 }); }
      if (k3 === 1) { sitSeat(noor, NS, 'sideeye', { headY: 0.6 }); sitSeat(gary, GS, 'scared', { armLx: -1.5, armRx: -1.5, elbowLx: -1.2, elbowRx: -1.2 }); gary.updateMatrixWorld(true); const h = headP(gary); nachoG.visible = true; nachoG.position.set(h.x + 0.45, h.y - 0.1, h.z); nachoG.rotation.set(0, 0, -Math.PI / 2); }
      if (k3 === 2) { sitSeat(noor, NS, 'bored', { headY: 0.6 }); sitSeat(gary, GS, 'blank', { armLz: -0.3, armRz: 0.3 }); garyMascot.visible = true; STICK('fool', '…smooth.', vs('mascot') + 0.9, { size: 64, color: '#ffffff', y: 1240 }); }
      C = seatCam(3.4, 34); break; }
    case 7: { where = 'hall'; kcView = true; const k2 = t < vs('followed') + 1.45 ? 0 : 1;
      if (k2 === 0) { line.forEach((m, i) => { put(m, CX - 8 + 1.0 + i * 1.0, -2.6, -Math.PI / 2, 0); act(m, i === 1 ? 'surprise' : 'bored', i === 1 ? { headY: 0.6 } : {}, 0.3); }); put(gary, CX - 8 + 5.0, -2.6, -Math.PI / 2 + 0.4, 0); act(gary, 'scared', { headY: 0.5, armLz: -0.3 }, 0.3);
        C = { cam: v3(CX - 1.2, 1.6, 1.0), look: v3(CX - 3.6, 1.3, -2.6), fov: 36, raw: true }; }
      else { put(cook, CX + 6, -3.4, 0, 0); act(cook, 'surprise', { armRx: -1.4 }, 0.3); put(gary, CX + 6.3, -1.7, 0.5, 0); act(gary, 'scared', { headY: -0.3, armRx: -1.0, elbowRx: -1.0 }, 0.3); C = { cam: v3(CX + 7.6, 1.7, 1.6), look: v3(CX + 6.2, 1.3, -2.0), fov: 34, raw: true }; }
      break; }
    case 8: { where = 'hall'; put(cook, CX + 6, -3.4, 0, 0); act(cook, 'confused', {}, 0.3); put(gary, CX + 6.3, -1.7, 0.4, 0); act(gary, 'angry', mix({ armLz: -0.9, armRz: 0.9, armLx: -0.6, armRx: -0.6 }, talkBeats(t, VO.how)), 0.6);
      kcView = true; C = cuCam(gary, { dir: 0.2, d: 3.4, ly: -0.3, fov: 40 }); break; }
    case 9: { crowd(t, 'beam', 0.4); const lean = clamp((t - vs('gaveup') - 1.6) / 0.9); showSeats(t > vs('gaveup') + 1.4 ? 'sleep' : 'sad', { bodyZ: -lean * 0.3, headZ: -lean * 0.35 }, 'surprise', { headY: -0.3 });
      C = u < 0.5 ? seatCam(3.4) : cuCam(gary, { dir: 0.35, d: 3.2, ly: -0.3 }); kcView = u < 0.5; break; }
    case 10: { crowd(t, 'laugh', 1); showSeats(t > vs('grandma') + 2.2 ? 'surprise' : 'sleep', { bodyZ: -0.3, headZ: -0.35 }, 'laugh', { headX: -0.5 });
      const p = seatOf(1, 2, -6); sitSeat(edna, p, 'love', { bodyZ: 0.2, headZ: 0.25 }); put(sparky, p.x - 0.1, p.z - 0.85, -Math.PI / 2 + 0.5, T.sitY(sparky, p.y + 0.06)); act(sparky, 'beam', mix(T.SIT, { armLz: -2.4, armRz: 0.3 }), 0.3);
      KC = { cam: v3(p.x - 4.4, p.y + 1.8, p.z - 0.4), look: v3(p.x, p.y + 1.3, p.z - 0.4), fov: 26 };
      if (t < vs('grandma') + 1.2) C = jumboCam(clamp((t - sc.start) / 1.3), 0.5, 1); else { kcView = true; C = { ...KC, raw: true }; STICK('gma', 'GRANDMA?!', vs('grandma') + 1.3, { color: '#ff3a8a', size: 100 }); }
      if (t > vs('grandma') + 2.3) { kcView = false; C = cuCam(gary, { dir: 0.35, d: 3.2, ly: -0.3 }); } break; }
    case 11: { crowd(t, 'laugh', 0.5); const k = clamp((t - vs('waiting') - 1.6) / 0.4); showSeats('surprise', {}, 'beam', mix({ bodyZ: k * 0.35, headZ: k * 0.3 }, talkBeats(t, VO.waiting))); if (t > vs('waiting') + 2.0) act(gary, 'love', T.SIT, 0.3);
      if (t > vs('waiting') + 1.9) { hearts.visible = true; hearts.userData.update(t, headP(gary), vs('waiting') + 1.9); }
      C = seatCam(3.0, 36); break; }
    case 12: { crowd(t, 'laugh', 0.9); showSeats('love', {}, 'beam', { bodyZ: 0.2, headZ: 0.25 }); KC = { cam: v3(GS.x + 4.2, GS.y + 1.6, GS.z + 0.45), look: v3(GS.x, GS.y + 1.2, GS.z + 0.45), fov: 28 };
      C = jumboCam(u, 1, 0); break; }
  }
  // the kiss-cam view: a second camera rendered into the jumbotron screens (default: follow whoever C looks at)
  if (!C) C = { cam: v3(0, 4, 10), look: v3(0, 4, 0), fov: 50, raw: true };
  const K = KC || { cam: C.cam, look: C.look, fov: (C.fov || 40) * 0.8 }; kissCam.position.copy(K.cam); kissCam.lookAt(K.look); kissCam.fov = K.fov; kissCam.updateProjectionMatrix();
  jumbo.visible = false; renderer.setRenderTarget(RT); renderer.render(scene, kissCam); renderer.setRenderTarget(null); jumbo.visible = where === 'arena';
  jumbo.rotation.y = -Math.PI / 2 + 0.25 + Math.sin(t * 0.2) * 0.05; kcDiv.style.display = kcView && !window.NOHUD ? 'block' : 'none';
  fans.forEach(f => { if (where !== 'arena') f.visible = false; });
  updateAll(arenaLife, t); flashes(t, [vs('grandma') + 1.2]);
  if (window.COVER) { hideAll(); kcDiv.style.display = 'block'; crowd(1, 'beam', 0.2); sitSeat(noor, NS, 'beam', { headY: -0.4 }); sitSeat(gary, GS, 'scared', { headX: -0.4 }); garyMascot.visible = false; C = seatCam(3.4); }
  if (window.CAMOVR) C = window.CAMOVR(t, C, v3);
  lens.set(lo); const r = T.finish(t, C, { mood: 'bright', inside: true, night: 0, HL, bloom: 0.3, lift: 0.95 }); cut.update(t); return r;
};
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;

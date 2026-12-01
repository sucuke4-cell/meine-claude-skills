// scam1 "This Scammer Called the Wrong Grandma…" — original comedy about tech-support scam calls. humor: strong.
// Locations: Kolkata street with the office sign (x 1500, exterior) · "Steve's Tech Support Pvt. Ltd." office (x 0, interior)
//            · Grandma Mabel's cottage living room (x 2600) · Raju's mum's kitchen (x 5200)
// Skill pass (MANDATORY): background → makeWorld city + horizonRing (big-worlds, mood-skies); life → birds, bunting, smoke (chai steam,
//   chimneys), motes, butterflies (living-worlds); surfaces → TEX / grassTufts (fine-details); interiors → buildRoom classroom/living/kitchen
//   + monitors, ceiling fans, cricket TV, perch (interiors); people → body-motion + acting lookAt/flinch; parrot → creature-craft bird();
//   props → hand-props grip (phone, cups, gift card); comedy → storytime-comedy (reaction close-ups + silence), impact-fx (animeImpact once on
//   "Twenty thousand?!", freeze frame "Steve #14", flashes), motion-presets stickers; HUD → call timer + target meter (hud_kit);
//   music → REAL tracks (music_track: Bollywood / comedy / phonk for the boss); ending → comeback-engine end card with the safety tip.
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { v3, mat, makeSky, cloudField, treeRound, building, contactShadow, canvasTex } from '../../shared/world_kit.js';
import { horizonRing } from '../../shared/sky_kit.js';
import { makeWorld } from '../../shared/city_kit.js';
import { TEX as DT, texMat, grassTufts } from '../../shared/detail_kit.js';
import { rbox, signboard, table, chair, TEX } from '../../shared/prop_kit.js';
import { smoke, birds, bunting, motes, car, butterflies, updateAll } from '../../shared/life_kit.js';
import { magicBurst } from '../../shared/fx_kit.js';
import { bird } from '../../shared/creature_kit.js';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { buildRoom } from '../../shared/room_kit.js';
import { rimShade } from '../../shared/light_kit.js';
import { grip } from '../../shared/hand_kit.js';
import { lookAt, flinch } from '../../shared/acting_kit.js';
import { walk, E, clamp, lerp } from '../../shared/motion_kit.js';
import { cuts } from '../../shared/cut_kit.js';
import { frameOn } from '../../shared/frame_kit.js';
import { bodyLife, talkBeats, reactTo } from '../../shared/body_kit.js';
import { addLens, godRays } from '../../shared/lens_kit.js';
import { endCard } from '../../shared/comeback_kit.js';
import { meter } from '../../shared/hud_kit.js';
import { animeImpact, flashes, freezeFrame, useCanvas } from '../../shared/impact_fx.js';
import { setupStage, storyTools, roleHL } from '../../shared/story_kit.js';
const VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur;
const stage = await setupStage(TL, { far: 4000 }); const { scene, camera } = stage; useCanvas(stage.renderer.domElement);
const sky = makeSky(0x6aa6ee, 0xffe2c4, 3000); scene.add(sky); stage.sky = sky; scene.add(cloudField(14, 1100, 150, 11)); scene.fog = new THREE.Fog(0xe0dccc, 160, 1300);
const txt = (w, h, draw) => { const t = canvasTex(w, h, draw); t.colorSpace = THREE.SRGBColorSpace; return t; };

// ================= KOLKATA STREET (x 1500) =================
const SX = 1500; const S = (x, y, z) => v3(SX + x, y, z);
const city = makeWorld({ center: S(0, 0, 0), radius: 190, style: 'city', seed: 52, clear: [{ x: SX, z: -4, r: 34 }] }); scene.add(city.group);
scene.add(horizonRing({ center: S(0, 0, 0), radius: 330, kind: 'hills', color: 0x8a8a70, fogColor: 0xe0dccc, seed: 6 }));
const office = building({ w: 12, h: 9, d: 8, wallColor: 0xe8c890, roofColor: 0x8a5a3a, wall: 'plaster', windowRows: 3, windowCols: 4, lit: 0.5, doorSide: 1, seed: 81 }); office.position.copy(S(0, 0, -14)); scene.add(office);
for (const [x, c] of [[-13, 0xa8d0c8], [13, 0xf0b0a0], [-25, 0xd8d0f0], [25, 0xf4e0a0]]) { const b = building({ w: 11, h: 7 + (x > 0 ? 2 : 0), d: 8, wallColor: c, roofColor: 0x6a4a3a, wall: x % 2 ? 'brick' : 'plaster', windowRows: 3, windowCols: 3, lit: 0.4, seed: 90 + x }); b.position.copy(S(x, 0, -14)); scene.add(b); }
const bigSign = (text, color, w = 9, h = 1.5) => { const g = new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.18), [mat(0x3a2412), mat(0x3a2412), mat(0x3a2412), mat(0x3a2412), new THREE.MeshStandardMaterial({ map: txt(1536, Math.round(1536 * h / w), (c, W, H) => { c.fillStyle = '#5a3418'; c.fillRect(0, 0, W, H); c.strokeStyle = color; c.lineWidth = 14; c.strokeRect(10, 10, W - 20, H - 20);
  let fs = H * 0.62; c.font = `bold ${fs}px Arial`; while (c.measureText(text).width > W - 80) { fs -= 4; c.font = `bold ${fs}px Arial`; } c.fillStyle = color; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(text, W / 2, H / 2 + 4); }), emissive: 0x222222, roughness: 0.6 }), mat(0x3a2412)]); return g; };
const signTop = bigSign("STEVE'S TECH SUPPORT PVT. LTD.", '#ffd24a'); signTop.position.copy(S(0, 7.0, -9.85)); scene.add(signTop);
const signHelp = bigSign("RAJU'S REAL HELP FOR GRANDMAS", '#7dffa8'); signHelp.position.copy(S(0, 7.0, -9.8)); scene.add(signHelp);
const sweets = signboard('MISHTI SWEETS', '#ff8ab0', 4.2); sweets.position.copy(S(-3.2, 3.0, -9.9)); scene.add(sweets);
const road = new THREE.Mesh(new THREE.PlaneGeometry(140, 12), texMat(DT.asphalt(3), 16, 1.4)); road.rotation.x = -Math.PI / 2; road.position.copy(S(0, 0.02, 0)); scene.add(road);
const walkway = new THREE.Mesh(new THREE.PlaneGeometry(140, 4), texMat(DT.sidewalk(0xc8c0b0, 4), 30, 1)); walkway.rotation.x = -Math.PI / 2; walkway.position.copy(S(0, 0.03, -8)); scene.add(walkway);
scene.add(grassTufts(160, { x0: SX - 30, x1: SX + 30, z0: -10.2, z1: -9.9 }, { flowers: 0.4, seed: 5 }));
for (const [x, z] of [[-30, -6], [30, -6]]) { const t = treeRound(3, 1.2); t.position.copy(S(x, 0, z)); scene.add(t); }
const taxis = [[-8, 2, 1], [6, -1.5, -1], [18, 2, 1]].map(([x, z, d], i) => { const c = car(0xf0c020, i); c.position.copy(S(x, 0, z)); c.rotation.y = d > 0 ? 0 : Math.PI; c.userData.dir = d; c.userData.x0 = x; scene.add(c); return c; });
const streetLife = [birds(10, S(0, 22, -24), 20, 3), bunting(S(-12, 5.2, -9.6), S(12, 5.2, -9.6), { count: 28, sag: 0.8, colors: [0xff5a3a, 0xffd24a, 0x3ad08a, 0xff8ab0] }), smoke(S(-3, 0.9, -8.6), { height: 3 }), smoke(office.localToWorld(v3(-3, 9.6, -1)), { height: 4 })];
streetLife.forEach(o => scene.add(o));
const sun = godRays({ pos: S(-6, 22, -14), dir: v3(0.3, -1, 0.4), length: 24, radius: 2.2, count: 5, opacity: 0.1 }); scene.add(sun);

// ================= OFFICE (x 0) — rows of "Steves", target board, fans, cricket TV =================
const OX = 0; const room = buildRoom('classroom', { w: 14, d: 10, h: 4.6 }); room.group.position.set(OX, 0, 0); scene.add(room.group); room.group.traverse(o => { if (o.isMesh) o.castShadow = false; });
const board = new THREE.Mesh(new THREE.PlaneGeometry(4.4, 1.7), new THREE.MeshStandardMaterial({ map: txt(880, 340, (c, W, H) => { c.fillStyle = '#f4f4ee'; c.fillRect(0, 0, W, H); c.fillStyle = '#d82a2a'; c.font = 'bold 84px Arial'; c.fillText('TARGET: 1 GIFT CARD', 34, 110);
  c.fillStyle = '#2a4ad8'; c.font = 'bold 50px Arial'; c.fillText('STEVE OF THE MONTH:', 34, 210); c.fillStyle = '#888'; c.fillText('(nobody)', 560, 210); c.fillStyle = '#2a8a3a'; c.font = 'bold 44px Arial'; c.fillText('"DO THE NEEDFUL" — MGMT', 34, 300); }), roughness: 0.6 }));
board.position.set(OX, 2.25, -4.82); scene.add(board);
const tv = new THREE.Group(); { const f = rbox(1.9, 1.15, 0.12, 0.04, mat(0x1a1a1a)); tv.add(f); const scr = new THREE.Mesh(new THREE.PlaneGeometry(1.75, 1.0), new THREE.MeshBasicMaterial({ map: txt(350, 200, (c, W, H) => { c.fillStyle = '#3a9a3a'; c.fillRect(0, 0, W, H); c.fillStyle = '#c8b070'; c.fillRect(150, 40, 50, 120);
  c.fillStyle = '#fff'; for (const [x, y] of [[170, 50], [175, 140], [60, 90], [290, 70], [250, 150]]) { c.fillRect(x, y, 8, 18); } c.fillStyle = 'rgba(0,0,0,.6)'; c.fillRect(0, 170, W, 30); c.fillStyle = '#fff'; c.font = 'bold 22px Arial'; c.fillText('IND 245/3  ·  38.2 ov', 10, 192); }) })); scr.position.z = 0.07; tv.add(scr); tv.userData.scr = scr; }
tv.position.set(OX - 6.9, 2.7, 1.0); tv.rotation.y = Math.PI / 2; scene.add(tv);
const fans = [-2.8, 2.8].map(x => { const g = new THREE.Group(); const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, 0.15, 12), mat(0xd8d8d0)); g.add(hub); const rod = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.5, 6), mat(0xd8d8d0)); rod.position.y = 0.3; g.add(rod);
  for (let i = 0; i < 3; i++) { const b = rbox(1.1, 0.02, 0.2, 0.01, mat(0x8a5a32)); b.position.x = 0.6; const p = new THREE.Group(); p.rotation.y = i * Math.PI * 2 / 3; p.add(b); g.add(p); } g.position.set(OX + x, 4.0, 0.8); scene.add(g); return g; });
// desks: classroom tables at x c*2.8, z -0.5 / 2.1 (chairs at z +0.8, facing the board). A monitor + keyboard on each, facing the sitter.
const DESKS = []; for (let r = 0; r < 2; r++) for (let c = -1; c <= 1; c++) DESKS.push({ x: OX + c * 2.8, z: -0.5 + r * 2.6 });
const screenTex = {}; const SCREENS = {
  desk: (c, W, H) => { c.fillStyle = '#1e5ab0'; c.fillRect(0, 0, W, H); c.fillStyle = '#fff'; c.font = 'bold 30px Arial'; c.fillText('STEVE CRM v2.0', 20, 46); c.font = '24px Arial'; ['Call list: 9,999', 'Next: MABEL, UK', 'Script: "Hello madam…"'].forEach((s, i) => c.fillText(s, 20, 110 + i * 40)); },
  errors: (c, W, H) => { c.fillStyle = '#f4f4f4'; c.fillRect(0, 0, W, H); c.fillStyle = '#333'; c.font = 'bold 26px Arial'; c.fillText('Event Viewer', 16, 36); for (let i = 0; i < 6; i++) { c.fillStyle = '#d82a2a'; c.beginPath(); c.arc(30, 76 + i * 34, 11, 0, 7); c.fill(); c.fillStyle = '#333'; c.font = '20px Arial'; c.fillText('Error   (totally normal)', 50, 83 + i * 34); } },
  photo: (c, W, H) => { c.fillStyle = '#fff4d8'; c.fillRect(0, 0, W, H); c.fillStyle = '#ff5a8a'; c.font = 'bold 44px Arial'; c.fillText('Happy 81st,', 60, 120); c.fillText('Mabel!', 120, 180); c.fillStyle = '#ffd24a'; for (let i = 0; i < 12; i++) c.fillRect(20 + i * 38, 220 + (i % 2) * 14, 14, 14); },
  refund: (c, W, H) => { c.fillStyle = '#fff'; c.fillRect(0, 0, W, H); c.fillStyle = '#333'; c.font = 'bold 28px Arial'; c.fillText('REFUND AMOUNT:', 30, 70); c.fillStyle = '#d82a2a'; c.font = 'bold 70px Arial'; c.fillText('$20,000', 40, 170); c.font = 'bold 22px Arial'; c.fillText('oops', 380, 230); },
  paid: (c, W, H) => { c.fillStyle = '#1a8a4a'; c.fillRect(0, 0, W, H); c.fillStyle = '#fff'; c.font = 'bold 40px Arial'; c.fillText('PAYMENT SENT ✓', 40, 90); c.font = 'bold 28px Arial'; c.fillText('$50 GIFT CARD', 40, 150); c.fillText('FROM: RAJU → TO: MABEL', 40, 200); },
};
const scrMat = new THREE.MeshBasicMaterial({ color: 0xffffff }); const setScreen = m => { screenTex[m] ||= txt(480, 270, SCREENS[m]); if (scrMat.map !== screenTex[m]) { scrMat.map = screenTex[m]; scrMat.needsUpdate = true; } };
const otherScr = new THREE.MeshBasicMaterial({ map: txt(480, 270, SCREENS.desk) });
const monitors = DESKS.map((d, i) => { const g = new THREE.Group(); const back = rbox(0.95, 0.62, 0.08, 0.03, mat(0x2a2a2e)); g.add(back); const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.86, 0.5), i === 1 ? scrMat : otherScr); scr.position.z = 0.045; g.add(scr);
  const st = rbox(0.12, 0.3, 0.1, 0.02, mat(0x2a2a2e)); st.position.y = -0.42; g.add(st); const kb = rbox(0.7, 0.04, 0.22, 0.01, mat(0x3a3a3e)); kb.position.set(0, -0.55, 0.42); g.add(kb);
  g.position.set(d.x + 0.72, 1.36, d.z - 0.12); g.rotation.y = -0.45; scene.add(g); return g; });
const RD = DESKS[1]; const RAJU_SEAT = v3(RD.x, 0, RD.z + 0.8);   // Raju: front row, middle desk, faces the board (-z) → the camera looks at him from the board side
const officeLife = [motes(50, { x0: OX - 6, x1: OX + 6, y0: 0.5, y1: 4, z0: -4, z1: 4 }, 0xffe8c0, 0.04, 21), birds(4, v3(OX - 30, 14, -40), 8, 9)];
officeLife.forEach(o => scene.add(o));
// ================= MABEL'S COTTAGE (x 2600) =================
const KX = 2600; const home = buildRoom('living', { w: 10, d: 8, h: 4.4 }); home.group.position.set(KX, 0, 0); scene.add(home.group); home.group.traverse(o => { if (o.isMesh) o.castShadow = false; });
const MSEAT = v3(KX + 1.4, 0, 1.2);
const armchair = new THREE.Group(); { const fab = mat(0xb04a5a, { roughness: 0.9 }); const seat = rbox(1.5, 0.5, 1.3, 0.15, fab); seat.position.y = 0.45; armchair.add(seat); const bk = rbox(1.5, 1.4, 0.35, 0.15, fab); bk.position.set(0, 1.05, -0.5); armchair.add(bk);
  for (const s of [-1, 1]) { const a = rbox(0.3, 0.75, 1.3, 0.12, fab); a.position.set(s * 0.72, 0.7, 0); armchair.add(a); } } armchair.position.copy(MSEAT).add(v3(0, 0, -0.1)); scene.add(armchair);
const side = table({ w: 0.9, d: 0.7, h: 0.75 }); side.position.copy(MSEAT).add(v3(1.3, 0, 0.1)); scene.add(side);
const toaster = new THREE.Group(); { const b = rbox(0.5, 0.36, 0.3, 0.08, mat(0xd8dce4, { metalness: 0.8, roughness: 0.2 })); b.position.y = 0.18; toaster.add(b); for (const s of [-1, 1]) { const sl = rbox(0.34, 0.02, 0.06, 0.01, mat(0x2a2a2a)); sl.position.set(0, 0.37, s * 0.07); toaster.add(sl); } }
toaster.position.copy(MSEAT).add(v3(1.15, 0.78, 0.15)); scene.add(toaster);
const landline = new THREE.Group(); { const b = rbox(0.34, 0.12, 0.28, 0.05, mat(0xc8302a)); b.position.y = 0.06; landline.add(b); } landline.position.copy(MSEAT).add(v3(1.5, 0.78, -0.05)); scene.add(landline);
const handset = rbox(0.09, 0.32, 0.08, 0.03, mat(0xc8302a)); scene.add(handset);
const teapot = new THREE.Group(); { const b = new THREE.Mesh(new THREE.SphereGeometry(0.16, 16, 12), mat(0xf4f0e8)); b.scale.y = 0.8; teapot.add(b); const sp = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.035, 0.18, 8), mat(0xf4f0e8)); sp.rotation.z = -0.9; sp.position.set(0.17, 0.04, 0); teapot.add(sp); }
scene.add(teapot);
const cupM = mat(0xf4f0e8), cupR = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.05, 0.1, 12), cupM), cupC = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.04, 0.09, 10), mat(0xd8a070)); scene.add(cupR, cupC);
const giftCard = rbox(0.22, 0.14, 0.01, 0.01, mat(0x3a7ad0)); scene.add(giftCard);
const perch = new THREE.Group(); { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.05, 1.7, 8), mat(0x6a4a2a)); p.position.y = 0.85; perch.add(p); const bar = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.5, 8), mat(0x6a4a2a)); bar.rotation.z = Math.PI / 2; bar.position.y = 1.7; perch.add(bar);
  const base = rbox(0.5, 0.06, 0.5, 0.02, mat(0x6a4a2a)); base.position.y = 0.03; perch.add(base); } perch.position.copy(MSEAT).add(v3(-1.3, 0, 0.1)); scene.add(perch);
const captain = bird({ kind: 'songbird', color: 0x2ab04a, belly: 0xf0d040, size: 0.55, seed: 4 }); scene.add(captain);
const photo = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.6), new THREE.MeshStandardMaterial({ map: txt(100, 120, (c) => { c.fillStyle = '#c8a060'; c.fillRect(0, 0, 100, 120); c.fillStyle = '#9ad0f0'; c.fillRect(8, 8, 84, 104); c.fillStyle = '#f2c8a0'; c.beginPath(); c.arc(50, 52, 20, 0, 7); c.fill(); c.fillStyle = '#3a6ad0'; c.fillRect(28, 74, 44, 38); }) }));
photo.position.set(KX + 0.2, 2.5, -3.94); scene.add(photo);
const homeLife = [motes(36, { x0: KX - 4, x1: KX + 4, y0: 0.5, y1: 3.5, z0: -3, z1: 3 }, 0xfff0d0, 0.04, 31), smoke(teapot.position, { height: 0.6 })];
homeLife.forEach(o => scene.add(o));
const homeRays = godRays({ pos: v3(KX - 4.9, 3.4, -0.5), dir: v3(1, -0.5, 0.3), length: 6, radius: 0.8, count: 3, opacity: 0.12 }); scene.add(homeRays);
// ================= MUM'S KITCHEN (x 5200) =================
const UX = 5200; const kitchen = buildRoom('kitchen', { w: 9, d: 7, h: 4.2 }); kitchen.group.position.set(UX, 0, 0); scene.add(kitchen.group); kitchen.group.traverse(o => { if (o.isMesh) o.castShadow = false; });
const pot = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.26, 0.3, 16), mat(0xb0b4bc, { metalness: 0.7, roughness: 0.3 })); scene.add(pot);
const kitchenLife = [smoke(v3(UX, 1.3, 0), { height: 1.4 }), motes(24, { x0: UX - 3, x1: UX + 3, y0: 0.5, y1: 3, z0: -2, z1: 2 }, 0xfff0d0, 0.04, 41), butterflies(2, v3(UX + 3, 2.6, -2.8), 0.6, 0xffd040, 7)];
kitchenLife.forEach(o => scene.add(o));

// ================= CAST =================
const mk = (name, o) => { const a = makeBlockAvatar({ shoes: 0x2a2a2a, elbows: true, ...o }); a.name = name; a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x * 0.5)); scene.add(a); rimShade(a); return a; };
const raju = mk('Raju', { seed: 4, scale: 0.4, skin: 0xb07a52, shirt: 'tee', color: 0x6a9ad8, sleeve: 0x6a9ad8, pants: 0x3a3a4a, hair: { style: 'slick', color: 0x141010 }, headphones: 0x2a2a2a, face: {} });
{ const mic = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.42, 6), mat(0x2a2a2a)); mic.rotation.set(1.25, 0, 0); mic.position.set(0.66, -0.42, 0.28); raju.userData.P.head.add(mic); }
const bhalla = mk('Mr. Bhalla', { seed: 5, scale: 0.47, skin: 0xa86a42, shirt: 'suit', color: 0x6a2a3a, sleeve: 0x6a2a3a, tie: 0xd8b040, pants: 0x2a2a2a, hair: { style: 'slick', color: 0x7a7a7a }, chain: true, face: { mustache: 0x2a2a2a } });
const mum = mk('Mum', { seed: 6, scale: 0.37, skin: 0xb8805a, shirt: 'tunic', color: 0xd83a7a, sleeve: 0xd83a7a, pants: 0xd83a7a, hair: { style: 'bun', color: 0x1a1010 }, face: {} });
const chaiwala = mk('Chai seller', { seed: 7, scale: 0.37, skin: 0x9a6040, shirt: 'tunic', color: 0xf0e8d8, sleeve: 0xf0e8d8, pants: 0xf0e8d8, hair: { style: 'curly', color: 0x1a1010 }, face: { mustache: 0x1a1010 } });
const mabel = mk('Mabel', { seed: 8, scale: 0.36, skin: 0xf4dcd0, shirt: 'coat', color: 0x8ab0d8, sleeve: 0x8ab0d8, pants: 0x6a5a7a, hair: { style: 'bun', color: 0xf0f0f4 }, glasses: 'round', face: {} });
const steves = [0, 2, 3, 4, 5].map((di, i) => mk('Steve ' + i, { seed: 20 + i, scale: 0.4, skin: [0xa86a42, 0xc8946a, 0x8a5a3a, 0xb8805a, 0x9a6a4a][i], shirt: 'tee', color: [0xd8b040, 0x3ab070, 0xd83a3a, 0x8a5ae0, 0xf0f0f0][i], sleeve: [0xd8b040, 0x3ab070, 0xd83a3a, 0x8a5ae0, 0xf0f0f0][i],
  pants: 0x3a3a4a, hair: { style: ['slick', 'curly', 'swoop', 'bob', 'slick'][i], color: 0x141010 }, headphones: 0x2a2a2a, face: i === 2 ? { mustache: 0x141010 } : {} }));
const STEVE_DESK = [0, 2, 3, 4, 5];
const lens = addLens(stage);
const end = endCard({ t0: vs('question') + 0.6, teaser: 'Real companies never ask for gift cards', cta: 'FOLLOW', share: 'Send this to your grandma 💛' });
const T = storyTools(stage, TL, { R: [raju], B: [bhalla], U: [mum], C: [chaiwala], M: [mabel] }); const { put, act, headP, topP } = T;
const HL = roleHL({ gold: /steve|raju|mabel/i, key: /gift|cards?|microsoft|refund/i, red: /virus|errors?|hang|twenty|thousand/i, green: /recipe|cheers|good|grandmas|help/i });
const cut = cuts(stage.renderer.domElement, [['whip', vs('finally') - 0.08], ['swipe', vs('office') - 0.1, { color: '#ffd24a' }], ['whip', vs('office') + 1.6], ['whip', vs('virus') - 0.08], ['zoomBlur', vs('toaster') - 0.06],
  ['whip', vs('sir') - 0.08], ['zoomBlur', vs('hack') - 0.05], ['whip', vs('viewer') - 0.08], ['whip', vs('recipe') - 0.08], ['zoomBlur', vs('isrecipe') - 0.06], ['whip', vs('cards') - 0.08], ['whip', vs('back') - 0.08], ['swipe', vs('read') - 0.1, { color: '#7dffa8' }],
  ['whip', vs('code') - 0.08], ['zoomBlur', vs('cracker') - 0.06], ['whip', vs('whycracker') - 0.08], ['whip', vs('photo') - 0.08], ['zoomBlur', vs('bday') - 0.06], ['whip', vs('refund') - 0.08], ['flash', vs('twenty') - 0.05, { half: 0.1 }], ['whip', vs('refundyou') - 0.08],
  ['swipe', vs('hour2') - 0.1, { color: '#ffd24a' }], ['whip', vs('cheers') - 0.08], ['whip', vs('cheers2') - 0.08], ['swipe', vs('hour3') - 0.1, { color: '#ff8ab0' }], ['whip', vs('beta') - 0.08], ['whip', vs('nomummy') - 0.08], ['whip', vs('marry') - 0.08],
  ['dip', vs('hour4') - 0.15, { half: 0.15 }], ['whip', vs('manager') - 0.08], ['zoomBlur', vs('satdown') - 0.06], ['flash', vs('end') - 0.08, { half: 0.12 }], ['whip', vs('goodboy') - 0.08], ['zoomBlur', vs('raju') - 0.06], ['swipe', vs('quit') - 0.1, { color: '#7dffa8' }], ['dip', vs('tip') - 0.15, { half: 0.15 }]]);
// ================= helpers =================
const face = (av, up = 0.55, down = 0.9) => [headP(av).add(v3(0, up * av.scale.x / 0.4, 0)), headP(av).add(v3(0, -down * av.scale.x / 0.4, 0))];
const pts = (...avs) => avs.flatMap(a => [a.position.clone(), topP(a)]);
const mix = (...ps) => ps.reduce((a, p) => { for (const k in p) a[k] = (a[k] || 0) + (p[k] || 0); return a; }, {});
const SEATY = 0.5;
const SCRCAM = (u = 0) => ({ cam: v3(RD.x + 0.85 - u * 0.1, 1.7 - u * 0.08, RD.z + 1.45 - u * 0.3), look: v3(RD.x + 0.72, 1.36, RD.z - 0.12), fov: 38, raw: true });   // over Raju's right shoulder onto his screen
const TYPE = t => ({ armLx: -1.0, armRx: -1.0 + Math.sin(t * 19) * 0.06, elbowLx: -0.55 + Math.sin(t * 23) * 0.08, elbowRx: -0.55, armLz: 0.15, armRz: -0.15 });
const PHONE_R = { armRx: -0.55, armRz: -0.45, elbowRx: -2.45, elbowRz: 0.35 };   // hand at the right ear
const STICK = (id, text, t0, o = {}) => T.S(id, text, null, t0, { x: o.x ?? 540, y: o.y ?? 450, dur: o.dur ?? 1.3, size: o.size ?? 82, color: o.color ?? '#ffd24a', rot: o.rot ?? -5, anim: 'auto' });
// call clock (fake hours): real seconds at the start, then jumps for the montage beats
const CLK = () => [[0, 0], [vs('read'), vs('read')], [ve('read'), 47 * 60 + 12], [vs('hour2'), 59 * 60], [ve('hour2') + 0.5, 2 * 3600 + 3], [vs('hour3'), 2 * 3600 + 900], [ve('hour3') + 0.5, 3 * 3600 + 5],
  [vs('hour4'), 3 * 3600 + 1800], [ve('hour4') + 0.5, 4 * 3600 + 2], [vs('end'), 4 * 3600 + 400], [ve('end'), 4 * 3600 + 727]];
const clockAt = t => { const k = CLK(); for (let i = 1; i < k.length; i++) if (t < k[i][0]) { const [a, x] = k[i - 1], [b, y] = k[i]; return x + (y - x) * clamp((t - a) / Math.max(0.01, b - a)); } return k[k.length - 1][1] + (t - k[k.length - 1][0]); };
const fmt = s => { s = Math.floor(s); const h = Math.floor(s / 3600), m = Math.floor(s / 60) % 60, x = s % 60; return `${h}:${String(m).padStart(2, '0')}:${String(x).padStart(2, '0')}`; };
const target = t => t < vs('twenty') + 0.1 ? '$0 / $500' : t < vs('end') + 2.5 ? '-$19,800' : '-$19,850';
// people at their desks
const rajuAtDesk = (t, fc = 'beam', extra = {}, phone = false) => { put(raju, RAJU_SEAT.x, RAJU_SEAT.z, Math.PI, T.sitY(raju, SEATY)); act(raju, fc, mix(T.SIT, TYPE(t), talkBeats(t, T.talking('R') ? Object.values(VO).find(v => v.spk === 'R' && t >= v.start && t < v.start + v.dur) : null), extra), 0.5); };
const stevesWork = t => steves.forEach((s, i) => { const d = DESKS[STEVE_DESK[i]]; put(s, d.x, d.z + 0.8, Math.PI, T.sitY(s, SEATY)); act(s, i % 2 ? 'beam' : 'smug', mix(T.SIT, TYPE(t + i), talkBeats(t + i * 3, { start: Math.floor(t / 3) * 3 + i * 0.4, dur: 1.8, text: 'hello sir your computer has virus' })), 0.5); });
const mabelSits = (t, fc = 'beam', extra = {}, onPhone = true) => { put(mabel, MSEAT.x, MSEAT.z, 0, T.sitY(mabel, 0.7)); act(mabel, fc, mix(T.SIT, onPhone ? PHONE_R : {}, extra), 0.35); if (onPhone) { grip(mabel, handset, { hand: 'R', kind: 'palm', size: 0.32 }); } };
const parrotAt = (t, mode = 'perch') => { captain.visible = true; captain.userData.update(t, perch.position.clone().add(v3(0, 1.74, 0)), 0.5, 0, mode); };
const camFront = (av, o = {}) => frameOn(face(av, o.up ?? 0.7, o.down ?? 1.4), { dir: (o.dir ?? 0) + av.rotation.y + (av === raju ? 0.6 : 0), elev: o.elev ?? 0.06, fov: o.fov ?? 38, pad: o.pad ?? 1.4 });
const rajuCam = (o = {}) => { const h = headP(raju); const d = 2.0 + ((o.fov ?? 38) - 30) * 0.07 + ((o.down ?? 1.4) - 1.4) * 0.6, sd = (o.dir ?? 0) * 0.9 - 0.75;
  return { cam: v3(h.x + sd, h.y + 0.62, h.z - d), look: h.clone().add(v3(0, -0.32 - ((o.down ?? 1.4) - 1.4) * 0.3, 0)), fov: 44, raw: true }; };   // Raju faces -z: camera in front of him, over the desk
const hideAll = () => { [raju, bhalla, mum, chaiwala, mabel, ...steves, handset, cupR, cupC, giftCard, captain].forEach(a => { a.visible = false; a.rotation.set(0, 0, 0); }); signHelp.visible = false; signTop.visible = true; setScreen('desk'); };

window.renderAt = function (t) {
  T.begin(t); hideAll(); updateAll(streetLife, t); updateAll(officeLife, t); updateAll(homeLife, t); updateAll(kitchenLife, t); sun.userData.update(t); homeRays.userData.update(t); end.update(t);
  room.update && room.update(t); home.update && home.update(t); kitchen.update && kitchen.update(t); fans.forEach((f, i) => f.rotation.y = t * 7 + i);
  taxis.forEach(c => { c.position.x = SX + c.userData.x0 + ((t * 6 * c.userData.dir + 60) % 120 + 120) % 120 - 60; c.update && c.update(t); });
  teapot.position.copy(MSEAT).add(v3(1.0, 0.9, -0.15)); cupR.position.set(RD.x - 0.35, 0.86, RD.z + 0.05); cupR.visible = t > vs('hour2'); pot.position.set(UX - 0.6, 1.12, 0.5);
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1];
  let C, mood = 'bright', lo = { t, grain: 0.03, ca: 0.25 }, kin = null, shake = null, inside = true;
  switch (sc.id) {
    case 1: { // HOOK: frame 0 = Raju with headset, mid-sentence, rows of Steves behind → Mabel lights up on her landline: "Steve! Finally!"
      if (t < vs('finally') - 0.08) { rajuAtDesk(t, 'smug'); stevesWork(t); C = rajuCam({ dir: 0.25, fov: 40, pad: 1.6, down: 2.0 }); lo.focusOn = headP(raju); STICK('steve', 'STEVE 🙂', vs('hello') + 1.2, { y: 470, color: '#7dffa8' }); }
      else { mabelSits(t, 'laugh', reactTo(t, vs('finally'), 'laugh')); parrotAt(t); C = camFront(mabel, { dir: 0.2, fov: 40, pad: 1.55, down: 1.8 }); lo.focusOn = headP(mabel); STICK('fin', 'FINALLY!', vs('finally') + 0.5, { color: '#ff8ab0' }); }
      break; }
    case 2: { // the street + sign, then the office: every desk = a "Steve"; freeze frame on Raju "STEVE #14"
      const a = vs('office');
      if (t < a + 1.6) { inside = false; const u = clamp((t - a + 0.3) / 2); C = { cam: S(lerp(-4, -1.5, u), 2.6 + u * 0.8, 21), look: S(0, 5.0, -10), fov: 46, raw: true }; }
      else { rajuAtDesk(t, 'smug'); stevesWork(t); const u = clamp((t - a - 1.6) / 2.2); C = { cam: v3(OX + lerp(5.4, 4.6, u), 3.1, -4.2), look: v3(OX - 0.6, 1.0, 1.4), fov: 54, raw: true };
        ['STEVE', 'STEVE', 'STEVE', 'STEVE', 'STEVE'].forEach((s, i) => { const d = DESKS[STEVE_DESK[i]]; T.S('st' + i, s, v3(d.x, 2.6, d.z + 0.8), a + 1.8 + i * 0.18, { dur: 1.6, size: 44, color: '#ffffff' }); });
        freezeFrame(t, a + 3.6, 1.0, { label: 'STEVE #14 (real name: Raju)' }); }
      break; }
    case 3: { // "Your computer is having very big virus." → Mabel holds up… her toaster
      if (t < vs('toaster') - 0.08) { rajuAtDesk(t, 'determined'); stevesWork(t); C = rajuCam({ dir: -0.2, fov: 38, pad: 1.5, down: 1.8 }); lo.focusOn = headP(raju); STICK('vir', '🦠 VERY BIG VIRUS', vs('virus') + 1.2, { color: '#ff4a3a' }); }
      else { mabelSits(t, 'beam', { armLx: -1.3, armLz: 0.2, elbowLx: -0.9 }); parrotAt(t); toaster.position.copy(mabel.position).add(v3(-0.7, 1.0, 0.45)); C = frameOn([...face(mabel, 0.6, 1.6), toaster.position], { dir: 0.15, elev: 0.06, fov: 40, pad: 1.4 }); lo.focusOn = headP(mabel);
        STICK('toast', '🍞 TOASTER', vs('toaster') + 1.6, { color: '#ffd24a' }); }
      if (t >= vs('toaster') + 2.6) { rajuAtDesk(t, 'blank', { armLx: -0.2, armRx: -0.2 }); C = rajuCam({ dir: 0.05, fov: 32, pad: 1.4 }); lo.focusOn = headP(raju); }   // silence on his face
      break; }
    case 4: { // whisper to the boss in his glass corner: "Sir. She has a toaster." → "Then hack the toaster!"
      rajuAtDesk(t, 'worried', { headY: 0.9 }); stevesWork(t); put(bhalla, RD.x + 1.4, RD.z + 2.0, Math.PI + 0.7, 0); act(bhalla, 'angry', mix(bodyLife(t, 5), talkBeats(t, VO.hack), lookAt(bhalla, headP(raju), { maxX: 0.2 }), { armRx: -1.4, elbowRx: -0.6 }), 0.6);
      if (t < vs('hack') - 0.06) C = { cam: v3(RD.x - 0.2, 2.0, RD.z - 2.6), look: v3(RD.x + 0.6, 1.5, RD.z + 1.3), fov: 46, raw: true };
      else { C = camFront(bhalla, { dir: 0, fov: 36, pad: 1.4 }); lo.focusOn = headP(bhalla); shake = v3(Math.sin(t * 60), 0, 0).multiplyScalar(t < vs('hack') + 0.4 ? 0.02 : 0); STICK('hack', 'HACK THE TOASTER!', vs('hack') + 0.3, { color: '#ff4a3a', size: 76 }); }
      break; }
    case 5: { // event viewer: red errors on Raju's screen (over the shoulder) → Mabel reads her recipe card → "Madam. That is a recipe."
      if (t < vs('recipe') - 0.08) { rajuAtDesk(t, 'smug'); stevesWork(t); setScreen('errors'); C = SCRCAM(); STICK('err', '⚠ ERRORS', vs('viewer') + 2.0, { color: '#ff4a3a' }); }
      else if (t < vs('isrecipe') - 0.08) { mabelSits(t, 'beam', { armLx: -1.2, elbowLx: -1.0 }); parrotAt(t); giftCard.visible = true; giftCard.scale.set(1.6, 1.6, 1); grip(mabel, giftCard, { hand: 'L', kind: 'pinch', size: 1.2 });
        C = camFront(mabel, { dir: 0.25, fov: 38, pad: 1.45, down: 1.9 }); lo.focusOn = headP(mabel); T.S('r1', 'ERROR: SCONES', null, vs('recipe') + 0.6, { x: 540, y: 400, dur: 2.6, size: 56, color: '#ff4a3a', anim: 'auto' }); T.S('r2', 'ERROR: 2 EGGS', null, vs('recipe') + 1.2, { x: 540, y: 480, dur: 2.0, size: 56, color: '#ff4a3a', anim: 'auto' }); }
      else { rajuAtDesk(t, 'flat', { armLx: -0.2, armRx: -0.2 }); C = rajuCam({ dir: 0.0, fov: 30, pad: 1.4 }); lo.focusOn = headP(raju); }
      break; }
    case 6: { // "Buy five hundred dollars Google Play cards. Do not hang up." → she reads the back. All of it. 47 minutes (timer races, Raju melts)
      if (t < vs('back') - 0.08) { rajuAtDesk(t, 'determined', { armRx: -1.6, elbowRx: -1.3 }); stevesWork(t); C = rajuCam({ dir: 0.3, fov: 38, pad: 1.5, down: 1.8 }); lo.focusOn = headP(raju); STICK('gp', '💳 $500 GIFT CARDS', vs('cards') + 1.3, { color: '#7dffa8' }); STICK('dnh', 'DO NOT HANG UP', vs('cards') + 3.4, { color: '#ff4a3a', y: 520 }); }
      else if (t < vs('read') - 0.08) { mabelSits(t, 'beam', { armLx: -1.25, elbowLx: -1.1 }); parrotAt(t); giftCard.visible = true; grip(mabel, giftCard, { hand: 'L', kind: 'pinch', size: 1.3 }); C = camFront(mabel, { dir: -0.2, fov: 36, pad: 1.45, down: 1.6 }); lo.focusOn = headP(mabel); }
      else { const u = (t - vs('read')) / Math.max(1, ve('read') - vs('read'));
        if (u < 0.5) { mabelSits(t, 'flat', { armLx: -1.4, elbowLx: -1.3, headX: 0.1 }); parrotAt(t, t % 1.4 < 0.7 ? 'perch' : 'perch'); giftCard.visible = true; grip(mabel, giftCard, { hand: 'L', kind: 'pinch', size: 1.3 }); C = camFront(mabel, { dir: 0.3, fov: 32, pad: 1.4, down: 1.6 }); STICK('tc', 'TERMS & CONDITIONS 1/312', vs('read') + 0.2, { size: 58, color: '#ffffff', dur: 1.6 }); }
        else { rajuAtDesk(t, 'sleep', { headX: 0.35, bodyX: 0.25, armLx: -0.4, armRx: -0.4 }); stevesWork(t); C = rajuCam({ dir: 0.2, fov: 38, pad: 1.5, down: 1.6 }); T.S('zz', 'Z z z', headP(raju).add(v3(0.3, 0.5, 0)), vs('read') + 1.5, { dur: 1.6, size: 60, color: '#bfe4ff' }); } }
      break; }
    case 7: { // "Now read me the code." → Captain: "Seven! Three! Cracker! Seven!" → "Madam, why is the code saying cracker?"
      if (t < vs('cracker') - 0.08) { rajuAtDesk(t, 'beam', { armRx: -1.0 }); stevesWork(t); C = rajuCam({ dir: -0.25, fov: 38, pad: 1.5, down: 1.8 }); lo.focusOn = headP(raju); }
      else if (t < vs('whycracker') - 0.08) { mabelSits(t, 'surprise', lookAt(mabel, perch.position.clone().add(v3(0, 1.8, 0)), { maxX: 0.15 })); parrotAt(t, 'perch'); captain.userData.head.rotation.x = Math.sin(t * 18) * 0.25;
        C = frameOn([captain.position.clone().add(v3(0, 0.5, 0)), captain.position.clone().add(v3(0, -0.2, 0))], { dir: 0.3, elev: 0.05, fov: 36, pad: 1.8 }); lo.focusOn = captain.position.clone();
        ['7', '3', 'CRACKER', '7'].forEach((w, i) => T.S('pc' + i, w, null, vs('cracker') + 0.15 + i * 0.42, { x: 300 + i * 160 - (w.length > 2 ? 60 : 0), y: 470, dur: 1.6 - i * 0.3, size: w.length > 2 ? 64 : 96, color: w.length > 2 ? '#7dffa8' : '#ffffff' })); }
      else { rajuAtDesk(t, 'confused', { armLx: -0.3, armRx: -1.8, elbowRx: -1.6 }); C = rajuCam({ dir: 0.05, fov: 34, pad: 1.4 }); lo.focusOn = headP(raju); STICK('q', '🦜?', vs('whycracker') + 1.0, { size: 90 }); }
      break; }
    case 8: { // "I'll send you a photo, dear." → Raju's screen: her BIRTHDAY card → his face (silence)
      if (t < vs('bday') - 0.08) { mabelSits(t, 'beam'); parrotAt(t); C = camFront(mabel, { dir: 0.3, fov: 38, pad: 1.5, down: 1.8 }); lo.focusOn = headP(mabel); }
      else if (t < vs('bday') + 1.6) { rajuAtDesk(t, 'blank'); stevesWork(t); setScreen('photo'); C = SCRCAM(); }
      else { rajuAtDesk(t, 'flat', { armLx: -0.2, armRx: -0.2 }); setScreen('photo'); C = rajuCam({ dir: 0.0, fov: 30, pad: 1.4 }); lo.focusOn = headP(raju); }
      break; }
    case 9: { // refund trick: "We sent you two hundred dollars refund" → types one zero too many → "TWENTY THOUSAND?!" (the big hit) → "Now I must refund YOU."
      const tw = vs('twenty');
      if (t < tw - 0.1) { rajuAtDesk(t, 'smug'); stevesWork(t); setScreen(t > vs('refund') + 2.4 ? 'refund' : 'desk'); C = t < vs('refund') + 2.2 ? rajuCam({ dir: 0.3, fov: 38, pad: 1.5, down: 1.8 }) : SCRCAM(); }
      else if (t < vs('refundyou') - 0.08) { rajuAtDesk(t, 'scared', mix(reactTo(t, tw, 'startle'), { armLx: -2.6, armRx: -2.6, elbowLx: -0.2, elbowRx: -0.2 })); stevesWork(t); setScreen('refund'); C = rajuCam({ dir: -0.1, fov: 34 - Math.min(6, (t - tw) * 12), pad: 1.4 }); lo.focusOn = headP(raju); if (t < tw + 0.3) shake = v3(Math.sin(t * 70), Math.cos(t * 60), 0).multiplyScalar(0.03); STICK('20k', '$20,000 ?!', tw + 0.1, { size: 110, color: '#ff4a3a' }); }
      else { mabelSits(t, 'worried', { armLx: -0.8, armLz: 0.3 }); parrotAt(t); C = camFront(mabel, { dir: 0.15, fov: 36, pad: 1.45, down: 1.7 }); lo.focusOn = headP(mabel); STICK('ry', 'REFUND… YOU?', vs('refundyou') + 1.4, { color: '#7dffa8' }); }
      animeImpact(t, tw + 0.02, { x: 540, y: 900 });
      break; }
    case 10: { // HOUR TWO: the chai seller pours chai for Raju — Mabel pours tea at the same moment → "Cheers, Steve." … "Cheers."
      const ch = vs('chai');
      if (t < vs('cheers') - 0.08) { rajuAtDesk(t, 'flat', { armLx: -0.4 }); stevesWork(t); put(chaiwala, RD.x - 1.15, RD.z + 1.05, Math.PI / 2 + 0.7, 0); act(chaiwala, 'beam', mix(bodyLife(t, 7), talkBeats(t, VO.chai), { armRx: -1.3, elbowRx: -0.6, armLx: -0.9, elbowLx: -1.2 }), 0.6);
        cupC.visible = true; grip(chaiwala, cupC, { hand: 'L', kind: 'palm', size: 0.8 }); { const h = headP(raju); C = { cam: v3(h.x - 0.7, h.y + 0.25, h.z - 2.3), look: h.clone().add(v3(-0.45, -0.25, 0)), fov: 46, raw: true }; } STICK('h2', '⏱ HOUR 2', vs('hour2') + 0.05, { color: '#ffd24a', size: 90 }); }
      else if (t < vs('cheers2') - 0.08) { mabelSits(t, 'beam', { armLx: -1.5, elbowLx: -1.0 }); parrotAt(t); cupC.visible = true; grip(mabel, cupC, { hand: 'L', kind: 'palm', size: 0.8 }); C = camFront(mabel, { dir: 0.2, fov: 38, pad: 1.5, down: 1.8 }); lo.focusOn = headP(mabel); }
      else { rajuAtDesk(t, 'beam', { armLx: -1.5, elbowLx: -1.0, armRx: -0.3, elbowRx: 0 }); cupC.visible = true; grip(raju, cupC, { hand: 'L', kind: 'palm', size: 0.8 }); C = rajuCam({ dir: 0.1, fov: 34, pad: 1.45 }); lo.focusOn = headP(raju); }
      break; }
    case 11: { // HOUR THREE: mum calls from her kitchen (phone on her shoulder, stirring) ↔ Raju whispering into his mobile
      const callU = { armLx: -1.0, elbowLx: -0.8 };
      if (t < vs('beta') - 0.08) { rajuAtDesk(t, 'worried'); stevesWork(t); C = rajuCam({ dir: 0.25, fov: 38, pad: 1.5, down: 1.8 }); STICK('h3', '⏱ HOUR 3', vs('hour3') + 0.05, { color: '#ffd24a', size: 90 }); STICK('mum', '📱 MUMMY CALLING', vs('hour3') + 1.0, { color: '#ff8ab0', y: 540 }); }
      else if (t < vs('nomummy') - 0.08 || (t >= vs('marry') - 0.08)) { put(mum, UX - 0.6, 1.4, 0, 0); act(mum, t > vs('marry') ? 'beam' : 'suspicious', mix(bodyLife(t, 6), talkBeats(t, VO.beta), talkBeats(t, VO.marry), PHONE_R, callU), 0.5); grip(mum, handset, { hand: 'R', kind: 'palm', size: 0.32 });
        C = camFront(mum, { dir: 0.25, fov: 38, pad: 1.5, down: 1.9 }); lo.focusOn = headP(mum); if (t > vs('marry') + 0.5) STICK('marry', '💍 ?!', vs('marry') + 0.6, { size: 100, color: '#ff8ab0' }); }
      else { rajuAtDesk(t, 'sad', PHONE_R); grip(raju, handset, { hand: 'R', kind: 'palm', size: 0.32 }); C = rajuCam({ dir: 0.0, fov: 34, pad: 1.4 }); lo.focusOn = headP(raju); }
      break; }
    case 12: { // HOUR FOUR: the boss storms in (slow motion, phonk) "Give me that phone!" → Mabel: "Young man. Sit. Down." → he sits. Somebody pauses the cricket.
      const h4 = vs('hour4'), mg = vs('manager'), sat = vs('satdown');
      if (t < mg - 0.08) { rajuAtDesk(t, 'scared'); stevesWork(t); const u = clamp((t - h4) / Math.max(0.5, mg - h4 - 0.3)); put(bhalla, OX - 5.5 + u * 7.0, 4.0, Math.PI / 2, 0);
        act(bhalla, 'angry', mix(walk(t * 0.9, 0.9), talkBeats(t, VO.givephone), u > 0.85 ? { armRx: -1.6 } : {}), 0.6); C = { cam: v3(OX + 4.2, 0.95, 3.9), look: bhalla.position.clone().add(v3(0, 1.55, 0)), fov: 48, raw: true }; lo.blur = { x: 1, y: 0, amt: 0.15 };
        STICK('h4', '⏱ HOUR 4', h4 + 0.05, { color: '#ffd24a', size: 90 }); }
      else if (t < sat - 0.08) { mabelSits(t, 'stern', { headX: -0.1 }); parrotAt(t); C = camFront(mabel, { dir: 0.1, fov: 32 - Math.min(6, (t - mg) * 2), pad: 1.4 }); lo.focusOn = headP(mabel); STICK('sd', 'SIT. DOWN.', mg + 1.6, { color: '#ff4a3a', size: 100 }); }
      else { rajuAtDesk(t, 'surprise'); stevesWork(t); put(bhalla, RD.x + 1.5, RD.z + 2.0, Math.PI, T.sitY(bhalla, 0.5)); act(bhalla, 'sad', mix(T.SIT, PHONE_R, { headX: 0.2 }), 0.3); grip(bhalla, handset, { hand: 'R', kind: 'palm', size: 0.32 });
        C = sat + 1.6 > t ? frameOn([...pts(bhalla), ...face(raju)], { dir: Math.PI - 0.3, elev: 0.08, fov: 44, pad: 1.4 }) : { cam: v3(OX - 4.6, 2.6, 2.8), look: v3(OX - 6.9, 2.6, 1.0), fov: 44, raw: true };
        if (t > sat + 1.6) STICK('pause', '⏸ CRICKET PAUSED', sat + 1.7, { color: '#ffffff', size: 70 }); }
      break; }
    case 13: { // twist: Raju's screen — PAYMENT SENT, $50 gift card TO Mabel → "You're a good boy, Steve." → "My name is Raju."
      if (t < vs('goodboy') - 0.08) { rajuAtDesk(t, 'beam'); stevesWork(t); setScreen('paid'); const u = clamp((t - vs('end')) / 2.5); C = SCRCAM(u); STICK('wd', '↩ WRONG DIRECTION', vs('end') + 2.6, { color: '#ff4a3a', size: 70 }); }
      else if (t < vs('raju') - 0.08) { mabelSits(t, 'beam'); parrotAt(t); C = camFront(mabel, { dir: 0.2, fov: 36, pad: 1.45, down: 1.7 }); lo.focusOn = headP(mabel); }
      else { rajuAtDesk(t, 'beam', { headX: 0.1 }); setScreen('paid'); C = rajuCam({ dir: 0.05, fov: 32, pad: 1.4 }); lo.focusOn = headP(raju); STICK('name', 'RAJU ✓', vs('raju') + 0.8, { color: '#7dffa8', size: 90 }); }
      break; }
    case 14: { // Raju quits → new sign over the sweet shop → Bollywood finale: Raju + the Steves dance in the street, Mabel dances at home with Captain
      const q = vs('quit'), danceT = q + 2.4;
      const DANCE = (t, i = 0) => { const b = Math.sin(t * 6.4 + i); return { armLz: -2.2 - b * 0.5, armRz: 2.2 - b * 0.5, elbowLz: -0.4, elbowRz: 0.4, hipY: Math.abs(Math.sin(t * 6.4 + i)) * 0.18, bodyZ: b * 0.12, headZ: -b * 0.1, legL: b * 0.25, legR: -b * 0.25 }; };
      if (t < danceT) { inside = false; signTop.visible = false; signHelp.visible = true; const u = clamp((t - q) / 2.4); C = { cam: S(lerp(2, 0, u), 2.8 + u, 21), look: S(0, 5.6, -10), fov: 46, raw: true }; }
      else if (t < sc.end - 1.6) { inside = false; signTop.visible = false; signHelp.visible = true; put(raju, SX, -4.4, 0, 0); act(raju, 'laugh', DANCE(t), 0.6);
        steves.forEach((s, i) => { put(s, SX + (i - 2) * 1.6 + (i >= 2 ? 1.6 : 0), -6.4 + (i % 2) * 0.6, 0, 0); act(s, 'laugh', DANCE(t, i * 0.7), 0.6); }); put(chaiwala, SX - 5.2, -5.4, 0.3, 0); act(chaiwala, 'beam', DANCE(t, 2), 0.6);
        C = { cam: S(Math.sin(t * 0.6) * 1.2, 2.4, 5.2), look: S(0, 1.4, -5.4), fov: 50, raw: true }; }
      else { mabelSits(t, 'laugh', { armLz: -2.4 - Math.sin(t * 6.4) * 0.4, armRz: 0 }, false); parrotAt(t, 'fly'); captain.position.copy(mabel.position).add(v3(Math.sin(t * 3) * 0.8, 2.2, 0.4 + Math.cos(t * 3) * 0.3)); C = camFront(mabel, { dir: 0.15, fov: 42, pad: 1.6, down: 2.2 }); }
      break; }
    case 15: { // the tip + end card: Mabel hangs up, smiling (and the parrot)
      mabelSits(t, 'beam', {}, t < sc.start + 0.6); parrotAt(t); C = { cam: v3(MSEAT.x + 0.3, 1.6, MSEAT.z + 4.2).lerp(v3(MSEAT.x + 0.2, 1.45, MSEAT.z + 3.4), clamp((t - sc.start) / 3)), look: v3(MSEAT.x - 0.2, 1.2, MSEAT.z), fov: 46, raw: true };
      STICK('tip', '☎ JUST HANG UP', vs('tip') + 0.3, { color: '#7dffa8', size: 84, dur: 2.6 }); kin = ['What', 'would', 'YOU', 'say', 'to', 'Steve?']; break; }
  }
  if (!C) C = { cam: v3(0, 3, 6), look: v3(0, 1, 0), fov: 55, raw: true };
  // HUD: call timer (all call scenes), Raju's target (office shots)
  const inCall = sc.id <= 13; if (inCall) meter('clock', '📞', fmt(clockAt(t)), { x: 330, y: 300 }, 1, '#7dffa8'); else meter('clock', '📞', '', { x: -999, y: -999 }, 0);
  if (inCall && sc.id >= 6) meter('target', '🎯', target(t), { x: 330, y: 1590 }, 1, t > vs('twenty') ? '#ff4a3a' : '#ffd24a'); else meter('target', '', '', { x: -999, y: -999 }, 0);
  if (window.COVER) { hideAll(); lo = { t, grain: 0.02, ca: 0.2 }; kin = null; inside = true; mabelSits(30, 'smug'); parrotAt(30); }
  if (window.CAMOVR) C = window.CAMOVR(t, C, v3);
  lens.set(lo); const r = T.finish(t, C, { mood, inside, kin, kinT0: vs('question'), HL, shake, kinColors: ['#fff', '#fff', '#ffd24a', '#fff', '#fff', '#7dffa8'] }); cut.update(t); return r;
};
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;

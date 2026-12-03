// thoughts1 "In This Town, Everyone Can Hear Your Thoughts… for 1 Minute a Day" — batch 2026-12-03, story 3. humor: STRONG, warm ending. No badge.
// Locations: Quillford square in the snow — chapel wedding + mayor's podium (x 0) · Dad's diner (x 2600) · maths classroom (x 5200)
//   · school hallway with lockers (x 7800) · empty music room (x 10400) · cafeteria the next day (x 13000)
// Skill pass (MANDATORY): background → makeWorld({snow}) + horizonRing + buildings + treePine (big-worlds, mood-skies); life → snowfall,
//   bunting, chimney smoke, birds, motes (living-worlds); surfaces → snow texture, canvas signs (fine-details); interiors → buildRoom
//   kitchen/classroom/living + lockers, piano, kid-size desks (interiors lesson: room_kit desks are adult height); the THOUGHT BUBBLE = a
//   cloud sprite that pops (motion-presets spring) + a red "THOUGHT MINUTE" timer; comedy → storytime-comedy reaction shots + silence,
//   impact-fx freezeFrame on "nice hair", crash zoom + whip pans (cuts-and-camera); people → body-motion + acting lookAt/doubleTake;
//   warm turn → music drop, cinematic-lens DOF; ending → comeback-engine end card.
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { v3, mat, makeSky, cloudField, treePine, building, contactShadow, canvasTex } from '../../shared/world_kit.js';
import { horizonRing } from '../../shared/sky_kit.js';
import { makeWorld } from '../../shared/city_kit.js';
import { rbox, signboard } from '../../shared/prop_kit.js';
import { smoke, birds, bunting, motes, updateAll } from '../../shared/life_kit.js';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { buildRoom } from '../../shared/room_kit.js';
import { room, locker, longTable, tray, counter } from '../../shared/interior_kit.js';
import { rimShade } from '../../shared/light_kit.js';
import { lookAt, listen, doubleTake } from '../../shared/acting_kit.js';
import { E, clamp, lerp } from '../../shared/motion_kit.js';
import { cuts } from '../../shared/cut_kit.js';
import { bodyLife, talkBeats, reactTo } from '../../shared/body_kit.js';
import { addLens } from '../../shared/lens_kit.js';
import { endCard } from '../../shared/comeback_kit.js';
import { freezeFrame, useCanvas } from '../../shared/impact_fx.js';
import { springK } from '../../shared/motion_presets.js';
import { setupStage, storyTools, roleHL } from '../../shared/story_kit.js';
const VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur;
const stage = await setupStage(TL, { far: 4000 }); const { scene, camera } = stage; useCanvas(stage.renderer.domElement);
const sky = makeSky(0x7aa8e0, 0xeef2f8, 3000); scene.add(sky); stage.sky = sky; const clouds = cloudField(12, 1100, 150, 31); scene.add(clouds); scene.fog = new THREE.Fog(0xdde6f0, 100, 900);
const txt = (w, h, draw) => { const t = canvasTex(w, h, draw); t.colorSpace = THREE.SRGBColorSpace; return t; };
const hash = i => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
function fallField(count, w, h, color, size, speed) {
  const geo = new THREE.BufferGeometry(); const pos = new Float32Array(count * 3); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const p = new THREE.Points(geo, new THREE.PointsMaterial({ color, size, transparent: true, opacity: 0.9, depthWrite: false }));
  p.userData.update = t => { for (let i = 0; i < count; i++) { const a = hash(i + 1), b = hash(i * 3 + 2), c = hash(i * 7 + 5); const y = ((b * h - t * speed * (0.7 + c * 0.6)) % h + h) % h;
    pos[i * 3] = (a - 0.5) * w + Math.sin(t * 1.3 + i) * 0.2; pos[i * 3 + 1] = y; pos[i * 3 + 2] = (c - 0.5) * w; } geo.attributes.position.needsUpdate = true; };
  p.frustumCulled = false; p.userData.noBlock = true; p.userData.noGuard = true; scene.add(p); return p; }
const snowTex = txt(512, 512, (c, W, H) => { c.fillStyle = '#eef3fa'; c.fillRect(0, 0, W, H); for (let i = 0; i < 9000; i++) { const a = hash(i), b = hash(i * 3 + 1), k = hash(i * 7 + 2); c.fillStyle = k < 0.5 ? `rgba(150,170,205,${0.05 + k * 0.08})` : `rgba(255,255,255,${0.3 + k * 0.4})`; c.fillRect(a * W, b * H, 1 + k * 3, 1 + k * 2); } });
snowTex.wrapS = snowTex.wrapT = THREE.RepeatWrapping; snowTex.repeat.set(8, 6);
const hideByPos = (grp, list) => grp.children.forEach(o => { for (const [x, z] of list) if (Math.abs(o.position.x - x) < 0.01 && Math.abs(o.position.z - z) < 0.01) o.visible = false; });

// ================= QUILLFORD SQUARE (x 0, snowy day) =================
const town = makeWorld({ center: v3(0, 0, -20), radius: 170, style: 'town', seed: 55, snow: true, clear: [{ x: 0, z: -8, r: 34 }] }); scene.add(town.group);
scene.add(horizonRing({ center: v3(0, 0, -20), radius: 330, kind: 'hills', color: 0xdfe6ee, fogColor: 0xdde6f0, seed: 6 }));
const ground = new THREE.Mesh(new THREE.PlaneGeometry(120, 80), new THREE.MeshStandardMaterial({ color: 0xe0e8f2, roughness: 0.95, map: snowTex })); ground.rotation.x = -Math.PI / 2; ground.position.set(0, 0.02, -10); ground.receiveShadow = true; ground.name = 'ok:snow'; scene.add(ground);
const chapel = building({ w: 8, h: 7, d: 8, wallColor: 0xf4f0e8, roofColor: 0xeef2f8, wall: 'plaster', windowRows: 1, windowCols: 2, lit: 0.3, doorSide: 1, chimney: false, seed: 81 }); chapel.position.set(-9, 0, -18); scene.add(chapel);
const steeple = new THREE.Mesh(new THREE.ConeGeometry(1.4, 5, 4), mat(0x8a3a3a)); steeple.position.set(-9, 10.5, -18); scene.add(steeple);
const hall = building({ w: 10, h: 6.5, d: 8, wallColor: 0xc8b89a, roofColor: 0xeef2f8, wall: 'brick', windowRows: 2, windowCols: 3, lit: 0.3, doorSide: 1, chimney: true, seed: 82 }); hall.position.set(7, 0, -18); scene.add(hall);
const others = [[-22, 0xa8c8e0], [20, 0xe8c0a0]].map(([x, c], i) => { const b = building({ w: 8, h: 5.5, d: 7, wallColor: c, roofColor: 0xeef2f8, wall: 'siding', windowRows: 2, windowCols: 2, lit: 0.3, doorSide: 1, chimney: true, seed: 83 + i }); b.position.set(x, 0, -17); scene.add(b); return b; });
const bigClock = new THREE.Mesh(new THREE.CircleGeometry(1.2, 40), new THREE.MeshStandardMaterial({ map: txt(256, 256, (c, W, H) => { c.fillStyle = '#fffbea'; c.beginPath(); c.arc(W / 2, H / 2, 120, 0, 7); c.fill(); c.lineWidth = 10; c.strokeStyle = '#2a2a2a'; c.stroke(); c.fillStyle = '#2a2a2a'; for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; c.fillRect(W / 2 + Math.sin(a) * 100 - 4, H / 2 - Math.cos(a) * 100 - 4, 8, 8); } c.lineWidth = 8; c.beginPath(); c.moveTo(W / 2, H / 2); c.lineTo(W / 2 + 50, H / 2 - 30); c.moveTo(W / 2, H / 2); c.lineTo(W / 2, H / 2 - 85); c.stroke(); }) }));
bigClock.position.set(7, 5.2, -13.95); scene.add(bigClock);
for (const [x, z, s] of [[-30, -6, 1], [30, -6, 2], [-14, -4, 3], [15, -3, 4]]) { const tr = treePine(s, 1.2); tr.position.set(x, 0, z); scene.add(tr); }
const podium = new THREE.Group(); { const p = rbox(1.2, 1.4, 0.8, 0.05, mat(0x6a3a2a)); p.position.y = 0.7; podium.add(p); const seal = new THREE.Mesh(new THREE.CircleGeometry(0.35, 24), new THREE.MeshStandardMaterial({ color: 0xd8b040, metalness: 0.7, roughness: 0.3 })); seal.position.set(0, 0.85, 0.41); podium.add(seal);
  const mic = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.5, 6), mat(0x2a2a2a)); mic.position.set(0, 1.6, 0.2); mic.rotation.x = 0.4; podium.add(mic); } podium.position.set(7, 0, -11); scene.add(podium);
const banner = bunting(v3(1, 5.6, -12.5), v3(13, 5.6, -12.5), { count: 22, sag: 0.6, colors: [0xd83a3a, 0x3a8a4a, 0xffd23a] }); scene.add(banner);
const snow = fallField(1600, 60, 22, 0xffffff, 0.1, 0.8); snow.position.set(0, 0, -8);
const squareLife = [snow, banner, smoke(hall.localToWorld(v3(-3, 7.6, -1.5)), { height: 5 }), birds(7, v3(0, 22, -30), 20, 5), clouds]; squareLife.forEach(o => { if (!o.parent) scene.add(o); });
// ================= DINER (x 2600) =================
const DX = 2600; const diner = buildRoom('kitchen', { w: 10, d: 8, h: 4.4, seed: 5, wall: 0xf0d8d0 }); diner.group.position.set(DX, 0, 0); scene.add(diner.group); hideByPos(diner.group, [[0, 0.5], [-1.6, 0.5], [1.6, 0.5]]);
const bar = counter(4); bar.position.set(DX, 0, -0.4); scene.add(bar);
const dinerSign = signboard("DAD'S DINER", '#ff6a8a', 3.0); dinerSign.position.set(DX, 3.4, -3.9); scene.add(dinerSign);
const stools = [-1.2, 0, 1.2].map(x => { const s = new THREE.Group(); const top = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.3, 0.1, 16), mat(0xd83a3a)); top.position.y = 0.95; s.add(top); const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.9, 8), mat(0xb8b8c0, { metalness: 0.6 })); leg.position.y = 0.45; s.add(leg); s.position.set(DX + x, 0, 0.6); scene.add(s); return s; });
const burger = new THREE.Group(); { for (const [y, c, r] of [[0, 0xd8943a, 0.2], [0.07, 0x5a3020, 0.21], [0.11, 0x5ab03a, 0.22], [0.16, 0xd8943a, 0.2]]) { const l = new THREE.Mesh(new THREE.CylinderGeometry(r, r * 0.95, 0.06, 18), mat(c)); l.position.y = y; burger.add(l); } } burger.position.set(DX + 1.2, 1.25, -0.2); scene.add(burger);
const dLife = [motes(40, { x0: DX - 4, x1: DX + 4, y0: 0.5, y1: 3.4, z0: -3, z1: 3 }, 0xfff0d0, 0.035, 6)]; dLife.forEach(o => scene.add(o));
// ================= CLASSROOM (x 5200) — kid-size desks =================
const CX = 5200; const cls = buildRoom('classroom', { w: 12, d: 10, h: 4.6, seed: 8 }); cls.group.position.set(CX, 0, 0); scene.add(cls.group);
{ const L = []; for (let r = 0; r < 2; r++) for (let c = -1; c <= 1; c++) L.push([c * 2.8, -0.5 + r * 2.6], [c * 2.8, 0.3 + r * 2.6]); hideByPos(cls.group, L); }
const SEATS = []; for (let r = 0; r < 3; r++) for (let c = -1; c <= 1; c++) { const x = CX + c * 2.2, z = -1.6 + r * 1.8; const d = rbox(1.1, 0.06, 0.7, 0.02, mat(0xc89a62)); d.position.set(x, 0.92, z); scene.add(d);
  for (const sx of [-0.5, 0.5]) { const l = rbox(0.05, 0.92, 0.05, 0.01, mat(0x6a6a72)); l.position.set(x + sx, 0.46, z); scene.add(l); } const ch = rbox(0.5, 0.06, 0.5, 0.02, mat(0x3a7ad0)); ch.position.set(x, 0.62, z + 0.55); scene.add(ch);
  const paper = new THREE.Mesh(new THREE.PlaneGeometry(0.35, 0.45), mat(0xfffbea)); paper.rotation.x = -Math.PI / 2; paper.position.set(x, 0.955, z + 0.05); scene.add(paper); SEATS.push({ x, z }); }
const board = new THREE.Mesh(new THREE.PlaneGeometry(4.2, 1.6), new THREE.MeshStandardMaterial({ map: txt(840, 320, (c, W, H) => { c.fillStyle = '#1f3a2a'; c.fillRect(0, 0, W, H); c.fillStyle = '#f4f0e8'; c.font = 'bold 80px Comic Sans MS'; c.fillText('TEST: solve for x', 40, 110); c.font = '70px Comic Sans MS'; c.fillText('3x + 7 = 22', 60, 230); }) }));
board.position.set(CX, 2.4, -4.9); scene.add(board);
const cLife = [motes(60, { x0: CX - 5, x1: CX + 5, y0: 0.5, y1: 3.8, z0: -4, z1: 4 }, 0xfff0d0, 0.035, 3)]; cLife.forEach(o => scene.add(o));
// ================= HALLWAY (x 7800) =================
const HX = 7800; const corridor = room({ w: 6, d: 30, h: 4.2, wall: 0xe8e4d8, stripe: 0x3a6ab0, floor: 'tile', windows: 0 }); corridor.position.set(HX, 0, 0); scene.add(corridor);
for (let i = 0; i < 18; i++) for (const s of [-1, 1]) { const l = locker([0x3a6ab0, 0xd83a3a, 0x3a9a5a][i % 3]); l.position.set(HX + s * 2.7, 0, -13 + i * 1.5); l.rotation.y = -s * Math.PI / 2; l.scale.setScalar(1.3); scene.add(l); }
const hLife = [motes(40, { x0: HX - 2.5, x1: HX + 2.5, y0: 0.5, y1: 3.5, z0: -12, z1: 12 }, 0xffffff, 0.03, 9)]; hLife.forEach(o => scene.add(o));
// ================= MUSIC ROOM (x 10400) =================
const MX = 10400; const music = buildRoom('living', { w: 11, d: 9, h: 4.6, seed: 14, wall: 0xd8d0e8 }); music.group.position.set(MX, 0, 0); scene.add(music.group); hideByPos(music.group, [[0, 0.5], [-1.8, 0.8], [1.8, 0.8]]);
const piano = new THREE.Group(); { const b = rbox(2.4, 1.6, 0.9, 0.05, mat(0x1a1a1e, { roughness: 0.25 })); b.position.y = 0.8; piano.add(b); const keys = new THREE.Mesh(new THREE.BoxGeometry(2.2, 0.05, 0.3), new THREE.MeshStandardMaterial({ map: txt(440, 40, (c, W, H) => { c.fillStyle = '#fff'; c.fillRect(0, 0, W, H); c.fillStyle = '#111'; for (let x = 0; x < W; x += 12) { c.fillRect(x, 0, 1, H); if ([1, 3, 6, 8, 10].includes((x / 12) % 12)) c.fillRect(x + 7, 0, 8, H * 0.6); } }) })); keys.position.set(0, 1.05, 0.55); piano.add(keys); }
piano.position.set(MX + 3.0, 0, -3.4); scene.add(piano);
const drum = new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.45, 0.5, 20), mat(0xd83a3a)); drum.position.set(MX + 4.2, 0.6, -0.8); scene.add(drum);
const sill = rbox(1.0, 0.6, 2.4, 0.05, mat(0x8a6a4a)); sill.position.set(MX - 4.9, 0.3, -1.8); scene.add(sill);   // window bench where Otis eats
const lunchBox = rbox(0.4, 0.2, 0.3, 0.03, mat(0x3a8ad8)); scene.add(lunchBox);
const musicLight = new THREE.PointLight(0xffd8a0, 9, 12, 1.4); musicLight.position.set(MX + 1.5, 3.2, -0.5); scene.add(musicLight);
const mLife = [motes(50, { x0: MX - 5, x1: MX + 5, y0: 0.5, y1: 3.8, z0: -4, z1: 4 }, 0xfff0d0, 0.04, 7)]; mLife.forEach(o => scene.add(o));
// ================= CAFETERIA (x 13000) =================
const KX = 13000; const caf = room({ w: 12, d: 10, h: 4.4, wall: 0xf4ecd8, stripe: 0xd8843a, floor: 'tile', windows: 3 }); caf.position.set(KX, 0, 0); scene.add(caf);
const ltable = longTable(4); ltable.position.set(KX, 0, 0); scene.add(ltable); for (const z of [-0.95, 0.95]) { const b = rbox(4, 0.08, 0.5, 0.02, mat(0x6a7480)); b.position.set(KX, 0.6, z); scene.add(b); }
const trays = [-1.2, 0, 1.2].map((x, i) => { const t2 = tray(i + 1); t2.position.set(KX + x, 0.96, 0.25); scene.add(t2); return t2; });
const kLife = [motes(50, { x0: KX - 5, x1: KX + 5, y0: 0.5, y1: 3.6, z0: -4, z1: 4 }, 0xfff0d0, 0.035, 11)]; kLife.forEach(o => scene.add(o));

// ================= CAST =================
const mk = (name, o) => { const a = makeBlockAvatar({ shoes: 0x2a2a2a, elbows: true, ...o }); a.name = name; a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x * 0.5)); scene.add(a); rimShade(a); return a; };
const dev = mk('Dev', { seed: 61, scale: 0.33, skin: 0xc8946a, shirt: 'tee', color: 0xf07a20, sleeve: 0xf07a20, pants: 0x3a3a4a, hair: { style: 'swoop', color: 0x1a1a1a }, face: {} });
const ramona = mk('Ramona', { seed: 62, scale: 0.32, skin: 0xf2d6c0, shirt: 'coat', color: 0xe8e0d0, sleeve: 0xe8e0d0, pants: 0x3a3a5a, hair: { style: 'long', color: 0x8a3a1a }, hat: 'beanie', hatColor: 0x3a8a4a, lashes: true, freckles: true, face: {} });
const otis = mk('Otis', { seed: 63, scale: 0.34, skin: 0xf0d0b8, shirt: 'puffer', color: 0x6a4a2a, sleeve: 0x6a4a2a, pants: 0x2a2a32, hair: { style: 'curly', color: 0x3a2a1a }, headphones: true, face: {} });
const pratt = mk('Mr. Pratt', { seed: 64, scale: 0.44, skin: 0xf0d4c0, shirt: 'suit', color: 0x6a6a72, sleeve: 0x6a6a72, pants: 0x4a4a52, tie: 0x2a4a8a, hair: { style: 'slick', color: 0x5a4a3a }, glasses: 'square', face: { mustache: 0x5a4a3a } });
const mayor = mk('Mayor Grimsby', { seed: 65, scale: 0.47, skin: 0xf0c8b0, shirt: 'suit', color: 0x2a2a3a, sleeve: 0x2a2a3a, pants: 0x2a2a3a, tie: 0xd83a3a, hat: 'tophat', hatColor: 0x1a1a1a, face: { mustache: 0xe8e8e8 } });
const dad = mk("Dev's dad", { seed: 66, scale: 0.45, skin: 0xb8845a, shirt: 'tee', color: 0xf4f0e8, sleeve: 0xf4f0e8, apron: 0xd83a3a, pants: 0x3a3a4a, hat: 'cap', hatColor: 0xd83a3a, face: { mustache: 0x1a1a1a } });
const customer = mk('Customer', { seed: 67, scale: 0.43, skin: 0xf2d0b0, shirt: 'puffer', color: 0x3a6ad8, sleeve: 0x3a6ad8, pants: 0x2a2a3a, hair: { style: 'slick', color: 0xd8b060 }, face: {} });
const bride = mk('Bride', { seed: 68, scale: 0.41, skin: 0xf0d0b8, shirt: 'tee', color: 0xffffff, sleeve: 0xffffff, pants: 0xffffff, hair: { style: 'bun', color: 0x6a3a1a }, pearls: true, lashes: true, face: {} });
const groom = mk('Groom', { seed: 69, scale: 0.44, skin: 0xe0b890, shirt: 'suit', color: 0x1a1a24, sleeve: 0x1a1a24, pants: 0x1a1a24, tie: 0xd8d8e0, hair: { style: 'slick', color: 0x2a1a10 }, face: {} });
const kids = [0, 1, 2, 3, 4, 5].map(i => mk('Kid ' + i, { seed: 70 + i, scale: 0.31 + (i % 3) * 0.01, skin: [0xf2d0b0, 0x8a5a3a, 0xf0d0b8, 0xd8a880, 0xc8946a, 0xf4d8c4][i], shirt: i % 2 ? 'jacket' : 'puffer', color: [0x3ab07a, 0xd8b03a, 0x3a6ad8, 0xd85a3a, 0x8a3ad8, 0x3aa0b0][i], sleeve: [0x3ab07a, 0xd8b03a, 0x3a6ad8, 0xd85a3a, 0x8a3ad8, 0x3aa0b0][i], pants: 0x2a2a3a, hair: { style: ['curly', 'bun', 'swoop', 'pixie', 'ponytail', 'slick'][i], color: [0x3a2a1a, 0x1a1a1a, 0xd8b060, 0x6a3a1a, 0x2a1a10, 0x8a5a2a][i] }, face: {} }));
const crowd = [0, 1, 2].map(i => mk('Townsperson ' + i, { seed: 90 + i, scale: 0.42, skin: [0xf2d0b0, 0xc8946a, 0x8a5a3a][i], shirt: 'puffer', color: [0x8a3a3a, 0x3a5a8a, 0x5a8a3a][i], sleeve: [0x8a3a3a, 0x3a5a8a, 0x5a8a3a][i], pants: 0x2a2a3a, hat: 'beanie', hatColor: [0xffffff, 0xd83a3a, 0x2a2a2a][i], face: {} }));
const ALL = [dev, ramona, otis, pratt, mayor, dad, customer, bride, groom, ...kids, ...crowd];
// ---- the thought bubble: cloud sprite + red minute timer ----
const bubTex = txt(512, 400, (c, W, H) => { c.fillStyle = 'rgba(255,255,255,0.96)'; c.strokeStyle = '#1a1a2a'; c.lineWidth = 10;
  const blob = (x, y, r) => { c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); c.stroke(); };
  for (const [x, y, r] of [[150, 170, 95], [260, 120, 110], [370, 165, 95], [205, 240, 90], [320, 245, 90]]) blob(x, y, r); c.fillStyle = 'rgba(255,255,255,1)'; for (const [x, y, r] of [[150, 170, 85], [260, 120, 100], [370, 165, 85], [205, 240, 80], [320, 245, 80]]) { c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); }
  c.fillStyle = '#fff'; c.strokeStyle = '#1a1a2a'; blob(140, 345, 26); blob(95, 385, 14); c.font = '120px serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('🧠', 262, 185); });
const bubbles = [0, 1].map(() => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: bubTex, transparent: true, depthTest: false })); s.renderOrder = 10; s.userData.noGuard = true; scene.add(s); return s; });
const bubble = (i, av, t0, t, o = {}) => { const b = bubbles[i]; const k = springK(t, t0); if (t < t0) return; b.visible = true; const s = av.scale.x / 0.4; b.scale.set(1.25 * s * k, 0.98 * s * k, 1); b.position.copy(T.headP(av)).add(v3((o.dx ?? 0.75) * s, (o.dy ?? 1.15) * s, 0)); };
const lens = addLens(stage);
const end = endCard({ t0: vs('ruin') + 0.3, teaser: 'Comment the WORST minute it could happen 🧠', cta: 'FOLLOW', share: 'Tag the friend who thinks way too loud' });
const T = storyTools(stage, TL, { D: [dev], O: [otis], R: [ramona], P: [pratt], Y: [mayor], F: [dad], B: [bride] }); const { put, act, headP, topP } = T;
const HL = roleHL({ gold: /dev|otis|ramona/i, key: /thoughts?|minute|think/i, red: /pants|floor|alone|nobody|ruin|hair/i, green: /hi\b|hi\.|even|best|day\.?|sit/i });
const CUTS = [['whip', vs('rule') - 0.08], ['whip', vs('pants') - 0.08], ['whip', vs('floor') - 0.08], ['whip', vs('onerule') - 0.08], ['zoomBlur', vs('dont') - 0.06], ['whip', vs('pencils') - 0.08], ['zoomBlur', vs('x') - 0.06],
  ['zoomBlur', vs('hair') - 0.04], ['whip', vs('thirty') - 0.05], ['whip', vs('stop') - 0.08], ['dip', vs('hid') - 0.15, { half: 0.2 }], ['dip', vs('next') - 0.2, { half: 0.25 }], ['zoomBlur', vs('best') - 0.05]];
const cut = cuts(stage.renderer.domElement, CUTS);
// ================= helpers =================
const mix = (...ps) => ps.reduce((a, p) => { for (const k in p) a[k] = (a[k] || 0) + (p[k] || 0); return a; }, {});
const cuCam = (av, o = {}) => { const h = headP(av), k = av.scale.x / 0.4, yaw = av.rotation.y + (o.dir ?? 0), d = (o.d ?? 4.6) * k; return { cam: h.clone().add(v3(Math.sin(yaw) * d, (o.h ?? 0.15) * k, Math.cos(yaw) * d)), look: h.clone().add(v3(0, (o.ly ?? -0.45) * k, 0)), fov: o.fov ?? 36, raw: true }; };
const STICK = (id, text, t0, o = {}) => T.S(id, text, null, t0, { x: o.x ?? 540, y: o.y ?? 450, dur: o.dur ?? 1.3, size: o.size ?? 82, color: o.color ?? '#ffd24a', rot: o.rot ?? -5, anim: 'auto' });
const TIMER = (t0, t, color = '#ff4a3a') => { if (t < t0) return; const left = Math.max(0, 60 - Math.floor(t - t0 + 3)); T.S('timer', `🧠 THOUGHT MINUTE 0:${String(left).padStart(2, '0')}`, null, t0, { x: 540, y: 300, size: 52, color, dur: 99, rot: 0, anim: 'none' }); };
const hideAll = () => { [...ALL, ...bubbles, lunchBox].forEach(a => { a.visible = false; }); ALL.forEach(a => a.rotation.set(0, 0, 0)); };
const sitAt = (av, seat, ry = Math.PI) => { put(av, seat.x, seat.z + 0.55, ry, T.sitY(av, 0.65)); };
const DEV_SEAT = SEATS[4], RAM_SEAT = SEATS[0];   // Dev in the middle, Ramona in front of him

window.renderAt = function (t) {
  T.begin(t); hideAll(); end.update(t); diner.update && diner.update(t); cls.update(t); music.update(t);
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1];
  let C, mood = 'bright', lo = { t, grain: 0.03, ca: 0.25 }, inside = false, where = 'square', shake = null;
  switch (sc.id) {
    case 1: { // HOOK: the bride at the altar steps — her thought bubble pops: "…Is that his MOM's ring?" — groom double take
      put(bride, -9.6, -12.6, 0.5, 0); put(groom, -8.4, -12.4, -0.5, 0); bubble(0, bride, vs('ring') - 0.15, t);
      act(bride, t < vs('rule') ? 'suspicious' : 'scared', mix(bodyLife(t, 68), { armLx: -1.0, elbowLx: -0.6 }, lookAt(bride, headP(groom))), 0.5);
      act(groom, t > ve('ring') ? 'scared' : 'beam', mix(bodyLife(t, 69), { headY: doubleTake(t, ve('ring') - 0.1) }), 0.5);
      crowd.forEach((p, i) => { put(p, [-14.2, -5.2, -4.0][i], [-10.5, -11.2, -9.6][i], [0.9, -0.9, -1.1][i], 0); act(p, t > ve('ring') ? 'surprise' : 'beam', lookAt(p, headP(bride)), 0.4); });
      if (t < vs('rule') - 0.08) { C = cuCam(bride, { dir: 0.15, d: 6.2, ly: 0.2 }); lo.focusOn = headP(bride); }
      else { const u = clamp((t - vs('rule')) / 4); C = { cam: v3(lerp(-6, 0, u), lerp(2.5, 6, E.inOut(u)), lerp(-2, 8, u)), look: v3(lerp(-9, 0, u), 2.5, -14), fov: 50, raw: true }; }
      TIMER(vs('ring') - 0.15, t); break; }
    case 2: { // mayor at the podium: "…not wearing pants" · Dad's diner: "That burger fell on the floor. Twice."
      if (t < vs('floor') - 0.08) { put(mayor, 7, -11.5, 0, 0); act(mayor, t > ve('pants') ? 'scared' : 'smug', mix(bodyLife(t, 65), talkBeats(t, VO.pants)), 0.4); bubble(0, mayor, vs('pants') - 0.15, t);
        crowd.forEach((p, i) => { put(p, [3.4, 10.6, 11.6][i], [-8.2, -8.4, -7.2][i], [2.6, -2.6, -2.4][i], 0); act(p, t > ve('pants') - 0.6 ? 'surprise' : 'flat', lookAt(p, headP(mayor)), 0.4); });
        C = t < ve('pants') - 0.5 ? cuCam(mayor, { dir: 0.1, d: 6.2, ly: 0.1 }) : { cam: v3(7.4, 2.2, -5.0), look: v3(6.8, 1.6, -9.5), fov: 48, raw: true }; if (t > ve('pants') - 0.5) STICK('gasp', '😳', ve('pants') - 0.4, { size: 140, y: 520 });
        TIMER(vs('pants') - 0.15, t); }
      else { where = 'diner'; inside = true; put(dad, DX + 0.4, -1.3, 0, 0); act(dad, t > ve('floor') ? 'scared' : 'beam', mix(bodyLife(t, 66), talkBeats(t, VO.floor), { armRx: -0.5 }), 0.4); bubble(0, dad, vs('floor') - 0.15, t, { dx: -0.9 });
        put(customer, DX + 2.4, 0.6, Math.PI + 0.5, T.sitY(customer, 1.0)); act(customer, t > ve('floor') - 0.4 ? 'surprise' : 'beam', mix(T.SIT, { armRx: -1.4, elbowRx: -1.2 }, lookAt(customer, headP(dad))), 0.3);
        C = t < ve('floor') - 0.3 ? cuCam(dad, { dir: -0.35, d: 6.4, ly: 0.2 }) : cuCam(customer, { dir: Math.PI - 0.4 - Math.PI, d: 5.0 }); TIMER(vs('floor') - 0.15, t); }
      break; }
    case 3: { // "Dev had one rule. Never think about Ramona." — Dev at his desk, eyes shut, whispering to himself
      where = 'class'; inside = true; sitAt(dev, DEV_SEAT); act(dev, t > vs('dont') ? 'scared' : 'worried', mix(T.SIT, talkBeats(t, VO.dont), { armLx: -0.8, armRx: -0.8, elbowLx: -0.7, elbowRx: -0.7, headX: 0.1 }), 0.5);
      sitAt(ramona, RAM_SEAT); act(ramona, 'flat', mix(T.SIT, { armLx: -1.0, armRx: -1.0, headX: 0.3 }), 0.3);
      kids.forEach((k, i) => { const s = SEATS[[0, 2, 3, 5, 6, 8][i]]; sitAt(k, s); act(k, 'flat', mix(T.SIT, { armRx: -1.0, headX: 0.35 }), 0.3); });
      if (t < vs('dont') - 0.08) C = { cam: v3(CX + 1.6, 2.5, -3.6), look: v3(CX - 0.2, 1.1, 0.8), fov: 46, raw: true }; else { C = cuCam(dev, { dir: 0.5, d: 4.6 }); lo.focusOn = headP(dev); }
      break; }
    case 4: { // the test → Dev's bubble pops: "x is my ex…" "Ramona has really nice hair." → 30 heads turn (freeze frame)
      where = 'class'; inside = true; const pop = vs('x') - 0.15, turn = ve('hair') - 0.2;
      put(pratt, CX + 0.6, -3.6, 0, 0); act(pratt, t > turn ? 'surprise' : 'stern', mix(bodyLife(t, 64), talkBeats(t, VO.pencils), t > turn ? lookAt(pratt, headP(dev)) : {}), 0.4);
      sitAt(dev, DEV_SEAT); act(dev, t > turn ? 'scared' : t > pop ? 'confused' : 'worried', mix(T.SIT, { armLx: -0.8, armRx: -0.8, elbowLx: -0.7, elbowRx: -0.7, headX: t > turn ? -0.05 : 0.25 }), 0.4);
      sitAt(ramona, RAM_SEAT, t > turn + 0.3 ? 0 : Math.PI); act(ramona, t > turn + 0.3 ? 'surprise' : 'flat', mix(T.SIT, t > turn + 0.3 ? {} : { headX: 0.3 }), 0.3);
      kids.forEach((k, i) => { const s = SEATS[[0, 2, 3, 5, 6, 8][i]]; sitAt(k, s, t > turn && s.z < DEV_SEAT.z ? 0 : Math.PI); act(k, t > turn ? (i % 2 ? 'surprise' : 'grin') : 'flat', mix(T.SIT, t > turn ? lookAt(k, headP(dev)) : { headX: 0.35 }), 0.3); });
      if (t > pop) bubble(0, dev, pop, t);
      if (t < pop - 0.06) C = cuCam(pratt, { dir: 0, d: 6.0, ly: 0 });
      else if (t < turn) { C = cuCam(dev, { dir: 0.5, d: t > vs('hair') ? 4.0 : 5.4, ly: 0.4 }); lo.focusOn = headP(dev); }
      else { C = { cam: v3(CX + 2.6, 2.5, 3.8), look: v3(CX - 0.3, 1.1, -1.2), fov: 50, raw: true }; STICK('heads', '30 HEADS 👀', vs('thirty') + 0.2, { size: 84, color: '#ff4a3a' }); }
      TIMER(pop, t); break; }
    case 5: { // he runs down the hallway, still thinking out loud: "Do NOT think about Ramona—" → giant heart
      where = 'hall'; inside = true; const u = clamp((t - sc.start) / (sc.end - sc.start)); const z = 8 - u * 14;
      put(dev, HX, z, Math.PI, 0); act(dev, 'scared', mix({ legL: Math.sin(t * 14) * 0.9, legR: -Math.sin(t * 14) * 0.9, armLx: -Math.sin(t * 14) * 0.9, armRx: Math.sin(t * 14) * 0.9, bodyX: 0.15 }), 0.2); dev.position.y = Math.abs(Math.sin(t * 14)) * 0.08;
      bubble(0, dev, sc.start - 3, t); kids.slice(0, 3).forEach((k, i) => { put(k, HX + (i % 2 ? 1.6 : -1.6), z - 3 - i * 3, i % 2 ? -0.6 : 0.6, 0); act(k, 'laugh', lookAt(k, headP(dev)), 0.5); });
      C = { cam: v3(HX + 0.3, 2.0, z - 4.5), look: v3(HX, 1.5, z), fov: 50, raw: true }; if (t > ve('stop') - 1.0) STICK('heart', '❤️', ve('stop') - 0.9, { size: 300, y: 520, dur: 1.6 });
      STICK('left', '0:23 LEFT', sc.start + 0.4, { size: 70, y: 720, color: '#ffffff', dur: 1.6 }); TIMER(vs('x') - 0.15, t); break; }
    case 6: case 7: { // the empty music room: Dev hides by the piano — a bubble pops over OTIS on the window bench, eating alone
      where = 'music'; inside = true; mood = 'golden'; const op = vs('day') - 0.2;
      put(otis, MX - 4.8, -1.8, Math.PI / 2, T.sitY(otis, 0.6)); act(otis, 'sad', mix(T.SIT, bodyLife(t, 63, { calm: 1 }), { headX: 0.35, headY: 0.3, armRx: -0.9, elbowRx: -0.6 }), 0.15);
      lunchBox.visible = true; lunchBox.position.set(MX - 4.7, 0.7, -1.2);
      put(dev, MX + 2.2, -1.8, -Math.PI / 2 + 0.3, T.sitY(dev, 0.0) + 0.0); act(dev, t > op + 0.4 ? 'worried' : 'scared', mix({ legL: -1.4, legR: -1.4 }, t > op + 0.4 ? lookAt(dev, headP(otis)) : { headX: 0.3 }), 0.2); dev.position.y = -0.62;
      if (t > op) bubble(1, otis, op, t, { dx: 0.7 });
      if (sc.id === 6) { C = t < vs('hid') + 2.6 ? { cam: v3(MX + 3.4, 1.4, 1.4), look: v3(MX + 2.2, 0.7, -1.8), fov: 44, raw: true } : { cam: v3(MX + 2.6, 1.3, 0.4), look: v3(MX - 4.5, 1.2, -1.8), fov: 40, raw: true }; }
      else { const sh = [[ve('mirror') + 0.1, 'o'], [vs('first') + 0.5, 'd'], [vs('know') - 0.1, 'o'], [99, 'd']];   // every shot ≥ 0.8 s (pets1 lesson: 0.25 s inserts read as glitches) const w = (sh.find(([e]) => t < e) || [0, 'o'])[1];
        if (w === 'o') { C = cuCam(otis, { dir: 0.35, d: 5.2, ly: 0.2 }); lo.focusOn = headP(otis); } else { C = cuCam(dev, { dir: 0.2, d: 4.6 }); lo.focusOn = headP(dev); }
        if (t > vs('day') + 0.6 && t < vs('mirror')) STICK('d212', 'DAY 212', vs('day') + 0.8, { size: 76, color: '#ffffff', dur: 1.8 }); }
      TIMER(op, t, '#7ad8ff'); break; }
    case 8: { // Dev sits down next to him: "Hi." — "…You heard all that?" — "We're even." → Otis laughs
      where = 'music'; inside = true; mood = 'golden'; const laugh = ve('even') - 0.4;
      put(otis, MX - 4.8, -2.3, Math.PI / 2, T.sitY(otis, 0.6)); act(otis, t > laugh ? 'laugh' : t > vs('heard') - 0.2 ? 'scared' : 'surprise', mix(T.SIT, talkBeats(t, VO.heard), lookAt(otis, headP(dev)), t > laugh ? reactTo(t, laugh, 'laugh') : {}), 0.4);
      put(dev, MX - 4.8, -1.0, Math.PI / 2, T.sitY(dev, 0.6)); act(dev, t > vs('even') + 1.5 ? 'grin' : 'beam', mix(T.SIT, talkBeats(t, VO.hi), talkBeats(t, VO.even), lookAt(dev, headP(otis))), 0.4);
      const shot = t < vs('heard') - 0.08 ? 'd' : t < vs('even') - 0.08 ? 'o' : t < laugh ? 'd' : 'two';
      if (shot === 'd') { C = cuCam(dev, { dir: 0.8, d: 4.8 }); lo.focusOn = headP(dev); } else if (shot === 'o') { C = cuCam(otis, { dir: -0.9, d: 4.8 }); lo.focusOn = headP(otis); }
      else C = { cam: v3(MX - 1.6, 1.7, -1.6), look: v3(MX - 4.7, 1.2, -1.65), fov: 42, raw: true };
      break; }
    case 9: case 10: { // next day, cafeteria: Dev + Otis at one table, Ramona: "Can I sit here?" → Dev's bubble: "Best. Day. Ever." → question + end card
      where = 'caf'; inside = true; const pop = vs('best') - 0.15;
      put(dev, KX - 1.2, 0.95, Math.PI, T.sitY(dev, 0.64)); act(dev, t > pop ? 'laugh' : t > vs('sit') ? 'surprise' : 'beam', mix(T.SIT, { armLx: -1.1, armRx: -1.1 }, t > vs('sit') - 0.2 ? lookAt(dev, headP(ramona)) : lookAt(dev, headP(otis))), 0.4);
      put(otis, KX, 0.95, Math.PI, T.sitY(otis, 0.64)); act(otis, t > pop + 0.5 ? 'laugh' : 'beam', mix(T.SIT, { armLx: -1.1, armRx: -1.1 }, lookAt(otis, headP(dev))), 0.4);
      const rIn = vs('sit') - 0.8; if (t > rIn) { const seated = t > vs('sit') + 1.2; put(ramona, KX + 1.2, seated ? 0.95 : 1.9, Math.PI, seated ? T.sitY(ramona, 0.64) : 0); act(ramona, t > pop + 0.6 ? 'laugh' : 'beam', mix(seated ? T.SIT : {}, talkBeats(t, VO.sit), lookAt(ramona, headP(dev))), 0.4); }
      kids.slice(3).forEach((k, i) => { put(k, KX - 3 + i * 3, -3.0, 0, 0); act(k, 'beam', bodyLife(t, 80 + i), 0.4); });
      if (t > pop) bubble(0, dev, pop, t, { dx: -0.8 });
      if (sc.id === 10) C = { cam: v3(KX + 0.3, 2.4, -3.6), look: v3(KX, 1.2, 1.0), fov: 46, raw: true };
      else if (t < vs('sit') - 0.08) C = { cam: v3(KX - 0.4, 2.2, -3.4), look: v3(KX - 0.6, 1.4, 1.0), fov: 44, raw: true };
      else if (t < pop) { C = { cam: v3(KX + 1.7, 2.0, -2.4), look: v3(KX + 1.0, 1.4, 1.4), fov: 44, raw: true }; lo.focusOn = headP(ramona); }
      else { C = cuCam(dev, { dir: 0.1, d: 6.4, ly: 0.4 }); lo.focusOn = headP(dev); }
      if (t > pop) TIMER(pop, t, '#7dffa8');
      break; }
  }
  freezeFrame(t, ve('hair') - 0.15, 0.9, { label: '…NICE HAIR?!' });
  const out = where === 'square'; sky.visible = out; snow.visible = out; clouds.visible = out;
  updateAll(out ? squareLife : where === 'diner' ? dLife : where === 'class' ? cLife : where === 'hall' ? hLife : where === 'music' ? mLife : kLife, t);
  if (!C) C = { cam: v3(0, 3, 10), look: v3(0, 2, -10), fov: 50, raw: true };
  if (window.COVER) { hideAll(); where = 'class'; inside = true; sitAt(dev, DEV_SEAT); act(dev, 'scared', T.SIT, 0.1); bubble(0, dev, 0, 5); C = cuCam(dev, { dir: 0.25, d: 5.4, ly: 0.4 }); }
  if (window.CAMOVR) C = window.CAMOVR(t, C, v3);
  lens.set(lo); const r = T.finish(t, C, { mood, inside, HL, shake, bloom: 0.3 }); cut.update(t); return r;
};
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;

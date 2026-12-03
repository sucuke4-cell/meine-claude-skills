// pets1 "In This Town, Pets Can Talk… But Only on Christmas Eve" — batch 2026-12-03, story 1. humor: strong, emotional ending. No badge.
// Locations: Bellmere snowy street + clock tower (x 0, night) · Toby's living room with fireplace + Christmas tree (x 2600) · Mrs. Fig's kitchen (x 5200)
// Skill pass (MANDATORY): background → makeWorld({snow}) + horizonRing + treePine + building row + nightSky (big-worlds, mood-skies);
//   life → snowfall, chimney smoke, birds… no: owls at night → motes (snow glitter), smoke, livingWindows, bunting (fairy lights) (living-worlds);
//   surfaces → TEX / grassTufts-free snow ground with footprints (fine-details, cinematic-lens footprints); interiors → buildRoom('living'/'kitchen')
//   + Christmas tree, stockings (interiors); pets → pet_kit talking pets with human lips from visemes (creature-craft + lip-sync);
//   people → body-motion bodyLife/talkBeats/reactTo + acting lookAt/flinch; comedy → storytime-comedy reaction close-ups + silence, impact-fx
//   freezeFrame on Mom's cookie, motion-presets stickers; emotion → cinematic-lens DOF on Barnaby + the hug, music drop; ending → comeback-engine end card.
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { v3, mat, makeSky, treePine, building, contactShadow, canvasTex } from '../../shared/world_kit.js';
import { horizonRing, nightSky } from '../../shared/sky_kit.js';
import { makeWorld } from '../../shared/city_kit.js';
import { TEX, rbox, table, signboard } from '../../shared/prop_kit.js';
import { smoke, bunting, motes, livingWindows, updateAll } from '../../shared/life_kit.js';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { buildRoom } from '../../shared/room_kit.js';
import { streetLamp } from '../../shared/interior_kit.js';
import { rimShade } from '../../shared/light_kit.js';
import { lookAt, flinch, listen } from '../../shared/acting_kit.js';
import { E, clamp, lerp } from '../../shared/motion_kit.js';
import { cuts } from '../../shared/cut_kit.js';
import { frameOn } from '../../shared/frame_kit.js';
import { bodyLife, talkBeats, reactTo } from '../../shared/body_kit.js';
import { addLens, footprints } from '../../shared/lens_kit.js';
import { endCard } from '../../shared/comeback_kit.js';
import { freezeFrame, flashes, useCanvas } from '../../shared/impact_fx.js';
import { talkingDog, talkingParrot, talkingFish, talkingHamster, visMouth } from '../../shared/pet_kit.js';
import { setupStage, storyTools, roleHL } from '../../shared/story_kit.js';
const VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur;
const stage = await setupStage(TL, { far: 4000 }); const { scene, camera } = stage; useCanvas(stage.renderer.domElement);
const sky = makeSky(0x0a1430, 0x2a3a6a, 3000); scene.add(sky); stage.sky = sky; scene.fog = new THREE.Fog(0x2a3658, 60, 700);
const ns = nightSky({ seed: 12, moonAz: -0.5, moonEl: 0.45, moonSize: 1.4 }); scene.add(ns);
const txt = (w, h, draw) => { const t = canvasTex(w, h, draw); t.colorSpace = THREE.SRGBColorSpace; return t; };
const hash = i => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
function fallField(count, w, h, color, size, speed) {   // snowfall, deterministic in t (from holle1)
  const geo = new THREE.BufferGeometry(); const pos = new Float32Array(count * 3); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const p = new THREE.Points(geo, new THREE.PointsMaterial({ color, size, transparent: true, opacity: 0.95, depthWrite: false }));
  p.userData.update = t => { for (let i = 0; i < count; i++) { const a = hash(i + 1), b = hash(i * 3 + 2), c = hash(i * 7 + 5); const y = ((b * h - t * speed * (0.7 + c * 0.6)) % h + h) % h;
    pos[i * 3] = (a - 0.5) * w + Math.sin(t * 1.3 + i) * 0.2; pos[i * 3 + 1] = y; pos[i * 3 + 2] = (c - 0.5) * w; } geo.attributes.position.needsUpdate = true; };
  p.frustumCulled = false; p.userData.noBlock = true; p.userData.noGuard = true; scene.add(p); return p; }

// ================= BELLMERE STREET (x 0, night, snow) =================
const town = makeWorld({ center: v3(0, 0, -20), radius: 170, style: 'town', seed: 77, snow: true, clear: [{ x: 0, z: -12, r: 34 }] }); scene.add(town.group); town.setNight(1);
scene.add(horizonRing({ center: v3(0, 0, -20), radius: 330, kind: 'hills', color: 0xc8d4e4, fogColor: 0x2a3658, seed: 5 }));
const snowTex = txt(512, 512, (c, W, H) => { c.fillStyle = '#eef3fa'; c.fillRect(0, 0, W, H); for (let i = 0; i < 9000; i++) { const a = hash(i), b = hash(i * 3 + 1), k = hash(i * 7 + 2); c.fillStyle = k < 0.5 ? `rgba(150,170,205,${0.05 + k * 0.08})` : `rgba(255,255,255,${0.3 + k * 0.4})`; c.fillRect(a * W, b * H, 1 + k * 3, 1 + k * 2); }
  for (let i = 0; i < 40; i++) { const g = c.createRadialGradient(hash(i + 50) * W, hash(i + 90) * H, 2, hash(i + 50) * W, hash(i + 90) * H, 30 + hash(i) * 50); g.addColorStop(0, 'rgba(170,190,220,0.12)'); g.addColorStop(1, 'rgba(170,190,220,0)'); c.fillStyle = g; c.fillRect(0, 0, W, H); } }); snowTex.wrapS = snowTex.wrapT = THREE.RepeatWrapping; snowTex.repeat.set(8, 6);
const snowGround = new THREE.Mesh(new THREE.PlaneGeometry(120, 80), new THREE.MeshStandardMaterial({ color: 0xb8c4da, roughness: 0.95, map: snowTex }));
snowGround.rotation.x = -Math.PI / 2; snowGround.position.set(0, 0.02, -10); snowGround.receiveShadow = true; snowGround.name = 'ok:snow'; scene.add(snowGround);
const HOUSES = [[-16, 0xd85a4a, 0x3a3a4a], [-5, 0x6aa0d8, 0x4a3a3a], [6, 0xf2d08a, 0x5a3a2a], [17, 0x8ac08a, 0x3a3a4a]];
const winMats = [];
const houses = HOUSES.map(([x, w, r], i) => { const h = building({ w: 9, h: 5.4, d: 7, wallColor: w, roofColor: 0xeef2f8, wall: i % 2 ? 'brick' : 'plaster', windowRows: 2, windowCols: 3, lit: 1, doorSide: 1, chimney: true, seed: 50 + i });
  h.position.set(x, 0, -18); scene.add(h); h.traverse(o => { if (o.isMesh && o.material && o.material.emissive && o.material.emissiveIntensity > 0) winMats.push(o.material); }); return h; });
const winLife = livingWindows(winMats, 3); scene.add(winLife);
// fairy lights along every house front
const lightsA = HOUSES.map(([x], i) => bunting(v3(x - 4.4, 5.0, -14.4), v3(x + 4.4, 5.0, -14.4), { count: 18, sag: 0.5, colors: [0xff3a3a, 0x3aff6a, 0xffd23a, 0x3aa0ff] }));
lightsA.forEach(b => { b.traverse(o => { if (o.isMesh && o.material) { o.material = o.material.clone(); o.material.emissive = o.material.color.clone(); o.material.emissiveIntensity = 1.4; } }); scene.add(b); });
for (const [x, z, s] of [[-28, -8, 1], [27, -10, 2], [-34, -26, 3], [33, -28, 4], [12, -4, 5]]) { const tr = treePine(s, 1.3); tr.position.set(x, 0, z); scene.add(tr); }
const lamps = [-11, 0, 11].map(x => { const l = streetLamp(); l.position.set(x, 0, -11.5); scene.add(l); return l; });
// the clock tower (shows PET HOUR) on the square behind the street
const tower = new THREE.Group(); tower.position.set(0, 0, -40); scene.add(tower);
{ const stone = new THREE.MeshStandardMaterial({ map: TEX.stoneWall ? TEX.stoneWall(0xb8b0a0, 4, 1, 3) : null, color: 0xb8b0a0, roughness: 0.9 });
  const b = rbox(5, 20, 5, 0.1, stone); b.position.y = 10; tower.add(b); const top = new THREE.Mesh(new THREE.ConeGeometry(4.2, 6, 4), mat(0xeef2f8)); top.rotation.y = Math.PI / 4; top.position.y = 23; tower.add(top);
  const faceT = txt(512, 512, (c, W, H) => { c.fillStyle = '#fff6dc'; c.beginPath(); c.arc(W / 2, H / 2, 240, 0, 7); c.fill(); c.lineWidth = 18; c.strokeStyle = '#3a2a1a'; c.stroke(); c.fillStyle = '#3a2a1a'; c.font = 'bold 54px Georgia'; c.textAlign = 'center'; c.textBaseline = 'middle';
    for (let i = 1; i <= 12; i++) { const a = i / 12 * Math.PI * 2; c.fillText(['I','II','III','IV','V','VI','VII','VIII','IX','X','XI','XII'][i - 1], W / 2 + Math.sin(a) * 190, H / 2 - Math.cos(a) * 190); } c.font = 'bold 40px Georgia'; c.fillStyle = '#c0302a'; c.fillText('PET HOUR', W / 2, H / 2 + 95); });
  const face = new THREE.Mesh(new THREE.CircleGeometry(2.1, 48), new THREE.MeshStandardMaterial({ map: faceT, emissive: 0xffe8b0, emissiveMap: faceT, emissiveIntensity: 0.55 })); face.position.set(0, 16, 2.52); tower.add(face); }
const hand = (len, w, c, z = 2.6) => { const g = new THREE.Group(); const m = new THREE.Mesh(new THREE.BoxGeometry(w, len, 0.06), mat(c)); m.position.y = len / 2; g.add(m); g.position.set(0, 16, z); tower.add(g); return g; };
const hourH = hand(1.2, 0.18, 0x2a1a10, 2.6), minH = hand(1.8, 0.12, 0x2a1a10, 2.68);   // different z: at midnight they overlap (z-fighting)
const snow = fallField(2600, 70, 26, 0xffffff, 0.14, 1.1); snow.position.set(0, 0, -10);
const glitter = motes(160, { x0: -14, x1: 14, y0: 0.3, y1: 4, z0: -16, z1: 4 }, 0xdfefff, 0.05, 4); scene.add(glitter);
const chimneys = houses.map(h => smoke(h.localToWorld(v3(-3, 6.6, -1.5)), { height: 5 })); chimneys.forEach(s => scene.add(s));
const prints = footprints(scene, [v3(-3, 0, 2), v3(-2.6, 0, 0), v3(-2.2, 0, -2), v3(-1.6, 0, -4), v3(-1.2, 0, -6), v3(-0.8, 0, -8)], { color: 0xb8c4d8 });
// Rocket's yard: fence + a squirrel (scene 9)
const fenceG = new THREE.Group(); for (let i = 0; i < 9; i++) { const p = rbox(0.18, 1.2, 0.1, 0.03, mat(0xf4f0e8)); p.position.set(9 + i * 0.5, 0.6, -9); fenceG.add(p); } { const r = rbox(4.6, 0.12, 0.08, 0.02, mat(0xf4f0e8)); r.position.set(11, 0.95, -9); fenceG.add(r); } scene.add(fenceG);
const squirrel = new THREE.Group(); { const fur = mat(0x8a5a32); const b = rbox(0.22, 0.26, 0.3, 0.06, fur); b.position.y = 0.15; squirrel.add(b); const hd = rbox(0.18, 0.18, 0.18, 0.05, fur); hd.position.set(0, 0.36, 0.12); squirrel.add(hd);
  const tl = rbox(0.16, 0.45, 0.14, 0.06, mat(0xa86a3a)); tl.position.set(0, 0.35, -0.18); tl.rotation.x = -0.3; squirrel.add(tl); for (const s of [-1, 1]) { const e = rbox(0.04, 0.05, 0.02, 0.01, mat(0x111111)); e.position.set(s * 0.05, 0.4, 0.215); squirrel.add(e); } }
squirrel.position.set(12.5, 1.0, -9); scene.add(squirrel);
const life = [snow, glitter, winLife, ...chimneys];

// ================= TOBY'S LIVING ROOM (x 2600) =================
const LX = 2600; const living = buildRoom('living', { w: 12, d: 10, h: 5.2, seed: 9, wall: 0xe8d6b8 }); living.group.position.set(LX, 0, 0); scene.add(living.group);
if (living.group.userData.windowGlass) living.group.userData.windowGlass.material.color.set(0x1a2850);
living.group.children.forEach(o => { const p = o.position; if ((Math.abs(p.x) < 0.01 && Math.abs(p.z - 0.5) < 0.01) || (Math.abs(Math.abs(p.x) - 1.8) < 0.01 && Math.abs(p.z - 0.8) < 0.01)) o.visible = false; });   // coffee table + chairs out: they stood in front of Toby
const xtree = new THREE.Group(); { const g2 = mat(0x2a6a3a, { roughness: 0.8 }); for (let i = 0; i < 4; i++) { const c = new THREE.Mesh(new THREE.ConeGeometry(1.3 - i * 0.28, 1.4, 10), g2); c.position.y = 1.0 + i * 0.75; c.castShadow = true; xtree.add(c); }
  const st = new THREE.Mesh(new THREE.OctahedronGeometry(0.22), new THREE.MeshStandardMaterial({ color: 0xffd23a, emissive: 0xffc020, emissiveIntensity: 1.5 })); st.position.y = 4.0; xtree.add(st);
  const trunk = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.18, 0.5, 8), mat(0x5a3a20)); trunk.position.y = 0.25; xtree.add(trunk);
  for (let i = 0; i < 46; i++) { const a = i * 2.4, y = 0.6 + hash(i) * 2.9, r = (1.3 - (y - 0.6) * 0.36) * 0.92; const b = new THREE.Mesh(new THREE.SphereGeometry(0.06, 8, 6), new THREE.MeshStandardMaterial({ color: [0xff3a3a, 0xffd23a, 0x3aa0ff, 0xff8ad0][i % 4], emissive: [0xff3a3a, 0xffd23a, 0x3aa0ff, 0xff8ad0][i % 4], emissiveIntensity: 1.2 }));
    b.position.set(Math.cos(a) * r, y, Math.sin(a) * r); xtree.add(b); }
  for (const [x, z, c] of [[0.6, 0.7, 0xd83a3a], [-0.5, 0.8, 0x3a7ad8], [0.1, 1.1, 0x3ab05a]]) { const p = rbox(0.45, 0.35, 0.45, 0.03, mat(c)); p.position.set(x, 0.18, z); xtree.add(p); const rb = rbox(0.47, 0.08, 0.08, 0.01, mat(0xffd23a)); rb.position.set(x, 0.36, z); xtree.add(rb); } }
xtree.position.set(LX + 4.0, 0, -2.6); scene.add(xtree); const treeLight = new THREE.PointLight(0xffb070, 2.2, 8, 1.6); treeLight.position.set(LX + 4.0, 2.2, -1.5); scene.add(treeLight);
const stockings = [-0.6, 0, 0.6].map((x, i) => { const s = rbox(0.22, 0.4, 0.1, 0.04, mat([0xd83a3a, 0x3a8a4a, 0xd83a3a][i])); s.position.set(LX + x, 2.45, -4.45); scene.add(s); return s; });
const sideTable = table({ w: 1.0, d: 0.7, h: 0.75 }); sideTable.position.set(LX - 3.6, 0, -1.6); scene.add(sideTable);
const hamTable = table({ w: 1.1, d: 0.7, h: 0.75 }); hamTable.position.set(LX + 4.4, 0, 1.6); scene.add(hamTable);
const dogBed = new THREE.Mesh(new THREE.TorusGeometry(0.62, 0.2, 10, 24), mat(0x8a3a3a, { roughness: 1 })); dogBed.rotation.x = -Math.PI / 2; dogBed.scale.set(1.2, 1, 1); dogBed.position.set(LX + 1.5, 0.12, -2.6); scene.add(dogBed);
const bedPad = new THREE.Mesh(new THREE.CircleGeometry(0.62, 24), mat(0xd8c8a8)); bedPad.rotation.x = -Math.PI / 2; bedPad.scale.set(1.2, 1, 1); bedPad.position.set(LX + 1.5, 0.08, -2.6); scene.add(bedPad);
const collarProp = new THREE.Mesh(new THREE.TorusGeometry(0.17, 0.035, 8, 20), mat(0xd8304a)); collarProp.rotation.x = -Math.PI / 2; scene.add(collarProp);
const windowSeat = rbox(2.2, 0.7, 1.1, 0.06, mat(0x7a5a8a)); windowSeat.position.set(LX - 5.3, 0.35, -2.0); scene.add(windowSeat);
const outSnow = fallField(500, 8, 6, 0xffffff, 0.06, 0.6); outSnow.position.set(LX - 7.5, 0, -2);   // snow seen through the window
const cookie = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 0.03, 16), mat(0xc8843a)); cookie.rotation.x = Math.PI / 2; scene.add(cookie);
const listPaper = new THREE.Mesh(new THREE.PlaneGeometry(0.35, 0.45), new THREE.MeshStandardMaterial({ side: THREE.DoubleSide, map: txt(200, 260, (c, W, H) => { c.fillStyle = '#fffbea'; c.fillRect(0, 0, W, H); c.strokeStyle = '#9ab'; for (let y = 40; y < H; y += 30) { c.beginPath(); c.moveTo(0, y); c.lineTo(W, y); c.stroke(); } c.fillStyle = '#c0302a'; c.font = 'bold 28px Comic Sans MS'; c.fillText('BARNABY', 30, 32); c.fillStyle = '#334'; c.font = '22px Comic Sans MS'; c.fillText('1. bacon?', 14, 66); c.fillText('2. mailman?', 14, 96); c.fillText('3. squirrels?', 14, 126); }) }));
scene.add(listPaper);
const inLife = [motes(60, { x0: LX - 5, x1: LX + 5, y0: 0.4, y1: 3.6, z0: -4, z1: 3 }, 0xffe0b0, 0.035, 8), outSnow];
// ================= MRS. FIG'S KITCHEN (x 5200) =================
const KX = 5200; const kitchen = buildRoom('kitchen', { w: 10, d: 8, h: 4.6, seed: 4, wall: 0xd8e8d0 }); kitchen.group.position.set(KX, 0, 0); scene.add(kitchen.group);
if (kitchen.group.userData.windowGlass) kitchen.group.userData.windowGlass.material.color.set(0x1a2850);
const foodBowl = new THREE.Group(); { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.15, 0.1, 18), mat(0xd8a0c0, { roughness: 0.4 })); foodBowl.add(b); const f = new THREE.Mesh(new THREE.CylinderGeometry(0.17, 0.17, 0.02, 18), mat(0x8a5a3a)); f.position.y = 0.05; foodBowl.add(f);
  const lbl = new THREE.Mesh(new THREE.PlaneGeometry(0.3, 0.08), new THREE.MeshBasicMaterial({ map: txt(200, 50, (c, W, H) => { c.fillStyle = '#d8a0c0'; c.fillRect(0, 0, W, H); c.fillStyle = '#fff'; c.font = 'bold 34px Arial'; c.textAlign = 'center'; c.fillText('DUCHESS', W / 2, 37); }) })); lbl.position.set(0, 0, 0.2); foodBowl.add(lbl); }
foodBowl.position.set(KX + 0.55, 1.3, 0.05); scene.add(foodBowl);
const kLife = [motes(40, { x0: KX - 4, x1: KX + 4, y0: 0.4, y1: 3.2, z0: -3, z1: 3 }, 0xfff0d0, 0.035, 6)];

// ================= CAST =================
const mk = (name, o) => { const a = makeBlockAvatar({ shoes: 0x2a2a2a, elbows: true, ...o }); a.name = name; a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x * 0.5)); scene.add(a); rimShade(a); return a; };
const toby = mk('Toby', { seed: 11, scale: 0.32, skin: 0xf2d0b0, shirt: 'tee', color: 0xc8302a, sleeve: 0xc8302a, stripe: 0xf4f0e8, pants: 0x3a4a6a, hair: { style: 'curly', color: 0x6a3a1a }, freckles: true, face: {} });
const mom = mk('Mom', { seed: 12, scale: 0.42, skin: 0xf0d0b8, shirt: 'tee', color: 0x3a8a6a, sleeve: 0x3a8a6a, pants: 0x2a2a3a, hair: { style: 'bun', color: 0x6a3a1a }, lashes: true, face: {} });
const gramps = mk('Grandpa Walt', { seed: 13, scale: 0.43, skin: 0xeccab0, shirt: 'coat', color: 0x8a6a4a, sleeve: 0x8a6a4a, pants: 0x4a4a52, hair: { style: 'slick', color: 0xd8d8d8 }, glasses: 'round', face: { mustache: 0x111111 } });
const fig = mk('Mrs. Fig', { seed: 14, scale: 0.42, skin: 0xd8a880, shirt: 'tee', color: 0xd88ab8, sleeve: 0xd88ab8, pants: 0x4a3a5a, hair: { style: 'curly', color: 0xd8d8e0 }, glasses: 'square', apron: 0xf4e8f0, lashes: true, face: {} });
const barnaby = talkingDog({ seed: 3, old: true, color: 0xd8a050, collar: 0xd8304a }); barnaby.name = 'Barnaby'; barnaby.scale.setScalar(1.05); scene.add(barnaby);
const duchess = talkingDog({ seed: 5, cat: true, fat: true, color: 0xf6f2ec, collar: 0x8a3ad8 }); duchess.name = 'Duchess'; duchess.scale.setScalar(0.95); scene.add(duchess);
const rocket = talkingDog({ seed: 7, color: 0x6a5a52, belly: 0xf4f0e8, collar: 0x3ab0ff }); rocket.name = 'Rocket'; rocket.scale.setScalar(0.9); scene.add(rocket);
const pickles = talkingParrot({ seed: 2 }); pickles.name = 'Captain Pickles'; pickles.scale.setScalar(0.72); scene.add(pickles);
const fish = talkingFish({ seed: 3 }); fish.name = 'goldfish'; fish.scale.setScalar(0.9); scene.add(fish);
const hamster = talkingHamster({ seed: 4 }); hamster.name = 'hamster'; hamster.scale.setScalar(0.85); scene.add(hamster);
const crowd = [0, 1, 2, 3, 4].map(i => mk('Neighbour ' + i, { seed: 30 + i, scale: 0.36 + (i % 2) * 0.05, skin: [0xf2d0b0, 0xc8946a, 0x8a5a3a, 0xf0d0b8, 0xe0b890][i], shirt: 'puffer', color: [0x3a6ad8, 0xd85a3a, 0x8a3ad8, 0x3ab07a, 0xd8b03a][i], sleeve: [0x3a6ad8, 0xd85a3a, 0x8a3ad8, 0x3ab07a, 0xd8b03a][i], pants: 0x2a2a3a, hat: 'beanie', hatColor: [0xffffff, 0x3a3a3a, 0xd83a3a, 0xf4f0e8, 0x2a6ad8][i], face: {} }));
const cards = crowd.map(() => { const c = new THREE.Mesh(new THREE.PlaneGeometry(0.32, 0.22), new THREE.MeshStandardMaterial({ color: 0xfffbea, side: THREE.DoubleSide })); scene.add(c); return c; });
const crowdPets = [0, 1, 2].map(i => { const d = talkingDog({ seed: 40 + i, cat: i === 1, color: [0xb88a5a, 0x6a6a72, 0xf4f0e8][i] }); d.scale.setScalar(0.8); scene.add(d); return d; });
const PETS = [barnaby, duchess, rocket, pickles, fish, hamster, ...crowdPets];
const lens = addLens(stage);
const end = endCard({ t0: vs('you') + 0.4, teaser: 'Comment what YOUR pet would say 🐾', cta: 'FOLLOW', share: 'More In This Town stories every week' });
const T = storyTools(stage, TL, { T: [toby], M: [mom], G: [gramps], W: [fig] }); const { put, act, headP, topP } = T;
const HL = roleHL({ gold: /barnaby|toby/i, key: /christmas|hour|talk|pets?/i, red: /insult|butt|squirrel|forgot|tired|won't/i, green: /thank|world|about/i });
const CUTS = [['whip', vs('rule') - 0.08], ['dip', vs('wait') - 0.15, { half: 0.18 }], ['whip', vs('toby') - 0.08], ['zoomBlur', vs('funny') - 0.06], ['whip', vs('bell') - 0.08], ['flash', ve('bell') + 0.25, { half: 0.12 }],
  ['whip', vs('insult') - 0.08], ['zoomBlur', vs('pillow') + 1.6], ['whip', vs('duchess') - 0.06], ['whip', vs('dyes') - 0.08], ['zoomBlur', vs('pickles') - 0.06], ['whip', vs('cookies') - 0.06], ['zoomBlur', ve('cookies') + 0.05],
  ['whip', vs('important') - 0.08], ['zoomBlur', vs('forgot') - 0.06], ['whip', vs('three') - 0.08], ['zoomBlur', vs('going') - 0.06], ['whip', vs('love') - 0.08], ['whip', vs('love') + 2.2, { dir: -1 }], ['whip', vs('turn') - 0.08],
  ['dip', vs('window') - 0.25, { half: 0.3 }]];
const cut = cuts(stage.renderer.domElement, CUTS);
// ================= helpers =================
const face = (av, up = 0.55, down = 0.9) => [headP(av).add(v3(0, up * av.scale.x / 0.4, 0)), headP(av).add(v3(0, -down * av.scale.x / 0.4, 0))];
const pts = (...avs) => avs.flatMap(a => [a.position.clone(), topP(a)]);
const mix = (...ps) => ps.reduce((a, p) => { for (const k in p) a[k] = (a[k] || 0) + (p[k] || 0); return a; }, {});
const cam = (av, o = {}) => frameOn(face(av, o.up ?? 0.7, o.down ?? 1.5), { dir: (o.dir ?? 0) + av.rotation.y, elev: o.elev ?? 0.05, fov: o.fov ?? 38, pad: o.pad ?? 1.4 });
const petFace = p => { const m = p.userData.mouthP(); const s = p.scale.x; return [m.clone().add(v3(0, 0.32 * s, 0)), m.clone().add(v3(0, -0.22 * s, 0))]; };
// explicit close-ups (pets1 lesson: frameOn around a tiny pet face pads the box to ~1 m → the pet came out tiny in a wide shot)
const petCam = (p, o = {}) => { const m = p.userData.mouthP(), s = p.scale.x, yaw = p.rotation.y + (o.dir ?? 0), d = (o.d ?? 2.6) * s; return { cam: m.clone().add(v3(Math.sin(yaw) * d, (o.h ?? 0.22) * s, Math.cos(yaw) * d)), look: m.clone().add(v3(0, (o.ly ?? 0.1) * s, 0)), fov: o.fov ?? 36, raw: true }; };
const cuCam = (av, o = {}) => { const h = headP(av), k = av.scale.x / 0.4, yaw = av.rotation.y + (o.dir ?? 0), d = (o.d ?? 4.6) * k; return { cam: h.clone().add(v3(Math.sin(yaw) * d, (o.h ?? 0.15) * k, Math.cos(yaw) * d)), look: h.clone().add(v3(0, (o.ly ?? -0.45) * k, 0)), fov: o.fov ?? 36, raw: true }; };
const STICK = (id, text, t0, o = {}) => T.S(id, text, null, t0, { x: o.x ?? 540, y: o.y ?? 450, dur: o.dur ?? 1.3, size: o.size ?? 82, color: o.color ?? '#ffd24a', rot: o.rot ?? -5, anim: 'auto' });
const speak = (keys, t, extra = {}) => ({ ...visMouth(stage.visemes, VO, keys, t), ...extra });
const hideAll = () => { [toby, mom, gramps, fig, ...crowd, ...PETS, cookie, listPaper, collarProp, ...cards].forEach(a => { a.visible = false; a.rotation.set(0, 0, 0); }); };
const pet = (p, x, z, ry, y = 0) => { p.visible = true; p.position.set(x, y, z); p.rotation.set(0, ry, 0); return p; };
const TOBY_KNEEL = { legL: -1.5, legR: -1.5 };   // sits on the rug in front of the fire
const BX = LX + 1.5, BZ = -2.6;                  // Barnaby's bed by the fire
const holdIn = (obj, av, side = 'R', off = v3(0, 0, 0.25)) => { const P = av.userData.P; const arm = side === 'R' ? P.armR : P.armL; arm.updateMatrixWorld(true); const p = arm.localToWorld(v3(0, -2.0, 0.4)); obj.position.copy(p).add(off.clone().multiplyScalar(av.scale.x / 0.4)); obj.visible = true; };

window.renderAt = function (t) {
  T.begin(t); hideAll(); end.update(t); living.update(t); kitchen.update && kitchen.update(t); winLife.userData.update && winLife.userData.update(t);
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1];
  let C, mood = 'night', lo = { t, grain: 0.035, ca: 0.25 }, kin = null, shake = null, inside = false, night = 1, where = 'street';
  // clock: 11:58:30 at the start of scene 4 → 12:00 on the bell
  const mins = 23 * 60 + 58.6 + clamp((t - vs('bell')) / (ve('bell') + 0.2 - vs('bell'))) * 1.4 + (t > ve('bell') ? (t - ve('bell')) / 60 : 0);
  minH.rotation.z = -(mins % 60) / 60 * Math.PI * 2; hourH.rotation.z = -((mins / 60) % 12) / 12 * Math.PI * 2;
  const lineOf = keys => Object.fromEntries(keys.map(k => [k, VO[k]]));
  const SQ0 = (TL.captions.find(c => /SQUIRREL/i.test(c.text) && c.start > vs('love')) || { start: vs('love') + 1.8 }).start - 0.08;   // cut to the squirrel ON the word
  const tobyLine = Object.values(VO).find(v => v.spk === 'T' && t >= v.start && t < v.start + v.dur);
  switch (sc.id) {
    case 1: { // HOOK: Rocket in the snow looks into the lens, lips: "Finally." → wide over the snowy street
      pet(rocket, 4.0, -4.0, -0.35); rocket.userData.pose(t, speak(['finally'], t, { mode: 'sit', headX: -0.05, wag: 1, smile: 0.3 }));
      if (t < vs('rule') - 0.08) { C = petCam(rocket, { dir: 0.0, fov: 34, d: 2.4 }); lo.focusOn = rocket.userData.mouthP(); }
      else { const u = clamp((t - vs('rule')) / 3.4); C = { cam: v3(lerp(-1, 2, u), lerp(2.2, 5.5, E.inOut(u)), lerp(9, 12, u)), look: v3(0, lerp(2, 6, E.inOut(u)), -28), fov: 50, raw: true };
        STICK('ce', '🎄 CHRISTMAS EVE 🎄', vs('rule') + 2.2, { color: '#ffffff', size: 70, dur: 1.6, y: 380 }); }
      break; }
    case 2: { // everyone waits; people practise their questions on cards, pets beside them; clock tower behind
      crowd.forEach((a, i) => { const x = -6 + i * 3, z = -6 - (i % 2) * 1.6; put(a, x, z, (i - 2) * -0.15, 0); act(a, ['beam', 'worried', 'grin', 'confused', 'beam'][i], mix(bodyLife(t, 30 + i), talkBeats(t, { start: sc.start + 0.4 + i * 0.5, dur: 1.2, text: 'do you love me' }), { armRx: -1.3, elbowRx: -0.9, headX: 0.25 }), 0.5);
        holdIn(cards[i], a, 'R', v3(0, 0.25, 0.3)); cards[i].lookAt(camera.position); });
      crowdPets.forEach((p, i) => { pet(p, -4.6 + i * 4.4, -4.6, 0.1 * (i - 1)); p.userData.pose(t, { mode: 'sit', headX: -0.3, wag: 0.4 }); });
      const u = clamp((t - sc.start) / (sc.end - sc.start)); C = { cam: v3(lerp(3, -2, u), 2.6, 7.5), look: v3(0, lerp(2.0, 3.2, u), -14), fov: 48, raw: true };
      STICK('q1', '“Do you love me?”', vs('wait') + 1.6, { color: '#ffffff', size: 56, x: 330, y: 560, rot: -6, dur: 1.4 }); STICK('q2', '“Where is my sock?”', vs('wait') + 2.2, { color: '#ffd24a', size: 56, x: 740, y: 700, rot: 5, dur: 1.2 });
      break; }
    case 3: { // Toby has waited all year: on the rug with his list, Barnaby asleep in his bed by the fire
      where = 'living'; pet(barnaby, BX, BZ, -0.6); barnaby.userData.pose(t, { mode: 'lie', sleepy: 1, wag: 0.1, headX: 0.1 });
      put(toby, LX - 0.3, -1.0, 0.7, -0.62); act(toby, t > vs('funny') ? 'beam' : 'grin', mix(TOBY_KNEEL, bodyLife(t, 11), talkBeats(t, VO.funny), { armRx: -0.7, elbowRx: -0.5, armRz: 0.35 }, t > vs('funny') + 1.0 ? lookAt(toby, barnaby.position.clone().add(v3(0, 0.6, 0))) : {}), 0.8);
      holdIn(listPaper, toby, 'R', v3(0.1, -0.15, 0.3)); listPaper.lookAt(camera.position); listPaper.scale.x = -1;
      if (t < vs('funny') - 0.06) C = frameOn([...pts(toby), barnaby.position.clone().add(v3(0, 0.8, 0))], { dir: 0.5, elev: 0.1, fov: 44, pad: 1.3 });
      else { C = cuCam(toby, { dir: 0.3, d: 5.0 }); lo.focusOn = headP(toby); STICK('lst', '1. BACON?  2. MAILMAN = EVIL?', vs('funny') + 0.8, { color: '#ffffff', size: 48, y: 420, dur: 2.0 }); }
      break; }
    case 4: { // 11:59 … the bell (the clock tower in the snow) → flash
      const u = clamp((t - sc.start) / (sc.end - sc.start)); C = { cam: v3(0, lerp(10, 14, E.inOut(u)), -24 + u * 4), look: v3(0, 16, -37.4), fov: lerp(40, 30, E.inOut(u)), raw: true };
      if (t > ve('bell') - 0.1) shake = v3(Math.sin(t * 50), Math.cos(t * 43), 0).multiplyScalar(0.06 * Math.exp(-(t - ve('bell')) * 3));
      STICK('t1159', '11:59 PM', vs('bell') + 0.2, { color: '#ffffff', size: 90, y: 380, dur: 1.1 }); STICK('ph', '🔔 PET HOUR 🔔', ve('bell') + 0.3, { color: '#ffd24a', size: 92, y: 380, dur: 1.2 });
      break; }
    case 5: { // Duchess in Mrs. Fig's kitchen: "This food is an insult." "Also, I sleep on your pillow… With my butt." → "DUCHESS!"
      where = 'kitchen'; pet(duchess, KX - 0.05, 0.0, 0.25, 1.25); duchess.userData.pose(t, speak(['insult', 'pillow'], t, { mode: 'sit', angry: t < vs('pillow') ? 0.8 : 0, smile: t > vs('pillow') + 1.4 ? 0.8 : 0, headY: t > ve('pillow') ? -0.5 : 0, sleepy: t < vs('pillow') ? 0.45 : 0.2 }));
      put(fig, KX + 1.9, 1.6, -0.9, 0); act(fig, t > vs('duchess') - 0.1 ? 'angry' : t > vs('pillow') + 1.2 ? 'surprise' : 'confused', mix(bodyLife(t, 14), talkBeats(t, VO.duchess), lookAt(fig, duchess.userData.mouthP()), t > vs('duchess') ? { armLx: -1.8, armRx: -1.8, elbowLx: -0.4 } : {}, reactTo(t, vs('pillow') + 1.3, 'startle')), 0.6);
      if (t < vs('duchess') - 0.06) { C = petCam(duchess, { dir: 0.0, d: t > vs('pillow') + 1.6 ? 2.0 : 2.7 }); lo.focusOn = duchess.userData.mouthP(); if (t > vs('pillow') + 1.6) STICK('butt', 'WITH. MY. BUTT.', vs('pillow') + 1.9, { color: '#ff4a3a', size: 84, y: 430, dur: 1.4 }); }
      else { C = cuCam(fig, { dir: -0.2, d: 5.2 }); lo.focusOn = headP(fig); if (t < vs('duchess') + 0.4) shake = v3(Math.sin(t * 60), 0, 0).multiplyScalar(0.03); }
      inside = true; mood = 'golden'; night = 1; break; }
    case 6: { // Captain Pickles on his perch spills secrets → Grandpa covers his moustache → Mom freezes mid-bite
      where = 'living'; pet(pickles, LX - 2.4, 0.4, 0.4); pickles.userData.pose(t, speak(['dyes', 'cookies'], t, { flap: (t < ve('dyes') || (t > vs('cookies') && t < ve('cookies'))) ? 1 : 0, bob: 1 }));
      put(gramps, LX - 0.6, 1.0, -0.6, 0); act(gramps, t > vs('pickles') - 0.1 && t < vs('cookies') ? 'angry' : t > ve('dyes') ? 'scared' : 'beam', mix(bodyLife(t, 13), talkBeats(t, VO.pickles), t > ve('dyes') - 0.3 && t < vs('cookies') + 0.4 ? { armRx: -1.6, armRz: 0.3 } : {}, lookAt(gramps, pickles.userData.mouthP())), 0.6);
      put(mom, LX + 0.9, 1.3, -0.4, 0); const caught = t > vs('cookies') + 0.4; act(mom, caught ? 'scared' : 'beam', mix(bodyLife(t, 12), { armRx: -1.5, elbowRx: -1.3, armRz: 0.25 }, caught ? lookAt(mom, camera.position) : {}), caught ? 0 : 0.5);
      holdIn(cookie, mom, 'R', v3(0, 0.1, 0.2));
      if (t < ve('dyes') + 0.05) { C = petCam(pickles, { dir: 0.0, d: 2.6, ly: 0.0 }); lo.focusOn = pickles.userData.mouthP(); STICK('dye', 'DYED 😱', ve('dyes') - 0.3, { color: '#ff4a3a', size: 80, y: 420, dur: 0.9 }); }
      else if (t < vs('cookies') - 0.06) { C = cuCam(gramps, { dir: 0.25, d: 5.0 }); lo.focusOn = headP(gramps); }
      else if (t < ve('cookies') + 0.05) { C = petCam(pickles, { dir: -0.2, d: 1.9, ly: 0.0 }); lo.focusOn = pickles.userData.mouthP(); }
      else { C = cuCam(mom, { dir: 0.55, d: 4.8 }); lo.focusOn = headP(mom); STICK('cg', 'CAUGHT 🍪', ve('cookies') + 0.25, { color: '#ffd24a', size: 84, y: 430, dur: 1.0 }); }
      inside = true; mood = 'golden'; break; }
    case 7: { // the goldfish: "I had something really important to say…" — "…blub. Forgot."
      where = 'living'; pet(fish, LX - 3.6, -1.6, 0.35, 0.78); fish.userData.pose(t, speak(['important', 'forgot'], t, { still: true, face: 0 }));
      C = petCam(fish, { dir: -0.35, d: t > vs('forgot') ? 1.4 : 2.0, h: 0.1 }); lo.focusOn = fish.userData.mouthP();
      if (t > vs('forgot') + 0.4) STICK('fg', '🫧 FORGOT 🫧', vs('forgot') + 0.6, { color: '#7ad8ff', size: 80, y: 420, dur: 1.6 });
      inside = true; mood = 'golden'; break; }
    case 8: { // the hamster in his wheel: "Three years…" — "WHERE AM I GOING?!" (crash zoom)
      where = 'living'; pet(hamster, LX + 4.4, 1.6, -0.25, 0.78); hamster.userData.pose(t, speak(['three', 'going'], t, { run: t > vs('going') ? 1.6 : 1 }));
      const z = t > vs('going') ? 26 : 34; C = petCam(hamster, { dir: 0.25, d: t > vs('going') ? 1.3 : 2.1, h: 0.15, fov: z + 4 }); lo.focusOn = hamster.userData.mouthP();
      if (t > vs('three') + 1.0 && t < vs('going')) STICK('yr', 'DAY 1,095', vs('three') + 1.1, { color: '#ffffff', size: 70, y: 420, dur: 1.4 });
      if (t > vs('going')) shake = v3(Math.sin(t * 55), Math.cos(t * 47), 0).multiplyScalar(0.012);
      inside = true; mood = 'golden'; break; }
    case 9: { // Rocket in the snow: "I love you, I love you— SQUIRREL!" → whips his head to the fence → "…Sorry. I love you."
      pet(rocket, 9.6, -5.4, -0.2); const sq = t > SQ0 - 0.3 && t < vs('sorry') - 0.1;
      rocket.userData.pose(t, speak(['love', 'sorry'], t, { mode: sq ? 'stand' : 'sit', headY: sq ? 1.1 : 0, wag: sq ? 1.6 : 1, smile: sq ? 0 : 0.6 }));
      squirrel.position.y = 1.0 + Math.abs(Math.sin(t * 6)) * 0.08;
      if (t < SQ0) { C = petCam(rocket, { dir: 0.0, d: 2.4 }); lo.focusOn = rocket.userData.mouthP(); }
      else if (t < vs('sorry') - 0.08) { C = frameOn([squirrel.position.clone().add(v3(0, 0.5, 0)), squirrel.position.clone().add(v3(0, -0.2, 0))], { dir: -0.2, elev: 0.05, fov: 34, pad: 2.4 }); STICK('sq', 'SQUIRREL!', SQ0 + 0.1, { color: '#ff4a3a', size: 96, y: 430, dur: 1.0 }); }
      else { C = petCam(rocket, { dir: 0.25, d: 2.0 }); lo.focusOn = rocket.userData.mouthP(); }
      break; }
    case 10: { // Toby turns to Barnaby, grinning — Barnaby slowly gets up. "But Barnaby didn't tell a joke." (music drops)
      where = 'living'; const up = E.inOut(clamp((t - vs('joke') + 0.6) / 2.2));
      pet(barnaby, BX, BZ, -0.6); barnaby.userData.pose(t, { mode: up > 0.5 ? 'sit' : 'lie', sleepy: 1 - up * 0.6, sad: up * 0.5, wag: 0.1 });
      put(toby, LX + 0.2, -1.4, 0.75, -0.62); act(toby, t > vs('joke') + 0.5 ? 'worried' : 'laugh', mix(TOBY_KNEEL, bodyLife(t, 11), talkBeats(t, VO.turn), lookAt(toby, barnaby.position.clone().add(v3(0, 0.9, 0))), t < vs('joke') ? { armLx: -0.8, armRx: -0.8 } : {}), 0.7);
      if (t < vs('joke') - 0.08) C = cuCam(toby, { dir: 0.5, d: 5.0 });
      else { const u = clamp((t - vs('joke')) / 3); C = petCam(barnaby, { dir: 0.4, d: 4.0 - u * 0.9, h: 0.25, ly: 0.18 }); lo.focusOn = barnaby.userData.mouthP(); }
      inside = true; mood = 'golden'; break; }
    case 11: case 12: { // Barnaby speaks, slow and warm. Toby's face changes from smile → understanding → tears
      where = 'living'; pet(barnaby, BX, BZ, -0.6); const keys = ['walk', 'world', 'tired', 'next', 'about'];
      barnaby.userData.pose(t, speak(keys, t, { mode: 'sit', sad: t > vs('tired') - 0.2 && t < vs('about') ? 0.9 : 0.4, sleepy: t > vs('tired') && t < vs('next') ? 0.55 : 0.15, smile: t > vs('about') ? 0.7 : 0.2, wag: t > vs('about') ? 0.4 : 0.12, headX: 0.08 }));
      put(toby, LX + 0.2, -1.4, 0.75, -0.62); const tf = t < vs('world') ? 'beam' : t < vs('next') ? 'worried' : t < vs('about') + 0.5 ? 'cry' : 'sad';
      act(toby, tf, mix(TOBY_KNEEL, bodyLife(t, 11, { calm: 1 }), listen(t, 11, 0.6), lookAt(toby, barnaby.userData.mouthP())), 0.3);
      const bShot = () => C = petCam(barnaby, { dir: 0.4, d: 3.1, h: 0.2, ly: 0.18 });
      const tShot = () => { C = cuCam(toby, { dir: 0.25, d: 4.6 }); lo.focusOn = headP(toby); };
      const rs = [[vs('world') - 0.3, 'b'], [vs('world') - 0.05, 't'], [ve('world') + 0.1, 'b'], [vs('tired') - 0.1, 't'], [ve('tired') + 0.2, 'b'], [vs('next') + 1.0, 'b'], [ve('next') + 0.1, 'b'], [vs('about') - 0.1, 't'], [ve('about') + 0.1, 'b'], [99, 't']];
      const which = (rs.find(([e]) => t < e) || [0, 't'])[1];
      if (which === 'b') { bShot(); lo.focusOn = barnaby.userData.mouthP(); } else tShot();
      inside = true; mood = 'golden'; break; }
    case 13: { // the hug by the fire — then the whole town is quiet (wide street, windows, snow) — bell strikes one, a lick
      const lick = t > sc.end - 1.4;
      if (t < vs('quiet') + 2.4 || lick) { where = 'living'; inside = true; mood = 'golden';
        pet(barnaby, BX, BZ, -0.6); barnaby.userData.pose(t, { mode: 'sit', sleepy: 0.5, smile: 0.5, wag: 0.4, headX: lick ? 0.35 + Math.sin(t * 14) * 0.12 : 0.15, headY: lick ? 0.5 : 0.2 });
        put(toby, BX - 0.62, BZ + 0.32, Math.atan2(0.62, -0.32), -0.62); act(toby, lick ? 'laugh' : 'cry', mix(TOBY_KNEEL, { armLx: -1.7, armRx: -1.7, armLz: 0.25, armRz: -0.25, elbowLz: 0.9, elbowRz: -0.9, headZ: -0.25, headY: 0.3 }), 0.2);
        const u = clamp((t - sc.start) / 3); C = lick ? { cam: v3(BX - 0.1, 1.4, BZ + 3.6), look: v3(BX - 0.35, 0.9, BZ + 0.2), fov: 42, raw: true } : { cam: v3(BX + 0.6 - u * 0.4, 1.5, BZ + 3.8 - u * 0.5), look: v3(BX - 0.35, 0.85, BZ + 0.15), fov: 42, raw: true };
        lo.focusOn = barnaby.userData.mouthP(); if (lick) STICK('one', '1:00 AM', sc.end - 1.3, { color: '#ffffff', size: 60, y: 420, dur: 1.2 }); }
      else { const u = clamp((t - vs('quiet') - 2.4) / 2); C = { cam: v3(-2 + u, 3 + u * 1.5, 10), look: v3(0, 3, -18), fov: 46, raw: true }; }
      break; }
    case 14: { // next Christmas Eve: the empty dog bed with the collar, Toby on the window seat at midnight. "Just in case." → question + end card
      where = 'living'; inside = true; mood = 'whisper'; collarProp.visible = true; collarProp.position.set(BX, 0.14, BZ);
      put(toby, LX - 5.2, -2.0, -1.25, T.sitY(toby, 0.7)); act(toby, 'sad', mix(T.SIT, bodyLife(t, 11, { calm: 1 }), { headY: -0.3 }), 0.2);
      if (t < vs('case') - 0.1) { const u = clamp((t - sc.start) / 3); C = { cam: v3(BX + 0.8, 1.6 + u * 0.2, BZ + 3.4), look: v3(BX - 0.3, 0.3, BZ), fov: 42, raw: true }; lo.focusOn = collarProp.position.clone();
        STICK('ny', 'ONE YEAR LATER', vs('window') + 0.2, { color: '#ffffff', size: 64, y: 420, dur: 1.8 }); }
      else { C = frameOn([...pts(toby)], { dir: 1.8, elev: 0.06, fov: 42, pad: 1.6 }); }
      break; }
  }
  // per-location visibility + sky
  const out = where === 'street'; ns.visible = out; if (out) ns.userData.update(t, camera); snow.visible = out; glitter.visible = out; sky.visible = out;
  if (out) { updateAll(life, t); } else if (where === 'living') updateAll(inLife, t); else updateAll(kLife, t);
  outSnow.visible = where === 'living';
  // Mom's cookie: freeze frame on "CAUGHT"
  freezeFrame(t, ve('cookies') + 0.1, 0.9);
  flashes(t, [ve('bell') + 0.25]);
  if (!C) C = { cam: v3(0, 3, 10), look: v3(0, 2, -10), fov: 50, raw: true };
  if (window.COVER) { hideAll(); where = 'living'; inside = true; mood = 'golden'; pet(barnaby, BX, BZ, -0.6); barnaby.userData.pose(1.2, { mode: 'sit', open: 0.6, smile: 0.4, sad: 0.5 }); put(toby, BX - 0.75, BZ + 0.55, 1.0, -0.62); act(toby, 'cry', mix(TOBY_KNEEL, { armLx: -1.5, armRx: -1.5, elbowLx: -0.7, elbowRx: -0.7 }), 0.1); C = frameOn([...petFace(barnaby), headP(toby)], { dir: -0.2, elev: 0.04, fov: 38, pad: 1.5 }); }
  if (window.CAMOVR) C = window.CAMOVR(t, C, v3);
  lens.set(lo); const r = T.finish(t, C, { mood, inside, night, kin, HL, shake, bloom: inside ? 0.35 : 0.28 }); cut.update(t); return r;
};
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;

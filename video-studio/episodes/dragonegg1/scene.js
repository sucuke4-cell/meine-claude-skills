// "In Emberfall, Every Kid Gets a Dragon… Except Otto" — original story. humor: strong. Emberfall (mountain town under a volcano).
// Locations: market street + stables + race start (x 0) · forest under the volcano (x 700) · Otto's bedroom (x 2600)
// Skill pass (MANDATORY): background → makeWorld town + horizonRing mountains + volcano with lava + smoke (big-worlds, mood-skies);
//   life → birds, chimney smoke, bunting, leaves, fireflies/embers in the forest, flying dragons (living-worlds); surfaces → cobbles, grassTufts (fine-details);
//   interiors → buildRoom('bedroom'); dragons → dragon-motion (dragonMove) + creature-craft; people → body-motion (bodyLife/talkBeats/reactTo) + acting lookAt;
//   look → cinematic-lens (DOF close-ups, motion blur on flights, god rays, dust bursts); framing → auto-frame (frameOn); first 2 s → hook-lab (bright action on frame 0);
//   ending → comeback-engine end card (NO series badge — user rule); cuts → cut_kit.
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { v3, mat, makeSky, cloudField, treePine, treeRound, contactShadow } from '../../shared/world_kit.js';
import { horizonRing, treeWall } from '../../shared/sky_kit.js';
import { makeWorld } from '../../shared/city_kit.js';
import { TEX as DT, texMat, grassTufts } from '../../shared/detail_kit.js';
import { timberHouse, signboard, haystack, fence, lantern, rbox, bread, TEX } from '../../shared/prop_kit.js';
import { smoke, bunting, birds, leaves, motes, updateAll } from '../../shared/life_kit.js';
import { smokeColumn, fire } from '../../shared/fx_kit.js';
import { westernDragon, dragonEgg, DRAGON_TYPES } from '../../shared/creature_kit.js';
import { dragonMove } from '../../shared/dragon_moves.js';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { buildRoom } from '../../shared/room_kit.js';
import { rimShade } from '../../shared/light_kit.js';
import { grip } from '../../shared/hand_kit.js';
import { lookAt, flinch } from '../../shared/acting_kit.js';
import { walk, E, clamp, lerp, applyBlock } from '../../shared/motion_kit.js';
import { cuts } from '../../shared/cut_kit.js';
import { frameOn } from '../../shared/frame_kit.js';
import { bodyLife, talkBeats, reactTo } from '../../shared/body_kit.js';
import { addLens, godRays, dustBurst } from '../../shared/lens_kit.js';
import { endCard } from '../../shared/comeback_kit.js';
import { setupStage, storyTools, roleHL } from '../../shared/story_kit.js';
const VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur;
const stage = await setupStage(TL, { far: 4000 }); const { scene, camera } = stage;
const sky = makeSky(0x3a7ad8, 0xffd8b0, 3000); scene.add(sky); stage.sky = sky; scene.add(cloudField(16, 1200, 160, 7)); scene.fog = new THREE.Fog(0xe8d0c0, 160, 1300);
const S12 = o => { o.scale.setScalar(1.2); return o; };

// ================= EMBERFALL STREET (x 0) =================
const town = makeWorld({ center: v3(0, 0, 0), radius: 190, style: 'town', seed: 211, clear: [{ x: 0, z: 0, r: 30 }] }); scene.add(town.group);
scene.add(horizonRing({ center: v3(0, 0, 0), radius: 360, kind: 'mountains', color: 0x5a6070, fogColor: 0xc8b8b8, seed: 3 }));
const volcano = new THREE.Group(); { const m = new THREE.MeshStandardMaterial({ color: 0x4a3a34, flatShading: true, roughness: 1 }); const c = new THREE.Mesh(new THREE.CylinderGeometry(28, 150, 190, 11, 3), m); c.position.y = 95; volcano.add(c);
  const lava = new THREE.Mesh(new THREE.CylinderGeometry(24, 24, 2, 11), new THREE.MeshBasicMaterial({ color: 0xff6a20 })); lava.position.y = 190; volcano.add(lava);
  const lavaM = new THREE.MeshBasicMaterial({ color: 0xff5a14 }); for (let k = 0; k < 6; k++) { let a = k * 1.05 + 0.3; for (let y = 185; y > 40; y -= 6) { a += Math.sin(y * 0.07 + k) * 0.02; const r = 150 - 122 * y / 190 + 0.8; const b = new THREE.Mesh(new THREE.BoxGeometry(4 - (185 - y) * 0.01, 7, 2), lavaM); b.position.set(Math.sin(a) * r, y, Math.cos(a) * r); b.rotation.y = a; b.rotation.x = -0.57; volcano.add(b); } } }
volcano.position.set(30, 0, -300); volcano.scale.setScalar(0.85); scene.add(volcano);
const volSmoke = smokeColumn({ size: 14, color: 0x5a5050, wind: 1.2, count: 18 }); volSmoke.position.set(30, 162, -300); scene.add(volSmoke);
const houses = []; const HOUSES = [[-9, 0xf0dcc0, 0x8a3a2a, 'fire'], [0, 0xd8e0e8, 0x3a4a6a, null], [9, 0xe8d8b0, 0x4a6a3a, 'forest'], [18, 0xe0c8d8, 0x5a3a6a, 'storm'], [-18, 0xf0e0c8, 0x8a5a2a, 'sand']];
const roofDragons = [];
HOUSES.forEach(([x, w, r, dt], i) => { const h = S12(timberHouse({ w: 6.5, d: 5, wall: w, roof: r, seed: 300 + i, lit: 0.7 })); h.position.set(x, 0, -14); scene.add(h); houses.push(h);
  if (dt) { const d = westernDragon({ ...DRAGON_TYPES[dt], scale: 0.38, seed: i }); d.userData.update(0.3, v3(x + 1.0, h.userData.height * 1.2 + 0.1, -14 - 0.6), 0.6 + i * 0.4); scene.add(d); rimShade(d); roofDragons.push(d); } });
const ottoHouse = houses[1]; const roofParts = []; ottoHouse.updateMatrixWorld(true); ottoHouse.traverse(o => { if (o.isMesh) { const p = new THREE.Vector3(); o.getWorldPosition(p); if (p.y > 3.6) roofParts.push(o); } });
[[-10, 0xe8c8b0, 0x6a3a2a], [6, 0xc8d8e8, 0x2a4a6a], [20, 0xf0e8c8, 0x7a4a2a]].forEach(([x, w, r], i) => { const h = S12(timberHouse({ w: 6.5, d: 5, wall: w, roof: r, seed: 320 + i, lit: 0.6 })); h.position.set(x, 0, 46); h.rotation.y = Math.PI; scene.add(h); });
const stable = (x) => { const g = new THREE.Group(); const wood = new THREE.MeshStandardMaterial({ map: TEX.planks(0x7a5030, 4), roughness: 0.8 });
  for (const sx of [-1.8, 1.8]) for (const sz of [-1.2, 1.2]) { const p = new THREE.Mesh(new THREE.BoxGeometry(0.2, 3.2, 0.2), wood); p.position.set(sx, 1.6, sz); g.add(p); }
  const roof = new THREE.Mesh(new THREE.BoxGeometry(4.2, 0.15, 3.0), wood); roof.position.y = 3.25; roof.rotation.x = 0.12; g.add(roof); const hay = haystack(0.9); hay.position.set(-0.9, 0, -0.6); g.add(hay);
  const f = fence(4); f.position.set(0, 0, 1.3); g.add(f); g.position.set(x, 0, -6.8); scene.add(g); return g; };
[-9, 0, 9, 18, -18].forEach(stable);
const ottoSign = signboard('OTTO', '#f6d890', 1.4); ottoSign.scale.setScalar(1.2); ottoSign.position.set(0, 3.5, -5.4); scene.add(ottoSign);
const street = new THREE.Mesh(new THREE.PlaneGeometry(80, 14), texMat(TEX.cobble(0x9a9080, 5), 12, 2.2)); street.rotation.x = -Math.PI / 2; street.position.set(0, 0.02, 2); scene.add(street);
scene.add(grassTufts(500, { x0: -32, x1: 32, z0: -9.6, z1: -8.2 }, { flowers: 0.2, seed: 41 }));
for (const x of [-18, -6, 6, 18]) { const l = lantern({ h: 3.4 }); l.scale.setScalar(1.6); l.position.set(x, 0, -4.8); scene.add(l); }
const raceSign = signboard('GREAT DRAGON RACE', '#ffd24a', 4.2); raceSign.scale.setScalar(1.4); raceSign.position.set(0, 8.6, -9.9); scene.add(raceSign);
const finish = signboard('FINISH', '#ffffff', 3.0); finish.scale.setScalar(1.6); finish.position.set(0, 16, -30); scene.add(finish);
const streetLife = [bunting(v3(-14, 6.5, -5), v3(14, 6.5, -5), { count: 22, sag: 0.9 }), bunting(v3(-12, 8.5, 4.5), v3(12, 8.5, 4.5), { count: 22, sag: 0.6, colors: [0xffd24a, 0xd83a2a] }), smoke(houses[0].localToWorld(houses[0].userData.chimneyTop.clone()), { height: 6 }), birds(6, v3(0, 30, -30), 26, 4), leaves(30, { x0: -14, x1: 14, y0: 0.3, y1: 6, z0: -10, z1: 6 }, undefined, 9)];
streetLife.forEach(o => scene.add(o));
for (const [x, z, s] of [[-40, -20, 1], [40, -22, 2], [-46, 10, 3], [46, 12, 4]]) { const t = treePine(s, 1.4); t.position.set(x, 0, z); scene.add(t); }
const rays = godRays({ pos: v3(-6, 22, -10), dir: v3(0.3, -1, 0.35), length: 24, radius: 2.2, count: 6, opacity: 0.12 }); scene.add(rays);
const flyers = [['fire', -30, 34, -60, 1.6], ['frost', 20, 44, -90, 1.4], ['storm', 55, 30, -40, 1.2]].map(([k, x, y, z, s], i) => { const d = westernDragon({ ...DRAGON_TYPES[k], scale: s, seed: i + 20 }); d.userData.pos0 = v3(x, y, z); scene.add(d); rimShade(d); return d; });
// ================= FOREST UNDER THE VOLCANO (x 700) =================
const FX = 700; const F = (x, y, z) => v3(FX + x, y, z);
const fground = new THREE.Mesh(new THREE.PlaneGeometry(200, 200), texMat(DT.grass(0x3a5a2a), 40, 40)); fground.rotation.x = -Math.PI / 2; fground.position.set(FX, 0.01, 0); scene.add(fground);
scene.add(treeWall({ center: F(0, 0, 0), radius: 14, rows: 3, seed: 8, gaps: [{ a: Math.PI / 2, w: 0.6 }] }));
scene.add(grassTufts(700, { x0: FX - 12, x1: FX + 12, z0: -12, z1: 12 }, { flowers: 0.1, seed: 12 }));
const rocks = []; for (let i = 0; i < 9; i++) { const r = new THREE.Mesh(new THREE.IcosahedronGeometry(0.4 + (i % 3) * 0.25, 0), new THREE.MeshStandardMaterial({ color: 0x5a5048, flatShading: true })); r.position.set(FX - 6 + (i * 37 % 12), 0.2, -5 - (i * 13 % 5)); scene.add(r); rocks.push(r); }
const embers = motes(80, { x0: FX - 10, x1: FX + 10, y0: 0.3, y1: 6, z0: -10, z1: 8 }, 0xffa040, 0.06, 31); scene.add(embers);
const fireflies = motes(40, { x0: FX - 8, x1: FX + 8, y0: 0.5, y1: 3, z0: -8, z1: 6 }, 0xd8ff80, 0.05, 32); scene.add(fireflies);
const egg = dragonEgg({ scale: 0.55, seed: 3 }); egg.position.copy(F(0.6, 0, -1.2)); scene.add(egg);
const eggLight = new THREE.PointLight(0xff9a40, 0, 8, 1.6); eggLight.position.copy(F(0.6, 0.6, -1.2)); scene.add(eggLight);
const sockFire = fire({ size: 0.18 }); scene.add(sockFire);
const forestLife = [embers, fireflies];
// ================= OTTO'S BEDROOM (x 2600) =================
const KX = 2600; const room = buildRoom('bedroom', { w: 12, d: 10, h: 5.2 }); room.group.position.set(KX, 0, 0); scene.add(room.group); room.group.traverse(o => { if (o.isMesh) o.castShadow = false; });
const BED = v3(KX - 12 * 0.15, 0, -5 + 2.1);
// ================= CAST =================
const mk = (name, o) => { const a = makeBlockAvatar({ shoes: 0x2a2a2a, ...o }); a.name = name; a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x)); scene.add(a); rimShade(a); return a; };
const otto = mk('Otto', { seed: 41, scale: 0.4, skin: 0xf2d0b0, shirt: 'tee', color: 0x3a8a5a, sleeve: 0x3a8a5a, pants: 0x5a4a3a, hair: { style: 'curly', color: 0xc8702a }, freckles: true, face: {} });
const lucius = mk('Lucius', { seed: 42, scale: 0.44, skin: 0xf0d8c8, shirt: 'coat', color: 0x2a2a3a, sleeve: 0x2a2a3a, pants: 0x1a1a24, hair: { style: 'slick', color: 0xe8e0c0 }, face: {} });
const announcer = mk('Announcer', { seed: 43, scale: 0.5, skin: 0xc8946a, shirt: 'suit', color: 0x8a1a2a, sleeve: 0x8a1a2a, pants: 0x2a2a2a, tie: 0xffd24a, hat: 'tophat', hair: { style: 'slick', color: 0x1a1010 }, face: {} });
const KIDS = [[0xe8b030, 'bob', 0xf0d080, 0xf0d0b0, 'fire'], [0x3a7ad0, 'curly', 0x2a1a10, 0xc8946a, 'frost'], [0xd05a3a, 'long', 0x5a3a2a, 0xf0c8a0, 'forest'], [0x8a5ab0, 'swoop', 0x2a2020, 0xe8c0a0, 'sand']];
const kids = KIDS.map(([c, st, hc, sk], i) => mk('Kid ' + i, { seed: 60 + i, scale: 0.38, skin: sk, shirt: i % 2 ? 'jacket' : 'tee', color: c, sleeve: c, pants: [0x2a3a6a, 0x4a3a2a][i % 2], hair: { style: st, color: hc }, face: {} }));
const babies = KIDS.map((k, i) => { const d = westernDragon({ ...DRAGON_TYPES[k[4]], age: 0, scale: 0.16, seed: 70 + i }); scene.add(d); rimShade(d); return d; });
const kidDragons = KIDS.map((k, i) => { const d = westernDragon({ ...DRAGON_TYPES[k[4]], scale: 0.75, seed: 80 + i, saddle: true }); scene.add(d); rimShade(d); return d; });
const kidEggs = KIDS.map((k, i) => { const e = dragonEgg({ scale: 0.4, seed: 10 + i, color: [0x8a3a2a, 0x4a7aa8, 0x3a6a2a, 0xa8863a][i] }); scene.add(e); return e; });
const night = westernDragon({ ...DRAGON_TYPES.shadow, scale: 0.85, seed: 66, saddle: true }); scene.add(night); rimShade(night);
const nug = [westernDragon({ ...DRAGON_TYPES.fire, age: 0, scale: 0.15, seed: 5 }), westernDragon({ ...DRAGON_TYPES.fire, age: 0.3, scale: 0.55, seed: 5 }), westernDragon({ ...DRAGON_TYPES.fire, age: 0.6, scale: 1.15, seed: 5 }),
  westernDragon({ ...DRAGON_TYPES.fire, age: 0.85, scale: 1.9, seed: 5 }), westernDragon({ ...DRAGON_TYPES.fire, age: 1, scale: 3.0, seed: 5, saddle: true })];
nug.forEach(d => { scene.add(d); rimShade(d); });
const GIANT = nug[4];
// riders on saddles (children of the seat, scaled back to world size)
const riderOn = (dr, av) => { const s = av.scale.x / dr.userData.S; return () => { av.visible = true; if (av.parent !== dr.userData.seat) dr.userData.seat.add(av); av.position.set(0, 0, 0); av.rotation.set(0, 0, 0); av.scale.setScalar(s);
  applyBlock(av, { legL: -1.5, legR: -1.5, armLx: -0.9, armRx: -0.9, bodyX: 0.1 }); av.position.y = -2.0 * s; }; };
const unseat = av => { if (av.parent !== scene) { scene.add(av); av.scale.setScalar(av.userData.s0); } };
[otto, lucius, ...kids, announcer].forEach(a => a.userData.s0 = a.scale.x);
const ottoOnGiant = riderOn(GIANT, otto), luciusOnNight = riderOn(night, lucius);
// props
const jar = new THREE.Group(); { const glass = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 0.2, 20, 1, true), new THREE.MeshStandardMaterial({ color: 0xcfe8ff, transparent: true, opacity: 0.3, roughness: 0.05, side: THREE.DoubleSide, depthWrite: false })); glass.position.y = 0.1; glass.renderOrder = 2; jar.add(glass);
  const lid = new THREE.Mesh(new THREE.CylinderGeometry(0.085, 0.085, 0.025, 20), mat(0xb8862a, { metalness: 0.6 })); lid.position.y = 0.21; jar.add(lid); const base = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 0.01, 20), mat(0xcfe8ff)); jar.add(base);
  const lz = new THREE.Group(); const lm = mat(0x6aa83a, { roughness: 0.6 }); const b = new THREE.Mesh(new THREE.CapsuleGeometry(0.018, 0.06, 4, 8), lm); b.rotation.z = Math.PI / 2; lz.add(b); const h = new THREE.Mesh(new THREE.SphereGeometry(0.02, 10, 8), lm); h.position.set(0.05, 0.004, 0); lz.add(h);
  const tl = new THREE.Mesh(new THREE.ConeGeometry(0.01, 0.08, 6), lm); tl.rotation.z = Math.PI / 2; tl.position.set(-0.07, 0, 0); lz.add(tl); for (const [x, z] of [[0.025, 0.02], [0.025, -0.02], [-0.025, 0.02], [-0.025, -0.02]]) { const l = new THREE.Mesh(new THREE.CylinderGeometry(0.004, 0.004, 0.02, 4), lm); l.position.set(x, -0.012, z); lz.add(l); }
  lz.position.y = 0.035; jar.add(lz); jar.userData.lizard = lz; }
scene.add(jar);
const trophy = new THREE.Group(); { const g = mat(0xe8b830, { metalness: 0.85, roughness: 0.25 }); const cup = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.15, 0.5, 18), g); cup.position.y = 0.75; trophy.add(cup); const st = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.4, 10), g); st.position.y = 0.3; trophy.add(st);
  const bs = new THREE.Mesh(new THREE.BoxGeometry(0.4, 0.12, 0.4), mat(0x3a2a1a)); bs.position.y = 0.06; trophy.add(bs); for (const s of [-1, 1]) { const hd = new THREE.Mesh(new THREE.TorusGeometry(0.14, 0.03, 8, 16, Math.PI), g); hd.position.set(s * 0.36, 0.8, 0); hd.rotation.z = s * Math.PI / 2; trophy.add(hd); } }
scene.add(trophy);
const plate = new THREE.Group(); { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.3, 0.05, 20), mat(0xf4f0e8)); plate.add(p); for (let i = 0; i < 3; i++) { const b = bread(0.25); b.position.set(-0.12 + i * 0.12, 0.06, 0); plate.add(b); } } scene.add(plate);
const homework = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.65), new THREE.MeshStandardMaterial({ map: (() => { const c = document.createElement('canvas'); c.width = 128; c.height = 160; const g = c.getContext('2d'); g.fillStyle = '#fbf6e8'; g.fillRect(0, 0, 128, 160); g.fillStyle = '#2a2a6a'; g.font = 'bold 16px Arial'; g.fillText('HOMEWORK', 14, 24); g.fillStyle = '#999'; for (let i = 0; i < 7; i++) g.fillRect(12, 40 + i * 15, 100 - (i % 3) * 14, 3); g.fillStyle = '#d8342c'; g.font = 'bold 22px Arial'; g.fillText('A+', 86, 150); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; })(), side: THREE.DoubleSide })); scene.add(homework);
const fencePiece = fence(3); scene.add(fencePiece);
const shadowDisc = new THREE.Mesh(new THREE.CircleGeometry(30, 40), new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: 0.55, depthWrite: false })); shadowDisc.rotation.x = -Math.PI / 2; shadowDisc.userData.noGuard = true; scene.add(shadowDisc);
const dustRoof = dustBurst({ pos: v3(0, 5, -14), t0: vs('day30') + 0.55, size: 2.2, color: 0xb8a890 }); scene.add(dustRoof);
const dustLand = dustBurst({ pos: v3(0, 0, -2), t0: vs('bigger') - 0.55, size: 3.2 }); scene.add(dustLand);
const dustTrip = dustBurst({ pos: F(0.4, 0, 0.4), t0: vs('tripped') + 0.95, size: 0.7, color: 0x8a7a5a }); scene.add(dustTrip);
const snort = smoke(v3(0, 0, 0), { height: 1.4, color: 0x2a2a30, size: 0.25, count: 10, rate: 0.9, drift: 0.6 }); scene.add(snort);
const lens = addLens(stage);
const end = endCard({ t0: vs('question') + 0.4, teaser: 'A new town every day', cta: 'FOLLOW', share: 'Send this to someone who needs a dragon' });
const T = storyTools(stage, TL, { O: [otto], L: [lucius], A: [announcer] }); const { put, act, headP, topP } = T;
const HL = roleHL({ gold: /otto|nugget/i, key: /dragon|egg/i, red: /lizard|roof/i, green: /won|bigger/i });
const cut = cuts(stage.renderer.domElement, [['whip', vs('others') - 0.1], ['dip', vs('forest') - 0.15, { half: 0.25 }], ['flash', vs('notrock') + 0.25, { half: 0.12 }], ['swipe', vs('ate') - 0.1, { color: '#ffd24a' }],
  ['whip', vs('day3') - 0.08], ['whip', vs('day10') - 0.08, { dir: -1 }], ['whip', vs('day30') - 0.08], ['dip', vs('race') - 0.15, { half: 0.25 }], ['zoomBlur', vs('bigger') - 0.1], ['whip', vs('won') - 0.1]]);
// ================= helpers =================
const dp = d => [d.position.clone(), d.userData.head.getWorldPosition(new THREE.Vector3()), d.userData.body.getWorldPosition(new THREE.Vector3())];   // frame a dragon by feet/body/head, not by wing tips + tail
const pts = (...avs) => avs.flatMap(a => [a.position.clone(), topP(a)]);
const mix = (...ps) => ps.reduce((a, p) => { for (const k in p) a[k] = (a[k] || 0) + (p[k] || 0); return a; }, {});
const life = (av, seed, mood) => bodyLife(T.T, seed, { mood });
const hideAll = () => { [otto, lucius, announcer, ...kids].forEach(a => { unseat(a); a.visible = false; }); [...babies, ...kidDragons, ...kidEggs, night, ...nug, egg, jar, trophy, plate, homework, fencePiece, shadowDisc, snort, sockFire].forEach(o => o.visible = false);
  roofParts.forEach(m => m.visible = true); };
const show = (...o) => o.forEach(x => x.visible = true);
window.renderAt = function (t) {
  T.begin(t); hideAll(); updateAll(streetLife, t); updateAll(forestLife, t); rays.userData.update(t); volSmoke.userData.update(t); dustRoof.userData.update(t); dustLand.userData.update(t); dustTrip.userData.update(t); end.update(t); room.update(t);
  flyers.forEach((d, i) => { d.visible = true; dragonMove(d, t + i, { mode: 'fly', pos: d.userData.pos0.clone().add(v3(Math.sin(t * 0.2 + i) * 20, 0, Math.cos(t * 0.2 + i) * 8)), yaw: Math.PI / 2 * (i % 2 ? 1 : -1) + 0.3 }); });
  roofDragons.forEach((d, i) => dragonMove(d, t + i * 2, { mode: 'idle', seed: i + 3 }));
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1];
  let C, mood = 'golden', lo = { t, grain: 0.035, ca: 0.3 }, kin = null, shake = null, inside = false;
  switch (sc.id) {
    case 1: { // HOOK: bright plaza, eggs hatching in kids' arms (action on frame 0) → "Otto got a lizard."
      const cutT = vs('hook') + 2.75; if (t < cutT) { kids.forEach((k, i) => { const x = -3 + i * 2, z = 1 + (i % 2) * 0.6; put(k, x, z, 0.2 - i * 0.1, 0); act(k, i % 2 ? 'beam' : 'laugh', mix(life(k, i + 1), { armLx: -1.0, armRx: -1.0 }), 0.8);
          const e = kidEggs[i], b = babies[i], hatch = clamp((t - 0.1 - i * 0.35) / 1.2); e.visible = true; e.position.set(x, 0, z + 0.9); e.userData.update(t, Math.min(1, hatch * 1.2));
          if (hatch > 0.85) { b.visible = true; dragonMove(b, t, { mode: 'happy', pos: v3(x + 0.3, 0, z + 1.1), yaw: 0.2 }); } });
        C = frameOn([...pts(kids[1]), ...pts(kids[2]), kidEggs[1].position, kidEggs[2].position], { dir: 0.15, elev: 0.12, fov: 50, pad: 1.12 }); C.cam.lerp(C.look, 0.12 * t / cutT); T.S('pop', 'POP!', v3(-1, 1.6, 2.4), 0.55, { dur: 0.7, size: 76, color: '#ffd24a' }); }
      else { put(otto, 0, 1.0, 0, 0); jar.visible = true; act(otto, 'flat', mix(life(otto, 3), { armRx: -1.4, armRz: 0.2 }), 0.4); grip(otto, jar, { kind: 'palm', hand: 'R', size: 1.7 }); jar.userData.lizard.rotation.y = 0.6;
        C = frameOn([headP(otto), jar], { dir: 0.0, elev: 0.05, fov: 40, pad: 1.9 }); lo.focusOn = headP(otto); T.S('liz', '🦎', null, cutT + 0.2, { x: 800, y: 560, dur: 1.4, size: 110, rot: 10 }); }
      break; }
    case 2: { // the other kids' dragons: fire, mail, school … Otto's lizard sleeps in a jar. "He's resting his wings."
      const a = vs('others'), seg = (vs('jar') - a) / 3;
      if (t < a + seg) { const d = kidDragons[0]; show(d); dragonMove(d, t, { mode: 'roar', k: (t - a) / seg, pos: v3(-4, 0, -1), yaw: 1.0 }); put(kids[0], -2.2, 1.0, -0.6, 0); act(kids[0], 'laugh', mix(life(kids[0], 4), reactTo(t, a + seg * 0.4, 'laugh')), 0.8);
        sockFire.visible = true; sockFire.scale.setScalar(4); sockFire.position.copy(d.userData.head.getWorldPosition(v3(0, 0, 0))).add(v3(1.2, -0.6, 0.8)); sockFire.userData.update(t);
        C = frameOn([...dp(d), ...pts(kids[0])], { dir: 0.4, elev: 0.15, fov: 52 }); T.S('fire', 'FIRE ✓', null, a + 0.2, { x: 300, y: 420, dur: seg, size: 70, color: '#ff7a2a' }); }
      else if (t < a + seg * 2) { const d = kidDragons[1]; show(d); const u = (t - a - seg) / seg; dragonMove(d, t, { mode: 'fly', pos: v3(-14 + u * 26, 8, -4), yaw: Math.PI / 2 }); plate.visible = false;
        C = { cam: v3(0, 2.0, 12), look: v3(-4 + u * 10, 7, -4), fov: 55, raw: true }; lo.blur = { x: 1, y: 0, amt: 0.35 }; T.S('mail', 'MAIL ✓', null, a + seg, { x: 300, y: 420, dur: seg, size: 70, color: '#46d6e0' }); }
      else if (t < vs('jar') - 0.05) { const d = kidDragons[2]; show(d); const u = (t - a - seg * 2) / seg; riderOn(d, kids[2])(); dragonMove(d, t, { mode: 'fly', pos: v3(10 - u * 22, 9, -6), yaw: -Math.PI / 2 }); act(kids[2], 'laugh', { armLx: -2.5, armRx: -2.5 }, 0.8);
        C = { cam: v3(0, 3.0, 13), look: v3(4 - u * 12, 8.5, -6), fov: 55, raw: true }; lo.blur = { x: -1, y: 0, amt: 0.35 }; T.S('school', 'SCHOOL RUN ✓', null, a + seg * 2, { x: 340, y: 420, dur: seg, size: 64, color: '#7dffa8' }); }
      else if (t < vs('resting') - 0.05) { jar.visible = true; unseat(jar); scene.add(jar); jar.position.set(0, 1.0, 1.0); jar.rotation.set(0, 0.3, 0); jar.scale.setScalar(3.2); jar.userData.lizard.rotation.y = Math.sin(t * 0.5) * 0.05;
        const tb = rbox(1.4, 0.06, 1.0, 0.02, mat(0x8a5a32)); C = { cam: v3(0.25, 1.35, 2.2), look: v3(0, 1.25, 1.0), fov: 38, raw: true }; lo.focusOn = v3(0, 1.2, 1.0); lo.aperture = 0.006; T.S('zzz', 'ZZZ', v3(0.1, 1.9, 1.0), vs('jar') + 0.2, { dur: 1.6, size: 70 }); }
      else { put(otto, 0, 1.0, 0, 0); jar.visible = true; act(otto, 'beam', mix(life(otto, 3, 'proud'), talkBeats(t, VO.resting), { armRx: -1.4 }), 0.6); grip(otto, jar, { kind: 'palm', hand: 'R', size: 1.7 });
        C = frameOn([headP(otto), jar], { dir: 0.2, elev: 0.05, fov: 40, pad: 1.9 }); lo.focusOn = headP(otto); T.S('nowings', '(no wings)', null, vs('resting') + 0.45, { x: 540, y: 470, dur: 1.0, size: 60, rot: -4 }); }
      break; }
    case 3: { // Lucius + Nightfang: "Does it breathe fire, or does it just breathe?" → Nightfang snorts black smoke at Otto
      put(otto, 0.6, 0.8, -0.5, 0); put(lucius, -1.6, 1.4, 0.7, 0); show(night); dragonMove(night, t, { mode: t > vs('nice') + 2.9 ? 'sneeze' : 'idle', k: (t - vs('nice') - 2.9) / 1.0, pos: v3(-3.6, 0, -0.6), yaw: 1.0, look: headP(otto) });
      jar.visible = true; grip(otto, jar, { kind: 'palm', hand: 'R', size: 1.7 });
      act(lucius, 'smug', mix(life(lucius, 5, 'proud'), talkBeats(t, VO.nice), T.talking('L') ? {} : lookAt(lucius, headP(otto))), 0.5);
      const puff = t > vs('nice') + 3.4; act(otto, puff ? 'sad' : 'worried', mix(life(otto, 3, 'sad'), reactTo(t, vs('nice') + 3.45, 'wince'), { armRx: -1.3 }), 0.4);
      if (puff) { snort.visible = true; snort.position.copy(headP(otto)).add(v3(-0.2, -0.3, 0.2)); snort.userData.update(t); }
      if (t < vs('nice') + 2.2) { C = frameOn([...pts(lucius), ...pts(otto)], { dir: 0.35, elev: 0.1, fov: 48, pad: 1.25 }); }
      else { C = frameOn([night.userData.head, headP(otto)], { dir: 0.7, elev: 0.08, fov: 44, pad: 1.35 }); lo.focusOn = headP(otto); }
      break; }
    case 4: { // the forest under the volcano: walk in, trip over a glowing rock, "Rocks don't glow."
      mood = 'whisper'; const glow = 0.4 + 0.3 * Math.sin(t * 3); egg.visible = true; egg.userData.update(t, 0); eggLight.intensity = 3 * glow;
      if (t < vs('tripped') + 0.7) { const u = clamp((t - vs('forest')) / (vs('tripped') + 0.7 - vs('forest'))), z = lerp(9, 1.2, u); put(otto, FX + 0.3, z, Math.PI, 0); act(otto, 'worried', mix(walk(u * 9, 0.9), lookAt(otto, F(0, 2, -6))), 0.6);
        C = t < vs('tripped') ? { cam: F(4.5, 2.6, z + 6.5), look: F(0, 1.8, z - 2), fov: 52, raw: true } : frameOn([...pts(otto), egg], { dir: 0.9, elev: 0.1, fov: 48 }); }
      else { const fall = E.out(clamp((t - vs('tripped') - 0.7) / 0.35)); put(otto, FX + 0.3, 1.2 - fall * 0.9, Math.PI, 0.05); otto.rotation.x = -fall * 1.35; act(otto, t > vs('rocks') - 0.1 ? 'surprise' : 'scared', { headX: fall * 0.9, armLx: -2.6 * fall, armRx: -2.6 * fall }, 0.3);
        C = frameOn([headP(otto), otto.position, egg.position.clone().add(v3(0, 0.6, 0))], { dir: t < vs('rocks') - 0.1 ? 1.3 : 1.0, elev: 0.12, fov: 44, pad: t < vs('rocks') - 0.1 ? 1.5 : 1.25 });
        if (t > vs('rocks') - 0.1) { lo.focusOn = egg.position.clone().add(v3(0, 0.4, 0)); lo.aperture = 0.005; } if (t > vs('tripped') + 1.0 && t < vs('tripped') + 1.4) shake = v3(Math.sin(t * 60), Math.cos(t * 50), 0).multiplyScalar(0.05); }
      break; }
    case 5: { // it wasn't a rock: crack → hatch → tiny dragon sneezes, Otto's sock on fire → "I'm calling you Nugget."
      mood = 'whisper'; const crack = clamp((t - vs('notrock')) / 1.0); egg.visible = true; egg.userData.update(t, crack); eggLight.intensity = 3 + crack * 4;
      const baby = nug[0], hatched = t > vs('notrock') + 1.0; put(otto, FX + 0.3, 0.6, t > vs('nugget') - 0.5 ? 0.35 : Math.PI + 0.3, 0); otto.rotation.x = 0;
      const sneezeT = vs('smallest') + 2.0, burning = t > sneezeT + 0.35 && t < vs('nugget') - 0.2;
      act(otto, t > vs('nugget') - 0.2 ? 'beam' : burning ? 'scared' : 'surprise', mix(life(otto, 3), burning ? { hipY: Math.abs(Math.sin(t * 12)) * 0.25, legR: -0.9, armLz: -0.6, armRz: 0.6 } : { bodyX: 0.35, armLx: -0.8, armRx: -0.8 }, t > vs('nugget') - 0.2 ? talkBeats(t, VO.nugget) : {}), 0.6);
      if (hatched) { baby.visible = true; dragonMove(baby, t, { mode: t > sneezeT - 1.2 && t < sneezeT + 0.6 ? 'sneeze' : t > vs('nugget') ? 'happy' : 'curious', k: (t - sneezeT + 1.2) / 1.8, pos: F(0.6, 0, -1.0), yaw: 0.2, look: headP(otto) }); }
      if (burning) { sockFire.visible = true; sockFire.scale.setScalar(1); sockFire.position.copy(otto.position).add(v3(0.15, 0.25 + Math.abs(Math.sin(t * 12)) * 0.25 * 0.4, 0.1)); sockFire.userData.update(t); T.S('sock', 'OW OW OW', headP(otto), sneezeT + 0.4, { dur: 1.2, size: 64, color: '#ff7a2a' }); }
      if (t < vs('smallest')) C = { cam: F(1.6, 0.9, 1.6), look: F(0.6, 0.45, -1.1), fov: 42, raw: true };
      else if (t < sneezeT + 0.3) { C = frameOn([...(baby.visible ? dp(baby) : []), egg.position, egg.position.clone().add(v3(0, 0.7, 0))], { dir: 0.3, elev: 0.2, fov: 40, pad: 1.8 }); lo.focusOn = egg.position.clone().add(v3(0, 0.3, 0)); }
      else C = frameOn([...pts(otto), baby.position, baby.position.clone().add(v3(0, 0.6, 0))], { dir: t > vs('nugget') - 0.5 ? 0.25 : 1.25, elev: 0.15, fov: 46, pad: 1.2 });
      T.S('crack', 'CRACK', egg.position.clone().add(v3(0, 1.0, 0)), vs('notrock') + 0.2, { dur: 0.8, size: 72 });
      break; }
    case 6: { // growth montage: ate breakfast / homework / fence · DAY 3 bed · DAY 10 house · DAY 30 roof gave up
      const a = vs('ate'), w = (vs('day3') - a) / 3;
      if (t < vs('day3') - 0.08) { const d = nug[1]; show(d); dragonMove(d, t, { mode: 'eat', pos: v3(0, 0, -2), yaw: 0.4 }); const k = Math.floor((t - a) / w); const item = [plate, homework, fencePiece][Math.min(2, Math.max(0, k))];
        item.visible = true; const head = d.userData.head.getWorldPosition(v3(0, 0, 0)); item.position.copy(head).add(v3(0.2, -0.25, 0.35)); item.rotation.set(k === 1 ? -1.2 : 0, 0.4, 0); item.scale.setScalar(k === 2 ? 0.5 : 1);
        C = frameOn([...dp(d), item.position], { dir: 0.5, elev: 0.1, fov: 46, pad: 1.3 }); T.S('eat' + k, ['BREAKFAST', 'HOMEWORK', 'THE FENCE'][Math.max(0, Math.min(2, k))], null, a + k * w + 0.1, { x: 540, y: 400, dur: w - 0.15, size: 72, color: k === 2 ? '#ff4a3a' : '#ffd24a' }); }
      else if (t < vs('day10') - 0.08) { inside = true; mood = 'bright'; const d = nug[2]; show(d); dragonMove(d, t, { mode: 'sleep', pos: BED.clone().add(v3(0, 0.55, 0.2)), yaw: 0.0 }); put(otto, KX + 1.2, 0.8, -0.4, 0); act(otto, 'sleepy', mix(life(otto, 3), { headZ: 0.25 }), 0.3);
        C = frameOn([...dp(d), ...pts(otto)], { dir: 0.35, elev: 0.25, fov: 50, pad: 1.1 }); T.S('d3', 'DAY 3', null, vs('day3') + 0.05, { x: 540, y: 330, dur: 1.7, size: 110, color: '#ffd24a', rot: 0 }); }
      else if (t < vs('day30') - 0.08) { const d = nug[3]; show(d); dragonMove(d, t, { mode: 'curious', pos: v3(1.8, 0, -7.5), yaw: 0.2 }); put(otto, -1.6, -5.0, 0.4, 0); act(otto, 'worried', mix(life(otto, 3, 'nervous'), lookAt(otto, d.userData.head.getWorldPosition(v3(0, 0, 0)))), 0.5);
        C = frameOn([...dp(d), ...pts(otto)], { dir: 0.4, elev: 0.2, fov: 52, pad: 1.15 }); T.S('d10', 'DAY 10', null, vs('day10') + 0.05, { x: 540, y: 330, dur: 1.7, size: 110, color: '#ffd24a', rot: 0 }); }
      else { const d = GIANT; show(d); const crash = t > vs('day30') + 0.55; dragonMove(d, t, { mode: 'idle', pos: v3(0, crash ? 0.5 : 7.4, -14.5), yaw: 0.3 }); if (crash) roofParts.forEach(m => m.visible = false);
        put(otto, 3.0, -4.6, -0.3, 0); act(otto, 'scared', mix(reactTo(t, vs('day30') + 0.6, 'startle')), 0.5);
        C = frameOn([...dp(d), v3(-4, 0, -12), v3(4, 9, -16)], { dir: 0.15, elev: 0.15, fov: 55, pad: 1.1 }); if (crash && t < vs('day30') + 1.1) shake = v3(Math.sin(t * 60), Math.cos(t * 53), 0).multiplyScalar(0.25);
        T.S('d30', 'DAY 30', null, vs('day30') + 0.05, { x: 540, y: 330, dur: 1.7, size: 110, color: '#ff4a3a', rot: 0 }); T.S('crash', 'CRUNCH', null, vs('day30') + 0.6, { x: 540, y: 560, dur: 1.0, size: 90 }); }
      break; }
    case 7: { // the Great Dragon Race: riders line up; announcer; Lucius: "Where's your lizard, Otto?"
      kidDragons.forEach((d, i) => { show(d); const x = -6 + i * 3.2 + (i > 1 ? 3.2 : 0); dragonMove(d, t + i, { mode: 'idle', pos: v3(x, 0, -2), yaw: 0, seed: i }); riderOn(d, kids[i])(); act(kids[i], 'beam', {}, 0.6); });
      show(night); dragonMove(night, t, { mode: 'idle', pos: v3(0.4, 0, -2), yaw: 0, look: v3(4, 1.5, 4) }); luciusOnNight();
      act(lucius, 'smug', mix(talkBeats(t, VO.lizard), { armRx: t > vs('lizard') ? -1.2 : -0.9, armRz: t > vs('lizard') ? 0.4 : 0 }), 0.5);
      put(otto, 4.2, 4.0, -2.6, 0); jar.visible = true; grip(otto, jar, { kind: 'palm', hand: 'R', size: 1.7 }); act(otto, 'sad', mix(life(otto, 3, 'sad'), { armRx: -1.3 }), 0.4);
      put(announcer, -6.5, 4.2, 1.9, 0); act(announcer, 'beam', mix(talkBeats(t, VO.ready), { armRx: -2.6 }), 0.8);
      if (t < vs('ready') - 0.08) { C = { cam: v3(0, 5.5, 18).lerp(v3(0, 4.6, 14), (t - vs('race')) / 3), look: v3(0, 3.0, -2), fov: 55, raw: true }; }
      else if (t < vs('lizard') - 0.08) { C = frameOn(pts(announcer), { dir: 1.6, elev: 0.05, fov: 40, pad: 1.6 }); lo.focusOn = headP(announcer); }
      else { C = frameOn([night.userData.head, headP(lucius)], { dir: 0.5, elev: 0.08, fov: 44, pad: 1.4 }); lo.focusOn = headP(lucius); }
      break; }
    case 8: { // a shadow covers the whole town → giant Nugget lands with Otto on the saddle: "He's a little bigger now."
      const landT0 = vs('shadow') + 0.2, landK = clamp((t - landT0) / (vs('bigger') - 0.4 - landT0));
      kidDragons.forEach((d, i) => { show(d); const x = -6 + i * 3.2 + (i > 1 ? 3.2 : 0); dragonMove(d, t + i, { mode: 'idle', pos: v3(x, 0, -2), yaw: 0, look: v3(0, 20, -8) }); riderOn(d, kids[i])(); act(kids[i], 'surprise', { headX: -0.5 }, 0.4); });
      show(night); dragonMove(night, t, { mode: 'idle', pos: v3(0.4, 0, -2), yaw: 0, look: v3(0, 20, -8) }); luciusOnNight(); act(lucius, 'surprise', { headX: -0.6 }, 0.4);
      show(GIANT); dragonMove(GIANT, t, { mode: 'land', k: landK, pos: v3(0, 0, -9), yaw: 0.25 }); ottoOnGiant(); act(otto, 'beam', mix(talkBeats(t, VO.bigger), { armRx: -2.4 }), 0.6);
      shadowDisc.visible = t < vs('bigger'); shadowDisc.position.set(lerp(-60, 0, clamp((t - vs('shadow')) / 1.6)), 0.05, -6); mood = t < vs('bigger') - 0.3 ? 'storm' : 'golden';
      if (t < vs('bigger') - 0.4) { C = { cam: v3(4, 1.6, 12), look: v3(0, 9, -10), fov: 62, raw: true }; T.S('wh', '…?', null, vs('shadow') + 0.4, { x: 540, y: 520, dur: 1.4, size: 90 }); }
      else if (t < vs('bigger') - 0.05) { C = frameOn(dp(GIANT), { dir: 0.4, elev: 0.1, fov: 56, pad: 1.1 }); shake = v3(Math.sin(t * 60), Math.cos(t * 50), 0).multiplyScalar(0.2 * Math.max(0, 1 - (t - vs('bigger') + 0.4) * 3)); }
      else { C = frameOn([headP(otto), GIANT.userData.head], { dir: 0.25, elev: 0.08, fov: 44, pad: 1.3 }); lo.focusOn = headP(otto); }
      break; }
    case 9: { // Lucius didn't say a word. Nightfang hid behind him.
      show(night); dragonMove(night, t, { mode: 'bow', k: clamp((t - vs('silent') - 1.2) / 0.6), pos: v3(-1.5 - clamp((t - vs('silent') - 1.2) / 0.6) * 1.2, 0, -3.2), yaw: 0.6 }); unseat(lucius);
      put(lucius, 0, 0.4, 0.2, 0); act(lucius, 'surprise', mix({ headX: -0.45 }, reactTo(t, vs('silent'), 'startle')), 0.2); show(GIANT); dragonMove(GIANT, t, { mode: 'idle', pos: v3(1, 0, -11), yaw: 0.2, look: headP(lucius) }); ottoOnGiant();
      C = t < vs('silent') + 1.2 ? frameOn([...pts(lucius)], { dir: 0.0, elev: -0.15, fov: 42, pad: 1.5 }) : frameOn([...pts(lucius), ...dp(night)], { dir: 0.4, elev: 0.05, fov: 48, pad: 1.2 });
      if (t < vs('silent') + 1.2) lo.focusOn = headP(lucius); T.S('shh', '. . .', headP(lucius), vs('silent') + 0.3, { dur: 1.2, size: 80 });
      break; }
    case 10: { // Otto won the race (flight over the finish) · Nugget ate the trophy
      show(GIANT); ottoOnGiant(); act(otto, 'laugh', { armLx: -2.6, armRx: -2.6 }, 0.8);
      if (t < vs('won') + 1.2) { const u = (t - vs('won')) / 1.2; dragonMove(GIANT, t, { mode: 'fly', pos: v3(0, 14, -12 - u * 30), yaw: Math.PI }); C = { cam: v3(6, 12, 2), look: v3(0, 15, -22 - u * 10), fov: 58, raw: true }; lo.blur = { x: 0, y: 1, amt: 0.4 }; T.S('win', 'WINNER!', null, vs('won') + 0.3, { x: 540, y: 400, dur: 1.0, size: 96, color: '#7dffa8' }); }
      else { dragonMove(GIANT, t, { mode: 'eat', pos: v3(0, 0, -6), yaw: 0.3 }); trophy.visible = true; const h = GIANT.userData.jaw.getWorldPosition(v3(0, 0, 0)); trophy.position.copy(h).add(v3(0.4, -1.2, 1.2)); trophy.scale.setScalar(1.8);
        C = frameOn([GIANT.userData.head, trophy], { dir: 0.6, elev: 0.1, fov: 44, pad: 1.4 }); T.S('chomp', 'CHOMP', null, vs('won') + 1.4, { x: 540, y: 520, dur: 0.9, size: 96, color: '#ffd24a' }); }
      break; }
    case 11: { // sunset: Otto + Nugget on the hill above the town; question + end card
      show(GIANT); dragonMove(GIANT, t, { mode: 'idle', pos: v3(-4, 0, -10), yaw: 0.6, look: v3(10, 4, 10) }); put(otto, -1.2, -6.2, 0.6, 0); act(otto, 'beam', life(otto, 3, 'proud'), 0.5);
      C = { cam: v3(9, 4.5, 8).lerp(v3(10, 6, 11), (t - sc.start) / 3), look: v3(-2.5, 5.0, -8), fov: 55, raw: true }; kin = ['What', 'would', 'YOU', 'name', 'your', 'dragon?']; break; }
  }
  if (!C) C = { cam: v3(0, 5, 18), look: v3(0, 3, 0), fov: 55, raw: true };
  if (window.COVER) { hideAll(); mood = 'golden'; lo = { t, grain: 0.02, ca: 0.2 }; kin = null;   /* cover layout: Otto + lizard jar in front, giant Nugget behind (thumbnail only) */
    put(otto, 0.2, 2.2, 0.15, 0); jar.visible = true; act(otto, 'smug', { armRx: -2.0, armRz: 0.15, headX: -0.05 }, 0.2); grip(otto, jar, { kind: 'palm', hand: 'R', size: 2.4 });
    show(GIANT); dragonMove(GIANT, 5.2, { mode: 'roar', k: 0.62, pos: v3(-0.6, 0, -9), yaw: 0.05 }); }
  if (window.CAMOVR) C = window.CAMOVR(t, C, v3);   /* stills only: custom camera for covers */
  lens.set(lo); const r = T.finish(t, C, { mood, inside, night: 0, kin, kinT0: vs('question'), HL, shake, kinColors: ['#fff', '#fff', '#ffd24a', '#fff', '#fff', '#ff7a2a'] }); cut.update(t); return r;
};
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;

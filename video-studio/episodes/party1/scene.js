// party1 "In This Town, Everybody Goes Out Partying… Except Me" — trend batch 2026-12-04 (own story on the "Huss Huss Huss" trend). humor: strong.
// Locations: Glowmont party street at night (x 0: neon, lasers, foam, crowd, grandma DJ, mayor crowd-surfing, police dog with glow sticks)
//   · the empty outdoor court (x 2600) · the arena (x 5200) · the same street at the end, everyone asleep.
// Skill pass (MANDATORY): background → makeWorld city at night + horizonRing + treePine (big-worlds, mood-skies nightSky); life → lasers,
//   bunting lights, confetti motes, smoke, livingWindows (living-worlds); surfaces → court lines + asphalt canvas textures (fine-details);
//   interiors → arena (bleachers, scoreboard, hoops) (interiors); people → body-motion + acting (lookAt, reactTo), dribble with hand_kit-like
//   ball follow; comedy → storytime-comedy (silence before "Seriously?"), impact-fx (flash on the dunk), motion-presets stickers; end card.
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { v3, mat, treePine, building, contactShadow, canvasTex } from '../../shared/world_kit.js';
import { horizonRing, nightSky } from '../../shared/sky_kit.js';
import { makeWorld } from '../../shared/city_kit.js';
import { rbox } from '../../shared/prop_kit.js';
import { smoke, bunting, motes, livingWindows, updateAll } from '../../shared/life_kit.js';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { streetLamp } from '../../shared/interior_kit.js';
import { rimShade } from '../../shared/light_kit.js';
import { lookAt } from '../../shared/acting_kit.js';
import { E, clamp, lerp } from '../../shared/motion_kit.js';
import { cuts } from '../../shared/cut_kit.js';
import { bodyLife, talkBeats, reactTo } from '../../shared/body_kit.js';
import { addLens } from '../../shared/lens_kit.js';
import { endCard } from '../../shared/comeback_kit.js';
import { flashes, useCanvas } from '../../shared/impact_fx.js';
import { talkingDog } from '../../shared/pet_kit.js';
import { handPos } from '../../shared/hand_kit.js';
import { setupStage, storyTools, roleHL } from '../../shared/story_kit.js';
const VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur;
const stage = await setupStage(TL, { far: 4000 }); const { scene, camera } = stage; useCanvas(stage.renderer.domElement);
scene.fog = new THREE.Fog(0x1a1430, 60, 700);
const ns = nightSky({ seed: 44, moonAz: 0.8, moonEl: 0.5, moonSize: 1.2 }); scene.add(ns);
const txt = (w, h, draw) => { const t = canvasTex(w, h, draw); t.colorSpace = THREE.SRGBColorSpace; return t; };
const hash = i => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
// ================= GLOWMONT PARTY STREET (x 0) =================
const town = makeWorld({ center: v3(0, 0, -20), radius: 170, style: 'city', seed: 66, clear: [{ x: 0, z: -8, r: 30 }] }); scene.add(town.group); town.setNight(1);
scene.add(horizonRing({ center: v3(0, 0, -20), radius: 330, kind: 'hills', color: 0x1a1830, fogColor: 0x1a1430, seed: 2 }));
const asphalt = new THREE.Mesh(new THREE.PlaneGeometry(90, 60), new THREE.MeshStandardMaterial({ color: 0x22222a, roughness: 0.7, metalness: 0.0 })); asphalt.rotation.x = -Math.PI / 2; asphalt.position.set(0, 0.02, -8); asphalt.receiveShadow = true; scene.add(asphalt);
const clubs = [[-13, 0x3a2a4a, 'CLUB'], [-3, 0x2a3a4a, 'PARTY'], [8, 0x4a2a3a, 'DISCO'], [18, 0x2a4a3a, 'FOAM']].map(([x, c, word], i) => { const b = building({ w: 9, h: 7, d: 7, wallColor: c, roofColor: 0x1a1a22, wall: 'brick', windowRows: 2, windowCols: 3, lit: 1, doorSide: 1, chimney: false, seed: 200 + i }); b.position.set(x, 0, -15); scene.add(b);
  const col = ['#ff3ad0', '#3ad8ff', '#ffd23a', '#7dff6a'][i]; const sign = new THREE.Mesh(new THREE.PlaneGeometry(4, 1.2), new THREE.MeshBasicMaterial({ transparent: true, map: txt(400, 120, (g, W, H) => { g.shadowColor = col; g.shadowBlur = 24; g.strokeStyle = col; g.lineWidth = 8; g.strokeRect(10, 10, W - 20, H - 20); g.fillStyle = col; g.font = 'bold 80px Arial'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(word, W / 2, H / 2 + 4); }) }));
  sign.position.set(x, 5.6, -11.4); scene.add(sign); return b; });
const lasers = []; for (let i = 0; i < 10; i++) { const l = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 30, 6), new THREE.MeshBasicMaterial({ color: [0xff3ad0, 0x3ad8ff, 0x7dff6a, 0xffd23a][i % 4], transparent: true, opacity: 0.6, blending: THREE.AdditiveBlending, depthWrite: false })); l.position.set(-12 + i * 2.8, 7, -12); scene.add(l); lasers.push(l); }
const lightsA = [bunting(v3(-16, 6.5, -8), v3(16, 6.5, -8), { count: 30, sag: 1.0, colors: [0xff3ad0, 0x3ad8ff, 0xffd23a, 0x7dff6a] })]; lightsA.forEach(b => { b.traverse(o => { if (o.isMesh && o.material) { o.material = o.material.clone(); o.material.emissive = o.material.color.clone(); o.material.emissiveIntensity = 1.5; } }); scene.add(b); });
const confetti = motes(500, { x0: -14, x1: 14, y0: 0.3, y1: 8, z0: -12, z1: 4 }, 0xffffff, 0.09, 7); scene.add(confetti);
const foam = new THREE.Group(); for (let i = 0; i < 40; i++) { const f = new THREE.Mesh(new THREE.SphereGeometry(0.4 + hash(i) * 0.5, 10, 8), new THREE.MeshStandardMaterial({ color: 0xf4f8ff, roughness: 0.3, transparent: true, opacity: 0.85 })); f.position.set(-6 + hash(i + 3) * 14, 0.2 + hash(i + 7) * 0.6, -10 + hash(i + 9) * 4); foam.add(f); } scene.add(foam);
const booth = rbox(3.2, 1.1, 1.2, 0.05, mat(0x1a1a22)); booth.position.set(-3, 0.55, -10.6); scene.add(booth);
for (const s of [-1, 1]) { const sp = rbox(1.0, 1.8, 0.9, 0.05, mat(0x111114)); sp.position.set(-3 + s * 2.4, 0.9, -10.6); scene.add(sp); }
const winLife = livingWindows(clubs.flatMap(b => { const m = []; b.traverse(o => { if (o.isMesh && o.material && o.material.emissive && o.material.emissiveIntensity > 0) { o.material = o.material.clone(); m.push(o.material); } }); return m; }), 5); scene.add(winLife);
const streetLife = [confetti, winLife, ...lightsA, smoke(v3(10, 7, -16), { height: 5 })]; streetLife.forEach(o => { if (!o.parent) scene.add(o); });
for (const [x, z, s] of [[-26, -6, 1], [26, -6, 2]]) { const tr = treePine(s, 1.2); tr.position.set(x, 0, z); scene.add(tr); }
// ================= THE EMPTY COURT (x 2600, night) =================
const CX = 2600; const courtT = txt(512, 768, (g, W, H) => { g.fillStyle = '#3a4a6a'; g.fillRect(0, 0, W, H); g.strokeStyle = '#f4f0e8'; g.lineWidth = 6; g.strokeRect(20, 20, W - 40, H - 40); g.beginPath(); g.moveTo(20, H / 2); g.lineTo(W - 20, H / 2); g.stroke(); g.beginPath(); g.arc(W / 2, H / 2, 70, 0, 7); g.stroke(); g.beginPath(); g.arc(W / 2, 20, 180, 0, Math.PI); g.stroke(); g.strokeRect(W / 2 - 70, 20, 140, 200);
  for (let i = 0; i < 4000; i++) { g.fillStyle = `rgba(0,0,0,${hash(i) * 0.08})`; g.fillRect(hash(i + 1) * W, hash(i * 3) * H, 2, 2); } });
const court = new THREE.Mesh(new THREE.PlaneGeometry(15, 22), new THREE.MeshStandardMaterial({ map: courtT, roughness: 0.6 })); court.rotation.x = -Math.PI / 2; court.position.set(CX, 0.03, 0); court.receiveShadow = true; scene.add(court);
const ground2 = new THREE.Mesh(new THREE.PlaneGeometry(120, 120), mat(0x2a2a2e)); ground2.rotation.x = -Math.PI / 2; ground2.position.set(CX, 0.01, 0); scene.add(ground2);
function hoop() { const g = new THREE.Group(); const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.14, 4, 10), mat(0x3a3a40, { metalness: 0.6 })); pole.position.y = 2; g.add(pole);
  const board = rbox(2.0, 1.25, 0.08, 0.02, new THREE.MeshStandardMaterial({ color: 0xf4f4f4, roughness: 0.4 })); board.position.set(0, 3.9, 0.5); g.add(board); const sq = new THREE.Mesh(new THREE.PlaneGeometry(0.7, 0.55), new THREE.MeshBasicMaterial({ color: 0xd83a2a, wireframe: true })); sq.position.set(0, 3.75, 0.55); g.add(sq);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(0.28, 0.025, 8, 24), mat(0xff5a1a, { metalness: 0.5 })); rim.rotation.x = Math.PI / 2; rim.position.set(0, 3.45, 0.85); g.add(rim); const net = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.18, 0.45, 12, 1, true), new THREE.MeshBasicMaterial({ color: 0xffffff, wireframe: true })); net.position.set(0, 3.22, 0.85); g.add(net); g.userData.rim = rim; return g; }
const hoopA = hoop(); hoopA.position.set(CX, 0, -10.6); scene.add(hoopA);
const fence = new THREE.Mesh(new THREE.PlaneGeometry(40, 4), new THREE.MeshBasicMaterial({ color: 0x8a8a90, wireframe: true, transparent: true, opacity: 0.3 })); fence.position.set(CX, 2, -13); scene.add(fence);
const lamp2 = streetLamp(); lamp2.position.set(CX - 7.5, 0, -6); scene.add(lamp2); const courtLight = new THREE.SpotLight(0xffe8c0, 40, 30, 0.7, 0.5, 1.2); courtLight.position.set(CX - 6, 7, -4); courtLight.target.position.set(CX, 0, -4); scene.add(courtLight, courtLight.target);
const rain = (() => { const N = 900, geo = new THREE.BufferGeometry(), pos = new Float32Array(N * 3); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); const p = new THREE.Points(geo, new THREE.PointsMaterial({ color: 0xaaccff, size: 0.06, transparent: true, opacity: 0.7 }));
  p.userData.update = t => { for (let i = 0; i < N; i++) { pos[i * 3] = CX - 8 + hash(i) * 16; pos[i * 3 + 1] = ((hash(i * 3) * 10 - t * 14) % 10 + 10) % 10; pos[i * 3 + 2] = -10 + hash(i * 7) * 14; } geo.attributes.position.needsUpdate = true; }; p.frustumCulled = false; scene.add(p); return p; })();
const courtLife = [motes(60, { x0: CX - 6, x1: CX + 6, y0: 0.5, y1: 6, z0: -10, z1: 4 }, 0xffe8c0, 0.04, 4)]; courtLife.forEach(o => scene.add(o));
// ================= ARENA (x 5200) =================
const AX = 5200; const arena = new THREE.Group(); arena.position.set(AX, 0, 0); scene.add(arena);
const woodT = txt(512, 512, (g, W, H) => { g.fillStyle = '#a8743e'; g.fillRect(0, 0, W, H); for (let x = 0; x < W; x += 32) { g.fillStyle = `rgba(90,50,20,${0.08 + hash(x) * 0.1})`; g.fillRect(x, 0, 2, H); } g.strokeStyle = '#f4f0e8'; g.lineWidth = 5; g.beginPath(); g.arc(W / 2, H / 2, 60, 0, 7); g.stroke(); g.beginPath(); g.moveTo(0, H / 2); g.lineTo(W, H / 2); g.stroke(); }); woodT.wrapS = woodT.wrapT = THREE.RepeatWrapping;
const aFloor = new THREE.Mesh(new THREE.PlaneGeometry(18, 28), new THREE.MeshStandardMaterial({ map: woodT, roughness: 0.35 })); aFloor.rotation.x = -Math.PI / 2; aFloor.receiveShadow = true; arena.add(aFloor);
const bleacherM = mat(0x2a2a3a); for (let r = 0; r < 6; r++) for (const s of [-1, 1]) { const b = new THREE.Mesh(new THREE.BoxGeometry(1.2, 0.6, 28), bleacherM); b.position.set(s * (10 + r * 1.2), 0.3 + r * 0.6, 0); arena.add(b); }
const crowdA = []; for (let i = 0; i < 26; i++) { const s = i % 2 ? 1 : -1, r = Math.floor(i / 6) % 5; const a = makeBlockAvatar({ seed: 300 + i, scale: 0.26, skin: [0xf2d0b0, 0x8a5a3a, 0xc8946a, 0xf0d0b8][i % 4], shirt: 'tee', color: [0x3a6ad8, 0xd83a3a, 0xffd23a, 0x3ab07a][i % 4], sleeve: [0x3a6ad8, 0xd83a3a, 0xffd23a, 0x3ab07a][i % 4], pants: 0x2a2a3a, face: {} }); a.position.set(AX + s * (10.2 + r * 1.2), 0.6 + r * 0.6, -10 + (i * 1.7) % 22); a.rotation.y = -s * Math.PI / 2; scene.add(a); crowdA.push(a); }
const board2 = new THREE.Mesh(new THREE.PlaneGeometry(4.5, 1.6), new THREE.MeshBasicMaterial({ color: 0xffffff })); board2.position.set(0, 7, -13.8); arena.add(board2);
const scoreCanvas = document.createElement('canvas'); scoreCanvas.width = 450; scoreCanvas.height = 160; const scoreTex = new THREE.CanvasTexture(scoreCanvas); scoreTex.colorSpace = THREE.SRGBColorSpace; board2.material.map = scoreTex;
const setScore = (a, b) => { const g = scoreCanvas.getContext('2d'); g.fillStyle = '#0a0a10'; g.fillRect(0, 0, 450, 160); g.fillStyle = '#ffd23a'; g.font = 'bold 34px Arial'; g.textAlign = 'center'; g.fillText('GLOWMONT', 110, 44); g.fillText('IRON VALLEY', 340, 44); g.fillStyle = '#ff4a3a'; g.font = 'bold 84px Arial'; g.fillText(String(a), 110, 135); g.fillText(String(b), 340, 135); scoreTex.needsUpdate = true; };
const hoopB = hoop(); hoopB.position.set(0, 0, -13); arena.add(hoopB);
const bench = rbox(6, 0.5, 0.8, 0.05, mat(0x5a3a2a)); bench.position.set(-6.5, 0.25, 4); bench.rotation.y = Math.PI / 2; arena.add(bench);
const arenaLights = [-6, 0, 6].map(x => { const l = new THREE.PointLight(0xfff4e0, 7, 26, 1.4); l.position.set(x, 9, -2); arena.add(l); return l; });
const arenaLife = [motes(80, { x0: AX - 8, x1: AX + 8, y0: 1, y1: 8, z0: -12, z1: 8 }, 0xfff0d0, 0.04, 9)]; arenaLife.forEach(o => scene.add(o));
// ================= CAST =================
const mk = (name, o) => { const a = makeBlockAvatar({ shoes: 0xf4f4f4, elbows: true, ...o }); a.name = name; a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x * 0.5)); scene.add(a); rimShade(a); return a; };
const benny = mk('Benny', { seed: 401, scale: 0.32, skin: 0x8a5a3a, shirt: 'tee', color: 0xd83a2a, sleeve: 0x8a5a3a, stripe: 0xf4f0e8, pants: 0xd83a2a, hat: 'bandana', hatColor: 0xf4f0e8, face: {} });
const teddy = mk('Teddy', { seed: 402, scale: 0.33, skin: 0xf2d0b0, shirt: 'tee', color: 0xff3ad0, sleeve: 0xff3ad0, pants: 0x2a2a3a, hair: { style: 'swoop', color: 0xd8b060 }, glasses: 'sunglasses', face: {} });
const grandma = mk('Grandma Pearl', { seed: 403, scale: 0.38, skin: 0xf0d0b8, shirt: 'coat', color: 0xd88ab8, sleeve: 0xd88ab8, pants: 0x3a3a4a, hair: { style: 'bun', color: 0xe8e8e8 }, glasses: 'sunglasses', headphones: true, face: {} });
const mayor = mk('Mayor Quint', { seed: 404, scale: 0.42, skin: 0xe8c0a0, shirt: 'suit', color: 0x2a2a3a, sleeve: 0x2a2a3a, pants: 0x2a2a3a, tie: 0xd83a3a, hat: 'tophat', hatColor: 0x1a1a1a, face: {} });
const coach = mk('Coach Barlow', { seed: 405, scale: 0.42, skin: 0xc8946a, shirt: 'tee', color: 0x3a6ad8, sleeve: 0x3a6ad8, pants: 0x2a2a3a, glasses: 'sunglasses', hat: 'cap', hatColor: 0x3a6ad8, face: {} });
const ref = mk('Referee', { seed: 406, scale: 0.42, skin: 0xf0d0b8, shirt: 'tee', color: 0xf4f4f4, sleeve: 0xf4f4f4, stripe: 0x1a1a1a, pants: 0x1a1a1a, face: {} });
const team = [0, 1, 2, 3].map(i => mk('Teammate ' + i, { seed: 410 + i, scale: 0.33, skin: [0xf2d0b0, 0xc8946a, 0x8a5a3a, 0xe0b890][i], shirt: 'tee', color: 0xd83a2a, sleeve: 0xd83a2a, pants: 0xd83a2a, glasses: 'sunglasses', hair: { style: ['curly', 'slick', 'pixie', 'swoop'][i], color: 0x2a1a10 }, face: {} }));
const opps = [0, 1, 2, 3, 4].map(i => mk('Opponent ' + i, { seed: 420 + i, scale: 0.36, skin: [0xf2d0b0, 0xc8946a, 0x8a5a3a, 0xe0b890, 0xf0d0b8][i], shirt: 'tee', color: 0x6a3ad8, sleeve: 0x6a3ad8, pants: 0x6a3ad8, hair: { style: ['slick', 'curly', 'swoop', 'pixie', 'curly'][i], color: 0x1a1a1a }, face: {} }));
const dancers = [0, 1, 2, 3, 4, 5, 6, 7].map(i => mk('Partier ' + i, { seed: 430 + i, scale: 0.36 + (i % 3) * 0.02, skin: [0xf2d0b0, 0xc8946a, 0x8a5a3a, 0xe0b890][i % 4], shirt: 'tee', color: [0xff3ad0, 0x3ad8ff, 0xffd23a, 0x7dff6a][i % 4], sleeve: [0xff3ad0, 0x3ad8ff, 0xffd23a, 0x7dff6a][i % 4], pants: 0x2a2a3a, hair: { style: ['bun', 'curly', 'slick', 'ponytail'][i % 4], color: 0x2a1a10 }, face: {} }));
const policeDog = talkingDog({ seed: 9, color: 0x8a6a4a, collar: 0x2a4ad8 }); policeDog.scale.setScalar(0.9); scene.add(policeDog);
const glow = [0, 1].map(i => { const g = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.5, 6), new THREE.MeshBasicMaterial({ color: [0x7dff6a, 0xff3ad0][i] })); scene.add(g); return g; });
const ball = new THREE.Mesh(new THREE.SphereGeometry(0.17, 20, 14), new THREE.MeshStandardMaterial({ roughness: 0.6, map: txt(256, 128, (g, W, H) => { g.fillStyle = '#e8701a'; g.fillRect(0, 0, W, H); g.strokeStyle = '#1a1008'; g.lineWidth = 5; g.beginPath(); g.moveTo(0, H / 2); g.lineTo(W, H / 2); g.moveTo(W / 2, 0); g.lineTo(W / 2, H); g.stroke(); g.beginPath(); g.arc(0, H / 2, H * 0.45, -1.5, 1.5); g.stroke(); g.beginPath(); g.arc(W, H / 2, H * 0.45, 1.6, 4.7); g.stroke(); }) })); ball.castShadow = true; scene.add(ball);
const ALL = [benny, teddy, grandma, mayor, coach, ref, ...team, ...opps, ...dancers];
const lens = addLens(stage);
const end = endCard({ t0: vs('you') + 0.3, teaser: 'Comment PARTY or PRACTICE 🏀', cta: 'FOLLOW', share: 'Tag the friend who always parties' });
const T = storyTools(stage, TL, { B: [benny], T: [teddy], C: [coach], R: [ref] }); const { put, act, headP } = T;
const HL = roleHL({ gold: /benny/i, key: /party|partying|parties|practice|practise/i, red: /except|missed|alone|asleep/i, green: /won/i });
const CUTS = [['whip', vs('grandma') - 0.08], ['zoomBlur', vs('dog') - 0.06], ['whip', vs('except') - 0.08], ['zoomBlur', vs('meme') - 0.06], ['whip', vs('bro') - 0.08], ['whip', vs('cant') - 0.06], ['dip', vs('nights') - 0.15, { half: 0.2 }],
  ['whip', vs('game') - 0.08], ['zoomBlur', vs('ball') - 0.06], ['whip', vs('players') - 0.08], ['zoomBlur', vs('here') - 0.06], ['whip', vs('five') - 0.08], ['flash', ve('huss3') + 0.1, { half: 0.12 }], ['dip', vs('first') - 0.2, { half: 0.25 }]];
const cut = cuts(stage.renderer.domElement, CUTS);
const mix = (...ps) => ps.reduce((a, p) => { for (const k in p) a[k] = (a[k] || 0) + (p[k] || 0); return a; }, {});
const cuCam = (av, o = {}) => { const h = headP(av), k = av.scale.x / 0.4, yaw = av.rotation.y + (o.dir ?? 0), d = (o.d ?? 4.6) * k; return { cam: h.clone().add(v3(Math.sin(yaw) * d, (o.h ?? 0.15) * k, Math.cos(yaw) * d)), look: h.clone().add(v3(0, (o.ly ?? -0.45) * k, 0)), fov: o.fov ?? 36, raw: true }; };
const STICK = (id, text, t0, o = {}) => T.S(id, text, null, t0, { x: o.x ?? 540, y: o.y ?? 450, dur: o.dur ?? 1.3, size: o.size ?? 82, color: o.color ?? '#ffd24a', rot: o.rot ?? -5, anim: 'auto' });
const hideAll = () => { ALL.forEach(a => { a.visible = false; a.rotation.set(0, 0, 0); }); policeDog.visible = false; glow.forEach(g => g.visible = false); ball.visible = false; };
const DANCE = (t, i) => { const ph = t * 7 + i * 1.3; return { armLz: -1.2 - Math.sin(ph) * 0.9, armRz: 1.2 + Math.sin(ph + 1) * 0.9, elbowLz: -0.6, elbowRz: 0.6, legL: Math.sin(ph) * 0.3, legR: -Math.sin(ph) * 0.3, headX: Math.abs(Math.sin(ph)) * 0.15, bodyZ: Math.sin(ph * 0.5) * 0.08 }; };
const SLEEP = (i) => ({ armLz: -0.3, armRz: 0.3, headX: 0.45, headZ: (i % 2 ? 0.3 : -0.3) });
const dribble = (av, t, side = 'R', speed = 6) => { av.updateMatrixWorld(true); const h = handPos(av, side); ball.visible = true; const u = Math.abs(Math.cos(t * speed)); ball.position.set(h.x, 0.17 + u * Math.max(0.1, h.y - 0.3), h.z + 0.05); ball.rotation.x = t * 8; };
const dribblePose = (t, speed = 6) => ({ armRx: -0.6 - Math.abs(Math.cos(t * speed)) * 0.35, armRz: 0.25, elbowRx: -0.5, bodyX: 0.18, legL: -0.25, legR: -0.25 });
const partyStreet = (t, asleep = false) => { dancers.forEach((d, i) => { const x = -8 + (i % 4) * 4.5 + (i > 3 ? 1.8 : 0), z = -6 - (i > 3 ? 2.5 : 0); put(d, x, z, (i % 3 - 1) * 0.3, asleep ? -d.scale.x * 1.6 : 0); act(d, asleep ? 'sleep' : ['laugh', 'beam', 'grin', 'smug'][i % 4], asleep ? SLEEP(i) : DANCE(t, i), asleep ? 0 : 0.6); if (asleep) d.rotation.z = (i % 2 ? 1 : -1) * 1.45; }); };

window.renderAt = function (t) {
  T.begin(t); hideAll(); end.update(t);
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1];
  let C, mood = 'night', night = 1, lo = { t, grain: 0.035, ca: 0.25 }, inside = false, where = 'street', shake = null;
  lasers.forEach((l, i) => { l.rotation.z = Math.sin(t * (0.8 + i * 0.13) + i) * 0.9; l.rotation.x = Math.cos(t * 0.6 + i) * 0.4; l.visible = true; });
  switch (sc.id) {
    case 1: { partyStreet(t); const u = clamp((t - sc.start) / (sc.end - sc.start)); C = { cam: v3(lerp(-3, 2, u), lerp(4, 2.4, E.inOut(u)), 9 - u * 2), look: v3(0, 2.2, -9), fov: 52, raw: true }; STICK('ev', 'EVERY. SINGLE. NIGHT.', vs('every') + 1.6, { color: '#ff3ad0', size: 70, dur: 1.6 }); break; }
    case 2: { partyStreet(t);
      if (t < vs('dog') - 0.08) { put(grandma, -3, -10.0, 0, 0.7); act(grandma, 'laugh', mix(DANCE(t, 1), { armRx: -1.4, armRz: 0.2, armLz: -0.4 }), 0.6);
        if (t < vs('grandma') + 1.4) C = cuCam(grandma, { dir: 0.15, d: 6.5, ly: -0.2 }); else { put(mayor, 3.5, -6.5, 0, 1.7); mayor.rotation.x = -1.4; act(mayor, 'laugh', { armLz: -2.6, armRz: 2.6 }, 0.6); dancers.slice(0, 4).forEach((d, i) => { put(d, 2.2 + i * 0.9, -6.5 + (i % 2) * 0.6, 0, 0); act(d, 'laugh', { armLz: -2.9, armRz: 2.9 }, 0.5); }); C = { cam: v3(4, 2.0, -1.2), look: v3(3.5, 1.8, -6.5), fov: 48, raw: true }; } }
      else { policeDog.visible = true; policeDog.position.set(1, 0, -3); policeDog.rotation.y = 0.2; policeDog.userData.pose(t, { mode: 'stand', headY: Math.sin(t * 7) * 0.4, wag: 1.5, smile: 0.8, open: 0.3 }); policeDog.position.y = Math.abs(Math.sin(t * 7)) * 0.15;
        glow.forEach((g, i) => { g.visible = true; g.position.set(1 + (i ? 0.25 : -0.25), 0.9 + Math.sin(t * 9 + i) * 0.1, -2.6); g.rotation.z = Math.sin(t * 9 + i * 2) * 1.2; });
        C = { cam: v3(1.6, 1.3, -0.5), look: v3(1, 0.9, -3), fov: 40, raw: true }; STICK('k9', 'K-9 UNIT 🕺', vs('dog') + 0.9, { size: 76, color: '#3ad8ff' }); }
      break; }
    case 3: case 4: { where = 'court'; put(benny, CX, -3.5, Math.PI * 0.05, 0); act(benny, sc.id === 4 && t < ve('meme') ? 'sad' : 'determined', mix(dribblePose(t), talkBeats(t, VO.meme), { headX: -0.05 }), 0.4); dribble(benny, t);
      if (sc.id === 3 && t < vs('huss1') - 0.08) { const u = clamp((t - sc.start) / 2); C = { cam: v3(CX + 5 - u * 2, 5 - u * 2, 6), look: v3(CX, 1, -4), fov: 46, raw: true }; }
      else C = cuCam(benny, { dir: 0.25, d: sc.id === 4 && t < ve('meme') ? 4.2 : 5.5, ly: -0.6 });
      if (t > vs('huss1') && t < ve('huss1') + 0.3) STICK('h1', 'huss… huss… huss', vs('huss1'), { size: 60, color: '#ffffff', dur: 1.8 });
      if (t > vs('huss2')) STICK('h2', 'HUSS. HUSS. HUSS.', vs('huss2'), { size: 70, color: '#ffd23a', dur: 1.8 });
      break; }
    case 5: { if (t < vs('cant') - 0.08) { partyStreet(t); put(teddy, 0.5, -3, 0, 0); act(teddy, 'laugh', mix(DANCE(t, 2), talkBeats(t, VO.bro), { armRx: -1.6, elbowRx: -1.4, armRz: 0 }), 0.6); C = cuCam(teddy, { dir: 0.1, d: 4.8 }); STICK('foam', '🫧 FOAM NIGHT 🫧', vs('bro') + 0.8, { color: '#3ad8ff', size: 70 }); }
      else { where = 'court'; put(benny, CX, -3.5, 0.1, 0); act(benny, 'determined', mix(dribblePose(t), talkBeats(t, VO.cant)), 0.4); dribble(benny, t); C = cuCam(benny, { dir: -0.2, d: 4.8, ly: -0.6 }); }
      break; }
    case 6: { where = 'court'; const u = clamp((t - sc.start) / (sc.end - sc.start)); const n = Math.floor(1 + u * 299); put(benny, CX + Math.sin(t * 1.6) * 3, -3 + Math.cos(t * 1.2) * 2, Math.sin(t * 1.6) > 0 ? 1.2 : -1.2, 0); act(benny, 'determined', mix(dribblePose(t, 8), { legL: Math.sin(t * 9) * 0.5, legR: -Math.sin(t * 9) * 0.5 }), 0.4); dribble(benny, t, 'R', 8);
      rain.visible = true; C = { cam: v3(CX + 6, 4.5, 7), look: v3(CX, 1, -3), fov: 46, raw: true }; T.S('night', `NIGHT ${n}`, null, sc.start, { x: 540, y: 400, size: 90, color: '#ffffff', dur: 30, rot: 0, anim: 'none' }); break; }
    case 7: { where = 'arena'; inside = true; mood = 'bright'; night = 0; setScore(0, 0);
      team.forEach((m, i) => { put(m, AX - 6.5, 1.8 + i * 1.1 - 2, Math.PI / 2, T.sitY(m, 0.5)); act(m, 'sleep', mix(T.SIT, SLEEP(i)), 0); });
      put(coach, AX - 5.2, -2.2, Math.PI / 2 - 0.4, 0); act(coach, t > vs('ball') - 0.2 ? 'sleepy' : 'sleep', mix(talkBeats(t, VO.ball), { headX: 0.3, bodyX: 0.15, armLz: -0.2 }), 0.1);
      if (t < vs('ball') - 0.08) C = { cam: v3(AX - 1.5, 2.4, 4.5), look: v3(AX - 6.4, 0.9, 0.5), fov: 46, raw: true };
      else if (t < vs('asleep') - 0.08) C = cuCam(coach, { dir: 0.0, d: 4.8 });
      else { C = { cam: v3(AX - 3.4, 1.3, 2.8), look: v3(AX - 6.5, 0.6, 0.4), fov: 42, raw: true }; STICK('zz', 'Zzz…', vs('asleep') + 0.4, { size: 90, color: '#ffffff' }); }
      break; }
    case 8: { where = 'arena'; inside = true; mood = 'bright'; night = 0; setScore(0, 0);
      opps.forEach((o, i) => { put(o, AX - 3 + i * 1.5, -5, 0, 0); act(o, 'smug', { armLz: -0.2, armRz: 0.2 }, 0.4); });
      put(ref, AX + 2.5, -1.5, -0.6, 0); act(ref, 'confused', mix(talkBeats(t, VO.players), { armRx: -1.2, armRz: 0.3 }), 0.4);
      put(benny, AX, 1.5, Math.PI, 0); act(benny, 'determined', mix(talkBeats(t, VO.here), { armRx: -0.5 }), 0.4); ball.visible = true; ball.position.copy(handPos(benny, 'R'));
      C = t < vs('here') - 0.08 ? cuCam(ref, { dir: 0.0, d: 5 }) : cuCam(benny, { dir: Math.PI, d: 4.6, ly: -0.6 });
      if (t > vs('here')) C = cuCam(benny, { dir: 0, d: 4.6, ly: -0.6 });
      break; }
    case 9: { where = 'arena'; inside = true; mood = 'bright'; night = 0; const u = clamp((t - sc.start) / (sc.end - sc.start)); setScore(Math.floor(u * 21), 0);
      const bz = lerp(4, -10.5, u), bx = Math.sin(u * 14) * 1.6; put(benny, AX + bx, bz, Math.PI, u > 0.85 ? Math.sin((u - 0.85) / 0.15 * Math.PI) * 1.4 : 0);
      act(benny, 'determined', u > 0.85 ? { armRx: -2.9, armLx: -2.9, legL: -0.6 } : mix(dribblePose(t, 9), { legL: Math.sin(t * 10) * 0.6, legR: -Math.sin(t * 10) * 0.6 }), 0.3);
      if (u < 0.85) dribble(benny, t, 'R', 9); else { ball.visible = true; ball.position.set(AX, lerp(1.9, 3.35, clamp((u - 0.85) / 0.08)), -12.15); }
      opps.forEach((o, i) => { const oz = -2 - i * 2; put(o, AX + (i % 2 ? 1.2 : -1.2), oz, 0, 0); act(o, bz < oz ? 'surprise' : 'determined', bz < oz ? { armLz: -0.4, armRz: 0.4 } : { armLz: -1.2, armRz: 1.2 }, 0.4); if (bz < oz) o.rotation.z = (i % 2 ? 1 : -1) * 0.4; });
      crowdA.forEach((a, i) => { a.position.y = (a.userData.y0 ??= a.position.y) + Math.abs(Math.sin(t * 8 + i)) * 0.1; });
      C = u < 0.85 ? { cam: v3(AX + 3.5, 2.2, bz + 4.5), look: v3(AX + bx * 0.6, 1.0, bz - 1), fov: 50, raw: true } : { cam: v3(AX + 2.2, 2.6, -8.4), look: v3(AX, 3.0, -12.1), fov: 44, raw: true };
      if (t > vs('huss3')) STICK('h3', 'HUSS! HUSS! HUSS!', vs('huss3'), { size: 96, color: '#ff4a3a', dur: 1.8 }); if (u > 0.85) shake = v3(Math.sin(t * 60), 0, 0).multiplyScalar(0.03);
      break; }
    case 10: { where = 'arena'; inside = true; mood = 'bright'; night = 0; setScore(21, 0); put(benny, AX, -8, 0, 0); act(benny, 'beam', { armLz: -2.8, armRz: 2.8 }, 0.5);
      team.forEach((m, i) => { put(m, AX - 6.5, 1.8 + i * 1.1 - 2, Math.PI / 2, T.sitY(m, 0.5)); act(m, 'sleep', mix(T.SIT, SLEEP(i)), 0); });
      C = { cam: v3(AX + 1.5, 1.4, -4.2), look: v3(AX, 1.6, -8), fov: 44, raw: true }; STICK('score', '21 – 0', vs('won') + 0.3, { size: 110, color: '#ffd23a' }); break; }
    case 11: { partyStreet(t, t > vs('first') + 1.2); confetti.visible = true; const walkU = clamp((t - vs('first')) / 2.5);
      put(benny, -1 + walkU * 1, 4 - walkU * 5, Math.PI, 0); act(benny, t > vs('seriously') - 0.2 ? 'bored' : 'beam', mix(walkU < 1 ? { legL: Math.sin(t * 8) * 0.5, legR: -Math.sin(t * 8) * 0.5 } : {}, talkBeats(t, VO.seriously)), 0.4);
      if (t > vs('first') + 1.2) { grandma.visible = true; put(grandma, -3, -10.0, 0, 0.7); grandma.rotation.z = 0; act(grandma, 'sleep', { headX: 0.5 }, 0); policeDog.visible = true; policeDog.position.set(1.5, 0, -4); policeDog.userData.pose(t, { mode: 'lie', sleepy: 1 }); }
      if (t < vs('first') + 1.2) C = { cam: v3(0, 2.0, 7.5), look: v3(0, 1.6, -4), fov: 50, raw: true }; else if (t < vs('seriously') - 0.08) C = { cam: v3(3, 3.6, 5), look: v3(-1, 0.4, -6), fov: 50, raw: true }; else { benny.rotation.y = 0; C = cuCam(benny, { dir: 0, d: 4.2, ly: -0.6 }); }
      if (t > vs('first') + 1.4) if (t < vs('seriously') - 0.08) STICK('zz2', 'Zzz…', vs('first') + 1.4, { size: 90, color: '#ffffff', dur: 3, y: 300 }); break; }
    case 12: { partyStreet(t, true); put(benny, 0, -1, 0, 0); act(benny, 'smug', { armRx: -0.6 }, 0.4); dribble(benny, t); C = { cam: v3(0, 2.4, 6.5), look: v3(0, 1.4, -3), fov: 48, raw: true }; break; }
  }
  const out = where === 'street'; ns.visible = out || where === 'court'; if (ns.visible) ns.userData.update(t, camera);
  lasers.forEach(l => l.visible = out && sc.id !== 11 && sc.id !== 12); foam.visible = out; confetti.visible = out; rain.visible = where === 'court' && sc.id === 6;
  if (out) updateAll(streetLife, t); else if (where === 'court') { updateAll(courtLife, t); if (rain.visible) rain.userData.update(t); } else updateAll(arenaLife, t);
  crowdA.forEach(a => a.visible = where === 'arena');
  flashes(t, [ve('huss3') + 0.1]);
  if (!C) C = { cam: v3(0, 3, 10), look: v3(0, 2, -10), fov: 50, raw: true };
  if (window.COVER) { hideAll(); where = 'court'; put(benny, CX, -3.5, 0.2, 0); act(benny, 'determined', dribblePose(1.0), 0.1); dribble(benny, 1.0); C = cuCam(benny, { dir: 0.25, d: 5.2, ly: -0.6 }); }
  if (window.CAMOVR) C = window.CAMOVR(t, C, v3);
  lens.set(lo); const r = T.finish(t, C, { mood, inside, night, HL, shake, bloom: out ? 0.6 : 0.35, lift: where === 'arena' ? 0.85 : undefined }); cut.update(t); return r;
};
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;

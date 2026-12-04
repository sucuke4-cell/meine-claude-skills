// mars1 "The Mars Incident" — trend batch 2026-12-04 (inspired by the "Mars Incident 2011" meme; own fictional crew, no real streamers).
// humor: strong. Found-footage LIVESTREAM look (REC dot, viewer count, chat bubbles, battery) over "Mars"… which is Grandma June's backyard
// sandbox with red play sand (x 0). The camera stays low and close until "the camera zoomed out" → garden, fence, house, Grandma at the door.
// Skill pass (MANDATORY): background → backyard house + fence + trees + neighbour roofs for the reveal, Mars sky/fog for the fake (big-worlds,
//   mood-skies); life → blowing sand, sandstorm particles, birds in the reveal (living-worlds); props → cardboard rocket with marker drawings,
//   ring light, snack box, selfie stick, bubble helmets (object-craft, hand-props); comedy → escalation + the zoom-out twist (storytime-comedy);
//   cuts → glitch on the sandstorm, whips (cuts-and-camera); lens → phone-camera look (grain, CA) (cinematic-lens); end card.
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { v3, mat, makeSky, cloudField, treeRound, building, contactShadow, canvasTex } from '../../shared/world_kit.js';
import { rbox } from '../../shared/prop_kit.js';
import { birds, updateAll } from '../../shared/life_kit.js';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { rimShade } from '../../shared/light_kit.js';
import { E, clamp, lerp } from '../../shared/motion_kit.js';
import { cuts } from '../../shared/cut_kit.js';
import { talkBeats } from '../../shared/body_kit.js';
import { addLens } from '../../shared/lens_kit.js';
import { endCard } from '../../shared/comeback_kit.js';
import { useCanvas } from '../../shared/impact_fx.js';
import { handPos } from '../../shared/hand_kit.js';
import { setupStage, storyTools, roleHL } from '../../shared/story_kit.js';
const VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur;
const stage = await setupStage(TL, { far: 3000 }); const { scene, camera } = stage; useCanvas(stage.renderer.domElement);
const marsSky = makeSky(0xc85a2a, 0xf0a060, 2500), daySky = makeSky(0x6aa8e8, 0xf0e8d8, 2500); scene.add(marsSky, daySky); stage.sky = daySky;
const clouds = cloudField(8, 900, 140, 5); scene.add(clouds); scene.fog = new THREE.Fog(0xd8804a, 6, 40);
const txt = (w, h, draw) => { const t = canvasTex(w, h, draw); t.colorSpace = THREE.SRGBColorSpace; return t; };
const hash = i => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
// ================= THE BACKYARD =================
const grassT = txt(256, 256, (g, W, H) => { g.fillStyle = '#5a9a3a'; g.fillRect(0, 0, W, H); for (let i = 0; i < 4000; i++) { g.fillStyle = hash(i) < 0.5 ? 'rgba(120,180,70,0.4)' : 'rgba(40,90,30,0.4)'; g.fillRect(hash(i * 3) * W, hash(i * 5) * H, 1, 3); } }); grassT.wrapS = grassT.wrapT = THREE.RepeatWrapping; grassT.repeat.set(20, 20);
const yard = new THREE.Group(); scene.add(yard);   // everything that gives the backyard away: hidden while we are 'on Mars' (first stills showed the house)
const lawn = new THREE.Mesh(new THREE.PlaneGeometry(80, 80), new THREE.MeshStandardMaterial({ map: grassT, roughness: 1 })); lawn.rotation.x = -Math.PI / 2; lawn.receiveShadow = true; yard.add(lawn);
const marsFar = new THREE.Mesh(new THREE.PlaneGeometry(400, 400, 80, 80).rotateX(-Math.PI / 2), null); { const p = marsFar.geometry.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), r = Math.hypot(x, z); p.setY(i, r < 2.7 ? 0.1 : 0.1 + Math.sin(x * 0.3) * Math.cos(z * 0.25) * Math.min(1.5, (r - 2.7) * 0.15) + Math.sin(x * 0.07 + z * 0.05) * Math.min(4, (r - 2.7) * 0.1)); } marsFar.geometry.computeVertexNormals(); }
scene.add(marsFar);
// sandbox 5 × 5 m: wooden frame + red play sand with dunes (vertex noise) + pebbles as "Mars rocks"
const sandG = new THREE.PlaneGeometry(4.8, 4.8, 60, 60); sandG.rotateX(-Math.PI / 2); { const p = sandG.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i); p.setY(i, 0.18 + Math.sin(x * 2.1) * 0.035 + Math.cos(z * 1.7 + x) * 0.03 + Math.sin(x * 7 + z * 5) * 0.008); } sandG.computeVertexNormals(); }
const sandT = txt(256, 256, (g, W, H) => { g.fillStyle = '#c0582a'; g.fillRect(0, 0, W, H); for (let i = 0; i < 6000; i++) { const k = hash(i); g.fillStyle = k < 0.5 ? `rgba(230,130,70,${0.3})` : `rgba(120,40,20,${0.25})`; g.fillRect(hash(i * 3) * W, hash(i * 5) * H, 1.5, 1.5); } }); sandT.wrapS = sandT.wrapT = THREE.RepeatWrapping; sandT.repeat.set(6, 6);
const sandMat = new THREE.MeshStandardMaterial({ map: sandT, roughness: 1 }); marsFar.material = sandMat; const sand = new THREE.Mesh(sandG, sandMat); sand.receiveShadow = true; scene.add(sand);
const frameM = mat(0xa07040, { roughness: 0.85 }); for (const [x, z, w, d] of [[0, -2.5, 5.2, 0.2], [0, 2.5, 5.2, 0.2], [-2.5, 0, 0.2, 5.2], [2.5, 0, 0.2, 5.2]]) { const b = rbox(w, 0.32, d, 0.03, frameM); b.position.set(x, 0.16, z); yard.add(b); }
const rockM = new THREE.MeshStandardMaterial({ color: 0x7a3a20, roughness: 0.95, flatShading: true });
for (let i = 0; i < 26; i++) { const r = new THREE.Mesh(new THREE.DodecahedronGeometry(0.03 + hash(i) * 0.09, 0), rockM); r.position.set((hash(i * 3) - 0.5) * 4.4, 0.2, (hash(i * 5) - 0.5) * 4.4); r.scale.y = 0.6; scene.add(r); }
// cardboard rocket "VEX-1"
const cardT = txt(512, 512, (g, W, H) => { g.fillStyle = '#c8a070'; g.fillRect(0, 0, W, H); for (let y = 0; y < H; y += 10) { g.fillStyle = 'rgba(90,60,30,0.12)'; g.fillRect(0, y, W, 3); } g.strokeStyle = '#1a1a1a'; g.lineWidth = 7; g.fillStyle = '#1a1a1a'; g.font = 'bold 76px Comic Sans MS, Arial'; g.fillText('VEX-1', 150, 150);
  g.beginPath(); g.arc(256, 300, 56, 0, 7); g.stroke(); g.fillStyle = '#3a8ad8'; g.beginPath(); g.arc(256, 300, 48, 0, 7); g.fill(); g.fillStyle = '#d83a3a'; g.font = 'bold 40px Arial'; g.fillText('★ MARS OR BUST ★', 60, 440); g.fillStyle = '#c0c0c0'; g.fillRect(380, 30, 90, 40); g.fillStyle = '#1a1a1a'; g.font = '22px Arial'; g.fillText('TAPE', 392, 58); });
const rocket = new THREE.Group(); { const cm = new THREE.MeshStandardMaterial({ map: cardT, roughness: 0.95 }); const body = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 1.9, 20), cm); body.position.y = 1.15; rocket.add(body);
  const nose = new THREE.Mesh(new THREE.ConeGeometry(0.42, 0.7, 20), mat(0xd83a3a, { roughness: 0.9 })); nose.position.y = 2.45; rocket.add(nose);
  for (let i = 0; i < 3; i++) { const fin = rbox(0.04, 0.55, 0.4, 0.01, mat(0xd83a3a, { roughness: 0.9 })); const a = i / 3 * Math.PI * 2; fin.position.set(Math.cos(a) * 0.44, 0.45, Math.sin(a) * 0.44); fin.rotation.y = -a; rocket.add(fin); }
  const door = rbox(0.42, 0.7, 0.04, 0.01, mat(0x9a7a50)); door.position.set(0, 0.85, 0.43); rocket.add(door); }
rocket.position.set(-1.2, 0.18, -1.0); scene.add(rocket);
const ringLight = new THREE.Group(); { const ring = new THREE.Mesh(new THREE.TorusGeometry(0.28, 0.04, 10, 32), new THREE.MeshStandardMaterial({ color: 0xffffff, emissive: 0xffffff, emissiveIntensity: 1.5 })); ringLight.add(ring); const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.015, 0.015, 0.9, 6), mat(0x1a1a1a)); pole.position.y = -0.6; ringLight.add(pole); } scene.add(ringLight);
const snackBox = new THREE.Group(); { const b = rbox(0.34, 0.24, 0.24, 0.02, new THREE.MeshStandardMaterial({ map: txt(256, 128, (g, W, H) => { g.fillStyle = '#f4c23a'; g.fillRect(0, 0, W, H); g.fillStyle = '#d83a3a'; g.font = 'bold 52px Arial'; g.textAlign = 'center'; g.fillText('SNACKS', W / 2, 80); }) })); snackBox.add(b); } scene.add(snackBox);
const stick = new THREE.Group(); { const s = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.75, 6), mat(0x1a1a1a, { metalness: 0.5 })); s.position.y = 0.375; stick.add(s); const ph = rbox(0.09, 0.16, 0.015, 0.01, mat(0x2a2a30)); ph.position.y = 0.78; stick.add(ph); } scene.add(stick);
// the reveal: house with a back door, fence, trees, neighbour houses
const house = building({ w: 10, h: 6, d: 8, wallColor: 0xe8d8b8, roofColor: 0x8a4a3a, wall: 'siding', windowRows: 2, windowCols: 3, lit: 0.2, doorSide: 1, chimney: true, seed: 901 }); house.position.set(0, 0, -11); yard.add(house);
const porch = rbox(3, 0.3, 1.6, 0.03, mat(0x9a7a5a)); porch.position.set(0, 0.15, -6.3); yard.add(porch);
const fenceM = mat(0xf0ece4); for (let i = 0; i < 60; i++) { const a = i / 60; const x = -12 + a * 24; const p = rbox(0.12, 1.4, 0.04, 0.01, fenceM); p.position.set(x, 0.7, 8); yard.add(p); const q = rbox(0.12, 1.4, 0.04, 0.01, fenceM); q.position.set(-12, 0.7, -10 + a * 18); q.rotation.y = Math.PI / 2; yard.add(q); const r = q.clone(); r.position.x = 12; yard.add(r); }
for (const [x, z, s] of [[-8, -4, 1], [8, -6, 2], [-9, 5, 3], [9, 4, 4]]) { const tr = treeRound(s + 40, 1.4); tr.position.set(x, 0, z); yard.add(tr); }
for (const [x, c] of [[-16, 0xc8b8a8], [16, 0xb8c8d8]]) { const b = building({ w: 9, h: 6, d: 8, wallColor: c, roofColor: 0x5a4a4a, wall: 'siding', windowRows: 2, windowCols: 2, lit: 0.2, doorSide: 1, chimney: false, seed: 910 + x }); b.position.set(x, 0, -10); yard.add(b); }
const sky2Birds = birds(5, v3(0, 14, -10), 12, 6); scene.add(sky2Birds);
const dust = (() => { const N = 900, geo = new THREE.BufferGeometry(), pos = new Float32Array(N * 3); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); const p = new THREE.Points(geo, new THREE.PointsMaterial({ color: 0xe8904a, size: 0.035, transparent: true, opacity: 0.8 })); p.frustumCulled = false;
  p.userData.update = (t, k) => { for (let i = 0; i < N; i++) { pos[i * 3] = ((hash(i) * 6 + t * (1 + k * 5) * (0.6 + hash(i * 3))) % 6) - 3; pos[i * 3 + 1] = 0.2 + hash(i * 5) * (0.3 + k * 1.6); pos[i * 3 + 2] = (hash(i * 7) - 0.5) * 5; } geo.attributes.position.needsUpdate = true; p.material.opacity = 0.25 + k * 0.6; }; scene.add(p); return p; })();
// ================= CAST: five kids in bubble helmets, the "alien", Grandma =================
const helmetM = new THREE.MeshPhysicalMaterial({ color: 0xffffff, transparent: true, opacity: 0.18, roughness: 0.02, metalness: 0, clearcoat: 1, depthWrite: false });
const mk = (name, o, helmet = true) => { const a = makeBlockAvatar({ elbows: true, ...o }); a.name = name; a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x * 0.5));
  if (helmet) { const h = new THREE.Mesh(new THREE.SphereGeometry(1.05, 24, 18), helmetM); h.position.y = 0.1; a.userData.P.head.add(h); const ring = new THREE.Mesh(new THREE.TorusGeometry(0.72, 0.1, 8, 24), mat(0xd8d8e0, { metalness: 0.6 })); ring.rotation.x = Math.PI / 2; ring.position.y = -0.62; a.userData.P.head.add(ring); }
  scene.add(a); rimShade(a); return a; };
const SUIT = c => ({ shirt: 'puffer', color: c, sleeve: c, pants: c, shoes: 0xf4f4f4 });
const vex = mk('Vex', { seed: 951, scale: 0.2, skin: 0xf2d0b0, ...SUIT(0xf4f4f4), hair: { style: 'swoop', color: 0x3a6ad8 }, face: {} });
const kiki = mk('Kiki', { seed: 952, scale: 0.19, skin: 0xc8946a, ...SUIT(0xff6ab0), hair: { style: 'long', color: 0x1a100a }, lashes: true, face: {} });
const bo = mk('Bo', { seed: 953, scale: 0.21, skin: 0x8a5a3a, ...SUIT(0xf4c23a), hair: { style: 'curly', color: 0x1a100a }, face: {} });
const jax = mk('Jax', { seed: 954, scale: 0.2, skin: 0xe0b890, ...SUIT(0x3ab07a), hair: { style: 'slick', color: 0x6a3a1a }, glasses: 'sunglasses', face: {} });
const pip = mk('Pip', { seed: 955, scale: 0.18, skin: 0xf0d0b8, ...SUIT(0x8a5ad8), hair: { style: 'bob', color: 0xd8b060 }, freckles: true, face: {} });
const milo = mk('Milo (alien)', { seed: 956, scale: 0.15, skin: 0x7ad84a, shirt: 'tee', color: 0x5ab83a, sleeve: 0x5ab83a, pants: 0x5ab83a, shoes: 0x3a8a2a, face: {} }, false);
for (const s of [-1, 1]) { const an = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 0.8, 6), mat(0x3a8a2a)); an.position.set(s * 0.3, 0.95, 0); an.rotation.z = -s * 0.3; milo.userData.P.head.add(an); const b = new THREE.Mesh(new THREE.SphereGeometry(0.12, 10, 8), new THREE.MeshStandardMaterial({ color: 0xf4f43a, emissive: 0xc8c83a, emissiveIntensity: 0.8 })); b.position.set(s * 0.42, 1.35, 0); milo.userData.P.head.add(b); }
const june = mk('Grandma June', { seed: 957, scale: 0.34, skin: 0xf0d0b8, shirt: 'coat', color: 0xd88a5a, sleeve: 0xd88a5a, apron: 0xf4f0e8, pants: 0x4a3a3a, hair: { style: 'bun', color: 0xe8e8e8 }, glasses: 'round', blush: true, face: {} }, false);
const ladle = new THREE.Group(); { const h = new THREE.Mesh(new THREE.CylinderGeometry(0.015, 0.015, 0.4, 6), mat(0xc8c8d0, { metalness: 0.8 })); h.position.y = 0.2; ladle.add(h); const c = new THREE.Mesh(new THREE.SphereGeometry(0.07, 12, 8, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2), mat(0xc8c8d0, { metalness: 0.8 })); ladle.add(c); } scene.add(ladle);
const KIDS = [vex, kiki, bo, jax, pip];
const ALL = [...KIDS, milo, june];
const lens = addLens(stage);
const end = endCard({ t0: vs('you') + 0.3, teaser: 'Comment 🚀 if you would go to Mars for views', cta: 'FOLLOW', share: 'Tag your crew' });
const T = storyTools(stage, TL, { V: [vex], K: [kiki], G: [june] }); const { put, act, headP } = T;
const HL = roleHL({ gold: /vex|milo/i, key: /mars|live|views/i, red: /stole|took|deleted|storm/i, green: /dinner/i });
const CUTS = [['whip', vs('five') - 0.08], ['whip', vs('ring') - 0.08], ['whip', vs('snacks') - 0.08], ['glitch', vs('storm') - 0.06], ['glitch', vs('stole') - 0.06], ['whip', vs('alien') - 0.08], ['zoomBlur', vs('more') - 0.06], ['whip', vs('dinner') - 0.08]];
const cut = cuts(stage.renderer.domElement, CUTS);
const mix = (...ps) => ps.reduce((a, p) => { for (const k in p) a[k] = (a[k] || 0) + (p[k] || 0); return a; }, {});
const cuCam = (av, o = {}) => { const h = headP(av), k = av.scale.x / 0.4, yaw = av.rotation.y + (o.dir ?? 0), d = (o.d ?? 4.6) * k; return { cam: h.clone().add(v3(Math.sin(yaw) * d, (o.h ?? 0.15) * k, Math.cos(yaw) * d)), look: h.clone().add(v3(0, (o.ly ?? -0.45) * k, 0)), fov: o.fov ?? 36, raw: true }; };
const STICK = (id, text, t0, o = {}) => T.S(id, text, null, t0, { x: o.x ?? 540, y: o.y ?? 430, dur: o.dur ?? 1.3, size: o.size ?? 82, color: o.color ?? '#ffd24a', rot: o.rot ?? -5, anim: 'auto' });
const SY = 0.18; // sand height
// ---------- livestream overlay (DOM) ----------
const ov = document.createElement('div'); ov.style.cssText = 'position:absolute;inset:0;pointer-events:none;font-family:Arial,sans-serif;color:#fff';
ov.innerHTML = `<div id="lv" style="position:absolute;top:150px;left:50px;display:flex;gap:16px;align-items:center;font:bold 46px Arial"><span style="background:#ff2a4a;padding:6px 18px;border-radius:10px">● LIVE</span><span id="vw" style="background:rgba(0,0,0,.5);padding:6px 18px;border-radius:10px">👁 1,204</span></div>
<div id="who" style="position:absolute;top:230px;left:50px;font:bold 40px Arial;text-shadow:0 2px 6px #000">@vex_official</div>
<div id="bat" style="position:absolute;top:156px;right:50px;font:bold 40px Arial;background:rgba(0,0,0,.5);padding:6px 16px;border-radius:10px">🔋 12%</div>
<div id="chat" style="position:absolute;left:40px;bottom:330px;width:620px;display:flex;flex-direction:column;gap:12px;font:bold 34px Arial"></div>
<div id="nosig" style="position:absolute;top:46%;left:0;right:0;text-align:center;font:bold 90px Arial;display:none;text-shadow:0 4px 12px #000">📶 NO SIGNAL</div>`;
document.body.appendChild(ov); const $ = id => ov.querySelector('#' + id);
const CHAT = [[0.5, 'pip_fan99', 'MARS??? 😱'], [1.4, 'kyle.b', 'is that cardboard'], [3.0, 'moonboi', 'W stream'], [5.6, 'lil_ana', 'the ring light 💀'], [8.3, 'snackattack', 'NOT THE SNACKS'], [10.6, 'xx_gamer', 'lag??'], [13.4, 'kyle.b', 'its definitely cardboard'],
  [15.7, 'alienfan', '👽👽👽'], [16.5, 'moonboi', 'alien >>> vex'], [18.2, 'lil_ana', 'he got 2M 😭'], [19.2, 'grandma_june', 'dinner is at 6']];
const chatHTML = t => CHAT.filter(c => c[0] <= t).slice(-4).map(([, u, m]) => `<div style="background:rgba(0,0,0,.55);padding:8px 16px;border-radius:14px"><span style="color:#ffd23a">${u}</span> ${m}</div>`).join('');
const hideAll = () => { ALL.forEach(a => { a.visible = false; a.rotation.set(0, 0, 0); }); ringLight.visible = snackBox.visible = stick.visible = ladle.visible = false; };
const holdStick = (av, back = 0.0) => { av.updateMatrixWorld(true); const h = handPos(av, 'R'); stick.visible = true; stick.position.copy(h); stick.rotation.set(-0.9 - back, av.rotation.y, 0); };
let lastChat = '';

window.renderAt = function (t) {
  T.begin(t); hideAll(); end.update(t);
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1];
  let C, mars = true, live = true, storm = 0, lo = { t, grain: 0.06, ca: 0.5 }, viewers = 1204 + Math.floor(t * 37), who = '@vex_official';
  const u = clamp((t - sc.start) / (sc.end - sc.start));
  const crewLine = (face = 'beam') => KIDS.forEach((k, i) => { put(k, -0.3 + i * 0.55, 0.4 + (i % 2) * 0.3, -0.15 + i * 0.07, SY); act(k, face, i === 0 ? { armRx: -2.6, armRz: 0.3 } : { armLz: -2.4, armRz: i % 2 ? 2.4 : 0.2 }, 0.5); });
  switch (sc.id) {
    case 1: { put(vex, 0.4, 0.8, 0, SY); act(vex, 'beam', mix({ armRx: -1.9, armRz: 0.25, elbowRx: -0.3 }, talkBeats(t, VO.live)), 0.6); holdStick(vex); put(bo, -0.4, -0.2, 0.3, SY); act(bo, 'laugh', { armLz: -2.5 }, 0.5);
      C = cuCam(vex, { dir: 0.0, d: 2.6, h: 0.35, ly: -0.25, fov: 52 }); break; }
    case 2: { crewLine('beam'); C = { cam: v3(0.8, 0.5, 4.6), look: v3(0.8, 0.45, 0.4), fov: 50, raw: true }; break; }
    case 3: { put(jax, -1.2, -0.25, Math.PI, SY); put(bo, -0.2, -0.9, -Math.PI / 2 - 0.4, SY); act(jax, 'determined', { armLx: -1.6, armRx: -1.6, bodyX: 0.25 }, 0.5); act(bo, 'confused', { armRx: -1.0 }, 0.4);
      ringLight.visible = true; ringLight.position.set(-1.2, 1.05, -0.5); ringLight.rotation.set(0, 0, Math.PI / 2 + Math.sin(t * 9) * 0.06);
      C = { cam: v3(-0.9, 0.8, 1.6), look: v3(-1.1, 0.8, -0.5), fov: 48, raw: true }; STICK('stuck', 'STUCK', vs('ring') + 0.9, { color: '#ffffff', size: 90 }); break; }
    case 4: { const k = clamp((t - vs('snacks') - 0.3) / 1.8); snackBox.visible = true; snackBox.position.set(lerp(0.2, 2.2, k), SY + 0.12 + Math.abs(Math.sin(k * 9)) * 0.15, lerp(0.6, -1.6, k)); snackBox.rotation.set(k * 6, k * 4, k * 3);
      put(pip, lerp(0.6, 1.8, k * 0.8), lerp(0.0, -1.3, k * 0.8), 2.4, SY); act(pip, 'scared', { armRx: -2.2, armLx: -0.8, legL: Math.sin(t * 6) * 0.5, legR: -Math.sin(t * 6) * 0.5 }, 0.5);
      storm = 0.3; C = { cam: v3(-0.8, 0.6, 2.4), look: v3(1.1, 0.35, -0.7), fov: 50, raw: true }; break; }
    case 5: { storm = 1; crewLine('scared'); KIDS.forEach(k => { act(k, 'scared', { armLx: -1.6, armRx: -1.6, elbowLx: -1.4, elbowRx: -1.4 }, 0.6); });
      C = { cam: v3(0.8 + Math.sin(t * 30) * 0.02, 0.5, 4.0), look: v3(0.8, 0.45, 0.3), fov: 50, raw: true }; $('nosig').style.display = t > vs('storm') + 0.9 ? 'block' : 'none'; if (t > vs('storm') + 0.9) live = false; break; }
    case 6: { storm = 0.25; put(kiki, 0.3, 0.6, 0.2, SY); act(kiki, 'scared', mix({ armRx: -1.2, elbowRx: -1.2, headY: 0.4 }, talkBeats(t, VO.stole)), 0.5); C = cuCam(kiki, { dir: 0.15, d: 2.8, ly: -0.3, fov: 46 }); break; }
    case 7: { who = '@ALIEN_OFFICIAL 👽'; viewers = 2100000 + Math.floor((t - sc.start) * 41000); put(milo, 1.3, -0.8, -0.5, SY); act(milo, 'beam', { armRx: -1.9, armRz: 0.25, elbowRx: -0.3, armLz: -2.4 }, 0.8); holdStick(milo);
      C = cuCam(milo, { dir: 0.0, d: 3.2, h: 0.5, ly: -0.3, fov: 52 }); break; }
    case 8: { put(vex, 0.4, 0.8, 0, SY); act(vex, 'angry', mix({ armLz: -0.8, armRz: 0.8 }, talkBeats(t, VO.more)), 0.7); C = cuCam(vex, { dir: 0.1, d: 2.7, ly: -0.3, fov: 46 }); break; }
    case 9: { const z = E.inOut(u); mars = z < 0.45; live = z < 0.25; crewLine('confused'); put(milo, 1.3, -0.8, -0.5, SY); act(milo, 'beam', { armLz: -2.4 }, 0.5);
      C = { cam: v3(lerp(0.8, 4, z), lerp(0.5, 9, z), lerp(4.6, 13, z)), look: v3(lerp(0.8, 0, z), lerp(0.45, 0, z), lerp(0.4, -1.5, z)), fov: lerp(50, 46, z), raw: true }; break; }
    case 10: { mars = false; live = false; crewLine('surprise'); KIDS.forEach(k => { k.rotation.y = Math.PI; act(k, 'surprise', {}, 0.4); }); put(milo, 1.3, -0.8, Math.PI, SY); act(milo, 'beam', { armRx: -2.7 }, 0.5);
      put(june, 0, -6.2, 0, 0.3); act(june, 'beam', mix({ armRx: -2.4, armRz: 0.2 }, talkBeats(t, VO.dinner)), 0.5); june.updateMatrixWorld(true); ladle.visible = true; ladle.position.copy(handPos(june, 'R')); ladle.rotation.set(Math.PI, 0, 0);
      C = u < 0.55 ? cuCam(june, { dir: 0, d: 4.2, ly: -0.4 }) : { cam: v3(0.5, 1.4, 4.5), look: v3(0, 0.8, -3), fov: 50, raw: true }; break; }
    case 11: { mars = false; live = false; KIDS.forEach((k, i) => { const w = clamp(u * 1.4 - i * 0.08); put(k, lerp(-0.3 + i * 0.55, -0.6 + i * 0.3, w), lerp(0.4, -5.6, w), Math.PI, w > 0.05 ? 0 : SY); act(k, 'beam', { legL: Math.sin(t * 8 + i) * 0.5, legR: -Math.sin(t * 8 + i) * 0.5 }, 0.5); });
      put(milo, 1.3, -0.8, 0, SY); act(milo, 'beam', { armRx: -2.7, armRz: 0.3 + Math.sin(t * 9) * 0.3 }, 0.5); put(june, 0, -6.2, 0, 0.3); act(june, 'beam', { armLz: -0.3 }, 0.3);
      C = { cam: v3(lerp(3, 5, u), lerp(5, 7, u), lerp(10, 12, u)), look: v3(0, 0.8, -2.5), fov: 46, raw: true }; break; }
  }
  marsSky.visible = mars; daySky.visible = !mars; yard.visible = !mars; marsFar.visible = mars; stage.sky = mars ? marsSky : daySky; clouds.visible = !mars; sky2Birds.visible = !mars;
  scene.fog.color.setHex(mars ? 0xd8804a : 0xe0e8f0); scene.fog.near = mars ? 3 + (1 - storm) * 4 : 60; scene.fog.far = mars ? 14 + (1 - storm) * 30 : 600;
  dust.visible = mars; if (mars) dust.userData.update(t, storm); else updateAll([sky2Birds], t);
  const on = live && !window.NOHUD; ov.style.display = on || ($('nosig').style.display === 'block' && !window.NOHUD) ? 'block' : 'none';
  if (sc.id !== 5) $('nosig').style.display = 'none';
  $('vw').textContent = '👁 ' + viewers.toLocaleString('en-US'); $('who').textContent = who; $('bat').textContent = '🔋 ' + Math.max(1, 12 - Math.floor(t / 3)) + '%';
  const ch = chatHTML(t - 0.0); if (ch !== lastChat) { $('chat').innerHTML = ch; lastChat = ch; } $('chat').style.display = live ? 'flex' : 'none'; $('lv').style.display = $('who').style.display = live ? '' : 'none';
  if (!C) C = { cam: v3(0, 1, 4), look: v3(0, 0.4, 0), fov: 50, raw: true };
  if (window.COVER) { hideAll(); crewLine('beam'); C = { cam: v3(0.9, 0.35, 2.4), look: v3(0.2, 0.42, -0.4), fov: 56, raw: true }; }
  if (window.CAMOVR) C = window.CAMOVR(t, C, v3);
  if (!mars) lo.grain = 0.03; lens.set(lo); const r = T.finish(t, C, { mood: mars ? 'golden' : 'bright', inside: false, night: 0, HL, bloom: 0.3 }); cut.update(t); return r;
};
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;

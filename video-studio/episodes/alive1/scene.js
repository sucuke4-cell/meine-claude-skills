// "In This World, Things Come Alive on Their 100th Birthday…" — Willowmere.
// Street with Grandma June's house (x 0) · Bike hill (x 60) · Mr. Okafor's kitchen (x 2600) · June's living room with the piano (x 2400).
// New in this episode: pace-and-polish (fast VO, 2-3 shots per sentence, light rig with mood per beat + rim light on everyone),
// alive_kit (objects with eyes that wake, blink, look, feel), melody.json → piano keys press in sync with the music.
const TL = await (await fetch('./timeline.json')).json();
const MEL = await (await fetch('./melody.json')).json();
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { makeBlockAvatar, setBlockFace } from '../../shared/avatars_block.js';
import { v3, lerpV, faceTo, mat, setupRenderer, setupComposer, makeSky, cloudField, contactShadow, treeRound, building, canvasTex } from '../../shared/world_kit.js';
import { room, rug, shelf, counter, fridge, streetLamp, sign } from '../../shared/interior_kit.js';
import { makeWorld } from '../../shared/city_kit.js';
import { TEX, texMat, grassTufts, scatter } from '../../shared/detail_kit.js';
import { addStylePass, kineticTitle, hideOverlays } from '../../shared/style_kit.js';
import { safeCam, kick } from '../../shared/camera_kit.js';
import { initHUD, popWord, sticker, toScreen } from '../../shared/hud_kit.js';
import { E, clamp, lerp, idle, walk, travel, gestureW, take, mixPose, addPose, applyBlock, faceFrame, camBreath, bounce, arc, hash } from '../../shared/motion_kit.js';
import { birds, windSway, smoke, motes, leaves, dog, updateAll } from '../../shared/life_kit.js';
import { lightRig, rimShade, RIM, MOODS } from '../../shared/light_kit.js';
import { addEyes, wakeCurve } from '../../shared/alive_kit.js';

const W = 1080, H = 1920, VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur;
const renderer = setupRenderer(W, H); const scene = new THREE.Scene();
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.3;
const camera = new THREE.PerspectiveCamera(55, W / H, 0.1, 3000); scene.add(camera);
const { composer, bloom } = setupComposer(renderer, scene, camera, W, H, { contrast: 0.24, vibrance: 0.42 }); const style = addStylePass(composer, W, H);
const rig = lightRig(scene, { mood: 'bright', shadowSize: 26 });
initHUD();
const loader = new GLTFLoader();
const glb = async (n, s = 1.8) => { const g = (await loader.loadAsync(`./models/${n}.glb`)).scene; g.scale.setScalar(s); g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } }); return g; };
const [pianoM, toasterM, bikeM, teapotM, clockM, chairM, lampM, mailM] = await Promise.all(['piano', 'toaster', 'bicycle', 'teapot', 'clock', 'armchair', 'lamp', 'mailbox'].map(n => glb(n)));
const node = (g, n) => g.getObjectByName(n);
const sky = makeSky(0x4a9ef0, 0xfff0dc, 2600); scene.add(sky); const clouds = cloudField(14, 900, 110, 9); scene.add(clouds);
scene.fog = new THREE.Fog(0xf0e4d4, 140, 900);

// ================= WILLOWMERE (big town) — Grandma June's street (x 0) and the bike hill (x 60) =================
const HILL = 60;
const town = makeWorld({ center: v3(0, 0, 0), radius: 200, style: 'town', seed: 77, clear: [{ x: 0, z: -6, r: 24 }, { x: HILL + 8, z: -6, r: 22 }] }); scene.add(town.group);
const june = building({ w: 6, h: 4.6, d: 5, wallColor: 0xf0e0c0, roofColor: 0x7a3a3a, roofKind: 'gable', wall: 'siding', windowRows: 2, windowCols: 2, lit: 0.6, chimney: true, seed: 91 }); june.scale.setScalar(1.55); june.position.set(0, 0, -16); scene.add(june);
const porch = new THREE.Mesh(new THREE.BoxGeometry(7, 0.3, 3), texMat(TEX.sidewalk(0xb0a090, 4), 2, 1)); porch.position.set(0, 0.15, -10.6); porch.receiveShadow = true; scene.add(porch);
[[-15, 0xa8c8a0, 'plaster', 'hip', 92], [15, 0xd89a7a, 'brick', 'gable', 93]].forEach(([x, c, w, rk, s]) => { const b = building({ w: 6, h: 4.6, d: 5, wallColor: c, roofColor: 0x4a4a5a, roofKind: rk, wall: w, windowRows: 2, windowCols: 2, lit: 0.5, seed: s }); b.scale.setScalar(1.55); b.position.set(x, 0, -16); scene.add(b); });
[[-9, 0xc8b0e0, 'siding'], [9, 0xe8d090, 'plaster']].forEach(([x, c, w], i) => { const b = building({ w: 6, h: 4.6, d: 5, wallColor: c, roofColor: 0x5a3a3a, roofKind: 'hip', wall: w, windowRows: 2, windowCols: 2, lit: 0.5, seed: 95 + i }); b.scale.setScalar(1.55); b.position.set(x, 0, 12); b.rotation.y = Math.PI; scene.add(b); });
const ptable = new THREE.Group(); { const top = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.55, 0.06, 24), mat(0xf4f0e8)); top.position.y = 1.05; const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.1, 1.0, 10), mat(0xf4f0e8)); leg.position.y = 0.52; ptable.add(top, leg); } ptable.position.set(2.4, 0.3, -10.4); scene.add(ptable);
const teapot = teapotM; teapot.scale.setScalar(2.2); teapot.position.set(2.4, 1.38, -10.4); scene.add(teapot);
const mailbox = mailM; mailbox.position.set(-3.4, 0, -8.0); scene.add(mailbox); const mailDoor = node(mailbox, 'maildoor'); const mdY = mailDoor.position.y, mdZ = mailDoor.position.z;
const lamps = [-20, -6, 8, 22].map(x => { const l = streetLamp(); l.scale.setScalar(1.5); l.position.set(x, 0.16, -5.6); scene.add(l); return l; });
const streetLife = [birds(8, v3(0, 30, -30), 28, 6), smoke(v3(4.2, 9.6, -17.5), { height: 5 }), leaves(40, { x0: -18, x1: 18, y0: 0.2, y1: 6, z0: -12, z1: 2 }, undefined, 5)];
streetLife.forEach(o => scene.add(o));
[[-24, -11], [-5, -11.6], [6.5, -11.6], [24, -11]].forEach(([x, z], i) => { const t = treeRound(i + 30, 1.0); t.position.set(x, 0, z); scene.add(t); streetLife.push(windSway(t, i)); });
scene.add(grassTufts(600, { x0: -26, x1: 26, z0: -12.6, z1: -8.8 }, { flowers: 0.22, keepOut: (x, z) => Math.abs(x) < 3.6, seed: 41 }));
scene.add(scatter(120, { x0: -26, x1: 26, z0: -7.6, z1: -4.6 }, { flat: true, colors: [0xd8a030, 0xc8602a, 0xb08a3a, 0x8a8478], seed: 7 }));
// bike hill: a steep street rising toward +x
const ramp = new THREE.Mesh(new THREE.BoxGeometry(22, 0.5, 7), texMat(TEX.asphalt(5), 4, 1.2)); ramp.rotation.z = 0.22; ramp.position.set(HILL + 11 * Math.cos(0.22), 11 * Math.sin(0.22) - 0.25, -6); ramp.receiveShadow = true; scene.add(ramp);
const hillLife = [birds(6, v3(HILL + 10, 26, -26), 22, 8)]; hillLife.forEach(o => scene.add(o));
[[HILL - 6, -11], [HILL + 4, -11.5], [HILL + 14, -11], [HILL - 12, -1]].forEach(([x, z], i) => { const t = treeRound(i + 50, 1.05); t.position.set(x, 0, z); scene.add(t); hillLife.push(windSway(t, i + 9)); });
const bike = bikeM; scene.add(bike); const wheelB = node(bike, 'wheel_back'), wheelF = node(bike, 'wheel_front');

// ================= MR. OKAFOR'S KITCHEN (x 2600) =================
const KX = 2600;
const kitchen = room({ w: 8, d: 6, h: 4.4, wall: 0xf6e8b8, stripe: 0x6aa0a0, floor: 'tile', windowWall: 'left', windows: 1 }); kitchen.position.set(KX, 0, 0); scene.add(kitchen);
const kc = counter(4.2); kc.scale.set(1, 1.4, 1.3); kc.position.set(KX + 0.4, 0, -2.4); scene.add(kc);
const kf = fridge(); kf.scale.setScalar(1.6); kf.position.set(KX + 3.2, 0, -2.3); scene.add(kf);
const toaster = toasterM; toaster.position.set(KX + 0.2, 1.26, -2.2); scene.add(toaster); const toast = [node(toaster, 'toast0'), node(toaster, 'toast1')]; const lever = node(toaster, 'lever');
const toast0 = toast.map(o => o.position.clone());
const mug = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.11, 0.26, 16), mat(0x3a7ad0)); mug.position.set(KX + 1.4, 1.39, -2.2); scene.add(mug);
const kitLife = [motes(40, { x0: KX - 3, x1: KX + 3, y0: 0.5, y1: 3.6, z0: -2.5, z1: 2.5 }, 0xfff4d0, 0.03, 12)]; kitLife.forEach(o => scene.add(o));

// ================= JUNE'S LIVING ROOM (x 2400) =================
const RX = 2400;
const lroom = room({ w: 10, d: 8, h: 4.8, wall: 0xe8d8c4, stripe: 0x8a5a4a, floor: 'wood', floorColor: 0x9a6a40, windowWall: 'left', windows: 2 }); lroom.position.set(RX, 0, 0); scene.add(lroom);
lroom.traverse(o => { if (o.isMesh) o.castShadow = false; }); kitchen.traverse(o => { if (o.isMesh) o.castShadow = false; });   // walls/ceiling never block the key light
const rWin = lroom.userData.winGlow;
const piano = pianoM; piano.position.set(RX + 0.5, 0, -3.35); scene.add(piano);
const fall = node(piano, 'fallboard'); const KEYS = []; piano.traverse(o => { const m = /^key_w_(\d+)$/.exec(o.name); if (m) KEYS[+m[1]] = o; });
const PCLOTH = new THREE.Mesh(new THREE.BoxGeometry(2.9, 0.06, 1.3), mat(0xf6f4ee, { roughness: 1 })); scene.add(PCLOTH); // dust cloth over the top + front
const clothFront = new THREE.Mesh(new THREE.BoxGeometry(2.9, 1.0, 0.06), mat(0xf6f4ee, { roughness: 1 })); scene.add(clothFront);
const clock = clockM; clock.scale.setScalar(1.5); clock.position.set(RX + 1.5, 2.52, -3.45); scene.add(clock);
const handM = mat(0x1a1a1a); const hands = [0.18, 0.13].map((L, i) => { const p = new THREE.Group(); p.position.set(0, 0.5, 0.098); const h = new THREE.Mesh(new THREE.BoxGeometry(0.014, L, 0.008), handM); h.position.y = L / 2; p.add(h); clock.add(p); return p; });
// photo of Grandpa Eli at the piano (painted on canvas)
const photoTex = canvasTex(256, 320, (g, w, h) => { g.fillStyle = '#e8d8b0'; g.fillRect(0, 0, w, h); g.fillStyle = '#c8b088'; g.fillRect(14, 14, w - 28, h - 70);
  g.fillStyle = '#5a2e1c'; g.fillRect(40, 150, 176, 90); g.fillStyle = '#f6efe0'; g.fillRect(52, 160, 152, 18);
  g.fillStyle = '#f2d2b4'; g.fillRect(98, 60, 60, 56); g.fillStyle = '#e8e8e8'; g.fillRect(94, 52, 68, 16); g.fillStyle = '#2a2a2a'; g.fillRect(112, 82, 8, 8); g.fillRect(136, 82, 8, 8);
  g.strokeStyle = '#2a2a2a'; g.lineWidth = 4; g.beginPath(); g.arc(128, 96, 12, 0.2, Math.PI - 0.2); g.stroke(); g.fillStyle = '#3a5a8a'; g.fillRect(88, 116, 80, 40);
  g.fillStyle = '#3a2a1a'; g.font = 'bold 30px Georgia, serif'; g.textAlign = 'center'; g.fillText('Eli · 1961', w / 2, h - 22); });
const photo = new THREE.Group(); { const fr = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.76, 0.05), mat(0xc8a040, { metalness: 0.7, roughness: 0.3 })); const pic = new THREE.Mesh(new THREE.PlaneGeometry(0.52, 0.66), new THREE.MeshStandardMaterial({ map: photoTex, roughness: 0.6 })); pic.position.z = 0.045; pic.name = 'ok:photo'; photo.add(fr, pic); }
photo.position.set(RX - 0.4, 2.92, -3.5); photo.rotation.x = -0.12; scene.add(photo);
// sheet music on the ledge: page 3 is empty (the missing ending)
const sheetTex = (blank) => canvasTex(256, 340, (g, w, h) => { g.fillStyle = '#f8f2e4'; g.fillRect(0, 0, w, h); g.strokeStyle = '#3a3a3a'; g.lineWidth = 2;
  for (let s = 0; s < 5; s++) for (let l = 0; l < 5; l++) { const y = 40 + s * 60 + l * 7; g.beginPath(); g.moveTo(16, y); g.lineTo(w - 16, y); g.stroke(); }
  if (!blank) { g.fillStyle = '#1a1a1a'; for (let s = 0; s < 5; s++) for (let i = 0; i < 9; i++) { const y = 40 + s * 60 + ((i * 37 + s * 11) % 5) * 5; g.beginPath(); g.ellipse(30 + i * 24, y, 6, 4.5, -0.4, 0, 7); g.fill(); g.fillRect(35 + i * 24, y - 26, 2, 26); } }
  else { g.fillStyle = '#c0392b'; g.font = 'bold 120px Lilita One, Arial'; g.textAlign = 'center'; g.fillText('?', w / 2, h / 2 + 40); } });
const sheets = [false, false, true].map((b, i) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(0.4, 0.52), new THREE.MeshStandardMaterial({ map: sheetTex(b), roughness: 0.8 })); m.position.set(RX + 0.5 + (i - 1) * 0.42, 1.86, -2.83 + Math.abs(i - 1) * 0.02); m.rotation.x = -0.18; m.name = 'ok:sheet' + i; scene.add(m); return m; });
const chair = chairM; chair.position.set(RX - 3.2, 0, -1.0); chair.rotation.y = 0.7; scene.add(chair);
const lamp = lampM; lamp.position.set(RX - 4.0, 0, -3.2); scene.add(lamp);
const lampL = new THREE.PointLight(0xffc070, 0, 14, 1.6); lampL.position.set(RX - 4.0, 3.0, -3.2); scene.add(lampL);
const glowL = new THREE.PointLight(0xffb050, 0, 9, 1.4); glowL.position.set(RX + 0.5, 2.2, -1.6); scene.add(glowL);
const lrug = rug(0x8a3a4a); lrug.scale.set(2.2, 1, 1.6); lrug.position.set(RX + 0.2, 0.01, 0.4); scene.add(lrug);
const lshelf = shelf(); lshelf.scale.setScalar(1.5); lshelf.position.set(RX + 3.9, 0, -3.5); scene.add(lshelf);
// doorway on the right wall (to the dark hall)
const DOOR = v3(RX + 4.96, 0, 1.4);
{ const hall = new THREE.Mesh(new THREE.PlaneGeometry(1.7, 3.3), new THREE.MeshBasicMaterial({ color: 0x1a1410 })); hall.position.set(DOOR.x - 0.02, 1.65, DOOR.z); hall.rotation.y = -Math.PI / 2; hall.name = 'ok:hall'; scene.add(hall);
  const fm = mat(0xf4ece0); for (const [w, h, y, z] of [[0.16, 3.5, 1.75, -0.93], [0.16, 3.5, 1.75, 0.93], [1.98, 0.16, 3.38, 0]]) { const b = new THREE.Mesh(new THREE.BoxGeometry(z === 0 ? 0.1 : 0.12, h, w), fm); b.position.set(DOOR.x - 0.06, y, DOOR.z + z); scene.add(b); } }
const roomMotes = motes(70, { x0: RX - 4, x1: RX + 4, y0: 0.5, y1: 4.0, z0: -3.2, z1: 3 }, 0xfff0d0, 0.03, 31); scene.add(roomMotes);
const notesFx = (() => { const g = new THREE.Group(); const tex = canvasTex(64, 64, (c) => { c.fillStyle = '#ffd890'; c.font = 'bold 56px Arial'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('♪', 32, 34); });
  const list = Array.from({ length: 14 }, (_, i) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthWrite: false })); s.scale.setScalar(0.32); g.add(s); return s; });
  g.userData.update = (t, k) => list.forEach((s, i) => { const ph = (t * 0.35 + hash(i) ) % 1; s.position.set(RX + 0.5 + (hash(i + 7) - 0.5) * 3.2 + Math.sin(t * 1.3 + i) * 0.2, 1.6 + ph * 2.6, -2.4 + hash(i + 3) * 0.8); s.material.opacity = k * Math.sin(ph * Math.PI); });
  scene.add(g); return g; })();

// ================= CHARACTERS =================
const mk = o => { const a = makeBlockAvatar(o); a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x)); scene.add(a); rimShade(a); return a; };
const mila = mk({ seed: 1, scale: 0.44, skin: 0xc68642, shirt: 'tee', color: 0x2aa8a0, sleeve: 0x2aa8a0, pants: 0x3a3a5a, shoes: 0xffffff, hair: { style: 'bob', color: 0x2a1a10 }, hat: 'beanie', hatColor: 0xf0a020, face: { lashes: true } });
const milaPJ = mk({ seed: 1, scale: 0.44, skin: 0xc68642, shirt: 'tee', color: 0xa8c8f0, sleeve: 0xa8c8f0, stripe: 0xffffff, pants: 0xa8c8f0, shoes: 0xf0a0b0, hair: { style: 'bob', color: 0x2a1a10 }, face: { lashes: true } });
const gma = mk({ seed: 2, scale: 0.56, skin: 0xf2d2b4, shirt: 'jacket', color: 0xb07ab8, sleeve: 0xb07ab8, pants: 0x5a4a6a, shoes: 0x6a3a2a, hair: { style: 'bun', color: 0xe0e0e0 }, glasses: 'round', pearls: true, face: { lashes: true } });
const gmaPJ = mk({ seed: 2, scale: 0.56, skin: 0xf2d2b4, shirt: 'coat', color: 0x6a8ad0, sleeve: 0x6a8ad0, pants: 0x4a5a8a, shoes: 0xf0e0d0, hair: { style: 'bun', color: 0xe0e0e0 }, glasses: 'round', pearls: true, face: { lashes: true } });
const okafor = mk({ seed: 3, scale: 0.6, skin: 0x6b4226, shirt: 'tee', color: 0xe85a3a, sleeve: 0xe85a3a, pants: 0x3a3a4a, shoes: 0x2a2a2a, hair: { style: 'pixie', color: 0x1a1010 }, apron: 0xfff4e8, face: { mustache: 0x1a1010 } });
const theo = mk({ seed: 4, scale: 0.44, skin: 0xf2d2b4, shirt: 'puffer', color: 0x4a7ab0, sleeve: 0x4a7ab0, pants: 0x2a2a3a, shoes: 0xe84a4a, hair: { style: 'swoop', color: 0xd86a2a }, backpack: 0xe84a4a });
const pia = mk({ seed: 5, scale: 0.44, skin: 0x8d5524, shirt: 'tee', color: 0xd8a040, sleeve: 0xd8a040, pants: 0x3a4a6a, shoes: 0xffffff, hair: { style: 'curly', color: 0x1a1010 } });
const sam = mk({ seed: 6, scale: 0.44, skin: 0xe0ac69, shirt: 'tee', color: 0x9a6ad0, sleeve: 0x9a6ad0, pants: 0x2a2a3a, shoes: 0x2a2a2a, hair: { style: 'ponytail', color: 0xc8602a }, face: { lashes: true } });
const FOLK = [[0x5a6a8a, 'jacket', 'bob', 0x3a2a1a, 0xe0ac69], [0x8a5a3a, 'coat', 'slick', 0x1a1010, 0x8d5524], [0x6a8a5a, 'puffer', 'curly', 0x2a1a10, 0xc68642], [0xc86a8a, 'coat', 'long', 0xc8602a, 0xf2d2b4]]
  .map(([c, sh, hs, hc, sk], i) => mk({ seed: 40 + i, scale: 0.58, skin: sk, shirt: sh, color: c, sleeve: c, pants: [0x2a2a3a, 0x4a4a5a][i % 2], shoes: 0x2a2a2a, hair: { style: hs, color: hc }, face: { lashes: i % 2 === 1 } }));
const ALL = [mila, milaPJ, gma, gmaPJ, okafor, theo, pia, sam, ...FOLK];
const cat = dog(0x8a8a92, 3, { cat: true, belly: 0xe8e8e8 }); cat.scale.setScalar(0.75); scene.add(cat); rimShade(cat);
[piano, clock, teapot, toaster, bike, mailbox].forEach(o => { rimShade(o); o.userData.noBlock = true; }); ptable.userData.noBlock = true; // hero props never push the camera away
const SPEAK = { M: [mila, milaPJ], G: [gma, gmaPJ] };
let T = 0; const speaking = av => Object.values(VO).some(v => (SPEAK[v.spk] || []).includes(av) && T >= v.start && T < v.start + v.dur - 0.05);
const talking = spk => Object.values(VO).some(v => v.spk === spk && T >= v.start && T < v.start + v.dur - 0.05);
const mouth = (t, spk) => talking(spk) ? Math.max(0, Math.sin(t * 17) * 0.6 + Math.sin(t * 7.3) * 0.4) : 0;

// ================= ALIVE OBJECTS (eyes in each model's own units) =================
const eyePiano = addEyes(piano, { pos: v3(0, 1.1, 0.25), spread: 0.6, size: 0.135, lid: 0x3a1a10, brow: 0x2a1008, iris: 0x3a2214, seed: 1 });
const eyeClock = addEyes(clock, { pos: v3(0, 0.58, 0.11), spread: 0.15, size: 0.045, lid: 0x6a3a1a, seed: 2, brows: false });
const eyeTea = addEyes(teapot, { pos: v3(0, 0.17, 0.135), spread: 0.11, size: 0.035, lid: 0x5a90c0, seed: 3, brows: false });
const eyeToast = addEyes(toaster, { pos: v3(0, 0.17, 0.103), spread: 0.12, size: 0.035, lid: 0xb03a2a, seed: 4 });
const eyeBike = addEyes(bike, { pos: v3(0.71, 0.98, 0), rotY: Math.PI / 2, spread: 0.12, size: 0.042, lid: 0xa88040, seed: 5 });
const eyeMail = addEyes(mailbox, { pos: v3(0, 1.3, 0.2), spread: 0.13, size: 0.045, lid: 0x2a4a9a, seed: 6, brows: false });

// ---------- helpers ----------
function put(av, x, z, ry, y = 0) { av.visible = true; av.position.set(x, y, z); av.rotation.set(0, ry, 0); av.userData.P.hip.rotation.set(0, 0, 0); return av; }
function act(av, face, p = {}, energy = 1) { const s = av.userData.P.o.seed; applyBlock(av, addPose(idle(T, s, energy), p)); setBlockFace(av, faceFrame(face, T, speaking(av), s)); }
const SIT = { legL: -1.5, legR: -1.5 }; const sitY = (av, seat) => seat - 2.0 * av.scale.x;
const PLAY = (t, k = 1) => ({ armLx: -1.25 + Math.sin(t * 11) * 0.08 * k, armRx: -1.25 + Math.sin(t * 9 + 1) * 0.08 * k, armLz: 0.15, armRz: -0.15, headX: 0.25 });
const headP = av => av.position.clone().add(v3(0, 4.6 * av.scale.y, 0)); const topP = av => av.position.clone().add(v3(0, 5.6 * av.scale.y, 0));
// shots: list of [endTime, camFn(u)] starting at t0 → each shot gets its own 0..1
function shots(t, t0, list) { let s0 = t0; for (let i = 0; i < list.length; i++) { const [end, f] = list[i]; if (t < end || i === list.length - 1) return f(clamp((t - s0) / Math.max(0.01, end - s0))); s0 = end; } }
const push = (cam, look, fov = 50, k = 0.1, amp = 0.02) => u => ({ cam: cam.clone().lerp(look, Math.min(0.4, k * 1.9) * E.inOut(u)).add(camBreath(T, amp)), look: look.clone(), fov });  // every hold pushes in
const glide = (cA, cB, lA, lB, fov = 50, ez = 'inOut') => u => ({ cam: lerpV(cA, cB, E[ez](u)).add(camBreath(T, 0.015)), look: lerpV(lA, lB || lA, E[ez](u)), fov });
const cu = (av, o = {}) => u => { const d = (o.d ?? 6.2) * 1.35 * av.scale.x, ang = (o.ang ?? 0.25) + av.rotation.y, h = headP(av); const dir = v3(Math.sin(ang), 0, Math.cos(ang)); const look = h.clone().add(v3(0, (o.ly ?? -0.35) * av.scale.x, 0));
  const c = h.clone().addScaledVector(dir, d * (1 - (o.zoom ?? 0.12) * E.inOut(u))).add(v3(0, (o.up ?? 0.2) * av.scale.x * 4, 0)).add(camBreath(T, 0.015)); return { cam: c, look, fov: o.fov ?? 44 }; };
const objCam = (p, yaw, d, h, fov = 42, k = 0.12, lookY = 0) => u => { const c = p.clone().add(v3(Math.sin(yaw) * d, h, Math.cos(yaw) * d)); const l = p.clone().add(v3(0, lookY, 0)); return { cam: c.lerp(l, Math.min(0.4, k * 1.9) * E.inOut(u)).add(camBreath(T, 0.012)), look: l, fov }; };
let stick = []; const stickIds = new Set(); function S(id, text, at, t0, o = {}) { stick.push([id, text, at, t0, o]); stickIds.add(id); }
const keyDown = (k, t) => MEL.some(n => n.k === k && t >= n.t && t < n.t + 0.22);
const HL = w => /hundred/i.test(w) ? '#ffd24a' : /midnight|eyes/i.test(w) ? '#8ad0ff' : /Eli|ending/i.test(w) ? '#7dffa8' : null;
const $ = id => document.getElementById(id);
function setRoom(kind, k = 0) { // daylight / evening / night look for the indoor windows + lamp
  const c = kind === 'night' ? 0x1a2a5a : kind === 'evening' ? 0xffb070 : 0xcfeaff; [...rWin, ...kitchen.userData.winGlow].forEach(m => m.color.setHex(c));
  lampL.intensity = kind === 'night' ? 2.4 : kind === 'evening' ? 2.4 : 0.6; }

window.renderAt = function (t) {
  T = t; stick = []; hideOverlays(); ALL.forEach(a => a.visible = false); cat.visible = false; bike.visible = true; notesFx.userData.update(t, 0);
  [eyePiano, eyeClock, eyeTea, eyeToast, eyeBike, eyeMail].forEach(e => e.set(t, { open: 0 }));
  // glitch-guard: reset EVERY animated prop each frame (workers render frames out of order)
  teapot.position.set(2.4, 1.38, -10.4); teapot.rotation.set(0, 0, 0); mailDoor.rotation.x = 0; mailDoor.position.y = mdY; mailDoor.position.z = mdZ;
  toast.forEach((o, i) => { o.position.copy(toast0[i]); o.rotation.set(0, 0, 0); }); lever.position.y = 0.18; toaster.scale.setScalar(1.8); mug.position.set(KX + 1.4, 1.39, -2.2); mug.visible = true;
  bike.position.set(HILL - 18, 0, -6); bike.rotation.set(0, 0, 0); wheelB.rotation.z = wheelF.rotation.z = 0;
  PCLOTH.position.set(RX + 0.5, 2.58, -3.25); PCLOTH.rotation.set(0, 0, 0); clothFront.position.set(RX + 0.5, 2.08, -2.84); clothFront.rotation.set(0, 0, 0);
  hands[0].rotation.z = -2.2; hands[1].rotation.z = -0.6; style.light(0.5, 0.9); glowL.position.set(RX + 0.5, 2.2, -1.6); lroom.visible = true;
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1];
  let C = { cam: v3(0, 5, 12), look: v3(0, 1.5, -5), fov: 55 }, mood = 'bright', life = streetLife, sty = 'none', styAmt = 0, kin = null, shake = v3(), night = 0, glow = 0, inside = false, fallA = 0;
  sky.visible = clouds.visible = true; town.setNight(0); setRoom('day'); glowL.intensity = 0; PCLOTH.visible = clothFront.visible = t < vs('learn') + 0.9;
  sheets[2].visible = t > vs('day3') - 0.3; sheets.forEach(m => m.visible = t < TL.scenes[7].start && (m !== sheets[2] || t > vs('day3') - 0.3)); /* at night the music stand is empty → the eyes are free */ KEYS.forEach(k => k && (k.rotation.x = 0)); fall.rotation.x = 0; lampL.intensity = 0;
  const walkers = (n, z, dir, speed = 1.1) => FOLK.slice(0, n).forEach((f, i) => { const d = (t * speed + i * 9.3) % 48; const x = dir > 0 ? -24 + d : 24 - d; put(f, x, z + (i % 2) * 0.9, dir > 0 ? Math.PI / 2 : -Math.PI / 2); act(f, 'smile', walk(d, 2.4 * f.scale.x)); });
  const pressKeys = () => { KEYS.forEach((k, i) => { if (k) k.rotation.x = keyDown(i, t) ? 0.08 : 0; }); };
  switch (sc.id) {
    case 1: { mood = 'bright';
      const tw = 0.22; eyeTea.set(t, { open: clamp((t - tw) / 0.25) * (1 + 0.15 * Math.max(0, Math.sin((t - tw) * 9)) * Math.exp(-(t - tw) * 3)), mood: t > 0.9 ? 'happy' : 'surprise', look: [Math.sin(t * 2) * 0.3, 0.2] });
      teapot.rotation.z = Math.sin(Math.max(0, t - tw) * 10) * 0.08 * Math.exp(-Math.max(0, t - tw) * 2.5); { const d = t - tw; teapot.position.y = 1.38 + (d > 0 ? Math.max(0, 1.7 * d - 9 * d * d) : 0); }
      const yawn = clamp((t - 1.5) / 0.4) * (1 - clamp((t - 2.3) / 0.3)); mailDoor.rotation.x = yawn * 1.2; mailDoor.position.y = mdY - 0.145 + 0.145 * Math.cos(yawn * 1.2); mailDoor.position.z = mdZ + 0.145 * Math.sin(yawn * 1.2);
      eyeMail.set(t, { open: t > 1.35 ? 1 - yawn * 0.85 : 0, mood: 'neutral' });
      S('h100', '100!', teapot.position.clone().add(v3(0, 1.0, 0)), 0.35, { dx: 120, dy: -40, size: 92, color: '#ffd24a', banner: true });
      C = shots(t, 0, [[1.3, objCam(v3(2.4, 1.75, -10.4), 0.3, 4.4, 0.9, 40, 0.18)], [99, glide(v3(-2.8, 2.5, -5.0), v3(-3.0, 2.45, -5.5), v3(-3.4, 2.1, -8.0), null, 42)]]); break; }
    case 2: { mood = 'golden'; inside = true; life = kitLife; setRoom('evening'); put(okafor, KX - 1.9, -1.3, 0.9); const tPop = vs('roll') + 0.05;
      const pressed = t > vs('toaster') + 1.2 && t < tPop; lever.position.y = pressed ? 0.13 : 0.18;
      toast.forEach((o, i) => { const d = t - tPop; if (d < 0) { o.position.copy(toast0[i]); o.position.y = pressed ? 0.12 : toast0[i].y; o.rotation.set(0, 0, 0); return; }
        const b = { y: Math.max(-0.02 - d * 0.0, (3.6 - i * 0.7) * d - 4.5 * d * d) }; o.position.set(toast0[i].x + d * (i ? 0.35 : -0.25), toast0[i].y + b.y, toast0[i].z + d * 0.4); o.rotation.set(d * 6 * (i ? 1 : -1), 0, d * 2); });
      eyeToast.set(t, { open: 1, mood: t > tPop ? 'happy' : 'neutral', look: t > tPop ? [0, 1] : [-0.5, 0.1] }); toaster.scale.setScalar(1.8 * (1 + (t > tPop && t < tPop + 0.2 ? 0.08 : 0)));
      act(okafor, t > tPop + 0.15 ? 'laugh' : 'bored', t > tPop + 0.15 ? mixPose({}, { armRx: -2.2, headX: -0.2 }, gestureW(t, tPop + 0.2, 0.6)) : { armRx: -1.0 }, 0.8);
      mug.position.set(KX - 1.25, 2.05, -1.0); mug.visible = t < tPop + 0.15;
      S('haha', 'HA HA', toaster.position.clone().add(v3(0, 0.9, 0)), tPop + 0.1, { dx: 140, dy: -60, size: 88, color: '#ffd24a' });
      C = shots(t, sc.start, [[vs('toaster') + 1.25, glide(v3(KX + 1.7, 2.1, -0.2), v3(KX + 1.4, 2.0, -0.6), v3(KX - 0.2, 1.5, -2.1), null, 46)], [tPop - 0.05, objCam(v3(KX + 0.2, 1.5, -2.2), 0.25, 1.5, 0.25, 40, 0.15)],
        [99, () => ({ cam: v3(KX + 2.4, 3.3, 3.0).add(kick(t, tPop, 0.05)).add(camBreath(T, 0.02)), look: v3(KX - 0.7, 2.1, -1.9), fov: 50 })]]); break; }
    case 3: { mood = 'bright'; life = hillLife; const tStop = vs('bike') + 1.5; const xr = t < tStop ? HILL - 18 + (t - sc.start) * 12.2 * (t < tStop - 0.3 ? 1 : 0.7) : null;
      const bx = Math.min(HILL - 0.9, t < tStop ? HILL - 18 + (t - sc.start) * 12.2 : HILL - 0.9); bike.position.set(bx, 0, -6); bike.rotation.set(0, 0, t > tStop ? Math.sin((t - tStop) * 14) * 0.04 * Math.exp(-(t - tStop) * 3) : 0);
      wheelB.rotation.z = wheelF.rotation.z = -bx / (0.34 * 1.8); bike.rotation.z += t > tStop - 0.05 && t < tStop + 0.3 ? -0.08 : 0;
      eyeBike.set(t, { open: 1, mood: t > tStop - 0.2 ? 'grumpy' : 'neutral', look: t > tStop + 0.3 ? [-0.6, 0.3] : [0.4, 0.2], squeeze: t > tStop - 0.25 && t < tStop + 0.15 ? 1 : 0 });
      const fly = clamp((t - tStop) / 0.55); const kidP = v3(bx - 0.36 + fly * 1.0, 0.3 + Math.sin(fly * Math.PI) * 1.1 - fly * 0.3, -6);
      put(theo, kidP.x, kidP.z, Math.PI / 2, Math.max(0, kidP.y)); act(theo, fly > 0.2 ? 'surprise' : 'determined', fly < 0.05 ? { legL: -0.9 + Math.sin(bx * 3) * 0.45, legR: -0.9 - Math.sin(bx * 3) * 0.45, armLx: -1.2, armRx: -1.2, bodyX: 0.2 } : fly < 1 ? { armLz: 2.4, armRz: -2.4 } : SIT, 1.2);
      S('nope', 'NOPE', bike.position.clone().add(v3(1.2, 2.4, 0)), tStop + 0.2, { dx: 40, dy: -40, size: 104, color: '#ff5a4a', banner: true });
      C = shots(t, sc.start, [[tStop - 0.35, () => ({ cam: v3(bx + 2.5, 2.4, 1.2).add(camBreath(T, 0.02)), look: v3(bx + 0.6, 1.6, -6), fov: 50 })],
        [99, push(v3(HILL + 3.2, 2.2, -1.8), v3(HILL - 0.9, 1.4, -6), 46, 0.12)]]); break; }
    case 4: { mood = 'bright'; walkers(4, -6.2, -1); eyeMail.set(t, { open: 1, look: [0.5, 0], mood: 'happy' }); eyeTea.set(t, { open: 1, mood: 'happy', look: [-0.4, 0] });
      const tags = [['c1', '41 DAYS', v3(-3.4, 3.0, -8.0)], ['c2', '3 DAYS', v3(2.4, 2.6, -10.4)], ['c3', '12 DAYS', v3(8, 6.2, -5.6)], ['c4', '2 DAYS', v3(0, 9.5, -12.3)]];
      tags.forEach(([id, tx, p], i) => S(id, tx, p, vs('count') + 0.3 + i * 0.45, { size: 62, color: i === 3 ? '#ffd24a' : '#ffffff', banner: true, dur: 9 }));
      C = shots(t, sc.start, [[vs('count') + 1.55, glide(v3(10, 6.5, 6), v3(7, 6.8, 5), v3(0, 2.4, -8), null, 58)], [99, glide(v3(4, 7, 4), v3(2, 12, 12), v3(0, 4, -12), v3(0, 5, -13), 56)]]); break; }
    case 5: { mood = vs('eleven') > t ? 'golden' : 'whisper'; inside = t > vs('piano') + 1.5; if (inside) { life = [roomMotes]; setRoom('evening'); }
      put(mila, RX + 2.2, -1.0, -0.4); put(gma, RX - 1.0, -1.3, 0.5); act(mila, 'smile', {}, 1); act(gma, t > vs('eleven') ? 'sad' : 'smile', t > vs('eleven') + 1.6 ? { armRx: -1.2, armRz: -0.3, headX: 0.25 } : {}, 0.5);
      if (t > vs('piano') + 1.5) S('sun', 'SUNDAY', v3(RX + 0.5, 3.4, -3.0), vs('piano') + 1.7, { size: 84, color: '#ffd24a', banner: true, dur: 1.7 });
      C = shots(t, sc.start, [[vs('piano') + 1.5, push(v3(1.5, 4.6, 5.0), v3(0, 3.8, -12.2), 52, 0.18)], [vs('eleven'), glide(v3(RX + 2.6, 3.4, 4.4), v3(RX + 2.0, 3.2, 3.6), v3(RX + 0.4, 1.8, -2.4), null, 52)],
        [vs('eleven') + 1.55, objCam(v3(RX - 0.4, 2.92, -3.5), 0.1, 1.6, 0.0, 38, 0.15)], [99, cu(gma, { ang: -0.5, d: 6.0, zoom: 0.14 })]]); break; }
    case 6: { mood = 'whisper'; inside = true; life = [roomMotes]; setRoom('evening');
      put(pia, RX - 5.3, 0.9, Math.PI / 2); put(sam, RX - 5.3, 1.9, Math.PI / 2); act(pia, 'scared', { headX: 0.1 }); act(sam, 'worried', { headY: 0.2 });
      S('grr', 'GRRR?', v3(RX - 5.2, 3.4, 1.4), sc.start + 0.3, { size: 80, color: '#ff8a5a', dur: 1.5 });
      C = shots(t, sc.start, [[sc.start + 1.0, push(v3(RX - 1.6, 2.4, 1.2), v3(RX - 5.2, 2.0, 1.4), 46, 0.15)], [99, push(v3(RX + 2.6, 1.3, 2.2), v3(RX + 0.5, 1.9, -3.0), 44, 0.2)]]); break; }
    case 7: { inside = true; life = [roomMotes]; setRoom('evening'); mood = 'golden'; fallA = -1.75;
      const onBench = t > vs('learn') + 1.1; if (onBench) put(mila, RX + 0.5, -1.45, Math.PI, sitY(mila, 0.98)); else put(mila, RX + 1.6, -1.2, Math.PI - 0.3);
      const day = t > vs('day3') ? 3 : t > vs('day2') ? 2 : t > vs('day1') ? 1 : 0; const playing = (day === 1 || day === 2) || (day === 3 && t < vs('day3') + 2.6);
      act(mila, day === 3 && t > vs('day3') + 1.4 ? 'confused' : day === 2 ? 'determined' : day === 1 ? 'worried' : 'determined', onBench ? addPose(SIT, playing ? PLAY(t, day === 2 ? 2 : 1) : {}) : mixPose({}, { armLx: -2.0, armRx: -2.0 }, gestureW(t, vs('learn') + 0.3, 0.5)), 1);
      if (!onBench) { PCLOTH.position.y += 0; } if (playing) pressKeys();
      put(gma, RX - 3.2, -0.9, 0.9); gma.visible = day === 3; if (day === 3) act(gma, 'worried', SIT);
      // the cat: day 1 it gets up and walks out through the door
      if (t > vs('day1') + 0.6 && t < vs('day2')) { const d = travel(t, vs('day1') + 0.9, 1.4, 4.4); cat.visible = d < 4.3; cat.userData.update(t, v3(RX + 1.0 + d * 0.85, 0, 0.0 + d * 0.32), faceTo(0, 0, 0.85, 0.32), d * 2, d > 0 ? 'trot' : 'sit'); }
      eyeClock.set(t, { open: 1, squeeze: day === 2 ? clamp((t - vs('day2') - 1.0) / 0.25) : 0, mood: day >= 1 ? 'grumpy' : 'neutral', look: [-0.5, -0.4] });
      if (day >= 1) S('d' + day, 'DAY ' + day, null, [0, vs('day1'), vs('day2'), vs('day3')][day] + 0.05, { x: 540, y: 300, size: 76, banner: true, dur: 1.6 });
      if (day === 1 || day === 2) S('x' + day, day === 1 ? '♪✗' : '♪✗✗', v3(RX + 0.5, 3.1, -2.4), [0, vs('day1'), vs('day2')][day] + 0.8, { size: 90, color: '#ff5a4a', dur: 1.2 });
      const clothK = clamp((t - vs('learn') - 0.3) / 0.6); PCLOTH.position.set(RX + 0.5 + clothK * 0.8, 2.58 - clothK * 2.4, -3.25 + clothK * 1.4); PCLOTH.rotation.z = -clothK * 1.2; clothFront.position.set(RX + 0.5 + clothK * 0.8, 2.08 - clothK * 1.6, -2.84 + clothK * 1.5); clothFront.rotation.x = clothK * 1.3;
      C = shots(t, sc.start, [[vs('learn') + 1.15, glide(v3(RX + 3.4, 3.0, 2.8), v3(RX + 2.8, 2.8, 2.2), v3(RX + 0.6, 1.7, -2.4), null, 50)], [vs('day1'), push(v3(RX + 1.0, 3.2, -2.8), v3(RX + 0.5, 1.9, -1.4), 48, 0.1)],
        [vs('day1') + 1.05, push(v3(RX + 3.8, 2.7, 0.8), v3(RX + 0.6, 1.5, -2.1), 48, 0.12)], [vs('day2'), glide(v3(RX + 1.0, 1.4, 3.2), v3(RX + 1.3, 1.3, 3.0), v3(RX + 3.0, 0.6, 0.6), v3(RX + 3.8, 0.7, 1.0), 54)],
        [vs('day2') + 1.0, cu(mila, { ang: -1.2, d: 6.0, zoom: 0.15 })], [vs('day3'), objCam(v3(RX + 1.5, 3.2, -3.45), 0.2, 2.2, 0.2, 40, 0.15)],
        [vs('day3') + 1.4, objCam(v3(RX + 0.92, 1.86, -2.83), 0.45, 1.05, 0.35, 42, 0.15)], [99, push(v3(RX + 0.1, 3.2, -2.8), v3(RX + 0.5, 1.9, -1.4), 48, 0.1)]]); break; }
    case 8: { inside = true; life = [roomMotes]; setRoom('night'); mood = 'night'; fallA = -1.75; night = 1;
      hands[0].rotation.z = 0; hands[1].rotation.z = 0; eyeClock.set(t, { open: 1, mood: 'surprise', look: [0, 0.3] });
      const tw = vs('opened') + 0.3, wk = wakeCurve(t, tw, 1.5); glow = wk; const lookAround = t > vs('where') - 0.3 ? [Math.sin((t - vs('where')) * 2.4) * 0.8, 0.1] : [0, 0];
      eyePiano.set(t, { open: wk, glow: 0.5 * wk, mood: t > vs('gone') + 0.4 ? 'sad' : t > vs('where') ? 'worried' : 'neutral', look: t > vs('gone') ? [-0.4, -0.1] : lookAround }); fallA = -1.75 + mouth(t, 'P') * 0.35;
      glowL.intensity = wk * 1.6; const inDoor = t > vs('where') - 0.6;
      put(milaPJ, DOOR.x - 1.1, DOOR.z - 0.4, -Math.PI / 2 - 0.3); put(gmaPJ, DOOR.x - 1.2, DOOR.z + 0.6, -Math.PI / 2 - 0.4); milaPJ.visible = gmaPJ.visible = inDoor;
      act(milaPJ, 'scared', {}); act(gmaPJ, t > vs('gone') - 0.1 ? 'sad' : 'surprise', t > vs('gone') ? { armRx: -0.6, headX: 0.15 } : {}, 0.4);
      S('mid', '00:00', null, vs('midnight') + 0.05, { x: 540, y: 300, size: 96, banner: true, color: '#8ad0ff', dur: 1.2 });
      C = shots(t, sc.start, [[vs('opened'), objCam(v3(RX + 1.5, 3.2, -3.45), -0.2, 2.3, 0.2, 40, 0.15)], [vs('where'), push(v3(RX + 0.5, 2.4, 2.8), v3(RX + 0.5, 2.0, -3.0), 46, 0.25)],
        [vs('where') + 0.9, () => ({ cam: v3(RX + 2.2, 3.0, 0.8).add(camBreath(T, 0.01)), look: v3(RX + 0.5, 2.1, -3.0), fov: 46 })], [vs('gone'), glide(v3(RX - 0.2, 2.2, -2.0), v3(RX + 0.2, 2.2, -1.8), v3(DOOR.x - 1.2, 2.4, DOOR.z + 0.1), null, 46)],
        [vs('gone') + 1.0, cu(gmaPJ, { ang: -0.3, d: 6.0, zoom: 0.14 })], [99, push(v3(RX + 2.2, 3.0, 0.8), v3(RX + 0.5, 2.05, -3.0), 46, 0.15)]]); break; }
    case 9: { inside = true; life = [roomMotes]; setRoom('night'); night = 1; const solo = t > vs('keys') + 0.1; mood = solo ? 'golden' : 'night'; fallA = -1.75 + mouth(t, 'P') * 0.35;
      put(milaPJ, RX + 0.5, -1.45, Math.PI, sitY(milaPJ, 0.98)); const milaPlays = t > vs('learned') - 0.15 && t < ve('learned') - 0.2;
      act(milaPJ, t > vs('keys') + 0.4 ? (t > vs('promise') + 1.5 ? 'beam' : 'surprise') : t > vs('taught') ? 'surprise' : 'worried', addPose(SIT, milaPlays ? PLAY(t) : {}, t > vs('keys') ? { headY: -0.3, headX: -0.1 } : {}), 0.8);
      pressKeys(); glow = 0.6 + (solo ? 0.4 : 0); glowL.intensity = solo ? 1.5 : 0.9; glowL.position.set(RX + 0.5, 1.6, -2.4); notesFx.userData.update(t, solo ? clamp((t - vs('keys')) / 0.8) : 0);
      eyePiano.set(t, { open: 1, glow: glow * 0.6, mood: t > vs('taught') ? 'happy' : 'sad', look: t > vs('wedding') - 0.3 ? [-0.45, 0] : [0, -0.4] });
      const gSit = t > vs('promise') + 1.4; const gp = gSit ? v3(RX - 0.35, 0, -1.45) : v3(RX - 1.4, 0, -0.6); put(gmaPJ, gp.x, gp.z, gSit ? Math.PI : Math.PI - 0.6, gSit ? sitY(gmaPJ, 0.98) : 0);
      act(gmaPJ, t > vs('wedding') ? (t > ve('promise') - 1.0 ? 'beam' : 'cry') : t > vs('keys') ? 'surprise' : 'sad', addPose(gSit ? addPose(SIT, { armRz: -1.0, armRx: -0.4 }) : {}, t > vs('keys') + 0.3 && t < vs('wedding') ? { armRx: -2.0, armRz: -0.2 } : {}), 0.4);
      if (solo) { sty = 'rays'; styAmt = 0.3 * clamp((t - vs('keys')) / 1.2); style.light(0.5, 0.75); }
      S('ah', '♥', null, ve('promise') - 0.2, { x: 760, y: 520, size: 120, color: '#ff6a8a', dur: 1.6 });
      C = shots(t, sc.start, [[vs('taught'), push(v3(RX + 1.0, 2.85, -2.8), v3(RX + 0.5, 2.0, -1.4), 48, 0.1)], [vs('keys'), push(v3(RX + 2.2, 3.0, 0.8), v3(RX + 0.5, 2.05, -3.0), 46, 0.15)],
        [vs('keys') + 1.6, objCam(v3(RX + 0.3, 1.28, -2.45), -0.9, 1.6, 0.9, 42, 0.12)], [ve('keys') + 0.1, glide(v3(RX + 3.6, 3.2, 3.6), v3(RX + 3.0, 3.0, 3.0), v3(RX + 0.2, 1.8, -2.2), null, 50)],
        [vs('wedding'), cu(gmaPJ, { ang: -0.5, d: 6.0, zoom: 0.16 })], [vs('promise'), objCam(v3(RX - 0.4, 2.92, -3.5), 0.4, 1.7, -0.1, 40, 0.15)],
        [vs('promise') + 1.6, push(v3(RX + 2.2, 3.0, 0.8), v3(RX + 0.5, 2.05, -3.0), 46, 0.12)], [vs('promise') + 3.2, push(v3(RX + 2.7, 2.5, -2.3), v3(RX - 0.1, 2.0, -1.4), 50, 0.05)],
        [99, glide(v3(RX + 3.2, 3.6, 4.2), v3(RX + 3.4, 3.9, 4.8), v3(RX + 0.2, 1.8, -2.2), null, 52)]]); break; }
    case 10: { mood = 'night'; night = 1; town.setNight(1); lroom.visible = false; sky.visible = true; walkers(0, 0, 1);
      C = shots(t, sc.start, [[vs('wait') + 1.4, glide(v3(2.8, 3.4, -0.6), v3(2.0, 3.4, -2.6), v3(-0.6, 3.6, -12.2), null, 48)], [vs('question'), glide(v3(3, 6, 4), v3(10, 22, 30), v3(0, 3.2, -12.2), v3(0, 2, -14), 54, 'in')], [99, glide(v3(10, 22, 30), v3(18, 46, 70), v3(0, 2, -14), v3(0, 0, -30), 54)]]);
      kin = ['What', 'would', 'YOUR', 'oldest', 'thing', 'say?']; break; }
  }
  fall.rotation.x = fallA;
  if (inside) { sky.visible = clouds.visible = false; } scene.fog.color.setHex(night ? 0x14182c : 0xf0e4d4);
  if (night && !inside) { sky.userData.setColors(0x0a1030, 0x283a6a); } else if (!inside) sky.userData.setColors(sc.id === 2 ? 0xff9a5e : 0x4a9ef0, 0xfff0dc);
  updateAll(life, t); streetLife.forEach(o => o.visible = life === streetLife); hillLife.forEach(o => o.visible = life === hillLife); kitLife.forEach(o => o.visible = life === kitLife); roomMotes.visible = life.includes?.(roomMotes) ?? false;
  clouds.position.x = (t * 1.2) % 60;
  if (!C.raw && !inside && sc.id !== 10) C.cam = safeCam(scene, C.look, C.cam).cam;
  if (camera.fov !== C.fov) { camera.fov = C.fov; camera.updateProjectionMatrix(); }
  camera.position.copy(C.cam).add(shake); camera.lookAt(C.look); camera.updateMatrixWorld(); sky.position.copy(camera.position);
  // light: one mood per beat, key/fill/rim re-aimed at what the camera looks at; rim edge glow on every character
  scene.environmentIntensity = night ? (inside ? 0.2 : 0.08) : 0.3; rig.update(camera, C.look, mood); const md = MOODS[mood]; RIM.set(md.edge, md.edgeI * (inside ? 0.8 : 1));
  if (inside) { rig.hemi.intensity *= 0.85; rig.key.intensity *= night ? 0.55 : 0.85; } else if (night) { rig.key.intensity *= 0.45; rig.hemi.intensity *= 0.6; } bloom.strength = night ? 0.45 : 0.3;
  style.set(sty, styAmt, t); composer.render();
  for (const id of stickIds) if (!stick.some(s => s[0] === id)) sticker(id, '', { x: -999, y: -999 }, t, -99, { dur: 0 });
  for (const [id, text, at, t0, o] of stick) { let pos = { x: o.x ?? 540, y: o.y ?? 400 }; if (at) { const p = toScreen(at, camera); if (p.behind) continue; pos = { x: clamp(p.x + (o.dx ?? 0), 170, 910), y: clamp(p.y + (o.dy ?? 0), 220, 1250) }; } sticker(id, text, pos, t, t0, o); }
  if (kin) kineticTitle('kin', kin, t, vs('question') - 0.1, { y: 360, size: 120, colors: ['#fff', '#fff', '#ffd24a', '#fff', '#fff', '#fff'] });
  const cap = kin && t > vs('question') - 0.1 ? null : TL.captions.find(c => t >= c.start && t < c.end + 0.05);
  if (window.NOHUD) { popWord('', 0, t, null); for (const id of stickIds) sticker(id, '', { x: -999, y: -999 }, t, -99, { dur: 0 }); return true; }
  popWord(cap ? cap.text : '', cap ? cap.start : 0, t, cap ? (HL(cap.text) || null) : null);
  return true;
};
window.__scene = scene; window.DURATION = TL.duration; window.READY = true;

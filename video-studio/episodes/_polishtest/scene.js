// "In This Town, It Only Rains on People Who Are Sad…" — Sunnybrook.
// Main street (x 0) with Mr. Hale's house · school yard (x 68) · Ruby's room (x 2400). Big procedural town around both outdoor sets.
// Uses: city_kit (big world), detail_kit (strand hair, textures, grass), motion_kit, life_kit (personal rain, birds, smoke),
// camera_kit (player camera, safeCam, kicks), hud_kit (one-word captions, stickers), style_kit (god rays, kinetic title), Blender props.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { makeBlockAvatar, setBlockFace } from '../../shared/avatars_block.js';
import { v3, lerpV, faceTo, mat, setupRenderer, setupComposer, makeSky, cloudField, contactShadow, treeRound, building } from '../../shared/world_kit.js';
import { room, bed, shelf, rug, streetLamp, sign, schoolBuilding } from '../../shared/interior_kit.js';
import { makeWorld } from '../../shared/city_kit.js';
import { TEX, texMat, grassTufts, scatter } from '../../shared/detail_kit.js';
import { addStylePass, kineticTitle, hideOverlays } from '../../shared/style_kit.js';
import { safeCam, kick } from '../../shared/camera_kit.js';
import { initHUD, popWord, sticker, toScreen } from '../../shared/hud_kit.js';
import { E, clamp, lerp, idle, walk, run, travel, gestureW, take, turnTo, mixPose, addPose, applyBlock, faceFrame, camBreath, bounce, arc, hash } from '../../shared/motion_kit.js';
import { rimShade, RIM, aimRim, neonSign, foreground, placeForeground } from '../../shared/light_kit.js';
import { birds, windSway, smoke, motes, personalRain, updateAll } from '../../shared/life_kit.js';

const TL = await (await fetch('./timeline.json')).json();
const W = 1080, H = 1920, VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur;
const renderer = setupRenderer(W, H); const scene = new THREE.Scene();
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.32;
const camera = new THREE.PerspectiveCamera(55, W / H, 0.1, 3000); scene.add(camera);
const { composer, bloom } = setupComposer(renderer, scene, camera, W, H); const style = addStylePass(composer, W, H);
const hemi = new THREE.HemisphereLight(0xd8ecff, 0x50604a, 1.2); scene.add(hemi);
const sun = new THREE.DirectionalLight(0xfff0d8, 2.6); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left: -32, right: 32, top: 32, bottom: -32, near: 1, far: 200 }); sun.shadow.bias = -0.0005; sun.shadow.normalBias = 0.02; scene.add(sun, sun.target);
const fill = new THREE.DirectionalLight(0xfff2e4, 0.8); scene.add(fill, fill.target);
initHUD();
const loader = new GLTFLoader();
const glb = async n => { const g = (await loader.loadAsync(`./models/${n}.glb`)).scene; g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } }); return g; };
const [umbOpenM, umbClosedM, iceM, truckM, benchM, rockerM] = await Promise.all(['umbrella_open', 'umbrella_closed', 'icecream', 'truck', 'bench', 'rocker'].map(glb));
const recolor = (obj, name, c) => { obj.traverse(o => { if (o.isMesh && o.material.name === name) { o.material = o.material.clone(); o.material.color.setHex(c); } }); return obj; };
const sky = makeSky(0x4aa8f0, 0xe8f4ff, 2600); scene.add(sky); const clouds = cloudField(16, 900, 110, 5); scene.add(clouds);
scene.fog = new THREE.Fog(0xd8e8f4, 140, 900);

// ================= BIG TOWN (two clear circles: main street + school) =================
const SCH = 68;
const town = makeWorld({ center: v3(0, 0, 0), radius: 190, style: 'town', seed: 51, clear: [{ x: 0, z: -6, r: 26 }, { x: SCH, z: -6, r: 26 }] }); scene.add(town.group);
// main street hero buildings (north side faces +z, south side faces -z)
const HALE = v3(-15, 0, -9.2);
const haleHouse = building({ w: 6, h: 4.6, d: 5, wallColor: 0xb8b4a8, roofColor: 0x4a4a52, roofKind: 'gable', wall: 'siding', windowRows: 2, windowCols: 2, lit: 0.1, seed: 71 }); haleHouse.scale.setScalar(1.55); haleHouse.position.set(-15, 0, -16); scene.add(haleHouse);
const porch = new THREE.Mesh(new THREE.BoxGeometry(7, 0.3, 3), texMat(TEX.sidewalk(0xa89a88, 4), 2, 1)); porch.position.set(-15, 0.15, -10.6); porch.receiveShadow = true; scene.add(porch);
const shop = building({ w: 6, h: 4.6, d: 5, wallColor: 0xf4dc90, roofColor: 0x3a5a7a, roofKind: 'hip', wall: 'plaster', windowRows: 2, windowCols: 2, lit: 0.4, seed: 72 }); shop.scale.setScalar(1.55); shop.position.set(0, 0, -16); scene.add(shop);
const shopSign = sign(['☂ UMBRELLAS ☂'], 5.2, 0.9, '#2a5aa8', '#ffffff', 'bold 120px Inter, Arial', '#ffd23a'); shopSign.position.set(0, 4.3, -12.05); scene.add(shopSign);
const bakery = building({ w: 6, h: 4.6, d: 5, wallColor: 0xd87a5a, roofColor: 0x6a3a2a, roofKind: 'gable', wall: 'brick', windowRows: 2, windowCols: 2, lit: 0.4, chimney: true, seed: 73 }); bakery.scale.setScalar(1.55); bakery.position.set(15, 0, -16); scene.add(bakery);
[[-9, 0xa8d0e8, 'siding'], [9, 0xe0b8e0, 'plaster']].forEach(([x, c, w], i) => { const b = building({ w: 6, h: 4.6, d: 5, wallColor: c, roofColor: 0x5a3a3a, roofKind: 'hip', wall: w, windowRows: 2, windowCols: 2, lit: 0.4, seed: 80 + i }); b.scale.setScalar(1.55); b.position.set(x, 0, 12); b.rotation.y = Math.PI; scene.add(b); });
const display = [0xff5a6a, 0x3a9ad0, 0x7ad04a].map((c, i) => { const u = recolor(umbOpenM.clone(), 'canopy', c); u.scale.setScalar(0.85); u.position.set(-2 + i * 2, 0.2, -10.4); u.rotation.set(0.2, i, 0); scene.add(u); return u; });
const cart = iceM; cart.scale.setScalar(1.0); cart.position.set(6, 0.16, -7.6); scene.add(cart);
const rocker = rockerM; rocker.scale.setScalar(1.1); rocker.position.set(HALE.x, 0.3, HALE.z); rocker.rotation.y = 0; scene.add(rocker);
const truck = truckM; truck.scale.setScalar(1.0); scene.add(truck);
const lamps = [-22, -6, 10, 24].map(x => { const l = streetLamp(); l.scale.setScalar(1.5); l.position.set(x, 0.16, -5.4); scene.add(l); return l; });
const streetLife = [birds(8, v3(0, 30, -30), 28, 4), smoke(v3(17.2, 9.3, -17.5), { height: 5 })]; streetLife.forEach(o => scene.add(o));
[[-24, -11], [-5, -11.4], [5, -11.4], [24, -11]].forEach(([x, z], i) => { const t = treeRound(i + 7, 1.0); t.position.set(x, 0, z); scene.add(t); streetLife.push(windSway(t, i)); });
scene.add(grassTufts(700, { x0: -26, x1: 26, z0: -12.6, z1: -8.6 }, { flowers: 0.18, keepOut: (x, z) => Math.abs(x - HALE.x) < 4.2 || Math.abs(x) < 3.5, seed: 21 }));
scene.add(scatter(140, { x0: -26, x1: 26, z0: -7.6, z1: -4.6 }, { flat: true, colors: [0xc8902a, 0xa85a2a, 0xd8b040, 0x8a8478], seed: 5 }));
// ================= SCHOOL YARD (x 68) =================
const school = schoolBuilding('SUNNYBROOK SCHOOL'); school.scale.setScalar(1.25); school.position.set(SCH, 0, -20); scene.add(school);
const yard = new THREE.Mesh(new THREE.PlaneGeometry(34, 18), texMat(TEX.asphalt(9), 3, 1.6)); yard.rotation.x = -Math.PI / 2; yard.position.set(SCH, 0.03, -6); yard.receiveShadow = true; scene.add(yard);
for (const [x0, z0, w, d] of [[SCH - 8, -6, 0.15, 10], [SCH + 8, -6, 0.15, 10], [SCH, -1, 16, 0.15], [SCH, -11, 16, 0.15]]) { const ln = new THREE.Mesh(new THREE.PlaneGeometry(w, d), mat(0xf4f0e0)); ln.rotation.x = -Math.PI / 2; ln.position.set(x0, 0.04, z0); scene.add(ln); }
const bench = benchM; bench.scale.setScalar(1.0); bench.position.set(SCH - 6, 0.03, -3.2); bench.rotation.y = 0.25; scene.add(bench);
const schoolLife = [birds(6, v3(SCH, 26, -30), 22, 9)]; schoolLife.forEach(o => scene.add(o));
[[SCH - 15, -12], [SCH + 15, -12], [SCH - 16, 2], [SCH + 16, 2]].forEach(([x, z], i) => { const t = treeRound(i + 20, 1.1); t.position.set(x, 0, z); scene.add(t); schoolLife.push(windSway(t, i + 5)); });
scene.add(grassTufts(500, { x0: SCH - 22, x1: SCH + 22, z0: 3.5, z1: 8 }, { flowers: 0.2, seed: 23 }));
// ================= RUBY'S ROOM (x 2400) =================
const RX = 2400;
const rroom = room({ w: 8, d: 7, h: 4.4, wall: 0xf4d8e0, stripe: 0xa86a8a, floor: 'wood', floorColor: 0xb08a5a, windowWall: 'left', windows: 1 }); rroom.position.set(RX, 0, 0); scene.add(rroom);
const rWin = rroom.userData.winGlow; const rbed = bed(0xe8607a); rbed.scale.setScalar(1.35); rbed.position.set(RX + 0.8, 0, -1.4); scene.add(rbed);
const rrug = rug(0x7a5ad0); rrug.scale.setScalar(1.6); rrug.position.set(RX - 0.8, 0.01, 1); scene.add(rrug); const rshelf = shelf(); rshelf.scale.setScalar(1.4); rshelf.position.set(RX + 3.2, 0, -3.2); scene.add(rshelf);
const photo = sign(['ADA + RUBY'], 1.2, 0.8, '#fff8e8', '#c0392b', 'bold 120px Inter, Arial', '#c0392b'); photo.position.set(RX + 0.8, 3.0, -3.47); scene.add(photo);
const roomMotes = motes(50, { x0: RX - 3, x1: RX + 3, y0: 0.5, y1: 3.8, z0: -3, z1: 3 }, 0xe8f0ff, 0.03, 31); scene.add(roomMotes);

// ================= CHARACTERS =================
const mk = o => { const a = makeBlockAvatar(o); a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x)); scene.add(a); return a; };
const ruby = mk({ seed: 1, scale: 0.46, skin: 0xe0ac69, shirt: 'coat', color: 0xe8405a, pants: 0x3a3a5a, shoes: 0xffffff, hair: { style: 'long', color: 0x3a2214 }, backpack: 0x3a6ad0, face: { lashes: true, freckles: true } });
const benji = mk({ seed: 2, scale: 0.46, skin: 0x8d5524, shirt: 'tee', color: 0xffc82a, stripe: 0xff7a2a, sleeve: 0xffc82a, pants: 0x2a3a5a, shoes: 0xe84a4a, hair: { style: 'curly', color: 0x1a1010 }, headphones: 0xff4a3a });
const ada = mk({ seed: 3, scale: 0.46, skin: 0xf2d2b4, shirt: 'tee', color: 0x4ab07a, sleeve: 0x4ab07a, pants: 0x3a4a6a, shoes: 0xffffff, hair: { style: 'ponytail', color: 0xe8c060 }, face: { lashes: true } });
const hale = mk({ seed: 4, scale: 0.6, skin: 0xf2d2b4, shirt: 'jacket', color: 0x7a6a5a, sleeve: 0x7a6a5a, pants: 0x4a4a52, shoes: 0x3a2a1a, hair: { style: 'slick', color: 0xe8e8e8 }, glasses: 'round', face: { mustache: 0xe8e8e8 } });
const gary = mk({ seed: 5, scale: 0.6, skin: 0xc68642, shirt: 'suit', color: 0x4a4e5a, tie: 0x3a6ad0, pants: 0x4a4e5a, shoes: 0x1a1a1a, hair: { style: 'swoop', color: 0x2a1a10 } });
const iceKid = mk({ seed: 6, scale: 0.42, skin: 0xf2d2b4, shirt: 'tee', color: 0x7a5ad0, sleeve: 0x7a5ad0, pants: 0x3a3a3a, shoes: 0xffffff, hair: { style: 'pixie', color: 0xd86a2a } });
const KIDS = [[0x3ab0a0, 'bob', 0x6a3a1a, 0xc68642], [0xe87aa0, 'ponytail', 0x1a1010, 0x6b4226], [0x4a7ab0, 'swoop', 0xe8c060, 0xf2d2b4], [0xd8a040, 'curly', 0x2a1a10, 0x8d5524], [0x9a6ad0, 'bun', 0x3a2214, 0xe0ac69], [0x6ab04a, 'pixie', 0xe85a8a, 0xf2d2b4]]
  .map(([c, hs, hc, sk], i) => mk({ seed: 20 + i, scale: 0.44, skin: sk, shirt: i % 2 ? 'puffer' : 'tee', color: c, sleeve: c, stripe: i % 3 === 0 ? 0xffffff : null, pants: [0x2a2a3a, 0x3a4a6a, 0x4a3a2a][i % 3], shoes: [0xffffff, 0xe84a4a, 0x2a2a2a][i % 3], hair: { style: hs, color: hc }, backpack: i % 2 ? [0xe84a4a, 0x3a6ad0, 0xf0c040][i % 3] : null, face: { lashes: [1, 4].includes(i) } }));
const FOLK = [[0x5a6a8a, 'jacket', 'bob', 0x3a2a1a, 0xe0ac69, 0xff5a6a], [0x8a5a3a, 'coat', 'slick', 0x1a1010, 0x8d5524, 0x3a9ad0], [0x6a8a5a, 'puffer', 'curly', 0x2a1a10, 0xc68642, 0x7ad04a], [0xc86a8a, 'coat', 'long', 0xc8602a, 0xf2d2b4, 0xffd23a], [0x4a4a5a, 'jacket', 'swoop', 0x6a3a1a, 0x6b4226, 0x9a6ad0]]
  .map(([c, sh, hs, hc, sk, uc], i) => { const a = mk({ seed: 40 + i, scale: 0.58, skin: sk, shirt: sh, color: c, sleeve: c, pants: [0x2a2a3a, 0x4a4a5a][i % 2], shoes: 0x2a2a2a, hair: { style: hs, color: hc }, apron: i === 0 ? 0xfff4e8 : null, face: { lashes: i === 3 || i === 0 } }); const u = recolor(umbClosedM.clone(), 'canopy', uc); u.rotation.set(Math.PI, 0, 0); u.position.set(0, -1.75, 0.15); u.scale.setScalar(1.15); a.userData.P.armR.add(u); return a; });
const ALL = [ruby, benji, ada, hale, gary, iceKid, ...KIDS, ...FOLK];
const SPEAK = { R: ruby, B: benji };
ALL.forEach(a => rimShade(a)); const rimL = new THREE.DirectionalLight(0xffffff, 2.4); scene.add(rimL, rimL.target);
const EDGE = { day: [0xfff6e0, 0.7, 2.6], afternoon: [0xffd8a8, 0.6, 2.6], golden: [0xffc27a, 0.75, 3.0], room: [0xa8c0ff, 0.6, 2.4] };
const neon = neonSign('OPEN', { color: '#ff4ad0', w: 1.9 }); neon.position.set(1.4, 2.85, -11.98); scene.add(neon);
const FG = { 1: ['grass', 1, -0.9, 1.4], 2: ['bush', -1, -0.9, 1.5], 8: ['leaves', 1, 0.95, 1.4] }; const fgCards = {}; for (const [id, [k]] of Object.entries(FG)) { fgCards[id] = foreground(k, { size: 1.5 }); scene.add(fgCards[id]); }
let T = 0; const speaking = av => Object.values(VO).some(v => SPEAK[v.spk] === av && T >= v.start && T < v.start + v.dur - 0.05);
const cone = new THREE.Group(); { const c = new THREE.Mesh(new THREE.ConeGeometry(0.12, 0.34, 12), mat(0xd8a050)); c.rotation.x = Math.PI; cone.add(c); const s = new THREE.Mesh(new THREE.SphereGeometry(0.13, 14, 10), mat(0xff9ab0)); s.position.y = 0.2; cone.add(s); } scene.add(cone);
// personal rains
const RAIN = { ruby: personalRain({ height: 3.4 }), benji: personalRain({ drops: 320, height: 3.4 }), hale: personalRain({ drops: 260, height: 4.2 }), gary: personalRain({ drops: 300, height: 4.3 }), ice: personalRain({ drops: 90, height: 3.2 }) }; Object.values(RAIN).forEach(r => scene.add(r));
const bolt = new THREE.PointLight(0xd8e8ff, 0, 30, 1.2); scene.add(bolt);

// ---------- helpers ----------
let curScene = TL.scenes[0];
function put(av, x, z, ry, y = 0) { av.visible = true; av.position.set(x, y, z); av.rotation.set(0, ry, 0); av.userData.P.hip.rotation.set(0, 0, 0); return av; }
function act(av, face, p = {}, energy = 1) { const s = av.userData.P.o.seed; applyBlock(av, addPose(idle(T, s, energy), p)); setBlockFace(av, faceFrame(face, T, speaking(av), s)); }
const SIT = { legL: -1.5, legR: -1.5 }; const sitY = (av, seat) => seat - 2.0 * av.scale.x;
const headP = av => av.position.clone().add(v3(0, 4.6 * av.scale.y, 0));
const topP = av => av.position.clone().add(v3(0, 5.6 * av.scale.y, 0));
function seq(t, list) { let s0 = curScene.start; for (let i = 0; i < list.length; i++) { const [until, f] = list[i]; const end = Math.min(until, curScene.end); if (t < end || i === list.length - 1) return f(clamp((t - s0) / Math.max(0.01, end - s0))); s0 = end; } }
const lin = (cA, cB, lA, lB, fov = 55, ez = 'inOut') => u => ({ cam: lerpV(cA, cB || cA, E[ez](u)), look: lerpV(lA, lB || lA, E[ez](u)), fov });
const still = (cam, look, fov = 50, amp = 0.02) => u => ({ cam: cam.clone().lerp(look, 0.06 * E.inOut(u)).add(camBreath(T, amp)), look: look.clone(), fov }); // every hold creeps in
const cu = (av, o = {}) => u => { const d = (o.d ?? 6.2) * 1.35 * av.scale.x, ang = (o.ang ?? 0.25) + av.rotation.y, h = headP(av); const dir = v3(Math.sin(ang), 0, Math.cos(ang)); const k = o.zoom ?? 0.12; const look = h.clone().add(v3(0, (o.ly ?? -0.35) * av.scale.x, 0)); const up = (o.up ?? 0.2) * av.scale.x; return { cam: h.clone().addScaledVector(dir, d * (1.04 - k * E.inOut(u))).add(v3(0, up, 0)).add(camBreath(T, 0.012)), look, fov: o.fov ?? 40, raw: o.raw }; };
// player camera: wide lens, above head height, looking down on the place and its people
const pcam = (subject, yaw, dist = 11, height = 7, fov = 56, lookY = 1.4) => u => { const c = subject.clone().add(v3(Math.sin(yaw) * dist, height, Math.cos(yaw) * dist)); return { cam: c.lerp(subject, 0.05 * E.inOut(u)).add(camBreath(T, 0.03)), look: subject.clone().add(v3(0, lookY, 0)), fov }; };
let stick = []; const stickIds = new Set(); function S(id, text, av, t0, o = {}) { stick.push([id, text, av, t0, o]); stickIds.add(id); }

// ---------- moods ----------
function setMood(name, fx, fz) {
  scene.fog.color.setHex(0xd8e8f4); sky.visible = clouds.visible = true; town.setNight(0);
  const M_ = (top, bot, hc, hg, hi, sc, si, fogc) => { sky.userData.setColors(top, bot); hemi.color.setHex(hc); hemi.groundColor.setHex(hg); hemi.intensity = hi; sun.color.setHex(sc); sun.intensity = si; if (fogc) scene.fog.color.setHex(fogc); };
  if (name === 'day') { M_(0x3a9ef0, 0xe8f4ff, 0xe8f2ff, 0x4a5a3a, 1.2, 0xfff0d8, 2.8, 0xd8e8f4); sun.position.set(fx + 22, 40, fz + 30); }
  else if (name === 'afternoon') { M_(0x6aa0e0, 0xffe0c0, 0xffecd8, 0x5a4a3a, 1.15, 0xffd8a0, 2.4, 0xf0e0d0); sun.position.set(fx - 30, 22, fz + 26); }
  else if (name === 'golden') { M_(0xff9a5e, 0xffe0b0, 0xffe0c0, 0x5a4030, 1.25, 0xffc080, 2.8, 0xffd0a0); sun.position.set(fx - 34, 16, fz + 24); }
  else if (name === 'room') { sky.visible = clouds.visible = false; M_(0, 0, 0xd8dcf0, 0x4a4050, 1.1, 0xc8d4f0, 1.3); sun.position.set(fx - 14, 9, fz + 3); rWin.forEach(m => m.color.setHex(0x8a9ab8)); }
  sun.target.position.set(fx, 0, fz);
}
const $ = id => document.getElementById(id);
const HL = w => /rains?|rain|storm|drizzle|wet|thunder/i.test(w) ? '#8ad0ff' : /sunny|sun|stays|alone/i.test(w) ? '#ffd24a' : /eleven|five|three/i.test(w) ? '#7dffa8' : null;

window.renderAt = function (t) {
  T = t; stick = []; hideOverlays(); ALL.forEach(a => a.visible = false); Object.values(RAIN).forEach(r => r.visible = false); cone.visible = false; truck.visible = false; bolt.intensity = 0;
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1]; curScene = sc; const lt = t - sc.start;
  let C = { cam: v3(0, 5, 12), look: v3(0, 1.5, -5), fov: 55 }, mood = 'day', fx = 0, fz = -6, life = streetLife, bloomS = 0.3, flash = 0, sty = 'none', styAmt = 0, kin = null, shake = v3();
  const rain = (r, av, k, storm = 0, wet = 3) => { r.visible = true; r.userData.update(t, av.position.clone().add(v3(0, av.position.y > 0.5 ? -av.position.y + 0.3 : 0, 0)), k, storm, wet); };
  const walkers = (n, z, dir, speed = 1.1, x0 = -24, x1 = 24) => FOLK.slice(0, n).forEach((f, i) => { const L = x1 - x0; const d = (t * speed + i * 9.3) % L; const x = dir > 0 ? x0 + d : x1 - d; put(f, x, z + (i % 2) * 0.9, dir > 0 ? Math.PI / 2 : -Math.PI / 2); act(f, 'smile', walk(t * speed + i * 9.3, 2.4 * f.scale.x)); });
  const hookFolk = () => FOLK.slice(0, 3).forEach((f, i) => { const d = (t * 1.2 + i * 6) % 30; put(f, -14 + d, -7.9 - (i % 2) * 0.7, Math.PI / 2); act(f, i === 1 ? 'sideeye' : 'smile', addPose(walk(d, 2.4 * f.scale.x), i === 1 ? { headY: -0.7 } : {})); });
  switch (sc.id) {
    case 1: { mood = 'day'; put(gary, -1.6, -6.2, 0.3); act(gary, 'sad', { headX: 0.25, armLz: 0.1, armRz: -0.1 }, 0.6); rain(RAIN.gary, gary, 1, 0.25); hookFolk();
      C = seq(t, [[99, still(v3(1.6, 3.4, 1.2), v3(-1.4, 2.0, -6.2), 48)]]); break; }
    case 2: { mood = 'day';
      if (t < vs('storm') - 0.05) { const tDrop = vs('drizzle') + 1.0; put(iceKid, 4.0, -6.0, 0.5); act(iceKid, t > tDrop + 0.3 ? 'cry' : 'smile', t < tDrop ? { armRx: -1.2 } : take(t, tDrop + 0.1, 0.8), 1.1);
        cone.visible = true; if (t < tDrop) { iceKid.updateMatrixWorld(true); const hp = new THREE.Vector3(); iceKid.userData.P.armR.children[0].getWorldPosition(hp); cone.position.copy(hp).add(v3(0, -0.2, 0.2)); cone.rotation.set(0, 0, 0); }
        else { const b = bounce(t, tDrop, 0.85, { e: 0.25 }); cone.position.set(4.25, 0.12 + b.y, -5.55); cone.rotation.set(0, 0, Math.min(1.6, (t - tDrop) * 5)); }
        rain(RAIN.ice, iceKid, t > tDrop + 0.3 ? 0.35 : 0, 0, 1); put(FOLK[0], 6.2, -8.9, 0.2); act(FOLK[0], 'smile', { armLx: -1.0, armLz: 0.2 }); // the ice-cream seller
        S('s5', '5 SEC', iceKid, tDrop + 0.5, { dx: 160, dy: -40, banner: true, size: 64 });
        C = seq(t, [[99, still(v3(7.4, 2.8, 1.2), v3(4.8, 1.4, -6.0), 50)]]); }
      else { const tB = vs('storm') + 1.2; put(gary, -1.6, -6.2, 0.2); act(gary, t > tB ? 'cry' : 'sad', { headX: 0.3, armLx: -0.9, armRx: -0.9 }, 0.5); rain(RAIN.gary, gary, 1, 1); flash = Math.max(0, 1 - Math.abs(t - tB) / 0.12) * 0.7; bolt.intensity = flash * 30; bolt.position.copy(gary.position).add(v3(0, 6, 1)); shake = kick(t, tB, 0.08);
        S('s3', '3 DAYS', gary, vs('storm') + 1.4, { dx: 170, dy: -30, banner: true, size: 64 });
        C = seq(t, [[99, still(v3(0.6, 1.6, 0.8), v3(-1.6, 3.2, -6.2), 52)]]); }
      break; }
    case 3: { mood = 'day'; walkers(5, -6.3, 1, 1.1);
      put(hale, HALE.x, HALE.z, 0, sitY(hale, 0.3 + 0.86)); act(hale, 'sad', addPose(SIT, { headX: 0.2, bodyX: -0.1 }), 0.4); rocker.rotation.x = Math.sin(t * 1.2) * 0.04; rain(RAIN.hale, hale, 1, 0.5, 9);
      if (t < vs('hale') - 0.05) C = seq(t, [[99, pcam(v3(0, 0, -7), 0.35, 13, 8, 58)]]);
      else { FOLK.slice(0, 2).forEach((f, i) => { const d = (t - vs('hale')) * 1.2 + i * 2; const x = -20 + d * 1.3; const z = -6.2 + Math.max(0, 1 - Math.abs(x - HALE.x) / 6) * 3.0 + i * 0.6; put(f, x, z, Math.PI / 2 - (x < HALE.x ? 0.35 : -0.35)); act(f, 'worried', walk(d * 1.3, 2.4 * f.scale.x)); });
        S('s11', '11 YEARS', hale, vs('hale') + 2.6, { dx: 0, dy: -120, banner: true, size: 64 });
        C = seq(t, [[99, lin(v3(-8.5, 4.6, 3.5), v3(-10.5, 4.0, 1.5), v3(-14.5, 2.0, -9.0), null, 52)]]); }
      break; }
    case 4: { mood = 'day'; fx = SCH; fz = -6; life = schoolLife; const B0 = v3(SCH + 1, 0, -5);
      const follow = t > vs('never') - 0.1 && t < vs('sunny') - 0.1; const fw = follow ? travel(t, vs('never'), 3.2, 5) : (t >= vs('sunny') - 0.1 ? 5 : 0);
      put(benji, B0.x - fw, B0.z, follow ? -Math.PI / 2 : 0.15); const sunny = t > vs('sunny');
      act(benji, sunny ? 'laugh' : 'grin', follow ? walk(fw, 2.4 * 0.46) : sunny ? mixPose({}, { armLz: 2.6, armRz: -2.6 }, gestureW(t, vs('sunny'), 2)) : { armRx: -1.0 + Math.sin(t * 5) * 0.4, armLz: 0.6 + Math.sin(t * 4) * 0.3 }, 1.3);
      KIDS.forEach((k, i) => { const a = Math.PI - 1.45 + i * 0.58; const x = benji.position.x + Math.sin(a) * 2.5 + (follow ? 1.2 : 0), z = benji.position.z + Math.cos(a) * 2.1; put(k, x, z, follow ? -Math.PI / 2 : faceTo(x, z, benji.position.x, benji.position.z + 2.5));
        act(k, i % 3 === 1 ? 'laugh' : 'beam', follow ? walk(fw + i, 2.4 * 0.44) : sunny ? mixPose({}, { armLz: 2.4, armRz: -2.4 }, gestureW(t, vs('sunny') + 0.15 + i * 0.06, 2)) : { hipY: Math.max(0, Math.sin(t * 9 + i)) * 0.06 }, 1.2); });
      if (sunny) S('sun1', '☀', benji, vs('sunny') + 0.2, { dx: 110, dy: -60, size: 110 });
      C = seq(t, [[vs('never') - 0.05, pcam(v3(SCH + 1, 0, -5), 0.3, 10.5, 6.5, 56)], [vs('sunny') - 0.05, pcam(v3(SCH - 2, 0, -5), -0.25, 11, 5.5, 56)], [99, cu(benji, { ang: 0.1, d: 9.0, zoom: 0.1, ly: 0.1 })]]); break; }
    case 5: { mood = 'day'; const tGo = vs('moved') + 1.9; const td = Math.max(0, t - tGo);
      truck.visible = true; truck.position.set(11.5 + td * td * 1.6, 0, -1.2); truck.rotation.y = 0;
      if (t < tGo - 0.2) { put(ada, 7.4, -3.4, -0.9); act(ada, 'sad', mixPose({}, { armRz: -2.6 }, gestureW(t, vs('moved') + 0.2, 1.4))); }
      put(ruby, 1.8, -5.8, 0.6); const rs = t > vs('started'); act(ruby, rs ? 'cry' : 'sad', t < tGo + 0.6 ? mixPose({}, { armRz: -2.5 }, gestureW(t, vs('moved') + 0.4, 2.2)) : { headX: 0.25 }, 0.7);
      rain(RAIN.ruby, ruby, rs ? clamp((t - vs('started')) / 1.5) : 0, 0, (t - vs('started')));
      C = seq(t, [[vs('started') - 0.05, u => ({ ...still(v3(4.6, 3.6, 7.0), v3(4.6, 1.6, -4.6), 60)(u), raw: true })], [99, cu(ruby, { ang: 0.2, d: 8.4, zoom: 0.2, ly: 0.1 })]]); break; }
    case 6: { if (t < vs('bed') - 0.05) { mood = 'day';
        if (t < vs('run') - 0.05) { const tT = vs('smile') + 1.5; put(ruby, 0.4, -5.6, 0.4); act(ruby, t < tT ? 'grin' : 'scared', t < tT ? {} : take(t, tT, 1)); rain(RAIN.ruby, ruby, 1, t > tT ? 0.7 : 0.1, 4);
          flash = Math.max(0, 1 - Math.abs(t - tT) / 0.12) * 0.75; bolt.intensity = flash * 30; bolt.position.copy(ruby.position).add(v3(0, 6, 1)); shake = kick(t, tT, 0.07); S('bang', '!', ruby, tT + 0.05, { dx: 120, dy: -50, size: 150, color: '#ffe14d' });
          C = seq(t, [[99, cu(ruby, { ang: 0.2, d: 8.8, zoom: 0.15, ly: 0.2 })]]); }
        else { const d = (t - vs('run')) * 5.5; put(ruby, -8 + d, -6.0, Math.PI / 2); act(ruby, 'scared', run(d, 2.4 * 0.46 * 1.4), 0.4); const lag = Math.max(0, 1.4 - (t - vs('run')) * 0.9); rain(RAIN.ruby, { position: ruby.position.clone().add(v3(-lag, 0, 0)) }, 1, 0.4, 4);
          walkers(3, -7.2, -1, 1.0);
          S('q1', '???', ruby, vs('run') + 1.6, { dx: 120, dy: -60, size: 100, color: '#ffe14d' });
          C = seq(t, [[99, () => ({ cam: ruby.position.clone().add(v3(3.6, 2.6, 6.0)).add(camBreath(T, 0.04)), look: ruby.position.clone().add(v3(0.8, 1.5, 0)), fov: 52 })]]); } }
      else { mood = 'room'; fx = RX; fz = 0; life = [roomMotes]; put(ruby, RX + 0.8, -1.9, 0, 0.95); ruby.rotation.x = 0; act(ruby, 'cry', addPose(SIT, { bodyX: -0.25, headX: 0.15 }), 0.6);
        rain(RAIN.ruby, ruby, 1, 0.2, 4); RAIN.ruby.userData.update(t, v3(RX + 0.8, 0.9, -1.5), 1, 0.2, 4);
        S('q2', '???', ruby, vs('bed') + 1.3, { dx: 130, dy: -50, size: 110, color: '#ffe14d' });
        C = seq(t, [[99, still(v3(RX - 1.6, 3.0, 3.6), v3(RX + 0.6, 1.6, -1.4), 50)]]); }
      break; }
    case 7: { mood = 'day'; fx = SCH; fz = -6; life = schoolLife; put(ruby, SCH - 6.3, -3.4, 0.25, sitY(ruby, 0.95)); act(ruby, 'cry', addPose(SIT, { headX: 0.3, armLx: -0.4, armRx: -0.4 }), 0.5); rain(RAIN.ruby, ruby, 1, 0.3, 6);
      KIDS.forEach((k, i) => { const a = -0.9 + i * 0.36; const back = travel(t, sc.start + 0.4 + i * 0.12, 1.4, 3.2); const x = SCH - 6.3 + Math.sin(a) * (2.2 + back), z = -3.4 + Math.cos(a) * (2.0 + back) + 0.3; put(k, x, z, faceTo(x, z, SCH - 6.3, -3.4)); act(k, 'worried', walk(back * 1.2 + i, 2.4 * 0.44, 0.5)); });
      C = seq(t, [[99, pcam(v3(SCH - 5.5, 0, -3), -0.45, 12, 7.5, 54)]]); break; }
    case 8: { mood = 'day'; fx = SCH; fz = -6; life = schoolLife; const tSit = vs('sit') - 0.1; const stopK = clamp((t - vs('stopped') - 0.1) / 1.2);
      put(ruby, SCH - 6.3, -3.4, 0.25, sitY(ruby, 0.95)); act(ruby, stopK > 0.6 ? 'surprise' : 'cry', addPose(SIT, { headX: stopK > 0.5 ? -0.05 : 0.3 }, t > vs('sit') ? { headY: 0.4 } : {}), 0.5);
      rain(RAIN.ruby, ruby, 1 - stopK, 0.3 * (1 - stopK), 6);
      const wk = travel(t, sc.start + 0.3, Math.max(0.5, tSit - sc.start - 0.3), 4.6); if (t < tSit) { put(benji, SCH - 6.3 + 0.9 + 4.6 - wk, -3.0 + (4.6 - wk) * 0.5, faceTo(0, 0, -1, -0.5)); act(benji, 'smile', walk(wk, 2.4 * 0.46)); }
      else { put(benji, SCH - 5.2, -3.1, 0.25 - 0.5, sitY(benji, 0.95)); act(benji, 'smile', SIT); }
      KIDS.forEach((k, i) => { const a = -0.9 + i * 0.36; const x = SCH - 6.3 + Math.sin(a) * 5.4, z = -3.4 + Math.cos(a) * 5.2 + 0.3; put(k, x, z, faceTo(x, z, SCH - 6.3, -3.4)); act(k, t > tSit ? 'surprise' : 'worried', {}); });
      C = seq(t, [[tSit, pcam(v3(SCH - 5.4, 0, -3), -0.35, 10, 5.5, 52)], [99, still(v3(SCH - 4.6, 2.2, 1.6), v3(SCH - 5.8, 1.5, -3.3), 44)]]); break; }
    case 9: case 10: { mood = sc.id === 9 ? 'afternoon' : 'golden'; fx = 0; fz = -6;
      const bx = sc.id === 9 ? lerp(4, -5, clamp((t - sc.start) / 9)) : lerp(-5, -14, clamp((t - sc.start) / 9)); put(benji, bx, -6.0, -Math.PI / 2); const walking = sc.id === 10 || t < vs('howlong');
      const together = sc.id === 10 && t > vs('walked') + 0.4; const storm = sc.id === 9 ? clamp((t - vs('alone') - 0.6) / 1.6) : 1 - clamp((t - vs('walked') - 0.4) / 1.4);
      act(benji, together ? (t > vs('sideup2') ? 'laugh' : 'smile') : sc.id === 9 && t > vs('howlong') ? 'cry' : 'sad', walking ? walk(Math.abs(bx) * 1.0, 2.4 * 0.46, 0.8) : { headX: 0.3 }, 0.6);
      rain(RAIN.benji, benji, storm, storm, 6); if (sc.id === 9) { const tB = vs('biggest') + 0.8; flash = Math.max(0, 1 - Math.abs(t - tB) / 0.1) * 0.8 + Math.max(0, 1 - Math.abs(t - tB - 2.6) / 0.1) * 0.5; bolt.intensity = flash * 40; bolt.position.copy(benji.position).add(v3(0, 7, 1)); shake = kick(t, tB, 0.05); }
      if (sc.id === 9) { const rk = travel(t, vs('howlong') - 1.2, 1.6, 4.0); put(ruby, 11 - rk, -4.6, t < vs('howlong') - 1.2 ? -1.75 : faceTo(11 - rk, -4.6, bx, -6)); act(ruby, t > vs('howlong') ? 'sad' : 'surprise', rk > 0 && rk < 3.4 ? walk(rk, 2.4 * 0.46) : {}); }
      else { const rx = bx + (together ? 0.9 : 0.9 + (1 - clamp((t - sc.start) / 0.5)) * 3); put(ruby, rx, -5.0, -Math.PI / 2 + 0.25); act(ruby, t > vs('sideup') ? 'beam' : 'smile', walk(Math.abs(rx) * 1.0, 2.4 * 0.46, 0.8)); }
      if (sc.id === 10 && t > vs('stays')) { sty = 'rays'; styAmt = clamp((t - vs('stays')) / 0.8) * 0.45; style.light(0.1, 0.95); bloomS = 0.35; }
      if (sc.id === 10 && t > vs('sideup2') + 0.3) S('sun2', '☀', benji, vs('sideup2') + 0.3, { dx: 120, dy: -60, size: 110 });
      if (sc.id === 9) C = seq(t, [[vs('biggest') - 0.05, () => ({ cam: benji.position.clone().add(v3(1.6, 2.8, 7.4)).add(camBreath(T, 0.03)), look: benji.position.clone().add(v3(-1.2, 1.6, 0)), fov: 50 })],
          [vs('howlong') - 0.05, () => ({ cam: v3(14.2, 3.0, -2.4).add(camBreath(T, 0.02)), look: benji.position.clone().add(v3(0, 2.6, 0)), fov: 40, raw: true })], [vs('dad') - 0.05, cu(ruby, { ang: 0.2, d: 8.6, ly: 0.15 })], [99, cu(benji, { ang: -0.25, d: 8.4, zoom: 0.18, ly: 0.15 })]]);
      else C = seq(t, [[vs('sideup') - 0.05, () => ({ cam: benji.position.clone().add(v3(-6.5, 2.6, 6.2)).add(camBreath(T, 0.03)), look: benji.position.clone().add(v3(0.4, 1.6, 0.5)), fov: 48 })], [99, () => ({ cam: benji.position.clone().add(v3(-4.2, 2.1, 3.6)).add(camBreath(T, 0.02)), look: benji.position.clone().add(v3(0.5, 1.9, 0.5)), fov: 42 })]]);
      break; }
    case 11: { mood = t > vs('sun') + 0.6 ? 'golden' : 'day'; fx = -12; fz = -8;
      put(hale, HALE.x, HALE.z, 0, sitY(hale, 0.3 + 0.86)); const sunK = clamp((t - vs('sun') - 0.6) / 1.6); act(hale, sunK > 0.5 ? 'beam' : t > vs('sun') ? 'surprise' : 'sad', addPose(SIT, { headX: 0.2 - sunK * 0.3, bodyX: -0.1 }), 0.4);
      rocker.rotation.x = Math.sin(t * 1.2) * 0.04; rain(RAIN.hale, hale, 1 - sunK, 0.5 * (1 - sunK), 9);
      const crew = [ruby, benji, ...KIDS]; crew.forEach((k, i) => { const arrive = travel(t, sc.start + 0.2 + i * 0.15, 3.0, 1); const tx = HALE.x - 3.4 + (i % 4) * 2.2 + (i > 3 ? 1.1 : 0), tz = HALE.z + 2.0 + Math.floor(i / 4) * 1.5; const sx = tx + 6, sz = tz + 6; const x = lerp(sx, tx, arrive), z = lerp(sz, tz, arrive);
        put(k, x, z, arrive < 1 ? faceTo(sx, sz, tx, tz) : faceTo(tx, tz, HALE.x, HALE.z) + 0.4); act(k, sunK > 0.3 ? 'beam' : 'smile', arrive < 1 ? walk(arrive * 8, 2.4 * k.scale.x) : {}); });
      S('next', 'THE NEXT DAY', null, sc.start + 0.1, { x: 540, y: 300, banner: true, size: 70, dur: 2.0 });
      if (sunK > 0) { sty = 'rays'; styAmt = sunK * (t > vs('sun') + 0.5 ? 0.3 : 0.55); style.light(0.08, 0.97); bloomS = 0.32; }
      C = seq(t, [[vs('sun') + 0.5, pcam(v3(HALE.x + 0.5, 0, HALE.z + 2.5), 0.35, 12, 6.5, 54)], [99, cu(hale, { ang: 0.15, d: 8.0, zoom: 0.18, ly: 0.1 })]]); break; }
    case 12: { mood = 'golden'; fx = 0; fz = -6; streetLife.forEach(o => o.visible = true);
      C = seq(t, [[99, lin(v3(4, 14, 18), v3(24, 50, 74), v3(-8, 2, -8), v3(0, 0, -60), 52, 'in')]]); kin = ['Who', 'would', 'YOU', 'stay', 'with?']; break; }
  }
  setMood(mood, fx, fz); updateAll(life, t); streetLife.forEach(o => o.visible = life === streetLife || sc.id === 12); schoolLife.forEach(o => o.visible = life === schoolLife); roomMotes.visible = life.includes?.(roomMotes) ?? false;
  clouds.position.x = (t * 1.2) % 60; fill.position.copy(C.cam).add(v3(0, 3, 0)); fill.target.position.copy(C.look); fill.intensity = mood === 'room' ? 0.7 : 0.85;
  // keep the camera out of walls, trees and props (characters never block)
  if (!C.raw && sc.id !== 12) C.cam = safeCam(scene, C.look, C.cam).cam;
  if (camera.fov !== C.fov) { camera.fov = C.fov; camera.updateProjectionMatrix(); }
  camera.position.copy(C.cam).add(shake); camera.lookAt(C.look); camera.updateMatrixWorld(); sky.position.copy(camera.position); bloom.strength = bloomS;
  const ed = EDGE[mood] || EDGE.day; RIM.set(ed[0], ed[1]); rimL.color.setHex(ed[0]); rimL.intensity = ed[2]; aimRim(rimL, camera.position, C.look);
  for (const c of Object.values(fgCards)) c.visible = false; const fg = FG[sc.id]; if (fg) placeForeground(fgCards[sc.id], C.cam, C.look, { side: fg[1], down: fg[2], dist: fg[3], fov: C.fov });
  neon.flicker(t);
  style.set(sty, styAmt, t); composer.render();
  const tn = $('tint'); tn.style.background = '#eef4ff'; tn.style.mixBlendMode = 'normal'; tn.style.opacity = flash;
  for (const id of stickIds) if (!stick.some(s => s[0] === id)) sticker(id, '', { x: -999, y: -999 }, t, -99, { dur: 0 });
  for (const [id, text, av, t0, o] of stick) { let pos = { x: o.x ?? 540, y: o.y ?? 400 }; if (av) { const p = toScreen(topP(av), camera); pos = { x: clamp(p.x + (o.dx ?? 0), 160, 920), y: clamp(p.y + (o.dy ?? 0), 220, 1300) }; } sticker(id, text, pos, t, t0, o); }
  if (kin) kineticTitle('kin', kin, t, sc.start + 0.3, { y: 360, size: 128, colors: ['#fff', '#fff', '#ffd24a', '#7dffa8', '#fff'] });
  const cap = kin ? null : TL.captions.find(c => t >= c.start && t < c.end + 0.05);
  popWord(cap ? cap.text : '', cap ? cap.start : 0, t, cap ? (HL(cap.text) || (cap.spk === 'N' ? null : '#ffffff')) : null);
  return true;
};
window.__scene = scene; window.DURATION = TL.duration; window.READY = true;

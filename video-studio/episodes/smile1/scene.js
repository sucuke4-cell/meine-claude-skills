// "In This Town, Every Smile Costs $1…" — block style. Pennyvale: grey Tin Street (origin), golden Goldcrest Hill (z -95), Pip's kitchen (x 200).
// Hero props (jar, cake, statue, mansion, coin) are modelled in Blender (blender/make_props.py) and loaded as GLB.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { makeBlockAvatar, setBlockFace, poseBlock, talkBlock, walkBlock } from '../../shared/avatars_block.js';
import { rng, clamp, lerp, ease, easeOut, v3, lerpV, faceTo, mat,
  setupRenderer, setupComposer, makeSky, cloudField, ground, contactShadow, treeRound, building } from '../../shared/world_kit.js';
import { room, counter, fridge, streetLamp, sign } from '../../shared/interior_kit.js';
import { SHOT, shake } from '../../shared/camera_kit.js';
import { initHUD, popWord, meter, stamp, speedLines, toScreen } from '../../shared/hud_kit.js';

const TL = await (await fetch('./timeline.json')).json();
const W = 1080, H = 1920, VO = TL.vo;
const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur;

const renderer = setupRenderer(W, H);
const scene = new THREE.Scene();
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.35;
const camera = new THREE.PerspectiveCamera(50, W / H, 0.1, 600); scene.add(camera);
const { composer, bloom } = setupComposer(renderer, scene, camera, W, H);
const hemi = new THREE.HemisphereLight(0xd8ecff, 0x50604a, 1.2); scene.add(hemi);
const sun = new THREE.DirectionalLight(0xfff0d8, 2.4); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left: -30, right: 30, top: 30, bottom: -30, near: 1, far: 160 }); sun.shadow.bias = -0.0005; sun.shadow.normalBias = 0.02; scene.add(sun, sun.target);
const frontFill = new THREE.DirectionalLight(0xfff2e4, 0.9); scene.add(frontFill, frontFill.target);
initHUD();

// ---------- Blender models ----------
const loader = new GLTFLoader();
const glb = async n => { const g = (await loader.loadAsync(`./models/${n}.glb`)).scene; g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; if (o.material.transparent) { o.castShadow = false; o.material.depthWrite = false; o.renderOrder = 2; } } }); return g; };
const [jarM, cakeM, statueM, mansionM, coinM] = await Promise.all(['jar', 'cake', 'statue', 'mansion', 'coin'].map(glb));
const flameMats = []; cakeM.traverse(o => { if (o.isMesh && o.material.name === 'flame') { o.material.toneMapped = false; flameMats.push(o.material); } });

// ================= TIN STREET (origin) =================
const sky = makeSky(0x7ac0f0, 0xeaf4ff, 400); scene.add(sky);
const clouds = cloudField(12, 200, 45, 3); scene.add(clouds);
const grass = ground(260, 260, 'grass', 0x6aa84a, 0x5a9a3e, 30); scene.add(grass);
const road = new THREE.Mesh(new THREE.PlaneGeometry(7, 60), mat(0x5a5e66, { roughness: 0.95 })); road.rotation.x = -Math.PI / 2; road.position.set(0, 0.02, -2); road.receiveShadow = true; scene.add(road);
for (let z = 24; z > -30; z -= 4) { const d = new THREE.Mesh(new THREE.PlaneGeometry(0.18, 1.6), mat(0xe8e4d0)); d.rotation.x = -Math.PI / 2; d.position.set(0, 0.03, z); scene.add(d); }
for (const s of [-1, 1]) { const sw = new THREE.Mesh(new THREE.BoxGeometry(3.2, 0.16, 60), mat(0x9a9890, { roughness: 0.9 })); sw.position.set(s * 5.1, 0.08, -2); sw.receiveShadow = true; scene.add(sw); }
const TIN_COLS = [0x8a8e96, 0x9a9488, 0x7a8490, 0xa09a94, 0x868a80, 0x948c8c];
const houses = [];
[[-1, 13], [-1, 4.5], [-1, -4], [-1, -12.5], [1, 13], [1, 4.5], [1, -4], [1, -12.5]].forEach(([s, z], i) => {
  const b = building({ w: 5, h: 4.6, d: 5, wallColor: TIN_COLS[i % 6], roofColor: 0x4a4e56, roofKind: i % 2 ? 'gable' : 'hip', windowRows: 2, windowCols: 2, lit: 0.15, doorSide: s, trimColor: 0xc8c4bc, chimney: i % 3 === 0, seed: 20 + i });
  b.scale.setScalar(1.6); b.position.set(s * 11.2, 0, z); b.rotation.y = -s * Math.PI / 2; scene.add(b); houses.push(b);
});
const lamps = [-1, 1].flatMap(s => [9, 0, -9].map(z => { const l = streetLamp(); l.scale.setScalar(1.5); l.position.set(s * 4.1, 0.16, z); l.rotation.y = s > 0 ? Math.PI : 0; scene.add(l); return l; }));
const plaza = new THREE.Mesh(new THREE.CylinderGeometry(7, 7, 0.14, 48), mat(0xb0aca2, { roughness: 0.9 })); plaza.position.set(0, 0.07, -24); plaza.receiveShadow = true; scene.add(plaza);
statueM.scale.setScalar(1.25); statueM.position.set(0, 0.14, -24); scene.add(statueM);
const PIPDOOR = v3(-6.9, 0, 4.5 + 0.22 * 5 * 1.6 * -1); // door of house [-1, 4.5] faces +x
// ================= GOLDCREST HILL (z -95) =================
const HZ = -95, HY = 22;
const hill = new THREE.Mesh(new THREE.CylinderGeometry(30, 58, HY, 64), mat(0x6ab04a, { roughness: 0.9 })); hill.position.set(0, HY / 2, HZ); hill.receiveShadow = true; scene.add(hill);
const hillTop = new THREE.Mesh(new THREE.CylinderGeometry(30, 30, 0.2, 64), mat(0x7ac05a, { roughness: 0.9 })); hillTop.position.set(0, HY + 0.05, HZ); scene.add(hillTop);
const goldRoad = new THREE.Mesh(new THREE.PlaneGeometry(4, 34), mat(0xf2c84a, { metalness: 0.6, roughness: 0.3 })); goldRoad.rotation.x = -Math.PI / 2 + Math.atan2(HY, 28); goldRoad.position.set(0, HY / 2 + 0.3, HZ + 44); scene.add(goldRoad);
const mansions = [[-14, -88, 0.35, 1.5], [0, -100, 0, 2.0], [14, -88, -0.35, 1.5]].map(([x, z, ry, s]) => { const m = mansionM.clone(); m.scale.setScalar(s); m.position.set(x, HY + 0.1, z); m.rotation.y = ry; scene.add(m); return m; });
{ const r = rng(5); for (let i = 0; i < 22; i++) { const a = r() * Math.PI * 2, rr = 22 + r() * 6; const t = treeRound(i + 3, 1.1); t.position.set(Math.cos(a) * rr, HY, HZ + Math.sin(a) * rr); if (Math.sin(a) < 0.3) scene.add(t); } for (let i = 0; i < 24; i++) { const t = treeRound(i + 60, 1.2); const s = i % 2 ? 1 : -1; t.position.set(s * (20 + r() * 50), 0, -30 - r() * 40); scene.add(t); } }

// ================= PIP'S KITCHEN (x 200) =================
const KX = 200;
const kit = room({ w: 10, d: 8, h: 4.6, wall: 0xd8d0c0, stripe: 0x8a9aaa, floor: 'tile', windowWall: 'left', windows: 2 }); kit.position.set(KX, 0, 0); scene.add(kit);
const sinkC = counter(3); sinkC.scale.setScalar(1.4); sinkC.position.set(KX + 1.6, 0, -3.45); scene.add(sinkC);
const basin = new THREE.Mesh(new THREE.BoxGeometry(1.2, 0.06, 0.7), mat(0xc8ccd0, { metalness: 0.7, roughness: 0.3 })); basin.position.set(KX + 1.6, 1.34, -3.45); scene.add(basin);
const tap = new THREE.Mesh(new THREE.TorusGeometry(0.22, 0.04, 8, 16, Math.PI), mat(0xd0d4d8, { metalness: 0.9, roughness: 0.2 })); tap.position.set(KX + 1.6, 1.5, -3.85); scene.add(tap);
const cabHole = new THREE.Mesh(new THREE.BoxGeometry(1.3, 0.95, 0.05), mat(0x2a2620)); cabHole.position.set(KX + 1.6, 0.55, -2.93); scene.add(cabHole);
const cabDoor = new THREE.Mesh(new THREE.BoxGeometry(0.66, 0.95, 0.05), mat(0xf0ece4)); cabDoor.position.set(KX + 0.6, 0.55, -2.6); cabDoor.rotation.y = -1.2; scene.add(cabDoor);
const fr = fridge(); fr.scale.setScalar(1.4); fr.position.set(KX + 4.1, 0, -3.4); scene.add(fr);
const table = new THREE.Group(); { const top = new THREE.Mesh(new THREE.BoxGeometry(2.6, 0.12, 1.5), mat(0xb08a5a)); top.position.y = 1.35; top.castShadow = true; table.add(top); for (const [x, z] of [[-1.15, -0.6], [1.15, -0.6], [-1.15, 0.6], [1.15, 0.6]]) { const l = new THREE.Mesh(new THREE.BoxGeometry(0.12, 1.3, 0.12), mat(0x8a6a44)); l.position.set(x, 0.65, z); table.add(l); } const basket = new THREE.Mesh(new THREE.BoxGeometry(0.8, 0.4, 0.55), mat(0xd8c49a)); basket.position.set(0.7, 1.61, 0); table.add(basket); [0x8ab0d8, 0xe8e4dc, 0xd88a8a].forEach((c, i) => { const cl = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.08, 0.45), mat(c)); cl.position.set(-0.4, 1.45 + i * 0.08, 0); table.add(cl); }); }
table.position.set(KX - 1.6, 0, 0.2); scene.add(table);
const backDoor = new THREE.Mesh(new THREE.BoxGeometry(1.5, 3.2, 0.06), mat(0x1a1410)); backDoor.position.set(KX - 2.6, 1.6, -3.97); scene.add(backDoor);
const backDoorPanel = new THREE.Mesh(new THREE.BoxGeometry(1.45, 3.15, 0.08), mat(0x8a5a3a)); backDoorPanel.position.set(KX - 3.35, 1.6, -3.3); backDoorPanel.rotation.y = -1.3; scene.add(backDoorPanel);
const calendar = sign(['NOV', '28'], 0.7, 0.9, '#ffffff', '#c0392b', 'bold 260px Inter, Arial', '#c0392b'); calendar.position.set(KX + 0.1, 2.6, -3.95); scene.add(calendar);
const kitLamp = new THREE.PointLight(0xffe0b0, 0, 12, 1.5); kitLamp.position.set(KX, 4.0, 0); scene.add(kitLamp);
const jar = jarM; jar.scale.setScalar(0.55); scene.add(jar);
const jarGlow = new THREE.PointLight(0xffc840, 0, 4, 1.6); scene.add(jarGlow);
const cake = cakeM; cake.scale.setScalar(0.5); scene.add(cake);
const cakeLight = new THREE.PointLight(0xffa040, 0, 6, 1.6); scene.add(cakeLight);
const coins = Array.from({ length: 10 }, () => { const c = coinM.clone(); c.scale.setScalar(0.28); c.visible = false; scene.add(c); return c; });

// ================= CHARACTERS =================
const pip = makeBlockAvatar({ seed: 1, scale: 0.46, skin: 0xc68642, shirt: 'tee', color: 0xf0b030, stripe: 0x3a6ab0, sleeve: 0xf0b030, pants: 0x4a5a7a, shoes: 0xe8e4dc, hair: { style: 'curly', color: 0x2a1a10 }, hat: 'beanie', hatColor: 0xd04030, face: { freckles: true } });
const mom = makeBlockAvatar({ seed: 2, scale: 0.6, skin: 0xc68642, shirt: 'uniform', color: 0x2a8a8a, trim: 0xe8e4dc, pants: 0x3a3a4a, shoes: 0x2a2a2a, hair: { style: 'bun', color: 0x1a1010 }, face: { lashes: true } });
const sterling = makeBlockAvatar({ seed: 3, scale: 0.46, skin: 0xf2d2b4, shirt: 'suit', color: 0xf6f0e0, tie: 0xe8b830, button: 0xe8b830, pants: 0xf6f0e0, shoes: 0x6a4020, hair: { style: 'slick', color: 0xf0d070 }, glasses: 'sunglasses', chain: true });
const rich = [
  makeBlockAvatar({ seed: 4, scale: 0.6, skin: 0xf2d2b4, shirt: 'suit', color: 0x1a1a2a, tie: 0xe8b830, pants: 0x1a1a2a, shoes: 0x1a1a1a, hair: { style: 'slick', color: 0x8a8a8a }, hat: 'tophat', chain: true, face: { mustache: 0x6a6a6a } }),
  makeBlockAvatar({ seed: 5, scale: 0.58, skin: 0xe0ac69, shirt: 'coat', color: 0xe88ab0, pants: 0xe88ab0, shoes: 0xf0f0f0, hair: { style: 'long', color: 0xf0d070 }, glasses: 'sunglasses', pearls: true, fur: 0xfaf6f0, face: { lashes: true } }),
  makeBlockAvatar({ seed: 6, scale: 0.6, skin: 0x8d5524, shirt: 'suit', color: 0xf0ece4, tie: 0x7a2a8a, pants: 0xf0ece4, shoes: 0x3a2010, hair: { style: 'swoop', color: 0x1a1010 }, glasses: 'gold', chain: true }),
];
const tin = [
  [0x5a6a7a, 'jacket', 'bob', 0x3a2a1a, 0xe0ac69], [0x7a6a5a, 'coat', 'slick', 0x2a2a2a, 0xf2d2b4], [0x6a7a6a, 'puffer', 'ponytail', 0x6a3a1a, 0x8d5524],
  [0x8a7a6a, 'tee', 'swoop', 0x1a1010, 0xc68642], [0x5a5a6a, 'uniform', 'pixie', 0xb06a3a, 0xf2d2b4], [0x6a5a5a, 'jacket', 'curly', 0x1a1010, 0x6b4226],
].map(([c, sh, hs, hc, sk], i) => makeBlockAvatar({ seed: 20 + i, scale: i % 3 === 2 ? 0.46 : 0.58, skin: sk, shirt: sh, color: c, sleeve: c, pants: [0x3a3a3a, 0x4a4a5a, 0x2a3a4a][i % 3], shoes: 0x2a2a2a, hair: { style: hs, color: hc }, hat: i === 1 ? 'cap' : i === 3 ? 'beanie' : null, hatColor: 0x4a5a6a }));
const ALL = [pip, mom, sterling, ...rich, ...tin];
ALL.forEach(a => { scene.add(a); a.userData.cs = contactShadow(1.7 / a.scale.x); a.add(a.userData.cs); });
const SPEAK = { P: pip, M: mom, S: sterling };
let T = 0; const speaking = av => Object.values(VO).some(v => SPEAK[v.spk] === av && T >= v.start && T < v.start + v.dur - 0.05);

// ---------- helpers ----------
let curScene = TL.scenes[0];
function put(av, x, z, ry, y = 0) { av.visible = true; av.position.set(x, y, z); av.rotation.set(0, ry, 0); return av; }
function act(av, face, p = {}) { poseBlock(av, { bodyZ: Math.sin(T * 0.8 + av.userData.P.o.seed) * 0.02, headY: Math.sin(T * 0.5 + av.userData.P.o.seed) * 0.06, ...p }); talkBlock(av, T, speaking(av), face); }
const headP = av => av.position.clone().add(v3(0, 4.6 * av.scale.y, 0));
const topP = av => av.position.clone().add(v3(0, 5.9 * av.scale.y, 0));
// shot sequence: [[until, u => {cam, look, fov}], ...]; until 99 = scene end
function seq(t, list) { let s0 = curScene.start; for (let i = 0; i < list.length; i++) { const [until, f] = list[i]; const end = Math.min(until, curScene.end); if (t < end || i === list.length - 1) return f(clamp((t - s0) / Math.max(0.01, end - s0))); s0 = end; } }
const lin = (cA, cB, lA, lB, fov = 50) => u => ({ cam: lerpV(cA, cB || cA, ease(u)), look: lerpV(lA, lB || lA, ease(u)), fov });
const cu = (av, o = {}) => u => { const d = (o.d ?? 6.2) * 1.35 * av.scale.x, ang = (o.ang ?? 0.25) + av.rotation.y, h = headP(av); const dir = v3(Math.sin(ang), 0, Math.cos(ang)); const k = o.zoom ?? 0.11; const look = h.clone().add(v3(0, (o.ly ?? -0.35) * av.scale.x, 0)); const up = (o.up ?? 0.2) * av.scale.x; return { cam: h.clone().addScaledVector(dir, d * (1.04 - k * ease(u))).add(v3(0, up, 0)), look, fov: o.fov ?? 40 }; };
const steady = (cam, look, fov = 45) => () => SHOT.steady(cam, look, { fov });
function flyCoin(i, from, t0, t, dir = 1) { const c = coins[i]; const u = (t - t0) / 0.9; if (u < 0 || u > 1) return; c.visible = true; c.position.copy(from).add(v3(0.3 * u * dir, 1.6 * u - 0.6 * u * u, 0.2 * u)); c.rotation.set(0, u * 14, 0); c.scale.setScalar(0.28 * (1 - 0.3 * u)); }

// ---------- moods ----------
function setMood(name, fx, fz) {
  scene.fog = null; sky.visible = clouds.visible = true; kitLamp.intensity = 0; lamps.forEach(l => l.traverse(o => { if (o.isPointLight) o.intensity = 0; }));
  if (name === 'gold') { sky.userData.setColors(0x5ab0ff, 0xfff0c8); hemi.color.setHex(0xfff0d8); hemi.groundColor.setHex(0x6a6a3a); hemi.intensity = 1.05; sun.color.setHex(0xfff0c8); sun.intensity = 2.1; sun.position.set(fx + 14, 30, fz + 18); scene.fog = new THREE.FogExp2(0xdce8ff, 0.0025); }
  else if (name === 'tin') { sky.userData.setColors(0x8a9ab0, 0xd0d8e0); hemi.color.setHex(0xd0dcea); hemi.groundColor.setHex(0x3a4250); hemi.intensity = 1.15; sun.color.setHex(0xe8eef8); sun.intensity = 1.6; sun.position.set(fx + 10, 26, fz + 14); scene.fog = new THREE.FogExp2(0xa8b4c4, 0.012); }
  else if (name === 'day') { sky.userData.setColors(0x6ab8f0, 0xe8f4ff); hemi.color.setHex(0xe0f0ff); hemi.groundColor.setHex(0x4a5a3a); hemi.intensity = 1.25; sun.color.setHex(0xfff0d8); sun.intensity = 2.6; sun.position.set(fx + 12, 26, fz + 16); scene.fog = new THREE.FogExp2(0xd8e8f4, 0.006); }
  else if (name === 'kitchen') { sky.visible = clouds.visible = false; hemi.color.setHex(0xdce6f0); hemi.groundColor.setHex(0x4a4a50); hemi.intensity = 1.25; sun.color.setHex(0xe0e8ff); sun.intensity = 1.4; sun.position.set(fx - 14, 14, fz + 4); kitLamp.intensity = 4; }
  else if (name === 'night') { sky.visible = clouds.visible = false; hemi.color.setHex(0x8a9ad8); hemi.groundColor.setHex(0x1a1a2a); hemi.intensity = 0.9; sun.color.setHex(0x8aa0e0); sun.intensity = 0.6; sun.position.set(fx - 14, 14, fz + 4); kitLamp.intensity = 3; }
  else if (name === 'warm') { sky.visible = clouds.visible = false; hemi.color.setHex(0xffe0c0); hemi.groundColor.setHex(0x5a4030); hemi.intensity = 1.35; sun.color.setHex(0xffc080); sun.intensity = 2.0; sun.position.set(fx - 14, 10, fz + 4); kitLamp.intensity = 7; }
  else if (name === 'sunset') { sky.userData.setColors(0xe86a4e, 0xffc890); hemi.color.setHex(0xffd8b0); hemi.groundColor.setHex(0x5a4030); hemi.intensity = 1.15; sun.color.setHex(0xffb070); sun.intensity = 2.0; sun.position.set(fx - 20, 12, fz + 20); scene.fog = new THREE.FogExp2(0xffc890, 0.006); lamps.forEach(l => l.traverse(o => { if (o.isPointLight) o.intensity = 3; })); }
  sun.target.position.set(fx, 0, fz);
}
const $ = id => document.getElementById(id);
function setText(id, html, op = 1) { const e = $(id); if (e.innerHTML !== html) e.innerHTML = html; e.style.opacity = op; }
// meters: collect per frame, hide the rest
const meterIds = new Set(); let meterUsed = new Set();
let pending = [];
function M(...a) { pending.push(a); }
function drawMeter(id, av, icon, text, color, show = 1, dy = 0) { const p = toScreen(topP(av).add(v3(0, dy, 0)), camera); if (p.behind || p.x < 60 || p.x > 1020 || p.y < 140 || p.y > 1500) return; meter(id, icon, text, { x: p.x - 60, y: p.y }, show, color); meterIds.add(id); meterUsed.add(id); }
const GREEN = '#2bd46b', RED = '#ff4a5a', GOLD = '#e8a820', GREY = '#8a96a8';
const HL = w => /dollar|\$|free|up\.?$|hundred|sixty|three|paying/i.test(w) ? '#7dffa8' : /smil|smile/i.test(w) ? '#ffd24a' : null;

window.renderAt = function (t) {
  T = t; meterUsed = new Set(); pending = []; ALL.forEach(a => { a.visible = false; });
  coins.forEach(c => c.visible = false); jar.visible = false; cake.visible = false; jarGlow.intensity = 0; cakeLight.intensity = 0;
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1]; curScene = sc; const lt = t - sc.start;
  let C = { cam: v3(0, 4, 12), look: v3(0, 2, 0), fov: 50 }, mood = 'day', fx = 0, fz = 0, big = '', bop = 0, tint = 0, sepia = false, bloomS = 0.3, lines = 0, linesAt = [540, 900], linesCol;
  let st = null; // stamp [title, sub, t0]
  switch (sc.id) {
    case 1: { mood = 'day'; fx = 0; fz = 6; const tPay = vs('hook') + 1.9; put(pip, -1.2, 7, 0.35); act(pip, t < tPay ? 'beam' : t < tPay + 0.9 ? 'surprise' : 'flat');
      M('pip', pip, '$', t < tPay ? '5' : '4', t < tPay ? GREEN : RED); flyCoin(0, topP(pip), tPay, t);
      tin.slice(0, 2).forEach((p, i) => { put(p, 2.5 + i * 1.6, -2 - i * 2, -0.4); act(p, 'flat', walkBlock(t * 4 + i, 0.3)); p.position.z += t * 0.6; });
      C = seq(t, [[99, cu(pip, { d: 6.4, ang: 0.2, zoom: 0.22 })]]); break; }
    case 2: { if (t < vs('tin') - 0.05) { mood = 'gold'; fx = 0; fz = HZ + 18;
        rich.forEach((r, i) => { put(r, -3.6 + i * 3.6, HZ + 25 - Math.abs(i - 1) * 1.2, (1 - i) * 0.35, HY); act(r, 'grin', { armLz: 0.5 + Math.sin(t * 3 + i) * 0.2, armRz: -0.5 - Math.sin(t * 3 + i) * 0.2, bodyX: -0.08 }); });
        if (t < vs('rich') + 1.7) C = seq(t, [[99, u => SHOT.aerial(v3(0, HY, HZ + 10), u, { radius: 40, height: 20, angle: 0.5, sweep: -0.45, descend: 6, fov: 50 })]]);
        else { C = seq(t, [[99, lin(v3(0.6, HY + 1.6, HZ + 38), v3(0.4, HY + 1.8, HZ + 36.5), v3(0, HY + 2.6, HZ + 24), null, 50)]]); rich.forEach((r, i) => M('r' + i, r, '$', ['99,999', '87,500', '120,000'][i], GOLD)); } }
      else { mood = 'tin'; fx = 0; fz = 2;
        tin.forEach((p, i) => { const s = i % 2 ? 1 : -1; put(p, s * (2.2 + (i % 3) * 0.6), 10 - i * 3.2 + ((t * 0.9) % 3), s > 0 ? Math.PI : 0); act(p, 'flat', walkBlock(t * 4 + i, 0.35)); });
        C = seq(t, [[99, u => SHOT.wide(v3(0, 0, 0), u, { dist: 20, height: 10, angle: 0.25, drift: 0.12, lookUp: 1.5, fov: 48 })]]);
        tin.forEach((p, i) => M('t' + i, p, '$', ['1', '0', '2', '0', '1', '0'][i], GREY)); }
      break; }
    case 3: { if (t < vs('never') - 0.05) { mood = 'tin'; fx = -6; fz = 4; put(pip, -5.0, 3.2, 0.4); act(pip, 'flat', { armRx: -0.9, armLx: -0.9, armLz: -0.25, armRz: 0.25, headX: 0.35 }); M('pip', pip, '$', '3', GREEN);
        [5, 6, 7].forEach((ci, i) => { const c = coins[ci]; c.visible = true; c.scale.setScalar(0.16); c.position.copy(pip.position).add(v3(Math.sin(0.4) * 0.62 + (i - 1) * 0.12, 1.32 + i * 0.03, Math.cos(0.4) * 0.62)); c.rotation.set(Math.PI / 2 - 0.3, 0, 0); });
        C = seq(t, [[99, cu(pip, { ang: -0.15, d: 6.6, zoom: 0.15, ly: -0.6 })]]); }
      else { mood = 'kitchen'; fx = KX; fz = 0; put(mom, KX - 1.6, -1.1, 0.25); act(mom, 'flat', { armLx: -0.9, armRx: -0.9, armLz: 0.15, armRz: -0.15 }); put(pip, KX - 0.1, 0.9, faceTo(KX - 0.1, 0.9, KX - 1.6, -1.1) + 0.5); act(pip, 'sad', { headX: -0.15 });
        M('mom', mom, '$', '0', GREY); M('pip', pip, '$', '3', GREEN);
        C = seq(t, [[vs('never') + 2.2, steady(v3(KX - 0.6, 2.7, 7.0), v3(KX - 0.9, 1.8, -0.3), 46)], [99, cu(pip, { ang: 0.7, d: 6.2, zoom: 0.2 })]]); }
      break; }
    case 4: { mood = 'tin'; fx = -3; fz = 5; put(pip, -5.4, 5.2, 1.0); const tStop = vs('tinboy') - 0.2;
      const sx = lerp(4, -2.6, ease(clamp((t - sc.start) / Math.max(0.1, tStop - sc.start)))); put(sterling, sx, 5.6, t < tStop ? -Math.PI / 2 : faceTo(-2.6, 5.6, -5.4, 5.2) + 0.7);
      act(sterling, 'grin', t < tStop ? walkBlock(t * 5, 0.5) : speaking(sterling) ? { armRx: -1.0, armRz: -0.4, armLz: 0.3 } : { armLz: 0.3, armRz: -0.3 }); act(pip, t > vs('care') ? 'flat' : t > vs('tinboy') + 1.6 ? 'angry' : 'surprise');
      M('st', sterling, '$', '50,000', GOLD); if (t > vs('tinboy') + 1.6) M('pip', pip, '$', '3', GREEN);
      if (t > vs('tinboy') + 1.6 && t < vs('care')) { lines = 0.9; linesAt = [540, 820]; }
      C = seq(t, [[tStop, u => SHOT.tracking(sterling.position.clone(), v3(-1, 0, 0), u, { dist: -5.8, height: 1.3, lookY: 1.6, lead: 0.4, fov: 46 })], [vs('tinboy') + 1.6, cu(sterling, { ang: 0.1, d: 6.0 })], [vs('care') - 0.05, cu(pip, { ang: -0.35, d: 5.4, zoom: 0 })], [99, cu(pip, { ang: -0.4, d: 6.0, zoom: 0.18 })]]); break; }
    case 5: { mood = 'kitchen'; fx = KX; fz = 0; sun.intensity = 1.0; const k = clamp((t - vs('birthday') - 0.4) / 2.6); put(pip, KX - 2.6 + 2.2 * ease(k), -3.2 + 3.0 * ease(k), k < 1 ? faceTo(-2.6, -3.2, -0.4, -0.2) : 0.3); act(pip, t > vs('empty') ? 'sad' : 'smile', k > 0 && k < 1 ? walkBlock(t * 5, 0.5) : { headY: Math.sin(t * 1.6) * 0.5 });
      C = seq(t, [[99, steady(v3(KX + 3.8, 3.2, 5.2), v3(KX - 0.8, 1.4, -1.2), 50)]]); break; }
    case 6: { mood = 'kitchen'; fx = KX; fz = 0; const pull = clamp((t - vs('sink') - 0.5) / 1.0);
      put(pip, KX + 0.55, -2.0, faceTo(KX + 0.55, -2.0, KX + 1.6, -2.6) + 0.5); act(pip, t > vs('inside') + 1.6 ? 'surprise' : 'stern', { bodyX: 0.45, armLx: -1.3, armRx: -1.3, legL: -0.9, legR: -0.9 }); pip.position.y = -0.25;
      jar.visible = true; jar.position.set(KX + 1.6, 0, -3.3 + 0.75 * ease(pull)); jar.rotation.set(0, 0.15, 0); if (t > vs('name') - 0.05) pip.visible = false;
      if (t > vs('inside')) { jarGlow.intensity = 1.2 * clamp((t - vs('inside')) / 1.5); jarGlow.position.copy(jar.position).add(v3(0, 0.6, 0.8)); bloomS = 0.35; }
      if (t > vs('inside') + 2.0) st = ['$365', 'SAVED', vs('inside') + 2.0];
      C = seq(t, [[vs('name') - 0.05, steady(v3(KX + 3.6, 2.4, 2.2), v3(KX + 1.0, 0.7, -2.4), 48)], [vs('inside') - 0.05, steady(v3(KX + 1.8, 0.6, -1.15), v3(KX + 1.6, 0.42, -2.55), 34)], [99, lin(v3(KX + 2.0, 1.15, -0.4), v3(KX + 1.85, 0.8, -1.15), v3(KX + 1.6, 0.4, -2.55), null, 38)]]); break; }
    case 7: { if (t < vs('saved') - 0.05) { mood = 'night'; fx = KX; fz = 0; sepia = true;
        const u = (lt % 1.6) / 1.6; put(mom, KX + 0.7, -2.5, faceTo(KX + 0.7, -2.5, KX + 1.9, -3.45) - 1.0); act(mom, 'flat', { armRx: -1.4, armRz: 0.25 });
        jar.visible = true; jar.position.set(KX + 1.9, 1.32, -3.45); jar.rotation.set(0, 0.6, 0);
        const c = coins[1]; c.visible = u > 0.2 && u < 0.72; c.scale.setScalar(0.2); c.position.set(KX + 1.9, 2.5 - ease(clamp((u - 0.25) / 0.45)) * 1.1, -3.45); c.rotation.set(0, t * 6, 0);
        C = seq(t, [[sc.start + 1.3, steady(v3(KX + 3.2, 2.6, 0.2), v3(KX + 1.0, 2.0, -2.9), 46)], [99, steady(v3(KX + 3.3, 2.1, -2.2), v3(KX + 1.85, 1.8, -3.45), 40)]]); }
      else { mood = 'kitchen'; fx = KX; fz = 0; put(pip, KX + 1.2, -1.2, 0.5); act(pip, 'sad', { armLx: -1.2, armRx: -1.2, armLz: -0.25, armRz: 0.25, headX: 0.35 });
        jar.visible = true; jar.position.set(KX + 1.2 + 0.55, 0.85, -1.2 + 0.75); jar.rotation.set(0, 0.5, 0); jarGlow.intensity = 3; jarGlow.position.copy(jar.position).add(v3(0, 0.5, 0.8));
        C = seq(t, [[99, cu(pip, { ang: 0.35, d: 7.2, zoom: 0.18, ly: -0.9 })]]); }
      break; }
    case 8: { mood = 'warm'; fx = KX; fz = 0; bloomS = 0.45; const k = clamp((t - sc.start) / 2.4);
      const mx = lerp(KX - 2.6, KX - 0.6, ease(k)), mz = lerp(-3.4, -0.6, ease(k)); put(mom, mx, mz, k < 1 ? faceTo(KX - 2.6, -3.4, KX - 0.6, -0.6) : 0.55); act(mom, k < 0.8 ? 'smile' : 'beam', { armLx: -1.25, armRx: -1.25, armLz: -0.1, armRz: 0.1, ...(k < 1 ? { legL: Math.sin(t * 9) * 0.4, legR: -Math.sin(t * 9) * 0.4 } : {}) });
      cake.visible = true; cake.position.copy(mom.position).add(v3(Math.sin(mom.rotation.y) * 0.85, 1.55, Math.cos(mom.rotation.y) * 0.85)); cakeLight.intensity = 4; cakeLight.position.copy(cake.position).add(v3(0, 1.0, 0.4)); flameMats.forEach(m => m.emissiveIntensity = 5 + Math.sin(t * 30) * 1.5);
      put(pip, KX + 1.7, -0.3, faceTo(KX + 1.7, -0.3, mx, mz) + 0.7); act(pip, 'surprise');
      const drops = [vs('again') + 0.6, vs('again') + 1.3, vs('again') + 2.0]; const n = drops.filter(d => t > d).length; drops.forEach((d, i) => flyCoin(2 + i, topP(mom), d, t, -1));
      if (k >= 1) M('mom', mom, '$', String(365 - n), n ? RED : GOLD);
      C = seq(t, [[vs('again') - 0.05, steady(v3(KX + 2.2, 2.6, 6.8), v3(KX + 0.2, 1.9, -1.0), 46)], [99, cu(mom, { ang: 0.3, d: 6.0, zoom: 0.08 })]]); break; }
    case 9: { mood = 'warm'; fx = KX; fz = 0; bloomS = 0.45; put(mom, KX - 0.6, -0.6, 0.55); act(mom, 'beam', { armLx: -1.25, armRx: -1.25 }); cake.visible = true; cake.position.copy(mom.position).add(v3(Math.sin(0.55) * 0.85, 1.55, Math.cos(0.55) * 0.85)); cakeLight.intensity = 4; cakeLight.position.copy(cake.position).add(v3(0, 1, 0.4));
      put(pip, KX + 1.3, 0.5, -0.45); const tBack = vs('back') + 0.3; act(pip, t < tBack ? 'smile' : 'beam', speaking(pip) ? { armRx: -0.7, armRz: -0.2 } : {});
      const ups = t > vs('up') + 0.4 ? Math.min(4, Math.floor((t - vs('up') - 0.4) / 0.35) + 1) : 0; M('pip', pip, '$', String(3 + ups), ups ? GREEN : GREEN, 1); M('mom', mom, '$', '362', GOLD);
      if (t > vs('up') + 0.3) { lines = 1; linesAt = [540, 700]; linesCol = 'rgba(255,230,140,0.8)'; }
      C = seq(t, [[vs('back') - 0.05, cu(pip, { ang: 0.25, d: 6.4, zoom: 0 })], [99, cu(pip, { ang: 0.3, d: 6.8, zoom: 0.25 })]]); break; }
    case 10: { if (t < vs('free') - 0.05) { mood = 'day'; fx = 0; fz = -22; C = seq(t, [[99, lin(v3(1.4, 1.6, -14.5), v3(1.0, 2.2, -16.5), v3(0, 3.6, -24), v3(0, 3.8, -24), 44)]]);
        tin.slice(3, 5).forEach((p, i) => { put(p, -4 + i * 8, -19, i ? -0.6 : 0.6); act(p, 'flat'); }); }
      else { mood = 'warm'; fx = KX; fz = 0; bloomS = 0.45; put(mom, KX - 0.2, -0.3, 0.9); put(pip, KX + 0.9, 0.2, -0.6); act(mom, 'beam', { armLx: -1.0, armRx: -1.0, armLz: -0.6, armRz: 0.6 }); act(pip, 'beam', { armLx: -1.2, armRx: -1.2, armLz: -0.5, armRz: 0.5 });
        cake.visible = true; cake.position.set(KX - 1.2, 1.42, 0.2); cakeLight.intensity = 3; cakeLight.position.set(KX - 1.2, 2.4, 0.6);
        M('pip', pip, '$', '7', GREEN); M('mom', mom, '$', '363', GREEN); st = ['A SMILE GIVEN', 'IS FREE', vs('free') + 0.9];
        C = seq(t, [[99, steady(v3(KX + 0.6, 2.4, 5.2), v3(KX + 0.3, 2.0, -0.2), 44)]]); }
      break; }
    case 11: { if (t < vs('paying') - 0.05) { mood = 'sunset'; fx = 0; fz = 2;
        const pairs = [[-1.8, 8], [2.0, 3], [-1.6, -2]]; tin.forEach((p, i) => { const [x, z] = pairs[i >> 1]; const s = i % 2 ? 1 : -1; put(p, x + s * 0.85, z, (s > 0 ? -Math.PI / 2 : Math.PI / 2) + (s > 0 ? 0.9 : -0.9)); act(p, 'beam', { armLz: 0.3, armRz: -0.3 }); });
        put(pip, -6.2, 5.6, 1.2); put(mom, -6.2, 3.6, 1.6); act(pip, 'beam'); act(mom, 'beam');
        C = seq(t, [[99, lin(v3(2.0, 3.6, 14.5), v3(1.4, 3.0, 12.5), v3(-0.4, 1.9, 4), v3(-0.4, 2.0, 4), 48)]]);
        if (lt > 1.2) tin.forEach((p, i) => M('t' + i, p, '$', '+1', GREEN)); }
      else { mood = 'sunset'; fx = 0; fz = HZ + 22; rich.forEach((r, i) => { put(r, -3.6 + i * 3.6, HZ + 25 - Math.abs(i - 1) * 1.2, (1 - i) * 0.35, HY); act(r, 'grin', { armLz: 0.4, armRz: -0.4 }); });
        put(sterling, 5.6, HZ + 26.5, -0.5, HY); act(sterling, 'grin');
        const n = Math.floor(Math.max(0, t - vs('paying') - 0.3) / 0.25); rich.forEach((r, i) => M('r' + i, r, '$', ['99,999', '87,500', '120,000'][i].replace(/\d{3}$/, m => String(+m - n).padStart(3, '0')), RED)); M('st', sterling, '$', '49,' + String(999 - n), RED);
        C = seq(t, [[99, lin(v3(1.4, HY + 1.4, HZ + 34), v3(1.2, HY + 1.5, HZ + 32.5), v3(1.0, HY + 2.6, HZ + 24.5), null, 50)]]); }
      break; }
    case 12: { mood = 'sunset'; fx = -2; fz = 6; put(pip, -1.6, 6.6, 0.25); put(mom, -2.8, 6.2, 0.45); act(pip, 'beam', { armLz: 0.25, armRz: -0.25 }); act(mom, 'beam', { armLz: 0.25, armRz: -0.25 });
      tin.forEach((p, i) => { put(p, -3 + (i % 3) * 3.2, -4 - (i >> 1) * 4, 0.3); act(p, 'beam'); });
      C = seq(t, [[99, steady(v3(-1.4, 1.9, 13.5), v3(-2.0, 3.2, 4.0), 46)]]); if (lt > 0.3) { big = 'Who would you<br>give your <span style="color:#ffd24a">smile</span> to?'; bop = clamp((lt - 0.3) / 0.35); } break; }
  }
  if (mood === 'sunset') bloomS = Math.min(bloomS, 0.18);
  setMood(mood, fx, fz);
  clouds.position.x = (t * 0.4) % 30;
  frontFill.intensity = ['kitchen', 'night', 'warm'].includes(mood) ? 0.8 : 1.0; frontFill.position.copy(C.cam).add(v3(0, 3, 0)); frontFill.target.position.copy(C.look);
  if (camera.fov !== C.fov) { camera.fov = C.fov; camera.updateProjectionMatrix(); }
  camera.position.copy(C.cam); camera.lookAt(C.look); camera.updateMatrixWorld(); bloom.strength = bloomS;
  pending.forEach(a => drawMeter(...a));
  composer.render();
  for (const id of meterIds) if (!meterUsed.has(id)) meter(id, '', '', { x: -999, y: -999 }, 0);
  const tn = $('tint'); if (sepia) { tn.style.background = '#8a5a24'; tn.style.mixBlendMode = 'color'; tn.style.opacity = 0.7; } else { tn.style.background = '#000'; tn.style.mixBlendMode = 'normal'; tn.style.opacity = tint; }
  speedLines(linesAt[0], linesAt[1], lines, t, linesCol);
  stamp(st && st[0], st && st[1], st ? st[2] : 0, t, 2.2);
  const cap = sc.id === 12 && lt > 0.3 ? null : TL.captions.find(c => t >= c.start && t < c.end + 0.05);
  popWord(cap ? cap.text : '', cap ? cap.start : 0, t, cap ? (HL(cap.text) || (cap.spk === 'N' ? null : '#ffffff')) : null);
  setText('big', big, bop); return true;
};
window.DURATION = TL.duration; window.READY = true;

// "In This Town, Everyone Can See the Countdown to Their Best Day…" — Larkston.
// City plaza (big procedural city, x 0) · suburb street + Nico's house (big town, x 600) · living room (x 1200) · adoption office (x 1400, VHS flashback).
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { makeBlockAvatar, setBlockFace } from '../../shared/avatars_block.js';
import { rng, v3, lerpV, faceTo, mat, setupRenderer, setupComposer, makeSky, cloudField, contactShadow, treeRound, building } from '../../shared/world_kit.js';
import { room, rug, shelf, streetLamp, sign, desk as _d } from '../../shared/interior_kit.js';
import { makeWorld } from '../../shared/city_kit.js';
import { addStylePass, flapAt, kineticTitle, hideOverlays } from '../../shared/style_kit.js';
import { SHOT } from '../../shared/camera_kit.js';
import { initHUD, popWord, toScreen } from '../../shared/hud_kit.js';
import { E, clamp, lerp, idle, walk, run, travel, gestureW, take, turnTo, mixPose, addPose, applyBlock, faceFrame, camBreath, bounce, arc, hash } from '../../shared/motion_kit.js';
import { birds, windSway, smoke, bunting, dog, leaves, motes, updateAll } from '../../shared/life_kit.js';

const TL = await (await fetch('./timeline.json')).json();
const W = 1080, H = 1920, VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur;
const renderer = setupRenderer(W, H); const scene = new THREE.Scene();
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.3;
const camera = new THREE.PerspectiveCamera(50, W / H, 0.1, 4200); scene.add(camera);
const { composer, bloom } = setupComposer(renderer, scene, camera, W, H); const style = addStylePass(composer, W, H);
const hemi = new THREE.HemisphereLight(0xd8ecff, 0x50604a, 1.2); scene.add(hemi);
const sun = new THREE.DirectionalLight(0xfff0d8, 2.4); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left: -40, right: 40, top: 40, bottom: -40, near: 1, far: 260 }); sun.shadow.bias = -0.0005; sun.shadow.normalBias = 0.02; scene.add(sun, sun.target);
const frontFill = new THREE.DirectionalLight(0xfff2e4, 0.9); scene.add(frontFill, frontFill.target);
initHUD();
const loader = new GLTFLoader();
const glb = async n => { const g = (await loader.loadAsync(`./models/${n}.glb`)).scene; g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } }); return g; };
const [tvM, sofaM, vhsM, finishM, deskM] = await Promise.all(['tv', 'sofa', 'vhs', 'finish', 'desk'].map(glb));
const sky = makeSky(0x5ab0f0, 0xe8f4ff, 3600); scene.add(sky); const clouds = cloudField(18, 1200, 120, 5); scene.add(clouds);
scene.fog = new THREE.Fog(0xd8e8f4, 160, 1100);

// ================= CITY (x 0): big procedural city + hero plaza =================
const city = makeWorld({ center: v3(0, 0, 0), radius: 210, style: 'city', seed: 21, clear: [{ x: 0, z: 0, r: 30 }] }); scene.add(city.group);
const plazaM = mat(0xa8a094, { roughness: 0.95 }); const plaza = new THREE.Mesh(new THREE.CircleGeometry(30, 64), plazaM); plaza.rotation.x = -Math.PI / 2; plaza.position.y = 0.02; plaza.receiveShadow = true; scene.add(plaza);
for (let i = 0; i < 6; i++) { const ring = new THREE.Mesh(new THREE.RingGeometry(4 + i * 4, 4.25 + i * 4, 64), mat(0xb8b0a0)); ring.rotation.x = -Math.PI / 2; ring.position.y = 0.03; scene.add(ring); }
const fountain = new THREE.Group(); { const b = new THREE.Mesh(new THREE.CylinderGeometry(3.2, 3.4, 0.8, 40), mat(0xe8e0d0)); b.position.y = 0.4; fountain.add(b); const w = new THREE.Mesh(new THREE.CylinderGeometry(2.9, 2.9, 0.1, 40), mat(0x4ab0d8, { roughness: 0.1, metalness: 0.2 })); w.position.y = 0.78; fountain.add(w); const p = new THREE.Mesh(new THREE.CylinderGeometry(0.4, 0.6, 2.6, 16), mat(0xe8e0d0)); p.position.y = 1.6; fountain.add(p); const top = new THREE.Mesh(new THREE.SphereGeometry(0.7, 20, 14), mat(0xe8c860, { metalness: 0.8, roughness: 0.3 })); top.position.y = 3.2; fountain.add(top); }
fountain.position.set(0, 0, -8); scene.add(fountain);
const spray = smoke(v3(0, 3.4, -8), { color: 0xe8f6ff, height: 1.4, count: 10, size: 0.25, drift: 0.2, rate: 0.6, opacity: 0.5 }); scene.add(spray);
[[-20, -14, 0.5, 0xe8d0b0], [20, -14, -0.5, 0xc8d8e8], [-24, 6, 1.2, 0xf0c8a0], [24, 6, -1.2, 0xd8e0c8]].forEach(([x, z, r, c], i) => { const b = building({ w: 6, h: 7, d: 5, wallColor: c, roofColor: 0x4a4e56, roofKind: 'flat', windowRows: 3, windowCols: 3, lit: 0.3, seed: 70 + i }); b.scale.setScalar(1.6); b.position.set(x, 0, z); b.rotation.y = r; scene.add(b); });
const cityLife = [spray, bunting(v3(-14, 6, -2), v3(14, 6, -2), { count: 26, sag: 0.9 }), bunting(v3(-14, 6.4, -14), v3(14, 6.4, -14), { count: 26, sag: 0.8, colors: [0xffffff, 0xf6c445, 0xe84a5f] }), birds(10, v3(0, 40, -30), 30, 6)];
cityLife.forEach(o => scene.add(o)); [[-10, 4], [10, 4], [-12, -20], [12, -20]].forEach(([x, z], i) => { const t = treeRound(i + 3, 1.2); t.position.set(x, 0, z); scene.add(t); cityLife.push(windSway(t, i)); });
const confetti = leaves(70, { x0: -8, x1: 8, y0: 0, y1: 10, z0: -6, z1: 6 }, [0xff4a6a, 0xffd24a, 0x4ad0ff, 0x7aff8a, 0xc06aff], 9); scene.add(confetti);

// ================= SUBURB (x 600): big town + Nico's house + race street =================
const SX = 1000;
const town = makeWorld({ center: v3(SX, 0, 0), radius: 180, style: 'town', seed: 33, clear: [{ x: SX, z: -4, r: 22 }] }); scene.add(town.group);
const house = building({ w: 6, h: 4.6, d: 5, wallColor: 0xa8d0e8, roofColor: 0x8a4a3a, roofKind: 'gable', windowRows: 2, windowCols: 2, lit: 0.6, chimney: true, trimColor: 0xffffff, seed: 90 }); house.scale.setScalar(1.6); house.position.set(SX - 2, 0, -14); scene.add(house);
const house2 = building({ w: 5, h: 4.6, d: 5, wallColor: 0xf4dc90, roofColor: 0x3a5a7a, roofKind: 'hip', windowRows: 2, windowCols: 2, lit: 0.5, seed: 91 }); house2.scale.setScalar(1.6); house2.position.set(SX + 12, 0, -14); scene.add(house2);
const house3 = building({ w: 5, h: 4.6, d: 5, wallColor: 0xf2b8a0, roofColor: 0x6a4a6a, roofKind: 'gable', windowRows: 2, windowCols: 2, lit: 0.5, seed: 92 }); house3.scale.setScalar(1.6); house3.position.set(SX - 15, 0, -14); scene.add(house3);
const fin = finishM; fin.position.set(SX + 14, 0, 0); fin.rotation.y = Math.PI / 2; fin.scale.setScalar(1.0); scene.add(fin);
const ribbons = [-1, 1].map(s => { const r = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.12, 3.2), mat(0xff3a4a)); r.position.set(SX + 14, 1.5, s * 1.6); scene.add(r); return r; });
const suburbLife = [smoke(v3(SX - 6.6, 9.4, -15.5), { height: 5 }), birds(8, v3(SX, 30, -30), 26, 7)]; suburbLife.forEach(o => scene.add(o));
[[SX - 8, -6], [SX + 6, -6], [SX - 20, -6], [SX + 20, -6]].forEach(([x, z], i) => { const t = treeRound(i + 30, 1.0); t.position.set(x, 0, z); scene.add(t); suburbLife.push(windSway(t, i + 9)); });
const pup = dog(0xd8a060, 3); pup.scale.setScalar(1.2); scene.add(pup);

// ================= LIVING ROOM (x 1200) =================
const LX = 2400;
const lroom = room({ w: 10, d: 8, h: 4.6, wall: 0xf2e2c8, stripe: 0x8a6a4a, floor: 'wood', floorColor: 0xa87a4e, windowWall: 'left', windows: 2 }); lroom.position.set(LX, 0, 0); scene.add(lroom); const lWin = lroom.userData.winGlow;
const sofa = sofaM; sofa.scale.setScalar(1.25); sofa.position.set(LX - 0.6, 0, -2.4); scene.add(sofa);
const tv = tvM; tv.scale.setScalar(1.3); tv.position.set(LX + 3.2, 0, 0.4); tv.rotation.y = -Math.PI / 2 - 0.35; scene.add(tv);
let tvScreen; tv.traverse(o => { if (o.isMesh && o.material.name === 'tv_screen') { o.material = o.material.clone(); tvScreen = o.material; tvScreen.emissive.setHex(0x8ad0ff); } });
const tvGlow = new THREE.PointLight(0x8ad0ff, 0, 7, 1.5); tvGlow.position.set(LX + 2.4, 2.0, 0.3); scene.add(tvGlow);
const lrug = rug(0x3a6a8a); lrug.scale.setScalar(2.0); lrug.position.set(LX + 0.4, 0.01, -0.2); scene.add(lrug);
const lshelf = shelf(); lshelf.scale.setScalar(1.5); lshelf.position.set(LX + 3.6, 0, -3.7); scene.add(lshelf);
const lamp = new THREE.PointLight(0xffc080, 0, 9, 1.5); lamp.position.set(LX - 3, 3.0, -2.6); scene.add(lamp);
const tape = vhsM; tape.scale.setScalar(0.32); scene.add(tape);
const lMotes = motes(60, { x0: LX - 4, x1: LX + 3, y0: 0.5, y1: 4, z0: -3.5, z1: 3 }, 0xfff0c8, 0.03, 12); scene.add(lMotes);
const photo = sign(['♥'], 0.9, 0.7, '#f8f0e0', '#e85a5a', 'bold 300px Inter, Arial', '#8a6a4a'); photo.position.set(LX - 0.6, 3.2, -3.97); scene.add(photo);

// ================= ADOPTION OFFICE (x 1400, seen only through VHS) =================
const OX = 2600;
const oroom = room({ w: 9, d: 8, h: 4.4, wall: 0xe8ecf0, stripe: 0x5a7a9a, floor: 'tile', windowWall: 'left', windows: 2 }); oroom.position.set(OX, 0, 0); scene.add(oroom);
const odesk = deskM; odesk.scale.setScalar(1.3); odesk.position.set(OX + 1.2, 0, -2.0); scene.add(odesk);
const oDoor = new THREE.Mesh(new THREE.BoxGeometry(1.5, 3.2, 0.08), mat(0x6a5a4a)); oDoor.position.set(OX - 3.0, 1.6, -3.95); scene.add(oDoor);
const balloons = [0xff7ab6, 0x7ad0ff, 0xffe14a].map((c, i) => { const b = new THREE.Mesh(new THREE.SphereGeometry(0.35, 16, 12), mat(c, { roughness: 0.3 })); b.scale.y = 1.2; scene.add(b); return b; });

// ================= CHARACTERS =================
const mk = o => { const a = makeBlockAvatar(o); a.userData.cs = contactShadow(1.7 / a.scale.x); a.add(a.userData.cs); scene.add(a); return a; };
const nico = mk({ seed: 1, scale: 0.46, skin: 0x8d5524, shirt: 'puffer', color: 0xf0c040, pants: 0x3a3a5a, shoes: 0xf0f0f0, hair: { style: 'curly', color: 0x1a1010 }, backpack: 0x3a6ad0 });
const sam = mk({ seed: 2, scale: 0.6, skin: 0xf2d2b4, shirt: 'jacket', color: 0x3a6a8a, sleeve: 0x3a6a8a, pants: 0x4a4a5a, shoes: 0x3a2a1a, hair: { style: 'swoop', color: 0x6a4a2a }, glasses: 'square', face: { beard: 0x6a4a2a } });
const young = mk({ seed: 3, scale: 0.6, skin: 0xf2d2b4, shirt: 'tee', color: 0x5a9a6a, sleeve: 0x5a9a6a, pants: 0x3a4a6a, shoes: 0x3a2a1a, hair: { style: 'swoop', color: 0x6a4a2a }, glasses: 'square' });
const wren = mk({ seed: 4, scale: 0.46, skin: 0xe0ac69, shirt: 'tee', color: 0xe85a8a, stripe: 0xffffff, sleeve: 0xe85a8a, pants: 0x3a4a6a, shoes: 0xffffff, hair: { style: 'ponytail', color: 0x2a1a10 }, glasses: 'round', face: { lashes: true } });
const lady = mk({ seed: 5, scale: 0.58, skin: 0x6b4226, shirt: 'coat', color: 0x4ab0a0, pants: 0x3a3a4a, shoes: 0x2a2a2a, hair: { style: 'bob', color: 0xd8c060 }, pearls: true, face: { lashes: true } });
const worker = mk({ seed: 6, scale: 0.58, skin: 0xc68642, shirt: 'uniform', color: 0x5a6a9a, trim: 0xe8e4dc, pants: 0x3a3a4a, shoes: 0x2a2a2a, hair: { style: 'bun', color: 0x1a1010 }, face: { lashes: true } });
const rival = mk({ seed: 7, scale: 0.46, skin: 0xf2d2b4, shirt: 'tee', color: 0x4a8ad0, stripe: 0xffffff, pants: 0x2a2a3a, shoes: 0xe84a4a, hair: { style: 'slick', color: 0xe8c060 } });
const baby = makeBlockAvatar({ seed: 8, scale: 0.17, skin: 0x8d5524, shirt: 'tee', color: 0xfff4e0, pants: 0xfff4e0, hair: { style: 'curly', color: 0x1a1010 } }); baby.userData.P.legL.visible = baby.userData.P.legR.visible = false; scene.add(baby);
const blanket = new THREE.Mesh(new THREE.CapsuleGeometry(0.28, 0.5, 6, 14), mat(0x9ad0f0, { roughness: 0.95 })); blanket.rotation.z = Math.PI / 2; scene.add(blanket);
const CROWD_C = [[0x4a7ab0, 'jacket', 'bob', 0x3a2a1a, 0xe0ac69], [0x8a5a3a, 'coat', 'slick', 0x1a1010, 0x8d5524], [0x6a9a5a, 'tee', 'curly', 0x2a1a10, 0xc68642], [0xd8a040, 'puffer', 'pixie', 0xe8c060, 0xf2d2b4], [0x7a4a8a, 'tunic', 'long', 0x1a1010, 0x6b4226], [0x3a6a6a, 'uniform', 'swoop', 0x5a3a1a, 0xe0ac69], [0xc84a4a, 'suit', 'slick', 0x2a2a2a, 0xf2d2b4], [0x4a4a5a, 'hazmat', 'bun', 0x6a3a1a, 0xc68642]];
const crowd = CROWD_C.map(([c, sh, hs, hc, sk], i) => mk({ seed: 20 + i, scale: i === 2 ? 0.46 : 0.57, skin: sk, shirt: sh, color: c, sleeve: c, tie: 0xe8c040, pants: [0x3a3a3a, 0x4a4a5a, 0x2a3a4a][i % 3], shoes: 0x2a2a2a, hair: { style: hs, color: hc }, hat: i === 1 ? 'cap' : i === 6 ? 'tophat' : null, hatColor: 0x3a4a5a }));
const CROWD_N = ['214', '1302', '37', '9', '880', '4521', '66', '150'];
const ALL = [nico, sam, young, wren, lady, worker, rival, ...crowd];
const SPEAK = { K: nico, W: wren, S: sam };
let T = 0; const speaking = av => Object.values(VO).some(v => (SPEAK[v.spk] === av || (v.spk === 'S' && av === young && curScene.id === 6)) && T >= v.start && T < v.start + v.dur - 0.05);

// ---------- helpers ----------
let curScene = TL.scenes[0];
function put(av, x, z, ry, y = 0) { av.visible = true; av.position.set(x, y, z); av.rotation.set(0, ry, 0); return av; }
function act(av, face, p = {}, energy = 1) { const s = av.userData.P.o.seed; applyBlock(av, addPose(idle(T, s, energy), p)); setBlockFace(av, faceFrame(face, T, speaking(av), s)); }
const SIT = { legL: -1.5, legR: -1.5 }; const sitY = (av, seat) => seat - 2.0 * av.scale.x;
const headP = av => av.position.clone().add(v3(0, 4.6 * av.scale.y, 0));
const topP = av => av.position.clone().add(v3(0, 5.6 * av.scale.y, 0));
function seq(t, list) { let s0 = curScene.start; for (let i = 0; i < list.length; i++) { const [until, f] = list[i]; const end = Math.min(until, curScene.end); if (t < end || i === list.length - 1) return f(clamp((t - s0) / Math.max(0.01, end - s0))); s0 = end; } }
const lin = (cA, cB, lA, lB, fov = 50, ez = 'inOut') => u => ({ cam: lerpV(cA, cB || cA, E[ez](u)), look: lerpV(lA, lB || lA, E[ez](u)), fov });
const still = (cam, look, fov = 45, amp = 0.018) => () => ({ cam: cam.clone().add(camBreath(T, amp)), look: look.clone(), fov });
const cu = (av, o = {}) => u => { const d = (o.d ?? 6.2) * 1.35 * av.scale.x, ang = (o.ang ?? 0.25) + av.rotation.y, h = headP(av); const dir = v3(Math.sin(ang), 0, Math.cos(ang)); const k = o.zoom ?? 0.11; const look = h.clone().add(v3(0, (o.ly ?? -0.35) * av.scale.x, 0)); const up = (o.up ?? 0.2) * av.scale.x; return { cam: h.clone().addScaledVector(dir, d * (1.04 - k * E.inOut(u))).add(v3(0, up, 0)).add(camBreath(T, o.shake ?? 0.012)), look, fov: o.fov ?? 40 }; };
// counters (split-flap above heads) — drawn after the camera is set
let flaps = []; const flapIds = new Set();
function F(av, text, o = {}) { flaps.push([av, text, o]); }
function drawFlaps(t) { const used = new Set(); for (const [av, text, o] of flaps) { const p = toScreen(topP(av), camera); if (p.behind || p.x < 40 || p.x > 1040 || p.y < 160 || p.y > 1500) continue; const id = 'f_' + av.userData.P.o.seed; used.add(id); flapIds.add(id);
  const dist = camera.position.distanceTo(av.position); flapAt(id, text, p.x, p.y, t, o.flip ?? -99, { scale: clamp(7.5 / dist, 0.24, 0.62), color: o.color || '#fff4d0', glow: o.glow || null }); } return used; }
const GREY = '#b8c0c8', GOLDC = '#ffd24a';
const HL = w => /zero|counter/i.test(w) ? '#7dffa8' : /dad|best|buddy/i.test(w) ? '#ffd24a' : null;

// ---------- moods ----------
function setMood(name, fx, fz) {
  scene.fog.color.setHex(0xd8e8f4); sky.visible = clouds.visible = true; lamp.intensity = 0; tvGlow.intensity = 0; city.setNight(0); town.setNight(0);
  const S = (top, bot, hc, hg, hi, sc, si, fogc) => { sky.userData.setColors(top, bot); hemi.color.setHex(hc); hemi.groundColor.setHex(hg); hemi.intensity = hi; sun.color.setHex(sc); sun.intensity = si; if (fogc) scene.fog.color.setHex(fogc); };
  if (name === 'day') { S(0x5ab0f0, 0xe8f4ff, 0xe8f2ff, 0x4a5a3a, 1.25, 0xfff0d8, 2.6, 0xd8e8f4); sun.position.set(fx + 30, 60, fz + 40); }
  else if (name === 'afternoon') { S(0x6aa8e8, 0xfff0d8, 0xfff0e0, 0x5a5a3a, 1.25, 0xffe8c0, 2.5, 0xf0e8d8); sun.position.set(fx - 30, 40, fz + 40); }
  else if (name === 'evening') { sky.visible = clouds.visible = false; S(0, 0, 0xffd8b8, 0x4a3a3a, 0.95, 0xffb070, 1.2); sun.position.set(fx - 14, 7, fz + 3); lamp.intensity = 6; lWin.forEach(m => m.color.setHex(0xff9a6a)); }
  else if (name === 'office') { sky.visible = clouds.visible = false; S(0, 0, 0xf0f4ff, 0x5a5a6a, 1.3, 0xfff4e0, 2.4); sun.position.set(fx - 14, 9, fz + 3); }
  else if (name === 'sunset') { S(0xe86a4e, 0xffc890, 0xffd8b0, 0x5a4030, 1.15, 0xffb070, 2.0, 0xffc890); sun.position.set(fx - 60, 25, fz + 40); town.setNight(0.6); }
  sun.target.position.set(fx, 0, fz);
}
const $ = id => document.getElementById(id);
function setText(id, html, op = 1) { const e = $(id); if (e.innerHTML !== html) e.innerHTML = html; e.style.opacity = op; }
const rec = document.createElement('div'); rec.style.cssText = "position:absolute;left:90px;top:150px;color:#fff;font:700 54px 'Courier New',monospace;text-shadow:3px 3px 0 #000;opacity:0;letter-spacing:2px;line-height:1.3"; document.body.appendChild(rec);

window.renderAt = function (t) {
  T = t; flaps = []; hideOverlays(); ALL.forEach(a => a.visible = false); baby.visible = blanket.visible = false; pup.visible = false; tape.visible = false; confetti.visible = false; balloons.forEach(b => b.visible = false);
  ribbons.forEach((r, i) => { r.position.set(SX + 14, 1.5, (i ? 1 : -1) * 1.6); r.rotation.set(0, 0, 0); });
  if (tvScreen) { tvScreen.emissiveIntensity = 0; }
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1]; curScene = sc; const lt = t - sc.start;
  let C = { cam: v3(0, 4, 14), look: v3(0, 2, 0), fov: 50 }, mood = 'day', fx = 0, fz = 0, sty = 'none', styAmt = 0, life = cityLife, bloomS = 0.3, vhs = false, kin = null;
  switch (sc.id) {
    case 1: { mood = 'day'; fx = 0; fz = 0;
      crowd.forEach((p, i) => { const a = i / 8 * Math.PI * 2 + 0.3, r = 6 + (i % 3) * 2.2; const d = (t * (0.9 + (i % 3) * 0.2) + i * 3) % 60; const px = Math.cos(a) * r + Math.sin(a) * (d - 30) * 0.4, pz = 2 + Math.sin(a) * r * 0.5; put(p, clamp(px, -14, 14), pz, Math.PI / 2 * (i % 2 ? 1 : -1) + 0.6 * (i % 2 ? -1 : 1)); act(p, 'smile', walk(d, 2.4 * p.scale.x)); F(p, CROWD_N[i], { flip: 0.3 + i * 0.15 }); });
      C = seq(t, [[99, u => SHOT.aerial(v3(0, 1.5, 0), u, { radius: 30, height: 30, angle: 0.15, sweep: -0.3, descend: 14, fov: 50 })]]); break; }
    case 2: { mood = 'day'; fx = 0; fz = 0; const tf = vs('zero') + 1.4;
      put(lady, 0.4, 1.0, 0.2); act(lady, t > tf ? 'beam' : 'smile', t > tf ? addPose(mixPose({}, { armLz: 2.4, armRz: -2.4 }, gestureW(t, tf, 3)), take(t, tf, 0.7)) : {}, 1.1);
      crowd.forEach((p, i) => { const a = i / 8 * Math.PI * 2; const x = Math.cos(a) * 4.2, z = 1 + Math.sin(a) * 3; put(p, x, z, faceTo(x, z, 0.4, 1.0) + (z < 1 ? 0 : 0.5)); act(p, t > tf + 0.2 ? 'beam' : 'smile', t > tf + 0.2 ? mixPose({}, { armLz: 2.2, armRz: -2.2 }, gestureW(t, tf + 0.15 + i * 0.07, 2.5)) : {}); F(p, CROWD_N[i]); });
      F(lady, t < tf ? '1' : '0', { flip: tf, color: t > tf ? GOLDC : undefined, glow: t > tf ? '#ffd24a' : null }); confetti.visible = t > tf; bloomS = t > tf ? 0.45 : 0.3;
      C = seq(t, [[vs('zero') - 0.05, lin(v3(-6, 2.6, 13), v3(-3, 2.4, 11), v3(0, 2, -2), v3(0, 2, -4), 48)], [99, cu(lady, { ang: 0.1, d: 9.5, zoom: 0.15, ly: 0.2 })]]); break; }
    case 3: { mood = 'afternoon'; fx = SX; fz = 0; life = suburbLife;
      const tStop = vs('already') - 0.1; const d = travel(t, sc.start, tStop - sc.start, 6); put(nico, SX - 6 + d, 3.6, Math.PI / 2); put(wren, SX - 6.4 + d, 2.2, Math.PI / 2);
      const tr = turnTo(t, tStop, Math.PI / 2, -0.6), tn = turnTo(t, tStop + 0.2, Math.PI / 2, 0.4); if (t > tStop) { wren.rotation.y = tr.bodyYaw; nico.rotation.y = tn.bodyYaw; }
      const spd = clamp(Math.min(t - sc.start, tStop - t) / 0.4); act(nico, t > vs('scared') ? 'sad' : 'smile', addPose(mixPose({}, walk(d, 2.4 * 0.46), spd), t > tStop ? { headY: tn.headY } : {})); act(wren, t > vs('already') ? 'surprise' : 'smile', addPose(mixPose({}, walk(d + 0.6, 2.4 * 0.46), spd), t > tStop ? { headY: tr.headY } : {}, speaking(wren) ? mixPose({}, { armRx: -1.2, armRz: -0.3 }, gestureW(t, vs('already') + 0.2, 1.5)) : {}));
      F(nico, '0', { color: GREY, flip: vs('always') + 0.4 }); F(wren, '312');
      C = seq(t, [[vs('already') - 0.05, () => ({ cam: nico.position.clone().add(v3(10.5, 2.2, -0.7)).add(camBreath(T, 0.02)), look: nico.position.clone().add(v3(0, 1.6, -0.7)), fov: 42 })], [vs('scared') - 0.05, cu(wren, { ang: 0.2, d: 8.6, ly: 0.1 })], [99, cu(nico, { ang: -0.3, d: 8.6, zoom: 0.22, ly: 0.1 })]]); break; }
    case 4: { mood = 'afternoon'; fx = SX; fz = 0; life = suburbLife;
      if (t < vs('puppy') - 0.05) { const d = Math.min(26, (t - sc.start) * 7.5); const dr = Math.min(25, (t - sc.start) * 7.0); put(nico, SX - 14 + d, -1.2, Math.PI / 2); put(rival, SX - 14 + dr, 1.2, Math.PI / 2);
        act(nico, d >= 26 ? 'beam' : 'stern', d >= 26 ? mixPose({}, { armLz: 2.4, armRz: -2.4 }, gestureW(t, sc.start + 26 / 7.5, 2)) : run(d, 2.4 * 0.46 * 1.4), 0.5); act(rival, 'stern', run(dr, 2.4 * 0.46 * 1.4), 0.5);
        const brk = clamp((d - 27.8 + 14) / 2); if (d > 27.8 - 14 - 0.01 && SX - 14 + d > SX + 13.8) ribbons.forEach((r, i) => { r.rotation.z = (i ? -1 : 1) * 0.9; r.position.z = (i ? 1 : -1) * 2.4; });
        const tWin = sc.start + 26 / 7.5; F(nico, '0', { color: GREY, flip: tWin + 0.3 }); F(rival, '45');
        C = seq(t, [[99, u => SHOT.tracking(nico.position.clone(), v3(1, 0, 0), u, { dist: 8, height: 1.8, lookY: 1.5, lead: 1.2, fov: 50 })]]); }
      else { const tj = vs('puppy') + 0.3; put(nico, SX - 3, -6.8, 0.3); act(nico, 'beam', mixPose({}, { armLx: -1.2, armRx: -1.2, armLz: -0.3, armRz: 0.3 }, gestureW(t, tj, 2.5))); pup.visible = true;
        const b = bounce(t, tj + 0.05, 0.9, { e: 0.35 }); const k = E.out((t - tj) / 0.5); pup.userData.update(t, v3(SX - 3 + 0.2, b.y, lerp(-4.2, -5.6, clamp(k))), Math.PI, (t - tj) * 2, 'trot'); pup.scale.set(1.2 * b.sx, 1.2 * b.sy, 1.2 * b.sx);
        F(nico, '0', { color: GREY, flip: tj + 0.6 });
        C = seq(t, [[99, lin(v3(SX - 1.0, 2.6, 0.6), v3(SX - 1.3, 2.4, -0.2), v3(SX - 3, 1.3, -6.2), null, 46)]]); }
      break; }
    case 5: { mood = 'evening'; fx = LX; fz = 0; life = [lMotes]; bloomS = 0.35;
      put(nico, LX - 1.2, -2.2, 0.15, sitY(nico, 1.05)); act(nico, 'sad', addPose(SIT, { headX: 0.2, armLx: -0.5, armRx: -0.5 }), 0.6);
      const tG = vs('tape') + 1.2, tIns = vs('tape') + 2.6; const w1 = clamp((t - tG) / 1.2);
      if (t < tG) { put(sam, LX + 0.6, -2.2, -0.15, sitY(sam, 1.05)); act(sam, 'sad', addPose(SIT, { headX: 0.15 }), 0.6); }
      else { const d = travel(t, tG, 1.3, 1.9); put(sam, LX + 0.6 + d * 0.75, -2.2 + d * 0.3, faceTo(0, 0, 0.9, 0.3) + 0.2); act(sam, 'stern', addPose(walk(d, 2.4 * 0.6), { armRx: -1.1 }), 0.7); }
      tape.visible = t > vs('tape') + 0.6; const hand = sam.position.clone().add(v3(0.3, 1.9, 0.6)); const slot = v3(LX + 2.75, 1.3, 0.05);
      if (tape.visible) { tape.position.copy(t < tIns ? hand : arc(hand, slot, clamp((t - tIns) / 0.5), 0.2)); tape.rotation.set(-Math.PI / 2, 0, 0.5); if (t > tIns + 0.5) tape.visible = false; }
      if (t > tIns + 0.6) { tvScreen.emissiveIntensity = 1.2 + Math.sin(t * 30) * 0.2; tvGlow.intensity = 5; }
      F(nico, '0', { color: GREY }); F(sam, '0', { color: GREY });
      C = seq(t, [[vs('tape') - 0.05, cu(nico, { ang: 0.4, d: 8.8, zoom: 0.15, ly: 0.1 })], [tIns + 0.6, still(v3(LX - 1.5, 2.6, 4.2), v3(LX + 1.4, 1.6, -0.8), 48)], [99, lin(v3(LX + 0.4, 1.95, -0.72), v3(LX + 2.0, 1.9, -0.14), v3(LX + 2.66, 1.89, 0.1), null, 40, 'in')]]); break; }
    case 6: case 7: { mood = 'office'; fx = OX; fz = 0; life = []; vhs = true; sty = 'vhs'; styAmt = 1;
      const tHand = vs('baby') + 0.3; const inK = travel(t, 39.5 + 0.3, 2.2, 4.2); const holding = t > tHand + 0.6 || sc.id === 7;
      put(young, OX - 2.8 + inK * 0.55, -2.8 + inK * 0.65, sc.id === 7 ? 0.25 : faceTo(0, 0, 0.55, 0.65) - 0.3);
      act(young, holding ? 'beam' : 'smile', addPose(holding ? { armLx: -1.25, armRx: -1.25, armLz: -0.45, armRz: 0.45 } : (inK < 4.2 ? walk(inK, 2.4 * 0.6) : {}), sc.id === 7 ? { headX: 0.25 } : {}), 0.8);
      put(worker, OX + 1.4, -0.4, -0.9); act(worker, 'smile', t > tHand - 0.4 && t < tHand + 0.6 ? { armLx: -1.3, armRx: -1.3, armLz: -0.3, armRz: 0.3 } : {});
      const bundleWorker = worker.position.clone().add(v3(-0.6, 1.75, 0.5)), bundleSam = young.position.clone().add(v3(Math.sin(young.rotation.y) * 0.8, 1.9, Math.cos(young.rotation.y) * 0.8));
      const bp = t < tHand ? bundleWorker : arc(bundleWorker, bundleSam, clamp((t - tHand) / 0.6), 0.25); blanket.visible = baby.visible = t > sc.start - 99; blanket.position.copy(bp); blanket.rotation.set(0, young.rotation.y + Math.PI / 2, Math.PI / 2);
      baby.position.copy(bp).add(v3(0, -0.45, 0)); baby.rotation.set(-1.2, young.rotation.y + Math.PI, 0); applyBlock(baby, { headX: 0.2, armLz: 0.3, armRz: -0.3 }); setBlockFace(baby, (t % 3) < 0.15 ? 'smile~b' : 'smile');
      balloons.forEach((b, i) => { b.visible = true; b.position.set(OX + 2.4 + i * 0.5, 3.2 + Math.sin(t * 1.2 + i) * 0.08, -2.6 + i * 0.2); });
      const tz = vs('buddy') + 0.9; F(young, sc.id === 6 && t < tz ? '1' : '0', { flip: tz, color: t > tz ? GOLDC : undefined, glow: t > tz ? '#ffd24a' : null });
      if (sc.id === 6) C = seq(t, [[vs('baby') - 0.05, still(v3(OX + 1.4, 2.8, 5.2), v3(OX - 0.6, 1.8, -1.4), 48, 0.05)], [99, cu(young, { ang: 0.15, d: 8.8, zoom: 0.12, shake: 0.04, ly: 0.2 })]]);
      else { if (t > vs('never') + 0.9) { vhs = false; sty = 'none'; mood = 'evening'; fx = LX; life = [lMotes]; ALL.forEach(a => a.visible = false); baby.visible = blanket.visible = false; balloons.forEach(b => b.visible = false);
          put(sam, LX + 0.6, -2.2, -0.15, sitY(sam, 1.05)); act(sam, 'smile', addPose(SIT, { headX: 0.1 }), 0.6); put(nico, LX - 1.2, -2.2, 0.15, sitY(nico, 1.05)); act(nico, 'sad', addPose(SIT, { headX: 0.1 }), 0.6); F(sam, '0', { color: GOLDC, glow: '#ffd24a' }); tvScreen.emissiveIntensity = 1.0; tvGlow.intensity = 4;
          C = seq(t, [[99, cu(sam, { ang: 0.1, d: 9.0, zoom: 0.1, ly: 0.2 })]]); }
        else C = seq(t, [[99, cu(young, { ang: 0.15, d: 7.4, zoom: 0.2, shake: 0.04, ly: 0.3 })]]); }
      break; }
    case 8: case 9: { mood = 'evening'; fx = LX; fz = 0; life = [lMotes]; bloomS = 0.4; tvScreen.emissiveIntensity = 0.8; tvGlow.intensity = 3;
      const tGlow = vs('since') + 2.2; const glow = t > tGlow;
      if (sc.id === 8) { put(nico, LX - 1.2, -2.2, 0.15, sitY(nico, 1.05)); put(sam, LX - 0.1, -1.3, faceTo(LX - 0.1, -1.3, LX - 1.2, -2.2) + 0.5); act(sam, 'smile', addPose({ legL: -1.4, legR: -0.2, hipY: -0.55 }, mixPose({}, { armLx: -1.2, armLz: -0.2 }, gestureW(t, vs('since') + 0.4, 2.5))), 0.7); act(nico, glow ? 'beam' : t > vs('since') ? 'surprise' : 'sad', addPose(SIT, { headX: 0.05 }, take(t, tGlow, 0.5)), 0.7); }
      else { put(nico, LX - 0.9, -0.6, 0.3); put(sam, LX - 0.1, -0.9, -0.6); act(nico, 'beam', { armLx: -1.3, armRx: -1.3, armLz: -0.6, armRz: 0.6 }, 0.6); act(sam, 'grin', { armLx: -1.3, armRx: -1.3, armLz: -0.7, armRz: 0.7, headX: 0.15 }, 0.6); }
      F(nico, '0', { flip: tGlow, color: glow || sc.id === 9 ? GOLDC : GREY, glow: glow || sc.id === 9 ? '#ffd24a' : null }); F(sam, '0', { flip: tGlow, color: GOLDC, glow: glow || sc.id === 9 ? '#ffd24a' : null });
      if (sc.id === 8) C = seq(t, [[vs('since') - 0.05, still(v3(LX - 0.3, 2.3, 3.2), v3(LX - 0.7, 1.5, -1.8), 44)], [tGlow - 0.1, lin(v3(LX - 2.0, 2.0, 0.8), v3(LX - 1.85, 1.95, 0.4), v3(LX - 1.2, 1.75, -2.2), null, 40)], [99, still(v3(LX - 0.3, 2.3, 3.2), v3(LX - 0.7, 1.5, -1.8), 44)]]);
      else C = seq(t, [[99, lin(v3(LX + 0.8, 2.3, 4.0), v3(LX + 1.6, 3.0, 6.6), v3(LX - 0.5, 1.8, -0.7), null, 46)]]); break; }
    case 10: { mood = 'sunset'; fx = SX; fz = 0; life = suburbLife;
      put(nico, SX - 2.2, -6.0, 0.2); put(sam, SX - 0.8, -6.3, -0.2); act(nico, 'beam', { armRz: -0.3 }); act(sam, 'smile', { armLz: 0.3 }); F(nico, '0', { color: GOLDC, glow: '#ffd24a' }); F(sam, '0', { color: GOLDC, glow: '#ffd24a' });
      crowd.slice(0, 5).forEach((p, i) => { put(p, SX + 9 + i * 2.6, -3 + (i % 2) * 2, -0.3); act(p, 'smile', walk(t * 1.2 + i, 2.4 * p.scale.x)); p.position.x -= (t * 1.2) % 6; F(p, CROWD_N[i]); });
      C = seq(t, [[99, lin(v3(SX - 1.2, 2.6, 4.5), v3(SX + 30, 48, 62), v3(SX - 1.5, 2.0, -6), v3(SX, 0, -50), 50, 'inOut')]]);
      if (lt > 0.3) kin = ['What', 'would', 'YOUR', 'counter', 'say?']; break; }
  }
  setMood(mood, fx, fz); updateAll(life, t); if (confetti.visible) confetti.userData.update(t * 2.2);
  cityLife.forEach(o => o.visible = life === cityLife); suburbLife.forEach(o => o.visible = life === suburbLife); lMotes.visible = life.includes?.(lMotes) ?? false;
  clouds.position.x = (t * 1.5) % 60; frontFill.intensity = ['evening', 'office'].includes(mood) ? 0.8 : 1.0; frontFill.position.copy(C.cam).add(v3(0, 3, 0)); frontFill.target.position.copy(C.look);
  if (camera.fov !== C.fov) { camera.fov = C.fov; camera.updateProjectionMatrix(); }
  camera.position.copy(C.cam); camera.lookAt(C.look); camera.updateMatrixWorld(); sky.position.copy(camera.position); bloom.strength = bloomS;
  style.set(sty, styAmt, t); composer.render();
  drawFlaps(t);
  rec.style.opacity = vhs ? 1 : 0; if (vhs) rec.innerHTML = `▶ PLAY<br><span style="font-size:40px">MAY 14 2016&nbsp;&nbsp;${String(Math.floor(t * 30) % 60).padStart(2, '0')}:${String(Math.floor(t * 7) % 60).padStart(2, '0')}</span>`;
  if (kin) kineticTitle('kin', kin, t, sc.start + 0.3, { y: 360, size: 124, colors: ['#fff', '#fff', '#ffd24a', '#7dffa8', '#fff'] });
  const cap = kin ? null : TL.captions.find(c => t >= c.start && t < c.end + 0.05);
  popWord(cap ? cap.text : '', cap ? cap.start : 0, t, cap ? (HL(cap.text) || (cap.spk === 'N' ? null : '#ffffff')) : null);
  return true;
};
window.DURATION = TL.duration; window.READY = true;

// "In This Town, You Can Only Say 100 Words a Day…" — Quietmoor (square at origin), Grandpa's bedroom (x 200), Theo's room (x 300).
// Uses motion_kit (idle/blink/breath, eased walks, gestures, takes) + life_kit (3 layers of life) + Blender props.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { makeBlockAvatar, setBlockFace } from '../../shared/avatars_block.js';
import { rng, v3, lerpV, faceTo, mat, canvasTex, setupRenderer, setupComposer, makeSky, cloudField, ground, contactShadow, treeRound, building, rainField } from '../../shared/world_kit.js';
import { room, bed, nightLamp, shelf, rug, chair, streetLamp, sign } from '../../shared/interior_kit.js';
import { SHOT } from '../../shared/camera_kit.js';
import { initHUD, popWord, meter, stamp, speedLines, toScreen } from '../../shared/hud_kit.js';
import { E, clamp, lerp, idle, walk, run, travel, gestureW, take, turnTo, mixPose, addPose, applyBlock, faceFrame, camBreath, track, noise1, swing, hash } from '../../shared/motion_kit.js';
import { birds, windSway, smoke, bunting, walker, dog, leaves, motes, butterflies, updateAll } from '../../shared/life_kit.js';

const TL = await (await fetch('./timeline.json')).json();
const W = 1080, H = 1920, VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur;
const renderer = setupRenderer(W, H); const scene = new THREE.Scene();
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.3;
const camera = new THREE.PerspectiveCamera(50, W / H, 0.1, 600); scene.add(camera);
const { composer, bloom } = setupComposer(renderer, scene, camera, W, H);
const hemi = new THREE.HemisphereLight(0xd8ecff, 0x50604a, 1.2); scene.add(hemi);
const sun = new THREE.DirectionalLight(0xfff0d8, 2.4); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left: -30, right: 30, top: 30, bottom: -30, near: 1, far: 160 }); sun.shadow.bias = -0.0005; sun.shadow.normalBias = 0.02; scene.add(sun, sun.target);
const frontFill = new THREE.DirectionalLight(0xfff2e4, 0.9); scene.add(frontFill, frontFill.target);
initHUD();
const loader = new GLTFLoader();
const glb = async n => { const g = (await loader.loadAsync(`./models/${n}.glb`)).scene; g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } }); return g; };
const [towerM, stallM, signM, bookM] = await Promise.all(['clocktower', 'stall', 'townsign', 'notebook'].map(glb));
const LIFE = { town: [], night: [], gpa: [], theo: [] };

// ================= QUIETMOOR SQUARE (origin) =================
const sky = makeSky(0x6ab8f0, 0xe8f4ff, 400); scene.add(sky);
const clouds = cloudField(10, 200, 45, 4); scene.add(clouds);
scene.add(ground(260, 260, 'grass', 0x6aa84a, 0x5a9a3e, 30));
const cobble = canvasTex(512, 512, (g, w, h) => { g.fillStyle = '#8a7a68'; g.fillRect(0, 0, w, h); const r = rng(11); for (let y = 0; y < h; y += 32) for (let x = (y / 32) % 2 ? -16 : 0; x < w; x += 32) { const c = 160 + Math.floor(r() * 40); g.fillStyle = `rgb(${c},${c - 14},${c - 30})`; g.beginPath(); g.roundRect(x + 2, y + 2, 28, 28, 7); g.fill(); g.fillStyle = 'rgba(255,255,255,0.08)'; g.fillRect(x + 6, y + 5, 14, 4); } });
cobble.wrapS = cobble.wrapT = THREE.RepeatWrapping;
const cobM = (rx, ry) => { const tx = cobble.clone(); tx.needsUpdate = true; tx.repeat.set(rx, ry); return mat(0xffffff, { map: tx, roughness: 0.9 }); };
const plaza = new THREE.Mesh(new THREE.PlaneGeometry(40, 44), cobM(10, 11)); plaza.rotation.x = -Math.PI / 2; plaza.position.set(0, 0.02, -10); plaza.receiveShadow = true; scene.add(plaza);
const path = new THREE.Mesh(new THREE.PlaneGeometry(5, 30), cobM(1.25, 7.5)); path.rotation.x = -Math.PI / 2; path.position.set(0, 0.025, 24); path.receiveShadow = true; scene.add(path);
const tower = towerM; tower.position.set(0, 0, -22); scene.add(tower);
const stalls = [[-7, -9, 0.5], [7, -10, -0.5]].map(([x, z, r]) => { const s = stallM.clone(); s.scale.setScalar(1.5); s.position.set(x, 0, z); s.rotation.y = r; scene.add(s); return s; });
const tsign = signM; tsign.position.set(4.5, 0, 12); tsign.rotation.y = -0.35; scene.add(tsign);
const PASTEL = [0xf2b8a0, 0xa8d0e8, 0xf4dc90, 0xb8e0b0, 0xe0b8e0, 0xf0c8a0, 0xc8d8f0];
[[-1, -2], [-1, -11], [-1, -20], [1, -2], [1, -11], [1, -20]].forEach(([s, z], i) => { const b = building({ w: 5, h: 4.6, d: 5, wallColor: PASTEL[i], roofColor: [0x8a4a3a, 0x3a5a7a, 0x6a4a6a][i % 3], roofKind: i % 2 ? 'gable' : 'hip', windowRows: 2, windowCols: 2, lit: 0.5, chimney: i % 2 === 0, trimColor: 0xffffff, seed: 40 + i }); b.scale.setScalar(1.6); b.position.set(s * 15, 0, z); b.rotation.y = -s * Math.PI / 2; scene.add(b); });
[-10, 10].forEach((x, i) => { const b = building({ w: 5, h: 5.2, d: 5, wallColor: PASTEL[5 + i], roofColor: 0x5a3a3a, windowRows: 2, windowCols: 2, lit: 0.5, chimney: true, seed: 60 + i }); b.scale.setScalar(1.6); b.position.set(x, 0, -32); scene.add(b); });
const lampPos = [[-4.2, 3], [4.2, 3], [-4.2, -14], [4.2, -14]]; const lamps = lampPos.map(([x, z], i) => { const l = streetLamp(); l.scale.setScalar(1.5); l.position.set(x, 0, z); l.rotation.y = x > 0 ? Math.PI : 0; scene.add(l); return l; });
const lampLights = lamps.map(l => { const p = new THREE.PointLight(0xffd8a0, 0, 9, 1.6); p.position.copy(l.position).add(v3(l.position.x > 0 ? -0.6 : 0.6, 5.6, 0)); scene.add(p); return p; });
{ const r = rng(9); [[-9, 6], [9, 5], [-11, 15], [11, 16], [-20, -28], [20, -28], [-22, 6], [22, 4]].forEach(([x, z], i) => { const t = treeRound(i + 5, 1.1 + r() * 0.3); t.position.set(x, 0, z); scene.add(t); LIFE.town.push(windSway(t, i)); LIFE.night.push(t); }); }
const bunt1 = bunting(v3(-12, 5.2, -6), v3(12, 5.2, -6), { count: 22, sag: 0.7 }); const bunt2 = bunting(v3(-12, 5.6, -14), v3(12, 5.6, -14), { count: 22, sag: 0.6, colors: [0xffffff, 0x3fb8af, 0xf6c445] }); scene.add(bunt1, bunt2);
const smokes = [v3(-13.2, 9.8, -2.4), v3(13.4, 9.8, -20.6), v3(-8.6, 10.6, -32)].map(p => { const s = smoke(p, { height: 6, drift: 1.6 }); scene.add(s); return s; });
const flock = birds(8, v3(0, 22, -24), 16, 3); scene.add(flock);
const leafFall = leaves(30, { x0: -10, x1: 10, y0: 0, y1: 9, z0: -8, z1: 12 }, [0xe8a040, 0xd0602a, 0x9ab040], 5); scene.add(leafFall);
const sunMotes = motes(60, { x0: -6, x1: 6, y0: 0.6, y1: 5, z0: -4, z1: 8 }, 0xfff4d0, 0.035); scene.add(sunMotes);
LIFE.town.push(bunt1, bunt2, ...smokes, flock, leafFall, sunMotes);
const rain = rainField(900, 26, 16, 4); scene.add(rain);
const moths = lampLights.map((l, i) => { const b = butterflies(3, l.position.clone().add(v3(0, -0.3, 0)), 0.5, 0xfff8e0, i + 20); scene.add(b); return b; });
LIFE.night.push(...moths, bunt1, bunt2);

// ================= GRANDPA'S BEDROOM (x 200) =================
const GX = 200;
const groom = room({ w: 9, d: 8, h: 4.6, wall: 0xf0dcc0, stripe: 0x8a6a4a, floor: 'wood', floorColor: 0x9a6a44, windowWall: 'left', windows: 2 }); groom.position.set(GX, 0, 0); scene.add(groom);
const gWin = groom.userData.winGlow;
const gBed = bed(0x6a8ab0); gBed.scale.setScalar(1.5); gBed.position.set(GX + 0.6, 0, -1.6); scene.add(gBed);
const gLampT = nightLamp(); gLampT.scale.setScalar(1.4); gLampT.position.set(GX + 2.6, 0, -2.6); scene.add(gLampT);
const gLamp = new THREE.PointLight(0xffc080, 0, 8, 1.5); gLamp.position.set(GX + 2.6, 1.9, -2.3); scene.add(gLamp);
const gShelf = shelf(); gShelf.scale.setScalar(1.5); gShelf.position.set(GX + 3.4, 0, -3.7); scene.add(gShelf);
const gRug = rug(0xa04a3a); gRug.scale.setScalar(1.6); gRug.position.set(GX - 0.6, 0.01, 1.4); scene.add(gRug);
const gChair = chair(0x7a5a3a); gChair.scale.setScalar(1.45); gChair.position.set(GX - 1.4, 0, -0.9); gChair.rotation.y = Math.PI / 2 + 0.25; scene.add(gChair);
const gDoor = new THREE.Mesh(new THREE.BoxGeometry(1.5, 3.3, 0.08), mat(0x6a4a2a)); gDoor.position.set(GX - 3.3, 1.65, -3.95); scene.add(gDoor);
const frame = sign(['♥'], 0.6, 0.7, '#f8f0e0', '#c0392b', 'bold 300px Inter, Arial', '#8a6a4a'); frame.position.set(GX + 0.6, 3.2, -3.97); scene.add(frame);
const gMotes = motes(70, { x0: GX - 4, x1: GX + 1, y0: 0.5, y1: 4, z0: -3.5, z1: 3 }, 0xfff0c8, 0.03, 8); scene.add(gMotes); LIFE.gpa.push(gMotes);

// ================= THEO'S ROOM (x 300) =================
const TX = 300;
const troom = room({ w: 7, d: 7, h: 4.4, wall: 0xc8d8e8, stripe: 0x3a5a8a, floor: 'wood', floorColor: 0xb08a5a, windowWall: 'left', windows: 1 }); troom.position.set(TX, 0, 0); scene.add(troom);
const tWin = troom.userData.winGlow;
const tBed = bed(0x3a9a6a); tBed.scale.setScalar(1.3); tBed.position.set(TX + 1.2, 0, -1.7); scene.add(tBed);
const tRain = rainField(250, 6, 9, 7); scene.add(tRain);
const tLamp = new THREE.PointLight(0xa0b8ff, 0, 9, 1.4); tLamp.position.set(TX - 2.6, 3.0, 0); scene.add(tLamp);
const tallyTex = canvasTex(512, 720, (g, w, h) => { g.fillStyle = '#fffaf0'; g.fillRect(0, 0, w, h); g.strokeStyle = 'rgba(80,120,200,0.35)'; g.lineWidth = 2; for (let y = 60; y < h; y += 34) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); }
  g.fillStyle = '#c0392b'; g.font = 'bold 54px Inter, Arial'; g.fillText('DAY 365', 30, 52); g.strokeStyle = '#1a2a5a'; g.lineWidth = 4; const r = rng(5);
  for (let row = 0; row < 18; row++) for (let k = 0; k < 7; k++) { const x0 = 24 + k * 68, y0 = 80 + row * 34; for (let i = 0; i < 4; i++) { g.beginPath(); g.moveTo(x0 + i * 11 + r() * 2, y0 + 4); g.lineTo(x0 + i * 11 + r() * 2, y0 + 28); g.stroke(); } g.beginPath(); g.moveTo(x0 - 4, y0 + 24); g.lineTo(x0 + 40, y0 + 8); g.stroke(); } });
const book = bookM; book.traverse(o => { if (o.isMesh && o.material.name === 'page') { o.material = o.material.clone(); o.material.map = tallyTex; o.material.color.set(0xffffff); } }); book.scale.setScalar(0.32); scene.add(book);
const rings = [0, 1, 2].map(() => { const r = new THREE.Mesh(new THREE.TorusGeometry(0.22, 0.025, 8, 40), new THREE.MeshBasicMaterial({ color: 0xfff0a0, transparent: true, opacity: 0, toneMapped: false, depthTest: false })); r.renderOrder = 5; scene.add(r); return r; });
function ripples(t, taps, av) { const hp = new THREE.Vector3(); av.userData.P.armR.children[0].getWorldPosition(hp); hp.y -= 0.35; let i = 0; rings.forEach(r => r.material.opacity = 0); for (const tt of taps) { const d = t - tt; if (d > 0 && d < 0.6 && i < 3) { const r = rings[i++]; r.position.copy(hp); r.rotation.x = -Math.PI / 2; r.scale.setScalar(0.5 + d * 3); r.material.opacity = 0.9 * (1 - d / 0.6); } } }

// ================= CHARACTERS =================
const mk = o => { const a = makeBlockAvatar(o); a.userData.cs = contactShadow(1.7 / a.scale.x); a.add(a.userData.cs); scene.add(a); return a; };
const theo = mk({ seed: 1, scale: 0.46, skin: 0xf2d2b4, shirt: 'puffer', color: 0x3a9a6a, pants: 0x3a4a6a, shoes: 0xe8e4dc, hair: { style: 'swoop', color: 0xc8602a }, backpack: 0xe8a030, face: { freckles: true } });
const gpa = mk({ seed: 2, scale: 0.6, skin: 0xf2d2b4, shirt: 'jacket', color: 0x9a7a5a, sleeve: 0x9a7a5a, pants: 0x5a5a6a, shoes: 0x3a2a1a, hair: { style: 'slick', color: 0xeeeeee }, glasses: 'round', face: { mustache: 0xeeeeee } });
const mom = mk({ seed: 3, scale: 0.58, skin: 0xf2d2b4, shirt: 'tee', color: 0x9a7ad0, sleeve: 0x9a7ad0, pants: 0x3a3a5a, shoes: 0x2a2a2a, hair: { style: 'ponytail', color: 0xc8602a }, face: { lashes: true } });
const rex = mk({ seed: 4, scale: 0.5, skin: 0xc68642, shirt: 'tee', color: 0xd04040, stripe: 0x222222, sleeve: 0xd04040, pants: 0x2a2a3a, shoes: 0xf0f0f0, hair: { style: 'slick', color: 0x1a1010 }, hat: 'cap', hatColor: 0x222222 });
const lady = mk({ seed: 5, scale: 0.58, skin: 0xe0ac69, shirt: 'coat', color: 0xe87a9a, pants: 0x5a3a4a, shoes: 0x2a2a2a, hair: { style: 'bun', color: 0x6a3a1a }, glasses: 'square', pearls: true, face: { lashes: true } });
const folk = [[0x4a7ab0, 'jacket', 'bob', 0x3a2a1a, 0xe0ac69], [0x8a5a3a, 'coat', 'slick', 0x1a1010, 0x8d5524], [0x6a9a5a, 'tee', 'curly', 0x2a1a10, 0xc68642], [0xd8a040, 'puffer', 'pixie', 0xe8c060, 0xf2d2b4], [0x7a4a8a, 'tunic', 'long', 0x1a1010, 0x6b4226], [0x3a6a6a, 'uniform', 'swoop', 0x5a3a1a, 0xe0ac69]]
  .map(([c, sh, hs, hc, sk], i) => mk({ seed: 20 + i, scale: i === 2 ? 0.46 : 0.57, skin: sk, shirt: sh, color: c, sleeve: c, pants: [0x3a3a3a, 0x4a4a5a, 0x2a3a4a][i % 3], shoes: 0x2a2a2a, hair: { style: hs, color: hc }, hat: i === 1 ? 'cap' : null, hatColor: 0x3a4a5a }));
const pup = dog(0xd8a060, 2); pup.scale.setScalar(1.3); scene.add(pup);
const notePaper = sign(['HELLO!'], 0.9, 0.55, '#fffbe8', '#2a3a5a', 'bold 230px Inter, Arial', null); scene.add(notePaper);
const ALL = [theo, gpa, mom, rex, lady, ...folk];
const SPEAK = { T: theo, G: gpa, R: rex };
let T = 0; const speaking = av => Object.values(VO).some(v => SPEAK[v.spk] === av && T >= v.start && T < v.start + v.dur - 0.05);

// ---------- acting helpers (motion_kit everywhere) ----------
let curScene = TL.scenes[0];
function put(av, x, z, ry, y = 0) { av.visible = true; av.position.set(x, y, z); av.rotation.set(0, ry, 0); av.userData.P.legL.visible = av.userData.P.legR.visible = true; return av; }
function act(av, face, p = {}, energy = 1) { const s = av.userData.P.o.seed; applyBlock(av, addPose(idle(T, s, energy), p)); setBlockFace(av, faceFrame(face, T, speaking(av), s)); }
const SIT = { legL: -1.5, legR: -1.5 };
const sitY = (av, seat) => seat - 2.0 * av.scale.x;
const headP = av => av.position.clone().add(v3(0, 4.6 * av.scale.y, 0));
const topP = av => av.position.clone().add(v3(0, 5.9 * av.scale.y, 0));
function seq(t, list) { let s0 = curScene.start; for (let i = 0; i < list.length; i++) { const [until, f] = list[i]; const end = Math.min(until, curScene.end); if (t < end || i === list.length - 1) return f(clamp((t - s0) / Math.max(0.01, end - s0))); s0 = end; } }
const lin = (cA, cB, lA, lB, fov = 50, ez = 'inOut') => u => ({ cam: lerpV(cA, cB || cA, E[ez](u)), look: lerpV(lA, lB || lA, E[ez](u)), fov });
const still = (cam, look, fov = 45) => () => ({ cam: cam.clone().add(camBreath(T, 0.018)), look: look.clone(), fov });
const cu = (av, o = {}) => u => { const d = (o.d ?? 6.2) * 1.35 * av.scale.x, ang = (o.ang ?? 0.25) + av.rotation.y, h = o.head ? o.head.clone() : headP(av); const dir = v3(Math.sin(ang), 0, Math.cos(ang)); const k = o.zoom ?? 0.11; const look = h.clone().add(v3(0, (o.ly ?? -0.35) * av.scale.x, 0)); const up = (o.up ?? 0.2) * av.scale.x; return { cam: h.clone().addScaledVector(dir, d * (1.04 - k * E.inOut(u))).add(v3(0, up, 0)).add(camBreath(T, 0.012)), look, fov: o.fov ?? 40 }; };
// sign-language style hand talk (alternating arms, varied) — for the silent town
const handTalk = (t, s) => ({ armLx: -0.9 + Math.sin(t * 4.1 + s) * 0.35, armRx: -1.0 + Math.sin(t * 3.3 + s + 1) * 0.4, armLz: 0.25 + Math.sin(t * 2.7 + s) * 0.2, armRz: -0.3 - Math.sin(t * 3.1 + s) * 0.2, headX: Math.sin(t * 2 + s) * 0.06 });
// taps: list of tap times -> arm pose (wrist taps by little arm lifts)
const tapPose = (t, taps) => { let k = 0; for (const tt of taps) { const d = t - tt; if (d > -0.12 && d < 0.18) k = Math.max(k, d < 0 ? 1 + d / 0.12 : 1 - d / 0.18); } return { armRx: -1.15 - 0.22 * k }; };

// ---------- moods ----------
function setMood(name, fx, fz) {
  scene.fog = null; sky.visible = clouds.visible = true; lampLights.forEach(l => l.intensity = 0); gLamp.intensity = 0; tLamp.intensity = 0;
  const S = (top, bot, hc, hg, hi, sc, si, fog, fd) => { sky.userData.setColors(top, bot); hemi.color.setHex(hc); hemi.groundColor.setHex(hg); hemi.intensity = hi; sun.color.setHex(sc); sun.intensity = si; if (fog) scene.fog = new THREE.FogExp2(fog, fd); };
  if (name === 'day') { S(0x5ab0f0, 0xe8f4ff, 0xe8f2ff, 0x4a5a3a, 1.25, 0xfff0d8, 2.6, 0xd8e8f4, 0.006); sun.position.set(fx + 12, 26, fz + 16); }
  else if (name === 'night') { S(0x0a1430, 0x1a2a4a, 0x7a8ad8, 0x101a24, 0.75, 0x8aa0e0, 0.5, 0x0e1a2a, 0.022); sun.position.set(fx + 10, 20, fz + 14); lampLights.forEach(l => l.intensity = 6); }
  else if (name === 'gold') { S(0xff9a6a, 0xffe0b0, 0xffe0c0, 0x5a4a30, 1.3, 0xffc080, 2.6, 0xffc890, 0.006); sun.position.set(fx - 14, 10, fz + 18); }
  else if (name === 'gpaDay') { sky.visible = clouds.visible = false; S(0, 0, 0xffecd8, 0x5a4a3a, 1.25, 0xffe0b0, 2.2); sun.position.set(fx - 14, 9, fz + 3); gWin.forEach(m => m.color.setHex(0xffe8c0)); }
  else if (name === 'gpaNight') { sky.visible = clouds.visible = false; S(0, 0, 0x8a8ac0, 0x2a2030, 0.75, 0x8aa0e0, 0.3); sun.position.set(fx - 14, 9, fz + 3); gLamp.intensity = 7; gWin.forEach(m => m.color.setHex(0x1a2a5a)); }
  else if (name === 'gpaDawn') { sky.visible = clouds.visible = false; S(0, 0, 0xffd8c0, 0x4a3a3a, 1.1, 0xffb070, 2.4); sun.position.set(fx - 14, 6, fz + 2); gLamp.intensity = 3; gWin.forEach(m => m.color.setHex(0xffb878)); }
  else if (name === 'theoNight') { sky.visible = clouds.visible = false; S(0, 0, 0x7080b8, 0x1a1a2a, 0.7, 0x8aa0e0, 0.25); sun.position.set(fx - 14, 9, fz + 3); tLamp.intensity = 4; tWin.forEach(m => m.color.setHex(0x22305a)); }
  sun.target.position.set(fx, 0, fz);
}
const $ = id => document.getElementById(id);
function setText(id, html, op = 1) { const e = $(id); if (e.innerHTML !== html) e.innerHTML = html; e.style.opacity = op; }
let pending = []; const meterIds = new Set(); let meterUsed = new Set();
function M(...a) { pending.push(a); }
function drawMeter(id, av, text, color, show = 1) { const p = toScreen(topP(av), camera); if (p.behind || p.x < 60 || p.x > 1020 || p.y < 140 || p.y > 1500) return; meter(id, '💬', text, { x: p.x - 60, y: p.y }, show, color); meterIds.add(id); meterUsed.add(id); }
const GREEN = '#2bd46b', RED = '#ff4a5a', GOLD = '#e8a820', BLUE = '#4a8ad8';
const fmt = n => Math.round(n).toLocaleString('en-US');
const HL = w => /hundred|words|word|twelve|three|add/i.test(w) ? '#7dffa8' : /grandpa|love|proud/i.test(w) ? '#ffd24a' : null;

window.renderAt = function (t) {
  T = t; pending = []; rings.forEach(r => r.material.opacity = 0); meterUsed = new Set(); ALL.forEach(a => a.visible = false); pup.visible = false; notePaper.visible = false; book.visible = false; rain.visible = false; tRain.visible = false; moths.forEach(m => m.visible = false);
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1]; curScene = sc; const lt = t - sc.start;
  let C = { cam: v3(0, 4, 14), look: v3(0, 2, 0), fov: 50 }, mood = 'day', fx = 0, fz = 0, big = '', bop = 0, bloomS = 0.3, lines = 0, linesAt = [540, 800], linesCol, flash = 0, st = null, life = 'town';
  switch (sc.id) {
    case 1: { // market lady burns her 100 words, then silence
      mood = 'day'; fx = -5; fz = -6; put(lady, -5.2, -5.2, 0.45); const k = clamp(lt / 3.2); const words = Math.max(0, Math.round(100 * (1 - E.in(k) * 0.7 - (k > 0.97 ? 1 : 0))));
      const out = t > 3.3; act(lady, out ? 'surprise' : 'grin', out ? addPose({ armLx: -0.4, armRx: -1.6, armRz: -0.2 }, take(t, 3.3)) : handTalk(t * 1.6, 1), 1.3); if (!out) setBlockFace(lady, faceFrame('grin', t, true, 5));
      put(folk[1], -3.4, -6.0, -0.9); act(folk[1], t > 3.3 ? 'grin' : 'flat', { armLx: -1.0, armLz: 0.3 });
      M('lady', lady, String(words), words > 30 ? GREEN : RED);
      C = seq(t, [[99, cu(lady, { ang: 0.25, d: 7.8, zoom: 0.18 })]]); break; }
    case 2: { mood = 'day'; fx = 0; fz = -8;
      folk.forEach((f, i) => { if (i < 4) { const pr = i >> 1, s = i % 2 ? 1 : -1; put(f, -4 + pr * 7 + s * 0.85, -3 - pr * 5, (s > 0 ? -Math.PI / 2 : Math.PI / 2) + (s > 0 ? 0.6 : -0.6)); act(f, i % 2 ? 'smile' : 'grin', handTalk(t + i * 0.7, i)); } });
      put(folk[4], 3, 2, 0.3); act(folk[4], 'smile', { armRx: -1.4, armRz: -0.1 }); notePaper.visible = true; notePaper.position.copy(folk[4].position).add(v3(0.25, 2.1, 0.55)); notePaper.rotation.y = 0.3;
      folk[5].visible = true;
      { const wd = (t * 1.2) % 40; const along = wd < 20 ? wd : 40 - wd; folk[5].position.set(-10 + along, 0, 2.4); folk[5].rotation.y = wd < 20 ? Math.PI / 2 : -Math.PI / 2; applyBlock(folk[5], walk(wd, 2.4 * 0.57)); setBlockFace(folk[5], faceFrame('smile', t, false, 25)); }
      const tDog = vs('dogs'); pup.visible = true; const barkK = t > tDog + 0.3 ? 1 : 0; pup.userData.update(t, v3(1.2, 0, 4.5), -0.3 + noise1(t, 2) * 0.2, 0, 'sit'); if (barkK) { const b = Math.max(0, Math.sin((t - tDog) * 9)); pup.children[1].rotation.x = -b * 0.4; pup.position.y = b * 0.06; }
      if (t > tDog + 0.4 && t < tDog + 1.6) { lines = 0.8; linesAt = [540, 1100]; }
      C = seq(t, [[vs('hands') + 2.0, u => SHOT.aerial(v3(0, 2, -10), u, { radius: 30, height: 24, angle: -0.6, sweep: 0.5, descend: 6, fov: 52 })], [tDog - 0.05, lin(v3(-1.0, 3.2, 6.5), v3(0.2, 3.0, 5.0), v3(-1.0, 2.2, -3), v3(0, 2.0, -4), 46)], [99, lin(v3(2.0, 1.5, 9.8), v3(1.8, 1.4, 9.2), v3(1.2, 1.0, 4.5), null, 40)]]); break; }
    case 3: { mood = 'day'; fx = 0; fz = 8;
      if (t < vs('notonce') - 0.05) { const d = travel(t, sc.start, 4.2, 6.5); put(theo, -1.2, 16 - d, Math.PI); const spd = clamp(Math.min(t - sc.start, sc.start + 4.2 - t) / 0.5); act(theo, 'smile', mixPose({}, walk(d, 2.4 * 0.46), spd));
        put(folk[3], -1.6, 6, 0.6); act(folk[3], 'smile', handTalk(t, 3)); M('theo', theo, '100', GREEN);
        C = seq(t, [[99, () => ({ cam: theo.position.clone().add(v3(1.6, 1.7, -5.4)).add(camBreath(T, 0.02)), look: theo.position.clone().add(v3(0, 1.7, 0)), fov: 46 })]]); }
      else { put(theo, -1.2, 1.5, 0.3); put(mom, -2.8, 1.0, 0.7); act(mom, 'smile', handTalk(t, 2)); act(theo, 'smile', { headX: Math.max(0, Math.sin((t - vs('notonce')) * 3)) * 0.15 }); M('theo', theo, '100', GREEN); M('mom', mom, '91', GREEN);
        C = seq(t, [[99, still(v3(-0.6, 2.4, 8.2), v3(-2.0, 1.9, 1.0), 44)]]); }
      break; }
    case 4: { mood = 'day'; fx = 3; fz = 10; put(theo, 2.4, 6.0, -0.2); const tr = turnTo(t, vs('rex') + 0.2, -0.2, 0.6); theo.rotation.y = tr.bodyYaw;
      const rIn = travel(t, sc.start, 1.2, 2.4); put(rex, 6.8 - rIn, 7.4, -1.2); const used = t > vs('rex') ? Math.min(7, Math.floor((t - vs('rex')) / 0.3)) : 0;
      act(rex, 'smug', addPose(t < sc.start + 1.2 ? walk(rIn, 1.2) : {}, mixPose({}, { armRx: -1.3, armRz: -0.35, bodyZ: 0.08 }, gestureW(t, vs('rex') + 0.2, 1.3))), 1.2);
      act(theo, t > vs('smiled') ? 'beam' : 'flat', { headY: tr.headY }); M('rex', rex, String(100 - used), used ? RED : GREEN); M('theo', theo, '100', GREEN);
      C = seq(t, [[vs('smiled') - 0.05, cu(rex, { ang: 0.2, d: 6.8, zoom: 0.12 })], [99, cu(theo, { ang: -0.2, d: 6.6, zoom: 0.18 })]]); break; }
    case 5: { mood = 'gpaDay'; fx = GX; fz = 0; life = 'gpa'; bloomS = 0.35;
      put(gpa, GX + 0.6, -2.3, 0, sitY(gpa, 1.12)); gpa.userData.P.legL.visible = gpa.userData.P.legR.visible = false;
      const tIn = travel(t, sc.start, 2.0, 2.6); const seated = t > sc.start + 2.3;
      if (!seated) { put(theo, GX - 3.2 + tIn * 0.7, -2.6 + tIn, faceTo(GX - 3.2, -2.6, GX - 1.4, -0.9)); act(theo, 'smile', walk(tIn, 2.4 * 0.46)); }
      else { put(theo, GX - 1.4, -0.9, Math.PI / 2 + 0.25, sitY(theo, 1.02)); }
      const taps = [vs('tap') + 1.4, vs('tap') + 2.6, vs('tap') + 2.85, vs('three') + 0.3, vs('three') + 0.55, vs('three') + 0.8];
      if (seated) act(theo, t > vs('three') ? 'beam' : 'smile', addPose(SIT, tapPose(t, taps), { armLx: -0.4 }));
      act(gpa, t > vs('three') + 0.9 ? 'beam' : 'smile', { bodyX: -0.3, armLx: -0.5, armRx: -0.6, headY: -0.35 }, 0.7);
      M('gpa', gpa, '100', GREEN); theo.updateMatrixWorld(true); ripples(t, taps, theo);
      C = seq(t, [[vs('tap') - 0.05, still(v3(GX - 0.4, 3.0, 5.6), v3(GX - 0.2, 1.6, -1.6), 48)], [vs('three') - 0.05, still(v3(GX - 0.3, 2.5, 3.4), v3(GX - 0.4, 1.5, -1.2), 44)], [99, cu(gpa, { ang: -0.55, d: 6.4, zoom: 0.12 })]]); break; }
    case 6: { mood = 'theoNight'; fx = TX; fz = 0; life = 'theo'; tRain.visible = true; tRain.userData.update(t, TX - 5.0, 0); flash = Math.max(0, 1 - Math.abs(t - (vs('doctor') + 2.2)) / 0.12) * 0.7;
      put(theo, TX - 1.3, -0.2, -Math.PI / 2 + 0.7); act(theo, 'sad', { headX: 0.2, armLx: -0.3 }, 0.6);
      put(mom, TX + 2.4, -2.6, -0.9); act(mom, 'sad', { armRx: -1.3, armRz: 0.5, headX: 0.25 }, 0.6);
      C = seq(t, [[vs('doctor') + 2.4, still(v3(TX + 0.5, 2.6, 5.2), v3(TX - 0.3, 1.8, -1.0), 44)], [99, cu(theo, { ang: 0.9, d: 7.0, zoom: 0.2 })]]); break; }
    case 7: { mood = 'theoNight'; fx = TX; fz = 0; life = 'theo'; tRain.visible = true; tRain.userData.update(t, TX - 5.0, 0); bloomS = 0.4;
      const pull = clamp((t - vs('secret') - 0.4) / 1.0); put(theo, TX + 1.0, 0.9, Math.PI + 0.5); act(theo, t > vs('addup') ? 'surprise' : 'stern', addPose({ bodyX: 0.4, armLx: -1.2, armRx: -1.2, legL: -0.8, legR: -0.8, hipY: -0.25 }, t > vs('addup') + 0.2 ? take(t, vs('addup') + 0.2, 0.6) : {}));
      book.visible = true; book.position.set(TX + 0.72, lerp(0.3, 1.25, E.out(pull)), lerp(-1.2, -0.2, E.out(pull))); book.rotation.set(Math.PI / 2 * 0 - 0.05, 0.2, 0);
      const k = clamp((t - vs('addup') - 0.2) / 1.6); const n = t < vs('addup') + 0.2 ? 100 : 100 + (36500 - 100) * E.out(k);
      if (t > vs('dont') - 0.05) { M('theo', theo, fmt(n), k > 0 ? GOLD : GREEN); } if (k > 0.98) st = ['36,500', 'WORDS SAVED', vs('addup') + 1.8];
      if (k > 0 && k < 1) { lines = 1; linesAt = [540, 520]; linesCol = 'rgba(255,230,140,0.85)'; }
      C = seq(t, [[vs('dont') - 0.05, still(v3(TX - 1.4, 2.4, -1.8), v3(TX + 0.8, 1.2, 0.5), 46)], [vs('addup') - 0.05, lin(v3(TX + 0.75, 2.5, -1.6), v3(TX + 0.75, 2.2, -1.25), v3(TX + 0.72, 1.25, -0.1), null, 36)], [99, cu(theo, { ang: 0.2, d: 7.4, zoom: 0.15 })]]); break; }
    case 8: { mood = 'night'; fx = 0; fz = 0; life = 'night'; rain.visible = true; rain.userData.update(t, camera.position.x, camera.position.z - 6); moths.forEach(m => m.visible = true); flash = Math.max(0, 1 - Math.abs(t - (sc.start + 3.4)) / 0.1) * 0.8;
      const d = (t - sc.start) * 5.2; put(theo, -1.5 + d * 0.15, 10 - d, Math.PI - 0.12); act(theo, 'stern', run(d, 2.4 * 0.46 * 1.4), 0.4);
      M('theo', theo, '36,500', GOLD);
      C = seq(t, [[sc.start + 2.6, u => SHOT.action(theo.position.clone(), v3(0.12, 0, -1).normalize(), t, { front: true, dist: 3.6, height: 1.5, lookY: 1.4, shake: 0.06, fov: 54 })], [99, lin(v3(4, 1.0, -9), v3(3.6, 1.2, -10), v3(0, 1.8, -2), v3(0, 3, -12), 52)]]); break; }
    case 9: { const nk = clamp(lt / (sc.end - sc.start)); mood = 'gpaNight'; fx = GX; fz = 0; life = 'gpa'; bloomS = 0.4;
      put(gpa, GX + 0.6, -2.3, 0, sitY(gpa, 1.12)); gpa.userData.P.legL.visible = gpa.userData.P.legR.visible = false;
      const burst = clamp((t - sc.start) / 0.8); const seated = t > vs('allnight') - 0.1;
      if (!seated) { put(theo, lerp(GX - 3.2, GX - 1.6, E.out(burst)), lerp(-3.2, -0.6, E.out(burst)), 0.9); act(theo, 'beam', mixPose({}, { armLx: -1.0, armRx: -1.0, armLz: -0.4, armRz: 0.4 }, gestureW(t, vs('itsme') + 0.6, 1.2))); }
      else { put(theo, GX - 1.4, -0.9, Math.PI / 2 + 0.25, sitY(theo, 1.02)); const g = ((Math.floor((t - vs('allnight')) / 1.6) % 3) + 3) % 3; const big = [{ armLz: 1.4, armRz: -1.4, armLx: -0.4, armRx: -0.4 }, { armRx: -2.6, armRz: -0.2, headX: -0.3 }, { armLx: -1.2, armRx: -1.2, armLz: -0.6, armRz: 0.6 }][g];
        act(theo, g === 1 ? 'grin' : 'beam', addPose(SIT, mixPose({}, big, gestureW(t, vs('allnight') + Math.floor((t - vs('allnight')) / 1.6) * 1.6, 0.9, 0.3, 0.35))), 1.2); }
      const laugh = t > vs('allnight') ? Math.max(0, Math.sin(t * 9)) * 0.05 : 0;
      act(gpa, t < vs('itsme') + 1.0 ? 'sad' : t < vs('itsme') + 1.5 ? 'surprise' : 'beam', addPose({ bodyX: -0.3, armLx: -0.5, armRx: -0.6, headY: -0.35, hipY: laugh }, take(t, vs('itsme') + 1.0, 0.6)), 0.7);
      const n = t < vs('allnight') ? 36500 - (t > vs('itsme') ? Math.floor((t - vs('itsme')) * 4) : 0) : lerp(36480, 12, E.inOut((t - vs('allnight')) / (sc.end - vs('allnight'))));
      M('theo', theo, fmt(n), GOLD); gWin.forEach(m => m.color.lerpColors(new THREE.Color(0x1a2a5a), new THREE.Color(0x6a7ab0), E.inOut(nk)));
      C = seq(t, [[vs('allnight') - 0.05, still(v3(GX + 1.2, 2.8, 5.4), v3(GX - 0.8, 1.7, -1.0), 46)], [vs('everything') - 0.05, cu(theo, { ang: -0.5, d: 7.2, zoom: 0.1 })], [vs('everything') + 1.4, cu(gpa, { ang: -0.55, d: 6.6, zoom: 0.1 })], [99, still(v3(GX + 2.6, 2.6, 3.4), v3(GX - 0.6, 1.6, -1.2), 44)]]); break; }
    case 10: { mood = 'gpaDawn'; fx = GX; fz = 0; life = 'gpa'; bloomS = 0.4;
      put(gpa, GX + 0.6, -2.3, 0, sitY(gpa, 1.12)); gpa.userData.P.legL.visible = gpa.userData.P.legR.visible = false; put(theo, GX - 1.4, -0.9, Math.PI / 2 + 0.25, sitY(theo, 1.02));
      const said = Math.min(3, Math.max(0, Math.floor((t - vs('proud')) / 0.42))); const taps = [vs('oldway') + 1.9, vs('oldway') + 2.15, vs('oldway') + 2.4];
      act(gpa, t > ve('proud') + 0.6 ? 'grin' : 'smile', { bodyX: -0.3, armLx: -0.5, armRx: -0.6, headY: -0.35 }, 0.6);
      act(theo, t > vs('proud') + 0.5 ? (t > vs('oldway') + 1.6 ? 'smile' : 'sad') : 'smile', addPose(SIT, tapPose(t, taps), { armLx: -0.4, headX: 0.12 }), 0.7);
      M('gpa', gpa, String(3 - said), 3 - said ? GOLD : RED); M('theo', theo, '12', GREEN); theo.updateMatrixWorld(true); ripples(t, taps, theo);
      C = seq(t, [[vs('proud') - 0.05, still(v3(GX + 1.4, 2.6, 4.6), v3(GX - 0.4, 1.7, -1.4), 44)], [vs('oldway') + 1.5, cu(gpa, { ang: -0.55, d: 6.4, zoom: 0.14 })], [99, still(v3(GX - 0.3, 2.5, 3.4), v3(GX - 0.4, 1.5, -1.2), 44)]]); break; }
    case 11: { mood = 'gold'; fx = 0; fz = -10; bloomS = 0.25;
      folk.slice(0, 4).forEach((f, i) => { put(f, -6 + i * 4, -6 + (i % 2) * 3, 0.2); act(f, 'smile', handTalk(t + i, i)); });
      C = seq(t, [[99, u => SHOT.aerial(v3(0, 6, -14), u, { radius: 30, height: 16, angle: -0.2, sweep: 0.3, descend: 3, fov: 50 })]]);
      if (lt > 0.3) { big = 'Who would you<br><span style="color:#ffd24a">save your words</span><br>for?'; bop = clamp((lt - 0.3) / 0.35); } break; }
  }
  setMood(mood, fx, fz);
  updateAll(life === 'night' ? LIFE.night : life === 'gpa' ? LIFE.gpa : life === 'theo' ? LIFE.theo : LIFE.town, t);
  smokes.forEach(s => s.visible = life === 'town'); flock.visible = leafFall.visible = sunMotes.visible = life === 'town'; clouds.position.x = (t * 0.4) % 30;
  frontFill.intensity = mood.startsWith('gpa') || mood === 'theoNight' ? 0.7 : 1.0; frontFill.position.copy(C.cam).add(v3(0, 3, 0)); frontFill.target.position.copy(C.look);
  if (camera.fov !== C.fov) { camera.fov = C.fov; camera.updateProjectionMatrix(); }
  camera.position.copy(C.cam); camera.lookAt(C.look); camera.updateMatrixWorld(); bloom.strength = bloomS;
  composer.render();
  pending.forEach(a => drawMeter(...a)); for (const id of meterIds) if (!meterUsed.has(id)) meter(id, '', '', { x: -999, y: -999 }, 0);
  const tn = $('tint'); tn.style.background = '#e8f0ff'; tn.style.mixBlendMode = 'normal'; tn.style.opacity = flash;
  speedLines(linesAt[0], linesAt[1], lines, t, linesCol); stamp(st && st[0], st && st[1], st ? st[2] : 0, t, 2.0);
  const cap = sc.id === 11 && lt > 0.3 ? null : TL.captions.find(c => t >= c.start && t < c.end + 0.05);
  popWord(cap ? cap.text : '', cap ? cap.start : 0, t, cap ? (HL(cap.text) || (cap.spk === 'N' ? null : '#ffffff')) : null);
  setText('big', big, bop); return true;
};
window.DURATION = TL.duration; window.READY = true;

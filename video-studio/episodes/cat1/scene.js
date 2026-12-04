// cat1 — 1:1 remake of the "Black Cat Clapping" meme (AI black cat with human hands claps, grins, opens its arms, thumbs up, then turns
// back into a normal cat: paw at the mouth, looks around, reaches out to the side). 6.35 s, SILENT — the user adds the TikTok sound.
// Our style: a standing BLOCK cat (avatars_block animal:'cat'), human hands with fingers, human grin (pigeon_kit lips), own background
// (a sunny kitchen with a full food bowl — the meme's "thank you for the food"). Timing measured at 8 fps on the reference:
//   0–0.37 clap · 0.37–0.8 arms open · 0.8–1.3 clap · 1.3–1.6 open · 1.6–2.05 clap · 2.05–2.4 thumbs up · 2.4–4.95 normal cat, paw at mouth,
//   looks around · 4.95–6.35 turns 3/4 and reaches an arm out to the side.
// Skills: creature-craft (pet_kit/pigeon lips), dance-rig phases(), interiors (buildRoom kitchen), fine-details, cinematic-lens (phone look).
import * as THREE from 'three';
import { setupStage } from '../../shared/story_kit.js';
import { makeBlockAvatar, setBlockFace, poseBlock } from '../../shared/avatars_block.js';
import { buildRoom } from '../../shared/room_kit.js';
import { lips } from '../../shared/pigeon_kit.js';
import { addLens } from '../../shared/lens_kit.js';
import { rimShade } from '../../shared/light_kit.js';
import { phases, mixPose } from '../../shared/rig_kit.js';
const DUR = 6.35;
const stage = await setupStage({ vo: {}, duration: DUR }, { far: 80, mood: 'bright', shadowSize: 5, punch: 0.4 }); const { scene, camera, composer, rig } = stage;
const lens = addLens(stage);
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (a, b, t) => { const k = clamp((t - a) / (b - a)); return k * k * (3 - 2 * k); };
const M = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.8, ...o });
// ---------- kitchen ----------
const room = buildRoom('kitchen', { w: 10, d: 8, h: 4.4, seed: 3, wall: 0xf2e4c8 }); scene.add(room.group);
room.group.children.forEach(o => { const p = o.position; if (Math.abs(p.x) < 0.01 && Math.abs(p.z - 0.5) < 0.01) o.visible = false; if (Math.abs(Math.abs(p.x) - 1.6) < 0.01 && Math.abs(p.z - 0.5) < 0.01) o.visible = false; });
const bowl = new THREE.Group(); { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.26, 0.2, 0.12, 24), M(0xd84a6a, { roughness: 0.35 })); b.position.y = 0.06; bowl.add(b);
  for (let i = 0; i < 40; i++) { const k = new THREE.Mesh(new THREE.SphereGeometry(0.035, 6, 5), M(0x8a5a32)); const a = i * 2.4, r = Math.sqrt(i / 40) * 0.2; k.position.set(Math.cos(a) * r, 0.13 + (i % 3) * 0.015, Math.sin(a) * r); bowl.add(k); } }
bowl.position.set(0.55, 0, 0.55); scene.add(bowl);
const sun = new THREE.PointLight(0xfff0d0, 6, 10, 1.4); sun.position.set(-2.5, 3.2, 2.5); scene.add(sun);
// ---------- the block cat ----------
const FUR = 0x4a4448;   // pure black blocks read as a hole (creature-craft: dark coats ≥ 0x3a…); grade keeps it a black cat
const cat = makeBlockAvatar({ seed: 31, scale: 0.36, skin: FUR, animal: { kind: 'cat', inner: 0xd08a8a, light: 0x3a3436 }, shirt: 'tee', color: FUR, sleeve: FUR, pants: FUR, shoes: FUR, sole: FUR, elbows: true, face: {} });
scene.add(cat); rimShade(cat); const P = cat.userData.P;
// v2 (user: "more details, not fully 1:1"): cat proportions — short hind legs, round fluffy belly, fur texture, whiskers, a real tail
const LEG = 0.5; P.legL.scale.y = P.legR.scale.y = LEG;
const furTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d'); g.fillStyle = '#4a4448'; g.fillRect(0, 0, 256, 256); for (let i = 0; i < 5000; i++) { const x = Math.random() * 256, y = Math.random() * 256; g.strokeStyle = Math.random() < 0.5 ? 'rgba(20,18,20,.55)' : 'rgba(120,112,118,.35)'; g.lineWidth = 1; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (Math.random() - 0.5) * 3, y + 4 + Math.random() * 5); g.stroke(); } const t = new THREE.CanvasTexture(g.canvas); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(2, 2); return t; })();
cat.traverse(o => { if (!o.isMesh) return; const ms = Array.isArray(o.material) ? o.material : [o.material]; ms.forEach(m => { if (m && m.color && !m.map && Math.abs(m.color.getHex() - FUR) < 0x030303) { m.map = furTex; m.color.set(0xffffff); m.needsUpdate = true; } }); });
const bellyM = new THREE.MeshStandardMaterial({ map: furTex, roughness: 0.95 });
const belly = new THREE.Mesh(new THREE.SphereGeometry(1.15, 28, 20), bellyM); belly.scale.set(0.98, 1.05, 0.55); belly.position.set(0, 0.6, 0.06); P.body.add(belly);
for (const s2 of [-1, 1]) for (let k = 0; k < 3; k++) { const w = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.004, 0.75, 4), new THREE.MeshBasicMaterial({ color: 0xe8e8e8 })); w.rotation.z = Math.PI / 2 + s2 * (k - 1) * 0.18; w.position.set(s2 * 0.62, -0.22 + (k - 1) * 0.06, 0.66); P.head.add(w); }
const tail = new THREE.Group(); tail.position.set(0, 0.2, -0.55); P.body.add(tail); const tailSeg = []; { let par = tail; for (let i = 0; i < 6; i++) { const g2 = new THREE.Group(); g2.position.y = i ? 0.42 : 0; par.add(g2); const m = new THREE.Mesh(new THREE.CapsuleGeometry(0.14 - i * 0.012, 0.32, 6, 10), bellyM); m.position.y = 0.21; g2.add(m); tailSeg.push(g2); par = g2; } } tail.rotation.x = -2.2;
[P.legL, P.legR].forEach(Lg => Lg.traverse(o => { if (o.isMesh && o.geometry.parameters && Math.abs((o.geometry.parameters.height ?? 0) - 0.035) < 0.001) o.visible = false; }));   
// human hands (fur-coloured, with fingers + thumb) at the end of each forearm
const furM = M(FUR, { roughness: 0.85 }); const hands = {};
for (const sd of ['L', 'R']) { const s = sd === 'L' ? -1 : 1, g = new THREE.Group(); g.position.set(0, -1.0, 0.05); P['elbow' + sd].add(g);
  const palm = new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.62, 0.3), furM); palm.position.y = -0.25; g.add(palm);
  const fingers = [0, 1, 2, 3].map(i => { const f = new THREE.Mesh(new THREE.BoxGeometry(0.14, 0.42, 0.17), furM); f.position.set(-0.24 + i * 0.16, -0.72, 0); g.add(f); return f; });
  const thumb = new THREE.Group(); thumb.position.set(-s * 0.34, -0.2, 0.1); g.add(thumb); const tm = new THREE.Mesh(new THREE.BoxGeometry(0.15, 0.4, 0.16), furM); tm.position.y = -0.18; thumb.add(tm);
  hands[sd] = { g, fingers, thumb }; }
// human grin with teeth on the muzzle
const L = lips({ scale: 1.9, color: 0x6a4040 }); L.group.position.set(0, -0.32, 0.74); L.group.userData.y0 = -0.32; P.head.add(L.group);
// big yellow cat eyes with slit pupils (the face-decal eyes were invisible on dark fur)
const eyes = [-1, 1].map(s => { const e = new THREE.Group(); e.position.set(s * 0.27, 0.12, 0.6); P.head.add(e); const ball = new THREE.Mesh(new THREE.SphereGeometry(0.15, 20, 14), new THREE.MeshPhysicalMaterial({ color: 0xf2c23a, roughness: 0.15, clearcoat: 1, emissive: 0x4a3000, emissiveIntensity: 0.3 })); ball.scale.z = 0.45; e.add(ball);
  const slit = new THREE.Mesh(new THREE.SphereGeometry(0.15, 16, 12), new THREE.MeshBasicMaterial({ color: 0x0a0806 })); slit.scale.set(0.22, 0.85, 0.47); slit.position.z = 0.01; e.add(slit); return { e, slit }; });
// ---------- choreography ----------
const CLAP = t => { const c = Math.abs(Math.sin(t * Math.PI * 3.6)); return { armLx: -0.62, armRx: -0.62, armLz: 0.22 + c * 0.16, armRz: -0.22 - c * 0.16, elbowLx: -0.95, elbowRx: -0.95, elbowLz: 0.55 + c * 0.25, elbowRz: -0.55 - c * 0.25 }; };
// reference: the screen-LEFT arm (armL) opens wide with a spread hand, the screen-right arm stays bent up by the shoulder
const OPEN = t => ({ armLx: -0.35, armLz: -1.25, elbowLz: -0.15, armRx: -0.45, armRz: 0.45, elbowRx: -1.95, elbowRz: 0.2, headZ: 0.08 });
const WAVE = t => ({ armLx: -0.2, armLz: -2.25, elbowLz: -0.5 + Math.sin(t * 14) * 0.25, armRx: -0.7, armRz: -0.3, elbowRx: -1.3, headZ: 0.1 });
// hunched forward, eyes up, screen-right paw over the mouth, the other paw low in front
const THINK = t => ({ bodyX: 0.32, headX: -0.18 + Math.sin(t * 2.2) * 0.04, headY: Math.sin(t * 1.4) * 0.3, armRx: -1.25, armRz: -0.42, elbowRx: -2.05, elbowRz: -0.5, armLx: -0.55, armLz: 0.15, elbowLx: -0.9, elbowLz: 0.35 });
// (user 2026-12-04: "give the viewers the hand, not to the left") — faces the camera and holds the right paw out INTO the lens like a
// handshake, with a small up-down shake; head looks up at the viewer
const REACH = t => ({ bodyX: 0.18, armRx: -1.9 + Math.sin(t * 9) * 0.08, armRz: -0.25, elbowRx: 0, armLx: -0.3, armLz: 0.12, elbowLx: -0.6, headX: -0.18, headY: 0, headZ: 0.06 });
window.renderAt = function (t) {
  const w = phases(t, [[0, 0.37, 'clap'], [0.37, 0.8, 'open'], [0.8, 1.3, 'clap'], [1.3, 1.6, 'open'], [1.6, 2.05, 'clap'], [2.05, 2.4, 'wave'], [2.4, 4.95, 'think'], [4.95, 9, 'reach']], 0.08);
  const p = mixPose(w, { clap: CLAP(t), open: OPEN(t), wave: WAVE(t), think: THINK(t), reach: REACH(t) });
  const bob = Math.sin(t * 7) * 0.02 * (t < 2.4 ? 1 : 0.4);
  cat.position.set(0, bob - (1 - LEG) * 2.0 * 0.36, 0); cat.rotation.set(0, 0, 0); poseBlock(cat, { ...p, bodyX: -0.05 + (p.bodyX || 0), legL: -0.25, legR: -0.25 });
  tailSeg.forEach((g2, i) => { g2.rotation.z = Math.sin(t * 2.6 - i * 0.6) * 0.18; g2.rotation.x = 0.12; });
  const thumbsK = 0, spread = (w.open || 0) + (w.wave || 0) + (w.reach || 0); for (const sd of ['L', 'R']) { const h = hands[sd]; h.thumb.rotation.z = (sd === 'L' ? 1 : -1) * (0.3 + thumbsK * 2.6); h.fingers.forEach((f, i) => { f.scale.y = 1 - (w.think || 0) * 0.3; f.rotation.z = (i - 1.5) * 0.22 * spread; }); }
  const grin = t < 2.38; L.group.visible = grin; L.set(0.62 + Math.abs(Math.sin(t * 6)) * 0.06, 0.9, 1);
  setBlockFace(cat, grin ? 'beam' : t > 4.95 ? 'surprise' : 'flat');
  eyes.forEach(o => { o.slit.scale.x = grin ? 0.16 : t > 4.95 ? 0.5 : 0.28; o.e.scale.y = grin ? 0.7 : 1; });   
  if (P.tail) P.tail.rotation.y = Math.sin(t * 3) * 0.4;
  // phone camera from a person's height, looking down at the cat (like the reference)
  const cam = V(0.05 + Math.sin(t * 0.7) * 0.02, 3.1, 4.1), look = V(0, 0.85, 0); camera.fov = 49; camera.updateProjectionMatrix(); camera.position.copy(cam); camera.lookAt(look);
  rig.update(camera, look, 'bright'); lens.set({ focusOn: look, aperture: 0.0015, maxblur: 0.006, grain: 0.03, ca: 0.15, t });
  composer.render();
};
window.DURATION = DUR; window.READY = true;

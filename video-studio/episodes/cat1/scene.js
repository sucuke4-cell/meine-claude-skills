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
[P.legL, P.legR].forEach(Lg => Lg.traverse(o => { if (o.isMesh && o.geometry.parameters && Math.abs((o.geometry.parameters.height ?? 0) - 0.035) < 0.001) o.visible = false; }));   
// human hands (fur-coloured, with fingers + thumb) at the end of each forearm
const furM = M(FUR, { roughness: 0.85 }); const hands = {};
for (const sd of ['L', 'R']) { const s = sd === 'L' ? -1 : 1, g = new THREE.Group(); g.position.set(0, -1.0, 0.05); P['elbow' + sd].add(g);
  const palm = new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.62, 0.3), furM); palm.position.y = -0.25; g.add(palm);
  const fingers = [0, 1, 2, 3].map(i => { const f = new THREE.Mesh(new THREE.BoxGeometry(0.14, 0.42, 0.17), furM); f.position.set(-0.24 + i * 0.16, -0.72, 0); g.add(f); return f; });
  const thumb = new THREE.Group(); thumb.position.set(-s * 0.34, -0.2, 0.1); g.add(thumb); const tm = new THREE.Mesh(new THREE.BoxGeometry(0.15, 0.4, 0.16), furM); tm.position.y = -0.18; thumb.add(tm);
  hands[sd] = { g, fingers, thumb }; }
// human grin with teeth on the muzzle
const L = lips({ scale: 1.7, color: 0x8a4a4a }); L.group.position.set(0, -0.32, 0.7); L.group.userData.y0 = -0.32; P.head.add(L.group);
// big yellow cat eyes with slit pupils (the face-decal eyes were invisible on dark fur)
const eyes = [-1, 1].map(s => { const e = new THREE.Group(); e.position.set(s * 0.27, 0.12, 0.6); P.head.add(e); const ball = new THREE.Mesh(new THREE.SphereGeometry(0.15, 20, 14), new THREE.MeshPhysicalMaterial({ color: 0xf2c23a, roughness: 0.15, clearcoat: 1, emissive: 0x4a3000, emissiveIntensity: 0.3 })); ball.scale.z = 0.45; e.add(ball);
  const slit = new THREE.Mesh(new THREE.SphereGeometry(0.15, 16, 12), new THREE.MeshBasicMaterial({ color: 0x0a0806 })); slit.scale.set(0.22, 0.85, 0.47); slit.position.z = 0.01; e.add(slit); return { e, slit }; });
// ---------- choreography ----------
const CLAP = t => { const c = Math.abs(Math.sin(t * Math.PI * 3.6)); return { armLx: -0.62, armRx: -0.62, armLz: 0.22 + c * 0.16, armRz: -0.22 - c * 0.16, elbowLx: -0.95, elbowRx: -0.95, elbowLz: 0.55 + c * 0.25, elbowRz: -0.55 - c * 0.25 }; };
const OPEN = t => ({ armLx: -0.55, armRx: -0.55, armLz: -0.95, armRz: 0.95, elbowLx: -1.3, elbowRx: -1.3, elbowLz: -0.2, elbowRz: 0.2 });
const THUMBS = t => ({ armLx: -0.8, armRx: -0.8, armLz: -0.15, armRz: 0.15, elbowLx: -1.6, elbowRx: -1.6 });
const THINK = t => ({ armRx: -1.15, armRz: -0.35, elbowRx: -1.95, elbowRz: -0.45, armLx: -0.55, elbowLx: -1.4, armLz: 0.2, elbowLz: 0.3, headX: 0.12 + Math.sin(t * 2.2) * 0.05, headY: Math.sin(t * 1.4) * 0.35 });
const REACH = t => ({ armLx: -1.25, armLz: -0.55, elbowLx: -0.25, armRx: -0.5, elbowRx: -1.5, armRz: 0.2, headY: -0.25 });
window.renderAt = function (t) {
  const w = phases(t, [[0, 0.37, 'clap'], [0.37, 0.8, 'open'], [0.8, 1.3, 'clap'], [1.3, 1.6, 'open'], [1.6, 2.05, 'clap'], [2.05, 2.4, 'thumbs'], [2.4, 4.95, 'think'], [4.95, 9, 'reach']], 0.08);
  const p = mixPose(w, { clap: CLAP(t), open: OPEN(t), thumbs: THUMBS(t), think: THINK(t), reach: REACH(t) });
  const bob = Math.sin(t * 7) * 0.02 * (t < 2.4 ? 1 : 0.4);
  cat.position.set(0, bob, 0); cat.rotation.set(0, -sm(4.95, 5.6, t) * 0.65, 0); poseBlock(cat, { ...p, bodyX: -0.05 + (w.think || 0) * 0.12, legL: 0, legR: 0 });
  const thumbsK = w.thumbs || 0; for (const sd of ['L', 'R']) { const h = hands[sd]; h.thumb.rotation.z = (sd === 'L' ? 1 : -1) * (0.3 + thumbsK * 2.6); h.fingers.forEach(f => f.scale.y = 1 - thumbsK * 0.55 - (w.think || 0) * 0.3); }
  const grin = t < 2.38; L.group.visible = grin; L.set(0.5 + Math.abs(Math.sin(t * 6)) * 0.08, 0.7, 1);
  setBlockFace(cat, grin ? 'beam' : t > 4.95 ? 'surprise' : 'flat');
  eyes.forEach(o => { o.slit.scale.x = grin ? 0.16 : t > 4.95 ? 0.5 : 0.28; o.e.scale.y = grin ? 0.7 : 1; });   
  if (P.tail) P.tail.rotation.y = Math.sin(t * 3) * 0.4;
  // phone camera from a person's height, looking down at the cat (like the reference)
  const cam = V(0.05 + Math.sin(t * 0.7) * 0.02, 2.75, 4.3), look = V(0, 1.0, 0); camera.fov = 44; camera.updateProjectionMatrix(); camera.position.copy(cam); camera.lookAt(look);
  rig.update(camera, look, 'bright'); lens.set({ focusOn: look, aperture: 0.0015, maxblur: 0.006, grain: 0.03, ca: 0.15, t });
  composer.render();
};
window.DURATION = DUR; window.READY = true;

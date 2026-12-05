// bru1 — 1:1 remake of the "ay bru 😭😭😭" campus-debate TikTok in our BLOCK style (2026-12-05), SILENT (the user adds the TikTok sound
// from 0:00). Own characters only (the reference shows real people): a student in a sage-green hoodie, black glasses, a light-blue mask,
// backpack straps, messy dark hair, head bowed over a microphone on a stand; a crowd behind him outdoors.
// Layout like the reference: a 16:9-ish picture in the middle of the 9:16 frame with BLACK BARS top/bottom, a white caption box with a
// serif "ay bru 😭😭😭" sitting on the top edge of the picture. The TikTok end screen (16.8–21.1 s) is left out.
// Timeline (reference audio): 0–0.8 interviewer · 1.1–5.7 he talks ("no pain feeler guy") · 6.3 "okay" · 7.4–8.7 "take the mask off" ·
//   9.6–15.7 he talks ("I would argue the death…") · 16.0 "shut it down". Crowd: red-jersey guy on his phone (left, from 0), grey-haired man
//   leaves left at 0–0.6, curly-haired girl behind his left shoulder watching (smirks from ~13 s), girl in a brown cap walks in from the left
//   5.3–6.6, looks around, at ~11.6 pulls the cap down / hand at her face (laughing) until the end.
// Skills: dance-rig (timed phases), body-motion (talk beats, head bowed), acting (reactions behind), cinematic-lens (shallow DOF on the
//   crowd, grain), fine-details (mask pleats, hoodie, mic), object-craft (mic + stand).
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { setupStage } from '../../shared/story_kit.js';
import { addLens } from '../../shared/lens_kit.js';
import { makeBlockAvatar, setBlockFace, poseBlock } from '../../shared/avatars_block.js';
import { rimShade } from '../../shared/light_kit.js';
const DUR = 16.8;
const stage = await setupStage({ vo: {}, duration: DUR }, { far: 200, mood: 'bright', shadowSize: 8, punch: 0.35 }); const { scene, camera, composer, rig } = stage;
const lens = addLens(stage);
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (a, b, t) => { const k = clamp((t - a) / (b - a)); return k * k * (3 - 2 * k); };
const M = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.75, ...o });
const rb = (w, h, d, r, m) => new THREE.Mesh(new RoundedBoxGeometry(w, h, d, 3, r), m);
const tex = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; };
// ---------- outdoor campus background: bright overcast sky, building + trees far behind (soft), paving ----------
scene.background = new THREE.Color(0xdfe6ee); scene.fog = new THREE.Fog(0xdfe6ee, 10, 40);
const ground = new THREE.Mesh(new THREE.PlaneGeometry(80, 80), M(0x9a9690)); ground.rotation.x = -Math.PI / 2; scene.add(ground);
const wall = new THREE.Mesh(new THREE.PlaneGeometry(40, 12), new THREE.MeshStandardMaterial({ map: tex(512, 160, (g, W, H) => { g.fillStyle = '#b8a890'; g.fillRect(0, 0, W, H); for (let x = 0; x < W; x += 48) { g.fillStyle = '#8a8a96'; g.fillRect(x + 10, 30, 26, 50); g.fillRect(x + 10, 100, 26, 50); } }) }));
wall.position.set(0, 6, -14); scene.add(wall);
// ---------- people ----------
const mk = (o) => { const a = makeBlockAvatar({ elbows: true, face: {}, ...o }); scene.add(a); rimShade(a); return a; };
const SAGE = 0x7c937a;
const hero = mk({ seed: 1001, scale: 0.4, skin: 0xf0d2b4, shirt: 'tee', color: SAGE, sleeve: SAGE, hands: SAGE, pants: 0x3a3a44, hair: { style: 'swoop', color: 0x2a1c14 }, glasses: 'square' });
const HP = hero.userData.P;
// hoodie: hood bunched behind the neck + drawstrings + a faint chest print; backpack straps
// hood bunched BEHIND the neck only (a full ring covered the face in the first stills): half torus opening to the front
const hood = new THREE.Mesh(new THREE.TorusGeometry(0.6, 0.24, 10, 24, Math.PI), M(SAGE, { roughness: 0.95 })); hood.rotation.set(Math.PI / 2 - 0.15, 0, Math.PI); hood.scale.set(1.08, 1, 0.75); hood.position.set(0, 2.02, -0.05); HP.body.add(hood);
for (const s of [-1, 1]) { const st = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.7, 6), M(0xe8e4dc)); st.position.set(s * 0.18, 1.55, 0.53); HP.body.add(st);
  const strap = rb(0.26, 2.1, 0.08, 0.03, M(0x1a1a1e, { roughness: 0.6 })); strap.position.set(s * 0.82, 1.05, 0.52); strap.rotation.z = s * 0.05; HP.body.add(strap);
  const logo = new THREE.Mesh(new THREE.PlaneGeometry(0.12, 0.08), new THREE.MeshBasicMaterial({ color: 0xe8e8e8 })); logo.position.set(s * 0.82, 1.7, 0.565); HP.body.add(logo); }
const print = new THREE.Mesh(new THREE.PlaneGeometry(0.6, 0.18), new THREE.MeshBasicMaterial({ transparent: true, map: tex(256, 80, (g, W, H) => { g.fillStyle = 'rgba(110,130,108,0.9)'; g.font = 'italic 46px Georgia'; g.fillText('Comfy', 50, 55); }) }));
print.position.set(0.35, 1.25, 0.505); HP.body.add(print);
// light-blue surgical mask with pleats + ear loops, over mouth and nose tip (sits a bit low)
const maskTex = tex(256, 128, (g, W, H) => { g.fillStyle = '#5aa8e0'; g.fillRect(0, 0, W, H); g.strokeStyle = 'rgba(30,80,140,0.35)'; g.lineWidth = 4; for (const y of [36, 64, 92]) { g.beginPath(); g.moveTo(0, y); g.lineTo(W, y); g.stroke(); }
  for (let i = 0; i < 500; i++) { g.fillStyle = 'rgba(255,255,255,0.25)'; g.fillRect(Math.random() * W, Math.random() * H, 2, 2); } g.strokeStyle = '#e8f2fa'; g.lineWidth = 6; g.strokeRect(3, 3, W - 6, H - 6); });
const mask = rb(0.98, 0.5, 0.14, 0.06, new THREE.MeshStandardMaterial({ map: maskTex, roughness: 0.9 })); mask.position.set(0, -0.27, 0.6); HP.head.add(mask);
for (const s of [-1, 1]) { const loop = new THREE.Mesh(new THREE.TorusGeometry(0.16, 0.015, 6, 16, Math.PI), M(0xe8f2fa)); loop.rotation.y = s * Math.PI / 2; loop.position.set(s * 0.62, -0.1, 0.35); HP.head.add(loop); }
// crowd
const redGuy = mk({ seed: 1002, scale: 0.45, skin: 0xb07a52, shirt: 'tee', color: 0xd8262e, sleeve: 0xd8262e, stripe: 0xf4f4f4, pants: 0x1a1a22, hair: { style: 'slick', color: 0x1a1210 } });
const greyMan = mk({ seed: 1003, scale: 0.42, skin: 0xe8c8a8, shirt: 'tee', color: 0xe8e4dc, sleeve: 0xe8e4dc, pants: 0x3a3a44, hair: { style: 'slick', color: 0xb0aaa4 }, beard: true });
const curly = mk({ seed: 1004, scale: 0.39, skin: 0x8a5a3a, shirt: 'puffer', color: 0xf0ece6, sleeve: 0xf0ece6, pants: 0x2a2a3a, hair: { style: 'long', color: 0x6a3a1e }, lashes: true });
const capGirl = mk({ seed: 1005, scale: 0.38, skin: 0xe0b890, shirt: 'jacket', color: 0x1e1e26, sleeve: 0x1e1e26, pants: 0x2a3a5a, hair: { style: 'long', color: 0x1a1210 }, hat: 'cap', hatColor: 0x6a4a3e, glasses: 'sunglasses', lashes: true });
const back = [0, 1, 2, 3, 4, 5].map(i => mk({ seed: 1010 + i, scale: 0.4 + (i % 3) * 0.02, skin: [0xc8946a, 0xf0d0b8, 0x8a5a3a, 0xe0b890, 0xc8946a, 0xf2d0b0][i], shirt: 'tee', color: [0x2a2a3a, 0x3a5a8a, 0x1a1a1a, 0x6a6a72, 0x8a2a2a, 0x2a3a2a][i], sleeve: [0x2a2a3a, 0x3a5a8a, 0x1a1a1a, 0x6a6a72, 0x8a2a2a, 0x2a3a2a][i], pants: 0x2a2a3a, hair: { style: ['slick', 'curly', 'swoop', 'pixie', 'slick', 'curly'][i], color: 0x1a1210 } }));
// raised back row (they stand on a step) so the top of the full 9:16 frame is faces, not empty wall (bars removed 2026-12-05)
const step = new THREE.Mesh(new THREE.BoxGeometry(8, 0.5, 1.6), M(0x8a8680)); step.position.set(0, 0.25, -3.4); scene.add(step);
const top = [0, 1, 2, 3, 4, 5, 6].map(i => mk({ seed: 1030 + i, scale: 0.4 + (i % 3) * 0.02, skin: [0xf2d0b0, 0x8a5a3a, 0xc8946a, 0xe0b890, 0x6a4a32, 0xf0d0b8, 0xc8946a][i], shirt: 'tee', color: [0xd8a83a, 0x2a2a3a, 0x8a3a5a, 0x3a6a4a, 0xe8e4dc, 0x3a3a8a, 0x5a5a5a][i], sleeve: [0xd8a83a, 0x2a2a3a, 0x8a3a5a, 0x3a6a4a, 0xe8e4dc, 0x3a3a8a, 0x5a5a5a][i], pants: 0x2a2a3a, hair: { style: ['curly', 'slick', 'long', 'swoop', 'pixie', 'bun', 'slick'][i], color: [0x1a1210, 0x1a1210, 0x6a3a1e, 0x2a1a10, 0x1a1210, 0xd8b060, 0x3a2a1a][i] }, hat: i === 4 ? 'beanie' : undefined, hatColor: 0x2a2a2a }));
const phone = rb(0.07, 0.14, 0.012, 0.01, M(0x111111, { roughness: 0.3 })); scene.add(phone);
// microphone on a stand, in front of him, head at mouth level, angled towards him
const mic = new THREE.Group(); { const steel = M(0x2a2a2e, { metalness: 0.7, roughness: 0.35 }); const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 1.7, 8), steel); pole.position.y = -0.85; mic.add(pole);
  const clip = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.06, 10), steel); clip.position.y = 0.0; mic.add(clip);
  const body = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.015, 0.16, 12), M(0x1a1a1a, { metalness: 0.4 })); body.position.y = 0.09; mic.add(body);
  const grill = new THREE.Mesh(new THREE.SphereGeometry(0.03, 14, 10), new THREE.MeshStandardMaterial({ color: 0x9a9aa0, metalness: 0.8, roughness: 0.35 })); grill.position.y = 0.19; grill.scale.y = 1.25; mic.add(grill); }
mic.position.set(0.2, 1.4, 0.45); mic.rotation.x = -0.35; scene.add(mic);
// ---------- layout overlays: black bars + caption box ----------
const ov = document.createElement('div'); ov.style.cssText = 'position:absolute;inset:0;pointer-events:none';
ov.innerHTML = '';   // black bars + caption box removed on request (user 2026-12-05) → full 9:16 picture

document.body.appendChild(ov);
const talking = t => (t > 1.1 && t < 5.7) || (t > 9.6 && t < 15.7);
const put = (a, x, z, ry = 0) => { a.position.set(x, 0, z); a.rotation.set(0, ry, 0); };
window.renderAt = function (t) {
  // hero: head bowed over the mic, tiny talk beats + a slow sway; the mask moves a little with the jaw
  const tk = talking(t) ? 1 : 0, beat = Math.abs(Math.sin(t * 7.3)) * tk;
  put(hero, 0, 0, Math.sin(t * 0.6) * 0.04);
  poseBlock(hero, { headX: 0.2 + beat * 0.05 + Math.sin(t * 1.3) * 0.02, headY: Math.sin(t * 0.9) * 0.06, headZ: 0.03, bodyX: 0.05, armLz: 0.05, armRz: -0.05, armLx: 0.05, armRx: 0.05 });
  setBlockFace(hero, (t * 0.31) % 1 < 0.04 ? 'blank~b' : 'blank'); mask.scale.y = 1 + beat * 0.05; mask.position.y = -0.27 - beat * 0.01;
  // red jersey guy: on his phone, left behind; partly covered by the cap girl later
  put(redGuy, -0.72, -1.6, 0.25); poseBlock(redGuy, { headX: 0.35, armRx: -1.0, elbowRx: -1.2, armRz: 0.2, armLx: -0.4 }); setBlockFace(redGuy, 'bored');
  redGuy.updateMatrixWorld(true); { const P = redGuy.userData.P; const h = new THREE.Vector3(0, -0.93, 0.2).applyMatrix4(P.elbowR.matrixWorld); phone.position.copy(h); phone.rotation.set(-0.6, 0.25, 0); }
  // grey-haired man leaves to the left
  const gm = sm(0, 0.7, t); greyMan.visible = t < 0.9; put(greyMan, -1.4 - gm * 0.9, -1.0, -0.6 - gm); poseBlock(greyMan, { legL: Math.sin(t * 9) * 0.4, legR: -Math.sin(t * 9) * 0.4, headY: 0.3 }); setBlockFace(greyMan, 'flat');
  // curly girl behind his left shoulder (screen right), watching; side-eye then smirk/laugh
  put(curly, 0.85, -1.15, -0.15); poseBlock(curly, { headY: -0.25 + Math.sin(t * 0.7) * 0.05, headX: 0.05, armLz: 0.1, armRz: -0.1 });
  setBlockFace(curly, t < 4 ? 'flat' : t < 12.8 ? 'sideeye' : 'grin');
  // cap girl: walks in from the left 5.3–6.6, looks around, looks at him, then pulls the cap down laughing (11.6 →)
  const walk = sm(5.3, 6.6, t); capGirl.visible = t > 5.2; put(capGirl, -2.0 + walk * 1.42, -0.7, 0.5 - walk * 0.25);
  const cover = sm(11.4, 12.0, t);
  poseBlock(capGirl, { legL: walk < 1 ? Math.sin(t * 8) * 0.4 : 0, legR: walk < 1 ? -Math.sin(t * 8) * 0.4 : 0, headY: t < 9.5 ? Math.sin(t * 1.4) * 0.5 : 0.35 * (1 - cover), headX: cover * 0.45,
    armRx: -2.3 * cover, elbowRx: -1.2 * cover, armRz: 0.25 * cover, armLz: 0.1 });
  setBlockFace(capGirl, t < 9.5 ? 'confused' : cover > 0.5 ? 'laugh' : 'surprise');
  // the people further back
  back.forEach((b, i) => { put(b, -1.8 + i * 0.75, -2.3 - (i % 2) * 0.6, (i % 2 ? -0.2 : 0.2)); poseBlock(b, { headX: i % 3 === 0 ? 0.3 : 0, headY: Math.sin(t * 0.5 + i) * 0.2, armRx: i % 3 === 0 ? -1.0 : 0, elbowRx: i % 3 === 0 ? -1.1 : 0 }); setBlockFace(b, ['flat', 'bored', 'surprise', 'flat', 'smug', 'bored'][i]); });
  top.forEach((b, i) => { b.position.set(-1.65 + i * 0.55, 0.5, -3.3 - (i % 2) * 0.25); b.rotation.set(0, (i - 3) * -0.06, 0); poseBlock(b, { headY: Math.sin(t * 0.6 + i * 1.7) * 0.25, headX: i % 3 === 1 ? 0.25 : 0, armRx: i % 3 === 1 ? -1.0 : 0, elbowRx: i % 3 === 1 ? -1.1 : 0 }); setBlockFace(b, ['flat', 'bored', 'surprise', 'smug', 'flat', 'grin', 'bored'][i]); });
  // static phone-camera framing (chest-up, slightly from the right), tiny handheld drift
  const cam = V(0.1 + Math.sin(t * 0.8) * 0.01, 1.8 + Math.sin(t * 1.1) * 0.006, 3.0), look = V(0.04, 1.7, 0); camera.fov = 36; camera.updateProjectionMatrix(); camera.position.copy(cam); camera.lookAt(look);
  rig.update(camera, look, 'bright'); lens.set({ focusOn: V(0, 1.75, 0.2), aperture: 0.003, maxblur: 0.009, grain: 0.03, ca: 0.15, t });
  composer.render();
};
window.DURATION = DUR; window.READY = true;

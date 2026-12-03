// side1 — 1:1 remake of the "From side ta side" duo lip-sync TikTok in our style (2026-12-03). Two OWN block characters (not the real
// creators): shoulder to shoulder in a selfie shot, one arm around the other, swaying side to side on the beat (≈125 BPM, first beat 0.13 s),
// lip-syncing, long-nail hand gestures. SILENT file — the user adds the original TikTok sound from 0:00.
// Timing from the reference (lyric captions + 2 fps contact sheet): 0–3.2 "From side to side" (sway, nail flicks; L hand to face at 2.5)
//   3.4–4.3 "Wait, hold on" (R raises a stop hand, L looks at R) · 4.4–6.0 "He is real fine" (L points at R, R poses) · 6.0–6.8 "She fine"
//   (R points back at L) · 7.4–9.7 "They make me wanna shake my body side to side" (big sway, both hands wave) · 10–13.5 repeat (sway, flicks).
// Skill pass: dance-rig beat helpers (beat/pump/phases) · lip-sync (mouth from the reference vocal loudness, voice.json) · body-motion
//   (head bobs, glances) · fine-details (braids, long nails, gold chains + rings, ceiling texture) · interiors (wall frames, curtain rod, LED light)
//   · cinematic-lens (phone grain, slight handheld shake). Nothing copied from the UI: no likes, no LIVE badge, no TikTok captions — only
//   the creator's top text "From side ta side".
import * as THREE from 'three';
import { setupStage } from '../../shared/story_kit.js';
import { makeBlockAvatar, setBlockFace, poseBlock } from '../../shared/avatars_block.js';
import { addLens } from '../../shared/lens_kit.js';
import { rimShade } from '../../shared/light_kit.js';
import { beat, pump, phases, mixPose } from '../../shared/rig_kit.js';
const VJ = await (await fetch('./voice.json')).json();
const DUR = 13.5, BPM = 125, B0 = 0.13;
const stage = await setupStage({ vo: {}, duration: DUR }, { far: 80, mood: 'bright', shadowSize: 6, punch: 0.25, vibrance: 0.2, contrast: 0.18 }); const { scene, camera, composer, rig } = stage;
if (stage.bloom) stage.bloom.strength = 0.18;
const lens = addLens(stage);
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k, sm = (a, b, t) => { const k = clamp((t - a) / (b - a)); return k * k * (3 - 2 * k); };
const hash = i => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const M = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.8, ...o });
function tex(w, h, draw) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }

// ---------- room: textured ceiling lit purple/green by an LED strip, greige walls, frames, curtain rod, sofa back ----------
const ceilT = tex(1024, 1024, (g, w, h) => { g.fillStyle = '#d8d0c4'; g.fillRect(0, 0, w, h); for (let i = 0; i < 26000; i++) { const k = hash(i * 3); g.fillStyle = `rgba(${k < 0.5 ? '90,80,70' : '255,255,255'},${0.05 + hash(i) * 0.08})`; g.fillRect(hash(i + 1) * w, hash(i * 7 + 2) * h, 2 + k * 3, 2 + k * 2); } });
ceilT.wrapS = ceilT.wrapT = THREE.RepeatWrapping; ceilT.repeat.set(2, 2);
const ceiling = new THREE.Mesh(new THREE.PlaneGeometry(14, 12), M(0xffffff, { map: ceilT, roughness: 0.95, emissive: 0x4a4238, emissiveMap: ceilT, emissiveIntensity: 0.55 })); ceiling.rotation.x = Math.PI / 2; ceiling.position.set(0, 3.3, -2); scene.add(ceiling);
const wallM = M(0x9a9480, { roughness: 0.95 }); const back = new THREE.Mesh(new THREE.PlaneGeometry(14, 4), wallM); back.position.set(0, 1.6, -4.2); scene.add(back);
for (const s of [-1, 1]) { const w = new THREE.Mesh(new THREE.PlaneGeometry(10, 4), wallM); w.rotation.y = -s * Math.PI / 2; w.position.set(s * 4.5, 1.6, -0.5); scene.add(w); }
const floor = new THREE.Mesh(new THREE.PlaneGeometry(14, 12), M(0x5a4a3a)); floor.rotation.x = -Math.PI / 2; floor.position.set(0, -0.4, -2); scene.add(floor);
const frames = [[-1.6, 1.9, 0x3a4a3a], [0.4, 2.0, 0xd8c8a8], [2.2, 1.8, 0x6a5a4a]].map(([x, y, c], i) => { const g = new THREE.Group(); const f = new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.9, 0.04), M(0x1a1a1a)); g.add(f);
  const pic = new THREE.Mesh(new THREE.PlaneGeometry(0.58, 0.78), M(c)); pic.position.z = 0.025; g.add(pic); g.position.set(x, y, -4.17); scene.add(g); return g; });
const rod = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 3.4, 8), M(0x1a1a1a, { metalness: 0.5 })); rod.rotation.z = Math.PI / 2; rod.position.set(-3.2, 3.0, -1.0); rod.rotation.y = 0.9; scene.add(rod);
const sofa = new THREE.Mesh(new THREE.BoxGeometry(4.6, 1.0, 0.8), M(0x5a4636, { roughness: 1 })); sofa.position.set(0, 0.75, -1.05); scene.add(sofa);
// LED light (the colour drift of the ceiling in the reference: purple ↔ green ↔ warm)
const ledA = new THREE.PointLight(0x9a6aff, 0, 9, 1.4), ledB = new THREE.PointLight(0x5aff9a, 0, 9, 1.4), warm = new THREE.PointLight(0xffd8a8, 5, 10, 1.4);
ledA.position.set(2.5, 3.0, -2.5); ledB.position.set(-2.5, 3.0, -2.5); warm.position.set(0, 2.2, 2.6); scene.add(ledA, ledB, warm);

// ---------- the two characters (own designs: caps, glasses, braids, gold, long nails) ----------
function braids(head, col, tip, seed) { const g = new THREE.Group(); const m = M(col, { roughness: 0.7 }), mt = M(tip, { roughness: 0.6 }); const list = [];
  for (let i = 0; i < 16; i++) { const a = -2.4 + i / 15 * 4.8; const p = new THREE.Group(); p.position.set(Math.sin(a) * 0.62, 0.25, Math.cos(a) * 0.55 - 0.08); g.add(p);
    if (Math.cos(a) > 0.55) continue;
    const L = 1.5 + hash(i + seed) * 0.5; const b = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.06, L, 6), m); b.position.y = -L / 2; p.add(b); const e = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.05, 0.35, 6), mt); e.position.y = -L + 0.1; p.add(e); list.push(p); }
  head.add(g); return list; }
function nails(av, side, ring) { const el = av.userData.P['elbow' + side]; const g = new THREE.Group(); g.position.set(0, -1.0, 0.0); el.add(g);
  const nm = M(0xf2c8c8, { roughness: 0.25 }), tipM = M(0xfff8f4, { roughness: 0.2 }), gold = M(0xe0b040, { metalness: 0.9, roughness: 0.25 });
  for (let i = 0; i < 4; i++) { const f = new THREE.Group(); f.position.set(-0.33 + i * 0.22, 0, 0.32); f.rotation.x = 0.25; f.rotation.z = (i - 1.5) * 0.12; g.add(f);
    const c = new THREE.Mesh(new THREE.ConeGeometry(0.075, 0.9, 8), nm); c.rotation.x = Math.PI; c.position.y = -0.45; c.scale.z = 0.45; f.add(c); const t2 = new THREE.Mesh(new THREE.ConeGeometry(0.03, 0.22, 6), tipM); t2.rotation.x = Math.PI; t2.position.y = -0.83; t2.scale.z = 0.5; f.add(t2); }
  if (ring) { const r = new THREE.Mesh(new THREE.TorusGeometry(0.13, 0.05, 8, 16), gold); r.position.set(0.1, -0.05, 0.35); r.rotation.x = Math.PI / 2; g.add(r); }
  return g; }
function pendant(av, size, sym) { const P = av.userData.P; const g = new THREE.Group(); const gold = M(0xe8b830, { metalness: 0.9, roughness: 0.22 });
  const disc = new THREE.Mesh(new THREE.CylinderGeometry(size, size, 0.08, 28), gold); disc.rotation.x = Math.PI / 2; g.add(disc);
  const t = new THREE.Mesh(new THREE.PlaneGeometry(size * 1.6, size * 1.6), new THREE.MeshStandardMaterial({ transparent: true, metalness: 0.6, roughness: 0.3, map: tex(128, 128, (c, W, H) => { c.fillStyle = '#7a5a10'; c.font = 'bold 96px Georgia'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(sym, W / 2, H / 2 + 6); }) }));
  t.position.z = 0.05; g.add(t); g.position.set(0, 1.05, 0.56); P.body.add(g); return g; }
const mk = (o) => { const a = makeBlockAvatar({ elbows: true, shoes: 0x2a2a2a, ...o }); scene.add(a); rimShade(a); return a; };
const L = mk({ seed: 201, scale: 0.42, skin: 0x7a4a30, shirt: 'tee', color: 0x8a6a52, sleeve: 0x8a6a52, stripe: 0x6a4a3a, pants: 0x2a2a2a, hat: 'cap', hatColor: 0x1a1a1e, glasses: 'square', chain: true, face: { beard: 0x1a1210 } });
const R = mk({ seed: 202, scale: 0.42, skin: 0x5a3422, shirt: 'tee', color: 0x7a2a3a, sleeve: 0x8a6a52, stripe: 0xe8c8a0, pants: 0x2a2a2a, hat: 'cap', hatColor: 0x1a1a1e, glasses: 'gold', chain: true, face: { mustache: 0x1a1210 } });
const brL = braids(L.userData.P.head, 0x2a1a14, 0x7a1a2a, 3), brR = braids(R.userData.P.head, 0x1a1210, 0x2a1a14, 9);
for (const [av, side, ring] of [[L, 'L', true], [L, 'R', false], [R, 'L', true], [R, 'R', true]]) nails(av, side, ring);
pendant(L, 0.22, '♛'); pendant(R, 0.28, '$');
for (const av of [L, R]) { const logo = new THREE.Mesh(new THREE.PlaneGeometry(0.38, 0.32), new THREE.MeshBasicMaterial({ transparent: true, map: tex(128, 110, (c, W, H) => { c.strokeStyle = '#f4f0e8'; c.lineWidth = 12; c.beginPath(); c.moveTo(30, 90); c.lineTo(64, 20); c.lineTo(98, 90); c.moveTo(44, 62); c.lineTo(84, 62); c.stroke(); }) }));
  const h = av.userData.P.head; logo.position.set(0.18, 0.92, 0.6); logo.rotation.x = -0.35; h.add(logo); }

// ---------- top text (the creator's own caption, TikTok "classic" white text) ----------
const top = document.createElement('div'); top.textContent = 'From side ta side';
top.style.cssText = "position:absolute;left:0;right:0;top:250px;text-align:center;color:#fff;font:600 58px 'Inter',Arial,sans-serif;text-shadow:0 2px 6px rgba(0,0,0,.45);z-index:5;"; document.body.appendChild(top);

// ---------- timing ----------
const LINES = [[0.0, 3.2], [3.4, 4.3], [4.4, 6.0], [6.0, 6.8], [7.4, 9.7], [10.0, 11.0], [11.9, 13.3]];
const singing = t => LINES.some(([a, b]) => t >= a && t < b);
const loud = t => { const i = Math.round(t * VJ.fps); let v = 0; for (let k = -1; k <= 1; k++) v += VJ.rms[i + k] || 0; return v / 3; };
const mouth = (base, t, k = 1) => { if (!singing(t)) return base; const v = loud(t) * k; return v > 0.55 ? base + '~a' : v > 0.3 ? base + '~e' : v > 0.15 ? base + '~o' : base; };
const shake = (t, a) => V(Math.sin(t * 7.3) * a + Math.sin(t * 13.1) * a * 0.4, Math.sin(t * 6.1 + 1) * a + Math.sin(t * 11.7) * a * 0.3, 0);
const addP = (...ps) => ps.reduce((o, p) => { for (const k in p) o[k] = (o[k] || 0) + p[k]; return o; }, {});
// gesture library (block arm angles; R = right arm of the avatar, x = forward/up, z = sideways)
// Block avatars: armR sits at +x = the screen RIGHT when the avatar faces the camera (not the anatomical right!).
// So L (screen left) hugs R with armR (towards the middle) and gestures with armL (by its face); R gestures with armL = the centre of the frame.
// G is written for the right arm; mir() turns it into the same move for armL (z mirrored).
const G = {
  flick: t => ({ armRx: -0.6, armRz: 0.05, elbowRx: -1.95, elbowRz: Math.sin(t * 15) * 0.3 }),       // nails flick in front of the chest
  face: t => ({ armRx: -1.0, armRz: -0.45, elbowRx: -2.3, elbowRz: -0.35 }),                         // hand up by the face, pinky out
  stop: t => ({ armRx: -0.9, armRz: 0.35, elbowRx: -1.7, elbowRz: 0.2 }),                            // "wait, hold on" — hand up, palm out
  across: t => ({ armRx: -0.75, armRz: -0.75, elbowRx: -0.9, elbowRz: -0.55 }),                        // point across the body to its LEFT (L → R)
  out: t => ({ armRx: -0.75, armRz: 0.6, elbowRx: -0.9, elbowRz: 0.45 }),                            // point out to its RIGHT (R → L)
  wave: t => ({ armRx: -0.7 + Math.sin(t * 6.5) * 0.25, armRz: 0.1, elbowRx: -1.8, elbowRz: Math.sin(t * 13) * 0.35 }),
  hugL: t => ({ armRx: -0.25, armRz: 1.45, elbowRz: 1.25 }),                                         // L's armR (middle) around R's shoulders
  restR: t => ({ armRx: -0.15, armRz: 0.05 }),
};
window.renderAt = function (t) {
  if (stage.style) stage.style.set('none', 0, t);
  const sway = Math.sin(Math.PI * (t - B0) * BPM / 60), bob = pump(t, BPM, B0, 2.2), big = sm(7.3, 7.6, t) * (1 - sm(9.6, 9.9, t));
  const amp = 0.06 + big * 0.07;
  // L's choreography blocks
  const wL = phases(t, [[0, 2.5, 'flick'], [2.5, 3.4, 'face'], [3.4, 4.4, 'flick'], [4.4, 6.0, 'point'], [6.0, 7.4, 'face'], [7.4, 9.7, 'wave'], [9.7, 11.5, 'flick'], [11.5, 13.5, 'face']], 0.14);
  const wR = phases(t, [[0, 3.3, 'flick'], [3.3, 4.4, 'stop'], [4.4, 6.0, 'face'], [6.0, 6.9, 'point'], [6.9, 7.4, 'flick'], [7.4, 9.7, 'wave'], [9.7, 13.5, 'flick']], 0.14);
  const mir = p => { const o = {}; for (const k in p) { const k2 = k.replace('armR', 'armL').replace('elbowR', 'elbowL'); o[k2] = k.endsWith('z') ? -p[k] : p[k]; } return o; };
  const pL = mir(mixPose(wL, { flick: G.flick(t + 0.4), face: G.face(t), point: G.across(t), wave: G.wave(t) }));
  const pR = mir(mixPose(wR, { flick: G.flick(t), stop: G.stop(t), face: G.face(t), point: G.out(t), wave: G.wave(t + 0.3) }));
  // body: sway on the beat (both the same way, R a little later), head bob, glances at each other on the lines about each other
  const lookLR = sm(3.4, 3.7, t) * (1 - sm(4.2, 4.5, t)) + sm(4.5, 4.8, t) * (1 - sm(5.8, 6.1, t)) * 0.7;   // L looks at R
  const lookRL = sm(6.0, 6.2, t) * (1 - sm(6.7, 7.0, t)) + sm(4.6, 4.9, t) * (1 - sm(5.9, 6.1, t)) * -0.3;  // R glances at L (and poses during "he is real fine")
  L.position.set(-0.6 + sway * amp * 0.6, -0.55, 0); L.rotation.set(0, 0.22, sway * amp * -0.9);
  R.position.set(0.6 + Math.sin(Math.PI * (t - B0 - 0.06) * BPM / 60) * amp * 0.6, -0.55, 0.05); R.rotation.set(0, -0.2, Math.sin(Math.PI * (t - B0 - 0.06) * BPM / 60) * amp * -0.9);
  poseBlock(L, addP(G.hugL(t), pL, { headX: -0.05 + bob * 0.07, headY: lookLR * 0.55, headZ: sway * 0.08 + lookLR * 0.08, bodyZ: 0 }));
  poseBlock(R, addP(G.restR(t), pR, { headX: -0.05 + pump(t, BPM, B0 + 0.06, 2.2) * 0.07, headY: -lookRL * 0.55 + sm(4.6, 4.9, t) * (1 - sm(5.9, 6.1, t)) * 0.15, headZ: sway * 0.08 }));
  setBlockFace(L, mouth(t > 4.4 && t < 6.0 ? 'smug' : t > 6.0 && t < 6.9 ? 'laugh' : 'grin', t, 1.0));
  setBlockFace(R, mouth(t > 4.4 && t < 6.0 ? 'smug' : t > 3.3 && t < 4.4 ? 'surprise' : 'beam', t, 0.85));
  [...brL, ...brR].forEach((b, i) => { b.rotation.z = -sway * 0.18 * (1 + big) + Math.sin(t * 3 + i) * 0.03; b.rotation.x = Math.sin(t * 2.3 + i * 0.7) * 0.05; });
  // LED colour drift like the reference ceiling (purple → green → purple)
  const c = 0.5 + 0.5 * Math.sin(t * 0.55 + 0.8); ledA.intensity = 14 * c + 3; ledB.intensity = 14 * (1 - c) + 3;
  // camera: front phone held low, looking up (ceiling fills the top third), handheld drift + a little push on the big sway
  const cam = V(0.05 + Math.sin(t * 0.4) * 0.05, 1.2, 3.3 - big * 0.18).add(shake(t, 0.012)); const look = V(0.0, 1.78, -1.6).add(shake(t + 5, 0.01));
  camera.fov = 62; camera.updateProjectionMatrix(); camera.position.copy(cam); camera.lookAt(look); camera.rotation.z += Math.sin(t * 0.8) * 0.015 + sway * 0.006;
  rig.update(camera, V(0, 1.6, 0), 'bright');
  lens.set({ focusOn: null, grain: 0.035, ca: 0.15, t });
  composer.render();
};
window.DURATION = DUR; window.READY = true;

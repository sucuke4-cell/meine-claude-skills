// hare1 — remake of the "Patrick the hare" meme in our style (own boy, own hare, no sound: the user adds the original TikTok sound).
// ONE handheld phone shot, timed to the boy's calls in the original sound (see PLAN.md). Nothing on screen: no captions, no badge, no watermark.
// Skill pass: creature-craft (new hare_kit.js) · interiors (sofa, blankets, curtains, window light) · fine-details (patterned blankets, cabbage)
//   · cinematic-lens (phone DOF, nose-on-lens blur, grain) · body-motion (boy laughs, leans, waves) · lip-sync (mouth on the call times) · acting (boy looks at hare/camera)
import * as THREE from 'three';
import { setupStage } from '../../shared/story_kit.js';
import { makeBlockAvatar, setBlockFace, poseBlock } from '../../shared/avatars_block.js';
import { hare } from '../../shared/hare_kit.js';
import { addLens } from '../../shared/lens_kit.js';
import { contactShadow } from '../../shared/world_kit.js';

const DUR = 32.0;
// boy's calls in the original sound (silencedetect −35 dB on the reference) → mouth open on exactly these
const CALLS = [[0.0, 1.07], [5.46, 6.19], [8.70, 9.90], [15.01, 16.28], [19.26, 20.30], [22.07, 23.72], [25.80, 27.40], [29.97, 31.95]];
const stage = await setupStage({ vo: {}, duration: DUR }, { far: 60, mood: 'bright', shadowSize: 2.2, punch: 0.3, vibrance: 0.12, contrast: 0.16 }); const { scene, camera, composer, rig } = stage;
camera.near = 0.004; camera.updateProjectionMatrix(); if (stage.bloom) stage.bloom.strength = 0.12;   // indoor phone video: no glow on the white tee / window rig.keySide = -1;
const lens = addLens(stage);
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k, sm = (a, b, t) => { const k = clamp((t - a) / (b - a)); return k * k * (3 - 2 * k); };
const rng = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
function tex(w, h, draw, rep = [1, 1]) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); t.anisotropy = 8; return t; }
const M = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.8, ...o });
function box(w, h, d, m, x, y, z, p = scene) { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); b.castShadow = b.receiveShadow = true; p.add(b); return b; }

// ---------- textures: floral throw (sofa back) + brown plaid throw (seat), like a real living-room sofa ----------
const floral = tex(1024, 1024, (g, w, h) => { const r = rng(7); g.fillStyle = '#e9dcc0'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 26; i++) { const x = r() * w, y = r() * h, s = 60 + r() * 70; g.save(); g.translate(x, y); g.rotate(r() * 6.3);
    for (let k = 0; k < 6; k++) { g.rotate(Math.PI / 3); g.fillStyle = k % 2 ? '#b99a7a' : '#a07a5a'; g.beginPath(); g.ellipse(s * 0.55, 0, s * 0.5, s * 0.2, 0, 0, 7); g.fill(); g.strokeStyle = '#6a4a34'; g.lineWidth = 3; g.stroke(); }
    g.fillStyle = '#5a3a2a'; g.beginPath(); g.arc(0, 0, s * 0.16, 0, 7); g.fill(); g.restore(); }
  for (let i = 0; i < 40; i++) { const x = r() * w, y = r() * h; g.strokeStyle = '#8a9a6a'; g.lineWidth = 5; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + 40, y - 30, x + 70, y + 10); g.stroke();
    g.fillStyle = '#c8b090'; g.beginPath(); g.ellipse(x + 40, y - 12, 22, 9, -0.5, 0, 7); g.fill(); }
  g.strokeStyle = 'rgba(90,60,40,.25)'; g.lineWidth = 2; for (let y = 0; y < h; y += 6) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); } }, [1.6, 0.8]);
const plaid = tex(512, 512, (g, w, h) => { g.fillStyle = '#3a2418'; g.fillRect(0, 0, w, h);
  const band = (x, wd, c, vert) => { g.fillStyle = c; vert ? g.fillRect(x, 0, wd, h) : g.fillRect(0, x, w, wd); };
  for (const vert of [false, true]) { band(40, 70, 'rgba(240,228,205,.9)', vert); band(60, 30, 'rgba(58,36,24,.9)', vert); band(170, 14, 'rgba(240,228,205,.9)', vert); band(300, 90, 'rgba(120,80,50,.7)', vert); band(330, 26, 'rgba(240,228,205,.85)', vert); band(440, 10, 'rgba(240,228,205,.9)', vert); }
  g.fillStyle = 'rgba(240,228,205,.9)'; for (let i = 0; i < 6; i++) { g.save(); g.translate(256 + (i % 3 - 1) * 150, 256 + (Math.floor(i / 3) - 0.5) * 220); g.rotate(Math.PI / 4); g.fillRect(-30, -30, 60, 60); g.fillStyle = '#3a2418'; g.fillRect(-16, -16, 32, 32); g.restore(); g.fillStyle = 'rgba(240,228,205,.9)'; }
  const r = rng(3); for (let i = 0; i < 9000; i++) { g.fillStyle = r() < 0.5 ? 'rgba(0,0,0,.12)' : 'rgba(255,255,255,.08)'; g.fillRect(r() * w, r() * h, 2, 2); } }, [2.4, 1.2]);
const sheer = tex(512, 512, (g, w, h) => { for (let x = 0; x < w; x++) { const k = 0.82 + 0.18 * Math.sin(x / w * Math.PI * 22) + 0.05 * Math.sin(x * 0.7); g.fillStyle = `rgba(255,255,255,${0.55 * k})`; g.fillRect(x, 0, 1, h); }
  g.strokeStyle = 'rgba(200,200,190,.35)'; for (let i = 0; i < 18; i++) { g.lineWidth = 1; g.beginPath(); g.moveTo(i * 30, 0); g.bezierCurveTo(i * 30 + 10, 120, i * 30 - 10, 300, i * 30 + 4, 512); g.stroke(); } });

// ---------- room ----------
const floor = new THREE.Mesh(new THREE.PlaneGeometry(8, 8), M(0x7a5236, { roughness: 0.6 })); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
const wall = new THREE.Mesh(new THREE.PlaneGeometry(8, 3.2), M(0xe6dccb)); wall.position.set(0, 1.6, -0.62); wall.receiveShadow = true; scene.add(wall);
// window behind the sofa (top-left of frame): bright daylight + sheer curtain + side drapes
const winLight = new THREE.Mesh(new THREE.PlaneGeometry(1.7, 1.4), new THREE.MeshBasicMaterial({ color: 0xffffff })); winLight.position.set(-0.55, 1.75, -0.61); scene.add(winLight);
const garden = new THREE.Mesh(new THREE.PlaneGeometry(1.7, 0.5), new THREE.MeshBasicMaterial({ color: 0xbcd8b0 })); garden.position.set(-0.55, 1.2, -0.605); scene.add(garden);
const curtain = new THREE.Mesh(new THREE.PlaneGeometry(2.6, 1.9, 40, 1), new THREE.MeshStandardMaterial({ map: sheer, transparent: true, color: 0xffffff, emissive: 0xfff6ea, emissiveIntensity: 0.22, roughness: 1, side: THREE.DoubleSide }));
{ const p = curtain.geometry.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, Math.sin(p.getX(i) * 14) * 0.025); p.needsUpdate = true; } curtain.position.set(-0.3, 1.6, -0.56); scene.add(curtain);
for (const x of [-1.75, 1.15]) { const d = new THREE.Mesh(new THREE.PlaneGeometry(0.7, 2.1, 20, 1), M(0x9a8268, { side: THREE.DoubleSide })); const p = d.geometry.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, Math.sin(p.getX(i) * 22) * 0.04); p.needsUpdate = true; d.position.set(x, 1.55, -0.54); scene.add(d); }
const wl = new THREE.PointLight(0xfff1dc, 2.2, 5, 1.4); wl.position.set(-0.5, 1.6, -0.2); scene.add(wl);
const fillFront = new THREE.PointLight(0xffffff, 0.9, 6, 1.2); fillFront.position.set(0.3, 1.2, 1.8); scene.add(fillFront);

// ---------- sofa with throws ----------
const sofa = new THREE.Group(); scene.add(sofa);
const floralM = M(0xffffff, { map: floral, roughness: 0.95 }), plaidM = M(0xffffff, { map: plaid, roughness: 0.95 }), frameM = M(0x4a2e20);
box(2.8, 0.36, 0.95, frameM, 0, 0.18, -0.1, sofa);
const seat = box(2.7, 0.1, 0.82, plaidM, 0, 0.41, -0.05, sofa);                              // seat top at y 0.46
{ const sp = seat.geometry.attributes.position; }   // flat plaid throw on the seat
const back = box(2.8, 0.62, 0.22, floralM, 0, 0.72, -0.47, sofa);
for (const x of [-1.45, 1.45]) box(0.2, 0.62, 0.95, floralM, x, 0.42, -0.1, sofa);
// soft folds where the throw hangs over the seat front
const drape = new THREE.Mesh(new THREE.PlaneGeometry(2.7, 0.36, 60, 1), plaidM); { const p = drape.geometry.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, Math.sin(p.getX(i) * 9) * 0.012); p.needsUpdate = true; }
drape.position.set(0, 0.28, 0.365); drape.castShadow = drape.receiveShadow = true; scene.add(drape);
const SEAT = 0.46;

// ---------- cabbage bowl + leaves ----------
const leafM = new THREE.MeshStandardMaterial({ map: tex(256, 256, (g, w, h) => { const gr = g.createRadialGradient(128, 200, 10, 128, 128, 150); gr.addColorStop(0, '#e8f4c0'); gr.addColorStop(1, '#6ab040'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
  g.strokeStyle = 'rgba(240,250,220,.9)'; g.lineWidth = 6; g.beginPath(); g.moveTo(128, 256); g.lineTo(128, 30); g.stroke(); g.lineWidth = 2; for (let i = 0; i < 8; i++) { g.beginPath(); g.moveTo(128, 220 - i * 24); g.lineTo(30 + (i % 2) * 196, 180 - i * 22); g.stroke(); } }), roughness: 0.55, side: THREE.DoubleSide });
function leaf(s = 1, seed = 1) { const geo = new THREE.CircleGeometry(0.06 * s, 24); const p = geo.attributes.position, r = rng(seed); for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i); p.setZ(i, Math.sin(x * 60 + r() * 2) * 0.006 * s + (x * x + y * y) * 4 * s); } p.needsUpdate = true; geo.computeVertexNormals();
  const m = new THREE.Mesh(geo, leafM); m.castShadow = true; return m; }
const bowl = new THREE.Group(); { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.11, 0.08, 32, 1, true), M(0x3ab04a, { roughness: 0.35, side: THREE.DoubleSide })); b.position.y = 0.04; bowl.add(b);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(0.16, 0.008, 8, 40), M(0x4ac05a, { roughness: 0.3 })); rim.rotation.x = Math.PI / 2; rim.position.y = 0.08; bowl.add(rim);
  for (let i = 0; i < 9; i++) { const l = leaf(1.3, i + 2); l.position.set(Math.cos(i * 2.4) * 0.07, 0.06 + i * 0.006, Math.sin(i * 2.4) * 0.07); l.rotation.set(-1.2 + (i % 3) * 0.3, i * 0.7, 0.3); bowl.add(l); } }
bowl.position.set(0.72, SEAT, 0.12); scene.add(bowl);

// ---------- the boy (own character: brown hair, white tee, blue shorts) ----------
const boy = makeBlockAvatar({ seed: 31, scale: 0.16, skin: 0xf0d0b4, shirt: 'tee', color: 0xdedcd6, sleeve: 0xdedcd6, pants: 0x2a6ad0, shoes: 0xf0f0f0, hair: { style: 'swoop', color: 0x8a6a48 }, face: {} });
boy.add(contactShadow(4)); scene.add(boy);
const P = boy.userData.P; const handLeaf = leaf(1.1, 9); handLeaf.position.set(0, -2.15, 0.35); handLeaf.rotation.set(0.2, 0, 0.4); handLeaf.scale.setScalar(1 / 0.16 * 0.9); P.armL.add(handLeaf);   // armL = the arm on the hare's side (screen left)

// ---------- the hare ----------
const H = hare({ seed: 5, scale: 1.08 }); scene.add(H); const hs = contactShadow(0.5); scene.add(hs);

// handheld phone: layered sines (no random → every render worker identical)
const shake = (t, a) => V(Math.sin(t * 1.3) * 0.5 + Math.sin(t * 2.9 + 1) * 0.3 + Math.sin(t * 6.1 + 2) * 0.12, Math.sin(t * 1.7 + 3) * 0.5 + Math.sin(t * 3.3) * 0.3, Math.sin(t * 1.1 + 5) * 0.3).multiplyScalar(a);
const calling = t => CALLS.some(([a, b]) => t >= a && t < b - 0.05);
const twitch = (t, s) => { let v = 0; for (const c of [1.3, 3.8, 6.9, 12.2, 14.1, 18.6, 20.9]) v += Math.exp(-Math.pow((t - c - s * 0.4) / 0.12, 2)); return v; };

// hare pose at any time t (pure function of t → every render worker identical; also used to pin the camera at 27.2 s)
function poseHare(t) {
  const turn = sm(16.9, 17.6, t) * (1 - sm(22.4, 23.4, t));               // 17 s: looks to the side (profile), back at 23 s
  const fours = sm(23.3, 24.0, t);                                          // drops to all fours, comes to the phone
  const toCam = sm(23.8, 25.6, t);                                          // walks up to the lens
  const pass = sm(27.2, 29.2, t);                                           // turns + walks past the phone (ear + eye fill the frame)
  const away = sm(29.0, 31.6, t);                                           // hops off along the seat, in front of the boy
  const groom = sm(9.1, 9.5, t) * (1 - sm(10.7, 11.2, t));
  let hx = lerp(-0.07, -0.05, toCam), hz = lerp(0.0, 0.12, toCam), yaw = 0;
  hx = lerp(hx, 0.02, pass); yaw = lerp(0, 1.2, pass); hx = lerp(hx, 0.16, away); hz = lerp(hz, 0.26, away); yaw = lerp(yaw, 1.5, away);
  const moving = (t > 23.8 && t < 25.6) || (t > 27.2 && t < 31.6);
  const hop = moving ? Math.abs(Math.sin(t * 7)) * 0.01 * (t > 29 ? 2 : 1) : 0;
  H.position.set(hx, SEAT, hz); H.rotation.y = yaw - turn * 0.45;
  H.userData.pose({ up: 1 - fours, groom, headYaw: -turn * 0.95 + (1 - fours) * Math.sin(t * 0.6) * 0.06, headPitch: -0.05 + fours * (0.2 - toCam * 0.25),
    chew: (t > 11 && t < 22) || (t > 29.5), sniff: t > 23.5 && t < 28, earL: twitch(t, 0) - fours * 0.1, earR: twitch(t, 1) - fours * 0.1, legPh: moving ? t * 7 : null, hopY: hop, lean: fours * 0.05 }, t);
  hs.position.set(hx, SEAT + 0.005, hz);
  H.updateMatrixWorld(true); return H.userData.parts.head.getWorldPosition(V(0, 0, 0));
}

window.renderAt = (t) => {
  // ===== HARE =====
  const pinHead = poseHare(27.2), headW = poseHare(t);
  const hx = H.position.x;

  // ===== BOY (sits on the right, laughs, offers cabbage, calls "Patrick!") =====
  boy.position.set(0.33, SEAT - 2.0 * 0.16 + 0.015, -0.1); boy.rotation.y = -0.45;   // turned towards the hare so the cabbage hand reaches him
  const call = calling(t), lean = sm(29.6, 30.6, t), reach = 0.35 + 0.35 * Math.max(0, Math.sin(t * 0.9)) * (t < 9 ? 1 : 0) + (t > 17 && t < 22 ? 0.25 : 0);
  const wave = t > 11.5 && t < 16.5 ? Math.sin(t * 5) * 0.35 : 0;
  const lookHare = Math.atan2(hx - boy.position.x, 1.2) - boy.rotation.y;
  poseBlock(boy, { legL: -1.45, legR: -1.45, armLx: -0.6 - reach - lean * 0.7 + wave, armLz: 0.35 + lean * 0.3, armRx: -0.35, armRz: -0.12,
    headY: call ? 0.12 : clamp(lookHare, -0.7, 0.3), headX: 0.05 + Math.sin(t * 1.1) * 0.04, headZ: Math.sin(t * 0.7) * 0.06, bodyX: 0.08 + lean * 0.25 + (t % 4 < 0.6 ? 0.05 : 0), bodyY: -lean * 0.3 });
  const base = call ? 'beam' : (Math.sin(t * 0.8) > 0.2 ? 'laugh' : 'beam');
  setBlockFace(boy, call ? base + '~' + ['a', 'o', 'a', 'e'][Math.floor(t * 9) % 4] : (Math.floor(t * 3.1) % 17 === 0 ? base + '~b' : base));

  // ===== PHONE CAMERA ===== (wide like the original: seat at the bottom, curtain at the top)
  let cam = V(0.05, 0.95, 1.38), look = V(0.06, 0.82, 0.0), fov = 50;
  // 22–27 s: the phone goes to the hare's face (camera hangs off the head → never inside the hare); nose on the lens 25.8–27.2
  const close = sm(22.2, 24.0, t), dist = t < 24 ? 0.42 : t < 25.0 ? lerp(0.42, 0.24, sm(24, 25, t)) : lerp(0.24, 0.128, sm(25.0, 25.8, t));
  const fwd = V(Math.sin(H.rotation.y), 0, Math.cos(H.rotation.y));
  const ccam = (t < 27.2 ? headW : pinHead).clone().addScaledVector(t < 27.2 ? fwd : V(0, 0, 1), dist).add(V(0.006, 0.012, 0));
  if (t >= 27.2) ccam.copy(pinHead).add(V(0.006, 0.012, 0.128));
  cam.lerp(ccam, close); look.lerp(t < 27.2 ? headW : pinHead.clone().add(V(0, -0.01, -0.2)), close); fov = lerp(fov, 56, close);
  const nose = sm(25.4, 25.8, t) * (1 - sm(28.4, 28.9, t));   // blur stays while the hare turns past the lens (ref 27–29 s is soft fur)
  const back2 = sm(28.8, 30.6, t); cam.lerp(V(0.1, 1.08, 1.5), back2); look.lerp(V(0.15, 0.72, 0.0), back2); fov = lerp(fov, 54, back2);
  cam.add(shake(t, 0.005 + close * (1 - back2) * 0.003)); camera.position.copy(cam); camera.lookAt(look.add(shake(t + 7, 0.005))); camera.rotation.z += Math.sin(t * 0.9) * 0.012; camera.fov = fov; camera.updateProjectionMatrix();
  rig.update(camera, V(0, 0.7, 0), 'bright');
  // lens: phone keeps the hare sharp; when the nose touches the lens everything melts into soft fur
    lens.set({ focusOn: nose > 0.5 ? camera.position.clone().add(V(0, 0, -1.5)) : headW, aperture: nose > 0.5 ? 0.12 : 0.0012, maxblur: nose > 0.5 ? 0.07 : 0.006, grain: 0.03, ca: 0.15, t });
  composer.render();
};
window.DURATION = DUR; window.READY = true;

// dove1 — 1:1 remake of the "Anything to get out of 300 view jail" TikTok (2026-12-05), SILENT (the user adds the TikTok sound from 0:00).
// Reference: 0–7.45 six dramatic GASP reaction shots (movie clips → NOT copied: our own block characters play the same beats) ·
//   7.45–17.7 a PHOTO with heavy edit effects → the user's own talking pigeon (pigeon1) as the photo, effects kept · TikTok end screen left out.
// Same caption all the way: "Anything to get out of / 300 view jail". No black bars (user: full 9:16, bru1 lesson).
// Photo effect timeline (from an 8 fps sheet of the reference):
//   7.45 glitch-in → 7.6–7.95 blown-out white wash + light leaks · 8.15–8.45 bright pulse + punch zoom · 8.5–9.9 hold, small pulses (9.15 bright)
//   9.9–10.6 hard zoom into the face with radial blur + shake · 10.8–12.65 beat hits: dark/desaturated flashes (10.9, 11.05, 11.5, 11.7, 12.55)
//   12.75–13.35 big radial zoom blur into the centre and back · 13.4–15.25 hold, light shake · 15.3 white energy orb on black ·
//   15.4–15.85 blue energy burst over the photo · 15.9 black with a white glowing card · 16.0–16.45 photo in a smaller frame, blue fire border ·
//   16.55 white flash card · 16.65–17.7 infinite tunnel (nested copies) with blue glow.
// Skills: impact-fx (flashes, punch zooms, shake), vfx (energy burst, glow), motion-graphics-styles (zoom blur, tunnel), cuts-and-camera
//   (push-ins on the gasps), acting (gasp: head snap + hold), big-worlds (harbour town behind the reactions).
import * as THREE from 'three';
import { setupStage } from '../../shared/story_kit.js';
import { addLens } from '../../shared/lens_kit.js';
import { makeBlockAvatar, setBlockFace, poseBlock } from '../../shared/avatars_block.js';
import { rimShade } from '../../shared/light_kit.js';
import { makeWorld } from '../../shared/city_kit.js';
import { makeSky } from '../../shared/world_kit.js';
const DUR = 17.7, T_PHOTO = 7.45;
const stage = await setupStage({ vo: {}, duration: DUR }, { far: 2000, mood: 'bright', shadowSize: 10, punch: 0.4 }); const { scene, camera, composer, rig } = stage;
const lens = addLens(stage);
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (a, b, t) => { const k = clamp((t - a) / (b - a)); return k * k * (3 - 2 * k); };
const hash = i => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
// ---------- part 1: an overcast harbour town (docks, boardwalk, street) ----------
const sky = makeSky(0x8a96a8, 0xd8dce2, 1500); scene.add(sky); stage.sky = sky; scene.fog = new THREE.Fog(0xc8ccd4, 30, 300);
const town = makeWorld({ center: V(0, 0, -30), radius: 120, style: 'town', seed: 77, clear: [{ x: 0, z: 0, r: 14 }] }); scene.add(town.group);
const dockM = new THREE.MeshStandardMaterial({ color: 0x7a6a58, roughness: 0.9 });
const dock = new THREE.Mesh(new THREE.BoxGeometry(30, 0.3, 10), dockM); dock.position.set(30, 0.15, 0); scene.add(dock);
const water = new THREE.Mesh(new THREE.PlaneGeometry(200, 200), new THREE.MeshStandardMaterial({ color: 0x4a5a6a, roughness: 0.2, metalness: 0.3 })); water.rotation.x = -Math.PI / 2; water.position.set(30, -0.2, -60); scene.add(water);
for (let i = 0; i < 8; i++) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.15, 2, 8), dockM); p.position.set(17 + i * 3.5, 0.6, -5); scene.add(p); }
const mk = (o) => { const a = makeBlockAvatar({ elbows: true, face: {}, ...o }); scene.add(a); rimShade(a); return a; };
const spiky = mk({ seed: 1101, scale: 0.4, skin: 0xf2d0b0, shirt: 'tee', color: 0xf4f4f4, sleeve: 0xf4f4f4, pants: 0x3a5a8a, hair: { style: 'curly', color: 0x3a2214 } });
// spiky hair: cones sticking out of the head
for (let i = 0; i < 14; i++) { const c = new THREE.Mesh(new THREE.ConeGeometry(0.1, 0.55, 5), new THREE.MeshStandardMaterial({ color: 0x3a2214, roughness: 0.8 })); const a = hash(i) * 6.28, b = 0.3 + hash(i * 3) * 0.9;
  c.position.set(Math.cos(a) * 0.35 * Math.sin(b), 0.75 + Math.cos(b) * 0.2, Math.sin(a) * 0.35 * Math.sin(b) - 0.1); c.lookAt(c.position.clone().multiplyScalar(3).add(V(0, 0.6, 0))); c.rotateX(Math.PI / 2); spiky.userData.P.head.add(c); }
const ginger = mk({ seed: 1102, scale: 0.37, skin: 0xf4d8c0, shirt: 'jacket', color: 0x7ac8b0, sleeve: 0x7ac8b0, pants: 0x2a2a3a, hair: { style: 'ponytail', color: 0xd86a2a }, freckles: true, lashes: true });
const monkey = mk({ seed: 1103, scale: 0.3, skin: 0xd8b494, animal: { kind: 'monkey', fur: 0x5a3a22, inner: 0xe0a8a0, light: 0xf0dcc4 }, shirt: 'fur', chest: 0xd8b898, hands: 0x4a3426, color: 0x5a3a22, sleeve: 0x5a3a22, pants: 0x5a3a22, shoes: 0x5a3a22, sole: 0x5a3a22 });
const mayor = mk({ seed: 1104, scale: 0.46, skin: 0xe8b090, shirt: 'suit', color: 0x6a3a2a, sleeve: 0x6a3a2a, tie: 0xd8b83a, pants: 0x6a3a2a, hair: { style: 'slick', color: 0x3a2a1a }, mustache: true });
const lanky = mk({ seed: 1105, scale: 0.42, skin: 0xf0c8a8, shirt: 'tee', color: 0x3a8ad8, sleeve: 0x3a8ad8, pants: 0x3a3a44, hair: { style: 'swoop', color: 0xe8c060 } });
const kid = mk({ seed: 1106, scale: 0.26, skin: 0x8a5a3a, shirt: 'tee', color: 0xd8a83a, sleeve: 0xd8a83a, pants: 0x2a2a3a, hair: { style: 'curly', color: 0x1a1210 } });
const crowdKids = [0, 1, 2, 3].map(i => mk({ seed: 1110 + i, scale: 0.25 + hash(i) * 0.04, skin: [0xf2d0b0, 0xc8946a, 0xe0b890, 0x8a5a3a][i], shirt: 'tee', color: [0xd83a3a, 0x3a8ad8, 0x3ab07a, 0xf4f4f4][i], sleeve: [0xd83a3a, 0x3a8ad8, 0x3ab07a, 0xf4f4f4][i], pants: 0x2a2a3a, hair: { style: ['bob', 'slick', 'pixie', 'curly'][i], color: 0x2a1a10 } }));
const CAST = [spiky, ginger, monkey, mayor, lanky, kid, ...crowdKids];
// monkey: a big screaming mouth (dark oval + teeth) on the muzzle
const scream = new THREE.Group(); { const m = new THREE.Mesh(new THREE.SphereGeometry(0.2, 16, 12), new THREE.MeshBasicMaterial({ color: 0x3a0a0a })); m.scale.set(1, 1.3, 0.4); scream.add(m); for (const s of [-1, 1]) { const t = new THREE.Mesh(new THREE.BoxGeometry(0.28, 0.05, 0.05), new THREE.MeshStandardMaterial({ color: 0xf4f0e8 })); t.position.set(0, s * 0.22, 0.05); scream.add(t); } }
scream.position.set(0, -0.32, 0.72); monkey.userData.P.head.add(scream);
// each gasp shot: [t0, t1, avatar, place x,z,ry, camera offset (from head), push-in amount]
const SHOTS = [
  [0.0, 1.5, spiky, 0, 0, -1.2, 0.25, 0.9],
  [1.5, 3.0, ginger, 22, 0.5, 1.1, -0.2, 0.8],
  [3.0, 4.5, monkey, -4, 2, -0.9, 0.15, 0.7],
  [4.5, 5.9, mayor, 6, 3, 1.2, -0.3, 0.8],
  [5.9, 6.7, lanky, -8, -2, -1.0, 0.3, 0.6],
  [6.7, T_PHOTO, kid, 2, 6, 0.0, 0.0, 0.8]];
// ---------- caption (same text all the way) + the 2D photo layer ----------
const ov = document.createElement('div'); ov.style.cssText = 'position:absolute;inset:0;pointer-events:none';
const pc = document.createElement('canvas'); pc.width = 1080; pc.height = 1920; pc.style.cssText = 'position:absolute;inset:0;display:none'; ov.appendChild(pc);
const cap = document.createElement('div'); if (window.NOHUD) cap.style.display = 'none'; cap.style.cssText += "position:absolute;left:90px;right:90px;top:1010px;text-align:center;color:#fff;font:700 66px 'Inter','Helvetica Neue',Arial,sans-serif;line-height:1.18;text-shadow:0 0 6px rgba(0,0,0,.85),0 3px 10px rgba(0,0,0,.7)";
cap.innerHTML = 'Anything to get out of<br>300 view jail'; ov.appendChild(cap); document.body.appendChild(ov);
const g = pc.getContext('2d');
const photo = new Image(); photo.src = './pigeon_photo.jpg'; await new Promise(r => { photo.onload = r; photo.onerror = r; });
// draw the photo with zoom (s), offset (dx, dy), rotation (r) and a CSS-like filter
const drawPhoto = (s = 1, dx = 0, dy = 0, r = 0, filter = 'none', alpha = 1, x = 0, y = 0, w = 1080, h = 1920) => { g.save(); g.globalAlpha = alpha; g.filter = filter; g.beginPath(); g.rect(x, y, w, h); g.clip();
  g.translate(x + w / 2 + dx, y + h / 2 + dy); g.rotate(r); g.scale(s * w / 1080, s * h / 1920); g.drawImage(photo, -540, -960, 1080, 1920); g.restore(); };
// radialZoom keeps (cx, cy) fixed while zooming
const radialZoom = (k, s0 = 1, cx = 540, cy = 900, n = 10) => { for (let i = 0; i < n; i++) { const s = s0 * (1 + k * i / n * 0.9); drawPhoto(s, (540 - cx) * (s - 1), (960 - cy) * (s - 1), 0, 'none', i ? 0.22 : 1); } };
const burst = (t, cx, cy, R, a = 1) => { g.save(); g.globalAlpha = a; const gr = g.createRadialGradient(cx, cy, 0, cx, cy, R); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.35, 'rgba(220,235,255,.9)'); gr.addColorStop(0.7, 'rgba(90,130,255,.45)'); gr.addColorStop(1, 'rgba(40,60,200,0)'); g.fillStyle = gr; g.fillRect(0, 0, 1080, 1920);
  g.globalCompositeOperation = 'lighter'; for (let i = 0; i < 90; i++) { const ang = hash(i * 7 + Math.floor(t * 12)) * 6.283, len = R * (0.6 + hash(i * 3) * 0.9), w = 3 + hash(i * 5) * 10; g.strokeStyle = hash(i) < 0.5 ? 'rgba(120,160,255,.8)' : 'rgba(230,240,255,.9)'; g.lineWidth = w;
    g.beginPath(); g.moveTo(cx + Math.cos(ang) * R * 0.15, cy + Math.sin(ang) * R * 0.15); g.lineTo(cx + Math.cos(ang) * len, cy + Math.sin(ang) * len); g.stroke(); } g.restore(); };
const blueFire = (t, x, y, w, h, a = 1) => { g.save(); g.globalCompositeOperation = 'lighter'; g.globalAlpha = a; for (let i = 0; i < 70; i++) { const side = i % 4, k = hash(i * 3), fl = 40 + hash(i * 7 + Math.floor(t * 10)) * 120;
    const px = side === 0 ? x + k * w : side === 1 ? x + k * w : side === 2 ? x : x + w, py = side === 0 ? y : side === 1 ? y + h : y + k * h; const gr = g.createRadialGradient(px, py, 0, px, py, fl); gr.addColorStop(0, 'rgba(160,190,255,.9)'); gr.addColorStop(1, 'rgba(30,50,200,0)'); g.fillStyle = gr; g.fillRect(px - fl, py - fl, fl * 2, fl * 2); } g.restore(); };
const card = (cx, cy, w, h, glow = 1) => { g.save(); g.shadowColor = 'rgba(200,220,255,1)'; g.shadowBlur = 120 * glow; g.fillStyle = '#fff'; g.fillRect(cx - w / 2, cy - h / 2, w, h); g.restore(); };
const shake = (t, amp) => [Math.sin(t * 61) * amp, Math.cos(t * 47) * amp];
function photoFrame(t) {
  g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over'; g.filter = 'none'; g.fillStyle = '#000'; g.fillRect(0, 0, 1080, 1920);
  const pulse = (c, w = 0.12) => Math.max(0, 1 - Math.abs(t - c) / w);
  if (t < 7.6) { const k = (t - T_PHOTO) / 0.15; drawPhoto(1.15, Math.sin(t * 90) * 40, 0, 0, `hue-rotate(${160 * (1 - k)}deg) saturate(2) contrast(1.4)`); g.fillStyle = `rgba(80,160,255,${0.4 * (1 - k)})`; g.fillRect(0, 0, 1080, 1920); return; }
  if (t < 9.9) { const wash = sm(7.6, 7.7, t) * (1 - sm(7.85, 8.0, t)) + pulse(8.3, 0.15) * 0.8 + pulse(9.15, 0.08) * 0.5; const punch = 1 + pulse(8.3, 0.2) * 0.12 + pulse(9.15, 0.1) * 0.05; const [sx, sy] = shake(t, 4);
    drawPhoto(1.05 * punch, sx, sy, 0, `brightness(${1 + wash * 1.1}) contrast(${1 - wash * 0.35}) blur(${wash * 2}px)`);
    if (wash > 0.2) { g.save(); g.globalCompositeOperation = 'lighter'; const gr = g.createLinearGradient(0, 0, 1080, 400); gr.addColorStop(0, `rgba(255,200,150,${wash * 0.35})`); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 1080, 1920); g.restore(); } return; }
  if (t < 10.65) { const k = (t - 9.9) / 0.75, z = 1.05 + Math.sin(k * Math.PI) * 0.4; const [sx, sy] = shake(t, 30 * Math.sin(k * Math.PI)); g.save(); g.translate(sx, sy); radialZoom(0.5 * Math.sin(k * Math.PI), z, 540, 600, 9); g.restore();
    if (k > 0.2 && k < 0.5) { g.fillStyle = 'rgba(255,255,255,.35)'; g.fillRect(0, 0, 1080, 1920); } return; }
  if (t < 12.75) { const dark = Math.max(pulse(10.92, 0.07), pulse(11.05, 0.06), pulse(11.5, 0.07), pulse(11.68, 0.07), pulse(12.55, 0.08)); const [sx, sy] = shake(t, 3 + dark * 10);
    drawPhoto(1.05 + dark * 0.05, sx, sy, 0, `brightness(${1 - dark * 0.45}) saturate(${1 - dark * 0.8}) contrast(${1 + dark * 0.3})`); return; }
  if (t < 13.4) { const k = (t - 12.75) / 0.65, z = 1 + Math.sin(k * Math.PI) * 0.12; radialZoom(Math.sin(k * Math.PI) * 0.45, z, 540, 640, 14); g.fillStyle = `rgba(210,215,225,${Math.sin(k * Math.PI) * 0.45})`; g.fillRect(0, 0, 1080, 1920); return; }
  if (t < 15.28) { const [sx, sy] = shake(t, 4); drawPhoto(1.05 + Math.sin(t * 2) * 0.01, sx, sy); return; }
  if (t < 15.4) { burst(t, 540, 960, 520 + (t - 15.28) * 3000, 1); return; }
  if (t < 15.88) { const k = (t - 15.4) / 0.48; drawPhoto(1.08, 0, 0, 0, 'brightness(1.15) saturate(.7)'); burst(t, 540, 860, 900, 1 - k * 0.55); return; }
  if (t < 16.0) { card(540, 960, 820, 1300, 1.5); return; }
  if (t < 16.5) { const k = (t - 16.0) / 0.5; drawPhoto(1.05, 0, 0, 0, 'brightness(1.1) saturate(.8)'); g.fillStyle = 'rgba(0,0,30,.35)'; g.fillRect(0, 0, 1080, 1920); const w = 760 + k * 300, h = 1240 + k * 500; drawPhoto(1.05, 0, 0, 0, 'brightness(1.2)', 1, 540 - w / 2, 960 - h / 2, w, h);
    blueFire(t, 540 - w / 2, 960 - h / 2, w, h, 1 - k * 0.4); if (k < 0.3) burst(t, 540, 900, 700, 0.8 * (1 - k / 0.3)); return; }
  if (t < 16.62) { drawPhoto(1.05, 0, 0, 0, 'brightness(1.1)'); card(540, 1000, 440, 640, 1.2); return; }
  // infinite tunnel: nested copies, each smaller and slightly offset, blue glow on the edges, slowly zooming in
  const k = (t - 16.62) / (DUR - 16.62); drawPhoto(1.05, 0, 0, 0, 'brightness(1.05)');
  for (let i = 1; i < 9; i++) { const f = Math.pow(0.78, i) * (1 + k * 0.35); const w = 1080 * f, h = 1920 * f, x = 540 - w / 2 + Math.sin(i + t) * 6, y = 900 - h / 2 + i * 14 * (1 - f);
    g.save(); g.shadowColor = 'rgba(100,140,255,.9)'; g.shadowBlur = 40; g.fillStyle = '#000'; g.fillRect(x, y, w, h); g.restore(); drawPhoto(1.05, 0, 0, 0, `brightness(${1.05 + i * 0.03})`, 1, x, y, w, h); }
  blueFire(t, 60, 60, 960, 1800, 0.5);
}
window.renderAt = function (t) {
  if (t >= T_PHOTO) { pc.style.display = 'block'; photoFrame(t); return; }
  pc.style.display = 'none';
  CAST.forEach(a => a.visible = false);
  const S = SHOTS.find(s => t >= s[0] && t < s[1]) || SHOTS[SHOTS.length - 1]; const [t0, t1, av, x, z, ry, side, push] = S; const k = (t - t0) / (t1 - t0);
  // the gasp: head snaps towards the camera (first 25 %), eyes/mouth open, then holds while the camera pushes in
  const snap = sm(0.0, 0.25, k); av.visible = true; av.position.set(x, 0, z); av.rotation.set(0, ry * (1 - snap), 0);
  poseBlock(av, { headY: ry * 0.4 * (1 - snap), headX: -0.12 * snap, bodyX: -0.05 * snap, armLz: -0.1, armRz: 0.1 }); setBlockFace(av, snap > 0.3 ? 'surprise' : 'flat');
  if (av === monkey) scream.scale.setScalar(0.4 + snap * 0.8);
  if (av === kid) crowdKids.forEach((c, i) => { c.visible = true; c.position.set(x + (i - 1.5) * 0.45, 0, z - 0.6 - (i % 2) * 0.3); c.rotation.set(0, 0, 0); poseBlock(c, { headX: -0.1 }); setBlockFace(c, 'surprise'); });
  av.updateMatrixWorld(true); const h = av.position.clone().add(V(0, 4.6 * av.scale.y, 0)); const d = (2.9 - push * 1.1 * sm(0.15, 1, k)) * av.scale.x / 0.4;
  const cam = h.clone().add(V(side * d * 0.5, -0.05 * av.scale.x / 0.4, d)), look = h.clone().add(V(0, -0.38 * av.scale.x / 0.4, 0));
  camera.fov = 40; camera.updateProjectionMatrix(); camera.position.copy(cam); camera.lookAt(look);
  rig.update(camera, look, 'bright'); lens.set({ focusOn: h, aperture: 0.003, maxblur: 0.01, grain: 0.04, ca: 0.25, t }); composer.render();
};
window.DURATION = DUR; window.READY = true;

// gut1 — 1:1 remake of the "Gut genug" music-video TikTok in our BLOCK style (2026-12-04), black and white, SILENT (the user adds the
// TikTok sound "Gut Genug" from 0:00). Our OWN singer (not the real artist): bleached curls, round glasses, black leather jacket, chain.
// Shot list from the reference (scene detection, 13.6 s):
//   0–1.06 medium close-up, laughing while singing "Du bist gut genug" · 1.06–4.03 wide empty stage, three spotlights, small figure in the
//   centre, side screens light up at 2.5 · 4.03–4.23 side light burst, arm up · 4.23–5.07 quick silhouette cuts, dancers behind ·
//   5.07–6.07 walks towards camera, backlit · 6.07–7.07 from behind, screen ahead · 7.07–11.45 medium shot, slow push-in, finger at the lips
//   8.0–8.8, singing + smiling · 11.45–13.6 close-up, hands cupped round the mouth (megaphone), push-in.
// Mouth from the reference vocal loudness (voice.json). Skills: threejs-lighting (spot cones, backlight), interiors (studio stage),
// body-motion, lip-sync, cinematic-lens (grain, DOF), motion-graphics-styles (B&W grade).
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { setupStage } from '../../shared/story_kit.js';
import { addLens } from '../../shared/lens_kit.js';
import { makeBlockAvatar, setBlockFace, poseBlock } from '../../shared/avatars_block.js';
import { rimShade } from '../../shared/light_kit.js';
const VJ = await (await fetch('./voice.json')).json();
const DUR = 13.6;
const stage = await setupStage({ vo: {}, duration: DUR }, { far: 120, mood: 'bright', shadowSize: 8, punch: 0.5, vibrance: 0.0, contrast: 0.28 }); const { scene, camera, composer, rig } = stage;
if (stage.bloom) stage.bloom.strength = 0.35;
const lens = addLens(stage);
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (a, b, t) => { const k = clamp((t - a) / (b - a)); return k * k * (3 - 2 * k); };
const M = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.7, ...o });
stage.renderer.domElement.style.filter = 'grayscale(1) contrast(1.25)';
// ---------- studio stage: dark floor (slight gloss), back wall of amp/speaker stacks, 3 spotlights with visible cones, 2 side screens ----------
scene.background = new THREE.Color(0x050505); scene.fog = new THREE.Fog(0x0a0a0a, 12, 40);
const floor = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), M(0x1a1a1a, { roughness: 0.35, metalness: 0.2 })); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
const grill = (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'); g.fillStyle = '#111'; g.fillRect(0, 0, 128, 128); g.fillStyle = '#2a2a2a'; for (let y = 8; y < 128; y += 10) for (let x = 8; x < 128; x += 10) { g.beginPath(); g.arc(x, y, 3, 0, 7); g.fill(); } g.strokeStyle = '#3a3a3a'; g.lineWidth = 6; g.strokeRect(3, 3, 122, 122); const t = new THREE.CanvasTexture(c); return t; })();
for (let i = 0; i < 9; i++) for (let k = 0; k < 2; k++) { const b = new THREE.Mesh(new RoundedBoxGeometry(1.4, 1.1, 0.8, 3, 0.05), [M(0x151515), M(0x151515), M(0x151515), M(0x151515), new THREE.MeshStandardMaterial({ map: grill, roughness: 0.8 }), M(0x151515)]); b.position.set(-5.6 + i * 1.4, 0.55 + k * 1.1, -9); b.castShadow = true; scene.add(b); }
const cones = [-2.2, 0, 2.2].map(x => { const c = new THREE.Mesh(new THREE.ConeGeometry(1.6, 9, 32, 1, true), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.12, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending })); c.position.set(x, 5.5, -6); scene.add(c);
  const lamp = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.3, 0.3, 20), new THREE.MeshBasicMaterial({ color: 0xffffff })); lamp.position.set(x, 9.8, -6); scene.add(lamp);
  const s = new THREE.SpotLight(0xffffff, 60, 18, 0.33, 0.5, 1.2); s.position.set(x, 9.8, -6); s.target.position.set(x, 0, -6); s.castShadow = x === 0; scene.add(s, s.target); return c; });
const pool = new THREE.Mesh(new THREE.CircleGeometry(4.5, 40), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.18, depthWrite: false })); pool.rotation.x = -Math.PI / 2; pool.position.set(0, 0.01, -6); scene.add(pool);
const screenTex = (() => { const c = document.createElement('canvas'); c.width = 320; c.height = 200; const g = c.getContext('2d'); g.fillStyle = '#f4f4f4'; g.fillRect(0, 0, 320, 200); g.fillStyle = '#111'; g.beginPath(); g.ellipse(160, 70, 26, 30, 0, 0, 7); g.fill(); g.fillRect(118, 100, 84, 100); return new THREE.CanvasTexture(c); })();
const screens = [-1, 1].map(s => { const m = new THREE.Mesh(new THREE.PlaneGeometry(3.4, 2.1), new THREE.MeshBasicMaterial({ map: screenTex, color: 0x000000 })); m.position.set(s * 4.3, 2.4, -8.2); m.rotation.y = -s * 0.2; scene.add(m); return m; });
const sideBurst = new THREE.PointLight(0xffffff, 0, 20, 1.2); sideBurst.position.set(-5, 2.5, 1); scene.add(sideBurst);
const back = new THREE.SpotLight(0xffffff, 0, 25, 0.5, 0.6, 1.2); back.position.set(0, 4, -12); scene.add(back, back.target);
const key = new THREE.SpotLight(0xffffff, 0, 14, 0.6, 0.5, 1.2); key.castShadow = true; scene.add(key, key.target);
// ---------- our singer + two dancers ----------
const S = makeBlockAvatar({ seed: 91, scale: 0.47, skin: 0x9a6a48, shirt: 'jacket', color: 0x141416, sleeve: 0x141416, pants: 0x18181a, shoes: 0x101010, elbows: true, muscles: 0.4, muscleColor: 0x141416, hair: { style: 'curly', color: 0xe8e4dc }, glasses: 'round', chain: true, face: { beard: 0x1a120c } });
scene.add(S); rimShade(S); const P = S.userData.P;
{ const sheen = new THREE.MeshPhysicalMaterial({ color: 0x141416, roughness: 0.25, clearcoat: 0.9, clearcoatRoughness: 0.2 }); P.body.traverse(o => { if (o.isMesh && o.material && !Array.isArray(o.material) && o.material.color && o.material.color.getHex() === 0x141416) o.material = sheen; }); }   // leather jacket shine
const dancers = [0, 1].map(i => { const d = makeBlockAvatar({ seed: 92 + i, scale: 0.42, skin: [0xc8946a, 0x8a5a3a][i], shirt: 'tee', color: 0xe8e8e8, sleeve: 0xe8e8e8, pants: 0x2a2a2a, elbows: true, hair: { style: i ? 'bun' : 'slick', color: 0x1a1a1a }, face: {} }); scene.add(d); return d; });
const HP = () => S.position.clone().add(V(0, 4.6 * 0.47, 0));
const loud = t => { const i = Math.round(t * VJ.fps); let v = 0; for (let k = -1; k <= 1; k++) v += VJ.rms[i + k] || 0; return v / 3; };
const mouth = (base, t, on = true) => { if (!on) return base; const v = loud(t); return v > 0.55 ? base + '~a' : v > 0.32 ? base + '~e' : v > 0.18 ? base + '~o' : base; };
const shake = (t, a) => V(Math.sin(t * 6.3) * a + Math.sin(t * 13.1) * a * 0.5, Math.sin(t * 5.1 + 1) * a, 0);
// ---------- shots ----------
const SH = []; const shot = (a, b, f) => SH.push({ a, b, f });
const mcu = (yaw, d, ly = -0.2) => { d *= 1.4; const h = HP(); return { cam: h.clone().add(V(Math.sin(yaw) * d, 0.05, Math.cos(yaw) * d)), look: h.clone().add(V(0, ly, 0)) }; };
shot(0.00, 1.06, u => ({ pos: V(0, 0, 0), ry: 0.25, pose: { headX: -0.08, headZ: 0.08 + Math.sin(u * 6) * 0.04 }, face: 'laugh', ...mcu(0.25, 3.0 - u * 0.15, -0.35), fov: 34, key: V(-2, 4, 2), keyI: 22 }));
shot(1.06, 4.03, u => ({ pos: V(0, 0, -6), ry: 0.0, pose: { armLz: -0.1, armRz: 0.1 }, face: 'flat', cam: V(0.2, 2.4, 9.5 - u * 0.6), look: V(0, 2.6, -6), fov: 50, keyI: 0, screens: sm(2.4, 2.6, 1.06 + u * 2.97), cones: 1, small: true }));
shot(4.03, 4.23, u => ({ pos: V(-0.5, 0, -2), ry: 0.6, pose: { armRx: -2.6, armRz: 0.3 }, face: 'grin', cam: V(2.2, 1.6, 2.4), look: V(-0.4, 1.6, -2), fov: 46, burst: 1, keyI: 0, dancers: 1 }));
shot(4.23, 4.47, u => ({ pos: V(-0.2, 0, -2.5), ry: 0.2, walk: true, face: 'smug', cam: V(-1.6, 1.4, 1.6), look: V(0, 1.7, -2.5), fov: 44, keyI: 0, back: 1, dancers: 1 }));
shot(4.47, 4.83, u => ({ pos: V(0.3, 0, -2.0 + u * 0.4), ry: 0.0, walk: true, face: 'smug', cam: V(0.9, 1.5, 2.3), look: V(0.2, 1.7, -2), fov: 46, keyI: 0, back: 1, dancers: 1 }));
shot(4.83, 5.07, u => ({ pos: V(0, 0, -1.6), ry: -0.3, walk: true, face: 'smug', cam: V(-0.8, 2.4, 1.4), look: V(0, 1.4, -1.6), fov: 46, keyI: 0, back: 1, dancers: 1 }));
shot(5.07, 6.07, u => ({ pos: V(0, 0, -2.6 + u * 1.6), ry: 0, walk: true, face: 'grin', cam: V(0.1, 1.5, 2.6), look: V(0, 1.7, -2), fov: 44, keyI: 2, back: 1, dancers: 1 }));
shot(6.07, 7.07, u => ({ pos: V(0, 0, -1.0 - u * 0.6), ry: Math.PI, walk: true, face: 'flat', cam: V(0.3, 1.8, 1.4 - u * 0.3), look: V(0, 1.8, -6), fov: 50, keyI: 0, screens: 1, back: 1 }));
shot(7.07, 11.45, u => ({ pos: V(0, 0, 0), ry: 0.12, pose: u > 0.21 && u < 0.4 ? { armRx: -1.25, armRz: -0.35, elbowRx: -2.0, elbowRz: -0.4 } : { armLx: -0.25, armRx: -0.25 + Math.sin(u * 20) * 0.08 }, face: u > 0.21 && u < 0.4 ? 'smug' : 'beam', sing: true, ...mcu(0.12, 3.6 - u * 0.9, -0.7), fov: 34, key: V(-1.8, 4.2, 2.4), keyI: 20 }));
shot(11.45, 13.65, u => ({ pos: V(0, 0, 0), ry: 0.0, pose: { armLx: -1.25, armRx: -1.25, armLz: 0.45, armRz: -0.45, elbowLx: -1.75, elbowRx: -1.75, elbowLz: 0.6, elbowRz: -0.6, headX: -0.12 }, face: 'laugh', sing: true, ...mcu(0.05, 3.1 - u * 0.5, -0.4), fov: 34, key: V(-0.6, 3.0, 3.2), keyI: 12 }));

window.renderAt = function (t) {
  const s = SH.find(x => t >= x.a && t < x.b) || SH[SH.length - 1]; const u = clamp((t - s.a) / (s.b - s.a)); const p = s.f(u);
  S.position.copy(p.pos); S.rotation.set(0, p.ry, 0); S.scale.setScalar(p.small ? 0.47 : 0.47);
  const wk = p.walk ? Math.sin(t * 7) : 0; poseBlock(S, { ...(p.pose || {}), ...(p.walk ? { legL: wk * 0.5, legR: -wk * 0.5, armLx: -wk * 0.4, armRx: wk * 0.4 } : {}), bodyZ: Math.sin(t * 3.2) * 0.03 });
  setBlockFace(S, mouth(p.face, t, s.a < 1.06 || p.sing)); S.updateMatrixWorld(true);
  dancers.forEach((d, i) => { d.visible = !!p.dancers; const ph = t * 6 + i * 1.5; d.position.set(2.4 + i * 1.6, 0, -4.5 - i); d.rotation.set(0, -0.4, 0); poseBlock(d, { armLz: -1.3 + Math.sin(ph) * 0.6, armRz: 1.3 - Math.sin(ph) * 0.6, elbowLz: -0.8, elbowRz: 0.8, legL: Math.sin(ph) * 0.3, legR: -Math.sin(ph) * 0.3, bodyZ: Math.sin(ph) * 0.1 }); });
  screens.forEach(m => m.material.color.setScalar(p.screens ?? 0)); cones.forEach(c => c.visible = true);
  sideBurst.intensity = (p.burst ?? 0) * 60; back.intensity = (p.back ?? 0) * 90; back.target.position.copy(S.position);
  key.intensity = (p.keyI ?? 0) * 3; if (p.key) key.position.copy(p.key); key.target.position.copy(HP());
  rig.key.intensity = 0.6; rig.fill.intensity = 0.35; rig.rim.intensity = 0.8; rig.hemi.intensity = 0.4; scene.environmentIntensity = 0.1;
  const cam = p.cam.clone().add(shake(t, 0.012)); camera.fov = p.fov; camera.updateProjectionMatrix(); camera.position.copy(cam); camera.lookAt(p.look);
  lens.set({ focusOn: p.cam.distanceTo(p.look) < 4.5 ? p.look : null, aperture: 0.002, maxblur: 0.008, grain: 0.07, ca: 0.15, t });
  composer.render();
};
window.DURATION = DUR; window.READY = true;

// chad1 — 1:1 remake of a black-and-white "gigachad" hype edit (8 s) in our 3D style, SILENT (the user adds the TikTok sound from 0:00).
// Our OWN sculpted bodybuilder (shared/chad_kit.js, marching-cubes skin) — not the real meme model's face.
// Cut list measured on the reference (scene detection): 0.64 1.13 1.50 1.84 1.94 2.77 3.27 3.64 3.97 4.17 4.97 5.44 5.87 6.20 7.34 7.70
//   (whip-blur flashes at 1.84–1.94, 3.97–4.17, 5.87–6.20). Edit look: hard B&W, deep blacks, glossy skin, slow push-ins, handheld drift,
//   white flashes + directional motion blur on the whips, a PINK duotone from 6.20 s to the end. No TikTok UI copied.
// Skills: creature-craft anatomy (chad_kit), threejs-lighting (one hard key + rim per shot, black/white backdrops), cinematic-lens
//   (DOF on faces, motion blur, grain), impact-fx (flashes), cuts-and-camera (push-ins, whips), motion-graphics-styles (B&W + duotone grade).
import * as THREE from 'three';
import { setupStage } from '../../shared/story_kit.js';
import { addLens } from '../../shared/lens_kit.js';
import { chad } from '../../shared/chad_kit.js';
const DUR = 8.0;
const stage = await setupStage({ vo: {}, duration: DUR }, { far: 80, mood: 'bright', shadowSize: 3, punch: 0.6, vibrance: 0.0, contrast: 0.3 }); const { scene, camera, composer, rig } = stage;
if (stage.bloom) stage.bloom.strength = 0.25;
const lens = addLens(stage);
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k, sm = (a, b, t) => { const k = clamp((t - a) / (b - a)); return k * k * (3 - 2 * k); };
// ---------- grade: B&W + contrast via CSS on the canvas; pink duotone + flashes as overlays (all deterministic per frame) ----------
const cv = stage.renderer.domElement; cv.style.filter = 'grayscale(1) contrast(1.3)';
const pink = document.createElement('div'); pink.style.cssText = 'position:absolute;inset:0;pointer-events:none;background:#c8889c;mix-blend-mode:color;opacity:0;z-index:4;'; document.body.appendChild(pink);
const pinkLift = document.createElement('div'); pinkLift.style.cssText = 'position:absolute;inset:0;pointer-events:none;background:#3a1824;mix-blend-mode:lighten;opacity:0;z-index:4;'; document.body.appendChild(pinkLift);
const flash = document.createElement('div'); flash.style.cssText = 'position:absolute;inset:0;pointer-events:none;background:#fff;opacity:0;z-index:5;'; document.body.appendChild(flash);
// ---------- backdrop: a huge sphere whose colour is set per shot (black studio / white foggy studio) + hard lights ----------
const back = new THREE.Mesh(new THREE.SphereGeometry(30, 32, 16), new THREE.MeshBasicMaterial({ color: 0x050505, side: THREE.BackSide })); scene.add(back);
const glow = new THREE.Mesh(new THREE.PlaneGeometry(14, 14), new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, map: (() => { const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d'); const gr = g.createRadialGradient(128, 128, 0, 128, 128, 128); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.5, 'rgba(200,200,200,.45)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.fillRect(0, 0, 256, 256); const t = new THREE.CanvasTexture(c); return t; })() }));
scene.add(glow);
// light "wings" behind the arms-spread pose (two bright streak fans, like the reference's backlight burst)
const wings = new THREE.Group(); for (const s of [-1, 1]) for (let i = 0; i < 5; i++) { const w = new THREE.Mesh(new THREE.PlaneGeometry(0.06, 2.4), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.5, depthWrite: false })); w.position.set(s * (0.6 + i * 0.1), 1.6, -0.5); w.rotation.z = s * (0.6 + i * 0.16); wings.add(w); } scene.add(wings);
const key = new THREE.SpotLight(0xffffff, 0, 12, 0.5, 0.45, 1.2); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -0.0004; scene.add(key, key.target);
const rim = new THREE.SpotLight(0xffffff, 0, 12, 0.6, 0.5, 1.2); scene.add(rim, rim.target);
const fill = new THREE.PointLight(0xffffff, 0, 8, 1.6); scene.add(fill);
const C = chad({ seed: 4 }); scene.add(C);
const LI = window.LI ?? 0.1;   // light scale (v1 stills: intensities 50–90 blew every face out to white)
const HP = () => C.userData.headP(), CP = () => C.userData.chestP(), AP = () => C.userData.absP();
const shake = (t, a) => V(Math.sin(t * 7.3) * a + Math.sin(t * 13.1) * a * 0.5, Math.sin(t * 6.1 + 1) * a + Math.sin(t * 11.7) * a * 0.4, 0);
// ---------- shot list (start, end, setup) — setup returns { pose, cam, look, fov, bg: 'black'|'white', keyPos, keyI, rimPos, rimI, dof }
const S = [];
const shot = (a, b, f) => S.push({ a, b, f });
// portrait frame: visible WIDTH = height × 9/16 → a face needs ≈ 1.1 m at fov 30 (v1 had 0.6 m: the nose filled half the frame)
const face = (yaw, dist, up = 0, side = 0) => { const h = HP(); dist *= 1.75; return { cam: h.clone().add(V(Math.sin(yaw) * dist + side, up, Math.cos(yaw) * dist)), look: h.clone().add(V(0, -0.02, 0)) }; };
shot(0.00, 0.64, u => ({ pose: { smile: 1, headY: -0.45, headX: -0.08, headZ: 0.06 }, ...face(-0.2, 0.62 - u * 0.08, 0.02), fov: 30, bg: 'black', keyPos: V(-1.7, 2.3, 0.3), keyI: 80, rimPos: V(1.2, 2.2, -1), rimI: 40 }));
shot(0.64, 1.13, u => ({ pose: { headX: 0.38, headY: -0.35, armR: [0, 0.25] }, cam: V(0.35, 1.72, 1.15 - u * 0.1), look: V(0.0, 1.62, 0), fov: 36, bg: 'black', keyPos: V(0.3, 3.2, 0.6), keyI: 60, rimPos: V(-1, 2, -1.2), rimI: 30 }));
shot(1.13, 1.50, u => ({ pose: { headX: -0.25, chestUp: 1, armL: [0, -0.35], armR: [0, 0.35] }, cam: V(0.15, 0.95, 1.35 - u * 0.12), look: V(0, 1.55, 0), fov: 46, bg: 'black', keyPos: V(0, 3.4, 0.8), keyI: 80, rimPos: V(1.3, 2, -1), rimI: 35 }));
shot(1.50, 1.84, u => ({ pose: { headX: 0.3, headY: 0.5, handChest: true }, cam: V(-0.75, 1.62, 1.25 - u * 0.1), look: V(0, 1.6, 0), fov: 38, bg: 'white', keyPos: V(1.4, 2.6, 1.2), keyI: 50, rimPos: V(-1.2, 2.2, -1), rimI: 50 }));
shot(1.84, 1.94, u => ({ pose: { headX: 0.2, handChest: true }, cam: V(-0.75 + u * 1.5, 1.62, 1.2), look: V(u * 0.6, 1.6, 0), fov: 40, bg: 'white', keyPos: V(1.4, 2.6, 1.2), keyI: 70, rimI: 60, rimPos: V(-1, 2, -1), blur: 1, white: 0.6 }));
shot(1.94, 2.77, u => ({ pose: { headX: 0.08 }, ...face(0, 0.75 - u * 0.12, 0.0), fov: 30, bg: 'black', keyPos: V(0, 3.0, 0.5), keyI: 75, rimPos: V(0, 2.4, -1.4), rimI: 25 }));
shot(2.77, 3.27, u => ({ pose: { headY: 0.75, headX: 0.12 }, ...face(0.9, 0.62 - u * 0.06, 0.03), fov: 32, bg: 'white', keyPos: V(1.5, 2.2, 0.6), keyI: 60, rimPos: V(-1.2, 2.2, -0.8), rimI: 45 }));
shot(3.27, 3.64, u => ({ pose: { headY: 1.0, handHip: true, twist: 0 }, cam: V(1.8, 1.45, 0.9), look: V(0, 1.35, 0), fov: 40, bg: 'white', keyPos: V(-1, 3, 1), keyI: 30, rimPos: V(-1.5, 2, -0.5), rimI: 40, sil: true }));
shot(3.64, 3.97, u => ({ pose: { headX: 0.05 }, ...face(0.1, 0.85 - u * 0.1, -0.05), fov: 32, bg: 'white', keyPos: V(0, 3.2, 0.3), keyI: 55, rimPos: V(0, 2, -1.5), rimI: 70 }));
shot(3.97, 4.17, u => ({ pose: { spread: u }, cam: V(0, 1.4, 2.6 - u * 0.4), look: V(0, 1.3, 0), fov: 44, bg: 'white', keyPos: V(0, 3, 1), keyI: 60, rimPos: V(0, 2, -1.5), rimI: 60, blur: 1, white: 0.5, vert: true }));
shot(4.17, 4.97, u => ({ pose: { spread: 1, headX: 0.0 }, cam: V(0.05, 1.05, 3.6 - u * 0.25), look: V(0, 1.1, 0), fov: 42, bg: 'black', keyPos: V(0, 3.4, 1.0), keyI: 70, rimPos: V(0, 2.0, -1.6), rimI: 70, wings: true }));
shot(4.97, 5.44, u => ({ pose: { flex: true, headY: -0.6 }, cam: V(1.35, 1.75, 0.5 + u * 0.1), look: V(0.45, 1.7, 0), fov: 40, bg: 'white', keyPos: V(1.5, 3, -0.5), keyI: 20, rimPos: V(-1, 2.6, -1), rimI: 40, sil: true }));
shot(5.44, 5.87, u => ({ pose: { headY: -0.9, headX: 0.35, armR: [0, 0.3] }, cam: V(-1.05, 1.78, -0.75), look: V(0.05, 1.62, 0), fov: 38, bg: 'white', keyPos: V(-1.2, 3, 0.6), keyI: 30, rimPos: V(1.5, 2, -1), rimI: 50, sil: true }));
shot(5.87, 6.20, u => ({ pose: { chestUp: 1, headX: -0.2, armL: [0, -0.4], armR: [0, 0.4] }, cam: V(0, 1.05, 1.5 - u * 0.15), look: V(0, 1.45, 0), fov: 46, bg: 'white', keyPos: V(0, 3.4, 0.9), keyI: 90, rimPos: V(0, 2, -1.5), rimI: 60, blur: sm(0.6, 1, u), white: sm(0.75, 1, u) * 0.7 }));
shot(6.20, 7.34, u => ({ pose: { smile: 1, headY: -0.5, headX: -0.1, headZ: 0.06 }, ...face(-0.25, 0.6 - u * 0.1, 0.02), fov: 30, bg: 'black', keyPos: V(-1.7, 2.3, 0.3), keyI: 85, rimPos: V(1.3, 2.2, -1), rimI: 50, pink: 1 }));
shot(7.34, 7.70, u => ({ pose: { headY: -0.3, headX: 0.25, armR: [0, 0.25] }, cam: V(0.55, 1.55, 1.3 - u * 0.1), look: V(0, 1.55, 0), fov: 40, bg: 'black', keyPos: V(1.2, 3.0, 0.3), keyI: 55, rimPos: V(-1.2, 2, -1), rimI: 40, pink: 1 }));
shot(7.70, 8.05, u => ({ pose: { headX: 0.1, armL: [0, -0.3], armR: [0, 0.3] }, cam: V(0, 1.05, 4.2 - u * 0.2), look: V(0, 1.0, 0), fov: 40, bg: 'white', keyPos: V(0, 3, 1), keyI: 15, rimPos: V(0, 2.2, -1.6), rimI: 80, sil: true, pink: 1 }));

window.renderAt = function (t) {
  const s = S.find(x => t >= x.a && t < x.b) || S[S.length - 1]; const u = clamp((t - s.a) / (s.b - s.a));
  // pose first (head position depends on it), then the shot is evaluated again for the final camera
  let p = s.f(u); C.userData.pose(t, p.pose); C.updateMatrixWorld(true); p = s.f(u);
  const white = p.bg === 'white'; back.material.color.setHex(white ? 0xd8d8d8 : 0x050505); scene.fog = new THREE.Fog(white ? 0xd8d8d8 : 0x050505, white ? 2.5 : 4, white ? 9 : 12);
  glow.visible = white || !!p.wings; glow.position.copy(p.look).add(V(0, 0.2, -2.2)); glow.lookAt(p.cam); glow.material.opacity = white ? 0.9 : 0.35; wings.visible = !!p.wings; wings.children.forEach((w, i) => w.material.opacity = 0.35 + 0.25 * Math.sin(t * 9 + i));
  key.position.copy(p.keyPos); key.target.position.copy(p.look); key.intensity = p.keyI * LI; rim.position.copy(p.rimPos); rim.target.position.copy(p.look); rim.intensity = p.rimI * LI;   
  fill.position.copy(p.cam); fill.intensity = p.sil ? 0.03 : 0.12;
  rig.key.intensity = 0; rig.fill.intensity = 0; rig.rim.intensity = 0; rig.hemi.intensity = p.sil ? 0.25 : white ? 0.35 : 0.12; scene.environmentIntensity = 0.12;
  const cam = p.cam.clone().add(shake(t, 0.006)); camera.fov = p.fov; camera.updateProjectionMatrix(); camera.position.copy(cam); camera.lookAt(p.look.clone().add(shake(t + 4, 0.004)));
  camera.rotation.z += Math.sin(t * 0.9) * 0.01;
  // edit overlays
  const fl = (p.white ?? 0); const cutFlash = S.some(x => t >= x.a && t < x.a + 0.05 && x.a > 0) ? 0.18 : 0; flash.style.opacity = Math.max(fl, cutFlash).toFixed(3);
  const pk = p.pink ? 1 : 0; pink.style.opacity = (pk * 0.55).toFixed(3); pinkLift.style.opacity = (pk * 0.6).toFixed(3);
  lens.set({ focusOn: p.blur ? null : (p.look.distanceTo(cam) < 1.2 ? p.look : null), aperture: 0.004, maxblur: 0.01, blur: p.blur ? { x: p.vert ? 0.2 : 1, y: p.vert ? 1 : 0.1, amt: p.blur } : null, grain: 0.06, ca: 0.2, t });
  composer.render();
};
window.DURATION = DUR; window.READY = true;

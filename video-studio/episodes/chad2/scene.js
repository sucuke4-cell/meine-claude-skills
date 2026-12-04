// chad2 — the black-and-white "chad" hype edit (8 s) again, now in OUR usual BLOCK style (user 2026-12-04: "einfach wie immer in unseren Style").
// SILENT — the user adds the TikTok sound from 0:00. Same cut list as chad1 / the reference:
//   0.64 1.13 1.50 1.84 1.94 2.77 3.27 3.64 3.97 4.17 4.97 5.44 5.87 6.20 7.34 7.70 (whip blurs 1.84–1.94, 3.97–4.17, 5.87–6.20; pink from 6.20)
// Character: an own shirtless block bodybuilder (avatars_block shirt 'bare' = drawn pecs + six-pack, muscles 1.5) + 3D pec/ab/delt plates
// for depth under the hard light, full beard (face decal), slick hair. Skills: fine-details (bare torso texture), body-motion/FLEX poses,
// threejs-lighting (one hard key + rim per shot), cinematic-lens (blur, grain), impact-fx (flashes), motion-graphics-styles (B&W + pink duotone).
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { setupStage } from '../../shared/story_kit.js';
import { addLens } from '../../shared/lens_kit.js';
import { makeBlockAvatar, setBlockFace, poseBlock, FLEX } from '../../shared/avatars_block.js';
const DUR = 8.0;
const stage = await setupStage({ vo: {}, duration: DUR }, { far: 80, mood: 'bright', shadowSize: 4, punch: 0.6, vibrance: 0.0, contrast: 0.3 }); const { scene, camera, composer, rig } = stage;
if (stage.bloom) stage.bloom.strength = 0.22;
const lens = addLens(stage);
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (a, b, t) => { const k = clamp((t - a) / (b - a)); return k * k * (3 - 2 * k); };
// ---------- grade (same as chad1): B&W + contrast on the canvas, pink duotone + flashes as overlays ----------
const cv = stage.renderer.domElement; cv.style.filter = 'grayscale(1) contrast(1.3)';
const pink = document.createElement('div'); pink.style.cssText = 'position:absolute;inset:0;pointer-events:none;background:#c8889c;mix-blend-mode:color;opacity:0;z-index:4;'; document.body.appendChild(pink);
const pinkLift = document.createElement('div'); pinkLift.style.cssText = 'position:absolute;inset:0;pointer-events:none;background:#3a1824;mix-blend-mode:lighten;opacity:0;z-index:4;'; document.body.appendChild(pinkLift);
const flash = document.createElement('div'); flash.style.cssText = 'position:absolute;inset:0;pointer-events:none;background:#fff;opacity:0;z-index:5;'; document.body.appendChild(flash);
const back = new THREE.Mesh(new THREE.SphereGeometry(30, 32, 16), new THREE.MeshBasicMaterial({ color: 0x050505, side: THREE.BackSide })); scene.add(back);
const glow = new THREE.Mesh(new THREE.PlaneGeometry(16, 16), new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, map: (() => { const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d'); const gr = g.createRadialGradient(128, 128, 0, 128, 128, 128); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.5, 'rgba(200,200,200,.45)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.fillRect(0, 0, 256, 256); return new THREE.CanvasTexture(c); })() }));
scene.add(glow);
const wings = new THREE.Group(); for (const s of [-1, 1]) for (let i = 0; i < 5; i++) { const w = new THREE.Mesh(new THREE.PlaneGeometry(0.08, 3.2), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.5, depthWrite: false })); w.position.set(s * (0.9 + i * 0.14), 2.0, -0.6); w.rotation.z = s * (0.6 + i * 0.16); wings.add(w); } scene.add(wings);
const key = new THREE.SpotLight(0xffffff, 0, 14, 0.55, 0.45, 1.2); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -0.0004; scene.add(key, key.target);
const rim = new THREE.SpotLight(0xffffff, 0, 14, 0.6, 0.5, 1.2); scene.add(rim, rim.target);
const fill = new THREE.PointLight(0xffffff, 0, 10, 1.6); scene.add(fill);
// ---------- the block chad ----------
const SK = 0xc8946c, Sc = 0.45;
const C = makeBlockAvatar({ seed: 77, scale: Sc, skin: SK, shirt: 'bare', color: SK, sleeve: SK, pants: 0x18181c, shoes: 0x18181c, elbows: true, muscles: 1.5, muscleColor: SK, hair: { style: 'slick', color: 0x161210 }, face: { beard: 0x1e1612, brows: 0x161210 } });
scene.add(C); const P = C.userData.P;
{ const skinM = new THREE.MeshPhysicalMaterial({ color: SK, roughness: 0.38, clearcoat: 0.4, clearcoatRoughness: 0.4 }); const rb = (w, h, d, r) => new RoundedBoxGeometry(w, h, d, 4, r);
  for (const s of [-1, 1]) { const pec = new THREE.Mesh(rb(0.92, 0.55, 0.16, 0.07), skinM); pec.position.set(s * 0.47, 1.5, 0.53); pec.rotation.z = -s * 0.06; pec.castShadow = pec.receiveShadow = true; P.body.add(pec);
    const delt = new THREE.Mesh(rb(1.12, 0.62, 1.12, 0.2), skinM); delt.position.set(0, 0.0, 0); (s < 0 ? P.armL : P.armR).add(delt); delt.castShadow = true;
    const trap = new THREE.Mesh(rb(0.7, 0.35, 0.7, 0.15), skinM); trap.position.set(s * 0.55, 2.0, -0.05); trap.rotation.z = -s * 0.35; P.body.add(trap); }
  P.body.scale.set(1.12, 1, 1.05);
  // 3D block beard (the face-decal beard vanished under the hard light): jaw strips + chin block, mouth stays free
  const bM = new THREE.MeshStandardMaterial({ color: 0x1a1410, roughness: 0.95 }); for (const s of [-1, 1]) { const st = new THREE.Mesh(rb(0.2, 0.62, 0.95, 0.07), bM); st.position.set(s * 0.56, -0.28, 0.12); P.head.add(st); }
  const chin = new THREE.Mesh(rb(1.18, 0.26, 0.34, 0.08), bM); chin.position.set(0, -0.56, 0.47); P.head.add(chin); const jaw = new THREE.Mesh(rb(1.2, 0.3, 1.05, 0.1), bM); jaw.position.set(0, -0.52, 0.06); P.head.add(jaw); }
const HS = 4.6 * Sc;
const LK = window.LK ?? 3.6;   // block materials are matte: the chad1 light levels left everything black (chad2 first stills)
const HP = () => C.position.clone().add(V(0, HS, 0));
const shake = (t, a) => V(Math.sin(t * 7.3) * a + Math.sin(t * 13.1) * a * 0.5, Math.sin(t * 6.1 + 1) * a + Math.sin(t * 11.7) * a * 0.4, 0);
// ---------- poses (block arm keys) ----------
const POSE = { rest: { armLz: -0.12, armRz: 0.12 }, chestHand: { armRx: -1.35, armRz: -0.35, elbowRx: -1.5, elbowRz: -0.4, armLz: -0.1 }, hip: { armRz: 0.75, elbowRz: -1.7, elbowRx: -0.3, armLz: -0.1 },
  spread: { armLz: -1.45, armRz: 1.45, elbowLz: -0.25, elbowRz: 0.25 }, flex: FLEX.doubleBiceps(1), lats: { armLz: -0.45, armRz: 0.45, elbowLz: -0.6, elbowRz: 0.6 } };
const S = []; const shot = (a, b, f) => S.push({ a, b, f });
// face close-up: portrait width is 9/16 of the height → a block head + shoulders needs ≈ 2.3–3 m at fov 32 (chad1 lesson)
const face = (yaw, d, up = 0) => { d *= 1.45; const h = HP(); return { cam: h.clone().add(V(Math.sin(yaw) * d, up, Math.cos(yaw) * d)), look: h.clone().add(V(0, -0.08, 0)) }; };
shot(0.00, 0.64, u => ({ pose: { ...POSE.rest, headY: -0.4, headX: -0.06, headZ: 0.06 }, face: 'grin', ...face(-0.3, 2.3 - u * 0.25, 0.05), fov: 32, bg: 'black', keyPos: V(-2.2, 3.4, 0.6), keyI: 9, rimPos: V(1.8, 3, -1.4), rimI: 6 }));
shot(0.64, 1.13, u => ({ pose: { ...POSE.rest, headX: 0.38, headY: -0.3 }, face: 'stern', cam: V(0.9, 2.15, 3.3 - u * 0.2), look: V(0, 1.85, 0), fov: 38, bg: 'black', keyPos: V(1.0, 4.2, 1.8), keyI: 8, rimPos: V(-1.4, 2.8, -1.6), rimI: 5 }));
shot(1.13, 1.50, u => ({ pose: { ...POSE.lats, headX: -0.25 }, face: 'smug', cam: V(0.2, 0.85, 2.8 - u * 0.2), look: V(0, 1.75, 0), fov: 48, bg: 'black', keyPos: V(0, 4.6, 1.0), keyI: 10, rimPos: V(1.8, 2.8, -1.4), rimI: 5 }));
shot(1.50, 1.84, u => ({ pose: { ...POSE.chestHand, headX: 0.3, headY: 0.45 }, face: 'stern', cam: V(-1.25, 2.0, 2.4 - u * 0.15), look: V(0, 1.85, 0), fov: 40, bg: 'white', keyPos: V(2, 3.6, 1.6), keyI: 7, rimPos: V(-1.6, 3, -1.4), rimI: 6 }));
shot(1.84, 1.94, u => ({ pose: { ...POSE.chestHand, headX: 0.2 }, face: 'stern', cam: V(-1.25 + u * 2.4, 2.0, 2.4), look: V(u * 0.9, 1.85, 0), fov: 42, bg: 'white', keyPos: V(2, 3.6, 1.6), keyI: 9, rimPos: V(-1.4, 3, -1.4), rimI: 7, blur: 1, white: 0.6 }));
shot(1.94, 2.77, u => ({ pose: { ...POSE.rest, headX: 0.06 }, face: 'stern', ...face(0, 2.4 - u * 0.3, 0.0), fov: 32, bg: 'black', keyPos: V(0.3, 4.0, 2.0), keyI: 9, rimPos: V(0, 3.2, -2), rimI: 4 }));
shot(2.77, 3.27, u => ({ pose: { ...POSE.rest, headY: 0.8, headX: 0.1 }, face: 'stern', ...face(1.0, 2.2 - u * 0.15, 0.06), fov: 32, bg: 'white', keyPos: V(2.2, 3.0, 0.8), keyI: 8, rimPos: V(-1.6, 3, -1), rimI: 6 }));
shot(3.27, 3.64, u => ({ pose: { ...POSE.hip, headY: 1.0 }, face: 'smug', cam: V(3.2, 1.55, 1.6), look: V(0, 1.45, 0), fov: 42, bg: 'white', keyPos: V(-1.4, 4, 1.4), keyI: 3, rimPos: V(-2, 3, -0.6), rimI: 6, sil: true }));
shot(3.64, 3.97, u => ({ pose: { ...POSE.rest, headX: 0.04 }, face: 'stern', ...face(0.1, 2.6 - u * 0.25, -0.05), fov: 32, bg: 'white', keyPos: V(0.3, 4.0, 2.0), keyI: 7, rimPos: V(0, 3, -2), rimI: 9 }));
shot(3.97, 4.17, u => ({ pose: POSE.spread, face: 'stern', cam: V(0, 1.4, 4.4 - u * 0.6), look: V(0, 1.4, 0), fov: 44, bg: 'white', keyPos: V(0, 4, 1.4), keyI: 8, rimPos: V(0, 3, -2), rimI: 8, blur: 1, white: 0.5, vert: true }));
shot(4.17, 4.97, u => ({ pose: POSE.spread, face: 'stern', cam: V(0.05, 1.2, 5.6 - u * 0.4), look: V(0, 1.3, 0), fov: 42, bg: 'black', keyPos: V(0, 4.6, 1.4), keyI: 10, rimPos: V(0, 2.8, -2.2), rimI: 9, wings: true }));
shot(4.97, 5.44, u => ({ pose: { ...POSE.flex, headY: -0.5 }, face: 'determined', cam: V(1.7, 2.05, 3.4 - u * 0.15), look: V(0.35, 2.0, 0), fov: 40, bg: 'white', keyPos: V(2, 4, -0.8), keyI: 3, rimPos: V(-1.4, 3.4, -1.4), rimI: 6, sil: true }));
shot(5.44, 5.87, u => ({ pose: { ...POSE.rest, headY: -0.9, headX: 0.3 }, face: 'stern', cam: V(-1.8, 2.25, -1.5), look: V(0.05, 1.95, 0), fov: 40, bg: 'white', keyPos: V(-1.6, 4, 0.8), keyI: 3, rimPos: V(2, 3, -1.4), rimI: 6, sil: true }));
shot(5.87, 6.20, u => ({ pose: { ...POSE.lats, headX: -0.2 }, face: 'smug', cam: V(0, 0.95, 2.9 - u * 0.25), look: V(0, 1.65, 0), fov: 48, bg: 'white', keyPos: V(0, 4.6, 1.2), keyI: 11, rimPos: V(0, 2.8, -2), rimI: 8, blur: sm(0.6, 1, u), white: sm(0.75, 1, u) * 0.7 }));
shot(6.20, 7.34, u => ({ pose: { ...POSE.rest, headY: -0.45, headX: -0.08, headZ: 0.06 }, face: 'grin', ...face(-0.3, 2.3 - u * 0.35, 0.05), fov: 32, bg: 'black', keyPos: V(-2.2, 3.4, 0.6), keyI: 10, rimPos: V(1.8, 3, -1.4), rimI: 7, pink: 1 }));
shot(7.34, 7.70, u => ({ pose: { ...POSE.rest, headY: -0.3, headX: 0.25 }, face: 'stern', cam: V(1.0, 1.75, 2.6 - u * 0.2), look: V(0, 1.75, 0), fov: 40, bg: 'black', keyPos: V(1.8, 4.2, 0.4), keyI: 7, rimPos: V(-1.6, 3, -1.4), rimI: 5, pink: 1 }));
shot(7.70, 8.05, u => ({ pose: POSE.lats, face: 'stern', cam: V(0, 1.25, 6.6 - u * 0.3), look: V(0, 1.2, 0), fov: 40, bg: 'white', keyPos: V(0, 4, 1.4), keyI: 2, rimPos: V(0, 3, -2.2), rimI: 10, sil: true, pink: 1 }));

window.renderAt = function (t) {
  const s = S.find(x => t >= x.a && t < x.b) || S[S.length - 1]; const u = clamp((t - s.a) / (s.b - s.a)); const p = s.f(u);
  const breathe = Math.sin(t * 1.6) * 0.02; poseBlock(C, { ...p.pose, bodyX: (p.pose.bodyX || 0) + breathe * 0.2 }); setBlockFace(C, p.face || 'stern'); C.updateMatrixWorld(true);
  const white = p.bg === 'white'; back.material.color.setHex(white ? 0xd8d8d8 : 0x050505); scene.fog = new THREE.Fog(white ? 0xd8d8d8 : 0x050505, white ? 4 : 6, white ? 14 : 18);
  glow.visible = white || !!p.wings; glow.position.copy(p.look).add(V(0, 0.3, -3)); glow.lookAt(p.cam); glow.material.opacity = white ? 0.9 : 0.35; wings.visible = !!p.wings; wings.children.forEach((w, i) => w.material.opacity = 0.35 + 0.25 * Math.sin(t * 9 + i));
  key.position.copy(p.keyPos); key.target.position.copy(p.look); key.intensity = p.keyI * LK; rim.position.copy(p.rimPos); rim.target.position.copy(p.look); rim.intensity = p.rimI * LK;
  fill.position.copy(p.cam); fill.intensity = p.sil ? 0.1 : 1.2;
  rig.key.intensity = 0; rig.fill.intensity = 0; rig.rim.intensity = 0; rig.hemi.intensity = p.sil ? 0.3 : white ? 0.6 : 0.35; scene.environmentIntensity = 0.12;
  const cam = p.cam.clone().add(shake(t, 0.01)); camera.fov = p.fov; camera.updateProjectionMatrix(); camera.position.copy(cam); camera.lookAt(p.look.clone().add(shake(t + 4, 0.006)));
  camera.rotation.z += Math.sin(t * 0.9) * 0.01;
  const cutFlash = S.some(x => t >= x.a && t < x.a + 0.05 && x.a > 0) ? 0.18 : 0; flash.style.opacity = Math.max(p.white ?? 0, cutFlash).toFixed(3);
  const pk = p.pink ? 1 : 0; pink.style.opacity = (pk * 0.55).toFixed(3); pinkLift.style.opacity = (pk * 0.6).toFixed(3);
  lens.set({ focusOn: p.blur ? null : (p.look.distanceTo(cam) < 3.0 ? p.look : null), aperture: 0.002, maxblur: 0.008, blur: p.blur ? { x: p.vert ? 0.2 : 1, y: p.vert ? 1 : 0.1, amt: p.blur } : null, grain: 0.06, ca: 0.2, t });
  composer.render();
};
window.DURATION = DUR; window.READY = true;

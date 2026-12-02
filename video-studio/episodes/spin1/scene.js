// spin1 — 1:1 remake of the "spin bike dance" meme in our style, NO SOUND (the user adds the original TikTok sound).
// Reference (analysed 2026-12-02): 5.45 s of footage, song ~125 BPM (beats 0.19, 0.70, 1.22 … 5.41 s), lyrics "with a face like that, body like that…".
// Choreography: 0–0.15 tall · 0.25–1.25 deep forward crouch, hips pump on every beat · 1.35–2.4 upright strut, hip thrusts ·
//   2.5–3.5 crouch again, deeper · 3.6–4.6 upright with a twist away · 4.75– crouch. Handheld phone from behind-right.
// Edit look: colours jump per beat (green / blue / red-orange), heavy glow, oversaturated, twinkling 4-point sparkle stars.
// Skills: dance-rig (rig_kit.js: knees/elbows + 2-bone IK, feet on the pedals, hands on the bar), cinematic-lens (DOF, handheld), motion-graphics-styles.
import * as THREE from 'three';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { setupStage } from '../../shared/story_kit.js';
import { makeRig, spinBike, pump, phases, mixPose, twerk } from '../../shared/rig_kit.js';
import { addLens } from '../../shared/lens_kit.js';

const DUR = 6.0, BPM = 125, OFF = 0.19;
const stage = await setupStage({ vo: {}, duration: DUR }, { far: 80, mood: 'bright', shadowSize: 4, vibrance: 0.5, contrast: 0.25 });
const { scene, camera, composer, rig: light } = stage; camera.near = 0.02; if (stage.bloom) { stage.bloom.strength = 0.35; stage.bloom.radius = 0.5; stage.bloom.threshold = 0.82; }
const lens = addLens(stage);
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const rng = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const M = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.6, ...o });
function tex(w, h, draw, rep = [1, 1]) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); return t; }

// ---------- gym: blue rubber floor, mirror wall, colourful wall stripes, speakers, ceiling lights ----------
const floor = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), M(0xffffff, { map: tex(256, 256, (g, w, h) => { g.fillStyle = '#1e4fb8'; g.fillRect(0, 0, w, h); const r = rng(3); for (let i = 0; i < 3000; i++) { g.fillStyle = r() < 0.5 ? 'rgba(255,255,255,.08)' : 'rgba(0,0,40,.12)'; g.fillRect(r() * w, r() * h, 2, 2); } g.strokeStyle = 'rgba(0,0,30,.5)'; g.lineWidth = 3; g.strokeRect(0, 0, w, h); }, [15, 15]), roughness: 0.8 }));
floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
const wallTex = tex(1024, 256, (g, w, h) => { g.fillStyle = '#f0f0e8'; g.fillRect(0, 0, w, h); const cols = ['#ff3a2a', '#ffb020', '#ffe23a', '#3ad84a', '#2a8aff']; cols.forEach((c, i) => { g.fillStyle = c; g.fillRect(0, h * 0.55 + i * 14, w, 10); }); }, [3, 1]);
const backWall = new THREE.Mesh(new THREE.PlaneGeometry(24, 4), M(0xffffff, { map: wallTex })); backWall.position.set(0, 2, -5); scene.add(backWall);
const mirror = new THREE.Mesh(new THREE.PlaneGeometry(10, 2.2), M(0x9ab8d0, { metalness: 0.3, roughness: 0.15, emissive: 0x6a8aa8, emissiveIntensity: 0.35 })); mirror.position.set(-1, 1.35, -4.98); scene.add(mirror);
const sideWall = new THREE.Mesh(new THREE.PlaneGeometry(24, 4), M(0xffffff, { map: wallTex })); sideWall.rotation.y = Math.PI / 2; sideWall.position.set(-6, 2, 0); scene.add(sideWall);
const ceil = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), M(0x2a2a30)); ceil.rotation.x = Math.PI / 2; ceil.position.y = 3.6; scene.add(ceil);
for (let i = 0; i < 8; i++) { const lp = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.05, 0.25), new THREE.MeshBasicMaterial({ color: 0xffffff })); lp.position.set(-4 + (i % 4) * 2.6, 3.55, -3 + Math.floor(i / 4) * 3.5); scene.add(lp); }
for (const [x, z] of [[-3.5, -4.85], [2.5, -4.85]]) { const sp = new THREE.Mesh(new THREE.BoxGeometry(0.4, 0.6, 0.3), M(0x18181c)); sp.position.set(x, 3.0, z); scene.add(sp); }
const fillL = new THREE.PointLight(0xffffff, 4, 14, 1.4); fillL.position.set(1.5, 3.2, 1.5); scene.add(fillL);
const fillB = new THREE.PointLight(0xffe8c0, 2.5, 12, 1.4); fillB.position.set(-2, 3.2, -2.5); scene.add(fillB);

// ---------- hero bike + hero (own character: neon tank top, black shorts, white socks, red sneakers, white sweatband) ----------
const bike = spinBike({ accent: 0xd8262a }); bike.rotation.y = -Math.PI / 2; scene.add(bike);   // front of the bike = world −x (screen left)
const hero = makeRig({ glutes: 1.35, shortsShine: true, skin: 0x7a4a30, shirt: 0xe8ff2a, glowShirt: 0.12, shorts: 0x22222c, shoes: 0xd8262a, socks: 0xf4f4f4, hair: 0x120c0a, band: 0xffffff }); scene.add(hero.group);
// background riders (seated, pedalling, also in the gym's neon shirts) — blurred by the lens, they fill the room like the reference
const riders = []; { const r = rng(9); const spots = [[-1.6, -2.2], [-0.1, -2.6], [1.4, -2.4], [-3.0, -1.0], [-3.2, 0.9], [2.8, -0.6]];
  spots.forEach(([x, z], i) => { const b = spinBike({ accent: [0x2a6aff, 0xd8262a, 0x3ad84a][i % 3] }); b.position.set(x, 0, z); b.rotation.y = -Math.PI / 2 + (r() - 0.5) * 0.3; scene.add(b);
    const rg = makeRig({ skin: [0xc89a7a, 0x8a5a3c, 0xe8c0a0, 0x5a3a28][i % 4], shirt: [0xe8ff2a, 0x2a2a30, 0xe8ff2a, 0xff5a8a, 0xe8ff2a, 0xffffff][i], shorts: 0x18181c, shoes: 0xf4f4f4, band: [0xff3a2a, 0xffffff][i % 2], glowShirt: 0.05 });
    scene.add(rg.group); riders.push({ b, rg, ph: r() * 6, sp: 1.3 + r() * 0.6 }); }); }

// ---------- choreography (bike-local: +z = forward, y up, +x = rider's left) ----------
const P = {
  tall:   { y: 1.02, z: -0.14, pitch: 0.12, sp: 0.1, hp: 0.0, yaw: 0, sy: 0 },
  crouch: { y: 0.9, z: -0.30, pitch: 0.62, sp: 0.38, hp: -0.55, yaw: 0, sy: 0 },
  deep:   { y: 0.85, z: -0.34, pitch: 0.72, sp: 0.42, hp: -0.65, yaw: 0, sy: 0 },
  twist:  { y: 1.0, z: -0.16, pitch: 0.18, sp: 0.12, hp: -0.05, yaw: 0.4, sy: 0.35 },
};
const PH = [[-1, 0.15, 'tall'], [0.25, 1.28, 'crouch'], [1.38, 2.42, 'tall'], [2.5, 3.52, 'deep'], [3.62, 4.62, 'twist'], [4.74, 9, 'crouch']];
const toW = v => bike.localToWorld(v.clone());

// ---------- edit look: per-beat colour jumps + saturation (shader at the end of the chain) ----------
const edit = new ShaderPass({ uniforms: { tDiffuse: { value: null }, hue: { value: 0 }, sat: { value: 1.6 }, tint: { value: new THREE.Color(1, 1, 1) }, glow: { value: 0.2 } },
  vertexShader: 'varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }',
  fragmentShader: `uniform sampler2D tDiffuse; uniform float hue, sat, glow; uniform vec3 tint; varying vec2 vUv;
    vec3 hueRot(vec3 c, float a){ const mat3 toY=mat3(0.299,0.596,0.211, 0.587,-0.274,-0.523, 0.114,-0.322,0.312); const mat3 toR=mat3(1.0,1.0,1.0, 0.956,-0.272,-1.106, 0.621,-0.647,1.703);
      vec3 y=toY*c; float h=atan(y.z,y.y)+a; float ch=length(y.yz); return toR*vec3(y.x, ch*cos(h), ch*sin(h)); }
    void main(){ vec4 c=texture2D(tDiffuse,vUv); vec3 col=hueRot(c.rgb,hue); float l=dot(col,vec3(0.299,0.587,0.114)); col=mix(vec3(l),col,sat);
      col*=tint; col+=glow*smoothstep(0.55,1.0,l); vec2 d=vUv-0.5; col*=1.0-dot(d,d)*0.9; gl_FragColor=vec4(col,c.a); }` });
composer.addPass(edit);
// colour per beat like the reference (green / blue / red-orange / original …), changes ON the beat
// small hue turns + colour tints (big hue turns made the neon shirt pink/purple — the reference keeps it yellow)
const LOOKS = [[0.15, [0.85, 1.18, 0.78]], [-0.2, [0.82, 0.95, 1.28]], [0.25, [1.25, 0.92, 0.72]], [0.0, [1.0, 1.0, 1.0]], [-0.15, [0.9, 1.05, 1.22]], [0.2, [1.2, 1.08, 0.8]]];
// sparkles: 4-point stars that pop on beats (screen space, in front of the camera)
const starTex = tex(128, 128, (g) => { g.translate(64, 64); const gr = g.createRadialGradient(0, 0, 0, 0, 0, 64); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.15, 'rgba(255,255,255,.6)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr;
  for (const r of [0, Math.PI / 2]) { g.save(); g.rotate(r); g.beginPath(); g.moveTo(-64, 0); g.quadraticCurveTo(0, 4, 64, 0); g.quadraticCurveTo(0, -4, -64, 0); g.fill(); g.restore(); } g.beginPath(); g.arc(0, 0, 10, 0, 7); g.fill(); });
const stars = Array.from({ length: 34 }, (_, i) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: starTex, transparent: true, blending: THREE.AdditiveBlending, depthTest: false, depthWrite: false })); s.renderOrder = 999; camera.add(s); return s; });
const sr = rng(77), starP = stars.map(() => ({ x: (sr() - 0.5) * 0.95, y: (sr() - 0.5) * 1.7, off: sr(), sz: 0.02 + sr() * 0.05 }));

const shake = (t, a) => V(Math.sin(t * 2.3) * 0.6 + Math.sin(t * 5.1 + 1) * 0.3 + Math.sin(t * 11.7) * 0.1, Math.sin(t * 2.9 + 2) * 0.5 + Math.sin(t * 7.3) * 0.25, Math.sin(t * 1.7 + 4) * 0.4).multiplyScalar(a);

window.renderAt = (t) => { const RAW = window.RAW;
  // ----- hero -----
  const w = phases(t, PH, 0.12), p = mixPose(w, P), pmp = pump(t, BPM, OFF, 3), crouchW = (w.crouch || 0) + (w.deep || 0);
  const ang = (t * BPM / 60) * Math.PI;                                                    // one crank turn every 2 beats
  const [pedL, pedR] = bike.userData.crank(ang);
  // on the beat: crouch → hips pump down + back (butt out); upright → hip thrust forward + chest pop
  const py = p.y - crouchW * pmp * 0.06 + (1 - crouchW) * pmp * 0.015, pz = p.z - crouchW * pmp * 0.05 + (1 - crouchW) * pmp * 0.05;
  const sway = Math.sin((t - OFF) * BPM / 60 * Math.PI) * 0.06;                            // side-to-side with the pedal strokes
  const tw = twerk(t, BPM, OFF, crouchW * 1.0 + (1 - crouchW) * 0.35);   // full twerk in the crouch, small hip wiggle when upright
  const pelL = V(sway * 0.5 + tw.side * 0.035, py + tw.dy, pz + tw.dz);
  bike.updateMatrixWorld(true);
  hero.pose({ pelvis: toW(pelL), pelvisRot: [p.pitch - (1 - crouchW) * pmp * 0.18 + crouchW * pmp * 0.05 + tw.pitch, -Math.PI / 2 + p.yaw + tw.yaw, sway + tw.roll], jiggle: tw.jiggle, jiggleSide: tw.side,
    spine: [p.sp + crouchW * pmp * 0.12, p.sy + sway * 0.6, -sway * 1.4], head: [p.hp + pmp * 0.12, -p.sy * 0.5, sway * 0.5],
    footL: toW(pedL), footR: toW(pedR), handL: toW(V(0.22, 1.1, 0.52)), handR: toW(V(-0.22, 1.1, 0.52)),
    kneePole: toW(V(0, 1.1, 0.9)), elbowPole: toW(V(0, 0.6 + crouchW * 0.6, -0.4)), footDir: V(-1, 0, 0) });
  // ----- background riders, seated pedalling -----
  riders.forEach(({ b, rg, ph, sp }) => { b.updateMatrixWorld(true); const [l, r] = b.userData.crank(t * sp * Math.PI * 2 + ph); const yaw = b.rotation.y; const tw = v => b.localToWorld(v.clone());
    rg.pose({ pelvis: tw(V(0, 0.98, -0.3)), pelvisRot: [0.35, yaw, 0], spine: [0.35 + Math.sin(t * sp * 6 + ph) * 0.03, 0, 0], head: [-0.25, 0, 0], footL: tw(l), footR: tw(r),
      handL: tw(V(0.22, 1.1, 0.52)), handR: tw(V(-0.22, 1.1, 0.52)), kneePole: tw(V(0, 1.1, 0.9)), elbowPole: tw(V(0, 0.8, -0.4)), footDir: V(Math.sin(yaw), 0, Math.cos(yaw)) }); });
  // ----- handheld phone, behind-right of the rider, little punch-ins on some beats -----
  const bi = Math.max(0, Math.floor((t - OFF) * BPM / 60));
  const punch = pump(t, BPM, OFF, 6) * (bi % 2 ? 0.05 : 0.02);
  const look = V(0.0, 1.05 - crouchW * 0.06, 0.0);
  const cam = V(2.15, 1.38, 1.35).lerp(look, punch).add(shake(t, 0.035));
  camera.position.copy(cam); camera.lookAt(look.add(shake(t + 3, 0.03))); camera.rotation.z += Math.sin(t * 1.9) * 0.05 + shake(t + 9, 0.6).x * 0.05;
  camera.fov = 52 - punch * 40; camera.updateProjectionMatrix();
  light.update(camera, V(0, 1, 0), 'bright');
  // ----- edit look -----
  const L = LOOKS[bi % LOOKS.length]; edit.uniforms.hue.value = L[0]; edit.uniforms.tint.value.setRGB(...L[1]); edit.uniforms.sat.value = 1.35 + pmp * 0.2; edit.uniforms.glow.value = 0.06 + pmp * 0.06;
  stars.forEach((s, i) => { const q = starP[i], k = ((t * BPM / 60 * 0.5 + q.off) % 1); const a = Math.max(0, Math.sin(k * Math.PI)) ** 3;
    s.position.set(q.x, q.y, -1); s.scale.setScalar(q.sz * (0.4 + a) ); s.material.opacity = a * 0.95; s.material.rotation = k * 0.8; });
  lens.set({ focusOn: toW(pelL), aperture: 0.0012, maxblur: 0.006, grain: 0.03, ca: 0.5, t });
  if (RAW) { edit.enabled = false; lens.set({}); stars.forEach(s => s.visible = false); }
  composer.render();
};
window.DURATION = DUR; window.READY = true;

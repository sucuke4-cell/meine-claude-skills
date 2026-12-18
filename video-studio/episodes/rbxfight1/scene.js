// rbxfight1 (2026-12-18): first fight of the new workflow (decision 2026-12-18):
// arena layout from Roblox Studio (layout.json), gear + pillars + crater from Blender (models/*.glb), animation + film in three.js.
// Skill fight-choreo: anticipation → snap strike → hit-stop → follow-through; one red impact frame (turning point = uppercut);
// exchange → advantage (rival) → reversal (hero) → finisher (air axe kick → slam into the crater). Everything is a pure function of t.
const TL = await (await fetch('./timeline.json')).json();
const LAYOUT = await (await fetch('./layout.json')).json();
import * as THREE from 'three';
import { v3 } from '../../shared/world_kit.js';
import { makeBlockAvatar, setBlockFace } from '../../shared/avatars_block.js';
import { setupStage, storyTools } from '../../shared/story_kit.js';
import { track2, placeG, speedTunnel, redImpact, whiteFlash } from '../../shared/fight_kit.js';
import { hitTime } from '../../shared/impact_fx.js';
import { buildRobloxLayout, dressR6 } from '../../shared/roblox_kit.js';

const stage = await setupStage(TL, { mood: 'night' }); const { scene, camera } = stage;
const T = storyTools(stage, TL, {});
scene.background = new THREE.Color(0x070a18); scene.fog = new THREE.FogExp2(0x141a30, 0.028);
{ const g = new THREE.BufferGeometry(), n = 900, p = new Float32Array(n * 3); for (let i = 0; i < n; i++) { const a = Math.random() * Math.PI * 2, e = 0.08 + Math.random() * 1.3, r = 120; p.set([Math.cos(a) * Math.cos(e) * r, Math.sin(e) * r, Math.sin(a) * Math.cos(e) * r], i * 3); }
  g.setAttribute('position', new THREE.BufferAttribute(p, 3)); scene.add(new THREE.Points(g, new THREE.PointsMaterial({ color: 0xdfe6ff, size: 0.35, fog: false }))); }
const W = await buildRobloxLayout(scene, LAYOUT, { S: 0.3, lightScale: 12 });
scene.add(new THREE.HemisphereLight(0x8a9ad8, 0x2a2430, 1.1));

// ---------- fighters (R6 blocks + Blender gear) ----------
const eyes = (av, color) => { for (const x of [-0.27, 0.27]) { const e = new THREE.Mesh(new THREE.BoxGeometry(0.26, 0.12, 0.04), new THREE.MeshBasicMaterial({ color })); e.position.set(x, 0.08, 0.6); av.userData.P.head.add(e); } };
const hero = makeBlockAvatar({ seed: 3, skin: 0xb07a5a, color: 0x202228, sleeve: 0x202228, pants: 0x2d3040, shoes: 0xe6e6eb, scale: 0.3 });
const rival = makeBlockAvatar({ seed: 8, skin: 0xcd9e80, color: 0x961c20, sleeve: 0x961c20, pants: 0x1c1a1e, shoes: 0x282426, gloves: 0x191618, scale: 0.3 });
scene.add(hero, rival); setBlockFace(hero, 'angry'); setBlockFace(rival, 'angry'); eyes(hero, 0x7ad0ff); eyes(rival, 0xff4a3a);
await dressR6(hero, [{ glb: 'HeroHood', on: 'head' }, { glb: 'HeroScarf', on: 'body', at: [0, 2.0, 0] }]);
await dressR6(rival, [{ glb: 'RivalHeadGear', on: 'head' }, { glb: 'RivalPad', on: 'armR', at: [-0.05, 0, 0] }, { glb: 'RivalPad', on: 'armL', at: [0.05, 0, 0], mirror: true }]);
const crater = W.root.getObjectByName('Crater'); const CRX = crater ? crater.position.x : 0.66;

// ---------- choreography (scene time s) ----------
const PI = Math.PI, HR = PI / 2, RR = -PI / 2, F2 = -2 * PI;
const LIE = { lx: -2.3, lz: -0.6, rx: -1.9, rz: 0.9, llx: 0.15, llz: -0.15, rlx: -0.2, rlz: 0.2, hx: -0.25, hy: 0.4 };       // on the back (no bx lean, else the torso sinks into the floor)
const SIT = { bx: 0.5, lx: -0.6, lz: -0.3, rx: -0.75, rz: 0.4, llx: -1.35, llz: -0.2, rlx: -1.15, rlz: 0.25, hx: 0.55, hy: -0.2 }; // beaten, sitting (no split kneel on rigid legs)
const SMIRK = { bx: 0.1, by: 0.3, lx: -1.2, lz: -0.2, rx: -0.5, rz: 0.35, llx: -0.35, llz: -0.15, rlx: 0.35, rlz: 0.15, hx: 0.22, hy: 0.35, drop: 0.08 };
const H = (t, p, x, o = {}) => ({ t, p, pos: [x, o.y ?? 0, 0], ry: HR, rx: o.rx ?? 0, ...o });
const R = (t, p, x, o = {}) => ({ t, p, pos: [x, o.y ?? 0, 0], ry: RR, rx: o.rx ?? 0, ...o });
const HK = track2([
  H(0, 'guard', -1.5), H(2.3, 'guard', -1.5), H(2.5, 'block', -1.45), H(2.66, 'block', -1.62, { ease: 'snap' }), H(3.05, 'guard', -1.6),
  H(3.3, 'dodgeBack', -1.85, { ease: 'snap' }), H(3.6, 'guard', -1.55), H(3.68, 'crouch', -1.45), H(3.8, 'punchR', -1.15, { ease: 'snap', hard: true }),
  H(4.3, 'guard', -1.25), H(4.8, 'guard', -1.25), H(4.92, 'recoil', -1.5, { y: 0.15, ease: 'snap', air: true }), H(5.45, 'fly', -3.3, { arc: 0.7, air: true }),
  H(5.7, 'land', -3.75, { ease: 'snap' }), H(6.3, 'land', -3.9), H(7.0, 'land', -3.9), H(7.3, 'guard', -3.8), H(7.5, 'dash', -3.3), H(7.92, 'dash', -1.2, { ease: 'linear' }),
  H(8.02, 'clawL', -1.0, { ease: 'snap', hard: true }), H(8.14, 'guard', -0.95), H(8.27, 'punchR', -0.85, { ease: 'snap', hard: true }), H(8.4, 'guard', -0.8),
  H(8.52, 'clawL', -0.7, { ease: 'snap', hard: true }), H(8.85, 'crouch', -0.65), H(9.02, 'uppercut', -0.45, { ease: 'snap', hard: true }), H(9.35, 'uppercut', -0.4),
  H(9.5, 'crouch', -0.4), H(9.8, 'tuck', -0.2, { y: 1.3, rx: -PI, air: true }), H(10.15, 'tuck', 0.0, { y: 2.7, rx: F2, air: true }),
  H(10.38, 'airKick', 0.1, { y: 2.9, rx: F2, air: true }), H(10.5, 'airKick', 0.2, { y: 2.75, rx: F2, air: true, ease: 'snap' }),
  H(10.95, 'land', CRX - 1.9, { rx: F2, ease: 'snap' }), H(11.7, 'land', CRX - 1.9, { rx: F2 }), H(12.4, 'walkHero', CRX - 1.9, { rx: F2 }), H(13.2, 'walkHero', CRX - 1.9, { rx: F2 })]);
const RKt = track2([
  R(0, 'guard', 1.5), R(1.9, 'guard', 1.5), R(2.3, 'dash', 0.2), R(2.45, 'crouch', -0.15), R(2.6, 'punchR', -0.45, { ease: 'snap', hard: true }), R(2.95, 'guard', -0.35),
  R(3.12, 'crouch', -0.35), R(3.3, 'clawL', -0.6, { ease: 'snap', hard: true }), R(3.65, 'guard', -0.5), R(3.78, 'guard', -0.5), R(3.9, 'recoil', -0.2, { ease: 'snap' }),
  R(4.25, 'guard', -0.15), R(4.55, 'crouch', -0.2), R(4.85, 'airKick', -0.45, { y: 0.25, ease: 'snap', hard: true, air: true }), R(5.25, 'land', -0.5), R(5.7, 'guard', -0.5),
  R(6.0, SMIRK, -0.5), R(7.0, SMIRK, -0.5), R(7.5, 'guard', -0.5), R(7.95, 'block', -0.5), R(8.06, 'recoil', -0.35, { ease: 'snap' }), R(8.2, 'block', -0.3),
  R(8.31, 'recoil', -0.15, { ease: 'snap' }), R(8.45, 'block', -0.1), R(8.56, 'recoil', 0.1, { ease: 'snap' }), R(8.95, 'recoil', 0.15),
  R(9.05, 'fly', 0.25, { y: 0.4, air: true, ease: 'snap' }), R(9.6, 'fly', 0.4, { y: 2.0, rx: 0.6, air: true }), R(10.35, 'fly', 0.5, { y: 2.7, rx: 1.0, air: true }),
  R(10.5, 'fly', 0.5, { y: 2.65, rx: 1.0, air: true }), R(10.56, 'recoil', 0.45, { y: 2.4, rx: -0.6, air: true, ease: 'snap' }),
  R(10.8, LIE, CRX - 0.75, { y: 0.16, rx: -PI / 2, air: true, ease: 'snap' }), R(11.6, LIE, CRX - 0.75, { y: 0.16, rx: -PI / 2, air: true }),
  R(12.5, SIT, CRX - 0.5), R(13.2, SIT, CRX - 0.5)]);
const END = 13.2;
const HITS = [2.6, 3.8, 4.85, 8.02, 8.27, 8.52, 9.02, 10.5, 10.8];
const BIG = { 4.85: 0.09, 9.02: 0.12, 10.5: 0.1, 10.8: 0.16 };           // camera shake amplitude per hit (world units)
const SLOW0 = 9.55, SLOW1 = 10.6, SLOW = 0.45;
const sceneTime = t => { const tw = t < SLOW0 ? t : t < SLOW0 + (SLOW1 - SLOW0) / SLOW ? SLOW0 + (t - SLOW0) * SLOW : SLOW1 + (t - SLOW0 - (SLOW1 - SLOW0) / SLOW); return Math.min(END, hitTime(tw, HITS, { hold: 0.08 })); };
export const realTime = s => s < SLOW0 ? s : s < SLOW1 ? SLOW0 + (s - SLOW0) / SLOW : s + (SLOW1 - SLOW0) / SLOW - (SLOW1 - SLOW0);
window.SOUND_CUES = [['dash', 2.25], ['whoosh', 2.45], ['block', 2.6], ['whoosh', 3.15], ['whoosh', 3.72], ['punch', 3.8], ['whoosh_big', 4.6], ['kick_hit', 4.85],
  ['body_land', 5.7], ['dash', 7.5], ['punch', 8.02], ['punch', 8.27], ['punch', 8.52], ['uppercut', 9.02], ['jump', 9.6], ['whoosh_big', 10.38], ['kick_hit', 10.5],
  ['slam', 10.8], ['land', 10.95]].map(([n, s]) => [n, +realTime(s).toFixed(3)]);

// ---------- effects: sparks, dust, shock rings (deterministic per t) ----------
const hsh = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const torso = av => { av.updateMatrixWorld(true); return av.userData.P.body.localToWorld(new THREE.Vector3(0, 1, 0)); };
const headW = av => { av.updateMatrixWorld(true); return av.userData.P.head.getWorldPosition(new THREE.Vector3()); };
function poseAt(s) { placeG(hero, HK(s), { lag: HK(s - 0.05) }); placeG(rival, RKt(s), { lag: RKt(s - 0.05) }); }
const hitAt = (s0, tgt) => { poseAt(s0); const a = torso(tgt === 'H' ? hero : rival), b = torso(tgt === 'H' ? rival : hero); return a.add(b.sub(a).setLength(0.3)); };
const BURSTS = [], RINGS = [];
const burst = (t0, pos, col, n, speed, life, size = 0.07, add = true) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3));
  const m = new THREE.PointsMaterial({ color: col, size, transparent: true, depthWrite: false, blending: add ? THREE.AdditiveBlending : THREE.NormalBlending, fog: false });
  const p = new THREE.Points(g, m); p.frustumCulled = false; p.visible = false; scene.add(p); BURSTS.push({ t0, pos, n, speed, life, p, k: BURSTS.length }); };
const ring = (t0, pos, col, speed = 6, life = 0.45) => { const m = new THREE.Mesh(new THREE.RingGeometry(0.9, 1.0, 64), new THREE.MeshBasicMaterial({ color: col, transparent: true, side: THREE.DoubleSide, depthWrite: false, blending: THREE.AdditiveBlending, fog: false }));
  m.rotation.x = -PI / 2; m.position.copy(pos); m.visible = false; scene.add(m); RINGS.push({ t0, m, speed, life }); };
for (const [t0, tgt, n, col] of [[2.6, 'H', 22, 0xffd090], [3.8, 'R', 26, 0xffc070], [4.85, 'H', 50, 0xffffff], [8.02, 'R', 18, 0xffb060], [8.27, 'R', 18, 0xffb060], [8.52, 'R', 28, 0xffc070], [9.02, 'R', 60, 0xff5040], [10.5, 'R', 55, 0x9ad8ff]]) {
  const p = hitAt(t0, tgt); burst(t0, p, col, n, n > 40 ? 3.2 : 2.2, 0.35); burst(t0, p, 0xffffff, Math.round(n / 3), 1.2, 0.18, 0.16); }
{ const p = v3(CRX, 0.06, 0); burst(10.8, p, 0x8a8696, 90, 1.6, 1.3, 0.28, false); burst(10.8, p.clone().setY(0.2), 0xffe0b0, 60, 3.0, 0.45); ring(10.8, p, 0xffffff, 7, 0.5); ring(10.88, p, 0x9ad8ff, 4.5, 0.6);
  ring(4.87, v3(-1.6, 0.04, 0), 0xffc080, 3, 0.35); burst(5.7, v3(-3.75, 0.05, 0), 0x8a8696, 30, 0.8, 0.8, 0.2, false); }
function updateFX(s) {
  for (const B of BURSTS) { const d = s - B.t0; B.p.visible = d >= 0 && d < B.life; if (!B.p.visible) continue; const a = B.p.geometry.attributes.position;
    for (let i = 0; i < B.n; i++) { const u = hsh(B.k * 97 + i), w = hsh(B.k * 31 + i * 7), r = hsh(B.k * 13 + i * 3); const th = u * 2 * PI, ph = Math.acos(2 * w - 1), sp = B.speed * (0.4 + 0.6 * r);
      const dir = v3(Math.sin(ph) * Math.cos(th), Math.abs(Math.cos(ph)) * 0.8 + 0.1, Math.sin(ph) * Math.sin(th)); const e = d * (1 - 0.5 * d / B.life);
      a.setXYZ(i, B.pos.x + dir.x * sp * e, Math.max(0.02, B.pos.y + dir.y * sp * e - 2.5 * d * d), B.pos.z + dir.z * sp * e); }
    a.needsUpdate = true; B.p.material.opacity = 1 - d / B.life; }
  for (const Rg of RINGS) { const d = s - Rg.t0; Rg.m.visible = d >= 0 && d < Rg.life; if (!Rg.m.visible) continue; Rg.m.scale.setScalar(0.2 + d * Rg.speed); Rg.m.material.opacity = 0.9 * (1 - d / Rg.life); }
}

// ---------- camera shots (scene time) ----------
const lerp = (a, b, u) => a + (b - a) * Math.min(1, Math.max(0, u));
const SHOTS = [
  [0, 1.6, (u, S) => [v3(lerp(-1.2, 1.0, u), lerp(1.1, 1.0, u), lerp(7.4, 6.4, u)), v3(0, 0.75, 0), 50, 0.12]],
  [1.6, 2.2, (u, S) => [S.Hh.clone().add(v3(0.95, 0.05, 0.5 + u * 0.1)), S.Hh, 34, -0.08]],
  [2.2, 3.0, (u, S) => [S.mid.clone().add(v3(0.3 + u * 0.3, 0.55, 4.2)), S.mid.clone().add(v3(0, 0.1, 0)), 50, 0.1]],
  [3.0, 3.55, (u, S) => [S.mid.clone().add(v3(-0.4, -0.15, 3.3)), S.mid.clone().add(v3(0, 0.35, 0)), 56, -0.16]],
  [3.55, 4.4, (u, S) => [S.H.clone().add(v3(-1.4, 0.75, 1.15)), S.R, 48, 0.06]],
  [4.4, 5.15, (u, S) => [S.mid.clone().add(v3(0.2, -0.05, 4.6)), S.mid.clone().add(v3(0, 0.3, 0)), 56, 0.18]],
  [5.15, 6.0, (u, S) => [S.H.clone().add(v3(0.4, 0.4, 3.2)), S.H, 50, -0.1]],
  [6.0, 7.0, (u, S) => [S.Rh.clone().add(v3(-0.95, -0.25, 0.6 + u * 0.12)), S.Rh, 36, 0.12]],
  [7.0, 7.95, (u, S) => [S.H.clone().add(v3(-1.2, 0.45, 1.6)), S.H.clone().add(v3(1.5, 0, 0)), 56, 0.1]],
  [7.95, 8.85, (u, S) => { const a = lerp(1.1, 1.9, u); return [S.R.clone().add(v3(Math.cos(a) * 2.4, 0.5, Math.sin(a) * 2.4)), S.mid, 52, -0.08]; }],
  [8.85, 9.55, (u, S) => [S.mid.clone().add(v3(0.4, -0.3, 3.4)), S.mid.clone().add(v3(0, 0.8, 0)), 58, -0.2]],
  [9.55, 10.65, (u, S) => { const m = S.H.clone().add(S.R).multiplyScalar(0.5); return [m.clone().add(v3(0.5, -2.0, 4.6)), m, 56, 0.1]; }],
  [10.65, 11.5, (u, S) => [v3(CRX + 2.2, 3.4, 4.0), v3(CRX - 0.4, 0, 0), 52, 0]],
  [11.5, 12.3, (u, S) => [S.H.clone().add(v3(-3.4, 0.2, 1.9)), S.H.clone().add(v3(1.6, -0.2, 0)), 50, 0.08]],
  [12.3, 99, (u, S) => [S.mid.clone().add(v3(0, 0.35, lerp(4.4, 3.6, u))), S.mid.clone().add(v3(0, -0.15, 0)), 48, 0.05]],
];

window.renderAt = function (t) {
  T.begin(t);
  const s = sceneTime(t);
  poseAt(s);
  if (crater) crater.visible = s >= 10.8;
  W.update(t); updateFX(s);
  const S = { H: torso(hero), R: torso(rival), Hh: headW(hero), Rh: headW(rival) }; S.mid = S.H.clone().add(S.R).multiplyScalar(0.5);
  const sh = SHOTS.find(x => s >= x[0] && s < x[1]) || SHOTS[SHOTS.length - 1];
  let [cam, look, fov, roll] = sh[2]((s - sh[0]) / (sh[1] - sh[0]), S);
  let shake = 0; for (const h of HITS) { const d = s - h; if (d >= 0 && d < 0.5) shake = Math.max(shake, (BIG[h] ?? 0.03) * Math.exp(-d * 9)); }
  if (shake) cam = cam.clone().add(v3(Math.sin(t * 91) * shake, Math.sin(t * 77 + 1) * shake, Math.sin(t * 63 + 2) * shake * 0.5));
  if (cam.y < 0.12) cam.y = 0.12;
  camera.position.copy(cam); camera.up.set(Math.sin(roll), Math.cos(roll), 0); camera.lookAt(look); camera.updateMatrixWorld();
  speedTunnel(t, s > 7.45 && s < 7.95 ? 0.7 : 0, { y: 900 });
  redImpact(t, s >= 9.02 && s < 9.12);
  whiteFlash(s, [4.85, 10.5, 10.8], { max: 0.5 });
  // fight-choreo §4: light by distance — near cameras blew the rival's pale face + white headband out
  const camFill = Math.min(7, Math.max(0.8, (cam.distanceTo(look) - 1) * 2.4));
  return T.finish(t, { cam, look, fov, raw: true }, { mood: 'night', night: true, camFill, bloom: 0.5 });
};
window.__scene = scene; window.DURATION = TL.duration; window.READY = true;

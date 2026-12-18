// level0 fight v3 (2026-12-18): longer, with twin shadow daggers. Refs (techniques only): R6 cutscene fight (whole-body moves, Dutch angles,
// red impact frame), anime dagger cutscene (weapon reveal floating in the air, dash smoke streak, crisscross slash barrage with sparks,
// hero pose from behind), energy fight (negative impact frame, cosmic star-burst frame, white ring shockwaves, crater slam).
// Covers fight time 0–N s; at N the old tail (catch → shatter → punch → kneel) takes over with the same positions as before.
import * as THREE from 'three';
import { track, place, speedTunnel, redImpact, whiteFlash, cosmicFrame } from '../../shared/fight_kit.js';
import { animeImpact } from '../../shared/impact_fx.js';
export const N3 = 14.0;
export const HITS3 = [2.95, 3.8, 4.45, 4.65, 5.85, 9.0, 9.5, 10.95, 13.0];
const PI = Math.PI, R2 = -2 * PI, R4 = -4 * PI, KX = 600, KZb = -8.0;
const ring6 = [0.4, 2.6, 4.7, 1.5, 3.7, 5.6].map(a => [KX + Math.sin(a) * 1.35, KZb + Math.cos(a) * 1.35, Math.atan2(-Math.sin(a), -Math.cos(a))]);
const RK = [
  { t: 0, p: 'crouch', pos: [600, 0, -4.0], ry: PI }, { t: 0.6, p: 'crouch', pos: [600, 0, -4.0], ry: PI },
  { t: 1.2, p: { bx: -0.1, lx: -0.5, lz: -0.7, rx: -0.5, rz: 0.7, hx: -0.2, llz: -0.2, rlz: 0.2, drop: 0.05 }, pos: [600, 0, -4.0], ry: PI },   // arms open: the daggers rise
  { t: 2.05, p: { bx: 0.1, lx: -1.3, lz: -0.3, rx: -1.3, rz: 0.3, llz: -0.2, rlz: 0.2, drop: 0.1 }, pos: [600, 0, -4.0], ry: PI, ease: 'snap' },   // catches them
  { t: 2.4, p: 'crouch', pos: [600, 0, -4.1], ry: PI },
  { t: 2.75, p: 'dash', pos: [600.3, 0, -6.6], ry: PI, ease: 'snap' },
  { t: 2.95, p: { ...{ bx: 0.7, by: -0.4, rx: -1.0, rz: 0.9, lx: 0.6, lz: -0.4, llx: -1.1, llz: -0.3, rlx: 0.9, rlz: 0.3, hx: -0.4, drop: 0.45 } }, pos: [601.2, 0, -7.7], ry: PI, ease: 'snap' },   // ducks under the chop, cuts the leg
  { t: 3.05, p: 'crouch', pos: [601.2, 0, -7.7], ry: -2.6 },
  { t: 3.55, p: 'tuck', pos: [599.4, 0, -9.6], ry: -2.6 + 0.5, rx: R2, arc: 1.9, ease: 'linear' },
  { t: 3.65, p: 'clawL', pos: [599.6, 0, -9.5], ry: 0.25, rx: R2, ease: 'snap' }, { t: 3.8, p: 'followR', pos: [599.7, 0, -9.35], ry: 0.25, rx: R2, ease: 'snap' },
  { t: 4.0, p: 'clawR', pos: [600, 0, -9.3], ry: 0, rx: R2, ease: 'snap' }, { t: 4.2, p: 'clawL', pos: [600, 0, -9.2], ry: 0, rx: R2, ease: 'snap' },
  { t: 4.4, p: 'clawR', pos: [600, 0, -9.1], ry: 0, rx: R2, ease: 'snap' }, { t: 4.6, p: 'followR', pos: [600, 0, -9.0], ry: 0, rx: R2, ease: 'snap' },
  { t: 4.75, p: 'block', pos: [600, 0, -9.1], ry: 0, rx: R2 }, { t: 5.7, p: 'block', pos: [600, 0, -9.3], ry: 0, rx: R2 },
  { t: 5.85, p: { bx: -0.45, lx: -1.0, lz: -0.6, rx: -0.6, rz: 0.7, llx: 0.4, rlx: -1.6, hx: 0.1, drop: 0.05 }, pos: [600, 0, -9.0], ry: 0, rx: R2, ease: 'snap' },   // push kick
  { t: 6.3, p: 'guard', pos: [600, 0, -9.2], ry: 0, rx: R2 }, { t: 6.9, p: 'crouch', pos: [600, 0, -9.3], ry: 0, rx: R2 },
  { t: 7.0, p: 'dash', pos: [601.6, 0, -9.0], ry: 0.9, rx: R2, ease: 'snap' }];
ring6.forEach(([x, z, ry], i) => { const t0 = 7.15 + i * 0.25; RK.push({ t: t0, p: i % 2 ? 'clawL' : 'clawR', pos: [x, 0, z], ry, rx: R2, ease: 'snap' }, { t: t0 + 0.12, p: i % 2 ? 'followR' : 'clawL', pos: [x + (KX - x) * 0.25, 0, z + (KZb - z) * 0.25], ry, rx: R2, ease: 'snap' }); });
RK.push(
  { t: 8.75, p: { bx: 0.35, by: 0.7, rx: -1.3, rz: -0.8, lx: 0.5, lz: -0.9, llx: -0.9, llz: -0.3, rlx: 0.8, rlz: 0.3, hx: -0.1, drop: 0.35 }, pos: [600, 0, -9.7], ry: PI, rx: R2, ease: 'snap' },   // finisher pose, back to the knight
  { t: 9.15, p: 'crouch', pos: [600, 0, -9.6], ry: 0, rx: R2 }, { t: 9.4, p: 'dash', pos: [600, 0, -8.6], ry: 0, rx: R2, ease: 'snap' },
  { t: 9.5, p: 'uppercut', pos: [600, 0, -8.4], ry: 0, rx: R2, ease: 'snap' },
  { t: 10.15, p: 'tuck', pos: [600, 3.4, -8.1], ry: 0, rx: R2, ease: 'smooth' },
  { t: 10.55, p: 'followR', pos: [600, 3.6, -7.4], ry: 0, rx: R4, ease: 'linear' },   // spinning slash in the air
  { t: 10.95, p: 'airKick', pos: [600, 2.2, -6.6], ry: 0, rx: R4, ease: 'snap' },
  { t: 11.35, p: 'land', pos: [600, 0, -7.6], ry: 0, rx: R4, ease: 'smooth' }, { t: 12.4, p: 'crouch', pos: [600, 0, -7.7], ry: 0, rx: R4 },
  { t: 13.0, p: 'dash', pos: [600, 0, -6.75], ry: 0, rx: R4, ease: 'snap' }, { t: 13.4, p: 'land', pos: [600, 0, -7.6], ry: 0, rx: R4, ease: 'snap' }, { t: 14.0, p: 'walkHero', pos: [600, 0, -7.6], ry: 0, rx: R4 });
const KK = [
  { t: 0, p: 'kGuard', pos: [600, 0, -9.0], ry: 0 }, { t: 2.3, p: 'kGuard', pos: [600, 0, -8.4], ry: 0 },
  { t: 2.75, p: 'kOver', pos: [600, 0, -8.2], ry: 0, ease: 'slowIn' }, { t: 2.95, p: 'kChop', pos: [600, 0, -8.15], ry: 0, ease: 'snap' },
  { t: 3.05, p: 'kSweepA', pos: [600, 0, -8.2], ry: 0.3 }, { t: 3.55, p: 'kSweepB', pos: [600, 0, -8.2], ry: 0.3 + 2 * PI, spin: true, ease: 'smooth' },
  { t: 3.8, p: 'kRecoil', pos: [600, 0, -7.9], ry: 0.3 + 2 * PI, ease: 'snap' },
  { t: 4.0, p: 'kGuard', pos: [600, 0, -7.9], ry: PI + 2 * PI, ease: 'snap' }, { t: 4.25, p: 'kGuard', pos: [600, 0, -7.85], ry: 3 * PI },
  { t: 4.45, p: 'kRecoil', pos: [600, 0, -7.7], ry: 3 * PI, ease: 'snap' }, { t: 4.65, p: 'kRecoil', pos: [600, 0, -7.6], ry: 3 * PI, ease: 'snap' },
  { t: 4.75, p: 'kChop', pos: [600, 0, -7.75], ry: 3 * PI }, { t: 5.7, p: 'kChop', pos: [600, 0, -7.85], ry: 3 * PI },
  { t: 6.1, p: 'kRecoil', pos: [600, 0, -6.2], ry: 3 * PI, ease: 'snap' }, { t: 6.6, p: 'kRoar', pos: [600, 0, -6.2], ry: 3 * PI },
  { t: 6.95, p: 'kThrust', pos: [600, 0, -8.0], ry: 3 * PI, ease: 'snap' }];
for (let i = 0; i < 6; i++) KK.push({ t: 7.25 + i * 0.25, p: i % 2 ? 'kRecoil' : { ...{ bx: 0.3, by: 0.4, rx: -0.8, rz: 0.6, lx: -0.6, lz: -0.6, hx: 0.3, llx: -0.3, rlx: 0.3, drop: 0.1 } }, pos: [600 + (i % 2 ? 0.08 : -0.08), 0, -8.0], ry: 3 * PI + (i % 2 ? 0.25 : -0.25), ease: 'snap' });
KK.push(
  { t: 8.75, p: 'kGuard', pos: [600, 0, -8.0], ry: 3 * PI }, { t: 9.0, p: 'kRecoil', pos: [600, 0, -8.1], ry: 3 * PI, ease: 'snap' },
  { t: 9.5, p: 'kRecoil', pos: [600, 0, -8.2], ry: 3 * PI }, { t: 10.15, p: 'kFly', pos: [600, 3.0, -7.8], ry: 3 * PI, rx: -1.2, ease: 'smooth' },
  { t: 10.55, p: 'kFly', pos: [600, 3.3, -7.0], ry: 3 * PI, rx: -2.4 },
  { t: 10.95, p: 'land', pos: [600, -0.25, -5.7], ry: 3 * PI, rx: 0, ease: 'slowIn' }, { t: 11.9, p: 'land', pos: [600, -0.25, -5.7], ry: 3 * PI },
  { t: 12.6, p: 'kRoar', pos: [600, 0, -5.7], ry: 3 * PI }, { t: 13.0, p: 'kThrust', pos: [600, 0, -6.55], ry: 3 * PI, ease: 'snap' },
  { t: 13.4, p: 'kRecoil', pos: [600, 0, -5.7], ry: 3 * PI, ease: 'snap' }, { t: 14.0, p: 'kGuard', pos: [600, 0, -5.7], ry: 3 * PI });
const R = track(RK), K = track(KK);
const V = (x, y, z) => new THREE.Vector3(x, y, z), lerp = (a, b, u) => a + (b - a) * Math.min(1, Math.max(0, u)), ez = u => { u = Math.min(1, Math.max(0, u)); return u * u * (3 - 2 * u); };
export function fight3(ua, u, t, X) {   // X = { rowanA, knight, daggers:[L,R], head, faceCam, wpos, bursts, rings, shakeT, slash, trail, camera, aura, kLight }
  const r = R(ua), k = K(ua); const step = (a, b) => ua > a && ua < b;
  if (step(13.4, 14.0)) { const s = Math.sin((ua - 13.4) * 11); r.pose.llx = s * 0.45; r.pose.rlx = -s * 0.45; }
  if (step(4.75, 5.7)) { r.pos.x += Math.sin(t * 41) * 0.012; k.pos.x += Math.sin(t * 37) * 0.012; }
  place(X.knight, k); place(X.rowanA, r); X.rowanA.visible = !(ua > 6.95 && ua < 7.1);
  // daggers: rise from his shadow, float in the air (hero shot), fly into his hands
  const [dL, dR] = X.daggers, hold = ua >= 2.05;
  [dL, dR].forEach((d, i) => { const side = i ? 1 : -1;
    if (hold) { d.userData.held = true; return; }
    d.userData.held = false; const rise = ez((ua - 0.6) / 0.9), fly = ez((ua - 1.85) / 0.2), R0 = X.rowanA.position;
    const float = V(R0.x + side * 0.55, lerp(-0.6, 1.55, rise) + Math.sin(t * 2 + i) * 0.04, R0.z - 0.35);
    const hand = X.wpos(X.rowanA.userData.P[i ? 'armR' : 'armL'], 0, -2.3, 0); d.position.copy(float.lerp(hand, fly));
    d.rotation.set(0.2, t * 1.6 + i * PI, PI * (1 - fly) + side * 0.25 * (1 - fly)); d.visible = ua > 0.6; });
  // effects
  const B = (t0, pos, col, n = 36, speed = 5, life = 0.6) => { if (ua >= t0) X.bursts.push({ t0, pos, col, n, speed, life }); };
  const S = [];   // slash arcs this frame
  const arc = (t0, pos, rot, rr = 1.1, col = 0xffffff, dur = 0.26) => S.push({ t0, pos, rot, r: rr, col, dur });
  if (ua > 0.6 && ua < 1.6) for (let i = 0; i < 4; i++) B(0.6 + i * 0.25, V(600, 0.05, -4.35), 0x2a0a4a, 16, 1.2, 0.9);   // black smoke from the shadow
  arc(2.92, V(600.6, 0.6, -8.0), [0.2, 1.2, 0.3], 1.0); B(2.95, V(600.5, 0.6, -8.0), 0xb07aff, 34, 5);
  arc(3.72, V(599.9, 1.5, -8.5), [0.1, 0.25, 0.7], 1.2); arc(3.8, V(599.9, 1.5, -8.5), [0.1, 0.25, -0.7], 1.2); B(3.8, V(599.9, 1.5, -8.4), 0xd0a0ff, 50, 6);
  [[4.05, 0xffa040, 1], [4.25, 0xffa040, 1], [4.45, 0xb07aff, 0], [4.65, 0xb07aff, 0]].forEach(([h, c, blocked], i) => { arc(h - 0.05, V(600, 1.45, -8.35), [0, 0, i % 2 ? 2.2 : 0.9], 0.9); B(h, V(600, 1.45, -8.3), c, blocked ? 26 : 36, 4.5); });
  for (let s = 4.8; s < 5.7; s += 0.22) B(s, X.wpos(X.rowanA.userData.P.armR, 0, -2.0, 0), 0xffb050, 12, 3, 0.4);
  B(5.85, V(600, 1.4, -8.0), 0xd0a0ff, 40, 6); if (ua >= 5.85) X.rings.push({ t0: 5.85, pos: V(600, 0, -7.0), col: 0xc0c0d0, speed: 5 });
  if (ua >= 6.0) X.rings.push({ t0: 6.0, pos: V(600, 0, -6.2), col: 0xff5040, speed: 7 });
  ring6.forEach(([x, z], i) => { const t0 = 7.15 + i * 0.25, mid = V((x + KX) / 2, 1.3 + (i % 3) * 0.2, (z + KZb) / 2);
    arc(t0 + 0.05, mid, [hashA(i) * 1.2, Math.atan2(KX - x, KZb - z), (i % 2 ? 1 : -1) * (0.5 + hashA(i + 4))], 1.5, 0xffffff, 0.3);
    arc(t0 + 0.12, V(KX, 1.4, KZb), [hashA(i + 2) * 1.4, hashA(i + 7) * 3, hashA(i + 9) * 3], 1.2, 0xd8b8ff, 0.32); B(t0 + 0.1, V(KX, 1.4, KZb), i % 2 ? 0xffa040 : 0xb07aff, 30, 5, 0.5); });
  if (ua >= 9.0) for (let i = 0; i < 6; i++) arc(9.0 + i * 0.02, V(KX, 1.0 + i * 0.18, KZb), [hashA(i + 3) * 2, hashA(i + 1) * 3, hashA(i + 5) * 3], 1.4, 0xffffff, 0.35);
  B(9.0, V(KX, 1.5, KZb), 0xd0a0ff, 70, 7, 0.8); B(9.5, V(600, 1.9, -8.2), 0xffffff, 40, 6);
  arc(10.4, V(600, 3.4, -7.3), [PI / 2, 0, 0], 1.6, 0xffffff, 0.3);
  B(10.95, V(600, 0.1, -5.7), 0x9a8aa8, 70, 6, 1.0); B(10.95, V(600, 0.3, -5.7), 0xb07aff, 50, 8, 0.7); if (ua >= 10.95) { X.rings.push({ t0: 10.95, pos: V(600, 0, -5.7), col: 0xffffff, speed: 12 }); X.rings.push({ t0: 11.05, pos: V(600, 0, -5.7), col: 0xb07aff, speed: 8 }); }
  B(13.0, V(600, 1.4, -6.65), 0xffffff, 50, 7); B(13.0, V(600, 1.4, -6.65), 0xb07aff, 50, 8); if (ua >= 13.0) X.rings.push({ t0: 13.0, pos: V(600, 0.05, -6.65), col: 0xffffff, speed: 14 });
  HITS3.forEach(h => { if (u >= h) X.shakeT.push(h); });
  X.slash.draw(ua, S);
  const TR = []; const tr = (t0, a, b, dur = 0.35) => TR.push({ t0, a, b, dur });
  tr(2.75, V(600, 1.0, -4.1), V(600.3, 1.0, -6.6)); tr(7.0, V(600, 1.0, -9.3), V(601.6, 1.0, -9.0), 0.4);
  ring6.forEach(([x, z], i) => { const p = i ? ring6[i - 1] : [601.6, -9.0]; tr(7.15 + i * 0.25, V(p[0], 1.0, p[1]), V(x, 1.0, z), 0.25); });
  tr(9.4, V(600, 1.0, -9.6), V(600, 1.0, -8.5)); tr(12.65, V(600, 1.0, -7.7), V(600, 1.0, -6.8)); X.trail.draw(ua, TR, X.camera.position);
  X.aura.scale.setScalar(ua > 12.0 && ua < 13.0 ? 1.4 : 1.0);
  X.kLight.color.set(step(5.95, 6.9) ? 0xff2010 : 0xff3a2a); X.kLight.intensity = step(5.95, 6.9) ? 22 : 4;
  // overlays
  speedTunnel(t, step(2.4, 2.75) || step(12.6, 13.0) ? 1 : 0, { y: 820 });
  animeImpact(u, 3.8, { frames: 3 });
  redImpact(t, step(10.95, 11.15));
  cosmicFrame(t, step(10.3, 10.55));
  whiteFlash(u, [2.95, 4.65, 5.85, 9.0, 9.5, 13.0], { max: 0.7 });
  // cameras: a new angle every 0.3–1.0 s, Dutch roll on most
  const kH = X.head(X.knight), rH = X.head(X.rowanA); let C;
  if (ua < 0.6) C = { cam: V(608.2, 0.6, -6.5), look: V(600, 1.2, -6.5), fov: 62, roll: 0.2 };
  else if (ua < 0.95) C = { cam: V(601.0, 0.35, -2.3), look: V(600, 0.3, -4.2), fov: 50, roll: -0.12 };   // his shadow boils
  else if (ua < 1.9) { const d = dR.position, a = 0.6 + (ua - 0.95) * 0.5; C = { cam: d.clone().add(V(Math.sin(a) * 1.0, -0.15, Math.cos(a) * 1.0)), look: d.clone(), fov: 40, roll: 0.15 }; }   // weapon reveal
  else if (ua < 2.4) { const f = X.faceCam(X.rowanA, 0.3, 1.6); C = { ...f, fov: 44, roll: -0.15 }; }
  else if (ua < 2.75) C = { cam: V(601.2, 0.9, -2.6), look: rH, fov: 52, roll: 0.15 };
  else if (ua < 3.05) C = { cam: V(603.8, 0.35, -7.9), look: V(600.6, 0.8, -7.9), fov: 54, roll: -0.2 };
  else if (ua < 3.6) C = { cam: V(597.0, 0.3, -6.4), look: V(600.2, 1.9, -8.6), fov: 64, roll: 0.25 };
  else if (ua < 4.0) C = { cam: V(601.8, 1.8, -10.6), look: V(600, 1.4, -8.4), fov: 52, roll: -0.15 };
  else if (ua < 4.75) C = { cam: V(604.2, 1.4, -8.6), look: V(600, 1.4, -8.6), fov: 52, roll: 0.12 };
  else if (ua < 5.05) C = { cam: V(603.6, 1.5, -8.4), look: V(600, 1.5, -8.4), fov: 48, roll: 0.1 };
  else if (ua < 5.4) { const f = X.faceCam(X.rowanA, 1.05, 1.7); C = { ...f, fov: 44, roll: -0.2 }; }
  else if (ua < 5.7) C = { cam: kH.clone().add(V(1.6, -0.2, 2.6)), look: kH, fov: 46, roll: 0.2 };
  else if (ua < 6.0) C = { cam: V(605.6, 0.6, -7.2), look: V(600, 1.0, -7.2), fov: 58, roll: 0 };
  else if (ua < 6.95) C = { cam: L2(V(601.3, 0.35, -8.6), V(601.1, 0.35, -8.3), (ua - 6.0) / 0.95), look: kH, fov: 52, roll: 0.18 };   // the knight roars, red light
  else if (ua < 8.75) { const a = 0.4 + (ua - 6.95) * 2.6; C = { cam: V(KX + Math.sin(a) * 4.4, 1.5, KZb + Math.cos(a) * 4.4), look: V(KX, 1.3, KZb), fov: 56, roll: 0.15 * Math.sin(ua * 3) }; }   // barrage orbit
  else if (ua < 9.2) C = { cam: V(600.9, 0.5, -11.4), look: V(600, 1.4, -8.6), fov: 50, roll: 0.0 };   // hero from behind, the knight frozen behind him
  else if (ua < 9.7) C = { cam: V(603.8, 0.6, -8.4), look: V(600, 1.6, -8.3), fov: 56, roll: -0.15 };
  else if (ua < 10.3) C = { cam: V(602.2, 0.3, -7.0), look: V(600, 3.2, -7.8), fov: 66, roll: 0.25 };   // looking up into the air
  else if (ua < 10.55) C = { cam: V(603.0, 3.4, -5.6), look: V(600, 3.4, -7.3), fov: 54, roll: 0.2 };
  else if (ua < 11.3) C = { cam: V(604.8, 3.2, -3.4), look: V(600, 0.5, -6.0), fov: 56, roll: -0.12 };   // the slam from above
  else if (ua < 12.4) C = { cam: L2(V(600.8, 0.35, -9.6), V(600.7, 0.4, -9.2), (ua - 11.3) / 1.1), look: V(600, 1.2, -6.2), fov: 54, roll: 0.1 };   // he rises from the crater, Rowan in front
  else if (ua < 12.6) { const f = X.faceCam(X.rowanA, -0.6, 1.6); C = { ...f, fov: 44, roll: 0.15 }; }
  else if (ua < 13.0) { const f = X.faceCam(X.rowanA, 1.2, 1.7); C = { ...f, fov: 46, roll: -0.15 }; }
  else C = { cam: V(605.6, 1.6, -6.6), look: V(600, 1.0, -6.6), fov: 56, roll: 0 };
  return C; }
const L2 = (a, b, u) => a.clone().lerp(b, Math.min(1, Math.max(0, u)));
function hashA(n) { const s = Math.sin(n * 91.7 + 13.1) * 43758.5453; return (s - Math.floor(s)) * 2 - 1; }

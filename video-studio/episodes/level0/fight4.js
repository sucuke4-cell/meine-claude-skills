// level0 fight v4 (2026-12-18): rebuilt after the user's dagger reference — fluid Catmull-Rom motion, planted feet, arms trailing the body,
// very low split-lunge stances, a slow spiral before the storm, painted smear transition, slash barrage, delayed cut, a heavy knight combo
// with three different dodges, a spin-slash counter, blade lock, launch → air → slam, head-on collision. No claws: two ornate shadow daggers.
import * as THREE from 'three';
import { track2, placeG, speedTunnel, redImpact, whiteFlash, cosmicFrame, paintWipe } from '../../shared/fight_kit.js';
import { animeImpact } from '../../shared/impact_fx.js';
export const N4 = 14.0;
export const HITS4 = [5.0, 5.5, 6.0, 6.6, 9.0, 10.25, 10.6, 11.7, 13.5];
const PI = Math.PI, R2 = -2 * PI, R4 = -4 * PI, KX = 600, KZb = -8.4;
// stances (R6, legs rigid): deep split lunge, twisting lunge, slide, kneel-grab, spin slash, matrix lean
const ST = {
  lungeLow:   { bx: 0.75, by: 0.35, lx: -2.55, lz: -0.55, rx: -0.85, rz: 0.35, llx: -1.25, llz: -0.12, rlx: 1.35, rlz: 0.12, hx: -0.55 },
  lungeTwist: { bx: 0.7, by: -0.55, lx: -0.7, lz: -1.05, rx: -2.4, rz: 0.65, llx: -1.2, llz: -0.18, rlx: 1.3, rlz: 0.18, hx: -0.5, hy: 0.3 },
  slide:      { bx: 0.95, lx: -0.25, lz: -1.25, rx: 0.45, rz: 0.5, llx: -1.3, llz: -0.35, rlx: 1.05, rlz: 0.25, hx: -0.75 },
  kneelGrab:  { bx: 0.6, lx: 0.55, lz: -0.6, rx: -0.75, rz: 0.15, llx: -0.95, llz: -0.15, rlx: 1.5, rlz: 0.1, hx: -0.4 },
  spinSlash:  { bx: 0.25, lx: -0.2, lz: -1.5, rx: -0.2, rz: 1.5, llx: -0.6, llz: -0.35, rlx: 0.6, rlz: 0.35, hx: 0.05 },
  matrix:     { bx: -0.95, lx: -0.5, lz: -1.2, rx: -0.6, rz: 1.1, llx: -0.75, rlx: 0.55, hx: 0.35 },
  finisher:   { bx: 0.4, by: 0.75, rx: -1.35, rz: -0.85, lx: 0.55, lz: -0.95, llx: -1.05, llz: -0.3, rlx: 1.0, rlz: 0.3, hx: -0.1 },
  kick:       { bx: -0.45, lx: -1.0, lz: -0.6, rx: -0.6, rz: 0.7, llx: 0.4, rlx: -1.6, hx: 0.1 },
  wide:       { bx: 0.1, lx: -0.5, lz: -0.75, rx: -0.5, rz: 0.75, llz: -0.25, rlz: 0.25, hx: -0.25 } };
const ring = [0.5, 2.7, 4.8, 1.6, 3.8, 5.7].map(a => [KX + Math.sin(a) * 1.35, KZb + Math.cos(a) * 1.35, Math.atan2(-Math.sin(a), -Math.cos(a))]);
const RK = [
  { t: 0, p: 'crouch', pos: [600, 0, -4.0], ry: PI }, { t: 1.2, p: ST.wide, pos: [600, 0, -4.0], ry: PI }, { t: 2.0, p: 'crouch', pos: [600, 0, -4.05], ry: PI },
  { t: 2.35, p: ST.slide, pos: [600.15, 0, -5.5], ry: PI, ease: 'snap' }, { t: 2.6, p: ST.kneelGrab, pos: [600.1, 0, -6.3], ry: PI },
  { t: 2.85, p: ST.lungeLow, pos: [600.1, 0, -6.45], ry: PI }, { t: 3.45, p: ST.lungeTwist, pos: [600.15, 0, -6.5], ry: PI - 0.45 }, { t: 4.05, p: ST.lungeLow, pos: [600.15, 0, -6.55], ry: PI - 0.9 },
  { t: 4.4, p: 'guard', pos: [600.1, 0, -6.55], ry: PI }, { t: 4.7, p: 'dash', pos: [600.9, 0, -7.2], ry: PI, ease: 'snap' }];
ring.forEach(([x, z, ry], i) => { const t0 = 4.85 + i * 0.25; RK.push({ t: t0, p: i % 2 ? 'clawL' : 'clawR', pos: [x, 0, z], ry, ease: 'snap', hard: true }, { t: t0 + 0.12, p: i % 2 ? 'followR' : ST.finisher, pos: [x + (KX - x) * 0.25, 0, z + (KZb - z) * 0.25], ry, ease: 'snap' }); });
RK.push(
  { t: 6.35, p: ST.finisher, pos: [600, 0, -9.8], ry: PI, ease: 'snap', hard: true }, { t: 6.7, p: ST.finisher, pos: [600, 0, -9.8], ry: PI },
  { t: 7.0, p: 'guard', pos: [600, 0, -9.7], ry: 0 }, { t: 7.45, p: ST.matrix, pos: [600, 0, -9.8], ry: 0, ease: 'snap' }, { t: 7.75, p: 'guard', pos: [600, 0, -9.7], ry: 0 },
  { t: 8.05, p: 'tuck', pos: [599.9, 0, -10.4], ry: 0, rx: R2, arc: 1.4, air: true, ease: 'linear' }, { t: 8.25, p: 'land', pos: [599.9, 0, -10.4], ry: 0, rx: R2, ease: 'snap' },
  { t: 8.5, p: 'dodgeSide', pos: [600.85, 0, -10.1], ry: 0, rx: R2, ease: 'snap' },
  { t: 8.7, p: ST.spinSlash, pos: [600.4, 0, -9.7], ry: 0, rx: R2 }, { t: 9.0, p: ST.spinSlash, pos: [600.2, 0, -9.6], ry: 2 * PI, rx: R2, spin: true, ease: 'smooth' },
  { t: 9.2, p: 'block', pos: [600, 0, -9.6], ry: 2 * PI, rx: R2 }, { t: 10.0, p: 'block', pos: [600, 0, -9.7], ry: 2 * PI, rx: R2 },
  { t: 10.25, p: ST.kick, pos: [600, 0, -9.4], ry: 2 * PI, rx: R2, ease: 'snap' }, { t: 10.5, p: 'dash', pos: [600, 0, -8.4], ry: 2 * PI, rx: R2, ease: 'snap' },
  { t: 10.6, p: 'uppercut', pos: [600, 0, -8.2], ry: 2 * PI, rx: R2, ease: 'snap' },
  { t: 11.0, p: 'tuck', pos: [600, 3.2, -7.6], ry: 2 * PI, rx: R2, air: true }, { t: 11.35, p: 'followR', pos: [600, 3.5, -7.0], ry: 2 * PI, rx: R4, air: true, ease: 'linear' },
  { t: 11.7, p: 'airKick', pos: [600, 2.0, -6.4], ry: 2 * PI, rx: R4, air: true, ease: 'snap' }, { t: 12.05, p: 'land', pos: [600, 0, -7.6], ry: 2 * PI, rx: R4 },
  { t: 12.7, p: ST.lungeLow, pos: [600, 0, -7.65], ry: 2 * PI + 0.3, rx: R4 }, { t: 13.2, p: 'crouch', pos: [600, 0, -7.7], ry: 2 * PI, rx: R4 },
  { t: 13.5, p: 'dash', pos: [600, 0, -6.75], ry: 2 * PI, rx: R4, ease: 'snap' }, { t: 13.85, p: 'land', pos: [600, 0, -7.6], ry: 2 * PI, rx: R4, ease: 'snap' }, { t: 14.0, p: 'walkHero', pos: [600, 0, -7.6], ry: 2 * PI, rx: R4 });
const KK = [
  { t: 0, p: 'kGuard', pos: [600, 0, -9.0], ry: 0 }, { t: 2.0, p: 'kGuard', pos: [600, 0, -8.8], ry: 0 }, { t: 3.6, p: 'kOver', pos: [600, 0, -8.6], ry: 0, ease: 'slowIn' },
  { t: 4.6, p: 'kOver', pos: [600, 0, -8.45], ry: 0 }, { t: 4.9, p: 'kRecoil', pos: [600, 0, -8.4], ry: 0, ease: 'snap' }];
for (let i = 0; i < 6; i++) KK.push({ t: 5.1 + i * 0.25, p: i % 2 ? 'kRecoil' : { bx: 0.3, by: 0.4, rx: -0.8, rz: 0.6, lx: -0.6, lz: -0.6, hx: 0.3, llx: -0.3, rlx: 0.3 }, pos: [600 + (i % 2 ? 0.08 : -0.08), 0, -8.4], ry: i % 2 ? 0.25 : -0.25, ease: 'snap' });
KK.push(
  { t: 6.4, p: 'kGuard', pos: [600, 0, -8.4], ry: 0 }, { t: 6.6, p: 'kRecoil', pos: [600, 0, -8.3], ry: 0, ease: 'snap' },
  { t: 7.0, p: 'kRoar', pos: [600, 0, -8.4], ry: PI }, { t: 7.25, p: 'kOver', pos: [600, 0, -8.6], ry: PI, ease: 'slowIn' }, { t: 7.45, p: 'kChop', pos: [600, 0, -8.8], ry: PI, ease: 'snap' },
  { t: 7.8, p: 'kSweepA', pos: [600, 0, -8.85], ry: PI }, { t: 8.05, p: 'kSweepB', pos: [600, 0, -8.9], ry: PI, ease: 'snap' },
  { t: 8.3, p: 'kGuard', pos: [600, 0, -8.9], ry: PI }, { t: 8.5, p: 'kThrust', pos: [600, 0, -9.1], ry: PI, ease: 'snap' }, { t: 8.75, p: 'kThrust', pos: [600, 0, -9.05], ry: PI },
  { t: 9.0, p: 'kRecoil', pos: [600, 0, -8.6], ry: PI, ease: 'snap' }, { t: 9.2, p: 'kChop', pos: [600, 0, -8.65], ry: PI }, { t: 10.0, p: 'kChop', pos: [600, 0, -8.65], ry: PI },
  { t: 10.3, p: 'kRecoil', pos: [600, 0, -7.7], ry: PI, ease: 'snap' }, { t: 10.6, p: 'kRecoil', pos: [600, 0, -7.8], ry: PI, ease: 'snap' },
  { t: 11.0, p: 'kFly', pos: [600, 3.0, -7.2], ry: PI, rx: -1.2, air: true }, { t: 11.35, p: 'kFly', pos: [600, 3.3, -6.6], ry: PI, rx: -2.4, air: true },
  { t: 11.7, p: 'land', pos: [600, 0, -5.7], ry: PI, rx: 0, ease: 'slowIn' }, { t: 12.5, p: 'land', pos: [600, 0, -5.7], ry: PI },
  { t: 13.1, p: 'kRoar', pos: [600, 0, -5.7], ry: PI }, { t: 13.5, p: 'kThrust', pos: [600, 0, -6.55], ry: PI, ease: 'snap' }, { t: 13.85, p: 'kRecoil', pos: [600, 0, -5.7], ry: PI, ease: 'snap' }, { t: 14.0, p: 'kGuard', pos: [600, 0, -5.7], ry: PI });
const R = track2(RK), K = track2(KK);
const V = (x, y, z) => new THREE.Vector3(x, y, z), lerp = (a, b, u) => a + (b - a) * Math.min(1, Math.max(0, u)), ez = u => { u = Math.min(1, Math.max(0, u)); return u * u * (3 - 2 * u); };
const L2 = (a, b, u) => a.clone().lerp(b, Math.min(1, Math.max(0, u)));
function hashA(n) { const s = Math.sin(n * 91.7 + 13.1) * 43758.5453; return (s - Math.floor(s)) * 2 - 1; }
export function fight4(ua, u, t, X) {
  const r = R(ua), k = K(ua), step = (a, b) => ua > a && ua < b;
  if (step(4.75, 6.35)) r.air = false;
  if (step(9.2, 10.0)) { r.pos.x += Math.sin(t * 41) * 0.01; k.pos.x += Math.sin(t * 37) * 0.01; }
  if (step(13.85, 14.0)) { const s = Math.sin((ua - 13.85) * 11); r.pose.llx = s * 0.45; r.pose.rlx = -s * 0.45; }
  placeG(X.knight, k, { lag: K(ua - 0.06) }); placeG(X.rowanA, r, { lag: R(ua - 0.07) }); X.rowanA.visible = !step(4.72, 4.84);
  const [dL, dR] = X.daggers, held = ua >= 2.6, mid = [V(600.28, 0, -6.25), V(599.75, 0, -6.6)];
  [dL, dR].forEach((d, i) => { if (held) { d.userData.held = true; return; } d.userData.held = false; d.visible = ua > 0.45;
    const rise = ez((ua - 0.45) / 0.9), drop = ez((ua - 1.75) / 0.2), M = mid[i];
    d.position.set(M.x + (i ? -0.15 : 0.15) * (1 - drop), lerp(-0.4, 1.9, rise) * (1 - drop) + 0.32 * drop + Math.sin(t * 2 + i) * 0.04 * (1 - drop), M.z);
    d.rotation.set(0.15 * (1 - drop), (t * 1.5 + i * PI) * (1 - drop) + (i ? 0.4 : -0.4) * drop, PI * drop + 0.3 * (1 - drop)); });   // turned point-down, then stuck in the floor
  const B = (t0, pos, col, n = 36, speed = 5, life = 0.6) => { if (ua >= t0) X.bursts.push({ t0, pos, col, n, speed, life }); };
  const S = [], arc = (t0, pos, rot, rr = 1.1, col = 0xffffff, dur = 0.26) => S.push({ t0, pos, rot, r: rr, col, dur });
  if (step(0.45, 1.4)) for (let i = 0; i < 4; i++) B(0.45 + i * 0.22, V(600, 0.05, -6.4), 0x2a0a4a, 16, 1.2, 0.9);
  B(1.95, V(600, 0.05, -6.4), 0xa090b0, 40, 3, 0.8); if (ua >= 1.95) X.rings.push({ t0: 1.95, pos: V(600, 0, -6.4), col: 0xd0b0ff, speed: 6 });
  B(2.35, V(600.15, 0.05, -5.4), 0x8a80a0, 30, 2.5, 0.7);
  ring.forEach(([x, z], i) => { const t0 = 4.85 + i * 0.25, m = V((x + KX) / 2, 1.3 + (i % 3) * 0.2, (z + KZb) / 2);
    arc(t0 + 0.05, m, [hashA(i) * 1.2, Math.atan2(KX - x, KZb - z), (i % 2 ? 1 : -1) * (0.5 + hashA(i + 4))], 1.5, 0xffffff, 0.3);
    arc(t0 + 0.12, V(KX, 1.4, KZb), [hashA(i + 2) * 1.4, hashA(i + 7) * 3, hashA(i + 9) * 3], 1.2, 0xd8b8ff, 0.32); B(t0 + 0.1, V(KX, 1.4, KZb), i % 2 ? 0xffa040 : 0xb07aff, 30, 5, 0.5); });
  if (ua >= 6.6) for (let i = 0; i < 7; i++) arc(6.6 + i * 0.02, V(KX, 0.9 + i * 0.18, KZb), [hashA(i + 3) * 2, hashA(i + 1) * 3, hashA(i + 5) * 3], 1.4, 0xffffff, 0.38);
  B(6.6, V(KX, 1.5, KZb), 0xd0a0ff, 70, 7, 0.8);
  B(7.45, V(600, 0.05, -9.9), 0xffa040, 40, 5); if (ua >= 7.45) X.rings.push({ t0: 7.45, pos: V(600, 0, -9.9), col: 0xffc080 });
  arc(8.0, V(600, 1.1, -9.6), [PI / 2, 0, 0], 1.6, 0xff9060, 0.25); B(8.5, V(600, 1.4, -10.0), 0xffb050, 16, 3, 0.4);
  arc(8.85, V(600.3, 1.2, -9.3), [PI / 2 - 0.15, 0, 0], 1.4); arc(8.95, V(600.2, 1.3, -9.3), [PI / 2 + 0.15, 0.3, 0], 1.3, 0xd8b8ff); B(9.0, V(600, 1.4, -9.0), 0xd0a0ff, 50, 6);
  for (let s = 9.3; s < 10.0; s += 0.2) B(s, X.wpos(X.rowanA.userData.P.armR, 0, -2.0, 0), 0xffb050, 12, 3, 0.4);
  B(10.25, V(600, 1.3, -8.4), 0xd0a0ff, 40, 6); B(10.6, V(600, 1.9, -8.0), 0xffffff, 40, 6);
  arc(11.2, V(600, 3.4, -6.9), [PI / 2, 0, 0], 1.7);
  B(11.7, V(600, 0.1, -5.7), 0x9a8aa8, 70, 6, 1.0); B(11.7, V(600, 0.3, -5.7), 0xb07aff, 50, 8, 0.7); if (ua >= 11.7) { X.rings.push({ t0: 11.7, pos: V(600, 0, -5.7), col: 0xffffff, speed: 12 }); X.rings.push({ t0: 11.8, pos: V(600, 0, -5.7), col: 0xb07aff, speed: 8 }); }
  B(13.5, V(600, 1.4, -6.65), 0xffffff, 50, 7); B(13.5, V(600, 1.4, -6.65), 0xb07aff, 50, 8); if (ua >= 13.5) X.rings.push({ t0: 13.5, pos: V(600, 0.05, -6.65), col: 0xffffff, speed: 14 });
  [1.95, ...HITS4].forEach(h => { if (u >= h) X.shakeT.push(h); });
  X.slash.draw(ua, S);
  const TR = [], tr = (t0, a, b, dur = 0.35) => TR.push({ t0, a, b, dur });
  tr(2.05, V(600, 0.6, -4.1), V(600.15, 0.6, -5.5), 0.45); tr(4.7, V(600.1, 1.0, -6.6), V(600.9, 1.0, -7.2), 0.3);
  ring.forEach(([x, z], i) => { const p = i ? ring[i - 1] : [600.9, -7.2]; tr(4.85 + i * 0.25, V(p[0], 1.0, p[1]), V(x, 1.0, z), 0.25); });
  tr(6.3, V(ring[5][0], 1.0, ring[5][1]), V(600, 1.0, -9.8)); tr(10.45, V(600, 0.8, -9.5), V(600, 0.8, -8.4)); tr(13.4, V(600, 1.0, -7.7), V(600, 1.0, -6.8)); X.trail.draw(ua, TR, X.camera.position);
  X.aura.scale.setScalar(step(12.4, 13.5) ? 1.4 : 1.0);
  X.kLight.color.set(step(6.9, 7.5) || step(12.4, 13.4) ? 0xff2010 : 0xff3a2a); X.kLight.intensity = step(6.9, 7.5) || step(12.4, 13.4) ? 22 : 4;
  speedTunnel(t, step(2.0, 2.35) || step(13.1, 13.5) ? 1 : 0, { y: 820 });
  paintWipe(t, 4.4 + (u - ua) * 0, 0.32); animeImpact(u, 9.0, { frames: 3 }); redImpact(t, step(11.7, 11.9)); cosmicFrame(t, step(11.15, 11.4));
  if (u < 4.4 || u > 4.72) paintWipe(-9, 0, 0.3);
  whiteFlash(u, [1.95, 6.6, 10.25, 10.6, 13.5], { max: 0.65 });
  // cameras (after the reference: close, low, slowly moving; quick cuts in the action; Dutch roll)
  const kH = X.head(X.knight), rH = X.head(X.rowanA); let C;
  if (ua < 0.45) C = { cam: V(608.2, 0.6, -6.5), look: V(600, 1.2, -6.5), fov: 62, roll: 0.2 };
  else if (ua < 1.75) { const d = dR.position, a = 0.5 + (ua - 0.45) * 0.45; C = { cam: d.clone().add(V(Math.sin(a) * 1.05, -0.12, Math.cos(a) * 1.05)), look: d.clone(), fov: 40, roll: 0.12 }; }   // weapon reveal: slow orbit
  else if (ua < 2.0) C = { cam: V(601.3, 0.25, -5.5), look: V(600, 0.25, -6.5), fov: 50, roll: -0.1 };   // stuck in the floor
  else if (ua < 2.65) C = { cam: V(602.8, 0.45, lerp(-4.4, -6.0, (ua - 2.0) / 0.65)), look: r.pos.clone().add(V(0, 0.5, 0)), fov: 54, roll: 0.12 };   // slide tracking
  else if (ua < 4.05) { const a = 1.2 + (ua - 2.65) * 0.5, cR = V(600.1, 0, -6.5); C = { cam: cR.clone().add(V(Math.sin(a) * 3.1, 0.55, Math.cos(a) * 3.1)), look: cR.clone().add(V(0, 0.6, -0.4)), fov: 56, roll: 0.1 }; }   // slow spiral, the knight behind
  else if (ua < 4.4) { const f = X.faceCam(X.rowanA, 0.15, 1.7); C = { ...f, fov: 42, roll: -0.12 }; }
  else if (ua < 4.75) C = { cam: V(603.6, 1.2, -6.8), look: V(600.4, 1.2, -7.6), fov: 54, roll: 0.1 };
  else if (ua < 6.35) { const a = 0.4 + (ua - 4.75) * 2.6; C = { cam: V(KX + Math.sin(a) * 4.2, 1.4, KZb + Math.cos(a) * 4.2), look: V(KX, 1.3, KZb), fov: 56, roll: 0.15 * Math.sin(ua * 3) }; }
  else if (ua < 6.95) C = { cam: V(600.8, 0.45, -11.6), look: V(600, 1.3, -9.0), fov: 50 };   // finisher from behind, knight frozen
  else if (ua < 7.6) C = { cam: V(603.9, 0.6, -9.4), look: V(600, 1.3, -9.3), fov: 56, roll: -0.15 };
  else if (ua < 8.3) C = { cam: V(597.0, 0.35, -9.2), look: V(600, 1.6, -9.9), fov: 62, roll: 0.22 };   // backflip over the sweep, from low
  else if (ua < 8.7) C = { cam: V(603.6, 1.5, -8.4), look: V(600.3, 1.1, -10.0), fov: 56, roll: -0.12 };
  else if (ua < 9.2) C = { cam: V(602.2, 4.4, -7.0), look: V(600.2, 0.8, -9.3), fov: 58, roll: 0.1 };   // spin slash from above
  else if (ua < 9.5) C = { cam: V(604.0, 1.45, -9.1), look: V(600, 1.45, -9.1), fov: 48, roll: 0.1 };
  else if (ua < 9.8) { const f = X.faceCam(X.rowanA, 1.05, 1.7); C = { ...f, fov: 44, roll: -0.2 }; }
  else if (ua < 10.1) C = { cam: kH.clone().add(V(1.6, -0.2, 2.6)), look: kH, fov: 46, roll: 0.2 };
  else if (ua < 10.6) C = { cam: V(604.2, 0.6, -8.8), look: V(600, 1.4, -8.6), fov: 56, roll: -0.12 };
  else if (ua < 11.15) C = { cam: V(602.2, 0.3, -6.6), look: V(600, 3.0, -7.6), fov: 66, roll: 0.25 };
  else if (ua < 11.45) C = { cam: V(603.0, 3.4, -5.0), look: V(600, 3.4, -6.8), fov: 54, roll: 0.2 };
  else if (ua < 12.1) C = { cam: V(604.8, 3.2, -3.4), look: V(600, 0.5, -6.0), fov: 56, roll: -0.12 };
  else if (ua < 13.1) C = { cam: L2(V(601.8, 0.4, -10.6), V(601.6, 0.45, -10.2), (ua - 12.1) / 1.0), look: V(600, 1.0, -6.4), fov: 54, roll: 0.1 };   // hero lunge, the knight rises
  else if (ua < 13.5) { const f = X.faceCam(X.rowanA, 1.2, 1.7); C = { ...f, fov: 46, roll: -0.15 }; }
  else C = { cam: V(605.6, 1.6, -6.6), look: V(600, 1.0, -6.6), fov: 56 };
  return C; }

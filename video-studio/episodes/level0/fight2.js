// level0 fight v2 (2026-12-18): choreography after the user's R6 reference — anticipation → snap strike → hit-stop → follow-through,
// dodges, a flip over the sweep, an air kick, a blade lock with alternating close-ups, an uppercut launch, a head-on collision with a red
// impact frame. Dutch angles, a new shot every 0.3–1.0 s. Covers fight time 0–7.6 s; beats.js keeps the catch / shatter / punch after it.
import * as THREE from 'three';
import { track, place, speedTunnel, redImpact, whiteFlash } from '../../shared/fight_kit.js';
const PI = Math.PI, R2 = -2 * PI;
export const HITS2 = [1.8, 2.95, 4.62, 6.05];
const R = track([
  { t: 0, p: 'crouch', pos: [600, 0, -4.0], ry: PI }, { t: 0.6, p: 'crouch', pos: [600, 0, -4.0], ry: PI },
  { t: 1.05, p: 'dash', pos: [600.2, 0, -6.0], ry: PI, ease: 'snap' },
  { t: 1.3, p: 'dodgeSide', pos: [601.25, 0, -6.4], ry: PI, ease: 'snap' },
  { t: 1.55, p: 'clawR', pos: [600.95, 0, -7.1], ry: -2.23, ease: 'snap' },
  { t: 1.8, p: 'followR', pos: [600.7, 0, -7.3], ry: -2.23, ease: 'snap' },
  { t: 2.15, p: 'crouch', pos: [600.7, 0, -7.3], ry: -2.23 },
  { t: 2.75, p: 'tuck', pos: [599.5, 0, -9.3], ry: -2.0, rx: R2, arc: 1.7, ease: 'linear' },
  { t: 2.95, p: 'airKick', pos: [599.6, 0.3, -9.25], ry: 0.4, rx: R2, ease: 'snap' },
  { t: 3.2, p: 'land', pos: [599.7, 0, -9.3], ry: 0.2, rx: R2 },
  { t: 3.45, p: 'block', pos: [600, 0, -9.25], ry: 0, rx: R2 }, { t: 4.45, p: 'block', pos: [600, 0, -9.5], ry: 0, rx: R2 },
  { t: 4.62, p: 'uppercut', pos: [600, 0, -9.0], ry: 0, rx: R2, ease: 'snap' },
  { t: 5.4, p: 'guard', pos: [600, 0, -9.3], ry: 0, rx: R2 }, { t: 5.75, p: 'crouch', pos: [600, 0, -9.4], ry: 0, rx: R2 },
  { t: 6.05, p: 'dash', pos: [600, 0, -7.55], ry: 0, rx: R2, ease: 'snap' },
  { t: 6.5, p: 'land', pos: [600, 0, -8.7], ry: 0, rx: R2, ease: 'snap' }, { t: 6.9, p: 'guard', pos: [600, 0, -8.7], ry: 0, rx: R2 },
  { t: 7.6, p: 'walkHero', pos: [600, 0, -7.6], ry: 0, rx: R2 }]);
const K = track([
  { t: 0, p: 'kGuard', pos: [600, 0, -9.0], ry: 0 }, { t: 0.6, p: 'kGuard', pos: [600, 0, -9.0], ry: 0 },
  { t: 1.05, p: 'kOver', pos: [600, 0, -8.1], ry: 0, ease: 'slowIn' },
  { t: 1.45, p: 'kChop', pos: [600, 0, -8.0], ry: 0, ease: 'snap' }, { t: 1.8, p: 'kChop', pos: [600, 0, -8.0], ry: 0 },
  { t: 2.05, p: 'kRecoil', pos: [600, 0, -8.4], ry: -0.3, ease: 'snap' },
  { t: 2.2, p: 'kSweepA', pos: [600, 0, -8.3], ry: 0.73 }, { t: 2.5, p: 'kSweepB', pos: [600, 0, -8.3], ry: 0.73, ease: 'snap' }, { t: 2.95, p: 'kSweepB', pos: [600, 0, -8.3], ry: 0.6 },
  { t: 3.25, p: 'kChop', pos: [600, 0, -7.4], ry: 0.3, ease: 'snap' },
  { t: 3.45, p: 'kThrust', pos: [600, 0, -7.6], ry: PI, ease: 'snap' }, { t: 4.45, p: 'kThrust', pos: [600, 0, -7.7], ry: PI },
  { t: 4.62, p: 'kRecoil', pos: [600, 0.2, -7.5], ry: PI, ease: 'snap' },
  { t: 5.3, p: 'kFly', pos: [600, 0, -5.2], ry: PI, rx: -0.9, arc: 1.0, ease: 'linear' },
  { t: 5.5, p: 'land', pos: [600, 0, -5.0], ry: PI, ease: 'snap' }, { t: 5.75, p: 'kGuard', pos: [600, 0, -5.0], ry: PI },
  { t: 6.05, p: 'kThrust', pos: [600, 0, -6.95], ry: PI, ease: 'snap' },
  { t: 6.5, p: 'kRecoil', pos: [600, 0, -5.4], ry: PI, ease: 'snap' }, { t: 7.0, p: 'kRoar', pos: [600, 0, -5.5], ry: PI }, { t: 7.6, p: 'kGuard', pos: [600, 0, -5.7], ry: PI }]);
const V = (x, y, z) => new THREE.Vector3(x, y, z), lerp = (a, b, u) => a + (b - a) * Math.min(1, Math.max(0, u));
export function fight2(ua, u, t, X) {   // X = { rowanA, knight, head, faceCam, wpos, bursts, rings, shakeT, slashes }
  const r = R(ua), k = K(ua);
  if (ua > 6.9 && ua < 7.6) { const s = Math.sin((ua - 6.9) * 11); r.pose.llx = s * 0.5; r.pose.rlx = -s * 0.5; r.pose.lx += -s * 0.3; r.pose.rx += s * 0.3; }   /* real steps, no sliding */
  if (ua > 3.45 && ua < 4.45) { r.pos.x += Math.sin(t * 41) * 0.012; k.pos.x += Math.sin(t * 37) * 0.012; }   /* blade lock trembles */
  place(X.knight, k); place(X.rowanA, r);
  const hand = X.wpos(X.rowanA.userData.P.armR, 0, -2.0, 0);
  // hits (pushed every frame; drawFX skips the ones in the future)
  const B = (t0, pos, col, n = 36, speed = 5, life = 0.6) => { if (ua >= t0) X.bursts.push({ t0, pos, col, n, speed, life }); };
  B(1.45, V(600.05, 0.08, -6.1), 0xffa040, 50, 5.5); if (ua >= 1.45) X.rings.push({ t0: 1.45, pos: V(600, 0, -6.1), col: 0xffc080 });
  B(1.8, V(600.15, 1.4, -7.85), 0xb07aff, 40, 5); B(2.95, V(599.9, 1.5, -8.75), 0xb07aff, 44, 6);
  for (let s = 3.5; s < 4.45; s += 0.2) B(s, hand.clone(), 0xffb050, 14, 3, 0.4);
  B(4.62, V(600, 1.8, -8.3), 0xd0a0ff, 60, 7, 0.7); B(4.62, V(600, 1.8, -8.3), 0xffffff, 20, 4, 0.4);
  B(6.05, V(600, 1.4, -7.25), 0xb07aff, 70, 8, 0.8); B(6.05, V(600, 1.4, -7.25), 0xffa040, 40, 6, 0.6); if (ua >= 6.05) X.rings.push({ t0: 6.05, pos: V(600, 0, -7.25), col: 0xe8d0ff, speed: 11 });
  if (ua >= 5.5) X.rings.push({ t0: 5.5, pos: V(600, 0, -5.0), col: 0xffc080, speed: 6 });
  [1.45, 1.8, 2.95, 4.62, 6.05].forEach(h => { if (u >= h) X.shakeT.push(h); });
  const sl = X.slashes[0], d1 = ua - 1.72; if (d1 > 0 && d1 < 0.3) { sl.visible = true; sl.position.set(600.2, 1.4, -7.8); sl.rotation.set(0.3, -2.2, -0.8 + d1 * 7); sl.material.opacity = 1 - d1 / 0.3; }
  const sl2 = X.slashes[1], d2 = ua - 4.55; if (d2 > 0 && d2 < 0.3) { sl2.visible = true; sl2.position.set(600, 1.9, -8.3); sl2.rotation.set(0, 0, 1.4 + d2 * 6); sl2.material.opacity = 1 - d2 / 0.3; }
  // overlays
  speedTunnel(t, ua > 0.6 && ua < 1.05 ? 1 : ua > 5.75 && ua < 6.05 ? 1 : 0, { y: 820 });
  redImpact(t, ua >= 6.05 && ua < 6.3);
  whiteFlash(u, [1.45, 1.8, 2.95, 4.62], { max: 0.7 });
  // cameras: a new angle every 0.3–1.0 s, Dutch roll on most of them
  const kH = X.head(X.knight), rH = X.head(X.rowanA);
  let C;
  if (ua < 0.6) C = { cam: V(608.2, 0.6, -6.5), look: V(600, 1.2, -6.5), fov: 62, roll: 0.2 };
  else if (ua < 1.05) { const f = X.faceCam(X.rowanA, 0.15, 1.5); C = { ...f, fov: 44, roll: -0.15 }; }
  else if (ua < 1.55) C = { cam: V(604.8, 2.9, -3.4), look: V(600.5, 0.8, -7.0), fov: 54, roll: -0.18 };
  else if (ua < 2.1) C = { cam: V(602.2, 1.7, -6.2), look: V(600.1, 1.3, -8.0), fov: 50, roll: 0.12 };
  else if (ua < 2.95) C = { cam: V(596.9, 0.35, -7.0), look: V(600.0, 1.8, -8.4), fov: 64, roll: -0.25 };
  else if (ua < 3.4) C = { cam: V(602.7, 1.4, -7.0), look: V(600, 1.4, -8.3), fov: 52, roll: 0.1 };
  else if (ua < 3.8) C = { cam: V(604.0, 1.5, -8.4), look: V(600, 1.45, -8.4), fov: 50, roll: 0.1 };
  else if (ua < 4.15) { const f = X.faceCam(X.rowanA, 1.05, 1.7); C = { ...f, fov: 44, roll: -0.2 }; }
  else if (ua < 4.5) C = { cam: kH.clone().add(V(1.6, -0.2, -2.6)), look: kH, fov: 46, roll: 0.2 };
  else if (ua < 5.5) C = { cam: V(605.8, 1.3, lerp(-7.6, -5.4, (ua - 4.5) / 0.9)), look: k.pos.clone().add(V(0, 1.2, 0)), fov: 54, roll: 0 };
  else if (ua < 5.75) C = { cam: V(607.6, 0.4, -7.2), look: V(600, 1.0, -7.2), fov: 64, roll: 0.3 };
  else if (ua < 6.05) { const f = X.faceCam(X.rowanA, 1.2, 1.6); C = { ...f, fov: 44, roll: 0.15 }; }
  else if (ua < 6.6) C = { cam: V(605.5, 2.1, -7.1), look: V(600, 0.9, -7.1), fov: 56, roll: -0.12 };
  else C = { cam: L2(V(601.7, 0.5, -5.9), V(601.5, 0.55, -6.1), (ua - 6.6) / 1.0), look: V(600, 1.3, -8.2), fov: 50, roll: -0.12 };
  return C; }
const L2 = (a, b, u) => a.clone().lerp(b, Math.min(1, Math.max(0, u)));

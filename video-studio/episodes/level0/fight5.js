// level0 fight v5 (2026-12-18, user: "smooth, and the eye must SEE what happens — the dagger must land in his hand, a clear finisher, then it ends").
// Readable beats (each ≥ 0.8 s), medium-wide shots that keep BOTH fighters in frame, one action per shot, slow-motion on the big moments,
// no deep splits, no aura around the legs. Ends with a finisher (air X-slash that breaks the sword, slam into a crater) → the knight tries to rise → kneels.
import * as THREE from 'three';
import { track2, placeG, speedTunnel, redImpact, whiteFlash, cosmicFrame } from '../../shared/fight_kit.js';
export const N5 = 12.0;
export const HITS5 = [3.45, 3.9, 4.25, 6.6, 6.9, 7.3, 9.4, 10.7, 11.15];
const PI = Math.PI, R2 = -2 * PI;
const ST = {
  open:    { bx: -0.05, lx: -1.25, lz: -0.35, rx: -1.25, rz: 0.35, llz: -0.15, rlz: 0.15, hx: 0.25 },                 // palms up in front: the daggers come
  grip:    { bx: 0.1, lx: -0.9, lz: -0.45, rx: -0.9, rz: 0.45, llx: -0.3, llz: -0.15, rlx: 0.35, rlz: 0.15, hx: -0.05 },  // ready, both blades forward
  slashA:  { bx: 0.3, by: -0.5, rx: -1.8, rz: 0.6, lx: 0.3, lz: -0.4, llx: -0.6, rlx: 0.45 },
  slashB:  { bx: 0.35, by: 0.6, rx: -0.9, rz: -0.6, lx: -1.8, lz: -0.6, llx: -0.55, rlx: 0.5 },
  spin:    { bx: 0.2, lx: -0.2, lz: -1.5, rx: -0.2, rz: 1.5, llx: -0.45, llz: -0.25, rlx: 0.45, rlz: 0.25 },
  hero:    { bx: 0.15, by: 0.25, lx: 0.25, lz: -0.75, rx: 0.15, rz: 0.75, llx: -0.45, llz: -0.2, rlx: 0.45, rlz: 0.2, hx: -0.1 },
  xslash:  { bx: 0.2, lx: -2.6, lz: -0.9, rx: -2.6, rz: 0.9, llx: -0.4, rlx: -0.3, hx: -0.2 },                           // both blades high, about to cross
  xdone:   { bx: 0.5, lx: 0.6, lz: 0.5, rx: 0.6, rz: -0.5, llx: -0.6, rlx: 0.3, hx: 0.2 },
  stagger: { bx: 0.25, rx: -0.3, rz: 0.4, lx: -0.2, lz: -0.6, llx: -0.3, rlx: 0.35, hx: 0.35 } };
const RK = [
  { t: 0, p: 'guard', pos: [600, 0, -4.0], ry: PI }, { t: 0.8, p: 'guard', pos: [600, 0, -4.0], ry: PI },
  { t: 1.5, p: ST.open, pos: [600, 0, -4.0], ry: PI }, { t: 2.25, p: ST.open, pos: [600, 0, -4.0], ry: PI },
  { t: 2.45, p: ST.grip, pos: [600, 0, -4.05], ry: PI, ease: 'snap' }, { t: 3.1, p: ST.grip, pos: [600, 0, -4.1], ry: PI },
  { t: 3.4, p: 'dodgeSide', pos: [601.3, 0, -5.0], ry: PI, ease: 'snap' }, { t: 3.65, p: 'guard', pos: [601.3, 0, -5.2], ry: -2.31 },
  { t: 3.9, p: ST.slashA, pos: [601.0, 0, -5.6], ry: -2.31, ease: 'snap', hard: true }, { t: 4.05, p: 'guard', pos: [601.0, 0, -5.6], ry: -2.31 },
  { t: 4.25, p: ST.slashB, pos: [600.9, 0, -5.8], ry: -2.31, ease: 'snap', hard: true }, { t: 4.6, p: 'guard', pos: [601.0, 0, -5.6], ry: -2.31 },
  { t: 4.8, p: 'crouch', pos: [601.1, 0, -5.4], ry: -2.31 },
  { t: 5.6, p: 'tuck', pos: [601.6, 0, -4.4], ry: -2.31, rx: R2, arc: 1.3, air: true, ease: 'linear' }, { t: 6.0, p: 'land', pos: [601.6, 0, -4.4], ry: -2.31, rx: R2 },
  { t: 6.45, p: 'dash', pos: [600.7, 0, -5.7], ry: -2.6, rx: R2, ease: 'snap' },
  { t: 6.6, p: ST.slashA, pos: [600.6, 0, -5.9], ry: PI, rx: R2, ease: 'snap', hard: true }, { t: 6.75, p: 'guard', pos: [600.6, 0, -5.9], ry: PI, rx: R2 },
  { t: 6.9, p: ST.slashB, pos: [600.5, 0, -6.1], ry: PI, rx: R2, ease: 'snap', hard: true }, { t: 7.05, p: ST.spin, pos: [600.4, 0, -6.2], ry: PI, rx: R2 },
  { t: 7.3, p: ST.spin, pos: [600.3, 0, -6.4], ry: PI + 2 * PI, rx: R2, spin: true, ease: 'smooth' }, { t: 7.6, p: 'guard', pos: [600.2, 0, -6.2], ry: 3 * PI, rx: R2 },
  { t: 8.3, p: 'guard', pos: [600, 0, -5.8], ry: 3 * PI, rx: R2 }, { t: 8.5, p: 'block', pos: [600, 0, -5.7], ry: 3 * PI, rx: R2 }, { t: 9.15, p: 'block', pos: [600, 0, -5.6], ry: 3 * PI, rx: R2 },
  { t: 9.3, p: 'crouch', pos: [600, 0, -5.8], ry: 3 * PI, rx: R2 }, { t: 9.45, p: 'uppercut', pos: [600, 0, -6.2], ry: 3 * PI, rx: R2, ease: 'snap', hard: true },
  { t: 10.2, p: 'tuck', pos: [600, 3.3, -5.6], ry: 3 * PI, rx: R2, air: true }, { t: 10.55, p: ST.xslash, pos: [600, 3.7, -5.3], ry: 3 * PI, rx: 2 * R2, air: true, ease: 'smooth' },
  { t: 10.75, p: ST.xdone, pos: [600, 3.6, -5.1], ry: 3 * PI, rx: 2 * R2, air: true, ease: 'snap', hard: true },
  { t: 11.4, p: 'land', pos: [600, 0, -7.2], ry: 4 * PI, rx: 2 * R2, ease: 'smooth' }, { t: 12.0, p: ST.hero, pos: [600, 0, -7.2], ry: 4 * PI, rx: 2 * R2 }];
const KK = [
  { t: 0, p: 'kGuard', pos: [600, 0, -9.0], ry: 0 }, { t: 2.6, p: 'kGuard', pos: [600, 0, -8.9], ry: 0, walk: true },
  { t: 3.05, p: 'kOver', pos: [600, 0, -6.9], ry: 0, ease: 'slowIn' }, { t: 3.45, p: 'kChop', pos: [600, 0, -6.6], ry: 0, ease: 'snap', hard: true },
  { t: 3.7, p: 'kChop', pos: [600, 0, -6.6], ry: 0.3 }, { t: 3.92, p: 'kRecoil', pos: [599.9, 0, -6.8], ry: 0.6, ease: 'snap' }, { t: 4.27, p: 'kRecoil', pos: [599.8, 0, -7.0], ry: 0.8, ease: 'snap' },
  { t: 4.6, p: 'kSweepA', pos: [599.8, 0, -7.0], ry: 0.75 }, { t: 4.95, p: 'kSweepB', pos: [599.8, 0, -7.0], ry: 0.75, ease: 'snap' }, { t: 5.6, p: 'kSweepB', pos: [599.8, 0, -7.0], ry: 0.6 },
  { t: 6.2, p: 'kGuard', pos: [600, 0, -7.0], ry: 0 }, { t: 6.6, p: 'kGuard', pos: [600, 0, -7.0], ry: 0 },
  { t: 6.92, p: ST.stagger, pos: [600, 0, -7.2], ry: 0.2, ease: 'snap' }, { t: 7.35, p: 'kRecoil', pos: [600, 0, -7.7], ry: -0.2, ease: 'snap' }, { t: 7.7, p: 'kFly', pos: [600, 0, -8.1], ry: 0 },
  { t: 8.1, p: 'kRoar', pos: [600, 0, -8.0], ry: 0 }, { t: 8.5, p: 'kThrust', pos: [600, 0, -6.95], ry: 0, ease: 'snap' }, { t: 9.15, p: 'kThrust', pos: [600, 0, -7.0], ry: 0 },
  { t: 9.35, p: 'kOver', pos: [600, 0, -7.0], ry: 0 }, { t: 9.45, p: 'kRecoil', pos: [600, 0.2, -6.9], ry: 0, ease: 'snap' },
  { t: 10.2, p: 'kFly', pos: [600, 3.0, -5.0], ry: 0, rx: -0.8, air: true }, { t: 10.7, p: 'kFly', pos: [600, 3.3, -4.6], ry: 0, rx: -1.4, air: true },
  { t: 11.15, p: 'land', pos: [600, 0, -2.9], ry: 0, rx: 0, ease: 'slowIn' }, { t: 11.5, p: 'land', pos: [600, 0, -2.9], ry: 0 },
  { t: 12.0, p: ST.stagger, pos: [600, 0, -2.9], ry: PI, ease: 'smooth' }];
const R = track2(RK), K = track2(KK);
const V = (x, y, z) => new THREE.Vector3(x, y, z), lerp = (a, b, u) => a + (b - a) * Math.min(1, Math.max(0, u)), ez = u => { u = Math.min(1, Math.max(0, u)); return u * u * (3 - 2 * u); };
const L2 = (a, b, u) => a.clone().lerp(b, Math.min(1, Math.max(0, u)));
export function fight5(ua, u, t, X) {
  const r = R(ua), k = K(ua), step = (a, b) => ua > a && ua < b;
  if (step(2.6, 3.05)) { const s = Math.sin((ua - 2.6) * 13); k.pose.llx = s * 0.55; k.pose.rlx = -s * 0.55; }   /* the knight really walks */
  if (step(8.5, 9.15)) { r.pos.x += Math.sin(t * 41) * 0.01; k.pos.x += Math.sin(t * 37) * 0.01; }
  placeG(X.knight, k, { lag: K(ua - 0.05) }); placeG(X.rowanA, r, { lag: R(ua - 0.05) });
  X.aura.visible = false;   /* user: the aura got stuck in his legs */
  // daggers: rise from his shadow in front of him, turn slowly, then fly INTO his open hands (2.25 → 2.4) — you see the catch
  const [dL, dR] = X.daggers, held = ua >= 2.4;
  [dL, dR].forEach((d, i) => { if (held) { d.userData.held = true; return; } d.userData.held = false; d.visible = ua > 0.85;
    const side = i ? 1 : -1, rise = ez((ua - 0.85) / 0.8), fly = ez((ua - 2.15) / 0.25), R0 = X.rowanA.position;
    const float = V(R0.x + side * 0.5, lerp(-0.3, 1.25, rise) + Math.sin(t * 2.2 + i) * 0.04, R0.z - 0.55);
    const hand = X.wpos(X.rowanA.userData.P[i ? 'armR' : 'armL'], 0, -2.3, 0.12); d.position.copy(float.lerp(hand, fly));
    d.rotation.set(0.1, (t * 1.3 + i * PI) * (1 - fly), PI * (1 - fly) + side * 0.2 * (1 - fly)); });
  const B = (t0, pos, col, n = 36, speed = 5, life = 0.6) => { if (ua >= t0) X.bursts.push({ t0, pos, col, n, speed, life }); };
  const S = [], arc = (t0, pos, rot, rr = 1.1, col = 0xffffff, dur = 0.34) => S.push({ t0, pos, rot, r: rr, col, dur });
  if (step(0.85, 1.8)) for (let i = 0; i < 4; i++) B(0.85 + i * 0.22, V(600, 0.05, -4.55), 0x2a0a4a, 14, 1.0, 0.9);
  B(2.4, X.wpos(X.rowanA.userData.P.armR, 0, -2.3, 0), 0xd8b8ff, 20, 2.5, 0.45); B(2.4, X.wpos(X.rowanA.userData.P.armL, 0, -2.3, 0), 0xd8b8ff, 20, 2.5, 0.45);
  B(3.45, V(600, 0.05, -5.0), 0xffa040, 40, 5); if (ua >= 3.45) X.rings.push({ t0: 3.45, pos: V(600, 0, -5.0), col: 0xffc080 });
  arc(3.86, V(600.2, 1.3, -6.6), [0.25, -0.8, 0.5], 1.2); B(3.9, V(600.1, 1.3, -6.7), 0xb07aff, 34, 5);
  arc(4.21, V(600.1, 1.4, -6.9), [0.25, -0.8, -0.6], 1.2, 0xd8b8ff); B(4.25, V(600, 1.4, -6.9), 0xb07aff, 34, 5);
  arc(4.92, V(600.6, 1.0, -6.2), [PI / 2, 0, 0], 1.7, 0xff9060, 0.3);
  B(6.6, V(600.3, 1.4, -6.6), 0xffa040, 26, 4); arc(6.56, V(600.3, 1.4, -6.6), [0, 0, 0.9], 1.0);
  arc(6.86, V(600.2, 1.4, -6.7), [0, 0, 2.3], 1.1, 0xd8b8ff); B(6.9, V(600.1, 1.4, -6.8), 0xb07aff, 34, 5);
  arc(7.25, V(600.2, 1.2, -6.6), [PI / 2, 0, 0], 1.6); B(7.3, V(600, 1.3, -7.2), 0xd0a0ff, 46, 6);
  for (let s = 8.55; s < 9.15; s += 0.2) B(s, X.wpos(X.rowanA.userData.P.armR, 0, -2.3, 0), 0xffb050, 12, 3, 0.4);
  arc(9.4, V(600, 1.6, -6.5), [0, PI / 2, 1.2], 1.3); B(9.45, V(600, 1.7, -6.6), 0xffffff, 40, 6);
  arc(10.62, V(600, 3.4, -4.9), [0, 0, 0.8], 2.2, 0xffffff, 0.45); arc(10.7, V(600, 3.4, -4.9), [0, 0, -0.8], 2.2, 0xd8b8ff, 0.45); B(10.7, V(600, 3.4, -4.8), 0xd0a0ff, 70, 7, 0.8);
  if (ua >= 10.72) { const origin = V(600, 3.0, -4.6); X.shards.forEach((m, i) => { const d = ua - 10.72; if (d > 1.4) return; m.visible = true; const dir = V(hsh(i) - 0.5, hsh(i + 4) * 0.8 - 0.2, hsh(i + 8) - 0.5).normalize();
    m.position.copy(origin).addScaledVector(dir, d * (3 + hsh(i + 2) * 3)); m.position.y = Math.max(0.03, m.position.y - 4.9 * d * d); m.rotation.set(d * 9 * hsh(i), d * 7, d * 5); }); X.bladeParts.forEach(m => m.visible = false); }
  B(11.15, V(600, 0.1, -2.9), 0x9a8aa8, 80, 6, 1.1); B(11.15, V(600, 0.3, -2.9), 0xb07aff, 50, 8, 0.7); if (ua >= 11.15) { X.rings.push({ t0: 11.15, pos: V(600, 0, -2.9), col: 0xffffff, speed: 12 }); X.rings.push({ t0: 11.25, pos: V(600, 0, -2.9), col: 0xb07aff, speed: 8 }); }
  HITS5.forEach(h => { if (u >= h) X.shakeT.push(h); });
  X.slash.draw(ua, S);
  const TR = [], tr = (t0, a, b, dur = 0.4) => TR.push({ t0, a, b, dur });
  tr(3.2, V(600, 1.0, -4.1), V(601.3, 1.0, -5.0), 0.35); tr(6.2, V(601.6, 1.0, -4.4), V(600.7, 1.0, -5.7)); tr(9.6, V(600, 1.6, -6.2), V(600, 3.3, -5.6), 0.5); tr(10.85, V(600, 3.0, -4.6), V(600, 0.6, -2.9), 0.4);
  X.trail.draw(ua, TR, X.camera.position);
  X.kLight.color.set(step(7.7, 8.5) ? 0xff2010 : 0xff3a2a); X.kLight.intensity = step(7.7, 8.5) ? 22 : 4;
  speedTunnel(t, step(9.5, 9.95) ? 0.8 : 0, { y: 760 });
  cosmicFrame(t, step(10.72, 10.9)); redImpact(t, step(11.15, 11.3));
  whiteFlash(u, [2.4, 3.9, 6.9, 7.3, 9.45, 10.7], { max: 0.55 });
  // cameras: few cuts, medium-wide, both fighters in frame
  const kH = X.head(X.knight), rH = X.head(X.rowanA); let C;
  if (ua < 0.8) C = { cam: V(607.5, 0.8, -6.5), look: V(600, 1.1, -6.5), fov: 58, roll: 0.12 };
  else if (ua < 1.6) C = { cam: L2(V(602.0, 1.3, -6.9), V(601.7, 1.3, -6.5), (ua - 0.8) / 0.8), look: V(600, 1.0, -4.0), fov: 52 };
  else if (ua < 2.65) C = { cam: L2(V(601.5, 1.15, -6.9), V(601.3, 1.1, -6.6), (ua - 1.6) / 1.0), look: V(600, 0.95, -4.2), fov: 48, roll: 0.06 };   // the catch, close on the hands
  else if (ua < 3.75) C = { cam: V(606.6, 1.3, -5.6), look: V(600.5, 1.0, -6.0), fov: 58, roll: 0.1 };
  else if (ua < 4.6) C = { cam: V(603.9, 1.5, -3.6), look: V(600.4, 1.1, -6.4), fov: 54, roll: -0.08 };
  else if (ua < 6.1) C = { cam: V(606.0, 0.45, -4.8), look: V(600.8, 1.3, -5.6), fov: 60, roll: 0.1 };
  else if (ua < 7.7) C = { cam: V(606.4, 1.3, lerp(-5.4, -6.6, (ua - 6.1) / 1.6)), look: V(600.3, 1.1, lerp(-5.9, -6.9, (ua - 6.1) / 1.6)), fov: 56, roll: -0.06 };
  else if (ua < 8.45) C = { cam: V(602.4, 0.6, -5.4), look: kH, fov: 50, roll: 0.12 };   // the knight roars
  else if (ua < 9.3) C = { cam: V(604.2, 1.45, -6.3), look: V(600, 1.4, -6.3), fov: 50, roll: 0.08 };   // blade lock
  else if (ua < 10.25) C = { cam: V(603.4, 0.35, -4.2), look: V(600, 2.2, -5.8), fov: 62, roll: -0.15 };   // launch, looking up
  else if (ua < 11.0) C = { cam: V(604.8, 3.0, -5.6), look: V(600, 3.3, -5.0), fov: 56, roll: 0.15 };   // finisher in the air
  else if (ua < 11.55) C = { cam: V(604.2, 4.4, -0.6), look: V(600, 0.4, -3.6), fov: 58, roll: -0.08 };   // slam
  else C = { cam: L2(V(600.7, 0.5, -9.6), V(600.6, 0.55, -9.3), (ua - 11.55) / 0.45), look: V(600, 0.9, -3.6), fov: 52 };   // hero from behind, the crater ahead
  return C; }
function hsh(n) { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); }

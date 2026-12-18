// level0 fight v6 (2026-12-18, user: "wild AND readable together — I liked the v4 part 0:04–0:11 (barrage, delayed cut, dodges, spin slash,
// launch, star-burst), put it in"). = v5 opening (visible dagger catch, clear first exchange) + v4 middle (paint wipe, slash barrage with orbit,
// delayed cut, 3 dodges, spin-slash counter, blade lock) + v5 finisher (launch, air X-slash breaks the sword, crater, hero pose).
import * as THREE from 'three';
import { track2, placeG, speedTunnel, redImpact, whiteFlash, cosmicFrame, paintWipe } from '../../shared/fight_kit.js';
import { animeImpact } from '../../shared/impact_fx.js';
export const N6 = 13.4;
export const HITS6 = [3.45, 3.9, 4.25, 6.65, 7.45, 9.0, 10.25, 10.6, 11.85, 12.3];
const PI = Math.PI, R2 = -2 * PI, KX = 599.9, KZ = -7.0;
const ST = {
  open:    { bx: -0.05, lx: -1.25, lz: -0.35, rx: -1.25, rz: 0.35, llz: -0.15, rlz: 0.15, hx: 0.25 },
  grip:    { bx: 0.1, lx: -0.9, lz: -0.45, rx: -0.9, rz: 0.45, llx: -0.3, llz: -0.15, rlx: 0.35, rlz: 0.15, hx: -0.05 },
  slashA:  { bx: 0.3, by: -0.5, rx: -1.8, rz: 0.6, lx: 0.3, lz: -0.4, llx: -0.6, rlx: 0.45 },
  slashB:  { bx: 0.35, by: 0.6, rx: -0.9, rz: -0.6, lx: -1.8, lz: -0.6, llx: -0.55, rlx: 0.5 },
  spin:    { bx: 0.2, lx: -0.2, lz: -1.5, rx: -0.2, rz: 1.5, llx: -0.45, llz: -0.25, rlx: 0.45, rlz: 0.25 },
  matrix:  { bx: -0.95, lx: -0.5, lz: -1.2, rx: -0.6, rz: 1.1, llx: -0.6, rlx: 0.5, hx: 0.35 },
  finisher:{ bx: 0.35, by: 0.7, rx: -1.35, rz: -0.85, lx: 0.55, lz: -0.95, llx: -0.6, llz: -0.25, rlx: 0.6, rlz: 0.25, hx: -0.1 },
  kick:    { bx: -0.45, lx: -1.0, lz: -0.6, rx: -0.6, rz: 0.7, llx: 0.4, rlx: -1.6, hx: 0.1 },
  hero:    { bx: 0.15, by: 0.25, lx: 0.25, lz: -0.75, rx: 0.15, rz: 0.75, llx: -0.45, llz: -0.2, rlx: 0.45, rlz: 0.2, hx: -0.1 },
  xslash:  { bx: 0.2, lx: -2.6, lz: -0.9, rx: -2.6, rz: 0.9, llx: -0.4, rlx: -0.3, hx: -0.2 },
  xdone:   { bx: 0.5, lx: 0.6, lz: 0.5, rx: 0.6, rz: -0.5, llx: -0.6, rlx: 0.3, hx: 0.2 },
  stagger: { bx: 0.25, rx: -0.3, rz: 0.4, lx: -0.2, lz: -0.6, llx: -0.3, rlx: 0.35, hx: 0.35 } };
const ring = [0.9, 3.1, 5.2, 2.0, 4.2, 6.1].map(a => [KX + Math.sin(a) * 1.4, KZ + Math.cos(a) * 1.4, Math.atan2(-Math.sin(a), -Math.cos(a))]);
const RK = [
  { t: 0, p: 'guard', pos: [600, 0, -4.0], ry: PI }, { t: 0.8, p: 'guard', pos: [600, 0, -4.0], ry: PI },
  { t: 1.5, p: ST.open, pos: [600, 0, -4.0], ry: PI }, { t: 2.25, p: ST.open, pos: [600, 0, -4.0], ry: PI },
  { t: 2.45, p: ST.grip, pos: [600, 0, -4.05], ry: PI, ease: 'snap' }, { t: 3.1, p: ST.grip, pos: [600, 0, -4.1], ry: PI },
  { t: 3.4, p: 'dodgeSide', pos: [601.3, 0, -5.0], ry: PI, ease: 'snap' }, { t: 3.65, p: 'guard', pos: [601.3, 0, -5.2], ry: -2.31 },
  { t: 3.9, p: ST.slashA, pos: [601.0, 0, -5.6], ry: -2.31, ease: 'snap', hard: true }, { t: 4.05, p: 'guard', pos: [601.0, 0, -5.6], ry: -2.31 },
  { t: 4.25, p: ST.slashB, pos: [600.9, 0, -5.8], ry: -2.31, ease: 'snap', hard: true }, { t: 4.6, p: 'crouch', pos: [601.2, 0, -5.4], ry: -2.31 },
  { t: 4.95, p: 'dash', pos: [ring[0][0] + 0.5, 0, ring[0][1] + 0.5], ry: -2.31, ease: 'snap' }];
ring.forEach(([x, z, ry], i) => { const t0 = 5.05 + i * 0.25; RK.push({ t: t0, p: i % 2 ? ST.slashB : ST.slashA, pos: [x, 0, z], ry, ease: 'snap', hard: true }, { t: t0 + 0.13, p: i % 2 ? ST.slashA : ST.slashB, pos: [x + (KX - x) * 0.25, 0, z + (KZ - z) * 0.25], ry, ease: 'snap' }); });
RK.push(
  { t: 6.45, p: ST.finisher, pos: [600, 0, -8.7], ry: PI, ease: 'snap', hard: true }, { t: 6.9, p: ST.finisher, pos: [600, 0, -8.7], ry: PI },
  { t: 7.15, p: 'guard', pos: [600, 0, -8.7], ry: 0 }, { t: 7.45, p: ST.matrix, pos: [600, 0, -8.8], ry: 0, ease: 'snap' }, { t: 7.75, p: 'guard', pos: [600, 0, -8.7], ry: 0 },
  { t: 8.05, p: 'tuck', pos: [599.9, 0, -9.5], ry: 0, rx: R2, arc: 1.4, air: true, ease: 'linear' }, { t: 8.25, p: 'land', pos: [599.9, 0, -9.5], ry: 0, rx: R2, ease: 'snap' },
  { t: 8.5, p: 'dodgeSide', pos: [600.85, 0, -9.2], ry: 0, rx: R2, ease: 'snap' },
  { t: 8.7, p: ST.spin, pos: [600.4, 0, -8.8], ry: 0, rx: R2 }, { t: 9.0, p: ST.spin, pos: [600.2, 0, -8.7], ry: 2 * PI, rx: R2, spin: true, ease: 'smooth' },
  { t: 9.2, p: 'block', pos: [600, 0, -8.7], ry: 2 * PI, rx: R2 }, { t: 10.0, p: 'block', pos: [600, 0, -8.8], ry: 2 * PI, rx: R2 },
  { t: 10.25, p: ST.kick, pos: [600, 0, -8.5], ry: 2 * PI, rx: R2, ease: 'snap' }, { t: 10.5, p: 'dash', pos: [600, 0, -7.6], ry: 2 * PI, rx: R2, ease: 'snap' },
  { t: 10.6, p: 'uppercut', pos: [600, 0, -7.4], ry: 2 * PI, rx: R2, ease: 'snap', hard: true },
  { t: 11.3, p: 'tuck', pos: [600, 3.2, -6.9], ry: 2 * PI, rx: R2, air: true }, { t: 11.7, p: ST.xslash, pos: [600, 3.7, -6.1], ry: 2 * PI, rx: 2 * R2, air: true, ease: 'smooth' },
  { t: 11.9, p: ST.xdone, pos: [600, 3.6, -5.8], ry: 2 * PI, rx: 2 * R2, air: true, ease: 'snap', hard: true },
  { t: 12.6, p: 'land', pos: [600, 0, -7.2], ry: 2 * PI, rx: 2 * R2 }, { t: 13.4, p: ST.hero, pos: [600, 0, -7.2], ry: 2 * PI, rx: 2 * R2 });
const KK = [
  { t: 0, p: 'kGuard', pos: [600, 0, -9.0], ry: 0 }, { t: 2.6, p: 'kGuard', pos: [600, 0, -8.9], ry: 0 },
  { t: 3.05, p: 'kOver', pos: [600, 0, -6.9], ry: 0, ease: 'slowIn' }, { t: 3.45, p: 'kChop', pos: [600, 0, -6.6], ry: 0, ease: 'snap', hard: true },
  { t: 3.7, p: 'kChop', pos: [600, 0, -6.6], ry: 0.3 }, { t: 3.92, p: 'kRecoil', pos: [599.9, 0, -6.8], ry: 0.6, ease: 'snap' }, { t: 4.27, p: 'kRecoil', pos: [KX, 0, KZ], ry: 0.8, ease: 'snap' },
  { t: 4.7, p: 'kOver', pos: [KX, 0, KZ], ry: 0.8, ease: 'slowIn' }, { t: 5.05, p: 'kRecoil', pos: [KX, 0, KZ], ry: 0.6, ease: 'snap' }];
for (let i = 0; i < 6; i++) KK.push({ t: 5.2 + i * 0.25, p: i % 2 ? 'kRecoil' : { bx: 0.3, by: 0.4, rx: -0.8, rz: 0.6, lx: -0.6, lz: -0.6, hx: 0.3, llx: -0.3, rlx: 0.3 }, pos: [KX + (i % 2 ? 0.08 : -0.08), 0, KZ], ry: 0.4 + (i % 2 ? 0.3 : -0.3), ease: 'snap' });
KK.push(
  { t: 6.5, p: 'kGuard', pos: [KX, 0, KZ], ry: 0.3 }, { t: 6.67, p: 'kRecoil', pos: [600, 0, -6.9], ry: 0.2, ease: 'snap' },
  { t: 7.05, p: 'kRoar', pos: [600, 0, -7.0], ry: PI }, { t: 7.25, p: 'kOver', pos: [600, 0, -7.4], ry: PI, ease: 'slowIn' }, { t: 7.45, p: 'kChop', pos: [600, 0, -7.7], ry: PI, ease: 'snap', hard: true },
  { t: 7.8, p: 'kSweepA', pos: [600, 0, -7.85], ry: PI }, { t: 8.05, p: 'kSweepB', pos: [600, 0, -7.9], ry: PI, ease: 'snap' },
  { t: 8.3, p: 'kGuard', pos: [600, 0, -7.9], ry: PI }, { t: 8.5, p: 'kThrust', pos: [600, 0, -8.1], ry: PI, ease: 'snap' }, { t: 8.75, p: 'kThrust', pos: [600, 0, -8.05], ry: PI },
  { t: 9.0, p: 'kRecoil', pos: [600, 0, -7.6], ry: PI, ease: 'snap' }, { t: 9.2, p: 'kChop', pos: [600, 0, -7.75], ry: PI }, { t: 10.0, p: 'kChop', pos: [600, 0, -7.75], ry: PI },
  { t: 10.3, p: 'kRecoil', pos: [600, 0, -6.8], ry: PI, ease: 'snap' }, { t: 10.6, p: 'kRecoil', pos: [600, 0.2, -6.7], ry: PI, ease: 'snap' },
  { t: 11.3, p: 'kFly', pos: [600, 3.0, -5.6], ry: PI, rx: 0.8, air: true }, { t: 11.85, p: 'kFly', pos: [600, 3.3, -4.9], ry: PI, rx: 1.4, air: true },
  { t: 12.3, p: 'land', pos: [600, 0, -2.9], ry: PI, rx: 0, ease: 'slowIn' }, { t: 12.9, p: 'land', pos: [600, 0, -2.9], ry: PI }, { t: 13.4, p: ST.stagger, pos: [600, 0, -2.9], ry: PI });
const R = track2(RK), K = track2(KK);
const V = (x, y, z) => new THREE.Vector3(x, y, z), lerp = (a, b, u) => a + (b - a) * Math.min(1, Math.max(0, u)), ez = u => { u = Math.min(1, Math.max(0, u)); return u * u * (3 - 2 * u); };
const L2 = (a, b, u) => a.clone().lerp(b, Math.min(1, Math.max(0, u)));
function hsh(n) { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); }
const hA = n => hsh(n) * 2 - 1;
export function fight6(ua, u, t, X) {
  const r = R(ua), k = K(ua), step = (a, b) => ua > a && ua < b;
  if (step(2.6, 3.05)) { const s = Math.sin((ua - 2.6) * 13); k.pose.llx = s * 0.55; k.pose.rlx = -s * 0.55; }
  if (step(9.2, 10.0)) { r.pos.x += Math.sin(t * 41) * 0.01; k.pos.x += Math.sin(t * 37) * 0.01; }
  if (step(4.9, 6.45)) r.air = false;
  placeG(X.knight, k, { lag: K(ua - 0.05) }); placeG(X.rowanA, r, { lag: R(ua - 0.05) });
  X.aura.visible = false;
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
  ring.forEach(([x, z], i) => { const t0 = 5.05 + i * 0.25, m = V((x + KX) / 2, 1.3 + (i % 3) * 0.2, (z + KZ) / 2);
    arc(t0 + 0.04, m, [hA(i) * 1.2, Math.atan2(KX - x, KZ - z), (i % 2 ? 1 : -1) * (0.5 + hA(i + 4))], 1.6, 0xffffff, 0.34);
    arc(t0 + 0.12, V(KX, 1.4, KZ), [hA(i + 2) * 1.4, hA(i + 7) * 3, hA(i + 9) * 3], 1.3, 0xd8b8ff, 0.36); B(t0 + 0.1, V(KX, 1.4, KZ), i % 2 ? 0xffa040 : 0xb07aff, 30, 5, 0.5); });
  if (ua >= 6.65) for (let i = 0; i < 7; i++) arc(6.65 + i * 0.02, V(KX, 0.9 + i * 0.18, KZ), [hA(i + 3) * 2, hA(i + 1) * 3, hA(i + 5) * 3], 1.5, 0xffffff, 0.42);
  B(6.65, V(KX, 1.5, KZ), 0xd0a0ff, 70, 7, 0.8);
  B(7.45, V(600, 0.05, -8.9), 0xffa040, 40, 5); if (ua >= 7.45) X.rings.push({ t0: 7.45, pos: V(600, 0, -8.9), col: 0xffc080 });
  arc(8.0, V(600, 1.1, -8.6), [PI / 2, 0, 0], 1.6, 0xff9060, 0.28); B(8.5, V(600, 1.4, -9.0), 0xffb050, 16, 3, 0.4);
  arc(8.85, V(600.3, 1.2, -8.4), [PI / 2 - 0.15, 0, 0], 1.5); arc(8.95, V(600.2, 1.3, -8.4), [PI / 2 + 0.15, 0.3, 0], 1.4, 0xd8b8ff); B(9.0, V(600, 1.4, -8.0), 0xd0a0ff, 50, 6);
  for (let s = 9.3; s < 10.0; s += 0.2) B(s, X.wpos(X.rowanA.userData.P.armR, 0, -2.3, 0), 0xffb050, 12, 3, 0.4);
  B(10.25, V(600, 1.3, -7.5), 0xd0a0ff, 40, 6); arc(10.56, V(600, 1.6, -7.1), [0, PI / 2, 1.2], 1.3); B(10.6, V(600, 1.9, -7.0), 0xffffff, 40, 6);
  arc(11.76, V(600, 3.4, -5.3), [0, 0, 0.8], 2.2, 0xffffff, 0.45); arc(11.84, V(600, 3.4, -5.3), [0, 0, -0.8], 2.2, 0xd8b8ff, 0.45); B(11.85, V(600, 3.4, -5.2), 0xd0a0ff, 70, 7, 0.8);
  if (ua >= 11.87) { const origin = V(600, 3.0, -5.0); X.shards.forEach((m, i) => { const d = ua - 11.87; if (d > 1.4) return; m.visible = true; const dir = V(hsh(i) - 0.5, hsh(i + 4) * 0.8 - 0.2, hsh(i + 8) - 0.5).normalize();
    m.position.copy(origin).addScaledVector(dir, d * (3 + hsh(i + 2) * 3)); m.position.y = Math.max(0.03, m.position.y - 4.9 * d * d); m.rotation.set(d * 9 * hsh(i), d * 7, d * 5); }); X.bladeParts.forEach(m => m.visible = false); }
  B(12.3, V(600, 0.1, -2.9), 0x9a8aa8, 80, 6, 1.1); B(12.3, V(600, 0.3, -2.9), 0xb07aff, 50, 8, 0.7); if (ua >= 12.3) { X.rings.push({ t0: 12.3, pos: V(600, 0, -2.9), col: 0xffffff, speed: 12 }); X.rings.push({ t0: 12.4, pos: V(600, 0, -2.9), col: 0xb07aff, speed: 8 }); }
  HITS6.forEach(h => { if (u >= h) X.shakeT.push(h); });
  X.slash.draw(ua, S);
  const TR = [], tr = (t0, a, b, dur = 0.4) => TR.push({ t0, a, b, dur });
  tr(3.2, V(600, 1.0, -4.1), V(601.3, 1.0, -5.0), 0.35); tr(4.8, V(601.2, 1.0, -5.4), V(ring[0][0], 1.0, ring[0][1]), 0.3);
  ring.forEach(([x, z], i) => { if (i) tr(5.05 + i * 0.25, V(ring[i - 1][0], 1.0, ring[i - 1][1]), V(x, 1.0, z), 0.28); });
  tr(6.4, V(ring[5][0], 1.0, ring[5][1]), V(600, 1.0, -8.7)); tr(10.45, V(600, 0.8, -8.6), V(600, 0.8, -7.5)); tr(10.75, V(600, 1.6, -7.4), V(600, 3.2, -6.9), 0.5); tr(12.0, V(600, 3.0, -5.0), V(600, 0.6, -2.9), 0.4);
  X.trail.draw(ua, TR, X.camera.position);
  X.kLight.color.set(step(6.9, 7.45) ? 0xff2010 : 0xff3a2a); X.kLight.intensity = step(6.9, 7.45) ? 22 : 4;
  speedTunnel(t, step(10.7, 11.2) ? 0.8 : 0, { y: 760 });
  paintWipe(ua, 4.62, 0.33); animeImpact(u, 9.0, { frames: 3 }); cosmicFrame(t, step(11.87, 12.05)); redImpact(t, step(12.3, 12.45));
  whiteFlash(u, [2.4, 3.9, 6.65, 10.25, 10.6, 11.85], { max: 0.55 });
  const kH = X.head(X.knight); let C;
  if (ua < 0.8) C = { cam: V(607.5, 0.8, -6.5), look: V(600, 1.1, -6.5), fov: 58, roll: 0.12 };
  else if (ua < 1.6) C = { cam: L2(V(602.0, 1.3, -6.9), V(601.7, 1.3, -6.5), (ua - 0.8) / 0.8), look: V(600, 1.0, -4.0), fov: 52 };
  else if (ua < 2.65) C = { cam: L2(V(601.5, 1.15, -6.9), V(601.3, 1.1, -6.6), (ua - 1.6) / 1.0), look: V(600, 0.95, -4.2), fov: 48, roll: 0.06 };
  else if (ua < 3.75) C = { cam: V(606.6, 1.3, -5.6), look: V(600.5, 1.0, -6.0), fov: 58, roll: 0.1 };
  else if (ua < 4.45) C = { cam: V(603.9, 1.5, -3.6), look: V(600.4, 1.1, -6.4), fov: 54, roll: -0.08 };
  else if (ua < 4.9) { const f = X.faceCam(X.rowanA, 0.3, 1.7); C = { ...f, fov: 42, roll: -0.12 }; }   // eyes, then the paint wipe
  else if (ua < 6.45) { const a = 0.9 + (ua - 4.9) * 1.5; C = { cam: V(KX + Math.sin(a) * 5.0, 1.6, KZ + Math.cos(a) * 5.0), look: V(KX, 1.25, KZ), fov: 56, roll: 0.12 * Math.sin(ua * 3) }; }   // barrage orbit (wider + slower = readable)
  else if (ua < 7.0) C = { cam: V(601.6, 0.7, -12.4), look: V(600, 1.2, -8.0), fov: 50 };   // delayed cut: hero in front, knight frozen behind
  else if (ua < 7.6) C = { cam: V(604.6, 0.8, -8.3), look: V(600, 1.3, -8.2), fov: 56, roll: -0.12 };
  else if (ua < 8.3) C = { cam: V(595.6, 0.5, -8.4), look: V(600, 1.5, -8.8), fov: 58, roll: 0.18 };
  else if (ua < 8.7) C = { cam: V(604.4, 1.5, -7.4), look: V(600.3, 1.1, -8.8), fov: 56, roll: -0.1 };
  else if (ua < 9.2) C = { cam: V(602.6, 4.6, -5.8), look: V(600.1, 0.8, -8.3), fov: 58, roll: 0.1 };
  else if (ua < 9.5) C = { cam: V(604.4, 1.45, -8.2), look: V(600, 1.45, -8.2), fov: 50, roll: 0.1 };
  else if (ua < 9.8) C = { cam: V(602.6, 1.5, -10.4), look: V(600, 1.4, -8.5), fov: 46, roll: -0.15 };   /* over Rowan's shoulder onto the locked blades */
  else if (ua < 10.1) C = { cam: V(603.6, 1.0, -9.6), look: V(600, 1.4, -8.0), fov: 52, roll: 0.15 };
  else if (ua < 10.75) C = { cam: V(605.0, 0.8, -7.6), look: V(600, 1.3, -7.4), fov: 56, roll: -0.1 };
  else if (ua < 11.4) C = { cam: V(603.6, 0.35, -5.0), look: V(600, 2.4, -6.4), fov: 62, roll: -0.15 };
  else if (ua < 12.15) C = { cam: V(604.9, 3.0, -6.2), look: V(600, 3.3, -5.4), fov: 56, roll: 0.15 };
  else if (ua < 12.75) C = { cam: V(604.2, 4.4, -0.6), look: V(600, 0.4, -3.6), fov: 58, roll: -0.08 };
  else C = { cam: L2(V(600.7, 0.5, -9.7), V(600.6, 0.55, -9.4), (ua - 12.75) / 0.65), look: V(600, 0.9, -3.6), fov: 52 };
  return C; }

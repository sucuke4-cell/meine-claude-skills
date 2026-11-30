// dragon_moves.js — lively motion for westernDragon (+ wyvern) (skill: dragon-motion, 2026-11-30)
// Built from animation research: DreamWorks wing-cycle talk (8 flap phases, tip overshoot), Animation Mentor bird flight
// (strong broad downstroke, tight folded upstroke, head leads / tail last), bat studies (wings fold on the upstroke, steep 30–60° takeoff,
// slow flapping + flare to land), quadruped walk guides (two offset biped cycles, lateral-sequence footfalls LH→LF→RH→RF, tail follows hips),
// lizard biomechanics (sprawling gait = side-to-side spine waves synced to the feet), idle-animation practice (varied idle states, never one loop).
//
//   import { dragonMove } from '../../shared/dragon_moves.js';
//   dragonMove(dr, t, { mode: 'idle' | 'walk' | 'run' | 'takeoff' | 'fly' | 'glide' | 'land' | 'roar' | 'sneeze' | 'eat' | 'sleep' | 'happy' | 'bow' | 'curious',
//                       k: 0..1 (progress for one-shot moves), dist: metres walked (walk/run), pos, yaw, look: Vector3 (world point to look at) })
// Call it INSTEAD of dr.userData.update. Every joint is set absolutely each frame (frames render out of order).
// Size changes speed: small dragons move faster and twitchier, giants slower and heavier (time × 1/√scale).
import * as THREE from 'three';
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = u => { u = cl(u); return u * u * (3 - 2 * u); }, lerp = (a, b, u) => a + (b - a) * u;
const bell = u => Math.sin(Math.PI * cl(u)), frac = x => x - Math.floor(x), hash = n => frac(Math.sin(n * 127.1 + 11.7) * 43758.5453);
const TAU = Math.PI * 2;

function rig(dr) { const u = dr.userData; if (u._rig) return u._rig;
  const R = { u, neckX: u.neck.map(j => j.rotation.x), tailX: u.tail.map(j => j.rotation.x), bodyY: u.body.position.y, bodyRX: u.body.rotation.x, hjX: u.hj.rotation.x, nbX: u.nb.rotation.x,
    innerSX: u.wingInner.map(w => w.scale.x), legBase: u.legs.map(l => [...l.base, l.ft.rotation.x]), seed: (u.S * 977) % 13 };
  u._rig = R; return R; }
// wings: up = raise angle (rad, + = up), sweep = back/forward, pitch = tilt, fold = 0.55 (folded) … 1 (open)
function setWings(R, up, sweep, pitch, fold, asym = 0) { R.u.wings.forEach((w, i) => { const s = i ? 1 : -1; w.rotation.set(pitch, s * sweep, s * (up + asym * s)); R.u.wingInner[i].scale.x = R.innerSX[i] * fold; }); }
function rest(R) { const u = R.u; u.neck.forEach((j, i) => j.rotation.set(R.neckX[i], 0, 0)); u.tail.forEach((j, i) => j.rotation.set(R.tailX[i], 0, 0)); u.body.position.set(0, R.bodyY, 0); u.body.rotation.set(R.bodyRX, 0, 0);
  u.hj.rotation.set(R.hjX, 0, 0); u.nb.rotation.set(R.nbX, 0, 0); u.jaw.rotation.set(0, 0, 0); u.body.scale.set(1, 1, 1);
  u.legs.forEach((l, i) => { const b = R.legBase[i]; l.th.rotation.set(b[0], 0, 0); l.kn.rotation.set(b[1], 0, 0); l.an.rotation.set(b[2], 0, 0); l.ft.rotation.set(b[3], 0, 0); }); }
// neck helper: bend the whole neck (x: + = down/forward, y: turn) spread over the joints — the head leads, the base follows a little later
function neck(R, x, y, t = 0, lag = 0.07) { R.u.neck.forEach((j, i) => { const w = (i + 1) / R.u.neck.length; j.rotation.x += x * 0.16 * w * 2; j.rotation.y += y * 0.12 * (0.6 + w); }); R.u.hj.rotation.x += x * 0.25; R.u.hj.rotation.y += y * 0.35; }
function tailWave(R, t, amp, freq, up = 0) { R.u.tail.forEach((j, i) => { const w = (i + 1) / R.u.tail.length; j.rotation.y += Math.sin(t * freq - i * 0.55) * amp * (0.4 + w); j.rotation.x += up * 0.05; }); }
// lateral-sequence footfalls: LH 0, LF .25, RH .5, RF .75 (legs order in the kit: LF, RF, LH, RH)
function gait(R, c, A, lift, wyv) { const off = wyv ? [0, 0.5] : [0.25, 0.75, 0, 0.5];
  R.u.legs.forEach((l, i) => { const p = frac(c + off[i]), hind = wyv || i > 1, b = R.legBase[i]; let sw, lf = 0;
    if (p < 0.62) sw = lerp(-A, A, p / 0.62); else { const v = sm((p - 0.62) / 0.38); sw = lerp(A, -A, v); lf = bell((p - 0.62) / 0.38); }
    l.th.rotation.x = b[0] + sw - lf * 0.25; l.kn.rotation.x = b[1] + lf * lift * (hind ? -1 : 1); l.an.rotation.x = b[2] + lf * lift * 0.6 * (hind ? 1 : -1); }); }
function flap(R, t, freq, amp, heavy = 0.42) { const p = frac(t * freq), d = heavy; let a, fold;
  if (p < d) { a = lerp(1, -1, sm(p / d)); fold = 1; } else { const v = (p - d) / (1 - d); a = lerp(-1, 1, sm(v)); fold = 1 - 0.4 * bell(v); }   // strong downstroke, folded tight upstroke
  return { a: a * amp, fold, bob: -Math.cos(TAU * (p - 0.12)) }; }

export function dragonMove(dr, t, o = {}) { const R = rig(dr), u = R.u, mode = o.mode ?? 'idle', k = cl(o.k ?? 0), S = u.S ?? 1;
  const ts = t / Math.sqrt(Math.max(0.2, S)), seed = o.seed ?? R.seed; if (o.pos) dr.position.copy(o.pos); if (o.yaw != null) dr.rotation.y = o.yaw;
  rest(R); const br = Math.sin(ts * 1.5 + seed); u.body.scale.set(1 + br * 0.015, 1 + br * 0.02, 1); u.body.position.y += br * 0.01;   // breathing, always
  let off = new THREE.Vector3();
  switch (mode) {
    case 'idle': { // varied idle states (never one loop): pick a behaviour every ~3.5 s
      const slot = Math.floor((ts + seed) / 3.5), v = frac((ts + seed) / 3.5), B = ['look', 'swish', 'stretch', 'sniff', 'tilt', 'shake', 'yawn', 'look'][Math.floor(hash(slot + seed) * 8)];
      setWings(R, u.wyv ? -0.3 : 0.75 + Math.sin(ts * 0.9) * 0.03, u.wyv ? 1.25 : -0.55, u.wyv ? 0.35 : 0.45, 1); tailWave(R, ts, 0.05, 1.3);
      u.body.position.x = Math.sin(ts * 0.35 + seed) * 0.03; neck(R, 0, Math.sin(ts * 0.5 + seed) * 0.15);   // weight shift + slow head drift
      if (B === 'look') neck(R, -0.15 * bell(v), Math.sin(v * Math.PI * 2) * 0.9 * bell(v));
      if (B === 'swish') tailWave(R, ts, 0.22 * bell(v), 3.2);
      if (B === 'stretch') { const e = bell(v); setWings(R, lerp(0.75, 0.25, e), lerp(-0.55, 0.1, e), lerp(0.45, 0, e), 1); neck(R, -0.3 * e, 0); }
      if (B === 'sniff') { const e = bell(v); neck(R, 0.9 * e, 0.2 * Math.sin(v * 9)); u.hj.rotation.x += Math.sin(ts * 14) * 0.05 * e; }
      if (B === 'tilt') { const e = bell(v); u.hj.rotation.z = 0.4 * e; neck(R, 0.15 * e, 0.3 * e); }
      if (B === 'shake') { const e = bell(v * 2) * (v < 0.5 ? 1 : 0); u.hj.rotation.z = Math.sin(ts * 30) * 0.35 * e; u.neck.forEach((j, i) => j.rotation.z = Math.sin(ts * 30 - i * 0.6) * 0.08 * e); }
      if (B === 'yawn') { const e = bell(v); neck(R, -0.4 * e, 0); u.jaw.rotation.x = 0.6 * sm(e * 1.6); }
      break; }
    case 'walk': case 'run': { const run = mode === 'run', stride = (run ? 2.4 : 1.6) * S, c = (o.dist ?? 0) / stride;
      gait(R, c, run ? 0.6 : 0.38, run ? 0.9 : 0.6, u.wyv);
      u.body.rotation.y = Math.sin(TAU * c) * 0.07;                              // lizard spine wave, synced to the feet
      u.body.rotation.z = Math.sin(TAU * c) * 0.03; u.body.position.y += Math.abs(Math.sin(TAU * c * 2)) * (run ? 0.08 : 0.03) - 0.02;   // hips/chest bounce twice per cycle
      u.nb.rotation.y = -Math.sin(TAU * c - 0.4) * 0.06; neck(R, run ? 0.25 : 0.05, 0); u.hj.rotation.x -= Math.sin(TAU * c * 2) * 0.04;   // head counters the body: stays steady
      tailWave(R, TAU * c, run ? 0.12 : 0.08, 1, 0); u.tail.forEach((j, i) => j.rotation.y += -Math.sin(TAU * c - 0.8 - i * 0.5) * 0.05);    // tail follows the hips
      setWings(R, u.wyv ? -0.3 : run ? 0.45 : 0.7, u.wyv ? 1.25 : -0.6, 0.45, run ? 0.9 : 1); break; }
    case 'fly': case 'glide': { const f = mode === 'fly' ? flap(R, ts, 1.1, 0.85) : { a: 0.08 + Math.sin(ts * 0.8) * 0.04, fold: 1, bob: 0 };
      setWings(R, f.a, 0.05, 0, f.fold); u.body.position.y += f.bob * 0.12; u.body.rotation.x = R.bodyRX - 0.08 + f.bob * 0.03;
      neck(R, -0.35, 0); u.hj.rotation.x += f.bob * -0.04;                           // head steady while the body bobs
      u.legs.forEach((l, i) => { l.th.rotation.x = (i > 1 || u.wyv) ? 0.9 : -0.6; l.kn.rotation.x = (i > 1 || u.wyv) ? -0.4 : 1.0; });   // legs tucked
      tailWave(R, ts, 0.06, 1.6); u.tail.forEach(j => j.rotation.x -= 0.03); break; }
    case 'takeoff': { const crouch = sm(k / 0.3) * (1 - sm((k - 0.3) / 0.1)), leap = sm((k - 0.3) / 0.25);
      off.set(0, Math.pow(cl((k - 0.3) / 0.7), 1.4) * 6 * S, Math.pow(cl((k - 0.3) / 0.7), 1.6) * 3 * S);   // steep climb (~55°)
      u.body.position.y -= crouch * 0.35; neck(R, crouch * 0.4, 0); u.legs.forEach((l, i) => { l.kn.rotation.x += crouch * (i > 1 || u.wyv ? -0.6 : 0.6); });
      if (k < 0.35) setWings(R, lerp(0.75, 1.3, sm(k / 0.3)), lerp(-0.55, 0.1, sm(k / 0.3)), 0.2, 1);   // wings raised high: the wind-up
      else { const f = flap(R, (k - 0.35) * 6, 1, 1.0, 0.38); setWings(R, f.a, 0.05, 0, f.fold); u.body.position.y += f.bob * 0.1; }
      u.body.rotation.x = R.bodyRX - leap * 0.35; tailWave(R, ts, 0.1, 2); break; }
    case 'land': { const desc = 1 - sm(k / 0.7), touch = cl((k - 0.7) / 0.3);
      off.set(0, desc * 5 * S, -desc * 2 * S); const f = flap(R, ts, 0.7, 0.5 * desc + 0.1);   // slower flaps + flare to brake
      setWings(R, k < 0.7 ? lerp(f.a, 1.1, sm(k / 0.7)) : lerp(1.1, 0.75, sm(touch)), k < 0.7 ? 0.2 : lerp(0.2, -0.55, sm(touch)), k < 0.7 ? -0.35 : lerp(-0.35, 0.45, touch), k < 0.85 ? 1 : lerp(1, 1, touch));
      u.body.rotation.x = R.bodyRX - 0.3 * (1 - touch); const absorb = bell(touch) * (touch < 1 ? 1 : 0);   // knees absorb + overshoot
      u.body.position.y -= absorb * 0.35; u.legs.forEach((l, i) => { l.th.rotation.x += (1 - touch) * (i > 1 || u.wyv ? -0.4 : -0.5); l.kn.rotation.x += absorb * (i > 1 || u.wyv ? -0.5 : 0.5); });
      neck(R, -0.3 * (1 - touch) + absorb * 0.3, 0); tailWave(R, ts, 0.1, 2); break; }
    case 'roar': { const ant = sm(k / 0.3) * (1 - sm((k - 0.3) / 0.12)), thrust = sm((k - 0.3) / 0.15) * (1 - sm((k - 0.85) / 0.15)), shake = thrust * (k > 0.45 && k < 0.85 ? 1 : 0);
      neck(R, -0.7 * ant + 0.55 * thrust, Math.sin(ts * 40) * 0.03 * shake); u.jaw.rotation.x = 0.7 * thrust + Math.sin(ts * 37) * 0.04 * shake;   // anticipation: head back, then thrust
      u.body.position.z = -0.15 * ant + 0.25 * thrust; u.body.position.y += 0.08 * ant;
      setWings(R, lerp(0.75, 0.35, thrust) + 0.2 * ant, lerp(-0.55, 0.25, thrust), lerp(0.45, -0.1, thrust), 1);   // wings flare to look bigger
      tailWave(R, ts, 0.05 + 0.12 * thrust, 5, thrust * 2); break; }
    case 'sneeze': { const wind = sm(k / 0.6) * (k < 0.6 ? 1 : 0), snap = bell(cl((k - 0.6) / 0.25));
      neck(R, -0.5 * wind + Math.sin(ts * 9) * 0.04 * wind + 0.8 * snap, 0); u.jaw.rotation.x = 0.15 * wind + 0.6 * snap; u.body.position.z = -0.2 * snap;
      setWings(R, 0.75 + 0.4 * snap, -0.55 + 0.3 * snap, 0.45, 1); tailWave(R, ts, 0.04, 2); break; }
    case 'eat': { neck(R, 1.2, Math.sin(ts * 0.7) * 0.2); u.jaw.rotation.x = Math.max(0, Math.sin(ts * 7)) * 0.4; u.hj.rotation.z = Math.sin(ts * 3.5) * 0.15;
      setWings(R, 0.75, -0.55, 0.45, 1); tailWave(R, ts, 0.08, 2.5); break; }
    case 'sleep': { u.nb.rotation.x += 1.0; neck(R, 1.2, 0.9); u.hj.rotation.x -= 0.5; u.body.position.y -= 0.55; u.body.scale.y = 1 + Math.sin(ts * 0.8) * 0.03;   // curled up, slow breathing
      u.legs.forEach((l, i) => { l.th.rotation.x += i > 1 ? -0.6 : -0.9; l.kn.rotation.x += i > 1 ? -0.8 : 1.4; });
      u.tail.forEach((j, i) => j.rotation.y += 0.22); setWings(R, 0.35, -0.9, 0.6, 0.75); break; }
    case 'happy': { tailWave(R, ts, 0.25, 9); u.body.position.y += Math.abs(Math.sin(ts * 7)) * 0.12; neck(R, -0.2 + Math.sin(ts * 7) * 0.1, Math.sin(ts * 3.5) * 0.2);
      setWings(R, 0.75 + Math.sin(ts * 7) * 0.15, -0.4, 0.45, 1); u.jaw.rotation.x = 0.2; break; }
    case 'bow': { const e = sm(k); neck(R, 1.3 * e, 0); u.body.rotation.x = R.bodyRX + 0.15 * e; u.legs[0] && (u.legs[0].th.rotation.x += -0.6 * e);
      setWings(R, lerp(0.75, 0.2, e), lerp(-0.55, 0.3, e), 0.3, 1); break; }
    case 'curious': { neck(R, 0.4, 0); u.hj.rotation.z = Math.sin(ts * 1.2) * 0.35; u.body.position.z = 0.15; u.hj.rotation.x += Math.sin(ts * 12) * 0.03 * (Math.sin(ts * 0.9) > 0 ? 1 : 0);
      setWings(R, 0.7, -0.5, 0.45, 1); tailWave(R, ts, 0.1, 3); break; }
  }
  // look at a world point: the head turns most, the neck less (head leads)
  if (o.look) { dr.updateMatrixWorld(true); const hp = new THREE.Vector3(); u.head.getWorldPosition(hp); const d = o.look.clone().sub(hp); const inv = dr.quaternion.clone().invert(); d.applyQuaternion(inv);
    const yaw = cl(Math.atan2(d.x, d.z), -1.2, 1.2), pitch = cl(-Math.atan2(d.y, Math.hypot(d.x, d.z)), -0.6, 0.6); neck(R, pitch * 0.6, yaw * 1.0); u.hj.rotation.y += yaw * 0.3; }
  if (o.pos) dr.position.add(off.applyAxisAngle(new THREE.Vector3(0, 1, 0), dr.rotation.y));
  dr.updateMatrixWorld(true);   // dragonegg1 lesson: props/cameras read head/jaw world positions right after this call
}

// ===== Motion kit: natural, fluid movement for characters AND objects =====
// Every function is a PURE function of time t (frames render in parallel, in any order) — no state between frames.
// Built on the 12 animation principles: ease in/out, anticipation, overshoot + settle, follow-through, overlap,
// arcs, secondary motion, squash & stretch, weight, timing, staging, appeal.
import * as THREE from 'three';
const v3 = (x, y, z) => new THREE.Vector3(x, y, z);
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a, b, u) => a + (b - a) * u;

// ---------- easing ----------
export const E = {
  linear: u => clamp(u),
  inOut: u => { u = clamp(u); return u * u * (3 - 2 * u); },
  smoother: u => { u = clamp(u); return u * u * u * (u * (u * 6 - 15) + 10); },
  out: u => 1 - Math.pow(1 - clamp(u), 3),
  in: u => Math.pow(clamp(u), 3),
  outBack: (u, s = 1.6) => { u = clamp(u) - 1; return 1 + (s + 1) * u * u * u + s * u * u; },        // overshoot then settle
  inBack: (u, s = 1.4) => { u = clamp(u); return (s + 1) * u * u * u - s * u * u; },                 // anticipation: pull back first
  inOutBack: (u, s = 1.3) => { u = clamp(u); const c = s * 1.525; return u < 0.5 ? (Math.pow(2 * u, 2) * ((c + 1) * 2 * u - c)) / 2 : (Math.pow(2 * u - 2, 2) * ((c + 1) * (u * 2 - 2) + c) + 2) / 2; },
  outElastic: u => { u = clamp(u); if (u === 0 || u === 1) return u; return Math.pow(2, -10 * u) * Math.sin((u * 10 - 0.75) * (2 * Math.PI / 3)) + 1; },
  outBounce: u => { u = clamp(u); const n = 7.5625, d = 2.75; if (u < 1 / d) return n * u * u; if (u < 2 / d) return n * (u -= 1.5 / d) * u + 0.75; if (u < 2.5 / d) return n * (u -= 2.25 / d) * u + 0.9375; return n * (u -= 2.625 / d) * u + 0.984375; },
};

// smooth deterministic noise (sum of incommensurate sines) — use for anything that should "drift" organically
export function noise1(t, seed = 0) { return (Math.sin(t * 1.13 + seed * 12.9) * 0.5 + Math.sin(t * 2.31 + seed * 4.7) * 0.3 + Math.sin(t * 4.07 + seed * 7.3) * 0.2); }
export function hash(n) { const s = Math.sin(n * 127.1) * 43758.5453; return s - Math.floor(s); }

// ---------- keyframe tracks ----------
// keys: [[time, value, ease?], ...]; value = number OR object of numbers (missing fields = 0). Ease applies to the segment that ENDS at that key.
export function track(keys, t) {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) {
    const [t1, b, ez] = keys[i]; if (t > t1 && i < keys.length - 1) continue;
    const [t0, a] = keys[i - 1]; const u = (E[ez || 'inOut'])((t - t0) / Math.max(1e-4, t1 - t0));
    if (typeof a === 'number') return lerp(a, b, u);
    const o = {}; for (const k of new Set([...Object.keys(a), ...Object.keys(b)])) o[k] = lerp(a[k] || 0, b[k] || 0, u); return o;
  }
  return keys[keys.length - 1][1];
}
export function mixPose(a, b, k) { const o = {}; for (const key of new Set([...Object.keys(a), ...Object.keys(b)])) o[key] = lerp(a[key] || 0, b[key] || 0, k); return o; }
export function addPose(...ps) { const o = {}; for (const p of ps) for (const k in p) o[k] = (o[k] || 0) + p[k]; return o; }
// damped spring response to a step from `from` to `to` at time t0 (overshoots, then settles) — closed form
export function spring(t, t0, from, to, freq = 2.6, damp = 0.32) { const d = t - t0; if (d <= 0) return from; const w = freq * 2 * Math.PI; return to + (from - to) * Math.exp(-damp * w * d) * Math.cos(w * Math.sqrt(1 - damp * damp) * d); }

// ---------- character life (for block avatars; numbers are pose fields understood by applyBlock) ----------
// breathing + weight shift + head drift: call for EVERY visible character every frame, add on top of the acting pose
export function idle(t, seed = 0, energy = 1) {
  const b = Math.sin(t * 1.6 + seed) ; // ~4 s breath
  return { breath: b * 0.012 * energy, bodyZ: noise1(t * 0.35, seed) * 0.03 * energy, hipX: noise1(t * 0.3, seed + 3) * 0.05 * energy,
    headY: noise1(t * 0.45, seed + 7) * 0.12 * energy, headX: noise1(t * 0.38, seed + 9) * 0.05 * energy + b * 0.01,
    armLz: 0.05 + b * 0.015, armRz: -0.05 - b * 0.015, armLx: noise1(t * 0.5, seed + 1) * 0.04, armRx: noise1(t * 0.5, seed + 2) * 0.04 };
}
// blinks every 2.5–5 s for ~0.13 s (deterministic per character); double-blink sometimes
export function blinkOn(t, seed = 0) {
  const period = 3.4, k = Math.floor((t + seed * 1.7) / period), local = (t + seed * 1.7) - k * period; const at = 0.4 + hash(k + seed * 31) * 2.4;
  return (local > at && local < at + 0.13) || (hash(k * 7 + seed) > 0.75 && local > at + 0.28 && local < at + 0.4);
}
// face string for avatars_block: blink overrides mouth for a moment; lip flap while speaking (varied, not a fixed loop)
export function faceFrame(base, t, speaking, seed = 0) {
  if (blinkOn(t, seed)) return base + '~b';
  if (!speaking) return base;
  const k = Math.floor(t * 11 + noise1(t * 3, seed) * 2); const r = hash(k + seed); return r < 0.22 ? base : base + '~' + (r < 0.5 ? 'a' : r < 0.75 ? 'o' : 'e');
}
// walk driven by DISTANCE travelled (feet never slide). stride = metres per full 2-step cycle (≈ 2.4 × avatar scale)
export function walk(dist, stride, amt = 1) {
  const ph = dist / stride * Math.PI * 2; const s = Math.sin(ph), s2 = Math.sin(ph - 0.35);
  return { legL: s * 0.6 * amt, legR: -s * 0.6 * amt, armLx: -s2 * 0.55 * amt, armRx: s2 * 0.55 * amt, armLz: 0.06, armRz: -0.06,
    hipY: Math.abs(Math.cos(ph)) * 0.14 * amt - 0.07 * amt, bodyY: s * 0.07 * amt, headY: -s * 0.05 * amt, bodyX: 0.05 * amt, bodyZ: Math.cos(ph) * 0.025 * amt };
}
export function run(dist, stride, amt = 1) {
  const ph = dist / stride * Math.PI * 2; const s = Math.sin(ph), s2 = Math.sin(ph - 0.25);
  return { legL: s * 1.0 * amt, legR: -s * 1.0 * amt, armLx: -s2 * 1.1 * amt, armRx: s2 * 1.1 * amt, armLz: 0.12, armRz: -0.12,
    hipY: Math.abs(Math.cos(ph)) * 0.35 * amt - 0.1, bodyY: s * 0.12 * amt, headY: -s * 0.08 * amt, bodyX: 0.22 * amt, headX: -0.12 * amt };
}
// distance along a move that starts at t0 and lasts dur, with natural acceleration and braking
export function travel(t, t0, dur, total, accel = 0.25) {
  const u = clamp((t - t0) / dur), a = accel; // velocity ramps up over a, holds, ramps down over a (trapezoid, integrated)
  const vmax = 1 / (1 - a); let d;
  if (u < a) d = vmax * u * u / (2 * a); else if (u < 1 - a) d = vmax * (a / 2 + (u - a)); else { const r = 1 - u; d = 1 - vmax * r * r / (2 * a); }
  return total * clamp(d);
}
// a gesture: anticipation (small pull the other way) → fast move with overshoot → hold → relaxed return.
// returns a weight 0..~1.08 to mix a target pose in: mixPose(base, target, gestureW(...))
export function gestureW(t, t0, hold = 0.8, inT = 0.32, outT = 0.45) {
  const d = t - t0; if (d < 0) return 0;
  if (d < inT) return E.inOutBack(d / inT, 1.4);
  if (d < inT + hold) return 1 + 0.06 * Math.exp(-(d - inT) * 6) * Math.cos((d - inT) * 18); // tiny settle wobble
  return 1 - E.inOut((d - inT - hold) / outT);
}
// head turns first, body follows later (overlap); returns {headY, bodyYaw} toward target yaw change made at t0
export function turnTo(t, t0, fromYaw, toYaw) {
  const head = spring(t, t0, fromYaw, toYaw, 2.4, 0.55), body = spring(t, t0 + 0.12, fromYaw, toYaw, 1.4, 0.7);
  return { headY: clamp(head - body, -0.9, 0.9), bodyYaw: body };
}
// reaction "take": quick squash-down then pop up (surprise / shock). returns pose
export function take(t, t0, amt = 1) { const d = t - t0; if (d < 0 || d > 0.9) return {}; const k = d < 0.12 ? -E.out(d / 0.12) : spring(d, 0.12, -1, 0, 3.2, 0.35); return { hipY: k * 0.18 * amt, headX: -k * 0.25 * amt, armLz: -k * 0.5 * amt, armRz: k * 0.5 * amt, squash: k * 0.06 * amt }; }

// apply a full pose to a block avatar (extends poseBlock with hip bob, breathing, squash and body yaw)
export function applyBlock(av, p = {}) {
  const P = av.userData.P;
  P.armL.rotation.set(p.armLx || 0, 0, p.armLz || 0); P.armR.rotation.set(p.armRx || 0, 0, p.armRz || 0);
  P.legL.rotation.x = p.legL || 0; P.legR.rotation.x = p.legR || 0;
  P.head.rotation.set(p.headX || 0, p.headY || 0, p.headZ || 0); P.body.rotation.set(p.bodyX || 0, p.bodyY || 0, p.bodyZ || 0);
  P.hip.position.y = 2.0 + (p.hipY || 0); P.hip.rotation.x = p.hipX || 0;
  if (P.elbowL) for (const sd of ['L', 'R']) { const ex = p['elbow' + sd + 'x'] || 0, ez = p['elbow' + sd + 'z'] || 0; P['elbow' + sd].rotation.set(ex, 0, ez);   // elbows (avatars_block o.elbows)
    const b = P['bicep' + sd]; if (b) { const k = Math.min(1, (Math.abs(ex) + Math.abs(ez)) / 1.8), m = P.o.muscles; b.scale.set(0.9 + 0.35 * k * m, 1.0 + 0.2 * k * m, 0.6 + 0.25 * m + 0.55 * k * m); } }
  const sq = p.squash || 0, br = p.breath || 0; P.body.scale.set(1 - sq * 0.5 - br * 0.3, 1 + sq + br, 1 - sq * 0.5 + br * 0.5);
}

// ---------- objects ----------
// drop from height h0 at time t0: real gravity, energy loss per bounce, squash on impact, settles. returns {y, sx, sy, rest}
export function bounce(t, t0, h0, o = {}) {
  const g = o.g ?? 14, e = o.e ?? 0.5; let d = t - t0; if (d < 0) return { y: h0, sx: 1, sy: 1, rest: false };
  let tf = Math.sqrt(2 * h0 / g); if (d < tf) { const vy = g * d; const st = Math.min(0.25, vy * 0.012); return { y: h0 - 0.5 * g * d * d, sx: 1 - st * 0.5, sy: 1 + st, rest: false }; }
  d -= tf; let v = g * tf * e, n = 0;
  while (v > 0.4 && n < 12) { const dur = 2 * v / g; if (d < dur) { const imp = Math.exp(-d * 28) * Math.min(0.35, v * 0.05); return { y: v * d - 0.5 * g * d * d, sx: 1 + imp, sy: 1 - imp, rest: false }; } d -= dur; v *= e; n++; }
  const imp = Math.exp(-d * 18) * 0.06 * Math.cos(d * 30); return { y: 0, sx: 1 + imp, sy: 1 - imp, rest: true };
}
// thrown object: parabolic arc from a to b (with extra height), u 0..1; returns position
export function arc(a, b, u, height = 1) { const p = a.clone().lerp(b, u); p.y += 4 * height * u * (1 - u); return p; }
// a hanging/attached thing that swings and settles after being disturbed at t0 (lamps, signs, bags, ears)
export function swing(t, t0, amp = 0.4, freq = 1.1, damp = 0.12) { const d = t - t0; if (d < 0) return 0; return amp * Math.exp(-damp * 2 * Math.PI * freq * d) * Math.sin(2 * Math.PI * freq * d); }
// wind sway for plants, flags, hair: layered, gusty
export function wind(t, seed = 0, strength = 1) { const gust = 0.6 + 0.4 * Math.max(0, noise1(t * 0.15, seed + 50)); return noise1(t * 0.9, seed) * 0.06 * strength * gust; }
// pop-in for props/UI: scale with overshoot instead of appearing
export function popScale(t, t0, dur = 0.35) { return t < t0 ? 0 : E.outBack((t - t0) / dur, 2.0); }
// camera: never perfectly still — tiny handheld breathing (amp in metres); use 0.01–0.03 on "steady" shots
export function camBreath(t, amp = 0.015, seed = 0) { return v3(noise1(t * 0.4, seed) * amp, noise1(t * 0.33, seed + 5) * amp * 0.7, 0); }

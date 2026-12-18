// fight_kit.js — fight choreography for the R6-style block avatars (skill: fight-choreo, 2026-12-18).
// From the user's reference (Roblox "cutscene test" fights, R6 rigs) + animation craft (anticipation → fast strike → hit-stop → follow-through,
// impact frames, smears/speed lines, Dutch angles, cuts every 0.3–1.0 s). Everything is a pure function of t (frames render out of order).
//
//   FP                        pose library: guard, crouch, dash, dodgeSide, dodgeBack, clawR, clawL, followR, tuck, airKick, block, uppercut, punchR, land,
//                             recoil, fly, kneel, roar + weapon poses kGuard, kOver, kChop, kSweepA/B, kThrust, kRecoil, kFly, kRoar
//   applyFP(av, pose)         sets torso lean/twist (P.body), arms, legs, head; returns the drop (how far the hips sink, world units)
//   track(keys)(t)            keyframed character: [{t, p:'pose', pos:[x,y,z], ry, rx, rz, arc, ease}] → { pose, pos, ry, rx, rz }
//   place(av, s)              applies a track sample: position (minus the drop), rotation order YXZ so flips/leans stay correct
//   speedTunnel(t, amt, o)    radial speed-line tunnel overlay (charge / dash / "focus" shots) with a clear centre
//   redImpact(t, on, o)       the reference's impact frame: picture → white silhouettes on red with white diagonal streaks (2–8 frames)
//   whiteFlash(t, times, o)   1–2 frame white flash on a hit
//   EASE                      snap (fast strike), smooth, back (overshoot), slowIn (wind-up), linear
import * as THREE from 'three';
const cl = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), lerp = (a, b, u) => a + (b - a) * u;
export const EASE = { linear: u => u, smooth: u => u * u * (3 - 2 * u), snap: u => 1 - Math.pow(1 - u, 4), slowIn: u => u * u * u, back: u => { const s = 1.7; u -= 1; return u * u * ((s + 1) * u + s) + 1; } };
// pose fields: bx (lean fwd), by (twist), bz (side lean), lx/lz rx/rz (arms; -x = forward/up, outward = -lz / +rz), llx/llz rlx/rlz (legs; -x = forward), hx/hy (head), drop (0..1 hip sink)
const P0 = { bx: 0, by: 0, bz: 0, lx: 0.05, lz: -0.08, rx: 0.05, rz: 0.08, llx: 0, llz: 0, rlx: 0, rlz: 0, hx: 0, hy: 0, drop: 0 };
export const FP = {
  idle: {},
  guard:    { bx: 0.15, by: 0.3, lx: -1.25, lz: -0.2, rx: -0.6, rz: 0.35, llx: -0.35, llz: -0.15, rlx: 0.35, rlz: 0.15, drop: 0.1 },
  crouch:   { bx: 0.35, by: 0.2, lx: -1.4, lz: -0.35, rx: -0.9, rz: 0.45, llx: -0.65, llz: -0.28, rlx: 0.6, rlz: 0.28, hx: -0.25, drop: 0.28 },
  dash:     { bx: 0.6, lx: 0.9, lz: -0.35, rx: 1.0, rz: 0.35, llx: -0.95, rlx: 0.75, hx: -0.4, drop: 0.15 },
  dodgeSide:{ bx: -0.05, bz: 0.4, lx: -0.5, lz: -0.95, rx: -0.3, rz: 0.45, llz: -0.55, rlz: 0.2, drop: 0.2 },
  dodgeBack:{ bx: -0.55, lx: -0.9, lz: -0.6, rx: -0.9, rz: 0.6, llx: -0.6, rlx: 0.5, hx: 0.2, drop: 0.15 },
  clawR:    { bx: 0.35, by: -0.55, rx: -1.7, rz: 0.55, lx: 0.45, lz: -0.3, llx: -0.75, rlx: 0.5, drop: 0.18 },
  followR:  { bx: 0.45, by: 0.65, rx: -1.25, rz: -0.7, lx: 0.3, lz: -0.5, llx: -0.8, rlx: 0.55, drop: 0.22 },
  clawL:    { bx: 0.35, by: 0.55, lx: -1.7, lz: -0.55, rx: 0.45, rz: 0.3, llx: 0.5, rlx: -0.75, drop: 0.18 },
  tuck:     { bx: 0.55, lx: -2.3, lz: -0.3, rx: -2.3, rz: 0.3, llx: -1.45, rlx: -1.25, hx: 0.3 },
  airKick:  { bx: -0.55, lx: -1.5, lz: -0.7, rx: 0.6, rz: 0.85, llx: 0.45, rlx: -1.75, hx: 0.1 },
  block:    { bx: 0.12, lx: -1.95, lz: 0.65, rx: -1.95, rz: -0.65, llx: -0.45, llz: -0.2, rlx: 0.5, rlz: 0.2, hx: 0.15, drop: 0.16 },
  uppercut: { bx: -0.3, by: 0.45, rx: -2.95, rz: 0.1, lx: 0.55, lz: -0.45, llx: -0.55, rlx: 0.65, hx: -0.3, drop: 0.04 },
  punchR:   { bx: 0.3, by: -0.5, rx: -1.6, rz: 0.05, lx: 0.5, lz: -0.3, llx: -0.8, rlx: 0.6, drop: 0.15 },
  land:     { bx: 0.55, lx: -0.35, lz: -0.85, rx: -1.0, rz: 0.75, llx: -0.95, llz: -0.32, rlx: 0.85, rlz: 0.32, hx: -0.35, drop: 0.36 },
  recoil:   { bx: -0.45, by: 0.3, lx: -0.6, lz: -1.0, rx: -0.4, rz: 1.0, llx: -0.3, rlx: 0.45, hx: -0.45, drop: 0.05 },
  fly:      { bx: -0.65, lx: -2.4, lz: -0.6, rx: -2.4, rz: 0.6, llx: -0.6, rlx: -0.2, hx: -0.5 },
  walkHero: { bx: 0.05, lx: 0.15, lz: -0.35, rx: 0.15, rz: 0.35, hx: -0.05 },
  // weapon holder (sword in the right hand; both hands on the hilt = rx ≈ lx, lz ≈ -rz inward)
  kGuard:   { bx: 0.1, rx: -1.15, rz: -0.3, lx: -1.15, lz: 0.3, llx: -0.4, llz: -0.15, rlx: 0.45, rlz: 0.15, drop: 0.1 },
  kOver:    { bx: -0.2, rx: -3.0, rz: -0.25, lx: -3.0, lz: 0.25, llx: -0.45, rlx: 0.45, hx: -0.15, drop: 0.05 },
  kChop:    { bx: 0.5, rx: -1.05, rz: -0.25, lx: -1.05, lz: 0.25, llx: -0.8, rlx: 0.6, hx: 0.15, drop: 0.2 },
  kSweepA:  { by: 1.0, rx: -1.55, rz: 0.9, lx: -1.55, lz: 1.2, llx: -0.5, rlx: 0.5, drop: 0.12 },
  kSweepB:  { by: -1.0, rx: -1.55, rz: -1.2, lx: -1.55, lz: -0.9, llx: -0.5, rlx: 0.5, drop: 0.12 },
  kThrust:  { bx: 0.3, rx: -1.57, rz: -0.12, lx: -1.57, lz: 0.12, llx: -0.85, rlx: 0.65, drop: 0.18 },
  kRecoil:  { bx: -0.4, by: -0.3, rx: -0.6, rz: 0.9, lx: -0.3, lz: -0.9, llx: 0.4, rlx: -0.3, hx: -0.45 },
  kFly:     { bx: -0.6, rx: -2.3, rz: 0.6, lx: -2.0, lz: -0.6, llx: -0.7, rlx: -0.3, hx: -0.5 },
  kRoar:    { bx: -0.25, rx: -0.4, rz: 0.9, lx: -0.4, lz: -0.9, llx: -0.45, llz: -0.2, rlx: 0.45, rlz: 0.2, hx: -0.55, drop: 0.12 },
};
const get = p => ({ ...P0, ...(typeof p === 'string' ? FP[p] : p) });
export function blendFP(a, b, k) { a = get(a); b = get(b); const o = {}; for (const key in P0) o[key] = lerp(a[key], b[key], k); return o; }
export function applyFP(av, pose) { const p = get(pose), P = av.userData.P;
  P.body.rotation.set(p.bx, p.by, p.bz); P.armL.rotation.set(p.lx, 0, p.lz); P.armR.rotation.set(p.rx, 0, p.rz);
  P.legL.rotation.set(p.llx, 0, p.llz); P.legR.rotation.set(p.rlx, 0, p.rlz); P.head.rotation.set(p.hx, p.hy, 0);
  if (P.elbowL) { P.elbowL.rotation.set(0, 0, 0); P.elbowR.rotation.set(0, 0, 0); }
  return p.drop * 2.0 * av.scale.y * 0.55; }   // hips sink ~half a leg length at drop 1
// keys: [{ t, p, pos:[x,y,z], ry, rx, rz, arc, ease }] — values hold until the next key; 'ease' of a key shapes the move INTO it
export function track(keys) { keys = keys.map(k => ({ rx: 0, rz: 0, arc: 0, ease: 'smooth', ...k }));
  return t => { let i = 0; while (i < keys.length - 1 && t >= keys[i + 1].t) i++; const A = keys[i], B = keys[Math.min(i + 1, keys.length - 1)];
    const raw = B === A ? 0 : cl((t - A.t) / (B.t - A.t)), k = B === A ? 0 : EASE[B.ease](raw);
    let dy = B.ry - A.ry; if (!B.spin) { while (dy > Math.PI) dy -= 2 * Math.PI; while (dy < -Math.PI) dy += 2 * Math.PI; }
    return { pose: blendFP(A.p, B.p, k), pos: new THREE.Vector3(lerp(A.pos[0], B.pos[0], k), lerp(A.pos[1], B.pos[1], k) + Math.sin(raw * Math.PI) * B.arc, lerp(A.pos[2], B.pos[2], k)),
      ry: A.ry + dy * k, rx: lerp(A.rx, B.rx, k), rz: lerp(A.rz, B.rz, k), i, k: raw }; }; }
export function place(av, s) { const drop = applyFP(av, s.pose); av.rotation.order = 'YXZ'; av.rotation.set(s.rx, s.ry, s.rz); av.position.copy(s.pos); av.position.y -= drop; return av; }
// ---------------- overlays (DOM, z-index under the captions) ----------------
const els = {};
function cnv(id, z = 7) { let c = els[id]; if (!c) { c = document.createElement('canvas'); c.dataset.fx = 1; c.width = 1080; c.height = 1920; c.style.cssText = `position:absolute;left:0;top:0;width:1080px;height:1920px;pointer-events:none;z-index:${z};display:none`; document.body.appendChild(c); els[id] = c; } return c; }
const hash = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
export function speedTunnel(t, amt, o = {}) { const c = cnv('tunnel'); c.style.display = amt > 0 ? 'block' : 'none'; if (amt <= 0) return; const g = c.getContext('2d'); g.clearRect(0, 0, 1080, 1920);
  const cx = o.x ?? 540, cy = o.y ?? 900, fr = Math.floor(t * 24), n = o.n ?? 90; g.save(); g.translate(cx, cy); g.globalAlpha = amt;
  for (let i = 0; i < n; i++) { const a = (i + hash(fr * 3 + i)) / n * Math.PI * 2, r0 = (o.hole ?? 330) + hash(fr + i * 7) * 260, w = 2 + hash(i * 13 + fr) * 7;
    g.strokeStyle = i % 3 ? (o.color ?? 'rgba(120,150,255,0.85)') : (o.color2 ?? 'rgba(230,240,255,0.95)'); g.lineWidth = w; g.beginPath(); g.moveTo(Math.cos(a) * r0, Math.sin(a) * r0); g.lineTo(Math.cos(a) * 1700, Math.sin(a) * 1700); g.stroke(); }
  g.restore(); }
export function redImpact(t, on, o = {}) { const c = cnv('redimp', 6), gl = o.canvas || document.querySelector('canvas:not([data-fx])');
  if (gl) gl.style.filter = on ? 'grayscale(1) brightness(1.5) contrast(7)' : '';   /* bright fighters → white, dark world → black; screen-blended red turns the black red */ c.style.display = on ? 'block' : 'none'; if (!on) return;
  c.style.mixBlendMode = 'screen'; const g = c.getContext('2d'), fr = Math.floor(t * 24); g.clearRect(0, 0, 1080, 1920); g.fillStyle = o.color ?? '#c8101c'; g.fillRect(0, 0, 1080, 1920);
  g.save(); g.translate(540, 960); g.rotate(o.angle ?? -0.62);
  for (let i = 0; i < 46; i++) { const y = (hash(fr * 5 + i) - 0.5) * 2600, h = 3 + hash(i * 9 + fr) * 16, x0 = (hash(i + fr * 2) - 0.5) * 1600; g.fillStyle = i % 4 ? 'rgba(255,90,90,0.55)' : 'rgba(255,255,255,0.9)'; g.fillRect(x0 - 900, y, 1800 + hash(i) * 600, h); }
  g.restore(); }
export function whiteFlash(t, times, o = {}) { let a = 0; for (const h of times) { const d = t - h; if (d >= 0 && d < (o.dur ?? 0.07)) a = Math.max(a, (o.max ?? 0.85) * (1 - d / (o.dur ?? 0.07))); }
  let e = els.flash; if (!e) { e = document.createElement('div'); e.style.cssText = 'position:absolute;inset:0;pointer-events:none;z-index:7;background:#fff'; document.body.appendChild(e); els.flash = e; } e.style.opacity = a; e.style.display = a > 0 ? 'block' : 'none'; }
export function resetOverlays() { for (const k in els) if (els[k]) els[k].style.display = 'none'; const gl = document.querySelector('canvas:not([data-fx])'); if (gl) gl.style.filter = ''; }

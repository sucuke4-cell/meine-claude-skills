// body_kit.js — people who feel alive (skill: body-motion, 2026-11-30). Pose layers for block avatars (add them to act(av, face, pose)).
//   bodyLife(t, seed, o)  → idle variety: weight shift foot to foot + every 4–7 s one small behaviour (scratch head, look away, cross arms,
//                           hands out, tap foot, check hand, stretch, shrug) with smooth in/out. o.calm (0..1) reduces it, o.mood 'nervous'|'proud'|'sad'
//   talkBeats(t, line, o) → beat gestures on stressed words while speaking (numbers, CAPS, words before ! or ?) + a small nod at the end of each sentence
//                           line = { start, dur, text } from timeline.json (VO[key])
//   gazeLead(t, t0, yaw)  → turning toward something: eyes/head first, then the body follows 0.25 s later (head leads)
//   reactTo(t, t0, kind)  → quick reaction to an event: 'startle' | 'laugh' | 'wince' | 'proud'
// Rules: never stand frozen; one behaviour at a time; speaker gestures land ON the stressed word; listeners nod or react, they do not idle.
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), bell = u => Math.sin(Math.PI * cl(u)), frac = x => x - Math.floor(x), hash = n => frac(Math.sin(n * 91.7 + 3.1) * 43758.5453);
const add = (a, b, k = 1) => { for (const key in b) a[key] = (a[key] || 0) + b[key] * k; return a; };
const FIDGET = {
  scratch: { armRx: -2.7, armRz: 0.35, headZ: 0.14, headX: 0.08 }, lookAway: { headY: 0.75, headX: -0.05 }, cross: { armLx: -1.2, armLz: 0.9, armRx: -1.2, armRz: -0.9 },
  handsOut: { armLz: -0.45, armRz: 0.45, armLx: -0.2, armRx: -0.2 }, checkHand: { armRx: -1.45, armRz: -0.2, headX: 0.35, headY: -0.15 }, stretch: { armLx: -2.9, armRx: -2.9, bodyX: -0.08, headX: -0.15 },
  shrug: { armLz: -0.25, armRz: 0.25, headZ: 0.1, hipY: 0.05 }, tap: {} };
export function bodyLife(t, seed = 0, o = {}) { const p = {}, calm = o.calm ?? 0, k = 1 - calm * 0.7;
  const ws = Math.sin(t * 0.55 + seed * 1.3); add(p, { bodyZ: ws * 0.035, hipX: ws * 0.03, legL: Math.max(0, ws) * 0.06, legR: Math.max(0, -ws) * 0.06 }, k);   // weight shift
  const per = 4 + hash(seed) * 3, slot = Math.floor((t + seed * 2.3) / per), u = frac((t + seed * 2.3) / per);
  const names = o.mood === 'nervous' ? ['scratch', 'lookAway', 'tap', 'checkHand', 'shrug'] : o.mood === 'proud' ? ['cross', 'stretch', 'handsOut', 'cross'] : o.mood === 'sad' ? ['checkHand', 'lookAway', 'shrug'] : Object.keys(FIDGET);
  const f = names[Math.floor(hash(slot + seed * 17) * names.length)], e = cl(Math.min(u / 0.12, (0.62 - u) / 0.12)) * (u < 0.62 ? 1 : 0);   // in 0.12, hold, out by 0.62, rest
  if (f === 'tap') add(p, { legR: Math.max(0, Math.sin(t * 14)) * 0.12 }, e * k); else if (f === 'lookAway') add(p, { headY: (hash(slot) < 0.5 ? -1 : 1) * 0.75, headX: -0.05 }, e * k); else add(p, FIDGET[f], e * k);
  if (o.mood === 'sad') add(p, { headX: 0.3, bodyX: 0.08, armLz: 0.05, armRz: -0.05 }); if (o.mood === 'proud') add(p, { headX: -0.12, bodyX: -0.06 });
  if (o.mood === 'nervous') add(p, { headY: Math.sin(t * 3.1 + seed) * 0.08, bodyZ: Math.sin(t * 5 + seed) * 0.015 });
  return p; }
export function talkBeats(t, line, o = {}) { const p = {}; if (!line) return p; const d = t - line.start; if (d < -0.1 || d > line.dur + 0.4) return p;
  const words = line.text.split(/\s+/), tot = words.reduce((s, w) => s + w.length + 1, 0); let c = 0, hand = 0;
  words.forEach((w, i) => { const ws = line.start + line.dur * c / tot; c += w.length + 1; const stressed = /\d|[A-Z]{2,}|[!?]$/.test(w) || (i === 0) || /^(never|only|every|all|nobody|huge|giant|tiny)$/i.test(w.replace(/\W/g, ''));
    if (stressed) { const u = (t - ws + 0.12) / 0.45; if (u > 0 && u < 1) { const side = (hand++ + (o.seed ?? 0)) % 2 ? 'R' : 'L'; add(p, side === 'R' ? { armRx: -1.0, armRz: 0.25 } : { armLx: -1.0, armLz: -0.25 }, bell(u)); add(p, { headX: -0.08 }, bell(u)); } }
    if (/[.!?]$/.test(w)) { const u = (t - (line.start + line.dur * c / tot)) / 0.35; if (u > 0 && u < 1) add(p, { headX: 0.18 }, bell(u)); } });
  return p; }
export function gazeLead(t, t0, yaw, o = {}) { const d = t - t0, s = u => { u = cl(u); return u * u * (3 - 2 * u); };
  return { headY: yaw * 0.6 * s(d / 0.25) + yaw * -0.25 * s((d - 0.25) / 0.4), bodyY: yaw * 0.5 * s((d - 0.25) / 0.45) }; }
export function reactTo(t, t0, kind = 'startle') { const u = (t - t0) / (kind === 'laugh' ? 1.2 : 0.7); if (u < 0 || u > 1) return {}; const e = bell(u);
  if (kind === 'startle') return { bodyX: -0.15 * e, headX: -0.2 * e, armLx: -1.2 * e, armRx: -1.2 * e, hipY: 0.08 * e };
  if (kind === 'laugh') return { bodyX: 0.25 * e * (0.7 + 0.3 * Math.sin(t * 18)), headX: -0.15 * e, armLz: 0.3 * e, armRz: -0.3 * e };
  if (kind === 'wince') return { headZ: 0.25 * e, headX: 0.15 * e, bodyX: 0.1 * e, armRx: -0.8 * e };
  if (kind === 'proud') return { headX: -0.2 * e, bodyX: -0.1 * e, armLz: -0.3 * e, armRz: 0.3 * e }; return {}; }

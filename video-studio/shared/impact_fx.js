// impact_fx.js — hit / text / light effects for the user's story Shorts (skill: impact-fx, 2026-12-01).
// Recipes adapted from video-shotcraft (Apache-2.0, © Vincentwei1021: shot cards impact-feedback, speed-ramp-freeze,
// flying-words, glitch-cycle, typewriter-moves, spotlight-sweep-moves, trailer-grammar-moves). Rewritten from scratch as
// DOM/canvas overlays for our three.js pipeline; every effect is a pure function of t (frames render out of order in
// parallel workers) — call each effect EVERY frame (it hides itself when inactive). No sounds were copied.
//
//   animeImpact(t, t0, o)        3 frames: negative + grey + contrast on the 3D image, radial speed lines, red/cyan fringe — the ONE biggest hit
//   hitTime(t, hits, o)          hit-stop: the scene time freezes 2 frames at each hit, then catches up (no lasting delay) → renderAt(hitTime(t,…))
//   comboCounter(id, t, hits, o) "×1 ×2 ×3" that grows and kicks harder every hit · hitNumber(id, t, t0, text, o) number pops up and floats away
//   flyingWords(id, t, t0, dur, words, o)  words fly through a tunnel toward the camera (dream, overthinking, a list of things)
//   typewriter(id, t, t0, o)     types a wrong word, hesitates, deletes it, types the right one faster (comedy correction)
//   glitchText(id, t, t0, dur, text, o)    letters scramble with horizontal jitter and red/cyan split, settles on the text
//   spotlight(t, t0, dur, o)     darkness with a growing circle of light (stage reveal, "only Dex could see")
//   flashes(t, times, o)         paparazzi / camera flashes (2 white frames each) · freezeFrame(t, t0, dur, o) freeze-frame tag ("Yep. That's me.")
const F = 1 / 30, clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), lerp = (a, b, u) => a + (b - a) * u;
const hash = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const frameOf = t => Math.round(t * 30);
const els = {};
// 2026-12-02 (scam1 + meta1 lesson): an effect called only inside one scene stayed on screen for the rest of the video (its layer was
// never hidden again). storyTools.begin() now calls window.__fxReset() every frame → every layer starts hidden; active effects re-show themselves.
if (typeof window !== 'undefined') window.__fxReset = () => { for (const k in els) { const e = els[k]; if (e && e.style) e.style.display = 'none'; } };
function layer(id, css = '') { let e = els[id]; if (!e) { e = document.createElement('div'); e.style.cssText = 'position:absolute;inset:0;pointer-events:none;z-index:8;overflow:hidden;' + css; document.body.appendChild(e); els[id] = e; } if (typeof window !== 'undefined') e.style.visibility = window.NOHUD ? 'hidden' : 'visible'; return e; }
function canvasLayer(id) { let c = els[id]; if (!c) { c = document.createElement('canvas'); c.dataset.fx = 1; c.width = 1080; c.height = 1920; c.style.cssText = 'position:absolute;left:0;top:0;width:1080px;height:1920px;pointer-events:none;z-index:8;'; document.body.appendChild(c); els[id] = c; } return c; }
let GL = null; export const useCanvas = c => { GL = c; };   // pass stage.renderer.domElement once (the 3D image the impact frame inverts)
const glCanvas = () => GL || document.querySelector('canvas:not([data-fx])');
const FONT = "'Lilita','Inter',sans-serif";

// ---------------- 1. anime impact frame (the heaviest hit, use once per video) ----------------
// shotcraft recipe C: crash-zoom stop → 3 frames: invert(1) grayscale(1) contrast(1.45) + 34 thick wedges + 22 thin needles
// (new shape every frame, inner ends faded so the centre stays readable) + red/cyan fringe; frame 4 everything is gone.
export function animeImpact(t, t0, o = {}) {
  const c = canvasLayer('impact'); c.dataset.fx = 1; c.style.display = 'block'; const g = c.getContext('2d'), gl = glCanvas(); const k = (t - t0) / F;
  const on = k >= 0 && k < (o.frames ?? 3); g.clearRect(0, 0, 1080, 1920);
  if (gl) gl.style.filter = on ? 'invert(1) grayscale(1) contrast(1.45)' : '';
  if (!on) return false;
  const cx = o.x ?? 540, cy = o.y ?? 860, fr = frameOf(t); g.save(); g.translate(cx, cy);
  const wedge = (a, w, r0, col) => { g.beginPath(); g.moveTo(Math.cos(a - w) * r0, Math.sin(a - w) * r0); g.lineTo(Math.cos(a) * 2400, Math.sin(a) * 2400); g.lineTo(Math.cos(a + w) * r0, Math.sin(a + w) * r0); g.closePath(); g.fillStyle = col; g.fill(); };
  for (let i = 0; i < 34; i++) wedge((i + hash(fr * 7 + i)) / 34 * Math.PI * 2, 0.022 + hash(fr + i * 3) * 0.03, 260 + hash(fr * 3 + i) * 220, '#000');
  for (let i = 0; i < 22; i++) wedge(hash(fr * 11 + i * 5) * Math.PI * 2, 0.006, 340 + hash(i + fr) * 260, '#000');
  const rg = g.createRadialGradient(0, 0, 120, 0, 0, 520); rg.addColorStop(0, 'rgba(255,255,255,1)'); rg.addColorStop(1, 'rgba(255,255,255,0)');
  g.globalCompositeOperation = 'destination-out'; g.fillStyle = rg; g.beginPath(); g.arc(0, 0, 520, 0, 7); g.fill(); g.globalCompositeOperation = 'source-over';
  g.restore();   // fringe: thin red / cyan copies of the frame border = cheap chromatic aberration on the negative
  g.lineWidth = 18; g.strokeStyle = 'rgba(255,40,60,0.55)'; g.strokeRect(-6, 9, 1092, 1910); g.strokeStyle = 'rgba(40,230,255,0.55)'; g.strokeRect(6, -9, 1068, 1910);
  return true;
}

// ---------------- 2. hit-stop (freeze 2 frames per hit, then catch up) ----------------
// shotcraft: "each hit freezes the whole frame 2f"; speed-ramp-freeze: the frozen time must be paid back (smooth catch-up),
// otherwise it reads as a dead pause. Use: window.renderAt = t => { const ts = hitTime(t, HITS); … use ts for animation … }
// Keep captions/voice on the real t (T.finish(t, …)) — only the picture freezes.
export function hitTime(t, hits, o = {}) { const hold = o.hold ?? 2 * F, back = o.catchUp ?? 0.22; let ts = t;
  for (const h of hits) { if (t < h) continue; if (t < h + hold) { ts = Math.min(ts, h + (ts - t)); continue; } if (t < h + hold + back) { const u = (t - h - hold) / back, e = u * u * (3 - 2 * u); ts -= hold * (1 - e); } }
  return ts; }

// ---------------- 3. combo counter + hit numbers ----------------
// recipe B: pulse peaks 1.3/1.45/1.6, tilt −2/−4/−6°, sizes 140/166/196 px, falls back with exp(−t/2.4 frames); every hit BIGGER.
export function comboCounter(id, t, hits, o = {}) { const e = layer('combo-' + id); const n = hits.filter(h => t >= h).length, last = hits[n - 1];
  const end = (o.dur ?? 1.2) + (hits[hits.length - 1] ?? 0); if (!n || t > end) { e.style.display = 'none'; return; } e.style.display = 'block';
  const i = Math.min(n - 1, 2), pulse = [1.3, 1.45, 1.6][i], dt = (t - last) / F, s = 1 + (pulse - 1) * Math.exp(-dt / 2.4), size = [140, 166, 196][i] * (o.scale ?? 1), out = clamp((end - t) / 0.15);
  e.innerHTML = `<div style="position:absolute;left:${o.x ?? 540}px;top:${o.y ?? 520}px;transform:translate(-50%,-50%) rotate(${[-2, -4, -6][i] * (dt < 6 ? 1.6 : 1)}deg) scale(${s});opacity:${out};font:${size}px ${FONT};color:${o.color ?? '#ffd24a'};-webkit-text-stroke:${Math.round(size / 7)}px #111;paint-order:stroke fill;font-style:italic;white-space:nowrap">${o.label ?? ''}×${n}</div>`; }
export function hitNumber(id, t, t0, text, o = {}) { const e = layer('hitn-' + id); const d = (t - t0) / F; if (d < 0 || d > 16) { e.style.display = 'none'; return; } e.style.display = 'block';
  const s = lerp(1.45, 1, clamp(d / 4)), y = (o.y ?? 760) - 150 * clamp(d / 16), a = d < 4 ? 1 : 1 - (d - 4) / 12, size = o.size ?? 100;
  e.innerHTML = `<div style="position:absolute;left:${o.x ?? 540}px;top:${y}px;transform:translate(-50%,-50%) scale(${s});opacity:${a};font:${size}px ${FONT};font-style:italic;color:${o.color ?? '#ffd24a'};-webkit-text-stroke:${Math.round(size / 7)}px #111;paint-order:stroke fill;text-shadow:8px 8px 0 #111">${text}</div>`; }

// ---------------- 4. flying words (tunnel) ----------------
// recipe: z −1750 → +800, perspective 1100, drift 0.5 + u·1.35, life [0,1,0.5,0.2,0] @ [0,.25,.6,.85,1], 2 cycles, blur near the lens.
export function flyingWords(id, t, t0, dur, words, o = {}) { const e = layer('fly-' + id, 'perspective:1100px;'); const u0 = (t - t0) / dur;
  if (u0 < 0 || u0 > 1) { e.style.display = 'none'; return; } e.style.display = 'block'; const N = words.length, cyc = o.cycles ?? 2, fade = clamp(u0 * 8) * clamp((1 - u0) * 8);
  const life = u => u < 0.25 ? u / 0.25 : u < 0.6 ? lerp(1, 0.5, (u - 0.25) / 0.35) : u < 0.85 ? lerp(0.5, 0.2, (u - 0.6) / 0.25) : lerp(0.2, 0, (u - 0.85) / 0.15);
  e.innerHTML = words.map((w, i) => { const u = ((u0 * cyc + i / N) % 1), z = lerp(-1750, 800, u), drift = 0.5 + u * 1.35, a = hash(i * 9.1) * Math.PI * 2, rr = 120 + hash(i * 3.3) * 300;
    const x = 540 + Math.cos(a) * rr * drift, y = (o.y ?? 860) + Math.sin(a) * rr * drift * 1.3, blur = u > 0.86 ? (u - 0.86) * 40 : 0, size = (o.size ?? 64) * (1 + hash(i) * 0.8), hot = (o.hot || []).includes(w);
    return `<div style="position:absolute;left:${x}px;top:${y}px;transform:translate(-50%,-50%) translateZ(${z}px);opacity:${life(u) * fade};filter:blur(${blur}px);font:${size}px ${FONT};color:${hot ? (o.hotColor ?? '#ffd24a') : (o.color ?? '#f2f5ff')};-webkit-text-stroke:${Math.round(size / 9)}px #111;paint-order:stroke fill;white-space:nowrap">${w}</div>`; }).join(''); }

// ---------------- 5. typewriter with a correction ----------------
// recipe: type 2 frames/char → hesitate (cursor blinks twice, 4-frame half period) → delete 1.5 f/char → retype the right word 1.5 f/char,
// no hesitation; fixed-width character slots so the line never jumps; hold still at the end.
export function typewriter(id, t, t0, o = {}) { const e = layer('tw-' + id); const pre = o.prefix ?? '', wrong = o.wrong ?? '', right = o.right ?? '', d = (t - t0) / F;
  if (d < 0 || t > t0 + (o.dur ?? 4)) { e.style.display = 'none'; return; } e.style.display = 'block';
  const tw = (pre.length + wrong.length) * 2, hes = 16, del = wrong.length * 1.5; let txt, cur = 1;
  if (d < tw) txt = (pre + wrong).slice(0, Math.floor(d / 2)); else if (d < tw + hes) { txt = pre + wrong; cur = Math.floor((d - tw) / 4) % 2 ? 0 : 1; }
  else if (d < tw + hes + del) txt = pre + wrong.slice(0, wrong.length - Math.floor((d - tw - hes) / 1.5)); else { const n = Math.floor((d - tw - hes - del) / 1.5); txt = pre + right.slice(0, n); cur = n >= right.length ? (Math.floor(d / 6) % 2 && d < tw + hes + del + right.length * 1.5 + 24 ? 1 : 0) : 1; }
  const size = o.size ?? 84, slot = size * 0.62;
  e.innerHTML = `<div style="position:absolute;left:${o.x ?? 90}px;top:${o.y ?? 420}px;font:${size}px 'Courier New',monospace;font-weight:700;color:${o.color ?? '#fff'};-webkit-text-stroke:${Math.round(size / 10)}px #111;paint-order:stroke fill;white-space:nowrap">${[...txt].map(ch => `<span style="display:inline-block;width:${slot}px;text-align:center">${ch === ' ' ? '&nbsp;' : ch}</span>`).join('')}<span style="display:inline-block;width:${size * 0.08}px;height:${size}px;background:${o.color ?? '#fff'};vertical-align:bottom;opacity:${cur}"></span></div>`; }

// ---------------- 6. glitch text ----------------
// recipe: re-roll every 2 frames; glitch probability keyframes [1,0,0,0.1,0,0,1]; jitter x ±g·36 / y ±g·14 px (x > y = horizontal tearing);
// red/cyan split g·11 px when g > 0.04; fixed-width slots.
export function glitchText(id, t, t0, dur, text, o = {}) { const e = layer('gl-' + id); const u = (t - t0) / dur; if (u < 0 || u > 1) { e.style.display = 'none'; return; } e.style.display = 'block';
  const keys = o.keys ?? [1, 0, 0, 0.1, 0, 0, 1], seg = u * (keys.length - 1), i = Math.min(keys.length - 2, Math.floor(seg)), g = lerp(keys[i], keys[i + 1], seg - i), roll = Math.floor(frameOf(t) / 2);
  const CH = '#%&@$*!?<>/\\01ZX', size = o.size ?? 96, slot = size * 0.66;
  const s = [...text].map((c, k) => c !== ' ' && hash(roll * 31 + k) < g ? CH[Math.floor(hash(roll * 7 + k * 13) * CH.length)] : c);
  const jx = (hash(roll * 3.7) - 0.5) * 2 * g * 36, jy = (hash(roll * 5.1) - 0.5) * 2 * g * 14, sp = g > 0.04 ? g * 11 : 0;
  e.innerHTML = `<div style="position:absolute;left:${(o.x ?? 540) + jx}px;top:${(o.y ?? 420) + jy}px;transform:translate(-50%,-50%);font:${size}px 'Courier New',monospace;font-weight:700;color:${o.color ?? '#fff'};white-space:nowrap;text-shadow:${-sp}px 0 #ff2a4a, ${sp}px 0 #2ae6ff, 0 0 2px #111">${s.map(c => `<span style="display:inline-block;width:${slot}px;text-align:center">${c === ' ' ? '&nbsp;' : c}</span>`).join('')}</div>`; }

// ---------------- 7. spotlight ----------------
// recipe: the light moves/grows LINEARLY (no easing — easing reads as intention), feather ~15 %, radius ends covering the frame.
export function spotlight(t, t0, dur, o = {}) { const e = layer('spot'); const u = (t - t0) / dur; if (u < 0 || u > 1) { e.style.display = 'none'; return; } e.style.display = 'block';
  const r = lerp(o.r0 ?? 90, o.r1 ?? 1300, u), x = lerp(o.x0 ?? 540, o.x1 ?? o.x0 ?? 540, u), y = lerp(o.y0 ?? 860, o.y1 ?? o.y0 ?? 860, u), dark = o.dark ?? 0.92;
  e.style.background = `radial-gradient(circle ${r}px at ${x}px ${y}px, rgba(0,0,0,0) 85%, rgba(0,0,0,${dark}) 100%)`; }

// ---------------- 8. flashes + freeze-frame tag ----------------
// paparazzi: each flash = 2 white frames (frame 1 full, frame 2 half); trailer grammar: a black beat is EMPTY black, nothing in it.
export function flashes(t, times, o = {}) { const e = layer('flash'); let a = 0; for (const h of times) { const d = (t - h) / F; if (d >= 0 && d < 1) a = Math.max(a, 1); else if (d >= 1 && d < 2) a = Math.max(a, 0.5); }
  e.style.background = o.color ?? '#fff'; e.style.opacity = a; e.style.display = a ? 'block' : 'none'; }
export function blackBeat(t, t0, dur = 0.2) { const e = layer('black'); const on = t >= t0 && t < t0 + dur; e.style.background = '#000'; e.style.display = on ? 'block' : 'none'; e.style.opacity = 1; }
// freeze-frame tag ("Yep. That's me." meme): 3 white shutter frames + four corner brackets + a label; freeze the picture with hitTime([t0], {hold: dur})
export function freezeFrame(t, t0, dur, o = {}) { const e = layer('freeze'); const d = t - t0; if (d < 0 || d > dur) { e.style.display = 'none'; return; } e.style.display = 'block';
  const sh = d < 3 * F ? 1 - d / (3 * F) : 0, m = 70, L = 120, br = (x, y, sx, sy) => `<div style="position:absolute;left:${x}px;top:${y}px;width:${L}px;height:${L}px;border-${sy < 0 ? 'bottom' : 'top'}:12px solid #fff;border-${sx < 0 ? 'right' : 'left'}:12px solid #fff;transform:translate(${sx < 0 ? -L : 0}px,${sy < 0 ? -L : 0}px)"></div>`;
  e.innerHTML = `<div style="position:absolute;inset:0;background:#fff;opacity:${sh}"></div>${br(m, 220, 1, 1)}${br(1080 - m, 220, -1, 1)}${br(m, 1580, 1, -1)}${br(1080 - m, 1580, -1, -1)}` +
    (o.label ? `<div style="position:absolute;left:540px;top:${o.y ?? 330}px;transform:translate(-50%,-50%) rotate(-3deg);font:${o.size ?? 78}px ${FONT};color:#fff;-webkit-text-stroke:11px #111;paint-order:stroke fill;white-space:nowrap">${o.label}</div>` : ''); }

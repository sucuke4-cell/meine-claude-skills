// loop_kit.js — seamless loops for sleep / ambience videos (skill sleep-loop-studio, 2026-12-02).
// Rule: every moving thing is a PERIODIC function of t with period L (the loop length), so frame(L) === frame(0)
// and the clip can be repeated for hours with no visible cut. Camera locked, only micro motion (rain, fire, steam, breathing cat).
// Usage: import { LOOP, ph, pwave, pnoise, flicker, dropPath, breathe } from '../../shared/loop_kit.js';
//   LOOP.L = 20;  in renderAt(t): const u = ph(t);  // 0..1 position in the loop
export const LOOP = { L: 20 };
const TAU = Math.PI * 2;
export const ph = (t, L = LOOP.L) => ((t % L) + L) % L / L;                                   // 0..1 loop phase
// sine that fits n whole cycles into the loop (n must be an integer → seamless)
export const pwave = (t, n = 1, off = 0, L = LOOP.L) => Math.sin(TAU * (n * ph(t, L) + off));
// smooth loop-safe "noise": sum of integer harmonics with seeded phases/amps (never use Math.random per frame)
export function pnoise(t, seed = 1, base = 3, oct = 4, L = LOOP.L) { let s = seed * 9301 + 49297, v = 0, a = 1, tot = 0;
  const r = () => (s = (s * 9301 + 49297) % 233280) / 233280;
  for (let i = 0; i < oct; i++) { const n = Math.round(base * Math.pow(2.1, i)) + i; v += a * Math.sin(TAU * (n * ph(t, L) + r())); tot += a; a *= 0.55; } return v / tot; }
// fire / candle light: bright base + loop-safe flicker (returns ~0.75..1.25)
export const flicker = (t, seed = 1, L = LOOP.L) => 1 + 0.16 * pnoise(t, seed, 7, 4, L) + 0.07 * pnoise(t, seed + 5, 31, 2, L);
// raindrop on glass: each drop starts at a fixed phase, slides down with a few stops, returns {x,y,a} in 0..1 window space.
// k = drop index, n = number of trips per loop (integer). Drops with the same k are identical in every repeat.
export function dropPath(t, k, n = 1, L = LOOP.L) { const h = x => { const s = Math.sin(k * 127.1 + x * 311.7) * 43758.5453; return s - Math.floor(s); };
  const u = (ph(t, L) * n + h(1)) % 1; const stop = u < 0.35 ? 0 : (u - 0.35) / 0.65;          // first 35 % the drop just sits, then slides
  const y = 1 - h(2) * 0.4 - Math.pow(stop, 1.6) * (0.6 + h(3) * 0.4); const x = h(4) + Math.sin(stop * 9 + k) * 0.01;
  return { x, y, a: u > 0.97 ? (1 - u) / 0.03 : u < 0.03 ? u / 0.03 : 1 }; }                  // fade in/out at the wrap → no pop
// breathing (sleeping cat, dog, blanket): n breaths per loop
export const breathe = (t, n = 6, L = LOOP.L) => 0.5 - 0.5 * Math.cos(TAU * n * ph(t, L));
// steam / smoke puff i of count: rises once per loop (or n times), alpha fades in and out → loop-safe
export function puff(t, i, count = 6, n = 1, L = LOOP.L) { const u = (ph(t, L) * n + i / count) % 1; return { u, a: Math.sin(Math.PI * u) }; }

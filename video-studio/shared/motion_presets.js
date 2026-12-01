// motion_presets.js — physical springs, friction slide-out, timing combinators and ~10 entrance/exit families
// for stickers, titles, cards and 3D props (skill: motion-presets, 2026-12-01).
// Ideas adapted from react-native-reanimated (MIT, © Software Mansion): spring with mass/stiffness/damping,
// withDecay (velocity × deceleration per ms), withSequence/withDelay/withRepeat, and its layout-animation families
// (Bounce, Fade, Flip, LightSpeed, Pinwheel, Roll, Rotate, Slide, Stretch, Zoom). Rewritten as pure functions of time,
// so every frame is deterministic and safe for parallel render workers (no state, no Math.random).
//
//   spring(t, t0, from, to, SPRING.bouncy | {mass, stiffness, damping, velocity})  → value (real damped oscillator)
//   land(t, t0, startY, floorY, cfg) → a drop that bounces UP off the floor (a plain spring would sink through it)
//   decay(t, t0, x0, v0, { deceleration: 0.998, clamp: [min, max] })              → value that glides out with friction
//   seq([[dur, u => value], …])(t, t0) · delay(d, f) · repeat(n, dur, f, yoyo)      → compose timings
//   enter(name, k, o) / exit(name, k, o)  (k 0..1, o.dir 'L'|'R'|'T'|'B', o.dist px) → transform {o, s, sx, sy, x, y, r, rx, ry, skew}
//   anim(name, t, t0, dur, inDur, outDur, o) → transform for a whole on-screen life (in → hold → out)
//   toCSS(tf, baseRotDeg) → CSS transform string · apply3D(obj, tf, base) → applies to a three.js Object3D (x/y in world units)
//   pick(id) → a deterministic family name for an id (variety without randomness)

// ---------------- springs (Reanimated defaults: mass 1, stiffness 100, damping 10) ----------------
export const SPRING = {
  gentle: { mass: 1, stiffness: 120, damping: 20 },   // calm settle, tiny overshoot: titles, cards
  bouncy: { mass: 1, stiffness: 100, damping: 10 },   // Reanimated default: clear overshoot + 2 wobbles: stickers, props landing
  wobbly: { mass: 1, stiffness: 180, damping: 8 },    // jelly: comedy beats, a hat landing, a belly
  snappy: { mass: 1, stiffness: 400, damping: 30 },   // fast, almost no overshoot: UI pops, counters
  heavy:  { mass: 4, stiffness: 900, damping: 90 },   // big and slow-to-stop: a giant landing, a door
};
export function spring(t, t0, from, to, cfg = SPRING.bouncy) {
  const d = t - t0; if (d <= 0) return from; const { mass: m = 1, stiffness: k = 100, damping: c = 10, velocity: v0 = 0 } = cfg;
  const x0 = from - to, w0 = Math.sqrt(k / m), z = c / (2 * Math.sqrt(k * m));
  if (z < 1) { const wd = w0 * Math.sqrt(1 - z * z), e = Math.exp(-z * w0 * d); return to + e * (x0 * Math.cos(wd * d) + ((v0 + z * w0 * x0) / wd) * Math.sin(wd * d)); }
  if (z === 1) { const e = Math.exp(-w0 * d); return to + e * (x0 + (v0 + w0 * x0) * d); }
  const r1 = -w0 * (z - Math.sqrt(z * z - 1)), r2 = -w0 * (z + Math.sqrt(z * z - 1)), B = (v0 - r1 * x0) / (r2 - r1), A = x0 - B;
  return to + A * Math.exp(r1 * d) + B * Math.exp(r2 * d);
}
// a DROP that lands: a spring overshoots THROUGH the floor (test sheet: the wobbly cube sank into the grass) — land() reflects
// the overshoot so it bounces up off the floor instead. land(t, t0, startY, floorY, SPRING.bouncy)
export const land = (t, t0, from, floor, cfg = SPRING.bouncy) => floor + Math.abs(spring(t, t0, from, floor, cfg) - floor);
// 0..1 progress with spring character (for enter()/exit() k): springK(t, t0, SPRING.bouncy)
export const springK = (t, t0, cfg = SPRING.bouncy) => spring(t, t0, 0, 1, cfg);

// ---------------- decay: thrown / pushed things slide out with friction (Reanimated withDecay) ----------------
// v0 in units per second, deceleration per millisecond (0.998 = Reanimated default; 0.99 = stops fast, 0.999 = ice)
export function decay(t, t0, x0, v0, o = {}) {
  const d = Math.max(0, t - t0) * 1000, dec = o.deceleration ?? 0.998; let x = x0 + (v0 / 1000) * (1 - Math.pow(dec, d)) / (1 - dec);
  if (o.clamp) x = Math.min(o.clamp[1], Math.max(o.clamp[0], x)); return x;
}

// ---------------- timing combinators (Reanimated withSequence / withDelay / withRepeat) ----------------
// seq([[0.3, u => …], [0.5, u => …]]) → f(t, t0): runs each step for its duration, u = 0..1 inside the step; holds the last value
export const seq = steps => (t, t0) => { let a = t0; for (let i = 0; i < steps.length; i++) { const [dur, f] = steps[i]; if (t < a + dur || i === steps.length - 1) return f(Math.min(1, Math.max(0, (t - a) / dur))); a += dur; } };
export const delay = (d, f) => (t, t0) => f(t, t0 + d);
// repeat n times a step of length dur (n = Infinity loops); yoyo = back and forth
export const repeat = (n, dur, f, yoyo = false) => (t, t0) => { const d = Math.max(0, t - t0), i = Math.min(n - 1, Math.floor(d / dur)), u = d >= n * dur ? 1 : (d % dur) / dur; return f(yoyo && i % 2 ? 1 - u : u); };

// ---------------- entrance / exit families ----------------
const clamp01 = u => Math.min(1, Math.max(0, u)), mix = (a, b, u) => a + (b - a) * u;
const outBack = (u, s = 1.7) => { u = clamp01(u) - 1; return 1 + (s + 1) * u * u * u + s * u * u; }, outCubic = u => 1 - Math.pow(1 - clamp01(u), 3);
const ID = () => ({ o: 1, s: 1, sx: 1, sy: 1, x: 0, y: 0, r: 0, rx: 0, ry: 0, skew: 0 });
const DIRV = { L: [-1, 0], R: [1, 0], T: [0, -1], B: [0, 1] };
// Each family: k 0 = hidden/start, 1 = in place. o.dir = where it comes FROM, o.dist = travel in px (stickers) or units (3D).
export const FAMILIES = {
  fade:      (k, o) => { const [dx, dy] = DIRV[o.dir] || [0, 0], u = outCubic(k); return { ...ID(), o: u, x: dx * (1 - u) * (o.dist ?? 60), y: dy * (1 - u) * (o.dist ?? 60) }; },
  slide:     (k, o) => { const [dx, dy] = DIRV[o.dir || 'L'], u = outBack(k, 1.2); return { ...ID(), o: clamp01(k * 3), x: dx * (1 - u) * (o.dist ?? 700), y: dy * (1 - u) * (o.dist ?? 700) }; },
  zoom:      (k, o) => { const u = outBack(k, 1.9); return { ...ID(), o: clamp01(k * 4), s: Math.max(0, u), r: o.spin ? (1 - u) * -Math.PI * 0.5 : 0 }; },
  bounce:    (k) => { const s = k < 0.45 ? mix(0.3, 1.18, k / 0.45) : k < 0.7 ? mix(1.18, 0.9, (k - 0.45) / 0.25) : k < 0.88 ? mix(0.9, 1.04, (k - 0.7) / 0.18) : mix(1.04, 1, (k - 0.88) / 0.12); return { ...ID(), o: clamp01(k * 4), s }; },
  flip:      (k, o) => { const u = outBack(k, 1.4); return { ...ID(), o: clamp01(k * 2.5), [o.axis === 'Y' ? 'ry' : 'rx']: (1 - u) * Math.PI / 2 }; },
  lightspeed:(k, o) => { const [dx] = DIRV[o.dir || 'R'], u = outCubic(k); const sk = k < 0.6 ? mix(-30, 20, k / 0.6) : k < 0.8 ? mix(20, -5, (k - 0.6) / 0.2) : mix(-5, 0, (k - 0.8) / 0.2); return { ...ID(), o: clamp01(k * 2), x: dx * (1 - u) * (o.dist ?? 900), skew: sk * dx }; },
  pinwheel:  (k) => { const u = outCubic(k); return { ...ID(), o: clamp01(k * 2), s: u, r: (1 - u) * Math.PI * 2 }; },
  roll:      (k, o) => { const [dx] = DIRV[o.dir || 'L'], u = outCubic(k); return { ...ID(), o: clamp01(k * 2), x: dx * (1 - u) * (o.dist ?? 500), r: dx * (1 - u) * Math.PI * 1.2 }; },
  rotate:    (k, o) => { const u = outBack(k, 1.3); return { ...ID(), o: clamp01(k * 3), r: (1 - u) * (o.dir === 'R' ? 1 : -1) * Math.PI / 2 }; },
  stretch:   (k, o) => { const u = outBack(k, 2.2); return o.axis === 'Y' ? { ...ID(), o: clamp01(k * 4), sy: Math.max(0, u), sx: 1 + (1 - clamp01(k)) * 0.25 } : { ...ID(), o: clamp01(k * 4), sx: Math.max(0, u), sy: 1 + (1 - clamp01(k)) * 0.25 }; },
};
export const NAMES = Object.keys(FAMILIES);
export const enter = (name, k, o = {}) => (FAMILIES[name] || FAMILIES.zoom)(clamp01(k), o);
// exit = the entrance played backwards (fast) — Reanimated "…Out" animations mirror the "…In" ones
export const exit = (name, k, o = {}) => (FAMILIES[name] || FAMILIES.fade)(1 - clamp01(k), o);
// a whole on-screen life: in (inDur) → hold (with a tiny breath) → out (outDur); before t0 / after dur → hidden
export function anim(name, t, t0, dur, inDur = 0.22, outDur = 0.15, o = {}) {
  const u = t - t0; if (u < 0 || u >= dur) return { ...ID(), o: 0 };
  if (u < inDur) return enter(name, u / inDur, o);
  if (u > dur - outDur) return exit(o.out || 'fade', (u - (dur - outDur)) / outDur, o);
  const tf = ID(); tf.s = 1 + Math.sin(u * 6) * 0.015; return tf;
}
// deterministic variety: the same id always gets the same family; neighbouring ids get different ones
export function pick(id, pool = ['bounce', 'zoom', 'pinwheel', 'slide', 'lightspeed', 'roll', 'stretch', 'flip']) { let h = 2166136261; for (const c of String(id)) { h ^= c.charCodeAt(0); h = Math.imul(h, 16777619); } return pool[(h >>> 0) % pool.length]; }
export const DIRS = ['L', 'R', 'T', 'B'];
export const pickDir = id => DIRS[[...String(id)].reduce((a, c) => a + c.charCodeAt(0), 0) % 4];

// ---------------- outputs ----------------
export const toCSS = (tf, baseRotDeg = 0) => `translate(${tf.x.toFixed(1)}px,${tf.y.toFixed(1)}px) rotate(${(baseRotDeg + tf.r * 180 / Math.PI).toFixed(2)}deg) skewX(${tf.skew.toFixed(1)}deg) perspective(600px) rotateX(${(tf.rx * 180 / Math.PI).toFixed(1)}deg) rotateY(${(tf.ry * 180 / Math.PI).toFixed(1)}deg) scale(${(tf.s * tf.sx).toFixed(3)},${(tf.s * tf.sy).toFixed(3)})`;
// 3D: base = { pos: Vector3, scale: number, rot: Euler-like {x,y,z} }; x/y of the transform are treated as WORLD units here (pass o.dist in units)
export function apply3D(obj, tf, base = {}) {
  const p = base.pos, s = base.scale ?? 1, r = base.rot || { x: 0, y: 0, z: 0 };
  if (p) obj.position.set(p.x + tf.x, p.y - tf.y, p.z);
  obj.scale.set(s * tf.s * tf.sx, s * tf.s * tf.sy, s * tf.s); obj.rotation.set(r.x + tf.rx, r.y + tf.ry, r.z - tf.r); obj.visible = tf.o > 0.02; return obj;
}

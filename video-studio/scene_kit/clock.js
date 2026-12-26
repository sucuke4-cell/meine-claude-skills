// scene_kit/clock.js - one clock for a whole film scene. No engine inside: works for three.js, canvas and sound programs.
// Everything seen is a function of the film time t, so any picture can be rendered alone, in any order, by several programs at once.
// The same file exists for Blender and Python (clock.py) and gives the same numbers.
export const sat = x => Math.min(1, Math.max(0, x));
export const span = (t, a, b) => b <= a ? (t >= b ? 1 : 0) : sat((t - a) / (b - a));
export const smooth = u => (u = sat(u), u * u * (3 - 2 * u));
export const soft = u => (u = sat(u), u ** 3 * (10 + u * (6 * u - 15)));            // cameras: no jerk at both ends
export const out = (u, p = 3) => 1 - (1 - sat(u)) ** p;                              // hits, bursts
export const into = (u, p = 3) => sat(u) ** p;                                       // suction, falls
export const over = (u, k = 1.6) => { const v = sat(u) - 1; return 1 + v * v * ((k + 1) * v + k); };   // too far, then settles
export const ramp = (t, a, b) => smooth(span(t, a, b));
export const win = (t, a, b, fi, fo) => t < a || t >= b ? 0 : Math.min(ramp(t, a, a + fi), 1 - ramp(t, b - fo, b));
export const decay = (t, a, half) => t < a ? 0 : 0.5 ** ((t - a) / half);
export const steps = (t, times, len = 0.09) => times.reduce((s, a) => s + out(span(t, a, a + len)), 0) / times.length;   // breaks in jumps: crack, wait, crack
export const hash = (a, b = 0) => { const x = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return x - Math.floor(x); };
export const wave = (x, seed) => { const i = Math.floor(x), f = smooth(x - i); return (hash(i, seed) * (1 - f) + hash(i + 1, seed) * f) * 2 - 1; };
export const mix = (a, b, u) => Array.isArray(b) ? b.map((v, i) => a[i] + (v - a[i]) * u) : typeof b === 'number' ? a + (b - a) * u : u < 0.5 ? a : b;
// a thrown thing: starts at p with speed v, falls, stays on the floor. A solved curve, nothing is simulated.
export const thrown = (p, v, a, g = 9.8, floor = 0, up = 2) => {
  if (a <= 0) return [...p]; const h = p[up] - floor, end = h <= 0 && v[up] <= 0 ? 0 : (v[up] + Math.sqrt(v[up] ** 2 + 2 * g * Math.max(h, 0))) / g, s = Math.min(a, end);
  return p.map((x, i) => i === up ? Math.max(floor, x + v[i] * s - g * s * s / 2) : x + v[i] * (s + (a > end ? 0.12 * out((a - end) / 0.4) : 0)));
};
// sucked in: circles that get narrower and faster. u 0..1, plane = the two axes of the circle
export const spiral = (p, c, u, turns = 1.5, plane = [0, 1]) => {
  const [i, j] = plane, k = 1 - into(u, 2.2), a = turns * 2 * Math.PI * into(u, 1.7), x = p[i] - c[i], y = p[j] - c[j];
  const q = p.map((v, n) => c[n] + (v - c[n]) * k); q[i] = c[i] + (x * Math.cos(a) - y * Math.sin(a)) * k; q[j] = c[j] + (x * Math.sin(a) + y * Math.cos(a)) * k; return q;
};

const sub = (a, b) => a.map((v, i) => v - b[i]), len = a => Math.hypot(...a), dot = (a, b) => a.reduce((s, v, i) => s + v * b[i], 0);
const unit = a => { const l = len(a) || 1; return a.map(v => v / l); };
const deg = (a, b) => Math.acos(Math.min(1, Math.max(-1, dot(a, b)))) * 180 / Math.PI;

export class Scene {
  // {name, length, shots:[{name, from, to, view:(u,t)=>({pos,at,fov,roll}), subject:t=>[x,y,z], flows}], looks:[{at,fade,look:{any:number|[r,g,b]}}],
  //  kicks:[{at,power,half}], rumbles:[{from,to,power,fadeIn,fadeOut}], flashes:[{at,len,power}], blacks:[{from,to}], tempo:[{from,to,speed,ease}], cues:[{at,sound,...}]}
  constructor(s) {
    Object.assign(this, { looks: [], kicks: [], rumbles: [], flashes: [], blacks: [], tempo: [], cues: [] }, s);
    this.cues = [...this.cues].sort((a, b) => a.at - b.at); this.table = null;
    if (this.tempo.length) { const n = Math.ceil(this.length * 480), T = this.table = [0]; for (let i = 0; i < n; i++) T.push(T[i] + this.speed((i + 0.5) / 480) / 480); }
  }
  speed(t) { let v = 1; for (const p of this.tempo) v = mix(v, p.speed, win(t, p.from, p.to, p.ease ?? 0.15, p.ease ?? 0.15)); return v; }
  world(t) { if (!this.table) return t; const x = Math.max(0, t) * 480, i = Math.min(Math.floor(x), this.table.length - 2); return this.table[i] + (this.table[i + 1] - this.table[i]) * (x - i); }   // slow motion: things use world(t), the camera uses t
  shot(t) { for (let i = this.shots.length - 1; i >= 0; i--) if (t >= this.shots[i].from) return this.shots[i]; return this.shots[0]; }
  view(t) { const s = this.shot(t), v = s.view(span(t, s.from, s.to), t); return { fov: 40, roll: 0, ...v }; }
  shake(t) {
    let x = 0; for (const k of this.kicks) x += k.power * decay(t, k.at, k.half); for (const r of this.rumbles) x += r.power * win(t, r.from, r.to, r.fadeIn ?? 0.3, r.fadeOut ?? 0.3);
    x = Math.min(x, 1.2) ** 2; const f = t * 14; return [0, 1, 2, 3, 4].map(i => wave(f, i + 1) * x);          // side, up, turn, nod, roll: -1..1
  }
  look(t) {
    let a = {}, b = {}, u = 1; for (const l of this.looks) if (t >= l.at) { a = b; b = l.look; u = ramp(t, l.at, l.at + l.fade); }
    const o = {}; for (const k of new Set([...Object.keys(a), ...Object.keys(b)])) o[k] = k in a && k in b ? mix(a[k], b[k], u) : k in b ? b[k] : a[k]; return o;
  }
  flash(t) { return Math.max(0, ...this.flashes.map(f => f.power * win(t, f.at, f.at + f.len, Math.min(0.03, f.len * 0.2), f.len * 0.75))); }
  black(t) { return this.blacks.some(b => t >= b.from && t < b.to); }
  at(t) { return { t, world: this.world(t), shot: this.shot(t).name, cam: this.view(t), shake: this.shake(t), look: this.look(t), flash: this.flash(t), black: this.black(t) }; }

  // calculates the whole scene and lists camera and rhythm mistakes. aspect = width / height
  check({ aspect = 9 / 16, fps = 30, unit: U = 1 } = {}) {
    const L = [], add = (level, at, text) => L.push({ level, at: Math.round(at * 100) / 100, text }), S = this.shots, f2 = x => x.toFixed(2);
    if (S[0].from > 0) add('error', 0, 'the first shot starts late'); if (S.at(-1).to < this.length - 1e-6) add('error', S.at(-1).to, 'no camera until the end');
    S.forEach((s, i) => {
      if (s.to <= s.from) return add('error', s.from, `${s.name}: ends before it starts`);
      if (s.to - s.from < 0.4) add('warn', s.from, `${s.name}: only ${f2(s.to - s.from)} s`);
      const n = Math.max(3, Math.round((s.to - s.from) * fps)), out = new Set(); let P, D, v0, w0, worst = 0, when = 0;
      for (let k = 0; k < n; k++) {
        const t = s.from + (s.to - s.from) * k / n, c = { fov: 40, ...s.view(k / n, t) }, d = unit(sub(c.at, c.pos));
        if (![...c.pos, ...d, c.fov].every(Number.isFinite)) { add('error', t, `${s.name}: broken camera numbers`); break; }
        if (s.subject) {
          const to = sub(s.subject(t), c.pos); if (len(to) < 0.05 * U) { add('error', t, `${s.name}: camera inside the subject`); break; }
          const half = Math.atan(Math.tan(c.fov * Math.PI / 360) * Math.max(1, aspect)) * 180 / Math.PI, off = deg(unit(to), d); if (off > half && !out.has('o')) { out.add('o'); add('warn', t, `${s.name}: the subject leaves the picture (${off.toFixed(0)} degrees off)`); }
        }
        if (P) { const v = len(sub(c.pos, P)) * fps, w = deg(d, D) * fps; if (v0 !== undefined) { const j = Math.max(Math.abs(v - v0) / (3 * U), Math.abs(w - w0) / 45); if (j > worst) [worst, when] = [j, t]; } v0 = v; w0 = w; }
        P = c.pos; D = d;
      }
      if (worst > 1) add('error', when, `${s.name}: the camera jerks (x${worst.toFixed(1)} of the limit)`);
      const b = S[i + 1]; if (!b) return;
      if (b.from < s.to - 1e-6) add('error', b.from, `${s.name}: overlaps the next shot`); if (b.from > s.to + 1e-6) add('error', s.to, `${s.name}: gap before the next shot`);
      const x = s.view(1, s.to), y = b.view(0, b.from), dx = unit(sub(x.at, x.pos)), dy = unit(sub(y.at, y.pos));
      if (s.flows) { if (len(sub(x.pos, y.pos)) > 0.3 * U || deg(dx, dy) > 5) add('error', b.from, `${s.name}: is meant to flow on, but jumps`); }
      else if (s.subject && b.subject && len(sub(s.subject(s.to), b.subject(b.from))) < 0.3 * U) {
        const p = sub(x.pos, s.subject(s.to)), q = sub(y.pos, b.subject(b.from)), size = (a, c) => len(a) * Math.tan((c.fov ?? 40) * Math.PI / 360), r = size(p, x) / size(q, y);
        if (deg(unit(p), unit(q)) < 25 && Math.max(r, 1 / r) < 1.6) add('warn', b.from, `${s.name}: the next picture is almost the same, the cut looks like a mistake`);
      }
    });
    const F = this.flashes.filter(f => f.power >= 0.25).map(f => f.at).sort((a, b) => a - b); for (let i = 3; i < F.length; i++) if (F[i] - F[i - 3] < 1) add('error', F[i - 3], 'more than 3 flashes in one second');
    for (let i = 1; i < this.looks.length; i++) if (this.looks[i].at < this.looks[i - 1].at + this.looks[i - 1].fade - 1e-6) add('error', this.looks[i].at, 'a new light mood starts before the last one has arrived');
    for (const c of this.cues) if (c.at < 0 || c.at > this.length) add('error', c.at, `cue "${c.sound}" lies outside the scene`);
    const big = [...this.kicks].filter(k => k.power >= 0.6); for (const k of big) if (!this.cues.some(c => Math.abs(c.at - k.at) < 0.035)) add('warn', k.at, 'a hard hit without a sound on the same picture');
    return L.sort((a, b) => a.at - b.at);
  }
}
// three.js helper: puts the calculated view into a PerspectiveCamera. unit = how far the strongest shake moves
export function applyCamera(camera, s, unit = 0.05) {
  const { pos, at, fov, roll } = s.cam, k = s.shake; camera.fov = fov; camera.position.set(...pos); camera.lookAt(...at); camera.rotateZ((roll + k[4] * 1.6) * Math.PI / 180);
  camera.rotateY(k[2] * 0.02); camera.rotateX(k[3] * 0.02); camera.translateX(k[0] * unit); camera.translateY(k[1] * unit); camera.updateProjectionMatrix();
}

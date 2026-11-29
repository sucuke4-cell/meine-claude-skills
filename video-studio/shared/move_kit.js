// move_kit.js — a LIBRARY of ready character moves for the block avatars (skill: move-library).
// Every move returns a pose object on the avatar channels (armLx/armLz/armRx/armRz, legL/legR, headX/Y/Z, bodyX/Y/Z, hipX, hipY, squash)
// and already contains the animation principles: anticipation (small counter-move first), ease in/out, overshoot + settle (spring),
// follow-through (head/arms lag the body), and a gentle loop where the move is a cycle. Pure functions of t → deterministic.
//
// USE:   T.act(av, 'beam', M.move('wave', t, t0), 1)                       one move
//        T.act(av, 'smile', M.blend(t, [['walk', t0, { dist, stride }], ['wave', t1]]))   several layered (later ones win on their channels)
//        M.duration('jumpJoy') → seconds the one-shot move needs (cycles: Infinity)
//        M.LIST → names + what they are for (printed in the SKILL.md)
//
// Channel conventions inside this file:  armLz + / armRz − = arm raised sideways (±2.6 straight up) — move() converts to the rig · armLx/armRx − = arm forward/up in front
//   legL/legR − = leg forward (−1.5 = sitting) · headX + = look down · headY + = look to its left · bodyX + = lean forward · hipY = up/down
import { E, clamp, lerp, spring, noise1, mixPose, addPose, walk as walkK, run as runK } from './motion_kit.js';

const S = Math.sin, C = Math.cos, PI = Math.PI;
// envelope for a one-shot gesture: 0 → 1 (with a little overshoot) → hold → 0; returns {k, a} where a = anticipation dip (−) before the rise
function env(t, t0, dur, inT = 0.28, outT = 0.38, ant = 0.12) { const d = t - t0; if (d < 0 || d > dur) return { k: 0, a: 0, d };
  const a = d < ant ? -S(d / ant * PI) * 0.35 : 0; const up = d < ant ? 0 : d < ant + inT ? E.outBack((d - ant) / inT, 1.4) : 1; const down = d > dur - outT ? E.inOut((dur - d) / outT) : 1;
  return { k: Math.min(up, 1.15) * down, a, d }; }
const sc = (p, k) => { const o = {}; for (const key in p) o[key] = p[key] * k; return o; };

// ---------- the library ----------
const MOVES = {
  // ===== LOCOMOTION (cycles: pass o.dist = metres walked, o.stride) =====
  walk: { cyc: 1, f: (t, t0, o) => walkK(o.dist ?? (t - t0) * 1.4, o.stride ?? 1.4, o.amt ?? 1), use: 'normal walk' },
  run: { cyc: 1, f: (t, t0, o) => runK(o.dist ?? (t - t0) * 4, o.stride ?? 2.4, o.amt ?? 1), use: 'run / chase' },
  sneak: { cyc: 1, f: (t, t0, o) => { const ph = (o.dist ?? (t - t0) * 0.7) / 0.9 * PI * 2, s = S(ph); return { legL: s * 0.45, legR: -s * 0.45, hipY: -0.35 + Math.abs(C(ph)) * 0.06, bodyX: 0.35, headX: -0.2, headY: S(t * 0.9) * 0.35, armLx: -0.9 + s * 0.15, armRx: -0.9 - s * 0.15, armLz: 0.3, armRz: -0.3 }; }, use: 'creep, sneak up, burglar' },
  tiptoe: { cyc: 1, f: (t, t0, o) => { const ph = (o.dist ?? (t - t0) * 0.6) / 0.6 * PI * 2, s = S(ph); return { legL: s * 0.3, legR: -s * 0.3, hipY: 0.12 + Math.abs(S(ph)) * 0.08, bodyX: -0.05, armLz: 0.7, armRz: -0.7, armLx: -0.3, armRx: -0.3, headY: S(t * 1.2) * 0.25 }; }, use: 'quiet steps, past a sleeping monster' },
  march: { cyc: 1, f: (t, t0, o) => { const ph = (o.dist ?? (t - t0) * 1.3) / 1.3 * PI * 2, s = S(ph); return { legL: s * 0.95, legR: -s * 0.95, armLx: -s * 0.9, armRx: s * 0.9, hipY: Math.abs(C(ph)) * 0.12, bodyX: -0.06, headX: -0.08 }; }, use: 'proud / soldier / parade' },
  skip: { cyc: 1, f: (t, t0, o) => { const ph = (o.dist ?? (t - t0) * 2) / 1.8 * PI * 2, s = S(ph); return { legL: s * 0.9, legR: -s * 0.4, armLz: 0.8 + s * 0.6, armRz: -0.8 + s * 0.6, hipY: Math.max(0, S(ph * 2)) * 0.45, headZ: S(ph) * 0.1, bodyZ: S(ph) * 0.06 }; }, use: 'happy kid, carefree' },
  limp: { cyc: 1, f: (t, t0, o) => { const ph = (o.dist ?? (t - t0) * 0.8) / 1.1 * PI * 2, s = S(ph); return { legL: s * 0.5, legR: -s * 0.15, hipY: -Math.max(0, -S(ph)) * 0.22, bodyZ: -Math.max(0, -S(ph)) * 0.12, armRx: -0.3, armRz: -0.5, headX: 0.15 }; }, use: 'hurt, tired, old' },
  backstep: { cyc: 1, f: (t, t0, o) => { const ph = (o.dist ?? (t - t0) * 0.9) / 0.9 * PI * 2, s = S(ph); return { legL: -s * 0.4, legR: s * 0.4, bodyX: -0.2, headX: -0.1, armLx: -1.2, armRx: -1.2, armLz: 0.3, armRz: -0.3 }; }, use: 'backing away scared' },
  stagger: { cyc: 1, f: (t, t0) => { const d = t - t0; return { legL: S(d * 5) * 0.5, legR: -S(d * 5) * 0.5, bodyZ: S(d * 2.3) * 0.25, bodyX: 0.15 + S(d * 1.7) * 0.1, headZ: S(d * 2.3 + 1) * 0.25, armLz: 0.9 + S(d * 3) * 0.4, armRz: -0.9 + S(d * 3.3) * 0.4 }; }, use: 'dizzy, drunk on magic, hit' },

  // ===== IDLES (cycles) =====
  idleProud: { cyc: 1, f: t => ({ bodyX: -0.08, headX: -0.15, armLz: 0.35, armRz: -0.35, armLx: 0.25, armRx: 0.25, hipY: 0.03, breath: S(t * 1.5) * 0.02 }), use: 'hands on hips, hero, boss' },
  idleNervous: { cyc: 1, f: t => ({ headY: noise1(t * 2.2, 3) * 0.4, armLx: -0.5 + S(t * 6) * 0.15, armRx: -0.5 - S(t * 6) * 0.15, armLz: -0.2, armRz: 0.2, legL: S(t * 4) * 0.08, hipY: S(t * 8) * 0.015, bodyX: 0.08 }), use: 'anxious, fidgety hands' },
  idleTired: { cyc: 1, f: t => ({ bodyX: 0.18, headX: 0.35 + S(t * 0.6) * 0.06, armLz: 0.02, armRz: -0.02, hipY: -0.06, breath: S(t * 0.9) * 0.03 }), use: 'exhausted, sad, sleepy' },
  idleCold: { cyc: 1, f: t => ({ armLx: -1.0, armRx: -1.0, armLz: -0.55, armRz: 0.55, bodyX: 0.12, hipY: -0.05 + S(t * 40) * 0.006, headX: 0.15, bodyZ: S(t * 37) * 0.015 }), use: 'shivering, winter, scared' },
  idleBored: { cyc: 1, f: t => ({ headZ: 0.2, headY: S(t * 0.4) * 0.3, bodyZ: 0.06, armLz: 0.05, armRz: -0.05, legR: S(t * 2) * 0.1, hipX: 0.05 }), use: 'waiting, bored, unimpressed' },
  armsCrossed: { cyc: 1, f: t => ({ armLx: -1.25, armRx: -1.35, armLz: -0.75, armRz: 0.75, bodyX: -0.05, headX: -0.05, headY: S(t * 0.5) * 0.08 }), use: 'stubborn, judging, cool' },
  lookAround: { cyc: 1, f: t => ({ headY: S(t * 1.1) * 0.75, headX: -0.05, bodyY: S(t * 1.1 - 0.4) * 0.2, armLz: 0.1, armRz: -0.1 }), use: 'searching, lost, suspicious' },

  // ===== GESTURES (one-shot, dur) =====
  wave: { dur: 1.6, f: (t, t0) => { const { k, a, d } = env(t, t0, 1.6); return { armRz: -k * 2.5 - S(d * 13) * 0.32 * k, armRx: -k * 0.2, headZ: -k * 0.1, bodyZ: k * 0.05 + a * 0.05 }; }, use: 'hello / goodbye (right hand)' },
  waveBig: { dur: 1.8, f: (t, t0) => { const { k, d } = env(t, t0, 1.8); return { armRz: -k * 2.7 - S(d * 11) * 0.5 * k, armLz: k * 2.7 + S(d * 11) * 0.5 * k, hipY: Math.abs(S(d * 11)) * 0.06 * k, headX: -0.15 * k }; }, use: 'calling from far away, over here!' },
  point: { dur: 1.4, f: (t, t0) => { const { k, a } = env(t, t0, 1.4, 0.18); return { armRx: -k * 1.55 + a * 0.3, armRz: -k * 0.1, bodyX: k * 0.08, bodyY: -k * 0.15, headY: -k * 0.12 }; }, use: 'look there! / accuse (right arm)' },
  pointUp: { dur: 1.4, f: (t, t0) => { const { k } = env(t, t0, 1.4, 0.2); return { armRz: -k * 2.9, armRx: -k * 0.2, headX: -k * 0.45, bodyX: -k * 0.08 }; }, use: 'idea!, the sky, up there' },
  beckon: { dur: 1.8, f: (t, t0) => { const { k, d } = env(t, t0, 1.8); return { armRx: -k * 1.3, armRz: -k * 0.2 + S(d * 9) * 0.25 * k, headZ: k * 0.12, bodyX: -k * 0.05 }; }, use: 'come here' },
  stopHand: { dur: 1.3, f: (t, t0) => { const { k, a } = env(t, t0, 1.3, 0.15); return { armRx: -k * 1.55, armLx: -k * 0.3, bodyX: -k * 0.12 + a * 0.05, headX: -k * 0.05 }; }, use: 'stop! / wait' },
  shrug: { dur: 1.2, f: (t, t0) => { const { k } = env(t, t0, 1.2, 0.22, 0.4, 0.06); return { armLz: k * 0.9, armRz: -k * 0.9, armLx: -k * 0.6, armRx: -k * 0.6, hipY: k * 0.08, headZ: k * 0.18, headX: -k * 0.05 }; }, use: "I don't know" },
  nod: { dur: 1.0, f: (t, t0) => { const d = t - t0; if (d < 0 || d > 1) return {}; return { headX: S(d * PI * 4) * 0.25 * (1 - d), bodyX: S(d * PI * 4) * 0.03 }; }, use: 'yes' },
  headShake: { dur: 1.1, f: (t, t0) => { const d = t - t0; if (d < 0 || d > 1.1) return {}; return { headY: S(d * PI * 5) * 0.4 * (1 - d / 1.1), bodyY: S(d * PI * 5 - 0.6) * 0.05 }; }, use: 'no' },
  thumbsUp: { dur: 1.3, f: (t, t0) => { const { k, a } = env(t, t0, 1.3, 0.2); return { armRx: -k * 1.2, armRz: -k * 0.45, bodyZ: k * 0.06 + a * 0.04, headZ: -k * 0.1, hipY: k * 0.03 }; }, use: 'great! / approve' },
  clap: { dur: 1.6, f: (t, t0) => { const { k, d } = env(t, t0, 1.6, 0.18); const c = Math.abs(S(d * 16)); return { armLx: -k * 1.25, armRx: -k * 1.25, armLz: -k * 0.35 * c + k * 0.15, armRz: k * 0.35 * c - k * 0.15, hipY: c * 0.02 * k }; }, use: 'applause, happy' },
  salute: { dur: 1.6, f: (t, t0) => { const { k } = env(t, t0, 1.6, 0.2); return { armRx: -k * 2.2, armRz: -k * 0.9, bodyX: -k * 0.08, headX: -k * 0.05, hipY: k * 0.04 }; }, use: 'yes sir, respect' },
  facepalm: { dur: 1.6, f: (t, t0) => { const { k, a } = env(t, t0, 1.6, 0.25); return { armRx: -k * 2.3 + a * 0.4, armRz: k * 0.35, headX: k * 0.4, bodyX: k * 0.12, hipY: -k * 0.04 }; }, use: 'oh no / embarrassed' },
  thinkChin: { dur: 2.2, f: (t, t0) => { const { k, d } = env(t, t0, 2.2, 0.35); return { armRx: -k * 2.0, armRz: k * 0.3, armLx: -k * 0.9, armLz: -k * 0.45, headY: k * 0.25, headX: -k * 0.12 + S(d * 2) * 0.03 * k, bodyZ: k * 0.04 }; }, use: 'thinking, planning, hmm' },
  scratchHead: { dur: 1.8, f: (t, t0) => { const { k, d } = env(t, t0, 1.8, 0.3); return { armRz: -k * 2.6 + S(d * 14) * 0.12 * k, armRx: -k * 0.5, headZ: -k * 0.18, headX: k * 0.08 }; }, use: 'confused' },
  shush: { dur: 1.4, f: (t, t0) => { const { k } = env(t, t0, 1.4, 0.2); return { armRx: -k * 2.15, armRz: k * 0.45, bodyX: k * 0.12, headX: k * 0.05 }; }, use: 'be quiet!' },
  handsHips: { dur: 1.8, f: (t, t0) => { const { k } = env(t, t0, 1.8, 0.25); return { armLz: k * 0.6, armRz: -k * 0.6, armLx: k * 0.45, armRx: k * 0.45, bodyX: -k * 0.1, headX: -k * 0.1, hipY: k * 0.03 }; }, use: 'confident, scolding' },
  bow: { dur: 1.6, f: (t, t0) => { const { k } = env(t, t0, 1.6, 0.4, 0.45, 0.08); return { bodyX: k * 0.75, headX: k * 0.25, armLx: k * 0.25, armRx: k * 0.25, hipY: -k * 0.05 }; }, use: 'thank you, respect, apology' },
  wipeBrow: { dur: 1.5, f: (t, t0) => { const { k, d } = env(t, t0, 1.5, 0.25); return { armRx: -k * 2.4, armRz: k * 0.2 - S(d * 5) * 0.4 * k, headX: -k * 0.15, bodyX: -k * 0.05, squash: -k * 0.02 }; }, use: 'phew, relief' },
  callOut: { dur: 1.6, f: (t, t0) => { const { k } = env(t, t0, 1.6, 0.2); return { armLx: -k * 1.9, armRx: -k * 1.9, armLz: -k * 0.35, armRz: k * 0.35, headX: -k * 0.2, bodyX: -k * 0.12 }; }, use: 'shouting, hands round mouth' },
  hug: { dur: 2.2, f: (t, t0) => { const { k, d } = env(t, t0, 2.2, 0.35); return { armLx: -k * 1.4, armRx: -k * 1.4, armLz: -k * 0.55, armRz: k * 0.55, bodyX: k * 0.1, headZ: k * 0.15 + S(d * 2) * 0.04 * k, hipY: -k * 0.03 }; }, use: 'hug (place the 2 avatars 1.1 m apart)' },
  handshake: { dur: 1.6, f: (t, t0) => { const { k, d } = env(t, t0, 1.6, 0.25); return { armRx: -k * 1.25 + S(d * 10) * 0.12 * k, armRz: k * 0.12, bodyX: k * 0.08 }; }, use: 'deal, meeting' },
  highFive: { dur: 1.1, f: (t, t0) => { const { k, a } = env(t, t0, 1.1, 0.16, 0.35, 0.1); return { armRz: -k * 2.4, armRx: -k * 0.6 + a * 0.4, bodyX: k * 0.1, hipY: k * 0.06 }; }, use: 'team win' },

  // ===== EMOTIONS (one-shot) =====
  cheer: { dur: 1.8, f: (t, t0) => { const { k, d } = env(t, t0, 1.8, 0.2); return { armLz: k * 2.6 + S(d * 12) * 0.25 * k, armRz: -k * 2.6 - S(d * 12) * 0.25 * k, hipY: Math.abs(S(d * 9)) * 0.22 * k, headX: -k * 0.25 }; }, use: 'yay! win' },
  jumpJoy: { dur: 1.2, f: (t, t0) => { const d = t - t0; if (d < 0 || d > 1.2) return {}; const crouch = d < 0.22 ? S(d / 0.22 * PI / 2) : 0; const air = d >= 0.22 && d < 0.82 ? S((d - 0.22) / 0.6 * PI) : 0; const land = d >= 0.82 ? spring(d, 0.82, -1, 0, 3, 0.4) : 0;
    return { hipY: -crouch * 0.35 + air * 1.4 + land * 0.25, squash: -crouch * 0.1 + air * 0.08 + land * 0.06, armLz: air * 2.6, armRz: -air * 2.6, legL: -air * 0.6, legR: air * 0.3, headX: -air * 0.2 }; }, use: 'jump for joy' },
  laugh: { dur: 1.8, f: (t, t0) => { const { k, d } = env(t, t0, 1.8, 0.2); return { bodyX: -k * 0.18 + S(d * 18) * 0.04 * k, headX: -k * 0.3, hipY: S(d * 18) * 0.03 * k, armLx: -k * 0.6, armRx: -k * 0.6, armLz: -k * 0.3, armRz: k * 0.3 }; }, use: 'belly laugh' },
  cry: { dur: 2.4, f: (t, t0) => { const { k, d } = env(t, t0, 2.4, 0.4); return { armLx: -k * 2.1, armRx: -k * 2.1, armLz: -k * 0.35, armRz: k * 0.35, headX: k * 0.45, bodyX: k * 0.2, hipY: -k * 0.06 + S(d * 10) * 0.015 * k }; }, use: 'sobbing, hands over face' },
  sadSlump: { dur: 2.2, f: (t, t0) => { const { k } = env(t, t0, 2.2, 0.6, 0.6, 0); return { bodyX: k * 0.3, headX: k * 0.55, armLz: -k * 0.05, armRz: k * 0.05, hipY: -k * 0.1, squash: -k * 0.04 }; }, use: 'disappointed, lost hope' },
  scared: { dur: 1.6, f: (t, t0) => { const { k, d } = env(t, t0, 1.6, 0.1, 0.5, 0); return { armLx: -k * 1.9, armRx: -k * 1.9, armLz: -k * 0.5, armRz: k * 0.5, bodyX: -k * 0.2, hipY: -k * 0.2 + S(d * 38) * 0.012 * k, headX: k * 0.2, legL: -k * 0.2 }; }, use: 'flinch / cower' },
  jumpBack: { dur: 1.0, f: (t, t0) => { const d = t - t0; if (d < 0 || d > 1) return {}; const u = d < 0.25 ? E.out(d / 0.25) : 1 - E.inOut((d - 0.25) / 0.75) * 0.6; return { hipY: S(clamp(d / 0.35) * PI) * 0.5, bodyX: -u * 0.35, armLz: u * 1.9, armRz: -u * 1.9, armLx: -u * 0.8, armRx: -u * 0.8, legL: u * 0.4, headX: -u * 0.2, squash: S(clamp(d / 0.35) * PI) * 0.06 }; }, use: 'surprise jump-back (move the root back 0.6 m too)' },
  angryStomp: { dur: 1.4, f: (t, t0) => { const { k, d } = env(t, t0, 1.4, 0.12); const st = Math.max(0, S(d * 11)); return { legR: -st * 0.7 * k, hipY: -Math.max(0, -S(d * 11)) * 0.06 * k, armLz: k * 0.4, armRz: -k * 0.4, armLx: k * 0.3, armRx: k * 0.3, bodyX: k * 0.15, headX: k * 0.1, squash: Math.max(0, -S(d * 11)) * 0.05 * k }; }, use: 'tantrum, furious' },
  fistShake: { dur: 1.5, f: (t, t0) => { const { k, d } = env(t, t0, 1.5, 0.15); return { armRz: -k * 2.3 + S(d * 20) * 0.18 * k, armRx: -k * 0.5, bodyX: k * 0.12, headX: -k * 0.1 }; }, use: 'angry threat' },
  sigh: { dur: 1.8, f: (t, t0) => { const d = t - t0; if (d < 0 || d > 1.8) return {}; const inh = d < 0.6 ? E.inOut(d / 0.6) : 1 - E.inOut((d - 0.6) / 1.2); return { hipY: inh * 0.05 - (d > 0.6 ? (1 - inh) * 0.05 : 0), headX: -inh * 0.15 + (d > 0.6 ? (1 - inh) * 0.2 : 0), armLz: inh * 0.15, armRz: -inh * 0.15, breath: inh * 0.04 }; }, use: 'sigh, give up' },
  proudChest: { dur: 1.8, f: (t, t0) => { const { k } = env(t, t0, 1.8, 0.3); return { bodyX: -k * 0.18, headX: -k * 0.25, armLz: k * 0.5, armRz: -k * 0.5, armLx: k * 0.4, armRx: k * 0.4, hipY: k * 0.08, breath: k * 0.04 }; }, use: 'proud, showing off' },
  gasp: { dur: 1.2, f: (t, t0) => { const { k } = env(t, t0, 1.2, 0.1, 0.45, 0); return { armLx: -k * 2.0, armLz: -k * 0.3, armRx: -k * 2.0, armRz: k * 0.3, headX: -k * 0.12, bodyX: -k * 0.1, hipY: k * 0.06 }; }, use: 'shock, hands to mouth' },

  // ===== ACTIONS (one-shot) =====
  knock: { dur: 1.4, f: (t, t0) => { const { k, d } = env(t, t0, 1.4, 0.2); return { armRx: -k * 1.5 + Math.max(0, S(d * 18)) * 0.25 * k * (d < 1.0 ? 1 : 0), armRz: -k * 0.15, bodyX: k * 0.06 }; }, use: 'knock on a door (stand 0.7 m in front)' },
  pickUp: { dur: 1.6, f: (t, t0) => { const d = t - t0; if (d < 0 || d > 1.6) return {}; const down = d < 0.6 ? E.inOut(d / 0.6) : d < 0.8 ? 1 : 1 - E.inOut((d - 0.8) / 0.8); return { bodyX: down * 0.9, hipY: -down * 0.45, legL: -down * 0.6, legR: -down * 0.3, armLx: -down * 1.0, armRx: -down * 1.0, headX: down * 0.3 }; }, use: 'bend down and pick something up (attach the prop to armR at d > 0.6)' },
  throwIt: { dur: 1.2, f: (t, t0) => { const d = t - t0; if (d < 0 || d > 1.2) return {}; const wind = d < 0.35 ? E.inOut(d / 0.35) : 0, rel = d >= 0.35 && d < 0.6 ? E.out((d - 0.35) / 0.25) : d >= 0.6 ? 1 - E.inOut((d - 0.6) / 0.6) : 0;
    return { armRz: -wind * 2.6 - rel * 0.6, armRx: wind * 0.9 - rel * 1.8, bodyY: wind * 0.35 - rel * 0.4, bodyX: -wind * 0.15 + rel * 0.3, legL: -rel * 0.4, headY: -rel * 0.1 }; }, use: 'throw (release the prop at d = 0.45)' },
  push: { dur: 2.0, f: (t, t0) => { const { k, d } = env(t, t0, 2.0, 0.3); return { armLx: -k * 1.5, armRx: -k * 1.5, bodyX: k * 0.4, legL: -k * 0.5, legR: k * 0.4, hipY: -k * 0.12 + S(d * 6) * 0.02 * k, squash: -k * 0.03 }; }, use: 'push a heavy door / cart' },
  pull: { dur: 2.0, f: (t, t0) => { const { k, d } = env(t, t0, 2.0, 0.3); return { armLx: -k * 1.4, armRx: -k * 1.4, bodyX: -k * 0.4, legL: -k * 0.6, hipY: -k * 0.15, headX: -k * 0.1 + S(d * 7) * 0.04 * k }; }, use: 'pull rope / lever / root' },
  carry: { cyc: 1, f: (t, t0, o) => { const w = o.dist != null ? walkK(o.dist, o.stride ?? 1.2, 0.7) : {}; return addPose(w, { armLx: -1.35, armRx: -1.35, armLz: -0.15, armRz: 0.15, bodyX: -0.06, legL: (w.legL || 0), legR: (w.legR || 0) }); }, use: 'carry a box / basket in front (walks if o.dist given)' },
  carryOverhead: { cyc: 1, f: (t, t0, o) => { const w = o.dist != null ? walkK(o.dist, o.stride ?? 1.1, 0.6) : {}; return addPose(w, { armLz: 2.6, armRz: -2.6, armLx: -0.2, armRx: -0.2, hipY: -0.05, headX: -0.1 }); }, use: 'carry something big overhead' },
  dig: { cyc: 1, f: (t, t0) => { const d = t - t0; const s = S(d * 4.5); return { bodyX: 0.4 + s * 0.2, armLx: -1.3 - s * 0.4, armRx: -1.1 - s * 0.4, hipY: -0.1 + s * 0.04, legL: -0.4 }; }, use: 'dig / shovel / sweep' },
  hammer: { cyc: 1, f: (t, t0) => { const d = t - t0; const up = Math.max(0, S(d * 7)); return { armRx: -1.3 - up * 1.2, bodyX: 0.2 + up * -0.05, headX: 0.35, armLx: -0.9 }; }, use: 'hammer, chop, work at a bench' },
  stir: { cyc: 1, f: (t, t0) => { const d = t - t0; return { armRx: -1.2 + S(d * 5) * 0.15, armRz: -0.2 + C(d * 5) * 0.2, armLx: -0.8, bodyX: 0.15, headX: 0.35, bodyY: S(d * 5) * 0.05 }; }, use: 'stir a pot, cook, magic potion' },
  type: { cyc: 1, f: (t, t0) => { const d = t - t0; return { armLx: -1.25 + Math.max(0, S(d * 17)) * 0.08, armRx: -1.25 + Math.max(0, S(d * 15 + 1)) * 0.08, armLz: -0.15, armRz: 0.15, headX: 0.25, bodyX: 0.1 }; }, use: 'typing, phone, writing' },
  read: { cyc: 1, f: (t, t0) => ({ armLx: -1.3, armRx: -1.3, armLz: -0.3, armRz: 0.3, headX: 0.4, headY: S((t - t0) * 0.8) * 0.06 }), use: 'reading a book / letter' },
  eat: { cyc: 1, f: (t, t0) => { const d = t - t0; const bite = Math.max(0, S(d * 3)); return { armRx: -1.2 - bite * 0.9, armRz: bite * 0.25, headX: -bite * 0.05, hipY: bite * 0.01 }; }, use: 'eating, drinking (cup in armR)' },
  yawnStretch: { dur: 2.4, f: (t, t0) => { const { k } = env(t, t0, 2.4, 0.6, 0.6, 0); return { armLz: k * 2.7, armRz: -k * 2.7, bodyX: -k * 0.15, headX: -k * 0.3, hipY: k * 0.06, squash: k * 0.05 }; }, use: 'wake up, tired' },
  peek: { cyc: 1, f: t => ({ bodyZ: 0.35, headZ: 0.3, headY: 0.15 + S(t * 0.8) * 0.1, armLx: -0.8, hipY: -0.1, legR: 0.15 }), use: 'peek around a corner / tree (hide behind it)' },
  hide: { cyc: 1, f: t => ({ hipY: -0.75, bodyX: 0.45, legL: -1.1, legR: -1.1, armLx: -1.7, armRx: -1.7, armLz: -0.4, armRz: 0.4, headX: 0.4, squash: S(t * 30) * 0.006 }), use: 'crouch and hide, cover head' },
  kneel: { cyc: 1, f: t => ({ hipY: -0.55, legL: -1.45, legR: 0.25, bodyX: 0.08, headX: 0.1, breath: S(t * 1.5) * 0.015 }), use: 'kneel down (talking to a kid, proposing, praying)' },
  sitDown: { dur: 1.0, f: (t, t0) => { const u = E.inOut(clamp((t - t0) / 1.0)); return { legL: -1.5 * u, legR: -1.5 * u, bodyX: S(u * PI) * 0.3, armLx: -S(u * PI) * 0.6, armRx: -S(u * PI) * 0.6 }; }, use: 'sit down (also lower the root with T.sitY over the same time)' },
  standUp: { dur: 1.0, f: (t, t0) => { const u = E.inOut(clamp((t - t0) / 1.0)); return { legL: -1.5 * (1 - u), legR: -1.5 * (1 - u), bodyX: S(u * PI) * 0.4, armLx: -S(u * PI) * 0.4, armRx: -S(u * PI) * 0.4 }; }, use: 'stand up (raise the root over the same time)' },
  jump: { dur: 1.0, f: (t, t0) => { const d = t - t0; if (d < 0 || d > 1) return {}; const crouch = d < 0.2 ? S(d / 0.2 * PI / 2) : 0, air = d >= 0.2 && d < 0.75 ? S((d - 0.2) / 0.55 * PI) : 0, land = d >= 0.75 ? spring(d, 0.75, -1, 0, 3, 0.45) : 0;
    return { hipY: -crouch * 0.3 + air * 1.2 + land * 0.2, squash: -crouch * 0.08 + air * 0.06 + land * 0.06, armLx: -air * 1.2 + crouch * 0.6, armRx: -air * 1.2 + crouch * 0.6, legL: -air * 0.5, legR: -air * 0.2, bodyX: crouch * 0.3 }; }, use: 'jump up / over a gap' },
  fallBack: { dur: 1.2, f: (t, t0) => { const u = E.in(clamp((t - t0) / 0.6)), b = (t - t0) > 0.6 ? spring(t - t0, 0.6, 0.15, 0, 3, 0.5) : 0; return { hipX: -u * 1.45 - b, hipY: -u * 1.25, legL: -u * 0.3, legR: -u * 0.1, armLz: u * 1.6, armRz: -u * 1.6, headX: u * 0.2 }; }, use: 'fall on the back (knocked over, faint)' },
  getUp: { dur: 1.4, f: (t, t0) => { const u = E.inOut(clamp((t - t0) / 1.4)); return { hipX: -(1 - u) * 1.45, hipY: -(1 - u) * 1.25, legL: -(1 - u) * 0.3 + S(u * PI) * -0.6, legR: -(1 - u) * 0.1, armLx: -S(u * PI) * 1.0, armRx: -S(u * PI) * 0.6, bodyX: S(u * PI) * 0.5 }; }, use: 'get back up after fallBack' },
  climb: { cyc: 1, f: (t, t0) => { const d = t - t0, s = S(d * 5); return { armLz: 2.7 + s * 0.25, armRz: -2.7 + s * 0.25, legL: -0.7 - s * 0.5, legR: -0.7 + s * 0.5, bodyX: 0.1, headX: -0.3 }; }, use: 'climb a ladder / rope / tree (move root up)' },
  swim: { cyc: 1, f: (t, t0) => { const d = t - t0; return { hipX: 1.35, armLz: 1.5 + S(d * 4) * 1.2, armRz: -1.5 + S(d * 4 + PI) * 1.2, legL: S(d * 8) * 0.4, legR: -S(d * 8) * 0.4, headX: -1.0 }; }, use: 'swimming (lay root at water level)' },
  sleep: { cyc: 1, f: t => ({ headX: 0.5, headZ: 0.25, bodyX: 0.15, armLz: 0, armRz: 0, breath: S(t * 0.9) * 0.05, hipY: -0.05 }), use: 'dozing while standing/sitting' },

  // ===== FIGHT / ACTION =====
  punch: { dur: 0.8, f: (t, t0) => { const d = t - t0; if (d < 0 || d > 0.8) return {}; const wind = d < 0.18 ? E.inOut(d / 0.18) : 0, hit = d >= 0.18 && d < 0.32 ? E.out((d - 0.18) / 0.14) : d >= 0.32 ? 1 - E.inOut((d - 0.32) / 0.48) : 0;
    return { armRx: wind * 0.5 - hit * 1.6, armLx: -0.9, armLz: -0.2, bodyY: wind * 0.3 - hit * 0.35, bodyX: hit * 0.2, legL: -hit * 0.3 }; }, use: 'punch / hit' },
  block: { cyc: 1, f: t => ({ armLx: -1.7, armRx: -1.7, armLz: -0.45, armRz: 0.45, bodyX: -0.08, hipY: -0.12, headX: 0.15 }), use: 'guard, protect face' },
  dodge: { dur: 0.9, f: (t, t0) => { const { k } = env(t, t0, 0.9, 0.12, 0.4, 0); return { bodyZ: k * 0.55, headZ: k * 0.3, hipY: -k * 0.2, armLz: k * 1.2, armRz: -k * 0.4, legR: k * 0.3 }; }, use: 'dodge sideways' },
  castSpell: { dur: 1.8, f: (t, t0) => { const d = t - t0; if (d < 0 || d > 1.8) return {}; const gather = d < 0.6 ? E.inOut(d / 0.6) : 0, cast = d >= 0.6 ? (d < 0.8 ? E.out((d - 0.6) / 0.2) : 1 - E.inOut((d - 0.8) / 1.0) * 0.8) : 0;
    return { armLx: -gather * 1.0 - cast * 1.5, armRx: -gather * 1.0 - cast * 1.5, armLz: -gather * 0.5 + cast * 0.3, armRz: gather * 0.5 - cast * 0.3, bodyX: -gather * 0.15 + cast * 0.25, hipY: -gather * 0.1 + cast * 0.05, headX: -gather * 0.15 }; }, use: 'magic, release a spell at d = 0.65' },
  victory: { dur: 2.0, f: (t, t0) => { const { k, d } = env(t, t0, 2.0, 0.25); return { armRz: -k * 2.8, armLz: k * 0.3, armLx: k * 0.4, bodyX: -k * 0.12, headX: -k * 0.2, hipY: k * 0.06 + Math.abs(S(d * 6)) * 0.03 * k }; }, use: 'fist in the air, triumph' },

  // ===== DANCE (cycles) =====
  dance1: { cyc: 1, f: (t, t0) => { const d = (t - t0) * 2.1 * PI; return { hipY: Math.abs(S(d)) * 0.15 - 0.05, armLz: 1.2 + S(d) * 0.9, armRz: -1.2 + S(d + PI) * 0.9, bodyZ: S(d) * 0.12, headZ: S(d + 0.5) * 0.15, legL: S(d) * 0.3, legR: -S(d) * 0.3 }; }, use: 'party dance' },
  dance2: { cyc: 1, f: (t, t0) => { const d = (t - t0) * 2 * PI; return { armLx: -1.3 + S(d * 2) * 0.4, armRx: -1.3 - S(d * 2) * 0.4, bodyY: S(d) * 0.5, hipY: Math.abs(S(d * 2)) * 0.08, headY: S(d) * 0.3, legL: Math.max(0, S(d)) * -0.5, legR: Math.max(0, -S(d)) * -0.5 }; }, use: 'groove / twist' },
  dance3: { cyc: 1, f: (t, t0) => { const d = (t - t0) * 2.4 * PI; return { armLz: 2.6, armRz: -2.6, armLx: S(d) * 0.5, armRx: -S(d) * 0.5, hipY: Math.abs(S(d)) * 0.3, bodyZ: S(d * 0.5) * 0.15, headX: -0.2 }; }, use: 'hands-up jump dance, celebration' },
  celebrate: { cyc: 1, f: (t, t0) => { const d = (t - t0) * 2.6 * PI; return { armLz: 2.3 + S(d) * 0.4, armRz: -2.3 - S(d) * 0.4, hipY: Math.abs(S(d)) * 0.35, headX: -0.25, squash: Math.abs(C(d)) * 0.04 }; }, use: 'bouncing with joy (crowd)' },
};
export const LIST = Object.fromEntries(Object.entries(MOVES).map(([k, v]) => [k, v.use + (v.cyc ? ' — loop' : ` — ${v.dur}s`)]));
export const duration = name => MOVES[name]?.dur ?? Infinity;
// one move: pose at time t for a move started at t0 (o: {dist, stride, amt, k})
// MEASURED on the rig (2026-11-29, front view): raw armLz NEGATIVE / armRz POSITIVE swing the arm OUT and UP; the opposite sign crosses it
// in front of the chest. The library is written in the readable convention (armLz + / armRz − = raise), so move() flips the sign here.
const toRig = p => { if (p.armLz != null) p.armLz = -p.armLz; if (p.armRz != null) p.armRz = -p.armRz; return p; };
export function move(name, t, t0 = 0, o = {}) { const m = MOVES[name]; if (!m) throw new Error('move_kit: unknown move ' + name); const p = toRig({ ...m.f(t, t0, o) }); return o.k != null ? sc(p, o.k) : p; }
// several moves at once: later ones override the channels they use (e.g. walk legs + wave arm)
export function blend(t, list) { let out = {}; for (const [name, t0, o = {}] of list) { const p = move(name, t, t0, o); for (const k in p) out[k] = p[k]; } return out; }
// smooth hand-over between two moves (crossfade over xf seconds starting at tSwitch)
export function chain(t, a, b, tSwitch, xf = 0.3) { const pa = move(a[0], t, a[1], a[2] || {}), pb = move(b[0], t, b[1], b[2] || {}); return mixPose(pa, pb, E.inOut(clamp((t - tSwitch) / xf))); }
// sequence of one-shots / loops: [[name, start, opts], ...] — each runs until the next starts, with a 0.25 s crossfade
export function sequence(t, steps, xf = 0.25) { let i = 0; while (i + 1 < steps.length && t >= steps[i + 1][1]) i++; const cur = move(steps[i][0], t, steps[i][1], steps[i][2] || {});
  if (i > 0 && t < steps[i][1] + xf) { const prev = move(steps[i - 1][0], t, steps[i - 1][1], steps[i - 1][2] || {}); return mixPose(prev, cur, E.inOut((t - steps[i][1]) / xf)); } return cur; }

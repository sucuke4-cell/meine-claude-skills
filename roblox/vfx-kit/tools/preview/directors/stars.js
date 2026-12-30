//CAMERA [__CAM__]
//PRE 0.45
//HAND [[0,1.5,3,-1]]
//USE figure.js
//INSIDE directors/ideas_base.js
//INSIDE directors/ideas_stars.js
//DATA BD __BODY__
// the film for Stars.luau: a mountain lake at night. VIEW: a = from the front, b = low beside the target
const VIEW = '__VIEW__', { key, V, THREE } = K, HITS = [[1.50, .4, .2], [2.14, 1.0, .3], [2.44, .5, .5], [3.20, 1.9, .45], [5.20, .3, .15]];
let kick = 0; for (const [h, amp, dur] of HITS) { const s = t - h - .02, pic = Math.floor(s * 24); if (s > 0 && s < dur) kick = amp * .5 ** (pic / 5) * (1 - s / dur) * (pic % 2 ? -1 : 1); }
const WAY = { a: [[-.45, 1.4, 3.0, 11.0, 2.4, 3.4, 0], [.25, 2.0, 2.7, 12.0, 3.0, 4.2, 0], [1.3, 4.4, 2.3, 15.4, 4.9, 5.0, 0], [1.6, 4.8, 2.3, 16.8, 5.0, 5.4, 0], [2.14, 5.0, 2.4, 17.6, 5.4, 5.2, 0], [2.5, 5.3, 2.3, 18.4, 5.7, 5.9, 0], [3.0, 5.8, 2.4, 17.4, 6.2, 5.7, 0], [3.18, 6.0, 2.5, 17.0, 6.6, 5.1, 0], [3.36, 5.8, 2.5, 19.0, 6.6, 4.9, 0], [4.1, 5.7, 2.6, 18.2, 6.1, 4.9, 0], [4.8, 6.0, 2.7, 16.6, 6.2, 4.3, 0], [5.15, 6.4, 2.7, 14.6, 6.4, 3.4, 0], [6.4, 6.4, 2.6, 13.2, 6.3, 2.9, 0]],
  b: [[-.45, -3.4, 3.2, 7.4, 1.0, 3.6, 0], [.5, -3.6, 2.4, 8.2, 2.4, 4.8, 0], [1.4, -4.4, 2.2, 10.6, 3.8, 5.2, 0], [2.0, 13.8, 1.6, 11.6, 6.2, 4.6, 0], [2.6, 14.6, 1.5, 11.0, 7.0, 5.6, 0], [3.1, 14.8, 1.7, 11.4, 7.6, 5.0, 0], [3.4, 15.2, 2.2, 13.0, 8.6, 3.6, 0], [4.2, 14.4, 2.4, 12.6, 7.8, 3.6, 0], [5.1, 13.8, 2.2, 8.6, 10.4, 2.8, 0], [6.4, 13.2, 2.2, 9.0, 9.8, 2.6, 0]] }[VIEW], W = a => key(t, WAY.map(q => [q[0], q[a]]));
const pos = [W(1), W(2), W(3)], at = [W(4), W(5), W(6)], D = Math.hypot(pos[0] - at[0], pos[1] - at[1], pos[2] - at[2]); K.cam(pos, [at[0], at[1] + Math.tan(kick * Math.PI / 180) * D, at[2]], 46, 0, 0, t);
const h = tools(K), { glow } = h; stays(K, 'lake', KK => { const g = tools(KK); lake(KK, g, 1.2); g.cy('hs', [0, -.18, 0], [2.4, .34, 1.9], '#56688c'); g.so('hs2', 'rock2', [-.1, -.42, .1], [2.9, .7, 2.3], '#465678'); g.cy('fs0', [12.0, -.19, 0], [4.0, .34, 2.3], '#4c5d82'); g.so('fs2', 'rock4', [12.1, -.46, .1], [4.6, .7, 2.8], '#3f4f72'); });
const hip = who => { const f = K.clamp((t - BD.t0) * BD.fps, 0, BD.n - 1) | 0, p = who.hip[f]; return [p[0], p[1]]; };
for (const [i, x] of [[0, hip(BD.who.hero)], [1, hip(BD.who.foe)]]) K.card('fS' + i, 'glow_soft', { p: [x[0], .06, .2], r: [-90, 0, 0], s: [i && x[1] < 1.2 ? 6 : 4.2, 2.9], c: '#040a18', a: .7, add: 0, z: -9 });
// light that glitters on the water, the ripples under the bear when it drops, fireflies
for (let i = 0; i < 34; i++) { const x = -9 + 30 * rn(i, 1), z = 7 - 17 * rn(i, 2), l = .5 + rn(i, 3), a = .5 * Math.max(0, Math.sin(t * (1 + rn(i, 4)) + i * 2)); if (Math.hypot(x, z) < 2.8 || Math.hypot((x - 12) / 1.7, z) < 2.9) continue; K.ribbon('gl' + i, null, [new V(x - l, .03, z), new V(x + l, .03, z)], { n: [0, 1, 0], w: .035, c: '#a8d4ff', a, add: 1, z: 1 }); }
for (let i = 0; i < 26; i++) glow('ff' + i, [-7 + 26 * rn(i, 11) + .7 * Math.sin(t * .7 + i), .7 + 3 * rn(i, 12) + .3 * Math.sin(t * 1.1 + 2 * i), -6 + 10 * rn(i, 13)], .10, '#ffe08a', .35 + .65 * Math.max(0, Math.sin(t * 2.2 + 3 * i)), 0, 5);
const HM = [[-1, 'calm'], [.2, 'smile'], [1.42, 'effort'], [1.9, 'focus'], [2.36, 'effort'], [2.9, 'effort'], [3.20, 'effort'], [3.5, 'focus'], [4.2, 'smile'], [5.0, 'smile'], [5.24, 'grin'], [5.6, 'shut']], FM = [[-1, 'effort'], [.7, 'calm'], [1.3, 'shock'], [2.14, 'pain'], [2.4, 'shock'], [3.16, 'shut'], [3.22, 'pain'], [3.7, 'shut'], [4.75, 'pain'], [5.0, 'focus'], [5.18, 'shut'], [5.4, 'shock'], [5.7, 'shut']];
const LK = e => ({ ...K, solid: (k, s, q) => K.solid(k, s, { ...q, e: q.e || q.c || "#808080", eb: q.e ? q.eb : e }) });
figure(LK(.20), "hero", BD.who.hero, BD, t, "astra", { mood: HM, glow: 1, wind: 7 }); figure(LK(.12), "foe", BD.who.foe, BD, t, "raider", { mood: FM, fist: t < 1 ? [1, 1] : [0, 0], glow: .5 });

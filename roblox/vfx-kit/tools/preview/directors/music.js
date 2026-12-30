//CAMERA [__CAM__]
//PRE 0.45
//HAND [[0,1.5,3,-1]]
//USE figure.js
//INSIDE directors/ideas_base.js
//INSIDE directors/ideas_music.js
//DATA BD __BODY__
// the film for Orchestra.luau: the stone theatre by the sea. VIEW: a = from the front, b = low beside the target
const VIEW = '__VIEW__', { key, V, THREE } = K, HITS = [[.72, .5, .2], [1.16, .55, .2], [1.60, .8, .24], [2.04, .4, .18], [3.62, 1.7, .42], [4.70, .5, .2]];
let kick = 0; for (const [h, amp, dur] of HITS) { const s = t - h - .02, pic = Math.floor(s * 24); if (s > 0 && s < dur) kick = amp * .5 ** (pic / 5) * (1 - s / dur) * (pic % 2 ? -1 : 1); }
const WAY = { a: [[-.45, 2.2, 3.2, 10.6, 3.0, 3.2, 0], [.35, 2.6, 3.0, 11.4, 3.6, 3.1, 0], [.66, 4.4, 2.8, 14.6, 5.4, 3.5, 0], [1.5, 5.0, 2.8, 15.0, 6.2, 3.6, 0], [1.75, 5.6, 2.9, 17.0, 6.4, 4.7, 0], [2.5, 5.2, 3.6, 17.4, 5.7, 5.0, 0], [3.4, 5.9, 3.7, 15.0, 6.5, 4.8, 0], [3.58, 6.0, 3.7, 14.6, 6.7, 4.8, 0], [3.76, 5.6, 3.6, 18.6, 6.2, 4.9, 0], [4.3, 5.6, 3.5, 17.8, 6.0, 4.6, 0], [4.75, 5.8, 3.0, 14.6, 5.8, 3.2, 0], [6.4, 5.8, 2.8, 12.8, 5.7, 2.9, 0]],
  b: [[-.45, -3.2, 3.8, 7.6, 1.0, 3.2, 0], [.66, -2.4, 3.4, 9.4, 3.4, 3.2, 0], [1.1, 12.6, 1.9, 9.6, 8.6, 3.3, 0], [1.8, 13.8, 1.9, 11.6, 9.4, 4.8, 0], [2.4, 6.2, 5.0, 12.5, 6.2, 4.6, 0], [3.0, 6.8, 4.6, 11.2, 8.2, 4.6, 0], [3.58, 9.0, 4.0, 9.6, 9.8, 4.5, 0], [3.76, 8.4, 3.0, 15.0, 9.0, 4.9, 0], [4.4, 8.6, 2.6, 13.0, 8.4, 3.8, 0], [4.8, 9.0, 2.4, 10.2, 9.4, 2.9, 0], [6.4, 7.6, 2.4, 11.0, 7.0, 2.8, 0]] }[VIEW], W = a => key(t, WAY.map(q => [q[0], q[a]]));
const pos = [W(1), W(2), W(3)], at = [W(4), W(5), W(6)], D = Math.hypot(pos[0] - at[0], pos[1] - at[1], pos[2] - at[2]); K.cam(pos, [at[0], at[1] + Math.tan(kick * Math.PI / 180) * D, at[2]], 46, 0, 0, t);
const h = tools(K), { glow } = h; stays(K, 'theatre', KK => theatre(KK, tools(KK), 2.9));
const BD_x = who => { const f = K.clamp((t - BD.t0) * BD.fps, 0, BD.n - 1) | 0, p = who.hip[f]; return [p[0], p[1]]; };
// fires in bowls on the steps, they duck when the last note comes
const duck = 1 - .75 * st(3.6, 3.68, t) * (1 - st(4.2, 5.0, t)); for (const [i, x, z] of [[0, -1.2, -5.6], [1, 12.9, -5.4], [2, -4.2, 2.6], [3, 15.6, 1.4]]) { const g = h.grp(h.m4([x, z > 0 ? 1.0 : .9, z], [1, 1, 1])); g.cy('fb' + i, [0, .5, 0], [.16, 1.0, .16], '#6a4a30'); g.cy('fc' + i, [0, 1.05, 0], [.55, .22, .55], '#9a6a38', 0, { spec: .8 }); for (let j = 0; j < 7; j++) { const u = (t * 1.7 + rn(j, i)) % 1; glow('fd' + i + j, [x + .16 * Math.sin(j * 2.4 + t * 5) * (1 - u), 2.2 + 1.2 * u * duck, z + .14 * Math.cos(j * 3)], (.95 * (1 - u) + .1) * duck, u < .35 ? '#ffd880' : '#ff7a2a', .85, 0, 3); } glow('fe' + i, [x, 2.5, z - .2], 4.6 * duck, '#ff9a40', .4, 0, 1); }
for (const [i, x] of [[0, BD_x(BD.who.hero)], [1, BD_x(BD.who.foe)]]) K.card('fS' + i, 'glow_soft', { p: [x[0], .06, .2], r: [-90, 0, 0], s: [4.4 - .3 * Math.max(0, x[1] - 2), 3.1 - .2 * Math.max(0, x[1] - 2)], c: '#140e12', a: .8 - .08 * Math.max(0, x[1] - 2), add: 0, z: -9 });
for (let i = 0; i < 40; i++) glow('du' + i, [-5 + 21 * rn(i, 11) + .3 * Math.sin(t * .6 + i), .8 + 9 * rn(i, 12) + .2 * t, -4 + 8 * rn(i, 13)], .06 + .07 * rn(i, 14), '#ffc890', .7, 0, 5);
const HM = [[-1, 'calm'], [.3, 'focus'], [.66, 'effort'], [1.7, 'grin'], [2.4, 'effort'], [3.3, 'shut'], [3.6, 'effort'], [4.32, 'focus'], [4.8, 'smile'], [5.1, 'shut'], [5.55, 'smile']], FM = [[-1, 'effort'], [.72, 'pain'], [.95, 'effort'], [1.16, 'pain'], [1.6, 'shock'], [2.04, 'pain'], [2.5, 'shock'], [3.5, 'shut'], [3.62, 'pain'], [4.34, 'shock'], [4.7, 'pain'], [5.0, 'shut'], [5.34, 'shock'], [5.7, 'shut']];
figure(K, 'hero', BD.who.hero, BD, t, 'maestro', { mood: HM, glow: .7 + .3 * st(2.4, 3.4, t) * (1 - st(4.3, 4.4, t)), fist: [1, t > 4.2 && t < 4.5 ? 1 : 0], wind: 10 });
figure(K, 'foe', BD.who.foe, BD, t, 'raider', { mood: FM, fist: t < .7 ? [1, 1] : [0, 0], glow: .5 });

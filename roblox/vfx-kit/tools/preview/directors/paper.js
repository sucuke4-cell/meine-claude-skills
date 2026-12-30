//CAMERA [__CAM__]
//PRE 0.45
//HAND [[0,1.5,3,-1]]
//USE figure.js
//INSIDE directors/ideas_base.js
//INSIDE directors/ideas_paper.js
//DATA BD __BODY__
// the film for Paper.luau: the garden of folded paper. VIEW: a = the whole way from the side, b = beside the man, low
const VIEW = '__VIEW__', { key, V, THREE } = K, HITS = [[.30, .35, .12], [.95, .4, .25], [1.98, .5, .36], [2.66, 1.0, .25], [4.05, 1.5, .4]];
let kick = 0; for (const [h, amp, dur] of HITS) { const s = t - h - .02, pic = Math.floor(s * 24); if (s > 0 && s < dur) kick = amp * .5 ** (pic / 6) * (1 - s / dur) * (pic % 2 ? -1 : 1); }
const WAY = { a: [[-.45, 2.4, 2.2, 10.6, 1.8, 3.0, 0], [.35, 2.2, 1.8, 9.8, 1.7, 2.7, 0], [.95, 3.0, 1.7, 12.4, 2.4, 3.2, 0], [1.6, 3.4, 1.5, 17.0, 1.8, 5.2, 0], [2.15, 3.8, 1.6, 18.0, 3.4, 6.0, 0], [2.4, 5.4, 1.6, 18.0, 6.2, 5.8, 0], [2.66, 7.6, 1.8, 17.6, 9.4, 4.6, 0], [3.1, 9.6, 2.0, 21.0, 11.4, 7.4, 0], [3.45, 9.4, 1.9, 21.5, 11.0, 8.2, 0], [3.9, 9.2, 1.8, 19.0, 10.6, 5.6, 0], [4.1, 9.2, 1.8, 17.4, 10.6, 3.6, 0], [4.8, 8.4, 2.2, 17.0, 9.0, 4.0, 0], [6.2, 7.0, 2.6, 16.4, 7.6, 4.2, 0]],
  b: [[-.45, 7.0, 1.6, 6.4, .6, 3.0, 0], [.3, 6.4, 1.5, 6.0, .8, 2.6, 0], [.95, 7.0, 1.4, 7.4, 1.8, 2.4, 0], [1.4, 8.4, 1.3, 9.6, 1.6, 4.6, 0], [1.85, 9.0, 1.2, 10.4, 1.0, 6.6, 0], [2.3, 15.6, 1.5, 10.0, 6.8, 5.6, 0], [2.55, 17.0, 1.8, 10.4, 10.4, 4.6, 0], [2.7, 17.4, 2.0, 11.2, 13.0, 4.0, 0], [3.0, 14.0, 1.9, 14.8, 15.4, 7.2, 0], [3.4, 11.0, 1.8, 15.6, 13.4, 10.2, 0], [3.8, 11.0, 1.8, 14.4, 10.8, 7.0, 0], [4.06, 12.4, 1.8, 12.6, 12.0, 2.6, 0], [4.6, 13.0, 2.0, 11.6, 12.4, 3.0, 0], [6.2, 12.6, 2.4, 11.0, 11.6, 4.0, 0]] }[VIEW], W = a => key(t, WAY.map(q => [q[0], q[a]]));
const pos = [W(1), W(2), W(3)], at = [W(4), W(5), W(6)], D = Math.hypot(pos[0] - at[0], pos[1] - at[1], pos[2] - at[2]); K.cam(pos, [at[0], at[1] + Math.tan(kick * Math.PI / 180) * D, at[2]], 48, 0, 0, t);
const h = tools(K); stays(K, 'garden', KK => garden(KK, tools(KK)));
K.env({ sun: [-.45, .75, .62], top: '#4f9cc4', bottom: '#f6e6cc', horizon: '#ffe9c4', hb: .5, hw: 5, sunc: '#fff0d4', sunb: .92, amb: '#9fb0d4', ab: .50, fog: '#e6e4d8', fogk: .55, fogs: 170, floor: { size: 700, c: '#a4c87c', b: 1 }, lamp: null }); K.post({ bloom: .08, th: .92, sat: 1.22, con: 1.10, vig: .22 });
const HM = [[-1, 'calm'], [.15, 'shut'], [.4, 'focus'], [1.3, 'effort'], [1.8, 'smile'], [2.4, 'effort'], [2.9, 'smile'], [3.9, 'effort'], [4.7, 'calm'], [5.4, 'smile']], FM = [[-1, 'effort'], [1.0, 'focus'], [1.5, 'shock'], [2.7, 'pain'], [3.1, 'shock'], [4.05, 'pain'], [4.5, 'shut']];
figure(K, 'hero', BD.who.hero, BD, t, 'folio', { scarf: BD.scarf, mood: HM, glow: .5 * st(.3, .9, t) * (1 - st(4.1, 4.6, t)), fist: [t > 2.64 && t < 4.6 ? 1 : 0, 0] });
figure(K, 'foe', BD.who.foe, BD, t, 'raider', { mood: FM, fist: t < 1.2 ? [1, 1] : [0, 0] });
// grass and blossoms already stand still in the garden; loose blossoms of paper drift through the air, the dragon's wind pushes them
for (let i = 0; i < 46; i++) { const g = 3.2 * Math.exp(-Math.max(0, t - 4.05) * 1.6) * (t > 4.05), x = ((40 * rn(i, 1) + (.9 + .6 * rn(i, 5)) * t + 60) % 40) - 14, y = ((11 * rn(i, 2) - .55 * t + 22) % 11) + .3 + g * rn(i, 6), z = -5 + 11 * rn(i, 3) + .4 * Math.sin(t * 1.3 + i), s = .13 + .09 * rn(i, 4), Q = K.quat([80 * t + 360 * rn(i, 7), 60 * t + 99 * i, 40 * t]), f = (a, r) => new V(Math.cos(a) * r * s, .3 * r * s, Math.sin(a) * r * s).applyQuaternion(Q).add(new V(x, y, z)), o = f(0, 0), L = []; if (Math.hypot(x - pos[0], z - pos[2]) < 4.5) continue; for (let j = 0; j < 5; j++) L.push(o, f(j * 1.2566 - .5, 1), f(j * 1.2566 + .5, 1)); h.tris('lb' + i, L, { c: ['#fbd0d8', '#ffffff', '#f2a0b4'][i % 3] }); }

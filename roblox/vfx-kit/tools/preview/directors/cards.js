//CAMERA [__CAM__]
//PRE 0.45
//HAND [[0,1.5,3,-1]]
//USE figure.js
//INSIDE directors/ideas_base.js
//INSIDE directors/ideas_cards.js
//DATA BD __BODY__
// the film for Cards.luau: on the roof of a train in a red canyon. VIEW: a = from the front, b = low beside the target
const VIEW = '__VIEW__', { key, V, THREE } = K, HITS = [[1.14, .7, .2], [1.76, .4, .16], [2.17, .9, .24], [2.95, .7, .2], [4.00, 1.8, .42], [4.42, .5, .2]];
let kick = .10 * Math.sin(t * 31) * Math.sin(t * 7.3); for (const [h, amp, dur] of HITS) { const s = t - h - .02, pic = Math.floor(s * 24); if (s > 0 && s < dur) kick += amp * .5 ** (pic / 5) * (1 - s / dur) * (pic % 2 ? -1 : 1); }
const WAY = { a: [[-.45, 1.4, 3.6, 9.4, 1.9, 3.3, 0], [.5, 2.0, 3.5, 10.2, 2.6, 3.5, 0], [.84, 3.8, 3.7, 14.0, 4.6, 4.3, 0], [1.5, 4.9, 3.7, 14.9, 5.4, 4.4, 0], [2.1, 5.2, 3.7, 15.4, 5.6, 4.7, 0], [2.7, 5.0, 3.6, 14.8, 5.3, 4.3, 0], [3.0, 4.6, 3.6, 14.4, 5.0, 4.4, 0], [3.4, 6.2, 3.7, 15.8, 6.6, 4.3, 0], [3.9, 7.6, 3.5, 16.0, 8.2, 4.0, 0], [4.1, 9.6, 3.4, 17.0, 10.2, 4.0, 0], [4.5, 10.8, 3.4, 15.4, 11.2, 3.8, 0], [4.95, 12.6, 3.7, 12.0, 13.2, 3.8, 0], [5.6, 13.0, 3.8, 11.0, 13.6, 3.9, 0], [6.4, 13.1, 3.8, 10.7, 13.7, 3.9, 0]],
  b: [[-.45, 5.4, 4.0, 6.4, .4, 3.4, 0], [.7, 6.0, 4.4, 8.4, 2.0, 3.6, 0], [1.1, 15.6, 2.4, 9.4, 6.6, 4.2, 0], [1.8, 15.4, 2.2, 9.6, 6.8, 3.8, 0], [2.6, 14.6, 2.6, 11.0, 6.2, 4.2, 0], [2.95, 9.6, 3.0, 10.2, 2.6, 3.8, 0], [3.4, 12.6, 3.0, 12.4, 7.2, 3.8, 0], [4.0, 14.8, 2.6, 13.6, 9.4, 3.8, 0], [4.5, 15.8, 2.8, 12.4, 11.4, 3.6, 0], [5.0, 17.2, 3.6, 9.4, 14.2, 3.9, 0], [6.4, 17.0, 3.8, 9.0, 14.2, 4.0, 0]] }[VIEW], W = a => key(t, WAY.map(q => [q[0], q[a]]));
const pos = [W(1), W(2), W(3)], at = [W(4), W(5), W(6)], D = Math.hypot(pos[0] - at[0], pos[1] - at[1], pos[2] - at[2]); K.cam(pos, [at[0], at[1] + Math.tan(kick * Math.PI / 180) * D, at[2]], 46, .4 * Math.sin(t * 1.7), 0, t);
const h = tools(K), { glow } = h; stays(K, 'canyon', KK => canyon(KK, tools(KK), -9.6, 24)); poles(K, h, (t + 1) * 34);
const hip = who => { const f = K.clamp((t - BD.t0) * BD.fps, 0, BD.n - 1) | 0, p = who.hip[f]; return [p[0], p[1], p[2]]; }, [hx, , hz] = hip(BD.who.hero), fx = hip(BD.who.foe);
// the other he: the same movement, turned round behind the man (the same rule as in Cards.luau)
const o = hx - 10.4, tx = 10.4 - (o < 0 ? o * .36 : o * .90), come = st(3.44, 3.62, t) * (1 - st(4.62, 4.86, t));
for (const [i, x, a, z] of [[0, hx, .8, hz], [1, fx[0], .8, 0], [2, tx, .6 * come, -hz]]) if (a > .02) K.card('fS' + i, 'glow_soft', { p: [x, .22, z + .2], r: [-90, 0, 0], s: [i === 1 && fx[1] < 1.2 ? 5.4 : 4.2, 2.9], c: '#2a1a1c', a, add: 0, z: -9 });
// wind and sand that fly past
for (let i = 0; i < 26; i++) { const x = 30 - ((60 * rn(i, 1) + (t + 1) * (52 + 24 * rn(i, 5))) % 48), y = .3 + 9.4 * rn(i, 2), z = -5 + 9 * rn(i, 3), l = 1.4 + 2.2 * rn(i, 4); if (z > 1.5 && y > 2) continue; K.ribbon('wn' + i, 'soft_band', [new V(x, y, z), new V(x + l, y + .05, z)], { w: .05, c: '#fff6e0', a: .45, add: .8, z: 1 }); }
for (let i = 0; i < 30; i++) glow('du' + i, [28 - ((44 * rn(i, 11) + (t + 1) * 40) % 44), .3 + 7 * rn(i, 12), -4 + 8 * rn(i, 13)], .05 + .05 * rn(i, 14), '#ffe2b0', .7, 0, 5);
const HM = [[-1, 'smile'], [.3, 'grin'], [.86, 'effort'], [1.2, 'grin'], [1.5, 'effort'], [1.85, 'grin'], [2.12, 'effort'], [2.45, 'grin'], [2.75, 'focus'], [3.1, 'smile'], [3.34, 'grin'], [3.78, 'effort'], [4.3, 'focus'], [4.75, 'smile'], [5.25, 'focus'], [5.62, 'grin']], FM = [[-1, 'effort'], [.98, 'shock'], [1.14, 'pain'], [1.5, 'effort'], [1.78, 'shock'], [2.17, 'pain'], [2.45, 'effort'], [2.97, 'shock'], [3.5, 'shock'], [3.98, 'shut'], [4.0, 'pain'], [4.5, 'shut'], [5.05, 'shock'], [5.3, 'shut'], [5.42, 'shock'], [5.66, 'shut'], [5.95, 'shock']];
// the roof: no coat tail may hang through it
const LIFT = { floor: .16 };
figure(K, 'hero', BD.who.hero, BD, t, 'ace', { mood: HM, glow: .8, wind: 30, ...LIFT }); figure(K, 'foe', BD.who.foe, BD, t, 'raider', { mood: FM, fist: t < 1 ? [1, 1] : [0, 0], glow: .4, wind: 20, ...LIFT });
if (come > .02) { const M = new THREE.Matrix4().makeTranslation(tx, 0, -hz).multiply(new THREE.Matrix4().makeRotationY(Math.PI)).multiply(new THREE.Matrix4().makeTranslation(-hx, 0, -hz)); h.figAt('tw', BD.who.hero, M, BD, t, 'ace', { mood: HM, glow: 1, wind: 30, floor: .16 }, q => { const c = new THREE.Color(q.c || '#888888').lerp(new THREE.Color('#bc60ff'), .62); return { ...q, c: '#' + c.getHexString(), e: '#9038e0', eb: .14, a: come > .97 ? 1 : come, rim: '#ffd0ff', rb: 1.0 }; }); }

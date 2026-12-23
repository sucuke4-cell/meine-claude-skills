// drill_look - test pictures for faces and clothes: t 0..n = one picture each
import * as THREE from 'three'; import { V3, MOODS } from '/film_rt/film_kit.js'; import { drillStage, Y } from '/episodes/drills/common.js'; import { track, act, eyeGlow } from '/film_rt/action_kit.js'; import { key } from '/film_rt/fight_moves.js';
const D = await drillStage(['juno', 'brakk', 'post']), { S, fx } = D, [J, B, P] = D.A, glow = eyeGlow(S, J, [4.2, 2.3, .4]);
const F = [{ smile: .5, low: .15 }, { frown: 1.6, tilt: -.35, open: .1 }, { inner: .8, brow: .9, open: .5, lid: 1.3 }, { frown: 2, open: .85, wide: .7 }, { lid: .02, low: .98 }, { smile: 1, open: .45, wide: .5, low: .3 }];
window.frame = t => { D.TT = t; const i = Math.round(t), a = i < 6 ? J : i < 9 ? B : i < 10 ? P : null; for (const x of D.A) { act(x, track([key(0, 'idle', { at: [x === J ? 0 : x === B ? .85 : -.85, Y], yaw: i === 12 ? 2.7 : 0 }), key(9, 'idle', { at: [0, Y], yaw: 0 })], x.m.U)(0)); x.root.visible = a ? x === a : true; x.face(F[i % 6]); }
  glow(i === 3 ? 1 : 0, t); if (i === 3) J.face(F[3]); const h = (a || J).headPos(); if (i < 10) { if (a === B) a.root.position.x = 0; if (a === P) a.root.position.x = 0; D.cam([.34, Y - 1.5, h.y + .02], [0, Y, h.y - .12], 50, null); } else if (i === 10) D.cam([.5, Y - 3.6, .8], [0, Y, .74], 36, null); else D.cam([.2, Y - 2.2, .7], [0, Y, .64], 38, null);
  D.light([0, Y, 1], i % 2 ? 1 : -1); D.blobs(); fx.begin(); fx.end(); D.lod(); S.render(t); return D.out(); };
window.CUTS = [0]; window.READY = true;

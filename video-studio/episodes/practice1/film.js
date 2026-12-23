// practice1 - own exercise for the skill wordless-action-film: one exchange, no words. Own figures, own moves. window.frame(t) = one finished picture.
import * as THREE from 'three'; import { makeStage, B2T } from '/film_rt/stage.js'; import { makeActor } from '/film_rt/actor.js';
import { V3, clamp, mix, ss, n1, bump, MOODS, blendMood, emote, chips } from '/film_rt/film_kit.js';
import { clock, track, act, impactFrames, hitFx, shake } from '/film_rt/action_kit.js';
const q = new URLSearchParams(location.search), hz = y => { const u = Math.max(0, y - 12); return .16 * u * u / (u + 9); }, LAMPS = [[3.35, -6.5], [-3.35, .6], [3.35, 15.6], [-3.35, 23], [3.35, 31]].map(([x, y]) => [x, y, 3.42 + hz(y)]);
const S = window.S = await makeStage({ W: +q.get('w'), H: +q.get('h'), dry: true, lamps: LAMPS, ground: 'float u=y>12.?y-12.:0.; return .16*u*u/(u+9.);' }), G = S.groups, F = S.fog, scn = S.scene, sky = S.sky.material.uniforms;
G['lm:room'].visible = false; for (const k of ['vc:lot', 'vc:lotgate']) G[k].visible = false; S.day(false);
{ const g = S.grade; sky.top.value.setRGB(.012, .020, .085); sky.hor.value.setRGB(.10, .11, .27); F.amb.value.setRGB(.10, .13, .29); F.sunK.value.setRGB(.10, .13, .22); g.expo.value = 2.0; g.con.value = 1.2; g.sat.value = 1.34; g.vig.value = .28; g.bloom.value = .075; g.lift.value.set(0, .002, .012); g.grain.value = .018; F.mist.value = .06; F.mh.value = .7; F.all.value = .006; F.front.value = 26; F.top.value = 9; F.thick.value = .3; LAMPS.forEach((p, i) => { F.lp.value[i].set(p[0], p[2], -p[1], 1); F.lc.value[i].set(.55, .28, .10); }); S.halos.forEach(h => { h.material.opacity = .22; h.scale.setScalar(2.4); }); }
const [juno, brakk] = await Promise.all(['juno', 'brakk'].map(n => makeActor(S, n))); scn.add(juno.root, brakk.root); juno.root.visible = brakk.root.visible = false; S.envFrom.copy(B2T(0, 6, 1.5)); S.makeEnv();
const key = new THREE.SpotLight(0xffc890, 40, 0, .6, .8, 2), rim = new THREE.SpotLight(0x7fa8ff, 30, 0, .7, .8, 2), fill = new THREE.PointLight(0xa890ff, 0, 12, 2), pop = new THREE.PointLight(0xffc060, 0, 9, 2); key.castShadow = true; key.shadow.mapSize.set(1536, 1536); key.shadow.bias = -.0005; key.shadow.normalBias = .012; key.shadow.camera.near = .3; key.shadow.camera.far = 14; scn.add(key, key.target, rim, rim.target, fill, pop);
const lit = (l, p, w, to) => { l.position.copy(B2T(...p)); l.intensity = w; if (l.target && to) l.target.position.copy(B2T(...to)); };
// ---------- crates to crash into
const crates = new THREE.Group(); { const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d'); for (let i = 0; i < 5; i++) { g.fillStyle = ['#8a5c34', '#9a6a3e', '#7c5230', '#93643a', '#85582f'][i]; g.fillRect(0, i * 51, 256, 49); g.strokeStyle = 'rgba(40,20,8,.35)'; for (let k = 0; k < 6; k++) { g.beginPath(); g.moveTo(0, i * 51 + 6 + k * 7); g.bezierCurveTo(80, i * 51 + k * 8, 160, i * 51 + 12 + k * 6, 256, i * 51 + 6 + k * 7); g.stroke(); } } g.fillStyle = '#5f3d20'; g.fillRect(0, 0, 26, 256); g.fillRect(230, 0, 26, 256); const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; const m = new THREE.MeshStandardMaterial({ map: tx, roughness: .8 }); for (const [x, y, z, s, r] of [[2.95, 6.9, 0, .62, .1], [3.0, 7.6, 0, .60, -.2], [2.98, 7.2, .61, .52, .35], [3.5, 7.2, 0, .55, .6]]) { const o = new THREE.Mesh(new THREE.BoxGeometry(s, s, s), m); o.position.copy(B2T(x, y, z + s / 2)); o.rotation.y = r; o.castShadow = o.receiveShadow = true; crates.add(o); } scn.add(crates); }
const bits = chips(scn, 60), fx = hitFx(S), impact = impactFrames(S);
// ---------- the exchange, in scene seconds
const Y = 7, L = -Math.PI / 2, R_ = Math.PI / 2, HIT = 2.05, CRASH = 2.62, wide = { L: [.75, .55, 0], R: [-.75, -.55, 0] }, lunge = { L: [.6, 1.0, 0], R: [-.6, -.60, 0] };
const guard = { shL: [-1.15, 0, .15], elL: [-.95, 0, 0], shR: [-.85, 0, -.15], elR: [-1.15, 0, 0], chest: [.08, .25, 0], head: [0, -.22, 0] };
const J = track([
  { t: 0, at: [-.62, Y], yaw: R_, hip: .05, feet: { L: [.55, .15, 0], R: [-.55, -.2, 0] }, pose: { shL: [.05, 0, .1], shR: [.08, 0, -.1], head: [-.10, 0, 0] } },
  { t: .95, at: [-.62, Y], yaw: R_, hip: .05, feet: 'keep', pose: { shL: [.05, 0, .1], shR: [.08, 0, -.1], head: [-.14, 0, .05] } },
  { t: 1.15, at: [-.62, Y], yaw: R_, hip: .13, feet: wide, pose: guard, ease: 'back' },
  { t: 1.52, at: [-.62, Y], yaw: R_, hip: .13, feet: 'keep', pose: guard },
  { t: 1.68, at: [-.50, Y], yaw: R_, hip: .36, rx: .42, feet: { L: [.75, 1.15, 0], R: [-.75, .15, 0] }, pose: { shL: [-.6, 0, .7], elL: [-1, 0, 0], shR: [.9, 0, -.35], elR: [-.6, 0, 0], chest: [.15, -.55, 0], head: [-.25, .35, .1] }, ease: 'out' },
  { t: 1.93, at: [-.42, Y], yaw: R_, hip: .40, rx: .46, feet: 'keep', pose: { shL: [-.7, 0, .8], elL: [-1, 0, 0], shR: [1.25, 0, -.3], elR: [-.5, 0, 0], chest: [.12, -.8, 0], head: [-.3, .55, .1] } },
  { t: HIT, at: [.22, Y], yaw: R_, z: .17, air: 1, hip: 0, rx: -.02, feet: { L: [.55, .15, .15], R: [-.55, -.7, .35] }, pose: { shL: [.7, 0, .5], elL: [-.7, 0, 0], shR: [-2.05, 0, .10], elR: [0, 0, 0], chest: [-.1, .75, 0], head: [-.35, -.5, 0] }, ease: 'in' },
  { t: HIT + .16, at: [.30, Y], yaw: R_, z: .30, air: 1, hip: 0, rx: -.12, feet: { L: [.5, .5, .1], R: [-.5, -.8, .25] }, pose: { shL: [.9, 0, .6], elL: [-.6, 0, 0], shR: [-2.85, 0, .1], elR: [0, 0, 0], chest: [-.18, .95, 0], head: [-.4, -.65, 0] }, ease: 'out' },
  { t: 2.40, at: [.30, Y], yaw: R_, z: 0, air: 0, hip: .16, rx: .08, feet: wide, pose: { shL: [.5, 0, .5], elL: [-.6, 0, 0], shR: [-1.3, 0, -.1], elR: [-.4, 0, 0], chest: [.05, .5, 0], head: [-.05, -.35, 0] }, ease: 'in' },
  { t: 3.5, at: [.18, Y], yaw: R_, hip: .10, feet: 'keep', pose: { shL: [.2, 0, .25], elL: [-.3, 0, 0], shR: [-.4, 0, -.2], elR: [-.3, 0, 0], chest: [.05, .2, 0], head: [0, -.15, 0] } },
  { t: 4.15, at: [.20, Y], yaw: -.80, hip: .03, feet: { L: [.55, .1, 0], R: [-.55, -.05, 0] }, pose: { shL: [.04, 0, .12], shR: [.02, 0, -.12], head: [.10, .12, 0] } },
  { t: 4.65, at: [.20, Y], yaw: -.80, hip: .03, feet: 'keep', pose: { shL: [.04, 0, .12], shR: [-2.0, 0, .55], elR: [-.75, 0, 0], chest: [-.03, .08, 0], head: [-.10, -.08, .10] }, ease: 'back' },
  { t: 5.3, at: [.20, Y], yaw: -.80, hip: .03, feet: 'keep', pose: { shL: [.04, 0, .12], shR: [-2.0, 0, .45], elR: [-.75, 0, 0], chest: [-.03, .06, 0], head: [-.08, -.10, .12] } }], juno.m.U);
const B = track([
  { t: 0, at: [1.75, Y], yaw: L, hip: .02, feet: { L: [.6, .1, 0], R: [-.6, -.1, 0] }, pose: { shL: [0, 0, .22], shR: [0, 0, -.22], head: [.12, 0, 0] } },
  { t: .75, at: [1.75, Y], yaw: L, hip: .04, feet: 'keep', pose: { shL: [-.5, 0, .3], elL: [-1.4, 0, 0], shR: [-.5, 0, -.3], elR: [-1.4, 0, 0], head: [.16, 0, .12] } },
  { t: 1.38, at: [1.82, Y], yaw: L, hip: .16, rx: -.12, feet: { L: [.6, .5, 0], R: [-.6, -.8, 0] }, pose: { shL: [-1.1, 0, .2], elL: [-.7, 0, 0], shR: [.95, 0, -.35], elR: [-1.2, 0, 0], chest: [0, -.65, 0], head: [.1, .5, 0] } },
  { t: 1.66, at: [.78, Y], yaw: L, hip: .22, rx: .22, feet: lunge, pose: { shL: [.7, 0, .4], elL: [-.8, 0, 0], shR: [-1.62, 0, .12], elR: [0, 0, 0], chest: [.05, .7, 0], head: [-.05, -.55, 0] }, ease: 'in' },
  { t: 1.95, at: [.70, Y], yaw: L, hip: .20, rx: .26, feet: 'keep', pose: { shL: [.8, 0, .5], elL: [-.8, 0, 0], shR: [-1.55, 0, .2], elR: [0, 0, 0], chest: [.05, .85, 0], head: [.05, -.6, 0] } },
  { t: HIT, at: [.60, Y], yaw: L, hip: .06, rx: -.20, feet: { L: [.6, .5, 0], R: [-.6, -.35, 0] }, pose: { shL: [.9, 0, .5], elL: [-.5, 0, 0], shR: [.7, 0, -.5], elR: [-.5, 0, 0], chest: [-.18, .1, 0], head: [-.55, 0, 0] } },
  { t: HIT + .10, at: [.74, Y], yaw: L, z: .22, rx: -.55, air: 1, feet: { L: [.6, .25, .1], R: [-.6, .0, 0] }, pose: { shL: [-.8, 0, 1.0], shR: [-.9, 0, -1.0], chest: [-.3, 0, 0], head: [-.75, 0, 0] }, ease: 'out' },
  { t: CRASH, at: [1.95, Y], yaw: L, z: .55, arc: .45, rx: -1.35, air: 1, feet: { L: [.6, .9, .7], R: [-.6, .5, .3] }, pose: { shL: [-1.7, 0, .7], shR: [-1.9, 0, -.6], chest: [.3, 0, 0], spine: [.3, 0, 0], head: [.4, 0, 0] }, ease: 'lin' },
  { t: CRASH + .30, at: [2.15, Y], yaw: L, z: .14, rx: -1.42, air: 1, feet: { L: [.75, .25, .1], R: [-.7, .6, .5] }, pose: { shL: [-.6, 0, 1.3], shR: [-.4, 0, -1.4], chest: [.1, 0, 0], head: [.25, .3, .2] }, ease: 'in' },
  { t: 9, at: [2.15, Y], yaw: L, z: .14, rx: -1.42, air: 1, feet: { L: [.75, .25, .05], R: [-.7, .5, .4] }, pose: { shL: [-.6, 0, 1.35], shR: [-.4, 0, -1.45], chest: [.1, 0, 0], head: [.25, .35, .22] } }], brakk.m.U);
// ---------- film time -> scene time: normal, slow while the fist passes, freeze on the hit, slow, normal
const T_ = clock([[0, 1], [1.62, .20], [2.52, 1], [2.77, 0], [2.85, .14], [3.25, 1]]), HF = 2.77, CF = 3.25 + CRASH - T_(3.25);
window.INFO = { hit: T_(HF), crash: CF };
const cam = (p, l, lens, foc, ap = .004) => { const a = .006; S.cam(p[0] + n1(TT, 1) * a, p[1] + n1(TT, 5) * a, p[2] + n1(TT, 9) * a, ...l, lens); S.lampsNear(B2T(...l)); S.focus = foc || null; S.aperture = foc ? ap : 0; }, m3 = (a, b, k) => a.map((v, i) => mix(v, b[i], k)); let TT = 0;
const SHOTS = [
  [0, t => { cam([-1.75 + t * .10, 5.45, .42], [.55, 7.05, .98], 27, brakk.headPos(), .003); return 9; }],
  [.92, t => { const k = t - .92; cam([.72 - k * .10, 6.62, 1.12], [1.80, 7.02, 1.42], 46 + k * 6, brakk.headPos(), .010); return -8; }],
  [1.42, t => { const k = t - 1.42; cam([.18 + k * .12, 3.85 + k * .22, .34], [.50 + .02 * k, 7, .98], 31, juno.headPos(), .002); return -5; }],
  [2.40, t => { const k = t - 2.40; cam([.72, 4.45 - .15 * k, .30], [.58, 7, 1.08], 29, juno.headPos(), .002); return 9; }],
  [3.25, t => { const bx = brakk.B.chest.getWorldPosition(new V3()).x, k = ss(CF, CF + .9, t); cam([mix(.9, bx, .7), 3.45 + .1 * k, .62], [bx - .22, 7, .95 - .1 * k], 29, null); return -6 * (1 - k); }],
  [CF + .95, t => { const k = t - CF - .95; cam([-1.45 + .05 * k, 5.95, .66], [.50, 6.93, .98], 37, juno.headPos(), .006); return 4; }]];
window.frame = t => { TT = t; const s = T_(t), i = Math.max(0, SHOTS.findLastIndex(x => t >= x[0])), bu = t - CF; act(juno, J(s)); act(brakk, B(s)); if (s < .95) for (const a of [juno, brakk]) a.rot('chest', .02 * Math.sin(t * 5 + a.m.U * 9), 0, 0);
  if (window.DRY) return [...[juno, brakk].flatMap(a => ['L', 'R'].map(k => { const w = a.B['an' + k].getWorldPosition(new V3()); return [1, w.x, w.y, w.z, a.st[k] ? 1 : 0]; })), [0], [0]];
  if (s > 3.2) juno.rot('chest', .05 * Math.sin((s - 3.2) * 5.5) * (1 - ss(4.2, 5, s)), 0, 0); juno.sway.set(-.012 * n1(s * 1.4, 2) - .05 * bump(s, HIT + .02, .12), .02 * bump(s, HIT + .1, .15), .012 * n1(s, 4));
  // faces
  const jf = s < 1.1 ? { smile: .35, lid: .82, low: .2, brow: .1 } : s < 1.5 ? { ...MOODS.brave } : s < 1.92 ? { inner: .2, brow: .7, lid: 1.25, open: .12, wide: -.3 } : s < 3 ? { frown: .8, open: .5, wide: .7, lid: .95 } : blendMood({ frown: .3, lid: .9, open: .15 }, { smile: 1, open: .25, wide: .6, low: .42, lid: .92, brow: .4 }, ss(4.3, 4.6, s));
  emote(juno, t, jf, null, { look: s < 1.1 ? [.1, .15] : [0, .1], noBlink: s < 4.8 && s > .9 }); emote(brakk, t, s < 1.3 ? { frown: 2.3, brow: -.35, tilt: -.7, lid: .82, low: .32, smile: -.45, press: .4 } : s < HIT ? { frown: 2, tilt: -.5, open: .45, wide: .6, lid: 1 } : s < CRASH ? { inner: .7, brow: .9, open: .5, lid: 1.35 } : { lid: .08, open: .12, inner: .4 }, null, { look: [0, -.15], noBlink: true });
  const tl = SHOTS[i][1](t); shake(S, t, [[HF, .075], [CF, .11], [1.62, .02]], tl);
  const c = i === 1 ? [1.8, 7, 1.4] : i === 4 ? [mix(.9, 2.4, ss(3.25, CF, t)), 7, .9] : i === 5 ? [.1, 7, 1.05] : [.45, 7, 1]; lit(key, [c[0] - 2.2, 7 - 3.0, c[2] + 1.9], 46, c); lit(rim, [c[0] + 2.0, 7 + 2.6, c[2] + 1.6], 70, c); lit(fill, [c[0] + 1.6, 7 - 2.4, .4], 5.5); S.L.moon.target.position.copy(B2T(...c)); S.L.moon.position.copy(B2T(c[0] - 12, 29, 18)); S.L.moon.intensity = 1.6;
  const u = s - HIT, w = Math.max(0, t - HF - .066), P = new V3(...[.66, 1.27, -Y]), sm = 1; pop.position.copy(P); pop.intensity = w > 0 ? 60 * Math.exp(-9 * w) : 0;
  const feet = []; for (const a of [juno, brakk]) for (const f of ['L', 'R']) { const p = a.B['an' + f].getWorldPosition(new V3()); feet.push(new THREE.Vector4(p.x, p.y - .34 * a.m.U, p.z, .85 * a.m.U)); } S.U.uBlob.value.forEach((v, k) => feet[k] ? v.copy(feet[k]) : v.set(0, -99, 0, .1));
  fx.begin(); if (s < HIT + .5 && t >= HF) { fx.burst(w * .55 + .02, P, { col: [4, 1.9, .35], col2: [.3, 2.6, 2.2], r: 1.0, dir: new V3(.5, .7, 0), n: 44, seed: 3, life: .36 }); fx.smoke(w * .8, B2T(-.1, Y, .02), { r: .9, n: 16, size: .20, seed: 4, a: .5, col: [.20, .19, .27] }); }
  fx.smoke(s - 1.60, B2T(.95, Y, .02), { r: .7, n: 14, size: .16, seed: 8, a: .4, col: [.20, .19, .27] }); fx.dash((s - 1.47) / .22, B2T(2.0, Y, 1.0), B2T(.3, Y, 1.0), { w: .7, n: 14 }); fx.dash((s - HIT - .02) / .5, B2T(.7, Y, 1.1), B2T(2.8, Y, 1.1), { w: .8, n: 16, col: [2.2, 1.2, .4], seed: 4 });
  crates.visible = bu < 0; bits.at(bu, B2T(2.9, Y, .55), 0, 1.5); if (bu >= 0) { fx.burst(bu, B2T(2.75, Y - .25, .6), { col: [3.2, 2.4, 1.4], col2: [2.2, 1.6, 1], r: 1.15, n: 30, seed: 11, life: .3 }); fx.smoke(bu, B2T(2.85, Y - .1, .1), { r: 1.35, n: 44, size: .44, seed: 6, a: .62, life: 2.6, up: .5, col: [.36, .29, .25] }); fx.smoke(bu, B2T(2.85, Y, .5), { r: .8, n: 16, size: .5, seed: 9, a: .5, life: 2.2, ring: false, up: .8, col: [.40, .32, .27] }); } fx.end();
  for (const a of [juno, brakk]) a.hair.userData.lod = S.camera.position.distanceTo(a.root.position) > 2.6 ? .6 : 1;
  const f = t - HF; if (f >= -1e-6 && f < .0665) impact({ actors: [[brakk, '#8a8078'], [juno, '#0a0a0c']], at: P, star: '#f2b21c', seed: 5, inv: f >= .0332 }); else S.render(t); return S.R.domElement.toDataURL('image/jpeg', .94); };
window.CUTS = SHOTS.map(s => s[0]); window.READY = true;

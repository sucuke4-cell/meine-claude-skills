// film_rt/fight_moves.js - fight poses as words, so that a fight is written like a list (skill wordless-action-film).
// key(t, 'hookR', { at:[x,y], yaw, ...own changes }) gives one key for track() in action_kit.js. Right hand moves; mirror(name) with an L at the end is made automatically.
// feet = [side, front, up] in units. sh x: -1.57 arm straight forward, -3 over the head, + backwards. el x: - bent. chest y: + right shoulder forward.
const F0 = { L: [.65, .45, 0], R: [-.65, -.45, 0] };
export const POSE = {
  idle: { hip: .03, feet: { L: [.55, .08, 0], R: [-.55, -.08, 0] }, pose: { shL: [.04, 0, .10], shR: [.04, 0, -.10] } },
  guard: { hip: .12, rx: .06, feet: F0, pose: { shL: [-1.05, 0, .10], elL: [-1.05, 0, 0], shR: [-.75, 0, -.10], elR: [-1.35, 0, 0], chest: [.06, -.30, 0], head: [.02, .25, 0] } },
  windR: { hip: .16, rx: -.06, feet: { L: [.65, .60, 0], R: [-.65, -.45, 0] }, pose: { shL: [-1.2, 0, .15], elL: [-.7, 0, 0], shR: [.85, 0, -.45], elR: [-1.5, 0, 0], chest: [-.02, -.75, 0], head: [.04, .6, 0] } },
  jabR: { hip: .17, rx: .20, feet: { L: [.60, .70, 0], R: [-.60, -.55, 0] }, pose: { shL: [.45, 0, .30], elL: [-1.5, 0, 0], shR: [-1.62, 0, .16], elR: [0, 0, 0], chest: [.08, .75, 0], head: [-.05, -.6, 0] } },
  hookR: { hip: .20, rx: .12, rz: .08, feet: { L: [.75, .65, 0], R: [-.70, -.35, 0] }, pose: { shL: [.7, 0, .5], elL: [-1, 0, 0], shR: [-1.55, .55, -.10], elR: [-.55, 0, 0], chest: [.10, 1.0, .05], head: [0, -.7, 0] } },
  gutR: { hip: .30, rx: .28, feet: { L: [.70, .75, 0], R: [-.60, -.30, 0] }, pose: { shL: [-.9, 0, .3], elL: [-1.5, 0, 0], shR: [-1.15, 0, .15], elR: [-.25, 0, 0], chest: [.12, .7, 0], head: [-.25, -.55, 0] } },
  upperR: { hip: 0, rx: -.08, feet: { L: [.55, .20, .05], R: [-.55, -.45, .10] }, pose: { shL: [.7, 0, .5], elL: [-.7, 0, 0], shR: [-2.4, 0, .10], elR: [-.1, 0, 0], chest: [-.14, .8, 0], head: [-.35, -.5, 0] } },
  hammer: { hip: .26, rx: .40, feet: { L: [.75, .75, 0], R: [-.75, -.30, 0] }, pose: { shL: [-1.35, 0, -.25], elL: [-.1, 0, 0], shR: [-1.35, 0, .25], elR: [-.1, 0, 0], chest: [.25, 0, 0], head: [-.3, 0, 0] } },
  raise: { hip: .06, rx: -.22, feet: { L: [.75, .45, 0], R: [-.75, -.40, 0] }, pose: { shL: [-2.9, 0, -.12], elL: [-.5, 0, 0], shR: [-2.9, 0, .12], elR: [-.5, 0, 0], chest: [-.22, 0, 0], head: [.20, 0, 0] } },
  block: { hip: .24, rx: -.04, feet: { L: [.75, .55, 0], R: [-.75, -.50, 0] }, pose: { shL: [-1.55, 0, -.42], elL: [-1.35, 0, 0], shR: [-1.55, 0, .42], elR: [-1.35, 0, 0], chest: [.10, 0, 0], head: [.22, 0, 0] } },
  duck: { hip: .38, rx: .34, feet: { L: [.80, .75, 0], R: [-.75, -.05, 0] }, pose: { shL: [-.7, 0, .6], elL: [-1.1, 0, 0], shR: [.6, 0, -.4], elR: [-.9, 0, 0], chest: [.16, -.5, 0], head: [-.35, .4, .08] } },
  lean: { hip: .16, rx: -.42, feet: { L: [.70, .60, 0], R: [-.70, -.35, 0] }, pose: { shL: [-.3, 0, .6], elL: [-.9, 0, 0], shR: [-.1, 0, -.7], elR: [-.9, 0, 0], chest: [-.18, .2, 0], head: [-.2, 0, 0] } },
  frontkickR: { hip: .05, rx: -.34, feet: { L: [.45, -.05, 0], R: [-.40, 1.42, 1.55] }, pitch: { R: -1.25 }, pose: { shL: [-.6, 0, .5], elL: [-1.2, 0, 0], shR: [.6, 0, -.6], elR: [-.8, 0, 0], chest: [.10, .15, 0], head: [.25, 0, 0] } },
  chamberR: { hip: .10, rx: -.08, feet: { L: [.45, 0, 0], R: [-.45, .55, 1.15] }, pitch: { R: .1 }, pose: { shL: [-1, 0, .3], elL: [-1.2, 0, 0], shR: [-.6, 0, -.4], elR: [-1.2, 0, 0], chest: [.12, -.2, 0], head: [.05, .15, 0] } },
  run1: { hip: .10, rx: .32, feet: { L: [.45, .95, .10], R: [-.45, -.95, .55] }, pitch: { R: .9 }, pose: { shL: [.8, 0, .2], elL: [-1.2, 0, 0], shR: [-1, 0, -.1], elR: [-1.3, 0, 0], chest: [.05, .35, 0], head: [-.25, -.2, 0] } },
  run2: { hip: .10, rx: .32, feet: { L: [.45, -.95, .55], R: [-.45, .95, .10] }, pitch: { L: .9 }, pose: { shR: [.8, 0, -.2], elR: [-1.2, 0, 0], shL: [-1, 0, .1], elL: [-1.3, 0, 0], chest: [.05, -.35, 0], head: [-.25, .2, 0] } },
  recoil: { hip: .12, rx: -.22, feet: { L: [.70, .45, 0], R: [-.70, -.70, 0] }, pose: { shL: [.2, 0, .8], elL: [-.6, 0, 0], shR: [.3, 0, -.9], elR: [-.6, 0, 0], chest: [-.25, -.35, 0], head: [-.55, -.45, 0] } },
  fold: { hip: .22, rx: .42, feet: { L: [.65, .55, 0], R: [-.65, -.25, 0] }, pose: { shL: [-1.1, 0, .1], elL: [-1.0, 0, 0], shR: [-1.1, 0, -.1], elR: [-1.0, 0, 0], chest: [.45, 0, 0], head: [-.15, 0, 0] } },
  fly: { hip: 0, z: .45, rx: -.95, air: 1, feet: { L: [.6, .7, .45], R: [-.6, .35, .15] }, pose: { shL: [-1.5, 0, .8], elL: [-.2, 0, 0], shR: [-1.7, 0, -.7], elR: [-.2, 0, 0], chest: [.30, 0, 0], spine: [.25, 0, 0], head: [.35, 0, 0] } },
  lying: { hip: 0, z: .14, rx: -1.45, air: 1, feet: { L: [.75, .10, .05], R: [-.70, .45, .35] }, pose: { shL: [-.5, 0, 1.3], shR: [-.3, 0, -1.4], chest: [.08, 0, 0], head: [.20, .3, .2] } },
  tuck: { hip: 0, z: .55, spin: 3.6, rx: 0, air: 1, feet: { L: [.5, .75, 1.0], R: [-.5, .75, 1.0] }, pose: { shL: [-1.2, 0, .1], elL: [-1.2, 0, 0], shR: [-1.2, 0, -.1], elR: [-1.2, 0, 0], chest: [.35, 0, 0], head: [.35, 0, 0] } },
  land: { hip: .42, rx: .34, feet: { L: [.85, .55, 0], R: [-.85, -.05, 0] }, pose: { shL: [-.9, 0, .5], elL: [-.3, 0, 0], shR: [.9, 0, -.6], elR: [-.2, 0, 0], chest: [.20, 0, 0], head: [-.40, 0, 0] } },
  kneel: { hip: .46, rx: .22, feet: { L: [.55, .75, 0], R: [-.55, -.55, 0] }, pitch: { R: .9 }, pose: { shL: [-.75, 0, .1], elL: [-.5, 0, 0], shR: [-.25, 0, -.25], elR: [-.1, 0, 0], chest: [.30, 0, 0], head: [.35, 0, 0] } },
  hero: { hip: .08, rx: -.02, feet: { L: [.75, .25, 0], R: [-.75, -.30, 0] }, pose: { shL: [.18, 0, .30], elL: [-.25, 0, 0], shR: [.10, 0, -.32], elR: [-.25, 0, 0], chest: [-.08, 0, 0], head: [.06, 0, 0] } } };
const sw = o => { const r = {}; for (const k in o) { const n = k.endsWith('L') ? k.slice(0, -1) + 'R' : k.endsWith('R') ? k.slice(0, -1) + 'L' : k, v = o[k]; r[n] = [v[0], -(v[1] || 0), -(v[2] || 0)]; } return r; }, ft = f => ({ L: [-f.R[0], f.R[1], f.R[2]], R: [-f.L[0], f.L[1], f.L[2]] });
for (const n of Object.keys(POSE)) if (/R$/.test(n)) { const p = POSE[n]; POSE[n.slice(0, -1) + 'L'] = { ...p, rz: -(p.rz || 0), feet: ft(p.feet), pose: sw(p.pose), ...(p.pitch ? { pitch: { L: p.pitch.R, R: p.pitch.L } } : {}) }; }
export const key = (t, name, o = {}) => { const p = POSE[name]; if (!p) throw Error('no pose ' + name); return { t, z: 0, rx: 0, rz: 0, air: 0, spin: 0, pitch: {}, ...p, ...o, pose: { ...p.pose, ...(o.pose || {}) } }; };

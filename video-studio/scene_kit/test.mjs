// node test.mjs [python]   tests clock.js and compares every number with clock.py
import { execFileSync } from 'node:child_process'; import * as C from './clock.js'; import { fromJson } from './check.mjs';
let bad = 0; const ok = (n, v, i = '') => { if (!v) bad++; console.log(v ? 'ok   ' : 'FAIL ', n, v ? '' : i); };
const v = u => ({ pos: [0, -4 + u, 1.5], at: [0, 0, 1] }), sub = () => [0, 0, 1], mk = x => new C.Scene({ name: 't', length: 2, shots: [{ name: 'a', from: 0, to: 2, view: v }], ...x }), finds = (x, w, o) => mk(x).check(o).some(l => l.text.includes(w));
ok('clean scene has no findings', mk().check().length === 0, JSON.stringify(mk().check()));
ok('gap', finds({ shots: [{ name: 'a', from: 0, to: 1, view: v }, { name: 'b', from: 1.2, to: 2, view: v }] }, 'gap'));
ok('overlap', finds({ shots: [{ name: 'a', from: 0, to: 1.2, view: v }, { name: 'b', from: 1, to: 2, view: v }] }, 'overlaps'));
ok('jerk', finds({ shots: [{ name: 'a', from: 0, to: 2, view: u => ({ pos: [0, u > .5 ? -3 : -4, 1], at: [0, 0, 1] }) }] }, 'jerks'));
ok('weak cut', finds({ shots: [{ name: 'a', from: 0, to: 1, view: v, subject: sub }, { name: 'b', from: 1, to: 2, view: v, subject: sub }] }, 'like a mistake'));
ok('a size change is no weak cut', !finds({ shots: [{ name: 'a', from: 0, to: 1, view: v, subject: sub }, { name: 'b', from: 1, to: 2, view: () => ({ pos: [0, -1.2, 1.2], at: [0, 0, 1] }), subject: sub }] }, 'like a mistake'));
ok('lost subject', finds({ shots: [{ name: 'a', from: 0, to: 2, view: v, subject: () => [9, 0, 1] }] }, 'leaves the picture'));
ok('broken flow', finds({ shots: [{ name: 'a', from: 0, to: 1, view: v, flows: true }, { name: 'b', from: 1, to: 2, view: () => ({ pos: [5, 5, 5], at: [0, 0, 0] }) }] }, 'meant to flow'));
ok('flashing', finds({ flashes: [0, .2, .4, .6].map(at => ({ at, len: .1, power: 1 })) }, 'flashes'));
ok('light jump', finds({ looks: [{ at: 0, fade: 1, look: {} }, { at: .5, fade: 1, look: {} }] }, 'light mood'));
ok('hit without sound', finds({ kicks: [{ at: 1, power: 1, half: .1 }] }, 'without a sound') && !finds({ kicks: [{ at: 1, power: 1, half: .1 }], cues: [{ at: 1.01, sound: 'x' }] }, 'without a sound'));
ok('slow motion loses the right time', Math.abs(mk({ tempo: [{ from: .5, to: 1.5, speed: 0, ease: 0 }] }).world(2) - 1) < .01);
ok('thrown lands and stays', C.thrown([0, 0, 2], [1, 0, 3], 9)[2] === 0 && Math.abs(C.thrown([0, 0, 2], [1, 0, 3], 9)[0] - C.thrown([0, 0, 2], [1, 0, 3], 5)[0]) < 1e-9);
ok('spiral ends in the middle', Math.hypot(...C.spiral([3, 1, 2], [0, 0, 0], 1)) < 1e-9);
ok('steps: four jumps', C.steps(0, [1, 2, 3, 4]) === 0 && C.steps(2.5, [1, 2, 3, 4]) === .5 && C.steps(9, [1, 2, 3, 4]) === 1);
const spec = k => ({ name: 'x', length: 4, kicks: [{ at: 1, power: .9, half: .2 }], rumbles: [{ [k]: 0, to: 3, power: .4 }], flashes: [{ at: 1, len: .4, power: .7 }], blacks: [{ [k]: .8, to: 1 }], tempo: [{ [k]: 1, to: 2.5, speed: .2, ease: .3 }], looks: [{ at: 0, fade: 1, look: { a: 1, c: [1, 0, 0] } }, { at: 1.2, fade: 1, look: { a: 3, c: [0, 1, 0], d: 5 } }] });
const js = new C.Scene({ ...spec('from'), shots: [{ name: 'a', from: 0, to: 4, view: v }] }), flat = x => typeof x === 'number' ? [x] : typeof x === 'boolean' ? [+x] : typeof x === 'object' ? Object.keys(x).sort().flatMap(k => flat(x[k])) : [];
const T = [0, .37, .9, 1.01, 1.4, 2.2, 3.9], py = `import json,sys;sys.path.insert(0,${JSON.stringify(import.meta.dirname)});import clock as C
S=C.Scene(**json.loads(${JSON.stringify(JSON.stringify(spec('from_')))}),shots=[dict(name='a',from_=0,to=4,view=lambda u,t:dict(pos=[0,-4+u,1.5],at=[0,0,1]))]);S.to_json('/dev/null')
print(json.dumps([[S.at(t) for t in ${JSON.stringify(T)}],[C.over(.4),C.hash(3,4),C.thrown([0,0,2],[1,2,3],.8),C.spiral([3,1,2],[0,0,0],.6),C.steps(1.05,[1,2])]]))`;
const P = JSON.parse(execFileSync(process.argv[2] ?? 'python3', ['-B', '-c', py])), A = flat(T.map(t => js.at(t))), B = flat(P[0]), D = Math.max(...A.map((x, i) => Math.abs(x - B[i])));
ok(`Python and JavaScript agree (${A.length} numbers)`, A.length === B.length && D < 1e-6, D);
const e = flat([C.over(.4), C.hash(3, 4), C.thrown([0, 0, 2], [1, 2, 3], .8), C.spiral([3, 1, 2], [0, 0, 0], .6), C.steps(1.05, [1, 2])]); ok('curves agree', flat(P[1]).every((x, i) => Math.abs(x - e[i]) < 1e-6));
console.log(bad ? `${bad} FAILED` : 'ALL PASS'); process.exit(bad ? 1 : 0);

//CAMERA [21, 7, -9]
//HAND [[0,1.5,3,-1]]
// own block figure breathes at a stone block 24 studs away; lean back, thrust, hold, let go
const { key } = K, side = key(t, [[0, 0], [.7, .1], [3.4, .35]]); K.cam([17 - side * 5, 5.6, -10 + side * 2], [0, 2.9, -11.5], 62, 0, key(t, [[.69, 0], [.72, .16], [2.1, .07], [2.4, 0]]), t);
K.post({ bloom: .28, sat: 1.05, con: 1.04, vig: .2 });
K.env(DAY ? { top: '#4f9be8', bottom: '#bfe0f6', horizon: '#dcefff', hb: 1, hw: 9, sun: [.6, .75, .2], sunc: '#fff4e0', sunb: 1.1, amb: '#a9c4e6', ab: .75, lamp: K.LAMP, fog: '#cfe6f8', fogk: .5, fogs: 160, floor: { c: '#a9aeb8', tex: 'tiles', scale: 1 / 22, b: .95 } } : { top: '#0b1024', bottom: '#2a3458', horizon: '#3d4a76', hb: .5, hw: 9, sun: [.6, .75, .2], sunc: '#cfd8ff', sunb: .45, amb: '#8aa0d8', ab: .4, lamp: K.LAMP, fog: '#2a3458', fogk: .7, fogs: 120, floor: { c: '#5d6884', tex: 'tiles', scale: 1 / 22, b: .6 } });
const po = K.pose(t, [[0, { torso: [2, 0, 0], ra: [0, 0, -6], la: [0, 0, 6] }], [.55, { y: -.15, torso: [-20, 0, 0], head: [-14, 0, 0], ra: [34, 0, -26], la: [34, 0, 26], rl: [-16, 0, -4], ll: [20, 0, 4] }, 'io'], [.74, { y: -.35, torso: [24, 0, 0], head: [-12, 0, 0], ra: [58, 0, -22], la: [58, 0, 22], rl: [-40, 0, -5], ll: [32, 0, 5] }, 'in'], [2.1, { y: -.35, torso: [20, 0, 0], head: [-10, 0, 0], ra: [52, 0, -20], la: [52, 0, 20], rl: [-38, 0, -5], ll: [30, 0, 5] }], [2.9, { torso: [3, 0, 0], ra: [0, 0, -6], la: [0, 0, 6] }]]);
K.rig('hero', po, { p: [0, 0, 0], ry: 180, torso: { c: '#2b3350' }, ra: { c: '#d9b28c' }, la: { c: '#d9b28c' }, rl: { c: '#1c2238' }, ll: { c: '#1c2238' }, head: { c: '#d9b28c' } });
K.solid('eyL', 'ball', { p: [0, -50, 0], s: [.1, .1, .1], c: '#111' }); K.solid('rock', 'rbox', { p: [0, 1.6, -27.5], s: [6, 3.4, 3], r: [0, 8, 0], c: '#6a7086' });

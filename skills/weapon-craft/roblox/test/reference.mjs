// The movement of the film (examples/moonmoth_live/moth.js) as numbers: node reference.bundle.js SKELETON.json OUT.json
import fs from "node:fs"; import * as T from "three"; import { Moth, stroke } from "../../examples/moonmoth_live/moth.js";
const J = JSON.parse(fs.readFileSync(process.argv[2])), root = new T.Group(), w = new T.Object3D(); w.name = "Weapon"; root.add(w); const B = {};
for (const [n, , t, q] of J) { const b = B[n] = new T.Bone(); b.name = n; b.position.set(...t); b.quaternion.set(...q); } for (const [n, p] of J) (B[p] ?? w).add(B[n]);
for (const n of ["Blade", "Orb", "WingUp", "WingLow", "TailUp", "TailLow", ...[1, 2, 3, 4, 5, 6, 7].map((i) => "Moon" + i)]) { const m = new T.Mesh(new T.BufferGeometry(), new T.MeshStandardMaterial()); m.name = n; w.add(m); }
const m = new Moth(root), out = [], D = Math.PI / 180; const flap = (t) => (18 + 30 * Math.min(1, t) * stroke(t * 1.55).open - 20 * (t > 2 && t < 2.6)) * D;
for (let i = 1; i <= 480; i++) { const t = i / 120; w.position.set(1.2 * Math.sin(t * 2.1), .8 * Math.sin(t * 3), .5 * t); w.quaternion.setFromEuler(new T.Euler(.5 * Math.sin(t * 2.7), .8 * Math.sin(t * 1.9), t > 2 ? 2.6 * Math.min(1, (t - 2) * 3) : 0)); root.updateMatrixWorld(true);
  m.step(1 / 120, { flap: flap(t), ant: .2 + .1 * Math.sin(t * 3), wind: new T.Vector3(.25 * Math.sin(t * .8), 0, 0) });
  if (i % 8 === 0) out.push({ pose: [...w.position.toArray(), ...w.quaternion.toArray()], bones: J.map(([n]) => { const o = B[n]; return [...o.localToWorld(new T.Vector3(0, m.b[n].len, 0)).toArray(), ...o.getWorldPosition(new T.Vector3()).toArray()]; }) }); }
const poses = []; for (let i = 1; i <= 480; i++) { const t = i / 120; w.position.set(1.2 * Math.sin(t * 2.1), .8 * Math.sin(t * 3), .5 * t); w.quaternion.setFromEuler(new T.Euler(.5 * Math.sin(t * 2.7), .8 * Math.sin(t * 1.9), t > 2 ? 2.6 * Math.min(1, (t - 2) * 3) : 0)); poses.push([...w.position.toArray(), ...w.quaternion.toArray(), flap(t), .2 + .1 * Math.sin(t * 3), .25 * Math.sin(t * .8)]); }
fs.writeFileSync(process.argv[3], JSON.stringify({ names: J.map((x) => x[0]), len: J.map(([n]) => m.b[n].len), out, poses }));

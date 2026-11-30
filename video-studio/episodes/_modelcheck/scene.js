// model-check stage: loads model.json { kit, fn, opts, update } and shows the model on a neutral floor (driven by shared/model_check.mjs)
const TL = await (await fetch('./timeline.json')).json(); const M = await (await fetch('./model.json?' + Date.now())).json();
import * as THREE from 'three';
import { v3, makeSky } from '../../shared/world_kit.js';
import { setupStage, storyTools } from '../../shared/story_kit.js';
const stage = await setupStage(TL); const { scene } = stage; const sky = makeSky(0x8a9ab0, 0xe8ecf0, 2600); scene.add(sky); stage.sky = sky;
const fl = new THREE.Mesh(new THREE.PlaneGeometry(200, 200), new THREE.MeshStandardMaterial({ color: 0x9a9a94 })); fl.rotation.x = -Math.PI / 2; scene.add(fl);
const grid = new THREE.GridHelper(40, 40, 0x5a5a5a, 0x7a7a7a); grid.position.y = 0.002; scene.add(grid);
const kit = await import('../../shared/' + M.kit); const model = kit[M.fn](M.opts || {}); scene.add(model);
if (M.update && model.userData.update) model.userData.update(...M.update.map(a => Array.isArray(a) ? v3(...a) : a));
model.updateMatrixWorld(true);
// automatic checks: size, feet on the ground, NaN, floating parts (a mesh that touches no other mesh)
const meshes = []; model.traverse(o => { if (o.isMesh && o.visible) meshes.push(o); }); const B = new THREE.Box3().setFromObject(model);
const boxes = meshes.map(m => new THREE.Box3().setFromObject(m)); const floating = [];
boxes.forEach((b, i) => { if (b.isEmpty()) return; const e = b.clone().expandByScalar(0.03); if (!boxes.some((c, j) => j !== i && !c.isEmpty() && e.intersectsBox(c))) floating.push(meshes[i].name || meshes[i].geometry.type); });
let nan = 0; meshes.forEach(m => { const a = m.geometry.attributes.position.array; for (let i = 0; i < a.length; i += 97) if (!Number.isFinite(a[i])) { nan++; break; } });
const size = B.getSize(new THREE.Vector3()); window.__report = { meshes: meshes.length, height: +size.y.toFixed(2), width: +size.x.toFixed(2), length: +size.z.toFixed(2), minY: +B.min.y.toFixed(3), floating: floating.slice(0, 12), floatingCount: floating.length, nan };
const T = storyTools(stage, TL, {}); const c = B.getCenter(new THREE.Vector3()), R = Math.max(size.x, size.y, size.z);
// t 0..3 = front, 3/4, side, back
window.renderAt = function (t) { T.begin(t); const a = [0, 0.8, Math.PI / 2, Math.PI][Math.round(t)] ?? 0, d = R * 2.1 + 1;
  return T.finish(t, { cam: c.clone().add(v3(Math.sin(a) * d, R * 0.35, Math.cos(a) * d)), look: c, fov: 45, raw: true }, { mood: 'bright' }); };
window.__scene = scene; window.DURATION = 4; window.READY = true;

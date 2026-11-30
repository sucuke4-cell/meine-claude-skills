const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { v3, makeSky } from '../../shared/world_kit.js';
import { dragon } from '../../shared/creature_kit.js';
import { setupStage, storyTools } from '../../shared/story_kit.js';
const stage = await setupStage(TL); const { scene } = stage; const sky = makeSky(0x4a9ef0, 0xfff0dc, 2600); scene.add(sky); stage.sky = sky;
const fl = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), new THREE.MeshStandardMaterial({ color: 0x88aa66 })); fl.rotation.x = -Math.PI / 2; scene.add(fl);
const g = dragon({ scale: 1.0, seed: 5, color: 0xd8742a, belly: 0xf4d890, eyes: 0x2a8a4a, wingSpan: 2.6 }); scene.add(g);
const H = g.userData.head; const ax = (c, p) => { const m = new THREE.Mesh(new THREE.SphereGeometry(0.08), new THREE.MeshBasicMaterial({ color: c })); m.position.copy(p); H.add(m); };
ax(0xff0000, v3(0, 1.0, 0)); ax(0x00ff00, v3(0, 0, 0.6)); ax(0x0000ff, v3(0.6, 0, 0));   // red = local +y, green = +z, blue = +x
const T = storyTools(stage, TL, {});
const mk = (c, k) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.1, 16), new THREE.MeshBasicMaterial({ color: c })); m.userData.k = k; H.add(m); return m; };
const discs = [mk(0xff0000, 0.0), mk(0x00ff00, 0.25), mk(0x0000ff, 0.5)];
const NJ = []; { let j = H.parent; for (let i = 0; i < 5; i++) { NJ.unshift(j); j = j.parent; } }
const VAR = [[0.1, -0.05, -0.12, -0.15, -0.2, 1.9], [0.1, -0.05, -0.12, -0.15, -0.2, 1.9], [0.1, -0.05, -0.12, -0.15, -0.2, 1.9]];
window.renderAt = function (t) { T.begin(t); g.userData.update(0, v3(0, 0, 0), 0); const vv = VAR[Math.floor(t / 10 * 3) % 3]; NJ.forEach((j, i) => j.rotation.x = vv[i]); H.rotation.x = vv[5]; g.updateMatrixWorld(true);
  const up = v3(0, 1, 0).applyQuaternion(H.getWorldQuaternion(new THREE.Quaternion()).invert()); const q = new THREE.Quaternion().setFromUnitVectors(v3(0, 1, 0), up); discs.forEach(d => { d.position.copy(up).multiplyScalar(d.userData.k); d.quaternion.copy(q); }); const a = (t % (10/3)) * 0.47; // t=0: side from +x, t=2: front, ...
  const C = { cam: v3(Math.sin(1.57 - a * 0.98) * 5, 4.6, Math.cos(1.57 - a * 0.98) * 5), look: v3(0, 3.6, 1.6), fov: 45, raw: true }; return T.finish(t, C, { mood: 'bright' }); };
window.__scene = scene; window.DURATION = 10; window.READY = true;

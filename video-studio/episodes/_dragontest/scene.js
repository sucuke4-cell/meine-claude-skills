const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { v3, makeSky } from '../../shared/world_kit.js';
import { cuteDragon } from '../../shared/creature_kit.js';
import { setupStage, storyTools } from '../../shared/story_kit.js';
const stage = await setupStage(TL); const { scene } = stage; const sky = makeSky(0xf4f4f4, 0xffffff, 2600); scene.add(sky); stage.sky = sky;
const fl = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), new THREE.MeshStandardMaterial({ color: 0xf0f0f0 })); fl.rotation.x = -Math.PI / 2; scene.add(fl);
const g = cuteDragon({ scale: 1, hat: 'chef' }); scene.add(g);
const T = storyTools(stage, TL, {});
// t: 0 front, 1 three-quarter, 2 side, 3 back, 4 head CU happy+open, 5 head CU squint (sneeze), 6 worried
window.renderAt = function (t) { T.begin(t); g.userData.update(0.5, v3(0, 0, 0), 0); const i = Math.round(t);
  if (i === 4) g.userData.jaw.rotation.x = 0.35; if (i === 5) g.userData.setFace({ squint: 1, brow: 0.6 }); if (i === 6) g.userData.setFace({ brow: -1, smile: 0.3 });
  const a = [0, 0.75, 1.57, 3.14, 0.4, 0.9, 0.5][i], d = i >= 4 ? 4.2 : 6.5, ly = i >= 4 ? 2.4 : 1.6;
  const C = { cam: v3(Math.sin(a) * d, ly + 0.3, Math.cos(a) * d), look: v3(0, ly, 0.3), fov: 40, raw: true }; return T.finish(t, C, { mood: 'bright' }); };
window.__scene = scene; window.DURATION = 10; window.READY = true;

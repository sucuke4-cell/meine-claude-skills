// eye-glow reference shots (2026-12-17): 3 aura styles on Kai + old vs scary monster eyes in the void
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { v3 } from '../../shared/world_kit.js';
import { makeAnimeAvatar } from '../../shared/avatars_anime.js';
import { setBlockFace, poseBlock } from '../../shared/avatars_block.js';
import { setupStage, storyTools } from '../../shared/story_kit.js';
import { addLens } from '../../shared/lens_kit.js';
import { buildWorld, glowEyes, eyeSparks } from '../../shared/realism_kit.js';
const stage = await setupStage(TL, { mood: 'void' }); const { scene, camera } = stage;
const T = storyTools(stage, TL, {}); const lens = addLens(stage, {});
const kai = makeAnimeAvatar({ seed: 11, skin: 0xf0d0bc, shirt: 'vest', color: 0xa8842e, inner: 0xb8b2a8, sleeve: 0xb8b2a8, sleeveLen: 0.36, pants: 0x262630, shoes: 0x3a3634,
  hair: { style: 'curly', color: 0x1e1a1a }, face: { iris: 0x6a4428 }, scale: 0.3, wear: 0.7 });
scene.add(kai);
const W = await buildWorld(scene, 'void');
const pool = new THREE.PointLight(0x8aa0ff, 10, 8, 1.5); pool.position.set(0.5, 3, 1.5); scene.add(pool);
const sparks = eyeSparks(kai, {}); scene.add(sparks);
const oldEyes = glowEyes({ size: 5 }); oldEyes.position.set(0, 17, -70); scene.add(oldEyes);
const scary = glowEyes({ scary: true, size: 7 }); scary.position.set(0, 17, -70); scene.add(scary);
const scaryBlue = glowEyes({ scary: true, size: 7, color: '#3a7aff', hot: '#e8f4ff' }); scaryBlue.position.set(0, 17, -70); scene.add(scaryBlue);
// shots: [glowStyle | eyes, ...]
const SH = ['halo', 'ring', 'sparks', 'old', 'scaryRed', 'scaryRedLow', 'scaryBlue'];
window.renderAt = function (t) { T.begin(t); const i = Math.min(SH.length - 1, Math.floor(t)), s = SH[i]; scene.fog = W.fog;
  kai.position.set(0, 0, 0); poseBlock(kai, { armLx: 0.05, armRx: 0.05, armLz: -0.06, armRz: 0.06 });
  const face = ['halo', 'ring', 'sparks'].includes(s); pool.intensity = face ? 4 : 10; sparks.visible = s === 'sparks'; oldEyes.visible = s === 'old'; scary.visible = s.startsWith('scaryRed'); scaryBlue.visible = s === 'scaryBlue';
  kai.userData.P.o.face.glow = face ? 0x4a9aff : undefined; kai.userData.P.o.face.glowStyle = face ? s : undefined; kai.userData.P._e = null;
  let C;
  if (face) { kai.rotation.y = 0.2; setBlockFace(kai, 'focus'); const h = new THREE.Vector3(); kai.updateMatrixWorld(true); kai.userData.P.head.getWorldPosition(h);
    C = { cam: h.clone().add(v3(0.3, 0.05, 1.25)), look: h.clone().add(v3(0, 0.02, 0)), fov: 34, raw: true }; }
  else { kai.rotation.y = Math.PI; setBlockFace(kai, 'scared');
    C = s === 'scaryRedLow' ? { cam: v3(0.5, 15, -12), look: v3(0, 17, -70), fov: 40, raw: true } : { cam: v3(1.0, 0.8, 6.0), look: v3(0.7, 5.5, -60), fov: 52, raw: true }; }
  camera.position.copy(C.cam); camera.lookAt(C.look); camera.updateMatrixWorld(); W.update(t, camera); sparks.userData.update(t); [oldEyes, scary, scaryBlue].forEach(e => e.userData.update(t));
  if (face) { const h = new THREE.Vector3(); kai.userData.P.head.getWorldPosition(h); lens.set({ t, focusOn: h }); } else lens.set({ t });
  return T.finish(t, C, { mood: 'void', camFill: face ? 1 : 8, bloom: face ? 0.6 : 0.45 }); };
window.__scene = scene; window.DURATION = 7; window.READY = true;

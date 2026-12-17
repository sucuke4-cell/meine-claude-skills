// world-realism test (2026-12-17): the 3 realism_kit presets with one anime character for scale. 4 shots per world.
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { v3 } from '../../shared/world_kit.js';
import { makeAnimeAvatar } from '../../shared/avatars_anime.js';
import { setBlockFace, poseBlock } from '../../shared/avatars_block.js';
import { setupStage, storyTools } from '../../shared/story_kit.js';
import { addLens } from '../../shared/lens_kit.js';
import { buildWorld, glowEyes } from '../../shared/realism_kit.js';
import { timberHouse, lantern } from '../../shared/prop_kit.js';
const stage = await setupStage(TL, { mood: 'duskred' }); const { scene, camera } = stage;
const T = storyTools(stage, TL, {}); const lens = addLens(stage, {});
const kai = makeAnimeAvatar({ seed: 11, skin: 0xf0d0bc, shirt: 'vest', color: 0xa8842e, inner: 0xb8b2a8, sleeve: 0xb8b2a8, sleeveLen: 0.36, pants: 0x262630, shoes: 0x3a3634,
  hair: { style: 'curly', color: 0x1e1a1a }, face: { iris: 0x6a4428 }, scale: 0.3, wear: 0.7 });
scene.add(kai);
const HOUSES = [[-9, -16, 0.5], [7, -19, -0.4], [-17, -27, 0.8], [15, -30, -0.6], [-2, -34, 0.1]];
const W = { dusk: await buildWorld(scene, 'duskHill'), night: await buildWorld(scene, 'nightVillage', { keepClear: HOUSES.map(([x, z]) => [x, z, 5.5]) }), void: await buildWorld(scene, 'void') };
HOUSES.forEach(([x, z, ry], i) => { const h = timberHouse({ seed: 3 + i, lit: 1, flowers: false }); h.position.set(x, W.night.heightAt(x, z) - 0.3, z); h.rotation.y = ry; W.night.group.add(h);
  const l = lantern({}); l.position.set(x + 3.2, W.night.heightAt(x + 3.2, z + 3.5), z + 3.5); W.night.group.add(l);
  const pl = new THREE.PointLight(0xffb060, 6, 9, 1.6); pl.position.set(x + 3.2, W.night.heightAt(x + 3.2, z + 3.5) + 3, z + 3.5); W.night.group.add(pl); });
// the void: two huge glowing eyes far away
const pool = new THREE.PointLight(0x6a8aff, 10, 8, 1.5); pool.position.set(0.5, 3, 1); W.void.group.add(pool);
const eyes = glowEyes({ size: 5 }); eyes.position.set(0, 12, -70); W.void.group.add(eyes);
// shots: [world, cam, look, fov]
const SH = [
  ['dusk', [0.9, 0.9, 6.0], [0, 2.2, -40], 50], ['dusk', [10, 12, 14], [0, 0, -30], 52], ['dusk', [0.55, 1.25, -2.6], [0, 1.25, 0], 36], ['dusk', [0.7, 1.7, 2.6], [-0.3, 1.0, -40], 46],
  ['night', [0.9, 0.9, 6.0], [0, 2.2, -30], 50], ['night', [10, 11, 12], [0, 0, -22], 54], ['night', [0.55, 1.25, -2.6], [0, 1.25, 0], 36], ['night', [0.7, 1.7, 2.6], [-0.3, 1.4, -30], 48],
  ['void', [0.9, 0.8, 6.0], [0, 3.5, -60], 50], ['void', [3, 3.6, 7], [0, 1.2, -8], 50], ['void', [0.55, 1.25, -2.6], [0, 1.25, 0], 36], ['void', [0.6, 1.4, 3.0], [0, 6, -60], 46]];
window.renderAt = function (t) { T.begin(t); const i = Math.min(SH.length - 1, Math.floor(t)); const [w, c, l, fov] = SH[i];
  for (const k in W) W[k].group.visible = k === w; const Wd = W[w]; scene.fog = Wd.fog;
  const y0 = Wd.heightAt(0, 0); kai.position.set(0, y0, 0); kai.rotation.y = Math.PI; poseBlock(kai, { armLx: 0.05, armRx: 0.05, armLz: -0.06, armRz: 0.06 }); setBlockFace(kai, w === 'void' ? 'scared' : 'determined');
  const C = { cam: v3(c[0], c[1] + y0, c[2]), look: v3(l[0], l[1] + y0, l[2]), fov, raw: true };
  camera.position.copy(C.cam); camera.lookAt(C.look); camera.updateMatrixWorld(); Wd.update(t, camera); eyes.userData.update(t);
  if (fov <= 40) { const h = new THREE.Vector3(); kai.updateMatrixWorld(true); kai.userData.P.head.getWorldPosition(h); lens.set({ t, focusOn: h }); } else lens.set({ t });
  return T.finish(t, C, { mood: Wd.mood, night: w === 'night', camFill: w === 'dusk' ? 0 : fov <= 40 ? 2 : 8 }); };
window.__scene = scene; window.DURATION = 12; window.READY = true;

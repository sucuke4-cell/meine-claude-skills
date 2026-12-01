// old-master looks test: the same little street in none / oil / pointillism / impression / fresco (style_kit modes 20–23)
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { v3, makeSky, cloudField, treeRound, treePine, building, mat } from '../../shared/world_kit.js';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { setupStage, storyTools } from '../../shared/story_kit.js';
const stage = await setupStage(TL); const { scene } = stage; const sky = makeSky(0x4a90e8, 0xffe2c4, 2600); scene.add(sky); stage.sky = sky; scene.add(cloudField(10, 800, 120, 3));
const fl = new THREE.Mesh(new THREE.PlaneGeometry(300, 300), new THREE.MeshStandardMaterial({ color: 0x6aa84e })); fl.rotation.x = -Math.PI / 2; scene.add(fl);
[[-6, 0xf4dc90, 0x8a4a3a], [2, 0xa8d0e8, 0x3a5a7a]].forEach(([x, w, r], i) => { const h = building({ w: 6, h: 4.5, d: 6, wallColor: w, roofColor: r, seed: i }); h.position.set(x, 0, -9); scene.add(h); });
[[-11, -4, 1], [7, -5, 2], [10, -12, 3]].forEach(([x, z, s]) => { const t = s === 3 ? treePine(s, 1.4) : treeRound(s, 1.2); t.position.set(x, 0, z); scene.add(t); });
const kid = makeBlockAvatar({ seed: 4, scale: 0.45, skin: 0xf2d0b0, shirt: 'tee', color: 0xd83a3a, sleeve: 0xd83a3a, pants: 0x2a3a6a, hair: { style: 'curly', color: 0x6a3a1a }, face: {} }); scene.add(kid);
const cat = makeBlockAvatar({ seed: 5, scale: 0.2, skin: 0xec8a2c, animal: { kind: 'cat' }, shirt: 'tee', color: 0xec8a2c, sleeve: 0xec8a2c, pants: 0xec8a2c, shoes: 0xec8a2c, face: {} }); scene.add(cat);
const T = storyTools(stage, TL, {}); const LOOKS = ['none', 'oil', 'pointillism', 'impression', 'fresco'];
window.renderAt = function (t) { T.begin(t); T.put(kid, -0.6, 0, 0.3); T.act(kid, 'beam', { armRx: -2.4 }, 0.3); T.put(cat, 0.9, 0.4, -0.3); T.act(cat, 'smug', {}, 0.3);
  const C = { cam: v3(0.5, 2.0, 6.5), look: v3(0, 1.8, -3), fov: 55, raw: true }; const i = Math.min(4, Math.floor(t));
  return T.finish(t, C, { mood: 'golden', sty: LOOKS[i], styAmt: 1 }); };
window.__scene = scene; window.DURATION = 5; window.READY = true;

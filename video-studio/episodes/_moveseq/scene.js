// move_kit smoothness test: a sequence of moves with crossfades
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { v3, makeSky } from '../../shared/world_kit.js';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { TEX } from '../../shared/prop_kit.js';
import * as M from '../../shared/move_kit.js';
import { travel } from '../../shared/motion_kit.js';
import { setupStage, storyTools } from '../../shared/story_kit.js';
const stage = await setupStage(TL); const { scene } = stage; const sky = makeSky(0x6ab0f0, 0xf0f6ff, 2600); scene.add(sky); stage.sky = sky;
const g = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), new THREE.MeshStandardMaterial({ map: TEX.cobble(0x9a948a, 2, 10), roughness: 0.9 })); g.rotation.x = -Math.PI / 2; g.receiveShadow = true; g.userData.noBlock = true; scene.add(g);
const av = makeBlockAvatar({ seed: 3, scale: 0.6, skin: 0xe0ac69, shirt: 'jacket', color: 0x3a8ad8, sleeve: 0x3a8ad8, pants: 0x3a3a4a, shoes: 0xf2c230, hair: { style: 'swoop', color: 0x3a2a1a } }); av.userData.noBlock = true; scene.add(av);
const T = storyTools(stage, TL, {});
const STEPS = [['walk', 0], ['wave', 1.6], ['shrug', 3.2], ['thinkChin', 4.4], ['pointUp', 6.4], ['jumpJoy', 7.6], ['dance1', 8.8], ['bow', 10.6]];
window.renderAt = function (t) { T.begin(t); const w = travel(t, 0, 1.6, 2.2); T.put(av, 0, -2.2 + w, 0);
  const pose = M.sequence(t, STEPS.map(([n, s]) => [n, s, n === 'walk' ? { dist: w } : {}]));
  const face = t > 7.6 && t < 10.6 ? 'beam' : t > 3.2 && t < 6.4 ? 'confused' : 'smile'; T.act(av, face, pose, 0.6);
  return T.finish(t, { cam: v3(2.6, 2.1, 6.4).add(v3(Math.sin(t * 0.2) * 0.3, 0, 0)), look: v3(0, 1.6, 0), fov: 44, raw: true }, { mood: 'bright' }); };
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;

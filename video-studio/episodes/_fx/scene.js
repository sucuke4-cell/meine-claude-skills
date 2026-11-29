// fx_kit test: fire, explosion, magic burst, aura, lightning, smoke, trail — at dusk
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { v3, makeSky } from '../../shared/world_kit.js';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { TEX } from '../../shared/prop_kit.js';
import { fire, explosion, magicBurst, aura, lightning, smokeColumn, trail } from '../../shared/fx_kit.js';
import { setupStage, storyTools } from '../../shared/story_kit.js';
const stage = await setupStage(TL); const { scene, camera } = stage; const sky = makeSky(0x1a2050, 0x6a4a6a, 2600); scene.add(sky); stage.sky = sky;
const g = new THREE.Mesh(new THREE.PlaneGeometry(80, 80), new THREE.MeshStandardMaterial({ map: TEX.cobble(0x8a8480, 2, 14), roughness: 0.9 })); g.rotation.x = -Math.PI / 2; g.receiveShadow = true; g.userData.noBlock = true; scene.add(g);
const av = makeBlockAvatar({ seed: 4, scale: 0.5, skin: 0xf2d2b4, shirt: 'coat', color: 0x6a3ab0, sleeve: 0x6a3ab0, pants: 0x2a2a3a, hat: 'pointy', hatColor: 0x3a2a8a, hair: { style: 'long', color: 0xe8e8e8 } }); av.userData.noBlock = true; scene.add(av);
const F = [fire({ position: v3(-3.5, 0, 1), size: 1.4 }), explosion({ position: v3(4, 0, -4), t0: 1.0, size: 1.6 }), magicBurst({ position: v3(0.8, 2.6, 1.2), t0: 3.1, color: 0x9ad8ff }), aura({ position: v3(0, 0, 0), color: 0xffd860, size: 1.1 }),
  lightning(v3(-10, 30, -20), v3(-6, 0, -12), { t0: 4.2, dur: 0.5 }), smokeColumn({ position: v3(-3.5, 2.8, 1), size: 1 })];
const tip = t => v3(Math.sin(t * 3) * 2.5, 3 + Math.cos(t * 2) * 0.8, 1.5); F.push(trail(tip, { color: 0xffe890 }));
F.forEach(f => scene.add(f)); const T = storyTools(stage, TL, {});
window.renderAt = function (t) { T.begin(t); T.put(av, 0, 0, 0.3); T.act(av, 'determined', { armRx: -1.4 }, 0.5); F.forEach(f => f.userData.update(t, camera));
  const C = { cam: v3(0.5, 3.6, 13), look: v3(0, 2.6, -1), fov: 58, raw: true }; return T.finish(t, C, { mood: 'night' }); };
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;

// move_kit showcase: second i shows move i (sheet = one still per move)
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { v3, makeSky } from '../../shared/world_kit.js';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { TEX } from '../../shared/prop_kit.js';
import * as M from '../../shared/move_kit.js';
import { setupStage, storyTools } from '../../shared/story_kit.js';
const stage = await setupStage(TL); const { scene } = stage; const sky = makeSky(0x6ab0f0, 0xf0f6ff, 2600); scene.add(sky); stage.sky = sky;
const g = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), new THREE.MeshStandardMaterial({ map: TEX.cobble(0x9a948a, 2, 10), roughness: 0.9 })); g.rotation.x = -Math.PI / 2; g.receiveShadow = true; g.userData.noBlock = true; scene.add(g);
const av = makeBlockAvatar({ seed: 3, scale: 0.6, skin: 0xe0ac69, shirt: 'jacket', color: 0x3a8ad8, sleeve: 0x3a8ad8, pants: 0x3a3a4a, shoes: 0xf2c230, hair: { style: 'swoop', color: 0x3a2a1a } }); av.userData.noBlock = true; scene.add(av);
const names = Object.keys(M.LIST); window.MOVE_NAMES = names;
const CAL = [{ armRx: -1.5 }, { armRz: 1.5 }, { armRz: -1.5 }, { armLz: 1.5 }, { legL: -1.0 }, { headY: 0.8 }, { bodyX: 0.5 }, { headX: 0.5 }];
const T = storyTools(stage, TL, {}); const { put } = T;
window.renderAt = function (t) { T.begin(t); const i = Math.min(names.length - 1, Math.floor(t)), n = names[i], dur = M.duration(n);
  const tt = i + (isFinite(dur) ? Math.min(dur * 0.5, 0.75) : 0.3); if (t >= 200) { put(av, 0, 0, 0); T.act(av, 'smile', CAL[Math.floor(t) - 80] || {}, 0); } else { put(av, 0, 0, 0.35); T.act(av, 'smile', M.move(n, tt, i, { dist: 0.35 }), 0); }
  const C = t >= 200 ? { cam: v3(3.5, 2.2, 5.5), look: v3(0, 1.6, 0), fov: 44, raw: true } : { cam: v3(2.2, 2.0, 6.4), look: v3(0, 1.6, 0), fov: 44, raw: true }; return T.finish(t, C, { mood: 'bright' }); };
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;

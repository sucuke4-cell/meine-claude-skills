// _cagetest: 3 shadow cage styles around Lia (design preview 2026-12-17)
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { makeAnimeAvatar } from '../../shared/avatars_anime.js';
import { setBlockFace, poseBlock } from '../../shared/avatars_block.js';
import { setupStage, storyTools } from '../../shared/story_kit.js';
import { addLens } from '../../shared/lens_kit.js';
import { buildWorld } from '../../shared/realism_kit.js';
import { shadowCage } from '../../shared/armor_kit.js';
const stage = await setupStage(TL, { mood: 'night' }); const { scene, camera } = stage;
const T = storyTools(stage, TL, {}); const lens = addLens(stage, {});
const W = await buildWorld(scene, 'void', { flat: 30, override: { mirror: false, terrain: { colA: 0x221a2c, colB: 0x2e2438, colDirt: 0x16101c, height: 4 }, mountains: { color: 0x07030e, horizon: 0x3a1a5a, haze: 0.6 },
  sky: { top: 0x030108, mid: 0x12061e, horizon: 0x3a1a5a, sun: 0x9a6aff, sunDir: [0, 0.12, -1], sunSize: 0, cloudLit: 0x4a2a7a, cloudShade: 0x05020a, cover: 0.5, stars: 0.3 },
  fog: [0x0e0618, 0.02], fogCards: { color: 0x9a7aff, opacity: 0.18, y: 0.3 }, embers: { color: 0xb08aff, size: 6, rise: 0.3 } } });
const STY = ['thorns', 'hand', 'runes'], cages = [], lias = [];
STY.forEach((s, i) => { const c = shadowCage({ style: s }); c.position.set(i * 20, 0, 0); scene.add(c); cages.push(c);
  const l = makeAnimeAvatar({ seed: 32, skin: 0xf2d4c0, shirt: 'puffer', color: 0xe8c03a, sleeve: 0xe8c03a, pants: 0x3a4a6a, shoes: 0xc84a3a, hair: { style: 'ponytail', color: 0x2a1e1a }, face: { iris: 0x5a4a6a, lashes: true }, scale: 0.22, wear: 0.15 });
  l.position.set(i * 20, s === 'runes' ? 0.75 : 0, 0); setBlockFace(l, 'cry'); poseBlock(l, { armLx: -2.6, armRx: -2.6, armLz: 0.3, armRz: -0.3 }); scene.add(l); lias.push(l); });
const dl = new THREE.DirectionalLight(0xb07aff, 2); dl.position.set(5, 8, 6); scene.add(dl);
window.renderAt = function (t) { T.begin(t); const i = Math.min(2, Math.floor(t)), u = t - i, a = -0.5 + u * 1.0, x = i * 20;
  const C = { cam: new THREE.Vector3(x + Math.sin(a) * 5.4, 1.8, Math.cos(a) * 5.4), look: new THREE.Vector3(x, 1.4, 0), fov: 50, raw: true };
  camera.position.copy(C.cam); camera.lookAt(C.look); camera.updateMatrixWorld(); W.update(t, camera); cages.forEach(c => c.userData.update(t)); lens.set({ t });
  return T.finish(t, C, { mood: 'void', camFill: 4 }); };
window.__scene = scene; window.DURATION = 3; window.READY = true;

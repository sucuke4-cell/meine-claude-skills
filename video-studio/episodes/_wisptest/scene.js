// _wisptest: shoulder wisps — current smoke vs. new 'flame' vs. new 'rune' (design preview 2026-12-17, user: wisps look dead)
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { makeAnimeAvatar } from '../../shared/avatars_anime.js';
import { setBlockFace, poseBlock } from '../../shared/avatars_block.js';
import { setupStage, storyTools } from '../../shared/story_kit.js';
import { addLens } from '../../shared/lens_kit.js';
import { buildWorld } from '../../shared/realism_kit.js';
import { shadowArmor, powerAura } from '../../shared/armor_kit.js';
const stage = await setupStage(TL, { mood: 'night' }); const { scene, camera } = stage;
const T = storyTools(stage, TL, {}); const lens = addLens(stage, {});
const W = await buildWorld(scene, 'void', { flat: 30, override: { mirror: false, terrain: { colA: 0x221a2c, colB: 0x2e2438, colDirt: 0x16101c, height: 4 }, mountains: { color: 0x07030e, horizon: 0x3a1a5a, haze: 0.6 },
  sky: { top: 0x030108, mid: 0x12061e, horizon: 0x3a1a5a, sun: 0x9a6aff, sunDir: [0, 0.12, -1], sunSize: 0, cloudLit: 0x4a2a7a, cloudShade: 0x05020a, cover: 0.5, stars: 0.3 }, fog: [0x0e0618, 0.02], fogCards: null, embers: { color: 0xb08aff, size: 6, rise: 0.3 } } });
const STY = ['smoke', 'flame', 'rune'], heroes = [], auras = [];
const lab = document.createElement('div'); lab.style.cssText = 'position:absolute;left:50%;top:70px;transform:translateX(-50%);z-index:9;background:rgba(0,0,0,.62);color:#fff;font:800 46px Inter,DejaVu Sans,sans-serif;padding:14px 30px;border-radius:14px;white-space:nowrap'; document.body.appendChild(lab);
STY.forEach((st, i) => { const h = makeAnimeAvatar({ seed: 31, skin: 0xf0d0bc, shirt: 'jacket', color: 0x14121a, sleeve: 0x14121a, pants: 0x14121a, shoes: 0x14121a, hair: { style: 'swoop', color: 0x1a161a }, face: { iris: 0x4a3a5a, glow: 0xb07aff, glowStyle: 'halo' }, scale: 0.3, wear: 0 });
  shadowArmor(h, { glow: 0x9a4aff, wispStyle: st }); h.position.set(i * 20, 0, 0); scene.add(h); heroes.push(h); const a = powerAura(h, { color: 0x9a4aff }); scene.add(a); auras.push(a); setBlockFace(h, 'focus'); poseBlock(h, { armLx: 0.1, armRx: 0.1, armLz: -0.25, armRz: 0.25 }); });
const LAB = ['JETZT: glatter Rauch', 'A: Schattenfeuer', 'B: Runen-Bänder'];
window.renderAt = function (t) { T.begin(t); const i = Math.min(2, Math.floor(t / 3)), u = t - i * 3, x = i * 20, a = 2.4 + u * 0.35; lab.textContent = LAB[i];
  const C = { cam: new THREE.Vector3(x + Math.sin(a) * 3.6, 1.9, Math.cos(a) * 3.6), look: new THREE.Vector3(x, 1.5, 0), fov: 52, raw: true };
  camera.position.copy(C.cam); camera.lookAt(C.look); camera.updateMatrixWorld(); W.update(t, camera); heroes.forEach(h => h.userData.armorUpdate(t)); auras.forEach(a2 => a2.userData.update(t)); lens.set({ t });
  return T.finish(t, C, { mood: 'void', camFill: 6, lift: 1.6, liftGamma: 0.74 }); };
window.__scene = scene; window.DURATION = 9; window.READY = true;

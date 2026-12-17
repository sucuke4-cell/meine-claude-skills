// power-fantasy look test (2026-12-17): own shadow armour + purple aura, ray-aura eyes, SYSTEM window, gate, shadow soldiers rising
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { v3 } from '../../shared/world_kit.js';
import { makeAnimeAvatar } from '../../shared/avatars_anime.js';
import { setBlockFace, poseBlock } from '../../shared/avatars_block.js';
import { setupStage, storyTools } from '../../shared/story_kit.js';
import { addLens } from '../../shared/lens_kit.js';
import { buildWorld, embers } from '../../shared/realism_kit.js';
import { shadowArmor, powerAura, gate, shadowSoldier, spikyHair } from '../../shared/armor_kit.js';
const stage = await setupStage(TL, { mood: 'void' }); const { scene, camera } = stage;
const T = storyTools(stage, TL, {}); const lens = addLens(stage, {});
const PURPLE = 0x9a4aff;
const hero = makeAnimeAvatar({ seed: 21, skin: 0xf0d0bc, shirt: 'tee', color: 0x0e0c16, sleeve: 0x0e0c16, pants: 0x0e0c16, shoes: 0x0e0c16,
  hair: { style: 'slick', color: 0x14101a }, face: { iris: 0x3a2a4a, glow: 0xb07aff, glowStyle: 'halo' }, scale: 0.3, wear: 0 });
scene.add(hero); spikyHair(hero, {}); shadowArmor(hero, { glow: PURPLE });
const aura = powerAura(hero, { color: PURPLE }); scene.add(aura);
// purple battlefield: void preset recoloured (dark violet sky, mirror floor, violet mist + embers)
const W = await buildWorld(scene, 'void', { override: { sky: { top: 0x050210, mid: 0x1a0a30, horizon: 0x5a2a8a, sun: 0xb07aff, sunDir: [0, 0.12, -1], sunSize: 0, cloudLit: 0x6a3aa0, cloudShade: 0x0a0414, cover: 0.55, stars: 0.5 },
  fog: [0x1a0a2a, 0.018], fogCards: { color: 0xb08aff, opacity: 0.22, y: 0.4 }, embers: { color: 0xc08aff, size: 7, rise: 0.4 } } });
const army = []; for (let i = 0; i < 14; i++) { const side = i % 2 ? 1 : -1, k = Math.floor(i / 2); const s = shadowSoldier({ seed: 40 + i, hair: ['spiky', 'spiky', 'curly'][i % 3], scale: 0.3 + (i % 3) * 0.02 });
  s.position.set(side * (1.1 + k * 0.75), 0, -1.6 - k * 1.25); s.userData.t0 = 4.0 + i * 0.06; scene.add(s); army.push(s); }
const back = new THREE.DirectionalLight(0xb07aff, 4); back.position.set(0, 5, -20); back.target.position.set(0, 0, 0); scene.add(back); scene.add(back.target);   // purple backlight: rims the shadow army
const portal = gate({ radius: 2.6, color: 0x7a3aff, core: 0xf0e4ff }); portal.position.set(0, 3.2, -9); scene.add(portal);
const sys = document.getElementById('sys');
// shots: [name, cam, look, fov]
const SH = [['full', [0.6, 0.7, 4.2], [0, 1.5, 0], 44], ['face', null, null, 34], ['back', [0.5, 1.4, 2.9], [0, 1.6, -10], 48],
  ['gate', [1.6, 1.0, 5.2], [0, 2.4, -8], 50], ['system', [0.5, 1.2, 3.4], [0, 1.3, 0], 44], ['armyRise', [0.4, 1.0, 6.4], [0, 1.4, -4], 54], ['army', [0.3, 0.45, 5.6], [0, 1.9, -4], 56], ['hand', null, null, 30]];
window.renderAt = function (t) { T.begin(t); const i = window.COVER ? 0 : Math.min(SH.length - 1, Math.floor(t)); let [name, c, l, fov] = SH[i]; if (window.COVER) { const a = t * 0.25; c = [Math.sin(a) * 4.3, 0.75, Math.cos(a) * 4.3]; } scene.fog = W.fog;
  hero.position.set(0, 0, 0); hero.rotation.y = name === 'back' || name === 'gate' ? Math.PI : 0.12; poseBlock(hero, name === 'hand' ? { armLx: 0.05, armLz: -0.18, armRx: -1.35, armRz: -0.25, headX: 0.15 } : { armLx: 0.05, armRx: -0.25, armLz: -0.18, armRz: 0.35, elbowRx: -0.6, headX: name === 'face' ? 0.05 : 0.08 });
  setBlockFace(hero, 'focus'); portal.visible = name === 'gate'; aura.visible = true;
  army.forEach((s, k) => { if (name === 'armyRise') s.userData.riseAt(t, 5.0 + k * 0.04, 0, 0.9); else if (name === 'army') { s.visible = true; s.position.y = 0; } else s.visible = false; });
  if (name === 'hand') { const h = new THREE.Vector3(); hero.updateMatrixWorld(true); hero.userData.P.armR.localToWorld(h.set(0, -2.2, 0)); c = h.clone().add(v3(0.55, 0.25, 1.15)); l = h.clone().add(v3(-0.05, 0, 0)); }
  if (name === 'face') { const h = new THREE.Vector3(); hero.updateMatrixWorld(true); hero.userData.P.head.getWorldPosition(h); c = h.clone().add(v3(0.3, -0.05, 1.3)); l = h.clone(); }
  const C = { cam: Array.isArray(c) ? v3(...c) : c, look: Array.isArray(l) ? v3(...l) : l, fov, raw: true };
  camera.position.copy(C.cam); camera.lookAt(C.look); camera.updateMatrixWorld(); W.update(t, camera); aura.userData.update(t); portal.userData.update(t); hero.userData.armorUpdate(t);
  sys.style.opacity = name === 'system' ? 1 : 0; sys.style.transform = 'translateX(-50%) scale(1)';
  if (name === 'face' || name === 'hand') lens.set({ t, focusOn: C.look }); else lens.set({ t });
  return T.finish(t, C, { mood: 'void', camFill: name === 'face' ? 1.5 : 5, bloom: 0.6 }); };
window.__scene = scene; window.DURATION = 8; window.READY = true;

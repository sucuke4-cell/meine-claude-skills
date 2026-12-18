// _shadowtest: 3 ways the beaten Red Knight becomes Rowan's shadow (design preview 2026-12-18, user: the stretched pool looked bad)
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { makeAnimeAvatar } from '../../shared/avatars_anime.js';
import { setBlockFace, poseBlock } from '../../shared/avatars_block.js';
import { setupStage, storyTools } from '../../shared/story_kit.js';
import { addLens } from '../../shared/lens_kit.js';
import { buildWorld } from '../../shared/realism_kit.js';
import { TEX } from '../../shared/prop_kit.js';
import { shadowArmor, powerAura, redKnight, shadowAbsorb } from '../../shared/armor_kit.js';
const stage = await setupStage(TL, { mood: 'night' }); const { scene, camera } = stage;
const T = storyTools(stage, TL, {}); const lens = addLens(stage, {});
const W = await buildWorld(scene, 'void', { flat: 40, override: { mirror: false, terrain: { colA: 0x221a2c, colB: 0x2e2438, colDirt: 0x16101c, height: 4 }, mountains: { color: 0x07030e, horizon: 0x3a1a5a, haze: 0.6 },
  sky: { top: 0x030108, mid: 0x12061e, horizon: 0x3a1a5a, sun: 0x9a6aff, sunDir: [0, 0.12, -1], sunSize: 0, cloudLit: 0x4a2a7a, cloudShade: 0x05020a, cover: 0.5, stars: 0.3 }, fog: [0x0e0618, 0.02], fogCards: null, embers: { color: 0xb08aff, size: 6, rise: 0.3 } } });
{ const fl = new THREE.Mesh(new THREE.PlaneGeometry(90, 30), new THREE.MeshStandardMaterial({ map: TEX.stoneWall(0x4a4058, 17, 22, 8), roughness: 0.95, envMapIntensity: 0.1, polygonOffset: true, polygonOffsetFactor: -2 })); fl.rotation.x = -Math.PI / 2; fl.position.set(20, 0.02, 0); scene.add(fl); }
const dl = new THREE.DirectionalLight(0xb07aff, 4); dl.position.set(10, 8, -10); scene.add(dl);
const STY = ['hands', 'dissolve', 'seal'], LAB = ['A: Schatten-Hände ziehen ihn runter', 'B: Er zerfällt in Schatten-Rauch', 'C: Runen-Siegel verschluckt ihn'];
const lab = document.createElement('div'); lab.style.cssText = 'position:absolute;left:50%;top:70px;transform:translateX(-50%);z-index:9;background:rgba(0,0,0,.62);color:#fff;font:800 42px Inter,DejaVu Sans,sans-serif;padding:14px 30px;border-radius:14px;white-space:nowrap'; document.body.appendChild(lab);
const sets = STY.map((st, i) => { const x = i * 20;
  const h = makeAnimeAvatar({ seed: 31, skin: 0xf0d0bc, shirt: 'jacket', color: 0x14121a, sleeve: 0x14121a, pants: 0x14121a, shoes: 0x14121a, hair: { style: 'swoop', color: 0x1a161a }, face: { iris: 0x4a3a5a, glow: 0xb07aff, glowStyle: 'halo' }, scale: 0.3, wear: 0 });
  shadowArmor(h, { glow: 0x9a4aff, wispStyle: 'rune' }); h.position.set(x, 0, -2.3); scene.add(h); setBlockFace(h, 'focus'); poseBlock(h, { armLx: 0.1, armRx: -0.5, armLz: -0.25, armRz: 0.4 });
  const k = redKnight({ scale: 0.42 }); k.position.set(x, -0.42, 0); k.rotation.y = Math.PI; scene.add(k); k.userData.setShadow(1); poseBlock(k, { armRx: -0.6, armLx: 0.2, armLz: 0.2, armRz: -0.2, legL: -1.0, legR: 1.25, headX: 0.6 });
  k.userData.sword.children.filter(m => m.position.y < -0.4).forEach(m => m.visible = false);
  const ka = powerAura(k, { color: 0x9a4aff }); scene.add(ka);
  const fx = shadowAbsorb(scene, stage.renderer, k, { style: st, owner: new THREE.Vector3(x, 0, -2.3) });
  return { h, k, ka, fx, x }; });
window.renderAt = function (t) { T.begin(t); const i = Math.min(2, Math.floor(t / 4.5)), u = t - i * 4.5; lab.textContent = LAB[i];
  sets.forEach((S, j) => { S.k.position.y = -0.42; if (j === i) S.fx.update(u, 0.4); else S.fx.update(-1, 0); S.h.userData.armorUpdate(t); S.ka.visible = u < 1.2 || j !== i; S.ka.userData.update(t); });
  const x = i * 20, a = 0.45 + u * 0.06; const C = { cam: new THREE.Vector3(x + Math.sin(a) * 4.6, 4.4, -1.0 + Math.cos(a) * 4.6), look: new THREE.Vector3(x, 0.6, -1.0), fov: 50, raw: true };
  camera.position.copy(C.cam); camera.lookAt(C.look); camera.updateMatrixWorld(); W.update(t, camera); lens.set({ t });
  return T.finish(t, C, { mood: 'void', camFill: 8, lift: 1.6, liftGamma: 0.74 }); };
window.__scene = scene; window.DURATION = 13.5; window.READY = true;

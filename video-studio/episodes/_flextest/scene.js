// flex poses test sheet (meme2): elbows + biceps on block avatars — bicepHeart, doubleBiceps, noodle, wave, hands on hips
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { v3, makeSky } from '../../shared/world_kit.js';
import { makeBlockAvatar, FLEX } from '../../shared/avatars_block.js';
import { setupStage, storyTools } from '../../shared/story_kit.js';
const stage = await setupStage(TL); const { scene } = stage; const sky = makeSky(0x6aa6ee, 0xffe2c4, 2600); scene.add(sky); stage.sky = sky;
const fl = new THREE.Mesh(new THREE.PlaneGeometry(3000, 3000), new THREE.MeshStandardMaterial({ color: 0x6a8a5e })); fl.rotation.x = -Math.PI / 2; scene.add(fl);
const T = storyTools(stage, TL, {});
const brock = makeBlockAvatar({ seed: 3, scale: 0.5, skin: 0xd8a070, shirt: 'tee', color: 0xd83a3a, sleeve: 0xd8a070, pants: 0x2a2a3a, elbows: true, muscles: 1.5, muscleColor: 0xd8a070, hair: { style: 'slick', color: 0x2a1a10 }, face: {} }); scene.add(brock);
const leo = makeBlockAvatar({ seed: 4, scale: 0.4, skin: 0xf2d0b0, shirt: 'tee', color: 0x3a8ad0, sleeve: 0xf2d0b0, pants: 0x4a4a5a, elbows: true, hair: { style: 'curly', color: 0x6a3a1a }, face: {} }); scene.add(leo);
const POSES = [['leo', FLEX.bicepHeart(1), 'beam'], ['brock', FLEX.bicepHeart(1), 'beam'], ['leo', { armLz: -2.7, armRz: 2.7, elbowLz: -1.0, elbowRz: 1.0 }, 'beam'], ['brock', FLEX.bicepHeart(1), 'beam'], ['brock', FLEX.doubleBiceps(1), 'grin'], ['leo', FLEX.noodle(0.37, 1), 'worried'], ['leo', FLEX.bicepHeart(1), 'beam'],
  ['leo', { armRz: 2.6, elbowRz: 0.9, armLx: 0 }, 'beam'], ['brock', { armLz: -0.5, armRz: 0.5, elbowLz: 1.9, elbowRz: -1.9 }, 'smug'], ['leo', { armRx: -1.4, elbowRx: -1.2, armLx: -1.4, elbowLx: -1.2 }, 'love']];
window.renderAt = function (t) { T.begin(t); const i = Math.min(POSES.length - 1, Math.floor(t)), [who, p, f] = POSES[i];
  const av = who === 'brock' ? brock : leo; brock.visible = av === brock; leo.visible = av === leo; T.put(av, 0, 0, (t % 1) > 0.5 ? 0.7 : 0.15, 0); T.act(av, f, p, 0);
  const h = 2.6 * av.scale.x * 2; const C = { cam: v3(0, h * 0.75, h * 2.1), look: v3(0, h * 0.6, 0), fov: 50, raw: true }; return T.finish(t, C, { mood: 'bright' }); };
window.__scene = scene; window.DURATION = 7; window.READY = true;

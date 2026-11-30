// dragon line-up + growth sequence for the user's dragon-story plan (stills only)
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { v3, makeSky } from '../../shared/world_kit.js';
import { westernDragon, dragonKin, lungDragon, dragonEgg, DRAGON_TYPES } from '../../shared/creature_kit.js';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { setupStage, storyTools } from '../../shared/story_kit.js';
import { applyBlock } from '../../shared/motion_kit.js';
const stage = await setupStage(TL); const { scene } = stage; const sky = makeSky(0x6a7a90, 0xc8ccd4, 2600); scene.add(sky); stage.sky = sky;
const fl = new THREE.Mesh(new THREE.PlaneGeometry(3000, 3000), new THREE.MeshStandardMaterial({ color: 0x6a705e })); fl.rotation.x = -Math.PI / 2; fl.position.x = 200; scene.add(fl);
const T = storyTools(stage, TL, {});
const X = i => i * 40, items = [];   // one subject per slot; camera per slot: [subject, centre height, distance, yaw of camera]
const add = (o, i, yaw, h, d, upd, lz = 0) => { o.position.set(X(i), 0, 0); scene.add(o); items[i] = { o, h, d, yaw, upd, lz }; };
['fire', 'frost', 'forest', 'storm', 'sand', 'shadow'].forEach((k, i) => { const dr = westernDragon({ ...DRAGON_TYPES[k], scale: 0.9, seed: i }); add(dr, i, 0.8, 2.3, 10.5, t => dr.userData.update(t, null, 0, 0, i % 2 ? 'roar' : 'stand')); });
const wyv = westernDragon({ ...DRAGON_TYPES.forest, wyvern: true, scale: 0.9, seed: 9 }); add(wyv, 6, 0.8, 2.3, 10.5, t => wyv.userData.update(t, null, 0));
const lung = lungDragon({ scale: 0.9 }); add(lung, 7, 0.95, 2.4, 6.5, t => lung.userData.update(t, null, 0), 0.2); lung.userData.update(0.5, null, 0);
const kin = dragonKin({ scale: 1, sword: true }); add(kin, 8, 0.5, 1.6, 5.2, t => kin.userData.update(t, null, 0, 0, 'guard'));
[0, 0.55, 1].forEach((c, k) => { const e = dragonEgg({ scale: 1.2, seed: 3 }); add(e, 9 + k, 0.4, 0.8, 3.4, t => e.userData.update(t, c)); });
const baby = westernDragon({ ...DRAGON_TYPES.fire, age: 0, scale: 0.17 }); baby.position.set(X(11) + 0.75, 0, 0.5); baby.rotation.y = 0.2; scene.add(baby);
const young = westernDragon({ ...DRAGON_TYPES.fire, age: 0.5, scale: 0.8 }); add(young, 12, 0.8, 2.0, 9, t => young.userData.update(t, null, 0));
const giant = westernDragon({ ...DRAGON_TYPES.fire, age: 1, scale: 2.2, saddle: true }); add(giant, 13, 1.25, 5.0, 19, t => giant.userData.update(t, null, 0, 0, 'roar'));
const rider = makeBlockAvatar({ seed: 11, scale: 0.42 / 2.2, skin: 0xf0c8a0, shirt: 'jacket', color: 0x3a6ab0, sleeve: 0x3a6ab0, pants: 0x3a3a3a, hair: { style: 'swoop', color: 0x4a2a1a }, face: {} });
giant.userData.seat.add(rider); applyBlock(rider, { legL: -1.5, legR: -1.5, armLx: -1.0, armRx: -1.0 }); rider.position.y = -2.0 * rider.scale.x;
items[16] = { ...items[5], yaw: 0.75, d: 9 }; items[17] = { ...items[5], yaw: -0.9, d: 9, h: 2.6 };
items[14] = { ...items[6], yaw: -1.45, d: 8.5 }; items[15] = { ...items[6], yaw: -0.6, d: 8.0, h: 2.6 };   // big wyvern views
window.renderAt = function (t) { T.begin(t); const i = Math.round(t), it = items[i]; it.upd(0.6);
  const c = v3(it.o.position.x, it.h, it.lz || 0); const C = { cam: c.clone().add(v3(Math.sin(it.yaw) * it.d, it.d * 0.22, Math.cos(it.yaw) * it.d)), look: c, fov: 50, raw: true };
  return T.finish(t, C, { mood: t >= 16 ? 'night' : t >= 14 ? 'bright' : 'golden' }); };
window.__scene = scene; window.DURATION = 20; window.READY = true;

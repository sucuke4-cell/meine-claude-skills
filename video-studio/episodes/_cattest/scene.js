// cat moves test sheet (meme1): stand, rear, punch, kick, loaf, lick, sit, trot — stills only
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { v3, makeSky } from '../../shared/world_kit.js';
import { beast } from '../../shared/creature_kit.js';
import { setupStage, storyTools } from '../../shared/story_kit.js';
const stage = await setupStage(TL); const { scene } = stage; const sky = makeSky(0x6aa6ee, 0xffe2c4, 2600); scene.add(sky); stage.sky = sky;
const fl = new THREE.Mesh(new THREE.PlaneGeometry(3000, 3000), new THREE.MeshStandardMaterial({ color: 0x6a8a5e })); fl.rotation.x = -Math.PI / 2; scene.add(fl);
const T = storyTools(stage, TL, {});
const MODES = ['stand', 'rear', 'punch', 'kick', 'loaf', 'lick', 'sit', 'trot'];
const cats = MODES.map((m, i) => { const c = beast({ kind: 'cat', color: 0xe8862a, seed: 7 }); c.scale.setScalar(1.6); scene.add(c); return c; });
window.renderAt = function (t) { T.begin(t); const i = Math.min(MODES.length - 1, Math.floor(t)), yaw = (t % 1) > 0.5 ? 1.2 : 0.5;
  cats.forEach((c, j) => c.visible = j === i); const c = cats[i]; c.userData.update(0.37 + t, v3(0, 0, 0), yaw, 0.3, MODES[i], 1);
  const C = { cam: v3(2.4, 0.9, 2.4), look: v3(0, 0.45, 0), fov: 50, raw: true }; return T.finish(t, C, { mood: 'bright' }); };
window.__scene = scene; window.DURATION = 8; window.READY = true;

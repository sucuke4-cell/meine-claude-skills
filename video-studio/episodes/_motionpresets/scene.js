// motion-presets test sheet: 10 sticker entrance families (top) + 3D springs (bouncy / wobbly / heavy drop) + decay slide (bottom)
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { v3, makeSky, mat } from '../../shared/world_kit.js';
import { setupStage, storyTools } from '../../shared/story_kit.js';
import { NAMES, spring, land, SPRING, decay, enter, apply3D } from '../../shared/motion_presets.js';
const stage = await setupStage(TL); const { scene } = stage; const sky = makeSky(0x6aa6ee, 0xffe2c4, 2600); scene.add(sky); stage.sky = sky;
const fl = new THREE.Mesh(new THREE.PlaneGeometry(300, 300), new THREE.MeshStandardMaterial({ color: 0x7aa86e })); fl.rotation.x = -Math.PI / 2; scene.add(fl);
const T = storyTools(stage, TL, {});
const cubes = [0xff5a8a, 0xffd24a, 0x5ad0ff, 0x7dffa8].map((c, i) => { const m = new THREE.Mesh(new THREE.BoxGeometry(0.8, 0.8, 0.8), mat(c)); m.castShadow = true; scene.add(m); return m; });
window.renderAt = function (t) { T.begin(t);
  NAMES.forEach((n, i) => T.S('s' + i, n.toUpperCase(), null, 0.3, { x: 280 + (i % 2) * 520, y: 260 + Math.floor(i / 2) * 150, dur: 1.6, size: 62, anim: n, dir: i % 2 ? 'R' : 'L', out: n }));
  ['bouncy', 'wobbly', 'heavy'].forEach((k, i) => { cubes[i].position.set(-2.0 + i * 2.0, land(t, 0.3, 4, 0.4, SPRING[k]), 0); });
  cubes[3].position.set(decay(t, 0.3, -3, 9, { deceleration: 0.997 }), 0.4, 2.2);
  const C = { cam: v3(0, 2.6, 11.5), look: v3(0, 1.6, 0), fov: 52, raw: true }; return T.finish(t, C, { mood: 'bright' }); };
window.__scene = scene; window.DURATION = 3; window.READY = true;

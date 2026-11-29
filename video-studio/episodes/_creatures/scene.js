// creature_kit showcase / test scene (creature-craft skill)
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { v3, makeSky } from '../../shared/world_kit.js';
import { horse2, beast, bird, dragon, ghost, troll } from '../../shared/creature_kit.js';
import { horse } from '../../shared/life_kit.js';
import { TEX } from '../../shared/prop_kit.js';
import { rimShade } from '../../shared/light_kit.js';
import { setupStage, storyTools } from '../../shared/story_kit.js';
const stage = await setupStage(TL); const { scene } = stage;
const sky = makeSky(0x4a90e0, 0xf0f6ff, 2600); scene.add(sky); stage.sky = sky;
const ground = new THREE.Mesh(new THREE.PlaneGeometry(120, 120), new THREE.MeshStandardMaterial({ color: 0x6aa84a, roughness: 1 })); ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; ground.userData.noBlock = true; scene.add(ground);
const H = horse2(0x3a3038, { eyes: 0xff7a2a, saddle: 0x4a1a2a, seed: 2 }); scene.add(H);                  // rider1's steed, new version
const H2 = horse2(0x8a5a32, { seed: 3, socks: true, mane: 0x2a1a10, saddle: false }); H2.position.set(-5, 0, -4); H2.rotation.y = 0.9; scene.add(H2);
const old = horse(0x1a1418, { eyes: 0xff7a2a, saddle: 0x4a1a2a }); old.position.set(-60, 0, 0); scene.add(old);
const W = beast({ kind: 'wolf', seed: 1 }); W.position.set(-12, 0, 0); scene.add(W); const F = beast({ kind: 'fox', seed: 2 }); F.position.set(-10.5, 0, 0.6); F.rotation.y = -0.5; scene.add(F);
const D = beast({ kind: 'dog', seed: 3 }); D.position.set(-13.4, 0, 0.8); D.rotation.y = 0.4; scene.add(D); const C = beast({ kind: 'cat', seed: 4 }); C.position.set(-11.2, 0, 1.6); scene.add(C); const B = beast({ kind: 'bear', seed: 5 }); B.position.set(-15.5, 0, -1); B.rotation.y = 0.5; scene.add(B);
const dr = dragon({ seed: 1 }); dr.position.set(25, 0, -4); dr.rotation.y = -0.5; scene.add(dr);
const gh = ghost(); gh.position.set(38, 0, 0); scene.add(gh); const tr = troll(); tr.position.set(42, 0, 0); tr.rotation.y = -0.4; scene.add(tr);
const cr = bird({ kind: 'crow' }); cr.position.set(46, 1.2, 1); scene.add(cr); const ow = bird({ kind: 'owl' }); ow.position.set(47, 1.2, 1); ow.rotation.y = -0.4; scene.add(ow);
[H, H2, W, F, D, C, B, dr, tr, cr, ow].forEach(c => rimShade(c)); rimShade(old);
const fill = new THREE.PointLight(0xdde6ff, 0, 30, 1.2); scene.add(fill);
const T = storyTools(stage, TL, {}); const { shots, objCam } = T; const all = [H, H2, W, F, D, C, B, dr, gh, tr, cr, ow, old];
window.renderAt = function (t) { T.begin(t); all.forEach((c, i) => c.userData.update(t, null, null, 0, c === dr ? 'roar' : c === gh ? 'boo' : undefined, 0.6));
  const C2 = shots(t, 0, [[1, objCam(v3(0.2, 2.3, 0.6), -1.45, 9.5, 0.4, 44, 0.05)], [2, objCam(v3(-59.8, 2.3, 0.6), -1.45, 9.5, 0.4, 44, 0.05)], [3, objCam(v3(-12.6, 0.6, 0.6), 0.9, 5.4, 0.7, 44, 0.05)], [4, objCam(v3(25, 2.5, -4), -1.4, 12, 2.0, 48, 0.05)], [5, objCam(v3(42, 1.6, 0.6), 0.3, 7.5, 0.3, 46, 0.05)], [99, objCam(v3(0, 3.6, 2.6), 1.0, 3.6, 0.2, 44, 0.05)]]);
  fill.intensity = 40; fill.position.copy(C2.cam).add(v3(0, 1.5, 0)); return T.finish(t, C2, { mood: 'bright' }); };
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;

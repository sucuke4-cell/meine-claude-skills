// hand_kit test: sword (fist), lantern (hang), cup (palm), crate (carry front), letter (pinch), toss
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { v3, makeSky, mat } from '../../shared/world_kit.js';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { TEX, crate, lantern, bread } from '../../shared/prop_kit.js';
import * as M from '../../shared/move_kit.js';
import { grip, carry, toss, handPos } from '../../shared/hand_kit.js';
import { setupStage, storyTools } from '../../shared/story_kit.js';
const stage = await setupStage(TL); const { scene } = stage; const sky = makeSky(0x6ab0f0, 0xf0f6ff, 2600); scene.add(sky); stage.sky = sky;
const g = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), new THREE.MeshStandardMaterial({ map: TEX.cobble(0x9a948a, 2, 10), roughness: 0.9 })); g.rotation.x = -Math.PI / 2; g.receiveShadow = true; g.userData.noBlock = true; scene.add(g);
const mk = (c, x) => { const a = makeBlockAvatar({ seed: x + 9, scale: 0.5, skin: 0xe0ac69, shirt: 'jacket', color: c, sleeve: c, pants: 0x3a3a4a, hair: { style: 'swoop', color: 0x3a2a1a } }); a.userData.noBlock = true; scene.add(a); return a; };
const avs = [0x3a8ad8, 0xd84a4a, 0x3aa86a, 0xd8a03a, 0x8a5ad8].map((c, i) => mk(c, i));
const sword = new THREE.Group(); { const bl = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.9, 0.02), mat(0xd8dce4, { metalness: 0.9, roughness: 0.25 })); bl.position.y = 0.6; sword.add(bl); const gd = new THREE.Mesh(new THREE.BoxGeometry(0.28, 0.04, 0.06), mat(0xc8a040, { metalness: 0.8 })); gd.position.y = 0.15; sword.add(gd); const hd = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.22, 8), mat(0x4a2a1a)); hd.position.y = 0.03; sword.add(hd); }
const lamp = lantern({ wall: true }); lamp.children[0].visible = false; const cup = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.06, 0.14, 14), mat(0xf4f0e8)); cup.geometry.translate(0, 0.07, 0);
const box = crate(0.55, 3); const letter = new THREE.Mesh(new THREE.PlaneGeometry(0.22, 0.15), mat(0xfbf4e0, { side: THREE.DoubleSide })); const ball = bread(0.3);
[sword, lamp, cup, box, letter, ball].forEach(p => scene.add(p));
const T = storyTools(stage, TL, {});
window.renderAt = function (t) { T.begin(t);
  avs.forEach((a, i) => T.put(a, (i - 2) * 2.8, 0, 0));
  T.act(avs[0], 'determined', M.move('point', 0.6, 0), 0.3); grip(avs[0], sword, { kind: 'fist' });
  T.act(avs[1], 'smile', { armRx: -0.25 }, 0.3); grip(avs[1], lamp, { kind: 'hang' });
  T.act(avs[2], 'smile', { armRx: -1.25, armRz: 0.25 }, 0.3); grip(avs[2], cup, { kind: 'palm' });
  T.act(avs[3], 'smile', M.move('carry', t, 0), 0.3); carry(avs[3], box, { kind: 'front', size: 1 });
  T.act(avs[4], 'smile', M.move('throwIt', 0.2 + (t % 1.2), 0), 0.3);
  if (t < 3) grip(avs[4], letter, { kind: 'pinch' }); else grip(avs[4], letter, { kind: 'pinch', hand: 'L' });
  const from = handPos(avs[4]); toss(scene, ball, from, v3(9, 0.2, 2), t, 1.0, 0.9, { height: 1.4, size: 1.6 }); if (t < 1.0) grip(avs[4], ball, { kind: 'palm' });
  const C = { cam: v3(0.5, 3.0, 24), look: v3(0, 1.5, 0), fov: 50, raw: true }; return T.finish(t, C, { mood: 'bright' }); };
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;

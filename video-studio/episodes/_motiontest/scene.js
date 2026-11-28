// Motion + life kit demo: a kid walks in (accel/brake, feet synced), stops with settle, waves (anticipation + overshoot),
// gets surprised by a bouncing ball (take + squash), blinks and breathes; the street is alive around him.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { makeBlockAvatar, setBlockFace } from '../../shared/avatars_block.js';
import { v3, setupRenderer, setupComposer, makeSky, cloudField, ground, contactShadow, treeRound, building } from '../../shared/world_kit.js';
import { streetLamp } from '../../shared/interior_kit.js';
import { idle, walk, travel, gestureW, take, mixPose, addPose, applyBlock, faceFrame, bounce, camBreath, E, turnTo } from '../../shared/motion_kit.js';
import { birds, windSway, smoke, flag, bunting, walker, car, dog, leaves, motes, butterflies, updateAll } from '../../shared/life_kit.js';
const W = 1080, H = 1920; const renderer = setupRenderer(W, H); const scene = new THREE.Scene();
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.3;
const camera = new THREE.PerspectiveCamera(48, W / H, 0.1, 500); const { composer } = setupComposer(renderer, scene, camera, W, H);
scene.add(new THREE.HemisphereLight(0xe0f0ff, 0x4a5a3a, 1.25)); const sun = new THREE.DirectionalLight(0xfff0d8, 2.5); sun.position.set(12, 22, 16); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -20, right: 20, top: 20, bottom: -20 }); scene.add(sun);
scene.add(makeSky(0x6ab8f0, 0xe8f4ff)); const clouds = cloudField(8, 120, 40, 2); scene.add(clouds); scene.add(ground(200, 200, 'grass', 0x6aa84a, 0x5a9a3e, 24));
const road = new THREE.Mesh(new THREE.PlaneGeometry(60, 6), new THREE.MeshStandardMaterial({ color: 0x5a5e66, roughness: 0.95 })); road.rotation.x = -Math.PI / 2; road.position.set(0, 0.02, -6); scene.add(road);
const life = [];
[[-9, -14], [0, -14], [9, -14]].forEach(([x, z], i) => { const b = building({ w: 6, h: 5, d: 5, wallColor: [0xe8b4a0, 0xa0c8e8, 0xf0d890][i], roofColor: 0x6a4a3a, chimney: true, seed: i + 3 }); b.scale.setScalar(1.4); b.position.set(x, 0, z); scene.add(b); });

const sm = smoke(v3(-6.6, 10.4, -15.5), { height: 5, count: 14 }); scene.add(sm); life.push(sm);
for (let i = 0; i < 6; i++) { const t = treeRound(i + 2, 1.0); t.position.set(-14 + i * 5.6, 0, -9.5); scene.add(t); life.push(windSway(t, i)); }
const fl = flag({ color: 0xe84a5f, pole: 5 }); fl.position.set(5.5, 0, -3); scene.add(fl); life.push(fl);
const bt = bunting(v3(-8, 5, -9), v3(8, 5, -9), { count: 18 }); scene.add(bt); life.push(bt);
const L = streetLamp(); L.scale.setScalar(1.5); L.position.set(-4, 0, -2.6); scene.add(L);
const bf = butterflies(3, v3(-3, 1.6, 1), 2.2); scene.add(bf); life.push(bf);
const bd = birds(6, v3(0, 16, -25), 12); scene.add(bd); life.push(bd);
const lv = leaves(28, { x0: -8, x1: 8, y0: 0, y1: 9, z0: -6, z1: 4 }); scene.add(lv); life.push(lv);
const mo = motes(45, { x0: -6, x1: 6, y0: 0.5, y1: 5, z0: -3, z1: 5 }, 0xfff8e0, 0.035); scene.add(mo); life.push(mo);
const mk = (o) => { const a = makeBlockAvatar(o); a.add(contactShadow(1.7 / a.scale.x)); scene.add(a); return a; };
const w1 = mk({ seed: 11, scale: 0.55, skin: 0xe0ac69, shirt: 'jacket', color: 0x4a6a9a, pants: 0x2a2a3a, hair: { style: 'bob', color: 0x3a2a1a } });
const w2 = mk({ seed: 12, scale: 0.58, skin: 0x8d5524, shirt: 'coat', color: 0x8a5a3a, pants: 0x3a3a3a, hair: { style: 'slick', color: 0x1a1010 }, hat: 'cap', hatColor: 0x2a4a6a });
life.push(walker(w1, [v3(-12, 0, -3.5), v3(12, 0, -3.5)].concat([v3(12, 0, -2.8), v3(-12, 0, -2.8)]), 1.1, 1, applyBlock), walker(w2, [v3(10, 0, -8.6), v3(-10, 0, -8.6), v3(-10, 0, -8.0), v3(10, 0, -8.0)], 1.3, 2, applyBlock));
const cr = car(0xd04a3a, 1); scene.add(cr); const pup = dog(0xc88a4a, 1); scene.add(pup);
const kid = mk({ seed: 1, scale: 0.46, skin: 0xc68642, shirt: 'tee', color: 0x3ab0a0, stripe: 0xffffff, pants: 0x4a5a7a, shoes: 0xe8e4dc, hair: { style: 'curly', color: 0x2a1a10 }, face: { freckles: true } });
const ball = new THREE.Mesh(new THREE.SphereGeometry(0.28, 24, 16), new THREE.MeshStandardMaterial({ color: 0xff5a3a, roughness: 0.4 })); ball.castShadow = true; scene.add(ball);
window.DURATION = 7; window.READY = true;
window.renderAt = (t) => {
  updateAll(life, t); clouds.position.x = t * 0.4; cr.userData.drive(t, -30, 30, -5.2, 7, 1);
  const dd = travel(t, 0.2, 3.0, 5); pup.userData.update(t, v3(-4.6 + dd * 0.7, 0, 2.6), Math.PI / 2, dd * 0.9, t > 3.2 ? 'sit' : 'trot');
  // hero: walk in 0.2–3.2 s (accel + brake), feet synced to distance; then idle + wave at 3.6; ball surprise at 5.2
  const d = travel(t, 0.2, 3.0, 4.2); kid.position.set(-3.6 + d, 0, 1.6); const walking = t > 0.2 && t < 3.2;
  const tr = turnTo(t, 3.25, Math.PI / 2, 0.15); kid.rotation.y = t < 3.25 ? Math.PI / 2 : tr.bodyYaw;
  const speedK = walking ? Math.min(1, Math.min(t - 0.2, 3.2 - t) / 0.5 + 0.2) : 0;
  let pose = addPose(idle(t, 1), mixPose({}, walk(d, 2.4 * 0.46), speedK), t > 3.25 ? { headY: tr.headY } : {});
  pose = mixPose(pose, addPose(pose, { armRz: -2.5, armRx: -0.2, headZ: 0.12, bodyZ: 0.05 }), gestureW(t, 3.6, 0.9));
  if (t > 3.7 && t < 4.8) pose.armRz += Math.sin((t - 3.7) * 14) * 0.25 * gestureW(t, 3.6, 0.9); // wave wrist-ish
  pose = addPose(pose, take(t, 5.25, 1.2));
  applyBlock(kid, pose); setBlockFace(kid, faceFrame(t > 5.25 ? 'surprise' : t > 3.4 ? 'beam' : 'smile', t, false, 1));
  [w1, w2].forEach((a, i) => setBlockFace(a, faceFrame('smile', t, false, i + 5)));
  const bb = bounce(t, 4.9, 3.2); ball.position.set(1.6 - Math.max(0, t - 4.9) * 0.3, 0.28 + bb.y, 2.4); ball.scale.set(bb.sx, bb.sy, bb.sx); ball.rotation.z = Math.max(0, t - 4.9) * 2;
  // camera: slow push-in (ease), tiny handheld breathing
  const u = E.inOut(t / 7); camera.position.copy(v3(-0.8, 2.6, 12.5 - u * 2.4)).add(camBreath(t, 0.02)); camera.lookAt(-0.6, 2.0, 0.6); camera.updateMatrixWorld();
  composer.render();
};

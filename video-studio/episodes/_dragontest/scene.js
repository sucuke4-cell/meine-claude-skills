const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { v3, makeSky } from '../../shared/world_kit.js';
import { westernDragon, dragonKin } from '../../shared/creature_kit.js';
import { setupStage, storyTools } from '../../shared/story_kit.js';
const stage = await setupStage(TL); const { scene } = stage; const sky = makeSky(0x5a5e66, 0x8a8e96, 2600); scene.add(sky); stage.sky = sky;
const fl = new THREE.Mesh(new THREE.PlaneGeometry(80, 80), new THREE.MeshStandardMaterial({ color: 0x6a6e74 })); fl.rotation.x = -Math.PI / 2; scene.add(fl);
const dr = westernDragon({ scale: 1 }); scene.add(dr); const kin = dragonKin({ scale: 1, sword: true }); scene.add(kin);
const T = storyTools(stage, TL, {});
// 0-3: dragon (3/4 front, side, front, roar)   4-6: kin (front, 3/4, side)
const ROCK = new THREE.MeshStandardMaterial({ color: 0x5a5650, flatShading: true, roughness: 0.95 }); for (let i = 0; i < 14; i++) { const r = new THREE.Mesh(new THREE.IcosahedronGeometry(0.6 + (i * 37 % 10) / 6, 0), ROCK); r.position.set(-14 + i * 2.1, 0.2, -9 - (i * 13 % 5)); r.scale.y = 0.6; scene.add(r); }
window.renderAt = function (t) { if (t > 8) { T.begin(t); dr.visible = kin.visible = true; dr.userData.update(0.6, v3(-1.6, 0, -1.5), 0.5, 0, 'roar'); dr.scale.setScalar(1.5);
    kin.userData.update(0.6, v3(2.4, 0, 2.2), -0.35, 0, 'stand', 1, { armR: -0.4, elbowR: -1.3, armL: 0.2 }); kin.scale.setScalar(1.15);
    return T.finish(t, { cam: v3(1.8, 3.2, 12.5), look: v3(0.6, 3.0, -0.5), fov: 55, raw: true }, { mood: 'golden' }); }
  dr.scale.setScalar(1); kin.scale.setScalar(1); T.begin(t); const i = Math.round(t); dr.visible = i < 4; kin.visible = i >= 4;
  dr.userData.update(0.6, v3(0, 0, 0), 0, 0, i === 3 ? 'roar' : 'stand'); kin.userData.update(0.6, v3(0, 0, 0), 0, 0, 'stand', 1, { armR: -0.5, elbowR: -1.2 });
  const a = [0.75, 1.57, 0.05, 0.6, 0.15, 0.7, 1.57][i], d = i < 4 ? 9 : 7.2, ly = i < 4 ? 2.4 : 1.55;
  const C = { cam: v3(Math.sin(a) * d, ly + 0.8, Math.cos(a) * d), look: v3(0, ly, i < 4 ? -0.3 : 0), fov: i < 4 ? 50 : 42, raw: true }; return T.finish(t, C, { mood: 'bright' }); };
window.__scene = scene; window.DURATION = 10; window.READY = true;

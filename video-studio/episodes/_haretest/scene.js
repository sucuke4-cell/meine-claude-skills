// hare model check: t=0 front, 1 three-quarter, 2 side, 3 on all fours (side), 4 groom, 5 head close-up
import * as THREE from 'three';
import { setupStage } from '../../shared/story_kit.js';
import { hare } from '../../shared/hare_kit.js';
const stage = await setupStage({ vo: {} }, { far: 60, mood: 'bright', shadowSize: 1.5, vibrance: 0.1 }); const { scene, camera, composer, rig } = stage; camera.near = 0.01;
const fl = new THREE.Mesh(new THREE.PlaneGeometry(6, 6), new THREE.MeshStandardMaterial({ color: 0x8a8070 })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; scene.add(fl);
const wall = new THREE.Mesh(new THREE.PlaneGeometry(6, 3), new THREE.MeshStandardMaterial({ color: 0xd8d4cc })); wall.position.set(0, 1.5, -1); scene.add(wall);
const H = hare({ seed: 5 }); scene.add(H);
window.renderAt = t => { const k = Math.round(t); H.rotation.y = [0, 0.7, 1.57, 1.57, 0, 0][k];
  H.userData.pose({ up: k === 3 ? 0 : 1, groom: k === 4 ? 1 : 0, chew: true }, 0.3);
  const d = k === 5 ? 0.35 : 1.25; camera.position.set(0, k === 5 ? 0.45 : 0.4, d); camera.lookAt(0, k === 5 ? 0.45 : 0.32, 0); camera.fov = 50; camera.updateProjectionMatrix();
  rig.update(camera, new THREE.Vector3(0, 0.3, 0), 'bright'); composer.render(); };
window.DURATION = 6; window.READY = true;

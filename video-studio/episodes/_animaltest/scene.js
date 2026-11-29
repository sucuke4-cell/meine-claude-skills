import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { makeBlockAvatar, setBlockFace } from '../../shared/avatars_block.js';
import { v3, setupRenderer, setupComposer, ground } from '../../shared/world_kit.js';
import { lightRig, rimShade } from '../../shared/light_kit.js';
const renderer = setupRenderer(1080, 1920); const scene = new THREE.Scene(); scene.background = new THREE.Color(0x8ab8e0);
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.3;
const camera = new THREE.PerspectiveCamera(40, 1080 / 1920, 0.1, 500); const { composer } = setupComposer(renderer, scene, camera, 1080, 1920);
const rig = lightRig(scene, { mood: 'bright' }); scene.add(ground(60, 60, 'grass'));
const L = [
  { skin: 0x8a8a96, animal: { kind: 'wolf', light: 0xe0e0e8 }, shirt: 'tee', color: 0x3a6ad0, pants: 0x2a2a3a, scale: 0.4 },
  { skin: 0xb0b0b8, animal: { kind: 'wolf', light: 0xf0f0f0 }, shirt: 'jacket', color: 0x8a4a6a, pants: 0x4a3a4a, glasses: 'round', scarf: 0xd8a040, scale: 0.5 },
  { skin: 0xd8b8a0, shirt: 'tee', color: 0xf4f0e8, pants: 0x3a3a5a, hair: { style: 'bob', color: 0x6a3a1a }, hat: 'hood', hatColor: 0xd82a2a, cape: 0xd82a2a, scale: 0.44, face: { lashes: true } },
  { skin: 0xd8702a, animal: { kind: 'fox', light: 0xf8f0e8 }, shirt: 'tee', color: 0x2a8a5a, pants: 0x3a3a3a, scale: 0.44 },
  { skin: 0x7a5236, animal: { kind: 'bear' }, shirt: 'tee', color: 0xd8a040, pants: 0x3a3a5a, scale: 0.5 },
  { skin: 0xe8e4e0, animal: { kind: 'rabbit', inner: 0xf0b0c0 }, shirt: 'tee', color: 0x9a6ad0, pants: 0x3a3a5a, scale: 0.4 },
];
L.forEach((o, i) => { const a = makeBlockAvatar({ seed: i, shoes: 0x3a2a1a, ...o }); a.position.set((i % 3 - 1) * 2.4, 0, Math.floor(i / 3) * -3.2); scene.add(a); rimShade(a); setBlockFace(a, ['smile', 'beam', 'grin', 'smug', 'surprise', 'scared'][i]); a.rotation.y = 0.35; });
window.renderAt = () => { camera.position.set(-0.2, 2.6, 5.2); camera.lookAt(0.6, 1.9, 0); rig.update(camera, v3(0, 1.5, -1.5)); composer.render(); return true; };
window.DURATION = 1; window.READY = true;

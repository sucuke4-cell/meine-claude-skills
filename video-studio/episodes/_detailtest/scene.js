import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { makeBlockAvatar, setBlockFace } from '../../shared/avatars_block.js';
import { v3, setupRenderer, setupComposer, makeSky, cloudField, ground, contactShadow, building, treeRound } from '../../shared/world_kit.js';
import { TEX, texMat, grassTufts, scatter } from '../../shared/detail_kit.js';
import { idle, applyBlock } from '../../shared/motion_kit.js';
import { dog } from '../../shared/life_kit.js';
import { streetLamp } from '../../shared/interior_kit.js';
const W = 1080, H = 1920; const renderer = setupRenderer(W, H); const scene = new THREE.Scene();
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.35;
const camera = new THREE.PerspectiveCamera(40, W / H, 0.1, 800); const { composer, vignette } = setupComposer(renderer, scene, camera, W, H);
scene.add(new THREE.HemisphereLight(0xe0f0ff, 0x5a5a3a, 1.15)); const sun = new THREE.DirectionalLight(0xfff0d8, 2.8); sun.position.set(10, 16, 12); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -16, right: 16, top: 16, bottom: -16 }); scene.add(sun);
const fill = new THREE.DirectionalLight(0xfff2e4, 0.7); fill.position.set(0, 3, 10); scene.add(fill);
scene.add(makeSky(0x4aa8f0, 0xe8f4ff, 400)); scene.add(cloudField(8, 160, 40, 3)); scene.fog = new THREE.Fog(0xd8e8f4, 40, 220);
scene.add(ground(200, 200, 'grass', 0x5aa040, 0x3a7a34));
const road = new THREE.Mesh(new THREE.PlaneGeometry(60, 7), texMat(TEX.asphalt(), 6, 0.7)); road.rotation.x = -Math.PI / 2; road.position.set(0, 0.02, -6); road.receiveShadow = true; scene.add(road);
const walk = new THREE.Mesh(new THREE.BoxGeometry(60, 0.16, 3.2), texMat(TEX.sidewalk(), 15, 0.8)); walk.position.set(0, 0.08, -1.0); walk.receiveShadow = true; scene.add(walk);
const kerb = new THREE.Mesh(new THREE.BoxGeometry(60, 0.2, 0.25), new THREE.MeshStandardMaterial({ color: 0xc8c4b8, roughness: 0.8 })); kerb.position.set(0, 0.1, -2.6); scene.add(kerb);
[[-8, 0xa8d0e8, 'siding', 0x8a4a3a], [0, 0xa85a40, 'brick', 0x3a4a5a], [8, 0xf0e0c8, 'plaster', 0x6a4a6a]].forEach(([x, c, wall, rc], i) => { const b = building({ w: 6, h: 4.6, d: 5, wallColor: c, roofColor: rc, roofKind: i % 2 ? 'hip' : 'gable', wall, windowRows: 2, windowCols: 2, lit: 0.3, chimney: true, seed: 40 + i }); b.scale.setScalar(1.4); b.position.set(x, 0, -14); scene.add(b); });
scene.add(grassTufts(900, { x0: -14, x1: 14, z0: 0.6, z1: 9 }, { flowers: 0.2 })); scene.add(scatter(160, { x0: -14, x1: 14, z0: -2.4, z1: 0.4 }, { flat: true, colors: [0xc8902a, 0xa85a2a, 0xd8b040, 0x8a8478] }));
for (let i = 0; i < 4; i++) { const t = treeRound(i + 3, 1.0); t.position.set(-12 + i * 8, 0, 3 + (i % 2) * 2); scene.add(t); } const L = streetLamp(); L.scale.setScalar(1.5); L.position.set(-3.5, 0.16, -2.2); scene.add(L);
const P = [['swoop', 0x3a2214, 0xc68642], ['curly', 0x1a1010, 0x8d5524], ['ponytail', 0xc8602a, 0xf2d2b4], ['long', 0xf0d070, 0xe0ac69], ['slick', 0x2a2a2a, 0xf2d2b4], ['bob', 0x6a3a1a, 0xc68642], ['bun', 0x1a1010, 0x6b4226], ['pixie', 0xe85a8a, 0xf2d2b4]];
const AV = P.map(([style, hc, sk], i) => { const a = makeBlockAvatar({ seed: i + 1, scale: 0.5, skin: sk, shirt: ['tee', 'puffer', 'jacket', 'coat', 'suit', 'tee', 'tunic', 'tee'][i], color: [0xf0b030, 0x3a9a6a, 0x4a7ab0, 0xe87a9a, 0x2a2a3a, 0x9a7ad0, 0xd84a3a, 0x3ab0a0][i], sleeve: null, tie: 0xe8c040, stripe: i === 7 ? 0xffffff : null, pants: [0x3a4a6a, 0x2a2a3a, 0x5a4a32][i % 3], shoes: [0xe84a4a, 0x2a2a2a, 0xffffff, 0x8a5a3a][i % 4], hair: { style, color: hc }, face: { lashes: [2, 3, 5, 6, 7].includes(i), freckles: i === 2 } }); a.add(contactShadow(1.7 / 0.5)); scene.add(a); return a; });
const old = makeBlockAvatar({ seed: 1, scale: 0.5, skin: 0xc68642, shirt: 'tee', color: 0xf0b030, pants: 0x3a4a6a, shoes: 0xe84a4a, hair: { style: 'swoop', color: 0x3a2214, blocky: true } }); scene.add(old);
const pup = dog(0xd8a060, 3, { collar: 0x3a6ad0 }); pup.scale.setScalar(1.2); scene.add(pup);
window.DURATION = 3; window.READY = true;
window.renderAt = t => {
  AV.forEach(a => a.visible = false); old.visible = false; pup.visible = false;
  const put = (a, x, z, ry, face = 'smile') => { a.visible = true; a.position.set(x, 0.16, z); a.rotation.y = ry; applyBlock(a, idle(1.3, a.userData.P.o.seed)); setBlockFace(a, face); };
  if (t < 1) { // BEFORE / AFTER hair close-up
    put(old, -0.75, 0.2, 0.25); put(AV[0], 0.75, 0.2, -0.25, 'beam'); camera.position.set(0, 2.5, 5.6); camera.lookAt(0, 2.2, 0); camera.fov = 40; camera.updateProjectionMatrix(); }
  else if (t < 2) { // hair lineup
    [0, 1, 2, 3, 4, 5, 6, 7].forEach(i => put(AV[i], -1.65 + (i % 4) * 1.1, i < 4 ? 1.4 : -0.9, (i % 2 ? -1 : 1) * 0.35 + (i < 4 ? 0 : 0.0), ['smile', 'grin', 'beam', 'smug', 'stern', 'laugh', 'worried', 'love'][i]));
    camera.position.set(0, 3.4, 7.6); camera.lookAt(0, 2.15, 0.4); camera.fov = 52; camera.updateProjectionMatrix(); }
  else { put(AV[1], -1.6, 1.2, 0.5, 'beam'); put(AV[2], 0.2, 1.6, -0.2, 'smile'); pup.visible = true; pup.position.set(1.6, 0.0, 2.6); pup.rotation.y = -0.6; pup.userData.update(1, null, null, 0, 'sit');
    camera.position.set(1.2, 2.4, 9.5); camera.lookAt(0, 1.6, -3); }
  camera.updateMatrixWorld(); composer.render();
};

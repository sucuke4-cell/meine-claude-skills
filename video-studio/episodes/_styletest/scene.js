// Demo: big procedural world (city_kit) + style passes and overlays (style_kit) + motion/life kits.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { makeBlockAvatar, setBlockFace } from '../../shared/avatars_block.js';
import { v3, setupRenderer, setupComposer, makeSky, cloudField, contactShadow } from '../../shared/world_kit.js';
import { makeWorld } from '../../shared/city_kit.js';
import { addStylePass, splitFlap, kineticTitle, card, hideOverlays, wireReveal } from '../../shared/style_kit.js';
import { idle, walk, applyBlock, faceFrame, E, camBreath, take, addPose } from '../../shared/motion_kit.js';
import { birds, updateAll } from '../../shared/life_kit.js';
import { initHUD, popWord } from '../../shared/hud_kit.js';
const W = 1080, H = 1920; const renderer = setupRenderer(W, H); const scene = new THREE.Scene();
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.3;
const camera = new THREE.PerspectiveCamera(50, W / H, 0.1, 1500); const { composer, bloom } = setupComposer(renderer, scene, camera, W, H); const style = addStylePass(composer, W, H);
const hemi = new THREE.HemisphereLight(0xe0f0ff, 0x4a5a3a, 1.25); scene.add(hemi); const sun = new THREE.DirectionalLight(0xfff0d8, 2.5); sun.position.set(60, 90, 50); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -40, right: 40, top: 40, bottom: -40, far: 300 }); scene.add(sun, sun.target);
const sky = makeSky(0x5ab0f0, 0xe8f4ff, 1200); scene.add(sky); const clouds = cloudField(16, 600, 90, 3); scene.add(clouds);
scene.fog = new THREE.Fog(0xd8e8f4, 120, 900);
const world = makeWorld({ center: v3(0, 0, 0), radius: 190, style: 'town', seed: 7, clear: [] }); scene.add(world.group);
const fl = birds(9, v3(0, 40, -40), 30, 2); scene.add(fl);
initHUD();
const kid = makeBlockAvatar({ seed: 1, scale: 0.46, skin: 0xc68642, shirt: 'tee', color: 0xff7a3a, stripe: 0xffffff, pants: 0x3a4a6a, shoes: 0xf0f0f0, hair: { style: 'curly', color: 0x2a1a10 } }); kid.add(contactShadow(1.7 / 0.46)); scene.add(kid);
const SEG = [[0, 3.4, 'none', 'BIG WORLD'], [3.4, 5.0, 'none', 'STREET LEVEL'], [5.0, 6.4, 'vhs', 'RETRO VHS'], [6.4, 7.8, 'comic', 'COMIC / HALFTONE'], [7.8, 9.2, 'blueprint', 'BLUEPRINT'], [9.2, 10.6, 'hologram', 'HOLOGRAPHIC'], [10.6, 11.8, 'pixel', 'PIXEL ART'], [11.8, 13.2, 'neon', 'NEON NIGHT'], [13.2, 14.4, 'ascii', 'ASCII'], [14.4, 16, 'none', 'KINETIC TYPE']];
window.DURATION = 16; window.READY = true;
window.renderAt = t => {
  const [a, b, sty, label] = SEG.find(s => t >= s[0] && t < s[1]) || SEG[SEG.length - 1]; const u = (t - a) / (b - a);
  updateAll([fl], t); clouds.position.x = t * 2; hideOverlays(); world.setNight(sty === 'neon' ? 1 : 0);
  hemi.intensity = sty === 'neon' ? 0.35 : 1.25; sun.intensity = sty === 'neon' ? 0.2 : 2.5; sky.userData.setColors(sty === 'neon' ? 0x0a0a2a : 0x5ab0f0, sty === 'neon' ? 0x3a1a5a : 0xe8f4ff); scene.fog.color.setHex(sty === 'neon' ? 0x1a1030 : 0xd8e8f4);
  // kid walks along the street x=0 toward -z
  const d = t * 1.3; kid.position.set(0.8, 0, 8 - d); kid.rotation.y = Math.PI; let p = addPose(idle(t, 1), walk(d, 2.4 * 0.46)); if (label === 'COMIC / HALFTONE') { kid.rotation.y = Math.PI + 0.3; p = addPose(idle(t, 1), take(t, 6.6)); } applyBlock(kid, p); setBlockFace(kid, faceFrame(label === 'COMIC / HALFTONE' ? 'surprise' : 'smile', t, false, 1));
  let cam, look, fov = 50;
  if (t < 3.4) { const a2 = 0.6 + E.inOut(u) * 0.9; cam = v3(Math.sin(a2) * 150, 95 - u * 30, Math.cos(a2) * 150); look = v3(0, 0, -10); fov = 55; }
  else if (label === 'KINETIC TYPE') { cam = v3(40, 60, 90); look = v3(0, 10, -40); }
  else { const k = kid.position; cam = k.clone().add(v3(-1.4, 2.3, label === 'COMIC / HALFTONE' ? -5.2 : 5.0)).add(camBreath(t, 0.02)); look = k.clone().add(v3(0, 1.5, label === 'COMIC / HALFTONE' ? 0 : -12)); fov = 52; }
  camera.fov = fov; camera.updateProjectionMatrix(); camera.position.copy(cam); camera.lookAt(look); camera.updateMatrixWorld();
  style.set(sty, Math.min(1, (t - a) / 0.15), t); bloom.strength = sty === 'neon' ? 0.9 : 0.3;
  composer.render();
  card('lab', 'brutal', label, t, a, { x: 90, y: 140 });
  if (label === 'COMIC / HALFTONE') card('bub', 'bubble', 'WHAT?!', t, 6.7, { x: 330, y: 560 });
  if (label === 'HOLOGRAPHIC') splitFlap('flap', 36500, t, 9.3, { y: 420, digits: 5 });
  if (label === 'KINETIC TYPE') kineticTitle('kin', ['EVERY', 'STYLE', 'ONE', 'CLICK'], t, 14.5, { y: 620, size: 140, colors: ['#fff', '#ffd24a', '#fff', '#7dffa8'] });
};

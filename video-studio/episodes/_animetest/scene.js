// anime-realism cast test (2026-12-17): face close-ups with many expressions + full body, dark dusk studio with rim light
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { v3, makeSky } from '../../shared/world_kit.js';
import { makeAnimeAvatar } from '../../shared/avatars_anime.js';
import { setBlockFace, poseBlock } from '../../shared/avatars_block.js';
import { setupStage, storyTools } from '../../shared/story_kit.js';
import { addLens } from '../../shared/lens_kit.js';
const stage = await setupStage(TL, { mood: 'duskred' }); const { scene } = stage; const sky = makeSky(0x2a0c10, 0xa83a2a, 2600); scene.add(sky); stage.sky = sky;
const fl = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), new THREE.MeshStandardMaterial({ color: 0x3a3028, roughness: 1 })); fl.rotation.x = -Math.PI / 2; scene.add(fl);
scene.fog = new THREE.Fog(0x5a1a16, 8, 40);
const T = storyTools(stage, TL, {}); const lens = addLens(stage, {});
const kai = makeAnimeAvatar({ seed: 11, skin: 0xf0d0bc, shirt: 'vest', color: 0xa8842e, inner: 0xb8b2a8, sleeve: 0xb8b2a8, sleeveLen: 0.36, pants: 0x262630, shoes: 0x3a3634,
  hair: { style: 'curly', color: 0x1e1a1a }, face: { iris: 0x6a4428 }, scale: 0.3, wear: 0.7 });
const nana = makeAnimeAvatar({ seed: 12, skin: 0xf2d8c8, shirt: 'coat', color: 0xc8b89a, sleeve: 0xc8b89a, pants: 0x5a4a3a, shoes: 0x3a2a20,
  hair: { style: 'bun', color: 0xe8e4e0 }, face: { iris: 0x4a5a6a, age: 0.9, lashes: true }, scale: 0.29, wear: 0.5 });
const ivy = makeAnimeAvatar({ seed: 13, skin: 0xc8a088, shirt: 'jacket', color: 0x3a5a7a, sleeve: 0x3a5a7a, pants: 0x2a2a2a, shoes: 0x5a2a2a,
  hair: { style: 'ponytail', color: 0x2a1a14 }, face: { iris: 0x3a7a4a, lashes: true }, scale: 0.28, wear: 0.6 });
const CAST = [kai, nana, ivy]; scene.add(kai); scene.add(nana); scene.add(ivy);
// shots: [who, expression, glow?, full body?, yaw]
const SHOTS = [[kai, 'smile'], [kai, 'determined'], [kai, 'cry'], [kai, 'shout'], [kai, 'focus', 0x4a9aff], [kai, 'scared'],
  [nana, 'worried'], [nana, 'shout'], [nana, 'sad'], [ivy, 'tearful'], [ivy, 'surprise'], [ivy, 'smug'], ['all'], [kai, 'determined', 0, 1, 0.5]];
window.renderAt = function (t) { T.begin(t); const i = Math.min(SHOTS.length - 1, Math.floor(t)); const [who, ex, glow, full, yaw] = SHOTS[i];
  CAST.forEach(a => { a.visible = false; a.rotation.set(0, 0, 0); a.position.set(0, 0, 0); poseBlock(a, { armLx: 0.05, armRx: 0.05, armLz: -0.06, armRz: 0.06 }); });
  let C;
  if (who === 'all') { [[ivy, -0.75, 'smile'], [kai, 0, 'determined'], [nana, 0.8, 'worried']].forEach(([a, x, e]) => { a.visible = true; a.position.set(x, 0, 0); a.rotation.y = -x * 0.25; setBlockFace(a, e); });
    C = { cam: v3(0, 1.0, 7.6), look: v3(0, 0.85, 0), fov: 40, raw: true }; }
  else { who.visible = true; who.userData.P.o.face.glow = glow || undefined; who.userData.P._e = null; setBlockFace(who, ex); who.rotation.y = yaw ?? 0.25;
    if (ex === 'shout') poseBlock(who, { armLx: -0.4, armRx: -0.4, armLz: -0.3, armRz: 0.3, headX: -0.1 });
    if (full) C = { cam: v3(1.6, 1.0, 4.4), look: v3(0, 0.85, 0), fov: 36, raw: true };
    else { const h = new THREE.Vector3(); who.updateMatrixWorld(true); who.userData.P.head.getWorldPosition(h); C = { cam: h.clone().add(v3(0.35, 0.02, 1.3)), look: h.clone().add(v3(0, -0.06, 0)), fov: 34, raw: true }; lens.set({ t, focusOn: h }); } }
  return T.finish(t, C, { mood: 'duskred' }); };
window.__scene = scene; window.DURATION = 14; window.READY = true;

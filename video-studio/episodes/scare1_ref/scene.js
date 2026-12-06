// scare1 reference sheet — "In this town, you never count the scarecrows." (Wickerby). ONE landscape still with the whole cast + all models.
// Skills: mood-skies (moon, stars, fog layers, horizon), creature-craft (readable night: moon key + warm practical + rim), big-worlds (field to the horizon).
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { v3, makeSky, building, contactShadow, treePine } from '../../shared/world_kit.js';
import { nightSky, horizonRing } from '../../shared/sky_kit.js';
import { fence } from '../../shared/prop_kit.js';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { bird } from '../../shared/creature_kit.js';
import { motes } from '../../shared/life_kit.js';
import { rimShade } from '../../shared/light_kit.js';
import { scarecrow, cornfield } from '../../shared/scarecrow_kit.js';
import { setupStage, storyTools } from '../../shared/story_kit.js';
const stage = await setupStage(TL, { W: 1920, H: 1080, far: 4000 }); const { scene } = stage;
const sky = makeSky(0x0c1632, 0x3a4a78, 3000); scene.add(sky); stage.sky = sky;
const ns = nightSky({ seed: 21, moonAz: 0.36, moonEl: 0.3, moonSize: 0.8 }); scene.add(ns);
scene.fog = new THREE.Fog(0x4a5a80, 18, 120);
const ground = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), new THREE.MeshStandardMaterial({ color: 0x4a4a32, roughness: 1 })); ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; ground.userData.noBlock = true; scene.add(ground);
const path = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 60), new THREE.MeshStandardMaterial({ color: 0x6a5a42, roughness: 1 })); path.rotation.x = -Math.PI / 2; path.position.set(0, 0.01, -20); path.userData.noBlock = true; scene.add(path);
scene.add(cornfield({ x0: -40, x1: 40, z0: -60, z1: -15.5, path: { x: 0, w: 1.4 }, seed: 4 }));
scene.add(horizonRing({ center: v3(0, 0, -20), radius: 260, kind: 'forest', color: 0x1a2a2a, fogColor: 0x3a4a6a, seed: 5 }));
for (const [x, z] of [[-26, -70], [-20, -76], [24, -72], [31, -66]]) { const t = treePine(x * 7 + z, 1.6); t.position.set(x, 0, z); scene.add(t); }
// farmhouse with one warm window (the only warm light — story anchor)
const house = building({ w: 9, h: 5.5, d: 7, wallColor: 0x8a6a5a, roofColor: 0x3a2a2a, wall: 'siding', windowRows: 2, windowCols: 2, lit: 0.9, doorSide: 1, chimney: true, seed: 77 }); house.position.set(-17, 0, -34); house.rotation.y = 0.35; scene.add(house);
const warm = new THREE.PointLight(0xffb060, 18, 30, 1.6); warm.position.set(-15, 3, -29); scene.add(warm);
{ const st = cornfield({ x0: -30, x1: 30, z0: -15, z1: -9, path: { x: 0, w: 1.4 }, seed: 9, color: 0x7a6a3a, rowGap: 0.9, gap: 0.5 }); st.scale.y = 0.18; scene.add(st); }
for (const x of [-9, -5, 5, 9]) { const f = fence(4); f.position.set(x, 0, -7.6); scene.add(f); }
// ---- the scarecrows (#1–#6 old ones, #7 = in Grandpa's yellow raincoat, #8 = the empty post with Jonah's red beanie) ----
const SC = [
  scarecrow({ seed: 1, hat: 'straw', tilt: 0.25 }), scarecrow({ seed: 2, hat: 'straw', tilt: -0.15 }), scarecrow({ seed: 3, hat: 'none', eyes: 'x', tilt: 0.4 }),
  scarecrow({ seed: 4, hat: 'straw', tilt: -0.3 }), scarecrow({ seed: 5, hat: 'straw', tilt: 0.1 }), scarecrow({ seed: 6, hat: 'none', tilt: -0.45 }),
  scarecrow({ seed: 7, hat: 'none', coat: 0xe8b828, pants: 0x3a3a3a, tilt: 0.18, glow: 0.9 }), scarecrow({ seed: 8, empty: true, beanie: 0xc8302a })];
// front row sits in the gaps between the people (screen ratio x/dist), back row higher up the field
const SPOT = [[-8.8, -3.0], [-5.7, -12], [-4.5, -3.0], [5.7, -12], [8.8, -3.0], [-17, -14], [4.5, -3.0], [0, -3.0]];
SC.forEach((s, i) => { s.position.set(SPOT[i][0], 0, SPOT[i][1]); s.rotation.y = -SPOT[i][0] * 0.04; scene.add(s); rimShade(s); });
const crow = bird({ kind: 'crow' }); crow.position.set(-8.8 + 1.0, 2.42, -3.0); crow.rotation.y = 0.6; scene.add(crow); rimShade(crow);
const crow2 = bird({ kind: 'crow', seed: 2 }); crow2.position.set(8.8 - 0.9, 2.42, -3.0); crow2.rotation.y = -0.6; scene.add(crow2); rimShade(crow2);
// dry grass tufts on the dirt (no empty foreground)
{ const R = (i => () => (i = (i * 16807) % 2147483647) / 2147483647)(7); const geo = new THREE.ConeGeometry(0.022, 0.28, 3); const N = 4200; const im = new THREE.InstancedMesh(geo, new THREE.MeshStandardMaterial({ color: 0x8a7a4a, roughness: 1 }), N); const m4 = new THREE.Matrix4(), q = new THREE.Quaternion();
  for (let i = 0; i < N; i++) { let x = (R() - 0.5) * 34, z = -7 + R() * 16; if (Math.abs(x) < 1.6) x += Math.sign(x || 1) * 1.8; q.setFromEuler(new THREE.Euler((R() - 0.5) * 0.6, 0, (R() - 0.5) * 0.6)); const k = 0.5 + R() * 0.8; m4.compose(v3(x, 0.15 * k, z), q, v3(k, k, k)); im.setMatrixAt(i, m4); } im.userData.noBlock = true; scene.add(im); }
const fogMotes = motes(260, { x0: -16, x1: 16, y0: 0.1, y1: 2.6, z0: -16, z1: 5 }, 0xc8d4ff, 0.09, 8); scene.add(fogMotes);
// ---- cast ----
const mk = (name, o) => { const a = makeBlockAvatar({ shoes: 0x2a2a2a, elbows: true, ...o }); a.name = name; a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x * 0.5)); scene.add(a); rimShade(a); return a; };
const jonah = mk('Jonah', { seed: 201, scale: 0.29, skin: 0xf2d4bc, shirt: 'puffer', color: 0x2e5a4a, sleeve: 0x2e5a4a, pants: 0x3a3a4a, hat: 'beanie', hatColor: 0xc8302a, face: { freckles: true } });
const ruth = mk('Ruth', { seed: 202, scale: 0.41, skin: 0xf2d4bc, shirt: 'coat', color: 0x5a4a6a, sleeve: 0x5a4a6a, pants: 0x2a2a34, hair: { style: 'long', color: 0x6a3a22 }, face: { lashes: true } });
const amos = mk('Grandpa Amos', { seed: 203, scale: 0.42, skin: 0xe8c4a8, shirt: 'coat', color: 0xe8b828, sleeve: 0xe8b828, pants: 0x3a3a3a, hair: { style: 'slick', color: 0xa8a8a8 }, face: { beard: 0x9a9a9a } });
const pell = mk('Mrs. Pell', { seed: 204, scale: 0.39, skin: 0xd8b498, shirt: 'coat', color: 0x2a3a3a, sleeve: 0x2a3a3a, pants: 0x2a2a2a, hair: { style: 'bun', color: 0xb8b8b8 }, glasses: 'round', face: { lashes: true } });
const T = storyTools(stage, TL, {}); const { put, act } = T;
const fill = new THREE.PointLight(0xd8e0ff, 0, 30, 1.2); scene.add(fill);
window.renderAt = function (t) { T.begin(t);
  put(amos, -4.7, 1.0, 0.25); put(ruth, -1.55, 1.2, 0.1); put(jonah, 1.35, 2.0, -0.08); put(pell, 4.7, 1.0, -0.25);
  act(amos, 'flat', { armL: -0.15, armR: -0.15 }); act(ruth, 'worried', { armR: -0.5, foreR: -0.9 }); act(jonah, 'scared', { armL: -0.3, armR: -0.3 }); act(pell, 'suspicious', { armL: -0.6, foreL: -1.2 });
  SC.forEach((s, i) => s.userData.update(t, i === 6 ? v3(1.35, 1.5, 2.0) : null, 0.6)); crow.userData.update?.(t); crow2.userData.update?.(t); fogMotes.userData.update?.(t);
  const C = { cam: v3(0, 1.9, 10), look: v3(0, 2.15, -3), fov: 46 };
  fill.intensity = 14; fill.position.set(0, 5, 13);
  return T.finish(t, C, { mood: 'night', night: true, safe: false }); };
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;

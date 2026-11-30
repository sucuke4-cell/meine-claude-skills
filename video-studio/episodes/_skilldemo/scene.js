// demo of the 2026-11-30 skills: auto-frame, body-motion, cinematic-lens, dragon-motion landing + dust, comeback-engine badge + end card
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { v3, makeSky, cloudField, treePine, contactShadow } from '../../shared/world_kit.js';
import { horizonRing } from '../../shared/sky_kit.js';
import { TEX, texMat, grassTufts } from '../../shared/detail_kit.js';
import { westernDragon, DRAGON_TYPES } from '../../shared/creature_kit.js';
import { dragonMove } from '../../shared/dragon_moves.js';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { rimShade } from '../../shared/light_kit.js';
import { frameOn } from '../../shared/frame_kit.js';
import { bodyLife, reactTo, gazeLead } from '../../shared/body_kit.js';
import { addLens, godRays, dustBurst } from '../../shared/lens_kit.js';
import { seriesBadge, endCard } from '../../shared/comeback_kit.js';
import { setupStage, storyTools } from '../../shared/story_kit.js';
const stage = await setupStage(TL); const { scene } = stage; const sky = makeSky(0x4a8ee8, 0xffe0b8, 2600); scene.add(sky); stage.sky = sky; scene.add(cloudField(12, 900, 120, 3));
const gr = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), texMat(TEX.grass(0x5a9a3a), 60, 60)); gr.rotation.x = -Math.PI / 2; scene.add(gr);
scene.add(horizonRing({ center: v3(0, 0, 0), radius: 300, kind: 'hills', color: 0x4a6a4a, fogColor: 0xd8d0c0 })); scene.add(grassTufts(900, { x0: -20, x1: 20, z0: -16, z1: 10 }, { flowers: 0.25, seed: 3 }));
for (const [x, z, s] of [[-9, -12, 1], [8, -14, 2], [-14, -4, 3], [13, -6, 4], [3, -18, 5]]) { const t = treePine(s, 1.3); t.position.set(x, 0, z); scene.add(t); }
const rays = godRays({ pos: v3(-2, 14, -8), dir: v3(0.25, -1, 0.35), length: 18, radius: 1.6, count: 6 }); scene.add(rays);
const dr = westernDragon({ ...DRAGON_TYPES.fire, scale: 1.1, seed: 2 }); scene.add(dr); rimShade(dr);
const kid = makeBlockAvatar({ seed: 41, scale: 0.4, skin: 0xf2d0b0, shirt: 'tee', color: 0x3a8a5a, sleeve: 0x3a8a5a, pants: 0x5a4a3a, hair: { style: 'curly', color: 0xc8702a }, freckles: true, face: {} }); kid.add(contactShadow(1.7 / 0.4)); scene.add(kid); rimShade(kid);
const dust = dustBurst({ pos: v3(0, 0, -3), t0: 4.6, size: 1.4 }); scene.add(dust);
const lens = addLens(stage); const badge = seriesBadge({ series: 'IN THIS TOWN', ep: 13 }); const end = endCard({ t0: 9.4, teaser: 'Tomorrow: the egg that hatched a giant', cta: 'FOLLOW', share: 'Send this to a friend who wants a dragon' });
const T = storyTools(stage, TL, {}); const { put, act } = T;
window.renderAt = function (t) { T.begin(t); rays.userData.update(t); dust.userData.update(t); badge.update(t); end.update(t);
  put(kid, 1.2, 2.2, -0.4, 0); const pose = { ...bodyLife(t, 3, { mood: t < 3 ? 'nervous' : 'proud' }) }; const r = reactTo(t, 4.7, 'startle'); for (const k in r) pose[k] = (pose[k] || 0) + r[k]; const g = gazeLead(t, 3.0, -0.7); for (const k in g) pose[k] = (pose[k] || 0) + g[k];
  act(kid, t < 4.6 ? 'worried' : t < 6 ? 'surprise' : 'beam', pose, 0.6);
  const landK = Math.min(1, Math.max(0, (t - 2.6) / 2.6)); dragonMove(dr, t, { mode: t < 2.6 ? 'fly' : t < 5.2 ? 'land' : t < 7.2 ? 'roar' : 'idle', k: t < 5.2 ? landK : (t - 5.2) / 2, pos: t < 2.6 ? v3(0, 7, -3) : v3(0, 0, -3), yaw: 0.35, look: t > 7.2 ? T.headP(kid) : null });
  let C, lo = { grain: 0.035, ca: 0.3, t };
  if (t < 2.6) { C = frameOn([dr], { dir: 0.6, elev: -0.15, fov: 52 }); lo.blur = { x: 1, y: 0.3, amt: 0.6 }; }                       // fast flight: motion blur
  else if (t < 5.2) C = frameOn([dr, kid], { dir: 0.25, elev: 0.12, fov: 55 });                                                       // landing: both in frame (auto-frame)
  else if (t < 7.2) { C = frameOn([dr.userData.head], { dir: 0.5, elev: 0.0, fov: 40, pad: 1.5 }); lo.focusOn = dr.userData.head.getWorldPosition(v3(0, 0, 0)); }   // roar close-up: background soft (DOF)
  else { C = frameOn([kid], { dir: -0.2, elev: 0.1, fov: 42, pad: 1.6 }); lo.focusOn = T.headP(kid); lo.aperture = 0.004; }          // the kid's reaction, dragon behind out of focus
  lens.set(lo); return T.finish(t, C, { mood: 'golden' }); };
window.__THREE = THREE; window.__scene = scene; window.DURATION = 12; window.READY = true;

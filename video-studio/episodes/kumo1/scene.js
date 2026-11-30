// "Kumo Pass" — noppera-bo folklore; structure inspired by "Mujina" (Hearn, Kwaidan 1904, public domain); new place/cast/ending. humor: light.
// Mountain road at night: shrine stairs + torii at z 0 (left side), the ramen stall far down the road at z -120.
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { v3, mat, makeSky, contactShadow, ground, treePine } from '../../shared/world_kit.js';
import { nightSky, horizonRing } from '../../shared/sky_kit.js';
import { rimShade } from '../../shared/light_kit.js';
import { motes, updateAll } from '../../shared/life_kit.js';
import { torii, toro, stairs, yatai, scooter, chochin } from '../../shared/japan_kit.js';
import { lookAt, flinch, shiver } from '../../shared/acting_kit.js';
import { cuts } from '../../shared/cut_kit.js';
import { E, clamp, lerp, walk, camBreath } from '../../shared/motion_kit.js';
import { setupStage, storyTools, roleHL } from '../../shared/story_kit.js';
const VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur;
const stage = await setupStage(TL); const { scene, camera } = stage;
const sky = makeSky(0x070c1e, 0x1e2a48, 2600); scene.add(sky); stage.sky = sky; scene.fog = new THREE.Fog(0x1a2238, 18, 120);
const ns = nightSky({ seed: 21, moonAz: 0.9, moonEl: 0.25, moonSize: 1.1, shooting: 0 }); scene.add(ns);
scene.add(horizonRing({ center: v3(0, 0, -60), radius: 200, kind: 'mountains', fogColor: 0x1a2238 }));
const S16 = o => { o.scale.setScalar(1.6); return o; };

// ================= ROAD + FOREST =================
const grass = ground(400, 400, 'grass', 0x26382a, 0x1e2e22, 50); scene.add(grass);
const road = new THREE.Mesh(new THREE.PlaneGeometry(7, 400), mat(0x2a2a2e, { roughness: 0.95 })); road.rotation.x = -Math.PI / 2; road.position.set(1.5, 0.02, -60); road.receiveShadow = true; scene.add(road);
for (let z = -250; z < 140; z += 6) { const d = new THREE.Mesh(new THREE.PlaneGeometry(0.15, 2.5), mat(0xd8d0a0)); d.rotation.x = -Math.PI / 2; d.position.set(1.5, 0.03, z); scene.add(d); }
const railM = mat(0xb8bcc0, { metalness: 0.5, roughness: 0.4 });
for (let z = -250; z < 140; z += 4) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 1.1, 6), railM); p.position.set(5.6, 0.55, z); scene.add(p); }
{ const r = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.3, 390), railM); r.position.set(5.6, 1.0, -55); scene.add(r); }
const TREES = []; for (let i = 0; i < 90; i++) { const side = i % 2 ? 1 : -1, z = -240 + i * 4.2 + (i % 3), x = side > 0 ? 9 + (i * 7 % 13) : -12 - (i * 5 % 14); if (side < 0 && Math.abs(z) < 9) continue; const tr = treePine(i + 3, 1.6 + (i % 4) * 0.2); tr.position.set(x, 0, z); scene.add(tr); TREES.push(tr); }
// shrine at the road side (left): torii, stairs up the hill, two stone lanterns
const shrine = new THREE.Group(); scene.add(shrine); shrine.position.set(-3.2, 0, 0); shrine.rotation.y = -Math.PI / 2;
const gate = S16(torii({ w: 3.4, h: 4, rope: true })); gate.position.set(0, 0, 0.6); shrine.add(gate);
const st = stairs({ steps: 18, w: 3 }); st.scale.setScalar(1.6); st.position.set(0, 0, -0.2); shrine.add(st);
const lanterns = [-2.6, 2.6].map(x => { const l = S16(toro({ light: 7 })); l.position.set(x, 0, 1.2); shrine.add(l); return l; });
const STEP = v3(-3.4, 0, 0.0);   // where the girl sits (bottom step, world)
const mist = motes(160, { x0: -12, x1: 10, y0: 0.2, y1: 3, z0: -12, z1: 12 }, 0xc8d0e0, 0.25, 2); scene.add(mist);
// ramen stall far down the road
const STALL = v3(-2.6, 0, -120); const stall = S16(yatai({ sign: 'ラ' })); stall.position.copy(STALL); stall.rotation.y = Math.PI / 2; scene.add(stall);
const stallLight = new THREE.PointLight(0xffa860, 22, 18, 1.4); stallLight.position.copy(STALL).add(v3(0.8, 3.2, 0)); scene.add(stallLight);

// ================= CAST + SCOOTER =================
const mk = (name, o) => { const a = makeBlockAvatar({ shoes: 0x2a2a2a, ...o }); a.name = name; a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x)); scene.add(a); rimShade(a); return a; };
const kenji = mk('Kenji', { seed: 71, scale: 0.5, skin: 0xf0c8a0, shirt: 'jacket', color: 0x2a3a5a, sleeve: 0x2a3a5a, pants: 0x2a2a30, hair: { style: 'swoop', color: 0x1a1414 }, hat: 'cap', hatColor: 0xc83a2a, face: {} });
const girl = mk('Girl', { seed: 72, scale: 0.43, skin: 0xf4dcc8, shirt: 'uniform', color: 0x1e2a4a, sleeve: 0x1e2a4a, pants: 0x1e2a4a, scarf: 0xc8303a, hair: { style: 'long', color: 0x0e0a0a }, face: { lashes: true } });
const cook = mk('Cook', { seed: 73, scale: 0.53, skin: 0xe8c4a0, shirt: 'tee', color: 0xf0ece0, sleeve: 0xf0ece0, pants: 0x2a2a30, apron: 0x2a3a5a, hat: 'bandana', hatColor: 0xf4f4f0, hair: { style: 'slick', color: 0xb8b8b8 }, face: {} });
const moto = S16(scooter({ text: 'RAMEN' })); scene.add(moto);
const ALL = [kenji, girl, cook];
const T = storyTools(stage, TL, { N: [], K: [kenji], C: [cook] }); const { put, act, cu, headP, push, glide } = T;
const HL = roleHL({ key: /face|no eyes|egg/i, red: /never|crying|out/i, gold: /YOU/ });
const cut = cuts(stage.renderer.domElement, [['dip', vs('turned') + 2.4, { half: 0.2 }], ['zoomBlur', vs('egg') - 0.1], ['whip', vs('ran') + 1.6], ['whip', vs('stall') - 0.15, { dir: -1 }], ['zoomBlur', vs('likethis') + 1.5], ['dip', vs('morning') - 0.2, { half: 0.3 }], ['dip', TL.duration - 0.35, { half: 0.35 }]]);
const CRY = { ...T.SIT, armLx: -2.5, armRx: -2.5, armLz: -0.25, armRz: 0.25, headX: 0.35 };
// scooter path: up the road (+z → toward the shrine stops at z 3), later down the road (−z) to the stall
function ride(zFrom, zTo, t0, dur, t, dir = -1) { const u = clamp((t - t0) / dur), z = lerp(zFrom, zTo, E.inOut(u)); moto.visible = true; moto.position.set(2.2, 0, z); moto.rotation.y = dir > 0 ? 0 : Math.PI;
  put(kenji, 2.2, z - dir * 0.35 * 1.6, moto.rotation.y, T.sitY(kenji, moto.userData.seatY * 1.6 + 0.05)); return u; }

window.renderAt = function (t) {
  T.begin(t); ALL.forEach(a => a.visible = false); moto.visible = false; mist.visible = true; updateAll([mist, ...[stall.userData.lantern]], t); ns.userData.update(t, camera);
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1];
  let mood = 'night', C, fill = 6, kin = null; const day = sc.id === 12; sky.userData.setColors(day ? 0x8aa8c8 : 0x070c1e, day ? 0xe8e0d0 : 0x1e2a48); scene.fog.color.setHex(day ? 0xc8ccd0 : 0x1a2238); ns.visible = !day;
  const out = t > vs('out') + 0.2 && t < vs('morning') - 0.2; stallLight.intensity = out ? 0 : 22; stall.userData.lantern.userData.light.intensity = out ? 0 : 3; stall.userData.lantern.visible = !out;
  moto.userData.beam.intensity = day ? 0 : 40; moto.userData.lamp.emissiveIntensity = day ? 0.2 : 1.5;
  const girlFace = t > vs('turned') + 2.0 ? 'blank' : 'sad';
  const girlAt = (turn = 0, face = girlFace) => { girl.visible = true; put(girl, STEP.x, STEP.z, -Math.PI / 2 + turn, T.sitY(girl, 0.35 * 1.6)); act(girl, face, turn > 0.5 ? { ...T.SIT, armLx: -0.3, armRx: -0.3, headY: 0 } : { ...CRY, ...(face === 'sad' && t < vs('turned') ? shiver(t, 1.5) : {}) }, 0.2); };
  switch (sc.id) {
    case 1: { girlAt(); C = { ...push(v3(6.5, 3.2, 14), v3(-3.4, 1.2, 0), 44, 0.3)(t / 3.4), raw: true }; fill = 0; break; }
    case 2: { const u = ride(40, 14, sc.start, 3.6, t, -1); act(kenji, 'flat', { ...T.SIT, armLx: -1.3, armRx: -1.3 }, 0.3); girlAt();
      C = { cam: v3(-1.5, 2.2, moto.position.z - 2.5).add(camBreath(t, 0.03)), look: v3(2.2, 1.6, moto.position.z + 1.0), fov: 50, raw: true }; fill = 2; break; }
    case 3: { const u = ride(14, 3.2, sc.start, 2.6, t, -1); act(kenji, 'worried', { ...T.SIT, armLx: -1.3, armRx: -1.3, ...lookAt(kenji, v3(-3.4, 1.2, 0)) }, 0.3); girlAt();
      if (t < sc.start + 1.6) kenji.visible = false; C = t < sc.start + 1.6 ? { cam: v3(3.6, 3.6, moto.position.z + 2.4), look: v3(-3.4, 1.0, 0), fov: 46, raw: true } : { ...push(v3(0.5, 1.6, 4.2), v3(-3.4, 1.1, 0), 42, 0.2)((t - sc.start - 1.6) / 2), raw: true }; break; }
    case 4: { moto.visible = true; moto.position.set(2.2, 0, 3.2); moto.rotation.y = Math.PI; const u = clamp((t - sc.start) / 2), p = v3(1.6, 0, 2.8).lerp(v3(-1.6, 0, 1.6), E.inOut(u));
      put(kenji, p.x, p.z, -1.9, 0); act(kenji, 'worried', { ...walk(u * 3.4, 2.4 * kenji.scale.x), ...lookAt(kenji, v3(-3.4, 1.0, 0)) }, 0.5); girlAt();
      C = cu(kenji, { ang: -0.5, d: 5.2, ly: -0.6, up: 0.05, fov: 44, zoom: 0.15 })(0.5); C.raw = true; break; }
    case 5: { moto.visible = true; moto.position.set(2.2, 0, 3.2); moto.rotation.y = Math.PI; put(kenji, -1.6, 1.6, -1.9, 0); act(kenji, 'worried', lookAt(kenji, v3(-3.4, 1.0, 0)), 0.4);
      const turn = E.inOut(clamp((t - vs('turned') - 1.0) / 1.6)) * Math.PI; girlAt(turn); kenji.visible = false;
      C = { ...push(v3(-0.6, 1.9, 2.8), v3(-3.4, 1.3, 0), 40, 0.2)((t - sc.start) / 3.2), raw: true }; break; }
    case 6: { moto.visible = true; moto.position.set(2.2, 0, 3.2); moto.rotation.y = Math.PI; girlAt(Math.PI, 'blank'); put(kenji, -1.6, 1.6, -1.9, 0); act(kenji, 'scared', { ...flinch(t, vs('egg') + 0.1), ...lookAt(kenji, headP(girl)) }, 0.6);
      C = t < vs('egg') + 1.9 ? { ...push(headP(girl).add(v3(2.2, 0.1, 0.4)), headP(girl), 36, 0.25)((t - vs('egg')) / 1.9), raw: true } : { ...cu(kenji, { ang: -0.2, d: 4.8, ly: -0.6, up: 0.05, fov: 42, zoom: 0.3 })((t - vs('egg') - 1.9) / 1.2), raw: true }; break; }
    case 7: { girlAt(Math.PI, 'blank'); if (t < vs('ran') + 1.6) { const u = clamp((t - sc.start) / 1.6), p = v3(-1.6, 0, 1.6).lerp(v3(2.2, 0, 3.0), u); moto.visible = true; moto.position.set(2.2, 0, 3.2); moto.rotation.y = Math.PI;
        put(kenji, p.x, p.z, Math.atan2(3.8, 1.4), 0); act(kenji, 'scared', walk(u * 4, 2.4 * kenji.scale.x * 1.4), 1.2); C = { cam: v3(6.5, 2.4, 8), look: v3(0, 1.4, 1.5), fov: 48, raw: true }; }
      else { ride(3.2, -60, vs('ran') + 1.6, 3.0, t, -1); act(kenji, 'scared', { ...T.SIT, armLx: -1.3, armRx: -1.3, bodyX: 0.3 }, 0.3);
        C = { cam: v3(-1.0, 1.6, moto.position.z + 4.5).add(camBreath(t, 0.06)), look: v3(2.2, 1.4, moto.position.z - 3), fov: 56, raw: true }; } break; }
    case 8: { const u = ride(STALL.z + 26, STALL.z + 6, sc.start, 2.6, t, -1); act(kenji, 'scared', { ...T.SIT, armLx: -1.3, armRx: -1.3 }, 0.3);
      cook.visible = true; put(cook, STALL.x + 1.6, STALL.z + 2.4, -Math.PI / 2, 0); act(cook, 'flat', { armLx: -0.9, armRx: -0.9 }, 0.3);
      C = { ...glide(v3(-1.6, 3.6, STALL.z + 16), v3(-1.4, 3.4, STALL.z + 11), STALL.clone().add(v3(1.2, 1.8, 0)), null, 46)((t - sc.start) / 4.2), raw: true }; break; }
    case 9: { moto.visible = true; moto.position.set(2.2, 0, STALL.z + 6); moto.rotation.y = Math.PI; put(kenji, 0.6, STALL.z + 3.4, Math.PI - 0.4, 0); act(kenji, 'scared', { armLx: -1.0, armRx: -1.6 }, 0.8);
      put(cook, STALL.x + 1.6, STALL.z + 2.4, -Math.PI / 2, 0); act(cook, 'flat', { armLx: -0.9, armRx: -0.9 }, 0.3);
      C = cu(kenji, { ang: 0.1, d: 5.0, ly: -0.6, up: 0.05, fov: 42, zoom: 0.2 })((t - sc.start) / 2.3); C.raw = true; break; }
    case 10: { moto.visible = true; moto.position.set(2.2, 0, STALL.z + 6); moto.rotation.y = Math.PI; put(kenji, 1.6, STALL.z + 5.0, Math.PI - 0.5, 0); act(kenji, 'scared', lookAt(kenji, headP(cook)), 0.5);
      const turn = E.inOut(clamp((t - vs('likethis') - 0.9) / 0.6)); put(cook, STALL.x + 1.6, STALL.z + 2.4, -Math.PI / 2 + turn * Math.PI, 0); act(cook, turn > 0.5 ? 'blank' : 'flat', { armLx: -0.9, armRx: -0.9 }, 0.3);
      C = t < vs('likethis') + 1.4 ? { cam: v3(1.9, 2.7, STALL.z + 6.2), look: headP(cook).add(v3(0, -0.5, 0)), fov: 46, raw: true } : { ...push(headP(cook).add(v3(3.0, -0.1, 0.9)), headP(cook).add(v3(0, -0.5, 0)), 44, 0.2)((t - vs('likethis') - 1.4) / 0.9), raw: true }; if (t > vs('likethis') + 1.4) { stallLight.intensity = 7; fill = 0; }
      if (t > vs('likethis') + 1.4) kenji.visible = false; break; }
    case 11: { // lights out: only a faint face in the dark, then his line
      moto.visible = true; moto.position.set(2.2, 0, STALL.z + 6); moto.rotation.y = Math.PI; put(kenji, 0.6, STALL.z + 3.4, Math.PI - 0.4, 0); act(kenji, t > vs('hungry') ? 'sleepy' : 'scared', {}, 0.3);
      moto.userData.beam.intensity = 6; C = cu(kenji, { ang: 0.1, d: 5.0, ly: -0.6, up: 0.05, fov: 42, zoom: 0.1 })(0.5); C.raw = true; fill = t > vs('hungry') - 0.3 ? 1.5 : 0; mood = 'whisper'; break; }
    case 12: { // morning: the scooter lies at the shrine stairs; the road below is empty
      mood = 'bright'; mist.visible = false; moto.visible = true; moto.position.set(-1.0, 0.25, 1.8); moto.rotation.set(0, 0.6, Math.PI / 2 - 0.15); stall.visible = false;
      C = t < vs('morning') + 2.8 ? { ...push(v3(4.0, 2.4, 7.5), v3(-1.6, 0.8, 1.2), 46, 0.2)((t - sc.start) / 3), raw: true } : { cam: v3(4, 3, STALL.z + 16), look: STALL.clone().add(v3(0, 1.2, 0)), fov: 46, raw: true };
      fill = 0; break; }
    case 13: { moto.rotation.set(0, 0, 0); stall.visible = true; girlAt(0, 'sad'); C = { ...push(v3(5.5, 3.0, 12), v3(-3.4, 1.2, 0), 42, 0.35)((t - sc.start) / 4), raw: true }; fill = 0;
      kin = ['Would', 'YOU', 'stop', 'for', 'someone', 'crying', 'alone?']; break; }
  }
  if (sc.id !== 12) { moto.rotation.x = 0; moto.rotation.z = 0; if (sc.id !== 12) stall.visible = true; }
  const r = T.finish(t, C, { mood, night: 0, camFill: fill, kin, kinT0: vs('question'), HL, kinColors: ['#fff', '#ffd24a', '#fff', '#fff', '#fff', '#ff4a3a', '#fff'] }); cut.update(t); return r;
};
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;

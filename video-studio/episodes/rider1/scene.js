// "In This Town, a Headless Rider Comes Every Halloween…" — spark: Sleepy Hollow (Irving 1820, public domain); story, town and characters are ours.
// Hollowbrook main street (x 0) at night + next morning. Uses story_kit, horse(), city_kit, Blender props.
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { v3, mat, makeSky, contactShadow, treeRound, building, canvasTex } from '../../shared/world_kit.js';
import { streetLamp } from '../../shared/interior_kit.js';
import { makeWorld } from '../../shared/city_kit.js';
import { TEX, texMat, grassTufts, scatter } from '../../shared/detail_kit.js';
import { E, clamp, lerp, walk, run, travel, gestureW, take, mixPose, addPose, camBreath, hash } from '../../shared/motion_kit.js';
import { kick } from '../../shared/camera_kit.js';
import { birds, windSway, motes, leaves, dog, horse, updateAll } from '../../shared/life_kit.js';
import { rimShade } from '../../shared/light_kit.js';
import { setupStage, storyTools } from '../../shared/story_kit.js';

const VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur;
const stage = await setupStage(TL); const { scene, camera, glb } = stage;
const [pumpkinM, trumpetM, teddyM, kiteM, sackM, swingM] = await Promise.all(['pumpkin', 'trumpet', 'teddy', 'kite', 'sack', 'swing'].map(n => glb(n, 1.8)));
const sky = makeSky(0x0c1030, 0x3a2a5a, 2600); scene.add(sky); stage.sky = sky;
const moon = new THREE.Sprite(new THREE.SpriteMaterial({ map: canvasTex(256, 256, (g) => { const r = g.createRadialGradient(128, 128, 40, 128, 128, 128); r.addColorStop(0, '#fffbe8'); r.addColorStop(0.45, '#f4ecc8'); r.addColorStop(0.5, 'rgba(255,240,200,0.4)'); r.addColorStop(1, 'rgba(255,240,200,0)'); g.fillStyle = r; g.fillRect(0, 0, 256, 256); g.fillStyle = 'rgba(200,190,160,0.5)'; [[100, 100, 14], [150, 140, 10], [120, 160, 8]].forEach(([x, y, s]) => { g.beginPath(); g.arc(x, y, s, 0, 7); g.fill(); }); }), transparent: true, depthWrite: false, fog: false }));
moon.scale.setScalar(300); moon.position.set(-500, 700, -1600); sky.add(moon);
scene.fog = new THREE.Fog(0x3a2a5a, 18, 150);

// ================= HOLLOWBROOK (big town) =================
const town = makeWorld({ center: v3(0, 0, 0), radius: 190, style: 'town', seed: 33, clear: [{ x: 0, z: -6, r: 26 }] }); scene.add(town.group);
const PELL = v3(0, 0, -16);
const houses = [[-15, 0x8a7aa0, 'siding', 'gable', 61], [0, 0xd8c8a0, 'siding', 'gable', 62], [15, 0xa86a5a, 'brick', 'hip', 63]].map(([x, c, w, rk, s]) => { const b = building({ w: 6, h: 4.6, d: 5, wallColor: c, roofColor: 0x3a2a3a, roofKind: rk, wall: w, windowRows: 2, windowCols: 2, lit: 0.8, chimney: x === 0, seed: s }); b.scale.setScalar(1.55); b.position.set(x, 0, -16); scene.add(b); return b; });
[[-9, 0x9ab0c8, 'plaster'], [9, 0xc8a0c0, 'siding']].forEach(([x, c, w], i) => { const b = building({ w: 6, h: 4.6, d: 5, wallColor: c, roofColor: 0x3a2a3a, roofKind: 'hip', wall: w, windowRows: 2, windowCols: 2, lit: 0.8, seed: 70 + i }); b.scale.setScalar(1.55); b.position.set(x, 0, 12); b.rotation.y = Math.PI; scene.add(b); });
const porch = new THREE.Mesh(new THREE.BoxGeometry(7, 0.3, 3), texMat(TEX.sidewalk(0xa09080, 4), 2, 1)); porch.position.set(0, 0.15, -10.6); porch.receiveShadow = true; scene.add(porch);
const lamps = [-22, -8, 6, 20].map(x => { const l = streetLamp(); l.scale.setScalar(1.5); l.position.set(x, 0.16, -5.4); scene.add(l); return l; });
const lampLights = [-8, 6].map(x => { const L = new THREE.PointLight(0xffc880, 6, 14, 1.6); L.position.set(x, 4.6, -5.4); scene.add(L); return L; });
const pumpkins = [[-2.4, 0.3, -9.6, 1.4], [2.6, 0.3, -9.4, 1.2], [-16.5, 0, -9.8, 1.3], [-13.6, 0, -9.6, 1.0], [13.8, 0, -9.6, 1.3], [-8.8, 0, 7.6, 1.2], [9.4, 0, 7.6, 1.4], [10.6, 0, 7.8, 0.9]].map(([x, y, z, s]) => { const p = pumpkinM.clone(); p.scale.setScalar(1.8 * s); p.position.set(x, y, z); p.rotation.y = z > 0 ? Math.PI : 0; scene.add(p); return p; });
const pumpLights = [[-2.4, 1.0, -9.0], [2.6, 1.0, -8.8], [9.4, 0.8, 7.0]].map(p => { const L = new THREE.PointLight(0xff9a30, 2.2, 6, 1.5); L.position.set(...p); scene.add(L); return L; });
// the park swing frame (the swing itself went missing last year) + the hook where Mr. Pell's trumpet used to hang
const SW = v3(18, 0, -1.2); const swingFrame = new THREE.Group(); { const wm = mat(0x6a4a2a, { roughness: 0.8 }); for (const s of [-1, 1]) for (const d of [-1, 1]) { const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.1, 4.2, 8), wm); leg.position.set(s * 1.4, 2.0, d * 0.7); leg.rotation.x = -d * 0.18; swingFrame.add(leg); }
  const bar = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 3.2, 8), wm); bar.rotation.z = Math.PI / 2; bar.position.y = 4.05; swingFrame.add(bar);
  const ropeM = mat(0xc8a870); for (const x of [-0.55, 0.55]) { const r = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.6, 6), ropeM); r.position.set(x, 3.7, 0); swingFrame.add(r); } }
swingFrame.position.copy(SW); scene.add(swingFrame);
const swingBack = swingM.clone(); swingBack.position.set(SW.x, 1.0, SW.z); scene.add(swingBack);
const hook = new THREE.Mesh(new THREE.TorusGeometry(0.12, 0.025, 8, 16, Math.PI * 1.4), mat(0x8a8a8a, { metalness: 0.8, roughness: 0.3 })); hook.position.set(-1.8, 3.4, -12.05); scene.add(hook);
const doorTrumpet = trumpetM.clone(); doorTrumpet.position.set(0.9, 0.42, -10.0); doorTrumpet.rotation.y = 0.4; scene.add(doorTrumpet);
const noteTex = canvasTex(256, 140, (g, w, h) => { g.fillStyle = '#fbf4e0'; g.fillRect(0, 0, w, h); g.fillStyle = '#2a1a1a'; g.font = 'italic bold 44px Georgia, serif'; g.textAlign = 'center'; g.fillText('Keep looking.', w / 2, 86); });
const note = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.27), new THREE.MeshStandardMaterial({ map: noteTex, roughness: 0.8 })); note.name = 'ok:note'; note.rotation.x = -Math.PI / 2 + 0.05; note.position.set(0.5, 0.32, -9.6); scene.add(note);
scene.add(grassTufts(500, { x0: -26, x1: 26, z0: -12.6, z1: -8.8 }, { flowers: 0.1, keepOut: (x, z) => Math.abs(x) < 3.6, seed: 9 }));
scene.add(scatter(140, { x0: -26, x1: 26, z0: -7.6, z1: -4.6 }, { flat: true, colors: [0xd8a030, 0xc8602a, 0x8a5a2a], seed: 3 }));
const trees = [[-24, -11], [-6, -11.6], [7, -11.6], [24, -11], [16, 4], [21, -4]].map(([x, z], i) => { const t = treeRound(i + 90, 1.0); t.position.set(x, 0, z); scene.add(t); return windSway(t, i); });
const nightLeaves = leaves(50, { x0: -16, x1: 16, y0: 0.2, y1: 6, z0: -10, z1: 6 }, [0xd88a30, 0xb85a2a, 0x8a3a1a], 7); scene.add(nightLeaves);
const dayLife = [birds(8, v3(0, 34, -30), 26, 5), ...trees], nightLife = [nightLeaves, ...trees];

// ================= THE RIDER, KAI, BISCUIT, MR. PELL =================
const mk = o => { const a = makeBlockAvatar({ shoes: 0x2a2a2a, ...o }); a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x)); scene.add(a); rimShade(a); return a; };
const steed = horse(0x1a1418, { eyes: 0xff7a2a, mane: 0x0a0808, saddle: 0x4a1a2a }); steed.userData.noBlock = true; scene.add(steed); rimShade(steed);
const rider = mk({ seed: 1, scale: 0.6, skin: 0x2a2a2a, shirt: 'coat', color: 0x1a141e, sleeve: 0x1a141e, pants: 0x1a141e, shoes: 0x0a0a0a, cape: 0x2a0a2a, gloves: 0x1a1a1a });
rider.userData.P.head.visible = false; { const collar = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.62, 0.4, 16, 1, true), mat(0x2a0a2a, { side: THREE.DoubleSide })); collar.position.y = 2.2; rider.userData.P.body.add(collar); }
const lantern = pumpkinM.clone(); lantern.scale.setScalar(2.6); lantern.position.set(0, -2.0, 0.55); rider.userData.P.armR.add(lantern); const lanternL = new THREE.PointLight(0xff9a30, 0, 9, 1.4); scene.add(lanternL);
const kai = mk({ seed: 2, scale: 0.44, skin: 0x8d5524, shirt: 'puffer', color: 0xf2c230, sleeve: 0xf2c230, pants: 0x2a3a5a, shoes: 0xe84a4a, hair: { style: 'curly', color: 0x1a1010 }, prop: 'flashlight' });
const beam = new THREE.Mesh(new THREE.ConeGeometry(0.9, 5, 20, 1, true), new THREE.MeshBasicMaterial({ color: 0xfff4c8, transparent: true, opacity: 0.12, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending })); beam.geometry.translate(0, -2.5, 0); beam.rotation.x = -Math.PI / 2; beam.userData.noBlock = true; scene.add(beam);
const beamL = new THREE.SpotLight(0xfff0c8, 0, 18, 0.45, 0.5, 1.2); scene.add(beamL, beamL.target);
const biscuit = dog(0xd8a050, 4, { belly: 0xf4e4c8, collar: 0x3a8ad8 }); biscuit.scale.setScalar(0.8); scene.add(biscuit); rimShade(biscuit);
const pell = mk({ seed: 3, scale: 0.58, skin: 0xf2d2b4, shirt: 'jacket', color: 0x7a5a3a, sleeve: 0x7a5a3a, pants: 0x4a4a52, hair: { style: 'slick', color: 0xe0e0e0 }, glasses: 'round', face: { mustache: 0xe0e0e0 } });
const FOLK = [[0x5a6a8a, 'jacket', 'bob', 0x3a2a1a, 0xe0ac69], [0x8a5a3a, 'coat', 'slick', 0x1a1010, 0x8d5524], [0x6a8a5a, 'puffer', 'curly', 0x2a1a10, 0xc68642]].map(([c, sh, hs, hc, sk], i) => mk({ seed: 40 + i, scale: 0.58, skin: sk, shirt: sh, color: c, sleeve: c, pants: 0x2a2a3a, hair: { style: hs, color: hc } }));
const ALL = [rider, kai, pell, ...FOLK];
// lost things that pour out of the sack
const sack = sackM; sack.scale.setScalar(1.6); scene.add(sack);
const LOSTS = [trumpetM, teddyM, kiteM, teddyM, kiteM, swingM, teddyM, kiteM, trumpetM, teddyM].map((m, i) => { const o = m.clone(); o.scale.setScalar(m === swingM ? 1.3 : 1.9); scene.add(o); return o; });
const sparkles = motes(80, { x0: -3, x1: 3, y0: 0.5, y1: 7, z0: -9, z1: -3 }, 0xffd890, 0.05, 6); scene.add(sparkles);
const T = storyTools(stage, TL, { K: [kai] }); const { put, act, SIT, sitY, shots, push, glide, cu, objCam, S, headP } = T;
const HL = w => /headless|rider|Halloween/i.test(w) ? '#ff9a3a' : /lost|looking/i.test(w) ? '#ffd24a' : null;
const RX0 = -70; // where the rider enters the street (x), riding toward +x along z = -6
const riderAt = (x, z, yaw, dist, mode, k = 1) => { steed.visible = rider.visible = true; steed.userData.update(T.T, v3(x, 0, z), yaw, dist, mode, k); steed.updateMatrixWorld(true);
  const sp = steed.localToWorld(steed.userData.saddle.clone()); put(rider, sp.x, sp.z, yaw, sp.y - 2.0 * rider.scale.x); };

window.renderAt = function (t) {
  T.begin(t); ALL.forEach(a => a.visible = false); steed.visible = false; biscuit.visible = false; beam.visible = false; beamL.intensity = 0; lanternL.intensity = 0; sack.visible = false; LOSTS.forEach(o => o.visible = false); sparkles.visible = false;
  doorTrumpet.visible = note.visible = false; swingBack.visible = false; hook.visible = true; town.setNight(1); moon.visible = true;
  pumpkins.forEach((p, i) => { p.position.y = p.userData.y0 ??= p.position.y; }); lampLights.forEach(L => L.intensity = 6); pumpLights.forEach((L, i) => L.intensity = 2.2 + Math.sin(t * 11 + i * 3) * 0.4);
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1];
  let C = { cam: v3(0, 5, 12), look: v3(0, 1.5, -5), fov: 55 }, mood = 'night', life = nightLife, night = 0, kin = null, shake = v3(), sky2 = [0x0c1030, 0x3a2a5a], fogC = 0x3a2a5a, fogFar = 150;
  const flashOn = (dir) => { beam.visible = true; kai.updateMatrixWorld(true); const hp = new THREE.Vector3(); kai.userData.P.armR.children[0].getWorldPosition(hp); const f = dir.clone().normalize(); beam.position.copy(hp).addScaledVector(f, 0.3).add(v3(0, -0.4, 0)); beam.lookAt(beam.position.clone().add(f)); beam.rotateX(-Math.PI / 2);
    beamL.intensity = 30; beamL.position.copy(beam.position); beamL.target.position.copy(beam.position).addScaledVector(f, 6); beamL.target.updateMatrixWorld(); };
  switch (sc.id) {
    case 1: { const x = RX0 + 52 + (t - 0) * 9; riderAt(x, -6, Math.PI / 2, x, 'gallop'); lanternL.intensity = 4; lanternL.position.set(x + 1, 3.6, -5.4);
      C = shots(t, 0, [[1.4, () => ({ cam: v3(x + 9.5, 1.4, -0.8).add(camBreath(t, 0.04)), look: v3(x + 0.6, 3.0, -6), fov: 50 })], [99, glide(v3(-4, 7, 10), v3(-2, 6.4, 8), v3(x + 1, 2.4, -6), v3(x + 3, 2.4, -6), 54)]]); break; }
    case 2: { const k = clamp((t - vs('lock') - 0.2) / 1.6); town.setNight(1 - k * 0.85); lampLights.forEach(L => L.intensity = 6 * (1 - k * 0.7));
      FOLK.forEach((f, i) => { const d = travel(t, vs('lock') + i * 0.15, 1.2, 4.5); const sx = [-12, 3, 12][i]; put(f, sx, -6.5 - d, Math.PI); T.act(f, 'scared', run(d * 2, 2.4 * f.scale.x), 1.6); f.visible = d < 4.4; });
      if (t > vs('takes')) { const x = 40; riderAt(x, -30, -Math.PI / 2, 0, 'rear', clamp((t - vs('takes')) / 0.6) * (1 - clamp((t - vs('takes') - 1.4) / 0.6))); lanternL.intensity = 5; lanternL.position.set(x - 1, 4, -30); sack.visible = true; sack.position.set(x + 0.2, 3.3, -31.3); }
      C = shots(t, sc.start, [[vs('lock') + 1.0, push(v3(0, 3.2, 8), v3(0, 2.2, -12), 54, 0.12)], [vs('takes'), glide(v3(8, 2.0, 2.0), v3(7, 2.2, 1.0), v3(-6, 3.2, -16), null, 50)], [99, push(v3(30, 1.2, -18), v3(40, 4.6, -30), 44, 0.2)]]); break; }
    case 3: { if (t < vs('last') + 1.6) S('g1', 'GONE', v3(-1.8, 3.4, -12), vs('last') + 0.2, { size: 84, color: '#ff5a4a', banner: true, dur: 9 }); if (t > vs('last') + 1.6) S('g2', 'GONE', v3(SW.x, 3.4, SW.z), vs('last') + 1.7, { size: 84, color: '#ff5a4a', banner: true, dur: 9 });
      C = shots(t, sc.start, [[vs('last') + 1.55, objCam(v3(-1.8, 3.0, -12.0), 0.25, 5.4, -0.6, 46, 0.18)], [99, objCam(v3(SW.x, 2.2, SW.z), -0.5, 6.5, 0.6, 50, 0.15)]]); break; }
    case 4: { put(kai, 2.0, -4.2, -0.6); T.act(kai, t > vs('kai') + 1.4 ? 'confused' : 'smile', { armRx: -1.0 }, 1.1); flashOn(v3(-0.8, -0.15, -0.6));
      S('new', 'NEW KID', headP(kai).add(v3(0, 0.7, 0)), vs('kai') + 0.3, { size: 70, banner: true, dur: 3 });
      C = shots(t, sc.start, [[vs('kai') + 1.4, cu(kai, { ang: -0.1, d: 6.6, zoom: 0.18 })], [99, glide(v3(-6, 4.2, 6), v3(-5, 3.6, 5), v3(2, 1.2, -4.2), null, 52)]]); break; }
    case 5: { const u = clamp((t - sc.start) / (sc.end - sc.start)); const x = -6 + u * 10; put(kai, x, -5.8, Math.PI / 2 + Math.sin(t * 1.6) * 0.5); T.act(kai, t > vs('dog') ? 'worried' : 'determined', walk(x * 1.4, 2.4 * kai.scale.x, 0.8), 1);
      flashOn(v3(1, -0.15, Math.sin(t * 1.6) * 0.6)); if (t < vs('bells') + 1.6) S('bell', 'DONG', null, vs('bells') + 0.1, { x: 540, y: 320, size: 110, color: '#ffd24a', banner: true, dur: 1.4 });
      if (t > vs('dog')) S('bis', 'BISCUIT?', headP(kai).add(v3(0, 0.8, 0)), vs('dog') + 0.2, { size: 72, dur: 1.6 });
      C = shots(t, sc.start, [[vs('bells') + 1.3, push(v3(x + 14, 9, 10), v3(x, 0.8, -5.8), 50, 0.1)], [vs('dog'), () => ({ cam: v3(x + 3.2, 1.5, -2.4).add(camBreath(t, 0.02)), look: v3(x, 1.2, -5.8), fov: 50 })], [99, cu(kai, { ang: 0.6, d: 6.6, zoom: 0.18 })]]); break; }
    case 6: { const tR = vs('shake') + 0.5; const rx = lerp(-30, -9, E.out(clamp((t - tR) / 1.2))); const rear = clamp((t - tR - 1.0) / 0.4) * (1 - clamp((t - vs('who') - 0.4) / 0.5));
      riderAt(rx, -6, Math.PI / 2, rx, rear > 0 ? 'rear' : (t < tR + 1.2 ? 'gallop' : 'stand'), rear); lanternL.intensity = 5; lanternL.position.set(rx + 1.4, 3.6, -5.4); fogFar = 90;
      put(kai, 3.2, -5.6, -Math.PI / 2); T.act(kai, 'scared', t > vs('who') ? { armRx: -1.3, armLx: -0.9, bodyX: -0.1 } : take(t, vs('shake') + 0.1, 1), 1.8); flashOn(v3(-1, 0.05, 0));
      if (t < tR + 1.2) { shake = v3(Math.sin(t * 47) * 0.05, Math.sin(t * 53) * 0.05, 0); pumpkins.forEach((p, i) => p.position.y = p.userData.y0 + Math.abs(Math.sin(t * 30 + i)) * 0.06); }
      C = shots(t, sc.start, [[vs('shake') + 1.0, push(v3(4.4, 0.8, -2.6), v3(-12, 2.0, -6.2), 46, 0.1)], [vs('who') - 0.05, push(v3(6.6, 1.2, -2.2), v3(-9, 3.8, -6), 44, 0.15)], [99, cu(kai, { ang: 0.4, d: 6.4, zoom: 0.2 })]]); break; }
    case 7: { riderAt(-6.5, -6, Math.PI / 2, 0, 'stand'); lanternL.intensity = 4 + (T.talking('H') ? 3 * Math.abs(Math.sin(t * 14)) : 0); lanternL.position.set(-5, 3.6, -5.4); fogFar = 120;
      put(kai, 3.2, -5.6, -Math.PI / 2 + (t > vs('every') ? 0.25 : 0)); T.act(kai, t > vs('only') + 1.6 ? 'determined' : t > vs('sack') + 1.0 ? 'surprise' : 'scared', t > vs('sack') + 1.0 ? { headX: -0.35 } : {}, 1.2); flashOn(v3(-1, 0.35, 0));
      sack.visible = true; sack.position.set(-2.4, 0, -6.4); const out = clamp((t - vs('sack') - 0.6) / 2.5); sparkles.visible = out > 0;
      LOSTS.forEach((o, i) => { const k = clamp(out * 1.3 - i * 0.04); if (k <= 0) return; o.visible = true; const a = i * 0.63 + t * 0.4, r = 1.0 + k * (1.6 + (i % 3) * 0.6), y = 1.2 + k * (2.0 + (i % 4) * 0.9) + Math.sin(t * 1.3 + i) * 0.2; o.position.set(-2.4 + Math.cos(a) * r, y, -6.4 + Math.sin(a) * r * 0.8); o.rotation.set(Math.sin(t + i) * 0.4, a, Math.cos(t * 0.8 + i) * 0.3); });
      S('100s', 'HUNDREDS', null, vs('sack') + 2.6, { x: 540, y: 330, size: 84, color: '#ffd24a', banner: true, dur: 1.4 });
      C = shots(t, sc.start, [[vs('sack') + 1.8, glide(v3(4, 3.0, 4.6), v3(3.4, 3.4, 3.8), v3(-3.6, 2.2, -6.4), v3(-3, 3.2, -6.4), 52)], [vs('every'), push(v3(0.2, 1.6, -2.8), v3(-2.4, 4.0, -6.4), 50, 0.12)],
        [vs('every') + 2.0, push(v3(-1.0, 1.2, -1.0), v3(-6.5, 3.6, -6), 46, 0.15)], [vs('only'), glide(v3(8, 1.4, -2.2), v3(8.6, 1.2, -2.4), v3(0, 3.2, -6), null, 52)],
        [vs('only') + 2.0, push(v3(0.5, 0.8, -1.8), v3(-6.5, 4.0, -6), 50, 0.15)], [99, cu(kai, { ang: 0.3, d: 6.0, zoom: 0.18 })]]); break; }
    case 8: { riderAt(-6.5, -6, Math.PI / 2, 0, 'stand'); lanternL.intensity = 4 + (t > vs('whistle') + 1.0 && t < vs('whistle') + 1.6 ? 6 : 0); lanternL.position.set(-5, 3.6, -5.4); fogFar = 120;
      const kx = 3.2 - travel(t, vs('still') + 0.1, 0.8, 0.9); put(kai, kx, -5.6, -Math.PI / 2); flashOn(v3(-1, 0.2, 0)); sack.visible = true; sack.position.set(-2.4, 0, -6.4);
      LOSTS.forEach((o, i) => { o.visible = true; const a = i * 0.63 + t * 0.4, r = 2.6 + (i % 3) * 0.6, y = 3.2 + (i % 4) * 0.9 + Math.sin(t * 1.3 + i) * 0.2; o.position.set(-2.4 + Math.cos(a) * r, y, -6.4 + Math.sin(a) * r * 0.8); o.rotation.set(Math.sin(t + i) * 0.4, a, 0); }); sparkles.visible = true;
      const tJ = vs('whistle') + 1.3; const reunite = t > tJ + 0.9;
      T.act(kai, reunite ? 'laugh' : t > tJ ? 'surprise' : 'determined', reunite ? { armLx: -1.5, armRx: -1.5, bodyX: 0.35 } : t < vs('whistle') ? mixPose({}, { armLx: -1.0 }, gestureW(t, vs('still') + 0.3, 1.2)) : {}, 1.4);
      if (t > tJ) { biscuit.visible = true; const d = clamp((t - tJ) / 0.9); const p = v3(-2.4, 0, -6.4).lerp(v3(kx - 0.9, 0, -5.6), E.out(d)); p.y = Math.sin(d * Math.PI) * 1.4; biscuit.userData.update(t, p, Math.PI / 2, d * 5, d < 1 ? 'trot' : 'sit'); }
      if (t > tJ + 0.9) S('love', '♥', headP(kai).add(v3(0, 0.6, 0)), tJ + 0.95, { size: 120, color: '#ff6a8a', dur: 1.2 });
      if (t > vs('whistle') + 0.3 && t < tJ) S('wh', '♪ FWEET', v3(-6.5, 5.2, -6), vs('whistle') + 0.3, { size: 70, dur: 1.2 });
      C = shots(t, sc.start, [[vs('whistle'), cu(kai, { ang: 0.25, d: 6.2, zoom: 0.18 })], [tJ, push(v3(1.5, 1.3, -1.0), v3(-6.5, 4.2, -6), 50, 0.15)], [99, T.twoShot(kai, { position: v3(kx - 0.9, 0, -5.6) }, { side: -1, dist: 1.2, min: 4.2, h: 0.6, lookY: 0.9, fov: 50 })]]); break; }
    case 9: { mood = 'bright'; life = dayLife; sky2 = [0x6ab0f0, 0xfff0dc]; fogC = 0xd8e0e8; fogFar = 600; town.setNight(0); moon.visible = false; lampLights.forEach(L => L.intensity = 0); pumpLights.forEach(L => L.intensity = 0);
      doorTrumpet.visible = true; note.visible = true; hook.visible = true; swingBack.visible = true; const op = clamp((t - vs('morning') - 0.6) / 0.8);
      put(pell, 0, -10.8 + op * 0.5, 0); T.act(pell, t > vs('morning') + 1.6 ? 'beam' : 'surprise', t > vs('note') ? { armRx: -1.2, headX: 0.35 } : take(t, vs('morning') + 1.2, 1), 0.6);
      C = shots(t, sc.start, [[vs('morning') + 1.5, push(v3(2.6, 2.8, -3.6), v3(0, 1.8, -10.6), 48, 0.15)], [vs('note'), cu(pell, { ang: 0.2, d: 6.4, zoom: 0.2 })], [99, objCam(v3(0.5, 0.32, -9.6), 0.3, 0.9, 1.2, 40, 0.15)]]); break; }
    case 10: { mood = 'golden'; life = dayLife; sky2 = [0xff9a5e, 0xffe8c0]; fogC = 0xe0c8a0; fogFar = 600; town.setNight(0); moon.visible = false; lampLights.forEach(L => L.intensity = 0); pumpLights.forEach(L => L.intensity = 0); swingBack.visible = true;
      put(kai, SW.x - 0.1, SW.z, 0.2, 1.0 - 0.44 * 2.0 + 0.05 + Math.sin(t * 2.2) * 0.25); swingBack.position.set(SW.x, 1.0 + Math.sin(t * 2.2) * 0.25, SW.z + Math.sin(t * 2.2) * 0.4); kai.position.z = SW.z + Math.sin(t * 2.2) * 0.4; T.act(kai, 'laugh', addPose(SIT, { armLx: -2.8, armRx: -2.8 }), 1.2);
      biscuit.visible = true; biscuit.userData.update(t, v3(SW.x + 1.8, 0, SW.z + 1.6), -0.6, t * 2, 'sit');
      C = shots(t, sc.start, [[vs('question') - 0.1, glide(v3(SW.x + 6, 3, SW.z + 8), v3(SW.x + 10, 16, SW.z + 30), v3(SW.x, 2, SW.z), v3(SW.x - 6, 0, SW.z - 10), 52, 'in')], [99, glide(v3(SW.x + 10, 16, SW.z + 30), v3(SW.x + 16, 30, SW.z + 52), v3(SW.x - 6, 0, SW.z - 10), v3(0, 0, -20), 52)]]);
      kin = ['What', 'did', 'YOU', 'stop', 'looking', 'for?']; break; }
  }
  sky.userData.setColors(sky2[0], sky2[1]); scene.fog.color.setHex(fogC); scene.fog.far = fogFar;
  updateAll(life, t); dayLife[0].visible = life === dayLife; nightLeaves.visible = life === nightLife; if (sparkles.visible) sparkles.userData.update?.(t);
  return T.finish(t, C, { mood, night, kin, kinT0: vs('question') - 0.1, HL, shake, kinColors: ['#fff', '#fff', '#ffd24a', '#fff', '#ffd24a', '#fff'] });
};
window.__scene = scene; window.DURATION = TL.duration; window.READY = true;

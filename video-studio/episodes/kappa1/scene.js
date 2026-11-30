// "The Polite River" — kappa folklore, original story/town/cast. Sagiri Bend: a river village at dusk → night. humor: strong.
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { v3, mat, makeSky, contactShadow, ground } from '../../shared/world_kit.js';
import { nightSky, horizonRing, treeWall } from '../../shared/sky_kit.js';
import { stream, splash, ripples } from '../../shared/water_kit.js';
import { rimShade } from '../../shared/light_kit.js';
import { grip, toss } from '../../shared/hand_kit.js';
import { rbox, signboard } from '../../shared/prop_kit.js';
import { dog, motes, updateAll } from '../../shared/life_kit.js';
import { buildRoom } from '../../shared/room_kit.js';
import { machiya, torii, toro, bridge, bamboo, kappa } from '../../shared/japan_kit.js';
import { lookAt, flinch, listen, doubleTake } from '../../shared/acting_kit.js';
import { cuts } from '../../shared/cut_kit.js';
import { E, clamp, lerp, walk, camBreath } from '../../shared/motion_kit.js';
import { setupStage, storyTools, roleHL } from '../../shared/story_kit.js';
const VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur;
const stage = await setupStage(TL); const { scene, camera } = stage;
const sky = makeSky(0xff8a5a, 0xffd8a0, 2600); scene.add(sky); stage.sky = sky; scene.fog = new THREE.Fog(0x9a7a8a, 60, 320);
const ns = nightSky({ seed: 9, moonAz: -0.2, moonEl: 0.3, moonSize: 1.3, shooting: 0 }); scene.add(ns);
scene.add(horizonRing({ center: v3(0, 0, 0), radius: 260, kind: 'mountains', fogColor: 0x6a5a7a }));
const S16 = o => { o.scale.setScalar(1.6); return o; };

// ================= RIVER + BANKS =================
const riverG = new THREE.Group(); const river = stream({ width: 15, length: 320, speed: 0.8, seed: 4 }); riverG.add(river); riverG.rotation.y = Math.PI / 2; riverG.position.set(0, 0.02, -7.5); scene.add(riverG);
const bed = new THREE.Mesh(new THREE.PlaneGeometry(320, 15), mat(0x1a3a3a, { roughness: 1 })); bed.rotation.x = -Math.PI / 2; bed.position.set(0, -2.5, -7.5); scene.add(bed);
const nearG = ground(320, 80, 'stone', 0x7a7468, 0x6a645a, 40); nearG.position.set(0, 0, 40); scene.add(nearG);
const farG = ground(320, 80, 'grass', 0x3a5a34, 0x2a4a24, 30); farG.position.set(0, 0, -55); scene.add(farG);
const wallM = mat(0x8a8478, { roughness: 1 });
for (const [x0, x1] of [[-160, -4.5], [4.5, 160]]) { const w = new THREE.Mesh(new THREE.BoxGeometry(x1 - x0, 2.6, 1.2), wallM); w.position.set((x0 + x1) / 2, -1.3, -0.6); w.receiveShadow = true; scene.add(w); }
{ const ramp = new THREE.Mesh(new THREE.BoxGeometry(9, 0.4, 6.5), wallM); ramp.rotation.x = -0.36; ramp.position.set(0, -1.15, -2.9); ramp.receiveShadow = true; scene.add(ramp); }
const depthAt = z => clamp(-z * 0.36, 0, 2.2);   // water depth on the ramp (z < 0 is the river)
const farWall = new THREE.Mesh(new THREE.BoxGeometry(320, 2.6, 1.2), wallM); farWall.position.set(0, -1.3, -14.6); scene.add(farWall);
const rips = ripples({ position: v3(0, 0.05, -3.4), rings: 4, period: 1.3, radius: 1.6 }); scene.add(rips);
const bubbles = motes(30, { x0: -0.8, x1: 0.8, y0: 0.0, y1: 0.4, z0: -4, z1: -3 }, 0xc8f0ff, 0.07, 6); scene.add(bubbles);

// ================= VILLAGE =================
const life = [];
for (let i = 0; i < 9; i++) { const m = S16(machiya({ seed: 20 + i, w: 6, noren: [0x1e3a6a, 0x6a1e1e, 0x2a5a3a, 0x3a2a5a, 0x6a4a1e][i % 5], lit: 0.9 })); m.position.set(-36 + i * 9, 0, 19); m.rotation.y = Math.PI; scene.add(m); life.push(m.userData.lantern); }
const HOME = v3(0, 0, 14.3);   // Grandma's door (house i = 4 at x 0)
for (const x of [-6.5, 6.5]) { const l = S16(toro({ light: 5 })); l.position.set(x, 0, 2.6); scene.add(l); }
const br = S16(bridge({ length: 10, width: 2.4, rise: 1.2 })); br.rotation.y = Math.PI / 2; br.position.set(24, 0, -7.5); scene.add(br);
for (const [x, z, s] of [[-14, -20, 1], [-6, -22, 2], [8, -21, 3], [16, -19, 4], [-24, 6, 5], [30, 5, 6]]) { const b = S16(bamboo({ seed: s })); b.position.set(x, 0, z); scene.add(b); life.push(b); }
const gate = S16(torii({ w: 4.5, h: 4.5 })); gate.position.set(-30, 0, 6); gate.rotation.y = 0.3; scene.add(gate);
scene.add(treeWall({ center: v3(0, 0, -30), radius: 30, rows: 2, seed: 6, night: 0.2, arc: [Math.PI * 1.1, Math.PI * 1.9] }));
const sign = signboard('NO SWIMMING', '#f2d08a', 1.6); sign.scale.setScalar(1.6); sign.position.set(-3.4, 0, 2.2); scene.add(sign);

// ================= KITCHEN (fridge gag), far away =================
const KIT = v3(3000, 0, 0); const kitchen = buildRoom('kitchen', { w: 14, d: 11 }); kitchen.group.position.copy(KIT); scene.add(kitchen.group);
const fridge = new THREE.Group(); { const fm = mat(0xf2f2ee, { roughness: 0.3 }); const b = rbox(2.0, 4.4, 1.6, 0.12, fm); b.position.y = 2.2; fridge.add(b); const line = new THREE.Mesh(new THREE.BoxGeometry(2.02, 0.04, 1.62), mat(0xb0b0b0)); line.position.y = 2.9; fridge.add(line);
  for (const y of [3.6, 2.2]) { const h = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.8, 0.12), mat(0x9a9aa0, { metalness: 0.6 })); h.position.set(0.8, y, 0.85); fridge.add(h); } }
fridge.position.copy(KIT).add(v3(3.5, 0, -3.5)); scene.add(fridge);

// ================= CAST =================
const mk = (name, o) => { const a = makeBlockAvatar({ shoes: 0x2a2a2a, ...o }); a.name = name; a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x)); scene.add(a); rimShade(a); return a; };
const ren = mk('Ren', { seed: 51, scale: 0.42, skin: 0xf0c8a0, shirt: 'tee', color: 0xf2a22a, sleeve: 0xf2a22a, pants: 0x2a3a6a, hair: { style: 'swoop', color: 0x1a1414 }, hat: 'cap', hatColor: 0xd8302a, face: {} });
const fumi = mk('Grandma Fumi', { seed: 52, scale: 0.44, skin: 0xf0d0b0, shirt: 'coat', color: 0x5a3a6a, sleeve: 0x5a3a6a, pants: 0x3a2a3a, apron: 0xe8dcc0, hair: { style: 'bun', color: 0xd8d8d8 }, glasses: 'round', face: { lashes: true } });
const teacher = mk('Teacher', { seed: 53, scale: 0.55, skin: 0xe8c0a0, shirt: 'suit', color: 0x3a3a4a, sleeve: 0x3a3a4a, pants: 0x3a3a4a, tie: 0x8a2a2a, hair: { style: 'slick', color: 0x2a2020 }, glasses: 'square', face: {} });
const mailman = mk('Mailman', { seed: 54, scale: 0.55, skin: 0xc8946a, shirt: 'uniform', color: 0x2a5a8a, sleeve: 0x2a5a8a, pants: 0x2a3a5a, satchel: 0x8a5a2a, hat: 'cap', hatColor: 0x2a5a8a, hair: { style: 'slick', color: 0x1a1010 }, face: {} });
const cat = dog(0x2a2a2e, 7, { cat: true, collar: 0xd8302a }); cat.scale.setScalar(1.1); scene.add(cat);
const kap = kappa(); scene.add(kap);
const cucumber = new THREE.Group(); { const c = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.04, 0.32, 10), mat(0x3a7a2a, { roughness: 0.5 })); c.position.y = 0.16; cucumber.add(c); const cut = new THREE.Mesh(new THREE.CircleGeometry(0.035, 10), mat(0xd8f0b0)); cut.rotation.x = -Math.PI / 2; cut.position.y = 0.321; cucumber.add(cut); }
scene.add(cucumber);
const drips = motes(40, { x0: -0.6, x1: 0.6, y0: 0.3, y1: 2.4, z0: -0.4, z1: 0.4 }, 0x9ad8ff, 0.06, 9); scene.add(drips);
const ALL = [ren, fumi, teacher, mailman];
const T = storyTools(stage, TL, { N: [], R: [ren], G: [fumi] }); const { put, act, cu, headP, push, glide } = T;
const RISE = splash({ position: v3(0, 0.05, -3.4), t0: vs('kappa') - 0.6, power: 1.4, count: 90, seed: 3 }); scene.add(RISE);
const SPILL = splash({ position: v3(0, 0.05, -2.6), t0: vs('mustbow') + 0.75, power: 0.7, count: 50, seed: 4 }); scene.add(SPILL);
const HL = roleHL({ key: /bow/i, green: /twice/i, gold: /kappa/i });
const cut = cuts(stage.renderer.domElement, [['whip', vs('never') - 0.1], ['dip', vs('looked') - 0.15, { half: 0.3 }], ['zoomBlur', vs('kappa') - 0.1], ['flash', vs('mustbow') + 0.75, { half: 0.12 }],
  ['whip', vs('didyou') - 0.15, { dir: -1 }], ['swipe', vs('now') - 0.05, { color: '#ffd24a' }], ['dip', TL.duration - 0.35, { half: 0.35 }]]);

// ================= helpers =================
const KZ = -3.4, KX = 0;   // where the kappa stands in the water
const RENX = 0.4;
const renAt = (z, ry, face, pose = {}, e = 0.5) => { put(ren, RENX, z, ry, -depthAt(z)); act(ren, face, pose, e); };
const kapAt = (y, s, yaw = 0) => { kap.visible = true; kap.position.set(KX, y, KZ); kap.rotation.y = yaw; kap.userData.update(T.T, s); };
const kHead = () => v3(KX, kap.position.y + 2.55, KZ);
const kcu = (o = {}) => ({ cam: v3(KX + (o.x ?? 0.9), kap.position.y + (o.h ?? 2.6), KZ + (o.d ?? 3.2)).add(camBreath(T.T, 0.015)), look: kHead().add(v3(0, o.ly ?? -0.35, 0)), fov: o.fov ?? 40, raw: true });

window.renderAt = function (t) {
  T.begin(t); ALL.forEach(a => a.visible = false); cat.visible = false; kap.visible = false; cucumber.visible = false; drips.visible = false; bubbles.visible = false; rips.visible = false;
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1];
  const dusk = sc.id <= 3; let mood = dusk ? 'golden' : 'night', C, inside = false, fill = dusk ? 0 : 6, kin = null;
  sky.userData.setColors(dusk ? 0xff8a5a : 0x0a1030, dusk ? 0xffd8a0 : 0x2a3a6a); scene.fog.color.setHex(dusk ? 0xc89a8a : 0x1a2440); ns.visible = !dusk; ns.userData.update(t, camera);
  if (river.userData.update) river.userData.update(t); updateAll(life, t);
  const renHold = () => { cucumber.visible = true; grip(ren, cucumber, { kind: 'fist', size: 1.2 }); };
  switch (sc.id) {
    case 1: { // hook: dusk river, two eyes and a dish just above the water
      kapAt(-2.35, { glow: 0.6 + 0.4 * Math.sin(t * 3) }); bubbles.visible = true; updateAll([bubbles], t); rips.visible = true; rips.userData.update(t);
      C = { ...push(v3(1.5, 0.9, -9.5), v3(0, 0.5, 2.5), 46, 0.25)(t / 4), raw: true }; break; }
    case 2: { // Grandma bows to the river; Ren refuses
      const fz = 2.0; put(fumi, -1.3, fz, Math.PI, 0); const bowU = E.inOut(clamp((t - vs('rule') - 0.9) / 0.6)) * (t < vs('bow') ? 1 : Math.max(0, 1 - (t - vs('bow')) / 0.4));
      act(fumi, t > vs('bow') - 0.1 ? 'stern' : 'beam', t > vs('bow') ? { ...lookAt(fumi, headP(ren)), armRx: -0.9 } : { bodyX: bowU * 0.75, headX: bowU * 0.3, armLx: -0.2, armRx: -0.2 }, 0.5);
      renAt(2.1, Math.PI, t > vs('eyes') - 0.1 ? 'smug' : 'bored', t > vs('eyes') ? { armLx: -1.2, armLz: 0.9, armRx: -1.2, armRz: -0.9 } : { ...lookAt(ren, headP(fumi)), armRx: -0.4 }); renHold();
      if (t < vs('bow') - 0.1) C = { ...glide(v3(-0.4, 2.6, -6.2), v3(-0.4, 2.8, -5.4), v3(-0.4, 1.9, 2.0), null, 46)((t - sc.start) / 3), raw: true };
      else if (t < vs('eyes') - 0.1) { C = cu(fumi, { ang: 0.25, d: 5.2, ly: -0.6, up: 0.05, fov: 42, zoom: 0.15 })(0.5); C.raw = true; fill = 2; }
      else { C = cu(ren, { ang: -0.2, d: 5.0, ly: -0.6, up: 0.05, fov: 42, zoom: 0.2 })((t - vs('eyes')) / 2); C.raw = true; fill = 2; }
      break; }
    case 3: { // montage: never bowed — river / teacher / cat
      const k = (t - sc.start) / (sc.end - sc.start);
      if (k < 0.34) { renAt(2.1, Math.PI, 'smug', { armLx: -1.2, armLz: 0.9, armRx: -1.2, armRz: -0.9, headY: 0.4 }); C = { cam: v3(2.6, 2.2, -2.5), look: v3(0.4, 1.9, 2.1), fov: 46, raw: true }; }
      else if (k < 0.67) { put(teacher, -0.8, 8, 0.9, 0); const b = E.inOut(clamp((t - sc.start - 1.3) / 0.4)); act(teacher, 'beam', { bodyX: b * 0.7, headX: b * 0.3 }, 0.4); put(ren, 1.3, 8.6, -2.0, 0); act(ren, 'bored', { armLz: 0.5, armRz: -0.5, headY: -0.5 }, 0.4);
        C = { cam: v3(4.2, 2.6, 2.5), look: v3(0.2, 1.8, 8.3), fov: 46, raw: true }; }
      else { cat.visible = true; cat.userData.update(t, v3(-0.6, 0, 8.4), 1.2, 0, 'sit'); cat.rotation.x = -0.25 * Math.max(0, Math.sin((t - sc.start) * 3)); put(ren, 1.4, 8.6, Math.PI * 0.5, 0); act(ren, 'smug', { headY: 0.8, armLz: 0.4 }, 0.4);
        C = { cam: v3(0.6, 1.6, 4.5), look: v3(0.2, 1.0, 8.5), fov: 48, raw: true }; }
      break; }
    case 4: { // evening: the river looks back — eyes in the foreground, Ren unaware
      renAt(1.2, Math.PI, 'flat', { armRx: -1.3 + Math.abs(Math.sin(t * 4)) * 0.4, headX: 0.15 }); renHold(); kapAt(-2.4, { glow: clamp((t - sc.start) / 1.2) }); bubbles.visible = true; updateAll([bubbles], t);
      C = { cam: v3(-0.9, 0.55, -6.2).add(camBreath(t, 0.01)), look: v3(0.3, 1.2, 1.2), fov: 44, raw: true }; break; }
    case 5: { // the kappa rises; polite greeting
      const rise = E.out(clamp((t - vs('kappa') + 0.6) / 1.4)); kapAt(lerp(-2.4, -1.15, rise), { glow: 0.3, munch: T.talking('K') ? 0.6 : 0 }); RISE.userData.update(t);
      renAt(1.2, Math.PI, 'surprise', { ...flinch(t, vs('kappa') - 0.5), ...lookAt(ren, kHead()) }); renHold();
      if (t < vs('evening') - 0.1) C = { ...glide(v3(1.4, 1.2, -9.0), v3(1.2, 2.2, -8.0), v3(0, 0.4, -3.4), v3(0, 1.6, -3.4), 46)((t - sc.start) / 3.3), raw: true };
      else { kap.userData.update(t, { glow: 0, munch: 0.6, bow: 0.12 * Math.sin(clamp((t - vs('evening')) / 1.1) * Math.PI) }); C = kcu({ x: 0.6, d: 3.4 }); fill = 3; }
      break; }
    case 6: { // "hi?" / "how rude" / it grabs his ankle and drags
      const drag = E.inOut(clamp((t - vs('drag') - 0.2) / 2.0)), rz = lerp(1.2, -0.4, drag);
      kapAt(-1.15, { glow: t > vs('rude') ? 1 : 0.3, reachR: t > vs('drag') ? 1 : 0, munch: T.talking('K') ? 0.6 : 0 });
      renAt(rz, Math.PI, 'scared', { ...flinch(t, vs('drag') + 0.1), armLx: drag > 0 ? -2.2 : -0.4, armRx: drag > 0 ? -2.0 : -1.2, bodyX: -0.3 * drag }); renHold();
      if (t < vs('rude') - 0.1) { C = cu(ren, { ang: 0.1, d: 5.0, ly: -0.6, up: 0.05, fov: 42, zoom: 0.2 })(0.5); C.raw = true; fill = 3; }
      else if (t < vs('drag') - 0.1) { C = kcu({ x: -0.5, d: 3.0, fov: 38 }); fill = 3; }
      else C = { cam: v3(5.0, 0.6, -0.8).add(camBreath(t, 0.02)), look: v3(0.2, 0.6, -1.2), fov: 50, raw: true };
      break; }
    case 7: { // cucumber throw + munch, still pulling: knees, then waist
      const deeper = E.inOut(clamp((t - vs('knees')) / 1.8)), rz = lerp(-0.4, -1.9, deeper);
      const thrown = t > vs('cucumber') + 0.4; kapAt(-1.15, { glow: 0.5, reachR: 1, reachL: thrown && t < vs('cucumber') + 1.2 ? 1 : 0, munch: t > vs('cucumber') + 1.1 ? 1 : 0 });
      renAt(rz, Math.PI, 'scared', { armRx: thrown ? -1.6 : -0.6, armLx: -1.0, bodyX: -0.2 }); if (!thrown) renHold();
      else if (t < vs('cucumber') + 1.2) { cucumber.visible = true; const from = headP(ren), to = kHead().add(v3(0.3, -1.0, 0.3)); toss(scene, cucumber, from, to, t, vs('cucumber') + 0.4, 0.8, { height: 1.2, spin: 6 }); }
      else { cucumber.visible = true; kap.userData.parts.arms[0].userData.hand.add(cucumber); cucumber.position.set(0, -0.1, 0.1); cucumber.scale.setScalar(3.2); }
      if (t < vs('crunch') - 0.1) C = { cam: v3(4.6, 1.4, -0.6).add(camBreath(t, 0.02)), look: v3(0.2, 1.0, -2.2), fov: 50, raw: true };
      else if (t < vs('knees') - 0.1) { C = kcu({ x: 0.8, d: 3.0 }); fill = 3; }
      else { C = cu(ren, { ang: 0.0, d: 5.4, ly: -0.6, up: 0.05, fov: 44, zoom: 0.15 })((t - vs('knees')) / 2); C.raw = true; fill = 3; }
      break; }
    case 8: { // Ren bows (deep) in the water
      const b = E.out(clamp((t - vs('okay') - 0.9) / 0.4)); kapAt(-1.15, { glow: 0.6, reachR: 0.8, munch: 0.3 });
      renAt(-1.9, Math.PI, b > 0.5 ? 'determined' : 'scared', { bodyX: b * 1.0, headX: b * 0.35, armLx: 0.2, armRx: 0.2 });
      C = { cam: v3(5.2, 1.6, -2.4).add(camBreath(t, 0.02)), look: v3(0.2, 0.8, -2.6), fov: 50, raw: true }; break; }
    case 9: { // the kappa must bow back — the dish spills
      const b = E.inOut(clamp((t - vs('mustbow') - 0.3) / 0.5)), dish = 1 - clamp((t - vs('mustbow') - 0.7) / 0.4);
      kapAt(-1.15, { bow: b, dish, glow: 0.2, munch: T.talking('K') ? 0.5 : 0 }); SPILL.userData.update(t);
      renAt(-1.9, Math.PI, 'surprise', { bodyX: 0.9 * (1 - clamp((t - vs('mustbow') - 1) / 0.5)), headX: 0.3, ...listen(t, 2) });
      if (t < vs('notagain') - 0.1) C = { cam: v3(5.2, 1.8, -2.4).add(camBreath(t, 0.02)), look: v3(0.1, 1.0, -2.8), fov: 50, raw: true };
      else { C = { cam: v3(0.9, 0.9, -1.0).add(camBreath(t, 0.015)), look: v3(0, 0.6, -3.0), fov: 42, raw: true }; fill = 3; }
      break; }
    case 10: { // soft as a noodle; Ren escapes up the ramp and runs home
      kapAt(-1.15, { limp: E.out(clamp((t - sc.start) / 0.8)), dish: 0, glow: 0 });
      const u = clamp((t - sc.start - 0.6) / 2.6), z = lerp(-1.9, 7, u); put(ren, RENX + u * 0.4, z, 0, -depthAt(z)); act(ren, 'scared', walk(u * 9, 2.4 * ren.scale.x * 1.4), 1.2); drips.visible = true; drips.position.copy(ren.position); updateAll([drips], t);
      C = { ...glide(v3(6.5, 3.2, -6.5), v3(6.0, 3.6, -4.5), v3(0, 0.8, -2.4), v3(0.4, 1.2, 1.5), 50)((t - sc.start) / 3.6), raw: true }; break; }
    case 11: { // Grandma at the door: did you bow? Twice.
      put(fumi, HOME.x - 1.1, HOME.z - 0.6, 0.3, 0); act(fumi, t > vs('twice') ? 'beam' : 'stern', { ...lookAt(fumi, headP(ren)), armLz: 0.5, armRz: -0.5 }, 0.4);
      put(ren, HOME.x + 0.9, HOME.z - 2.0, -0.9 + Math.PI, 0); act(ren, 'sleepy', { headX: 0.25, armLz: 0.2, armRz: -0.2 }, 0.3); drips.visible = true; drips.position.copy(ren.position); updateAll([drips], t);
      if (t < vs('twice') - 0.1) { C = cu(fumi, { ang: 0.2, d: 5.2, ly: -0.6, up: 0.05, fov: 42, zoom: 0.15 })(0.5); C.raw = true; fill = 3; }
      else { C = cu(ren, { ang: 0.1, d: 4.8, ly: -0.6, up: 0.05, fov: 42, zoom: 0.25 })((t - vs('twice')) / 1.2); C.raw = true; fill = 3; }
      break; }
    case 12: { // now he bows to everyone: grandma, teacher, mailman, the fridge
      const k = t - vs('now'), bowAt = t0 => { const b = E.inOut(clamp((t - t0) / 0.3)) * (1 - E.inOut(clamp((t - t0 - 0.6) / 0.3))); return { bodyX: b * 0.9, headX: b * 0.3 }; };
      if (k < 1.25) { put(fumi, HOME.x - 1.1, HOME.z - 0.6, 0.6, 0); act(fumi, 'beam', {}, 0.4); put(ren, HOME.x + 0.6, HOME.z - 1.6, Math.PI - 0.9, 0); act(ren, 'beam', bowAt(vs('now') + 0.3), 0.4);
        C = { cam: v3(HOME.x + 5, 2.4, HOME.z - 6), look: v3(HOME.x - 0.2, 1.6, HOME.z - 1.2), fov: 46, raw: true }; }
      else if (k < 1.95) { put(teacher, -0.6, 8.2, 1.2, 0); act(teacher, 'surprise', { headY: doubleTake(t, vs('now') + 1.35, 1) * 0.5 }, 0.4); put(ren, 1.4, 8.4, -1.9, 0); act(ren, 'beam', bowAt(vs('now') + 1.3), 0.4);
        C = { cam: v3(3.8, 2.5, 3.0), look: v3(0.4, 1.7, 8.3), fov: 46, raw: true }; }
      else if (k < 2.65) { put(mailman, -0.6, 8.2, 1.2, 0); act(mailman, 'beam', bowAt(vs('now') + 2.1), 0.4); put(ren, 1.4, 8.4, -1.9, 0); act(ren, 'beam', bowAt(vs('now') + 2.0), 0.4);
        C = { cam: v3(3.8, 2.5, 3.0), look: v3(0.4, 1.7, 8.3), fov: 46, raw: true }; }
      else { inside = true; const p = KIT.clone().add(v3(1.2, 0, -0.5)); put(ren, p.x, p.z, 2.2, 0); act(ren, 'beam', bowAt(vs('now') + 2.75), 0.4); fill = 4;
        C = { cam: KIT.clone().add(v3(-1.6, 2.6, 3.6)), look: KIT.clone().add(v3(2.4, 1.8, -2.4)), fov: 50, raw: true }; }
      break; }
    case 13: { // the kappa peeks out of the river and bows politely; question
      const b = 0.6 * Math.max(0, Math.sin(clamp((t - sc.start - 0.6) / 1.4) * Math.PI)); kapAt(-1.9, { bow: b, dish: 1, glow: 0.4 });
      C = { ...glide(v3(3.5, 1.6, 2.5), v3(5.5, 3.2, 6.5), v3(0, 0.9, -3.4), v3(0, 0.6, -4), 46)(clamp((t - sc.start) / 3.3)), raw: true }; fill = 2;
      kin = ['Would', 'YOU', 'remember', 'to', 'bow?']; break; }
  }
  const r = T.finish(t, C, { mood, inside, night: 0, camFill: fill, kin, kinT0: vs('question'), HL, kinColors: ['#fff', '#ffd24a', '#fff', '#fff', '#46d6e0'] }); cut.update(t); return r;
};
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;

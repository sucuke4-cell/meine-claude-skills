// "The Hundred-Year Shop" — tsukumogami folklore, original story/town/cast. Oboro Lane (snowy old street) + Grandpa's shop. humor: medium.
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { v3, mat, makeSky, contactShadow, ground, canvasTex, rainField } from '../../shared/world_kit.js';
import { nightSky, horizonRing } from '../../shared/sky_kit.js';
import { rimShade } from '../../shared/light_kit.js';
import { grip } from '../../shared/hand_kit.js';
import { rbox, chair, signboard } from '../../shared/prop_kit.js';
import { motes, updateAll } from '../../shared/life_kit.js';
import { machiya, chochin, toro, shopShelves, lanternYokai, umbrellaYokai, teapotYokai } from '../../shared/japan_kit.js';
import { lookAt, flinch, listen } from '../../shared/acting_kit.js';
import { cuts } from '../../shared/cut_kit.js';
import { E, clamp, lerp, walk, camBreath } from '../../shared/motion_kit.js';
import { setupStage, storyTools, roleHL } from '../../shared/story_kit.js';
const VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur;
const stage = await setupStage(TL); const { scene, camera } = stage;
const sky = makeSky(0x0a1030, 0x2a3a6a, 2600); scene.add(sky); stage.sky = sky; scene.fog = new THREE.Fog(0x1a2440, 50, 260);
const ns = nightSky({ seed: 12, moonAz: 0.4, moonEl: 0.35, moonSize: 1.2, shooting: 0 }); scene.add(ns);
scene.add(horizonRing({ center: v3(0, 0, 0), radius: 220, kind: 'mountains', fogColor: 0x1a2440 }));
const S16 = o => { o.scale.setScalar(1.6); return o; };

// ================= OBORO LANE (exterior) =================
const lane = ground(300, 300, 'stone', 0xb8bcc8, 0xa0a4b0, 40); scene.add(lane);
const life = [];
for (let i = 0; i < 8; i++) for (const side of [-1, 1]) { const m = S16(machiya({ seed: 60 + i * 2 + (side > 0), w: 6, noren: [0x1e3a6a, 0x6a1e1e, 0x2a5a3a, 0x3a2a5a][(i + side + 4) % 4], lit: 0.85 })); m.position.set(side * 9.5, 0, -40 + i * 10); m.rotation.y = side > 0 ? -Math.PI / 2 : Math.PI / 2; scene.add(m); life.push(m.userData.lantern); }
const SHOP = v3(-9.5, 0, 0);   // the shop = left house at z 0 (i = 4), door faces +x
const sign = signboard('100-YEAR SHOP', '#f2d08a', 2.2); sign.scale.setScalar(1.6); sign.position.set(-4.4, 4.6, 0); sign.rotation.y = Math.PI / 2; scene.add(sign);
for (let i = 0; i < 6; i++) { const l = S16(toro({ light: 4 })); l.position.set((i % 2 ? 4.6 : -4.6), 0, -30 + i * 12); scene.add(l); }
const snow = motes(400, { x0: -14, x1: 14, y0: 0, y1: 16, z0: -30, z1: 30 }, 0xffffff, 0.08, 4); scene.add(snow);
const rain = rainField(1800, 40, 22, 6); rain.position.set(0, 0, 20); scene.add(rain); { const u = rain.userData.update; rain.userData.update = t => u(t, 0, 0); }

// ================= THE SHOP (interior, far away) =================
const IN = v3(3000, 0, 0), shop = new THREE.Group(); shop.position.copy(IN); scene.add(shop);
const W = 7, Dp = 6, H = 4.6; const inP = (x, y, z) => IN.clone().add(v3(x, y, z));
{ const fl = new THREE.Mesh(new THREE.PlaneGeometry(W * 2, Dp * 2), mat(0x6a4a2e, { roughness: 0.9 })); fl.rotation.x = -Math.PI / 2; shop.add(fl);
  const wallM = mat(0xd8c8a8, { roughness: 0.9 }), beam = mat(0x3a2618);
  const back = new THREE.Mesh(new THREE.BoxGeometry(W * 2, H, 0.2), wallM); back.position.set(0, H / 2, -Dp); shop.add(back);
  for (const s of [-1, 1]) { const w = new THREE.Mesh(new THREE.BoxGeometry(0.2, H, Dp * 2 - 0.2), wallM); w.position.set(s * W, H / 2, 0); shop.add(w); }
  const ceil = new THREE.Mesh(new THREE.PlaneGeometry(W * 2, Dp * 2), mat(0x4a3424)); ceil.rotation.x = Math.PI / 2; ceil.position.y = H; shop.add(ceil);
  for (let x = -W + 1.75; x < W; x += 3.5) { const b = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.25, Dp * 2), beam); b.position.set(x, H - 0.15, 0); shop.add(b); }
  // shoji sliding doors on the front (z +Dp): two panels that slam shut
  const shojiTex = canvasTex(128, 256, (c, w, h) => { c.fillStyle = '#f4ecd8'; c.fillRect(0, 0, w, h); c.strokeStyle = '#3a2618'; c.lineWidth = 5; for (let x = 0; x <= w; x += 32) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x, h); c.stroke(); } for (let y = 0; y <= h; y += 42) { c.beginPath(); c.moveTo(0, y); c.lineTo(w, y); c.stroke(); } });
  const sm = new THREE.MeshStandardMaterial({ map: shojiTex, emissive: 0x2a3050, emissiveIntensity: 0.4 });
  shop.userData.doors = [-1, 1].map(s => { const d = new THREE.Mesh(new THREE.BoxGeometry(3.0, 3.6, 0.1), sm); d.position.set(s * 4.5, 1.8, Dp - 0.1); shop.add(d); return d; });
  for (const s of [-1, 1]) { const fw = new THREE.Mesh(new THREE.BoxGeometry(W - 3, H, 0.2), wallM); fw.position.set(s * (W + 3) / 2 + s * 0.01, H / 2, Dp + 0.02); shop.add(fw); } }
for (const [x, sd] of [[-4.2, 1], [0, 2], [4.2, 3]]) { const sh = shopShelves({ w: 3.6, h: 3.4, seed: sd }); sh.position.set(x, 0, -Dp + 0.6); shop.add(sh); }
const counter = rbox(4.2, 1.5, 1.2, 0.06, mat(0x5a3a22, { roughness: 0.7 })); counter.position.set(2.2, 0.75, 0.6); shop.add(counter);
// old wall clock with a pendulum (hands move to 12)
const clock = new THREE.Group(); { const cb = rbox(1.0, 1.8, 0.35, 0.05, mat(0x4a2a18)); clock.add(cb); const face = new THREE.Mesh(new THREE.CircleGeometry(0.36, 32), mat(0xf2ead8)); face.position.set(0, 0.45, 0.18); clock.add(face);
  const hm = mat(0x111111); clock.userData.hour = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.2, 0.01), hm); clock.userData.min = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.3, 0.01), hm);
  for (const h of [clock.userData.hour, clock.userData.min]) { h.geometry.translate(0, h.geometry.parameters.height / 2, 0); h.position.set(0, 0.45, 0.19); clock.add(h); }
  const pend = new THREE.Group(); pend.position.set(0, 0.1, 0.18); const rod = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.6, 0.01), mat(0xc8a040, { metalness: 0.7 })); rod.position.y = -0.3; pend.add(rod); const bob = new THREE.Mesh(new THREE.CircleGeometry(0.1, 16), mat(0xc8a040, { metalness: 0.7 })); bob.position.set(0, -0.62, 0.01); pend.add(bob); clock.add(pend); clock.userData.pend = pend; }
clock.position.copy(inP(-5.6, 2.6, -Dp + 0.3)); scene.add(clock);
const lampL = new THREE.PointLight(0xffc880, 18, 18, 1.4); lampL.position.copy(inP(0, H - 0.6, 0)); scene.add(lampL);
const redL = new THREE.PointLight(0xff3a2a, 0, 16, 1.4); redL.position.copy(inP(0, 2, -2)); scene.add(redL);
const armchair = new THREE.Group(); { const am = mat(0x6a2a2a, { roughness: 0.9 }); const seat = rbox(1.6, 0.4, 1.5, 0.15, am); seat.position.y = 0.7; armchair.add(seat); const backR = rbox(1.6, 1.6, 0.35, 0.15, am); backR.position.set(0, 1.5, -0.6); armchair.add(backR);
  for (const s of [-1, 1]) { const arm = rbox(0.3, 0.6, 1.5, 0.1, am); arm.position.set(s * 0.8, 1.0, 0); armchair.add(arm); }
  for (const [x, z] of [[-0.65, -0.6], [0.65, -0.6], [-0.65, 0.6], [0.65, 0.6]]) { const l = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.05, 0.5, 8), mat(0x3a2618)); l.position.set(x, 0.25, z); armchair.add(l); } }
armchair.position.copy(inP(-4.2, 0, 2.4)); armchair.rotation.y = 0.6; scene.add(armchair);

// ================= YOKAI + CAST =================
const lan = lanternYokai({ size: 2.2 }); lan.position.copy(inP(-1.2, 3.3, -1.5)); scene.add(lan);
const umb = umbrellaYokai({ color: 0x2a5a9a }); scene.add(umb);
const pot = teapotYokai({ size: 1.3 }); pot.position.copy(inP(2.6, 1.5, 0.6)); scene.add(pot);
const chairFace = lanternYokai({ size: 1.0, color: 0x6a2a2a }); chairFace.userData.body.children[0].visible = false; chairFace.position.copy(v3(0.8, 1.15, 0.78).applyAxisAngle(v3(0, 1, 0), 0.6).add(inP(-4.2, 0, 2.4))); chairFace.rotation.y = 0.6; chairFace.visible = false; scene.add(chairFace);
const mk = (name, o) => { const a = makeBlockAvatar({ shoes: 0x2a2a2a, ...o }); a.name = name; a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x)); scene.add(a); rimShade(a); return a; };
const mika = mk('Mika', { seed: 61, scale: 0.45, skin: 0xf2d0b0, shirt: 'puffer', color: 0xc83a4a, sleeve: 0xc83a4a, pants: 0x2a2a3a, boots: true, hair: { style: 'long', color: 0x1a1414 }, scarf: 0xf2e8d8, face: { lashes: true } });
const dad = mk('Dad', { seed: 62, scale: 0.55, skin: 0xe8c0a0, shirt: 'jacket', color: 0x5a6a5a, sleeve: 0x5a6a5a, pants: 0x3a3a4a, hair: { style: 'slick', color: 0x2a2020 }, glasses: 'square', face: {} });
const bag = new THREE.Mesh(new THREE.SphereGeometry(0.2, 14, 10), mat(0x111114, { roughness: 0.4 })); bag.scale.y = 1.2; scene.add(bag);
const ALL = [mika, dad];
const T = storyTools(stage, TL, { N: [], M: [mika], D: [dad] }); const { put, act, cu, headP, push, glide } = T;
const HL = roleHL({ key: /hundred|100/i, red: /trash|junk|revenge/i, green: /thank/i, gold: /umbrella/i });
const cut = cuts(stage.renderer.domElement, [['whip', vs('shop') + 2.1], ['flash', vs('midnight') + 2.2, { half: 0.12 }], ['zoomBlur', vs('lantern') + 0.4], ['zoomBlur', vs('revenge') + 0.2], ['dip', vs('now') - 0.15, { half: 0.3 }], ['dip', vs('chair') - 0.15, { half: 0.25 }], ['dip', TL.duration - 0.35, { half: 0.35 }]]);
const objCU = (p, o = {}) => ({ cam: p.clone().add(v3(o.x ?? 0.4, o.y ?? 0.15, o.d ?? 2.4)).add(camBreath(T.T, 0.012)), look: p.clone().add(v3(0, o.ly ?? 0, 0)), fov: o.fov ?? 40, raw: true });

window.renderAt = function (t) {
  T.begin(t); ALL.forEach(a => a.visible = false); bag.visible = false; umb.visible = true; snow.visible = false; rain.visible = false; chairFace.visible = false;   // reset every frame (a shot hid it) — the 3 resets after the comment never ran before 2026-12-01 (found by edit-check)
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1];
  let mood = 'night', inside = true, C, fill = 4, kin = null; ns.userData.update(t, camera); updateAll(life, t);
  const doorsShut = clamp((t - vs('revenge') - 0.1) / 0.25); shop.userData.doors.forEach((d, i) => d.position.x = (i ? 1 : -1) * lerp(4.5, 1.5, E.out(doorsShut)) * (t > vs('now') - 0.2 ? 0 : 1) + (t > vs('now') - 0.2 ? (i ? 4.5 : -4.5) : 0));
  const tMid = vs('midnight') + 2.2, awake = t > tMid;
  // clock: 11:59 → 12:00 at the strike, pendulum swings
  { const k = clamp((t - vs('midnight')) / 2.2); clock.userData.min.rotation.z = -(59 + k) / 60 * Math.PI * 2; clock.userData.hour.rotation.z = -(11 + (59 + k) / 60) / 12 * Math.PI * 2; clock.userData.pend.rotation.z = Math.sin(t * 3.2) * 0.25; }
  const dim = t > vs('revenge') && t < vs('blink') ? 1 : 0; lampL.intensity = 18 * (1 - 0.75 * dim) * (t > vs('chair') ? 0.6 : 1); redL.intensity = 14 * dim;
  const shake = awake && t < vs('wait') ? 0.04 : 0;
  // yokai state
  const lanEye = t < 2.4 ? 0 : t < tMid ? (t < 3.2 ? E.out(clamp((t - 2.4) / 0.3)) : 0) : E.out(clamp((t - vs('lantern') - 0.3) / 0.4));
  lan.userData.update(t, { eye: lanEye, tongue: t > vs('lantern') + 1.4 && t < vs('blink') ? E.out(clamp((t - vs('lantern') - 1.4) / 0.5)) : 0, glow: dim, blink: t > vs('blink') && t < vs('blink') + 1.2, sway: awake ? 1 : 0 });
  pot.userData.update(t, { eye: awake && t > vs('tea') - 0.4 ? 1 : 0, talk: T.talking('P'), steam: t > vs('blink') + 1 && t < vs('blink') + 2 ? 1 : 0.3, glow: dim });
  // umbrella: on the shelf until it hops off, then hops toward the counter
  const hopU = clamp((t - vs('umbrella') - 0.5) / 2.2);
  { const p0 = inP(4.2, 2.6, -Dp + 0.7), p1 = inP(1.0, 0, 1.6); const onShelf = t < vs('umbrella') + 0.5; const p = onShelf ? p0 : p0.clone().lerp(p1, E.out(hopU)); if (!onShelf && hopU < 1) p.y = lerp(2.6, 0, E.out(clamp(hopU * 2.5))); umb.position.copy(p); umb.rotation.y = onShelf ? 0 : 0.5;
    umb.userData.update(t, { eye: awake ? 1 : 0, tongue: (T.talking('U') && t < vs('wait')) ? 0.8 : 0, hop: !onShelf && (hopU < 1 || T.talking('U')) ? (t * 1.8) % 1 : null, glow: dim, cry: t > vs('blink') + 2 && t < vs('now'), open: 0 }); }
  const shopShake = s => { if (s) scene.children.forEach(() => { }); };
  switch (sc.id) {
    case 1: { // hook: the wall clock and the lantern's eye opening in the dark shop
      lampL.intensity = 6; fill = 0; C = t < 1.6 ? objCU(clock.position, { x: 0.3, y: 0.3, d: 2.4, ly: 0.3 }) : objCU(lan.position, { x: 0.4, d: 3.4, fov: 40 }); break; }
    case 2: { // exterior → Dad throws things into the bag, Mika protests
      if (t < vs('shop') + 2.1) { inside = false; snow.visible = true; updateAll([snow], t); C = { ...glide(v3(3, 2.5, 24), v3(2, 3, 16), v3(-6, 3, 0), v3(-8, 3.2, 0), 46)((t - sc.start) / 3.2), raw: true }; fill = 0; break; }
      put(dad, IN.x + 0.8, IN.z - 1.6, -0.6, 0); put(mika, IN.x - 1.6, IN.z + 0.6, 0.7, 0); act(dad, 'stern', { armRx: -1.2 + Math.sin(t * 5) * 0.3, ...lookAt(dad, t > vs('junk') - 0.2 ? headP(mika) : inP(0.8, 1.2, -4.6)) }, 0.6); grip(dad, bag, { kind: 'hang', size: 1.1 }); bag.visible = t < vs('junk') - 0.1;
      put(mika, IN.x - 1.6, IN.z + 0.6, 0.7, 0); act(mika, 'worried', { ...lookAt(mika, headP(dad)), armLx: -0.8, armRx: -0.8 }, 0.6);
      if (t < vs('junk') - 0.1) C = { cam: inP(4.5, 2.6, 4.6), look: inP(-0.5, 1.8, -1.2), fov: 50, raw: true };
      else { mika.visible = false; C = cu(dad, { ang: 0.4, d: 5.0, ly: -0.6, up: 0.05, fov: 42, zoom: 0.2 })((t - vs('junk')) / 2); C.raw = true; }
      break; }
    case 3: { // midnight: the clock strikes; everything trembles
      put(dad, IN.x + 0.8, IN.z - 1.6, -0.6, 0); act(dad, 'surprise', { ...flinch(t, tMid) }, 0.5); put(mika, IN.x - 1.6, IN.z + 0.6, 0.7, 0); act(mika, 'scared', { ...flinch(t, tMid + 0.05), ...lookAt(mika, clock.position) }, 0.5); bag.visible = true; grip(dad, bag, { kind: 'hang', size: 1.1 });
      if (t < tMid) { fill = 0; lampL.intensity = 7; C = objCU(clock.position, { x: 0.3, y: 0.4, d: 2.6, ly: 0.4, fov: 40 }); }
      else C = { cam: inP(0, 3.0, 5.2).add(v3(Math.sin(t * 40) * shake, 0, 0)), look: inP(0, 1.8, -3), fov: 54, raw: true };
      break; }
    case 4: { // the lantern's eye and tongue; Mika's reaction
      put(mika, IN.x - 1.6, IN.z + 0.6, 0.4, 0); act(mika, 'scared', { ...lookAt(mika, lan.position), ...flinch(t, vs('lantern') + 1.4) }, 0.5);
      C = t < vs('lantern') + 2.1 ? objCU(lan.position, { x: 0.3, d: 3.2, fov: 40 }) : { ...cu(mika, { ang: 0.5, d: 5.0, ly: -0.6, up: 0.05, fov: 42, zoom: 0.2 })(0.5), raw: true }; break; }
    case 5: { // the umbrella hops off the shelf, then shouts
      put(mika, IN.x - 1.6, IN.z + 0.6, 0.4, 0); act(mika, 'surprise', lookAt(mika, umb.position.clone().add(v3(0, 1.5, 0))), 0.5);
      C = t < vs('hop') - 0.1 ? { cam: inP(-0.5, 2.4, 3.6), look: umb.position.clone().add(v3(0, 1.2, 0)), fov: 50, raw: true } : objCU(umb.position.clone().add(v3(0, 1.4, 0)), { x: 0.3, d: 2.6, fov: 40 }); break; }
    case 6: { // the teapot complains
      C = objCU(pot.position.clone().add(v3(0, 0.6, 0)), { x: -0.3, y: 0.2, d: 2.4, fov: 38 }); break; }
    case 7: { // doors slam, red shadows, the old things close in on Dad
      put(dad, IN.x + 0.8, IN.z + 2.6, Math.PI, 0); const back = clamp((t - vs('revenge')) / 3); act(dad, 'scared', { ...flinch(t, vs('revenge') + 0.15), armLx: -1.2, armRx: -1.2, bodyX: -0.25 }, 0.6); grip(dad, bag, { kind: 'hang', size: 1.1 }); bag.visible = t < vs('what') - 0.1;
      umb.position.copy(inP(lerp(1.0, 0.9, back), 0, lerp(1.6, 1.0, back)));
      if (t < vs('what') - 0.1) C = { cam: inP(3.0, 2.4, -2.6).add(v3(Math.sin(t * 40) * 0.03, 0, 0)), look: inP(0.6, 1.8, 2.4), fov: 54, raw: true };
      else { umb.visible = false; C = cu(dad, { ang: 0.5, d: 5.0, ly: -0.6, up: 0.05, fov: 42, zoom: 0.25 })((t - vs('what')) / 1.3); C.raw = true; }
      break; }
    case 8: { // Mika steps in between and bows
      put(dad, IN.x + 0.8, IN.z + 2.6, Math.PI, 0); act(dad, 'scared', {}, 0.4); put(mika, IN.x + 0.4, IN.z + 0.9, Math.PI, 0); const b = E.inOut(clamp((t - vs('wait') - 2.4) / 0.5));
      act(mika, 'sad', { bodyX: b * 0.9, headX: b * 0.3, armLx: -0.3 + b * 0.3, armRx: -0.3 + b * 0.3 }, 0.5);
      if (t < vs('wait') + 2.2) { C = cu(mika, { ang: 0.25, d: 5.0, ly: -0.6, up: 0.05, fov: 42, zoom: 0.2 })(0.5); C.raw = true; }
      else C = { cam: inP(3.2, 2.3, -2.9), look: inP(0.5, 1.4, 1.4), fov: 52, raw: true };
      break; }
    case 9: { // blink, sniff, cry
      put(mika, IN.x + 0.4, IN.z + 0.9, Math.PI, 0); act(mika, 'beam', {}, 0.4);
      const k = t - vs('blink'); C = k < 1.1 ? objCU(lan.position, { x: 0.3, d: 3.2 }) : k < 2.0 ? objCU(pot.position.clone().add(v3(0, 0.6, 0)), { x: -0.3, d: 2.3 }) : objCU(umb.position.clone().add(v3(0, 1.4, 0)), { x: 0.3, d: 2.5 }); break; }
    case 10: { // rainy day: the umbrella walks Mika to school
      inside = false; mood = 'storm'; rain.visible = true; updateAll([rain], t); const u = clamp((t - sc.start) / (sc.end - sc.start)), z = lerp(-6, 10, u);
      put(mika, 0.2, z, 0, 0); act(mika, 'beam', walk(u * 16, 2.4 * mika.scale.x), 0.6); umb.position.set(0.9, 0, z + 0.2); umb.rotation.y = 0;
      umb.userData.update(t, { eye: 1, open: 1, hop: (t * 2) % 1, tongue: 0.3 }); umb.scale.setScalar(1.1);
      C = { cam: v3(4.5, 2.6, z + 6.5), look: v3(0.4, 2.2, z), fov: 48, raw: true }; fill = 2; break; }
    case 11: { // Dad in the old armchair; the chair opens one eye. Question.
      umb.scale.setScalar(1); put(dad, armchair.position.x, armchair.position.z + 0.2, 0.6, T.sitY(dad, 0.95)); act(dad, 'flat', { ...T.SIT, armLx: -1.0, armRx: -1.0, headX: 0.2 }, 0.3);
      chairFace.visible = true; chairFace.userData.update(t, { eye: t > vs('chair') + 1.6 ? 1 : 0, glow: 0.3 });
      C = t < vs('question') ? { ...push(inP(-1.2, 2.2, 6.0), inP(-4.2, 1.6, 2.4), 46, 0.25)((t - sc.start) / 3.5), raw: true } : { cam: chairFace.position.clone().add(v3(Math.sin(0.6) * 2.0 + 0.4, 0.5, Math.cos(0.6) * 2.0)), look: chairFace.position.clone(), fov: 40, raw: true };
      if (t >= vs('question')) kin = ['What', 'would', 'YOUR', 'things', 'say', 'about', 'you?']; break; }
  }
  if (!inside) { sky.visible = true; } else { sky.visible = true; }
  const r = T.finish(t, C, { mood, inside, night: 0, camFill: fill, kin, kinT0: vs('question'), HL, kinColors: ['#fff', '#fff', '#ffd24a', '#46d6e0', '#fff', '#fff', '#fff'] }); cut.update(t); return r;
};
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;

// meta1 "We Just Found Out We're Inside a TikTok Story…" — original meta comedy. humor: strong.
// Locations: Loopwick street with Mr. Pemberton's bakery (x 0) · Chef Rosa's cooking-show studio = "the wrong video" (x 2600)
// Skill pass (MANDATORY): background → makeWorld town + horizonRing + treeWall (big-worlds, mood-skies); life → birds, bunting, smoke,
//   butterflies, leaves, motes (living-worlds); surfaces → TEX/grassTufts (fine-details); interior → buildRoom('kitchen') + studio lights
//   (interiors); people → body-motion + acting lookAt/flinch; meta tools: a 3D FOLLOW button in the sky, a looping background extra,
//   impact-fx typewriter for the narrator's "said Juno, angrily", glitch text, edges of the world fading (overlay), cut_kit whips that make
//   the characters dizzy; comedy → storytime-comedy close-ups + silence; ending → comeback-engine end card + comment trigger. No badge.
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { v3, mat, makeSky, cloudField, treeRound, treePine, building, contactShadow, canvasTex } from '../../shared/world_kit.js';
import { horizonRing, treeWall } from '../../shared/sky_kit.js';
import { makeWorld } from '../../shared/city_kit.js';
import { TEX as DT, texMat, grassTufts } from '../../shared/detail_kit.js';
import { rbox, signboard, table, TEX } from '../../shared/prop_kit.js';
import { smoke, birds, bunting, leaves, butterflies, motes, updateAll } from '../../shared/life_kit.js';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { buildRoom } from '../../shared/room_kit.js';
import { rimShade } from '../../shared/light_kit.js';
import { grip } from '../../shared/hand_kit.js';
import { lookAt, flinch } from '../../shared/acting_kit.js';
import { walk, E, clamp, lerp } from '../../shared/motion_kit.js';
import { cuts } from '../../shared/cut_kit.js';
import { frameOn } from '../../shared/frame_kit.js';
import { bodyLife, talkBeats, reactTo } from '../../shared/body_kit.js';
import { addLens, godRays } from '../../shared/lens_kit.js';
import { endCard } from '../../shared/comeback_kit.js';
import { typewriter, glitchText, flashes, useCanvas } from '../../shared/impact_fx.js';
import { setupStage, storyTools, roleHL } from '../../shared/story_kit.js';
const VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur;
const stage = await setupStage(TL, { far: 4000 }); const { scene, camera } = stage; useCanvas(stage.renderer.domElement);
const sky = makeSky(0x6aa6ee, 0xffe2c4, 3000); scene.add(sky); stage.sky = sky; scene.add(cloudField(14, 1100, 150, 21)); scene.fog = new THREE.Fog(0xd8e4f0, 140, 1200);
const txt = (w, h, draw) => { const t = canvasTex(w, h, draw); t.colorSpace = THREE.SRGBColorSpace; return t; };

// ================= LOOPWICK STREET (x 0) =================
const town = makeWorld({ center: v3(0, 0, 0), radius: 180, style: 'town', seed: 64, clear: [{ x: 0, z: -4, r: 36 }] }); scene.add(town.group);
scene.add(horizonRing({ center: v3(0, 0, 0), radius: 320, kind: 'hills', color: 0x5a8060, fogColor: 0xc8d8e0, seed: 3 }));
scene.add(treeWall({ center: v3(0, 0, -4), radius: 36, rows: 1, seed: 8, gaps: [{ a: Math.PI / 2, w: 2.4 }] }));
const HOUSES = [[-15, 0xa8d0e8, 0x3a5a7a], [-4, 0xf4dc90, 0x8a4a3a], [7, 0xf2b8a0, 0x5a3a2a], [18, 0xb8e0b0, 0x4a6a4a]];
const houses = HOUSES.map(([x, w, r], i) => { const h = building({ w: 9, h: 5.4, d: 7, wallColor: w, roofColor: r, wall: i % 2 ? 'brick' : 'plaster', windowRows: 2, windowCols: 3, lit: 0.4, doorSide: 1, chimney: i % 2 === 0, seed: 30 + i }); h.position.set(x, 0, -15); scene.add(h); return h; });
const bakerySign = signboard("PEMBERTON'S", '#f2d08a', 3.4); bakerySign.position.set(7, 4.3, -11.35); scene.add(bakerySign);
const street = new THREE.Mesh(new THREE.PlaneGeometry(100, 30), texMat(TEX.cobble(0xb8ac98, 7), 18, 5.4)); street.rotation.x = -Math.PI / 2; street.position.set(0, 0.02, -2); scene.add(street);
scene.add(grassTufts(260, { x0: -30, x1: 30, z0: -11.3, z1: -10.9 }, { flowers: 0.4, seed: 12 }));
for (const [x, z, s] of [[-26, -4, 1], [26, -4, 2]]) { const t = treeRound(s, 1.2); t.position.set(x, 0, z); scene.add(t); }
for (const [x, z, s] of [[-38, -24, 3], [38, -26, 4]]) { const t = treePine(s, 1.3); t.position.set(x, 0, z); scene.add(t); }
// bread display in front of the bakery
const breadTable = table({ w: 2.2, d: 0.9 }); breadTable.position.set(7, 0, -9.6); scene.add(breadTable);
for (let i = 0; i < 5; i++) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.22, 14, 10), mat(0xc8883a, { roughness: 0.8 })); b.scale.set(1.4, 0.7, 0.9); b.position.set(6.2 + i * 0.4, 0.92, -9.6); scene.add(b); }
// the FOLLOW button in the sky (it "wasn't supposed to be there yet")
const followBtn = new THREE.Mesh(new THREE.PlaneGeometry(4.6, 1.4), new THREE.MeshBasicMaterial({ transparent: true, side: THREE.DoubleSide, map: txt(920, 280, (c, W, H) => { c.fillStyle = '#ff3b5c'; c.beginPath(); c.roundRect(6, 6, W - 12, H - 12, 130); c.fill(); c.strokeStyle = '#fff'; c.lineWidth = 10; c.stroke();
  c.fillStyle = '#fff'; c.font = 'bold 150px Arial'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('FOLLOW ➜', W / 2, H / 2 + 8); }) }));
followBtn.position.set(-2, 7.5, -12); scene.add(followBtn);
const life = [birds(8, v3(0, 26, -30), 24, 4), leaves(24, { x0: -14, x1: 14, y0: 0.3, y1: 5, z0: -11, z1: -7 }, undefined, 6), butterflies(3, v3(6, 1.3, -8.5), 2.5, 0xffd040, 5),
  bunting(v3(-12, 5.4, -10.4), v3(12, 5.4, -10.4), { count: 26, sag: 0.8, colors: [0xff5a8a, 0xffd24a, 0x5ad0ff] }), smoke(houses[2].localToWorld(v3(-3, 6.4, -1.5)), { height: 5 })];
life.forEach(o => scene.add(o));
const rays = godRays({ pos: v3(-4, 20, -12), dir: v3(0.3, -1, 0.4), length: 22, radius: 2.0, count: 5, opacity: 0.1 }); scene.add(rays);
// ================= COOKING STUDIO (x 2600) — "the wrong video" =================
const KX = 2600; const studio = buildRoom('kitchen', { w: 10, d: 8, h: 4.4 }); studio.group.position.set(KX, 0, 0); scene.add(studio.group); studio.group.traverse(o => { if (o.isMesh) o.castShadow = false; });
const counter = rbox(3.2, 1.0, 1.0, 0.04, mat(0xf4f0e8)); counter.position.set(KX, 0.5, 0.2); scene.add(counter);
const bowl = new THREE.Mesh(new THREE.SphereGeometry(0.3, 18, 10, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2), mat(0x5ab0d8, { side: THREE.DoubleSide })); bowl.position.set(KX + 0.4, 1.3, 0.2); scene.add(bowl);
const butter = rbox(0.3, 0.14, 0.18, 0.02, mat(0xfff0a0)); scene.add(butter);
const studioLights = [-2.4, 2.4].map(x => { const g = new THREE.Group(); const stand = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 2.6, 8), mat(0x2a2a2a)); stand.position.y = 1.3; g.add(stand); const head = rbox(0.6, 0.45, 0.35, 0.05, mat(0x2a2a2a)); head.position.y = 2.7; g.add(head);
  const lens = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.35), new THREE.MeshBasicMaterial({ color: 0xfff6d8 })); lens.position.set(0, 2.7, 0.18); g.add(lens); g.position.set(KX + x * 1.5, 0, 2.2); g.rotation.y = Math.PI + (x > 0 ? 0.9 : -0.9); scene.add(g); return g; });
const onAir = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 0.45), new THREE.MeshBasicMaterial({ map: txt(280, 90, (c, W, H) => { c.fillStyle = '#d82a2a'; c.fillRect(0, 0, W, H); c.fillStyle = '#fff'; c.font = 'bold 54px Arial'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('ON AIR', W / 2, H / 2 + 3); }) }));
onAir.position.set(KX, 3.6, -3.94); scene.add(onAir);
const studioLife = [motes(40, { x0: KX - 4, x1: KX + 4, y0: 0.5, y1: 3.5, z0: -3, z1: 3 }, 0xfff0d0, 0.04, 9), smoke(v3(KX - 0.8, 1.2, 0.2), { height: 0.9 })];
studioLife.forEach(o => scene.add(o));

// ================= CAST =================
const mk = (name, o) => { const a = makeBlockAvatar({ shoes: 0x2a2a2a, elbows: true, ...o }); a.name = name; a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x * 0.5)); scene.add(a); rimShade(a); return a; };
const juno = mk('Juno', { seed: 4, scale: 0.37, skin: 0xf2d0b0, shirt: 'jacket', color: 0x8a5ae0, sleeve: 0x8a5ae0, pants: 0x3a3a5a, hair: { style: 'ponytail', color: 0xc8402a }, freckles: true, lashes: true, face: {} });
const ned = mk('Ned', { seed: 5, scale: 0.27, skin: 0xf2d0b0, shirt: 'tee', color: 0x3ab070, sleeve: 0x3ab070, pants: 0x4a4a5a, hat: 'cap', hatColor: 0xffd24a, face: { freckles: true } });
const pem = mk('Mr. Pemberton', { seed: 6, scale: 0.44, skin: 0xf0d0b8, shirt: 'tee', color: 0x9ab8d8, sleeve: 0x9ab8d8, pants: 0x4a4a5a, hat: 'chef', hatColor: 0xffffff, apron: 0xf8f0e0, face: { mustache: 0x6a4a2a } });
const waver = mk('Waving man', { seed: 7, scale: 0.42, skin: 0xc8946a, shirt: 'tee', color: 0x5ad0ff, sleeve: 0x5ad0ff, pants: 0x3a3a4a, hair: { style: 'slick', color: 0x2a1a10 }, face: {} });
const rosa = mk('Chef Rosa', { seed: 8, scale: 0.4, skin: 0xe8b890, shirt: 'tee', color: 0xffffff, sleeve: 0xffffff, pants: 0x2a2a3a, hat: 'chef', hatColor: 0xffffff, apron: 0xd83a3a, hair: { style: 'bob', color: 0x2a1a10 }, face: {} });
const lens = addLens(stage);
const end = endCard({ t0: vs('notangry2') + 0.2, teaser: 'Part 2 only if you comment…', cta: 'FOLLOW', share: 'Comment ANYTHING so Juno stays' });
const T = storyTools(stage, TL, { J: [juno], D: [ned], P: [pem], R: [rosa] }); const { put, act, headP, topP } = T;
const HL = roleHL({ gold: /juno|ned/i, key: /captions?|video|follow|comment/i, red: /angry|angrily|wrong|over|fade/i, green: /please|peace|not angrily/i });
const CUTS = [['whip', vs('first') - 0.08], ['zoomBlur', vs('who') - 0.06], ['whip', vs('angrily') - 0.05], ['zoomBlur', vs('notangry') - 0.06], ['whip', vs('button') - 0.08], ['whip', vs('follow') - 0.08],
  ['whip', vs('waving') - 0.08], ['zoomBlur', vs('six') - 0.06], ['whip', vs('bread') - 0.08], ['zoomBlur', vs('only') - 0.06], ['whip', vs('sad') - 0.08], ['whip', vs('peace') - 0.08], ['whip', vs('watching') - 0.08],
  ['zoomBlur', vs('you') - 0.06], ['whip', vs('dizzy') - 0.08], ['whip', vs('dizzy') + 0.9, { dir: -1 }], ['whip', vs('dizzy') + 1.6], ['whip', vs('dizzy') + 2.2, { dir: -1 }], ['flash', vs('stopcut') - 0.05, { half: 0.1 }],
  ['whip', vs('jump') - 0.08], ['swipe', vs('wrong') + 1.0, { color: '#ffd24a' }], ['zoomBlur', vs('sorry') - 0.06], ['whip', vs('fade') - 0.08], ['zoomBlur', vs('comment') - 0.06], ['zoomBlur', vs('please') - 0.06]];
const cut = cuts(stage.renderer.domElement, CUTS);
const dizzyTimes = [vs('dizzy') + 0.9, vs('dizzy') + 1.6, vs('dizzy') + 2.2, vs('jump') - 0.08, vs('fade') - 0.08];
// edges of the world fading (overlay, pure function of t)
const fadeEl = document.createElement('div'); fadeEl.style.cssText = 'position:absolute;inset:0;pointer-events:none;z-index:6;'; document.body.appendChild(fadeEl);
// ================= helpers =================
const face = (av, up = 0.55, down = 0.9) => [headP(av).add(v3(0, up * av.scale.x / 0.4, 0)), headP(av).add(v3(0, -down * av.scale.x / 0.4, 0))];
const pts = (...avs) => avs.flatMap(a => [a.position.clone(), topP(a)]);
const mix = (...ps) => ps.reduce((a, p) => { for (const k in p) a[k] = (a[k] || 0) + (p[k] || 0); return a; }, {});
const cam = (av, o = {}) => frameOn(face(av, o.up ?? 0.7, o.down ?? 1.5), { dir: (o.dir ?? 0) + av.rotation.y, elev: o.elev ?? 0.05, fov: o.fov ?? 38, pad: o.pad ?? 1.4 });
const STICK = (id, text, t0, o = {}) => T.S(id, text, null, t0, { x: o.x ?? 540, y: o.y ?? 450, dur: o.dur ?? 1.3, size: o.size ?? 82, color: o.color ?? '#ffd24a', rot: o.rot ?? -5, anim: 'auto' });
const dizzy = t => { let k = 0; for (const d of dizzyTimes) { const u = t - d; if (u > 0 && u < 1.0) k = Math.max(k, Math.exp(-u * 3)); } return k; };
const DIZZY = (t, k) => ({ headZ: Math.sin(t * 9) * 0.25 * k, bodyZ: Math.sin(t * 7) * 0.12 * k, armLz: 0.6 * k, armRz: -0.6 * k });
const WAVE = t => ({ armRz: 2.6, armRx: 0, elbowRz: 0.6 + Math.sin(t * 9) * 0.5 });   // the background extra: the same wave, forever
const hideAll = () => { [juno, ned, pem, waver, rosa, butter].forEach(a => { a.visible = false; a.rotation.set(0, 0, 0); }); };
const JX = 0, JZ = -4;   // Juno's spot on the street

window.renderAt = function (t) {
  T.begin(t); hideAll(); updateAll(life, t); updateAll(studioLife, t); rays.userData.update(t); end.update(t); studio.update && studio.update(t);
  followBtn.position.y = 7.5 + Math.sin(t * 1.6) * 0.15; followBtn.rotation.y = Math.sin(t * 0.8) * 0.15;
  // the waving man is always there in the street background, waving the exact same loop
  put(waver, 5.2, -8.6, -0.3, 0); act(waver, 'beam', WAVE(t), 0.2);
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1];
  let C, mood = 'bright', lo = { t, grain: 0.03, ca: 0.25 }, kin = null, shake = null, inside = false, fadeK = 0;
  const dz = dizzy(t);
  const junoStreet = (fc, extra = {}) => { put(juno, JX, JZ, 0, 0); act(juno, fc, mix(bodyLife(t, 4), talkBeats(t, T.talking('J') ? Object.values(VO).find(v => v.spk === 'J' && t >= v.start && t < v.start + v.dur) : null), DIZZY(t, dz), extra), 0.6); };
  const nedStreet = (fc, extra = {}) => { put(ned, JX + 1.1, JZ + 0.3, -0.25, 0); act(ned, fc, mix(bodyLife(t, 5), talkBeats(t, VO.button), talkBeats(t, VO.hi), DIZZY(t, dz), extra), 0.7); };
  switch (sc.id) {
    case 1: { // HOOK: frame 0 = Juno looking DOWN at the caption under her own face → snaps her head up to us
      junoStreet(t < ve('words') - 0.6 ? 'surprise' : 'scared', t < 1.4 ? { headX: 0.35, armLx: -0.6, armRx: -0.6 } : reactTo(t, 1.4, 'startle'));
      C = cam(juno, { dir: 0.1, fov: 36, pad: 1.45, down: 1.8 }); lo.focusOn = headP(juno); STICK('arrow', '⬇ ?!', 0.4, { y: 1060, color: '#ffd24a', size: 90 });
      break; }
    case 2: { // the narrator explains (wide street, Juno tiny, everyone else normal)
      junoStreet('worried', lookAt(juno, v3(JX, 0.5, JZ + 2))); nedStreet('beam'); put(pem, 7.2, -8.6, -0.2, 0); act(pem, 'beam', bodyLife(t, 6), 0.4);
      C = { cam: v3(lerp(-2, 1, clamp((t - sc.start) / 3)), 3.6, 9.5), look: v3(1.5, 1.4, -6), fov: 50, raw: true }; STICK('loop', 'LOOPWICK', vs('first') + 0.4, { color: '#ffffff', size: 70 });
      break; }
    case 3: { // "Who said that?!" — "Said Juno, angrily." (typewriter in the sky) — "I'm NOT angry!" — "Said Juno. Angrily."
      junoStreet(t > vs('notangry') - 0.1 ? 'angry' : 'suspicious', mix(t < vs('angrily') ? { headY: Math.sin(t * 4) * 0.6 } : {}, t > vs('notangry') ? { armLx: -0.4, armRx: -0.4, armLz: 0.5, armRz: -0.5 } : {}));
      C = t < vs('notangry') - 0.06 ? cam(juno, { dir: -0.2, fov: 38, pad: 1.5, down: 1.8 }) : cam(juno, { dir: 0.05, fov: 32, pad: 1.4 }); lo.focusOn = headP(juno);
      if (t > vs('notangry') && t < vs('notangry') + 0.35) shake = v3(Math.sin(t * 60), 0, 0).multiplyScalar(0.03);
      break; }
    case 4: { // Ned points at the sky: the FOLLOW button is already there
      junoStreet('surprise', lookAt(juno, followBtn.position)); nedStreet('beam', { armRx: -2.7, armRz: 0.2 });
      if (t < vs('follow') - 0.08) C = frameOn([...pts(ned, juno)], { dir: 0.15, elev: 0.05, fov: 44, pad: 1.4 });
      else { C = { cam: v3(0, 1.6, 4), look: followBtn.position.clone().add(v3(0, -0.6, 0)), fov: 46, raw: true }; STICK('ny', 'NOT YET!', vs('follow') + 1.8, { color: '#ff4a3a', size: 90 }); }
      break; }
    case 5: { // "That man has been waving for nine seconds." → "six videos" (counter on him)
      junoStreet('suspicious', mix(lookAt(juno, headP(waver)), { armRx: -1.6, armRz: -0.3 })); nedStreet('flat', lookAt(ned, headP(waver)));
      if (t < vs('six') - 0.08) C = frameOn([...face(juno, 0.6, 1.6), headP(waver)], { dir: 0.5, elev: 0.04, fov: 42, pad: 1.4 });
      else { C = cam(waver, { dir: 0.05, fov: 38, pad: 1.5, down: 2.0 }); lo.focusOn = headP(waver); STICK('six', '👋 × 6 VIDEOS', vs('six') + 0.3, { color: '#ffffff', size: 80 }); }
      T.S('nine', '00:09', headP(waver).add(v3(0, 0.9, 0)), vs('waving') + 1.6, { dur: 2.0, size: 54, color: '#ff4a3a' });
      break; }
    case 6: { // Mr. Pemberton's one line … "That's it. That's my only line." (silence) "That's so sad." "I've made peace with it."
      put(pem, 7.0, -8.6, 0.25, 0); const only = vs('only');
      act(pem, t < only - 0.2 ? 'beam' : t < vs('peace') ? 'sad' : 'flat', mix(bodyLife(t, 6), talkBeats(t, VO.bread), talkBeats(t, VO.only), talkBeats(t, VO.peace), t < only ? { armRx: -2.4, armRz: -0.5 } : {}), 0.5);
      put(juno, 5.3, -6.9, 0.7, 0); act(juno, t > vs('sad') - 0.1 ? 'sad' : 'flat', mix(bodyLife(t, 4), talkBeats(t, VO.sad), lookAt(juno, headP(pem))), 0.5);
      if (t < vs('sad') - 0.08 || t > vs('peace') - 0.08) { C = cam(pem, { dir: -0.1, fov: t > only ? 32 : 40, pad: 1.45, down: 1.7 }); lo.focusOn = headP(pem); }
      else { C = cam(juno, { dir: -0.15, fov: 36, pad: 1.45 }); lo.focusOn = headP(juno); }
      if (t > only + 0.2) STICK('l1', 'LINES: 1/1', only + 0.3, { color: '#ffffff', size: 70, dur: 2.2 });
      break; }
    case 7: { // "If we're inside a video… then somebody is watching us." → she looks straight into the lens (push-in) → Ned: "Hi!"
      junoStreet('worried', t > vs('you') - 0.2 ? { headX: -0.05 } : lookAt(juno, v3(JX - 3, 1.5, JZ + 1))); nedStreet(t > vs('hi') - 0.1 ? 'laugh' : 'flat', t > vs('hi') - 0.1 ? { armRz: 2.6, elbowRz: 0.4 + Math.sin(t * 12) * 0.4 } : {});
      if (t < vs('hi') - 0.08) { const u = clamp((t - vs('you')) / 1.8); C = cam(juno, { dir: 0, fov: 38 - u * 12, pad: 1.4, down: 1.6 }); lo.focusOn = headP(juno); }
      else { C = cam(ned, { dir: 0, fov: 30, pad: 1.4, down: 1.6 }); lo.focusOn = headP(ned); }
      break; }
    case 8: { // every cut makes them dizzy → "Stop. CUTTING." (three fast whips first)
      junoStreet(t > vs('stopcut') - 0.1 ? 'angry' : 'confused'); nedStreet('confused');
      const n = Math.floor(clamp((t - vs('dizzy')) / 0.7, 0, 4)); const dirs = [0.1, 0.9, -0.8, 0.4, 0.0];
      C = t < vs('stopcut') - 0.08 ? frameOn([...pts(juno, ned)], { dir: dirs[n], elev: 0.06 + n * 0.03, fov: 42, pad: 1.4 }) : cam(juno, { dir: 0, fov: 30, pad: 1.35 });
      if (t > vs('stopcut')) { lo.focusOn = headP(juno); if (t < vs('stopcut') + 0.4) shake = v3(Math.sin(t * 60), Math.cos(t * 50), 0).multiplyScalar(0.03); STICK('stop', 'STOP. CUTTING.', vs('stopcut') + 0.3, { color: '#ff4a3a', size: 84 }); }
      break; }
    case 9: { // "Ned! Jump into the cut!" — they jump at the camera → white flash → studio
      const j = clamp((t - vs('jump') - 1.0) / 0.6); junoStreet('determined', j > 0 ? { armLx: -2.6, armRx: -2.6, legL: -0.6, legR: 0.4 } : { armRx: -1.6 }); nedStreet('determined', j > 0 ? { armLx: -2.6, armRx: -2.6 } : {});
      juno.position.z += j * 2.4; juno.position.y = Math.sin(j * Math.PI) * 0.8; ned.position.z += j * 2.6; ned.position.y = Math.sin(j * Math.PI) * 0.6;
      C = { cam: v3(JX + 0.5, 1.4, JZ + 5.2), look: v3(JX + 0.4, 1.1, JZ), fov: 46, raw: true }; flashes(t, [vs('jump') + 1.55]);
      if (t > vs('wrong') + 1.0) { hideAll(); inside = true; put(juno, KX - 1.2, 1.6, 0.4, 0); act(juno, 'surprise', DIZZY(t, 1), 0.4); put(ned, KX - 0.4, 2.0, 0.2, 0); act(ned, 'surprise', DIZZY(t + 1, 1), 0.4);
        put(rosa, KX + 0.6, -0.5, -0.1, 0); act(rosa, 'beam', { armRx: -1.2, elbowRx: -0.8 }, 0.4); C = { cam: v3(KX - 0.2, 1.9, 3.6), look: v3(KX, 1.1, 0.3), fov: 54, raw: true }; }
      break; }
    case 10: { // "And now we add the butter… who are you?" — "Sorry! Wrong video!"
      inside = true; put(rosa, KX + 0.6, -0.5, -0.1, 0); act(rosa, t > vs('butter') + 1.4 ? 'confused' : 'beam', mix(bodyLife(t, 8), talkBeats(t, VO.butter), { armRx: -1.3, elbowRx: -0.7 }, t > vs('butter') + 1.4 ? lookAt(rosa, headP(juno)) : {}), 0.5);
      butter.visible = true; grip(rosa, butter, { hand: 'R', kind: 'palm', size: 0.6 });
      put(juno, KX - 1.2, 1.6, 0.4, 0); act(juno, 'worried', mix(talkBeats(t, VO.sorry), t > vs('sorry') ? { armLz: 0.8, armRz: -0.8 } : {}), 0.5); put(ned, KX - 0.4, 2.0, 0.2, 0); act(ned, 'grin', { armRx: -0.4 }, 0.4);
      if (t < vs('sorry') - 0.08) { C = cam(rosa, { dir: 0.1, fov: 38, pad: 1.45, down: 1.8 }); lo.focusOn = headP(rosa); STICK('ck', '🧈 COOKING WITH ROSA', vs('butter') + 0.2, { color: '#ffd24a', size: 64, y: 420 }); }
      else { C = frameOn([...pts(juno, ned)], { dir: 0.2, elev: 0.06, fov: 44, pad: 1.4 }); STICK('wv', 'WRONG VIDEO', vs('sorry') + 0.3, { color: '#ff4a3a', size: 90 }); }
      break; }
    case 11: { // back home on the street — the edges of the world fade in from the sides
      junoStreet('scared', lookAt(juno, v3(JX - 4, 1.4, JZ))); nedStreet('scared', lookAt(ned, v3(JX + 4, 1.4, JZ)));
      fadeK = clamp((t - vs('fade')) / (sc.end - vs('fade'))) * 0.55;
      C = frameOn([...pts(juno, ned)], { dir: 0.0, elev: 0.08, fov: 46, pad: 1.6 }); 
      break; }
    case 12: { // "If they comment, the story keeps going. Right?!" — "Probably." — "Comment something. Anything. Please." (straight into the lens)
      junoStreet(t > vs('please') - 0.1 ? 'sad' : 'worried', mix({ armLx: -1.2, armRx: -1.2, elbowLx: -0.4, elbowRx: -0.4 }, t > vs('probably') - 0.1 && t < vs('please') ? lookAt(juno, v3(JX, 6, JZ)) : {})); nedStreet('worried');
      fadeK = 0.55 + clamp((t - sc.start) / (sc.end - sc.start)) * 0.25; const u = clamp((t - vs('please')) / 2.0);
      C = cam(juno, { dir: 0, fov: 36 - u * 8, pad: 1.4, down: 1.6 }); lo.focusOn = headP(juno);
      if (t > vs('please') + 0.6) { put(ned, JX + 0.95, JZ + 0.25, -0.2, 0); STICK('p2', 'PART 2?', vs('please') + 0.8, { color: '#7dffa8', size: 90, dur: 2.0, y: 520 }); }
      break; }
    case 13: { // "Said Juno. Not angrily." + end card (the fade stays at the edges)
      junoStreet('beam', { armRz: 2.6, elbowRz: 0.4 + Math.sin(t * 9) * 0.4 }); nedStreet('beam', { armRz: 2.6, elbowRz: 0.4 + Math.sin(t * 10) * 0.4 }); fadeK = 0.7;
      C = frameOn([...pts(juno, ned)], { dir: 0.0, elev: 0.08, fov: 44, pad: 1.7 });
      kin = null; break; }
  }
  // overlays that must be called EVERY frame (they hide themselves outside their time) — meta1 lesson: called only inside a scene, they stayed on screen
  typewriter('tw1', t, vs('angrily') + 0.05, { prefix: 'said Juno, ', wrong: 'happily', right: 'angrily.', y: 420, dur: ve('angrily2') - vs('angrily') });
  typewriter('tw2', t, vs('angrily2') + 0.05, { prefix: 'said Juno. ', wrong: '', right: 'ANGRILY.', y: 540, dur: sc.id === 3 ? 2.5 : 0 });
  typewriter('tw3', t, vs('notangry2') + 0.05, { prefix: 'said Juno. ', wrong: 'angr', right: 'Not angrily. 💛', y: 420, dur: 6 });
  glitchText('g1', t, vs('over') + 0.1, 1.2, 'THE END?', { y: 480 });
  followBtn.visible = sc.id === 4 || sc.id === 2;
  if (!C) C = { cam: v3(0, 3, 10), look: v3(0, 1, -8), fov: 55, raw: true };
  fadeEl.style.background = fadeK > 0 ? `radial-gradient(ellipse at 50% 48%, rgba(0,0,0,0) ${Math.round(70 - fadeK * 55)}%, rgba(0,0,0,${Math.min(1, fadeK * 1.4).toFixed(2)}) ${Math.round(98 - fadeK * 30)}%)` : 'none';
  if (window.COVER) { hideAll(); lo = { t, grain: 0.02, ca: 0.2 }; inside = false; fadeK = 0; fadeEl.style.background = 'none'; put(juno, JX, JZ, 0, 0); act(juno, 'surprise', { headX: 0.3, armLx: -0.6, armRx: -0.6 }, 0.1); put(ned, JX + 1.1, JZ + 0.3, -0.25, 0); act(ned, 'beam', { armRx: -2.7 }, 0.1); }
  if (window.CAMOVR) C = window.CAMOVR(t, C, v3);
  lens.set(lo); const r = T.finish(t, C, { mood, inside, kin, HL, shake }); cut.update(t); return r;
};
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;

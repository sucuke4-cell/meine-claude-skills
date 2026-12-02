// crew1 "Der Einzige, der nicht dazugehört" — German comedy (humor: strong). The crew settles everything as a group; Jonas (ironed shirt) copies
// everything to fit in … and wins with an Excel sheet. No slur, no insult spam (decision log 2026-12-01); everyday slang only.
// Location: the block "Lindenhof" (x 0): tall plaster blocks, a kiosk, "Linden Döner", Onkel Hakan's barber (chair on the sidewalk), benches.
// Skill pass (MANDATORY): background → makeWorld city + horizonRing (big-worlds, mood-skies); life → birds, bunting, smoke (döner grill),
//   leaves, motes (living-worlds); surfaces → asphalt/sidewalk/grassTufts (fine-details); people → body-motion + acting lookAt/flinch;
//   hand-props (cake, laptop, döner, notebook); comedy → storytime-comedy (silence after "Stille.", reaction close-ups), impact-fx
//   (animeImpact once on "Excel-Tabelle"), stickers; music → REAL tracks (phonk for the stand-off, comedy track); end card. German captions.
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { v3, mat, makeSky, cloudField, treeRound, building, contactShadow, canvasTex } from '../../shared/world_kit.js';
import { horizonRing } from '../../shared/sky_kit.js';
import { makeWorld } from '../../shared/city_kit.js';
import { TEX as DT, texMat, grassTufts } from '../../shared/detail_kit.js';
import { rbox, signboard, table, bench, chair } from '../../shared/prop_kit.js';
import { smoke, birds, bunting, leaves, motes, car, updateAll } from '../../shared/life_kit.js';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { rimShade } from '../../shared/light_kit.js';
import { grip } from '../../shared/hand_kit.js';
import { lookAt, flinch } from '../../shared/acting_kit.js';
import { walk, E, clamp, lerp } from '../../shared/motion_kit.js';
import { cuts } from '../../shared/cut_kit.js';
import { frameOn, clearView } from '../../shared/frame_kit.js';
import { bodyLife, talkBeats, reactTo } from '../../shared/body_kit.js';
import { addLens, godRays } from '../../shared/lens_kit.js';
import { endCard } from '../../shared/comeback_kit.js';
import { animeImpact, flashes, useCanvas } from '../../shared/impact_fx.js';
import { setupStage, storyTools, roleHL } from '../../shared/story_kit.js';
const VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur;
const stage = await setupStage(TL, { far: 4000 }); const { scene, camera } = stage; useCanvas(stage.renderer.domElement);
const sky = makeSky(0x6aa6ee, 0xffe2c4, 3000); scene.add(sky); stage.sky = sky; scene.add(cloudField(14, 1100, 150, 41)); scene.fog = new THREE.Fog(0xd8e0e8, 140, 1200);
const txt = (w, h, draw) => { const t = canvasTex(w, h, draw); t.colorSpace = THREE.SRGBColorSpace; return t; };
const bigSign = (text, color, w = 5, h = 1.0, bg = '#2a2a3a') => new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.15), [mat(0x2a2a2a), mat(0x2a2a2a), mat(0x2a2a2a), mat(0x2a2a2a), new THREE.MeshStandardMaterial({ map: txt(1024, Math.round(1024 * h / w), (c, W, H) => { c.fillStyle = bg; c.fillRect(0, 0, W, H);
  let fs = H * 0.62; c.font = `bold ${fs}px Arial`; while (c.measureText(text).width > W - 60) { fs -= 4; c.font = `bold ${fs}px Arial`; } c.fillStyle = color; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(text, W / 2, H / 2 + 4); }), emissive: 0x333333, roughness: 0.6 }), mat(0x2a2a2a)]);

// ================= LINDENHOF (x 0) =================
const city = makeWorld({ center: v3(0, 0, 0), radius: 190, style: 'city', seed: 71, clear: [{ x: 0, z: -4, r: 34 }] }); scene.add(city.group);
scene.add(horizonRing({ center: v3(0, 0, 0), radius: 330, kind: 'hills', color: 0x6a8a68, fogColor: 0xd8e0e8, seed: 2 }));
const BLOCKS = [[-16, 0xe8d8c0, 12], [-4, 0xc8d8e0, 9], [8, 0xf0c8b0, 10], [20, 0xd8e0c8, 12]];
const blocks = BLOCKS.map(([x, c, h], i) => { const b = building({ w: 11, h, d: 8, wallColor: c, roofColor: 0x5a5a5a, wall: 'plaster', windowRows: Math.round(h / 2.4), windowCols: 4, lit: 0.4, doorSide: 1, seed: 50 + i }); b.position.set(x, 0, -16); scene.add(b); return b; });
const kioskSign = bigSign('KIOSK', '#ffd24a', 3.2, 0.8); kioskSign.position.set(-4, 3.2, -11.85); scene.add(kioskSign);
const donerSign = bigSign('LINDEN DÖNER', '#ff5a3a', 4.6, 0.9); donerSign.position.set(8, 3.4, -11.85); scene.add(donerSign);
const barberSign = bigSign("HAKAN'S BARBER", '#7dffa8', 4.6, 0.9); barberSign.position.set(-16, 3.4, -11.85); scene.add(barberSign);
const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.18, 1.6, 16), new THREE.MeshStandardMaterial({ map: txt(64, 256, (c, W, H) => { for (let i = 0; i < 16; i++) { c.fillStyle = ['#d82a2a', '#ffffff', '#2a5ad8', '#ffffff'][i % 4]; c.save(); c.translate(0, i * 20 - 20); c.transform(1, 0.5, 0, 1, 0, 0); c.fillRect(0, 0, W, 16); c.restore(); } }) }));
pole.position.set(-13.2, 2.4, -11.8); scene.add(pole);
const road = new THREE.Mesh(new THREE.PlaneGeometry(120, 10), texMat(DT.asphalt(3), 14, 1.2)); road.rotation.x = -Math.PI / 2; road.position.set(0, 0.02, 4); scene.add(road);
const walkway = new THREE.Mesh(new THREE.PlaneGeometry(120, 13), texMat(DT.sidewalk(0xc4beb2, 4), 30, 3.2)); walkway.rotation.x = -Math.PI / 2; walkway.position.set(0, 0.03, -5.4); scene.add(walkway);
scene.add(grassTufts(200, { x0: -30, x1: 30, z0: -11.9, z1: -11.6 }, { flowers: 0.3, seed: 8 }));
for (const [x, z] of [[-26, -9], [26, -9], [-28, 6], [28, 6]]) { const t = treeRound(x > 0 ? 1 : 2, 1.2); t.position.set(x, 0, z); scene.add(t); }
for (const x of [-9, 14]) { const b = bench(2.0); b.position.set(x, 0, -10.4); scene.add(b); }
const parked = [[-18, 2.5, 0x2a2a2a], [16, 2.5, 0xf4f4f4]].map(([x, z, c], i) => { const k = car(c, i); k.position.set(x, 0, z); scene.add(k); return k; });
const kioskTable = table({ w: 1.4, d: 1.0 }); kioskTable.position.set(-2.0, 0, -7.0); scene.add(kioskTable);
const barberChair = chair(); barberChair.position.set(-14.6, 0, -9.6); barberChair.scale.setScalar(1.3); scene.add(barberChair);
const life = [birds(10, v3(0, 26, -30), 24, 4), leaves(20, { x0: -14, x1: 14, y0: 0.3, y1: 5, z0: -13, z1: -9 }, undefined, 6), smoke(v3(9.5, 1.6, -11.2), { height: 3 }),
  bunting(v3(4, 4.8, -11.6), v3(12, 4.8, -11.6), { count: 14, sag: 0.5, colors: [0xd82a2a, 0xffffff, 0xd82a2a] }), motes(30, { x0: -8, x1: 8, y0: 0.5, y1: 3, z0: -10, z1: -3 }, 0xfff0c0, 0.04, 3)];
life.forEach(o => scene.add(o));
const rays = godRays({ pos: v3(-6, 22, -14), dir: v3(0.3, -1, 0.4), length: 24, radius: 2.2, count: 5, opacity: 0.1 }); scene.add(rays);
// props
const cake = new THREE.Group(); { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.22, 0.14, 20), mat(0xd8a868)); cake.add(b); for (let i = 0; i < 8; i++) { const r = new THREE.Mesh(new THREE.SphereGeometry(0.02, 6, 4), mat(0x3a2010)); r.position.set(Math.sin(i) * 0.14, 0.08, Math.cos(i * 1.7) * 0.14); cake.add(r); } } scene.add(cake);
const note = rbox(0.24, 0.32, 0.03, 0.01, mat(0x3a7ad0)); scene.add(note);
const laptop = new THREE.Group(); { const base = rbox(0.46, 0.03, 0.32, 0.01, mat(0x9aa0a8, { metalness: 0.6 })); laptop.add(base); const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.44, 0.3), new THREE.MeshBasicMaterial({ map: txt(440, 300, (c, W, H) => { c.fillStyle = '#fff'; c.fillRect(0, 0, W, H); c.fillStyle = '#1a7a3a'; c.fillRect(0, 0, W, 34);
  c.fillStyle = '#fff'; c.font = 'bold 22px Arial'; c.fillText('DÖNER_TEILUNG.xlsx', 10, 24); c.strokeStyle = '#bbb'; for (let i = 0; i < 9; i++) { c.beginPath(); c.moveTo(0, 50 + i * 28); c.lineTo(W, 50 + i * 28); c.stroke(); } c.fillStyle = '#222'; c.font = '18px Arial';
  ['Emre', 'Yusuf', 'Dilara', 'Malik', 'Can', 'Leyla', 'Tarek', 'Jonas'].forEach((n, i) => { c.fillText(n, 12, 70 + i * 28); c.fillText('9,09 %', 300, 70 + i * 28); }); }) })); scr.position.set(0, 0.16, -0.15); scr.rotation.x = -0.25; laptop.add(scr); } scene.add(laptop);
const doner = new THREE.Group(); { const br = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 0.5, 16, 1, false, 0, Math.PI), mat(0xe8c080)); br.rotation.z = Math.PI / 2; doner.add(br); const f = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.08, 0.18), mat(0x8a4a2a)); f.position.y = 0.04; doner.add(f);
  const s = new THREE.Mesh(new THREE.BoxGeometry(0.4, 0.04, 0.16), mat(0x5ab040)); s.position.y = 0.1; doner.add(s); } doner.position.set(-2.0, 0.84, -7.0); scene.add(doner);

// ================= CAST =================
const mk = (name, o) => { const a = makeBlockAvatar({ shoes: 0x2a2a2a, elbows: true, ...o }); a.name = name; a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x * 0.5)); scene.add(a); rimShade(a); return a; };
const J0 = { seed: 4, scale: 0.38, skin: 0xf4dcc8, shirt: 'tee', color: 0xf4f6fa, sleeve: 0xf4f6fa, pants: 0xc8b088, shoes: 0x6a4a2a, hair: { style: 'slick', color: 0xe8c870 }, face: {} };
const jonas = mk('Jonas', { ...J0, backpack: 0x3a6ab0 });                                               // day 1: ironed shirt, backpack with both straps
const jonasB = mk('Jonas (Bauchtasche)', { ...J0, satchel: 0x1a1a1a, shoes: 0xf4f4f4 });                   // after shopping
const jonasC = mk('Jonas (Topfschnitt)', { ...J0, satchel: 0x1a1a1a, shoes: 0xf4f4f4, hair: { style: 'bob', color: 0xe8c870 } });   // after the barber
const TRACK = (c) => ({ shirt: 'tee', color: c, sleeve: c, stripe: 0xffffff, pants: 0x1a1a1a, pantsStripe: 0xffffff, shoes: 0xf4f4f4 });
const emre = mk('Emre', { seed: 5, scale: 0.42, skin: 0xc8946a, ...TRACK(0x1a1a1a), satchel: 0x2a2a2a, hair: { style: 'swoop', color: 0x141010 }, chain: true, face: { beard: 0x141010 } });
const yusuf = mk('Yusuf', { seed: 6, scale: 0.43, skin: 0xb8805a, ...TRACK(0xd82a2a), hat: 'cap', hatColor: 0x1a1a1a, face: {} });
const dilara = mk('Dilara', { seed: 7, scale: 0.39, skin: 0xd8a878, ...TRACK(0x8a5ae0), hair: { style: 'ponytail', color: 0x1a1010 }, lashes: true, face: {} });
const extras = [0, 1, 2, 3].map(i => mk('Crew ' + i, { seed: 30 + i, scale: 0.41, skin: [0xa86a42, 0xe8c0a0, 0xc8946a, 0x8a5a3a][i], ...TRACK([0x3a7ad8, 0x3ab070, 0xf4f4f4, 0xffd24a][i]), hair: { style: ['curly', 'slick', 'ponytail', 'swoop'][i], color: 0x141010 }, face: {} }));
const hakan = mk('Onkel Hakan', { seed: 8, scale: 0.46, skin: 0xc8946a, shirt: 'tee', color: 0xf4f4f4, sleeve: 0xf4f4f4, pants: 0x2a2a2a, apron: 0x1a1a1a, hair: { style: 'slick', color: 0x8a8a8a }, face: { mustache: 0x3a3a3a } });
const shirtsV = [emre, yusuf, dilara].map((a, i) => mk(a.name + ' (Hemd)', { seed: 50 + i, scale: a.scale.x, skin: a.userData.P.o.skin, shirt: 'tee', color: 0xf4f6fa, sleeve: 0xf4f6fa, pants: 0xc8b088, shoes: 0x6a4a2a, hair: a.userData.P.o.hair, hat: a.userData.P.o.hat, hatColor: a.userData.P.o.hatColor, lashes: a.userData.P.o.lashes, face: a.userData.P.o.face }));
const [emre2, yusuf2, dilara2] = shirtsV;
const lens = addLens(stage);
const end = endCard({ t0: vs('frage') + 0.6, teaser: 'Teil 2: Jonas lernt Döner bestellen', cta: 'FOLGEN', share: 'Markier den Jonas aus deiner Gruppe' });
const T = storyTools(stage, TL, { J: [jonas, jonasB, jonasC], E: [emre, emre2], Y: [yusuf, yusuf2], D: [dilara, dilara2], H: [hakan] }); const { put, act, headP, topP } = T;
const HL = roleHL({ gold: /jonas/i, key: /geklärt|klären|gruppe|kreis/i, red: /nein|stille|au\b|ausgekugelt/i, green: /genie|wallah|prozent|hemden/i });
const cut = cuts(stage.renderer.domElement, [['whip', vs('lahma') - 0.08], ['whip', vs('meins') - 0.06], ['whip', vs('zuerst') - 0.06], ['swipe', vs('jonas') - 0.1, { color: '#ffd24a' }], ['zoomBlur', vs('kuchen') - 0.06], ['whip', vs('hemd') - 0.08],
  ['whip', vs('tuer') - 0.06], ['zoomBlur', vs('werbist') - 0.06], ['swipe', vs('geuebt') - 0.1, { color: '#7dffa8' }], ['zoomBlur', vs('nein') - 0.06], ['whip', vs('kaufte') - 0.08], ['whip', vs('schnitt') - 0.08], ['whip', vs('freund') - 0.06],
  ['dip', vs('nicht') - 0.15, { half: 0.15 }], ['whip', vs('hand') - 0.08], ['zoomBlur', vs('finger') - 0.06], ['dip', vs('kiosk') - 0.15, { half: 0.2 }], ['whip', vs('klaeren') - 0.06], ['whip', vs('bereit') - 0.06], ['flash', vs('excel') - 0.06, { half: 0.1 }],
  ['zoomBlur', vs('prozent') - 0.06], ['whip', vs('genie') - 0.06], ['swipe', vs('morgen') - 0.1, { color: '#ffffff' }], ['whip', vs('buegel') - 0.06], ['zoomBlur', vs('mama') - 0.06]]);
// ================= helpers =================
const face = (av, up = 0.55, down = 0.9) => [headP(av).add(v3(0, up * av.scale.x / 0.4, 0)), headP(av).add(v3(0, -down * av.scale.x / 0.4, 0))];
const pts = (...avs) => avs.flatMap(a => [a.position.clone(), topP(a)]);
const mix = (...ps) => ps.reduce((a, p) => { for (const k in p) a[k] = (a[k] || 0) + (p[k] || 0); return a; }, {});
const cam = (av, o = {}) => frameOn(face(av, o.up ?? 0.7, o.down ?? 1.5), { dir: (o.dir ?? 0) + av.rotation.y, elev: o.elev ?? 0.05, fov: o.fov ?? 38, pad: o.pad ?? 1.4 });
const STICK = (id, text, t0, o = {}) => T.S(id, text, null, t0, { x: o.x ?? 540, y: o.y ?? 450, dur: o.dur ?? 1.3, size: o.size ?? 82, color: o.color ?? '#ffd24a', rot: o.rot ?? -5, anim: 'auto' });
const line = spk => Object.values(VO).find(v => v.spk === spk && T.T >= v.start && T.T < v.start + v.dur) || null;
const COOL = { armLz: 0.15, armRz: -0.15, bodyX: -0.06, headX: -0.08 };                  // the crew's relaxed stance
const ARMS_CROSSED = { armLx: -1.1, armRx: -1.1, armLz: 0.5, armRz: -0.5, elbowLx: -1.6, elbowRx: -1.6 };
const crew = [emre, yusuf, dilara, ...extras];
// circle of 8 around a point (the "Klärung")
const circle = (t, c, R, jo, fc = 'determined') => { const all = jo ? [...crew, jo] : crew; all.forEach((a, i) => { const ang = i / all.length * Math.PI * 2 + 0.4; put(a, c.x + Math.sin(ang) * R, c.z + Math.cos(ang) * R, ang + Math.PI, 0);
  act(a, a === jo ? 'worried' : fc, mix(bodyLife(t, 10 + i, { calm: 0.7 }), a === jo ? {} : ARMS_CROSSED, talkBeats(t, line(a === emre || a === emre2 ? 'E' : a === yusuf ? 'Y' : a === dilara ? 'D' : a === jo ? 'J' : '-'))), 0.4); }); };
const hideAll = () => { [jonas, jonasB, jonasC, ...crew, hakan, ...shirtsV, cake, note, laptop].forEach(a => { a.visible = false; a.rotation.set(0, 0, 0); }); doner.visible = true; };
const KC = v3(-2.0, 0, -7.0);   // the kiosk table (circle centre)

window.renderAt = function (t) {
  T.begin(t); hideAll(); updateAll(life, t); rays.userData.update(t); end.update(t); pole.rotation.y = t * 2;
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1];
  let C, mood = 'bright', lo = { t, grain: 0.03, ca: 0.25 }, kin = null, shake = null;
  switch (sc.id) {
    case 1: { // HOOK: frame 0 = 8 people in a tight circle in front of the kiosk, arms crossed, slow push-in from above
      circle(t, KC, 1.6, null); const u = clamp(t / 3); C = { cam: v3(KC.x + 0.4, 4.2 - u * 1.2, KC.z + 6.5 - u * 2.2), look: v3(KC.x, 1.0, KC.z), fov: 50, raw: true };
      STICK('kl', 'WIRD GEKLÄRT.', 0.4, { color: '#ffffff', size: 84, dur: 2.4 });
      break; }
    case 2: { // the last Lahmacun → "Bruder, wallah, das war meins!" → "Digga, ich hab's zuerst gesehen!"
      circle(t, KC, 1.6, null); if (t < vs('meins') - 0.06) { C = { cam: v3(KC.x, 2.6, KC.z + 3.6), look: v3(KC.x, 0.9, KC.z), fov: 48, raw: true }; STICK('lah', '🫓 × 1', vs('lahma') + 0.6, { size: 96 }); STICK('acht', '8 LEUTE', vs('lahma') + 1.8, { color: '#ffffff', size: 74, y: 540 }); }
      else if (t < vs('zuerst') - 0.06) { act(emre, 'angry', mix(talkBeats(t, VO.meins), { armRx: -1.4 }, lookAt(emre, headP(yusuf))), 0.6); C = cam(emre, { dir: 0, fov: 36, pad: 1.45 }); lo.focusOn = headP(emre); }
      else { act(yusuf, 'angry', mix(talkBeats(t, VO.zuerst), { armLx: -1.4 }, lookAt(yusuf, headP(emre))), 0.6); C = cam(yusuf, { dir: 0, fov: 36, pad: 1.45 }); lo.focusOn = headP(yusuf); }
      break; }
    case 3: { // "Dann zog Jonas ein." — Jonas with a cake: "Guten Tag. Ich bin Jonas. Ich habe Kuchen mitgebracht. Mit Rosinen."
      const wu = clamp((t - vs('jonas')) / 2.0); put(jonas, lerp(6, 1.2, wu), -3.4, wu < 1 ? -Math.PI / 2 : 0, 0); act(jonas, 'beam', mix(wu < 1 ? walk(t * 1.6, 0.8) : bodyLife(t, 4), talkBeats(t, VO.kuchen), { armLx: -1.3, armRx: -1.3, elbowLx: -0.6, elbowRx: -0.6 }), 0.5);
      cake.visible = true; cake.position.copy(jonas.position).add(v3(0, 1.45, 0.55).applyAxisAngle(v3(0, 1, 0), jonas.rotation.y));
      crew.slice(0, 3).forEach((a, i) => { put(a, -1.6 + i * 1.1, -6.4 + (i % 2) * 0.4, 0.3, 0); act(a, 'flat', mix(COOL, lookAt(a, headP(jonas))), 0.3); });
      if (t < vs('kuchen') - 0.06) C = { cam: v3(3.6, 1.6, 2.8), look: v3(3.0, 1.2, -3.4), fov: 48, raw: true };
      else { C = cam(jonas, { dir: 0, fov: 38, pad: 1.5, down: 2.0 }); lo.focusOn = headP(jonas); if (t > vs('kuchen') + 2.6) STICK('ros', 'MIT ROSINEN 🍇', vs('kuchen') + 2.8, { color: '#ff8ab0', size: 70 }); }
      if (t > ve('kuchen') + 0.1) { C = frameOn([...face(emre, 0.6, 1.6), ...face(yusuf, 0.6, 1.6)], { dir: 0.3, elev: 0.04, fov: 40, pad: 1.4 }); }   // silence on the crew's faces
      break; }
    case 4: { // the list: ironed shirt · both straps · apologises to doors ("Oh. Entschuldigung.") → Dilara: "Bruder… wer bist du?"
      const h = vs('hemd'), dT = vs('tuer'); put(jonas, 1.2, -3.4, 0, 0); act(jonas, 'beam', mix(bodyLife(t, 4), talkBeats(t, VO.tuer)), 0.5);
      if (t < h + 1.6) { C = frameOn([headP(jonas).add(v3(0, -0.4, 0)), jonas.position.clone().add(v3(0, 0.9, 0))], { dir: 0.2, elev: 0.05, fov: 40, pad: 1.4 }); STICK('bg', 'GEBÜGELT ✓', h + 0.3, { color: '#7dffa8', size: 76 }); }
      else if (t < dT - 0.06) { C = frameOn([...pts(jonas)], { dir: Math.PI - 0.4, elev: 0.06, fov: 42, pad: 1.4 }); STICK('gurt', 'BEIDE GURTE', h + 1.7, { color: '#ffffff', size: 72 }); }
      else if (t < vs('werbist') - 0.06) { put(jonas, -3.6, -11.2, Math.PI, 0); act(jonas, 'worried', mix(talkBeats(t, VO.tuer), { headX: 0.15, armRx: -0.5 }), 0.5); C = { cam: v3(-2.6, 1.6, -8.4), look: v3(-3.8, 1.3, -11.6), fov: 46, raw: true }; STICK('door', '🚪 „Bitte schön.“', dT + 0.9, { color: '#ffffff', size: 64 }); }
      else { put(dilara, -0.4, -4.4, 0.7, 0); act(dilara, 'suspicious', mix(COOL, talkBeats(t, VO.werbist), lookAt(dilara, headP(jonas))), 0.5); C = cam(dilara, { dir: 0.1, fov: 36, pad: 1.45 }); lo.focusOn = headP(dilara); }
      break; }
    case 5: { // practice with a notebook: "Wallah. Wal-lah. Bruder. Digga. Ehren… kartoffel?" → Emre: "Nein. Nein, nein, nein."
      put(jonas, -9, -9.6, 0.2, T.sitY(jonas, 0.5)); act(jonas, t > vs('wallah') ? 'determined' : 'beam', mix(T.SIT, talkBeats(t, VO.wallah), { armLx: -1.2, elbowLx: -1.0, headX: 0.15 }), 0.5); note.visible = true; grip(jonas, note, { hand: 'L', kind: 'pinch', size: 1.2 });
      if (t < vs('nein') - 0.06) { C = cam(jonas, { dir: 0.25, fov: 38, pad: 1.5, down: 1.8 }); lo.focusOn = headP(jonas); ['WALLAH ✓', 'BRUDER ✓', 'DIGGA ✓', 'EHRENKARTOFFEL ?'].forEach((w, i) => STICK('w' + i, w, vs('wallah') + 0.4 + i * 0.9, { y: 400 + i * 62, size: 56, dur: 3.6 - i * 0.6, color: i === 3 ? '#ff4a3a' : '#7dffa8' })); }
      else { put(emre, -7.6, -8.4, -0.9, 0); act(emre, 'stern', mix(talkBeats(t, VO.nein), { armRx: -1.2, armRz: -0.3, elbowRx: -0.4 + Math.sin(t * 10) * 0.2 }), 0.6); C = cam(emre, { dir: 0.05, fov: 34, pad: 1.4 }); lo.focusOn = headP(emre); STICK('nn', '❌❌❌❌', vs('nein') + 0.3, { color: '#ff4a3a', size: 90 }); }
      break; }
    case 6: { // shopping montage (Bauchtasche, the same shoes) → Hakan's barber chair: "genau den gleichen Schnitt" → "Kein Problem, mein Freund." → bowl cut
      const k = vs('kaufte'), sch = vs('schnitt'), nT = vs('nicht');
      if (t < sch - 0.06) { put(jonasB, 1.0, -5.0, 0, 0); act(jonasB, 'grin', mix(bodyLife(t, 4), { armLz: 0.3, armRz: -0.3, bodyX: -0.08 }), 0.5);
        C = t < k + 1.9 ? frameOn([jonasB.position.clone().add(v3(0, 0.9, 0)), jonasB.position.clone().add(v3(0, 1.6, 0))], { dir: 0.3, elev: 0.04, fov: 38, pad: 1.6 }) : t < k + 3.2 ? frameOn([jonasB.position.clone().add(v3(0.4, 0, 0.4)), jonasB.position.clone().add(v3(-0.4, 1.1, -0.4))], { dir: 0.5, elev: 0.35, fov: 40, pad: 1.6 }) : frameOn(pts(jonasB), { dir: 0.1, elev: 0.06, fov: 42, pad: 1.4 });
        STICK('bt', '👝 BAUCHTASCHE', k + 0.6, { size: 70 }); STICK('sh', '👟 GLEICHE SCHUHE', k + 2.0, { size: 70, color: '#ffffff' }); }
      else if (t < nT - 0.08) { const J = t < vs('freund') + 1.4 ? jonasB : jonasC; put(J, -14.6, -9.6, 0.2, T.sitY(J, 0.62)); act(J, 'beam', mix(T.SIT, talkBeats(t, VO.schnitt)), 0.4); put(hakan, -13.6, -10.0, -0.6, 0);
        act(hakan, 'grin', mix(bodyLife(t, 8), talkBeats(t, VO.freund), { armRx: -1.6, elbowRx: -0.6 + Math.sin(t * 14) * 0.2 }, lookAt(hakan, headP(J))), 0.5);
        C = t < vs('freund') - 0.06 ? cam(J, { dir: 0.1, fov: 38, pad: 1.5, down: 1.8 }) : cam(hakan, { dir: 0.0, fov: 38, pad: 1.45, down: 1.8 }); lo.focusOn = headP(t < vs('freund') ? J : hakan); }
      else { put(jonasC, -14.6, -9.6, 0.1, T.sitY(jonasC, 0.62)); act(jonasC, 'beam', T.SIT, 0.3); put(emre, -12.6, -8.2, -1.2, 0); act(emre, 'surprise', lookAt(emre, headP(jonasC)), 0.4);
        C = t < nT + 1.6 ? cam(jonasC, { dir: 0.0, fov: 34, pad: 1.4 }) : frameOn([...face(jonasC), ...face(emre)], { dir: -0.2, elev: 0.04, fov: 40, pad: 1.4 }); lo.focusOn = headP(jonasC); STICK('bowl', '🥣 TOPFSCHNITT', nT + 0.4, { color: '#ff4a3a', size: 84 }); }
      break; }
    case 7: { // the handshake: 6 moves (slap, slide, snap, bump, pull, back-pat) → Jonas: "Au. Ich glaube, mein Finger ist ausgekugelt."
      put(emre, -0.7, -4.6, 0.9, 0); put(jonasC, 0.7, -4.6, -0.9, 0); const hs = vs('hand') + 0.4, step = Math.floor(clamp((t - hs) / 0.32, 0, 6));
      const MOVES = [{ armRx: -1.4 }, { armRx: -1.6, armRz: 0.3 }, { armRx: -1.2, armRz: -0.4, elbowRx: -0.8 }, { armRx: -2.0 }, { armRx: -1.4, bodyX: 0.15 }, { armRx: -0.8, armRz: -1.2 }, { armRx: -0.3 }];
      act(emre, 'grin', MOVES[step], 0.6); act(jonasC, t > vs('finger') - 0.3 ? 'cry' : 'determined', mix(t < vs('finger') - 0.3 ? MOVES[(step + 1) % 7] : { armRx: -1.4, elbowRx: -1.2, armRz: 0.4 }, t > vs('finger') - 0.3 ? reactTo(t, vs('finger') - 0.3, 'wince') : {}), 0.6);
      C = t < vs('finger') - 0.06 ? frameOn([...pts(emre, jonasC)], { dir: 0.0, elev: 0.04, fov: 40, pad: 1.4 }) : cam(jonasC, { dir: -0.2, fov: 34, pad: 1.4 }); if (t > vs('finger')) lo.focusOn = headP(jonasC);
      ['KLATSCH', 'SLIDE', 'SNAP', 'BUMP', '?!'].forEach((w, i) => { if (t > hs + i * 0.32) T.S('hm' + i, w, null, hs + i * 0.32, { x: 260 + (i % 3) * 270, y: 420 + Math.floor(i / 3) * 90, dur: 0.6, size: 64, color: i === 4 ? '#ff4a3a' : '#ffffff', anim: 'auto' }); });
      if (t > vs('finger')) STICK('fing', '☝️💥', vs('finger') + 0.4, { size: 100 });
      break; }
    case 8: { // the big day at the kiosk: 8 people, one last döner. "Yalla. Wir klären das jetzt." "Alle waren bereit." (stand-off, phonk)
      circle(t, KC, 1.8, jonasC); doner.visible = true;
      if (t < vs('klaeren') - 0.06) { const u = clamp((t - vs('kiosk')) / 3.5); C = { cam: v3(KC.x - 5 + u * 2, 4.5 - u, KC.z + 7 - u * 2), look: v3(KC.x, 0.9, KC.z), fov: 48, raw: true }; STICK('d1', '🌯 × 1', vs('kiosk') + 2.6, { size: 96 }); }
      else if (t < vs('bereit') - 0.06) { act(yusuf, 'determined', mix(talkBeats(t, VO.klaeren), ARMS_CROSSED), 0.5); C = cam(yusuf, { dir: 0, fov: 36, pad: 1.45 }); lo.focusOn = headP(yusuf); }
      else { const i = Math.max(0, Math.floor((t - vs('bereit')) / 0.45)) % 4; const who = [emre, dilara, extras[0], yusuf][i]; C = cam(who, { dir: 0, fov: 30, pad: 1.35 }); lo.focusOn = headP(who); }
      break; }
    case 9: { // Jonas: "Moment. Ich habe eine Excel-Tabelle gemacht." → "Stille." → "…neun Komma null neun Prozent." → Dilara: "Wallah… der Junge ist ein Genie."
      circle(t, KC, 1.8, jonasC); laptop.visible = true; grip(jonasC, laptop, { hand: 'L', kind: 'palm', size: 1.0 }); act(jonasC, 'determined', mix(talkBeats(t, VO.excel), talkBeats(t, VO.prozent), { armLx: -1.3, elbowLx: -0.8 }), 0.5);
      crew.forEach((a, i) => act(a, 'surprise', mix(lookAt(a, headP(jonasC)), reactTo(t, vs('excel') + 0.8, 'startle')), 0.3));
      if (t < vs('stille') - 0.08) { C = cam(jonasC, { dir: 0, fov: 34, pad: 1.4 }); lo.focusOn = headP(jonasC); }
      else if (t < vs('prozent') - 0.06) { C = { cam: v3(KC.x, 5.5, KC.z + 2.0), look: v3(KC.x, 0.5, KC.z), fov: 56, raw: true }; STICK('st', '. . .', vs('stille') + 0.3, { color: '#ffffff', size: 110, dur: 1.6 }); }
      else if (t < vs('genie') - 0.06) { C = frameOn([...face(jonasC, 0.6, 1.8), laptop.position], { dir: 0.25, elev: 0.06, fov: 38, pad: 1.4 }); lo.focusOn = headP(jonasC); STICK('pz', '9,09 %', vs('prozent') + 2.2, { color: '#7dffa8', size: 120 }); }
      else { act(dilara, 'beam', mix(talkBeats(t, VO.genie), lookAt(dilara, headP(jonasC))), 0.5); C = cam(dilara, { dir: 0, fov: 34, pad: 1.4 }); lo.focusOn = headP(dilara); STICK('gn', 'GENIE 🧠', vs('genie') + 1.2, { size: 90 }); }
      animeImpact(t, vs('excel') + 1.2, { x: 540, y: 1000 });
      break; }
    case 10: { // next day: the whole block in IRONED SHIRTS → "Bruder, wo hast du das Bügeleisen her?" → "Von meiner Mama. Wallah."
      [emre2, yusuf2, dilara2].forEach((a, i) => { put(a, -1.6 + i * 1.6, -5.4 + (i % 2) * 0.4, 0.15 - i * 0.15, 0); act(a, 'smug', mix(COOL, talkBeats(t, line(['E', 'Y', 'D'][i]))), 0.4); });
      put(jonasC, 3.2, -4.6, -0.5, 0); act(jonasC, 'grin', mix(bodyLife(t, 4), talkBeats(t, VO.mama), { armLz: 0.3, armRz: -0.3 }), 0.5);
      if (t < vs('buegel') - 0.06) { const u = clamp((t - vs('morgen')) / 3); C = { cam: v3(lerp(-3, 1, u), 1.7, 3.6), look: v3(0.2, 1.3, -5), fov: 50, raw: true }; STICK('hem', 'GEBÜGELT ✓✓✓', vs('morgen') + 1.2, { color: '#7dffa8', size: 76 }); }
      else if (t < vs('mama') - 0.06) { act(emre2, 'confused', mix(talkBeats(t, VO.buegel), lookAt(emre2, headP(jonasC))), 0.5); C = cam(emre2, { dir: 0.2, fov: 36, pad: 1.45 }); lo.focusOn = headP(emre2); }
      else { C = cam(jonasC, { dir: -0.15, fov: 34, pad: 1.4 }); lo.focusOn = headP(jonasC); STICK('ml', 'WALLAH. 🤝', vs('mama') + 1.0, { size: 90 }); }
      break; }
    case 11: { // question + end card: the crew in shirts, Jonas in the middle
      [emre2, yusuf2, dilara2].forEach((a, i) => { put(a, -1.4 + i * 1.4 + (i > 0 ? 1.4 : 0), -5.2, 0, 0); act(a, 'beam', COOL, 0.4); }); put(jonasC, 0, -4.9, 0, 0); act(jonasC, 'beam', { armLz: -2.4, armRz: 2.4 }, 0.5);
      C = { cam: v3(0.2, 1.6, 2.4).lerp(v3(0.2, 1.5, 1.2), clamp((t - sc.start) / 3)), look: v3(0, 1.4, -5), fov: 50, raw: true }; kin = ['Wer', 'ist', 'euer', 'JONAS?']; break; }
  }
  if (!C) C = { cam: v3(0, 3, 10), look: v3(0, 1, -8), fov: 55, raw: true };
  if (window.COVER) { hideAll(); lo = { t, grain: 0.02, ca: 0.2 }; kin = null; circle(30, KC, 1.8, jonasC); laptop.visible = true; grip(jonasC, laptop, { hand: 'L', kind: 'palm', size: 1.0 }); act(jonasC, 'smug', { armLx: -1.3, elbowLx: -0.8 }, 0.1); crew.forEach(a => act(a, 'surprise', lookAt(a, headP(jonasC)), 0.1)); }
  if (window.CAMOVR) C = window.CAMOVR(t, C, v3);
  if ((sc.id === 8 || sc.id === 9) && lo.focusOn) clearView(C, lo.focusOn, [...crew, jonasC]);   // circle close-ups: nobody's back in front of the face
  lens.set(lo); const r = T.finish(t, C, { mood, kin, kinT0: vs('frage'), HL, shake, kinColors: ['#fff', '#fff', '#fff', '#ffd24a'] }); cut.update(t); return r;
};
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;

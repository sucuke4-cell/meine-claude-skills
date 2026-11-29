// "In This World, a Wooden Puppet Becomes Real…" — spark: Pinocchio (Collodi 1883, public domain); story, characters + look are ours.
// Marta's carving workshop (x 2400) + her cottage outside (x 0). Nose = cylinder on Twig's head, length driven by the lies.
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { v3, mat, makeSky, cloudField, contactShadow, treeRound, building, canvasTex } from '../../shared/world_kit.js';
import { room, shelf } from '../../shared/interior_kit.js';
import { makeWorld } from '../../shared/city_kit.js';
import { grassTufts } from '../../shared/detail_kit.js';
import { E, clamp, lerp, walk, travel, gestureW, take, mixPose, camBreath, popScale } from '../../shared/motion_kit.js';
import { birds, windSway, motes, updateAll, dog } from '../../shared/life_kit.js';
import { rimShade } from '../../shared/light_kit.js';
import { setupStage, storyTools } from '../../shared/story_kit.js';

const VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur;
const stage = await setupStage(TL); const { scene, camera, style, glb } = stage;
const [benchM, candleM] = await Promise.all(['workbench', 'candle'].map(n => glb(n, 1.8)));
const sky = makeSky(0x5aa8f0, 0xfff0dc, 2600); scene.add(sky); stage.sky = sky; const clouds = cloudField(12, 900, 110, 2); scene.add(clouds);
scene.fog = new THREE.Fog(0xe0e8f0, 140, 800);

// ================= OUTSIDE: Marta's cottage in Pinewick =================
const town = makeWorld({ center: v3(0, 0, 0), radius: 160, style: 'town', seed: 61, clear: [{ x: 0, z: -6, r: 22 }] }); scene.add(town.group);
const cot = building({ w: 6, h: 4.6, d: 5, wallColor: 0xe8d8b0, roofColor: 0x8a3a2a, roofKind: 'hip', wall: 'plaster', windowRows: 1, windowCols: 2, lit: 0.5, chimney: true, seed: 91 }); cot.scale.setScalar(1.5); cot.position.set(0, 0, -14); scene.add(cot);
const COT_FRONT = -14 + 2.5 * 1.5; // z of the front wall
const trees = [[-12, -12], [12, -12], [-18, -6], [17, -4]].map(([x, z], i) => { const t = treeRound(i + 21, 1.1); t.position.set(x, 0, z); scene.add(t); return windSway(t, i); });
scene.add(grassTufts(400, { x0: -20, x1: 20, z0: -10, z1: 2 }, { flowers: 0.3, keepOut: (x, z) => Math.abs(x) < 2 && z > -10.5, seed: 8 }));
// the outside nose: pokes out of the left upper window (separate prop, grows for the gag)
const noseM = mat(0xc8945a, { roughness: 0.75 });
const mkNose = () => { const g = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.1, 1, 12), noseM); g.geometry.translate(0, 0.5, 0); g.geometry.rotateX(Math.PI / 2); const tip = new THREE.Mesh(new THREE.SphereGeometry(0.06, 10, 8), noseM); tip.position.z = 1; g.add(tip); g.userData.tip = tip; g.castShadow = true; return g; };
const WIN = v3(-1.44, 3.1, COT_FRONT + 0.1); const outNose = mkNose(); outNose.position.copy(WIN).add(v3(0, 0, -0.2)); scene.add(outNose);
const shed = new THREE.Group(); { const b = new THREE.Mesh(new THREE.BoxGeometry(1.6, 2.7, 1.6), mat(0x8a6a4a, { roughness: 0.9 })); b.position.y = 1.35; shed.add(b); const r = new THREE.Mesh(new THREE.BoxGeometry(1.9, 0.14, 1.9), mat(0x8a3a2a)); r.position.y = 2.77; shed.add(r); } shed.position.set(WIN.x, 0, WIN.z + 3.9); scene.add(shed); const SHED_TOP = 2.84;
const cat = dog(0x8a8a8a, 3, { cat: true }); cat.scale.setScalar(0.9); scene.add(cat); cat.userData.noBlock = true;
const outLife = [birds(8, v3(0, 30, -30), 24, 2), ...trees];

// ================= THE WORKSHOP (x 2400) =================
const RX = 2400;
const shop = room({ w: 10, d: 8, h: 4.4, wall: 0xe8d4b0, stripe: 0x6a4a2a, floor: 'wood', floorColor: 0x8a5a32, windowWall: 'left', windows: 2 }); shop.position.set(RX, 0, 0); scene.add(shop);
shop.traverse(o => { if (o.isMesh) o.castShadow = false; }); const win = shop.userData.winGlow;
const bench = benchM; bench.position.set(RX + 0.6, 0, -2.4); scene.add(bench); const TOP = 1.55;
const candle = candleM; candle.position.set(RX + 1.5, TOP, -2.55); scene.add(candle);
const sh1 = shelf(); sh1.scale.set(1.6, 1.3, 1); sh1.position.set(RX - 2.6, 0, -3.7); scene.add(sh1);
// hanging puppets/tools on the back wall (little wooden figures), shavings on the floor
const woodM = mat(0xc8945a, { roughness: 0.75 }), darkWood = mat(0x7a4a2a, { roughness: 0.8 });
for (let i = 0; i < 5; i++) { const p = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.4, 0.12), i % 2 ? woodM : darkWood); p.position.set(RX + 2.4 + i * 0.4, 2.9 - (i % 2) * 0.15, -3.9); scene.add(p); const h = new THREE.Mesh(new THREE.SphereGeometry(0.1, 10, 8), woodM); h.position.set(0, 0.3, 0); p.add(h); }
const shav = new THREE.InstancedMesh(new THREE.TorusGeometry(0.06, 0.015, 4, 8, 4), woodM, 60); { const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(); let s = 7; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 60; i++) { q.setFromEuler(new THREE.Euler(r() * 3, r() * 3, r() * 3)); m4.compose(v3(RX + 0.6 + (r() - 0.5) * 3, 0.03, -1.6 + (r() - 0.5) * 1.6), q, v3(1, 1, 1)); shav.setMatrixAt(i, m4); } } shav.userData.noBlock = true; scene.add(shav);
// cookie jar on the bench + broken vase on the floor
const jar = new THREE.Group(); { const g = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.22, 0.42, 20), new THREE.MeshStandardMaterial({ color: 0xd8f0ff, transparent: true, opacity: 0.45, roughness: 0.1 })); g.position.y = 0.21; jar.add(g);
  const lid = new THREE.Mesh(new THREE.CylinderGeometry(0.23, 0.23, 0.06, 20), mat(0xd83a3a)); lid.position.y = 0.45; jar.add(lid); for (let i = 0; i < 2; i++) { const c = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.1, 0.03, 14), mat(0xb87a3a)); c.position.set(0, 0.05 + i * 0.04, 0); jar.add(c); } }
jar.position.set(RX - 0.2, TOP, -2.3); jar.userData.noBlock = true; scene.add(jar);
const crumbs = new THREE.Group(); for (let i = 0; i < 6; i++) { const c = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.03, 0.03), mat(0xb87a3a)); c.position.set(Math.cos(i * 2) * 0.12, 0, Math.sin(i * 2.4) * 0.08); crumbs.add(c); } scene.add(crumbs);
const vase = new THREE.Group(); { const vm = mat(0x3a7ad8, { roughness: 0.3 }); for (let i = 0; i < 5; i++) { const s = new THREE.Mesh(new THREE.TetrahedronGeometry(0.14 + (i % 2) * 0.05), vm); s.position.set(Math.cos(i * 1.3) * 0.3, 0.05, Math.sin(i * 1.7) * 0.25); s.rotation.set(i, i * 2, 0); vase.add(s); } }
vase.position.set(RX - 1.4, 0, 0.6); scene.add(vase);
const homework = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.65), new THREE.MeshStandardMaterial({ map: canvasTex(200, 260, (g, w, h) => { g.fillStyle = '#fbf8f0'; g.fillRect(0, 0, w, h); g.strokeStyle = '#9ab'; for (let y = 40; y < h; y += 22) { g.beginPath(); g.moveTo(10, y); g.lineTo(w - 10, y); g.stroke(); } g.fillStyle = '#d83a3a'; g.font = 'bold 120px Georgia'; g.fillText('F', 60, 170); }) }));
homework.rotation.x = -Math.PI / 2; homework.position.set(RX + 1.3, 0.02, 0.9); homework.name = 'ok:homework'; scene.add(homework);
const sparkle = motes(50, { x0: -0.8, x1: 0.8, y0: 0, y1: 2.4, z0: -0.8, z1: 0.8 }, 0xffe890, 0.05, 6); scene.add(sparkle);
const shopMotes = motes(60, { x0: RX - 4, x1: RX + 4, y0: 0.4, y1: 4, z0: -3.5, z1: 3 }, 0xffe8b0, 0.03, 4); scene.add(shopMotes);

// ================= CHARACTERS =================
const mk = o => { const a = makeBlockAvatar({ shoes: 0x3a2a1a, ...o }); a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x)); scene.add(a); rimShade(a); return a; };
const marta = mk({ seed: 1, scale: 0.56, skin: 0xe0ac69, shirt: 'jacket', color: 0x4a6a8a, sleeve: 0x4a6a8a, pants: 0x4a3a2a, hair: { style: 'bun', color: 0xd8d8d8 }, glasses: 'round', apron: 0x8a5a2a, face: { lashes: true } });
const twigLook = { seed: 3, scale: 0.4, shirt: 'tee', color: 0x2a8a5a, sleeve: 0x2a8a5a, stripe: 0xf2c230, pants: 0xc8602a, shoes: 0x5a3a1a, hat: 'beanie', hatColor: 0xd83a3a, face: { freckles: true } };
const twig = mk({ ...twigLook, skin: 0x9a6234, hair: { style: 'swoop', color: 0x7a4a2a } });
const boy = mk({ ...twigLook, skin: 0xf2c8a0, hair: { style: 'swoop', color: 0x7a4a2a }, face: { freckles: true, blush: true } });
// wooden joints on the puppet: little dark pegs at shoulders/knees
for (const k of ['armL', 'armR', 'legL', 'legR']) { const pg = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 0.7, 10), darkWood); pg.rotation.z = Math.PI / 2; pg.position.y = -0.02; twig.userData.P[k].add(pg); }
const nose = mkNose(); nose.position.set(0, -0.05, 0.5); twig.userData.P.head.add(nose); nose.userData.noBlock = true;
const ALL = [marta, twig, boy];
const T = storyTools(stage, TL, { T: [twig], M: [marta] }); const { put, act, shots, push, glide, cu, objCam, S, headP } = T;
const HL = w => /lying|lied|lies/i.test(w) ? '#ff8a5a' : /real|truth|heartbeat/i.test(w) ? '#ffd24a' : /loved|love/i.test(w) ? '#ff9ad0' : null;
// nose length (head units): grows a step per lie with a springy overshoot
const grow = (t, t0, a, b) => { const u = clamp((t - t0) / 0.45); return lerp(a, b, u >= 1 ? 1 : E.outBack(u)); };
function noseLen(t) { let L = 0.35;
  L = t < vs('no') + 0.2 ? L : grow(t, vs('no') + 0.2, 0.35, 1.6);
  if (t > vs('more') + 0.9) L = grow(t, vs('more') + 0.9, 1.6, 2.6); if (t > vs('more') + 1.8) L = grow(t, vs('more') + 1.8, 2.6, 3.8); if (t > vs('more') + 2.8) L = grow(t, vs('more') + 2.8, 3.8, 5.2);
  if (t > ve('truth') - 0.2) L = lerp(5.2, 0.35, E.inOut(clamp((t - ve('truth') + 0.2) / 1.6))); return L; }

window.renderAt = function (t) {
  shed.visible = true; T.begin(t); ALL.forEach(a => a.visible = false); sparkle.visible = false; jar.visible = true; crumbs.visible = false; vase.visible = false; homework.visible = false; outNose.visible = false; cat.visible = false;
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1];
  let C = { cam: v3(0, 5, 12), look: v3(0, 1.5, -5), fov: 55 }, mood = 'golden', inside = true, night = 0, kin = null, life = [shopMotes], sky2 = [0x5aa8f0, 0xfff0dc];
  win.forEach(m => m.color.setHex(0xcfeaff));
  const L = noseLen(t); nose.scale.set(1, 1, L); nose.userData.tip.scale.set(1, 1, 1 / L);
  const real = t > vs('shrank') + 1.6; // costume change = second avatar (glitch-guard lesson)
  const kid = real ? boy : twig; const TW = v3(RX - 0.4, 0, -0.6), MA = v3(RX + 1.1, 0, -0.9);
  switch (sc.id) {
    case 1: { put(twig, TW.x, TW.z, 0.25); T.act(twig, 'smile', { headY: Math.sin(t * 2) * 0.15 }, 1); nose.scale.z = 0.35 + Math.max(0, Math.sin(t * 7)) * 0.25 * clamp(t - 1.2);
      put(marta, MA.x, MA.z, -0.6); T.act(marta, 'smile', { armRx: -1.2 }, 0.5);
      C = shots(t, 0, [[1.7, cu(twig, { ang: 0.0, d: 4.6, zoom: 0.2 })], [99, cu(twig, { ang: -1.1, d: 4.4, zoom: 0.15 })]]); break; }
    case 2: { put(marta, RX + 1.8, -1.5, Math.PI + 0.7); T.act(marta, 'determined', { armRx: -1.4 + Math.max(0, Math.sin(t * 11)) * -0.8, armLx: -1.1, headX: 0.35 }, 0.6);
      const awake = t > vs('real') - 0.4; put(twig, RX + 0.3, -2.3, 0, TOP); if (!awake) { T.act(twig, 'sleepy', { headX: 0.55, headZ: 0.3, armLz: 0.2, armRz: -0.2 }, 0); } else T.act(twig, 'beam', mixPose({}, { armLz: 2.4, armRz: -2.4 }, gestureW(t, vs('real'), 1.0)), 1.4);
      C = shots(t, sc.start, [[vs('real') - 0.4, glide(v3(RX - 2.0, 3.2, 0.8), v3(RX - 1.6, 3.0, 0.4), v3(RX + 0.3, TOP + 1.5, -2.3), null, 48)], [99, cu(twig, { ang: 0.1, d: 4.4, zoom: 0.2 })]]); break; }
    case 3: { put(twig, TW.x, TW.z, 0.25); put(marta, TW.x - 1.7, TW.z + 0.3, Math.PI / 2); jar.position.set(RX - 0.2, TOP, -2.3);
      const lie = t > vs('no'); crumbs.visible = true; crumbs.position.set(TW.x, 0.03, TW.z + 0.4);
      T.act(marta, t < vs('cookies') ? 'smile' : 'suspicious', t < vs('cookies') ? { armRz: -0.4 } : { armLx: -1.4, armRx: -1.4 }, 0.8);
      T.act(twig, lie ? (t > vs('no') + 0.3 ? 'surprise' : 'grin') : 'smile', lie ? take(t, vs('no') + 0.3, 1) : { armLx: 0.3, armRx: 0.3 }, 1.2);
      if (t > vs('no') + 0.3) S('boing', 'BOING!', null, vs('no') + 0.3, { x: 540, y: 330, size: 110, color: '#ff8a5a', banner: true, dur: 0.9 });
      C = shots(t, sc.start, [[vs('cookies'), cu(twig, { ang: 0.3, d: 5.0, zoom: 0.15 })], [vs('no'), cu(marta, { ang: 0.1, d: 6.0, zoom: 0.18 })], [99, cu(twig, { ang: 0.75, d: 4.4, zoom: 0.12 })]]); break; }
    case 4: { put(twig, TW.x, TW.z, 0.25); vase.visible = true; homework.visible = true; const k = t < vs('more') + 0.9 ? 0 : t < vs('more') + 1.8 ? 1 : t < vs('more') + 2.8 ? 2 : 3;
      T.act(twig, ['grin', 'smug', 'grin', 'worried'][k], { armLx: -0.5 * k, headY: Math.sin(t * 3) * 0.1 }, 1);
      const lbl = [null, ['🏺 VASE', '#7ac0ff'], ['📄 HOMEWORK', '#ffd24a'], ['😨 "NOT SCARED"', '#ff8a5a']][k];
      if (lbl) S('lie' + k, lbl[0], null, vs('more') + [0, 0.9, 1.8, 2.8][k], { x: 540, y: 330, size: 84, color: lbl[1], banner: true, dur: 0.9 });
      C = shots(t, sc.start, [[vs('more') + 0.9, objCam(vase.position.clone(), 0.5, 2.8, 1.6, 44, 0.15)], [vs('more') + 1.8, objCam(homework.position.clone(), -0.6, 1.6, 2.0, 44, 0.15)], [99, cu(twig, { ang: 1.35, d: 7.5, zoom: 0.1, ly: 0 })]]); break; }
    case 5: { inside = false; mood = 'bright'; life = outLife; outNose.visible = true; const g = clamp((t - vs('window') - 0.2) / 3.0); outNose.scale.set(1, 1, 0.4 + E.inOut(g) * 5.6); outNose.userData.tip.scale.set(1, 1, 1 / outNose.scale.z);
      // cat on the roof edge above the window; nose tip pokes it at ~vs+2.2, it tumbles down
      const tc = vs('window') + 1.9; const f = clamp((t - tc) / 0.8); cat.visible = true;
      cat.position.set(WIN.x, SHED_TOP + (t < tc ? 0 : 0.5 * Math.sin(f * Math.PI) - f * f * SHED_TOP), WIN.z + 3.9 + f * 1.8); cat.rotation.set(f * 4, Math.PI + 0.3, 0);
      if (t > tc) S('meow', 'MRROW!', cat.position.clone().add(v3(0, 1, 0)), tc + 0.1, { size: 84, color: '#ffd24a', dur: 1.2 });
      C = shots(t, sc.start, [[vs('window') + 1.6, glide(v3(4.5, 3.4, -3), v3(4, 3.6, -3.5), v3(WIN.x, 3.1, WIN.z), v3(WIN.x, 3.1, WIN.z + 2.4), 50)], [99, push(v3(5.5, 3.2, -1.5), v3(WIN.x, 2.6, WIN.z + 3.6), 50, 0.12)]]); break; }
    case 6: { put(twig, TW.x, TW.z, -0.9); put(marta, TW.x + 0.6, TW.z + 1.6, Math.PI - 0.5); T.act(twig, 'worried', { headX: 0.25, armLx: -0.4, armRx: -0.4 }, 0.6); T.act(marta, 'sad', { armLx: -0.9, armRx: -0.9 }, 0.8); marta.position.y = -0.35; // she kneels
      C = shots(t, sc.start, [[vs('why') + 0.9, cu(marta, { ang: 0.1, d: 5.6, zoom: 0.18 })], [99, T.twoShot(twig, marta, { side: -1, dist: 1.4, min: 6, h: 0.6, lookY: 1.6, fov: 50 })]]); break; }
    case 7: { put(twig, TW.x, TW.z, -0.9); put(marta, TW.x + 0.6, TW.z + 1.6, Math.PI - 0.5); marta.position.y = -0.35; T.act(twig, 'cry', { headX: 0.3, armLx: -0.8, armRx: -0.8 }, 0.5); T.act(marta, 'sad', {}, 0.4);
      C = shots(t, sc.start, [[vs('truth') + 1.2, cu(twig, { ang: 0.15, d: 4.6, zoom: 0.22 })], [99, cu(twig, { ang: -0.5, d: 5.6, zoom: 0.12 })]]); break; }
    case 8: { put(kid, TW.x, TW.z, -0.9); put(marta, TW.x + 0.6, TW.z + 1.6, Math.PI - 0.5); marta.position.y = -0.35; sparkle.visible = t < vs('always') + 0.5; sparkle.position.set(TW.x, 0.2, TW.z);
      const flash = Math.max(0, 1 - Math.abs(t - vs('shrank') - 1.6) / 0.25); document.getElementById('tint').style.background = '#fff6e0'; document.getElementById('tint').style.opacity = flash * 0.85;
      T.act(kid, real ? 'beam' : 'surprise', real ? { armLx: -1.6, armRx: -1.6 } : { armLx: -1.2, armRx: -1.2, headX: 0.4 }, 0.8); T.act(marta, real ? 'cry' : 'surprise', { armLx: -1.5, armRx: -1.5 }, 0.6);
      if (t > vs('shrank') + 2.0 && t < vs('always')) S('beat', '♥ ba-dum', headP(kid).add(v3(0, -0.6, 0.3)), vs('shrank') + 2.0, { size: 80, color: '#ff6a8a', dur: 1.0 });
      C = shots(t, sc.start, [[vs('shrank') + 1.0, cu(twig, { ang: 0.2, d: 4.8, zoom: 0.2 })], [vs('always'), cu(kid, { ang: 0.3, d: 4.4, zoom: 0.18 })], [99, T.twoShot(kid, marta, { side: -1, dist: 1.1, min: 5.2, h: 0.6, lookY: 1.6, fov: 50 })]]); break; }
    case 9: { shed.visible = false; inside = false; mood = 'golden'; life = outLife; sky2 = [0xff9a5e, 0xffe8c0]; put(boy, 0.6, COT_FRONT + 3.2, 0.2); put(marta, -0.6, COT_FRONT + 3.0, 0.1); T.act(boy, 'laugh', { armRz: -2.5 + Math.sin(t * 8) * 0.3 }, 1); T.act(marta, 'beam', { armLz: 0.6 }, 0.6);
      C = shots(t, sc.start, [[vs('question') - 0.1, glide(v3(0, 2.4, COT_FRONT + 7.5), v3(2, 6, COT_FRONT + 13), v3(0, 1.6, COT_FRONT + 3), v3(0, 2.4, COT_FRONT + 1), 50, 'in')], [99, glide(v3(2, 6, COT_FRONT + 13), v3(4, 20, COT_FRONT + 34), v3(0, 2.4, COT_FRONT + 1), v3(0, 0, COT_FRONT - 8), 52)]]);
      kin = ["What's", 'the', 'truth', 'YOU', 'never', 'say?']; break; }
  }
  if (sc.id !== 8) document.getElementById('tint').style.opacity = 0;
  sky.visible = clouds.visible = !inside; if (!inside) sky.userData.setColors(sky2[0], sky2[1]); scene.fog.color.setHex(inside ? 0x2a1a10 : 0xe0e8f0);
  updateAll(life, t); if (sparkle.visible) updateAll([sparkle], t); outLife[0].visible = !inside; shopMotes.visible = inside; clouds.position.x = (t * 1.2) % 60;
  return T.finish(t, C, { mood, inside, night, kin, kinT0: vs('question') - 0.1, HL, kinColors: ['#fff', '#fff', '#ffd24a', '#ffd24a', '#fff', '#fff'] });
};
window.__scene = scene; window.DURATION = TL.duration; window.READY = true;

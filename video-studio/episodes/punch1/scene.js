// punch1 "In This Town, Every Baby Monkey Gets a Hug… Except Tilly" — trend batch 2026-12-04 (inspired by the Punch-the-monkey trend,
// own story + characters). humor: NONE — an emotional story (quiet camera, long holds, warm light at the end).
// Location: Monkey Hollow (x 0), a jungle enclosure: rock terraces, big trees, a log climbing frame with ropes, a pond, the hay nest;
//   day, night (moon), golden evening. Years later: the same place, Tilly grown up.
// Skill pass (MANDATORY): background → horizonRing forest + treeWall + big trees (big-worlds); sky → day / night (nightSky) / golden
//   (mood-skies); life → leaves falling, fireflies at night, birds, motes in the sun (living-worlds); creatures → block monkeys via
//   NEW avatars_block animal kind 'monkey' (fur cap, light face, side ears, curled tail) + a plush orangutan (object-craft);
//   acting → lookAt / reactTo, the push-away, grooming (acting, body-motion); emotion → voice-emotion sad lines, music drops, DOF close-ups
//   (cinematic-lens); cuts → only soft dips and slow pushes (cuts-and-camera, humor none); end card.
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { v3, mat, makeSky, cloudField, treeRound, contactShadow, canvasTex } from '../../shared/world_kit.js';
import { horizonRing, nightSky, treeWall } from '../../shared/sky_kit.js';
import { rbox } from '../../shared/prop_kit.js';
import { motes, birds, updateAll } from '../../shared/life_kit.js';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { rimShade } from '../../shared/light_kit.js';
import { E, clamp, lerp } from '../../shared/motion_kit.js';
import { cuts } from '../../shared/cut_kit.js';
import { talkBeats } from '../../shared/body_kit.js';
import { addLens } from '../../shared/lens_kit.js';
import { endCard } from '../../shared/comeback_kit.js';
import { useCanvas } from '../../shared/impact_fx.js';
import { setupStage, storyTools, roleHL } from '../../shared/story_kit.js';
const VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur;
const stage = await setupStage(TL, { far: 4000 }); const { scene, camera } = stage; useCanvas(stage.renderer.domElement);
const daySky = makeSky(0x6aa8e0, 0xe8f2e0, 3000), nightBg = makeSky(0x060c1e, 0x1a2a44, 3000), goldSky = makeSky(0x5a7ac0, 0xffc890, 3000); scene.add(daySky, nightBg, goldSky); stage.sky = daySky;
const clouds = cloudField(10, 1100, 150, 21); scene.add(clouds); const ns = nightSky({ seed: 71, moonAz: 0.2, moonEl: 0.55, moonSize: 1.6 }); scene.add(ns);
scene.fog = new THREE.Fog(0xcfe0c8, 50, 600);
const txt = (w, h, draw) => { const t = canvasTex(w, h, draw); t.colorSpace = THREE.SRGBColorSpace; return t; };
const hash = i => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
// ================= MONKEY HOLLOW =================
const dirtT = txt(512, 512, (g, W, H) => { g.fillStyle = '#7a6a48'; g.fillRect(0, 0, W, H); for (let i = 0; i < 7000; i++) { const k = hash(i * 3); g.fillStyle = k < 0.4 ? `rgba(90,140,60,${0.2 + k})` : k < 0.7 ? `rgba(60,45,30,${0.15})` : `rgba(200,180,130,${0.15})`; g.fillRect(hash(i) * W, hash(i * 7) * H, 2 + k * 4, 2 + k * 3); } });
dirtT.wrapS = dirtT.wrapT = THREE.RepeatWrapping; dirtT.repeat.set(10, 10);
const ground = new THREE.Mesh(new THREE.PlaneGeometry(200, 200), new THREE.MeshStandardMaterial({ map: dirtT, roughness: 1 })); ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; ground.name = 'ok:ground'; scene.add(ground);
scene.add(horizonRing({ center: v3(0, 0, 0), radius: 260, kind: 'forest', color: 0x1e4a2a, fogColor: 0xcfe0c8, seed: 8 }));
const wall = treeWall ? treeWall({ radius: 70, count: 90, seed: 3 }) : null; if (wall) scene.add(wall);
const rockM = new THREE.MeshStandardMaterial({ color: 0x8a8278, roughness: 0.95, flatShading: true });
const rock = (x, z, s, sy = 0.6, ry = 0) => { const r = new THREE.Mesh(new THREE.DodecahedronGeometry(s, 1), rockM); r.scale.set(1, sy, 0.9); r.position.set(x, s * sy * 0.45, z); r.rotation.y = ry; r.castShadow = r.receiveShadow = true; scene.add(r); return r; };
// rock terraces at the back where the troop sits; Tilly's spot is a small rock at the edge (x 6)
const terr = [rock(-3, -9, 2.0, 0.45), rock(0.5, -9.5, 1.6, 0.55, 1), rock(-6, -7.5, 1.4, 0.5, 2), rock(5.5, -7.5, 1.2, 0.5)];
// everyone sits ON THE GROUND in front of the rocks (the first version put tiny monkeys on 3 m rocks → invisible, punch1 stills)
const TOP = { a: v3(-3, 0, -5.4), b: v3(-1.0, 0, -6.0), c: v3(-5.0, 0, -4.6), edge: v3(3.5, 0, -2.5) };
const sg = av => -1.75 * av.scale.x;   // y for sitting on the ground with SITP legs
for (let i = 0; i < 26; i++) rock(-30 + hash(i) * 60, -14 - hash(i * 3) * 20, 0.8 + hash(i * 5) * 2, 0.5 + hash(i * 7) * 0.4, i);
const trees = [[-12, -10, 1.8], [11, -12, 2.0], [-16, 2, 1.6], [16, 0, 1.7], [-2, -18, 2.2], [6, -20, 1.9]].map(([x, z, s], i) => { const t = treeRound(30 + i, s * 1.6); t.position.set(x, 0, z); scene.add(t); return t; });
const logM = mat(0x6a4a2a, { roughness: 0.9 }); const frame = new THREE.Group(); scene.add(frame);
[[-1.5, 0], [1.5, 0], [-1.5, -2.4], [1.5, -2.4]].forEach(([x, z]) => { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.16, 4.2, 8), logM); p.position.set(x - 9, 2.1, z + 2); frame.add(p); });
[[0, 4.1, 2], [0, 4.1, -0.4], [0, 2.6, 0.8]].forEach(([x, y, z]) => { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, 3.4, 8), logM); b.rotation.z = Math.PI / 2; b.position.set(x - 9, y, z); frame.add(b); });
const ropes = [0, 1, 2].map(i => { const r = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 2.6, 6), mat(0xc8b080)); r.position.set(-9.8 + i * 0.8, 2.8, 2); frame.add(r); return r; });
const pond = new THREE.Mesh(new THREE.CircleGeometry(4, 32), new THREE.MeshStandardMaterial({ color: 0x2a5a6a, roughness: 0.08, metalness: 0.4 })); pond.rotation.x = -Math.PI / 2; pond.position.set(-8, 0.03, 8); scene.add(pond);
const hay = new THREE.Group(); { const hm = mat(0xd8b85a, { roughness: 1 }); for (let i = 0; i < 160; i++) { const s = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.22, 3), hm); const a = hash(i) * 6.28, r = hash(i * 3) * 0.7; s.position.set(Math.cos(a) * r, 0.03 + hash(i * 5) * 0.08, Math.sin(a) * r); s.rotation.set(Math.PI / 2 + (hash(i * 7) - 0.5), hash(i * 9) * 6, 0); hay.add(s); } } hay.position.set(1.6, 0, -1.2); scene.add(hay);
const grass = new THREE.InstancedMesh(new THREE.ConeGeometry(0.05, 0.35, 3), new THREE.MeshStandardMaterial({ color: 0x4a8a3a, roughness: 0.9 }), 1500); { const d = new THREE.Object3D(); for (let i = 0; i < 1500; i++) { d.position.set((hash(i) - 0.5) * 50, 0.15, (hash(i * 3) - 0.5) * 40 - 2); d.rotation.set((hash(i * 5) - 0.5) * 0.4, hash(i * 7) * 6, 0); d.scale.setScalar(0.6 + hash(i * 9)); d.updateMatrix(); grass.setMatrixAt(i, d.matrix); } } scene.add(grass);
const leaves = (() => { const N = 60, geo = new THREE.BufferGeometry(), pos = new Float32Array(N * 3); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); const p = new THREE.Points(geo, new THREE.PointsMaterial({ color: 0x8ab04a, size: 0.12 })); p.frustumCulled = false;
  p.userData.update = t => { for (let i = 0; i < N; i++) { pos[i * 3] = (hash(i) - 0.5) * 30 + Math.sin(t + i) * 1.5; pos[i * 3 + 1] = ((hash(i * 3) * 9 - t * 0.6) % 9 + 9) % 9; pos[i * 3 + 2] = (hash(i * 7) - 0.5) * 20 - 3; } geo.attributes.position.needsUpdate = true; }; scene.add(p); return p; })();
const flies = motes(70, { x0: -10, x1: 12, y0: 0.4, y1: 3, z0: -10, z1: 4 }, 0xfff08a, 0.07, 6); scene.add(flies);
const sunMotes = motes(90, { x0: -8, x1: 10, y0: 0.5, y1: 5, z0: -10, z1: 4 }, 0xfff0c8, 0.04, 3); scene.add(sunMotes);
const dayBirds = birds(5, v3(0, 22, -30), 20, 7); scene.add(dayBirds);
const dayLife = [leaves, sunMotes, dayBirds], nightLife = [flies];
// ================= CAST =================
const MON = (name, o) => { const fur = o.fur ?? 0x6a4a2e; const a = makeBlockAvatar({ elbows: true, skin: o.face ?? 0xd8b494, animal: { kind: 'monkey', fur, inner: 0xe0a8a0, light: o.light ?? 0xf0dcc4 }, shirt: 'fur', chest: o.light ?? 0xd8b898, hands: 0x4a3426, color: fur, sleeve: fur, pants: fur, shoes: fur, sole: fur, face: {}, ...o });
  a.name = name; a.userData.noBlock = true; a.traverse(m => { if (m.isMesh && m.geometry.parameters && Math.abs((m.geometry.parameters.height ?? 0) - 0.035) < 0.001) m.visible = false; }); // no shoe laces on monkeys (cat1 lesson)
  a.add(contactShadow(1.7 / a.scale.x * 0.5)); if (o.headBig) a.userData.P.head.scale.setScalar(o.headBig); scene.add(a); rimShade(a); return a; };
const tilly = MON('Tilly', { seed: 601, scale: 0.2, headBig: 1.35, fur: 0x7a5a3a, lashes: true });
const tillyOld = MON('Tilly (grown)', { seed: 602, scale: 0.27, headBig: 1.1, fur: 0x7a5a3a, lashes: true });
const grandpa = MON('Grandpa Rufus', { seed: 603, scale: 0.3, fur: 0x9a948c, face: 0xd8c0a8, light: 0xe0d0c0, brows: true });
const moms = [0, 1, 2].map(i => MON('Mom ' + i, { seed: 610 + i, scale: 0.26, fur: [0x5a3a22, 0x6a4a2a, 0x4a3420][i], lashes: true }));
const babies = [0, 1, 2].map(i => MON('Baby ' + i, { seed: 620 + i, scale: 0.13, headBig: 1.35, fur: [0x5a3a22, 0x6a4a2a, 0x4a3420][i] }));
const kids = [0, 1, 2].map(i => MON('Kid ' + i, { seed: 630 + i, scale: 0.19, headBig: 1.2, fur: [0x5a3e26, 0x6e5030, 0x4e3a24][i] }));
const extra = [0, 1, 2, 3].map(i => MON('Troop ' + i, { seed: 640 + i, scale: 0.24 + hash(i) * 0.05, fur: [0x5a3a22, 0x6a4a2a, 0x7a5a3a, 0x4a3420][i] }));
const newBaby = MON('New baby', { seed: 650, scale: 0.15, headBig: 1.35, fur: 0x8a6a48 });
// Mister Bobo, the plush orangutan: fluffy orange body, long arms, light face with button eyes
const bobo = new THREE.Group(); { const fT = txt(128, 128, (g, W, H) => { g.fillStyle = '#d8782a'; g.fillRect(0, 0, W, H); for (let i = 0; i < 900; i++) { g.strokeStyle = hash(i) < 0.5 ? 'rgba(255,190,120,0.35)' : 'rgba(120,50,10,0.3)'; g.beginPath(); const x = hash(i * 3) * W, y = hash(i * 5) * H; g.moveTo(x, y); g.lineTo(x + 1, y + 6); g.stroke(); } });
  const fm = new THREE.MeshStandardMaterial({ map: fT, roughness: 1 }); const body = new THREE.Mesh(new THREE.SphereGeometry(0.3, 18, 14), fm); body.scale.set(1, 1.15, 0.85); bobo.add(body);
  const head = new THREE.Mesh(new THREE.SphereGeometry(0.24, 18, 14), fm); head.position.y = 0.45; bobo.add(head); const face = new THREE.Mesh(new THREE.SphereGeometry(0.17, 16, 12), mat(0xe8c09a)); face.scale.set(1.1, 0.9, 0.55); face.position.set(0, 0.42, 0.15); bobo.add(face);
  for (const s of [-1, 1]) { const e = new THREE.Mesh(new THREE.SphereGeometry(0.035, 10, 8), mat(0x1a1010, { roughness: 0.2 })); e.position.set(s * 0.07, 0.47, 0.24); bobo.add(e); const arm = new THREE.Mesh(new THREE.CapsuleGeometry(0.07, 0.5, 4, 8), fm); arm.position.set(s * 0.3, -0.05, 0.12); arm.rotation.set(-0.9, 0, s * 0.5); bobo.add(arm);
    const leg = new THREE.Mesh(new THREE.CapsuleGeometry(0.075, 0.22, 4, 8), fm); leg.position.set(s * 0.15, -0.38, 0.06); bobo.add(leg); }
  const stitch = new THREE.Mesh(new THREE.TorusGeometry(0.06, 0.012, 6, 12, Math.PI), mat(0x5a2a1a)); stitch.position.set(0, 0.36, 0.25); stitch.rotation.z = Math.PI; bobo.add(stitch); bobo.traverse(o => { if (o.isMesh) o.castShadow = true; }); }
scene.add(bobo);
const ALL = [tilly, tillyOld, grandpa, ...moms, ...babies, ...kids, ...extra, newBaby];
const lens = addLens(stage);
const end = endCard({ t0: vs('you') + 0.3, teaser: 'Comment the name of YOUR plush 🧸', cta: 'FOLLOW', share: 'Send this to someone who stayed 🤍' });
const T = storyTools(stage, TL, { T: [tilly], G: [grandpa] }); const { put, act, headP } = T;
const HL = roleHL({ gold: /tilly|bobo|rufus/i, key: /hug|alone|stayed/i, red: /except|left/i, green: /anymore|knew/i });
const CUTS = [['dip', vs('except') - 0.25, { half: 0.3 }], ['dip', vs('mom') - 0.2, { half: 0.25 }], ['dip', vs('tried') - 0.2, { half: 0.25 }], ['dip', vs('night') - 0.3, { half: 0.35 }], ['dip', vs('grandpa') - 0.3, { half: 0.35 }],
  ['dip', vs('again') - 0.2, { half: 0.25 }], ['dip', vs('alone') - 0.25, { half: 0.3 }], ['dip', vs('years') - 0.4, { half: 0.45 }], ['dip', vs('knew') - 0.2, { half: 0.25 }]];
const cut = cuts(stage.renderer.domElement, CUTS);
const mix = (...ps) => ps.reduce((a, p) => { for (const k in p) a[k] = (a[k] || 0) + (p[k] || 0); return a; }, {});
const cuCam = (av, o = {}) => { const h = headP(av), k = av.scale.x / 0.4, yaw = av.rotation.y + (o.dir ?? 0), d = (o.d ?? 4.6) * k; return { cam: h.clone().add(v3(Math.sin(yaw) * d, (o.h ?? 0.15) * k, Math.cos(yaw) * d)), look: h.clone().add(v3(0, (o.ly ?? -0.45) * k, 0)), fov: o.fov ?? 36, raw: true }; };
const hideAll = () => { ALL.forEach(a => { a.visible = false; a.rotation.set(0, 0, 0); }); bobo.visible = false; };
const SITP = { legL: -1.5, legR: -1.5 };
const HUG = { armLx: -1.3, armRx: -1.3, armLz: 0.5, armRz: -0.5, elbowLx: -0.6, elbowRx: -0.6 };
const holdBobo = (av, k = 1) => { av.updateMatrixWorld(true); const b = av.userData.P.body; bobo.visible = true; const p = b.localToWorld(v3(0, 0.35, 0.95)); bobo.position.copy(p); bobo.rotation.set(0, av.rotation.y, 0); bobo.scale.setScalar(av.scale.x / 0.2 * 0.42 * k); };
const momBaby = (m, b, x, y, z, ry) => { put(m, x, z, ry, sg(m)); act(m, 'beam', mix(SITP, HUG, { headX: 0.25 }), 0.3); m.updateMatrixWorld(true); const p = m.userData.P.body.localToWorld(v3(0, 0.2, 1.0)); put(b, p.x, p.z, ry + Math.PI, p.y - 0.25); act(b, 'sleep', mix(SITP, { armLx: -1.4, armRx: -1.4 }), 0); };
const sitAt = (av, p, ry, face, pose = {}, e = 0.3) => { put(av, p.x, p.z, ry, T.sitY(av, p.y + 0.02) + 2.0 * av.scale.x - 0.45 * av.scale.x * 4 * 0.5); act(av, face, mix(SITP, pose), e); };

window.renderAt = function (t) {
  T.begin(t); hideAll(); end.update(t);
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1];
  let C, mood = 'bright', night = 0, sky = 'day', lo = { t, grain: 0.035, ca: 0.2 };
  const u = clamp((t - sc.start) / (sc.end - sc.start));
  const troop = (n = 3) => { momBaby(moms[0], babies[0], TOP.a.x, TOP.a.y - 0.2, TOP.a.z, 0.3); if (n > 1) momBaby(moms[1], babies[1], TOP.b.x, TOP.b.y - 0.2, TOP.b.z, -0.2); if (n > 2) momBaby(moms[2], babies[2], TOP.c.x, TOP.c.y - 0.2, TOP.c.z, 0.6); };
  switch (sc.id) {
    case 1: { troop(); C = { cam: v3(lerp(-4.5, -2.0, u), lerp(1.6, 1.2, u), lerp(-0.5, -1.4, u)), look: v3(-3, 0.6, -5.4), fov: 42, raw: true }; break; }
    case 2: { troop(); put(tilly, TOP.edge.x, TOP.edge.z, 0.5, sg(tilly)); act(tilly, 'sad', mix(SITP, HUG, { headX: 0.1, headY: -0.7 }), 0.2); holdBobo(tilly);
      C = { cam: v3(lerp(5.4, 4.9, u), 0.75, lerp(0.4, -0.2, u)), look: v3(2.6, 0.45, -3.4), fov: 42, raw: true }; lo.dofFocus = 2.2; break; }
    case 3: { if (t < vs('bobo') - 0.1) { put(tilly, 1.6, -1.2, 0.2, sg(tilly) + 0.04); act(tilly, 'sad', mix(SITP, { headX: -0.1, headY: Math.sin(t * 0.8) * 0.4 }), 0.2); C = { cam: v3(2.6, 1.9, 1.4), look: v3(1.6, 0.3, -1.3), fov: 40, raw: true }; sky = 'day'; }
      else { put(tilly, 1.6, -1.2, 0.2, sg(tilly) + 0.04); act(tilly, 'love', mix(SITP, HUG, { headX: 0.25 }), 0.2); holdBobo(tilly); C = cuCam(tilly, { dir: 0.25, d: 3.8, ly: -0.6 }); lo.dofFocus = 1.5; }
      break; }
    case 4: { kids.forEach((k, i) => { put(k, -6.0 + i * 0.8, 1.5 + (i % 2) * 0.5, Math.sin(t * 2 + i) * 0.5, Math.abs(Math.sin(t * 6 + i)) * 0.2); act(k, 'laugh', { armLz: -2.4, armRz: 2.4 }, 0.6); });
      const push = vs('tried') + 1.9, wu = clamp((t - sc.start) / (push - sc.start)), fall = clamp((t - push) / 0.35);
      put(tilly, lerp(-1.5, -3.6, E.inOut(wu)), 2.0, -Math.PI / 2, 0); if (t > push) { tilly.rotation.x = -fall * 1.3; tilly.position.y = fall * 0.05; }
      act(tilly, t > push ? 'cry' : 'worried', t > push ? { armLz: -1.2, armRz: 1.2 } : mix(HUG, { legL: Math.sin(t * 8) * 0.4 * (1 - wu), legR: -Math.sin(t * 8) * 0.4 * (1 - wu) }), 0.4);
      if (t < push) holdBobo(tilly); else { bobo.visible = true; bobo.position.set(-3.0 + fall * 0.8, 0.2, 2.4 + fall * 0.4); bobo.rotation.set(-1.4, 0, 0.4); bobo.scale.setScalar(0.42); }
      const k0 = kids[2]; if (t > push - 0.5) { k0.rotation.y = Math.PI / 2; act(k0, 'angry', { armRx: -1.5, armLx: -1.5 }, 0.4); }
      C = { cam: v3(-2.2, 0.9, 5.4), look: v3(-3.6, 0.5, 1.8), fov: 44, raw: true }; break; }
    case 5: { night = 1; mood = 'night'; sky = 'night'; put(tilly, 1.6, -1.2, 0.5, sg(tilly) + 0.04); act(tilly, 'sleep', mix(SITP, HUG, { headX: 0.35, bodyX: 0.15 }), 0); holdBobo(tilly);
      [moms[0], moms[1], extra[0], extra[1]].forEach((m, i) => { put(m, -3 + i * 0.9, -5.6 + (i % 2) * 0.5, 0.4, sg(m)); act(m, 'sleep', mix(SITP, HUG, { headX: 0.4 }), 0); });
      C = u < 0.5 ? { cam: v3(3.6, 1.3, 2.0), look: v3(0.6, 0.3, -2.6), fov: 46, raw: true } : cuCam(tilly, { dir: 0.35, d: 3.4, h: 0.6, ly: -0.6 }); lo.dofFocus = 1.2; break; }
    case 6: { troop(2); put(tilly, TOP.edge.x, TOP.edge.z, 0.5, sg(tilly)); act(tilly, 'sad', mix(SITP, HUG, { headY: -0.4 }), 0.2); holdBobo(tilly);
      const wu = clamp((t - vs('grandpa')) / 2.3), gx = lerp(7.5, 4.6, E.out(wu)), gz = lerp(-0.5, -2.7, E.out(wu)); put(grandpa, gx, gz, wu >= 1 ? -0.2 : Math.atan2(TOP.edge.x - gx, TOP.edge.z - gz), wu >= 1 ? sg(grandpa) : 0); act(grandpa, 'flat', wu < 1 ? { legL: Math.sin(t * 5) * 0.3, legR: -Math.sin(t * 5) * 0.3, bodyX: 0.3, headX: -0.1 } : mix(SITP, { bodyX: 0.2 }), 0.2);
      C = { cam: v3(5.6, 1.1, 1.8), look: v3(4.2, 0.5, -2.6), fov: 46, raw: true }; break; }
    case 7: case 8: { put(tilly, TOP.edge.x, TOP.edge.z, 0.5, sg(tilly)); put(grandpa, 4.6, -2.7, -0.2, sg(grandpa));
      const gpTalk = t < ve('friend'); act(grandpa, sc.id === 8 ? 'beam' : 'flat', mix(SITP, { bodyX: 0.2 }, sc.id === 8 ? { armRx: -2.2, armRz: -0.6, elbowRx: -1.0 + Math.sin(t * 4) * 0.3 } : talkBeats(t, VO.friend)), 0.2);
      act(tilly, sc.id === 8 ? 'love' : (t > vs('name') ? 'worried' : 'sad'), mix(SITP, HUG, { headY: t > vs('name') - 0.3 ? -0.5 : 0 }), 0.2); holdBobo(tilly);
      if (sc.id === 7) C = gpTalk ? cuCam(grandpa, { dir: 0.5, d: 3.8, ly: -0.5 }) : cuCam(tilly, { dir: -0.3, d: 3.6, ly: -0.55 });
      else C = { cam: v3(4.6, 0.8, 0.4), look: v3(4.0, 0.5, -2.6), fov: 40, raw: true }; lo.dofFocus = 2.5; break; }
    case 9: { const k = (t - vs('again')) / VO.again.dur; const day = k < 0.5 ? 0 : 1; sky = 'day'; put(tilly, TOP.edge.x, TOP.edge.z, 0.5, sg(tilly)); act(tilly, 'beam', mix(SITP, HUG), 0.2); holdBobo(tilly);
      put(grandpa, 4.6, -2.7, -0.2, sg(grandpa)); act(grandpa, 'beam', mix(SITP, { armRx: -2.0, elbowRx: -1.0 + Math.sin(t * 4) * 0.3 }), 0.2);
      const near = day ? [kids[0], extra[0], kids[1]] : [kids[0]]; near.forEach((m, i) => { const a = 2.2 + i * 0.7; put(m, TOP.edge.x + Math.cos(a) * 1.8, TOP.edge.z + Math.sin(a) * 1.8, Math.atan2(-Math.cos(a), -Math.sin(a)), sg(m)); act(m, 'worried', SITP, 0.3); });
      C = { cam: v3(5.8, 1.5 + day * 0.3, 1.6), look: v3(3.6, 0.4, -2.6), fov: 46, raw: true }; break; }
    case 10: { mood = 'golden'; sky = 'gold'; put(tilly, TOP.edge.x, TOP.edge.z, 0.5, sg(tilly)); act(tilly, 'beam', mix(SITP, HUG), 0.2); holdBobo(tilly);
      const ring = [grandpa, moms[0], kids[0], kids[1], extra[0], moms[1], kids[2], extra[1]]; ring.forEach((m, i) => { const a = -Math.PI * 0.95 + i * 0.4, r = 0.9 + (i % 2) * 0.45; put(m, TOP.edge.x + Math.cos(a) * r, TOP.edge.z + Math.sin(a) * r, Math.atan2(-Math.cos(a), -Math.sin(a)), sg(m)); act(m, 'beam', mix(SITP, { headX: 0.15 }), 0.2); });
      babies[0].visible = false; C = { cam: v3(lerp(6.2, 5.5, u), lerp(1.9, 1.3, u), lerp(1.6, 0.9, u)), look: v3(3.5, 0.35, -2.6), fov: 44, raw: true }; break; }
    case 11: { sky = 'day'; troop(3); put(newBaby, 6.0, 1.0, 0.9, sg(newBaby)); act(newBaby, 'cry', mix(SITP, HUG), 0.3);
      put(tillyOld, 2.5, -1.6, 1.0, 0); act(tillyOld, t > vs('years') + 1.8 ? 'surprise' : 'flat', { headY: t > vs('years') + 1.8 ? 0.5 : 0 }, 0.2); holdBobo(tillyOld, 0.65);
      C = u < 0.5 ? { cam: v3(7.4, 0.7, 3.0), look: v3(6.0, 0.35, 1.0), fov: 42, raw: true } : cuCam(tillyOld, { dir: 0.6, d: 3.8, ly: -0.5 }); break; }
    case 12: { sky = 'gold'; mood = 'golden'; const wu = clamp((t - sc.start) / 1.6), give = vs('knew') + 1.2; const tx = lerp(2.5, 5.3, E.inOut(wu)), tz = lerp(-1.6, 0.5, E.inOut(wu));
      put(tillyOld, tx, tz, Math.atan2(6.0 - tx, 1.0 - tz), 0); put(newBaby, 6.0, 1.0, -1.6, sg(newBaby)); act(newBaby, t > give + 0.4 ? 'love' : 'cry', mix(SITP, HUG), 0.3);
      if (t < give) { act(tillyOld, 'beam', mix(wu < 1 ? { legL: Math.sin(t * 7) * 0.4, legR: -Math.sin(t * 7) * 0.4 } : {}, HUG), 0.3); holdBobo(tillyOld, 0.65); }
      else { act(tillyOld, 'beam', { armLx: -1.6, armRx: -1.6, armLz: 0.6, armRz: -0.6, elbowLx: -0.5, elbowRx: -0.5, bodyX: 0.3 }, 0.3); holdBobo(newBaby, 1.0); }
      C = { cam: v3(6.4, 1.2, 4.6), look: v3(5.7, 0.5, 0.8), fov: 40, raw: true }; lo.dofFocus = 4; break; }
    case 13: { sky = 'gold'; mood = 'golden'; put(tillyOld, 5.5, 0.7, 1.0, sg(tillyOld)); act(tillyOld, 'beam', mix(SITP, HUG), 0.2); put(newBaby, 6.0, 1.0, -2.2, sg(newBaby)); act(newBaby, 'sleep', mix(SITP, HUG), 0); holdBobo(newBaby, 1.0);
      C = { cam: v3(lerp(7.8, 9.5, u), lerp(1.1, 2.6, u), lerp(3.6, 6, u)), look: v3(5.7, 0.5, 0.8), fov: 44, raw: true }; break; }
  }
  daySky.visible = sky === 'day'; nightBg.visible = sky === 'night'; goldSky.visible = sky === 'gold'; stage.sky = sky === 'night' ? nightBg : sky === 'gold' ? goldSky : daySky; ns.visible = sky === 'night'; if (ns.visible) ns.userData.update(t, camera); clouds.visible = sky !== 'night';
  scene.fog.color.setHex(sky === 'night' ? 0x0c1428 : sky === 'gold' ? 0xf0c8a0 : 0xcfe0c8);
  if (sky === 'night') updateAll(nightLife, t); else updateAll(dayLife, t); flies.visible = sky === 'night'; sunMotes.visible = leaves.visible = dayBirds.visible = sky !== 'night';
  if (!C) C = { cam: v3(0, 3, 8), look: v3(0, 1, -6), fov: 46, raw: true };
  if (window.COVER) { hideAll(); put(tilly, TOP.edge.x, TOP.edge.z, 0.5, sg(tilly)); act(tilly, 'sad', mix(SITP, HUG, { headX: 0.1 }), 0.1); holdBobo(tilly); C = cuCam(tilly, { dir: 0.3, d: 3.6, ly: -0.6 }); }
  if (window.CAMOVR) C = window.CAMOVR(t, C, v3);
  lens.set(lo); const r = T.finish(t, C, { mood, inside: false, night, HL, bloom: 0.35 }); cut.update(t); return r;
};
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;

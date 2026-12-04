// agent1 "In This Town, Everyone Auditions to Be the Next Secret Agent…" — trend batch 2026-12-04 (agent-casting trend; own characters,
// no real actors). humor: strong. Location: the casting hall of Marigold Manor (x 0): marble floor, red runway with a marble pillar (x -7),
//   the laser maze corridor (x 0), the safe wall (x 7), Director Vance's table (z +6), chandeliers, portraits, a waiting line of candidates.
// Skill pass (MANDATORY): interiors → room() shell + panels, chandeliers (room_kit), table, chairs, safe with dial + gold inside (interiors,
//   object-craft); life → motes in the spotlights, sweeping lasers, alarm light (living-worlds); people → body-motion + acting (slow-mo
//   hair flip, sneeze, double take); comedy → rule of three fails, then the quiet competent one (storytime-comedy); impact-fx → BONK, alarm
//   flash; cuts → whip / zoomBlur / flash (cuts-and-camera); cinematic-lens → slow-mo blur, DOF on the reveal; end card.
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { v3, mat, contactShadow, canvasTex } from '../../shared/world_kit.js';
import { rbox } from '../../shared/prop_kit.js';
import { motes, updateAll } from '../../shared/life_kit.js';
import { room } from '../../shared/interior_kit.js';
import { chandelier } from '../../shared/room_kit.js';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { rimShade } from '../../shared/light_kit.js';
import { E, clamp, lerp } from '../../shared/motion_kit.js';
import { cuts } from '../../shared/cut_kit.js';
import { talkBeats } from '../../shared/body_kit.js';
import { addLens } from '../../shared/lens_kit.js';
import { endCard } from '../../shared/comeback_kit.js';
import { flashes, useCanvas } from '../../shared/impact_fx.js';
import { handPos } from '../../shared/hand_kit.js';
import { setupStage, storyTools, roleHL } from '../../shared/story_kit.js';
const VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur;
const stage = await setupStage(TL, { far: 800 }); const { scene, camera } = stage; useCanvas(stage.renderer.domElement);
scene.background = new THREE.Color(0x1a1418);
const txt = (w, h, draw) => { const t = canvasTex(w, h, draw); t.colorSpace = THREE.SRGBColorSpace; return t; };
const hash = i => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
// ================= THE CASTING HALL =================
const hall = room({ w: 26, d: 18, h: 7, wall: 0x4a2a2a, stripe: 0xc8a050, floor: 'tile', windowWall: 'left', windows: 3 }); scene.add(hall);
const marble = txt(512, 512, (g, W, H) => { for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) { g.fillStyle = (x + y) % 2 ? '#1a1a1e' : '#e8e4dc'; g.fillRect(x * 64, y * 64, 64, 64); }
  for (let i = 0; i < 60; i++) { g.strokeStyle = 'rgba(140,140,150,0.25)'; g.lineWidth = 1; g.beginPath(); g.moveTo(hash(i) * W, hash(i * 3) * H); g.bezierCurveTo(hash(i * 5) * W, hash(i * 7) * H, hash(i * 9) * W, hash(i * 11) * H, hash(i * 13) * W, hash(i * 17) * H); g.stroke(); } });
marble.wrapS = marble.wrapT = THREE.RepeatWrapping; marble.repeat.set(4, 3);
const fl = new THREE.Mesh(new THREE.PlaneGeometry(26, 18), new THREE.MeshStandardMaterial({ map: marble, roughness: 0.15, metalness: 0.1 })); fl.rotation.x = -Math.PI / 2; fl.position.y = 0.01; fl.receiveShadow = true; scene.add(fl);
const runway = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 14), mat(0xa81a2a, { roughness: 0.9 })); runway.rotation.x = -Math.PI / 2; runway.position.set(-7, 0.02, 0); scene.add(runway);
const pillar = new THREE.Group(); { const m = mat(0xe8e4dc, { roughness: 0.25 }); const sh = new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.45, 7, 20), m); sh.position.y = 3.5; pillar.add(sh); for (const y of [0.2, 6.8]) { const c = rbox(1.2, 0.4, 1.2, 0.05, m); c.position.y = y; pillar.add(c); } } pillar.position.set(-7, 0, -5.2); scene.add(pillar);
// laser maze: emitter posts left/right and beams that sweep slowly
const LX = 0, beams = []; const beamM = new THREE.MeshBasicMaterial({ color: 0xff2a2a, transparent: true, opacity: 0.85, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false });
for (const z of [-5, 0.5]) for (const s of [-1, 1]) { const p = rbox(0.25, 2.2, 0.25, 0.03, mat(0x2a2a30, { metalness: 0.7 })); p.position.set(LX + s * 1.8, 1.1, z); scene.add(p); }
for (let i = 0; i < 7; i++) { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.018, 3.6, 6), beamM); b.rotation.z = Math.PI / 2; b.userData.z = -4.6 + i * 0.75; b.userData.y = 0.35 + (i % 3) * 0.55; scene.add(b); beams.push(b); }
const alarmL = new THREE.PointLight(0xff2a2a, 0, 14, 1.4); alarmL.position.set(LX, 5, -2); scene.add(alarmL);
const net = new THREE.Mesh(new THREE.SphereGeometry(1.0, 12, 8, 0, Math.PI * 2, 0, Math.PI / 2), new THREE.MeshBasicMaterial({ color: 0x2a2a2a, wireframe: true })); scene.add(net);
// the safe wall
const safe = new THREE.Group(); { const steel = mat(0x8a9098, { metalness: 0.85, roughness: 0.3 }); const body = rbox(2.2, 2.4, 1.2, 0.06, steel); body.position.y = 1.2; safe.add(body);
  const inside = rbox(1.7, 1.9, 0.1, 0.02, mat(0x2a2a30)); inside.position.set(0, 1.2, 0.55); safe.add(inside); for (let i = 0; i < 6; i++) { const bar = rbox(0.45, 0.18, 0.25, 0.02, new THREE.MeshStandardMaterial({ color: 0xe8b830, metalness: 1, roughness: 0.25, emissive: 0x3a2a00 })); bar.position.set(-0.4 + (i % 3) * 0.4, 0.55 + Math.floor(i / 3) * 0.2, 0.2); safe.add(bar); } }
const sDoor = new THREE.Group(); sDoor.position.set(-0.98, 1.2, 0.62); safe.add(sDoor); { const d = rbox(1.9, 2.1, 0.18, 0.05, mat(0x9aa0a8, { metalness: 0.9, roughness: 0.25 })); d.position.x = 0.96; sDoor.add(d);
  const dial = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.22, 0.08, 24), mat(0x2a2a30, { metalness: 0.8 })); dial.rotation.x = Math.PI / 2; dial.position.set(0.96, 0.15, 0.12); sDoor.add(dial); sDoor.userData.dial = dial;
  const handle = new THREE.Mesh(new THREE.TorusGeometry(0.2, 0.03, 8, 20), mat(0xc8c8d0, { metalness: 0.9 })); handle.position.set(0.96, -0.4, 0.14); sDoor.add(handle); }
const safeLamp = new THREE.PointLight(0xfff0d8, 8, 8, 1.6); safeLamp.position.set(7, 3.5, -3.5); scene.add(safeLamp);
const goldL = new THREE.PointLight(0xffc83a, 0, 4, 1.6); goldL.position.set(0, 1.1, 1.2); safe.add(goldL);
safe.position.set(7, 0, -6.8); scene.add(safe);
// director's table + chairs, coffee cup
const table = new THREE.Group(); { const top = rbox(3.6, 0.1, 1.2, 0.02, mat(0x3a2418, { roughness: 0.4 })); top.position.y = 0.78; table.add(top); for (const s of [-1, 1]) { const l = rbox(0.1, 0.78, 1.0, 0.02, mat(0x2a1a10)); l.position.set(s * 1.7, 0.39, 0); table.add(l); }
  const sign = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 0.34), new THREE.MeshBasicMaterial({ map: txt(512, 108, (g, W, H) => { g.fillStyle = '#111'; g.fillRect(0, 0, W, H); g.fillStyle = '#e8c050'; g.font = 'bold 56px Georgia'; g.textAlign = 'center'; g.fillText('AGENT CASTING', W / 2, 72); }) })); sign.position.set(0, 0.6, -0.61); sign.rotation.y = Math.PI; table.add(sign); }
table.position.set(0, 0, 6); scene.add(table);
const cup = new THREE.Group(); { const c = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.05, 0.13, 14), mat(0xf4f0e8)); cup.add(c); const cof = new THREE.Mesh(new THREE.CircleGeometry(0.055, 14), mat(0x3a2010)); cof.rotation.x = -Math.PI / 2; cof.position.y = 0.06; cup.add(cof); } scene.add(cup);
const chairs = [-1, 1].map(s => { const c = new THREE.Group(); const seat = rbox(0.6, 0.08, 0.6, 0.02, mat(0x6a1a2a)); seat.position.y = 0.5; c.add(seat); const back = rbox(0.6, 0.8, 0.08, 0.02, mat(0x6a1a2a)); back.position.set(0, 0.9, 0.28); c.add(back); c.position.set(s * 0.9, 0, 6.8); scene.add(c); return c; });
const chs = [-8, 0, 8].map((x, i) => { const c = chandelier(); c.position.set(x, 6.3, 0); scene.add(c); const L = new THREE.PointLight(0xffe0b0, 16, 16, 1.4); L.position.set(x, 5.4, 0); scene.add(L); return c; });
const spot = new THREE.SpotLight(0xfff4e0, 60, 20, 0.35, 0.5, 1.2); spot.position.set(0, 6.8, 3); scene.add(spot, spot.target);
const portraits = [-9, -3, 3, 9].map((x, i) => { const f = rbox(1.6, 2.0, 0.08, 0.02, mat(0xc8a050, { metalness: 0.6 })); f.position.set(x, 4.2, -8.9); scene.add(f); const p = new THREE.Mesh(new THREE.PlaneGeometry(1.3, 1.7), new THREE.MeshStandardMaterial({ map: txt(130, 170, (g, W, H) => { g.fillStyle = ['#2a3a5a', '#4a2a2a', '#2a4a3a', '#3a3a3a'][i]; g.fillRect(0, 0, W, H); g.fillStyle = '#e8c8a0'; g.fillRect(45, 40, 40, 44); g.fillStyle = '#111'; g.fillRect(30, 90, 70, 80); g.fillRect(48, 56, 34, 8); g.fillStyle = '#fff'; g.font = 'bold 14px Arial'; g.fillText('00' + (i + 2), 50, 160); }) })); p.position.set(x, 4.2, -8.85); scene.add(p); return f; });
const hallLife = [motes(120, { x0: -10, x1: 10, y0: 0.5, y1: 6, z0: -8, z1: 8 }, 0xfff0d0, 0.04, 5)]; hallLife.forEach(o => scene.add(o));
// ================= CAST =================
const mk = (name, o) => { const a = makeBlockAvatar({ elbows: true, shoes: 0x1a1a1a, ...o }); a.name = name; a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x * 0.5)); scene.add(a); rimShade(a); return a; };
const vance = mk('Director Vance', { seed: 801, scale: 0.36, skin: 0xc8946a, shirt: 'suit', color: 0x1a1a1e, sleeve: 0x1a1a1e, tie: 0xd83a3a, pants: 0x1a1a1e, hair: { style: 'bob', color: 0x1a1010 }, glasses: 'sunglasses', lashes: true, face: {} });
const tilda = mk('Mrs. Tilda', { seed: 802, scale: 0.33, skin: 0xf0d0b8, shirt: 'tunic', color: 0x6a8ab0, sleeve: 0x6a8ab0, apron: 0xf4f0e8, pants: 0x3a3a4a, shoes: 0x3a2a1a, hair: { style: 'bun', color: 0xd8d8d8 }, blush: true, face: {} });
const cands = [0, 1, 2].map(i => mk('Candidate ' + i, { seed: 810 + i, scale: 0.38, skin: [0xf2d0b0, 0xc8946a, 0xe0b890][i], shirt: 'suit', color: 0x1a1a1e, sleeve: 0x1a1a1e, tie: 0x1a1a1e, pants: 0x1a1a1e,
  hair: { style: ['swoop', 'slick', 'curly'][i], color: [0xd8b060, 0x1a1010, 0x5a3a1a][i] }, glasses: i === 1 ? 'sunglasses' : undefined, face: {} }));
const lineup = [0, 1, 2, 3, 4].map(i => mk('Waiting ' + i, { seed: 820 + i, scale: 0.36 + hash(i) * 0.04, skin: [0xf2d0b0, 0xc8946a, 0x8a5a3a, 0xe0b890, 0xf0d0b8][i], shirt: 'suit', color: 0x1a1a1e, sleeve: 0x1a1a1e, tie: [0x1a1a1e, 0xd83a3a][i % 2], pants: 0x1a1a1e, hair: { style: ['slick', 'swoop', 'curly', 'pixie', 'slick'][i], color: 0x2a1a10 }, face: {} }));
const mop = new THREE.Group(); { const st = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 1.6, 8), mat(0xc8a070)); st.position.y = 0.8; mop.add(st); for (let i = 0; i < 18; i++) { const s = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.012, 0.3, 4), mat(0xe8e4d8)); const a = i / 18 * 6.28; s.position.set(Math.cos(a) * 0.08, 0.1, Math.sin(a) * 0.08); s.rotation.set(Math.sin(a) * 0.5, 0, Math.cos(a) * 0.5); mop.add(s); } } scene.add(mop);
const duster = new THREE.Group(); { const h = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.4, 6), mat(0x5a3a22)); duster.add(h); for (let i = 0; i < 10; i++) { const f = new THREE.Mesh(new THREE.ConeGeometry(0.05, 0.25, 5), mat([0xd83a8a, 0x8a5ad8, 0xf4c23a][i % 3])); f.position.y = 0.3; f.rotation.set((hash(i) - 0.5) * 1.2, 0, (hash(i * 3) - 0.5) * 1.2); duster.add(f); } } scene.add(duster);
const hammer = new THREE.Group(); { const h = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.6, 8), mat(0x6a4a2a)); hammer.add(h); const hd = rbox(0.26, 0.12, 0.12, 0.02, mat(0x5a5a60, { metalness: 0.8 })); hd.position.y = 0.3; hammer.add(hd); } scene.add(hammer);
const tShades = new THREE.Group(); { const lm = mat(0x111111, { roughness: 0.1, metalness: 0.6 }); for (const s of [-1, 1]) { const l = rbox(0.42, 0.28, 0.06, 0.1, lm); l.position.set(0.25 * s, 0.1, 0.64); tShades.add(l); } const br = rbox(0.14, 0.05, 0.05, 0.01, lm); br.position.set(0, 0.16, 0.65); tShades.add(br); } tilda.userData.P.head.add(tShades);
const stars = (() => { const g = new THREE.Group(); for (let i = 0; i < 5; i++) { const s = new THREE.Mesh(new THREE.OctahedronGeometry(0.08, 0), new THREE.MeshBasicMaterial({ color: 0xffe03a, toneMapped: false })); g.add(s); } scene.add(g); return g; })();
const ALL = [vance, tilda, ...cands, ...lineup];
const lens = addLens(stage);
const end = endCard({ t0: vs('you') + 0.3, teaser: 'Comment who YOU would cast 🕶️', cta: 'FOLLOW', share: 'Tag your Mrs. Tilda' });
const T = storyTools(stage, TL, { D: [vance], M: [tilda] }); const { put, act, headP } = T;
const HL = roleHL({ gold: /tilda/i, key: /agent|safe|lasers|coffee/i, red: /next|retired/i, green: /opened|caught/i });
const CUTS = [['whip', vs('test1') - 0.08], ['whip', vs('test2') - 0.08], ['whip', vs('test3') - 0.08], ['zoomBlur', vs('next') - 0.06], ['dip', vs('nobody') - 0.2, { half: 0.25 }], ['whip', vs('mopped') - 0.08],
  ['whip', vs('coffee') - 0.08], ['whip', vs('safe') - 0.08], ['zoomBlur', vs('who') - 0.06], ['flash', vs('retired') + 0.05, { half: 0.12 }]];
const cut = cuts(stage.renderer.domElement, CUTS);
const mix = (...ps) => ps.reduce((a, p) => { for (const k in p) a[k] = (a[k] || 0) + (p[k] || 0); return a; }, {});
const cuCam = (av, o = {}) => { const h = headP(av), k = av.scale.x / 0.4, yaw = av.rotation.y + (o.dir ?? 0), d = (o.d ?? 4.6) * k; return { cam: h.clone().add(v3(Math.sin(yaw) * d, (o.h ?? 0.15) * k, Math.cos(yaw) * d)), look: h.clone().add(v3(0, (o.ly ?? -0.45) * k, 0)), fov: o.fov ?? 36, raw: true }; };
const STICK = (id, text, t0, o = {}) => T.S(id, text, null, t0, { x: o.x ?? 540, y: o.y ?? 430, dur: o.dur ?? 1.3, size: o.size ?? 82, color: o.color ?? '#ffd24a', rot: o.rot ?? -5, anim: 'auto' });
const hideAll = () => { ALL.forEach(a => { a.visible = false; a.rotation.set(0, 0, 0); }); mop.visible = duster.visible = hammer.visible = net.visible = stars.visible = false; tShades.visible = false; };
const holdProp = (av, prop, side = 'R', off = v3(0, 0, 0), rot = null) => { av.updateMatrixWorld(true); const h = handPos(av, side); prop.visible = true; prop.position.copy(h).add(off); if (rot) prop.rotation.copy(rot); };
const WALK = (t, k = 1) => ({ legL: Math.sin(t * 7) * 0.45 * k, legR: -Math.sin(t * 7) * 0.45 * k, armLx: -Math.sin(t * 7) * 0.3 * k, armRx: Math.sin(t * 7) * 0.3 * k });
const directorSeat = (face = 'stern', pose = {}) => { put(vance, 0, 6.6, Math.PI, T.sitY(vance, 0.55)); act(vance, face, mix(T.SIT, pose), 0.4); };
const cupBase = v3(1.2, 0.85, 5.8);

window.renderAt = function (t) {
  T.begin(t); hideAll(); end.update(t);
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1];
  let C, lo = { t, grain: 0.03, ca: 0.2 }, shake = null, alarm = 0, safeOpen = 0, cupFall = null;
  const u = clamp((t - sc.start) / (sc.end - sc.start));
  beams.forEach((b, i) => { b.position.set(LX, b.userData.y + Math.sin(t * 1.3 + i) * 0.12, b.userData.z); b.rotation.y = Math.sin(t * 0.7 + i * 2) * 0.12; b.visible = true; });
  cup.position.copy(cupBase); cup.rotation.set(0, 0, 0);
  switch (sc.id) {
    case 1: { directorSeat('stern', { armLx: -0.4, armRx: -0.4 }); lineup.forEach((c, i) => { put(c, -10 + i * 1.3, 3.5, 0.3, 0); act(c, ['smug', 'determined', 'grin', 'smug', 'determined'][i], { armLx: -0.2 }, 0.4); });
      C = { cam: v3(lerp(3, 1, u), lerp(3.4, 2.6, u), lerp(12, 10, u)), look: v3(-5, 1.3, 3), fov: 50, raw: true }; break; }
    case 2: { const c = cands[0], hit = vs('test1') + 2.3, slow = t < hit ? (t - sc.start) * 0.6 : (hit - sc.start) * 0.6, z = lerp(5, -4.3, clamp(slow / ((hit - sc.start) * 0.6)));
      const fallK = clamp((t - hit) / 0.35); put(c, -7, z, Math.PI + (t < hit ? Math.sin(t * 2) * 0.1 : 0), 0); if (t > hit) { c.rotation.x = fallK * 1.45; c.position.z += fallK * 0.8; }
      act(c, t > hit ? 'confused' : 'smug', t < hit ? mix(WALK(t * 0.5), { headY: -0.7 + Math.sin(t * 2.5) * 0.5, headZ: 0.25 }) : { armLz: -0.8, armRz: 0.8 }, 0.3);
      if (t > hit) { stars.visible = true; const h = headP(c); stars.children.forEach((s, i) => { const a = t * 6 + i * 1.26; s.position.set(h.x + Math.cos(a) * 0.4, h.y + 0.25, h.z + Math.sin(a) * 0.4); }); STICK('bonk', 'BONK', hit + 0.05, { color: '#ff5a3a', size: 110 }); shake = v3(Math.sin(t * 60), 0, 0).multiplyScalar(0.03 * (1 - clamp((t - hit) / 0.4))); }
      C = t < hit ? { cam: v3(-5.0, 1.6, z - 3.0), look: v3(-7, 1.6, z), fov: 40, raw: true } : { cam: v3(-4.6, 1.8, -0.5), look: v3(-7, 0.6, -3.8), fov: 46, raw: true }; if (t < hit) lo.blur = 0.4; STICK('slow', 'SLOW-MO 🕶️', vs('test1') + 0.4, { size: 66, color: '#ffffff', y: 360 }); break; }
    case 3: { const c = cands[1], sneeze = vs('test2') + 1.7, z = lerp(0.3, -1.2, clamp((t - sc.start) / 1.6)); put(c, LX - 0.2, z, Math.PI, 0); const caught = clamp((t - sneeze - 0.2) / 0.4);
      act(c, t > sneeze ? 'surprise' : 'determined', t < sneeze ? { bodyX: 0.45, legL: -0.6, legR: 0.3, armLz: -1.2, armRz: 1.2 } : { bodyX: -0.3, headX: -0.4, armLx: -1.4, armRx: -1.4 }, 0.3);
      if (t > sneeze) { STICK('achoo', 'ACHOO!', sneeze, { size: 96, color: '#ffffff' }); alarm = 1; net.visible = true; net.position.set(LX - 0.2, lerp(5, 0.02, E.out(caught)), z); }
      C = { cam: v3(LX + 1.4, 1.4, z - 3.6), look: v3(LX - 0.2, 0.9, z), fov: 44, raw: true }; break; }
    case 4: { const c = cands[2], swing = (t - sc.start) * 3, bounce = vs('test3') + 1.6; put(c, 7, -5.1, Math.PI, 0); const hit = t > bounce;
      act(c, hit ? 'confused' : 'determined', hit ? { armRx: -2.9, armRz: 0.3, headX: 0.3 } : { armRx: -2.4 + Math.abs(Math.sin(swing)) * 1.6, elbowRx: -0.4 }, 0.3);
      holdProp(c, hammer, 'R', v3(0, 0.05, 0), new THREE.Euler(hit ? 2.6 : -Math.abs(Math.sin(swing)) * 1.6, 0, 0)); if (hit) { stars.visible = true; const h = headP(c); stars.children.forEach((s, i) => { const a = t * 6 + i * 1.26; s.position.set(h.x + Math.cos(a) * 0.4, h.y + 0.25, h.z + Math.sin(a) * 0.4); }); STICK('clang', 'CLANG', bounce, { color: '#c8d0e0', size: 100 }); }
      C = { cam: v3(3.2, 1.6, -2.4), look: v3(6.6, 1.2, -5.4), fov: 46, raw: true }; break; }
    case 5: { directorSeat('angry', mix({ armRx: -1.6, armRz: 0.2 }, talkBeats(t, VO.next))); C = cuCam(vance, { dir: 0, d: 3.8, h: 0.5, ly: -0.4 }); shake = v3(Math.sin(t * 45), 0, 0).multiplyScalar(0.012); break; }
    case 6: { directorSeat('bored', { headX: 0.2, armLx: -0.4, armRx: -0.4 }); const mx = lerp(-3, 2, u); put(tilda, mx, 2.6, Math.PI / 2, 0); act(tilda, 'flat', mix(WALK(t, 0.4), { armRx: -0.9, armLx: -0.9, elbowRx: -0.5 }), 0.3); holdProp(tilda, mop, 'R', v3(0.05, -1.2, 0.3));
      C = { cam: v3(-6.5, 1.5, 7.0), look: v3(mx, 0.9, 2.6), fov: 40, raw: true }; break; }
    case 7: { const k = clamp((t - sc.start) / (sc.end - sc.start)); const z = lerp(1.5, -5.6, k); put(tilda, LX - 0.2, z, Math.PI, 0); const duck = Math.max(0, Math.sin(k * Math.PI * 4)); tilda.position.y = -duck * 0.15;
      act(tilda, 'flat', mix(WALK(t, 0.5), { bodyX: duck * 0.6, armRx: -0.9, armLx: -0.9, legL: -duck * 0.6, legR: duck * 0.2 }), 0.3); holdProp(tilda, mop, 'R', v3(0, -1.2, 0.3));
      C = { cam: v3(LX + 3.2, 1.3, z + 3.2), look: v3(LX - 0.2, 0.9, z - 0.4), fov: 44, raw: true }; STICK('flaw', 'FLAWLESS', vs('mopped') + 0.9, { size: 74, color: '#3ad86a' }); break; }
    case 8: { directorSeat('bored', { headX: 0.2 }); const fall = vs('coffee') + 0.4, catchT = fall + 0.55, k = clamp((t - fall) / 0.55);
      put(tilda, 1.6, 5.0, Math.PI / 2, 0); act(tilda, 'flat', mix({ armRx: -0.9, elbowRx: -0.5 }, t > catchT - 0.15 ? { armLx: -1.2, armLz: -0.3 } : {}), 0.3); holdProp(tilda, mop, 'R', v3(0, -1.2, 0.3));
      if (t > fall) { const lh = handPos(tilda, 'L'); cup.position.set(lerp(cupBase.x, lh.x, k), t > catchT ? lh.y + 0.05 : cupBase.y + 0.2 * Math.sin(k * Math.PI) - k * k * (cupBase.y - lh.y), lerp(cupBase.z, lh.z, k)); cup.rotation.z = t > catchT ? 0 : k * 3; }
      C = { cam: v3(5.4, 1.6, 3.0), look: v3(1.5, 0.95, 5.3), fov: 42, raw: true }; if (t > catchT) STICK('catch', '☕ 0 drops spilled', catchT + 0.1, { size: 58, color: '#ffffff', y: 380 }); break; }
    case 9: { const open = vs('safe') + 1.4; safeOpen = clamp((t - open) / 0.8); put(tilda, 6.5, -4.6, Math.PI + 0.15, 0); act(tilda, 'flat', { armRx: -1.6, elbowRx: -0.4 + Math.sin(t * 9) * 0.3, armLx: -0.4 }, 0.3);
      holdProp(tilda, duster, 'R', v3(0, 0.05, 0), new THREE.Euler(-1.2, 0, 0)); sDoor.userData.dial.rotation.y = t * 4; if (t > open) STICK('click', '*click*', open, { size: 70, color: '#ffe03a' });
      C = { cam: v3(4.4, 1.6, -2.0), look: v3(6.8, 1.2, -5.4), fov: 46, raw: true }; break; }
    case 10: { directorSeat('surprise', mix({ armLz: -0.5, armRz: 0.5 }, talkBeats(t, VO.who))); safeOpen = 1; C = cuCam(vance, { dir: 0, d: 3.4, ly: -0.4 }); lo.dofFocus = 1.5; break; }
    case 11: { safeOpen = 1; const turn = E.inOut(clamp((t - sc.start) / 0.8)); put(tilda, 0.4, 4.0, Math.PI * (1 - turn) + 0, 0); act(tilda, 'smug', mix({ armRx: t > vs('retired') + 1.4 ? -1.7 : -0.2, elbowRx: -1.6 }, talkBeats(t, VO.retired)), 0.3);
      tShades.visible = t > vs('retired') + 1.6; directorSeat('surprise', { armLz: -0.5, armRz: 0.5 }); C = cuCam(tilda, { dir: 0, d: 3.6, ly: -0.35 }); lo.dofFocus = 1.4; spot.target.position.copy(tilda.position); break; }
    case 12: { safeOpen = 1; tShades.visible = true; put(tilda, 0.4, 4.0, 0, 0); act(tilda, 'smug', { armRx: -0.3 }, 0.3); directorSeat('surprise', { armLz: -0.5, armRz: 0.5 });
      lineup.forEach((c, i) => { put(c, -4 + i * 1.6, 1.2 - (i % 2) * 0.6, 0.2 * (i - 2), 0); act(c, 'surprise', { armLz: -0.4, armRz: 0.4 }, 0.3); });
      C = { cam: v3(lerp(1, 2.5, u), lerp(2.2, 3.4, u), lerp(10.5, 13, u)), look: v3(0, 1.6, 2.5), fov: 46, raw: true }; break; }
  }
  sDoor.rotation.y = -safeOpen * 1.7; goldL.intensity = safeOpen * 3; alarmL.intensity = alarm * (Math.sin(t * 14) > 0 ? 12 : 2);
  if (cupFall) cup.position.copy(cupFall);
  updateAll(hallLife, t);
  if (!C) C = { cam: v3(0, 3, 12), look: v3(0, 1.5, 0), fov: 50, raw: true };
  if (window.COVER) { hideAll(); safeOpen = 1; tShades.visible = true; put(tilda, 0.4, 4.0, 0, 0); act(tilda, 'smug', { armRx: -0.3 }, 0.1); C = cuCam(tilda, { dir: 0, d: 3.6, ly: -0.35 }); }
  if (window.CAMOVR) C = window.CAMOVR(t, C, v3);
  lens.set(lo); const r = T.finish(t, C, { mood: 'golden', inside: true, night: 0, HL, shake, bloom: 0.35 }); cut.update(t); return r;
};
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;

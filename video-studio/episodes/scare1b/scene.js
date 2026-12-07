// scare1b "Never Count the Scarecrows" — REDO of scare1 (STORY.json + TREATMENT.md). Horror, no blood. Town Wickerby.
// Signature: ONE window frame (Jonah's room) that returns three times, a little closer each time; the reverse = we watch Jonah THROUGH the glass
// from outside (where the scarecrow will stand). Bond: Grandpa's pocket watch + three taps → the taps come back on the glass.
// Skill pass: story-architect/horror-dread (beats), film-director (shots + sound), creature-craft (readable night: moon key, warm practicals, rim,
//   cam fill), acting/body-motion (lookAt, flinch, shiver, bodyLife, talkBeats), hand-props (grip), cinematic-lens (DOF, grain), cuts-and-camera
//   (dips for time jumps, crash zoom, push-ins), interiors (room with a real window opening), mood-skies (dusk / night / grey morning).
const TL = await (await fetch('./timeline.json')).json();
const ST = await (await fetch('./story_times.json')).json();   // written by make_audio.py (taps, lantern out, crash, watch stop)
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { v3, makeSky, contactShadow, treePine, building, canvasTex } from '../../shared/world_kit.js';
import { nightSky, horizonRing } from '../../shared/sky_kit.js';
import { fence, rbox } from '../../shared/prop_kit.js';
import { bed, nightLamp, shelf, rug, woodTex } from '../../shared/interior_kit.js';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { bird } from '../../shared/creature_kit.js';
import { motes, smoke, birds, updateAll } from '../../shared/life_kit.js';
import { rimShade } from '../../shared/light_kit.js';
import { lookAt, flinch, shiver } from '../../shared/acting_kit.js';
import { bodyLife, talkBeats } from '../../shared/body_kit.js';
import { E, clamp, lerp, walk } from '../../shared/motion_kit.js';
import { cuts, crashZoom } from '../../shared/cut_kit.js';
import { addLens } from '../../shared/lens_kit.js';
import { endCard } from '../../shared/comeback_kit.js';
import { grip } from '../../shared/hand_kit.js';
import { scarecrow, cornfield } from '../../shared/scarecrow_kit.js';
import { setupStage, storyTools, roleHL } from '../../shared/story_kit.js';
const VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur; const SCN = id => TL.scenes.find(s => s.id === id); const s = id => SCN(id).start;
const { TAPW, LANTERN_OUT, CRASH, TICKSTOP, TAPS } = ST;
const stage = await setupStage(TL, { far: 4000 }); const { scene, camera } = stage;
const sky = makeSky(0x0c1632, 0x3a4a78, 3000); scene.add(sky); stage.sky = sky;
const duskSky = makeSky(0x2a2a5a, 0xc8806a, 3000); scene.add(duskSky);
const dawnSky = makeSky(0x6a7a96, 0xc8ccd4, 3000); scene.add(dawnSky);
const ns = nightSky({ seed: 21, moonAz: 0.15, moonEl: 0.3, moonSize: 0.9 }); scene.add(ns);
scene.fog = new THREE.Fog(0x4a5a80, 16, 110);
const M = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.9, ...o });
const box = (w, h, d, m, x, y, z, parent = scene) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); b.castShadow = true; b.receiveShadow = true; parent.add(b); return b; };
// ---------- the land ----------
const ground = new THREE.Mesh(new THREE.PlaneGeometry(500, 500), M(0x4a4a32, { roughness: 1 })); ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; ground.userData.noBlock = true; scene.add(ground);
let _rs = 7; const rr = () => ((_rs = (_rs * 16807) % 2147483647) / 2147483647);
const roadTex = canvasTex(256, 256, (c, W, H) => { c.fillStyle = '#6a5a42'; c.fillRect(0, 0, W, H); for (let i = 0; i < 1600; i++) { c.fillStyle = `rgba(${rr() < 0.5 ? '30,22,12' : '160,140,110'},${0.05 + rr() * 0.12})`; c.fillRect(rr() * W, rr() * H, 2 + rr() * 4, 1 + rr() * 3); } });
roadTex.wrapS = roadTex.wrapT = THREE.RepeatWrapping; roadTex.repeat.set(30, 1);
const road = new THREE.Mesh(new THREE.PlaneGeometry(200, 3.2), M(0xffffff, { map: roadTex, roughness: 1 })); road.rotation.x = -Math.PI / 2; road.position.set(0, 0.01, 0); road.userData.noBlock = true; road.name = 'ok:road'; scene.add(road);
const PATHX = -4;
const path = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 14), M(0x6a5a42, { roughness: 1 })); path.rotation.x = -Math.PI / 2; path.position.set(PATHX, 0.012, -8); path.userData.noBlock = true; scene.add(path);
scene.add(cornfield({ x0: -60, x1: 60, z0: -80, z1: -9.6, path: { x: PATHX, w: 0.9 }, clear: [{ x: 16, z: -28.5, r: 3.2 }], seed: 4 }));
scene.add(horizonRing({ center: v3(0, 0, -20), radius: 260, kind: 'forest', color: 0x1a2a2a, fogColor: 0x3a4a6a, seed: 5 }));
for (const [x, z] of [[-26, -70], [-20, -76], [24, -72], [31, -66], [-30, 14], [26, 18], [18, 8], [9, 16]]) { const t = treePine(Math.abs(x * 7 + z), 1.6); t.position.set(x, 0, z); scene.add(t); }
for (const x of [-15, -11, -7, 1, 5, 9, 13]) { const f = fence(3.85); f.position.set(x, 0, -8); scene.add(f); }
{ let sd = 7; const R = () => (sd = (sd * 16807) % 2147483647) / 2147483647; const N = 6000; const im = new THREE.InstancedMesh(new THREE.ConeGeometry(0.022, 0.28, 3), M(0x8a7a4a, { roughness: 1 }), N); const m4 = new THREE.Matrix4(), q = new THREE.Quaternion();
  for (let i = 0; i < N; i++) { const x = (R() - 0.5) * 50, z = -9 + R() * 14; if (Math.abs(z) < 1.8) { im.setMatrixAt(i, new THREE.Matrix4().makeScale(0, 0, 0)); continue; } q.setFromEuler(new THREE.Euler((R() - 0.5) * 0.6, 0, (R() - 0.5) * 0.6)); const k = 0.5 + R() * 0.8; m4.compose(v3(x, 0.14 * k, z), q, v3(k, k, k)); im.setMatrixAt(i, m4); }
  im.userData.noBlock = true; im.name = 'ok:grass'; scene.add(im); }
// ---------- the farmhouse: facade at z = 6 facing the field, Jonah's room behind the window (x -7..0) ----------
const WX0 = -3.9, WX1 = -2.1, WY0 = 0.8, WY1 = 3.2, WZ = 6.0, WCX = (WX0 + WX1) / 2, WCY = (WY0 + WY1) / 2;
const siding = canvasTex(256, 256, (c, W, H) => { c.fillStyle = '#8a6a5a'; c.fillRect(0, 0, W, H); for (let y = 0; y < H; y += 16) { c.fillStyle = 'rgba(0,0,0,0.22)'; c.fillRect(0, y, W, 2); c.fillStyle = 'rgba(255,230,200,0.06)'; c.fillRect(0, y + 2, W, 3); } });
siding.wrapS = siding.wrapT = THREE.RepeatWrapping; siding.repeat.set(4, 3);
const wallM = M(0xffffff, { map: siding }), trimM = M(0xe8e0d0, { roughness: 0.7 }), roofM = M(0x3a2a2a);
const H0 = 4.4;   // ground floor height
box(WX0 + 13, H0, 0.25, wallM, (-13 + WX0) / 2, H0 / 2, WZ); box(-WX1, H0, 0.25, wallM, WX1 / 2, H0 / 2, WZ);
box(WX1 - WX0, WY0, 0.25, wallM, WCX, WY0 / 2, WZ); box(WX1 - WX0, H0 - WY1, 0.25, wallM, WCX, (H0 + WY1) / 2, WZ);
box(13, 3.2, 0.25, wallM, -6.5, H0 + 1.6, WZ); for (const x of [-11, -6.5, -2]) { const w = box(1.2, 1.4, 0.05, M(0xffd090, { emissive: 0xffa040, emissiveIntensity: 0.9 }), x, H0 + 1.6, WZ - 0.14); w.userData.lit = true; box(1.4, 0.12, 0.12, trimM, x, H0 + 0.84, WZ - 0.16); }
{ const roof = new THREE.Mesh(new THREE.CylinderGeometry(4.6, 4.6, 13.6, 3, 1), roofM); roof.rotation.z = Math.PI / 2; roof.rotation.x = Math.PI / 6; roof.scale.set(1, 1, 0.45); roof.position.set(-6.5, H0 + 3.2 + 1.2, 9.5); scene.add(roof); }
box(0.25, H0 + 3.2, 7.5, wallM, -13, (H0 + 3.2) / 2, 9.75); box(0.25, H0 + 3.2, 7.5, wallM, 0, (H0 + 3.2) / 2, 9.75); box(13, H0 + 3.2, 0.25, wallM, -6.5, (H0 + 3.2) / 2, 13.5);
// window trim + one cross bar high up (keeps faces free) + glass
box(WX1 - WX0 + 0.3, 0.14, 0.4, trimM, WCX, WY0 - 0.05, WZ - 0.05); box(WX1 - WX0 + 0.3, 0.14, 0.32, trimM, WCX, WY1 + 0.05, WZ);
box(0.14, WY1 - WY0, 0.32, trimM, WX0 - 0.05, WCY, WZ); box(0.14, WY1 - WY0, 0.32, trimM, WX1 + 0.05, WCY, WZ); box(WX1 - WX0, 0.06, 0.06, trimM, WCX, WY0 + 1.75, WZ);
const glass = new THREE.Mesh(new THREE.PlaneGeometry(WX1 - WX0, WY1 - WY0), new THREE.MeshStandardMaterial({ color: 0x9ab0d0, transparent: true, opacity: 0.1, roughness: 0.05, metalness: 0.3, depthWrite: false }));
glass.position.set(WCX, WCY, WZ); glass.rotation.y = Math.PI; glass.userData.noGuard = true; scene.add(glass);
// the room
const room = new THREE.Group(); scene.add(room);
const wp = canvasTex(256, 256, (c, W, H) => { c.fillStyle = '#5a6a7a'; c.fillRect(0, 0, W, H); for (let x = 0; x < W; x += 32) { c.fillStyle = 'rgba(255,255,255,0.07)'; c.fillRect(x, 0, 10, H); } for (let i = 0; i < 40; i++) { c.fillStyle = 'rgba(255,240,200,0.08)'; c.beginPath(); c.arc((i * 53) % W, (i * 97) % H, 4, 0, 7); c.fill(); } });
wp.wrapS = wp.wrapT = THREE.RepeatWrapping; wp.repeat.set(3, 2);
const wpM = M(0xffffff, { map: wp });
const floor = new THREE.Mesh(new THREE.PlaneGeometry(7, 5.6), M(0xffffff, { map: woodTex(0x6a4a32, 5) })); floor.rotation.x = -Math.PI / 2; floor.position.set(-3.5, 0.02, 8.8); floor.receiveShadow = true; room.add(floor);
box(0.2, H0, 5.6, wpM, -7, H0 / 2, 8.8, room); box(7, H0, 0.2, wpM, -3.5, H0 / 2, 11.6, room); box(7.2, 0.2, 5.8, M(0x3a3a44), -3.5, H0 - 0.1, 8.8, room);
{ const inner = M(0xffffff, { map: wp }); box(WX0 + 7, H0, 0.05, inner, (-7 + WX0) / 2, H0 / 2, WZ + 0.14, room); box(-WX1, H0, 0.05, inner, WX1 / 2, H0 / 2, WZ + 0.14, room); box(WX1 - WX0, WY0, 0.05, inner, WCX, WY0 / 2, WZ + 0.14, room); box(WX1 - WX0, H0 - WY1, 0.05, inner, WCX, (H0 + WY1) / 2, WZ + 0.14, room); box(-0.4, H0, 5.6, wpM, -0.12, H0 / 2, 8.8, room); }
const theBed = bed(0x2e5a4a); theBed.position.set(-6.0, 0, 9.9); theBed.rotation.y = Math.PI / 2; theBed.scale.setScalar(1.15); room.add(theBed);
const shelfR = shelf(); shelfR.position.set(-1.0, 0, 11.2); shelfR.rotation.y = Math.PI; room.add(shelfR);
const rugR = rug(0x5a3a3a); rugR.position.set(-3.4, 0.03, 8.9); room.add(rugR);
const lamp = nightLamp(); lamp.position.set(-6.3, 0, 7.6); room.add(lamp);
const lampLight = new THREE.PointLight(0xffb060, 3, 7, 1.6); lampLight.position.set(-6.2, 1.3, 7.6); scene.add(lampLight);
const moonShaft = new THREE.SpotLight(0xa8c0ff, 0, 18, 0.45, 0.6, 1.2); moonShaft.position.set(WCX - 1.5, 6.5, 0.5); moonShaft.target.position.set(WCX, 0, 9.5); scene.add(moonShaft, moonShaft.target);
// curtains (open = at the sides, closed = over the window)
const curtM = M(0x7a2a2a, { roughness: 1, side: THREE.DoubleSide });
const cg = new THREE.PlaneGeometry(1.15, WY1 - WY0 + 0.7, 8, 1); { const p = cg.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, Math.sin(p.getX(i) * 14) * 0.05); cg.computeVertexNormals(); }
const curtL = new THREE.Mesh(cg, curtM), curtR = new THREE.Mesh(cg, curtM); [curtL, curtR].forEach(c => { c.position.set(0, WCY + 0.2, WZ + 0.3); c.userData.noGuard = true; room.add(c); });
const curtains = open => { curtL.position.x = lerp(WCX - 0.45, WX0 - 0.55, open); curtR.position.x = lerp(WCX + 0.45, WX1 + 0.55, open); };
const rod = box(WX1 - WX0 + 2.6, 0.06, 0.06, M(0x2a2a2a, { metalness: 0.6 }), WCX, WY1 + 0.5, WZ + 0.3, room);
// porch (left half) with Grandpa's rocking chair
const porch = new THREE.Group(); scene.add(porch); { const wood = M(0x6a4a32); box(6.6, 0.35, 2.0, wood, -9.6, 0.17, 5.0, porch); box(6.8, 0.15, 2.3, roofM, -9.6, 3.7, 5.0, porch); for (const px of [-12.6, -6.6]) box(0.18, 3.4, 0.18, wood, px, 1.9, 4.1, porch);
  box(1.3, 0.18, 0.5, wood, -8.6, 0.09, 3.75, porch); box(1.2, 2.6, 0.08, M(0x4a2a1a), -8.6, 1.65, WZ - 0.15, porch); }
const porchLamp = new THREE.PointLight(0xffb060, 10, 12, 1.6); porchLamp.position.set(-8.6, 3.2, 4.6); scene.add(porchLamp);
const loader = new GLTFLoader(); const rocker = (await loader.loadAsync('../rain1/models/rocker.glb')).scene; rocker.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
rocker.scale.setScalar(1.25); rocker.position.set(-11.0, 0.35, 5.0); rocker.rotation.y = Math.PI; scene.add(rocker);
// the neighbour farm across the road (seen from the porch)
const pellHouse = building({ w: 7, h: 4.6, d: 6, wallColor: 0x5a6a6a, roofColor: 0x2a2a30, wall: 'siding', windowRows: 1, windowCols: 2, lit: 0.8, doorSide: 1, chimney: true, seed: 81 }); pellHouse.position.set(16, 0, 9); pellHouse.rotation.y = Math.PI - 0.3; scene.add(pellHouse);
const flock = birds(5, v3(-3, 16, -30), 10, 6, 0x1a1a22); scene.add(flock);
const chim = [smoke(v3(-11.5, 9.5, 11), { height: 5 }), smoke(v3(17.5, 6.0, 10.5), { height: 4 })]; chim.forEach(c => scene.add(c));
const dawnFill = new THREE.HemisphereLight(0xdfe6f0, 0x6a6458, 0); scene.add(dawnFill);
const duskKey = new THREE.DirectionalLight(0xffa860, 0); duskKey.position.set(30, 12, -20); scene.add(duskKey);
// ---------- scarecrows (in the window's view cone) ----------
const addScarf = (sc, color = 0xe8b828) => { const m = M(color, { roughness: 1 }); const r = new THREE.Mesh(new THREE.TorusGeometry(0.24, 0.085, 8, 18), m); r.rotation.x = Math.PI / 2; r.position.y = 2.5; sc.add(r);
  const tail = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.75, 0.05), m); tail.position.set(0.14, 2.12, 0.24); tail.rotation.z = 0.12; sc.add(tail); sc.userData.scarfTail = tail; return sc; };
const SPOT = [[-6.5, -19], [-4.6, -13.5], [-2.9, -23], [-1.2, -16], [0.6, -20.5], [2.3, -25]];
const SC = SPOT.map(([x, z], i) => { const c = scarecrow({ seed: i + 1, hat: i % 3 === 2 ? 'none' : 'straw', eyes: i === 2 ? 'x' : 'button', tilt: [0.25, -0.15, 0.4, -0.3, 0.1, -0.45][i] }); c.position.set(x, 0, z); c.rotation.y = Math.atan2(WCX - x, WZ - z) * 0.4; return c; });
const S7 = addScarf(scarecrow({ seed: 9, hat: 'none', shirt: 0x4a4a5a, tilt: 0.3 }));   // Grandpa: the yellow scarf
const JS = scarecrow({ seed: 12, hat: 'none', coat: 0x2e5a4a, pants: 0x3a3a4a, beanie: 0xc8302a, tilt: -0.2 }); JS.scale.setScalar(0.72);   // Jonah, small
const HOOK = scarecrow({ seed: 14, hat: 'straw', tilt: 0.12, eyes: 'button' }); HOOK.position.set(16, 0, -29.6);
const S7FENCE = v3(-2.4, 0, -7.0);
const ALLSC = [...SC, S7, JS, HOOK]; ALLSC.forEach(c => { scene.add(c); rimShade(c); });
const crow = bird({ kind: 'crow' }); scene.add(crow); rimShade(crow);
const fog = motes(500, { x0: -18, x1: 14, y0: 0.1, y1: 2.6, z0: -24, z1: 5 }, 0xc8d4ff, 0.1, 8); scene.add(fog);
// ---------- cast ----------
const mk = (name, o) => { const a = makeBlockAvatar({ shoes: 0x2a2a2a, elbows: true, ...o }); a.name = name; a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x * 0.5)); scene.add(a); rimShade(a); return a; };
const jonah = mk('Jonah', { seed: 201, scale: 0.29, skin: 0xf2d4bc, shirt: 'puffer', color: 0x2e5a4a, sleeve: 0x2e5a4a, pants: 0x3a3a4a, hat: 'beanie', hatColor: 0xc8302a, face: { freckles: true } });
const mom = mk('Mom', { seed: 202, scale: 0.41, skin: 0xf2d4bc, shirt: 'coat', color: 0x5a4a6a, sleeve: 0x5a4a6a, pants: 0x2a2a34, hair: { style: 'long', color: 0x6a3a22 }, face: { lashes: true } });
const gpa = mk('Grandpa', { seed: 203, scale: 0.42, skin: 0xe8c4a8, shirt: 'coat', color: 0x6a5a48, sleeve: 0x6a5a48, pants: 0x3a3a3a, scarf: 0xe8b828, hair: { style: 'slick', color: 0xa8a8a8 }, face: { beard: 0x9a9a9a } });
const CAST = [jonah, mom, gpa];
// ---------- props ----------
function makeWatch() { const g = new THREE.Group(); const gold = M(0xd8a83a, { metalness: 0.85, roughness: 0.3 });
  const cs = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.5, 0.14, 40), gold); g.add(cs);
  const face = new THREE.Mesh(new THREE.CircleGeometry(0.44, 40), new THREE.MeshStandardMaterial({ map: canvasTex(256, 256, (c, W, H) => { c.fillStyle = '#f4ecd8'; c.fillRect(0, 0, W, H); c.strokeStyle = '#2a2018'; c.fillStyle = '#2a2018';
    for (let i = 0; i < 60; i++) { const a = i / 60 * Math.PI * 2, r0 = i % 5 ? 112 : 100; c.lineWidth = i % 5 ? 2 : 5; c.beginPath(); c.moveTo(128 + Math.sin(a) * r0, 128 - Math.cos(a) * r0); c.lineTo(128 + Math.sin(a) * 120, 128 - Math.cos(a) * 120); c.stroke(); }
    c.font = 'bold 30px serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; for (let h = 1; h <= 12; h++) { const a = h / 12 * Math.PI * 2; c.fillText(String(h), 128 + Math.sin(a) * 80, 128 - Math.cos(a) * 80); } }), roughness: 0.5 }));
  face.rotation.x = -Math.PI / 2; face.position.y = 0.075; g.add(face);
  const hand = (len, w, color) => { const p = new THREE.Group(); const b = new THREE.Mesh(new THREE.BoxGeometry(w, 0.012, len), M(color, { metalness: 0.4 })); b.position.z = -len / 2 + 0.04; p.add(b); p.position.y = 0.085; g.add(p); return p; };
  g.userData.hr = hand(0.24, 0.035, 0x1a1410); g.userData.mn = hand(0.36, 0.025, 0x1a1410); g.userData.sec = hand(0.4, 0.012, 0xc8302a); g.userData.hr.rotation.y = -1.9; g.userData.mn.rotation.y = 0.6;
  const crown = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.07, 0.12, 12), gold); crown.position.z = -0.56; crown.rotation.x = Math.PI / 2; g.add(crown);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(0.1, 0.025, 8, 16), gold); ring.position.z = -0.68; ring.rotation.x = Math.PI / 2; g.add(ring);
  for (let i = 0; i < 9; i++) { const l = new THREE.Mesh(new THREE.TorusGeometry(0.05, 0.014, 6, 10), gold); l.position.set(0.12 + i * 0.06, -0.02, -0.75 - i * 0.03); l.rotation.set(Math.PI / 2, i % 2 ? Math.PI / 2 : 0, 0); g.add(l); }
  return g; }
const watchSec = (w, t) => { const tt = Math.min(t, TICKSTOP); w.userData.sec.rotation.y = -Math.floor(tt) / 60 * Math.PI * 2 - 1.2; };
// hand props are built in REAL metres (hand_kit scales them to the character): a pocket watch is ~10 cm wide
const watchSmall = new THREE.Group(); const watchIn = makeWatch(); watchIn.scale.setScalar(0.1); watchIn.rotation.x = -0.5; watchSmall.add(watchIn); scene.add(watchSmall);
// INSERT STAGE (a real film trick): a big palm with the watch, far away from the set, own light
const INS = v3(80, 0, 80); const ins = new THREE.Group(); ins.position.copy(INS); scene.add(ins);
const palm = new THREE.Group(); ins.add(palm); { const sk = M(0xf2d4bc, { roughness: 0.75 }); box(1.6, 0.35, 1.9, sk, 0, 1.0, 0, palm); for (let i = 0; i < 4; i++) box(0.34, 0.3, 1.0, sk, -0.6 + i * 0.4, 1.02, -1.35, palm); box(0.38, 0.3, 0.9, sk, 1.05, 1.02, 0.2, palm).rotation.y = -0.5;
  const sleeve = box(1.9, 0.9, 1.4, M(0x2e5a4a), 0, 0.95, 1.55, palm); sleeve.name = 'sleeve'; }
const bigWatch = makeWatch(); bigWatch.scale.setScalar(1.2); bigWatch.position.set(0, 1.27, -0.15); ins.add(bigWatch);
const finger = new THREE.Group(); ins.add(finger); box(0.24, 0.22, 0.75, M(0xe8c4a8, { roughness: 0.75 }), 0, 0, 0, finger); box(0.16, 0.04, 0.16, M(0xf4dcd0), 0, 0.12, -0.28, finger); box(0.42, 0.42, 0.9, M(0x6a5a48), 0, 0.04, 0.8, finger);
const insBack = new THREE.Mesh(new THREE.PlaneGeometry(14, 14), M(0x1a2a24, { roughness: 1 })); insBack.rotation.x = -Math.PI / 2; insBack.position.y = 0.5; ins.add(insBack);
const insLight = new THREE.PointLight(0xffc888, 0, 9, 1.4); insLight.position.set(1.5, 4.5, 1.5); ins.add(insLight);
const insRim = new THREE.PointLight(0xa8c0ff, 0, 9, 1.4); insRim.position.set(-2.5, 3, -3); ins.add(insRim);
const strawGrow = (n, seed) => { const g = new THREE.Group(); const m = M(0xd8b45a, { roughness: 1 }); let sd = seed; const R = () => (sd = (sd * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < n; i++) { const c = new THREE.Mesh(new THREE.ConeGeometry(0.02, 1, 4), m); c.position.y = 0.5; const p = new THREE.Group(); p.add(c); p.rotation.set((R() - 0.5) * 1.4, R() * 6.28, (R() - 0.5) * 1.4); p.userData.len = 0.5 + R() * 0.6; g.add(p); }
  g.userData.grow = k => g.children.forEach(p => p.scale.set(1, Math.max(0.001, k * p.userData.len), 1)); return g; };
const insStraw = strawGrow(26, 5); insStraw.position.set(0, 1.0, 0.9); insStraw.scale.setScalar(2.2); ins.add(insStraw);
const handStraw = new THREE.Group(); const handStrawIn = strawGrow(16, 9); handStrawIn.scale.setScalar(0.8); handStraw.add(handStrawIn); scene.add(handStraw);
// the straw hand at the window (climax) — outside the glass
const strawHand = new THREE.Group(); { const sl = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.12, 0.8, 10), M(0x3a3a4a, { roughness: 1 })); sl.rotation.x = Math.PI / 2 - 0.5; sl.position.set(0, -0.2, 0.42); strawHand.add(sl);
  const fingers = strawGrow(22, 3); fingers.rotation.x = -Math.PI / 2 + 0.3; fingers.scale.setScalar(0.65); fingers.userData.grow(1); strawHand.add(fingers);
  const rope = new THREE.Mesh(new THREE.TorusGeometry(0.11, 0.02, 5, 12), M(0xa88a5a)); rope.position.set(0, -0.08, 0.2); rope.rotation.x = 0.4; strawHand.add(rope); }
scene.add(strawHand);
const lanternG = new THREE.Group(); { const gl = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.1, 8), M(0xffd080, { emissive: 0xffa040, emissiveIntensity: 3 })); gl.position.y = -0.07; lanternG.add(gl); }
scene.add(lanternG); const lanternLight = new THREE.PointLight(0xffa040, 0, 9, 1.6); scene.add(lanternLight);
const knife = new THREE.Mesh(new THREE.BoxGeometry(0.02, 0.22, 0.05), M(0xc8c8d0, { metalness: 0.8, roughness: 0.3 })); scene.add(knife);
const stick = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.03, 0.35, 6), M(0xc8a070)); scene.add(stick);
const phone = new THREE.Mesh(new THREE.BoxGeometry(0.09, 0.17, 0.015), M(0x1a1a1a, { metalness: 0.4 })); scene.add(phone);
const lensFx = addLens(stage);
const end = endCard({ t0: vs('you') + 1.2, teaser: 'Comment the number you counted 👇', cta: 'FOLLOW', share: 'Send this to someone who counts everything' });
const T = storyTools(stage, TL, { J: [jonah], R: [mom], A: [gpa] }); const { put, act, headP } = T;
const HL = roleHL({ gold: /grandpa|jonah/i, key: /scarecrow|count|watch|brave/i, red: /never|seven|eight|already|six/i });
const CUTS = [['dip', s(4) - 0.15, { half: 0.35 }], ['dip', s(5) - 0.15, { half: 0.3 }], ['dip', s(6) - 0.15, { half: 0.3 }], ['zoomBlur', CRASH], ['dip', s(11) - 0.2, { half: 0.45 }]];
const cut = cuts(stage.renderer.domElement, CUTS);
// ---------- helpers ----------
const mix = (...ps) => ps.reduce((a, p) => { for (const k in p) a[k] = (a[k] || 0) + (p[k] || 0); return a; }, {});
const scHead = sc => sc.localToWorld(v3(0, 2.87, 0));
const cuCam = (av, o = {}) => { const h = headP(av), k = av.scale.x / 0.4, yaw = av.rotation.y + (o.dir ?? 0), d = (o.d ?? 4.6) * k; return { cam: h.clone().add(v3(Math.sin(yaw) * d, (o.h ?? 0.15) * k, Math.cos(yaw) * d)), look: h.clone().add(v3(0, (o.ly ?? -0.45) * k, 0)), fov: o.fov ?? 36, raw: true }; };
const scCam = (sc, o = {}) => { const h = scHead(sc), yaw = sc.rotation.y + (o.dir ?? 0), d = o.d ?? 2.4; return { cam: h.clone().add(v3(Math.sin(yaw) * d, o.h ?? 0.0, Math.cos(yaw) * d)), look: h.clone().add(v3(0, o.ly ?? -0.1, 0)), fov: o.fov ?? 38, raw: true }; };
const NUM = (id, text, sc, t0, o = {}) => T.S(id, text, scHead(sc).add(v3(0, 1.0, 0)), t0, { size: (o.size ?? 70) * 1.4, color: o.color ?? '#ffffff', dur: o.dur ?? 9, rot: 0, anim: 'auto' });
const POV = (k = 0) => ({ cam: v3(WCX + 0.15, 1.95, lerp(10.4, 8.2, k)), look: v3(WCX - 0.2, 1.75, -16), fov: 46, raw: true });   // THE window frame
const JWIN = v3(WCX - 0.55, 0, WZ + 0.75);   // Jonah at the window (left side, the field stays free)
const throughGlass = (o = {}) => { const h = headP(jonah); return { cam: v3(h.x + (o.x ?? 0.15), h.y + (o.h ?? 0.08), WZ - (o.d ?? 2.6)), look: h.clone().add(v3(0, o.ly ?? -0.12, 0)), fov: o.fov ?? 34, raw: true }; };   // we watch him from outside
const insertCam = (k = 0, o = {}) => ({ cam: INS.clone().add(v3(o.x ?? 0.4, lerp(4.2, 3.4, k), lerp(1.6, 1.1, k))), look: INS.clone().add(v3(0, 1.2, -0.2)), fov: 40, raw: true });
const hideAll = () => { CAST.forEach(a => { a.visible = false; }); [S7, JS, crow, watchSmall, strawHand, lanternG, knife, stick, phone, handStraw].forEach(o => o.visible = false); SC.forEach(c => c.visible = true); HOOK.visible = false;
  lanternLight.intensity = 0; insLight.intensity = 0; insRim.intensity = 0; insStraw.userData.grow(0); finger.visible = false; jonah.traverse(o => { if (o.userData._wasHidden) { o.visible = true; o.userData._wasHidden = false; } }); };
watchSec(bigWatch, 0);

window.renderAt = function (t) {
  T.begin(t); hideAll(); end.update(t);
  const sc = TL.scenes.find(x => t >= x.start && t < x.end) || TL.scenes[TL.scenes.length - 1];
  let hookLift = false, ins0 = false, C, mood = 'night', night = 1, lo = { t, grain: 0.05, ca: 0.3 }, sky0 = 'night', inside = false, curtOpen = 1, lamp0 = 0;
  const S7at = (p, ry) => { S7.visible = true; S7.position.copy(p); S7.rotation.y = ry; };
  switch (sc.id) {
    case 1: { // HOOK — low in a corn row, a scarecrow against the night sky; its head turns to us in the first second
      HOOK.visible = true; const u = clamp((t - 0.45) / 0.9); HOOK.userData.update(t, camera.position.clone(), E.inOut(u)); HOOK.userData.U.head.rotation.y += (1 - E.inOut(u)) * -1.0;
      T.S('hook', 'NEVER COUNT THEM.', null, -0.1, { x: 540, y: 330, size: 96, color: '#ffffff', dur: 4.8, rot: 0, anim: 'none' });
      const h = scHead(HOOK), pu = E.out(clamp(t / 1.5)) * 0.75 + E.inOut(clamp(t / 5)) * 0.25; C = { cam: h.clone().add(v3(lerp(-0.9, -0.5, pu), lerp(1.9, -1.45, pu), lerp(3.0, 2.6, pu))), look: h.clone().add(v3(0, lerp(-0.6, 0.15, pu), 0)), fov: 44, raw: true }; lo.focusOn = h; hookLift = true;
      break; }
    case 2: case 3: { // DUSK on the porch: Grandpa whittles in his rocking chair, Jonah on the steps
      mood = 'whisper'; night = 0; sky0 = 'dusk';
      const seat = 0.35 + 0.86 * 1.25 / 1.1; put(gpa, -11.0, 5.05, Math.PI, T.sitY(gpa, seat)); rocker.rotation.x = Math.sin(t * 1.1) * 0.035; gpa.rotation.x = rocker.rotation.x;
      put(jonah, -8.6, 3.7, Math.PI + 0.9, T.sitY(jonah, 0.36)); const jl = headP(gpa);
      const knifeOn = sc.id === 2; const whittle = t < vs('because') - 0.9; const holdOut = sc.id === 3 && t > vs('hey') + 0.3;
      const gp = sc.id === 2 ? mix(T.SIT, whittle ? { armRx: -0.95 + Math.sin(t * 6.6) * 0.12, elbowRx: -1.1, armLx: -0.9, elbowLx: -1.15, headX: 0.32 } : { armRx: -0.8, elbowRx: -1.1, armLx: -0.85, elbowLx: -1.15, headX: t < vs('because') - 0.2 ? 0.1 : 0 })
        : mix(T.SIT, holdOut ? { armRx: -1.25, elbowRx: -0.35, armRz: 0.25 } : { armRx: -0.5, elbowRx: -0.9 });
      act(gpa, sc.id === 3 ? 'beam' : (t > vs('because') - 0.9 ? 'flat' : 'beam'), mix(bodyLife(t, 203, { calm: 1 }), gp, lookAt(gpa, headP(jonah)), talkBeats(t, sc.id === 2 ? (t < vs('was') ? VO.because : VO.was) : (t < vs('ticks') ? VO.hey : t < vs('brave') ? VO.ticks : VO.brave))), 0.35);
      const jFace = sc.id === 3 && t > TAPW[2] - 0.2 ? 'beam' : (sc.id === 2 && t > vs('was') ? 'worried' : 'worried');
      act(jonah, jFace, mix(bodyLife(t, 201, { calm: 1 }), T.SIT, talkBeats(t, VO.why), lookAt(jonah, jl), sc.id === 3 && t > TAPW[2] ? { armLx: -0.8, elbowLx: -1.2 } : {}), 0.4);
      if (knifeOn) { knife.visible = stick.visible = true; grip(gpa, knife, { hand: 'R', kind: 'fist', size: 1.0 }); grip(gpa, stick, { hand: 'L', kind: 'fist', size: 1.0 }); }
      else if (t < vs('hey') + 1.4) { watchSmall.visible = true; grip(gpa, watchSmall, { hand: 'R', kind: 'palm', size: 1.0 }); }
      else if (t > TAPW[2] + 0.4) { watchSmall.visible = true; grip(jonah, watchSmall, { hand: 'L', kind: 'palm', size: 1.0 }); }
      watchSec(watchIn, t); watchSec(bigWatch, t);
      if (sc.id === 2) {
        if (t < vs('why') - 0.1) { const u = E.inOut(clamp((t - sc.start) / 1.2)); C = { cam: v3(lerp(-5.0, -6.4, u), lerp(4.6, 2.4, u), lerp(-1.6, 0.3, u)), look: v3(-9.8, 1.4, 4.8), fov: 46, raw: true }; }
        else if (t < ve('why') + 0.5) { C = cuCam(jonah, { dir: 0.1, d: 4.4, ly: -0.4 }); lo.focusOn = headP(jonah); }
        else { const u = E.inOut(clamp((t - ve('why') - 0.5) / 7)); C = cuCam(gpa, { dir: -0.2, d: lerp(5.4, 4.2, u) }); lo.focusOn = headP(gpa); }
      } else {
        if (t < vs('hey') + 1.6) { C = { cam: v3(-13.6, 1.8, -2.6), look: v3(-9.85, 1.2, 4.4), fov: 46, raw: true }; lo.focusOn = headP(gpa); }
        else if (t < ve('ticks') + 0.1) { C = cuCam(gpa, { dir: -0.25, d: 4.4 }); lo.focusOn = headP(gpa); }
        else if (t < TAPW[2] + 0.7) { // INSERT: the watch on Jonah's palm, Grandpa's finger taps three times
          insLight.intensity = 3; insRim.intensity = 2; finger.visible = true; ins0 = true; const tp = TAPW.reduce((a, x) => a + Math.exp(-Math.max(0, t - x) * 14) * (t > x - 0.12 ? 1 : 0) * clamp((t - x + 0.12) / 0.12), 0);
          finger.position.set(0.42, 1.9 - Math.min(1, tp) * 0.36, -0.05); finger.rotation.set(0.75, 0.9, 0, 'YXZ'); const u = clamp((t - ve('ticks')) / (TAPW[2] + 0.7 - ve('ticks')));
          C = insertCam(u); lo.focusOn = INS.clone().add(v3(0, 1.3, -0.15)); mood = 'whisper'; night = 1;
        } else { C = cuCam(jonah, { dir: 0.15, d: 4.0 }); lo.focusOn = headP(jonah); }
      }
      break; }
    case 4: { // NIGHT. A door creaks. Jonah on his bed → the window: Grandpa's lantern walks into the corn → "Grandpa?" → the lantern goes out
      inside = true; lamp0 = 1; const tw = s(4) + 1.9;
      const lu = clamp((t - (s(4) + 1.0)) / (LANTERN_OUT - s(4) - 1.0));
      const lp = lu < 0.35 ? v3(lerp(-8.6, PATHX, lu / 0.35), 0, lerp(3.2, -6.5, lu / 0.35)) : v3(PATHX, 0, lerp(-6.5, -14.5, (lu - 0.35) / 0.65));
      if (t < LANTERN_OUT) { put(gpa, lp.x, lp.z, lu < 0.35 ? Math.atan2(PATHX + 8.6, -9.7) : Math.PI); act(gpa, 'flat', walk(lu * 18, 1.3, 0.8), 0.4); grip(gpa, lanternG, { hand: 'L', kind: 'hang', size: 1.2 }); lanternG.visible = true; lanternG.updateMatrixWorld(true); lanternLight.position.setFromMatrixPosition(lanternG.matrixWorld); lanternLight.intensity = 4.5; }
      if (t < tw) { put(jonah, -6.0, 9.6, Math.PI / 2, T.sitY(jonah, 0.95)); act(jonah, 'worried', mix(T.SIT, bodyLife(t, 201, { calm: 1 }), lookAt(jonah, t > s(4) + 0.6 ? v3(WCX, 1.7, WZ) : v3(-3, 1.2, 12))), 0.3);
        C = { cam: v3(-2.6, 1.45, 8.3), look: v3(-5.8, 1.0, 9.7), fov: 42, raw: true }; lo.focusOn = headP(jonah); }
      else { put(jonah, JWIN.x, JWIN.z, Math.PI); act(jonah, 'worried', mix(bodyLife(t, 201, { calm: 1 }), lookAt(jonah, lanternG.visible ? lanternLight.position.clone() : v3(PATHX, 1.4, -14.5)), { armLx: -0.4, elbowLx: -1.6 }), 0.3);
        if (t > vs('grandpa') - 0.25 && t < LANTERN_OUT - 0.5) { C = throughGlass(); lo.focusOn = headP(jonah); }
        else { C = POV(0); lo.focusOn = v3(PATHX, 1.4, -12); } }
      break; }
    case 5: { // GREY MORNING: Mom on the porch with the phone (L-cut) → Jonah at the window with the watch: "Then I have to count them."
      mood = 'whisper'; night = 0; sky0 = 'dawn';
      if (t < ve('turnup') - 0.15) { put(mom, -9.2, 4.9, Math.PI + 0.2, 0.35); act(mom, 'sad', mix(bodyLife(t, 202, { calm: 1 }), talkBeats(t, VO.turnup), lookAt(mom, v3(-3, 1.4, -2)), { armRx: -0.9, elbowRx: -1.3 }), 0.3); phone.visible = true; grip(mom, phone, { hand: 'R', kind: 'palm', size: 1.0 });
        C = { cam: v3(-8.0, 1.85, 1.3), look: headP(mom).add(v3(0, -0.45, 0)), fov: 40, raw: true }; lo.focusOn = headP(mom); }
      else { inside = true; put(jonah, JWIN.x, JWIN.z, Math.PI); watchSmall.visible = true; grip(jonah, watchSmall, { hand: 'L', kind: 'palm', size: 1.0 }); watchSec(watchIn, t);
        act(jonah, 'stern', mix(bodyLife(t, 201, { calm: 1 }), talkBeats(t, VO.then), lookAt(jonah, v3(-2, 2.6, -16)), { armLx: -0.9, elbowLx: -1.3 }), 0.3);
        const u = E.inOut(clamp((t - ve('turnup')) / 3.5)); C = throughGlass({ d: lerp(3.0, 2.3, u) }); lo.focusOn = headP(jonah); }
      break; }
    case 6: { // NIGHT 2 — THE WINDOW (second time, a little closer): he counts, numbers pop over the heads
      inside = true; lamp0 = 0.5; put(jonah, JWIN.x, JWIN.z, Math.PI); watchSmall.visible = true; grip(jonah, watchSmall, { hand: 'L', kind: 'palm', size: 1.0 }); watchSec(watchIn, t);
      act(jonah, 'worried', mix(bodyLife(t, 201, { calm: 1 }), lookAt(jonah, scHead(SC[3])), { armLx: -0.9, elbowLx: -1.3, armRx: -0.6, elbowRx: -1.6 }), 0.3);
      const ord = [1, 3, 0, 4, 2, 5]; ord.forEach((ci, i) => NUM('n' + i, String(i + 1), SC[ci], vs('n' + (i + 1)), { size: 64 }));
      C = POV(0.25 + 0.15 * E.inOut(clamp((t - s(6)) / 8))); lo.focusOn = scHead(SC[3]);
      break; }
    case 7: { // VALLEY — "Six. Just six." He closes the curtains, sits on the bed, breathes out
      inside = true; lamp0 = 0.5; const close = clamp((t - ve('just') - 0.6) / 0.9); curtOpen = 1 - E.inOut(close);
      if (t < ve('just') + 0.5) { put(jonah, JWIN.x, JWIN.z, Math.PI); act(jonah, 'sad', mix(bodyLife(t, 201, { calm: 1 }), talkBeats(t, VO.just), lookAt(jonah, scHead(SC[3]))), 0.3); C = throughGlass({ d: 2.4 }); lo.focusOn = headP(jonah); }
      else if (t < ve('just') + 1.8) { put(jonah, JWIN.x + 0.2, JWIN.z + 0.1, Math.PI); act(jonah, 'flat', mix(bodyLife(t, 201, { calm: 1 }), { armRx: -2.4, elbowRx: -0.3, armLx: -2.4, elbowLx: -0.3 }), 0.3); C = { cam: v3(-0.9, 1.7, 10.6), look: v3(WCX - 0.3, 1.6, 6.3), fov: 44, raw: true }; }
      else { put(jonah, -6.0, 9.6, Math.PI / 2, T.sitY(jonah, 0.95)); act(jonah, 'sad', mix(T.SIT, bodyLife(t, 201, { calm: 1 }), { headX: 0.25, bodyX: 0.12 }), 0.3); C = { cam: v3(-2.4, 1.5, 9.2), look: v3(-5.8, 1.05, 9.7), fov: 40, raw: true }; lo.focusOn = headP(jonah); }
      break; }
    case 8: { // the watch ticks LOUDER — he peeks again: THE WINDOW (third time, closest) — "That's... seven." → crash zoom: Grandpa's yellow scarf at the fence
      inside = true; lamp0 = 0.5; S7at(S7FENCE, Math.atan2(WCX - S7FENCE.x, WZ - S7FENCE.z));
      const peek = vs('seven') - 1.4; curtOpen = t < peek ? 0 : 0.8 * E.inOut(clamp((t - peek) / 0.7));
      if (t < s(8) + 2.2) { insLight.intensity = 2.5; insRim.intensity = 2; ins0 = true; watchSec(bigWatch, t); const k = Math.sin(t * Math.PI * 2) * 0.01; C = insertCam(0.6 + (t - s(8)) * 0.15); C.cam.add(v3(k, 0, 0)); lo.focusOn = INS.clone().add(v3(0, 1.3, -0.15)); mood = 'whisper'; }
      else if (t < peek) { put(jonah, -6.0, 9.6, Math.PI / 2, T.sitY(jonah, 0.95)); act(jonah, 'scared', mix(T.SIT, bodyLife(t, 201, { calm: 1 }), lookAt(jonah, v3(WCX, 1.8, WZ + 0.3))), 0.3); const u = E.inOut(clamp((t - s(8) - 2.2) / 2.5)); C = { cam: v3(lerp(-3.4, -3.9, u), 1.3, lerp(9.4, 9.6, u)), look: headP(jonah), fov: 34, raw: true }; lo.focusOn = headP(jonah); }
      else if (t < CRASH) { put(jonah, JWIN.x + 0.15, JWIN.z, Math.PI); act(jonah, 'scared', mix(bodyLife(t, 201, { calm: 1 }), lookAt(jonah, scHead(S7)), { armRx: -2.0, elbowRx: -0.6 }), 0.3); C = POV(0.75); lo.focusOn = scHead(S7);
        if (t > vs('seven') + 0.4) NUM('n7', '7', S7, vs('seven') + 0.4, { color: '#ff4a3a', size: 96 }); }
      else { C = crashZoom(scCam(S7, { dir: 0, d: 2.6, h: 0.05, ly: -0.25, fov: 40 }), t, CRASH, 0.28); lo.focusOn = scHead(S7); }
      break; }
    case 9: { // CLIMAX — the watch stops, the crickets stop: SILENCE. Tap. Tap. Tap. A straw hand on the glass. The scarf. "Don't... count... me."
      inside = true; lamp0 = 0.3; curtOpen = 0.85; const atWin = v3(WCX + 0.35, 0, WZ - 1.15); S7at(atWin, 0); S7.scale.setScalar(0.92);
      put(jonah, JWIN.x + 0.15, JWIN.z, Math.PI);
      const scared = t > TAPS[0]; act(jonah, scared ? 'scared' : 'worried', mix(bodyLife(t, 201, { calm: 1 }), scared ? mix(flinch(t, TAPS[0] + 0.05), flinch(t, TAPS[2] + 0.05, 0.7), shiver(t, 0.5)) : {}, lookAt(jonah, t > TAPS[0] ? v3(WCX + 0.3, 2.2, WZ) : scHead(S7))), 0.3);
      // the hand: taps the glass, then lies flat on it and slides down
      strawHand.visible = t > TAPS[0] - 0.5; const tp = TAPS.reduce((a, x) => a + Math.max(0, 1 - Math.abs(t - x) / 0.09), 0);
      const slide = clamp((t - vs('dont')) / 3.2); strawHand.position.set(WCX + 0.35, 2.45 - E.inOut(slide) * 0.6, WZ - 0.25 + Math.min(1, tp) * 0.14 - (t > vs('dont') ? -0.1 : 0)); strawHand.rotation.set(0.1, Math.PI, 0.1);
      if (t < TAPS[0] - 0.15) { const u = E.inOut(clamp((t - s(9)) / 2.5)); C = throughGlass({ d: lerp(2.6, 2.1, u) }); lo.focusOn = headP(jonah); jonah.visible = true; S7.visible = false; strawHand.visible = false; }
      else if (t < TAPS[2] + 0.55) { C = { cam: v3(WCX - 0.15, 1.95, 8.3), look: v3(WCX + 0.2, 2.25, WZ), fov: 40, raw: true }; lo.focusOn = v3(WCX + 0.35, 2.4, WZ - 0.25); S7.visible = false; }
      else if (t < vs('dont') - 0.15) { C = throughGlass({ d: 1.9, x: 0.35 }); lo.focusOn = headP(jonah); S7.visible = false; strawHand.visible = false; }
      else if (t < ve('me') + 0.5) { const u = E.inOut(clamp((t - vs('dont')) / 3.4)); C = { cam: v3(WCX - 0.1, 1.95, lerp(8.6, 7.6, u)), look: v3(WCX + 0.25, 2.25, WZ - 0.8), fov: 42, raw: true }; lo.focusOn = scHead(S7); }
      else { const u = E.inOut(clamp((t - ve('me') - 0.5) / 2)); C = throughGlass({ d: lerp(2.2, 1.7, u), x: 0.35 }); lo.focusOn = headP(jonah); S7.visible = false; strawHand.visible = false; }
      break; }
    case 10: { // TWIST — he looks down: straw grows out of his sleeve; the watch has stopped. "I already did."
      inside = true; lamp0 = 0.3; curtOpen = 0.85; put(jonah, JWIN.x + 0.15, JWIN.z, Math.PI); const g = clamp((t - s(10) - 1.2) / 1.8);
      act(jonah, 'scared', mix(bodyLife(t, 201, { calm: 1 }), shiver(t, 0.4), { headX: 0.45 * E.inOut(clamp((t - s(10)) / 0.8)), armRx: -1.0, elbowRx: -0.9, armLx: -1.0, elbowLx: -0.9 }), 0.3);
      handStraw.visible = true; handStrawIn.userData.grow(E.out(g)); grip(jonah, handStraw, { hand: 'R', kind: 'fist', size: 1.0 }); watchSmall.visible = true; grip(jonah, watchSmall, { hand: 'L', kind: 'palm', size: 1.0 }); watchSec(watchIn, t);
      if (t < s(10) + 1.4) { C = throughGlass({ d: 2.0 }); lo.focusOn = headP(jonah); }
      else if (t < vs('already') - 0.35) { C = throughGlass({ d: 1.9, h: -0.3, ly: -0.6, fov: 50 }); lo.focusOn = jonah.position.clone().add(v3(0, 0.8, -0.3)); }
      else if (t < ve('already') + 0.25) { C = throughGlass({ d: 1.7 }); lo.focusOn = headP(jonah); }
      else { insLight.intensity = 2.2; insRim.intensity = 2.5; ins0 = true; insStraw.userData.grow(1); watchSec(bigWatch, t); C = insertCam(0.9, { x: 0.2 }); lo.focusOn = INS.clone().add(v3(0, 1.3, -0.15)); mood = 'whisper'; }
      break; }
    case 11: { // MORNING — Mom at Jonah's window counts "Seven... Eight?" → the field: a small scarecrow with a red beanie next to the yellow scarf
      mood = 'whisper'; night = 0; sky0 = 'dawn'; S7at(S7FENCE, Math.atan2(WCX - S7FENCE.x, WZ - S7FENCE.z)); S7.scale.setScalar(1);
      JS.visible = true; JS.position.set(S7FENCE.x - 1.4, 0, S7FENCE.z + 0.2); JS.rotation.y = S7.rotation.y;
      T.S('q', 'HOW MANY DID YOU COUNT?', null, vs('you') - 0.1, { x: 540, y: 330, size: 84, color: '#ffffff', dur: 6, rot: 0, anim: 'auto' });
      if (t < ve('eight') - 0.25) { inside = true; put(mom, WCX - 0.3, JWIN.z + 0.2, Math.PI); act(mom, 'worried', mix(bodyLife(t, 202, { calm: 1 }), talkBeats(t, VO.eight), lookAt(mom, scHead(JS))), 0.3);
        C = { cam: v3(WCX + 0.35, 2.05, 8.3), look: v3(WCX - 0.45, 1.75, -10), fov: 44, raw: true }; lo.focusOn = scHead(JS); }
      else { const u = E.inOut(clamp((t - ve('eight') + 0.25) / 4)); const h = scHead(JS); C = { cam: v3(h.x + 0.6, lerp(1.7, 1.9, u), lerp(-2.6, -3.6, u)), look: h.clone().add(v3(0.45, -0.3, 0)), fov: 44, raw: true }; lo.focusOn = h;
        if (t < vs('you') - 0.2) NUM('n8', '8?', JS, ve('eight') - 0.1, { color: '#ff4a3a', size: 90 }); }
      break; }
  }
  // world state
  SC.forEach(x => x.userData.update(t, null)); S7.userData.update(t, sc.id === 9 ? null : v3(WCX, 2, WZ), 0.6); JS.userData.update(t, v3(WCX, 2, WZ), 0.5);
  if (S7.userData.scarfTail) S7.userData.scarfTail.rotation.z = 0.12 + Math.sin(t * 2.3) * 0.08;
  if (sc.id !== 9) S7.scale.setScalar(1);
  curtains(curtOpen);
  const dawn = sky0 === 'dawn', dusk = sky0 === 'dusk';
  scene.fog.near = dawn ? 6 : dusk ? 20 : 16; scene.fog.far = dawn ? 55 : dusk ? 140 : 110; scene.fog.color.set(dawn ? 0xa8b0bc : dusk ? 0x6a6080 : 0x4a5a80);
  sky.visible = !dawn && !dusk; dawnSky.visible = dawn; duskSky.visible = dusk; stage.sky = dawn ? dawnSky : dusk ? duskSky : sky; ns.visible = !dawn && !dusk; if (ns.visible) ns.userData.update?.(t, camera);
  porchLamp.intensity = dawn ? 0 : dusk ? 3.5 : 8; dawnFill.intensity = dawn ? 1.6 : 0; duskKey.intensity = dusk ? 0.9 : 0;
  lampLight.intensity = 3.5 * lamp0; moonShaft.intensity = night && !dusk ? 35 : 0;
  flock.visible = dawn || dusk; updateAll([fog, ...chim, flock], t);
  if (!C) C = { cam: v3(0, 3, 10), look: v3(0, 2, -10), fov: 50, raw: true };
  if (window.COVER) { hideAll(); S7at(v3(WCX + 0.35, 0, WZ - 1.15), 0); put(jonah, JWIN.x + 0.15, JWIN.z, Math.PI); act(jonah, 'scared', lookAt(jonah, v3(WCX + 0.3, 2.2, WZ)), 0); curtains(0.85); C = throughGlass({ d: 2.6, x: 0.9, h: 0.25 }); }
  if (window.CAMOVR) C = window.CAMOVR(t, C, v3);
  lensFx.set(lo); const r = T.finish(t, C, { mood, night, HL, inside, bloom: ins0 ? 0.15 : 0.32, camFill: ins0 ? 0 : inside ? 6 : undefined, ...(ins0 ? { lift: 1.0, liftGamma: 1.0 } : {}), ...(hookLift ? { lift: 1.55, liftGamma: 0.72, camFill: 26 } : {}), ...(dawn ? { lift: 1.35, liftGamma: 0.85 } : {}) }); cut.update(t); return r;
};
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;

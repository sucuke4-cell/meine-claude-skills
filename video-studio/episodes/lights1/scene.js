// lights1 "The Porch Lights Go Out One House at a Time" (STORY.json + TREATMENT.md). Horror, no blood. Town Larkmoor, Larkin Circle.
// Signature: the OVERHEAD ring of porch lights — 9 houses around a round lawn; every night one more light is dark, creeping toward
// Nell's no. 13 like a clock hand (clarity: the viewer can count the danger). Bond: the switch ritual + Dad's whistle (sound only).
// Skill pass: story-architect/horror-dread (beats), film-director (treatment), creature-craft (readable night: moon, warm porches, cam fill),
//   acting/body-motion (lookAt, flinch, shiver, bodyLife, talkBeats), hand-props (grip), cinematic-lens (DOF, grain), cuts-and-camera,
//   interiors (Nell's living room + stairs), mood-skies (night / dusk / grey rain / day), living-worlds (rain, birds, smoke, motes).
const TL = await (await fetch('./timeline.json')).json();
const ST = await (await fetch('./story_times.json')).json();   // written by make_audio.py (clicks, shots, whistle)
import * as THREE from 'three';
import { v3, makeSky, contactShadow, treePine, treeRound, building, canvasTex, sunGlowSprite, rainField } from '../../shared/world_kit.js';
import { nightSky, horizonRing } from '../../shared/sky_kit.js';
import { bed, nightLamp, shelf, rug, woodTex } from '../../shared/interior_kit.js';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { motes, smoke, birds, updateAll } from '../../shared/life_kit.js';
import { rimShade } from '../../shared/light_kit.js';
import { lookAt, flinch, shiver } from '../../shared/acting_kit.js';
import { bodyLife, talkBeats } from '../../shared/body_kit.js';
import { E, clamp, lerp, walk } from '../../shared/motion_kit.js';
import { cuts } from '../../shared/cut_kit.js';
import { addLens } from '../../shared/lens_kit.js';
import { endCard } from '../../shared/comeback_kit.js';
import { grip } from '../../shared/hand_kit.js';
import { setupStage, storyTools, roleHL } from '../../shared/story_kit.js';
const VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur; const SCN = id => TL.scenes.find(s => s.id === id); const s = id => SCN(id).start, e = id => SCN(id).end;
const stage = await setupStage(TL, { far: 4000 }); const { scene, camera } = stage;
const nightSk = makeSky(0x0c1632, 0x34466e, 3000); scene.add(nightSk); stage.sky = nightSk;
const duskSk = makeSky(0x2a2a5a, 0xc8806a, 3000); scene.add(duskSk);
const greySk = makeSky(0x6a7484, 0xb8bec6, 3000); scene.add(greySk);
const daySk = makeSky(0x5a96d8, 0xdce8f0, 3000); scene.add(daySk);
const ns = nightSky({ seed: 33, moonAz: -0.5, moonEl: 0.35, moonSize: 1.0 }); scene.add(ns);
scene.fog = new THREE.Fog(0x4a5a80, 30, 160);
const M = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.9, ...o });
const box = (w, h, d, m, x, y, z, parent = scene) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); b.castShadow = true; b.receiveShadow = true; parent.add(b); return b; };
let _rs = 11; const rr = () => ((_rs = (_rs * 16807) % 2147483647) / 2147483647);
// ---------- the land: round lawn, a road ring, the houses around it ----------
const C = v3(0, 0, -20), R = 20, deg = d => d * Math.PI / 180;
const ringPos = (phi, r = R) => v3(C.x + r * Math.sin(phi), 0, C.z + r * Math.cos(phi));
const grassTex = canvasTex(256, 256, (c, W, H) => { c.fillStyle = '#3e5a32'; c.fillRect(0, 0, W, H); for (let i = 0; i < 2600; i++) { c.fillStyle = `rgba(${rr() < 0.5 ? '20,40,16' : '120,150,80'},${0.08 + rr() * 0.15})`; c.fillRect(rr() * W, rr() * H, 1 + rr() * 2, 2 + rr() * 4); } });
grassTex.wrapS = grassTex.wrapT = THREE.RepeatWrapping; grassTex.repeat.set(40, 40);
const ground = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), M(0xffffff, { map: grassTex, roughness: 1 })); ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; ground.userData.noBlock = true; ground.name = 'ok:ground'; scene.add(ground);
const asphalt = canvasTex(256, 256, (c, W, H) => { c.fillStyle = '#3a3a3e'; c.fillRect(0, 0, W, H); for (let i = 0; i < 2000; i++) { c.fillStyle = `rgba(${rr() < 0.5 ? '10,10,12' : '120,120,125'},${0.08 + rr() * 0.12})`; c.fillRect(rr() * W, rr() * H, 1 + rr() * 2, 1 + rr() * 2); } });
asphalt.wrapS = asphalt.wrapT = THREE.RepeatWrapping; asphalt.repeat.set(12, 2);
const road = new THREE.Mesh(new THREE.RingGeometry(10.5, 14.5, 96, 1), M(0xffffff, { map: asphalt, roughness: 0.95 })); road.rotation.x = -Math.PI / 2; road.position.set(C.x, 0.015, C.z); road.userData.noBlock = true; road.name = 'ok:road'; scene.add(road);
const curb = new THREE.Mesh(new THREE.RingGeometry(14.5, 15.3, 96, 1), M(0x9a968c)); curb.rotation.x = -Math.PI / 2; curb.position.set(C.x, 0.02, C.z); curb.name = 'ok:curb'; scene.add(curb);
const curb2 = new THREE.Mesh(new THREE.RingGeometry(9.9, 10.5, 96, 1), M(0x9a968c)); curb2.rotation.x = -Math.PI / 2; curb2.position.set(C.x, 0.02, C.z); curb2.name = 'ok:curb'; scene.add(curb2);
// the old oak in the middle of the lawn + a bench
const oak = treeRound(77, 2.4); oak.position.copy(C); scene.add(oak);
for (const [x, z, sd] of [[-34, -50, 1], [-42, -24, 2], [-38, 4, 3], [36, -48, 4], [44, -18, 5], [38, 6, 6], [-8, -58, 7], [12, -60, 8], [-22, 18, 9], [22, 20, 10], [0, 22, 11], [-28, -62, 12], [30, -62, 13]]) { const t = (sd % 2 ? treePine : treeRound)(sd * 13, 1.8 + (sd % 3) * 0.3); t.position.set(x, 0, z); scene.add(t); }
scene.add(horizonRing({ center: C.clone(), radius: 140, kind: 'forest', color: 0x18261e, fogColor: 0x3a4a6a, seed: 6 }));
// ---------- houses ----------
const NUMS = [[13, 0], [15, 36], [17, 76], [1, 116], [3, 156], [5, -164], [7, -128], [9, -92], [11, -55]];
const COLORS = { 1: 0x7a8a9a, 3: 0x9a7a6a, 5: 0x6a7a6a, 7: 0xa88a9a, 9: 0x7a8aa8, 11: 0x9a9a7a, 13: 0x8aa0b0, 15: 0xa89a7a, 17: 0x7a9a8a };
const numTex = n => canvasTex(256, 160, (c, W, H) => { c.fillStyle = '#f4ecd8'; c.fillRect(0, 0, W, H); c.strokeStyle = '#2a2018'; c.lineWidth = 10; c.strokeRect(5, 5, W - 10, H - 10); c.fillStyle = '#2a2018'; c.font = 'bold 120px serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(String(n), W / 2, H / 2 + 6); });
const glowTex = sunGlowSprite(0xffc070, 1).material.map;
function porchLamp(parent, x, y, z) {   // wall fixture: plate + cage + bulb (real metres) + glow + point light
  const g = new THREE.Group(); g.position.set(x, y, z); parent.add(g);
  box(0.16, 0.26, 0.04, M(0x1e1e22, { metalness: 0.6, roughness: 0.4 }), 0, 0, 0.02, g); box(0.05, 0.05, 0.16, M(0x1e1e22, { metalness: 0.6 }), 0, 0.02, 0.1, g);
  const sock = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.06, 12), M(0x8a7a5a, { metalness: 0.7, roughness: 0.3 })); sock.position.set(0, -0.02, 0.18); g.add(sock);
  const bulbG = new THREE.Group(); bulbG.position.set(0, -0.06, 0.18); g.add(bulbG);
  const bulbM = new THREE.MeshStandardMaterial({ color: 0xfff2d0, emissive: 0xffc070, emissiveIntensity: 2.2, roughness: 0.2 });
  const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.065, 16, 12), bulbM); bulb.position.y = -0.05; bulb.scale.y = 1.25; bulbG.add(bulb);
  const thread = new THREE.Mesh(new THREE.CylinderGeometry(0.028, 0.028, 0.04, 10), M(0xb8b0a0, { metalness: 0.8, roughness: 0.3 })); thread.position.y = 0.01; bulbG.add(thread);
  const tape = new THREE.Group(); for (const r of [0.6, -0.6]) { const t = new THREE.Mesh(new THREE.BoxGeometry(0.025, 0.26, 0.006), M(0xeeeae0, { roughness: 0.6 })); t.rotation.z = r; t.position.set(0, -0.02, 0.075); tape.add(t); } tape.visible = false; g.add(tape); tape.position.set(0, -0.06, 0.18);
  const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, color: 0xffc070, transparent: true, depthWrite: false, toneMapped: false, opacity: 0.9 })); glow.scale.setScalar(1.3); glow.position.set(0, -0.1, 0.22); glow.userData.noGuard = true; g.add(glow);
  const light = new THREE.PointLight(0xffb868, 9, 11, 1.6); light.position.set(0, -0.15, 0.6); g.add(light);
  return { g, bulbG, bulbM, glow, light, tape };
}
const HOUSES = {};
for (const [num, ang] of NUMS) {
  const phi = deg(ang), g = new THREE.Group(); g.position.copy(ringPos(phi)); g.rotation.y = phi + Math.PI; scene.add(g);
  const H = { num, phi, g, rot: phi + Math.PI };
  if (num !== 13) {
    const b = building({ w: 7, h: 5, d: 7, wallColor: COLORS[num], roofColor: 0x3a2a2a, roofKind: 'gable', wall: 'siding', windowRows: 2, windowCols: 2, lit: num < 7 ? 0.1 : 0.6, doorSide: 1, chimney: num % 4 === 1, seed: num * 7 });
    b.position.z = -3.5; b.position.y = num * 0.002; g.add(b);   // tiny height offset per house: no two bases share a plane (z-fight audit) H.winMats = b.userData.windowMats;
    const wood = M(0x6a4a32); box(3.6, 0.28, 1.98, wood, 1.54, 0.14, 1.01, g); box(3.9, 0.14, 2.3, M(0x3a2a2a), 1.54, 3.05, 1.1, g);
    for (const px of [-0.2, 3.28]) box(0.16, 2.75, 0.16, M(0xe8e0d0), px, 1.6, 2.0, g);
    box(3.6, 0.12, 0.08, M(0xe8e0d0), 1.54, 0.95, 2.0, g).name = 'ok:rail';
    const plate = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.31), M(0xffffff, { map: numTex(num), roughness: 0.7 })); plate.position.set(2.45, 2.15, 0.03); g.add(plate);
    H.lamp = porchLamp(g, 0.62, 2.15, 0.0);
    // the front yard: a path + a flower bed
    const path = new THREE.Mesh(new THREE.PlaneGeometry(1.3, 4.8), M(0x8a8070)); path.rotation.x = -Math.PI / 2; path.position.set(1.54, 0.012, 4.4); path.name = 'ok:path'; g.add(path);
  }
  HOUSES[num] = H;
}
// ---------- Nell's house, no. 13 (built in the same local frame: front at z = 0, inside z < 0, outside +z = toward the lawn) ----------
const H13 = HOUSES[13], N13 = H13.g;
const hw = (H, x, y, z) => H.g.localToWorld(v3(x, y, z));
N13.updateMatrixWorld(true); Object.values(HOUSES).forEach(H => H.g.updateMatrixWorld(true));
const siding = canvasTex(256, 256, (c, W, Hh) => { c.fillStyle = '#7a90a0'; c.fillRect(0, 0, W, Hh); for (let y = 0; y < Hh; y += 16) { c.fillStyle = 'rgba(0,0,0,0.22)'; c.fillRect(0, y, W, 2); c.fillStyle = 'rgba(255,240,220,0.07)'; c.fillRect(0, y + 2, W, 3); } });
siding.wrapS = siding.wrapT = THREE.RepeatWrapping; siding.repeat.set(4, 3);
const wallM = M(0xffffff, { map: siding }), trimM = M(0xe8e0d0, { roughness: 0.7 }), roofM = M(0x3a2a2a);
const HW = 12, H0 = 3.2, H1 = 6.0, DEP = 7.5;   // width, ground floor height, eaves, depth
// window opening (local x 1.4…4.4, y 0.9…2.7) and door opening (local x -1.85…-0.75, y 0…2.2)
const WX0 = 1.4, WX1 = 4.4, WY0 = 0.9, WY1 = 2.7, DX0 = -1.85, DX1 = -0.75, DY1 = 2.2;
const front = new THREE.Group(); N13.add(front);
box(-HW / 2 - DX0 + HW, 0, 0, wallM, 0, 0, 0, front).visible = false;
box(DX0 + HW / 2, H0, 0.22, wallM, (-HW / 2 + DX0) / 2, H0 / 2, 0, front); box(WX0 - DX1, H0, 0.22, wallM, (DX1 + WX0) / 2, H0 / 2, 0, front); box(HW / 2 - WX1, H0, 0.22, wallM, (WX1 + HW / 2) / 2, H0 / 2, 0, front);
box(DX1 - DX0, H0 - DY1, 0.22, wallM, (DX0 + DX1) / 2, (H0 + DY1) / 2, 0, front); box(WX1 - WX0, WY0, 0.22, wallM, (WX0 + WX1) / 2, WY0 / 2, 0, front); box(WX1 - WX0, H0 - WY1, 0.22, wallM, (WX0 + WX1) / 2, (H0 + WY1) / 2, 0, front);
box(HW - 0.02, H1 - H0 - 0.01, 0.22, wallM, 0, (H0 + H1) / 2 - 0.005, 0, front);
for (const x of [-3.5, 0, 3.5]) { const w = box(1.1, 1.2, 0.05, M(0xffd090, { emissive: 0xffa040, emissiveIntensity: 0.8 }), x, H0 + 1.4, 0.12, front); w.userData.lit = true; box(1.3, 0.1, 0.12, trimM, x, H0 + 0.75, 0.14, front); }
// window trim, one high cross bar (faces stay free), glass
box(WX1 - WX0 + 0.3, 0.14, 0.4, trimM, (WX0 + WX1) / 2, WY0 - 0.05, 0.05, front); box(WX1 - WX0 + 0.3, 0.14, 0.3, trimM, (WX0 + WX1) / 2, WY1 + 0.05, 0, front);
box(0.14, WY1 - WY0, 0.3, trimM, WX0 - 0.05, (WY0 + WY1) / 2, 0, front); box(0.14, WY1 - WY0, 0.3, trimM, WX1 + 0.05, (WY0 + WY1) / 2, 0, front); box(WX1 - WX0, 0.05, 0.05, trimM, (WX0 + WX1) / 2, WY0 + 1.45, 0, front);
const glass = new THREE.Mesh(new THREE.PlaneGeometry(WX1 - WX0, WY1 - WY0), new THREE.MeshStandardMaterial({ color: 0x9ab0d0, transparent: true, opacity: 0.08, roughness: 0.05, metalness: 0.3, depthWrite: false }));
glass.position.set((WX0 + WX1) / 2, (WY0 + WY1) / 2, 0); glass.userData.noGuard = true; front.add(glass);
// door on a hinge (opens inward)
const doorPivot = new THREE.Group(); doorPivot.position.set(DX1, 0, -0.06); front.add(doorPivot);
const door = box(DX1 - DX0, DY1, 0.08, M(0x5a2e2a, { roughness: 0.6 }), -(DX1 - DX0) / 2, DY1 / 2, 0, doorPivot); door.name = 'door';
const knob = new THREE.Mesh(new THREE.SphereGeometry(0.045, 8, 6), M(0xd4af37, { metalness: 0.7, roughness: 0.3 })); knob.position.set(-(DX1 - DX0) + 0.14, 1.0, 0.07); doorPivot.add(knob);
box(DX1 - DX0 + 0.3, 0.14, 0.3, trimM, (DX0 + DX1) / 2, DY1 + 0.07, 0, front);
// side + back walls, roof (gable along x)
box(0.22, H1 - 0.06, DEP, wallM, -HW / 2, (H1 - 0.06) / 2, -DEP / 2, N13); box(0.22, H1 - 0.06, DEP, wallM, HW / 2, (H1 - 0.06) / 2, -DEP / 2, N13); box(HW - 0.1, H1 - 0.04, 0.22, wallM, 0, (H1 - 0.04) / 2, -DEP, N13);
{ const rh = 2.6, half = DEP / 2 + 0.4; const tri = new THREE.Shape(); tri.moveTo(-half, 0); tri.lineTo(half, 0); tri.lineTo(0, rh); tri.closePath();
  const pg = new THREE.ExtrudeGeometry(tri, { depth: HW + 0.6, bevelEnabled: false }); pg.translate(0, 0, -(HW + 0.6) / 2); pg.rotateY(Math.PI / 2); const roof = new THREE.Mesh(pg, roofM); roof.position.set(0, H1, -DEP / 2); roof.castShadow = true; N13.add(roof); }
// porch: deck, steps, roof, posts, rail, the lamp beside the door, the number
const wood = M(0x6a4a32); box(5.2, 0.3, 2.4, wood, -0.6, 0.15, 1.2, N13).name = 'ok:deck'; box(1.6, 0.15, 0.4, wood, -1.3, 0.075, 2.6, N13).name = 'ok:step';
box(5.6, 0.14, 2.7, roofM, -0.6, 3.05, 1.3, N13); for (const px of [-3.1, 1.9]) box(0.16, 2.75, 0.16, trimM, px, 1.6, 2.35, N13);
const L13 = porchLamp(N13, -2.35, 2.15, 0.11); H13.lamp = L13;
{ const plate = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.31), M(0xffffff, { map: numTex(13), roughness: 0.7 })); plate.position.set(-0.3, 2.15, 0.12); N13.add(plate); }
// dead flowers (Ober's bed at no. 7, Nell's pots at the end)
function deadFlowers(n, w, seed) { const g = new THREE.Group(); let sd = seed; const R2 = () => (sd = (sd * 16807) % 2147483647) / 2147483647;
  box(w, 0.3, 0.5, M(0x5a3a2a), 0, 0.15, 0, g); const stemM = M(0x5a4a2a, { roughness: 1 }), headM = M(0x4a2a1a, { roughness: 1 });
  for (let i = 0; i < n; i++) { const st = new THREE.Group(); st.position.set((R2() - 0.5) * (w - 0.2), 0.3, (R2() - 0.5) * 0.3); const h = 0.3 + R2() * 0.3;
    const c = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.012, h, 5), stemM); c.position.y = h / 2; st.add(c);
    const hd = new THREE.Mesh(new THREE.SphereGeometry(0.04 + R2() * 0.02, 7, 5), headM); hd.position.set(0.06, h - 0.02, 0); hd.scale.set(1.2, 0.6, 1.2); st.add(hd); st.rotation.z = -0.4 - R2() * 0.7; st.rotation.y = R2() * 6.28; g.add(st); }
  return g; }
const H7 = HOUSES[7], H9 = HOUSES[9], H11 = HOUSES[11], H15 = HOUSES[15];
const bed7 = deadFlowers(16, 2.6, 7); bed7.position.copy(hw(H7, -1.4, 0, 1.5)); bed7.rotation.y = H7.rot; scene.add(bed7);
const pots = deadFlowers(9, 1.4, 21); pots.position.copy(hw(H13, 0.6, 0.3, 1.9)); pots.rotation.y = H13.rot; scene.add(pots);
// the living room behind the window
const room = new THREE.Group(); N13.add(room);
const wp = canvasTex(256, 256, (c, W, Hh) => { c.fillStyle = '#8a7a6a'; c.fillRect(0, 0, W, Hh); for (let x = 0; x < W; x += 32) { c.fillStyle = 'rgba(255,240,210,0.08)'; c.fillRect(x, 0, 12, Hh); } });
wp.wrapS = wp.wrapT = THREE.RepeatWrapping; wp.repeat.set(4, 2); const wpM = M(0xffffff, { map: wp });
const floor = new THREE.Mesh(new THREE.PlaneGeometry(HW - 0.4, DEP - 0.3), M(0xffffff, { map: woodTex(0x7a5a3a, 5) })); floor.rotation.x = -Math.PI / 2; floor.position.set(0, 0.02, -DEP / 2); floor.receiveShadow = true; room.add(floor);
box(0.06, H0, DEP - 0.3, wpM, -HW / 2 + 0.15, H0 / 2, -DEP / 2, room); box(0.06, H0, DEP - 0.3, wpM, HW / 2 - 0.15, H0 / 2, -DEP / 2, room); box(HW - 0.4, H0, 0.06, wpM, 0, H0 / 2, -DEP + 0.15, room);
box(HW - 3.0, 0.15, DEP - 0.3, M(0x4a4044), 1.3, H0, -DEP / 2, room);   // ceiling (open above the stairs)
{ const inner = M(0xffffff, { map: wp }); box(DX0 + HW / 2, H0, 0.04, inner, (-HW / 2 + DX0) / 2, H0 / 2, -0.14, room); box(WX0 - DX1, H0, 0.04, inner, (DX1 + WX0) / 2, H0 / 2, -0.14, room); box(HW / 2 - WX1, H0, 0.04, inner, (WX1 + HW / 2) / 2, H0 / 2, -0.14, room);
  box(WX1 - WX0, WY0, 0.04, inner, (WX0 + WX1) / 2, WY0 / 2, -0.14, room); box(WX1 - WX0, H0 - WY1, 0.04, inner, (WX0 + WX1) / 2, (H0 + WY1) / 2, -0.14, room); box(DX1 - DX0, H0 - DY1, 0.04, inner, (DX0 + DX1) / 2, (H0 + DY1) / 2, -0.14, room); }
// stairs along the left inner wall (local x -4.9), rising away from the door
const STX = -4.9; for (let i = 0; i < 12; i++) box(1.3, 0.27 * (i + 1), 0.4, M(0x6a4a2e), STX, 0.135 * (i + 1), -1.6 - i * 0.4, room).name = 'ok:stair';
const sofa = new THREE.Group(); room.add(sofa); { const sm = M(0x6a3a3a, { roughness: 1 }); box(2.2, 0.5, 0.9, sm, 0, 0.35, 0, sofa); box(2.4, 0.7, 0.25, sm, 0, 0.8, -0.35, sofa); for (const x of [-1.15, 1.15]) box(0.25, 0.65, 0.94, sm, x, 0.55, 0.01, sofa); } sofa.position.set(2.6, 0, -4.6);
const lampR = nightLamp(); lampR.position.set(4.6, 0, -4.8); room.add(lampR); const shelfR = shelf(); shelfR.position.set(0.4, 0, -7.0); room.add(shelfR);
const rugR = rug(0x4a5a7a); rugR.position.set(1.8, 0.03, -3.6); rugR.scale.setScalar(1.6); room.add(rugR);
const frameM = M(0x3a2a1a); for (const [x, y] of [[-1.2, 1.9], [0.4, 2.1]]) { box(0.6, 0.45, 0.04, frameM, x, y, -DEP + 0.2, room); box(0.48, 0.33, 0.01, M(0xc8b088, { emissive: 0x302010, emissiveIntensity: 0.2 }), x, y, -DEP + 0.23, room); }
const sw = box(0.09, 0.14, 0.03, M(0xf4f0e8), DX0 - 0.25, 1.35, -0.16, room); sw.name = 'switch';
const roomLight = new THREE.PointLight(0xffc888, 6, 12, 1.5); roomLight.position.copy(hw(H13, 1.2, 2.8, -3.5)); scene.add(roomLight);
const lampLight = new THREE.PointLight(0xffb060, 3, 7, 1.6); lampLight.position.copy(hw(H13, 4.6, 1.3, -4.8)); scene.add(lampLight);
// ---------- props ----------
function wateringCan() { const g = new THREE.Group(); const m = M(0x3a7a5a, { metalness: 0.5, roughness: 0.4 });
  const b = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.12, 0.24, 14), m); b.position.y = -0.18; g.add(b);
  const sp = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.02, 0.32, 8), m); sp.position.set(0, -0.14, 0.2); sp.rotation.x = 1.0; g.add(sp);
  const rose = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.02, 0.04, 10), m); rose.position.set(0, -0.04, 0.34); rose.rotation.x = 1.0; g.add(rose);
  const hd = new THREE.Mesh(new THREE.TorusGeometry(0.08, 0.012, 6, 14, Math.PI), m); hd.position.y = -0.04; hd.rotation.y = Math.PI / 2; g.add(hd); g.userData.hangLen = 0.0; return g; }
const can = wateringCan(); scene.add(can); const can2 = wateringCan(); scene.add(can2);
const pourDrops = new THREE.Group(); for (let i = 0; i < 14; i++) { const d = new THREE.Mesh(new THREE.BoxGeometry(0.008, 0.06, 0.008), new THREE.MeshBasicMaterial({ color: 0xbcd6e8, transparent: true, opacity: 0.7 })); d.userData.k = i / 14; pourDrops.add(d); } scene.add(pourDrops);
function flashlight() { const g = new THREE.Group(); const m = M(0x2a2a30, { metalness: 0.5, roughness: 0.4 }); const b = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.2, 12), m); b.rotation.x = Math.PI / 2; g.add(b);
  const hd = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.03, 0.06, 14), m); hd.rotation.x = Math.PI / 2; hd.position.z = 0.12; g.add(hd);
  const lens = new THREE.Mesh(new THREE.CircleGeometry(0.035, 14), new THREE.MeshBasicMaterial({ color: 0xfff8e0 })); lens.position.z = 0.152; g.add(lens);
  const sp = new THREE.SpotLight(0xfff4d8, 0, 14, 0.35, 0.5, 1.2); sp.position.z = 0.15; const tg = new THREE.Object3D(); tg.position.z = 3; g.add(sp, tg); sp.target = tg; g.userData.spot = sp; return g; }
const torch = flashlight(); scene.add(torch);
const spare = new THREE.Group(); for (let i = 0; i < 3; i++) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.06, 12, 10), M(0xfff8e8, { roughness: 0.2 })); b.scale.y = 1.25; b.position.set(i * 0.16, 0.08, 0); spare.add(b); }
spare.position.copy(hw(H13, 1.2, 0.95, 2.35)); spare.rotation.y = H13.rot; scene.add(spare);
const insHand = new THREE.Group(); { const sk = M(0xe8c4a8, { roughness: 0.8 }); box(0.13, 0.07, 0.1, sk, 0, 0, 0, insHand); for (let i = 0; i < 3; i++) box(0.03, 0.03, 0.1, sk, -0.04 + i * 0.04, -0.045, 0.02, insHand); box(0.12, 0.12, 0.22, M(0x4a6a5a), 0, 0.06, -0.14, insHand); } insHand.traverse(o => o.userData && (o.userData.noGuard = true)); scene.add(insHand);
const tapeRoll = new THREE.Mesh(new THREE.TorusGeometry(0.05, 0.022, 8, 16), M(0xeeeae0)); scene.add(tapeRoll);
// ---------- life ----------
const fogM = motes(400, { x0: -30, x1: 30, y0: 0.2, y1: 3, z0: -45, z1: 5 }, 0xc8d4ff, 0.1, 8); scene.add(fogM);
const chim = [smoke(hw(HOUSES[17], 1.75, 7.2, -4.9), { height: 5 }), smoke(hw(HOUSES[1], 1.75, 7.2, -4.9), { height: 5 }), smoke(hw(HOUSES[9], 1.75, 7.2, -4.9), { height: 4 })]; chim.forEach(c => scene.add(c));
const flock = birds(6, v3(-4, 22, -40), 12, 9, 0x1a1a22); scene.add(flock);
const rain = rainField(1400, 26, 14, 5); scene.add(rain);
// ---------- light rig extras ----------
const moonKey = new THREE.DirectionalLight(0x9ab4ff, 0); moonKey.position.set(-40, 50, -10); scene.add(moonKey);
const dayKey = new THREE.DirectionalLight(0xfff0d8, 0); dayKey.position.set(12, 40, -45); scene.add(dayKey);
const greyFill = new THREE.HemisphereLight(0xdfe6f0, 0x5a6458, 0); scene.add(greyFill);
// ---------- cast ----------
const mk = (name, o) => { const a = makeBlockAvatar({ shoes: 0x2a2a2a, elbows: true, ...o }); a.name = name; a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x * 0.5)); scene.add(a); rimShade(a); return a; };
const nell = mk('Nell', { seed: 301, scale: 0.3, skin: 0xf2d4bc, shirt: 'coat', color: 0xe8b828, sleeve: 0xe8b828, pants: 0x3a4a6a, hair: { style: 'ponytail', color: 0x6a3a22 }, face: { freckles: true, lashes: true } });
const DAD_O = { seed: 302, scale: 0.42, skin: 0xe8c4a8, shirt: 'jacket', color: 0x4a6a5a, sleeve: 0x4a6a5a, pants: 0x3a3a44, hair: { style: 'slick', color: 0x4a3424 }, glasses: 'square', face: { beard: 0x4a3424 } };
const dad = mk('Dad', DAD_O);
const ober = mk('Mrs. Ober', { seed: 303, scale: 0.38, skin: 0xecc8b0, shirt: 'coat', color: 0x8a5a7a, sleeve: 0x8a5a7a, pants: 0x4a3a44, hair: { style: 'bun', color: 0xc8c8c8 }, glasses: 'round', face: { lashes: true } });
const man9 = mk('Man9', { seed: 304, scale: 0.41, skin: 0xd8b49a, shirt: 'jacket', color: 0x5a5a6a, sleeve: 0x5a5a6a, pants: 0x2a2a30, hat: 'cap', hatColor: 0x3a4a3a, face: { mustache: 0x8a8a8a } });
const man11 = mk('Man11', { seed: 305, scale: 0.4, skin: 0xe0bca4, shirt: 'coat', color: 0x5a4a3a, sleeve: 0x5a4a3a, pants: 0x3a3a3a, hair: { style: 'slick', color: 0xb8b8b8 }, face: { beard: 0xb0b0b0 } });
// Dad's REFLECTION in the window glass (scene 7): a faint copy outside the glass, smiling too wide
const ghost = makeBlockAvatar({ shoes: 0x2a2a2a, elbows: true, ...DAD_O }); ghost.traverse(o => { if (o.isMesh) { const ms = Array.isArray(o.material) ? o.material : [o.material]; ms.forEach(m => { m.transparent = true; m.opacity = 0.3; m.depthWrite = false; }); o.castShadow = false; o.userData.noGuard = true; } }); scene.add(ghost);
const CAST = [nell, dad, ober, man9, man11];
const lensFx = addLens(stage);
const end = endCard({ t0: vs('yours') + 1.3, teaser: 'Which house number are YOU? 👇', cta: 'FOLLOW', share: 'Send this to someone who never turns their porch light on' });
const T = storyTools(stage, TL, { L: [nell], D: [dad], O: [ober] }); const { put, act, headP } = T;
const HL = roleHL({ gold: /nell|dad|bug/i, key: /light|porch|house|night|whistle/i, red: /different|unscrewed|changed|off|didn't|three|one house left/i });
const CUTS = [['zoomBlur', s(4), { half: 0.2 }], ['dip', s(5) - 0.2, { half: 0.18, max: 0.72 }], ['dip', s(6) - 0.2, { half: 0.18, max: 0.72 }], ['dip', s(8) - 0.2, { half: 0.2, max: 0.72 }], ['dip', s(9) - 0.2, { half: 0.18, max: 0.72 }], ['flash', ST.CLICK7 - 0.02, { half: 0.06 }], ['dip', s(11) - 0.05, { half: 0.18, max: 0.72 }]];
const cut = cuts(stage.renderer.domElement, CUTS);
const tint = document.getElementById('tint');
// ---------- helpers ----------
const mix = (...ps) => ps.reduce((a, p) => { for (const k in p) a[k] = (a[k] || 0) + (p[k] || 0); return a; }, {});
const lampW = H => H.lamp.bulbG.getWorldPosition(v3(0, 0, 0));
const cuCam = (av, o = {}) => { const h = headP(av), k = av.scale.x / 0.4, yaw = av.rotation.y + (o.dir ?? 0), d = (o.d ?? 4.6) * k; return { cam: h.clone().add(v3(Math.sin(yaw) * d, (o.h ?? 0.15) * k, Math.cos(yaw) * d)), look: h.clone().add(v3(0, (o.ly ?? -0.45) * k, 0)), fov: o.fov ?? 36, raw: true }; };
const OVH = (k = 0, h0 = 84, h1 = 74) => ({ cam: v3(C.x, lerp(h0, h1, E.inOut(k)), C.z + 9), look: C.clone().add(v3(0, 0, -0.5)), fov: 52, raw: true });
const JWIN = hw(H13, 2.6, 0, -0.55);   // Nell at the window (inside), facing out
const povAt = (target, o = {}) => { const h = headP(nell); const fwd = hw(H13, 0, 0, 0.32).sub(hw(H13, 0, 0, 0));   // true POV: just in front of her eyes, no hair in frame
  const cam = h.clone().add(fwd).add(v3(0, o.h ?? 0.05, 0)); nell.visible = false; return { cam, look: target.clone(), fov: o.fov ?? 52, raw: true }; };
const facing = (from, to) => Math.atan2(to.x - from.x, to.z - from.z);
const label = (id, text, H, t0, o = {}) => T.S(id, text, lampW(H).add(v3(0, o.up ?? 4, 0)), t0, { size: o.size ?? 70, color: o.color ?? '#ffffff', dur: o.dur ?? 9, rot: 0, anim: 'auto' });
function setLamp(H, on, t, o = {}) {
  const L = H.lamp; const k = on ? 1 : 0; L.bulbM.emissiveIntensity = on ? 2.2 : 0.02; L.glow.visible = on; L.glow.material.opacity = (o.day ? 0.25 : o.near ? 0.12 : 0.9) * k; L.glow.scale.setScalar(o.big ? 7 : o.glow15 ? 3.2 : o.near ? 0.7 : 1.3); L.bulbM.emissiveIntensity = on ? (o.near ? 1.2 : 2.2) : 0.02; L.light.intensity = on ? (o.day ? 0 : o.near ? 2.5 : (o.dim ?? 9)) : 0;
  L.bulbG.rotation.y = o.turn ?? 0; L.bulbG.position.y = -0.06 - (o.out ?? 0); L.tape.visible = !!o.tape; }
// light state of every porch over the story
const lit = (num, t) => { if (num <= 5) return false; if (num === 7) return t < ST.CLICK7; if (num === 9) return t < ST.CLICK9; if (num === 11) return t < ST.CLICK11;
  if (num === 13) return (t >= ST.SWITCH && t < ST.CLICK13) || t < s(2); return true; };
const hideAll = () => { CAST.forEach(a => { a.visible = false; }); [can, can2, torch, tapeRoll, ghost, pourDrops, rain, insHand].forEach(o => o.visible = false); oak.visible = true; torch.userData.spot.intensity = 0; };
const unscrew = (t, a, b) => clamp((t - a) / Math.max(0.1, b - a));
window.renderAt = function (t) {
  T.begin(t); hideAll(); end.update(t); tint.style.opacity = 0;
  const sc = TL.scenes.find(x => t >= x.start && t < x.end) || TL.scenes[TL.scenes.length - 1];
  let C2, mood = 'night', night = 1, sky0 = 'night', inside = false, lo = { t, grain: 0.05, ca: 0.3 }, day = false, bloom = 0.35, lift = null, overhead = false, ins = false;
  const lampOpt = {};   // per-house overrides (turn / out / tape)
  switch (sc.id) {
    case 1: { // HOOK — overhead: the ring of porch lights, one dark arc, no. 7 clicks off
      overhead = true; C2 = OVH(clamp(t / 5)); { const k = 1 - E.out(clamp(t / 1.4)); C2.cam.y += k * 70; C2.fov += k * 10; }   // hook-lab: big drop from the sky in the first 1.4 s
      T.S('hook', 'EVERY NIGHT,', null, 0.0, { x: 540, y: 250, size: 84, color: '#ffffff', dur: 4.8, rot: 0, anim: 'none' }); T.S('hook2', 'ONE HOUSE GOES DARK', null, 0.0, { x: 540, y: 350, size: 84, color: '#ffd24a', dur: 4.8, rot: 0, anim: 'none' });   // two lines: one line of 30 letters was cut off at both edges
      label('n7', '7', H7, ST.CLICK7 - 0.3, { color: '#ff4a3a', size: 80, up: 3 }); label('n13', '13', H13, 0.6, { size: 64, up: 3 });
      lift = { lift: 1.75, liftGamma: 0.74, camFill: 0 }; break; }
    case 2: { // COST — grey rain: Mrs. Ober waters DEAD flowers, turns: too-wide smile → Nell steps back on the pavement
      mood = 'whisper'; night = 0; sky0 = 'grey'; rain.visible = true;
      const op = hw(H7, -1.4, 0, 2.35); put(ober, op.x, op.z, H7.rot + Math.PI); can.visible = true;
      const turn = t > vs('lovely') - 0.9; const tu = E.inOut(clamp((t - vs('lovely') + 0.9) / 0.8));
      ober.rotation.y = H7.rot + Math.PI + tu * Math.PI * 0.85;
      const npos = hw(H7, 1.6, 0, 8.6); put(nell, npos.x, npos.z, facing(npos, op));
      act(ober, turn ? 'beam' : 'flat', mix(bodyLife(t, 303, { calm: 1 }), { armRx: turn ? -0.5 : -1.05, elbowRx: -0.4, headX: turn ? 0 : 0.35 }, turn ? lookAt(ober, headP(nell)) : {}), 0.2);
      grip(ober, can, { hand: 'R', kind: 'fist', size: 1.0, rot: [turn ? 0 : 0.6, 0, 0] });
      if (!turn) { pourDrops.visible = true; can.updateMatrixWorld(true); const sp = can.localToWorld(v3(0, -0.04, 0.36)); pourDrops.children.forEach(d => { const k = (d.userData.k + t * 2.2) % 1; d.position.set(sp.x, sp.y - k * 0.7, sp.z); }); }
      const stepBack = clamp((t - ve('lovely') - 0.2) / 0.6); const back = hw(H7, 1.6, 0, 8.6 + stepBack * 0.6); nell.position.set(back.x, 0, back.z);
      act(nell, t > vs('lovely') ? 'scared' : 'worried', mix(bodyLife(t, 301, { calm: 1 }), lookAt(nell, headP(ober)), t > ve('lovely') ? flinch(t, ve('lovely') + 0.15, 0.7) : {}), 0.4);
      if (t < vs('lovely') - 0.9) { const u = clamp((t - s(2)) / (vs('lovely') - 0.9 - s(2))); const tgt = hw(H7, -1.4, 0.9, 1.5); const cp = hw(H7, lerp(3.6, 2.8, u), lerp(1.7, 1.5, u), lerp(7.2, 5.6, u)); C2 = { cam: cp, look: tgt, fov: 44, raw: true }; lo.focusOn = headP(ober); }
      else if (t < ve('lovely') + 0.1) { C2 = cuCam(ober, { dir: 0.0, d: 4.2 }); lo.focusOn = headP(ober); }
      else { C2 = cuCam(nell, { dir: 0.2, d: 4.4 }); lo.focusOn = headP(nell); }
      rain.userData.update(t, camera.position.x, camera.position.z); break; }
    case 3: { // BOND — evening: Nell counts at the window (9, 11, us) → the switch ritual with Dad → he walks upstairs whistling
      sky0 = 'dusk'; inside = true; mood = 'night';
      if (t < ST.POV3[1]) { put(nell, JWIN.x, JWIN.z, H13.rot); const tgt = [H9, H11, H13][Math.min(2, ST.NUMS.filter(x => t > x).length - 1 < 0 ? 0 : ST.NUMS.filter(x => t > x).length - 1)];
        act(nell, 'worried', mix(bodyLife(t, 301, { calm: 1 }), lookAt(nell, lampW(tgt === H13 ? H11 : tgt)), { armRx: -0.9, elbowRx: -1.2 }), 0.3);
        label('c9', '9', H9, ST.NUMS[0], { size: 84 }); label('c11', '11', H11, ST.NUMS[1], { size: 84 });
        if (t > ST.NUMS[2]) T.S('c13', '13 = US', null, ST.NUMS[2], { x: 540, y: 380, size: 84, color: '#ff4a3a', dur: 5, rot: 0, anim: 'auto' });
        if (t > vs('three') - 0.1) T.S('n3', '3 NIGHTS', null, vs('three') + 0.6, { x: 540, y: 500, size: 74, color: '#ffd24a', dur: 4, rot: 0, anim: 'auto' });
        C2 = povAt(lampW(H9).add(v3(4, -1, 3)), { fov: 54 }); lo.focusOn = lampW(H9); }
      else if (t < ST.HUM1[0]) { // the ritual at the door: both hands on the switch
        const sp = hw(H13, DX0 - 0.45, 0, -0.9), dp = hw(H13, DX0 - 1.35, 0, -1.2); put(nell, sp.x, sp.z, H13.rot + Math.PI * 0.55); put(dad, dp.x, dp.z, H13.rot + Math.PI * 0.3);
        const flip = t > ST.SWITCH - 0.5 && t < ST.SWITCH + 0.6;
        act(dad, 'beam', mix(bodyLife(t, 302, { calm: 1 }), talkBeats(t, VO.lighton), lookAt(dad, headP(nell)), flip ? { armRx: -1.3, elbowRx: -0.6 } : {}), 0.4);
        act(nell, t > vs('nothing') ? 'beam' : 'smile', mix(bodyLife(t, 301, { calm: 1 }), talkBeats(t, VO.nothing), lookAt(nell, headP(dad)), flip ? { armLx: -1.6, elbowLx: -0.5 } : {}), 0.4);
        const mid = sp.clone().add(dp).multiplyScalar(0.5).lerp(dp, 0.25); const cp = hw(H13, DX0 - 0.6, 1.5, -4.9); C2 = { cam: cp, look: mid.add(v3(0, 1.35, 0)), fov: 46, raw: true }; lo.focusOn = headP(dad); }
      else { // Dad walks upstairs (whistling — sound only), Nell watches him, smiling
        const u = clamp((t - ST.HUM1[0]) / (ST.HUM1[1] - ST.HUM1[0])); const sp = hw(H13, STX, 0, lerp(-1.2, -5.2, u)); put(dad, sp.x, sp.z, H13.rot + Math.PI); dad.position.y = clamp((lerp(-1.2, -5.2, u) + 1.4) / -4.4) * 3.0;
        act(dad, 'surprise', mix(walk(u * 6, 0.9, 0.7), bodyLife(t, 302, { calm: 1 })), 0.3);
        const np = hw(H13, DX0 - 0.6, 0, -1.0); put(nell, np.x, np.z, facing(np, dad.position)); act(nell, 'smile', mix(bodyLife(t, 301, { calm: 1 }), lookAt(nell, headP(dad))), 0.3);
        C2 = { cam: hw(H13, 1.6, 1.5, -1.5), look: hw(H13, STX + 0.5, 1.6 + u * 1.5, -3.0), fov: 46, raw: true }; lo.focusOn = headP(nell); }
      break; }
    case 4: { // NIGHT 1 — overhead (7 dark) → CU Nell → POV: a figure on no. 9's porch reaches up, squeak, click → Nell
      if (t < ST.OVH4[1]) { overhead = true; C2 = OVH(clamp((t - s(4)) / 3), 80, 74); T.S('night1', 'NIGHT 1', null, s(4) + 0.1, { x: 540, y: 300, size: 96, color: '#ffffff', dur: 2.6, rot: 0, anim: 'none' }); label('o9', '9', H9, s(4) + 0.4, { size: 72, up: 3 }); lift = { lift: 1.45, liftGamma: 0.8, camFill: 0 }; break; }
      inside = true; put(nell, JWIN.x, JWIN.z, H13.rot);
      const fig = hw(H9, 0.62, 0, 0.55); put(man9, fig.x, fig.z, H9.rot + Math.PI); const reach = unscrew(t, ST.SQ9[0] - 0.5, ST.SQ9[0]);
      act(man9, 'blank', mix(bodyLife(t, 304, { calm: 1 }), { armRx: -2.9 * E.inOut(reach), elbowRx: -0.3 }), 0.1);
      lampOpt[9] = { turn: unscrew(t, ...ST.SQ9) * 4.5, out: unscrew(t, ...ST.SQ9) * 0.012 };
      const sc0 = t > ST.CLICK9; act(nell, sc0 ? 'scared' : 'worried', mix(bodyLife(t, 301, { calm: 1 }), lookAt(nell, lampW(H9)), sc0 ? mix(flinch(t, ST.CLICK9 + 0.05), shiver(t, 0.4)) : {}, { armRx: -0.6, elbowRx: -1.4 }), 0.3);
      if (t < ST.POV4[0]) { C2 = cuCam(nell, { dir: Math.PI, d: 3.6, h: 0.1 }); C2.cam = hw(H13, 2.2, 1.45, 1.6); C2.look = headP(nell).add(v3(0, -0.1, 0)); lo.focusOn = headP(nell); }
      else if (t < ST.POV4[1]) { const u = E.inOut(unscrew(t, ST.POV4[0], ST.POV4[1])); C2 = povAt(lampW(H9).add(v3(0, -0.6, 0)), { fov: lerp(40, 30, u) }); lo.focusOn = lampW(H9); }
      else { C2 = { cam: hw(H13, 2.3, 1.42, 1.45), look: headP(nell).add(v3(0, -0.12, 0)), fov: 34, raw: true }; lo.focusOn = headP(nell); }
      break; }
    case 5: { // MORNING — no. 9's man stands in his yard smiling at nothing → Nell on his porch: the bulb is UNSCREWED
      mood = 'whisper'; night = 0; sky0 = 'grey';
      const mp = hw(H9, -1.2, 0, 4.2); put(man9, mp.x, mp.z, H9.rot); const np = hw(H9, 0.9, 0.3, 0.75); put(nell, np.x, np.z, H9.rot + Math.PI, 0.3);
      const turnHead = t > ST.INS5[1] - 0.2; act(man9, 'beam', mix(bodyLife(t, 304, { calm: 1 }), turnHead ? lookAt(man9, headP(nell)) : {}), 0.1);
      lampOpt[9] = { turn: 4.5, out: 0.012 + (t > ST.INS5[0] ? Math.sin((t - ST.INS5[0]) * 18) * 0.003 : 0) };
      const reach = t > ve('unscrewed') - 0.3 && t < ST.INS5[1] + 0.2;
      act(nell, t > vs('unscrewed') ? 'scared' : 'worried', mix(bodyLife(t, 301, { calm: 1 }), talkBeats(t, t < vs('unscrewed') ? VO.notburned : VO.unscrewed), lookAt(nell, t < ST.INS5[1] ? lampW(H9) : headP(man9)), reach ? { armRx: -2.7, elbowRx: -0.5 } : {}), 0.3);
      if (t < ST.YARD5[1]) { const cp = hw(H9, -3.6, 1.8, 9.0); C2 = { cam: cp, look: headP(man9).add(v3(0, -0.3, 0)), fov: 40, raw: true }; lo.focusOn = headP(man9); }
      else if (t < ST.INS5[0]) { const cp = hw(H9, 2.6, 1.6, 2.6); C2 = { cam: cp, look: headP(nell).lerp(lampW(H9), 0.4).add(v3(0, -0.45, 0)), fov: 42, raw: true }; lo.focusOn = headP(nell); }
      else if (t < ST.INS5[1]) { ins = true; const lw = lampW(H9); const cp = hw(H9, -0.25, 1.85, 1.15); C2 = { cam: cp, look: lw.clone().add(v3(0, -0.02, 0)), fov: 30, raw: true }; lo.focusOn = lw; }
      else { const cp = hw(H9, -0.6, 1.9, 8.0); C2 = { cam: cp, look: headP(nell).lerp(headP(man9), 0.5).add(v3(0, -0.3, 0)), fov: 50, raw: true }; lo.focusOn = headP(nell); }
      break; }
    case 6: { // NIGHT 2 — overhead (7, 9 dark) → over Nell's shoulder: Ober + no. 9 unscrew no. 11 → the hall: Dad takes his coat
      if (t < ST.OVH6[1]) { overhead = true; C2 = OVH(clamp((t - s(6)) / 2.2), 80, 74); T.S('night2', 'NIGHT 2', null, s(6) + 0.1, { x: 540, y: 300, size: 96, color: '#ffffff', dur: 2.0, rot: 0, anim: 'none' }); label('o11', '11', H11, s(6) + 0.3, { size: 72, up: 3 }); lift = { lift: 1.45, liftGamma: 0.8, camFill: 0 }; break; }
      inside = true;
      if (t < ST.POV6[1]) { put(nell, JWIN.x, JWIN.z, H13.rot); act(nell, 'scared', mix(bodyLife(t, 301, { calm: 1 }), talkBeats(t, VO.them), lookAt(nell, lampW(H11))), 0.3);
        const a = hw(H11, 0.3, 0.3, 0.6), b = hw(H11, 1.2, 0.3, 0.9); put(ober, a.x, a.z, H11.rot + Math.PI, 0.3); put(man9, b.x, b.z, H11.rot + Math.PI * 0.85, 0.3);
        const reach = unscrew(t, ST.SQ11[0] - 0.4, ST.SQ11[0]); act(ober, 'beam', mix(bodyLife(t, 303, { calm: 1 }), { armRx: -2.9 * E.inOut(reach), elbowRx: -0.3 }), 0.1); act(man9, 'beam', mix(bodyLife(t, 304, { calm: 1 }), lookAt(man9, lampW(H11))), 0.1);
        lampOpt[11] = { turn: unscrew(t, ...ST.SQ11) * 5, out: unscrew(t, ...ST.SQ11) * 0.012 };
        const u = E.inOut(unscrew(t, ST.POV6[0], ST.POV6[1])); C2 = povAt(lampW(H11).add(v3(0, -0.7, 0)), { fov: lerp(44, 34, u), x: -0.38, b: 0.45 }); lo.focusOn = lampW(H11); }
      else { const dp = hw(H13, DX0 - 0.5, 0, -1.0), np = hw(H13, DX0 - 1.4, 0, -1.9); put(dad, dp.x, dp.z, facing(dp, np)); put(nell, np.x, np.z, facing(np, dp));
        const leaving = t > ST.DOOROUT - 0.1; if (leaving) { const u = clamp((t - ST.DOOROUT + 0.1) / 1.0); const out = hw(H13, DX0 + 0.3, 0, lerp(-0.9, 1.4, u)); dad.position.set(out.x, 0, out.z); dad.rotation.y = H13.rot; act(dad, 'flat', walk(u * 2.2, 0.9, 0.8), 0.3); }
        else act(dad, 'smile', mix(bodyLife(t, 302, { calm: 1 }), talkBeats(t, VO.alone), lookAt(dad, headP(nell)), t < vs('alone') + 0.8 ? { armRx: -1.4, elbowRx: -1.2, armLx: -1.2, elbowLx: -1.0 } : {}), 0.4);
        act(nell, t > vs('dont') - 0.1 ? 'scared' : 'worried', mix(bodyLife(t, 301, { calm: 1 }), talkBeats(t, VO.dont), lookAt(nell, headP(dad)), t > vs('dont') ? { armRx: -1.3, elbowRx: -0.3 } : {}), 0.4);
        doorPivot.rotation.y = -1.4 * E.inOut(clamp((t - ST.DOOROUT) / 0.5)) * (1 - E.inOut(clamp((t - ST.DOOROUT - 1.0) / 0.3)));
        if (t < vs('dont') - 0.2) { const bk = np.clone().sub(dp).setY(0).normalize(), sd = v3(-bk.z, 0, bk.x); C2 = { cam: np.clone().addScaledVector(bk, 1.6).addScaledVector(sd, 0.75).add(v3(0, 1.75, 0)), look: headP(dad).add(v3(0, -0.35, 0)), fov: 42, raw: true }; lo.focusOn = headP(dad); }
        else if (t < ST.DOOROUT - 0.1) { const bk = dp.clone().sub(np).setY(0).normalize(), sd = v3(-bk.z, 0, bk.x); C2 = { cam: dp.clone().lerp(np, 0.5).addScaledVector(sd, -2.4).add(v3(0, 1.45, 0)), look: headP(nell).add(v3(0, -0.25, 0)), fov: 40, raw: true }; lo.focusOn = headP(nell); }
        else { C2 = { cam: hw(H13, DX0 + 1.4, 1.5, -3.9), look: hw(H13, DX0 + 0.3, 1.2, -0.2), fov: 44, raw: true }; lo.focusOn = hw(H13, DX0 + 0.3, 1.2, -0.2); } }
      break; }
    case 7: { // THE RETURN — long hold on the door; Dad comes back smiling; walks upstairs in SILENCE; his reflection smiles too wide
      inside = true;
      const din = clamp((t - ST.DOORIN) / 0.5); doorPivot.rotation.y = -1.4 * E.inOut(din) * (1 - E.inOut(clamp((t - ST.DOORIN - 1.4) / 0.3)));
      if (t < ST.STAIRS7[0]) { if (t > ST.DOORIN + 0.2) { const u = clamp((t - ST.DOORIN - 0.2) / 1.0); const p = hw(H13, DX0 + 0.3, 0, lerp(0.6, -1.3, u)); put(dad, p.x, p.z, H13.rot + Math.PI); act(dad, t > vs('loose') - 0.3 ? 'beam' : 'smile', mix(u < 1 ? walk(u * 2, 0.9, 0.7) : bodyLife(t, 302, { calm: 1 }), talkBeats(t, VO.loose), lookAt(dad, hw(H13, DX0 - 1.6, 1.3, -2.4))), 0.2); }
        const np = hw(H13, DX0 - 1.7, 0, -2.4); put(nell, np.x, np.z, facing(np, hw(H13, DX0 + 0.3, 0, 0))); act(nell, 'worried', mix(bodyLife(t, 301, { calm: 1 }), lookAt(nell, t > ST.DOORIN ? headP(dad) : hw(H13, DX0 + 0.3, 1.2, 0))), 0.3);
        if (t < vs('loose') - 0.3) { C2 = { cam: hw(H13, DX0 - 1.0, 1.35, -5.0), look: hw(H13, DX0 + 0.1, 1.1, 0), fov: 38, raw: true }; lo.focusOn = hw(H13, DX0 + 0.1, 1.1, 0); }
        else { C2 = cuCam(dad, { dir: 0.25, d: 4.4 }); lo.focusOn = headP(dad); } }
      else if (t < ST.REFL[0]) { const u = clamp((t - ST.STAIRS7[0]) / (ST.STAIRS7[1] - ST.STAIRS7[0])); const sp = hw(H13, STX, 0, lerp(-1.2, -5.2, u)); put(dad, sp.x, sp.z, H13.rot + Math.PI); dad.position.y = clamp((lerp(-1.2, -5.2, u) + 1.4) / -4.4) * 3.0; act(dad, 'flat', walk(u * 6, 0.9, 0.7), 0.2);
        const np = hw(H13, DX0 - 1.7, 0, -2.4); put(nell, np.x, np.z, facing(np, dad.position)); act(nell, 'smile', mix(bodyLife(t, 301, { calm: 1 }), lookAt(nell, headP(dad))), 0.3);
        C2 = { cam: hw(H13, 1.2, 1.3, -1.6), look: hw(H13, STX + 0.5, 1.8 + u * 1.2, -3.2), fov: 46, raw: true }; lo.focusOn = headP(dad); }
      else { // over Nell's shoulder at the window: in the dark glass, Dad's reflection — smiling far too wide
        put(nell, JWIN.x, JWIN.z, H13.rot); act(nell, 'flat', mix(bodyLife(t, 301, { calm: 1 }), lookAt(nell, lampW(H11))), 0.3);
        const gp = hw(H13, 3.35, 0, 1.9); put(ghost, gp.x, gp.z, H13.rot + Math.PI); ghost.visible = true; T.act(ghost, 'grin', mix(bodyLife(t, 302, { calm: 1 }), lookAt(ghost, headP(nell))), 0.1);
        const u = E.inOut(clamp((t - ST.REFL[0]) / 2.6)); C2 = { cam: hw(H13, lerp(1.7, 1.85, u), 1.75, lerp(-2.4, -1.9, u)), look: hw(H13, 3.25, 1.5, 1.5), fov: 40, raw: true }; lo.focusOn = headP(ghost); }
      break; }
    case 8: { // VALLEY — warm day on the porch: tape over the bulb, spare bulbs, the flashlight; Dad helps
      mood = 'bright'; night = 0; sky0 = 'day'; day = true;
      const np = hw(H13, -1.5, 0.3, 1.2), dp = hw(H13, -2.7, 0.3, 0.9); put(nell, np.x, np.z, facing(np, dp), 0.3); put(dad, dp.x, dp.z, H13.rot, 0.3);
      const taping = t < ST.TAPE + 0.3; lampOpt[13] = { tape: t > ST.TAPE - 0.05 };
      act(dad, 'smile', mix(bodyLife(t, 302, { calm: 1 }), talkBeats(t, VO.together), taping ? { armRx: -2.8, elbowRx: -0.4 } : lookAt(dad, headP(nell))), 0.4);
      if (taping) { tapeRoll.visible = true; grip(dad, tapeRoll, { hand: 'R', kind: 'fist', size: 1.0 }); }
      torch.visible = true; grip(nell, torch, { hand: 'L', kind: 'fist', size: 1.0 });
      act(nell, t > vs('together') ? 'smile' : 'determined', mix(bodyLife(t, 301, { calm: 1 }), talkBeats(t, VO.tape), lookAt(nell, t > vs('together') ? headP(dad) : lampW(H13)), { armLx: -1.1, elbowLx: -1.1 }), 0.4);
      T.S('day3', 'DAY 3 · ONE HOUSE LEFT', null, s(8) + 0.2, { x: 540, y: 300, size: 72, color: '#ffd24a', dur: 3.0, rot: 0, anim: 'none' });
      if (t < vs('tape') - 0.2) { C2 = { cam: hw(H13, -0.2, 1.7, 6.2), look: hw(H13, -2.0, 1.5, 0.8), fov: 44, raw: true }; lo.focusOn = headP(dad); }
      else if (t < ST.TAPE - 0.1) { C2 = cuCam(nell, { dir: 1.0, d: 4.0 }); lo.focusOn = headP(nell); }
      else if (t < Math.min(ST.TAPE + 0.9, vs('together') - 0.1)) { ins = true; const lw = lampW(H13); C2 = { cam: hw(H13, -2.0, 2.0, 0.75), look: lw, fov: 34, raw: true }; lo.focusOn = lw; }
      else { const mid = np.clone().lerp(dp, 0.5); C2 = { cam: hw(H13, -1.6, 1.5, 4.4), look: mid.add(v3(0, 1.35, 0)), fov: 40, raw: true }; lo.focusOn = headP(dad); }
      break; }
    case 9: { // NIGHT 3 — overhead (only 13 + 15 + 17 lit) → from the lawn: the changed neighbours stop at the lawn edge and WAIT
      lampOpt[13] = { tape: true };
      if (t < ST.OVH9[1]) { overhead = true; C2 = OVH(clamp((t - s(9)) / 2.4), 80, 72); T.S('night3', 'NIGHT 3', null, s(9) + 0.1, { x: 540, y: 300, size: 96, color: '#ffffff', dur: 2.4, rot: 0, anim: 'none' }); label('o13', '13', H13, s(9) + 0.3, { size: 76, up: 3, color: '#ff4a3a' }); lift = { lift: 1.45, liftGamma: 0.8, camFill: 0 }; break; }
      const np = hw(H13, -1.3, 0.3, 1.9); put(nell, np.x, np.z, H13.rot, T.sitY(nell, 0.62)); torch.visible = true; grip(nell, torch, { hand: 'R', kind: 'fist', size: 1.0 }); torch.userData.spot.intensity = 6;
      const dp = hw(H13, DX0 + 0.3, 0, t > ST.BACK9[0] + 0.3 ? lerp(-0.4, 0.8, clamp((t - ST.BACK9[0] - 0.3) / 1.2)) : -0.4); put(dad, dp.x, dp.z, H13.rot); doorPivot.rotation.y = -1.4;
      act(dad, t > ST.BACK9[0] ? 'beam' : 'flat', mix(bodyLife(t, 302, { calm: 1 }), lookAt(dad, headP(nell))), 0.1);
      const walkU = clamp((t - ST.LAWN9[0]) / (ST.LAWN9[1] - ST.LAWN9[0] - 0.4));
      [[ober, -3.2, 303], [man9, 0.2, 304], [man11, 3.4, 305]].forEach(([av, x, sd], i) => { const p = hw(H13, x, 0, lerp(13.5, 7.6, E.out(walkU))); put(av, p.x, p.z, H13.rot + Math.PI); act(av, 'beam', mix(walkU < 1 ? walk(walkU * 6 + i, 0.9, 0.6) : bodyLife(t, sd, { calm: 1 }), lookAt(av, headP(nell))), 0.1); });
      act(nell, t > ST.LAWN9[0] + 1 ? 'scared' : 'worried', mix(T.SIT, bodyLife(t, 301, { calm: 1 }), talkBeats(t, VO.waiting), lookAt(nell, headP(man9)), { armRx: -1.3, elbowRx: -0.5 }, shiver(t, 0.3)), 0.3);
      if (t < ST.LAWN9[1]) { const u = E.inOut(clamp((t - ST.LAWN9[0]) / 3.3)); C2 = { cam: hw(H13, lerp(1.4, 1.0, u), 1.6, lerp(17, 15), 0), look: hw(H13, -0.8, 1.3, 1.0), fov: 44, raw: true }; C2.cam = hw(H13, lerp(0.2, 0, u), lerp(2.6, 2.3, u), lerp(21.0, 19.0, u)); C2.look = hw(H13, -0.5, 1.3, 4.5); C2.fov = 60; oak.visible = false;   /* the camera stands in the oak's canopy: it is behind the lens anyway */ lo.focusOn = headP(man9); }
      else if (t < ST.BACK9[0]) { C2 = cuCam(nell, { dir: 0.15, d: 4.6, h: 0.5, ly: -0.3 }); lo.focusOn = headP(nell); }
      else { const u = E.inOut(clamp((t - ST.BACK9[0]) / 2.2)); C2 = { cam: hw(H13, 1.6, 0.9, lerp(6.4, 5.4, u)), look: hw(H13, -1.0, 1.7, 0.6), fov: 44, raw: true }; lo.focusOn = headP(dad); }
      break; }
    case 10: { // TWIST — a hand reaches past Nell from behind: Dad. He peels off the tape. "Light's off, bug." squeak, click, BLACK.
      const np = hw(H13, -1.9, 0.3, 0.75); put(nell, np.x, np.z, H13.rot); torch.visible = true; grip(nell, torch, { hand: 'R', kind: 'fist', size: 1.0 }); torch.userData.spot.intensity = 6;
      const dp = hw(H13, -1.35, 0.3, 0.3); put(dad, dp.x, dp.z, H13.rot, 0.3); const reach = clamp((t - s(10) - 0.2) / 0.6);
      const tapeOn = t < ST.TAPEOFF + 0.5; lampOpt[13] = { tape: tapeOn, turn: unscrew(t, ...ST.SQ13) * 5, out: unscrew(t, ...ST.SQ13) * 0.012 };
      act(dad, 'beam', mix(bodyLife(t, 302, { calm: 1 }), talkBeats(t, t < vs('nothingwrong') ? VO.lightoff : VO.nothingwrong), { armRx: -2.9 * E.inOut(reach), elbowRx: -0.35 }, lookAt(dad, t < ST.SQ13[0] ? headP(nell) : lampW(H13), { maxX: 0.8 })), 0.1);
      const turned = t > vs('lightoff') - 0.2; act(nell, 'scared', mix(bodyLife(t, 301, { calm: 1 }), turned ? lookAt(nell, headP(dad), { maxY: 1.4 }) : {}, flinch(t, s(10) + 0.6), shiver(t, 0.5)), 0.3);
      if (t < vs('lightoff') - 0.2) { C2 = { cam: hw(H13, -1.4, 1.3, 3.8), look: headP(nell).lerp(headP(dad), 0.55), fov: 42, raw: true }; lo.focusOn = headP(nell); }
      else if (t < ST.SQ13[0] - 0.1) { C2 = cuCam(dad, { dir: -0.45, d: 2.8, h: -0.3, ly: -0.3 }); lo.focusOn = headP(dad); }
      else if (t < ST.CLICK13) { ins = true; const lw = lampW(H13); C2 = { cam: hw(H13, -2.2, 1.95, 1.3), look: lw, fov: 28, raw: true }; lo.focusOn = lw;
        insHand.visible = true; dad.visible = false; insHand.position.copy(hw(H13, -2.35 + 0.02, 2.02, 0.32)); insHand.rotation.set(0.5, H13.rot + 0.4, unscrew(t, ...ST.SQ13) * 2.5); }
      else { // after the click: no black screen (film gate) — the ring from above, now 13 is dark too; only 15 and 17 still burn. The wrong whistle plays over it.
        hideAll(); overhead = true; ins = false; C2 = OVH(clamp((t - ST.CLICK13) / 2.7), 82, 76); tint.style.opacity = 0.3; label('d13', '13', H13, ST.CLICK13 + 0.4, { color: '#ff4a3a', size: 80, up: 3, dur: 3 }); lift = { lift: 1.4, liftGamma: 0.8, camFill: 0 }; }
      break; }
    case 11: { // MORNING — Nell waters the dead flowers, turns with a too-wide smile; behind her no. 15's light flickers
      mood = 'whisper'; night = 0; sky0 = 'grey';
      const np = hw(H13, 0.6, 0.3, 1.25); const turn = t > vs('lovely2') - 0.7; put(nell, np.x, np.z, H13.rot + Math.PI + E.inOut(clamp((t - vs('lovely2') + 0.7) / 0.6)) * Math.PI, 0.3);
      can2.visible = true; grip(nell, can2, { hand: 'R', kind: 'fist', size: 1.0, rot: [turn ? 0 : 0.6, 0, 0] });
      act(nell, turn ? 'beam' : 'flat', mix(bodyLife(t, 301, { calm: 1 }), { armRx: turn ? -0.5 : -1.0, elbowRx: -0.4 }, turn ? {} : { headX: 0.35 }), 0.1);
      const f = ST.FLICK15; const on15 = !((t > f[0] && t < f[0] + 0.12) || (t > f[1] && t < f[2]) || (t > f[3] && t < f[3] + 0.5)); lampOpt[15] = { on: on15, glow15: true };
      T.S('q', 'IS YOUR PORCH LIGHT', null, vs('yours') - 0.1, { x: 540, y: 290, size: 80, color: '#ffffff', dur: 6, rot: 0, anim: 'auto' }); T.S('q2', 'STILL ON?', null, vs('yours') + 0.1, { x: 540, y: 390, size: 96, color: '#ff4a3a', dur: 6, rot: 0, anim: 'auto' });
      if (t < vs('lovely2') - 0.7) { C2 = { cam: hw(H13, 1.6, 1.4, 4.2), look: hw(H13, 0.6, 0.8, 1.6), fov: 42, raw: true }; lo.focusOn = headP(nell); }
      else if (t < ve('lovely2') + 0.2) { C2 = cuCam(nell, { dir: 0.0, d: 3.8 }); lo.focusOn = headP(nell); }
      else { const u = E.inOut(clamp((t - ve('lovely2') - 0.2) / 4)); C2 = { cam: v3(lerp(-5.2, -5.6, u), 2.6, lerp(-0.35, -0.4, u)), look: headP(nell).lerp(lampW(H15), 0.3), fov: 46, raw: true }; lo.focusOn = headP(nell); }   // high camera: no. 15's lamp sits just above Nell's head
      break; }
  }
  // ---------- world state ----------
  const dusk = sky0 === 'dusk', grey = sky0 === 'grey', dayS = sky0 === 'day', nite = sky0 === 'night';
  for (const H of Object.values(HOUSES)) { const o = lampOpt[H.num] || {}; const on = o.on ?? (lit(H.num, t) && !grey && !dayS); setLamp(H, on, t, { ...o, day: (dayS || grey) && o.on === undefined, dim: overhead ? 14 : 9, big: overhead, near: ins || (H.num === 13 && sc.id === 10) }); }
  nightSk.visible = nite; duskSk.visible = dusk; greySk.visible = grey; daySk.visible = dayS; stage.sky = nite ? nightSk : dusk ? duskSk : grey ? greySk : daySk; ns.visible = nite || dusk; if (ns.visible) ns.userData.update?.(t, camera);
  scene.fog.color.set(grey ? 0x9aa2ae : dayS ? 0xc8d8e8 : dusk ? 0x6a6080 : 0x3a4a6a); scene.fog.near = overhead ? 200 : grey ? 14 : 30; scene.fog.far = overhead ? 900 : grey ? 90 : 170;
  moonKey.intensity = nite ? (overhead ? 0.55 : 0.4) : 0; dayKey.intensity = dayS ? 2.2 : 0; greyFill.intensity = grey ? 1.5 : dayS ? 0.6 : 0;
  const inLit = sc.id === 3 || sc.id === 6 || sc.id === 7 || inside; roomLight.intensity = (nite || dusk) && inLit ? 5 : 1.5; lampLight.intensity = (nite || dusk) ? 3 : 0.5;
  flock.visible = grey || dayS; fogM.visible = nite && !overhead; updateAll([fogM, ...chim, flock], t);
  if (!C2) C2 = { cam: v3(0, 3, 10), look: v3(0, 2, -10), fov: 50, raw: true };
  if (window.COVER) { hideAll(); const p = hw(H13, -1.9, 0.3, 0.75); put(nell, p.x, p.z, H13.rot); act(nell, 'scared', lookAt(nell, v3(0, 1.5, -10)), 0); const d2 = hw(H13, -1.35, 0.3, 0.3); put(dad, d2.x, d2.z, H13.rot, 0.3); act(dad, 'beam', { armRx: -2.9, elbowRx: -0.35 }, 0); setLamp(H13, true, t, { tape: true }); C2 = { cam: hw(H13, -1.4, 1.2, 3.6), look: headP(nell).lerp(headP(dad), 0.5), fov: 42, raw: true }; }
  if (window.CAMOVR) C2 = window.CAMOVR(t, C2, v3);
  lensFx.set(lo);
  const r = T.finish(t, C2, { mood, night, HL, inside, bloom: ins ? 0.12 : overhead ? 0.55 : bloom, camFill: ins ? 0 : inside ? 6 : undefined, ...(lift || {}), ...(grey ? { lift: 1.3, liftGamma: 0.86 } : {}), ...(ins ? { lift: 1.0, liftGamma: 1.0 } : {}) });
  cut.update(t); return r;
};
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;
